"""
Dissertation figure 4.18 (file abb_sem1_lyo_vs_cpd_detail.pdf of scripts/grafiken_data/abb_sem1_lyo_vs_cpd.py): the three SEM images
of the 20mg_50nm gel (A lyophilised, B critical point dried, C critical point dried detail). Changes requested by the user (2026-12-17,
list number 4.18): images separately, thicker scale bar, no text, white on black. Implemented: one image per file, no title, no panel
letter; scale bar of the figure rules (_dez.scalebar_box: white bar 3 pt, white length 8 pt above it, black box with 2 pt margin,
4 % / 5 % from the right / bottom edge, length 1, 2 or 5 x 10^n closest to 1/5 of the image width). The length of every scale bar is
written to the data table and the caption file.

Images, crop and contrast exactly as abb_sem1_lyo_vs_cpd.py (PANELS and PERCENTILES imported): read-only TIFFs, grey values without the
FEI data bar (HyPoPy batch_unthresholded.prepare), pixel size from the TIFF calibration (HyPoPy read_calibration), CPD images checked
against GD_MAX_PIXEL_NM, centred crop 1.42:1, contrast percentiles 0.5-99.8 %, lanczos. No pickle holds these images; they are read
from the TIFFs as in the original script.
Printed size (user, 2026-12-17): A and C half width (0.49 -> 6.37 cm), B a third (0.32 -> 4.16 cm); each image is created at that size.
Export (figure rules, user 2026-12-17): microscopy images as PNG at 600 dpi (the PDFs of the first version of 2026-12-17 were moved
to AUSWERTUNG_DEZ/SEM/_alt_pdf).

Output AUSWERTUNG_DEZ/SEM: abb_sem1_lyo_vs_cpd_detail_<A|B|C>.png (file names of the original figure for LaTeX, user 2026-12-17; the image
of each panel is in the data table), abb_sem1_lyo_vs_cpd_detail_daten.csv, abb_sem1_lyo_vs_cpd_detail_caption.txt.

Run from file: scripts/auswertung_dez/abb_sem1_einzelbilder.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pandas as pd  # noqa: E402

import _dez as Z  # noqa: E402
from abb_sem1_lyo_vs_cpd import PANELS, PERCENTILES, check_pixel_limit  # noqa: E402  (scripts/grafiken_data)

K = Z.K
PANEL_WIDTH = {"A": "half", "B": "third", "C": "half"}   # user, 2026-12-17: A and C half instead of a third; B unchanged


def out_folder():
    return Z.folder("SEM")


def main():
    print("SEM figure 4.18: single images")
    check_pixel_limit()
    rows = []
    for k, (title, rel, _) in enumerate(PANELS):
        p = "ABC"[k]
        img, px, path = K.sem_raw(rel)
        crop, _ = K.crop_ratio(img)
        name = f"abb_sem1_lyo_vs_cpd_detail_{p}"
        lo, hi, info = Z.image_figure(crop, px, None, out_folder() / name, PANEL_WIDTH[p], lo_hi=PERCENTILES)
        rows.append({"panel": p, "preparation": title, "file": str(path), "pixel_nm": px,
                     "crop_px": f"{crop.shape[1]} x {crop.shape[0]}",
                     "field_of_view_um": f"{crop.shape[1] * px / 1000:.2f} x {crop.shape[0] * px / 1000:.2f}",
                     "scale_bar": Z.scalebar_label(info["scale_bar_nm"]), "printed_width_cm": Z.WIDTH_CM[PANEL_WIDTH[p]],
                     "contrast": f"percentiles {PERCENTILES[0]}-{PERCENTILES[1]} % -> {lo:.0f}-{hi:.0f} counts", "png": f"{name}.png"})
    Z.write_data(pd.DataFrame(rows), out_folder() / "abb_sem1_lyo_vs_cpd_detail_daten")
    Z.write_caption(out_folder() / "abb_sem1_lyo_vs_cpd_detail", "SEM images of the 20 mg/mL gel: lyophilised and critical point dried", [
        f"{r['panel']} ({r['png']}): {r['preparation']}, {Path(r['file']).name}, pixel {r['pixel_nm']:.3g} nm, field of view "
        f"{r['field_of_view_um']} µm, scale bar {r['scale_bar']}." for r in rows])
    print(pd.DataFrame(rows)[["panel", "preparation", "pixel_nm", "field_of_view_um", "scale_bar"]].to_string(index=False))


if __name__ == "__main__":
    main()
