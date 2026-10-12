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
