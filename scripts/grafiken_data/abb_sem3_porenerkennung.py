"""
SEM figure 3 (user, 2026-12-07): "CPD-Bild mit eingezeichneten erkannten Poren. Zeigt: dass die automatische Analyse jeden Porenpixel
erfasst."

Image GD_OVERLAY_IMAGE (CPD, 20 mg/mL; HyPoPy reference image of the manual thresholds) with its stored thresholds and preprocessing of
GD_HYPOPY_RUN. Pore masks = HyPoPy's cleaned masks (batch_unthresholded.prepare_processed + pore_mask), the masks every HyPoPy pore
size is computed on. The restrictive pores are a subset of the loose pores (lower grey-value threshold, dark pores).
Colours (HyPoPy convention, hydrosim/plotting.py): loose threshold yellow, restrictive threshold blue.
Panels: A image (grey values without preprocessing, crop 1.42:1), B every pore pixel filled (yellow: pore only at the loose threshold,
blue: pore at both thresholds) with the pore outlines, C enlarged box of B with nearest-neighbour pixels (one square = one pixel).
Output GD_OUT/01_SEM_Praeparation: abb_sem3_porenerkennung.pdf (full, image raster 600 dpi), abb_sem3_porenerkennung_daten.csv|pdf (pixel counts, pore
fractions, number of pores, thresholds), sidecar .json.

Run from file: scripts/grafiken_data/abb_sem3_porenerkennung.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.colors import to_rgba  # noqa: E402
from skimage.measure import label  # noqa: E402

import _common as K  # noqa: E402

C, PL, plt = K.C, K.PL, K.plt
ZOOM_PX = (96, 136)          # rows x cols of the enlarged box (ratio 1.42), PROPOSED
ZOOM_CENTER = None           # None = centre of the crop


def masks():
    from hydrosim import hypopy_bridge as hb
    summ = K.hypopy_summary()
    row = summ[summ["Bild"] == C.GD_OVERLAY_IMAGE].iloc[0]
    path = K.sem_path(row["Bild"])
    processed = hb.batch_unthresholded.prepare_processed(path, row)
    out = {t: hb.batch_unthresholded.pore_mask(processed, thr, bool(row["pores_bright"])) for t, thr in
           (("lose", row["low"]), ("restriktiv", row["high"]))}
    raw, px, _ = K.sem_raw(row["Bild"])
    return raw, px, out, row, path


def overlay_rgba(m_lose, m_strict, alpha=0.45):
    rgba = np.zeros(m_lose.shape + (4,))
    rgba[m_lose & ~m_strict] = to_rgba(PL.LOOSE_CONTOUR, alpha)
    rgba[m_strict] = to_rgba(PL.STRICT_CONTOUR, alpha + 0.1)
    return rgba


def main():
    print("SEM figure 3: detected pores")
    raw, px, M, row, path = masks()
    crop, (y0, x0) = K.crop_ratio(raw)
    ml = M["lose"][y0:y0 + crop.shape[0], x0:x0 + crop.shape[1]]
    ms = M["restriktiv"][y0:y0 + crop.shape[0], x0:x0 + crop.shape[1]]
    if not np.all(ml[ms]):
        print("  note: some restrictive pore pixels are not loose pore pixels")
    h, w = crop.shape
    cy, cx = (h // 2, w // 2) if ZOOM_CENTER is None else ZOOM_CENTER
    zy0, zx0 = cy - ZOOM_PX[0] // 2, cx - ZOOM_PX[1] // 2
    zs = (slice(zy0, zy0 + ZOOM_PX[0]), slice(zx0, zx0 + ZOOM_PX[1]))
    W = PL.WIDTH["full"]
    pw = (W - 0.08 * 4) / 3
    H = pw / PL.RATIO + 0.62
    with PL.style():
        fig = plt.figure(figsize=(W, H))
        fig.set_layout_engine("none")
        axs = [fig.add_axes([(0.08 + k * (pw + 0.08)) / W, 0.40 / H, pw / W, (pw / PL.RATIO) / H]) for k in range(3)]
        lo, hi = K.show_gray(axs[0], crop)
        K.scalebar(axs[0], px, crop.shape, 100.0)
        for ax, sl in ((axs[1], (slice(None), slice(None))), (axs[2], zs)):
            if ax is axs[2]:
                ax.imshow(crop[sl], cmap="gray", vmin=lo, vmax=hi, interpolation="nearest")
                ax.set_xticks([])
                ax.set_yticks([])
                for sp in ax.spines.values():
                    sp.set_visible(False)
            else:
                K.show_gray(ax, crop)
            ax.imshow(overlay_rgba(ml[sl], ms[sl]), interpolation="nearest")
            for m, col in ((ml[sl], PL.LOOSE_CONTOUR), (ms[sl], PL.STRICT_CONTOUR)):
                ax.contour(m.astype(float), levels=[0.5], colors=[col], linewidths=0.5 if ax is axs[1] else 0.8)
        K.scalebar(axs[1], px, crop.shape, 100.0)
        K.scalebar(axs[2], px, crop[zs].shape, 20.0)
        axs[1].add_patch(plt.Rectangle((zx0 - 0.5, zy0 - 0.5), ZOOM_PX[1], ZOOM_PX[0], fill=False, ec="white", lw=1.0))
        for ax, lab in zip(axs, "ABC"):
            PL.panel_label(ax, lab, color="white")
        from matplotlib.patches import Patch
        fig.legend(handles=[Patch(fc=to_rgba(PL.LOOSE_CONTOUR, 0.6), ec=PL.LOOSE_CONTOUR, label="Pore at the loose threshold only"),
                            Patch(fc=to_rgba(PL.STRICT_CONTOUR, 0.7), ec=PL.STRICT_CONTOUR, label="Pore at both thresholds (restrictive)")],
                   loc="lower center", ncol=2, bbox_to_anchor=(0.5, 0.0), frameon=False, handlelength=1.2)
        K.save_image(fig, K.folder("sem") / "abb_sem3_porenerkennung")

    rows = []
    for t, m_full in M.items():
        m = m_full
        rows.append({"threshold": K.THRESHOLD_LABEL[t], "threshold_counts": row["low"] if t == "lose" else row["high"],
                     "pore_pixels": int(m.sum()), "image_pixels": int(m.size), "pore_fraction": float(m.mean()),
                     "pores_connected_4": int(label(m, connectivity=1).max()),
                     "stored_pore_fraction": float(row[f"Porenanteil_{t}"])})
    df = pd.DataFrame(rows)
    meta = {"image": str(path), "pixel_nm": px, "preprocessing": {k: row[k] for k in ("blur_sigma_px", "sharpen_amount",
                                                                                         "rolling_ball_px", "contrast_clip")},
            "crop_offset_px": [y0, x0], "zoom_box_px_in_crop": [zy0, zx0, *ZOOM_PX]}
    K.write_data(df, K.folder("sem") / "abb_sem3_porenerkennung_daten", "SEM figure 3: detected pore pixels (whole image)",
                 [f"Image {path}; pixel {px:.4f} nm; thresholds and preprocessing of {C.GD_HYPOPY_RUN}.",
                  "Masks: HyPoPy batch_unthresholded.prepare_processed + pore_mask (cleaned masks used for every pore size).",
                  "stored_pore_fraction: Porenanteil_* of the stored summary (raw threshold mask before cleaning)."])
    K.sidecar(K.folder("sem") / "abb_sem3_porenerkennung", meta | {"counts": rows})


if __name__ == "__main__":
    main()
