# Druckgeometrie und STL-Export

Aktuelle Implementierungen; Aufruf direkt aus der Datei, ohne Konsolenargumente.
Parameter und Ausgabepfade: hydrosim/config.py. Die mathematischen Funktionen bleiben unverändert.

Eigener Codebereich seit 2026-12-10 (Nutzer: "das Printing als eigenen Code verwalten. -> abhängige Skripte mitnehmen"):
Bibliothek [hydrosim.printing](../../src/hydrosim/printing/README.md) (printmodel, joint, fibres_iter). Hierher verschoben wurden
die Skripte, die die Daten des SEM-Druckmodells erzeugen. Reihenfolge: sem_joint_bse_se.py → sem_fibres_iterative.py
(→ sem_fibres_convergence.py) → sem_print_model.py.

| Skript | Art | Zweck |
|---|---|---|
| [cube_print.py](cube_print.py) | Geometrie / Export | Printable cube of the calibrated 20 mg/mL network (user, 2026-10-13: rod diameter 4 mm, cube 20 x 20 x 20 cm, scaled / cut out, saved as STL). |
| [cube_print_pores.py](cube_print_pores.py) | Geometrie / Export | Printed cubes of the SEM-calibrated network PRINT_CUBE_STATE (user, 2026-10-16): edge PRINT_CUBE_EDGE_MM, scaled (PRINT_CUBE_VARIANTS) so that the mean rod diameter is 5 mm, and so… |
| [sem_joint_bse_se.py](sem_joint_bse_se.py) | Rekonstruktion | Joint BSE + SE depth reconstruction (user, 2026-10-15): T1 (BSE) and T2 (SE) images of the same scan share the depth of every fibril; output RECON_JOINT_OUT. |
| [sem_fibres_iterative.py](sem_fibres_iterative.py) | Rekonstruktion | Iterative fibre reconstruction of one SEM image pair with the joint BSE + SE fit (user, 2026-10-15); output FIBRE_OUT (input of sem_print_model). |
| [sem_fibres_convergence.py](sem_fibres_convergence.py) | Prüfung | Convergence check of the iterative fibre reconstruction (FIBRE_CONV_*). |
| [sem_print_model.py](sem_print_model.py) | Geometrie / Export | Printable STL of the reconstructed SEM image (user, 2026-10-16): base plate with the binary SEM image engraved (PRINT_SEM_ENGRAVE_MM, the user's loose threshold of the image), a ma… |

Datenabhängigkeiten und Reihenfolge: [Skriptführer](../README.md).
Funktionen und Zuständigkeiten: [Architektur](../../docs/architecture.md).
