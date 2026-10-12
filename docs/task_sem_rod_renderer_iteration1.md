# Auftrag (Nutzer, 2026-10-12): SEM-Renderer für Stäbchen, Iteration 1

Wörtliche Aufgabenstellung des Nutzers, gekürzt nur um Formatierung.

## Kontext
In dieser Aufgabe geht es um den SEM-Algorithmus, also den Algorithmus, der die Graustufenbilder
liefert. Langfristiges Ziel ist ein Algorithmus, der aus einem einzelnen SEM-Graustufenbild für
beliebig viele Stäbchen rekonstruiert: die 3D-Lage (x, y, z), die Länge, die Flexibilität bzw.
Persistenzlänge. Aber auch der Algorithmus 3D-Modell → 2D-Graustufenbild.
Es geht um ein physikalisch sinnvolles Modell und die richtige Idee von Tiefe. Pixelgenaues Treffen
ist ausdrücklich NICHT das Ziel, Overfitting MUSS vermieden werden.
Diese Aufgabe ist die erste Iteration: die Kalibrierung des Bildgebungsmodells (Renderer) an
einfachen Ausschnitten.

## Input
Ordner `E:\Daten Promotion Sicherung\SEM\CPT\Ausschnitte_Segmentiert` mit Ausschnitten von jeweils
1–2 Stäbchen, deren XY-Verlauf bekannt bzw. aus der Segmentierung ableitbar ist.
Schritt 0: Ordnerinhalt lesen und kurz berichten (Dateitypen und Anzahl, Bildgröße und Bittiefe,
Masken / Mittellinien / Metadaten wie Pixelgröße, kV, Detektor, wie die XY-Mittellinie gewonnen
wird). Danach ohne weitere Rückfrage weiterarbeiten.

## Task
1. Stäbchenmodell: XY-Mittellinie FIX aus den Daten. Frei nur das z-Profil entlang der Mittellinie
   mit wenigen Freiheitsgraden (Offset, Neigung, Krümmung; Polynom niedriger Ordnung oder Spline mit
   3–4 Knoten), ggf. der Radius. Referenz: der höchste Punkt aller Stäbchen im Ausschnitt liegt bei
   z = 0, alles andere relativ dazu nach unten.
2. Renderer (Startidee, verbessern erwünscht): gaußförmiges Helligkeitsprofil quer zur Achse;
   Helligkeit und scheinbare Breite / Unschärfe hängen von z ab (tiefer = dunkler und breiter bzw.
   defokussiert). Optional: SE-Kantenüberhöhung, Verdeckung an Kreuzungen (oberes Stäbchen gewinnt),
   Hintergrundniveau, PSF, Rauschmodell.
3. Bewertungsfunktion („intelligent“, nicht nur Pixel-MSE): strukturelle Maße kombinieren, z. B.
   Intensitätsprofile senkrecht zur Achse entlang der Mittellinie, Helligkeits- und Breitenverlauf
   entlang des Stäbchens, NCC bzw. SSIM auf geglättetem Bild, Gradienten- / Kantenähnlichkeit, plus
   Regularisierung (Glattheit des z-Profils). Wahl kurz begründen.
4. Optimierung: Methode frei (z. B. differenzierbar in PyTorch, scipy, CMA-ES); pro Ausschnitt
   z-Parameter optimieren.
5. Wechselschleife: Renderer-Parameter GLOBAL (für alle Ausschnitte gleich), z-Parameter PRO
   STÄBCHEN; abwechselnd z bei festem Renderer, dann Renderer bei festen z optimieren.
6. Overfitting-Kontrolle: Renderer auf einem Teil kalibrieren, auf dem Rest testen
   (Kreuzvalidierung). Berichten, welche Parameter gut / schlecht bestimmt sind (Profil-Likelihood
   oder Hessian). Absolute z-Werte können schlecht bestimmbar sein: ehrlich sagen, keine
   Scheinpräzision.

## Freiheit
Methodisch frei; bessere Renderer- / Score- / Optimierungsansätze nutzen und in 1–2 Sätzen
begründen. Code modular (Modell / Renderer / Score / Optimierer getrennt). Später werden XY, Länge,
Richtung und Persistenzlänge frei, am Ende Bilder mit vielen Stäbchen und unbekannter Anzahl.

## Constraints
- Originaldateien im Eingabeordner NIEMALS verändern, überschreiben oder löschen.
- Alle Ausgaben in `E:\Daten Promotion Sicherung\SEM\CPT\Rekonstruktion_Iteration1`.
- pip-Installationen erlaubt, kurz nennen.
- Keine Features außerhalb der Aufgabe (keine GUI, keine Gesamtbild-Analyse).

## Output
- Python-Code (Module plus ein Hauptskript, das alles reproduzierbar ausführt).
- Pro Ausschnitt eine Abbildung: Original | Simulation | Residuum | z-Profil der Stäbchen.
- Pro Ausschnitt eine JSON-Datei mit gefitteten Parametern und Unsicherheiten.
- report.md: Renderer-Modell und Bewertungsfunktion (mit Begründung), globale Renderer-Parameter,
  Scores Training vs. Test, Aussagen zur Bestimmbarkeit von z, konkrete Verbesserungsvorschläge.
- Nach jedem Hauptschritt eine Zeile: ✅ [was erledigt ist].

## Stop conditions
- Wechselschleife stoppen, wenn sich der Test-Score über 2 Runden um < 1 % verbessert, spätestens
  nach 5 Runden.
- Stoppen und nachfragen, falls sich keine eindeutige XY-Mittellinie gewinnen lässt oder die
  Ausschnitte mehr als 2 Stäbchen enthalten.

## Nach erfolgreicher Aufgabe
Zeigen: Originalbild mit Segmentierung, simuliertes 2D-Graustufenbild und das 3D-Modell, frei im
Raum drehbar.

## Zusatz des Nutzers
Die Ausschnitte stammen aus verschiedenen Höhen desselben Ausgangsbildes; manches ist sehr dunkel,
weil es tiefer liegt. Die Information der Ausschnitte soll zusammengenommen werden, sodass z. B. ein
Ausschnitt weiter vorne liegt als ein anderer, während der 2D-Erzeugungsalgorithmus gleich bleibt.
Bisherige Simulationen pausieren und mit dem fertigen 2D-Bildalgorithmus zur eigentlichen Aufgabe
übergehen. Alles im Simulations-Repo, damit es nahtlos weitergeht.
