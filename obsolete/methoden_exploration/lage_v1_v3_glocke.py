"""
Depth of the fibrils in V1 and in the present V3 with the bell fitted to V1, on the segmented crops 1 and 4 of image 013
(user, 2026-12-10: "muss jetzt s(z) angeglichen werden? nimm ein minimalbeispiel von V1 und dem jetzigen V3 und zeige mir den
Unterschied in der Lage. nimm diese Bilder zum Vergleich: ...\\Ausschnitte_Segmentiert\\20mg_50nm_500kx_013-1.tif und ...-4.tif").

V1: the hand-segmented rods of crops 1 and 4 with their depth z per centre-line point (HTML page 01, data block; read only);
    V1 brightness law A(z) = A0 (1 - z / D), A0 and D from RECON_OUT/GLOCKE_V1_CROP.
V3: the whole image 013 fitted with the bell fitted to V1 (occlusion_batch.py, Gauss Simulation -> GAUSS_SIM_OUT; automatic centre
    lines, GPU; sigma 4.22 nm, alpha 1 up to 8 nm, 0 from 10 nm). Its result is s per centre-line point (axis brightness / I_max).
Matching: every V1 centre-line point (every 0.5 nm) gets the nearest V3 centre-line point (rod parts inside the field, every 0.25 nm);
    found if closer than OCC_TUBE_RADIUS_NM (as vergleich_ausschnitte_v1.py). The xy distance is reported as well.
Depth of V3 from s with three laws:
    log      z = a - lam ln s                     (OCC_Z_MAP, the law of the batch; crossing steps of 013)
    uniform  z = Z (1 - F(s))                     (occlusion_full.rank_depth over the whole field, Z = OCC_UNIFORM_DEPTH_NM)
    V1       z = D (1 - s I_max / A0)             (V1's own law inverted: since the bells agree, s I_max is V1's axis brightness A(z))
and directly s: s_V1 = A0 (1 - z_V1 / D) / I_max against the fitted s of V3 (needs no law).
The two crop TIFFs are located in the full image by exact pixel match (crop 1 lies 1 px inside the frame of page 01).

Run:  .venv\\Scripts\\python.exe examples\\Methodenteil_Bilder\\lage_v1_v3_glocke.py
Output: OUTPUT_ROOT/Methodenteil_Bilder/lage_v1_v3_glocke/: lage_v1_v3.pdf (+ .svg), lage_v1_v3.json, lage_punkte.csv;
        HTML_Seiten/36_lage_v1_v3_glocke.html.
"""
from __future__ import annotations

import csv
import html
import json
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import tifffile
from matplotlib.colors import Normalize
from scipy.spatial import cKDTree
from scipy.stats import spearmanr

from hydrosim import config as C
from hydrosim import plotting as PL
from hydrosim.recon import occlusion_full as OF
from hydrosim.recon import pipeline as PP

import glocken_renderer as G

V1_CROPS = Path(C.TORCH_SIM_ARCHIVE) / "Ausschnitte"     # V1 crops, frozen archive (user, 2026-12-10: V1 only read from there)

IMAGE = "20mg_50nm_500kx_013"
CROPS = ("1", "4")
CROP_TIF = Path(r"E:\Daten Promotion Sicherung\SEM Hydrogel\CPT\Ausschnitte_Segmentiert")      # from user, 2026-12-10; read-only
BATCH = Path(C.GAUSS_SIM_OUT) / IMAGE
PAGE01 = Path(C.OUTPUT_ROOT) / "HTML_Seiten" / "01_staebchen_renderer_iteration1.html"
OUT = Path(C.OUTPUT_ROOT) / "Methodenteil_Bilder" / "lage_v1_v3_glocke"
HTML_PAGE = Path(C.OUTPUT_ROOT) / "HTML_Seiten" / "36_lage_v1_v3_glocke.html"
LAWS = ("log", "uniform", "v1")
LAW_LABEL = {"log": r"V3, $z = -15.4\,\ln s$ (now)", "uniform": "V3, uniform law", "v1": r"V3, $z = D\,(1 - s I_{max}/A_0)$ (V1 law)"}
LAW_COLOR = {"log": G.COLORS[2], "uniform": "0.5", "v1": G.COLORS[0]}
Z_RANGE = (0.0, 40.0)                                  # colour scale of the depth maps (nm)


