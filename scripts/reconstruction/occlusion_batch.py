"""
All 20 mg/mL CPT images rendered with the occlusion renderer, the volumetric 3D fibril network of each, and its pore size measured
with HyPoPy (user, 2026-12-02: "könntest du im Anschluss alle Bilder rendern? E:\\Daten Promotion Sicherung\\SEM Hydrogel\\
Quantitative Auswertung\\CPT; gib mir sowohl das dreidimensionale volumetrische Fibrillnetz aus als auch die Ergebnisse von der
Porengröße mit HyPoPy gemessen").

Images: OCC_BATCH_DIR, names starting with OCC_BATCH_PREFIX (only 20 mg/mL: user, 2026-10-13), .tif, not in obsolete/ and not the
derived files (_Excample, _Ladder). Read-only.
Per image (same settings as the 013 fit, config OCC_*):
  1 centre lines: the automatic lines of the batch run (cache/centrelines.pkl of the V1 batch, rods >= RECON_FULL_MIN_LENGTH_NM; read
    from the frozen Torch Simulation archive TORCH_SIM_ARCHIVE/Bilder/<image> when it holds the image, user 2026-12-10, else from
    the crossing fit of the image in NET_LADDER_OUT/<image> (images outside the archive, 2026-12-22), else RECON_BATCH_OUT/<image>),
    detector noise from its noise.pkl; missing -> extracted here with centerlines.extract (cached in the output folder);
  2 field: the central OCC_BATCH_FIELD_NM of the image (the size of image 013, so that every image gives the same physical field);
  3 I_max of the image: largest mean over OCC_BATCH_IMAX_AVG_NM of the smoothed image along the centre lines;
  4 rods joined (OCC_JOIN_*), knots every OCC_KNOT_SPACING_NM, s, rigid XY translation (<= OCC_SHIFT_MAX_NM) and background >= 0
    fitted (occlusion_full.fit_alpha, soft order OCC_BETAS, L-BFGS on ROD_DEVICE);
  5 depth from the observed brightness at the centre line with the Gaussian law of the Gauss Simulation (netzwerke.gauss_depth,
    C.NET_DEPTH_LAW; since 2026-12-21 D per image and bending penalty, netzwerke.depth_law, needs the V1 fit of the image; before 2026-12-10: z = a - lam ln s, OCC_Z_MAP), fitted with 2-6 points per
    line by its length (C.NET_DEPTH_KNOTS_BY_LENGTH_NM, netzwerke.knot_fit; user 2026-12-10: "je nach fibrillenlänge 2-6 punkte");
  6 volumetric network: tubes of radius OCC_TUBE_RADIUS_NM around the centre lines in the central pore window (RECON_PORES_WINDOW_NM,
    whole field height), distance field on a grid RECON_PORES_H_NM (pores3d.slab_field); solid voxels written as a TIFF stack.
    Only the rod parts inside the image field enter (outside it there is no image); slab depth = 99.5 % of z;
  7 pore size with HyPoPy: local thickness and HyPoPy EDM of geometric cross-sections (hypopy_bridge.cross_sections): x and y every
    CHAPTER_CUT_STEP_NM inside RECON_PORES_CORE_MARGIN_NM, z at OCC_BATCH_Z_CUTS of the slab depth; compared with the measured 2D
    HyPoPy values of the same image (REFERENCE_RUN/Zusammenfassung_unthresholded.csv, read-only).
Output: OCC_OUT / batch / <image> / (rendered.npy, rods.json, rods_z.json, netz_volumen.tif, hypopy_cuts.csv, summary.json,
        bild.png) and OCC_OUT / batch / (summary.csv, uebersicht.png/.pdf).

Gauss Simulation (user, 2026-12-10: V3 = "Gauss Simmulation", the standard reconstruction): the bell fitted to V1 (OCC_GLOCKE_*),
images NET_IMAGES (pixel size < 2 nm), output GAUSS_SIM_OUT; --alle takes all 20 mg/mL images. Cleaned up 2026-12-10 (user: only
Torch and Gauss rendering remain): the comparison profiles "alpha" and "v1" and the knot-spacing runs (--profile, --knot-nm) are in
obsolete/scripts/reconstruction/occlusion_batch_vor_aufraeumen_2026-12-10.py.

Run:  .venv\\Scripts\\python.exe scripts\\reconstruction\\occlusion_batch.py [--only NAME ...] [--pores-only] [--alle]
"""
from __future__ import annotations

