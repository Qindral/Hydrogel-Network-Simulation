# Druckgeometrie und STL-Export

Aktuelle Implementierungen; Aufruf direkt aus der Datei, ohne Konsolenargumente.
Parameter und Ausgabepfade: hydrosim/config.py. Die mathematischen Funktionen bleiben unverändert.

| Skript | Art | Zweck |
|---|---|---|
| [cube_print.py](cube_print.py) | Geometrie / Export | Printable cube of the calibrated 20 mg/mL network (user, 2026-10-13: rod diameter 4 mm, cube 20 x 20 x 20 cm, scaled / cut out, saved as STL). |
| [cube_print_pores.py](cube_print_pores.py) | Geometrie / Export | Printed cubes of the SEM-calibrated network PRINT_CUBE_STATE (user, 2026-10-16): edge PRINT_CUBE_EDGE_MM, scaled (PRINT_CUBE_VARIANTS) so that the mean rod diameter is 5 mm, and so… |
| [sem_print_model.py](sem_print_model.py) | Geometrie / Export | Printable STL of the reconstructed SEM image (user, 2026-10-16): base plate with the binary SEM image engraved (PRINT_SEM_ENGRAVE_MM, the user's loose threshold of the image), a ma… |

Datenabhängigkeiten und Reihenfolge: [Skriptführer](../README.md).
Funktionen und Zuständigkeiten: [Architektur](../../docs/architecture.md).
