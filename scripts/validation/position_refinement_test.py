"""
Position of the centre lines (user, 2026-11-11: "before changing the renderer we must improve the position of the rods - make
some improvements"): recon/position.fit_position (one lateral shift per rod, chosen by the fit of additive Gaussian strokes)
applied to the user's hand-drawn polylines and to the automatic centre lines, on every crop <image>[-n].tif of MANUAL_TEST_DIRS
(read-only). CPU only.

Per crop and line set (hand; automatic = cached centre lines of the batch / detection test, pieces inside the crop):
  chi2 per pixel of the stroke fit with the lines as they are and with the fitted shifts (both with their own best width),
  the shift of every rod (nm; rods shorter than POS_FIT_MIN_LENGTH_NM are not moved), the fitted apparent width.
Output OUTPUT_ROOT/position_test/: position.json, one overlay PNG per crop (lines as they are: magenta / cyan, shifted: yellow /
green). The pipeline (centerlines.extract, the depth fit) is not changed by this script.
"""

# Workflow: Reconstruction diagnostics and synthetic validation.
# Run from file: scripts/validation/position_refinement_test.py (no command-line arguments).
# Model parameters and result/cache locations remain in hydrosim.config.
from __future__ import annotations

import json
import pickle
import re
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from hydrosim import config as C  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
OUT = C.OUTPUT_ROOT / "position_test"


def cached_centrelines(name):
    """Automatic centre lines of a whole image from an existing cache (batch, then detection test); None if there is none."""
    for p in (C.RECON_BATCH_OUT / name / "cache" / "centrelines.pkl",
              C.OUTPUT_ROOT / "detection_test" / "recon" / name / "cache" / "centrelines.pkl",
              C.OUTPUT_ROOT / "detection_test" / "cache" / f"{name}_centrelines.pkl"):
        if p.exists():
            return [np.asarray(v, float) for v in pickle.load(open(p, "rb"))]
    return None


def clip_pieces(xy, shape, min_pts=8):
    """Runs of consecutive vertices of a polyline inside an image of `shape` (array coordinates of that image)."""
    h, w = shape
    ins = (xy[:, 0] >= 0) & (xy[:, 0] <= w - 1) & (xy[:, 1] >= 0) & (xy[:, 1] <= h - 1)
    edges = np.flatnonzero(np.diff(np.concatenate([[0], ins.astype(int), [0]])))
    return [xy[a:b] for a, b in zip(edges[::2], edges[1::2]) if b - a >= min_pts]


def summary(res):
    sh = res["shift_nm"][res["free"]]
    return {"n_lines": int(len(res["shift_nm"])), "n_moved": int(res["free"].sum()), "chi2_before": res["chi2_before"],
            "chi2_after": res["chi2_after"], "sigma_before_nm": res["sigma0_nm"], "sigma_after_nm": res["sigma_nm"],
            "shift_abs_median_nm": float(np.median(np.abs(sh))) if len(sh) else None,
            "shift_abs_max_nm": float(np.abs(sh).max()) if len(sh) else None, "shift_nm": [float(v) for v in res["shift_nm"]],
            "moved": [bool(v) for v in res["free"]]}


def figure(sub, sets, title, path):
    import matplotlib.pyplot as plt
    from hydrosim import plotting as PL
    h, w = sub.shape
    lo, hi = np.percentile(sub, [0.5, 99.5])
    with PL.style():
        fig, axs = plt.subplots(1, len(sets), figsize=(PL.WIDTH["full"], PL.WIDTH["full"] / len(sets) * h / w + 0.4), squeeze=False)
        for ax, (label, start, ref, c0, c1) in zip(axs[0], sets):
            ax.imshow(sub, cmap="gray", vmin=lo, vmax=hi)
            for q in start:
                ax.plot(q[:, 0], q[:, 1], "-", color=c0, lw=0.6)
            for q in ref:
                ax.plot(q[:, 0], q[:, 1], "-", color=c1, lw=0.8)
            ax.set_xlim(-0.5, w - 0.5)
            ax.set_ylim(h - 0.5, -0.5)
            ax.set_xticks([])
            ax.set_yticks([])
            ax.set_title(label, fontsize=7)
        fig.suptitle(title, fontsize=8)
        fig.tight_layout()
        fig.savefig(path, dpi=300)
        plt.close(fig)


def main():
    import tifffile
    from scipy import ndimage as ndi
    from skimage.feature import match_template
    from hydrosim.reference import noise_model
    from hydrosim.recon import data, pipeline as PP, position as PS
    from hydrosim.recon.renderer import Noise
    OUT.mkdir(parents=True, exist_ok=True)
    rows, images = [], {}
    t0 = time.time()
    for d in C.MANUAL_TEST_DIRS:
        for path in sorted(Path(d).glob("*.tif")):
            name = re.sub(r"-\d+$", "", path.stem)
            if name not in images:
                image, meta = PP.load_image(C.SEM_DATA_ROOT / f"{name}.tif")
                a, b = noise_model(image)
                images[name] = (image, meta["pixel_nm"], cached_centrelines(name),
                                Noise(a, b, floor=max(0.1 * (a + b * float(np.median(image))), 1.0)))
            image, px, auto, noise = images[name]
            PP.set_pixel_size(px)
            cr = tifffile.imread(path).astype(float)
            r = match_template(image, cr)
            y0, x0 = np.unravel_index(int(np.argmax(r)), r.shape)
            sub = image[y0:y0 + cr.shape[0], x0:x0 + cr.shape[1]]
            var = noise.var(ndi.gaussian_filter(sub, 2.0))
            row = {"crop": path.name, "folder": path.parent.name, "image": name, "pixel_nm": px,
                   "window_px": [int(x0), int(y0), cr.shape[1], cr.shape[0]]}
            hand = [xy for _, xy in data.read_polylines(path)]
            pieces = [q for v in (auto or []) for q in clip_pieces(data.resample(v - np.array([x0, y0]), 0.5), sub.shape)]
            sets, line = [], f"{path.parent.name}/{path.name} ({px:.2f} nm/px):"
            for key, lines, c0, c1 in (("hand", hand, "#da00bd", "#ffd400"), ("automatic", pieces, "#00c8ff", "#3cff3c")):
                if not lines:
                    continue
                t1 = time.time()
                res = PS.fit_position(sub, lines, var, px)
                row[key] = summary(res)
                s = row[key]
                sets.append((f"{key}: as is -> shifted", lines, res["lines"], c0, c1))
                line += (f" {key} {s['n_lines']} lines ({s['n_moved']} moved): chi2/px {s['chi2_before']:.2f} -> {s['chi2_after']:.2f}, "
                         f"|shift| median {s['shift_abs_median_nm'] or 0:.1f} / max {s['shift_abs_max_nm'] or 0:.1f} nm, "
                         f"width {s['sigma_before_nm']:.1f} -> {s['sigma_after_nm']:.1f} nm ({time.time() - t1:.0f} s);")
            rows.append(row)
            figure(sub, sets, f"{path.parent.name}/{path.name}", OUT / f"{path.stem}.png")
            print(line, flush=True)
    (OUT / "position.json").write_text(json.dumps({"parameters": {k: getattr(C, k) for k in dir(C) if k.startswith("POS_FIT_")},
                                                   "crops": rows}, indent=1, default=float), encoding="utf-8")
    print(f"done in {time.time() - t0:.0f} s -> {OUT}", flush=True)


if __name__ == "__main__":
    main()