import argparse
import csv
import json
import pickle
import sys
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import tifffile
import torch
from matplotlib.collections import LineCollection
from matplotlib.colors import LinearSegmentedColormap, Normalize
from mpl_toolkits.mplot3d.art3d import Line3DCollection
from scipy import ndimage as ndi
from scipy.spatial import cKDTree

from hydrosim import config as C
from hydrosim import hypopy_bridge as HB
from hydrosim import plotting as PL
from hydrosim.recon import netzwerke as NW
from hydrosim.recon import occlusion_full as OF
from hydrosim.recon import pipeline as PP
from hydrosim.recon import pores3d as P3

COLORS = ("#293B88", "#183B99", "#D98C3D", "#A6672D")       # the 4 colour values of the methods figures (user, 2026-12-01)
CMAP = LinearSegmentedColormap.from_list("blue_orange", list(zip(np.linspace(0, 1, 4), COLORS)))
OUT = Path(C.GAUSS_SIM_OUT)        # Gauss Simulation (V3, user 2026-12-10); before: OCC_OUT / "batch" (alpha profile, all 11 images)


def images(all_images=False):
    """20 mg/mL CPT images of OCC_BATCH_DIR; by default only NET_IMAGES (pixel size < 2 nm, user 2026-12-10)."""
    names = []
    for p in sorted(Path(C.OCC_BATCH_DIR).glob("*.tif")):
        if p.name.startswith(C.OCC_BATCH_PREFIX) and not any(x in p.stem for x in C.OCC_BATCH_EXCLUDE):
            names.append(p)
    return names if all_images else [p for p in names if p.stem in C.NET_IMAGES]


def centre_lines(path, img, px, log):
    """Automatic centre lines (px, full image) and detector noise (a, b) of an image."""
    from hydrosim.recon import centerlines as CL
    from hydrosim.reference import noise_model
    cache = Path(C.TORCH_SIM_ARCHIVE) / "Bilder" / path.stem / "cache"
    if not (cache / "centrelines.pkl").exists():                    # images outside the V1 archive: crossing fit of NET_LADDER_OUT
        cache = Path(C.NET_LADDER_OUT) / path.stem / "cache"        # (same recon/pipeline lines; 2026-12-22)
    if not (cache / "centrelines.pkl").exists():
        cache = Path(C.RECON_BATCH_OUT) / path.stem / "cache"
    if (cache / "centrelines.pkl").exists() and (cache / "noise.pkl").exists():
        raw = pickle.load(open(cache / "centrelines.pkl", "rb"))
        a, b = pickle.load(open(cache / "noise.pkl", "rb"))
        src = str(cache)
    else:
        own = OUT / path.stem / "centrelines.pkl"
        if own.exists():
            raw, (a, b) = pickle.load(open(own, "rb"))
        else:
            PP.set_pixel_size(px)
            a, b = noise_model(img)
            from hydrosim.recon.renderer import Noise
            raw, _ = CL.extract(img, Noise(a, b, floor=max(0.1 * (a + b * float(np.median(img))), 1.0)), log=log)
            own.parent.mkdir(parents=True, exist_ok=True)
            pickle.dump((raw, (a, b)), open(own, "wb"))
        src = "extracted here (centerlines.extract)"
    lines = [np.asarray(v, float) for v in raw
             if np.sum(np.hypot(*np.diff(np.asarray(v, float), axis=0).T)) * px >= C.RECON_FULL_MIN_LENGTH_NM]
    return lines, (float(a), float(b)), src


