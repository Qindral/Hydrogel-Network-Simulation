"""
Persistence length of the reconstructed centre lines in 2D and 3D, per image and pooled (user, 2026-12-15, docs/task_persistenzlaenge.md:
"eine Pipeline, die sowohl in 2D als auch in 3D die Mittellinie der Rods auswertet nach der Persistenzlänge und einen Graphen über die
Korrelation der Richtung und der Länge ausgibt. Werte damit alle rekonstruierten 2D und 3D Mittellinien aus und speichere die Graphen.
Außerdem erstelle den gleichen Graphen mit den gepoolten Rods"; "für alle Analysen nur auf die langen obenliegenden Fibrillen großer
Länge berücksichtigen"; "zwei weitere Methoden ...: einmal mit dem mean square end to end distance und mean square of deviation to
secant midpoints").

Input: the fibrils of every reconstruction of C.NET_IMAGES for the pipelines C.LP_PIPELINES (hydrosim.recon.netzwerke.network: Gauss
Simulation = central field C.OCC_BATCH_FIELD_NM, Torch Simulation = archive, whole image). 3D = the centre lines with their depth,
2D = their xy projection (the centre lines in the SEM image plane).
Selection and estimators: hydrosim.persistenz (long: xy length >= LP_MIN_LENGTH_NM; top-lying: below another fibril at no more than
LP_TOP_MAX_UNDER true crossings). Three estimators of Lp, each in 2D and 3D, fitted up to LP_FIT_MAX_NM:
  cos   direction correlation <cos theta>(s) = A exp(-s / (a Lp));
  msed  mean square end-to-end distance <R^2>(s) of all sub-pieces, worm-like chain + noise constant;
  msmd  mean square deviation of the contour midpoint from the secant midpoint <delta^2>(s), worm-like chain + noise constant.
Lengths: xy contour length of the selected fibrils that are complete (both ends >= LP_EDGE_NM inside the field).
For comparison only (table, not in the graphs): Lp of all fibrils of the image by the direction correlation.
2D equilibration test (persistenz.angle_kurtosis, as Easyworm2): kurtosis of the 2D angle change at LP_KURTOSIS_S_NM; 3 = chains lying
flat (the 2D formula holds), >> 3 at small s = 3D chains seen in projection (the 2D values underestimate Lp).
Easyworm (user, 2026-12-15: "könntest du das mit Easyworm analysieren"): the selected lines of every image and pooled as Easyworm2 input
(persistenz.write_easyworm, the "_ew1.mat" of Easyworm1) in C.LP_EASYWORM_OUT; Easyworm2 itself needs MATLAB or the MATLAB Runtime R2020a.

Output C.LP_OUT:
  <pipeline>/{lp,msed,msmd}_<image>.pdf (+ .svg)   graph of each method, 2D and 3D with fits, per image
  <pipeline>/lp_<image>_kurve.csv                  the curves of all methods (s, value, 68 % band, pairs)
  {lp,msed,msmd}_gepoolt_<pipeline>.pdf (+ .svg)   the same graphs with the selected fibrils of all images pooled
  lp_uebersicht.pdf (+ .svg)                        Lp per method, 2D and 3D, per image and pooled, both pipelines
  lp_tabelle.csv, lp_fibrillen.csv, lp_ergebnis.json
  Easyworm/<pipeline>_<image>_ew1.mat, Easyworm/<pipeline>_gepoolt_ew1.mat, Easyworm/LIESMICH.txt
  HTML page HTML_Seiten/47_persistenzlaenge.html (entry in 00_Inhaltsverzeichnis.html)

Run from file: scripts/netzwerke/persistenzlaenge.py
"""
import csv
import json
import re
import sys
import time
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from hydrosim import config as C  # noqa: E402
from hydrosim import persistenz as PZ  # noqa: E402
from hydrosim import plotting as PL  # noqa: E402
from hydrosim.recon import netzwerke as NW  # noqa: E402

