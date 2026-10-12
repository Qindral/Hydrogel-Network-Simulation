# Auftrag (Nutzer, 2026-10-12): Rekonstruktion auf alle CPT-Auswertungsbilder

Wörtlich, während der Nachkalibrierung am Gesamtbild 013:

> wende auch auf diese Bilder an:
> E:\Daten Promotion Sicherung\SEM\Auswertungsbilder\CPT

Ordner (nur lesen): 16 TIFF (FEI, 1024 × 1536, uint16), dazu `20mg_100nm_80kx_009.png` (kein TIFF) und
Unterordner `obsolete` (beide nicht verwendet). Pixelgrößen 0.54–3.37 nm; Detektor T1 (Signal BSE, wie
013) oder T2 (Signal SE); 20 mg/mL und 42 mg/mL; Kontrast/Helligkeit verschieden.

Umsetzung (Lesart des Agenten):
- Dieselbe Pipeline wie für 013 (Mittellinien, Fit mit Sichtbarkeitsgrenze, Breite pro Stäbchen,
  Aussortieren, Skala aus X-Kreuzungen, Fibrillen, Persistenzlänge), alle Pixel-Parameter aus nm-Werten.
- Renderer (A0, σ0, k) pro Bild kalibriert, Helligkeitsgesetz „lin“ aus Iteration 1 (für SE-Bilder
  ungeprüft, im Bericht markiert).
- Ausgaben nach `E:\Daten Promotion Sicherung\SEM\CPT\Rekonstruktion_Batch\<Bild>` und eine Übersicht.
