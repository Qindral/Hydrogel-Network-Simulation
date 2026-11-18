"""report.md for the whole image (German, language of the user); numbers from report_full.py."""
from __future__ import annotations

import numpy as np

from .. import config as C


def _wq(x, w, q):
    o = np.argsort(x)
    cw = np.cumsum(w[o]) / w.sum()
    return float(np.interp(q, cw, x[o]))


def write_report(out, cl, si, comp, unc, prof, rows, law, g_nat, D, z_top, fac, res, tiled=None):
    lens = np.array([e["rod"].length_nm for e in prof])
    beyond = [e for e in prof if e["beyond"]]
    lb = sum(e["rod"].length_nm for e in beyond)
    prof_all, prof = prof, [e for e in prof if not e["beyond"]]
    z_all = np.concatenate([e["z"] for e in prof])
    w_all = np.concatenate([np.full(len(e["z"]), e["rod"].length_nm / len(e["z"])) for e in prof])
    zrel = (z_all - z_top) * fac
    over = float(w_all[z_all < 0].sum() / w_all.sum())
    q = {p: _wq(zrel, w_all, p) for p in (0.1, 0.25, 0.5, 0.75, 0.9)}
    sd_b = np.array([e["mean_sd"] for e in prof]) * fac
    sd_r = np.array([e["mean_sd_renderer"] for e in prof]) * fac
    sd_t = np.array([e["mean_sd_total"] for e in prof]) * fac
    cmp_ = [r for r in cl["comparison"] if r["length_px"] > 30]
    win = si.window.cpu().numpy().reshape(res.shape)
    big = float(np.mean(np.abs(res[win]) > 3))
    L = []
    L.append(f"""# SEM-Renderer auf dem Gesamtbild 20mg_50nm_500kx_013

Auftrag: `docs/task_sem_rod_full_image.md`. Erzeugt von `scripts/1_reconstruction/sem_rod_full_image.py`.
Der Renderer aus Iteration 1 (`Rekonstruktion_Iteration1`) ist fest: Gesetz „{law}“, D = {D:g} nm,
A0 = {g_nat['A0']:.0f} counts, σ0 = {g_nat['sigma0']:.3f} nm, k = {g_nat['k']:.2g}. Gefittet werden nur
die Tiefenprofile z(s) aller automatisch gefundenen Stäbchen und ein glattes Hintergrundfeld.

## Mittellinien (automatisch)

Verfahren (`hydrosim/recon/centerlines.py`):

1. Ridge-Stärke aus der Hesse-Matrix auf Faserskala ({C.RECON_FULL_RIDGE_SCALE_PX:g} px), nur helle Grate.
2. Hysterese-Schwelle bei {C.RECON_FULL_RIDGE_LOW:g}/{C.RECON_FULL_RIDGE_HIGH:g} × Rausch-SD des Filters
   (aus reinem Detektorrauschen simuliert: {cl['noise_level']:.0f}).
3. Nicht-Maximum-Unterdrückung quer zur Faser (Steger), dann Skelett.
4. Äste an Knoten zerlegen, Sporne entfernen, eng benachbarte Knoten zu einer Kreuzung zusammenfassen.
5. Geradeaus durchlaufende Äste über Kreuzungen verbinden (|cos| ≥ {C.RECON_FULL_CROSS_COS}).
6. An Knicken > {C.RECON_FULL_KINK_DEG:g}° trennen (Fehlverbindungen; eine Fibrille knickt auf 4 nm nicht so).
7. Gegenüberliegende freie Enden über Lücken ≤ {C.RECON_FULL_GAP_PX} px verbinden: Eine Faser, die unter
   einer helleren durchläuft, verliert neben ihr den Grat.
8. Jede Linie quer zur Faser auf das Profilmaximum verschieben (≤ {C.RECON_FULL_MAX_SHIFT_PX:g} px) und glätten.

Validierung:

- **Synthetisches Bild** (Renderer + Detektorrauschen, Kreuzung, Bogen, tiefer Stab bei 20 nm;
  `test_centerlines_synthetic`): alle Stäbe zu 100 % gefunden, mittlerer Abstand 0.3–0.6 px, beide
  sich kreuzenden geraden Stäbe je in einem Stück. Zwei Fehler der ersten Version deckte dieser Test auf:
  Ein Kern-Kriterium relativ zum lokalen Maximum unterdrückte die unten liegende Faser an einer Kreuzung,
  und ohne Knick-Trennung entstanden Fehlverbindungen.
- **Deine manuellen Mittellinien** (Ausschnitte 1–4, Stäbe > 30 px): Abdeckung (Anteil innerhalb 3 px)
  längengewichtet {sum(r['recall'] * r['length_px'] for r in cmp_) / sum(r['length_px'] for r in cmp_):.0%},
  mittlerer Abstand {np.nanmean([r['mean_dist_px'] for r in cmp_]):.2f} px. Nach Ausschnitt:
""")
    for c in "1234":
        sel = [r for r in cmp_ if r["rod"].startswith(c + "-")]
        if sel:
            L.append(f"  Ausschnitt {c}: {sum(r['recall'] * r['length_px'] for r in sel) / sum(r['length_px'] for r in sel):.0%}"
                     f" (Abstand {np.nanmean([r['mean_dist_px'] for r in sel]):.2f} px).")
    L.append(f"""
  Fehlend sind vor allem die sehr dunklen, tiefen Fasern in Ausschnitt 1 (am hellen Fleck) und
  Randstücke.

Ergebnis: **{len(prof_all)} Stäbchen**, Gesamtlänge {lens.sum() / 1000:.1f} µm, Länge Median {np.median(lens):.0f} nm
(10–90 %: {np.percentile(lens, 10):.0f}–{np.percentile(lens, 90):.0f} nm). Die Stäbchen sind Faserabschnitte
zwischen Knoten bzw. Lücken, keine ganzen Fibrillen; jedes hat sein eigenes z-Profil
(2–4 Knoten nach Länge). Abbildung: `centrelines.png` (gestrichelt: deine manuellen Linien).

## Fit

- Sparse-Renderer (`hydrosim/recon/sparse.py`), identisch mit dem Renderer von Iteration 1 (Test:
  Abweichung 0.05 counts bei 48 000 counts Spitze). Jedes Stäbchen wirkt bis {C.RECON_FULL_ENTRY_NM:g} nm
  neben seiner Mittellinie: {si.n_entries / 1e6:.1f} Mio. Einträge, {si.pair_a.numel() / 1e6:.1f} Mio. Überlappungspaare
  (bis zu {si.max_overlap} Stäbchen pro Pixel); Verdeckung paarweise nach Tiefe wie zuvor.
- Hintergrund: glattes Feld, bilinear zwischen Knoten alle {C.RECON_FULL_BG_SPACING_PX} px
  ({C.RECON_FULL_BG_SPACING_PX * C.RECON_PIXEL_NM:.0f} nm, Gitter {si.bg_shape[0]}×{si.bg_shape[1]}), mit
  Glattheitsprior. Das tiefere, nicht aufgelöste Material ist über das Bild nicht konstant.
- Score wie in Iteration 1; Startwerte aus der Helligkeit jedes Stäbchens über dem lokalen Hintergrund;
  L-BFGS auf der GPU. Test mit bekannter Antwort (`test_sparse_fit_recovers_depths`): z auf ≤ 0.24 nm.

| Größe | Gesamtbild | Iteration 1, Ausschnitt 4b |
|---|---|---|
| S | {comp['S']:.2f} | 23.14 |
| χ²/N | {comp['chi2_per_bin']:.2f} | 20.53 |
| NCC | {comp['ncc']:.3f} | 0.847 |
| G | {comp['grad']:.3f} | 0.789 |

Pixel im Score-Fenster mit |Residuum| > 3 Rausch-SD: {big:.0%}. Abbildungen: `measured_simulated_residual.png`,
`simulated_fullres.png`, `residual_fullres.png`.

## Tiefen

Der Fit liefert z im Bezugssystem von Iteration 1 (z = 0 beim hellsten Stäbchen der Ausschnitte 1–3,
Helligkeit A0·(1 − z/{D:g} nm)). Die Ausschnitte lagen in dunkleren Bereichen: {over:.0%} der Faserlänge
des Gesamtbilds ist heller als das hellste Kalibrier-Stäbchen (z < 0), dort extrapoliert das lineare
Gesetz.

**Tiefe unter der obersten Faserlage.** Weil Helligkeit und Breite z nur bis auf Nullpunkt und Skala
festlegen (Iteration 1) und k ≈ 0 ist, lässt sich dieselbe Lösung exakt in deine ursprüngliche
Konvention umschreiben: Nullpunkt = oberste Faserlage dieses Bildes (robust: 1-%-Quantil der
längengewichteten Tiefe, z_top = {z_top:.1f} nm, statt des einzelnen hellsten Stäbchens bei
{min(float(e['z'].min()) for e in prof):.1f} nm), sichtbare Tiefe D = {D:g} nm ab dort:
Tiefe = (z − z_top) · {fac:.3f}. Alle folgenden Tiefen, `depth_map.png` und `depth_distribution.pdf`
verwenden diese Konvention; `rods.json` enthält beide.

**{len(beyond)} Stäbchen ({lb / lens.sum():.1%} der Länge) liegen an der Sichtbarkeitsgrenze**
(mittleres z ≥ D − 0.5 nm). Sie haben im Fit kein Signal und decken nur den Hintergrund ab: Meist sind es
schwache Grate in Poren, wo das grobe Hintergrundgitter (52 nm) zu hell ist. Ihre Tiefe ist nicht
bestimmt; sie sind in `rods.json` markiert (`beyond_visible_depth`) und in der Tiefenstatistik nicht
enthalten. Unterhalb von D hängt das Bild nicht von z ab, deshalb ist z dort auf D begrenzt.

Längengewichtet liegen 10 % / 25 % / 50 % / 75 % / 90 % der Faserlänge tiefer als {q[0.1]:.1f} / {q[0.25]:.1f} /
{q[0.5]:.1f} / {q[0.75]:.1f} / {q[0.9]:.1f} nm unter der obersten Lage.

Unsicherheit der mittleren Tiefe je Stäbchen (Median über alle Stäbchen, Bildkonvention):

- statistisch (Block-Hessian, skaliert mit reduziertem χ² = {unc['s2']:.1f}): {np.median(sd_b):.2f} nm,
- Streuung über {len(unc['draws'])} Refits mit gezogenen Renderer-Parametern: {np.median(sd_r):.2f} nm,
- zusammen: {np.median(sd_t):.2f} nm (90 % der Stäbchen ≤ {np.percentile(sd_t, 90):.2f} nm).

Das sind wie in Iteration 1 Untergrenzen. Größer sind die systematischen Fehler, siehe unten.

### Vergleich mit Iteration 1

Für jeden manuell segmentierten Stab: mittleres z der automatischen Stäbchen entlang seiner Linie
vs. z aus Iteration 1 (Ausschnitte 1–3 Training, 4 = Stufe 4b), beide im selben Bezugssystem
(`compare_iteration1.pdf`, `compare_iteration1.json`).

| Stab | abgedeckt | z Iteration 1 (nm) | z Gesamtbild (nm) | Δ (nm) |
|---|---|---|---|---|""")
    for r in rows:
        zf = r["z_full"]
        L.append(f"| {r['rod']} | {r['covered']:.0%} | {r['z_iter1']:.1f} | "
                 + ("–" if not np.isfinite(zf) else f"{zf:.1f}") + " | "
                 + ("–" if not np.isfinite(zf) else f"{zf - r['z_iter1']:+.1f}") + " |")
    ok = [r for r in rows if np.isfinite(r["z_full"]) and r["covered"] >= 0.5]
    for c in "1234":
        sel = [r for r in ok if r["rod"].startswith(c + "-")]
        if sel:
            dz = np.array([r["z_full"] - r["z_iter1"] for r in sel])
            L.append(f"\nAusschnitt {c} (Stäbe mit ≥ 50 % Abdeckung): Δz Mittel {dz.mean():+.1f} nm, RMS {np.sqrt((dz ** 2).mean()):.1f} nm.")
    if tiled is not None:
        adz = np.abs(tiled["dz"]) * fac
        L.append(f"""
## Kachel-Fit (schneller)

Auf deinen Vorschlag: Bild in {C.RECON_FULL_TILE_PX}-px-Kacheln (6 × 4 = 24, je {C.RECON_FULL_TILE_PX * C.RECON_PIXEL_NM:.0f} nm)
mit {C.RECON_FULL_TILE_HALO_PX} px Rand, in dem die Nachbar-Stäbchen fest mitgerendert werden
(`hydrosim/recon/tiles.py`); {C.RECON_FULL_TILE_SWEEPS} Durchgänge, dann {C.RECON_FULL_POLISH_ITER} L-BFGS-Schritte
global. Gleiche Startwerte wie der globale Fit.

| | global | Kacheln | Kacheln + Politur |
|---|---|---|---|
| Rechenzeit | {tiled['t_global']:.0f} s | {tiled['t_tiles']:.0f} s | {tiled['t_total']:.0f} s |
| S | {comp['S']:.3f} | {tiled['S_tiles']:.3f} | {tiled['S_polished']:.3f} |

Mittlere Tiefe je Stäbchen, Kacheln + Politur vs. global: |Δ| Median {np.median(adz):.2f} nm,
90 % {np.percentile(adz, 90):.2f} nm, Maximum {adz.max():.1f} nm (zum Vergleich: Unsicherheit je Stäbchen
Median {np.median(sd_t):.2f} nm). Die Kacheln laufen nacheinander auf der GPU; die Variante mit
parallelen CPU-Prozessen war langsamer, weil die Kosten in den Überlappungspaaren liegen und nicht in
der Bildgröße.
""")
    L.append(DISCUSSION)
    (out / "report.md").write_text("\n".join(L) + "\n", encoding="utf-8")


