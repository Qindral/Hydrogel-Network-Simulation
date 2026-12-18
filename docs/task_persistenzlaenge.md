# Aufgabe: Persistenzlänge der Mittellinien in 2D und 3D; Bild 20mg_150nm_80kx_004 (2026-12-15)

Wortlaut des Nutzers:

> Erstelle eine Pipeline, die sowohl in 2D als auch in 3D die Mittellinie der Rods auswertet nach der Persistenzlänge und einen
> Graphen über die Korrelation der Richtung und der Länge ausgibt. Werte damit alle rekonstruierten 2D und 3D Mittellinien aus und
> speichere die Graphen. Außerdem erstelle den gleichen Graphen mit den gepoolten Rods.
>
> Als zweite Aufgabe stelle die Mittellinien in 2D und in 3D diese dieses Bildes"E:\Daten Promotion Sicherung\SEM Hydrogel\CPT\20mg_150nm_80kx_004.tif"
> so gut wie möglich dar und gebe dann eine Auswertung bezüglich der Länge der Fibrillen als auch der Persistenzlänge auf. Für diese
> Analyse nehme nur die oberste vollständige Schicht der Rods und nutze nicht die kurzen, unvollständigen Rods.

Nachtrag (nach Unterbrechung):

> für alle Analysen nur auf die langen obenliegenden Fibrillen großer Länge berücksichtigen

Umsetzung:

- Modul `src/hydrosim/persistenz.py` (Auswahl lang + obenliegend, Richtungskorrelation, Lp-Fit mit Bootstrap, Graph),
  Test `test_persistenz_*` in `tests/test_validation.py`.
- `scripts/netzwerke/persistenzlaenge.py`: alle Rekonstruktionen (Gauss Simulation, Torch-Archiv) der `NET_IMAGES`, 2D und 3D,
  je Bild und gepoolt → `LP_OUT`.
- `scripts/netzwerke/oberste_schicht_bild.py`: Gauss Simulation des ganzen Bildes `TOPLAYER_IMAGE`, 2D-/3D-Darstellung der
  Mittellinien, Länge und Persistenzlänge der obersten vollständigen Schicht → `TOPLAYER_OUT`.
- Schwellen (`LP_*`) PROPOSED, Entscheidung beim Nutzer.

Nachträge 2026-12-15:

> Die Schwellen passen so, aber ganz wichtig ist, inwieweit ist eine Aussage bezüglich der Persistenzlänge möglich, wenn die Länge der
> Fibrillen nicht viel höher ist. Gibt es dafür Literaturwerte? Weil die Persistenzlänge ist ungefähr so groß wie die Länge der
> Fibrillen, richtig?

> Könntest du noch zwei weitere Methoden einbringen: einmal mit dem mean square end to end distance und mean square of deviation to
> secant midpoints.

> könntest du das mit Easyworm analysieren oder funktioniert das nicht?

> Entscheidung. Gauss gepoolt mit den relevanten Bildern mit Mean Square End-to-End Distance ist das Relevante für meine Arbeit.
> Speichere dazu das PDF ab und die Werte des PDF ohne die erklärenden Texte, ohne die Anzahl der ausgewerteten Fibrillen. Das kommt
> alles ins beiliegende CSV. Und LP mit Unsicherheit angegeben. Die gleiche Grafik dann nochmal auf einen Logplot.

- `scripts/grafiken_data/abb_rek6_persistenzlaenge_msed.py` → `GD_OUT/02_Rekonstruktion_3D/abb_rek6_msed{,_log}.pdf`, `abb_rek6_msed_daten.csv`.
