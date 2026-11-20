# Auftrag: Detailauswertung SEM-Bilder und Diffusion durch das Netzwerk von 013 (2026-11-20)

Wörtlich (Nachricht 1, mit Bildliste):

> 1:"E:\Daten Promotion Sicherung\SEM Hydrogel\CPT\20mg_50nm_350kx_011_Excample.tif"
> 2:"E:\Daten Promotion Sicherung\SEM Hydrogel\CPT\20mg_50nm_350kx_011_Ladder.tif"
> 3:"E:\Daten Promotion Sicherung\SEM Hydrogel\CPT\20mg_50nm_50kx_019.tif"
> 4:"E:\Daten Promotion Sicherung\SEM Hydrogel\CPT\20mg_50nm_500kx_013.tif"
> 5:"E:\Daten Promotion Sicherung\SEM Hydrogel\CPT\20mg_50nm_350kx_008.tif"
> 6:"E:\Daten Promotion Sicherung\SEM Hydrogel\CPT\20mg_150nm_80kx_004.tif"
>
> Ich möchte, dass diese Daten zudem noch etwas ausführlicher ausgewertet werden. Auch hier soll die Auswertung gemacht werden, aber
> die Bilder, die dort erstellt werden, sollen nicht nur in eine einzelne Übersichtsgrafik entstehen, sondern auch in einer 3D-Grafik.
> Und dabei soll Folgendes gemacht werden. Aus dieser Bild 1 soll ein 3D-Bild erstellt werden. Aus dieser Bild 2 soll so hineingezoomt
> werden, dass man sieht, wie die Fasern übereinander liegen. Und aus diesen Bild (3,4,5,6) soll eine Übersicht dargestellt werden, wie
> genau der Algorithmus ist bei verschiedenen Auflösungen. Da das das gleiche Bild ist, nur verschiedene Abschnitte und verschiedene
> Auflösungen, sollen die übereinander gebracht werden und herausgefunden werden. Dann soll aus diesem Bild 4 die Simulation der
> Diffusion gemacht werden, einmal im nativen Zustand mit Partikeln von 5 und 10 Nanometern mit dem meshsize als Ergebnis im vergleich
> zur Porengröße (hypopy), und dann soll sukzessive das Netzwerk vergrößtert werden (bei gleichbleibender fibrillenstärke von 10 nm
> durchmesser) werden, bis die Diffusion von 35 und 50 Nanometer Partikeln gelingt und die verminderten Diffusionskonstanten 0.13 und
> 0.07 (für 35 und 50 nm) so gut wie möglich herauskommen. Dann soll nochmal eine Porengrößenanalyse (hypopy) entstehen, Und aus der
> simulierten Diffusion (fps = 60, loc error 60 nm) soll auch der anomale Diffusionskoeffizient bestimmt werden.
>
> erstelle für diese Aufgaben 2 Skripte

Nachricht 2 (während der Arbeit): „hypopy in 3D“

Antworten auf die Rückfragen (2026-11-20):

1. Bildserie: „Serie an der 013-Stelle“ (Tischposition und Template-Matching: 350kx_008 und 150nm_80kx_004 liegen ~0,8 mm entfernt
   und überlappen weder mit 013/019 noch miteinander).
2. Aufweitung: „Isotrop 'balanced'“.
3. Zielgröße: „SPT artig jedoch ohne motion blir und lok fehler in der auswertung.“

Nachricht 3 (während der Arbeit): „das aufblasen mache mit einem Bisektionsverfahren zwischen 1 und 5“

Nachricht 4 (während der Arbeit): „faktor lambda +- 0.05 ist ausreichend“ → D13_BISECT_TOL = 0,1 (Klammerbreite).

## Lesart des Agenten

- Skript 1 `scripts/analysis/sem_crops_resolution.py`: Bild 1 (Example) als 3D-Bild (drei Ansichten + große Schrägansicht),
  Bild 2 (Ladder) mit Zoom auf jede X-Kreuzung, fast von der Seite gesehen (Δz als Sprosse); Auflösungsserie
  `RES_SERIES` = 500kx_013 (0,54 nm/px) ⊂ 350kx_011 (0,77) ⊂ 50kx_019 (5,40) ⊂ 20kx_017 (13,49), alle BSE: Rekonstruktion mit der
  Batch-Methode, Registrierung paarweise (NCC nach Resampling, Kalibrierfaktor gesucht), Vergleich im Feld von 013
  (Recall/Precision der Mittellinien, Tiefe, Längendichte, projizierte Pore mit HyPoPy).
- Skript 2 `scripts/diffusion/sem013_expanded_diffusion.py`: Netzwerk = 3D-Rekonstruktion von 013, Fibrillendurchmesser 10 nm in jedem
  Zustand; periodische Box = Fenster des Schichtausschnitts, an den Flächen gespiegelt (8 Spiegelbilder). Fenster in xy im
  aufgeweiteten Zustand fest 300 nm (Materialfenster 300 nm / λ), damit die Box bis λ = 5 rechenbar bleibt.
- „hypopy in 3D“ = HyPoPy (Local Thickness, EDM) auf geometrischen Schnitten in x, y und z durch das 3D-Netzwerk (Pore = außerhalb der
  Fibrillen), wie bei den bisherigen Würfeln.
- Zielgröße: SPT-artige Spuren bei 60 fps ohne Belichtungsunschärfe und ohne Lokalisationsrauschen, ausgewertet mit
  perform_msd_analysis (Potenzgesetz), D/D0 gegen 0,13 / 0,07. Diese Werte sind laut diffusion_match_chapter.py die für Unschärfe und
  Lokalisationsfehler korrigierten Messwerte (unkorrigiert 0,18 / 0,09), passen also zu sauberen Simulationsspuren.
  Der anomale Exponent wird zusätzlich aus denselben Spuren mit 60 nm Lokalisationsrauschen bestimmt (gleiche Auswertung).
- Bisektion von λ in [1, 5]: g(λ) = Mittel über 35 / 50 nm von ln(D/D0 / Ziel) (−∞, solange ein Partikel nicht diffundiert);
  Abbruch bei Klammerbreite ≤ 0,1 (Nachricht 4); λ* = Nullstelle von g linear in der letzten Klammer. Expansion „balanced“ als quasistatische
  Fortsetzung vom nächstkleineren bekannten λ (gleiche Schrittregel und gleicher Löser wie expand.expand).