OUT = Path(C.LP_OUT)
PAGE = Path(C.OUTPUT_ROOT) / "HTML_Seiten" / "47_persistenzlaenge.html"
METHODS = ("cos", "msed", "msmd")
PREFIX = {"cos": "lp", "msed": "msed", "msmd": "msmd"}
NAME_DE = {"cos": "Richtungskorrelation ⟨cos θ⟩", "msed": "mittleres Abstandsquadrat ⟨R²⟩ (MSED)",
           "msmd": "Mittelpunktsabweichung von der Sekante ⟨δ²⟩ (MSMD)"}
SHORT_DE = {"cos": "cos", "msed": "MSED", "msmd": "MSMD"}
EASYWORM_README = f"""Easyworm2-Eingabedateien (Format der "_ew1.mat" von Easyworm1), erzeugt von scripts/netzwerke/persistenzlaenge.py und
scripts/netzwerke/oberste_schicht_bild.py (hydrosim.persistenz.write_easyworm).

Inhalt: die langen, obenliegenden Fibrillen (Auswahl wie in den Graphen), 2D-Projektion, Punktabstand {C.LP_EASYWORM_INTERVAL_NM:g} nm,
Koordinaten in nm. Easyworm: Lamour et al. 2014, Source Code Biol Med 9:16, https://github.com/ubc-msl/easyworm

Benutzung: Easyworm2.exe (Executables_win64 im Repository; braucht die kostenlose MATLAB Runtime R2020a, Version 9.8) oder Easyworm2.m in
MATLAB starten -> Input Data: Load Data -> diese .mat-Datei -> Launch Fit in den drei Feldern (Contour/End-to-end, Tangent Correlations,
Deviations/Secant Midpoint) -> 2D Equilibration Tests: Kurtosis.
Hinweis aus Easyworm2: das Feld Deviations/Secant Midpoint nur verwenden, wenn die Persistenzlänge viel größer als die Konturlänge ist
(dort Näherung delta^2 = L^3 / (48 Lp) über der Sekantenlänge).
"""


def short_image(name):
    return name.replace("20mg_", "")


def field_of(net):
    W, H, _ = net.box
    x0, y0 = net.origin
    return (x0, x0 + W, y0, y0 + H)


def write_csv(path, rows):
    if not rows:
        return
    keys = list(dict.fromkeys(k for r in rows for k in r))
    with open(path, "w", newline="", encoding="utf-8-sig") as fh:
        wr = csv.DictWriter(fh, fieldnames=keys)
        wr.writeheader()
        wr.writerows(rows)


def curve_rows(res):
    return [{"dims": r["dims"], **t} for key in sorted(k for k in res if isinstance(k, tuple)) for r in [res[key]] for t in PZ.table(r)]


def note_for(rows_sel, n_all):
    comp = [r for r in rows_sel if r["complete"]]
    L = np.array([r["length_xy_nm"] for r in comp])
    s = f"{len(rows_sel)} of {n_all} fibrils: long, top-lying"
    if len(L):
        s += f"\ncomplete: {len(L)}, length median {np.median(L):.0f} nm"
    return s


def figures(res, stem_dir, name, note):
    for m in METHODS:
        f = PZ.figure if m == "cos" else PZ.figure_model
        f(res[(m, 2)], res[(m, 3)], stem_dir / f"{PREFIX[m]}_{name}.pdf", note=note)


def analyse_network(net, out_dir):
    rows = PZ.select(net.fibrils, field_of(net))
    sel = [net.fibrils[r["index"]] for r in rows if r["selected"]]
    res = PZ.all_methods(sel)
    ref = (PZ.persistence(net.fibrils, 2, n_boot=50), PZ.persistence(net.fibrils, 3, n_boot=50))
    figures(res, out_dir, net.image,
            f"{C.RECON_PIPELINE_NAMES[net.pipeline]}, {short_image(net.image)}\n" + note_for([r for r in rows if r["selected"]], len(rows)))
    write_csv(out_dir / f"lp_{net.image}_kurve.csv", curve_rows(res))
    res["kurtosis"] = PZ.angle_kurtosis(sel)
    PZ.write_easyworm(Path(C.LP_EASYWORM_OUT) / f"{net.pipeline}_{net.image}_ew1.mat", sel)
    return rows, sel, res, ref


