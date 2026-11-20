# Brownian Dynamics, SPT-Auswertung und Transportanpassung

Aktuelle Implementierungen; Aufruf direkt aus der Datei, ohne Konsolenargumente.
Parameter und Ausgabepfade: hydrosim/config.py. Die mathematischen Funktionen bleiben unverändert.

| Skript | Art | Zweck |
|---|---|---|
| [amsden_fit.py](amsden_fit.py) | Rechenlauf | Normalised D_eff / D0, anomalous exponent n and Amsden fit of the pore size, for the simulated cube and the measured 20 mg/mL SPT data, the same way as Hydrogel-Data-Analysis MSD_N… |
| [cube_complete_run.py](cube_complete_run.py) | Rechenlauf | Complete run on the calibrated cube (user, 2026-10-13): geometric cross-sections in x, y and z (pore = outside the fibrils, no SEM grey image, no thresholds) -> HyPoPy local thickn… |
| [cube_particles.py](cube_particles.py) | Rechenlauf | Cube defined by parameters, chosen particle sizes simulated through it (user, 2026-10-28). Parameters: the SIM_CUBE_* block of hydrosim/config.py (fibril diameter, phi, persistence… |
| [cube_uncertainty.py](cube_uncertainty.py) | Rechenlauf | Uncertainty of the 3D pore sizes and of the diffusion of the calibrated cube: network realisations (UNC_SEEDS at the cube parameters) and the ranges of the calibration (UNC_PHI, UN… |
| [diffusion_match.py](diffusion_match.py) | Rechenlauf | Network matched to the measured particle diffusion (user, 2026-10-13): vary fibre volume fraction and fibril (contour) length (MATCH_POINTS) of the rigid network until D/D0 and the… |
| [diffusion_match_chapter.py](diffusion_match_chapter.py) | Rechenlauf | Network matched to the Amsden fit of the data chapter (user, 2026-10-27): fibril diameter 10 nm (CHAPTER_D_NM, variant 20 nm = literal 'radius 10 nm'), fibre volume fraction phi sc… |
| [diffusion_match_loc.py](diffusion_match_loc.py) | Rechenlauf | Does the measured localisation error explain the measured anomalous exponent? For selected networks of the diffusion match (diffusion_match.py), the tracks of 35 and 50 nm particle… |
| [dynamic_scan.py](dynamic_scan.py) | Rechenlauf | Dynamic network scan (docs/task_dynamic_network.md, user 2026-10-13): Monte-Carlo jitter of the fibrils of the calibrated cube (DYN_JITTER_NM) with dynamic bonds (open with DYN_P_O… |
| [sem013_expanded_diffusion.py](sem013_expanded_diffusion.py) | Rechenlauf | Diffusion through the reconstructed network of 013 (user, 2026-11-20): native 5 / 10 nm (Amsden mesh vs HyPoPy 3D), expansion 'balanced' by bisection of lambda in [1, 5] until 35 / 50 nm give D/D0 0.13 / 0.07, HyPoPy 3D, anomalous exponent with 60 nm localisation error |
| [spt_comparison.py](spt_comparison.py) | Rechenlauf | Comparison of the simulated particle diffusion with the measured one (SPT, 20 mg/mL) and a diagnostic of the assumption "no swelling or shrinking" (user, 2026-10-12): at which fibr… |

Datenabhängigkeiten und Reihenfolge: [Skriptführer](../README.md).
Funktionen und Zuständigkeiten: [Architektur](../../docs/architecture.md).
