"""
Methods figure 3.40 (sem_cpd_20mg_contours.png), made so far by HyPoPy/software/batch_crops.py dissertation_examples() (other
repository, not changed; left panel of sem_cpd_20mg_thresholds.png: preprocessed CPD image of the 20 mg/mL gel with the pore outlines
at the loose (yellow) and restrictive (blue) threshold, 50 nm scale bar on a grey box). Change requested by the user (2026-12-17):
"nur Umrisse, in den Farben aus dem Data Chapter". Printed size (user's size table of chapter 3): 0.75\\linewidth, 9.8 x 6.7 cm; the
cutout of the original is 1.42:1, so the image is 9.75 x 6.87 cm (Claude, listed in the report).

Implemented: one PNG (600 dpi), the image fills the figure, only the pore outlines (no filled overlay, no threshold schematic), colours of
the data chapter (figure 4.21, abb_sem3_porenerkennung_einzeln.py): COLOR_LOOSE "greenyellow" for the loose threshold, COLOR_STRICT
"orangered" for the restrictive threshold, contour lines CONTOUR_LW 0.6 pt (as 4.21; the original drew pixel outlines of width/400 px).
Scale bar as the figures of the data chapter (_dez.scalebar_box: white bar 3 pt, length in white 8 pt, black box), length 50 nm as
the original (user, 2026-10-14).

Data exactly as the original and figure 4.21: image and thresholds of the HyPoPy run C.GD_HYPOPY_RUN (= HyPoPy DISSERTATION_RUN),
HyPoPy's preprocessed image (batch_unthresholded.prepare_processed) and cleaned pore masks (abb_sem3_porenerkennung.masks(), pore_mask
at row "low" and "high"); cutout of the original: central third of the width, height = width / 1.42, centred; display percentiles 1-99
of the cutout (as the original). SEM TIFF read-only.

Output Materials and Methods/SEM: sem_cpd_20mg_contours.png, sem_cpd_20mg_contours_daten.csv, sem_cpd_20mg_contours_caption.txt.

Run from file: scripts/auswertung_dez/meth_sem_konturen.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.colors import to_hex  # noqa: E402

import _dez as Z  # noqa: E402
from abb_sem3_porenerkennung import masks  # noqa: E402  (scripts/grafiken_data)
from abb_sem3_porenerkennung_einzeln import COLOR_LOOSE, COLOR_STRICT, CONTOUR_LW  # noqa: E402  (colours of figure 4.21)

STEM = "sem_cpd_20mg_contours"
WIDTH_KEY = "0.75"                 # user's size table of chapter 3, 2026-12-17
SCALE_BAR_NM = 50.0                # as the original (HyPoPy batch_crops.SCALEBAR_NM, user 2026-10-14)
CUTOUT_RATIO = 1.42                # as the original (HyPoPy batch_crops.CUTOUT_RATIO)
LO_HI = (1.0, 99.0)                # display percentiles of the original


def main():
    from hydrosim import hypopy_bridge as hb
    print("Methods figure 3.40: pore outlines")
    raw, px, M, row, path = masks()
    processed = hb.batch_unthresholded.prepare_processed(path, row)
    if processed.shape != raw.shape or M["lose"].shape != raw.shape:
        raise ValueError(f"{path.name}: processed {processed.shape}, mask {M['lose'].shape} and image {raw.shape} differ")
    h, w = processed.shape
    cw = w // 3
    ch = int(round(cw / CUTOUT_RATIO))
    y0, x0 = (h - ch) // 2, (w - cw) // 2
    sl = (slice(y0, y0 + ch), slice(x0, x0 + cw))
    img, ml, ms = processed[sl].astype(float), M["lose"][sl], M["restriktiv"][sl]

    def draw(ax):
        for m, col in ((ml, COLOR_LOOSE), (ms, COLOR_STRICT)):
            ax.contour(m.astype(float), levels=[0.5], colors=[col], linewidths=CONTOUR_LW)

    out = Z.folder_methods("SEM")
    lo, hi, bar = Z.image_figure(img, px, SCALE_BAR_NM, out / STEM, WIDTH_KEY, ratio=cw / ch, lo_hi=LO_HI, draw=draw)
    Z.write_data(pd.DataFrame([{"png": f"{STEM}.png", "image": str(path), "pixel_nm": px, "cutout_px": f"x {x0}-{x0 + cw}, y {y0}-{y0 + ch}",
                                "cutout_nm": f"{cw * px:.0f} x {ch * px:.0f}", "display_percentiles": f"{LO_HI[0]:g}-{LO_HI[1]:g}",
                                "loose_threshold": row["low"], "restrictive_threshold": row["high"],
                                "color_loose": f"{COLOR_LOOSE} {to_hex(COLOR_LOOSE)}", "color_restrictive": f"{COLOR_STRICT} {to_hex(COLOR_STRICT)}",
                                "contour_lw_pt": CONTOUR_LW, "scale_bar_nm": bar["scale_bar_nm"],
                                "pore_fraction_loose": float(ml.mean()), "pore_fraction_restrictive": float(ms.mean())}]),
                 out / f"{STEM}_daten")
    Z.write_caption(out / STEM, "Pore outlines in the CPD image of the 20 mg/mL gel", [
        f"Image {path.name}, preprocessed by HyPoPy, pixel {px:.3g} nm; central cutout {cw * px:.0f} x {ch * px:.0f} nm; scale bar "
        f"{bar['scale_bar_nm']:g} nm.",
        f"Outlines of the detected pores: green-yellow at the loose threshold ({row['low']:g}), orange-red at the restrictive threshold "
        f"({row['high']:g}); masks of HyPoPy run {Path(str(Z.C.GD_HYPOPY_RUN)).name}. Pore fraction of the cutout: loose {ml.mean():.3f}, "
        f"restrictive {ms.mean():.3f}.",
    ])
    print(f"  cutout {cw} x {ch} px, {cw * px:.0f} x {ch * px:.0f} nm; pore fraction loose {ml.mean():.3f}, restrictive {ms.mean():.3f}")


if __name__ == "__main__":
    main()
