"""
Joint BSE + SE depth reconstruction (user, 2026-10-15): the T1 (BSE) and T2 (SE) images of the same scan share the
depth of every fibril (hydrosim/printing/joint.py). Starts from the BSE-only reconstruction of the batch (centre lines,
kept rods, knots, widths, renderer); SE renderer, background and noise model are new; q = SE / BSE visible-depth ratio
is fitted. Compared: depths (joint vs BSE only), width-depth coupling, how well the SE image is explained by the
BSE-only depths vs the joint depths, and the depth scale from the X crossings (same rule as the pipeline).
All pairs of RECON_JOINT_PAIRS (and RECON_JOINT_PAIRS_SWAPPED, roles swapped) on the central RECON_JOINT_CROP of the images (user, 2026-10-15: subset to save time;
the first whole-image fit of 013/014 is in RECON_JOINT_OUT/<pair> without the _crop suffix).
Output RECON_JOINT_OUT/<pair>_crop. Runs from the file; measured images are only read.
"""

# Workflow: SEM reconstruction and renderer calibration.
# Run from file: scripts/printing/sem_joint_bse_se.py (no command-line arguments).
# Model parameters and result/cache locations remain in hydrosim.config.
from __future__ import annotations

import glob
import json
import pickle
import sys
import time
import warnings
from pathlib import Path

import numpy as np
import tifffile
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from hydrosim import config as C  # noqa: E402
import hydrosim.recon.backend_full as B
import hydrosim.recon.initial_guess_full as IGF

sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
warnings.filterwarnings("ignore")


def find_raw(name):
    p = glob.glob(str(C.SEM_DATA_ROOT / "**" / f"{name}.tif"), recursive=True)
    if not p:
        raise FileNotFoundError(name)
    return p[0]


def depth_scale(rods, knots, z_lines, D_fit):
    from hydrosim.recon import scale as SC
    from hydrosim.recon.pipeline import _wq
    xs = SC.x_crossings(rods, knots)
    delta = np.array([abs(x["z"][0] - x["z"][1]) for x in xs])
    sc = SC.fit(delta, np.full(len(delta), np.sqrt(2) * C.RECON_FULL_SYS_SD_NM), C.RECON_FIBRIL_THICKNESS_NM)
    zc = np.concatenate(z_lines)
    wc = np.concatenate([np.full(len(z), r.length_nm / len(z)) for z, r in zip(z_lines, rods)])
    z_top = _wq(zc, wc, 0.01)
    return {"c": sc["c"], "ci95": sc["ci95"], "n_crossings": int(len(delta)), "z_top": z_top,
            "D_vis_nm": (D_fit - z_top) * sc["c"], "depth": ((zc - z_top) * sc["c"]), "w": wc}


def crop_window(shape, crop):
    """Central window (y0, y1, x0, x1) of size crop = (rows, columns)."""
    h, w = shape
    ch, cw = min(crop[0], h), min(crop[1], w)
    y0, x0 = (h - ch) // 2, (w - cw) // 2
    return y0, y0 + ch, x0, x0 + cw


def crop_rods(rods, ref, window, shape):
    """Centre lines of the BSE-only fit cut to the window (printing/joint.clip_lines), rebuilt as rods of the window with
    start knots from the BSE-only depths and the width offset of the parent rod."""
    from hydrosim.recon import data
    from hydrosim.printing import joint as JT
    lines, zs = [], []
    for k, r in enumerate(rods):                                   # depth of the BSE-only fit at every centre-line point
        z_line = r.basis_line @ ref["knots"][k, :r.n_knots]
        s_pts = r.knots_s_nm[0] + np.concatenate([[0], np.cumsum(np.hypot(*np.diff(r.line_px, axis=0).T))]) * C.RECON_PIXEL_NM
        lines.append(r.line_px)
        zs.append(np.interp(s_pts, r.s_line_nm, z_line))
    pieces = JT.clip_lines(lines, zs, window, C.RECON_PIXEL_NM, C.RECON_JOINT_MIN_NM)
    out, kn, eta = [], [], []
    for i, (k, xy, z) in enumerate(pieces):
        r = data.build_rod(0, i, xy, shape, C.RECON_PIXEL_NM, window_nm=C.RECON_FULL_ENTRY_NM)
        zz = np.interp(np.linspace(0, 1, len(r.basis_line)), np.linspace(0, 1, len(z)), z)
        kn.append(np.linalg.lstsq(r.basis_line, zz, rcond=None)[0])
        out.append(r)
        eta.append(ref["eta"][k])
    knots = np.zeros((len(out), max(4, max(r.n_knots for r in out))))
    for i, v in enumerate(kn):
        knots[i, :len(v)] = v
    print(f"crop {window}: {len(pieces)} pieces of {len(rods)} rods", flush=True)
    return out, knots, np.array(eta)


