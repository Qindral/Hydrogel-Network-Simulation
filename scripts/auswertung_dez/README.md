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
| 4.24 | `abb_rek1_netzwerk.pdf` (grafiken_data/abb_rek1_netzwerk.py) | `abb_rek1_netzwerk_einzeln.py` | `Rekonstruktion_3D/abb_rek1_netzwerk.png` (+ `abb_rek1_netzwerk_*`) |
| 4.25 | `abb_rek2_porenkennwerte_3d.pdf` (grafiken_data/abb_rek2_porenkennwerte_3d.py) | `abb_rek2_kavitaet_ausschnitt.py` | `Rekonstruktion_3D/abb_rek2_porenkennwerte_3d.pdf` |
| 4.27 | `abb_amsden_3d.pdf` (obsolete/grafiken_data/abb_amsden_3d.py) | `abb_amsden_3d_ausschnitt.py` | `Diffusion_3D/abb_amsden_3d.pdf` (mit SPT-Punkten und SPT-Amsden-Fit) |
| 4.28 | `abb_aufblaehung_diffusion.pdf` (obsolete/grafiken_data/abb_aufblaehung_diffusion.py) | `abb_aufblaehung_diffusion.py` | `Diffusion_3D/abb_aufblaehung_diffusion.pdf` (9 Netze gepoolt; Variante `_013.pdf`) |
| 3.40 | `sem_cpd_20mg_contours.png` (HyPoPy `batch_crops.dissertation_examples`) | `meth_sem_konturen.py` | `Materials and Methods/SEM/sem_cpd_20mg_contours.png` |
| neu (Methoden) | Ausschnitt Ladder: SEM, Rekonstruktion, 3D | `meth_sem_ladder.py` | `Materials and Methods/SEM/meth_sem_ladder_*.png` |
| — | Netzwerke je Bild < 2 nm/px + Bild in der Perspektive | `netzwerke_bilder_3d.py` | `Netzwerke_3D/<Bild>/` |
| — | HyPoPy, Lp, Fibrillenlängen bei λ 1 und 1,2 | `lp_laengen_hypopy_lambda.py` | `Netzwerke_3D/Lp_Laengen_HyPoPy/` |
| — | D_0, D_eff (+ eMSD-Exponent n, SPT-gleicher Fit) bei λ 1 und 1,2 | `diffusion_deff_d0_lambda.py` | `Netzwerke_3D/Lp_Laengen_HyPoPy/diffusion_*` |
| — | λ, bei dem die Simulation (9 Netze gepoolt) die SPT-Werte des Data Chapters trifft (pkl `spt_figure_data.pkl`) | `lambda_spt_abgleich.py` | `Diffusion_3D/lambda_spt_abgleich*.csv` |
| — | Gauss-Rekonstruktion (V3) der drei 42-mg-Bilder (NET_IMAGES_42) | `rekonstruktion_42mg.py` | `GAUSS_SIM_OUT/<Bild>/` |
| — | d_EDM,3D mit Wänden an allen Seiten (ganzes Bild, Fenster 300 nm; Kern nur Tabelle), 20 und 42 mg | `poren_3d_waende.py` | `Netzwerke_3D/Poren_Waende/` |
| — | Blender-Render (Cycles) im PBR-Stil des Nutzers, Fenster stehend (z → Bildtiefe), Demobild 013 λ 1 | `render_blender.py` | `Rekonstruktion_3D_Render/` |

Daten der 3D-Netze kommen aus dem Datensatz `network.pkl` (+ `state.json`, `lang_d*.json`) der Zustände von
`scripts/netzwerke/netzwerke_diffusion.py` (Gauss Simulation). Bildunterschrift-Material steht je Figure in `<name>_caption.txt`
(in den Figures selbst kein Text außer der Legende). Plots als PDF, Mikroskopie- und 3D-Bilder als PNG mit 600 dpi. Diffusion_3D: volle Textbreite (Höhe 0,704 × Breite), lineare
Achsen (Nutzer 2026-12-17). Dateinamen = Name der Original-Abbildung (LaTeX liest
sie unverändert ein; Nutzer 2026-12-17), aufgeteilte Panels mit `_A`, `_B`, `_C`, Zusatzteile und Varianten mit weiterem Zusatz.

SPT-Werte (4.27, 4.28, λ-Abgleich) kommen aktuell aus `spt_figure_data.pkl` (C.GD_SPT_FIGURE_PKL, `_spt_pkl.py`; SPT-Amsden mit der
Fitfunktion des Data Chapters, ξ ≈ 20 nm); in 4.27 als pinke Sterne mit pinkem Fit (Nutzer 2026-12-17).

Reihenfolge: zuerst `abb_rek1_netzwerk_einzeln.py` (definiert den Ausschnitt), die übrigen sind unabhängig.
`abb_sem4_abb41_3d.py` braucht `Netzwerke_3D/Poren_Waende/poren_3d_waende.csv` (`poren_3d_waende.py`, davor `rekonstruktion_42mg.py`).
