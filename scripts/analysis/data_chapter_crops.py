"""
Crops for the data chapter (user, 2026-11-10, docs/task_data_chapter_expansion.md, second and third message): the user's square crops
(DATA_CHAPTER_CROPS) with the measured SEM image, the simulated (rendered) SEM image and the 3D model.

  demo     "DemonstrationsAusschnitt" 20mg_50nm_500kx_013-2.tif = crop 2 of iteration 1 (76 x 76 px, one hand-drawn polyline as ImageJ
           overlay), rendered with the final renderer of iteration 1 (RECON_OUT/cache/final_lin.pkl), depth profile of the rod
           (knots of crop_2.json)
  ladder   "Ausschnitt Ladder" and
  example  "Ausschnitt Example": crops of DATA_CHAPTER_IMAGE; their position in the original is found by template matching and must be
           pixel-identical (else the script stops). Measured image, simulated image of the whole-image reconstruction (Rekonstruktion_Batch,
           refit.pkl 'sim'), rods (x, y, depth in nm) and the X crossings inside the crop with their depth difference.
  ladder statistics: all X crossings of the 7 BSE images with their depth difference (fit frame and nm) and the depth-scale fit
           (scale.pkl: c, f, g, profile likelihood) of every image.
Everything is read from the reconstruction caches and the SEM files (read-only); output OUTPUT_ROOT/data_chapter/crops.npz + crops.json.
Figures: scripts/figures/figures_data_chapter.py.
"""

# Workflow: Cached reconstruction statistics and parameter comparisons.
# Run from file: scripts/analysis/data_chapter_crops.py (no command-line arguments).
# Model parameters and result/cache locations remain in hydrosim.config.
from __future__ import annotations

import json
import pickle
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "reconstruction"))  # script dependency
sys.path.insert(0, str(Path(__file__).resolve().parent))
from hydrosim import config as C  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
OUT = C.OUTPUT_ROOT / "data_chapter"
IMAGE = C.DATA_CHAPTER_IMAGE


def crop_hand_drawn():
    """Crop 2 of iteration 1 (the user's demonstration crop): measured, rendered, rod polyline (px) and depth along it (fit frame)."""
    from scripts.reconstruction import sem_rod_calibration_iter1 as IT
    import tifffile
    from hydrosim.recon import data, report as REP
    from hydrosim.recon.renderer import CropTensors, Noise
    original = data.original_image()
    noise = Noise(*pickle.load(open(C.RECON_OUT / "cache" / "noise.pkl", "rb")))
    train = [CropTensors(data.load_crop(c, original), noise) for c in C.RECON_TRAIN_CROPS]
    fin = pickle.load(open(C.RECON_OUT / "cache" / "final_lin.pkl", "rb"))
    fit = IT.rebuild(fin["state"], train)
    i = list(C.RECON_TRAIN_CROPS).index(2)
    ct = fit.cts[i]
    user = tifffile.imread(C.DATA_CHAPTER_CROPS["demo"]).astype(float)
    if not np.array_equal(user, ct.crop.image.astype(float)):
        raise ValueError(f"{C.DATA_CHAPTER_CROPS['demo'].name} is not crop 2 of iteration 1")
    sim = REP._sim(fit, i)
    js = json.loads((C.RECON_OUT / "crop_2.json").read_text(encoding="utf-8"))
    rods = []
    for r, e in zip(ct.crop.rods, js["rods"]):
        L = r.line_px
        s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]) * C.RECON_PIXEL_NM
        z = data.spline_basis(np.asarray(e["knots_s_nm"]), np.clip(s, 0, e["knots_s_nm"][-1])) @ np.asarray(e["knots_z_nm"])
        rods.append({"name": e["name"], "line_px": L, "z_fit": z, "vertices_px": r.vertices_px})
    return {"measured": ct.crop.image.astype(np.float32), "simulated": sim.astype(np.float32), "rods": rods,
            "pixel_nm": C.RECON_PIXEL_NM, "renderer": js["renderer"], "fit_depth_unit_nm": C.RECON_FIT_DEPTH_NM}


def batch_image(name):
    """Summary, refit, kept rods (Rod objects), depth lines (nm) and X crossings (fit frame and nm) of one batch image."""
    from hydrosim.recon import data, pipeline as PP, report_batch as RB, scale as SC
    d = C.RECON_BATCH_OUT / name
    s = json.loads((d / "summary.json").read_text(encoding="utf-8"))
    PP.set_pixel_size(s["pixel_nm"])
    cl = pickle.load(open(d / "cache" / "centrelines.pkl", "rb"))
    keep = pickle.load(open(d / "cache" / "calibration.pkl", "rb"))["keep"]
    ref = pickle.load(open(d / "cache" / "refit.pkl", "rb"))
    shape = tuple(s["shape"])
    rods = [data.build_rod(0, k, np.asarray(v), shape, C.RECON_PIXEL_NM, window_nm=C.RECON_FULL_ENTRY_NM)
            for k, v in enumerate(cl) if keep[k]]
    xs = SC.x_crossings(rods, ref["knots"])
    rl, _ = RB.rod_depth_lines(d)
    c = s["scale_c"]
    for x in xs:
        x["delta_fit"] = abs(x["z"][0] - x["z"][1])
        x["delta_nm"] = x["delta_fit"] * c
    return s, ref, rods, rl, xs


