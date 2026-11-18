# Auftrag: Figures und Auswertungen für das Data Chapter (2026-11-10)

Wörtlich (Nachricht 1):

> Für das Data chapter sollen figures und auswertugnen hinzukommen um sehr stringent die Einschätzung der Analyse darzustellen.
>
> Dies geht insbesondere des Ladder systems, also wie die Tiefe generiert wird und dem Aufblähen wie die Partikel durch das Gel diffundieren.
>
> Dazu sollen auch entsprechende Ausschnitte erstellt werden.
> Und der running fibril diameter von 10nm soll im vergleich mit 3nm 7nm und 14 nm ergänzt werden -> für die ergänzung geht es nur um die Porendurchschnittsgröße und das Xi aus dem Amsden Fit der Simmulation.
> Für die Porengröße soll Hypopy also nicht local Thickness verwendet werden!
>
> Zunächst:
>
> Einlesen der experimentellen Netzwerkgeometrie
>
> Identifikation von Fibrillen und Verknüpfungspunkten
>
> Berechnung der ursprünglichen Fibrillenlängen
>
> Charakterisierung der Fibrillenkrümmung
>
> Erfassung der Verknüpfungstopologie
>
> Artifizielle Expansion der Struktur
>
> Möglichst weitgehende Erhaltung von
> - Fibrillenlängen
> - Fibrillenkrümmung
> - Abständen zwischen Verknüpfungspunkten
>
> Prüfung geometrischer Konsistenz und möglicher Widersprüche zwischen den Randbedingungen
>
> Keine zusätzlichen physikalischen Wechselwirkungsmodelle
>
> Berechnung der resultierenden Polymer-Volumenfraktion
>
> Vergleich mit der erwarteten Porosität bei 20 mg/mL

Wörtlich (Nachricht 2, während der Arbeit):

> Für die Bilder:
> Soll einmal der Ausschnitt mit der händisch einen eingefügten Fibrille, der resultierende simmulierte SEM Bild und die 3D konstruktion.
> möglichst quadratisch.
> dann um das Ladder System zu erklären. einmal mit einer Kreuzung auch quadratisch das Original, die Rekostruktion des SEM und das 3D Model
> und dann einen Ausschnitt mit 10 Kreuzungen im Original rekonstruiertes SEM und das 3D modell.
> und das gleiche Ausschnitt um den Faktor (siehe oben) aufgebläht, sodass nur die Verknüpfungspunkte erhalten bleiben.

## Lesart des Agenten (im Bericht zur Bestätigung genannt)

- „Ladder System“ = Tiefenskala aus den Kreuzungen (Schritt 4 der Rekonstruktion): an einer Kreuzung liegen zwei
  Fibrillen mindestens eine Faserdicke übereinander wie Sprossen einer Leiter; daraus folgt der Maßstab c der Tiefe.
- Porengröße = HyPoPy d_EDM = 6 <E> (Methods, eq. dedm), nicht die Local Thickness.
- Faserdicken 3 / 7 / 14 nm neben 10 nm: gleicher Würfel-Parametersatz (SIM_CUBE_*, phi 4,29 %, gleicher Seed),
  nur d geändert; Amsden-Fit der Simulation mit r_f = d / 2 (Funktion des Nutzers `_fit_xi`).
- Experimentelle Netzwerkgeometrie = 3D-Rekonstruktion der 7 BSE-Bilder 20 mg/mL (Rekonstruktion_Batch).
- Expansion: rein geometrisch (Energie aus relativen Abweichungen von Bindungslänge, Biegewinkel und
  Knotenabständen; Kontakte an Knoten bleiben). Faktor: lambda = (phi_rekonstruiert / phi_20mg)^(1/3).
- Diffusion durch das aufgeblähte Gel: dieselbe Expansion am periodischen SEM-Würfel (measured_20mg_D105), weil der
  rekonstruierte Ausschnitt nur eine unvollständige Schicht ist.
- „sodass nur die Verknüpfungspunkte erhalten bleiben“ = Variante, in der nur die Knoten (Topologie: Kontakte bleiben
  Kontakte) hart gehalten werden; Längen, Krümmung und Knotenabstände dürfen nachgeben.

Wörtlich (Nachricht 3, während der Arbeit):

