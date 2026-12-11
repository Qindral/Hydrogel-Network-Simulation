# Task 2026-12-07: Grafiken_Data (figures for the SEM, reconstruction and length-scale sections)

User's assignment (verbatim):

> Gehe die Skripte durch und erstelle einen Ordner mit Python-Skripten, die jeweils Grafiken nach folgenden Anforderungen erfüllen. Die Darstellung bei Grafiken folgt immer den bisherigen Refined-Grafiken. Und dann werden die Daten und Grafiken alle abgespeichert.
> Außerdem speichere alle Daten als Pdf ab (bis auf direkte Mikroskopie Bilder)
> Savepath: E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Grafiken_Data
>
> Abbildung 1: Lyo- und CPD-SEM-Bild desselben Gels nebeneinander.
> Zeigt: Lyo zeigt Mikrometerporen, CPD ein Nanofibrillennetzwerk; die Präparation bestimmt, was man sieht.
>
> Abbildung 2: Porengrößenverteilungen (Ogston, HyPoPy, beide Schwellen) für CPD 20 und 42 mg/mL, dazu Verhältnis 42/20 gemessen gegen erwartet (Faktor 0,58–0,69).
> Zeigt: Das höher konzentrierte Gel hat größere Poren, entgegen der Erwartung, also ein Präparationsartefakt.
>
> Abbildung 3: CPD-Bild mit eingezeichneten erkannten Poren.
> Zeigt: dass die automatische Analyse jeden Porenpixel erfasst.
>
> Tabelle: Artefakte von Lyo und CPD, je mit Richtung (Pore größer/kleiner) und geschätzter Größenordnung.
>
> Abbildung 1: Ausschnitt des rekonstruierten Netzwerks.
> Zeigt: Aufbau aus Fibrillen, Fibrillenlänge und -dicke.
>
> Abbildung 2: Verteilungen von Kavität, Hals und Maschenweite in der unveränderten Struktur.
> Zeigt: Porenkennwerte des getrockneten Netzwerks in 3D.
>
> Abbildung 3: Simulierte D_eff/D0 für 35 und 50 nm zusammen mit den SPT-Messwerten.
> Zeigt: Die unveränderte CPD-Struktur behindert stärker als gemessen.
>
> Tabelle (optional zusätzlich Grafik auf log-Achse): alle Längenskalen nebeneinander – Amsden-ξ aus SPT, FRAP, ξ_rheo, CPD-Porengröße, 3D-Kennwerte, Lyo-Poren; jeweils nativ oder getrocknet, Konzentration.
> Zeigt: Die nativen Methoden liegen bei einigen zehn Nanometern, Lyo um etwa drei Größenordnungen darüber, CPD dazwischen geschrumpft.
>
> Abbildung: Simulierte D_eff/D0 für 35 und 50 nm gegen den Aufblähfaktor der 3D-Struktur (1,0 bis 1,4), SPT-Werte als Bänder.
> Zeigt: Bei etwa 30 % linearer Aufblähung stimmen Simulation und Messung überein; als Modellannahme gekennzeichnet, gegebenenfalls mit Quellungsmessung verglichen.

## Implementation

Folder `scripts/grafiken_data/` (one script per figure/table, shared helpers in `_common.py`, `alle_grafiken.py` runs all in order).
Output folders under `GD_OUT`: `01_SEM_Praeparation`, `02_Rekonstruktion_3D`, `03_Laengenskalen`, `04_Aufblaehung`.
Plots as PDF, microscopy images as PNG (600 dpi), every data table as CSV + PDF, numbers in a JSON sidecar.

| Requirement | Script |
|---|---|
| SEM figure 1 | `abb_sem1_lyo_vs_cpd.py` |
| SEM figure 2 | `abb_sem2_porengroessen_20_42.py` |
| SEM figure 3 | `abb_sem3_porenerkennung.py` |
| SEM table | `tab_sem_artefakte.py` (after SEM figure 2) |
| Reconstruction figure 1 | `abb_rek1_netzwerk.py` |
| Reconstruction figure 2 | `abb_rek2_porenkennwerte_3d.py` (local mesh size and `hydrosim.local_mesh` removed 2026-12-08, user) |
| Reconstruction figure 3 | `abb_rek3_diffusion_nativ.py` |
| Length-scale table + log plot | `tab_laengenskalen.py` (after SEM figure 2 and reconstruction figure 2) |
| Swelling figure | `rechne_aufblaehung.py` (computes the added lambda states, long) then `abb_aufblaehung_diffusion.py` |

