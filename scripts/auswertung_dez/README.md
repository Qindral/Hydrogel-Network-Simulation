# scripts/auswertung_dez — Dissertationsbilder Dezember 2026

Auftrag des Nutzers vom 2026-12-17: Änderungsliste je Figure-Nummer (4.18–4.28), 3D-Perspektive für alle 3D-Modelle,
Figure-Regeln der Dissertation (alle Angaben in Druckgröße), Netzwerke aller Bilder < 2 nm/px, Lp/Fibrillenlängen/HyPoPy
bei λ 1 und 1,2. Ausgabe: `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Auswertung_Dez`.

Die Ausgangsskripte (meist `scripts/grafiken_data/`) bleiben unverändert; jedes Skript hier ist die umgesetzte Fassung.
Gemeinsame Regeln, Speichern, Scale Bar und 3D-Rendering: `_dez.py` (Test `test_auswertung_dez_view_known_answer`).

| Nr. | Original | Skript hier | Ausgabe (Unterordner) |
|-----|----------|-------------|------------------------|
| 4.18 | `abb_sem1_lyo_vs_cpd_detail.pdf` (grafiken_data/abb_sem1_lyo_vs_cpd.py) | `abb_sem1_einzelbilder.py` | `SEM/abb_sem1_lyo_vs_cpd_detail_<A|B|C>.png` |
| 4.21 | `abb_sem3_porenerkennung.pdf` (grafiken_data/abb_sem3_porenerkennung.py) | `abb_sem3_porenerkennung_einzeln.py` | `SEM/abb_sem3_porenerkennung_<A|B|C>.png` |
| 4.22 | `abb_sem4_abb41_randkorrektur.pdf` (grafiken_data/abb_sem4_abb41_randkorrektur.py) | `abb_sem4_abb41_3d.py` | `SEM/abb_sem4_abb41_randkorrektur.pdf` |
| 4.24 (Nutzerliste 2026-12-22: 4.20) | `abb_rek1_netzwerk.pdf` (grafiken_data/abb_rek1_netzwerk.py) | `abb_rek1_netzwerk_einzeln.py` | seit 2026-12-22 2×2: `Rekonstruktion_3D/abb_rek1_netzwerk_A.png` (SEM-Ausschnitt 013), `_B.png` (3D Draufsicht), `_C.png` (3D Seite; Kameras des Nutzers), `_D.pdf` (Kavitäten des Ausschnitts, ganzes Feld mit Wänden); neue 2×1: `abb_rek1_netzwerk_fibrillenlaenge.pdf`, `_persistenzlaenge.pdf` (alle CPD-Bilder, 20 und 42 mg/mL gepoolt); Fassung 2026-12-17 in `_alt_2026-12-22/` |
| 4.25 | `abb_rek2_porenkennwerte_3d.pdf` (grafiken_data/abb_rek2_porenkennwerte_3d.py) | `abb_rek2_kavitaet_ausschnitt.py` | `Rekonstruktion_3D/abb_rek2_porenkennwerte_3d.pdf` |
| 4.27 | `abb_amsden_3d.pdf` (obsolete/grafiken_data/abb_amsden_3d.py) | `abb_amsden_3d_ausschnitt.py` | `Diffusion_3D/abb_amsden_3d.pdf` (mit SPT-Punkten und SPT-Amsden-Fit) |
| 4.28 | `abb_aufblaehung_diffusion.pdf` (obsolete/grafiken_data/abb_aufblaehung_diffusion.py) | `abb_aufblaehung_diffusion.py` | `Diffusion_3D/abb_aufblaehung_diffusion.pdf` (9 Netze gepoolt; Variante `_013.pdf`) |
| 3.40 | `sem_cpd_20mg_contours.png` (HyPoPy `batch_crops.dissertation_examples`) | `meth_sem_konturen.py` | `Materials and Methods/SEM/sem_cpd_20mg_contours.png` |
| neu (Methoden) | Ausschnitt Ladder: SEM, Rekonstruktion, 3D als `_C_3d_seitenansicht` und `_C_3d_draufsicht` (Renderer der HTML-Seite 34, `_three.py`) | `meth_sem_ladder.py` | `Materials and Methods/SEM/meth_sem_ladder_*.png`, `meth_sem_013_*.png` (Gauss Simulation, Glockenrenderer; B = Ausschnitt der gespeicherten Rekonstruktion mit echter Verdeckung, `recon/order_scene.py`; Tiefe: `netzwerke.depth_network`) |
| — | Tiefe V1 gegen V3 je Stützstelle (\|t1 − t2\|), Versatz/Neigung/Form je Fibrille, Reihenfolge an Kreuzungen | `tiefe_v1_v3_stuetzstellen.py` | `Tiefe_V1_V3/` |
| — | Netzwerke je Bild < 2 nm/px + Bild in der Perspektive | `netzwerke_bilder_3d.py` | `Netzwerke_3D/<Bild>/` |
| — | HyPoPy, Lp, Fibrillenlängen bei λ 1 und 1,2 | `lp_laengen_hypopy_lambda.py` | `Netzwerke_3D/Lp_Laengen_HyPoPy/` |
| — | D_0, D_eff (+ eMSD-Exponent n, SPT-gleicher Fit) bei λ 1 und 1,2 | `diffusion_deff_d0_lambda.py` | `Netzwerke_3D/Lp_Laengen_HyPoPy/diffusion_*` |
| — | λ, bei dem die Simulation (9 Netze gepoolt) die SPT-Werte des Data Chapters trifft (pkl `spt_figure_data.pkl`) | `lambda_spt_abgleich.py` | `Diffusion_3D/lambda_spt_abgleich*.csv` |
| — | Gauss-Rekonstruktion (V3) der drei 42-mg-Bilder (NET_IMAGES_42) | `rekonstruktion_42mg.py` | `GAUSS_SIM_OUT/<Bild>/` |
| — | Anhang: je Rekonstruktion vier Panels halber Breite, A SEM, B gerendertes SEM-Bild (V3, Grauskala von A), C Draufsicht, D Seitenansicht; Bildunterschrift mit d_EDM,3D (poren_3d_waende.csv), je mit CSV (Nutzer 2026-12-22) | `anhang_rekonstruktionen.py` | `PhD Dis Bilder/Appendix/Rekonstruktion/<Bild>/` |
| — | V1-Renderbilder aller Rekonstruktionen des V1-Archivs (Export, nichts neu gerechnet) und 3D-Modelle (Draufsicht, Seite) auf dem V3-Feld wie im Anhang, je mit CSV (2026-12-22) | `v1_renderbilder.py` | `PhD Dis Bilder/Python Scripts and Simm/V1_renderer/<Bild>/` |
| — | Schrumpfung aus dem Volumenanteil: λ = (φ_rek/φ_nat)^(1/3), φ_nat = c/ρ (ersetzt geschätzte 23 %/4 %; 2026-12-22) | `volumenanteil_skalierung.py` | `Netzwerke_3D/Poren_Waende/volumenanteil_skalierung*.csv` |
| — | Ladder-Fit + Gauss-Rekonstruktion (V3) der übrigen CPD-Bilder der HyPoPy-Felder ≤ 2 nm/px (NET_IMAGES_CPD_NEU, 9 × 20, 2 × 42 mg/mL; 2026-12-22) | `rekonstruktion_alle_cpd.py` | `NET_LADDER_OUT/<Bild>/`, `GAUSS_SIM_OUT/<Bild>/` |
| — | d_EDM,3D mit Wänden an allen Seiten (ganzes Bild, Fenster 300 nm), alle CPD-Bilder 20 und 42 mg (NET_IMAGES_CPD_20/42, seit 2026-12-22) | `poren_3d_waende.py` | `Netzwerke_3D/Poren_Waende/` |
| — | Blender-Render (Cycles) im PBR-Stil des Nutzers, Fenster stehend (z → Bildtiefe), Demobild 013 λ 1 | `render_blender.py` | `Rekonstruktion_3D_Render/` |