def length_stats(rows):
    L = np.array([r["length_xy_nm"] for r in rows if r["selected"] and r["complete"]])
    if not len(L):
        return {"n": 0, "median": np.nan, "mean": np.nan, "sd": np.nan, "p90": np.nan, "max": np.nan}
    return {"n": int(len(L)), "median": float(np.median(L)), "mean": float(L.mean()), "sd": float(L.std(ddof=1)) if len(L) > 1 else np.nan,
            "p90": float(np.percentile(L, 90)), "max": float(L.max())}


def table_row(pipe, image, rows, res, ref):
    ls = length_stats(rows)
    out = {"pipeline": pipe, "image": image, "n_fibrils": len(rows), "n_long": sum(r["long"] for r in rows),
           "n_selected": sum(r["selected"] for r in rows), "n_selected_complete": ls["n"],
           "length_median_nm": ls["median"], "length_mean_nm": ls["mean"], "length_sd_nm": ls["sd"], "length_p90_nm": ls["p90"],
           "length_max_nm": ls["max"]}
    for m in METHODS:
        for d in (2, 3):
            r = res[(m, d)]
            out.update({f"Lp{d}d_{m}_nm": r["Lp"], f"Lp{d}d_{m}_lo_nm": r["ci68"][0], f"Lp{d}d_{m}_hi_nm": r["ci68"][1]})
            out[f"{'A' if m == 'cos' else 'c'}{d}d_{m}"] = r["A"] if m == "cos" else r["c"]
    out.update({"Lp2d_all_fibrils_cos_nm": ref[0]["Lp"], "Lp3d_all_fibrils_cos_nm": ref[1]["Lp"]})
    out.update({f"kurtosis_2d_{s:g}nm": v for s, v in res.get("kurtosis", {}).items()})
    return out


def figure_overview(table, path):
    with PL.style():
        fig, axes = plt.subplots(3, 2, figsize=(PL.WIDTH["full"], 7.4), layout="constrained", sharex=True)
        names = [short_image(r["image"]) for r in table if r["pipeline"] == "gauss"]
        for i, m in enumerate(METHODS):
            for j, dims in enumerate((2, 3)):
                ax = axes[i, j]
                for k, (pipe, (base, dark), mk) in enumerate((("gauss", PL.CAT_B, "o"), ("torch", PL.CAT_A, "s"))):
                    rows = [r for r in table if r["pipeline"] == pipe]
                    x = np.arange(len(rows)) + (k - 0.5) * 0.25
                    y = np.array([r[f"Lp{dims}d_{m}_nm"] for r in rows], float)
                    lo = np.array([r[f"Lp{dims}d_{m}_lo_nm"] for r in rows], float)
                    hi = np.array([r[f"Lp{dims}d_{m}_hi_nm"] for r in rows], float)
                    ax.errorbar(x, y, yerr=[np.clip(y - lo, 0, None), np.clip(hi - y, 0, None)], fmt=mk, ms=4, mfc=base, mec=dark,
                                mew=0.6, ecolor=dark, elinewidth=0.8, capsize=2.0, capthick=0.8, label=C.RECON_PIPELINE_NAMES[pipe])
                ax.axvline(len(names) - 1.5, color="0.6", lw=0.6)
                ax.set_title(f"{dims}D, {PZ.METHOD_LABEL[m]}", fontsize=9, fontweight="semibold")
                top = np.nanmax([r[k] for r in table for k in (f"Lp{dims}d_{m}_hi_nm", f"Lp{dims}d_{m}_nm")])
                ax.set_ylim(0, 1.06 * top)
                if j == 0:
                    ax.set_ylabel("$L_p$ (nm)")
                if i == 2:
                    ax.set_xticks(np.arange(len(names)))
                    ax.set_xticklabels(names, rotation=60, ha="right", fontsize=7)
        axes[0, 0].legend(loc="upper left", frameon=False)
        fig.savefig(path.with_suffix(".svg"))
        PL.save(fig, path)