## Answers of the user, 2026-12-08 (to the open questions of the 2026-12-07 report)

Verbatim:

> ja mit Randkorrektur
> 2. Durchmesser 17 nm aber am besten verwendet man Durchmesser von 2-50 nm in 2 nm abständen
>
> woher kommt der cache?
> r_f=10 nm
> 013 und alle anderen rekonstruktionen.
> 7. was ist mir Rek2 gemeint?
> ja das passt
> 10. verstehe ich nicht

Reading (numbers of the 2026-12-07 questions):

| Question | Answer | Implementation |
|---|---|---|
| 1 edge correction for chapter and Abb41 | yes | `abb_sem4_abb41_randkorrektur.py` (Abb41 redrawn with HyPoPy's own function from edge-corrected d_EDM); Lyo d_EDM in the length table edge-corrected |
| 2 FRAP probe | diameter 17 nm; simulation for diameters 2-50 nm in 2 nm steps | `GD_FRAP_PROBE_D_NM`, `GD_PARTICLES_NM`; `rechne_rekonstruktionen.py`, `abb_rek3_diffusion_nativ.py` |
| 3 FRAP concentration | question: where does the cache come from | answered in the report; `GD_FRAP_CONC_MG_ML = 20` from FRAP measurements.csv, caption 25 mg/mL still open |
| 4 Amsden r_f | 10 nm | `GD_AMSDEN_RF_NM` (length table) |
| 5 3D values | 013 and all other reconstructions | `GD_RECON_IMAGES`; `abb_rek2_porenkennwerte_3d.py`, `abb_rek3_diffusion_nativ.py`, length table |
| 7 cavity weighting | question: what is meant by Rek2 | explained in the report |
| 8 or 9 | "ja das passt" | read as the answer to 9 (image choice, which ended "Passt das?"); 8 asked again |
| 10 FWHM fit limit | not understood | explained in the report |

## Nutzer, 2026-12-08 (Diffusion der Rekonstruktionen, wörtlich)

> okay, dann brechen wir sie ab! wieso dauert eine partikelgröße so lange?

> Ja, ne, man muss jetzt nicht den ganzen Ablauf, vom SPT machen. Das heißt, es reicht schon, die Differenz einfach nur, festzustellen
> anhand der Simulation. Keine 2D-Trajektorien, EMSG und Fit. Auch ohne Motion Blur oder Lokalisierungsfehler. Wie lange dauert dann die
> Rechnung mit mehreren Partikeln, die auch kleiner sind?

> machen wir es so aber mit 10 - 50 nm durchmesser mit jeweils 2 nm abstand
> rechne einmal das netzwerk nativ und einmal mit 30% vergrößerung
> und nehme alle CPT SEM Bilder der Auswahl: E:\Daten Promotion Sicherung\SEM Hydrogel\Quantitative Auswertung\CPT

Umsetzung: GD_DIFFUSION_QUANTITY = Langzeit-BD (D_eff/D0 sterisch × F_hydro), GD_PARTICLES_NM = 10–50 nm in 2-nm-Schritten (+ 17 FRAP,
35 SPT), GD_RECON_LAMBDAS = (1, 1,3), GD_RECON_IMAGES = die 11 TIFF-Bilder 20 mg/mL des Ordners (42 mg/mL nach der Entscheidung vom
2026-10-13 nicht; 20mg_100nm_80kx_009.png ist ein RGB-Export ohne Metadaten, das TIFF liegt in obsolete/).

## Nutzer, 2026-12-10 (Antworten auf die offenen Fragen, wörtlich)

> BSE - SE GEtrennt auswerten
> PT 1.3 nm
> FRAP 25 mg
> r_f 10 nm
> letztes weiß ich auch nicht

Umsetzung: GD_PT_COATING_NM = 1,3 nm, GD_FRAP_CONC_MG_ML = 25, 3D-Zeilen der Längenskalen getrennt nach BSE und SE. r_f nicht geändert
(GD_AMSDEN_RF_NM = 5 nm nach der Entscheidung vom 2026-12-09), Rückfrage an den Nutzer.
