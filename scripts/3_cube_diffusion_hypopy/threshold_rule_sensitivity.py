"""
Sensitivity of the loose HyPoPy threshold to the depth of the 'first fibril layer' (user rule 2026-10-12, read as
axis depth <= THRESH_FIRST_LAYER_DEPTH_NM): loose threshold and HyPoPy measures for every depth in
THRESH_FIRST_LAYER_SENSITIVITY_NM on the measured 20 mg BSE images (reconstructed axes). The restrictive
threshold does not depend on it. Runs from the file; output CUBE_CAL_OUT/threshold_first_layer_sensitivity.csv.
"""
from __future__ import annotations

import json
import sys
import warnings
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from hydrosim import config as C  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
warnings.filterwarnings("ignore")


def main():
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
    main()
