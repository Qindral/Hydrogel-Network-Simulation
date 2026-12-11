"""
Shared helpers of scripts/grafiken_data (user, 2026-12-07). No analysis here: output folders, saving after the dissertation style guide
(hydrosim/plotting.py = Styleguide_Figures_Dissertation.md, the style of the "Refined" figures), data tables as CSV and as PDF, SEM
image access through HyPoPy (hydrosim/hypopy_bridge.py).

Saving rules (style guide section 3, user 2026-12-07 "alle Daten als PDF" and 2026-12-08 "generell alle Grafiken als PDF"):
  plots                      -> <name>.pdf (vector, fixed size, no bbox="tight")
  microscopy images/overlays -> <name>.pdf as well (axes, text and scale bar vector; the image raster resampled at 600 dpi)
  every data table           -> <name>.csv (UTF-8 with BOM, opens in Excel) and <name>.pdf (rendered table with sources)
  numbers shown              -> <name>.json sidecar
"""
from __future__ import annotations

import json
import sys
import textwrap
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.stdout.reconfigure(encoding="utf-8")

from hydrosim import config as C  # noqa: E402
from hydrosim import plotting as PL  # noqa: E402

plt = PL.plt
OUT = C.GD_OUT
FOLDERS = {"sem": OUT / "01_SEM_Praeparation", "recon": OUT / "02_Rekonstruktion_3D", "scales": OUT / "03_Laengenskalen",
           "swell": OUT / "04_Aufblaehung"}
NATIVE = PL.CAT_A          # native / hydrated (muted category A, style guide section 11)
DRIED = PL.CAT_B           # dried preparations (muted category B)
CONC_COLORS = {20: ("#3B6E8C", "#2A4F66"), 42: ("#D98C3D", "#A6672D")}   # single-series blue / category B
THRESHOLD_LABEL = {"lose": "Loose threshold", "restriktiv": "Restrictive threshold"}
THRESHOLD_COLOR = {"lose": PL.LOOSE_CONTOUR, "restriktiv": PL.STRICT_CONTOUR}


def folder(key):
    p = FOLDERS[key]
    p.mkdir(parents=True, exist_ok=True)
    return p


def save_plot(fig, path):
    """Plot as PDF (vector)."""
    path = Path(path).with_suffix(".pdf")
    PL.save(fig, path)
    print(f"  figure {path}")
    return path


def save_image(fig, path):
    """Microscopy image (or overlay on one) as PDF; the raster is embedded at 600 dpi (PL.save)."""
    path = Path(path).with_suffix(".pdf")
    PL.save(fig, path)
    print(f"  image  {path}")
    return path


def sidecar(path, data):
    path = Path(path).with_suffix(".json")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=1, ensure_ascii=False, default=_json_default), encoding="utf-8")
    return path


def _json_default(o):
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return float(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, Path):
        return str(o)
    raise TypeError(type(o))


def _fmt(v):
    if isinstance(v, (float, np.floating)):
        if not np.isfinite(v):
            return ""
        a = abs(v)
        if a != 0 and (a >= 1e5 or a < 1e-3):
            return f"{v:.3e}"
        return f"{v:.4g}"
    return "" if v is None else str(v)


