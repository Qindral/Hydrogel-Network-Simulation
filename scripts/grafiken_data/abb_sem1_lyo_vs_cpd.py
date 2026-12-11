"""
SEM figure 1 (user, 2026-12-07): "Lyo- und CPD-SEM-Bild desselben Gels nebeneinander. Zeigt: Lyo zeigt Mikrometerporen, CPD ein
Nanofibrillennetzwerk; die Präparation bestimmt, was man sieht."

Images (read-only, 20mg_50nm gel): GD_LYO_IMAGE (lyophilised) and GD_CPD_IMAGE (critical point drying), as variant with a third panel
GD_CPD_ZOOM_IMAGE (CPD detail, single fibrils). Only CPD images with pixel size <= GD_MAX_PIXEL_NM (user, 2026-12-10: "keine
SEM-Bilder ... MPP von über 2 Nanometern"; the earlier 80kx_001 overview, 3.37 nm/px, is replaced, scale bar 200 nm instead of 1 µm); the
images are checked against the limit. Older single-panel files of other images are removed. Grey values without the FEI data bar
(HyPoPy prepare), pixel size from the TIFF calibration (HyPoPy read_calibration). Display: centred crop 1.42:1, contrast percentiles 0.5-99.8 %, no gamma, lanczos.
Output GD_OUT/01_SEM_Praeparation: abb_sem1_lyo_vs_cpd.pdf (full, 2 panels), abb_sem1_lyo_vs_cpd_detail.pdf (full, 3 panels),
single panels (half / third; all PDF, image raster 600 dpi) and abb_sem1_bilddaten.csv|pdf (image, pixel size, field of view, contrast).

Run from file: scripts/grafiken_data/abb_sem1_lyo_vs_cpd.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import _common as K  # noqa: E402

C, PL, plt = K.C, K.PL, K.plt
PANELS = [("Lyophilised", K.C.GD_LYO_IMAGE, 50000.0), ("Critical point dried", K.C.GD_CPD_IMAGE, 200.0),
          ("Critical point dried, detail", K.C.GD_CPD_ZOOM_IMAGE, 100.0)]
PERCENTILES = (0.5, 99.8)


def panel(ax, title, rel, bar_nm, label):
    img, px, path = K.sem_raw(rel)
    crop, _ = K.crop_ratio(img)
    lo, hi = K.show_gray(ax, crop, PERCENTILES)
    K.scalebar(ax, px, crop.shape, bar_nm)
    ax.set_title(title, fontsize=9, fontweight="semibold", pad=3)
    PL.panel_label(ax, label, color="white")
    return {"panel": label, "preparation": title, "file": str(path), "pixel_nm": px, "crop_px": f"{crop.shape[1]} x {crop.shape[0]}",
            "field_of_view_um": f"{crop.shape[1] * px / 1000:.2f} x {crop.shape[0] * px / 1000:.2f}",
            "scale_bar": f"{bar_nm / 1000:g} µm" if bar_nm >= 1000 else f"{bar_nm:g} nm",
            "contrast": f"percentiles {PERCENTILES[0]}-{PERCENTILES[1]} % -> {lo:.0f}-{hi:.0f} counts"}


def check_pixel_limit():
    for _, rel, _ in PANELS:
        if Path(rel).parts[0] == "CPT" and not K.cpd_pixel_ok(K.cpd_pixel_nm(Path(rel).name)):
            raise ValueError(f"{rel}: pixel size {K.cpd_pixel_nm(Path(rel).name):.3g} nm/px > GD_MAX_PIXEL_NM = {C.GD_MAX_PIXEL_NM:g}")


def figure(n, name):
    W = PL.WIDTH["full"]
    w = (W - 0.08 * (n + 1)) / n
    H = w / PL.RATIO + 0.3
    rows = []
    with PL.style():
        fig = plt.figure(figsize=(W, H))
        fig.set_layout_engine("none")
        for k in range(n):
            ax = fig.add_axes([(0.08 + k * (w + 0.08)) / W, 0.03 / H, w / W, (w / PL.RATIO) / H])
            rows.append(panel(ax, PANELS[k][0], PANELS[k][1], PANELS[k][2], "ABC"[k]))
        K.save_image(fig, K.folder("sem") / name)
    return rows


def single_panels():
    for k, (title, rel, bar) in enumerate(PANELS):
        kind = "half" if k < 2 else "third"
        W = PL.WIDTH[kind]
        with PL.style():
            fig = plt.figure(figsize=(W, W / PL.RATIO))
            fig.set_layout_engine("none")
            ax = fig.add_axes([0, 0, 1, 1])
            img, px, _ = K.sem_raw(rel)
            crop, _ = K.crop_ratio(img)
            K.show_gray(ax, crop, PERCENTILES)
            K.scalebar(ax, px, crop.shape, bar)
            K.save_image(fig, K.folder("sem") / f"abb_sem1_panel_{'ABC'[k]}_{Path(rel).stem}")


def main():
    print("SEM figure 1: Lyo vs CPD")
    check_pixel_limit()
    current = {f"abb_sem1_panel_{'ABC'[k]}_{Path(rel).stem}.pdf" for k, (_, rel, _) in enumerate(PANELS)}
    for old in K.folder("sem").glob("abb_sem1_panel_*.pdf"):
        if old.name not in current:
            old.unlink()
            print(f"  removed {old.name} (image no longer shown)")
    rows = figure(2, "abb_sem1_lyo_vs_cpd")
    rows3 = figure(3, "abb_sem1_lyo_vs_cpd_detail")
    single_panels()
    df = pd.DataFrame(rows3)
    K.write_data(df, K.folder("sem") / "abb_sem1_bilddaten", "SEM figure 1: images shown (Lyo vs CPD, 20mg_50nm gel)",
                 ["Grey values: HyPoPy batch_unthresholded.prepare (data bar removed); pixel size: HyPoPy read_calibration of the TIFF.",
                  "Crop: centred, width:height = 1.42; display without gamma, lanczos interpolation."])
    K.sidecar(K.folder("sem") / "abb_sem1_lyo_vs_cpd", {"panels": rows3, "two_panel_figure": [r["file"] for r in rows]})


if __name__ == "__main__":
    main()