def svg_inline(p):
    s = Path(p).read_text(encoding="utf-8")
    s = re.sub(r"<\?xml.*?\?>|<!DOCTYPE.*?>", "", s, flags=re.S)
    return re.sub(r'<svg ([^>]*?)width="[^"]*" height="[^"]*"', r'<svg \1style="width:100%;height:auto"', s, count=1)


def fmt(v, d=0):
    return "–" if v is None or not np.isfinite(v) else f"{v:.{d}f}"


def fig_div(pdf):
    pdf = Path(pdf)
    return f'<div class="fig">{svg_inline(pdf.with_suffix(".svg"))}<a href="{pdf.as_uri()}">PDF</a></div>'


def lp_cell(r, d, m):
    return f"{fmt(r[f'Lp{d}d_{m}_nm'])} ({fmt(r[f'Lp{d}d_{m}_lo_nm'])}–{fmt(r[f'Lp{d}d_{m}_hi_nm'])})"


def page(table, pooled):
    css = ("body{font-family:'Open Sans',Arial,sans-serif;max-width:1250px;margin:2em auto;color:#222;line-height:1.45}"
           "table{border-collapse:collapse;font-size:12.5px;margin:1em 0}td,th{border:1px solid #ccc;padding:3px 6px;text-align:right}"
           "th{background:#f2f2f2}td:first-child,td:nth-child(2){text-align:left}.grid{display:grid;grid-template-columns:1fr 1fr;gap:14px}"
           ".grid3{display:grid;grid-template-columns:1fr 1fr 1fr;gap:10px}"
           ".fig{border:1px solid #ddd;padding:6px}.fig a{font-size:12px}.note{color:#666;font-size:13px}h2{margin-top:1.6em}")
    head = ("<tr><th rowspan='2'>Rekonstruktion</th><th rowspan='2'>Bild</th><th rowspan='2'>Fibrillen</th><th rowspan='2'>lang + oben</th>"
            "<th rowspan='2'>vollständig</th><th rowspan='2'>Länge Median (nm)</th>"
            + "".join(f"<th colspan='2'>{SHORT_DE[m]}</th>" for m in METHODS) + "<th colspan='2'>cos, alle Fibrillen</th>"
            + f"<th colspan='{len(C.LP_KURTOSIS_S_NM)}'>Kurtosis 2D bei s (nm)</th></tr><tr>"
            + "<th>Lp 2D (nm)</th><th>Lp 3D (nm)</th>" * len(METHODS) + "<th>2D</th><th>3D</th>"
            + "".join(f"<th>{s:g}</th>" for s in C.LP_KURTOSIS_S_NM) + "</tr>")
    body = ""
    for r in table:
        body += (f"<tr><td>{C.RECON_PIPELINE_NAMES[r['pipeline']]}</td><td>{short_image(r['image'])}</td><td>{r['n_fibrils']}</td>"
                 f"<td>{r['n_selected']}</td><td>{r['n_selected_complete']}</td><td>{fmt(r['length_median_nm'])}</td>"
                 + "".join(f"<td>{lp_cell(r, d, m)}</td>" for m in METHODS for d in (2, 3))
                 + f"<td>{fmt(r['Lp2d_all_fibrils_cos_nm'])}</td><td>{fmt(r['Lp3d_all_fibrils_cos_nm'])}</td>"
                 + "".join(f"<td>{fmt(r.get(f'kurtosis_2d_{s:g}nm'), 1)}</td>" for s in C.LP_KURTOSIS_S_NM) + "</tr>")
    pool_txt = ""
    for p in C.LP_PIPELINES:
        r = pooled[p]
        pool_txt += (f"<tr><td>{C.RECON_PIPELINE_NAMES[p]}</td><td>{r['n_selected']}</td>"
                     + "".join(f"<td>{lp_cell(r, d, m)}</td>" for m in METHODS for d in (2, 3)) + "</tr>")
    pool_head = ("<tr><th rowspan='2'>Rekonstruktion</th><th rowspan='2'>Fibrillen</th>"
                 + "".join(f"<th colspan='2'>{NAME_DE[m]}</th>" for m in METHODS) + "</tr><tr>" + "<th>2D</th><th>3D</th>" * len(METHODS) + "</tr>")
    figs_pool = "".join(f"<h3>{C.RECON_PIPELINE_NAMES[p]}</h3><div class='grid3'>"
                        + "".join(fig_div(OUT / f"{PREFIX[m]}_gepoolt_{p}.pdf") for m in METHODS) + "</div>" for p in C.LP_PIPELINES)
    figs_img = ""
    for p in C.LP_PIPELINES:
        figs_img += f"<h3>{C.RECON_PIPELINE_NAMES[p]}</h3>"
        for im in C.NET_IMAGES:
            figs_img += f"<p><b>{short_image(im)}</b></p><div class='grid3'>" + "".join(fig_div(OUT / p / f"{PREFIX[m]}_{im}.pdf") for m in METHODS) + "</div>"
    g, t = pooled["gauss"], pooled["torch"]
    html = f"""<!DOCTYPE html><html lang="de"><head><meta charset="utf-8"><title>Persistenzlänge 2D und 3D</title><style>{css}</style></head><body>
<h1>Persistenzlänge der langen, obenliegenden Fibrillen (2D und 3D, drei Methoden)</h1>
<p class="note">Erstellt {time.strftime('%Y-%m-%d %H:%M')} mit <code>scripts/netzwerke/persistenzlaenge.py</code>, Modul <code>hydrosim.persistenz</code>.
Auftrag: <code>docs/task_persistenzlaenge.md</code>.</p>
<h2>1 Methode</h2>
<ol>
<li>Mittellinien: alle Rekonstruktionen der 9 Bilder (&lt; 2 nm/px), Gauss Simulation (Standard, zentrales Feld 829 × 553 nm) und Torch Simulation (Archiv, ganzes Bild).
3D = Mittellinie mit Tiefe, 2D = ihre Projektion in die Bildebene.</li>
<li>Auswahl (für alle Werte und Graphen): <b>lang</b> = xy-Konturlänge ≥ {C.LP_MIN_LENGTH_NM:g} nm; <b>obenliegend</b> = an keiner echten Kreuzung
(Schnitt der Mittellinien in xy) unter einer anderen Fibrille (Tiefe = Median ± {C.LP_CROSS_WINDOW_NM:g} nm um die Kreuzung).
Länge nur aus <b>vollständigen</b> Fibrillen (beide Enden ≥ {C.LP_EDGE_NM:g} nm im Feld).</li>
<li>Linien alle 1 nm abgetastet (2D: Bogenlänge in der Ebene, 3D: räumlich), alle Teilstücke der Konturlänge s jeder Fibrille. λ = 2 L<sub>p</sub> in 2D (Kette in der Ebene), λ = L<sub>p</sub> in 3D:
<ul><li><b>Richtungskorrelation</b>: ⟨cos θ(s)⟩ = A exp(−s/λ), Tangente über {C.LP_TANGENT_NM:g} nm.</li>
<li><b>MSED</b>: ⟨R²(s)⟩ = 2λ [s − λ(1 − e<sup>−s/λ</sup>)] + c.</li>
<li><b>MSMD</b>: ⟨δ²(s)⟩ = ⟨R²(s/2)⟩ − ⟨R²(s)⟩/4 + c (δ = Abstand der Kontur-Mitte von der Sekanten-Mitte; für s ≪ L<sub>p</sub> in 2D s³/(48 L<sub>p</sub>)).</li></ul>
c ≥ 0 nimmt das Lagerauschen der Mittellinien auf (wie A beim Kosinus). Fit {C.LP_TANGENT_NM:g} &lt; s ≤ {C.LP_FIT_MAX_NM:g} nm, Abstände mit ≥ {C.LP_MIN_PAIRS} Paaren,
68-%-Intervall: Bootstrap über die Fibrillen ({C.LP_N_BOOT}×).</li>
<li>Tests mit bekannter Antwort (Wurmketten L<sub>p</sub> 60 / 150 nm, 2D und 3D): alle drei Methoden innerhalb von 1–5 %.</li>
<li>2D-Äquilibrierungstest (wie Easyworm2): Kurtosis ⟨Δθ⁴⟩/⟨Δθ²⟩² der Winkeländerung über s. ≈ 3 = Ketten liegen flach (2D-Formel gilt);
≫ 3 bei kleinen s = 3D-Ketten in Projektion (2D-Werte unterschätzen L<sub>p</sub> dann um den Faktor ~0,35–0,45; Simulation mit den gemessenen Längen).
Wurmketten L<sub>p</sub> 100 nm: flach 2,9 / 2,9, projiziert 9,5 / 3,9 bei s = 10 / 40 nm.</li>
<li>Easyworm2-Eingabedateien (Format von Easyworm1, nachgebaut und am Beispieldatensatz des Easyworm-Repositorys auf 10<sup>−6</sup> nm geprüft) in
<code>{C.LP_EASYWORM_OUT}</code>; Easyworm2 braucht MATLAB oder die MATLAB Runtime R2020a.</li>
</ol>
<h2>2 Gepoolt</h2>
<table>{pool_head}{pool_txt}</table>
{figs_pool}
{fig_div(OUT / "lp_uebersicht.pdf")}
<h2>3 Tabelle je Bild</h2>
<table>{head}{body}</table>
<p class="note">„alle Fibrillen“ = alle Fibrillen des Bildes, Richtungskorrelation, nur zum Vergleich (nicht in den Graphen).</p>
<h2>4 Je Bild</h2>
{figs_img}
<p class="note">PDF, SVG und CSV in <code>{OUT}</code>.</p></body></html>"""
    PAGE.write_text(html, encoding="utf-8")
    idx = PAGE.parent / "00_Inhaltsverzeichnis.html"
    s = idx.read_text(encoding="utf-8")
    row = (f'<tr><td>2026-12-15</td><td><a href="{PAGE.name}">Persistenzlänge 2D und 3D (lange, obenliegende Fibrillen)</a></td>'
           f'<td>Richtungskorrelation, MSED und MSMD, je Bild und gepoolt, Gauss und Torch. Gepoolt Gauss 2D: cos {fmt(g["Lp2d_cos_nm"])}, '
           f'MSED {fmt(g["Lp2d_msed_nm"])}, MSMD {fmt(g["Lp2d_msmd_nm"])} nm; Torch 2D: {fmt(t["Lp2d_cos_nm"])} / {fmt(t["Lp2d_msed_nm"])} / '
           f'{fmt(t["Lp2d_msmd_nm"])} nm.</td><td>nur lokal</td></tr>')
    pat = re.compile(r'<tr><td>[^<]*</td><td><a href="' + re.escape(PAGE.name) + r'">.*?</tr>', re.S)
    s = pat.sub(lambda m: row, s) if pat.search(s) else s.replace("</tbody></table>", row + "\n</tbody></table>", 1)
    idx.write_text(s, encoding="utf-8")