def resample(q, step):
    a = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q[:, :2], axis=0), axis=1))]
    t = np.unique(np.r_[np.arange(0, a[-1], step), a[-1]])
    return np.column_stack([np.interp(t, a, q[:, i]) for i in range(q.shape[1])])


def v1_law():
    j = json.loads((V1_CROPS / C.GLOCKE_V1_CROP).read_text(encoding="utf-8"))
    assert j["renderer_fixed"]["brightness_law"] == "lin"
    return float(j["renderer"]["A0"]["value"]), float(j["renderer_fixed"]["scale_nm"])


def weights(x, y):
    d = np.hypot(np.diff(x), np.diff(y))
    return 0.5 * (np.r_[d, 0] + np.r_[0, d])


def v3_points(A0, D):
    """V3 centre-line points inside the field: x, y (nm, image coordinates), s, z of the three laws, rod id; I_max of the fit."""
    rz = json.loads((BATCH / "rods_z.json").read_text(encoding="utf-8"))
    summ = json.loads((BATCH / "summary.json").read_text(encoding="utf-8"))
    meta, i_max = rz["meta"], float(summ["i_max"])
    px = float(meta["pixel_nm"])
    W, H = meta["field_nm"]
    ox, oy = (np.asarray(meta["field_origin_px"], float) * px)
    parts = []
    for r in rz["rods"]:
        x, y, s = (np.asarray(r[k], float) for k in ("x_nm", "y_nm", "s"))
        ok = (x >= 0) & (x <= W) & (y >= 0) & (y <= H)
        edges = np.flatnonzero(np.diff(np.r_[0, ok.astype(int), 0]))
        parts += [(x[a:b], y[a:b], s[a:b]) for a, b in zip(edges[::2], edges[1::2]) if b - a >= 2]
    zu = OF.rank_depth([p[2] for p in parts], [weights(p[0], p[1]) for p in parts], C.OCC_UNIFORM_DEPTH_NM)
    rows = []
    for k, ((x, y, s), u) in enumerate(zip(parts, zu)):
        q = resample(np.column_stack([x + ox, y + oy, s, u]), 0.25)
        s_ = q[:, 2]
        z_log = C.OCC_Z_MAP["a_nm"] - C.OCC_Z_MAP["lam_nm"] * np.log(np.clip(s_, 0.02, 1.0))
        z_v1 = D * (1.0 - s_ * i_max / A0)
        rows.append(np.column_stack([q[:, 0], q[:, 1], s_, z_log, q[:, 3], z_v1, np.full(len(q), k)]))
    return np.vstack(rows), i_max, px, summ


def locate(tif, img, guess):
    """Top-left pixel of the crop TIFF in the full image (exact match within +-3 px of guess)."""
    h, w = tif.shape
    gx, gy = guess
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            if np.array_equal(img[gy + dy:gy + dy + h, gx + dx:gx + dx + w], tif):
                return gx + dx, gy + dy
    raise ValueError("crop TIFF not found in the image")


