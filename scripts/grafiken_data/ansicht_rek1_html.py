"""
Interactive page to choose the perspective of the 3D network view of reconstruction figure 1 (user, 2026-12-08: "eine HTML-Seite ...
Wo das 013 und der Ausschnitt in 3D angezeigt werden. das 3D-Bild soll rotieren können. am besten noch mit dem SEM Bild unten
angezeigt, wo ich einen Ausschnitt Cutten kann. Ziel ist es, dass ich eine Perspektive abspeichere, aus der die perfekte Grafik
gerendert wird.").

Data (as abb_rek1_netzwerk.py): the fibrils of D13_IMAGE (pipeline C.RECON_PIPELINE, hydrosim.recon.netzwerke.network: 3D polylines in nm, x right, y down, depth
below the top layer), the SEM image (pipeline.load_image, grey values scaled to the 0.5-99.8 % percentiles, JPEG), the visible depth
(slab bounds) and the tube radius D13_FIBRIL_D_NM / 2. The page (ansicht_rek1_template.html, three.js r128 from a CDN) clips the fibrils
to the crop drawn on the SEM image exactly as abb_rek1 (runs of points inside the crop), draws them as depth-coloured tubes (viridis over
0 .. depth) in the plot frame of abb_rek1 (x right, y up = -image y, z up = -depth, origin at the top left corner of the crop) and
saves crop, image aspect, box switch and camera (position, focal point, up, projection, parallel scale or view angle) as JSON. Saved
to GD_REK1_VIEW_FILE, abb_rek1_netzwerk.py renders the figure from it (render_view: tubes as figures_data_chapter.render3d, that camera). An existing view
file is loaded into the page as its start.
Output: GD_OUT/02_Rekonstruktion_3D/abb_rek1_perspektive.html and the copy OUTPUT_ROOT/HTML_Seiten/34_rek1_perspektive.html
(row in 00_Inhaltsverzeichnis.html). Needs internet for three.js.

Run from file: scripts/grafiken_data/ansicht_rek1_html.py
"""
import base64
import io
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402

import _common as K  # noqa: E402
import abb_rek1_netzwerk as R1  # noqa: E402

C = K.C
TEMPLATE = Path(__file__).with_name("ansicht_rek1_template.html")
COPY = C.OUTPUT_ROOT / "HTML_Seiten" / "34_rek1_perspektive.html"
INDEX_ROW = ('<tr><td>2026-12-08</td><td><a href="34_rek1_perspektive.html">Rek 1: Perspektive der 3D-Abbildung von 013 wählen</a></td>'
             '<td>Drehbare 3D-Rekonstruktion von 013 (Fibrillen nach Tiefe gefärbt) über dem SEM-Bild, in dem der Ausschnitt aufgezogen '
             'wird; Projektion, Bildformat und Kasten wählbar. „Perspektive speichern“ schreibt abb_rek1_ansicht.json, aus der '
             'abb_rek1_netzwerk.py die Abbildung rendert.</td><td>nur lokal</td></tr>')


def sem_jpeg():
    from PIL import Image
    from hydrosim.recon import pipeline as PP
    img, meta = PP.load_image(C.OCC_BATCH_DIR / f"{C.D13_IMAGE}.tif")
    lo, hi = np.percentile(img, [0.5, 99.8])
    g = (255 * np.clip((img - lo) / (hi - lo), 0, 1)).astype(np.uint8)
    buf = io.BytesIO()
    Image.fromarray(g).save(buf, format="JPEG", quality=90)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode(), img.shape, float(meta["pixel_nm"])


def main():
    print("Page for the perspective of reconstruction figure 1")
    curves, bounds, s, lengths, fwhm, rods = R1.data()
    sem, shape, px = sem_jpeg()
    W, H = shape[1] * px, shape[0] * px
    if abs(W - (bounds[0, 1] - bounds[0, 0])) > 1 or abs(H - (bounds[1, 1] - bounds[1, 0])) > 1:
        raise ValueError(f"SEM image {W:.1f} x {H:.1f} nm, reconstruction {bounds[:2, 1] - bounds[:2, 0]}")
    cw, ch = C.GD_RECON_CROP_NM
    cx, cy = bounds[0].mean(), bounds[1].mean()
    view = json.loads(C.GD_REK1_VIEW_FILE.read_text(encoding="utf-8")) if C.GD_REK1_VIEW_FILE.exists() else None
    data = {"image": C.D13_IMAGE, "W": W, "H": H, "depth": float(bounds[2, 1]), "radius": 0.5 * C.D13_FIBRIL_D_NM,
            "default_crop": [cx - cw / 2, cy - ch / 2, cw, ch], "view": view, "sem": sem,
            "curves": [np.round(np.asarray(c, float), 1).ravel().tolist() for c in curves]}
    page = TEMPLATE.read_text(encoding="utf-8").replace("/*__DATA__*/null", json.dumps(data, separators=(",", ":"))) \
        .replace("{VIEW_PATH}", str(C.GD_REK1_VIEW_FILE))
    out = K.folder("recon") / "abb_rek1_perspektive.html"
    out.write_text(page, encoding="utf-8")
    if COPY.parent.exists():
        shutil.copyfile(out, COPY)
        idx = COPY.parent / "00_Inhaltsverzeichnis.html"
        t = idx.read_text(encoding="utf-8")
        if "34_rek1_perspektive.html" not in t:
            i = t.rindex("</tr>") + len("</tr>")
            idx.write_text(t[:i] + "\n" + INDEX_ROW + t[i:], encoding="utf-8")
    print(f"  page {out} ({out.stat().st_size / 1e6:.1f} MB), {len(curves)} fibrils, copy {COPY}"
          + (f"; start view from {C.GD_REK1_VIEW_FILE.name}" if view else ""))


if __name__ == "__main__":
    main()
