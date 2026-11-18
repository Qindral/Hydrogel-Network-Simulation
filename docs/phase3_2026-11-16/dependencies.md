# Explizite Workflowabhängigkeiten

Stand 16.11.2026. Importkanten sind keine Berechnungsreihenfolge. Aufrufkandidaten lösen explizite Bindungen auf; Datenflüsse, Laufzeitaliasse und externe dynamische Analysen sind nicht vollständig erfasst.

## Tatsächliche Prozessfolge des SEM-Hauptlaufs

1. [scripts/reconstruction/sem_rod_calibration_iter1.py](../../scripts/reconstruction/sem_rod_calibration_iter1.py) — 1a renderer calibrated on the segmented crops of image 013
2. [scripts/reconstruction/sem_rod_full_image.py](../../scripts/reconstruction/sem_rod_full_image.py) — 1b centre lines + depth fit of the whole image 013
3. [scripts/reconstruction/sem_rod_full_recalibration.py](../../scripts/reconstruction/sem_rod_full_recalibration.py) — 1c renderer recalibrated on the whole image, depth scale, fibrils
4. [scripts/reconstruction/sem_rod_batch.py](../../scripts/reconstruction/sem_rod_batch.py) — 2  3D reconstruction (centre lines + depth) of all CPT images, network statistics
5. [scripts/pores/sem_rod_pores3d.py](../../scripts/pores/sem_rod_pores3d.py) — 3  3D pore sizes of the reconstructed visible layers
6. [scripts/analysis/sem_final_evaluation.py](../../scripts/analysis/sem_final_evaluation.py) — 4  final evaluation: table, group mean, figure

## Skriptimport-/Aufrufkanten

