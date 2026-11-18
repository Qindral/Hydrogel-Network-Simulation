"""
Automatic centre lines against the user's hand-drawn polylines (user, 2026-11-11: "wie läuft der Test nun auf dem neuen Bild?
Wieviele Fasern werden gefunden").

For every crop <image>[-n].tif in MANUAL_TEST_DIRS (ImageJ overlay polylines, read-only): the original <image>.tif in SEM_DATA_ROOT,
the crop position in it (template matching, then the share of identical pixels), the automatic centre lines of the whole image
(recon/centerlines.extract with the pixel parameters of the batch, recon/pipeline.set_pixel_size) and, where the image has a batch
reconstruction, also the rods kept after the depth fit (calibration.pkl 'keep'; images without one are reconstructed here the same way, OUTPUT_ROOT/detection_test/recon). Inside the crop:
  hand fibrils (number, length), automatic lines touching the crop,
  recall = share of the hand-drawn length closer than DETECT_TOL_NM to an automatic line, found fibrils = hand fibrils with at
  least DETECT_FOUND_SHARE of their length covered, precision = share of the automatic length inside the crop closer than
  DETECT_TOL_NM to a hand line (meaningful only if every visible fibril of the crop is drawn), mean distance of the covered part.
Output OUTPUT_ROOT/detection_test/: detection.json, one overlay PNG per crop (hand magenta, automatic cyan, kept after the fit: solid).
"""

# Workflow: Reconstruction diagnostics and synthetic validation.
# Run from file: scripts/validation/detection_vs_manual.py (no command-line arguments).
# Model parameters and result/cache locations remain in hydrosim.config.
from __future__ import annotations

import json
import pickle
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from hydrosim import config as C  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
OUT = C.OUTPUT_ROOT / "detection_test"
RUN_PIPELINE = True        # images without a batch reconstruction: run recon/pipeline.run_image (GPU, ~10-20 min per image), so that
                           # the rods kept after the depth fit can be counted as well; False = centre lines only (seconds)


def crops():
    for d in C.MANUAL_TEST_DIRS:
        for p in sorted(Path(d).glob("*.tif")):
            yield p, re.sub(r"-\d+$", "", p.stem)


def locate(crop, image):
    from skimage.feature import match_template
    r = match_template(image, crop)
    y, x = np.unravel_index(int(np.argmax(r)), r.shape)
    same = float(np.mean(image[y:y + crop.shape[0], x:x + crop.shape[1]] == crop))
    return int(x), int(y), float(r.max()), same


def auto_lines(name, image, meta):
    """Automatic centre lines (x, y array coordinates) of the whole image and the 'kept' flags of the batch fit (None if no batch)."""
    from hydrosim.reference import noise_model
    from hydrosim.recon import centerlines as CL, pipeline as PP
    from hydrosim.recon.renderer import Noise
    PP.set_pixel_size(meta["pixel_nm"])
    bd = C.RECON_BATCH_OUT / name / "cache"
    if (bd / "centrelines.pkl").exists():
        cl = pickle.load(open(bd / "centrelines.pkl", "rb"))
        keep = pickle.load(open(bd / "calibration.pkl", "rb"))["keep"] if (bd / "calibration.pkl").exists() else None
        return [np.asarray(v, float) for v in cl], keep, "batch cache"
    if RUN_PIPELINE:                                   # whole reconstruction of the new image (as the batch), own folder
        rd = OUT / "recon" / name
        if not (rd / "summary.json").exists():
            PP.run_image(C.SEM_DATA_ROOT / f"{name}.tif", rd, log=lambda m: print(f"  [{name}] {m}", flush=True))
        cl = pickle.load(open(rd / "cache" / "centrelines.pkl", "rb"))
        keep = pickle.load(open(rd / "cache" / "calibration.pkl", "rb"))["keep"]
        return [np.asarray(v, float) for v in cl], keep, "pipeline run (detection_test/recon)"
    cache = OUT / "cache" / f"{name}_centrelines.pkl"
    if cache.exists():
        return pickle.load(open(cache, "rb")), None, "computed (no batch reconstruction)"
    a, b = noise_model(image)
    noise = Noise(a, b, floor=max(0.1 * (a + b * float(np.median(image))), 1.0))
    cl = CL.extract(image, noise, log=lambda m: print(m, flush=True))[0]
    cache.parent.mkdir(parents=True, exist_ok=True)
    pickle.dump(cl, open(cache, "wb"))
    return cl, None, "computed (no batch reconstruction)"


def clip_to(xy, x0, y0, w, h):
    """Pieces of a polyline inside the window (array coordinates), resampled at 0.5 px."""
    from hydrosim.recon.data import resample
    q = resample(np.asarray(xy, float), 0.5)
    ins = (q[:, 0] >= x0 - 0.5) & (q[:, 0] <= x0 + w - 0.5) & (q[:, 1] >= y0 - 0.5) & (q[:, 1] <= y0 + h - 0.5)
    return q[ins]


