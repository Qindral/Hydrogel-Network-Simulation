# Rekonstruktion: Funktionscode nach Rechenschritt

Die folgenden Dateien enthalten die tatsächlichen Definitionen. Beim Aufteilen wurden die
Berechnungen, Signaturen und Defaults beibehalten; Verweise und Importe zeigen auf die neuen Orte.

| Schritt | Implementierung | Inhalt |
|---|---|---|
| Bild und Geometrie | pipeline.py, data.py | Bild/Pixelskala, Rod/Crop-Datenklassen und Stäbchengeometrie |
| XY Initial Guess | centerlines.py | Hessian, Skelett, Graph, Lücken und Subpixel-Lage |
| Startwerte: Ausschnitt | initial_guess.py | rod_brightness, background_start, start_scene |
| Startwerte: Gesamtbild | initial_guess_full.py | start_values für Tiefenknoten und Hintergrundgitter |
| Rendern: Ausschnitt | renderer.py, model.py | CropTensors, Noise, Helligkeitsgesetz und render |
| Rendern: Gesamtbild | renderer_sparse.py | SparseImage, render und zugehörige Bild-/Profilbewertung |
| z placement: Ausschnitt | optimize.py | Fit, L-BFGS, z-/Renderer-Schritte und Kreuzvalidierung |
| z placement: Gesamtbild | z_placement.py | FullFit und dessen bedingte Block-Kovarianz/Unabhängigkeitsgruppen |
| Gemeinsamer Ganzbild-Kontext | backend_full.py | Tatsächliche Geräte-/Datentypauswahl und Tensor-Konstruktion; gemeinsam für Renderer, Startwerte, Fit und Kacheln |
| Unsicherheit: Ausschnitt | uncertainty.py | Hessian, Laplace, z-Profile, Profil-Likelihood und Renderer-Ziehungen |
| BSE/SE und Kacheln | joint.py, tiles.py | Vorhandene ergänzende Fit-Abläufe |
| Physikalische Tiefenskala | scale.py | Kreuzungen und Skalenfit |
| Renderer-Varianten (2026-11-24) | rod_models.py | Zylinder (Status quo delegiert), gauss_moment, gauss_empirical, Hybrid; Tiefe clamp/abs/free_asym; Ganzbild-Rendern render_image (GPU) |
| Protokoll-Läufe (2026-11-24/25) | rod_protocol.py, rod_compare.py | Lauf je YAML auf dem ganzen Bild mit den automatischen Linien (GPU), params/global/metrics, Entscheidungsprotokoll, Laplace in Blöcken, Phase-C-Schleife, Vergleiche und Diagnosebilder |

## Nach dem Fit

- fibrils.py: Verknüpfung, Kontur und Persistenz.
- fibres_iter.py: bisheriger iterativer Fibrillenversuch.
- pores3d.py: Poren der endlichen sichtbaren SEM-Schicht.
- report*.py: vorhandene Statistiken und Ausgaben.
- synthetic.py / truthcheck.py: synthetische Wahrheit und Vergleich.
- position.py: separater seitlicher Positionsfit.
- interactive.py: Post-Processing für die GUI.

pipeline.run_image/run_array bleibt der Gesamtbild-Orchestrator. Datenklassen in data.py,
model.py und network.py bleiben an ihren bisherigen Orten. Die Skript-Caches speichern für
die verlagerten Fit-Schritte weiterhin ihre bisherigen Zustands-Dictionaries und Arrays.

[Architektur](../../../docs/architecture.md) · [Bibliothek](../README.md)