| Quelle | Ziel | Art | Beleg |
|---|---|---|---|
| `scripts/analysis/data_chapter_crops.py` | `scripts/reconstruction/sem_rod_calibration_iter1.py` | direct_call_candidate | `scripts.reconstruction.sem_rod_calibration_iter1.rebuild`; 50 |
| `scripts/analysis/data_chapter_crops.py` | `scripts/reconstruction/sem_rod_calibration_iter1.py` | import_candidate | `scripts.reconstruction.sem_rod_calibration_iter1`; 42 |
| `scripts/analysis/diameter_comparison.py` | `scripts/diffusion/cube_particles.py` | direct_call_candidate | `scripts.diffusion.cube_particles.default_cfg`; 43 |
| `scripts/analysis/diameter_comparison.py` | `scripts/diffusion/cube_particles.py` | direct_call_candidate | `scripts.diffusion.cube_particles.run`; 57 |
| `scripts/analysis/diameter_comparison.py` | `scripts/diffusion/cube_particles.py` | direct_call_candidate | `scripts.diffusion.cube_particles.run`; 85 |
| `scripts/analysis/diameter_comparison.py` | `scripts/diffusion/cube_particles.py` | import_candidate | `scripts.diffusion.cube_particles`; 31 |
| `scripts/diffusion/cube_particles.py` | `scripts/diffusion/diffusion_match_chapter.py` | direct_call_candidate | `scripts.diffusion.diffusion_match_chapter.dls`; 73 |
| `scripts/diffusion/cube_particles.py` | `scripts/diffusion/diffusion_match_chapter.py` | direct_call_candidate | `scripts.diffusion.diffusion_match_chapter.mean_se`; 226 |
| `scripts/diffusion/cube_particles.py` | `scripts/diffusion/diffusion_match_chapter.py` | direct_call_candidate | `scripts.diffusion.diffusion_match_chapter.mean_se`; 227 |
| `scripts/diffusion/cube_particles.py` | `scripts/diffusion/diffusion_match_chapter.py` | direct_call_candidate | `scripts.diffusion.diffusion_match_chapter.mean_se`; 228 |
| `scripts/diffusion/cube_particles.py` | `scripts/diffusion/diffusion_match_chapter.py` | direct_call_candidate | `scripts.diffusion.diffusion_match_chapter.mean_se`; 229 |
| `scripts/diffusion/cube_particles.py` | `scripts/diffusion/diffusion_match_chapter.py` | direct_call_candidate | `scripts.diffusion.diffusion_match_chapter.user_amsden`; 251 |
| `scripts/diffusion/cube_particles.py` | `scripts/diffusion/diffusion_match_chapter.py` | direct_call_candidate | `scripts.diffusion.diffusion_match_chapter.measured`; 288 |
| `scripts/diffusion/cube_particles.py` | `scripts/diffusion/diffusion_match_chapter.py` | import_candidate | `scripts.diffusion.diffusion_match_chapter.dls`; 72 |
| `scripts/diffusion/cube_particles.py` | `scripts/diffusion/diffusion_match_chapter.py` | import_candidate | `scripts.diffusion.diffusion_match_chapter.mean_se`; 171 |
| `scripts/diffusion/cube_particles.py` | `scripts/diffusion/diffusion_match_chapter.py` | import_candidate | `scripts.diffusion.diffusion_match_chapter.user_amsden`; 250 |
| `scripts/diffusion/cube_particles.py` | `scripts/diffusion/diffusion_match_chapter.py` | import_candidate | `scripts.diffusion.diffusion_match_chapter.measured`; 267 |
| `scripts/diffusion/diffusion_match_loc.py` | `scripts/diffusion/diffusion_match.py` | direct_call_candidate | `scripts.diffusion.diffusion_match.water_runs`; 56 |
| `scripts/diffusion/diffusion_match_loc.py` | `scripts/diffusion/diffusion_match.py` | direct_call_candidate | `scripts.diffusion.diffusion_match.groups`; 57 |
| `scripts/diffusion/diffusion_match_loc.py` | `scripts/diffusion/diffusion_match.py` | direct_call_candidate | `scripts.diffusion.diffusion_match.groups`; 57 |
| `scripts/diffusion/diffusion_match_loc.py` | `scripts/diffusion/diffusion_match.py` | direct_call_candidate | `scripts.diffusion.diffusion_match.groups`; 60 |
| `scripts/diffusion/diffusion_match_loc.py` | `scripts/diffusion/diffusion_match.py` | import_candidate | `scripts.diffusion.diffusion_match.OUT`; 25 |
| `scripts/diffusion/diffusion_match_loc.py` | `scripts/diffusion/diffusion_match.py` | import_candidate | `scripts.diffusion.diffusion_match.groups`; 25 |
| `scripts/diffusion/diffusion_match_loc.py` | `scripts/diffusion/diffusion_match.py` | import_candidate | `scripts.diffusion.diffusion_match.water_runs`; 25 |
| `scripts/expansion/expansion_diffusion.py` | `scripts/diffusion/cube_particles.py` | direct_call_candidate | `scripts.diffusion.cube_particles.default_cfg`; 80 |
| `scripts/expansion/expansion_diffusion.py` | `scripts/diffusion/cube_particles.py` | direct_call_candidate | `scripts.diffusion.cube_particles.run`; 86 |
| `scripts/expansion/expansion_diffusion.py` | `scripts/diffusion/cube_particles.py` | direct_call_candidate | `scripts.diffusion.cube_particles.default_cfg`; 117 |
| `scripts/expansion/expansion_diffusion.py` | `scripts/diffusion/cube_particles.py` | direct_call_candidate | `scripts.diffusion.cube_particles.run`; 123 |
| `scripts/expansion/expansion_diffusion.py` | `scripts/diffusion/cube_particles.py` | import_candidate | `scripts.diffusion.cube_particles`; 34 |
| `scripts/expansion/expansion_z.py` | `scripts/expansion/expansion_network.py` | direct_call_candidate | `scripts.expansion.expansion_network.image_graph`; 67 |
| `scripts/expansion/expansion_z.py` | `scripts/expansion/expansion_network.py` | direct_call_candidate | `scripts.expansion.expansion_network.cube_network`; 84 |
| `scripts/expansion/expansion_z.py` | `scripts/expansion/expansion_network.py` | direct_call_candidate | `scripts.expansion.expansion_network.cube_graph`; 85 |
| `scripts/expansion/expansion_z.py` | `scripts/expansion/expansion_network.py` | import_candidate | `scripts.expansion.expansion_network`; 40 |
| `scripts/historical_fits/sem_parameter_refine.py` | `scripts/historical_fits/sem_parameter_fit.py` | direct_call_candidate | `scripts.historical_fits.sem_parameter_fit.load_reference`; 54 |
| `scripts/historical_fits/sem_parameter_refine.py` | `scripts/historical_fits/sem_parameter_fit.py` | direct_call_candidate | `scripts.historical_fits.sem_parameter_fit.load_reference`; 68 |
| `scripts/historical_fits/sem_parameter_refine.py` | `scripts/historical_fits/sem_parameter_fit.py` | direct_call_candidate | `scripts.historical_fits.sem_parameter_fit.load_reference`; 115 |
| `scripts/historical_fits/sem_parameter_refine.py` | `scripts/historical_fits/sem_parameter_fit.py` | import_candidate | `scripts.historical_fits.sem_parameter_fit.load_reference`; 40 |
| `scripts/networks/apartment_dummy.py` | `scripts/diffusion/diffusion_match_chapter.py` | direct_call_candidate | `scripts.diffusion.diffusion_match_chapter.user_amsden`; 141 |
| `scripts/networks/apartment_dummy.py` | `scripts/diffusion/diffusion_match_chapter.py` | import_candidate | `scripts.diffusion.diffusion_match_chapter.user_amsden`; 140 |
| `scripts/printing/cube_print.py` | `scripts/networks/cube_measured.py` | direct_call_candidate | `scripts.networks.cube_measured.write_stl`; 70 |
| `scripts/printing/cube_print.py` | `scripts/networks/cube_measured.py` | direct_call_candidate | `scripts.networks.cube_measured.write_stl`; 75 |
| `scripts/printing/cube_print.py` | `scripts/networks/cube_measured.py` | import_candidate | `scripts.networks.cube_measured.write_stl`; 32 |
| `scripts/reconstruction/renderer_calibration_image.py` | `scripts/reconstruction/renderer_calibration_auto.py` | direct_call_candidate | `scripts.reconstruction.renderer_calibration_auto.linked_lines`; 211 |
| `scripts/reconstruction/renderer_calibration_image.py` | `scripts/reconstruction/renderer_calibration_auto.py` | import_candidate | `scripts.reconstruction.renderer_calibration_auto`; 204 |
| `scripts/reconstruction/run_pipeline.py` | `scripts/analysis/sem_final_evaluation.py` | subprocess_step | `STEPS`; STEPS |
| `scripts/reconstruction/run_pipeline.py` | `scripts/pores/sem_rod_pores3d.py` | subprocess_step | `STEPS`; STEPS |
| `scripts/reconstruction/run_pipeline.py` | `scripts/reconstruction/sem_rod_batch.py` | subprocess_step | `STEPS`; STEPS |
| `scripts/reconstruction/run_pipeline.py` | `scripts/reconstruction/sem_rod_calibration_iter1.py` | subprocess_step | `STEPS`; STEPS |
| `scripts/reconstruction/run_pipeline.py` | `scripts/reconstruction/sem_rod_full_image.py` | subprocess_step | `STEPS`; STEPS |
| `scripts/reconstruction/run_pipeline.py` | `scripts/reconstruction/sem_rod_full_recalibration.py` | subprocess_step | `STEPS`; STEPS |
| `scripts/reconstruction/sem_fibres_convergence.py` | `scripts/reconstruction/sem_fibres_iterative.py` | direct_call_candidate | `scripts.reconstruction.sem_fibres_iterative.load_pair`; 33 |
| `scripts/reconstruction/sem_fibres_convergence.py` | `scripts/reconstruction/sem_fibres_iterative.py` | direct_call_candidate | `scripts.reconstruction.sem_fibres_iterative.log`; 54 |
| `scripts/reconstruction/sem_fibres_convergence.py` | `scripts/reconstruction/sem_fibres_iterative.py` | direct_call_candidate | `scripts.reconstruction.sem_fibres_iterative.log`; 65 |
| `scripts/reconstruction/sem_fibres_convergence.py` | `scripts/reconstruction/sem_fibres_iterative.py` | import_candidate | `scripts.reconstruction.sem_fibres_iterative.load_pair`; 27 |
| `scripts/reconstruction/sem_fibres_convergence.py` | `scripts/reconstruction/sem_fibres_iterative.py` | import_candidate | `scripts.reconstruction.sem_fibres_iterative.log`; 27 |
| `scripts/reconstruction/sem_fibres_iterative.py` | `scripts/reconstruction/sem_joint_bse_se.py` | direct_call_candidate | `scripts.reconstruction.sem_joint_bse_se.find_raw`; 129 |
| `scripts/reconstruction/sem_fibres_iterative.py` | `scripts/reconstruction/sem_joint_bse_se.py` | import_candidate | `scripts.reconstruction.sem_joint_bse_se.find_raw`; 33 |
| `scripts/reconstruction/sem_rod_full_recalibration.py` | `scripts/reconstruction/sem_rod_full_image.py` | direct_call_candidate | `scripts.reconstruction.sem_rod_full_image.iteration1`; 116 |
| `scripts/reconstruction/sem_rod_full_recalibration.py` | `scripts/reconstruction/sem_rod_full_image.py` | direct_call_candidate | `scripts.reconstruction.sem_rod_full_image.build_rods`; 122 |
| `scripts/reconstruction/sem_rod_full_recalibration.py` | `scripts/reconstruction/sem_rod_full_image.py` | import_candidate | `scripts.reconstruction.sem_rod_full_image`; 44 |
| `scripts/validation/dummy_crop.py` | `scripts/validation/detection_vs_manual.py` | direct_call_candidate | `scripts.validation.detection_vs_manual.locate`; 46 |
| `scripts/validation/dummy_crop.py` | `scripts/validation/detection_vs_manual.py` | import_candidate | `scripts.validation.detection_vs_manual.locate`; 42 |
| `scripts/validation/renderer_transfer_test.py` | `scripts/validation/detection_vs_manual.py` | direct_call_candidate | `scripts.validation.detection_vs_manual.locate`; 48 |
| `scripts/validation/renderer_transfer_test.py` | `scripts/validation/detection_vs_manual.py` | import_candidate | `scripts.validation.detection_vs_manual.locate`; 43 |

