"""
Torch Simulation (V1) against Gauss Simulation (V3): position, depth and number of the fibrils, and the network measures of both
(user, 2026-12-10, docs/task_netzwerke_torch_gauss.md: "Diese Netze sollen abgespeichert und verglichen werden, nach Lage und Tiefe
Anzahl der Fibrillen. Dann soll die Persistence length, die length, die fibrillen dichte und die Junction functionality bestimmt
werden").

Images C.NET_IMAGES (pixel size < 2 nm) that have both networks: torch from the archive C.TORCH_SIM_ARCHIVE, gauss from C.GAUSS_SIM_OUT
(scripts/reconstruction/occlusion_batch.py). The Gauss Simulation covers the central C.OCC_BATCH_FIELD_NM of every image, so the torch
network is cut to that field (netzwerke.clip_to) for the comparison and for the measures; the torch measures of the whole image are
kept as well. Measures and comparison: hydrosim.recon.netzwerke (network_measures, compare; matched within C.NET_MATCH_NM in xy).
Both networks are also stored as JSON (rods and fibrils as x, y, depth polylines in nm), so that they are read without the readers.

Output: C.NET_OUT / "Vergleich": netze_<pipeline>/<image>.json, vergleich.json, kennwerte.csv, vergleich_lage_tiefe.pdf (+ .svg),
vergleich_kennwerte.pdf (+ .svg); HTML page HTML_Seiten/37_netzwerke_torch_gauss.html with an entry in 00_Inhaltsverzeichnis.html.

Run from file: scripts/netzwerke/netzwerke_vergleich.py   (after occlusion_batch.py and torch_archiv.py)
"""
import csv
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.collections import LineCollection  # noqa: E402

from hydrosim import config as C  # noqa: E402
from hydrosim import plotting as PL  # noqa: E402
from hydrosim.recon import netzwerke as NW  # noqa: E402

OUT = Path(C.NET_OUT) / "Vergleich"
PAGES = Path(C.OUTPUT_ROOT) / "HTML_Seiten"
PAGE = PAGES / "37_netzwerke_torch_gauss.html"
COL = {"torch": PL.CAT_B[0], "gauss": PL.CAT_A[0]}
NAME = C.RECON_PIPELINE_NAMES
EXAMPLE = "20mg_50nm_500kx_013"


def short(image):
    return image.replace("20mg_", "").replace("_", " ")


