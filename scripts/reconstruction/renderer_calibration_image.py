"""
Renderer calibration on the WHOLE image 013 (user, 2026-11-13: "der unterschied ist nur marginal evtl ändert sich das mit einer
Eichung auf größerer Fläche"), for the automatic centre lines as they are and linked (bright bridges <= RECON_AUTO_BRIDGE_MAX_NM,
depth rule; renderer_calibration_auto.linked_lines). Same decisions as on the crops: law exp, width growth k fixed at 0, one
width for all rods, deep / fragmented rods do not calibrate the renderer, no rods from the residual.

Image binned RECON_IMG_BIN x RECON_IMG_BIN (pixel lengths from nm, recon/pipeline.set_pixel_size), sparse renderer on the GPU
(recon/renderer_sparse.py). Loop, at most RECON_AUTO_ROUNDS rounds, stop below RECON_AUTO_STOP_REL:
  1. z step         depth knots of all rods + background grid, renderer fixed, all pixels
  2. renderer step  A0 and sigma0 with depths and background fixed (FullFit fit_knots=False), scored only around the
                    calibration rods (length >= RECON_AUTO_CAL_MIN_NM, on-axis brightness above the local background
                    >= RECON_AUTO_CAL_MIN_BRIGHT of the brightest rod); pixels closer than RECON_MASK_OTHER_NM to another rod
                    do not count
Reference z = 0 afterwards: the RECON_IMG_TOP_QUANTILE length-weighted quantile of all depths; A0 is given at that depth.
Compared: chi2 per pixel of the whole image and inside the windows of the four hand-drawn crops, for both line sets, each
with its own renderer and with the renderer of the other (the effect of the linking alone).
Output RECON_IMG_OUT: cache/, calibration.json, run_log.txt, image_<set>.png (measured / simulated / residual).
"""

# Workflow: SEM reconstruction and renderer calibration.
# Run from file: scripts/reconstruction/renderer_calibration_image.py (no command-line arguments).
# Model parameters and result/cache locations remain in hydrosim.config.
from __future__ import annotations

import json
import pickle
import sys
import time
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from hydrosim import config as C  # noqa: E402
import hydrosim.recon.backend_full as B
import hydrosim.recon.initial_guess_full as IGF
import hydrosim.recon.z_placement as ZP

sys.stdout.reconfigure(encoding="utf-8")
OUT = C.RECON_IMG_OUT
CACHE = OUT / "cache"
LAW = "exp"
TAG = (f"_bin{C.RECON_IMG_BIN}_c{C.RECON_AUTO_CAL_MIN_NM:g}_{C.RECON_AUTO_CAL_MIN_BRIGHT:g}_g{C.RECON_AUTO_BRIDGE_MAX_NM:g}"
       f"_b{C.RECON_AUTO_BRIDGE_REL:g}")
LOG = []


def log(msg):
    line = f"[{time.strftime('%H:%M:%S')}] {msg}"
    print(line, flush=True)
    LOG.append(line)
    (OUT / "run_log.txt").write_text("\n".join(LOG) + "\n", encoding="utf-8")


def cached(name, fn):
    path = CACHE / f"{name}.pkl"
    if path.exists():
        return pickle.load(open(path, "rb"))
    t0 = time.time()
    res = fn()
    pickle.dump(res, open(path, "wb"))
    log(f"  stage {name}: {time.time() - t0:.0f} s")
    return res