## Explizit erkannte Multiprocessing-/Cache-Callbacks

- `scripts/diffusion/cube_particles.py`:255 — `map` erhält `numpy.array`
- `scripts/diffusion/diffusion_match_chapter.py`:88 — `map` erhält `numpy.array`
- `scripts/diffusion/dynamic_scan.py`:65 — `ex.map` erhält `scripts.diffusion.dynamic_scan.one`
- `scripts/historical_fits/network_states.py`:115 — `pool.submit` erhält `scripts.historical_fits.network_states.sem_job`
- `scripts/historical_fits/network_states.py`:136 — `pool.submit` erhält `scripts.historical_fits.network_states.measure_job`
- `scripts/historical_fits/sem_parameter_fit.py`:117 — `pool.submit` erhält `scripts.historical_fits.sem_parameter_fit.run_point`
- `scripts/historical_fits/sem_parameter_refine.py`:122 — `pool.submit` erhält `scripts.historical_fits.sem_parameter_refine.run_point`
- `scripts/networks/apartment_dummy.py`:146 — `map` erhält `numpy.array`
- `scripts/reconstruction/sem_rod_batch.py`:65 — `ex.submit` erhält `scripts.reconstruction.sem_rod_batch._worker`

## Statisch erkannte gegenseitige Skriptabhängigkeiten

Keine mehrgliedrige Komponente im expliziten Skriptgraph erkannt.

Die Prüfung umfasst Import- und Call-Kandidaten einschließlich verzögerter Imports; sie beweist weder einen Importfehler noch globale Zyklusfreiheit bei dynamischen/externalen Aufrufen.