def evaluate(hand, auto, keep, win, px):
    from scipy.spatial import cKDTree
    x0, y0, w, h = win
    tol = C.DETECT_TOL_NM / px
    A = [clip_to(v, *win) for v in auto]
    touch = [k for k, a in enumerate(A) if len(a) >= 2]
    apts = np.vstack([A[k] for k in touch]) if touch else np.zeros((0, 2))
    hpts = np.vstack([resample_h for _, resample_h in hand]) if hand else np.zeros((0, 2))
    tA = cKDTree(apts) if len(apts) else None
    per = []
    for nm, q in hand:
        d = tA.query(q)[0] if tA is not None else np.full(len(q), np.inf)
        cov = d <= tol
        per.append({"name": nm, "length_nm": float(0.5 * len(q) * px), "covered": float(cov.mean()),
                    "mean_dist_nm": float(d[cov].mean() * px) if cov.any() else None})
    L = np.array([p["length_nm"] for p in per])
    cv = np.array([p["covered"] for p in per])
    res = {"n_hand": len(per), "hand_length_nm": float(L.sum()), "n_auto_touching": len(touch),
           "auto_length_nm": float(0.5 * len(apts) * px),
           "recall_length": float(np.sum(L * cv) / L.sum()) if len(L) else None,
           "n_found": int(np.sum(cv >= C.DETECT_FOUND_SHARE)),
           "mean_dist_nm": float(np.nanmean([p["mean_dist_nm"] for p in per if p["mean_dist_nm"] is not None])) if any(
               p["mean_dist_nm"] is not None for p in per) else None, "per_fibril": per}
    if len(apts) and len(hpts):
        d = cKDTree(hpts).query(apts)[0]
        res["precision_length"] = float(np.mean(d <= tol))
    if keep is not None:
        kt = [k for k in touch if keep[k]]
        res["n_auto_kept"] = len(kt)
        kp = np.vstack([A[k] for k in kt]) if kt else np.zeros((0, 2))
        tK = cKDTree(kp) if len(kp) else None
        covk = [float(np.mean(tK.query(q)[0] <= tol)) if tK is not None else 0.0 for _, q in hand]
        res["recall_length_kept"] = float(np.sum(L * np.array(covk)) / L.sum()) if len(L) else None
        res["n_found_kept"] = int(np.sum(np.array(covk) >= C.DETECT_FOUND_SHARE))
    return res, touch, A


def figure(img, hand, A, touch, keep, win, px, title, path):
    import matplotlib.pyplot as plt
    from hydrosim import plotting as PL
    x0, y0, w, h = win
    sub = img[y0:y0 + h, x0:x0 + w]
    lo, hi = np.percentile(sub, [0.5, 99.5])
    with PL.style():
        fig, axs = plt.subplots(1, 2, figsize=(PL.WIDTH["full"], PL.WIDTH["full"] / 2 * h / w + 0.4))
        for ax in axs:
            ax.imshow(sub, cmap="gray", vmin=lo, vmax=hi, extent=(x0 - 0.5, x0 + w - 0.5, y0 + h - 0.5, y0 - 0.5))
            ax.set_xticks([])
            ax.set_yticks([])
        for _, q in hand:
            axs[1].plot(q[:, 0], q[:, 1], ".", color="#da00bd", ms=1.2)
        for k in touch:
            ls = "-" if keep is None or keep[k] else ":"
            axs[1].plot(A[k][:, 0], A[k][:, 1], ls, color="#00c8ff", lw=1.0)
        axs[0].set_title("measured", fontsize=8)
        axs[1].set_title("hand (magenta) / automatic (cyan; dotted: removed by the fit)", fontsize=7)
        fig.suptitle(title, fontsize=8)
        fig.tight_layout()
        fig.savefig(path, dpi=300)
        plt.close(fig)


def main():
    from hydrosim.recon import data, pipeline as PP
    import tifffile
    OUT.mkdir(parents=True, exist_ok=True)
    rows, images = [], {}
    for path, name in crops():
        orig = C.SEM_DATA_ROOT / f"{name}.tif"
        if name not in images:
            image, meta = PP.load_image(orig)
            auto, keep, src = auto_lines(name, image, meta)
            images[name] = (image, meta, auto, keep, src)
        image, meta, auto, keep, src = images[name]
        px = meta["pixel_nm"]
        cr = tifffile.imread(path).astype(float)
        x0, y0, ncc, same = locate(cr, image)
        win = (x0, y0, cr.shape[1], cr.shape[0])
        hand = [(f"R{k}", data.resample(xy + np.array([x0, y0]), 0.5)) for k, xy in data.read_polylines(path)]
        res, touch, A = evaluate(hand, auto, keep, win, px)
        res.update({"crop": path.name, "folder": path.parent.name, "image": name, "pixel_nm": px, "window_px": list(win),
                    "size_nm": [win[2] * px, win[3] * px], "ncc": ncc, "identical_pixels": same, "auto_source": src})
        rows.append(res)
        figure(image, hand, A, touch, keep, win, px,
               f"{path.parent.name}/{path.name}: {res['n_found']} of {res['n_hand']} hand fibrils found, recall {100 * res['recall_length']:.0f} %",
               OUT / f"{path.stem}.png")
        kept = f", after fit {res['n_found_kept']} found / recall {100 * res['recall_length_kept']:.0f} %" if "n_found_kept" in res else ""
        print(f"{path.parent.name}/{path.name} ({name}, {px:.2f} nm/px, {win[2]}x{win[3]} px, identical {100 * same:.1f} %): "
              f"hand {res['n_hand']}, automatic lines {res['n_auto_touching']}, found {res['n_found']}, recall {100 * res['recall_length']:.0f} %, "
              f"precision {100 * res.get('precision_length', float('nan')):.0f} %, distance {res['mean_dist_nm'] or float('nan'):.1f} nm{kept}", flush=True)
    tot = {k: sum(r[k] for r in rows) for k in ("n_hand", "n_found")}
    tot["recall_length"] = float(sum(r["recall_length"] * r["hand_length_nm"] for r in rows) / sum(r["hand_length_nm"] for r in rows))
    (OUT / "detection.json").write_text(json.dumps({"tol_nm": C.DETECT_TOL_NM, "found_share": C.DETECT_FOUND_SHARE, "total": tot,
                                                    "crops": rows}, indent=1, default=float), encoding="utf-8")
    print(f"total: {tot['n_found']} of {tot['n_hand']} hand fibrils found, recall {100 * tot['recall_length']:.0f} % of the length", flush=True)


if __name__ == "__main__":
    main()