def table_pdf(df, path, title, notes=(), rows_per_page=32, wrap=28):
    """Data table rendered as a PDF (A4 landscape, one or more pages), title and source notes above the table."""
    from matplotlib.backends.backend_pdf import PdfPages
    path = Path(path).with_suffix(".pdf")
    path.parent.mkdir(parents=True, exist_ok=True)
    cells = [[textwrap.fill(_fmt(v), wrap) for v in row] for row in df.itertuples(index=False)]
    header = [textwrap.fill(str(c), 16) for c in df.columns]
    pages = [cells[i:i + rows_per_page] for i in range(0, max(len(cells), 1), rows_per_page)] or [[]]
    note_text = "\n".join(textwrap.fill(n, 190) for n in notes)
    with PL.style(), PdfPages(path) as pdf:
        for k, page in enumerate(pages):
            fig = plt.figure(figsize=(11.69, 8.27))
            fig.set_layout_engine("none")
            fig.text(0.03, 0.97, title + (f"  (page {k + 1}/{len(pages)})" if len(pages) > 1 else ""), fontsize=10,
                     fontweight="bold", va="top")
            n_note = note_text.count("\n") + 1 if note_text else 0
            if note_text:
                fig.text(0.03, 0.935, note_text, fontsize=6.5, va="top", color="#333333")
            top = 0.92 - 0.016 * n_note
            ax = fig.add_axes([0.03, 0.03, 0.94, max(top - 0.03, 0.2)])
            ax.set_axis_off()
            if page:
                t = ax.table(cellText=page, colLabels=header, loc="upper center", cellLoc="left", colLoc="left")
                t.auto_set_font_size(False)
                t.set_fontsize(6.5)
                lines = [max(c.count("\n") + 1 for c in row) for row in page]
                hl = max(h.count("\n") + 1 for h in header)
                unit = 0.95 / max(sum(lines) + hl, 1)
                for (r, c), cell in t.get_celld().items():
                    cell.set_linewidth(0.3)
                    cell.set_height(unit * (hl if r == 0 else lines[r - 1]) * min(1.0, 0.035 / unit))
                    if r == 0:
                        cell.set_text_props(fontweight="bold")
                        cell.set_facecolor("#eeeeee")
                t.auto_set_column_width(list(range(len(header))))
            pdf.savefig(fig)
            plt.close(fig)
    return path


