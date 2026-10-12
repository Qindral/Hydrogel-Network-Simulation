# Auftrag (Nutzer, 2026-10-12): zurück zum ursprünglichen Plan mit den gemessenen Kennzahlen

Wörtlich: „Stelle die Darstellungen als html dar und gehe dann zu dem Ursprünglichen Plan über“
(Plan B in PLAN.md: Netzwerk → SEM → HyPoPy → Diffusion).

Auf die Frage, wie das Quellen simuliert werden soll:

> ich würde eine annahme machen bevor wr schwimmen - es gibt kein Quellen oder schrumpfen.

Folgerungen (Lesart des Agenten, dem Nutzer mitgeteilt):
- Das Netz im SEM (CPT) ist das Netz im Gel. Ziel des Netzwerkgenerators ist die gemessene Geometrie:
  Faserdicke 9 nm (Entscheidung des Nutzers), Faservolumenanteil wie gemessen (~8 % im Kern der
  sichtbaren Schicht), Persistenzlänge ~54 nm (3D), Abschnittslänge ~32 nm, Koordination ~3.2,
  ~15 Kontakte pro µm Faser, Porengröße 3D ~37 nm.
- Widerspruch zur Konzentration (20 mg/mL, 1.35 g/cm³ → 1.48 %): ohne Schrumpfen enthielte eine
  9-nm-Faser nur ~18 % Protein (hydratisierte Faser), oder die Tiefenskala ist zu klein geschätzt.
  Offen für den Nutzer.
- Prüfung über den ganzen Weg: Netz erzeugen → SEM-Bild mit dem kalibrierten Renderer simulieren →
  dieselbe Rekonstruktion → Kennzahlen mit den Messungen vergleichen (zugleich Test der Rekonstruktion
  mit bekannter Wahrheit). Danach Porengeometrie und Diffusion im Netz (ursprünglicher Plan).

## Antworten des Nutzers auf die offenen Punkte nach dem Würfel (2026-10-12)

Fragen waren: 1 Persistenzlänge 300 nm?, 2 Volumenanteil ~11 %?, 3 Kontaktregeln ändern?, 4 größerer
SEM-Block?, 5 gleiche Schwellenregel für HyPoPy?, 6 sichtbare Tiefe 85 nm ins SEM-Modell?

> wie groß ist gerade die Persistenz länge und die Faser länge - wenn ich es richtig weiß 65 nm und 50 nm
> 2. Volumenanteil wie die trocken gemessene Probe
> 3. ja
> 4. die schwellen sollen die durchstich poren segmentieren (keine Faser innerhalb dieser dünnen schicht wird zur pore) und die lockere schwelle (nur die erste Faser schicht wird segmentiert, der rest ist pore)
> 6. ja

Lesart des Agenten:
- „4.“ beantwortet Frage 5 (Schwellenregel); Frage 4 (größerer SEM-Block) bleibt offen, Frage 1 als Rückfrage.
- Volumenanteil: so, dass das simulierte SEM-Bild nach derselben Rekonstruktion die gemessene Faserdichte zeigt.
- Kontaktregel: Haftung an Kreuzungen (network.adhere_crossings), Haftabstand wird kalibriert.
- Schwellen: Regelmasken aus den Faserachsen (restriktiv: keine Faser bis 85 nm Tiefe; locker: Achse
  bis eine Faserdicke 9 nm unter der obersten Lage), Schwelle mit größter Überdeckung (IoU). Bei den
  gemessenen Bildern aus den rekonstruierten Achsen, beim simulierten aus beiden.
- Sichtbare Tiefe 85 nm: SEM_VISIBLE_DEPTH_NM = 85; der interne Rahmen der Renderer-Fits heißt jetzt
  RECON_FIT_DEPTH_NM = 33 (keine physikalische Tiefe, alle Fits bleiben gültig).

## Antworten des Nutzers nach der Kalibrierung (2026-10-13)

Fragen waren: 1 Dicke der „ersten Faserschicht“ (9/18/27/36 nm)?, 2 sichtbare Tiefe 85 nm oder ~105 nm
(Rekonstruktion unterschätzt bei φ 0,10)?, 3 Lp 450 nm übernehmen?, 4 größerer Würfel für den Druck?

> 1. aus dem Würfel werden ca 3 Faserschichten herausgenommen - ich denke das bei 60 nm ein guter Wert ist - dann das thresholding wie oben beschrieben gemacht.
> 2. die sichtbare Tiefe entsprechend anpassen. der z faktor ist sehr bilderstellalgorithmus gebunden
> 3. ja gerne übernehmen
> 4. super den Würfel für den Druck auf rod durchmesser 4mm und würfel kante 20 x 20 x 20 cm skalieren/ausschneiden als STL speichern

Lesart des Agenten (dem Nutzer mitgeteilt):
- Das SEM-Bild zeigt eine Schicht von 60 nm (~3 Faserschichten): SEM_VISIBLE_DEPTH_NM = 60. Restriktiv: keine
  Faser in diesen 60 nm; locker: nur die erste der drei Schichten (oberste 20 nm) ist fest.
- Die Tiefenskala der Rekonstruktion ist an das Bildmodell gebunden: Für rekonstruierte Achsen (echte und
  simulierte Bilder) werden die Regeltiefen deshalb als Anteil der rekonstruierten sichtbaren Tiefe gesetzt
  (restriktiv: alle sichtbaren Fasern, locker: oberstes Drittel), für wahre Achsen in nm (60 / 20 nm).
- Druck: Faser 9 nm → 4 mm (0,444 mm/nm), Kante 200 mm → 450 nm Netz, aus dem periodischen Netz geschnitten.