> DemonstrationsAusschnitt: "E:\Daten Promotion Sicherung\SEM Hydrogel\CPT\Ausschnitte_Segmentiert\20mg_50nm_500kx_013-2.tif"
> Ausschnitt Ladder: "E:\Daten Promotion Sicherung\SEM Hydrogel\CPT\20mg_50nm_350kx_011_Ladder.tif"
> Ausschnitt Example: "E:\Daten Promotion Sicherung\SEM Hydrogel\CPT\20mg_50nm_350kx_011_Excample.tif"

## Lesart nach Nachricht 3 (ersetzt die Auswahl der Ausschnitte durch den Agenten)

- Die drei Dateien stehen in `config.DATA_CHAPTER_CROPS`. Der Demonstrationsausschnitt ist Crop 2 der Iteration 1
  (pixelgleich geprüft). Ladder und Example sind pixelgleiche Ausschnitte von `20mg_50nm_350kx_011` (Lage per
  Template-Matching, danach exakter Vergleich; `DATA_CHAPTER_IMAGE = EXPAND_DETAIL_IMAGE` = dieses Bild).
- Ladder: 163 × 163 px (126 nm), 7 X-Kreuzungen der Rekonstruktion. Example: 425 × 425 px (328 nm), 27 X-Kreuzungen
  (die Rekonstruktion zählt mehr Kreuzungen als die „~10“ der Nachricht).
- Die Datenpfade wurden auf `SEM_DATA_ROOT = E:\Daten Promotion Sicherung\SEM Hydrogel\CPT` umgestellt (Daten vom
  Nutzer verschoben).
- „aufgebläht, sodass nur die Verknüpfungspunkte erhalten bleiben“ = Variante „only junctions held“ (Kontakte hart,
  Länge, Krümmung und Knotenabstände mit Gewicht 0,01), Faktor λ = 2,006 (Würfel: φ 11,97 % → 1,48 %).

Wörtlich (Nachricht 4, 2026-11-11, Antwort auf die offenen Fragen):

> Genau, die Tiefe wird durch die Kreuzungen, bei denen sich Zweige überkreuzen, herausgelesen, richtig? Die Faserdicken sollen beim
> gleichen Skelett berechnet werden. Der Aufblähfaktor hast du jetzt gerade x, y und z einfach aufgebläht. Ich würde gerne eine
> Version haben, in der nur z aufgebläht wird. Das ist plausibel. Die Parameter, die man aus dem SEM-Bild herauslesen kann bezüglich
> der Länge der zwischen den Kreuzungen und auch die Kurvigkeit, soll erhalten bleiben. Die Gewichte der Expansion verstehe ich nicht.
> Nee, der Ausschnitt passt. Er sollte nur weiter eingezoomt werden. Ich bin eher für Kontakterhalt als Längenerhalt. Ganz wichtig,
> mir hat bei der Segmentierung der ursprünglichen Vibrillen ist ein Fehler unterlaufen. Werden diese genutzt, um den Um den
> Algorithmus zu erhalten. Oder werden die bei jeder Messung neu eingelesen und analysiert? Und könnte eine Verbesserung der
> Segmentierung denn ganzen Prozess verbessern.

Nachfrage (Nachricht 5): „was verstehst du unter der segmentierung die ich oben erwähnt habe“

## Lesart nach Nachricht 4

- Ladder bestätigt: Tiefenskala aus den Kreuzungen.
- Faserdicken beim gleichen Skelett: Mittellinien des Würfels chapter_d10 unverändert, nur die Radien × d/10 (φ ∝ d²);
  `DIAM_CMP_MODE = "same skeleton"`. Der erste Lauf bei gleichem φ bleibt als diameter_comparison_same_phi.json erhalten.
- Expansion nur in z (`expand.expand_z`): x, y jeder Perle bleiben (projizierte Längen zwischen Kreuzungen und Krümmung = alles,
  was das SEM-Bild zeigt, exakt erhalten), jeder Kontakt behält seinen z-Versatz (Kontakterhalt), jede Bindung folgt der
  affinen z-Streckung, soweit die Kontakte es erlauben (lineares Ausgleichsproblem, keine Modellgewichte).
  λ_z aus der Polymermenge: λ_z = φ0 / 1,48 % (wie λ³ = φ0/φ isotrop). Die isotrope Version bleibt daneben bestehen.
- „weiter eingezoomt“ = die 3D-Ansichten füllen das Panel (Kamera auf die projizierte Box statt auf die Hüllkugel).
- Segmentierung = die händisch gezeichneten Polylinien (ImageJ-Overlay) in Ausschnitte_Segmentiert/013-1…4 (Lesart, Nachfrage offen).
