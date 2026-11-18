> Historischer Stand vor der Workflow-Konsolidierung. Aktuelle [Architektur](../../WORKFLOW_ARCHITECTURE.md) und [Regressionen](../../WORKFLOW_REGRESSION_REPORT.md).

# Kompakte aktuelle Workflowübersicht

50 Startdateien / 52 Varianten unter scripts, dazu ein Beispiel. Dateiaufrufe benötigen die vorhandene Package-Installation; keine Konsolenargumente. Vorgaben zur externen Ergebnisspeicherung und read-only Messdaten bleiben bestehen.

[Detaillierte Funktions-/Parameter-/I/O-Belege](workflow_inventory.md) · [Lokale Dateibindungen](path_bindings.md) · [JSON](workflow_inventory.json)

Formate umfassen in der folgenden Übersicht Lese- und Schreibsignale sowie Dateinamen im Docstring. Sie sind keine pauschale Behauptung, dass jede Datei in jedem Lauf geschrieben wird. Wo kein globales OUT existiert, werden die im Code direkt verwendeten Konfigurationswurzeln angegeben; echte lokale Bindungen stehen separat.

| Startdatei | Einstieg(e) | Konfiguration / Ergebniswurzeln | Formatsignale |
|---|---|---|---|
| [examples/periodic_coordinates.py](../../examples/periodic_coordinates.py) | `main` |  |  |
| [scripts/analysis/data_chapter_crops.py](../../scripts/analysis/data_chapter_crops.py) | `main` | `OUT = C.OUTPUT_ROOT / 'data_chapter'` | .json, .md, .npz, .pkl, .tif |
| [scripts/analysis/diameter_comparison.py](../../scripts/analysis/diameter_comparison.py) | `main` | `OUT = C.OUTPUT_ROOT / 'diameter_comparison'` | .json, .pkl |
| [scripts/analysis/sem_final_evaluation.py](../../scripts/analysis/sem_final_evaluation.py) | `main` | `OUT = C.RECON_BATCH_OUT / 'final_evaluation'` | .csv, .json, .pdf |
| [scripts/analysis/sem_joint_summary.py](../../scripts/analysis/sem_joint_summary.py) | `main` | `RECON_JOINT_OUT = C.RECON_JOINT_OUT` | .json, .pkl |
| [scripts/diffusion/amsden_fit.py](../../scripts/diffusion/amsden_fit.py) | `main` | `OUT = C.OUTPUT_ROOT / C.CUBE_STATE / 'complete_run' / 'amsden'` | .json, .npz, .pdf, .pkl |
| [scripts/diffusion/cube_complete_run.py](../../scripts/diffusion/cube_complete_run.py) | `main` | `OUT = C.OUTPUT_ROOT / C.CUBE_STATE / 'complete_run'` | .json, .npz, .pkl |
| [scripts/diffusion/cube_particles.py](../../scripts/diffusion/cube_particles.py) | `main` | `OUT = C.OUTPUT_ROOT / 'cube_particles' / C.SIM_CUBE_NAME` | .json, .npy, .npz, .pkl |
| [scripts/diffusion/cube_uncertainty.py](../../scripts/diffusion/cube_uncertainty.py) | `main` | `OUT = C.OUTPUT_ROOT / 'cube_uncertainty' if C.CUBE_STATE == 'measured_20mg_D60' else C.OUTPUT_ROOT / C.CUBE_STATE / 'uncertainty'` | .csv, .json, .pdf, .pkl |
| [scripts/diffusion/diffusion_match.py](../../scripts/diffusion/diffusion_match.py) | `main` | `OUT = C.OUTPUT_ROOT / 'diffusion_match'` | .json, .npz, .pkl |
| [scripts/diffusion/diffusion_match_chapter.py](../../scripts/diffusion/diffusion_match_chapter.py) | `main` | `OUT = C.OUTPUT_ROOT / 'diffusion_match_chapter'` | .json, .npy, .npz, .pkl |
| [scripts/diffusion/diffusion_match_loc.py](../../scripts/diffusion/diffusion_match_loc.py) | `main` | `HYDRO_ANALYSIS_ROOT = C.HYDRO_ANALYSIS_ROOT`; `SPT_RESULT_FILE = C.SPT_RESULT_FILE` | .json, .npz, .pkl |
| [scripts/diffusion/dynamic_scan.py](../../scripts/diffusion/dynamic_scan.py) | `main` | `OUT = C.OUTPUT_ROOT / C.CUBE_STATE / 'dynamic'` | .json, .md, .npz, .pkl |
| [scripts/diffusion/spt_comparison.py](../../scripts/diffusion/spt_comparison.py) | `main` | `OUT = C.OUTPUT_ROOT / 'spt_comparison'` | .json, .pdf, .pkl, .xlsx |
| [scripts/expansion/expansion_diffusion.py](../../scripts/expansion/expansion_diffusion.py) | `main`, `run_z` | `SRC = C.OUTPUT_ROOT / 'expansion' / 'cube_networks'`; `OUT = C.OUTPUT_ROOT / 'expansion' / 'diffusion'`; `SRC_Z = C.OUTPUT_ROOT / 'expansion' / 'z' / 'cube_networks'`; `OUT_Z = C.OUTPUT_ROOT / 'expansion' / 'z' / 'diffusion'` | .json, .md, .pdf, .pkl |
| [scripts/expansion/expansion_network.py](../../scripts/expansion/expansion_network.py) | `main` | `OUT = C.OUTPUT_ROOT / 'expansion'` | .json, .md, .npz, .pkl, .txt |
| [scripts/expansion/expansion_z.py](../../scripts/expansion/expansion_z.py) | `main` | `OUT = C.OUTPUT_ROOT / 'expansion' / 'z'` | .json, .npz, .pkl |
| [scripts/figures/figures.py](../../scripts/figures/figures.py) | `main` | `FIG_DIR = C.OUTPUT_ROOT / 'figures'` | .csv, .pdf, .pkl, .png, .tif, .xlsx |
| [scripts/figures/figures_apartment_dummy.py](../../scripts/figures/figures_apartment_dummy.py) | `main` | `OUT = C.OUTPUT_ROOT / 'apartment_dummy'` | .json, .npz, .pdf, .png |
| [scripts/figures/figures_complete_run.py](../../scripts/figures/figures_complete_run.py) | `main` | `FIG = RUN / 'figures'` | .json, .md, .npz, .pdf, .pkl, .png |
| [scripts/figures/figures_cube.py](../../scripts/figures/figures_cube.py) | `main` | `FIG = STATE_DIR / 'figures_cube'` | .json, .md, .npy, .pdf, .pkl, .png, .tif, .xlsx |
| [scripts/figures/figures_cube_particles.py](../../scripts/figures/figures_cube_particles.py) | `main` | `OUT = C.OUTPUT_ROOT / 'cube_particles' / C.SIM_CUBE_NAME` | .json, .npz, .pdf, .png |
| [scripts/figures/figures_data_chapter.py](../../scripts/figures/figures_data_chapter.py) | `main` | `SRC = C.OUTPUT_ROOT / 'data_chapter'`; `OUT = SRC / 'figures'` | .json, .md, .npz, .pdf, .png |
| [scripts/figures/figures_diffusion_chapter.py](../../scripts/figures/figures_diffusion_chapter.py) | `main` | `OUT = C.OUTPUT_ROOT / 'diffusion_match_chapter'` | .json, .npz, .pdf, .png |
| [scripts/historical_fits/network_states.py](../../scripts/historical_fits/network_states.py) | `main` | `CACHE_DIR = C.CACHE_DIR`; `HYDRO_ANALYSIS_ROOT = C.HYDRO_ANALYSIS_ROOT`; `OUTPUT_ROOT = C.OUTPUT_ROOT` | .csv, .pkl, .stl, .tif |
| [scripts/historical_fits/sem_parameter_fit.py](../../scripts/historical_fits/sem_parameter_fit.py) | `main` | `OUT_DIR = C.OUTPUT_ROOT / 'sem_fit'` | .csv, .pkl |
| [scripts/historical_fits/sem_parameter_refine.py](../../scripts/historical_fits/sem_parameter_refine.py) | `main` | `OUT_DIR = C.OUTPUT_ROOT / 'sem_fit'` | .csv, .pkl |
| [scripts/networks/apartment_dummy.py](../../scripts/networks/apartment_dummy.py) | `main` | `OUT = C.OUTPUT_ROOT / 'apartment_dummy'` | .json, .npy, .npz, .pkl |
| [scripts/networks/cube_calibration.py](../../scripts/networks/cube_calibration.py) | `main` | `OUT = C.CUBE_CAL_OUT / f'block_D{C.SEM_VISIBLE_DEPTH_NM:g}'` | .csv, .json, .npy, .pkl, .tif, .txt |
| [scripts/networks/cube_measured.py](../../scripts/networks/cube_measured.py) | `main` | `OUT = C.OUTPUT_ROOT / NAME` | .csv, .json, .md, .npy, .pkl, .stl, .txt |
| [scripts/pores/sem_rod_pores3d.py](../../scripts/pores/sem_rod_pores3d.py) | `main` | `RECON_BATCH_OUT = C.RECON_BATCH_OUT` | .csv, .json, .pkl |
| [scripts/pores/threshold_user_rule.py](../../scripts/pores/threshold_user_rule.py) | `main`, `run_sensitivity` | `CUBE_CAL_OUT = C.CUBE_CAL_OUT`; `RECON_BATCH_IN = C.RECON_BATCH_IN`; `RECON_BATCH_OUT = C.RECON_BATCH_OUT` | .csv, .json, .npy, .pkl, .tif |
| [scripts/printing/cube_print.py](../../scripts/printing/cube_print.py) | `main` | `OUT = C.OUTPUT_ROOT / f'print_{C.PRINT_EDGE_MM:g}mm'` | .json, .pkl, .stl |
| [scripts/printing/cube_print_pores.py](../../scripts/printing/cube_print_pores.py) | `main` | `OUT = C.OUTPUT_ROOT / f'print_cube_{C.PRINT_CUBE_STATE}'` | .json, .pkl, .png, .stl |
| [scripts/printing/sem_print_model.py](../../scripts/printing/sem_print_model.py) | `main` | `FIBRE_OUT = C.FIBRE_OUT`; `OUTPUT_ROOT = C.OUTPUT_ROOT`; `RECON_BATCH_IN = C.RECON_BATCH_IN` | .json, .pkl, .png, .stl, .tif |
| [scripts/reconstruction/renderer_calibration_auto.py](../../scripts/reconstruction/renderer_calibration_auto.py) | `main` | `OUT = C.RECON_AUTO_OUT`; `CACHE = OUT / 'cache'` | .json, .pkl, .png, .txt |
| [scripts/reconstruction/renderer_calibration_image.py](../../scripts/reconstruction/renderer_calibration_image.py) | `main` | `OUT = C.RECON_IMG_OUT`; `CACHE = OUT / 'cache'` | .json, .pkl, .png, .txt |
| [scripts/reconstruction/run_pipeline.py](../../scripts/reconstruction/run_pipeline.py) | `main` |  | .md |
| [scripts/reconstruction/sem_fibres_convergence.py](../../scripts/reconstruction/sem_fibres_convergence.py) | `main` |  | .json, .pkl |
| [scripts/reconstruction/sem_fibres_iterative.py](../../scripts/reconstruction/sem_fibres_iterative.py) | `main` | `FIBRE_OUT = C.FIBRE_OUT`; `RECON_BATCH_IN = C.RECON_BATCH_IN`; `RECON_BATCH_OUT = C.RECON_BATCH_OUT`; `RECON_JOINT_OUT = C.RECON_JOINT_OUT` | .json, .npz, .pkl, .tif |
| [scripts/reconstruction/sem_interactive.py](../../scripts/reconstruction/sem_interactive.py) | `main` | `OUT_ROOT = C.OUTPUT_ROOT / 'single_image'` | .csv, .json, .pkl, .png, .tif, .tiff |
| [scripts/reconstruction/sem_joint_bse_se.py](../../scripts/reconstruction/sem_joint_bse_se.py) | `main` | `RECON_BATCH_IN = C.RECON_BATCH_IN`; `RECON_BATCH_OUT = C.RECON_BATCH_OUT`; `RECON_JOINT_OUT = C.RECON_JOINT_OUT`; `SEM_DATA_ROOT = C.SEM_DATA_ROOT` | .json, .pkl, .tif |
| [scripts/reconstruction/sem_rod_batch.py](../../scripts/reconstruction/sem_rod_batch.py) | `main` | `RECON_BATCH_IN = C.RECON_BATCH_IN`; `RECON_BATCH_OUT = C.RECON_BATCH_OUT` | .csv, .json, .md, .tif, .txt |
| [scripts/reconstruction/sem_rod_calibration_iter1.py](../../scripts/reconstruction/sem_rod_calibration_iter1.py) | `main` | `OUT = C.RECON_ITER1_OUT`; `CACHE = OUT / 'cache'` | .md, .pkl, .txt |
| [scripts/reconstruction/sem_rod_full_image.py](../../scripts/reconstruction/sem_rod_full_image.py) | `main` | `OUT = C.RECON_FULL_OUT`; `CACHE = OUT / 'cache'` | .csv, .json, .md, .pkl, .txt |
| [scripts/reconstruction/sem_rod_full_recalibration.py](../../scripts/reconstruction/sem_rod_full_recalibration.py) | `main` | `OUT = C.RECON_FULL_OUT / C.RECON_FULL_RECAL_DIR`; `CACHE = OUT / 'cache'` | .md, .pkl, .txt |
| [scripts/validation/detection_vs_manual.py](../../scripts/validation/detection_vs_manual.py) | `main` | `OUT = C.OUTPUT_ROOT / 'detection_test'` | .json, .pkl, .png, .tif |
| [scripts/validation/dummy_crop.py](../../scripts/validation/dummy_crop.py) | `main` | `OUT = C.OUTPUT_ROOT / 'dummy_crop'` | .json, .pkl, .png, .tif |
| [scripts/validation/position_refinement_test.py](../../scripts/validation/position_refinement_test.py) | `main` | `OUT = C.OUTPUT_ROOT / 'position_test'` | .json, .pkl, .png, .tif |
| [scripts/validation/renderer_transfer_test.py](../../scripts/validation/renderer_transfer_test.py) | `main` | `OUT = C.OUTPUT_ROOT / 'detection_test'` | .json, .pkl, .tif |
| [scripts/validation/sem_synthetic_check.py](../../scripts/validation/sem_synthetic_check.py) | `main` | `OUT = C.RECON_BATCH_OUT.parent / 'Synthetisch'` | .json, .md, .npy, .pkl, .tif |

## Verteilung nach Ordner

- `analysis`: 4 Startdateien
- `diffusion`: 9 Startdateien
- `expansion`: 3 Startdateien
- `figures`: 7 Startdateien
- `historical_fits`: 3 Startdateien
- `networks`: 3 Startdateien
- `pores`: 2 Startdateien
- `printing`: 3 Startdateien
- `reconstruction`: 11 Startdateien
- `validation`: 5 Startdateien