Daten der 3D-Netze kommen aus dem Datensatz `network.pkl` (+ `state.json`, `lang_d*.json`) der Zustände von
`scripts/netzwerke/netzwerke_diffusion.py` (Gauss Simulation). Bildunterschrift-Material steht je Figure in `<name>_caption.txt`
(in den Figures selbst kein Text außer der Legende). Plots als PDF, Mikroskopie- und 3D-Bilder als PNG mit 600 dpi. Diffusion_3D: volle Textbreite (Höhe 0,704 × Breite), lineare
Achsen (Nutzer 2026-12-17). Dateinamen = Name der Original-Abbildung (LaTeX liest
sie unverändert ein; Nutzer 2026-12-17), aufgeteilte Panels mit `_A`, `_B`, `_C`, Zusatzteile und Varianten mit weiterem Zusatz.

SPT-Werte (4.27, 4.28, λ-Abgleich) kommen aktuell aus `spt_figure_data.pkl` (C.GD_SPT_FIGURE_PKL, `_spt_pkl.py`; SPT-Amsden mit der
Fitfunktion des Data Chapters, ξ ≈ 20 nm); in 4.27 als pinke Sterne mit pinkem Fit (Nutzer 2026-12-17).

Reihenfolge: `rekonstruktion_42mg.py` und `rekonstruktion_alle_cpd.py` (Rekonstruktionen), dann `poren_3d_waende.py`, `abb_sem4_abb41_3d.py` und `abb_rek1_netzwerk_einzeln.py`. `abb_rek2_kavitaet_ausschnitt.py` (4.25 alt) liest den Diffusionszustand von 013 (300-nm-Fenster) und ist durch Panel D ersetzt.
`abb_sem4_abb41_3d.py` braucht `Netzwerke_3D/Poren_Waende/poren_3d_waende.csv` (`poren_3d_waende.py`, davor `rekonstruktion_42mg.py`).
