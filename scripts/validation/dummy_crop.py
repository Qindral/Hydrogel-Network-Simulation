"""
Dummy example: the whole reconstruction chain on one small real crop (user, 2026-11-11, DUMMY_CROP = "erster Test"/
20mg_50nm_350kx_012.tif, 168 x 135 px, 0.77 nm/px, 17 hand-drawn fibrils).

The crop (pixels of the original at the matched position) runs through recon/pipeline.run_array - the same function as every batch
image - twice:
  auto   centre lines found automatically (recon/centerlines.extract) on the crop,
  hand   the user's polylines as centre lines (written into the pipeline cache before the run),
  snap   the user's polylines moved onto the ridge centre (recon/centerlines.refine, the sub-pixel step of the automatic lines:
         densified, smoothed, every vertex shifted across the line to the brightness peak, at most RECON_FULL_MAX_SHIFT_PX),
so that the line finding and the renderer / depth fit can be judged separately. The noise model is taken from the whole original
(a crop is too small for it) and written into both caches. The steps are then shown one by one: measured crop, ridge strength and
ridge mask, skeleton, automatic vs hand lines, simulated image, residual, depth along the lines, X crossings with the depth
difference. The depth scale needs >= 20 X crossings (pipeline); with fewer, depths stay in the internal fit frame (D_fit).
Output OUTPUT_ROOT/dummy_crop/: auto/, hand/ (pipeline layout), steps.png, dummy_crop.json.
"""

# Workflow: Reconstruction diagnostics and synthetic validation.
# Run from file: scripts/validation/dummy_crop.py (no command-line arguments).
# Model parameters and result/cache locations remain in hydrosim.config.
from __future__ import annotations

import json
import pickle
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from hydrosim import config as C  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
OUT = C.OUTPUT_ROOT / "dummy_crop"


def load():
    import tifffile
    from hydrosim.recon import data, pipeline as PP
    from scripts.validation.detection_vs_manual import locate
    name = re.sub(r"-\d+$", "", C.DUMMY_CROP.stem)
    image, meta = PP.load_image(C.SEM_DATA_ROOT / f"{name}.tif")
    raw = tifffile.imread(C.DUMMY_CROP).astype(float)
    x0, y0, ncc, same = locate(raw, image)
    if same < 1.0:
        raise ValueError(f"{C.DUMMY_CROP.name} is not a pixel-identical crop of {name} ({100 * same:.1f} % identical)")
    sub = image[y0:y0 + raw.shape[0], x0:x0 + raw.shape[1]].copy()
    hand = [xy for _, xy in data.read_polylines(C.DUMMY_CROP)]
    meta = dict(meta, shape=list(sub.shape), file=str(C.DUMMY_CROP), crop_origin_px=[x0, y0])
    return image, sub, meta, hand, name


def run_variant(tag, sub, meta, noise_ab, lines=None):
    from hydrosim.recon import pipeline as PP
    d = OUT / tag
    (d / "cache").mkdir(parents=True, exist_ok=True)
    pickle.dump(noise_ab, open(d / "cache" / "noise.pkl", "wb"))
    if lines is not None:
        pickle.dump([np.asarray(v, float) for v in lines], open(d / "cache" / "centrelines.pkl", "wb"))
    s = PP.run_array(sub, meta, d, log=lambda m: print(f"  [{tag}] {m}", flush=True), path=C.DUMMY_CROP)
    rods = json.loads((d / "rods.json").read_text(encoding="utf-8"))["rods"]
    cal = pickle.load(open(d / "cache" / "calibration.pkl", "rb"))
    ref = pickle.load(open(d / "cache" / "refit.pkl", "rb"))
    cl = pickle.load(open(d / "cache" / "centrelines.pkl", "rb"))
    return s, rods, cal, ref, cl


