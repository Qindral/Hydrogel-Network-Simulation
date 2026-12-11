# reconstruction: aktuelle Einstiegspunkte

[Vollständige Aufrufmatrix](../../WORKFLOW_MIGRATION_MATRIX.md). Package-Installation vorausgesetzt.

| Datei | Beschreibung / Modi |
|---|---|
| [renderer_calibration_auto.py](renderer_calibration_auto.py) | Renderer calibration on the AUTOMATIC centre lines (user, 2026-11-11: "das blaue ist wesentlich besser als das handgezeichnete.  |
| [renderer_calibration_image.py](renderer_calibration_image.py) | Renderer calibration on the WHOLE image 013 (user, 2026-11-13: "der unterschied ist nur marginal evtl ändert sich das mit einer  |
| [report.py](report.py) | Reconstruction reports with separate scientific profiles.  --mode final / joint |
| [occlusion_batch.py](occlusion_batch.py) | Gauss Simulation (V3, standard): occlusion renderer with the bell fitted to V1 (OCC_GLOCKE_*) on NET_IMAGES (--alle: all 20 mg/mL), depth law NET_DEPTH_LAW (Gaussian), volumetric 3D network and HyPoPy cross-sections; --only, --pores-only |
| [run_pipeline.py](run_pipeline.py) | Main pipeline, in order: 2D SEM image -> 3D reconstruction -> 3D pore size -> final evaluation (scripts/README.md).  |
| [sem_interactive.py](sem_interactive.py) | Interactive tool for one SEM image (user, 2026-10-26): open an image and reconstruct it in 3D (the method of  |
| [sem_rod_batch.py](sem_rod_batch.py) | Rod reconstruction on all CPT evaluation images (task docs/task_sem_rod_batch.md).  |
| [sem_rod_calibration_iter1.py](sem_rod_calibration_iter1.py) | SEM rod renderer, iteration 1: calibration of the imaging model on segmented crops.  |
| [sem_rod_full_image.py](sem_rod_full_image.py) | SEM rod renderer on the whole image 20mg_50nm_500kx_013 (task docs/task_sem_rod_full_image.md).  |
| [sem_rod_full_recalibration.py](sem_rod_full_recalibration.py) | Whole image, step 2: renderer recalibrated on the whole image, model corrections, depth scale and  |

Seit 2026-12-10 nur noch zwei Renderer: Torch Simulation (V1, run_pipeline.py und sem_rod_*; Ergebnisse eingefroren im V1-Archiv) und Gauss Simulation (V3, occlusion_batch.py). Ausgemustert nach obsolete/scripts/reconstruction: rod_renderer_simplification/compare (Zylinder-Renderer-Varianten), occlusion_reconstruction (Transparenz-Varianten), occlusion_depth_profile (Log-Gesetz), occlusion_cube_views (Würfel-Ansichten). Verschoben nach scripts/printing (eigener Bereich Printing, 2026-12-10): sem_joint_bse_se, sem_fibres_iterative, sem_fibres_convergence (erzeugen die Daten des SEM-Druckmodells); renderer_calibration_auto nutzt hydrosim.printing.fibres_iter.
Konfiguration/Ausgabeprofile unverändert. Joint-Bericht berechnet gepoolte Fits, Complete-Bericht HyPoPy-Beispielkarten.