def stats(zv1, z):
    dz = z - zv1
    sl, ic = np.polyfit(zv1, z, 1)
    return {"offset_median_nm": float(np.median(dz)), "abs_dev_median_nm": float(np.median(np.abs(dz))),
            "rms_nm": float(np.sqrt(np.mean(dz ** 2))), "slope": float(sl), "intercept_nm": float(ic),
            "spearman": float(spearmanr(zv1, z)[0])}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    A0, D = v1_law()
    P, i_max, px, summ = v3_points(A0, D)
    tree = cKDTree(P[:, :2])
    B = json.loads(re.search(r"const B = (\{.*?\});\n", PAGE01.read_text(encoding="utf-8"), re.S).group(1))
    assert abs(float(B["pixel_nm"]) - px) < 1e-9
    img, _ = PP.load_image(Path(C.OCC_BATCH_DIR) / f"{IMAGE}.tif")
    crops, pts = [], []
    for c in B["crops"]:
        if c["id"] not in CROPS:
            continue
        ox, oy = c["origin"]
        tif = tifffile.imread(CROP_TIF / f"{IMAGE}-{c['id']}.tif").astype(float)
        tx, ty = locate(tif, img, (ox, oy))
        table = []
        for r in c["rods"]:
            q = resample(np.column_stack([(np.asarray(r["px"], float) + [ox, oy]) * px, np.asarray(r["z"], float)]), 0.5)
            dist, idx = tree.query(q[:, :2])
            f = dist <= C.OCC_TUBE_RADIUS_NM
            row = {"crop": c["id"], "rod": r["name"], "len_nm": float(r["len"]), "found": float(f.mean()),
                   "dxy_median_nm": float(np.median(dist[f])) if f.any() else None, "z_v1_nm": float(np.mean(q[:, 2])),
                   "s_v1": float(np.mean(A0 * (1 - q[:, 2] / D) / i_max))}
            if f.any():
                M = P[idx[f]]
                row.update({"s_v3": float(np.mean(M[:, 2])), "z_log_nm": float(np.mean(M[:, 3])),
                            "z_uniform_nm": float(np.mean(M[:, 4])), "z_v1law_nm": float(np.mean(M[:, 5]))})
                pts.append(np.column_stack([np.full(f.sum(), CROPS.index(c["id"])), np.full(f.sum(), len(pts)), q[f, 0], q[f, 1],
                                            q[f, 2], A0 * (1 - q[f, 2] / D) / i_max, M[:, 2], M[:, 3], M[:, 4], M[:, 5], dist[f]]))
            table.append(row)
        x0, y0, x1, y1 = tx * px, ty * px, (tx + tif.shape[1]) * px, (ty + tif.shape[0]) * px
        inside = (P[:, 0] >= x0) & (P[:, 0] <= x1) & (P[:, 1] >= y0) & (P[:, 1] <= y1)
        crops.append({"id": c["id"], "role": c["role"], "tif": tif, "box_nm": (x0, y0, x1, y1), "v1_rods": c["rods"], "v1_origin": (ox, oy),
                      "v3": P[inside], "table": table, "tif_origin_px": (tx, ty)})
    A = np.vstack(pts)          # crop, rod, x, y, z_v1, s_v1, s_v3, z_log, z_uniform, z_v1law, dxy
    col = {"z_v1": 4, "s_v1": 5, "s_v3": 6, "log": 7, "uniform": 8, "v1": 9, "dxy": 10}
    st = {law: stats(A[:, 4], A[:, col[law]]) for law in LAWS}
    s_sl, s_ic = np.polyfit(A[:, 5], A[:, 6], 1)
    st_s = {"ratio_median": float(np.median(A[:, 6] / A[:, 5])), "slope": float(s_sl), "intercept": float(s_ic),
            "spearman": float(spearmanr(A[:, 5], A[:, 6])[0]), "abs_dev_median": float(np.median(np.abs(A[:, 6] - A[:, 5])))}
    rodm = np.array([[A[A[:, 1] == i, j].mean() for j in range(A.shape[1])] for i in np.unique(A[:, 1])])
    st_rod = {law: stats(rodm[:, 4], rodm[:, col[law]]) for law in LAWS}

    # figure
    norm = Normalize(*Z_RANGE)
    cmap = G.CMAP
    with PL.style():
        fig = plt.figure(figsize=(PL.WIDTH["full"], 7.4), constrained_layout=True)
        gs = fig.add_gridspec(3, 3, height_ratios=[0.62, 1.15, 1.0])
        for row_i, c in enumerate(crops):
            x0, y0, x1, y1 = c["box_nm"]
            ext = (0, x1 - x0, y1 - y0, 0)
            for j, (ttl, kind) in enumerate((("V1 (page 01)", "v1"), ("V3, log law (now)", "log"), ("V3, V1 law", "v1law"))):
                ax = fig.add_subplot(gs[row_i, j])
                ax.imshow(c["tif"], cmap="gray", extent=ext)
                if kind == "v1":
                    ox, oy = c["v1_origin"]
                    for r in c["v1_rods"]:
                        q = (np.asarray(r["px"], float) + [ox, oy]) * px - [x0, y0]
                        ax.scatter(q[:, 0], q[:, 1], c=np.asarray(r["z"], float), cmap=cmap, norm=norm, s=2.0, lw=0)
                else:
                    V = c["v3"]
                    z = V[:, 3] if kind == "log" else V[:, 5]
                    ax.scatter(V[:, 0] - x0, V[:, 1] - y0, c=z, cmap=cmap, norm=norm, s=0.6, lw=0)
                ax.set_xlim(0, x1 - x0)
                ax.set_ylim(y1 - y0, 0)
                ax.set_xticks([])
                ax.set_yticks([])
                ax.set_title(f"Crop {c['id']}: {ttl}", fontsize=6.5)
                PL.panel_label(ax, "ABCDEF"[row_i * 3 + j], x=-0.04, y=1.12)
        cb = fig.colorbar(matplotlib.cm.ScalarMappable(norm=norm, cmap=cmap), ax=fig.axes, pad=0.01, shrink=0.5, location="right")
        cb.set_label("Depth z (nm)")
        mk = {0: "o", 1: "^"}
        ax = fig.add_subplot(gs[2, 0])
        for k in (0, 1):
            m = A[:, 0] == k
            ax.scatter(A[m, 5], A[m, 6], s=2, marker=mk[k], color="0.3", alpha=0.5, lw=0, label=f"crop {CROPS[k]}")
        ax.plot([0, 1], [0, 1], color="k", lw=0.8)
        ax.set_xlabel(r"$s_{V1} = A(z_{V1})/I_{max}$")
        ax.set_ylabel(r"$s$ of V3 (fit)")
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.legend(fontsize=5.5, frameon=False)
        PL.panel_label(ax, "G", x=-0.25, y=1.08)
        ax = fig.add_subplot(gs[2, 1])
        ss = np.linspace(0.02, 1, 300)
        ax.scatter(A[:, 6], A[:, 4], s=2, color="0.3", alpha=0.5, lw=0, label="V1 depth at the V3 point")
        ax.plot(ss, C.OCC_Z_MAP["a_nm"] - C.OCC_Z_MAP["lam_nm"] * np.log(ss), color=LAW_COLOR["log"], lw=1.4, label="log law (now)")
        ax.plot(ss, D * (1 - ss * i_max / A0), color=LAW_COLOR["v1"], lw=1.4, label="V1 law")
        ax.set_xlabel(r"$s$ of V3")
        ax.set_ylabel("z (nm)")
        ax.set_xlim(0, 1)
        ax.set_ylim(-8, 45)
        ax.legend(fontsize=5.5, frameon=False)
        PL.panel_label(ax, "H", x=-0.25, y=1.08)
        ax = fig.add_subplot(gs[2, 2])
        for law in ("log", "v1"):
            ax.scatter(rodm[:, 4], rodm[:, col[law]], s=8, color=LAW_COLOR[law],
                       label=f"{'log law' if law == 'log' else 'V1 law'}: offset {st[law]['offset_median_nm']:+.1f} nm")
        lim = (min(-6, rodm[:, 4].min() - 2), 45)
        ax.plot(lim, lim, color="k", lw=0.8)
        ax.set_xlim(lim)
        ax.set_ylim(lim)
        ax.set_xlabel(r"$z_{V1}$, rod mean (nm)")
        ax.set_ylabel(r"$z_{V3}$, rod mean (nm)")
        ax.legend(fontsize=5.5, frameon=False, loc="upper left")
        PL.panel_label(ax, "I", x=-0.25, y=1.08)
        pdf = OUT / "lage_v1_v3.pdf"
        fig.savefig(pdf)
        fig.savefig(pdf.with_suffix(".svg"))
        plt.close(fig)

    with open(OUT / "lage_punkte.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["crop", "x_nm", "y_nm", "z_v1_nm", "s_v1", "s_v3", "z_log_nm", "z_uniform_nm", "z_v1law_nm", "dxy_nm"])
        for r in A:
            w.writerow([CROPS[int(r[0])]] + [f"{v:.4f}" for v in r[2:]])
    tables = [row for c in crops for row in c["table"]]
    res = {"image": IMAGE, "crops": list(CROPS), "batch": str(BATCH), "i_max_v3": i_max, "chi2_per_pix_v3": summ["chi2_per_pix"],
           "v1_A0": A0, "v1_D_nm": D, "z_map_log": C.OCC_Z_MAP, "uniform_depth_nm": C.OCC_UNIFORM_DEPTH_NM,
           "n_points": int(len(A)), "dxy_median_nm": float(np.median(A[:, 10])), "s": st_s, "z_points": st, "z_rods": st_rod,
           "rods": tables, "tif_origin_px": {c["id"]: c["tif_origin_px"] for c in crops}}
    (OUT / "lage_v1_v3.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    write_html(res, (OUT / "lage_v1_v3.svg").read_text(encoding="utf-8"))
    print(json.dumps({k: res[k] for k in ("n_points", "dxy_median_nm", "s", "z_points", "z_rods")}, indent=1))
    for r in tables:
        print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()})
    print(pdf, HTML_PAGE)