def crossings(tag, sub_shape, meta):
    """X crossings of the kept rods with their depths (fit frame)."""
    from hydrosim.recon import data, pipeline as PP, scale as SC
    d = OUT / tag
    PP.set_pixel_size(meta["pixel_nm"])
    cl = pickle.load(open(d / "cache" / "centrelines.pkl", "rb"))
    keep = pickle.load(open(d / "cache" / "calibration.pkl", "rb"))["keep"]
    ref = pickle.load(open(d / "cache" / "refit.pkl", "rb"))
    rods = [data.build_rod(0, k, np.asarray(v), tuple(sub_shape), C.RECON_PIXEL_NM, window_nm=C.RECON_FULL_ENTRY_NM)
            for k, v in enumerate(cl) if keep[k]]
    xs = SC.x_crossings(rods, ref["knots"])
    z_lines = [r.basis_line @ ref["knots"][k, :r.n_knots] for k, r in enumerate(rods)]
    return rods, z_lines, xs


def snap(hand, sub, meta):
    """Hand polylines moved onto the ridge centre (centerlines.refine with the pixel parameters of this image)."""
    from hydrosim.recon import centerlines as CL, pipeline as PP
    from hydrosim.recon.data import resample
    PP.set_pixel_size(meta["pixel_nm"])
    out = []
    for xy in hand:
        v = CL.refine(resample(np.asarray(xy, float), 1.0)[:, ::-1], sub)
        out.append(np.asarray(xy, float) if v is None else v)
    return out


def figure(sub, meta, noise, hand, res, path):
    import matplotlib.pyplot as plt
    from matplotlib.collections import LineCollection
    from hydrosim import plotting as PL
    from hydrosim.recon import centerlines as CL, pipeline as PP
    PP.set_pixel_size(meta["pixel_nm"])
    R, v = CL.ridge_strength(sub, normals=True)
    rn = CL.noise_ridge_level(noise, float(np.median(sub)))
    from skimage.filters import apply_hysteresis_threshold
    from skimage.morphology import skeletonize
    mask = apply_hysteresis_threshold(R, C.RECON_FULL_RIDGE_LOW * rn, C.RECON_FULL_RIDGE_HIGH * rn) & CL.ridge_core(R, v)
    lo, hi = np.percentile(sub, [0.5, 99.5])
    zmax = max(float(np.max(np.concatenate(r["z"]))) for r in res.values())
    with PL.style():
        tags = list(res)
        fig, axs = plt.subplots(1 + len(tags), 4, figsize=(PL.WIDTH["full"], PL.WIDTH["full"] * 0.21 * (1 + len(tags))))
        def img(ax, a, title, cmap="gray", vmin=lo, vmax=hi):
            ax.imshow(a, cmap=cmap, vmin=vmin, vmax=vmax, interpolation="nearest")
            ax.set_xticks([])
            ax.set_yticks([])
            ax.set_title(title, fontsize=6.5, pad=2)
        img(axs[0, 0], sub, "1 measured crop")
        img(axs[0, 1], R, "2 ridge strength", cmap="magma", vmin=0, vmax=np.percentile(R, 99.5))
        img(axs[0, 2], np.where(mask, 1.0, 0.0), "3 ridge mask (noise threshold)", cmap="gray_r", vmin=0, vmax=1)
        img(axs[0, 3], np.where(skeletonize(mask), 1.0, 0.0), "4 skeleton", cmap="gray_r", vmin=0, vmax=1)
        for row, tag in enumerate(tags, start=1):
            r = res[tag]
            img(axs[row, 0], sub, f"{tag}: {len(r['all'])} lines, {r['n_kept']} kept" + (" (hand magenta)" if tag == "auto" else ""))
            for k, xy in enumerate(r["all"]):
                axs[row, 0].plot(xy[:, 0], xy[:, 1], "-" if r["keep"][k] else ":", color="#00c8ff", lw=0.8)
            if tag != "hand":
                for xy in hand:
                    axs[row, 0].plot(xy[:, 0], xy[:, 1], "-", color="#da00bd", lw=0.5, alpha=0.7)
            img(axs[row, 1], r["sim"], f"{tag}: simulated, S {r['S']:.1f}")
            img(axs[row, 2], (sub - r["sim"]) / np.sqrt(noise.var(r["sim"])), f"{tag}: residual (±4 sd)", cmap="RdBu_r", vmin=-4, vmax=4)
            ax = axs[row, 3]
            img(ax, sub, f"{tag}: depth (fit frame), {len(r['xs'])} X crossings")
            segs, vals = [], []
            for rod, z in zip(r["rods"], r["z"]):
                idx = np.linspace(0, len(rod.line_px) - 1, len(z)).astype(int)
                p = rod.line_px[idx]
                segs += [p[i:i + 2] for i in range(len(p) - 1)]
                vals += list(0.5 * (z[1:] + z[:-1]))
            lc = LineCollection(segs, cmap="viridis", norm=plt.Normalize(0, zmax), linewidths=1.6)
            lc.set_array(np.asarray(vals))
            ax.add_collection(lc)
            for x in r["xs"]:
                ax.plot(*x["point_px"], "o", mfc="none", mec="#da00bd", ms=4, mew=0.7)
        for ax in axs[1:].ravel():
            ax.set_xlim(-0.5, sub.shape[1] - 0.5)
            ax.set_ylim(sub.shape[0] - 0.5, -0.5)
        fig.tight_layout(pad=0.3)
        fig.savefig(path, dpi=400)
        plt.close(fig)