def crop_field(img, lines, px):
    """Central OCC_BATCH_FIELD_NM of the image; lines shifted into the crop, kept if any vertex lies within reach of it."""
    h, w = img.shape
    fw, fh = (min(int(round(C.OCC_BATCH_FIELD_NM[0] / px)), w), min(int(round(C.OCC_BATCH_FIELD_NM[1] / px)), h))
    x0, y0 = (w - fw) // 2, (h - fh) // 2
    sub = img[y0:y0 + fh, x0:x0 + fw]
    m = 20.0 / px
    keep = []
    for v in lines:
        q = v - np.array([x0, y0], float)
        if np.any((q[:, 0] > -m) & (q[:, 0] < fw + m) & (q[:, 1] > -m) & (q[:, 1] < fh + m)):
            keep.append(q)
    return sub, keep, (x0, y0)


def i_max_rule(img_s, lines, px):
    """Largest mean over 10 nm of the smoothed image along the centre lines (axis brightness of the brightest fibril)."""
    best = 0.0
    n = max(int(round(C.OCC_BATCH_IMAX_AVG_NM / 0.25)), 1)
    for v in lines:
        p = OF.resample(v, 0.25 / px)
        val = ndi.map_coordinates(img_s, [p[:, 1], p[:, 0]], order=1, mode="nearest")
        if len(val) >= n:
            best = max(best, float(np.max(np.convolve(val, np.ones(n) / n, mode="valid"))))
    return best


def fit_image(sub, lines, px, noise, dev, log):
    a_n, b_n = noise
    lines, groups, joins = OF.join_rods(lines, px, C.OCC_JOIN_GAP_NM, C.OCC_JOIN_ANGLE_DEG, C.OCC_JOIN_TANGENT_NM)
    lengths = [float(np.sum(np.hypot(*np.diff(np.asarray(v, float), axis=0).T)) * px) for v in lines]
    knots = [max(2, int(round(L / C.OCC_KNOT_SPACING_NM)) + 1) for L in lengths]
    # the bell fitted to V1 (user, 2026-12-10; scripts/grafiken_methoden/glocke_v1_angleichen.py)
    sc = OF.AlphaScene(sub.shape, lines, px, C.OCC_GLOCKE_SIGMA_LAW, C.OCC_GLOCKE_ONSET, C.OCC_GLOCKE_RAMP_NM, C.OCC_SAMPLE_NM,
                       C.RECON_KNOTS_BY_LENGTH_NM, C.OCC_BG_SPACING_NM, dev, shift_max_nm=C.OCC_SHIFT_MAX_NM, knots=knots)
    smooth = ndi.gaussian_filter(sub, 1.0)
    i_max = i_max_rule(smooth, lines, px)
    floor = max(0.1 * (a_n + b_n * float(np.median(sub))), 1.0)
    var = np.maximum(a_n + b_n * np.maximum(ndi.gaussian_filter(sub, 2.0), 0), floor)
    s0 = OF.s_init(sc, smooth, i_max)
    G0 = OF.bg_init(sc, sub)
    log(f"  {len(lines)} rods ({len(joins)} joins), {sc.K} knots, {sc.pix.numel()} entries, {sc.pair_e.numel()} pairs, "
        f"I_max {i_max:.0f}")
    s_k, G, hist, T = OF.fit_alpha(sc, sub, var, i_max, s0, G0, C.OCC_BETAS, C.OCC_MAX_ITER, log=log, fit_shift=True,
                                   bg_mode=C.OCC_BG_MODE, shift_mode=C.OCC_SHIFT_MODE)
    t = lambda a: torch.as_tensor(a, dtype=OF.DT, device=sc.device)
    with torch.no_grad():
        sim = sc.render_alpha(t(s_k), t(G), i_max, None, None, t(T)).cpu().numpy().reshape(sub.shape)
    rods = []
    for r in range(len(lines)):
        p, s = sc.samples[r]
        kn = np.linspace(0, sc.L[r], sc.nk[r])
        sel = np.r_[np.arange(0, len(s), 4), len(s) - 1]
        q = p[sel] + T[r][None, :] / px
        rods.append({"x_nm": q[:, 0] * px, "y_nm": q[:, 1] * px, "s": np.interp(s[sel], kn, s_k[sc.knot0[r]:sc.knot0[r] + sc.nk[r]])})
    res = (sub - sim) / np.sqrt(var)
    return {"sim": sim, "res": res, "rods": rods, "i_max": i_max, "n_joins": len(joins), "n_rods": len(lines), "K": sc.K,
            "chi2_per_pix": float(np.mean(res ** 2)), "hist": hist, "T": T,
            "bg_pct": np.percentile(G, [5, 50, 95]).tolist()}


