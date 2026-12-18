"""
Overview page of all Grafiken_Data figures (user, 2026-12-07; HTML result pages as in the earlier tasks). Reads only the outputs of the
other scripts of this folder (figures, sidecar .json, data .csv) and writes GD_OUT/_Uebersicht/: index.html plus previews rendered from
the PDFs with PyMuPDF (display only; the PDFs stay the figures; every plate links to its PDF). New version (user, 2026-12-10; 2026-12-13
"für die Dissertationsbilder ausschließlich der Gauss"): the diffusion sections rek3 / rek4 show abb_rek3_diffusion_lambda.py (3D
simulation = Gauss Simulation only; the Torch/Gauss comparison stays on HTML page 38); the sections of the
V1-only scripts moved to obsolete/grafiken_data (abb_rek3, abb_amsden_3d, abb_aufblaehung_diffusion) are gone. Previews are crisp (user, 2026-12-08:
"generell alle Grafiken als PDF ... So werden die crisp"): plots as SVG (vector, text as paths), pages with an embedded raster
(microscopy, 3D render) as PNG at PREVIEW_PX. A standalone copy with the previews embedded goes to HTML_COPY (results/HTML_Seiten).
Run after alle_grafiken.py.

Run from file: scripts/grafiken_data/uebersicht_html.py
"""
import html
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import _common as K  # noqa: E402

C = K.C
OUT = C.GD_OUT / "_Uebersicht"
PREVIEW_PX = 2800            # display only: width of the PNG previews of raster pages (2x the page width for high-dpi screens)
HTML_COPY = C.OUTPUT_ROOT / "HTML_Seiten" / "33_grafiken_data_uebersicht.html"   # standalone copy (previews embedded)


def preview(src, name):
    """Preview of page 1 of a PDF figure: SVG for vector pages, PNG PREVIEW_PX wide for pages with an embedded raster.
    Returns (preview file name, link to the PDF relative to OUT)."""
    import os
    import pymupdf
    src = Path(src)
    if src.suffix != ".pdf":
        raise ValueError(f"{src}: figures are PDF (user, 2026-12-08)")
    for old in OUT.glob(f"{name}.*"):
        old.unlink()
    page = pymupdf.open(src)[0]
    if page.get_images():
        dst = OUT / f"{name}.png"
        zoom = PREVIEW_PX / page.rect.width
        page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom)).save(dst)
    else:
        dst = OUT / f"{name}.svg"
        dst.write_text(page.get_svg_image(text_as_path=True), encoding="utf-8")
    return dst.name, Path(os.path.relpath(src, OUT)).as_posix()


def js(folder, name):
    return json.loads((K.folder(folder) / f"{name}.json").read_text(encoding="utf-8"))


def csv(folder, name):
    return pd.read_csv(K.folder(folder) / f"{name}.csv", encoding="utf-8-sig")


