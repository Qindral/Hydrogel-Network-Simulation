"""
Dissertation figure 4.21 (file abb_sem3_porenerkennung.pdf of scripts/grafiken_data/abb_sem3_porenerkennung.py): CPD image of the 20 mg/mL gel with the
detected pores. Changes requested by the user (2026-12-17, list number 4.21): A and B separately, loose threshold green-yellow,
restrictive threshold orange-red, scale bars as in figure 4.18 (abb_sem1_einzelbilder.scalebar_box: thicker, white on black, length in
white 8 pt on the black box, user 2026-12-17). Printed size (user, 2026-12-17): A and B at 0.49 linewidth, C at 0.32 (text width
13.0 cm). Implemented: one PNG (600 dpi, figure rules of 2026-12-17; first version PDF, moved to SEM/_alt_pdf) per panel, no panel letters, no legend in the image (colours: COLOR_LOOSE for pores only at
the loose threshold, COLOR_STRICT for pores at both thresholds; written to the data table for the caption). Panel C (enlarged box of B)
is drawn separately as well with the new colours, because it shows the same masks; the box is outlined in B as before.

Masks, image, crop and zoom box exactly as abb_sem3_porenerkennung.py (masks(), overlay layout, ZOOM_PX, ZOOM_CENTER imported):
HyPoPy's cleaned pore masks (batch_unthresholded.prepare_processed + pore_mask) with the stored thresholds and preprocessing of
GD_HYPOPY_RUN, read-only TIFF; nothing is recomputed differently. Colour names (set by Claude, from the user's words): matplotlib
"greenyellow" (#ADFF2F) and "orangered" (#FF4500).

Output AUSWERTUNG_DEZ/SEM: abb_sem3_porenerkennung_<A|B|C>.png (A image, B pores, C crop; file names of the original figure for LaTeX,
user 2026-12-17), abb_sem3_porenerkennung_daten.csv, abb_sem3_porenerkennung_caption.txt.

Run from file: scripts/auswertung_dez/abb_sem3_porenerkennung_einzeln.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.colors import to_hex, to_rgba  # noqa: E402

import _dez as Z  # noqa: E402
from abb_sem1_einzelbilder import out_folder  # noqa: E402
from abb_sem3_porenerkennung import ZOOM_CENTER, ZOOM_PX, masks  # noqa: E402  (scripts/grafiken_data)

K, C, plt = Z.K, Z.C, Z.plt
image_figure, write_caption = Z.image_figure, Z.write_caption
COLOR_LOOSE = "greenyellow"      # user, 2026-12-17: "Lose grün-gelb"
COLOR_STRICT = "orangered"       # user, 2026-12-17: "Restrictive orange-rot"
ALPHA = 0.45                     # as abb_sem3_porenerkennung.overlay_rgba
SCALE_BAR_NM = {"A": None, "B": None, "C": None}   # user, 2026-12-17: scale bars as in 4.18 (nice_length of the field width)
CONTOUR_LW = 0.6                                     # set by Claude: one width in B and C (was 0.5 and 0.8)
PANEL_WIDTH = {"A": "half", "B": "half", "C": "third"}     # user, 2026-12-17: A and B half instead of a third; C unchanged


def overlay_rgba(m_lose, m_strict, alpha=ALPHA):
    rgba = np.zeros(m_lose.shape + (4,))
    rgba[m_lose & ~m_strict] = to_rgba(COLOR_LOOSE, alpha)
    rgba[m_strict] = to_rgba(COLOR_STRICT, alpha + 0.1)
    return rgba


def main():
    print("SEM figure 4.21: detected pores, single panels")
    raw, px, M, row, path = masks()
    crop, (y0, x0) = K.crop_ratio(raw)
    ml = M["lose"][y0:y0 + crop.shape[0], x0:x0 + crop.shape[1]]
    ms = M["restriktiv"][y0:y0 + crop.shape[0], x0:x0 + crop.shape[1]]
    h, w = crop.shape
    cy, cx = (h // 2, w // 2) if ZOOM_CENTER is None else ZOOM_CENTER
    zy0, zx0 = cy - ZOOM_PX[0] // 2, cx - ZOOM_PX[1] // 2
    zs = (slice(zy0, zy0 + ZOOM_PX[0]), slice(zx0, zx0 + ZOOM_PX[1]))
    out = out_folder()

    bars = {}
    bars["A"] = image_figure(crop, px, SCALE_BAR_NM["A"], out / "abb_sem3_porenerkennung_A", PANEL_WIDTH["A"])

    def draw_b(ax):
        ax.imshow(overlay_rgba(ml, ms), interpolation="nearest")
        for m, col in ((ml, COLOR_LOOSE), (ms, COLOR_STRICT)):
            ax.contour(m.astype(float), levels=[0.5], colors=[col], linewidths=CONTOUR_LW)
        ax.add_patch(plt.Rectangle((zx0 - 0.5, zy0 - 0.5), ZOOM_PX[1], ZOOM_PX[0], fill=False, ec="white", lw=1.0))

    bars["B"] = image_figure(crop, px, SCALE_BAR_NM["B"], out / "abb_sem3_porenerkennung_B", PANEL_WIDTH["B"], draw=draw_b)

    lo, hi = np.percentile(crop, (0.5, 99.8))
    zc = crop[zs]

    def draw_c(ax):
        ax.images[0].remove()
        ax.imshow(zc, cmap="gray", vmin=lo, vmax=hi, interpolation="nearest")   # contrast of the whole crop, as the original
        ax.imshow(overlay_rgba(ml[zs], ms[zs]), interpolation="nearest")
        for m, col in ((ml[zs], COLOR_LOOSE), (ms[zs], COLOR_STRICT)):
            ax.contour(m.astype(float), levels=[0.5], colors=[col], linewidths=CONTOUR_LW)

    bars["C"] = image_figure(zc, px, SCALE_BAR_NM["C"], out / "abb_sem3_porenerkennung_C", PANEL_WIDTH["C"], draw=draw_c)

    rows = [{"panel": p, "png": f, "scale_bar_nm": bars[p][2]["scale_bar_nm"], "image": str(path), "pixel_nm": px,
             "color_loose_only": f"{COLOR_LOOSE} {to_hex(COLOR_LOOSE)}", "color_both_thresholds": f"{COLOR_STRICT} {to_hex(COLOR_STRICT)}",
             "loose_threshold_counts": row["low"], "restrictive_threshold_counts": row["high"],
             "pore_fraction_loose_crop": float(ml.mean()), "pore_fraction_restrictive_crop": float(ms.mean())}
            for p, f in (("A", "abb_sem3_porenerkennung_A.png"), ("B", "abb_sem3_porenerkennung_B.png"),
                         ("C", "abb_sem3_porenerkennung_C.png"))]
    Z.write_data(pd.DataFrame(rows), out / "abb_sem3_porenerkennung_daten")
    write_caption(out / "abb_sem3_porenerkennung", "Pore detection in the CPD image of the 20 mg/mL gel", [
        f"Image {path.name}, pixel {px:.3g} nm, centred crop 1.42:1; masks of HyPoPy (cleaned pore masks of {C.GD_HYPOPY_RUN}).",
        f"A: SEM image, scale bar {bars['A'][2]['scale_bar_nm']:g} nm. B: the same image with the detected pores, scale bar "
        f"{bars['B'][2]['scale_bar_nm']:g} nm; white box = region of C. C: enlarged box of B, scale bar "
        f"{bars['C'][2]['scale_bar_nm']:g} nm.",
        f"Green-yellow: pore only at the loose threshold ({row['low']} counts); orange-red: pore also at the restrictive "
        f"threshold ({row['high']} counts). Pore fraction in the crop: loose {ml.mean():.3f}, restrictive {ms.mean():.3f}.",
    ])
    print(f"  pore fraction in the crop: loose {ml.mean():.3f}, restrictive {ms.mean():.3f}")


if __name__ == "__main__":
    main()