def locate(crop, image):
    """Position (x0, y0) of a pixel-identical crop in the image (normalised cross-correlation, then exact comparison)."""
    from skimage.feature import match_template
    r = match_template(image, crop)
    y, x = np.unravel_index(int(np.argmax(r)), r.shape)
    same = np.array_equal(image[y:y + crop.shape[0], x:x + crop.shape[1]], crop)
    return int(x), int(y), float(r.max()), bool(same)


def main():
    import tifffile
    from hydrosim.recon import pipeline as PP
    OUT.mkdir(parents=True, exist_ok=True)
    arrays, meta = {}, {}
    # demonstration crop: hand-drawn fibril
    h = crop_hand_drawn()
    arrays["hand_measured"], arrays["hand_simulated"] = h["measured"], h["simulated"]
    for k, r in enumerate(h["rods"]):
        arrays[f"hand_rod{k}_line_px"], arrays[f"hand_rod{k}_z_fit"] = r["line_px"], r["z_fit"]
        arrays[f"hand_rod{k}_vertices_px"] = r["vertices_px"]
    meta["hand"] = {"file": str(C.DATA_CHAPTER_CROPS["demo"]), "crop": 2, "n_rods": len(h["rods"]), "names": [r["name"] for r in h["rods"]],
                    "pixel_nm": h["pixel_nm"], "renderer": h["renderer"], "fit_depth_unit_nm": h["fit_depth_unit_nm"],
                    "origin_px": C.RECON_CROP_ORIGIN[2]}
    print(f"demonstration crop: {arrays['hand_measured'].shape}, rods {meta['hand']['names']}", flush=True)
    # ladder and example crops in the whole-image reconstruction
    s, ref, rods, rl, xs = batch_image(IMAGE)
    px = s["pixel_nm"]
    image, _ = PP.load_image(C.RECON_BATCH_IN / s["image"])
    if list(image.shape) != list(s["shape"]):
        raise ValueError(f"{s['image']}: shape {image.shape} differs from the reconstruction {s['shape']}")
    arrays["image"], arrays["sim"] = image.astype(np.float32), ref["sim"].astype(np.float32)
    for k, (v, dep, _) in enumerate(rl):
        arrays[f"rod{k}"] = np.column_stack([v * px, dep]).astype(np.float32)
    crops = {}
    for key in ("ladder", "example"):
        cr = tifffile.imread(C.DATA_CHAPTER_CROPS[key]).astype(float)
        x0, y0, ncc, same = locate(cr, image)
        if not same:
            raise ValueError(f"{C.DATA_CHAPTER_CROPS[key].name}: not a pixel-identical crop of {s['image']} (best NCC {ncc:.4f})")
        hh, ww = cr.shape
        inside = [x for x in xs if x0 <= x["point_px"][0] < x0 + ww and y0 <= x["point_px"][1] < y0 + hh]
        crops[key] = {"file": str(C.DATA_CHAPTER_CROPS[key]), "window_px": [x0, y0, ww, hh], "size_nm": [ww * px, hh * px], "ncc": ncc,
                      "n_crossings": len(inside)}
        print(f"{key}: {C.DATA_CHAPTER_CROPS[key].name} at ({x0}, {y0}), {ww} x {hh} px = {ww * px:.0f} x {hh * px:.0f} nm, "
              f"{len(inside)} X crossings, depth differences " + ", ".join(f"{x['delta_nm']:.1f}" for x in inside) + " nm", flush=True)
    meta["batch"] = {"image": s["image"], "name": IMAGE, "pixel_nm": px, "n_rods": len(rl), "scale_c": s["scale_c"],
                     "visible_depth_nm": s["visible_depth_nm"], "n_crossings": len(xs), "crops": crops,
                     "crossings": [{k: x[k] for k in ("rods", "point_px", "delta_fit", "delta_nm")} for x in xs],
                     "renderer": ref["g"], "S": s["S"], "ncc": s["ncc"]}
    # ladder statistics of all 7 BSE images
    lad = {}
    for name in C.EXPAND_IMAGES:
        ss, _, _, _, xx = batch_image(name) if name != IMAGE else (s, ref, rods, rl, xs)
        sc = pickle.load(open(C.RECON_BATCH_OUT / name / "cache" / "scale.pkl", "rb"))["user"]
        lad[name] = {"delta_fit": [x["delta_fit"] for x in xx], "c": sc["c"], "f": sc["f"], "g": sc["g"], "ci95": list(sc["ci95"]),
                     "profile_c": np.asarray(sc["profile"][0]).tolist(), "profile_nll": np.asarray(sc["profile"][1]).tolist(),
                     "visible_depth_nm": ss["visible_depth_nm"], "visible_depth_ci95_nm": ss["visible_depth_ci95_nm"],
                     "pixel_nm": ss["pixel_nm"], "n": len(xx), "sys_sd_nm": C.RECON_FULL_SYS_SD_NM}
        print(f"  ladder {name}: {len(xx)} crossings, c {sc['c']:.2f} ({sc['ci95'][0]:.2f}-{sc['ci95'][1]:.2f}), fused {sc['f']:.2f}, "
              f"D_vis {ss['visible_depth_nm']:.0f} nm", flush=True)
    meta["ladder"] = lad
    np.savez_compressed(OUT / "crops.npz", **arrays)
    (OUT / "crops.json").write_text(json.dumps(meta, indent=1, default=float), encoding="utf-8")
    print("done", OUT, flush=True)


if __name__ == "__main__":
    main()