def main():
    from hydrosim.reference import noise_model
    from hydrosim.recon.renderer import Noise
    OUT.mkdir(parents=True, exist_ok=True)
    image, sub, meta, hand, name = load()
    a, b = noise_model(image)
    noise = Noise(a, b, floor=max(0.1 * (a + b * float(np.median(sub))), 1.0))
    print(f"{C.DUMMY_CROP.name}: crop of {name} at {meta['crop_origin_px']}, {sub.shape[1]} x {sub.shape[0]} px, "
          f"{meta['pixel_nm']:.3f} nm/px, {len(hand)} hand lines", flush=True)
    res, out = {}, {"crop": str(C.DUMMY_CROP), "image": name, "origin_px": meta["crop_origin_px"], "pixel_nm": meta["pixel_nm"],
                    "shape": list(sub.shape), "n_hand": len(hand), "variants": {}}
    for tag, lines in (("auto", None), ("hand", hand), ("snap", snap(hand, sub, meta))):
        s, rods_json, cal, ref, cl = run_variant(tag, sub, meta, (a, b), lines)
        rods, z_lines, xs = crossings(tag, sub.shape, meta)
        res[tag] = {"all": [np.asarray(v) for v in cl], "keep": cal["keep"], "n_kept": int(np.sum(cal["keep"])), "sim": ref["sim"],
                    "S": s["S"], "rods": rods, "z": z_lines, "xs": xs}
        out["variants"][tag] = {"n_lines": len(cl), "n_kept": int(np.sum(cal["keep"])), "S": s["S"], "chi2_per_bin": s["chi2_per_bin"],
                                "ncc": s["ncc"], "renderer": s["renderer"], "fwhm_median_nm": s["fwhm_median_nm"],
                                "n_x_crossings": len(xs), "crossing_delta_fit": [abs(x["z"][0] - x["z"][1]) for x in xs],
                                "scale_c": s["scale_c"], "visible_depth_nm": s["visible_depth_nm"], "n_fibrils": s["n_fibrils"]}
        print(f"{tag}: {len(cl)} lines, {np.sum(cal['keep'])} kept, S {s['S']:.2f}, renderer A0 {s['renderer']['A0']:.0f}, "
              f"sigma0 {s['renderer']['sigma0']:.2f} nm, k {s['renderer']['k']:.3g}, FWHM {s['fwhm_median_nm']:.1f} nm, "
              f"{len(xs)} X crossings", flush=True)
    figure(sub, meta, noise, hand, res, OUT / "steps.png")
    (OUT / "dummy_crop.json").write_text(json.dumps(out, indent=1, default=float), encoding="utf-8")
    print("done", OUT, flush=True)


if __name__ == "__main__":
    main()