def bin_image(img, f):
    h, w = (img.shape[0] // f) * f, (img.shape[1] // f) * f
    return img[:h, :w].reshape(h // f, f, w // f, f).mean((1, 3))


def make_rods(image, lines):
    from hydrosim.recon import data
    px = C.RECON_PIXEL_NM
    keep = [v for v in lines if np.sum(np.hypot(*np.diff(v, axis=0).T)) * px >= C.RECON_FULL_MIN_LENGTH_NM]
    return [data.build_rod(0, k, v, image.shape, px, window_nm=C.RECON_FULL_ENTRY_NM) for k, v in enumerate(keep)]


def build(image, noise, lines):
    """Rods, the sparse image of all rods and the one of the renderer step (calibration rods only, others masked)."""
    from hydrosim.recon import renderer_sparse as SP
    px = C.RECON_PIXEL_NM
    rods = make_rods(image, lines)
    si = SP.SparseImage(image, rods, noise)
    g0 = {"A0": float(np.percentile(image, 99)), "sigma0": C.RECON_BATCH_START_SIGMA0_NM, "k": C.RECON_AUTO_K_FIXED}
    _, bg0 = IGF.start_values(si, LAW, g0)
    field = si.bg_field(bg0).cpu().numpy().ravel()
    bright = np.full(len(rods), -np.inf)
    for k, r in enumerate(rods):
        sel = (np.abs(r.d_nm) <= max(1.5, 0.75 * px)) & (r.u0_nm >= 0) & (r.u1_nm >= 0)
        if sel.any():
            bright[k] = np.median(image.ravel()[r.pix[sel]]) - np.median(field[r.pix[sel]])
    L = np.array([r.length_nm for r in rods])
    ref = float(bright.max())
    cal = (L >= C.RECON_AUTO_CAL_MIN_NM) & (bright >= C.RECON_AUTO_CAL_MIN_BRIGHT * ref)
    core = np.ones(image.size, bool)
    m = C.RECON_MASK_OTHER_NM
    for k, r in enumerate(rods):
        if not cal[k]:
            core[r.pix[(np.abs(r.d_nm) < m) & (r.u0_nm > -m) & (r.u1_nm > -m)]] = False
    si_cal = SP.SparseImage(image, rods, noise, free=cal, core=core.reshape(image.shape))
    log(f"    {len(rods)} rods ({L.sum() / 1000:.1f} um, median {np.median(L):.0f} nm), {int(cal.sum())} calibration rods, brightest "
        f"{ref:.0f} counts above the background, {100 * core.mean():.0f} % of the pixels count in the renderer step")
    return rods, si, si_cal, cal, float(np.percentile(bright[np.isfinite(bright)], 99))


def calibrate(image, noise, lines):
    from hydrosim.recon import model as M, renderer_sparse as SP
    rods, si, si_cal, cal, a99 = build(image, noise, lines)
    g0 = {"A0": a99, "sigma0": C.RECON_BATCH_START_SIGMA0_NM, "k": C.RECON_AUTO_K_FIXED}
    gu = M.unconstrained(LAW, g0, B.DEVICE)
    knots, bg = IGF.start_values(si, LAW, g0)
    quiet = lambda *a: None
    kf = C.RECON_AUTO_K_FIXED
    hist, F_prev = [], None
    for rnd in range(1, C.RECON_AUTO_ROUNDS + 1):
        t0 = time.time()
        fz = ZP.FullFit(si, LAW, None, knots, bg, gu=gu, k_fixed=kf)
        fz.optimise(max_iter=C.RECON_IMG_Z_ITER, log=quiet)
        knots, bg = fz.knots, fz.bg
        fr = ZP.FullFit(si_cal, LAW, None, knots, bg, gu=gu, fit_globals=True, fit_knots=False, fit_bg=False, k_fixed=kf)
        Fr0 = fr.evaluate()[0]
        Fr = fr.optimise(max_iter=C.RECON_IMG_R_ITER, log=quiet)
        gu = fr.gu
        F, comp, _ = ZP.FullFit(si, LAW, None, knots, bg, gu=gu, k_fixed=kf).evaluate()
        g = {k: float(v) for k, v in M.natural(LAW, gu).items()}
        hist.append({"round": rnd, "F": F, "S": comp["S"], "F_cal_before": Fr0, "F_cal_after": Fr, "A0": g["A0"], "sigma0": g["sigma0"]})
        log(f"    round {rnd}: renderer step {Fr0:.0f} -> {Fr:.0f}; whole image F = {F:.0f}, S = {comp['S']:.2f}; A0 {g['A0']:.0f}, "
            f"sigma0 {g['sigma0']:.2f} nm ({time.time() - t0:.0f} s)")
        if F_prev is not None and rnd >= 3 and abs(F_prev - F) < C.RECON_AUTO_STOP_REL * abs(F):
            break
        F_prev = F
    return {"knots": knots.cpu().numpy(), "bg": bg.cpu().numpy(), "gu": gu.cpu().numpy(), "history": hist, "cal": cal}


def depths_only(image, noise, lines, gu):
    """Depths and background of a line set with a given renderer (one long z step)."""
    from hydrosim.recon import model as M, renderer_sparse as SP
    rods, si, _, cal, _ = build(image, noise, lines)
    gu = torch.as_tensor(gu, dtype=B.DT, device=B.DEVICE)
    g = {k: float(v) for k, v in M.natural(LAW, gu).items()}
    knots, bg = IGF.start_values(si, LAW, g)
    f = ZP.FullFit(si, LAW, None, knots, bg, gu=gu, k_fixed=C.RECON_AUTO_K_FIXED)
    f.optimise(max_iter=3 * C.RECON_IMG_Z_ITER, log=lambda *a: None)
    return {"knots": f.knots.cpu().numpy(), "bg": f.bg.cpu().numpy(), "gu": gu.cpu().numpy(), "cal": cal}


def evaluate(image, noise, lines, st, windows):
    """Simulated image, chi2 per pixel (whole image and windows), renderer with A0 at the reference depth."""
    from scipy import ndimage as ndi
    from hydrosim.recon import model as M, renderer_sparse as SP
    rods = make_rods(image, lines)
    si = SP.SparseImage(image, rods, noise)
    t = lambda a: torch.as_tensor(a, dtype=B.DT, device=B.DEVICE)
    g = dict(M.natural(LAW, t(st["gu"])), k=t(C.RECON_AUTO_K_FIXED))
    with torch.no_grad():
        sim = SP.render(si, LAW, g, t(st["knots"]), t(st["bg"])).cpu().numpy()
    var = noise.var(ndi.gaussian_filter(image, 2.0))
    r2 = (image - sim) ** 2 / var
    z = np.concatenate([r.basis_line @ st["knots"][k, :r.n_knots] for k, r in enumerate(rods)])
    w = np.concatenate([np.full(len(r.basis_line), r.length_nm / len(r.basis_line)) for r in rods])
    o = np.argsort(z)
    cdf = np.cumsum(w[o]) / w.sum()
    z_top = float(np.interp(C.RECON_IMG_TOP_QUANTILE, cdf, z[o]))
    L = np.array([r.length_nm for r in rods])
    out = {"n_rods": len(rods), "length_median_nm": float(np.median(L)), "n_70nm": int((L >= C.FIBRE_MIN_NM).sum()),
           "chi2_px": float(r2.mean()),
           "chi2_windows": {str(k): float(r2[y0:y1, x0:x1].mean()) for k, (y0, y1, x0, x1) in windows.items()},
           "A0_at_top": float(g["A0"]) * float(np.exp(-z_top / float(C.RECON_LAMBDA_NM))), "sigma0": float(g["sigma0"]),
           "z_top_fit": z_top, "depth_q10_q50_q90_nm": [float(np.interp(q, cdf, z[o])) - z_top for q in (0.1, 0.5, 0.9)],
           "background_median": float(np.median(st["bg"]))}
    return out, sim


def figure(image, sim, noise, title, path):
    import matplotlib.pyplot as plt
    from hydrosim import plotting as PL
    lo, hi = np.percentile(image, [0.5, 99.5])
    with PL.style():
        fig, axs = plt.subplots(1, 3, figsize=(PL.WIDTH["full"], PL.WIDTH["full"] / 3 * image.shape[0] / image.shape[1] + 0.4))
        axs[0].imshow(image, cmap="gray", vmin=lo, vmax=hi)
        axs[0].set_title("measured (binned)", fontsize=7)
        axs[1].imshow(sim, cmap="gray", vmin=lo, vmax=hi)
        axs[1].set_title("simulated", fontsize=7)
        axs[2].imshow((image - sim) / np.sqrt(noise.var(sim)), cmap="RdBu_r", vmin=-4, vmax=4)
        axs[2].set_title("residual / noise sd", fontsize=7)
        for ax in axs:
            ax.set_xticks([])
            ax.set_yticks([])
        fig.suptitle(title, fontsize=8)
        fig.tight_layout()
        try:
            fig.savefig(path, dpi=300)
        except OSError:                                         # the file is open in a viewer (Windows lock)
            fig.savefig(path.with_name(path.stem + "_new.png"), dpi=300)
        plt.close(fig)


def main():
    import tifffile
    from hydrosim.reference import noise_model
    from hydrosim.recon import data, pipeline as PP
    from hydrosim.recon.renderer import Noise
    from scripts.reconstruction import renderer_calibration_auto as RA
    OUT.mkdir(parents=True, exist_ok=True)
    CACHE.mkdir(exist_ok=True)
    full, meta = PP.load_image(C.RECON_ORIGINAL)
    cl = C.RECON_BATCH_OUT / Path(C.RECON_ORIGINAL).stem / "cache" / "centrelines.pkl"
    raw = [np.asarray(v, float) for v in pickle.load(open(cl, "rb"))]
    RA.log = log                                               # the linking logs here, not into the log of the crop run
    linked = cached("linked_lines" + RA.LINK_TAG, lambda: RA.linked_lines(
        raw, image=full if C.RECON_AUTO_BRIDGE_BRIGHT else None, max_nm=C.RECON_AUTO_BRIDGE_MAX_NM))
    f = C.RECON_IMG_BIN
    crop_win = {}
    for idx, p in data.crop_files().items():
        x0, y0 = C.RECON_CROP_ORIGIN[idx]
        h, w = tifffile.imread(p).shape
        crop_win[idx] = (y0 // f, (y0 + h) // f, x0 // f, (x0 + w) // f)
    image = bin_image(full, f)
    PP.set_pixel_size(meta["pixel_nm"] * f)                    # from here on all pixel lengths belong to the binned image
    a, b = noise_model(image)
    noise = Noise(a, b, floor=max(0.1 * (a + b * float(np.median(image))), 1.0))
    sets = {"unlinked": [(v + 0.5) / f - 0.5 for v in raw], "linked": [(np.asarray(v, float) + 0.5) / f - 0.5 for v in linked]}
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    log(f"renderer calibration on the whole image {Path(C.RECON_ORIGINAL).name}, binned {f} x {f} ({image.shape[1]} x {image.shape[0]} px, "
        f"pixel {C.RECON_PIXEL_NM:.2f} nm), law {LAW}, k fixed, noise var = {a:.0f} + {b:.1f} I, device {dev}")
    fits, res = {}, {}
    for name, lines in list(sets.items()):
        if name == "linked" and not C.RECON_AUTO_LINK:
            continue
        log(f"  {name}:")
        fits[name] = cached(f"final_{name}{TAG}", lambda: calibrate(image, noise, lines))
        res[name], sim = evaluate(image, noise, lines, fits[name], crop_win)
        figure(image, sim, noise, f"{name}: chi2/px {res[name]['chi2_px']:.2f}", OUT / f"image_{name}.png")
    if not C.RECON_AUTO_LINK:                                 # decided by user, 2026-11-13: only the unlinked lines calibrate the renderer
        sets.pop("linked")
        res.pop("linked", None)
    for name, other in ((("unlinked", "linked"), ("linked", "unlinked")) if C.RECON_AUTO_LINK else ()):   # effect of the lines alone
        log(f"  {name} with the renderer of {other}:")
        st = cached(f"cross_{name}_with_{other}{TAG}", lambda: depths_only(image, noise, sets[name], fits[other]["gu"]))
        res[f"{name}_renderer_of_{other}"], _ = evaluate(image, noise, sets[name], st, crop_win)
    for name, r in res.items():
        log(f"  {name}: {r['n_rods']} rods (median {r['length_median_nm']:.0f} nm, {r['n_70nm']} >= {C.FIBRE_MIN_NM:g} nm); chi2/px image "
            f"{r['chi2_px']:.2f}, crops " + " / ".join(f"{k}: {v:.2f}" for k, v in r["chi2_windows"].items())
            + f"; A0 at the top {r['A0_at_top']:.0f} counts, sigma0 {r['sigma0']:.2f} nm; depth 10/50/90 % "
            + " / ".join(f"{v:.0f}" for v in r["depth_q10_q50_q90_nm"]) + f" nm; background median {r['background_median']:.0f}")
    (OUT / "calibration.json").write_text(json.dumps(
        {"law": LAW, "bin": f, "pixel_nm": C.RECON_PIXEL_NM, "results": res, "history": {k: v["history"] for k, v in fits.items()}},
        indent=1, default=float), encoding="utf-8")
    log(f"done -> {OUT}")


if __name__ == "__main__":
    main()