def section(sid, title, shows, img, alt, finding, files):
    fl = "".join(f"<li><code>{html.escape(f)}</code></li>" for f in files)
    return f"""<section class="band fig-sec" id="{sid}">
<div class="req"><h2>{html.escape(title)}</h2><p class="shows">Zeigt: {html.escape(shows)}</p></div>
<figure class="plate"><a href="{html.escape(img[1])}" title="PDF öffnen"><img src="{img[0]}" alt="{html.escape(alt)}" loading="lazy"></a>
<figcaption><a href="{html.escape(img[1])}">PDF öffnen</a></figcaption></figure>
<div class="note"><p>{finding}</p><details><summary>Dateien</summary><ul>{fl}</ul></details></div>
</section>"""


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    s2 = js("sem", "abb_sem2_porengroessen_20_42")
    r = {x["quantity"]: x for x in s2["ratios"]}
    dm = r["HyPoPy d_EDM, mean of thresholds"]
    lo, hi = C.GD_EXPECTED_RATIO_42_20
    s3 = js("sem", "abb_sem3_porenerkennung")["counts"]
    kk = csv("recon", "abb_rek2_kennwerte").set_index("quantity")
    k, ksd = pd.to_numeric(kk["mean"], errors="coerce"), pd.to_numeric(kk["sd"], errors="coerce")
    n_rec = len([c for c in kk.columns if c not in ("mean", "sd", "min", "max")])
    a41 = csv("sem", "abb_sem4_abb41_kennwerte")
    a41j = js("sem", "abb_sem4_abb41_randkorrektur")
    a3d = a41[a41["quantity"].str.startswith("3D local thickness")]
    a41 = a41[a41["quantity"] == "HyPoPy d_EDM"].set_index("case")
    r1 = js("recon", "abb_rek1_netzwerk")
    ls = js("scales", "tab_laengenskalen")
    st3 = js("scales", "abb_laengenskalen_streckung")
    fx = lambda v: "–" if v is None or v != v else f"{v:.1f}"  # noqa: E731
    pipe = C.RECON_PIPELINE_NAMES[C.RECON_PIPELINE]
    rd = js("recon", "abb_rek3_diffusion_lambda")      # dissertation diffusion figures (abb_rek3_diffusion_lambda.py, 3D simulation only)
    rt = pd.DataFrame(rd["table"])
    lp6 = js("recon", "abb_rek6_persistenzlaenge_msed")   # dissertation Lp by MSED (abb_rek6_persistenzlaenge_msed.py)
    secs = [
        section("sem1", "SEM 1 · Lyo und CPD desselben Gels", "Lyo zeigt Mikrometerporen, CPD ein Nanofibrillennetzwerk; die "
                "Präparation bestimmt, was man sieht.", preview(K.folder("sem") / "abb_sem1_lyo_vs_cpd_detail.pdf", "sem1"),
                "Lyo-SEM-Bild mit Mikrometerporen neben CPD-SEM-Bildern mit Fibrillennetz",
                "20 mg/mL. Lyo 1500× (Maßstab 50 µm), CPD 350 kx (200 nm) und 500 kx (100 nm); nur CPD-Bilder ≤ 2 nm/px (Nutzer 2026-12-10). Die Variante ohne Detailbild liegt als "
                "<code>abb_sem1_lyo_vs_cpd.pdf</code> daneben.",
                ["01_SEM_Praeparation/abb_sem1_lyo_vs_cpd.pdf", "…_detail.pdf", "abb_sem1_panel_*.pdf", "abb_sem1_bilddaten.csv"]),
        section("sem2", "SEM 2 · Porengrößen CPD 20 und 42 mg/mL", "Das höher konzentrierte Gel hat größere Poren, entgegen der "
                "Erwartung, also ein Präparationsartefakt.", preview(K.folder("sem") / "abb_sem2_porengroessen_20_42.pdf", "sem2"),
                "Verteilungen der freien Wegstrecke und Verhältnis 42 zu 20 mg/mL gegen den erwarteten Bereich",
                f"d<sub>EDM</sub> (Mittel beider Schwellen) 20 mg/mL {dm['mean_20_nm']:.1f} nm, 42 mg/mL {dm['mean_42_nm']:.1f} nm; "
                f"Verhältnis <b>{dm['ratio_42_20']:.2f} ± {dm['ratio_err']:.2f}</b>, erwartet {lo:.2f}–{hi:.2f}. Beide Schwellen und "
                "die Local Thickness geben dasselbe Verhältnis. Werte mit dem aktuellen HyPoPy (Randkorrektur seit 2026-11-20); der "
                "gespeicherte Lauf vom 2026-10-08 liegt um 3 px höher.",
                ["01_SEM_Praeparation/abb_sem2_porengroessen_20_42.pdf", "abb_sem2_verhaeltnis / _bildfelder / _bilder / "
                 "_verteilungen / _histogramme (.csv)"]),
        section("sem3", "SEM 3 · Erkannte Poren im CPD-Bild", "Die automatische Analyse erfasst jeden Porenpixel.",
                preview(K.folder("sem") / "abb_sem3_porenerkennung.pdf", "sem3"),
                "CPD-Bild mit eingefärbten Porenpixeln beider Schwellen und Ausschnittvergrößerung",
                f"Lose Schwelle {100 * s3[0]['pore_fraction']:.1f} % Porenpixel, restriktive {100 * s3[1]['pore_fraction']:.1f} % "
                "(gespeicherter HyPoPy-Lauf: gleiche Anteile auf 0,1 %). Der Ausschnitt rechts zeigt einzelne Pixel.",
                ["01_SEM_Praeparation/abb_sem3_porenerkennung.pdf", "abb_sem3_porenerkennung_daten.csv"]),
        section("abb41", "SEM 4 · Abb. 41 mit Randkorrektur und 3D-Simulation", "Porengrößen aller Bildfelder (Lyo, CPD 20 und "
                "42 mg/mL) mit HyPoPys Randkorrektur, daneben die 3D-Kavität der Rekonstruktionen beider Konzentrationen.",
                preview(K.folder("sem") / "abb_sem4_abb41_randkorrektur.pdf", "abb41"),
                "Abb. 41 im HyPoPy-Layout mit randkorrigierten Porendurchmessern",
                "d<sub>EDM</sub> (Mittel ± SD der Bildfelder), neu statt gespeichert: " + "; ".join(
                    f"{c.replace('CPT', 'CPD')} <b>{a41.loc[c, 'mean_nm']:.1f} ± {a41.loc[c, 'sd_nm']:.1f} nm</b> "
                    f"(bisher {a41.loc[c, 'mean_stored_nm']:.1f}, {a41.loc[c, 'change_pct']:+.0f} %)" for c in a41.index)
                + ". 3D-Simulation (unveränderte Rekonstruktion, λ = 1), Kavität = 3D Local Thickness (Volumenmittel) je Netzwerk: "
                + "; ".join(f"{r['case'].replace('3D simulation ', '')} <b>Median {r['median_nm']:.0f} nm</b>, "
                            f"{r['min_nm']:.0f}–{r['max_nm']:.0f} nm ({int(r['n_fields'])} Netzwerke)" for _, r in a3d.iterrows())
                + (f" (<b>noch offen: {', '.join(a41j['sim_3d_missing'])}</b>)" if a41j["sim_3d_missing"] else "")
                + ". In der Abbildung nur die Einzelnetzwerke, ohne Mittelwert. Layout von HyPoPys Abb.-41-Funktion, hier nachgebaut "
                "um die 3D-Spalten; Local Thickness der SEM-Bilder unverändert.",
                ["01_SEM_Praeparation/abb_sem4_abb41_randkorrektur.pdf", "abb_sem4_abb41_kennwerte / _bildfelder / _bilder / _3d "
                 "(.csv)"]),
        section("rek1", "Rekonstruktion 1 · Netzwerkausschnitt", "Aufbau aus Fibrillen, Fibrillenlänge und -dicke.",
                preview(K.folder("recon") / "abb_rek1_netzwerk.pdf", "rek1"), "3D-Ansicht der rekonstruierten Fibrillen mit "
                "Histogrammen von Länge und Breite",
                f"Bild 013, {r1['n_fibrils']} Fibrillen, Länge Median {r1['length_median_nm']:.0f} nm (90 % < "
                f"{r1['length_p90_nm']:.0f} nm). Scheinbare Breite (FWHM, mit Pt) Median "
                f"{r1['fwhm_median_without_fit_limits_nm']:.1f} nm ohne die {r1['rods_at_fit_limit']} Rods an der Fit-Grenze.",
                ["02_Rekonstruktion_3D/abb_rek1_netzwerk.pdf", "abb_rek1_netzwerk_3d.pdf", "abb_rek1_fibrillenlaengen / "
                 "_fibrillendicken (.csv)"]),
        section("rek2", "Rekonstruktion 2 · Kavität und Hals", "Porenkennwerte des getrockneten Netzwerks in 3D.",
                preview(K.folder("recon") / "abb_rek2_porenkennwerte_3d.pdf", "rek2"), "Zwei Verteilungen der Porenkennwerte",
                f"Alle {n_rec} Rekonstruktionen (013 dunkel, Fläche = gemittelte Verteilung). Mittel ± SD über die Netzwerke: Kavität "
                f"(Local Thickness, Volumenmittel) {k['Cavity, local thickness mean (volume weighted)']:.0f} ± "
                f"{ksd['Cavity, local thickness mean (volume weighted)']:.0f} nm, Porenkörper (Median) "
                f"{k['Cavity, pore bodies median (number weighted)']:.0f} nm, Perkolationshals "
                f"{k['Neck, percolation throat (mean x, y, z)']:.0f} ± {ksd['Neck, percolation throat (mean x, y, z)']:.0f} nm. "
                "Die Maschenweite der 3D-Netzwerke ist der Amsden-ξ der simulierten Diffusion (Längenskalen).",
                ["02_Rekonstruktion_3D/abb_rek2_porenkennwerte_3d.pdf", "abb_rek2_kavitaet / _poren / _hals / "
                 "_kennwerte (.csv)"]),
        section("skalen", "Längenskalen · nativ und getrocknet", "Die nativen Methoden liegen bei einigen zehn Nanometern, Lyo weit "
                "darüber, CPD dazwischen.", preview(K.folder("scales") / "abb_laengenskalen.pdf", "skalen"),
                "Alle Längenskalen auf logarithmischer Achse",
                f"Lyo liegt um den Faktor <b>{ls['lyo_over_native_median']:.0f}</b> über dem Median der nativen Werte, also etwa "
                f"{np.log10(ls['lyo_over_native_median']):.1f} Größenordnungen. Amsden-ξ mit r<sub>f</sub> = {C.GD_AMSDEN_RF_NM:g} nm, "
                f"FRAP-Sonde d = {C.GD_FRAP_PROBE_D_NM:g} nm, Gel {C.GD_FRAP_CONC_MG_ML} mg/mL; Lyo randkorrigiert. Marker nach Größe: Quadrat Maschenweite, Kreis "
                "Cavity bzw. Porendurchmesser, Dreieck Throat; eine Zeile je Methode und Konzentration. 3D: Cavity (Local Thickness, "
                "Volumenmittel) und Throat (Median der Porennetz-Hälse) der nativen Netzwerke, Mittel der Rekonstruktionen "
                "von 20 und 42 mg/mL, BSE- und SE-Bilder getrennt; Maschenweite = Amsden-ξ, gefittet an das über die Netzwerke gemittelte simulierte "
                "D<sub>eff</sub>/D<sub>0</sub> aller Teilchen nach 0,3 s, nur 20 mg/mL, "
                f"die Netzwerke mit vollständiger Diffusion ({pipe}; 42 mg/mL: Torch Simulation, V1-Archiv). Ohne Local Thickness der SEM-Bilder, Porenkörper und Perkolationshals. Amsden-ξ "
                "ist ein radiusartiger Modellparameter.",
                ["03_Laengenskalen/tab_laengenskalen.csv/.tex", "abb_laengenskalen.pdf", "tab_3d_kennwerte / "
                 "_netzwerke (.csv)"]),
        section("streckung", "Längenskalen · 3D-Netzwerk nativ und um 30 % gestreckt", "Maschenweite (Amsden-ξ) und Cavity der rekonstruierten "
                "Netzwerke beim Strecken, neben der SPT-Maschenweite.",
                preview(K.folder("scales") / "abb_laengenskalen_streckung.pdf", "streckung"),
                "Maschenweite und Cavity von 20 und 42 mg/mL, nativ und gestreckt, mit Amsden-ξ aus SPT auf derselben Achse wie Lyo",
                "Gleiche logarithmische Achse wie die Längenskalen mit Lyo. BSE- und SE-Bilder in eigenen Zeilen. 20 mg/mL: Amsden-ξ aus "
                f"den Netzwerken der Gruppe mit vollständiger 0,3-s-Diffusion ({pipe}, Bilder &lt; 2 nm/px), Cavity aus allen der Gruppe; "
                "42 mg/mL: nur Cavity, ohne Diffusion. Faktoren: " + "; ".join(
                    f"{k.replace('Amsden ξ (simulated diffusion)', 'Amsden-ξ')} ×{v:.2f}" for k, v in st3.get("ratio_expanded_over_native", {}).items())
                + f" (gestreckt / nativ). SPT-Amsden-ξ {st3.get('spt_xi_nm', float('nan')):.1f} nm als gepunktete Linie.",
                ["03_Laengenskalen/abb_laengenskalen_streckung.pdf", "abb_laengenskalen_streckung_daten.csv"]),
        section("rek3", f"Rekonstruktion 3 · Amsden-Fit der {C.GD_DIFF_SIM_LABEL}, λ = 1 und 1,2",
                "Simulierte Diffusion im unveränderten und im um 20 % gestreckten Netzwerk neben SPT, in einem Graphen.",
                preview(K.folder("recon") / "abb_rek3_amsden_lambda.pdf", "rek3"),
                "D_eff/D0 gegen Partikeldurchmesser mit Amsden-Kurven bei λ = 1 und 1,2 und SPT",
                f"{C.GD_LONG_T_SIM_S:g}-s-BD, {len(C.NET_IMAGES)} Netzwerke &lt; 2 nm/px (nur {pipe}, in den Grafiken „{C.GD_DIFF_SIM_LABEL}“), "
                f"r<sub>f</sub> = {C.GD_AMSDEN_RF_NM:g} nm, Abbruch bei D/D0 ≤ {C.NET_STUCK_RATIO:g}. ξ<sub>mob</sub>: "
                + "; ".join(f"λ = {r['lambda']:g} <b>{r['xi_mob_sim_nm']:.1f} ± {r['xi_mob_sim_fit_err_nm']:.1f} nm</b>" for _, r in rt.iterrows()
                            if isinstance(r["lambda"], (int, float)))
                + f"; SPT {rd['spt_xi_nm'][0]:.1f} ± {rd['spt_xi_nm'][1]:.1f} nm. Tabelle λ, Proteinanteil, ξ<sub>mob</sub> ± Fehler, "
                "HyPoPy-Porengröße d<sub>EDM</sub> der 3D-Schnitte: <code>tab_rek_diffusion_lambda.csv</code>. "
                "Vergleich Torch/Gauss: HTML-Seite 38; r<sub>f</sub> 4 gegen 5 nm: Seite 42.",
                ["02_Rekonstruktion_3D/abb_rek3_amsden_lambda.pdf", "abb_rek3_amsden_lambda_daten.csv", "tab_rek_diffusion_lambda.csv",
                 "abb_rek3_diffusion_lambda.json"]),
        section("rek4", f"Rekonstruktion 4 · D_eff,sim / D_eff,SPT gegen λ", "Wie weit das Netzwerk gestreckt werden muss, "
                "damit die simulierte Diffusion die SPT-Messung trifft.",
                preview(K.folder("recon") / "abb_rek4_deff_sim_spt.pdf", "rek4"),
                "Verhältnis simuliert zu gemessen für 35 und 50 nm gegen λ, Linie bei 1",
                "Simuliert 35 / 50 nm gegen SPT 34,8 / 50,5 nm (DLS), Fehler aus SEM der Netzwerke und SPT-Fehler. "
                + "; ".join(f"{r['particle_dls_nm']:g} nm, λ = {r['lambda']:g}: <b>{r['ratio_sim_over_spt']:.2f} ± {r['ratio_err']:.2f}</b>"
                            for r in rd["ratio_sim_over_spt"]) + ".",
                ["02_Rekonstruktion_3D/abb_rek4_deff_sim_spt.pdf", "abb_rek4_deff_sim_spt_daten.csv"]),
        section("rek6", "Rekonstruktion 6 · Persistenzlänge aus dem mittleren Abstandsquadrat (MSED)",
                "⟨R²(s)⟩ der langen, obenliegenden Fibrillen aller Bilder gepoolt, 2D und 3D, mit Wurmketten-Fit; daneben log-log.",
                preview(K.folder("recon") / "abb_rek6_msed.pdf", "rek6"),
                "Mittleres Abstandsquadrat gegen Konturabstand, 2D und 3D, mit Fit und geradem Stab",
                f"{pipe}, {len(lp6['images'])} Bilder &lt; 2 nm/px, {lp6['n_fibrils']} Fibrillen (Nutzer 2026-12-15: MSED, Gauss gepoolt). "
                + "; ".join(f"L<sub>p</sub> {d.upper()} <b>{lp6[d]['Lp_nm']:.0f} ± {lp6[d]['Lp_sd_nm']:.0f} nm</b>" for d in ("2d", "3d"))
                + " (± SD des Bootstraps über die Fibrillen). Log-log-Fassung: <code>abb_rek6_msed_log.pdf</code>. Alle Werte, Unsicherheiten "
                "und Erläuterungen: <code>abb_rek6_msed_daten.csv</code>.",
                ["02_Rekonstruktion_3D/abb_rek6_msed.pdf", "abb_rek6_msed_log.pdf", "abb_rek6_msed_daten.csv",
                 "abb_rek6_persistenzlaenge_msed.json"]),
    ]
    nav = "".join(f'<a href="#{i}">{t}</a>' for i, t in (("sem1", "SEM 1"), ("sem2", "SEM 2"), ("sem3", "SEM 3"), ("abb41", "Abb. 41"),
                                                           ("rek1", "Rek 1"),
                                                           ("rek2", "Rek 2"), ("skalen", "Längenskalen"), ("streckung", "Streckung"),
                                                           ("rek3", "Rek 3 Amsden"), ("rek4", "Rek 4 Sim/SPT"),
                                                           ("rek6", "Rek 6 Lp")))
    page = TEMPLATE.replace("{NAV}", nav).replace("{SECTIONS}", "\n".join(secs)).replace("{RATIO}", f"{dm['ratio_42_20']:.2f}") \
        .replace("{FAC}", f"{ls['lyo_over_native_median']:.0f}").replace("{PIPE}", pipe) \
        .replace("{XI1}", fx(rd["xi_mob_nm"]["1.0"][0])).replace("{XI12}", fx(rd["xi_mob_nm"]["1.2"][0])) \
        .replace("{OUT}", html.escape(str(C.GD_OUT)))
    (OUT / "index.html").write_text(page, encoding="utf-8")
    print(f"  page   {OUT / 'index.html'}")
    HTML_COPY.write_text(standalone(page), encoding="utf-8")
    print(f"  copy   {HTML_COPY} (previews embedded)")