def depth_lines(observed, rods, px, i_max, law):
    """3D centre lines in field nm with the depth law of the Gauss Simulation: brightness of the observed field image along every
    centre line (netzwerke.brightness_along, only the parts inside the field), z = netzwerke.gauss_depth with law = netzwerke.depth_law(image),
    fitted with 2-6 points per line by its length (C.NET_DEPTH_KNOTS_BY_LENGTH_NM, netzwerke.gauss_lines), exactly as netzwerke.gauss_network."""
    lines = NW.brightness_along(observed, [np.column_stack([r["x_nm"], r["y_nm"]]) for r in rods], px, i_max,
                                C.NET_EMP_DEPTH["smooth_nm"], C.NET_EMP_DEPTH["cross_nm"])
    return NW.gauss_lines(lines, law) if law["law"] == "gauss" else NW.depth_network(observed, lines, px, i_max, law)[0]


def order_fit(sub, R, px, noise, law, dev, log):
    """Second fit with real occlusion (user, 2026-12-21, all reconstructions; recon/order_scene.py): order of the rods from their 3D depth
    (depth_lines), brightness and background fitted again; replaces sim, res, chi2 and history of R, adds s_order per rod."""
    from hydrosim.recon import order_scene as OS
    xyz = depth_lines(sub, R["rods"], px, R["i_max"], law)
    H, W = sub.shape[0] * px, sub.shape[1] * px
    z_rods, k = [], 0
    for r in R["rods"]:
        q = np.column_stack([r["x_nm"], r["y_nm"]]).astype(float)
        n = len(NW._clip_lines([q], 0.0, W - px, 0.0, H - px, min_pts=4, step=0.5))      # the parts of this rod in xyz (brightness_along)
        if n:
            P = np.vstack(xyz[k:k + n])
            z_rods.append(P[cKDTree(P[:, :2]).query(q)[1], 2])
        else:
            z_rods.append(np.full(len(q), 1e4))                       # outside the field
        k += n
    if k != len(xyz):
        raise ValueError(f"{k} rod parts, {len(xyz)} depth lines")
    O = OS.render_ordered(sub, R["rods"], z_rods, px, noise, R["i_max"], dev, log)
    for r, s in zip(R["rods"], O["s"]):
        r["s_order"] = s
    log(f"  real occlusion: {O['regions']} overlap regions ({O['turned']} turned against a cycle), chi2/pixel {O['chi2_per_pix']:.2f} "
        f"(order by brightness {R['chi2_per_pix']:.2f})")
    return {**R, "chi2_per_pix_brightness_order": R["chi2_per_pix"], "chi2_per_pix": O["chi2_per_pix"], "sim": O["sim"], "res": O["res"],
            "hist": [*R["hist"], *O["hist"]], "xyz": xyz}


def pores(observed, rods, px, i_max, law, field_nm, out_dir, log):
    """Volumetric network in the central pore window and HyPoPy cross-sections (depth_lines)."""
    return pores_xyz(depth_lines(observed, rods, px, i_max, law), field_nm, out_dir, log)