def save_network(net, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    r = lambda q: np.round(np.asarray(q, float), 3).tolist()
    path.write_text(json.dumps({"image": net.image, "pipeline": net.pipeline, "name": NAME[net.pipeline], "box_nm": list(net.box),
                                "origin_nm": list(net.origin), "pixel_nm": net.pixel_nm, "columns": ["x_nm", "y_nm", "depth_nm"],
                                "meta": {k: v for k, v in net.meta.items() if isinstance(v, (str, int, float, list, tuple, type(None)))},
                                "rods": [r(q) for q in net.rods],
                                "fibrils": None if net.fibrils is net.rods else [r(q) for q in net.fibrils]}), encoding="utf-8")


def network_map(ax, net, vmax, title):
    segs, cols = [], []
    for q in net.rods:
        q = np.asarray(q, float)
        segs.extend(np.stack([q[:-1, :2], q[1:, :2]], axis=1))
        cols.extend(0.5 * (q[:-1, 2] + q[1:, 2]))
    lc = LineCollection(segs, cmap="viridis", norm=plt.Normalize(0, vmax), linewidths=0.6)
    lc.set_array(np.asarray(cols))
    ax.add_collection(lc)
    W, H, _ = net.box
    ox, oy = net.origin
    ax.set_xlim(ox, ox + W)
    ax.set_ylim(oy + H, oy)
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_title(title, fontsize=7)
    return lc


def fig_position_depth(nets, comps, path):
    ex = EXAMPLE if EXAMPLE in nets else next(iter(nets))
    T, G = nets[ex]
    with PL.style():
        fig = plt.figure(figsize=(PL.WIDTH["full"], 5.4), constrained_layout=True)
        gs = fig.add_gridspec(2, 3, height_ratios=[1.0, 1.15])
        for j, (net, lab) in enumerate(((T, "A"), (G, "B"))):
            ax = fig.add_subplot(gs[0, j])
            lc = network_map(ax, net, net.box[2], f"{NAME[net.pipeline]}\n{len(net.rods)} Stäbe, D = {net.box[2]:.0f} nm")
            cb = fig.colorbar(lc, ax=ax, orientation="horizontal", shrink=0.7, pad=0.02, aspect=30)
            cb.set_label("Tiefe (nm)", fontsize=6)
            PL.panel_label(ax, lab, x=-0.02, y=1.14)
        ax = fig.add_subplot(gs[0, 2])
        P = comps[ex]["points"]
        hb = ax.hexbin(P[:, 2], P[:, 3], gridsize=40, mincnt=1, bins="log", cmap="Greys")
        lim = max(P[:, 2].max(), P[:, 3].max())
        ax.plot([0, lim], [0, lim], color="k", lw=0.6, ls=PL.DASH_THEORY, label="1:1")
        c = comps[ex]
        x = np.array([0, P[:, 2].max()])
        ax.plot(x, c["intercept_nm"] + c["slope"] * x, color=COL["gauss"], lw=1.0, label=f"Steigung {c['slope']:.2f}")
        ax.set_xlabel("Tiefe Torch (nm)")
        ax.set_ylabel("Tiefe Gauss (nm)")
        ax.set_title(f"{short(ex)}, Spearman {c['spearman']:.2f}", fontsize=6.5)
        ax.legend(fontsize=5.5, frameon=False, loc="upper left")
        PL.panel_label(ax, "C", x=-0.25, y=1.08)
        names = list(nets)
        xs = np.arange(len(names))
        ax = fig.add_subplot(gs[1, 0])
        ax.bar(xs - 0.2, [100 * comps[n]["matched_share_of_A"] for n in names], 0.4, color=COL["torch"], label=f"{NAME['torch']} in Gauss gefunden")
        ax.bar(xs + 0.2, [100 * comps[n]["matched_share_of_B"] for n in names], 0.4, color=COL["gauss"], label=f"{NAME['gauss']} in Torch gefunden")
        ax.set_ylabel(f"Länge gefunden (%, ≤ {C.NET_MATCH_NM:g} nm)")
        ax.set_ylim(0, 105)
        ax.set_xticks(xs, [short(n) for n in names], rotation=60, ha="right", fontsize=5.5)
        ax.legend(fontsize=5, frameon=False, loc="lower left")
        PL.panel_label(ax, "D", x=-0.2, y=1.08)
        ax = fig.add_subplot(gs[1, 1])
        ax.bar(xs, [comps[n]["dxy_median_nm"] for n in names], 0.6, color=PL.SINGLE[0], label="Median")
        ax.plot(xs, [comps[n]["dxy_p90_nm"] for n in names], "v", color=PL.SINGLE[1], ms=3, label="90 %")
        ax.set_ylabel("Abstand in xy (nm)")
        ax.set_xticks(xs, [short(n) for n in names], rotation=60, ha="right", fontsize=5.5)
        ax.legend(fontsize=5.5, frameon=False)
        PL.panel_label(ax, "E", x=-0.2, y=1.08)
        ax = fig.add_subplot(gs[1, 2])
        ax.plot(xs, [comps[n]["slope"] for n in names], "o", color=COL["gauss"], ms=3.5, label="Steigung z_G über z_T")
        ax.plot(xs, [comps[n]["spearman"] for n in names], "s", color=PL.SINGLE[0], ms=3, label="Spearman")
        ax.axhline(1, color="k", lw=0.5, ls=PL.DASH_THEORY)
        ax.set_ylim(0, 1.1)
        ax.set_xticks(xs, [short(n) for n in names], rotation=60, ha="right", fontsize=5.5)
        ax.legend(fontsize=5.5, frameon=False, loc="lower left")
        PL.panel_label(ax, "F", x=-0.2, y=1.08)
        fig.savefig(path)
        fig.savefig(path.with_suffix(".svg"))
        plt.close(fig)


MEAS = (("fibrils_per_um2", "Fibrillen pro µm² Bildfläche", None), ("fibril_length_median_nm", "Fibrillenlänge Median (nm)", None),
        ("Lp3d_nm", "Persistenzlänge 3D (nm)", "Lp3d_ci68"), ("Lp2d_nm", "Persistenzlänge 2D (nm)", "Lp2d_ci68"),
        ("rho_L_um_per_um3", "Längendichte ρ_L (µm/µm³)", None), ("junction_functionality", "Knotengrad (Junction functionality)", None))


def fig_measures(meas, path):
    names = list(meas)
    xs = np.arange(len(names))
    with PL.style():
        fig, axs = plt.subplots(2, 3, figsize=(PL.WIDTH["full"], 4.6), constrained_layout=True)
        for ax, (key, lab, ci), L in zip(axs.flat, MEAS, "ABCDEF"):
            for k, (pipe, dx) in enumerate((("torch", -0.15), ("gauss", 0.15))):
                y = np.array([meas[n][pipe][key] if meas[n][pipe][key] is not None else np.nan for n in names], float)
                if ci:
                    lo = np.array([meas[n][pipe][ci][0] if meas[n][pipe][ci] else np.nan for n in names], float)
                    hi = np.array([meas[n][pipe][ci][1] if meas[n][pipe][ci] else np.nan for n in names], float)
                    ax.errorbar(xs + dx, y, yerr=[np.clip(y - lo, 0, None), np.clip(hi - y, 0, None)], fmt="o", ms=3,
                                color=COL[pipe], lw=0.7, label=NAME[pipe])
                else:
                    ax.plot(xs + dx, y, "o", ms=3, color=COL[pipe], label=NAME[pipe])
                if key == "rho_L_um_per_um3":
                    yc = np.array([meas[n][pipe]["rho_L_core"] for n in names], float)
                    ax.plot(xs + dx, yc, "_", ms=6, color=COL[pipe], label=f"{NAME[pipe]}, Kern" if k == 0 else None)
            ax.set_ylabel(lab, fontsize=6.5)
            ax.set_xticks(xs, [short(n) for n in names], rotation=60, ha="right", fontsize=5.5)
            PL.panel_label(ax, L, x=-0.22, y=1.1)
        axs[0, 0].legend(fontsize=5.5, frameon=False)
        fig.savefig(path)
        fig.savefig(path.with_suffix(".svg"))
        plt.close(fig)


def index_entry(page, title, text):
    idx = PAGES / "00_Inhaltsverzeichnis.html"
    s = idx.read_text(encoding="utf-8")
    row = f'<tr><td>2026-12-10</td><td><a href="{page.name}">{title}</a></td><td>{text}</td><td>nur lokal</td></tr>'
    pat = re.compile(r'<tr><td>[^<]*</td><td><a href="' + re.escape(page.name) + r'">.*?</tr>', re.S)
    s = pat.sub(lambda m: row, s) if pat.search(s) else s.replace("</tbody></table>", row + "\n</tbody></table>", 1)
    idx.write_text(s, encoding="utf-8")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    nets, comps, meas, whole = {}, {}, {}, {}
    for im in C.NET_IMAGES:
        try:
            T, G = NW.torch_network(im), NW.gauss_network(im)
        except FileNotFoundError as e:
            print(f"  {im}: skipped ({e})")
            continue
        Tc = NW.clip_to(T, G)
        save_network(T, OUT / "netze_torch" / f"{im}.json")
        save_network(G, OUT / "netze_gauss" / f"{im}.json")
        nets[im] = (Tc, G)
        comps[im] = NW.compare(Tc, G, points=True)
        meas[im] = {"torch": NW.network_measures(Tc), "gauss": NW.network_measures(G)}
        whole[im] = NW.network_measures(T)
        c = comps[im]
        print(f"  {im}: found {100 * c['matched_share_of_A']:.1f} / {100 * c['matched_share_of_B']:.1f} %, dxy {c['dxy_median_nm']:.2f} nm, "
              f"dz {c['dz_median_nm']:+.1f} nm, slope {c['slope']:.2f}, Spearman {c['spearman']:.2f}; fibrils "
              f"{len(Tc.fibrils)} / {len(G.fibrils)}; Lp3d {meas[im]['torch']['Lp3d_nm']:.0f} / {meas[im]['gauss']['Lp3d_nm']:.0f} nm",
              flush=True)
    if not nets:
        raise SystemExit("no image with both networks")
    fig_position_depth(nets, comps, OUT / "vergleich_lage_tiefe.pdf")
    fig_measures(meas, OUT / "vergleich_kennwerte.pdf")
    keys = [k for k in meas[next(iter(meas))]["torch"] if k not in ("pipeline", "image", "node_degree_counts", "box_nm")]
    with open(OUT / "kennwerte.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["image", "pipeline", "field", "W_nm", "H_nm", "D_nm"] + keys)
        for im in meas:
            for pipe, m, fld in (("torch", whole[im], "whole image"), ("torch", meas[im]["torch"], "gauss field"),
                                 ("gauss", meas[im]["gauss"], "gauss field")):
                w.writerow([im, NAME[pipe], fld] + [f"{v:.2f}" for v in m["box_nm"]] + [m[k] for k in keys])
    res = {"images": list(nets), "match_nm": C.NET_MATCH_NM,
           "comparison": {im: {k: v for k, v in c.items() if k != "points"} for im, c in comps.items()},
           "measures": meas, "torch_whole_image": whole}
    (OUT / "vergleich.json").write_text(json.dumps(res, indent=1, default=float), encoding="utf-8")
    write_html(res)
    print(OUT, PAGE)


def write_html(res):
    svg1 = (OUT / "vergleich_lage_tiefe.svg").read_text(encoding="utf-8")
    svg2 = (OUT / "vergleich_kennwerte.svg").read_text(encoding="utf-8")
    svg1, svg2 = svg1[svg1.index("<svg"):], svg2[svg2.index("<svg"):]
    cm, ms = res["comparison"], res["measures"]
    f = lambda v, d=1: "–" if v is None or (isinstance(v, float) and not np.isfinite(v)) else f"{v:.{d}f}"
    rows1 = "".join(
        f"<tr><td>{im}</td><td>{100 * c['matched_share_of_A']:.1f}</td><td>{100 * c['matched_share_of_B']:.1f}</td><td>{c['dxy_median_nm']:.2f}</td>"
        f"<td>{c['dz_median_nm']:+.1f}</td><td>{c['slope']:.2f}</td><td>{c['spearman']:.2f}</td><td>{c['rms_after_offset_nm']:.1f}</td>"
        f"<td>{c['box_nm'][0][2]:.0f} / {c['box_nm'][1][2]:.0f}</td><td>{c['n_rods'][0]} / {c['n_rods'][1]}</td>"
        f"<td>{c['n_fibrils'][0]} / {c['n_fibrils'][1]}</td><td>{c['length_um'][0]:.1f} / {c['length_um'][1]:.1f}</td></tr>" for im, c in cm.items())
    rows2 = ""
    for im, m in ms.items():
        for pipe in ("torch", "gauss"):
            x = m[pipe]
            rows2 += (f"<tr><td>{im if pipe == 'torch' else ''}</td><td>{NAME[pipe]}</td><td>{x['n_fibrils']}</td><td>{f(x['fibrils_per_um2'], 0)}</td>"
                      f"<td>{f(x['fibril_length_median_nm'])}</td><td>{f(x['fibril_length_mean_nm'])}</td><td>{f(x['fibril_length_p90_nm'])}</td>"
                      f"<td>{f(x['Lp3d_nm'])}</td><td>{f(x['Lp2d_nm'])}</td><td>{f(x['rho_L_um_per_um3'], 0)}</td><td>{f(x['rho_L_core'], 0)}</td>"
                      f"<td>{f(100 * x['phi'], 2)}</td><td>{f(x['mesh_nm'])}</td><td>{f(x['junction_functionality'], 2)}</td>"
                      f"<td>{f(100 * x['ends_connected_fraction'], 0)}</td><td>{f(100 * x['x_touching_fraction'], 0)}</td></tr>")
    med = lambda key, pipe: float(np.nanmedian([ms[i][pipe][key] if ms[i][pipe][key] is not None else np.nan for i in ms]))
    slope = float(np.median([c["slope"] for c in cm.values()]))
    page = f"""<!DOCTYPE html><html lang="de"><head><meta charset="utf-8"><title>37 Netzwerke Torch gegen Gauss Simulation</title>
<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@500;600&family=Source+Sans+3:wght@400;600&family=JetBrains+Mono&display=swap" rel="stylesheet">
<style>body{{font-family:'Source Sans 3',sans-serif;max-width:1200px;margin:2em auto;padding:0 1.2em;color:#1d2626;background:#f6f8f8;line-height:1.5}}
h1,h2{{font-family:'Barlow Condensed',sans-serif;font-weight:600}}h1{{font-size:2em;margin-bottom:.2em}}
.fig{{background:#fff;border:1px solid #d5dddd;padding:.4em}}.fig svg{{width:100%;height:auto}}
table{{border-collapse:collapse;font-size:.86em;margin:.6em 0;background:#fff}}
td,th{{border:1px solid #d5dddd;padding:.25em .5em;text-align:right}}th{{background:#e6ecec}}td:first-child,td:nth-child(2){{text-align:left}}
.note{{color:#4b5858;font-size:.92em}}code{{font-family:'JetBrains Mono',monospace;font-size:.88em}}</style></head><body>
<h1>Netzwerke: Torch Simulation (V1) gegen Gauss Simulation (V3)</h1>
<p class="note">2026-12-10. {len(cm)} Bilder mit Pixelgröße &lt; 2 nm. Torch = V1 aus dem eingefrorenen Archiv (<code>Torch_Simulation_V1</code>, nichts neu gerechnet),
Gauss = V3 mit der an V1 angeglichenen Glocke (σ 4,22 nm, α 1 bis 8 nm, 0 ab 10 nm), Tiefe z = −15,355 ln s, Schichttiefe D = {100 * C.NET_SLAB_QUANTILE:.1f}-%-Quantil von z.
Gauss rekonstruiert das zentrale Feld {C.OCC_BATCH_FIELD_NM[0]:.0f} × {C.OCC_BATCH_FIELD_NM[1]:.0f} nm; Torch wird für Vergleich und Kennwerte auf dasselbe Feld zugeschnitten
(Kennwerte des ganzen Bildes in <code>kennwerte.csv</code>). Zuordnung: nächster Punkt in xy ≤ {C.NET_MATCH_NM:g} nm.
Skript <code>scripts/netzwerke/netzwerke_vergleich.py</code>, Modul <code>hydrosim/recon/netzwerke.py</code>.</p>
<h2>Kurz</h2>
<ul><li>Lage: Die Gauss-Mittellinien liegen auf den Torch-Mittellinien (Median der Abstände je Bild in der Tabelle).</li>
<li>Tiefe: Die Reihenfolge stimmt überein (Spearman in der Tabelle), aber die Gauss-Tiefe ist gestaucht: Steigung z<sub>Gauss</sub> über z<sub>Torch</sub> im Median {slope:.2f}.
Die Gauss-Schicht ist dadurch dünner, und Längendichte und φ in der Schicht sind höher.</li>
<li>Median über die Bilder: Persistenzlänge 3D {med('Lp3d_nm', 'torch'):.0f} (Torch) / {med('Lp3d_nm', 'gauss'):.0f} nm (Gauss); 2D {med('Lp2d_nm', 'torch'):.0f} / {med('Lp2d_nm', 'gauss'):.0f} nm;
Fibrillenlänge {med('fibril_length_median_nm', 'torch'):.0f} / {med('fibril_length_median_nm', 'gauss'):.0f} nm; ρ<sub>L</sub> {med('rho_L_um_per_um3', 'torch'):.0f} / {med('rho_L_um_per_um3', 'gauss'):.0f} µm/µm³;
Knotengrad {med('junction_functionality', 'torch'):.2f} / {med('junction_functionality', 'gauss'):.2f}.</li></ul>
<h2>Lage und Tiefe</h2>
<table><tr><th>Bild</th><th>Torch gefunden (%)</th><th>Gauss gefunden (%)</th><th>Δxy Median (nm)</th><th>Δz Median (nm)</th><th>Steigung</th><th>Spearman</th>
<th>RMS nach Versatz (nm)</th><th>D (nm) T / G</th><th>Stäbe T / G</th><th>Fibrillen T / G</th><th>Länge (µm) T / G</th></tr>{rows1}</table>
<p class="note">Δz = z<sub>Gauss</sub> − z<sub>Torch</sub> an den zugeordneten Punkten; Steigung der Geraden z<sub>Gauss</sub> über z<sub>Torch</sub> (1 = gleiche Tiefenskala).
Fibrillen: Torch = verknüpfte Stäbe (fibrils.link), Gauss = Stäbe nach dem Verbinden (OCC_JOIN).</p>
<div class="fig">{svg1}</div>
<p class="note">A, B Bild {EXAMPLE} (Feld von Gauss), Stäbe nach Tiefe gefärbt (jede Pipeline auf ihre Schichttiefe D); C Tiefe an den zugeordneten Punkten;
D gefundener Anteil der Länge; E Abstand in xy; F Steigung und Spearman je Bild. <a href="../Netzwerke_Torch_Gauss/Vergleich/vergleich_lage_tiefe.pdf">PDF</a></p>
<h2>Kennwerte</h2>
<div class="fig">{svg2}</div>
<p class="note">Persistenzlänge aus der Tangentenkorrelation der Fibrillen (alle 1 nm, mind. 30 Punkte; Fehlerbalken 68 %-Bootstrap); Längendichte = Stablänge / (W H D),
Strich = Kern (mittlere Hälfte von D); Knotengrad = mittlere Zahl der Enden je Knoten (Ende an Stabkörper = T-Knoten, Grad 3; Kontakt ≤ 1,5 d = 18,75 nm in xy und Tiefe;
Enden näher als 20 nm am Feldrand nicht gezählt). <a href="../Netzwerke_Torch_Gauss/Vergleich/vergleich_kennwerte.pdf">PDF</a></p>
<table><tr><th>Bild</th><th>Pipeline</th><th>Fibrillen</th><th>pro µm²</th><th>Länge Median (nm)</th><th>Mittel</th><th>p90</th><th>L<sub>p</sub> 3D (nm)</th><th>L<sub>p</sub> 2D (nm)</th>
<th>ρ<sub>L</sub> (µm/µm³)</th><th>ρ<sub>L</sub> Kern</th><th>φ (%)</th><th>Masche (nm)</th><th>Knotengrad</th><th>Enden verbunden (%)</th><th>X berührend (%)</th></tr>{rows2}</table>
<p class="note">Netze als JSON (Stäbe und Fibrillen als x, y, Tiefe in nm): <code>Netzwerke_Torch_Gauss/Vergleich/netze_torch</code>, <code>netze_gauss</code>; Tabelle <code>kennwerte.csv</code>, alles in <code>vergleich.json</code>.</p>
</body></html>"""
    PAGE.write_text(page, encoding="utf-8")
    index_entry(PAGE, "Netzwerke: Torch Simulation (V1) gegen Gauss Simulation (V3)",
                f"{len(cm)} Bilder &lt; 2 nm/px, Torch aus dem Archiv, Gauss mit der angeglichenen Glocke, beide im Feld von Gauss. Lage: Δxy Median "
                f"{np.median([c['dxy_median_nm'] for c in cm.values()]):.2f} nm. Tiefe: Steigung z_G/z_T Median {slope:.2f} (Gauss gestaucht). "
                f"L<sub>p</sub> 3D {med('Lp3d_nm', 'torch'):.0f} / {med('Lp3d_nm', 'gauss'):.0f} nm, Fibrillenlänge {med('fibril_length_median_nm', 'torch'):.0f} / "
                f"{med('fibril_length_median_nm', 'gauss'):.0f} nm, ρ_L {med('rho_L_um_per_um3', 'torch'):.0f} / {med('rho_L_um_per_um3', 'gauss'):.0f} µm/µm³, "
                f"Knotengrad {med('junction_functionality', 'torch'):.2f} / {med('junction_functionality', 'gauss'):.2f}.")


if __name__ == "__main__":
    main()
