"""
HyPoPy with the threshold rule derived from the user's own thresholds (2026-10-13, config THRESH_USER_THRESHOLDS,
THRESH_STRICT_RADIUS_NM, THRESH_LOOSE_*): the 7 measured 20 mg/mL BSE images and the synthetic image of the calibrated
network (block, reconstructed and true axes), plus HyPoPy at the user's thresholds themselves for comparison.
Runs from the file; output CUBE_CAL_OUT/block_D<D>/hypopy_user_rule.json.
"""

# Workflow: 3D pore geometry and HyPoPy threshold analysis.
# Run from file: scripts/pores/threshold_user_rule.py (no command-line arguments).
# Model parameters and result/cache locations remain in hydrosim.config.
from __future__ import annotations

import os
import pandas as pd
import json
import pickle
import sys
import warnings
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from hydrosim import config as C  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
warnings.filterwarnings("ignore")
KEYS = ("low", "high", "iou_lose", "iou_restriktiv", "Porenanteil_lose", "Porenanteil_restriktiv", "lt_mean_lose_nm",
        "lt_mean_restriktiv_nm", "edm_lose_nm", "edm_restriktiv_nm", "rule_pore_fraction_lose", "rule_pore_fraction_restriktiv")


def d_vis(s):
    return s["visible_depth_nm"] * C.RECON_FIBRIL_THICKNESS_NM / (s.get("thickness_assumed_nm") or s["thickness_nm"])


def main():
    from hydrosim import hypopy_bridge as hb
    from hydrosim.recon import pipeline
    from hydrosim.recon.report_batch import rod_depth_lines
    from hydrosim.segmentation import hypopy_by_user_rule
    D = f"D{C.SEM_VISIBLE_DEPTH_NM:g}"
    blk = C.CUBE_CAL_OUT / f"block_{D}"
    point = next(f.parent for f in blk.glob("*/result.json")
                 if abs(json.loads(f.read_text(encoding="utf-8"))["phi_target"] - C.CUBE_PHI) < 1e-9)
    m = json.loads((C.RECON_BATCH_OUT / "network_statistics_20mg.json").read_text(encoding="utf-8"))
    names = [k for k, v in m.items() if v["signal"] == "BSE" and v["pixel_nm"] < 1]
    out = {}
    syn = np.load(point / "synthetic_sem.npy")
    rl, s = rod_depth_lines(point / "reconstruction")
    truth = pickle.load(open(point / "reconstruction" / "truth.pkl", "rb"))["truth"]
    images = [("synthetic_block_phi0.115", syn, s["pixel_nm"], [(v, d) for v, d, _ in rl], d_vis(s), "rec"),
              ("synthetic_block_phi0.115_truthaxes", syn, s["pixel_nm"], [(t["xy_px"], t["depth"]) for t in truth],
               C.SEM_VISIBLE_DEPTH_NM, "truth")]
    for n in names:
        img, _ = pipeline.load_image(C.RECON_BATCH_IN / f"{n}.tif")
        rl, s = rod_depth_lines(C.RECON_BATCH_OUT / n)
        images.append((n, img, s["pixel_nm"], [(v, d) for v, d, _ in rl], d_vis(s), "rec"))
    for name, img, px, lines, Dv, kind in images:
        h = hypopy_by_user_rule(img, lines, px, Dv)
        row = {k: h[k] for k in KEYS}
        row.update({"axes": kind, "D_vis_nm": Dv, "pixel_nm": px})
        key = name.replace("_truthaxes", "")
        if key in C.THRESH_USER_THRESHOLDS and kind == "rec":
            lo, st = C.THRESH_USER_THRESHOLDS[key]
            u = hb.hypopy_metrics(img, lo, st, px / 1000.0, shapes=False)
            row["user"] = {k: u[k] for k in ("low", "high", "Porenanteil_lose", "Porenanteil_restriktiv",
                                              "lt_mean_lose_nm", "lt_mean_restriktiv_nm")}
        out[name] = row
        print(f"{name}: rule thresholds loose {row['low']:.0f} / restrictive {row['high']:.0f} (IoU {row['iou_lose']:.2f} / "
              f"{row['iou_restriktiv']:.2f}); LT {row['lt_mean_lose_nm']:.1f} / {row['lt_mean_restriktiv_nm']:.1f} nm; pore "
              f"{row['Porenanteil_lose']:.2f} / {row['Porenanteil_restriktiv']:.2f}"
              + (f" | user {row['user']['low']:.0f} / {row['user']['high']:.0f}: LT {row['user']['lt_mean_lose_nm']:.1f} / "
                 f"{row['user']['lt_mean_restriktiv_nm']:.1f} nm" if "user" in row else ""), flush=True)
    meas = [out[n] for n in names]
    summ = {k: [float(np.mean([r[k] for r in meas])), float(np.std([r[k] for r in meas], ddof=1))]
            for k in ("lt_mean_lose_nm", "lt_mean_restriktiv_nm", "Porenanteil_lose", "Porenanteil_restriktiv")}
    out["_measured_mean_sd"] = summ
    print("measured (7 images):", {k: [round(v[0], 3), round(v[1], 3)] for k, v in summ.items()})
    (blk / "hypopy_user_rule.json").write_text(json.dumps(out, indent=1, default=float), encoding="utf-8")
    print("✅", blk / "hypopy_user_rule.json")


def run_sensitivity():
    from hydrosim import hypopy_bridge as hb
    from hydrosim.recon import pipeline
    from hydrosim.recon.report_batch import rod_depth_lines
    from hydrosim.segmentation import calibrate_threshold, rule_mask
    m = json.loads((C.RECON_BATCH_OUT / "network_statistics_20mg.json").read_text(encoding="utf-8"))
    names = [k for k, v in m.items() if v["signal"] == "BSE" and v["pixel_nm"] < 1]
    rows = []
    for name in names:
        img, _ = pipeline.load_image(C.RECON_BATCH_IN / f"{name}.tif")
        rl, s = rod_depth_lines(C.RECON_BATCH_OUT / name)
        lines = [(v, d) for v, d, _ in rl]
        px = s["pixel_nm"]
        for depth in C.THRESH_FIRST_LAYER_SENSITIVITY_NM:
            mask = rule_mask(lines, img.shape, px, 0.5 * C.RECON_FIBRIL_THICKNESS_NM, depth)
            t, iou, _, _ = calibrate_threshold(img, mask)
            clean = hb.cleaned_mask(img, t)
            LT = hb.batch_unthresholded.lt
            lt_mean, lt_median = LT.summary(LT.local_thickness(clean), clean, px / 1000.0)
            row = {"image": name, "first_layer_nm": depth, "rule_pore_fraction": float(mask.mean()), "threshold": t,
                   "iou": iou, "Porenanteil": float(clean.mean()), "lt_mean_nm": lt_mean, "lt_median_nm": lt_median}
            rows.append(row)
            print(row, flush=True)
    df = pd.DataFrame(rows)
    C.CUBE_CAL_OUT.mkdir(parents=True, exist_ok=True)
    df.to_csv(C.CUBE_CAL_OUT / "threshold_first_layer_sensitivity.csv", index=False)
    print(df.groupby("first_layer_nm")[["rule_pore_fraction", "iou", "Porenanteil", "lt_mean_nm"]].agg(["mean", "std"]).round(3))

if __name__ == "__main__":
    {"user_rule": main, "sensitivity": run_sensitivity}[os.environ.get("HYDROSIM_THRESHOLD_WORKFLOW", "user_rule")]()