def pores_xyz(xyz_field, field_nm, out_dir, log):
    """As pores, for centre lines already in 3D (field coordinates, nm), e.g. another depth law."""
    W, H = field_nm
    Lx, Ly = min(C.RECON_PORES_WINDOW_NM, W), min(C.RECON_PORES_WINDOW_NM, H)
    x0, y0 = 0.5 * (W - Lx), 0.5 * (H - Ly)
    xyz = [np.asarray(q, float) - np.array([x0, y0, 0.0]) for q in xyz_field]
    r_t = C.OCC_TUBE_RADIUS_NM
    inwin = [q for q in xyz if np.any((q[:, 0] > -2 * r_t) & (q[:, 0] < Lx + 2 * r_t) & (q[:, 1] > -2 * r_t) & (q[:, 1] < Ly + 2 * r_t))]
    zall = np.concatenate([q[:, 2] for q in inwin])
    D = float(np.percentile(zall, 99.5))
    h = C.RECON_PORES_H_NM
    F, zc = P3.slab_field(inwin, Lx, Ly, D, h, r_t)
    pad = -zc[0]
    solid = (F <= 0).astype(np.uint8)
    tifffile.imwrite(out_dir / "netz_volumen.tif", np.ascontiguousarray(solid.transpose(2, 1, 0) * 255),
                     imagej=True, resolution=(1.0 / h, 1.0 / h), metadata={"spacing": h, "unit": "nm", "axes": "ZYX"},
                     compression="zlib")
    m = C.RECON_PORES_CORE_MARGIN_NM
    step = C.CHAPTER_CUT_STEP_NM
    xs = np.arange(m, Lx - m + 1e-9, step)
    ys = np.arange(m, Ly - m + 1e-9, step)
    zs = [f * D + pad for f in C.OCC_BATCH_Z_CUTS]
    rows, ex = HB.cross_sections(F, h, positions=(xs, ys, zs), verbose=False)
    for rr in rows:
        if rr["axis"] == "z":
            rr["depth_nm"] = rr["position_nm"] - pad
    with open(out_dir / "hypopy_cuts.csv", "w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=sorted({k for rr in rows for k in rr}))
        wr.writeheader()
        wr.writerows(rows)
    agg = {}
    for ax in ("x", "y", "z", "all"):
        sel = [rr for rr in rows if ax == "all" or rr["axis"] == ax]
        agg[ax] = {k: float(np.nanmean([rr[k] for rr in sel])) for k in ("lt_mean_nm", "edm_nm", "pore_fraction")}
    log(f"  3D window {Lx:.0f} x {Ly:.0f} x {D:.0f} nm, solid {solid.mean():.3f}; HyPoPy cuts: LT {agg['all']['lt_mean_nm']:.1f} nm, "
        f"EDM {agg['all']['edm_nm']:.1f} nm (z cuts: LT {agg['z']['lt_mean_nm']:.1f}, EDM {agg['z']['edm_nm']:.1f} nm)")
    xyz_field = [q + np.array([x0, y0, 0.0]) for q in xyz]           # field coordinates for the figure
    return {"window_nm": [Lx, Ly, D], "solid_fraction": float(solid.mean()), "cuts": agg, "n_cuts": len(rows)}, ex, xyz_field


def measured_hypopy():
    f = Path(C.REFERENCE_RUN) / "Zusammenfassung_unthresholded.csv"
    out = {}
    with open(f, encoding="utf-8-sig") as fh:
        for r in csv.DictReader(fh):
            out[Path(r["file"]).stem] = r
    return out


def figure_image(name, sub, sim, res, xyz, ex, px, chi2, out):
    vmax = np.percentile(sub, 99.8)
    zall = np.concatenate([q[:, 2] for q in xyz])
    zlo, zhi = np.percentile(zall, [2, 98])
    norm = Normalize(zlo, zhi)
    zhi = float(np.max(zall))                                        # axis covers every rod part (no lines below the floor)
    cm = CMAP.reversed()
    segs3, cols = [], []
    for q in xyz:
        segs3 += [q[i:i + 2] * np.array([1, 1, -1]) for i in range(len(q) - 1)]
        cols += list(0.5 * (q[1:, 2] + q[:-1, 2]))
    h, w = sub.shape
    with PL.style():
        fig = plt.figure(figsize=(PL.WIDTH["full"], 4.4))
        axs = [fig.add_axes([0.01 + k * 0.33, 0.52, 0.31, 0.42]) for k in range(3)]
        for ax, (img, ttl, kw) in zip(axs, ((sub, "measured", dict(cmap="gray", vmin=0, vmax=vmax)),
                                            (sim, "rendered", dict(cmap="gray", vmin=0, vmax=vmax)),
                                            (res, rf"residual / sd, $\chi^2$/pixel {chi2:.2f}", dict(cmap="RdBu_r", vmin=-6, vmax=6)))):
            ax.imshow(img, interpolation="nearest", **kw)
            ax.set_title(ttl, fontsize=7)
            ax.set_axis_off()
        PL.scalebar(axs[0], 100 / px, "100 nm")
        d3 = fig.add_axes([0.0, 0.0, 0.62, 0.5], projection="3d")
        d3.add_collection3d(Line3DCollection(segs3, colors=cm(norm(cols)), linewidths=0.4))
        d3.set_xlim(0, w * px)
        d3.set_ylim(h * px, 0)
        d3.set_zlim(-zhi, 0)
        d3.set_box_aspect((w * px, h * px, 3 * zhi), zoom=0.85)
        d3.view_init(elev=20, azim=-60)
        d3.tick_params(labelsize=5, pad=-3)
        d3.set_zlabel("-z (nm), 3x", fontsize=6, labelpad=-6)
        e = fig.add_axes([0.66, 0.05, 0.3, 0.38])
        if "z" in ex:
            e.imshow(ex["z"].T, cmap="gray", origin="upper")
        e.set_title("HyPoPy cut at half depth (white = pore)", fontsize=6)
        e.set_axis_off()
        fig.suptitle(name, fontsize=8, y=0.995)
        fig.savefig(out.with_suffix(".pdf"))
        PL.save(fig, out)


def figure_overview(rows, out):
    names = [r["image"].replace("20mg_", "") for r in rows]
    x = np.arange(len(rows))
    with PL.style():
        fig, axs = plt.subplots(1, 3, figsize=(PL.WIDTH["full"], 2.8), constrained_layout=True)
        for ax, (key3, keym, ttl) in zip(axs[:2], (("lt3d_all", ("lt_mean_lose_nm", "lt_mean_restriktiv_nm"), "local thickness (nm)"),
                                                     ("edm3d_all", ("pore_diameter_value",), "HyPoPy EDM (nm)"))):
            ax.bar(x - 0.2, [r[key3] for r in rows], 0.4, color=COLORS[2], label="3D network (HyPoPy cuts)")
            for j, k in enumerate(keym):
                vals = [float(r[k]) if r.get(k) not in (None, "") else np.nan for r in rows]
                ax.plot(x + 0.2, vals, "o" if j == 0 else "s", color=COLORS[1] if j == 0 else "0.4", ms=3,
                        label=f"measured 2D ({k.replace('_nm', '').replace('lt_mean_', '').replace('_value', '')})")
            ax.set_xticks(x)
            ax.set_xticklabels(names, rotation=70, fontsize=5, ha="right", rotation_mode="anchor")
            ax.set_ylabel(ttl)
            ax.legend(fontsize=5, frameon=False)
        axs[2].bar(x, [r["chi2_per_pix"] for r in rows], color=COLORS[1])
        axs[2].set_xticks(x)
        axs[2].set_xticklabels(names, rotation=70, fontsize=5, ha="right", rotation_mode="anchor")
        axs[2].set_ylabel(r"$\chi^2$ / pixel")
        for ax, lab in zip(axs, "ABC"):
            PL.panel_label(ax, lab, x=-0.2, y=1.08)
        fig.savefig(out.with_suffix(".pdf"))
        PL.save(fig, out)


def main():
    ap = argparse.ArgumentParser(description="all 20 mg/mL CPT images: occlusion rendering, 3D network, HyPoPy pore size")
    ap.add_argument("--only", nargs="*", default=None, help="image names (stems) to run")
    ap.add_argument("--alle", action="store_true", help="all 20 mg/mL images, also those with pixel size >= 2 nm (not NET_IMAGES)")
    ap.add_argument("--pores-only", action="store_true",
                    help="keep the fit on disk (rods_z.json, rendered/observed.npy); redo 3D network, HyPoPy cuts and figures")
    ap.add_argument("--nur-verdeckung", action="store_true",
                    help="keep centre lines and i_max on disk; redo depth, fit with real occlusion, 3D network, HyPoPy cuts and figures")
    args = ap.parse_args()
    dev = C.ROD_DEVICE if torch.cuda.is_available() else "cpu"
    OUT.mkdir(parents=True, exist_ok=True)
    logf = open(OUT / "run_log.txt", "a", encoding="utf-8")

    def log(*a):
        msg = " ".join(str(x) for x in a)
        print(msg, flush=True)
        logf.write(msg + "\n")
        logf.flush()

    meas = measured_hypopy()
    paths = [p for p in images(args.alle) if args.only is None or p.stem in args.only]
    if args.only:                                                    # also images outside the default set (42 mg/mL)
        paths += [p for p in (Path(C.OCC_BATCH_DIR) / f"{n}.tif" for n in args.only) if p not in paths and p.exists()]
    log(f"== {time.strftime('%Y-%m-%d %H:%M')}: {len(paths)} images, device {dev}")
    rows = []
    for path in paths:
        t0 = time.time()
        log(f"{path.stem}")
        img, meta = PP.load_image(path)
        px = float(meta["pixel_nm"])
        od = OUT / path.stem
        od.mkdir(parents=True, exist_ok=True)
        if args.pores_only or args.nur_verdeckung:                                          # fit from disk; only 3D network, HyPoPy and figures again
            lines, noise, src = centre_lines(path, img.astype(float), px, log)
            sub = np.load(od / "observed.npy").astype(float)
            sim = np.load(od / "rendered.npy").astype(float)
            old = json.loads((od / "summary.json").read_text(encoding="utf-8"))
            a_n, b_n = noise
            floor = max(0.1 * (a_n + b_n * float(np.median(sub))), 1.0)
            var = np.maximum(a_n + b_n * np.maximum(ndi.gaussian_filter(sub, 2.0), 0), floor)
            rz = json.loads((od / "rods_z.json").read_text(encoding="utf-8"))
            R = {"sim": sim, "res": (sub - sim) / np.sqrt(var), "hist": old["fit_history"],
                 "rods": [{k: np.asarray(r[k], float) for k in ("x_nm", "y_nm", "s", "s_order") if k in r} for r in rz["rods"]],
                 **{k: old[k] for k in ("i_max", "n_joins", "n_rods", "chi2_per_pix")}, "K": old["n_knots"],
                 "bg_pct": [None, old["bg_p50"], None]}
            R["chi2_per_pix_brightness_order"] = old.get("chi2_per_pix_brightness_order")
            origin = rz["meta"]["field_origin_px"]
            log(f"  fit of {od / 'rods_z.json'}")
            if args.nur_verdeckung:
                if old.get("chi2_per_pix_brightness_order") is not None:      # already ordered: compare with the first fit again
                    R["chi2_per_pix"], R["hist"] = old["chi2_per_pix_brightness_order"], [h for h in R["hist"] if h["beta"] != 1.0]
                R = order_fit(sub, R, px, noise, NW.depth_law(path.stem), dev, log)
        else:
            lines, noise, src = centre_lines(path, img.astype(float), px, log)
            sub, lines, origin = crop_field(img.astype(float), lines, px)
            log(f"  px {px:.4f} nm, field {sub.shape[1] * px:.0f} x {sub.shape[0] * px:.0f} nm, {len(lines)} lines ({src})")
            R = order_fit(sub, fit_image(sub, lines, px, noise, dev, log), px, noise, NW.depth_law(path.stem), dev, log)
        if not args.pores_only:
            np.save(od / "rendered.npy", R["sim"].astype(np.float32))
            np.save(od / "observed.npy", sub.astype(np.float32))
            rods_out = [{"x_nm": np.round(r["x_nm"], 2).tolist(), "y_nm": np.round(r["y_nm"], 2).tolist(),
                         "s": np.round(r["s"], 4).tolist(), "s_order": np.round(r["s_order"], 4).tolist()} for r in R["rods"]]
            (od / "rods_z.json").write_text(json.dumps({"meta": {
                "image": path.stem, "pixel_nm": px, "field_origin_px": origin, "field_nm": [sub.shape[1] * px, sub.shape[0] * px],
                "z": "netzwerke.gauss_network (C.NET_DEPTH_LAW, from observed.npy)", "tube_radius_nm": C.OCC_TUBE_RADIUS_NM,
                "s": "first fit (order by brightness)", "s_order": "fit with real occlusion (rendered.npy)",
                "note": "rod parts outside 0..field_nm lie beyond the image; their s is not determined by data"},
                "rods": rods_out}), encoding="utf-8")
        field = (sub.shape[1] * px, sub.shape[0] * px)
        P, ex, xyz = (pores_xyz(R["xyz"], field, od, log) if "xyz" in R else
                      pores(sub, R["rods"], px, R["i_max"], NW.depth_law(path.stem), field, od, log))
        m = meas.get(path.stem, {})
        row = {"image": path.stem, "pixel_nm": px, "n_rods": R["n_rods"], "n_joins": R["n_joins"], "n_knots": R["K"],
               "i_max": R["i_max"], "chi2_per_pix": R["chi2_per_pix"], "chi2_per_pix_brightness_order": R["chi2_per_pix_brightness_order"], "bg_p50": R["bg_pct"][1],
               "window_x_nm": P["window_nm"][0], "window_y_nm": P["window_nm"][1], "slab_depth_nm": P["window_nm"][2],
               "solid_fraction": P["solid_fraction"],
               "lt3d_all": P["cuts"]["all"]["lt_mean_nm"], "edm3d_all": P["cuts"]["all"]["edm_nm"],
               "pore_fraction3d_all": P["cuts"]["all"]["pore_fraction"],
               "lt3d_z": P["cuts"]["z"]["lt_mean_nm"], "edm3d_z": P["cuts"]["z"]["edm_nm"], "pore_fraction3d_z": P["cuts"]["z"]["pore_fraction"],
               "lt3d_xy": 0.5 * (P["cuts"]["x"]["lt_mean_nm"] + P["cuts"]["y"]["lt_mean_nm"]),
               "edm3d_xy": 0.5 * (P["cuts"]["x"]["edm_nm"] + P["cuts"]["y"]["edm_nm"]),
               **{k: m.get(k) for k in ("Porenanteil_lose", "Porenanteil_restriktiv", "lt_mean_lose_nm", "lt_mean_restriktiv_nm",
                                        "pore_diameter_value")},
               "time_s": time.time() - t0}
        (od / "summary.json").write_text(json.dumps({**row, "fit_history": R["hist"], "pores": P}, indent=1), encoding="utf-8")
        figure_image(path.stem, sub, R["sim"], R["res"], xyz, ex, px, R["chi2_per_pix"], od / "bild.png")
        rows.append(row)
        log(f"  done in {time.time() - t0:.0f} s")
        del R
        torch.cuda.empty_cache()
    rows = [{k: v for k, v in json.loads(f.read_text(encoding="utf-8")).items() if k not in ("fit_history", "pores")}
            for f in sorted(OUT.glob("*/summary.json"))]          # every finished image, also from earlier runs
    if rows:
        with open(OUT / "summary.csv", "w", newline="", encoding="utf-8") as fh:
            wr = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
            wr.writeheader()
            wr.writerows(rows)
        figure_overview(rows, OUT / "uebersicht.png")
    log("finished")
    return 0


if __name__ == "__main__":
    sys.exit(main())
