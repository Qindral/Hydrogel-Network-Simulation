# Linien-, Positions- und Rendererdiagnostik sowie synthetische Prüfung

Aktuelle Implementierungen; Aufruf direkt aus der Datei, ohne Konsolenargumente.
Parameter und Ausgabepfade: hydrosim/config.py. Die mathematischen Funktionen bleiben unverändert.

| Skript | Art | Zweck |
|---|---|---|
| [detection_vs_manual.py](detection_vs_manual.py) | Diagnostik | Automatic centre lines against the user's hand-drawn polylines (user, 2026-11-11: "wie läuft der Test nun auf dem neuen Bild? Wieviele Fasern werden gefunden"). |
| [dummy_crop.py](dummy_crop.py) | Diagnostik | Dummy example: the whole reconstruction chain on one small real crop (user, 2026-11-11, DUMMY_CROP = "erster Test"/ 20mg_50nm_350kx_012.tif, 168 x 135 px, 0.77 nm/px, 17 hand-drawn… |
| [position_refinement_test.py](position_refinement_test.py) | Diagnostik | Position of the centre lines (user, 2026-11-11: "before changing the renderer we must improve the position of the rods - make some improvements"): recon/position.fit_position (one … |
| [renderer_transfer_test.py](renderer_transfer_test.py) | Diagnostik | Renderer of iteration 1 on crops of other images (user, 2026-11-11: "Evtl kannst du damit den Renderer Testen und verbessern"). |
| [sem_synthetic_check.py](sem_synthetic_check.py) | Diagnostik | End-to-end check with known truth (task docs/task_network_from_sem.md): generate a 3D network with the measured 20 mg/mL statistics, render a synthetic SEM image with the renderer … |

Datenabhängigkeiten und Reihenfolge: [Skriptführer](../README.md).
Funktionen und Zuständigkeiten: [Architektur](../../docs/architecture.md).
