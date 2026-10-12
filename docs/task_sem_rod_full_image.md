# Auftrag (Nutzer, 2026-10-12): SEM-Renderer auf das Gesamtbild

Wörtlich, nach Iteration 1 (`task_sem_rod_renderer_iteration1.md`):

> das schaut sehr gut aus - nun mache mit dem gesamt ausschnitt weiter

Auf die Rückfrage, ob das ganze Originalbild gemeint ist (Mittellinien automatisch oder selbst
segmentiert, Renderer fest oder neu kalibriert, Tiefenskala und Referenz):

> mit dem Gesamtbild

Die drei Einzelfragen blieben unbeantwortet. Umgesetzt mit den vorgeschlagenen Standardwerten:

1. XY-Mittellinien automatisch aus dem Bild; das Overlay wird dem Nutzer gezeigt.
2. Renderer aus Iteration 1 fest (Gesetz „lin“, D = 33 nm, A0, σ0, k aus `final_lin`); gefittet
   werden nur z der Stäbchen und der Hintergrund.
3. Tiefenskala D = 33 nm als Konvention. z im Bezugssystem von Iteration 1, zusätzlich relativ zum
   hellsten Stäbchen des Gesamtbilds.

Weiterhin gilt aus Iteration 1: physikalisch sinnvolles Modell, kein pixelgenaues Treffen, kein
Overfitting, ehrliche Unsicherheiten, Rohdaten nur lesen.
Ausgaben nach `E:\Daten Promotion Sicherung\SEM\CPT\Rekonstruktion_Gesamtbild`.

## Antwort des Nutzers auf die offenen Punkte (2026-10-12, wörtlich)

> 1. genau
> 2. ja genau nun den Renderer nachkallibrieren
> 3. nein, kann verbessert werden
> 4. ja gern
>
> max tiefe faserdicke, darf nun etwas verbessert werden

Bezug (Fragen aus dem Bericht): 1 Modellkorrektur (z ≤ D ohne Deckkraft, Grate ohne Helligkeit über dem
Hintergrund verwerfen), 2 Renderer am Gesamtbild nachkalibrieren, 3 Tiefenkonvention „unter der
obersten Faserlage“ behalten?, 4 längere Fibrillen bzw. Anbindung an die Netzwerksimulation.

Lesart des Agenten:
- 1 und 2 umsetzen; Kreuzvalidierung über Kacheln (Schachbrett).
- 3 + „max tiefe faserdicke“: Die sichtbare Tiefe D wird nicht mehr gesetzt, sondern über die Kreuzungen
  geschätzt (übereinanderliegende Fasern: Achsabstand ≥ Faserdicke); die Faserdicke kommt aus den Daten
  (Breite pro Stäbchen statt einer globalen Breite).
- 4: zuerst längere Fibrillen (Verbinden der Abschnitte über Kreuzungen nach Richtung und Tiefe),
  Anbindung an die Netzwerksimulation danach.