def run_pair(bse, se, crop=None, swapped=False):
    """swapped: the batch reconstructed the SE image (first name, T2); the BSE image (second name, T1) is the partner.
    The fit then renders the BSE image with z / q_fit, q_fit = BSE / SE, reported as q_se_over_bse = 1 / q_fit; the
    visible depth of the BSE signal is (q_fit D_fit - z_top) c, that of the first image (D_fit - z_top) c."""
    from hydrosim.reference import noise_model
    from hydrosim.recon import data, model as M, pipeline, renderer_sparse as SP
    from hydrosim.printing import joint as JT
    from hydrosim.recon.renderer import Noise
    out = C.RECON_JOINT_OUT / (f"{bse}__{se}" + ("_crop" if crop else ""))
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    img_b, meta = pipeline.load_image(C.RECON_BATCH_IN / f"{bse}.tif")
    img_s = tifffile.imread(find_raw(se)).astype(float)[:img_b.shape[0], :img_b.shape[1]]
    pipeline.set_pixel_size(meta["pixel_nm"])
    law = C.RECON_FULL_LAW
    D_fit = M.scale(law)
    bdir = C.RECON_BATCH_OUT / bse / "cache"
    cl = pickle.load(open(bdir / "centrelines.pkl", "rb"))
    keep = pickle.load(open(bdir / "calibration.pkl", "rb"))["keep"]
    ref = pickle.load(open(bdir / "refit.pkl", "rb"))
    a, b = pickle.load(open(bdir / "noise.pkl", "rb"))
    noise_b = Noise(a, b, floor=max(0.1 * (a + b * float(np.median(img_b))), 1.0))
    a2, b2 = noise_model(img_s)                                    # noise models from the whole images
    noise_s = Noise(a2, b2, floor=max(0.1 * (a2 + b2 * float(np.median(img_s))), 1.0))
    rods = [data.build_rod(0, k, v, img_b.shape, C.RECON_PIXEL_NM, window_nm=C.RECON_FULL_ENTRY_NM) for k, v in enumerate(cl)]
    rods2 = [r for r, k in zip(rods, keep) if k]
    window = None
    if crop:
        window = crop_window(img_b.shape, crop)
        y0, y1, x0, x1 = window
        img_b, img_s = img_b[y0:y1, x0:x1], img_s[y0:y1, x0:x1]
        rods2, knots_np, eta_np = crop_rods(rods2, ref, window, img_b.shape)
    else:
        knots_np, eta_np = ref["knots"], ref["eta"]
    si_b, si_s = SP.SparseImage(img_b, rods2, noise_b), SP.SparseImage(img_s, rods2, noise_s)
    T = lambda x: torch.as_tensor(np.asarray(x), dtype=B.DT, device=B.DEVICE)
    g_b = ref["g"]
    gu_b = M.unconstrained(law, g_b, B.DEVICE)
    axis = [np.median(img_s.ravel()[r.pix[np.abs(r.d_nm) < 1.5]]) for r in si_s.rods if (np.abs(r.d_nm) < 1.5).any()]
    g_s0 = {"A0": float(np.percentile(axis, 99)), "sigma0": g_b["sigma0"], "k": max(g_b["k"], 1e-3)}
    gu_s = M.unconstrained(law, g_s0, B.DEVICE)
    _, bg_s0 = IGF.start_values(si_s, law, g_s0)
    bg_b0 = IGF.start_values(si_b, law, g_b)[1] if crop else T(ref["bg"])
    knots_b, eta_b = T(knots_np), T(eta_np)
    # SE image explained by the BSE-only depths: only the SE renderer, q and background are fitted
    f0 = JT.JointFit(si_b, si_s, law, knots_b.clone(), bg_b0.clone(), bg_s0.clone(), eta_b.clone(), gu_b=gu_b.clone(),
                     gu_s=gu_s.clone(), q=1.3, fit_globals=True, fit_eta=False, vis=True)
    f0.opt_mask = torch.zeros_like(f0.opt_mask)                    # depths frozen
    f0.optimise(max_iter=C.RECON_FULL_TEST_ITER, log=print)
    F0, cb0, cs0, _, _ = f0.evaluate()
    # joint fit: depths, widths, both renderers, q, both backgrounds
    fj = JT.JointFit(si_b, si_s, law, knots_b.clone(), f0.bg_b.clone(), f0.bg_s.clone(), eta_b.clone(), gu_b=f0.gu_b.clone(),
                     gu_s=f0.gu_s.clone(), q=f0.q, fit_globals=True, fit_eta=True, vis=True)
    fj.optimise(max_iter=2 * C.RECON_FULL_TEST_ITER, log=print)
    Fj, cbj, csj, sim_b, sim_s = fj.evaluate()
    kj = fj.knots.cpu().numpy()
    z_b = [r.basis_line @ knots_np[k, :r.n_knots] for k, r in enumerate(rods2)]
    z_j = [r.basis_line @ kj[k, :r.n_knots] for k, r in enumerate(rods2)]
    sb, sj = depth_scale(rods2, knots_np, z_b, D_fit), depth_scale(rods2, kj, z_j, D_fit)
    zb_m = np.array([z.mean() for z in z_b]); zj_m = np.array([z.mean() for z in z_j])
    eta_j = fj.eta.cpu().numpy()
    corr = lambda x, y: float(np.corrcoef(x, y)[0, 1])
    q_b = fj.q if swapped else 1.0                                 # visible-depth factor of the BSE signal in the knot frame
    res = {"pair": [bse, se], "swapped": swapped, "crop": window, "pixel_nm": meta["pixel_nm"], "n_rods": len(rods2),
           "q_fit": fj.q, "q_se_over_bse": 1.0 / fj.q if swapped else fj.q, "q_with_bse_depths": 1.0 / f0.q if swapped else f0.q,
           "D_vis_bse_nm": (q_b * D_fit - sj["z_top"]) * sj["c"], "q_bse_factor": q_b,
           "renderer_bse": {k: float(v) for k, v in M.natural(law, fj.gu_b).items()},
           "renderer_se": {k: float(v) for k, v in M.natural(law, fj.gu_s).items()},
           "fit_bse_only_depths": {"F": F0, "S_bse": cb0["S"], "S_se": cs0["S"], "chi2_bin_se": cs0["chi2_per_bin"], "ncc_se": cs0["ncc"]},
           "fit_joint": {"F": Fj, "S_bse": cbj["S"], "S_se": csj["S"], "chi2_bin_bse": cbj["chi2_per_bin"], "chi2_bin_se": csj["chi2_per_bin"],
                         "ncc_bse": cbj["ncc"], "ncc_se": csj["ncc"]},
           "depth_change_fit_units": {"median_abs": float(np.median(np.abs(zj_m - zb_m))), "p90_abs": float(np.percentile(np.abs(zj_m - zb_m), 90)),
                                      "corr": corr(zb_m, zj_m)},
           "width_depth_corr": {"bse_only": corr(eta_np, zb_m), "joint": corr(eta_j, zj_m)},
           "scale_bse_only": {k: sb[k] for k in ("c", "ci95", "n_crossings", "D_vis_nm")},
           "scale_joint": {k: sj[k] for k in ("c", "ci95", "n_crossings", "D_vis_nm")},
           "depth_q10_50_90_bse_only": np.percentile(sb["depth"], [10, 50, 90]).tolist(),
           "depth_q10_50_90_joint": np.percentile(sj["depth"], [10, 50, 90]).tolist(), "minutes": (time.time() - t0) / 60}
    (out / "joint_summary.json").write_text(json.dumps(res, indent=1, default=float), encoding="utf-8")
    pickle.dump({"knots_joint": kj, "eta_joint": eta_j, "knots_bse": knots_np, "eta_bse": eta_np, "z_mean_bse": zb_m,
                 "z_mean_joint": zj_m, "sim_bse": sim_b.cpu().numpy().astype(np.float32), "sim_se": sim_s.cpu().numpy().astype(np.float32),
                 "scale_bse": sb, "scale_joint": sj, "crop": window, "lines_px": [r.line_px for r in rods2]},
                open(out / "joint_result.pkl", "wb"))
    print(json.dumps({k: v for k, v in res.items() if k not in ("renderer_bse", "renderer_se")}, indent=1, default=float), flush=True)
    del si_b, si_s, f0, fj
    torch.cuda.empty_cache()
    return res


def main():
    jobs = [(a, b, False) for a, b in C.RECON_JOINT_PAIRS] + [(a, b, True) for a, b in C.RECON_JOINT_PAIRS_SWAPPED]
    for first, second, swapped in jobs:                         # crop: subset of the image (user, 2026-10-15)
        if (C.RECON_JOINT_OUT / f"{first}__{second}_crop" / "joint_summary.json").exists():
            print(f"{first} / {second}: done", flush=True)
            continue
        print(f"=== {first} / {second}{' (swapped: SE reconstructed, BSE partner)' if swapped else ''} ===", flush=True)
        run_pair(first, second, crop=C.RECON_JOINT_CROP, swapped=swapped)


if __name__ == "__main__":
    main()