def write_html(res, svg):
    svg = svg[svg.index("<svg"):]
    zp, zr, s = res["z_points"], res["z_rods"], res["s"]
    names = {"log": "log-Gesetz z = −15,4 ln s (jetzt)", "uniform": "gleichverteilt (Z = 50 nm)", "v1": "V1-Gesetz z = D (1 − s I_max/A0)"}
    law_rows = "".join(f"<tr><td>{names[k]}</td><td>{zp[k]['offset_median_nm']:+.2f}</td><td>{zp[k]['abs_dev_median_nm']:.2f}</td>"
                       f"<td>{zp[k]['rms_nm']:.2f}</td><td>{zp[k]['slope']:.2f}</td><td>{zp[k]['spearman']:.2f}</td>"
                       f"<td>{zr[k]['offset_median_nm']:+.2f}</td><td>{zr[k]['rms_nm']:.2f}</td><td>{zr[k]['slope']:.2f}</td></tr>"
                       for k in LAWS)
    f = lambda v, d=2: "–" if v is None else f"{v:.{d}f}"
    rod_rows = "".join(f"<tr><td>{r['rod']}</td><td>{r['len_nm']:.0f}</td><td>{100 * r['found']:.0f}</td><td>{f(r['dxy_median_nm'], 1)}</td>"
                       f"<td>{r['z_v1_nm']:.1f}</td><td>{f(r.get('z_log_nm'), 1)}</td><td>{f(r.get('z_v1law_nm'), 1)}</td>"
                       f"<td>{f(r.get('z_uniform_nm'), 1)}</td><td>{r['s_v1']:.3f}</td><td>{f(r.get('s_v3'), 3)}</td></tr>" for r in res["rods"])
    page = f"""<!DOCTYPE html><html lang="de"><head><meta charset="utf-8"><title>36 Lage V1 gegen V3 (angeglichene Glocke)</title>
<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@500;600&family=Source+Sans+3:wght@400;600&family=JetBrains+Mono&display=swap" rel="stylesheet">
<style>body{{font-family:'Source Sans 3',sans-serif;max-width:1150px;margin:2em auto;padding:0 1.2em;color:#1d2626;background:#f6f8f8;line-height:1.5}}
h1,h2{{font-family:'Barlow Condensed',sans-serif;font-weight:600}}h1{{font-size:2em;margin-bottom:.2em}}
.fig{{background:#fff;border:1px solid #d5dddd;padding:.4em}}.fig svg{{width:100%;height:auto}}
table{{border-collapse:collapse;font-size:.92em;margin:.6em 0;background:#fff}}
td,th{{border:1px solid #d5dddd;padding:.3em .6em;text-align:right}}th{{background:#e6ecec}}td:first-child{{text-align:left}}
.note{{color:#4b5858;font-size:.92em}}code{{font-family:'JetBrains Mono',monospace;font-size:.88em}}</style></head><body>
<h1>Lage der Fibrillen: V1 gegen V3 mit angeglichener Glocke</h1>
<p class="note">2026-12-10. Bild {res['image']}, Ausschnitte 1 und 4 (Ausschnitte_Segmentiert). V1 = Stäbchen von Seite 01 (Tiefe z je Punkt, A(z) = {res['v1_A0']:.0f} (1 − z/{res['v1_D_nm']:.0f} nm)).
V3 = ganzes Bild mit der an V1 angeglichenen Glocke (σ 4,22 nm, α 1 bis 8 nm, 0 ab 10 nm), automatische Mittellinien, GPU
(<code>occlusion_batch.py --profile glocke</code>; χ²/Pixel {res['chi2_per_pix_v3']:.2f}, I_max {res['i_max_v3']:.0f}).
{res['n_points']} V1-Punkte mit einer V3-Mittellinie ≤ {C.OCC_TUBE_RADIUS_NM:g} nm, xy-Abstand Median {res['dxy_median_nm']:.2f} nm.
Skript <code>examples/Methodenteil_Bilder/lage_v1_v3_glocke.py</code>.</p>
<h2>Helligkeit s direkt (ohne Tiefengesetz)</h2>
<p>s von V3 gegen s<sub>V1</sub> = A(z<sub>V1</sub>)/I_max: Median-Verhältnis {s['ratio_median']:.3f}, Steigung {s['slope']:.2f}, Achsenabschnitt {s['intercept']:+.3f},
Spearman {s['spearman']:.2f}, Median |Δs| {s['abs_dev_median']:.3f}.</p>
<h2>Tiefe z aus s</h2>
<table><tr><th>Gesetz s → z (V3)</th><th>Versatz Median (nm)</th><th>Median |Δz| (nm)</th><th>RMS (nm)</th><th>Steigung</th><th>Spearman</th>
<th>Stäbchen: Versatz</th><th>Stäbchen: RMS</th><th>Stäbchen: Steigung</th></tr>{law_rows}</table>
<p class="note">Δz = z<sub>V3</sub> − z<sub>V1</sub> an den zugeordneten Punkten; Steigung der Geraden z<sub>V3</sub> über z<sub>V1</sub> (1 = gleiche Skala).</p>
<div class="fig">{svg}</div>
<p class="note">A–C Ausschnitt 1, D–F Ausschnitt 4 (gemessenes TIFF, Fibrillen nach Tiefe gefärbt, 0–40 nm); G s direkt; H V1-Tiefe gegen s von V3 mit beiden Gesetzen;
I Stäbchenmittel. <a href="../Methodenteil_Bilder/lage_v1_v3_glocke/lage_v1_v3.pdf">PDF</a></p>
<h2>Je Stäbchen</h2>
<table><tr><th>Stäbchen</th><th>Länge (nm)</th><th>gefunden (%)</th><th>Δxy (nm)</th><th>z V1</th><th>z log</th><th>z V1-Gesetz</th><th>z gleichv.</th><th>s V1</th><th>s V3</th></tr>
{rod_rows}</table>
</body></html>"""
    HTML_PAGE.write_text(page, encoding="utf-8")


if __name__ == "__main__":
    main()
