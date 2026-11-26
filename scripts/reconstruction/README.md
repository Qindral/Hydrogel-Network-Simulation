# reconstruction: aktuelle Einstiegspunkte

[Vollständige Aufrufmatrix](../../WORKFLOW_MIGRATION_MATRIX.md). Package-Installation vorausgesetzt.

| Datei | Beschreibung / Modi |
|---|---|
| [renderer_calibration_auto.py](renderer_calibration_auto.py) | Renderer calibration on the AUTOMATIC centre lines (user, 2026-11-11: "das blaue ist wesentlich besser als das handgezeichnete.  |
| [renderer_calibration_image.py](renderer_calibration_image.py) | Renderer calibration on the WHOLE image 013 (user, 2026-11-13: "der unterschied ist nur marginal evtl ändert sich das mit einer  |
| [report.py](report.py) | Reconstruction reports with separate scientific profiles.  --mode final / joint |
| [rod_renderer_compare.py](rod_renderer_compare.py) | Comparison of two runs of the rod-renderer protocol (user plan 2026-11-24, docs/task_rod_renderer_simplification.md); without arguments all comparisons of the protocol |
| [rod_renderer_simplification.py](rod_renderer_simplification.py) | Simplification of the rod renderer (cylinder → Gaussian profile) and refit with additional rods on image 013, phases A–C of the user plan of 2026-11-24; whole image, automatically detected fibrils, GPU (user, 2026-11-25) |
| [run_pipeline.py](run_pipeline.py) | Main pipeline, in order: 2D SEM image -> 3D reconstruction -> 3D pore size -> final evaluation (scripts/README.md).  |
| [sem_fibres_convergence.py](sem_fibres_convergence.py) | Convergence check of the iterative fibre reconstruction: the last iteration of the variant FIBRE_READING (user,  |
| [sem_fibres_iterative.py](sem_fibres_iterative.py) | Iterative fibre reconstruction of one SEM image pair with the joint BSE + SE fit (user, 2026-10-15): FIBRE_ITERATIONS  |
| [sem_interactive.py](sem_interactive.py) | Interactive tool for one SEM image (user, 2026-10-26): open an image and reconstruct it in 3D (the method of  |
| [sem_joint_bse_se.py](sem_joint_bse_se.py) | Joint BSE + SE depth reconstruction (user, 2026-10-15): the T1 (BSE) and T2 (SE) images of the same scan share the  |
| [sem_rod_batch.py](sem_rod_batch.py) | Rod reconstruction on all CPT evaluation images (task docs/task_sem_rod_batch.md).  |
| [sem_rod_calibration_iter1.py](sem_rod_calibration_iter1.py) | SEM rod renderer, iteration 1: calibration of the imaging model on segmented crops.  |
| [sem_rod_full_image.py](sem_rod_full_image.py) | SEM rod renderer on the whole image 20mg_50nm_500kx_013 (task docs/task_sem_rod_full_image.md).  |
| [sem_rod_full_recalibration.py](sem_rod_full_recalibration.py) | Whole image, step 2: renderer recalibrated on the whole image, model corrections, depth scale and  |

Konfiguration/Ausgabeprofile unverändert. Joint-Bericht berechnet gepoolte Fits, Complete-Bericht HyPoPy-Beispielkarten.