DISCUSSION = """
## Bewertung

- **Der Renderer aus Iteration 1 überträgt sich auf das ganze Bild.** S = 26 liegt in der Größenordnung von
  Ausschnitt 4b (23). Entlang deiner manuell segmentierten Stäbe stimmen die Tiefen mit Iteration 1 auf
  0.3–2.4 nm RMS überein, obwohl Mittellinien, Nachbarn und Hintergrund ganz andere sind.
- **Tiefenverteilung**: Die Hälfte der sichtbaren Faserlänge liegt in den obersten ~16 nm, 90 % in den
  obersten ~28 nm (Konvention: D = 33 nm ab der obersten Lage). Bei 12.5 nm Durchmesser sind das grob
  drei Lagen, wie in deiner Annahme für die sichtbare Tiefe.
- **Grenzen:**
  - Die Mittellinien sind Faserabschnitte (Median 30 nm), keine ganzen Fibrillen.
  - Sehr dunkle, tiefe Fasern fehlen teilweise (Abdeckung deiner Linien 75 %).
  - 17 % der Faserlänge ist heller als alles in den Kalibrier-Ausschnitten; dort ist das Helligkeitsgesetz
    extrapoliert.
  - Das reduzierte χ² von 25 zeigt, dass das Modell die Querprofile nicht im Rauschrahmen erklärt
    (Perlstruktur, Breite pro Faser, grober Hintergrund). Die angegebenen Unsicherheiten (Median 0.4 nm)
    sind deshalb Untergrenzen.
  - Die absolute Skala bleibt Konvention (Iteration 1).

## Offene Entscheidungen für den Nutzer

1. **Modellkorrektur**: Stäbchen unterhalb der sichtbaren Tiefe als unsichtbar behandeln (z ≤ D, ohne
   Deckkraft) und Grate verwerfen, die nicht heller als ihr Hintergrund sind? Das betraf hier 7 Stäbchen;
   in der nächsten Runde würde ich es in den Renderer einbauen.
2. **Renderer am Gesamtbild nachkalibrieren?** Jetzt stehen hunderte Stäbchen über den ganzen
   Helligkeitsbereich zur Verfügung, auch die hellen, die in den Ausschnitten fehlten. Kreuzvalidierung
   wäre dann über Kacheln möglich.
3. **Tiefenkonvention**: „unter der obersten Faserlage, D = 33 nm ab dort“ (jetzt verwendet) oder das
   Bezugssystem von Iteration 1?
4. **Mittellinien**: Längere Fibrillen (Verbinden über Knoten nach Krümmung/Persistenz) sind der nächste
   Schritt Richtung Länge und Persistenzlänge.
5. **Anbindung an die pausierte Netzwerksimulation**: Die Tiefenverteilung der Faserlänge ist eine direkte
   Messgröße für den Vergleich mit dem simulierten Netz (Verdichtung q, sichtbare Tiefe).

## Dateien

- `centrelines.png`: automatische Mittellinien (gestrichelt: deine manuellen)
- `measured_simulated_residual.png`, `simulated_fullres.png`, `residual_fullres.png`
- `depth_map.png`: Mittellinien nach Tiefe gefärbt; `depth_distribution.pdf`
- `compare_iteration1.pdf|json`: Vergleich mit Iteration 1
- `rods.json`, `rods.csv`: alle Stäbchen mit Mittellinie, z-Knoten, Tiefen, Unsicherheiten
- `run_log.txt`, `cache/`
"""