def main():
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    Path(C.LP_EASYWORM_OUT).mkdir(parents=True, exist_ok=True)
    (Path(C.LP_EASYWORM_OUT) / "LIESMICH.txt").write_text(EASYWORM_README, encoding="utf-8")
    table, fib_rows, pooled, result = [], [], {}, {"settings": {k: getattr(C, k) for k in (
        "LP_MIN_LENGTH_NM", "LP_TOP_MAX_UNDER", "LP_CROSS_WINDOW_NM", "LP_EDGE_NM", "LP_TANGENT_NM", "LP_FIT_MAX_NM", "LP_MIN_PAIRS",
        "LP_N_BOOT", "LP_KURTOSIS_S_NM", "LP_EASYWORM_INTERVAL_NM")}, "images": {}, "pooled": {}}
    nan_ref = ({"Lp": np.nan}, {"Lp": np.nan})
    for pipe in C.LP_PIPELINES:
        (OUT / pipe).mkdir(parents=True, exist_ok=True)
        pool, pool_rows = [], []
        for im in C.NET_IMAGES:
            net = NW.network(im, pipe)
            rows, sel, res, ref = analyse_network(net, OUT / pipe)
            pool += sel
            pool_rows += rows
            tr = table_row(pipe, im, rows, res, ref)
            table.append(tr)
            fib_rows += [{"pipeline": pipe, "image": im, **r} for r in rows if r["long"]]
            result["images"][f"{pipe}/{im}"] = {"methods": {f"{m}_{d}d": PZ.summary(res[(m, d)]) for m in METHODS for d in (2, 3)},
                                                "lengths": length_stats(rows), "kurtosis_2d": res["kurtosis"],
                                                "all_fibrils_cos": {"2d": PZ.summary(ref[0]), "3d": PZ.summary(ref[1])}}
            print(f"{pipe:6s} {im:22s} {tr['n_selected']:3d}/{tr['n_fibrils']:4d} selected; Lp 2D cos/MSED/MSMD "
                  f"{fmt(tr['Lp2d_cos_nm'])}/{fmt(tr['Lp2d_msed_nm'])}/{fmt(tr['Lp2d_msmd_nm'])}, 3D "
                  f"{fmt(tr['Lp3d_cos_nm'])}/{fmt(tr['Lp3d_msed_nm'])}/{fmt(tr['Lp3d_msmd_nm'])} nm", flush=True)
        res = PZ.all_methods(pool)
        res["kurtosis"] = PZ.angle_kurtosis(pool)
        PZ.write_easyworm(Path(C.LP_EASYWORM_OUT) / f"{pipe}_gepoolt_ew1.mat", pool)
        ls = length_stats(pool_rows)
        figures(res, OUT, f"gepoolt_{pipe}",
                f"{C.RECON_PIPELINE_NAMES[pipe]}, {len(C.NET_IMAGES)} images pooled\n{len(pool)} long, top-lying fibrils"
                + (f"\ncomplete: {ls['n']}, length median {ls['median']:.0f} nm" if ls["n"] else ""))
        write_csv(OUT / f"lp_gepoolt_{pipe}_kurve.csv", curve_rows(res))
        tr = table_row(pipe, "pooled", pool_rows, res, nan_ref)
        table.append(tr)
        pooled[pipe] = tr
        result["pooled"][pipe] = {"methods": {f"{m}_{d}d": PZ.summary(res[(m, d)]) for m in METHODS for d in (2, 3)}, "lengths": ls,
                                  "kurtosis_2d": res["kurtosis"],
                                  "n_fibrils": len(pool)}
        print(f"{pipe} pooled: {len(pool)} fibrils; Lp 2D cos/MSED/MSMD {fmt(tr['Lp2d_cos_nm'])}/{fmt(tr['Lp2d_msed_nm'])}/"
              f"{fmt(tr['Lp2d_msmd_nm'])}, 3D {fmt(tr['Lp3d_cos_nm'])}/{fmt(tr['Lp3d_msed_nm'])}/{fmt(tr['Lp3d_msmd_nm'])} nm", flush=True)
    write_csv(OUT / "lp_tabelle.csv", table)
    write_csv(OUT / "lp_fibrillen.csv", fib_rows)
    (OUT / "lp_ergebnis.json").write_text(json.dumps(result, indent=1, default=float), encoding="utf-8")
    figure_overview(table, OUT / "lp_uebersicht.pdf")
    page(table, pooled)
    print(f"done in {time.time() - t0:.0f} s; page {PAGE}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