def standalone(page):
    """Copy of the page that works from any folder: previews as data URIs, PDF links as absolute file URIs."""
    import base64
    import re

    def img(m):
        f = OUT / m.group(1)
        mime = "image/svg+xml" if f.suffix == ".svg" else "image/png"
        return f'src="data:{mime};base64,{base64.b64encode(f.read_bytes()).decode()}"'

    def link(m):
        return f'href="{(OUT / html.unescape(m.group(1))).resolve().as_uri()}"'

    page = re.sub(r'src="([^"/:]+\.(?:svg|png))"', img, page)
    return re.sub(r'href="(\.\./[^"]+\.pdf)"', link, page)


TEMPLATE = """<!DOCTYPE html>
<html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Grafiken_Data Übersicht</title>
<meta name="claude:search" content="Übersicht der Dissertationsabbildungen zu SEM-Präparation, 3D-Rekonstruktion, Längenskalen und Aufblähung eines Fibrillen-Hydrogels. Jede Abbildung mit Anforderung, Befund und Dateiliste, auf weißen Bildtafeln wie ein Korrekturbogen.">
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Open+Sans:wght@400;600;700&display=swap" rel="stylesheet">
<style>
/* VOICE clinical, quiet: a proof sheet of thesis figures
   IDEA the printer's proof: each figure on a white plate with its brief in the margin
   PICTURE the figures themselves, large, on white plates
   COLOUR white / deep slate ground, teal #2A6666 (native) and amber #A6672D (dried) from the figures
   TYPE Open Sans as in the figures; LAYOUT brief left, plate right, notes under; stacked on phones */
:root{color-scheme:light dark;--bg:light-dark(#ffffff,#13191c);--ink:light-dark(#1b2428,#e6ecee);--mute:light-dark(#56656b,#9fb0b6);
--teal:light-dark(#2A6666,#6fbfbf);--amber:light-dark(#A6672D,#e3a768);--rule:light-dark(#d9e1e3,#2c373b);--plate:#ffffff}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 "Open Sans",system-ui,sans-serif;overflow-x:clip}
.band{padding:clamp(24px,4vw,56px) max(5vw,16px);max-width:1340px;margin:0 auto}
header.band{border-bottom:1px solid var(--rule)}
h1{font-size:clamp(28px,4vw,44px);line-height:1.08;margin:0 0 14px;text-wrap:balance;font-weight:700}
.lead{max-width:70ch;color:var(--mute);margin:0 0 22px}
.keys{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:14px}
.key{border-top:3px solid var(--teal);padding-top:8px}.key.d{border-color:var(--amber)}
.key b{display:block;font-size:30px;line-height:1.1}.key span{color:var(--mute);font-size:14px}
nav.scroll{display:flex;gap:18px;overflow-x:auto;padding:12px max(5vw,16px);border-bottom:1px solid var(--rule);font-size:14px;
position:sticky;top:0;background:var(--bg);z-index:2}
nav a{color:var(--teal);text-decoration:none;white-space:nowrap;font-weight:600}nav a:focus-visible{outline:2px solid var(--amber)}
.fig-sec{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,2.6fr);gap:12px 36px;border-bottom:1px solid var(--rule)}
.req{grid-row:span 2}.req h2{font-size:22px;line-height:1.2;margin:0 0 8px}.shows{color:var(--mute);margin:0}
.plate{margin:0;background:var(--plate);border-radius:4px;padding:14px;box-shadow:0 1px 3px rgb(0 0 0/.12)}
.plate img{display:block;width:100%;height:auto}.plate figcaption{font-size:13px;text-align:right;margin-top:4px}
.plate figcaption a{color:#2A6666}
.note p{margin:4px 0 6px;max-width:80ch}.note summary{cursor:pointer;color:var(--teal);font-size:14px;min-height:28px}
.note ul{margin:6px 0;padding-left:20px;font-size:14px;color:var(--mute)}code{overflow-wrap:anywhere;font-size:13px}
footer{color:var(--mute);font-size:14px}
html{scroll-padding-top:60px}
@media(max-width:800px){.fig-sec{grid-template-columns:minmax(0,1fr)}.req{grid-row:auto}.plate{padding:6px}}
@media(max-width:900px){nav.scroll{position:static}}
</style></head><body>
<header class="band">
<h1>Präparation bestimmt die Porengröße: getrocknete Strukturen weichen vom nativen Gel ab</h1>
<p class="lead">Abbildungen und Tabellen aus <code>scripts/grafiken_data</code> (2026-12-07). Jede Tafel zeigt die Vorschau der
gespeicherten Datei (Klick öffnet das PDF); alle Abbildungen liegen als PDF, alle Daten als CSV und PDF in <code>{OUT}</code>.</p>
<div class="keys">
<div class="key d"><b>{RATIO}</b><span>Porenverhältnis 42/20 mg/mL (CPD), erwartet 0,58–0,69</span></div>
<div class="key d"><b>×{FAC}</b><span>Lyo-Poren gegenüber den nativen Längenskalen</span></div>
<div class="key"><b>ξ = {XI1} nm</b><span>Amsden-Maschenweite der simulierten Diffusion, λ = 1 (3D simulation)</span></div>
<div class="key"><b>ξ = {XI12} nm</b><span>dasselbe bei +20 % Streckung, λ = 1,2 (3D simulation)</span></div>
</div></header>
<nav class="scroll">{NAV}</nav>
{SECTIONS}
<footer class="band">Erzeugt von <code>scripts/grafiken_data/uebersicht_html.py</code> aus den gespeicherten Ergebnissen; Vorschaubilder
dienen nur der Anzeige.</footer>
</body></html>
"""


if __name__ == "__main__":
    main()