def write_data(df, path, title, notes=()):
    """Data table as CSV and PDF (same name)."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path.with_suffix(".csv"), index=False, encoding="utf-8-sig")
    table_pdf(df, path, title, notes)
    print(f"  data   {path.with_suffix('.csv')} (+ .pdf)")
    return path


# ── SEM images through HyPoPy ──

def sem_path(relative):
    """Read-only SEM file: GD_SEM_SOURCE/<relative>, else SEM_DATA_ROOT/<name> (CPT files moved there), else the H: archive."""
    rel = Path(relative)
    for p in (C.GD_SEM_SOURCE / rel, C.SEM_DATA_ROOT / rel.name, *(r / rel.name for r in C.REFERENCE_IMAGE_ROOTS),
              Path(r"H:\Daten Promotion Sicherung\SEM") / rel):
        if p.exists():
            return p
    raise FileNotFoundError(f"{relative}: not in {C.GD_SEM_SOURCE}, {C.SEM_DATA_ROOT} or the H: archive")


def sem_raw(relative):
    """Grey image without the FEI data bar (HyPoPy batch_unthresholded.prepare) and pixel size in nm (HyPoPy calibration)."""
    from hydrosim import hypopy_bridge as hb
    p = sem_path(relative)
    img, _ = hb.batch_unthresholded.prepare(p)
    (px_um, _), _ = hb.read_calibration(p)
    return img.astype(float), px_um * 1000.0, p


def hypopy_summary():
    """Per-image thresholds, preprocessing and results of the dissertation HyPoPy run (read-only)."""
    return pd.read_csv(C.GD_HYPOPY_RUN / "Zusammenfassung_unthresholded.csv", encoding="utf-8-sig")


def hypopy_fields():
    return pd.read_csv(C.GD_HYPOPY_RUN / "Porengroesse_pro_Bildfeld.csv", encoding="utf-8-sig")


# ── pixel-size limit of the CPD images (user, 2026-12-10: "Es werden keine SEM-Bilder benutzt, die eine MPP von über 2 Nanometern
#    haben"; "2 nm auch für die anderen") ──

def cpd_pixel_ok(pixel_nm):
    """True if a CPD image with this pixel size (nm/px) may be used (<= GD_MAX_PIXEL_NM). Lyo images are not subject to the limit
    (100-180 nm/px; their pores are micrometres)."""
    return np.asarray(pixel_nm, float) <= C.GD_MAX_PIXEL_NM


def cpd_pixel_nm(image):
    """Pixel size (nm/px) of a CPD image given by its name without folder (HyPoPy calibration of the TIFF)."""
    from hydrosim import hypopy_bridge as hb
    (px_um, _), _ = hb.read_calibration(sem_path(rf"CPT\{Path(image).stem}.tif"))
    return px_um * 1000.0


def cpd_images_within_limit(images):
    """The CPD images (names without folder) whose pixel size is <= GD_MAX_PIXEL_NM, in the given order; the others are printed."""
    px = {i: cpd_pixel_nm(i) for i in images}
    out = tuple(i for i in images if cpd_pixel_ok(px[i]))
    left = [f"{i} ({px[i]:.3g} nm/px)" for i in images if i not in out]
    if left:
        print(f"  left out (pixel size > {C.GD_MAX_PIXEL_NM:g} nm/px, user 2026-12-10): {', '.join(left)}")
    return out


def cpd_fields_within_limit(fields):
    """HyPoPy image fields without the CPD fields above GD_MAX_PIXEL_NM (Lyo fields kept). Every CPD field of GD_HYPOPY_RUN lies
    entirely below or above the limit; a mixed field raises."""
    s = hypopy_summary()
    px = {Path(b).name: p for b, p in zip(s["Bild"], s["pixel_size_nm"])}
    keep = []
    for _, f in fields.iterrows():
        if f["Batch"] != "CPT":
            keep.append(True)
            continue
        ok = {bool(cpd_pixel_ok(px[n.strip()])) for n in str(f["Bilder"]).split("+")}
        if len(ok) > 1:
            raise ValueError(f"field {f['Feld']}: images on both sides of {C.GD_MAX_PIXEL_NM:g} nm/px")
        keep.append(ok.pop())
    keep = np.array(keep)
    if (~keep).any():
        print(f"  left out (CPD fields > {C.GD_MAX_PIXEL_NM:g} nm/px, user 2026-12-10): "
              + ", ".join(f"field {f.Feld} {f.Gruppe} ({f.Bilder})" for f in fields[~keep].itertuples()))
    return fields[keep].copy()


def show_gray(ax, img, lo_hi=(0.5, 99.8)):
    lo, hi = np.percentile(img, lo_hi)
    ax.imshow(img, cmap="gray", vmin=lo, vmax=hi, interpolation="lanczos")
    ax.set_xticks([])
    ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(False)
    return lo, hi


def scalebar(ax, px_nm, shape, length_nm, color="white"):
    """Scale bar bottom right, text 8 pt above (style guide section 9)."""
    h, w = shape[:2]
    L = length_nm / px_nm
    x1, y = w * 0.96, h * 0.95
    ax.add_patch(plt.Rectangle((x1 - L, y - 0.012 * h), L, 0.012 * h, color=color, lw=0))
    lab = f"{length_nm / 1000:g} µm" if length_nm >= 1000 else f"{length_nm:g} nm"
    import matplotlib.patheffects as pe
    ax.text(x1 - L / 2, y - 0.03 * h, lab, color=color, fontsize=8, ha="center", va="bottom",
            path_effects=[pe.withStroke(linewidth=1.2, foreground="black" if color == "white" else "white")])


def crop_ratio(img, ratio=PL.RATIO, center=None):
    """Largest crop with width/height = ratio (style guide: all microscopy panels 1.42:1)."""
    h, w = img.shape[:2]
    if w / h > ratio:
        nw, nh = int(round(h * ratio)), h
    else:
        nw, nh = w, int(round(w / ratio))
    cy, cx = (h // 2, w // 2) if center is None else center
    y0 = int(np.clip(cy - nh // 2, 0, h - nh))
    x0 = int(np.clip(cx - nw // 2, 0, w - nw))
    return img[y0:y0 + nh, x0:x0 + nw], (y0, x0)
