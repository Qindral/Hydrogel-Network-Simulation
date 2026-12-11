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
| Kacheln | tiles.py | Vorhandener ergänzender Fit-Ablauf (BSE/SE-Fit: hydrosim.printing.joint) |
| Physikalische Tiefenskala | scale.py | Kreuzungen und Skalenfit |

## Nach dem Fit

- fibrils.py: Verknüpfung, Kontur und Persistenz.
- iterative Fasern (fibres_iter) und BSE/SE-Fit (joint): seit 2026-12-10 im eigenen Bereich hydrosim.printing.
- pores3d.py: Poren der endlichen sichtbaren SEM-Schicht.
- report*.py: vorhandene Statistiken und Ausgaben.
- synthetic.py / truthcheck.py: synthetische Wahrheit und Vergleich.
- position.py: separater seitlicher Positionsfit.
- interactive.py: Post-Processing für die GUI.

pipeline.run_image/run_array bleibt der Gesamtbild-Orchestrator. Datenklassen in data.py,
model.py und network.py bleiben an ihren bisherigen Orten. Die Skript-Caches speichern für
die verlagerten Fit-Schritte weiterhin ihre bisherigen Zustands-Dictionaries und Arrays.

[Architektur](../../../docs/architecture.md) · [Bibliothek](../README.md)


Ausgemustert 2026-12-10 (Nutzer: nur Torch- und Gauß-Rendering bleiben): rod_models.py, rod_protocol.py, rod_compare.py, cube_views.py -> obsolete/src/hydrosim/recon/; occlusion_full.py ohne das erste additive Modell, das "v1"-Strichprofil, rank_depth und rod_contacts (alte Fassung: obsolete/src/hydrosim/recon/occlusion_full_vor_aufraeumen_2026-12-10.py). Tiefengesetz der Gauss Simulation: netzwerke.gauss_depth (NET_DEPTH_LAW), pro Linie mit 2–6 Punkten je nach Länge geglättet (NET_DEPTH_KNOTS_BY_LENGTH_NM, netzwerke.knot_fit, gauss_lines).
