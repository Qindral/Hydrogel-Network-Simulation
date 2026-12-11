# Vollständige Workflow-Migrationsmatrix

Alle 52 Varianten erreichbar. Sechs alte Startdateien durch drei echte Implementierungen ersetzt, zwei frühere Zusammenführungen erhalten. Aufrufe aus Repositorywurzel mit installierter Umgebung; bei Umgebungsselektoren PowerShell-Syntax.
| ID | Ursprung | Neuer Aufruf | Funktion | Risiko / Validierung |
|---|---|---|---|---|
| WF-001 | `scripts/analysis/data_chapter_crops.py` | `python scripts/analysis/data_chapter_crops.py` | `main` | hoch; Keine neue vollständige Workflowregression; unverändert erhalten. |
| WF-002 | `scripts/analysis/diameter_comparison.py` | `python scripts/analysis/diameter_comparison.py` | `main` | hoch; Keine neue vollständige Workflowregression; unverändert erhalten. |
| WF-003 | `scripts/analysis/sem_final_evaluation.py` | `python scripts/reconstruction/report.py --mode final` | `run_final` | niedrig; Alt-Neu-Ausgaberegression bestanden; keine frische BD-/Netzneuberechnung. |
| WF-004 | `scripts/analysis/sem_joint_summary.py` | `python scripts/reconstruction/report.py --mode joint` | `run_joint` | mittel; Alt-Neu-Ausgaberegression bestanden; keine frische BD-/Netzneuberechnung. |
| WF-005 | `scripts/diffusion/amsden_fit.py` | `python scripts/diffusion/amsden_fit.py` | `main` | hoch; Keine neue vollständige Workflowregression; unverändert erhalten. |
| WF-006 | `scripts/diffusion/cube_complete_run.py` | `python scripts/diffusion/cube_complete_run.py` | `main` | hoch; Keine neue vollständige Workflowregression; unverändert erhalten. |
| WF-007 | `scripts/diffusion/cube_particles.py` | `python scripts/diffusion/cube_particles.py` | `main` | hoch; Keine neue vollständige Workflowregression; unverändert erhalten. |
| WF-008 | `scripts/diffusion/cube_uncertainty.py` | `python scripts/diffusion/cube_uncertainty.py` | `main` | hoch; Keine neue vollständige Workflowregression; unverändert erhalten. |
| WF-009 | `scripts/diffusion/diffusion_match.py` | `python scripts/diffusion/diffusion_match.py` | `main` | hoch; Keine neue vollständige Workflowregression; unverändert erhalten. |
| WF-010 | `scripts/diffusion/diffusion_match_chapter.py` | `python scripts/diffusion/diffusion_match_chapter.py` | `main` | hoch; Keine neue vollständige Workflowregression; unverändert erhalten. |
| WF-011 | `scripts/diffusion/diffusion_match_loc.py` | `python scripts/diffusion/diffusion_match_loc.py` | `main` | hoch; Keine neue vollständige Workflowregression; unverändert erhalten. |
| WF-012 | `scripts/diffusion/dynamic_scan.py` | `python scripts/diffusion/dynamic_scan.py` | `main` | hoch; Keine neue vollständige Workflowregression; unverändert erhalten. |
| WF-013 | `scripts/diffusion/spt_comparison.py` | `python scripts/diffusion/spt_comparison.py` | `main` | hoch; Keine neue vollständige Workflowregression; unverändert erhalten. |
| WF-014 | `scripts/expansion/expansion_diffusion.py` | `$env:HYDROSIM_EXPANSION_WORKFLOW='isotropic'; python scripts/expansion/expansion_diffusion.py` | `main` | hoch; Keine neue vollständige Workflowregression; unverändert erhalten. |
| WF-015 | `scripts/expansion/expansion_network.py` | `python scripts/expansion/expansion_network.py` | `main` | hoch; Keine neue vollständige Workflowregression; unverändert erhalten. |
| WF-016 | `scripts/expansion/expansion_z.py` | `python scripts/expansion/expansion_z.py` | `main` | hoch; Keine neue vollständige Workflowregression; unverändert erhalten. |
| WF-017 | `scripts/expansion/expansion_z_diffusion.py` | `$env:HYDROSIM_EXPANSION_WORKFLOW='z'; python scripts/expansion/expansion_diffusion.py` | `run_z` | hoch; Keine neue vollständige Workflowregression; unverändert erhalten. |
| WF-018 | `scripts/figures/figures.py` | `python scripts/figures/figures.py` | `main` | hoch; Referenzlauf an fehlenden Caches blockiert. |
| WF-019 | `scripts/figures/figures_apartment_dummy.py` | `python scripts/figures/figures_apartment_dummy.py` | `main` | hoch; Referenzlauf an fehlenden Caches blockiert. |
| WF-020 | `scripts/figures/figures_complete_run.py` | `python scripts/figures/network_report.py --mode complete` | `run_complete` | mittel; Alt-Neu-Ausgaberegression bestanden; keine frische BD-/Netzneuberechnung. |
| WF-021 | `scripts/figures/figures_cube.py` | `python scripts/figures/network_report.py --mode calibrated` | `run_calibrated` | niedrig; Alt-Neu-Ausgaberegression bestanden; keine frische BD-/Netzneuberechnung. |
| WF-022 | `scripts/figures/figures_cube_particles.py` | `python scripts/figures/transport_report.py --mode particles` | `run_particles` | niedrig; Alt-Neu-Ausgaberegression bestanden; keine frische BD-/Netzneuberechnung. |
| WF-023 | `scripts/figures/figures_data_chapter.py` | `python scripts/figures/figures_data_chapter.py` | `main` | mittel; Referenzexport bestanden, kein Umbau/Alt-Neu-Vergleich. |
| WF-024 | `scripts/figures/figures_diffusion_chapter.py` | `python scripts/figures/transport_report.py --mode chapter` | `run_chapter` | niedrig; Alt-Neu-Ausgaberegression bestanden; keine frische BD-/Netzneuberechnung. |
| WF-025 | `scripts/historical_fits/network_states.py` | `python scripts/historical_fits/network_states.py` | `main` | hoch; Keine neue vollständige Workflowregression; unverändert erhalten. |
| WF-026 | `scripts/historical_fits/sem_parameter_fit.py` | `python scripts/historical_fits/sem_parameter_fit.py` | `main` | hoch; Keine neue vollständige Workflowregression; unverändert erhalten. |
| WF-027 | `scripts/historical_fits/sem_parameter_refine.py` | `python scripts/historical_fits/sem_parameter_refine.py` | `main` | hoch; Keine neue vollständige Workflowregression; unverändert erhalten. |
| WF-028 | `scripts/networks/apartment_dummy.py` | `python scripts/networks/apartment_dummy.py` | `main` | hoch; Keine neue vollständige Workflowregression; unverändert erhalten. |
| WF-029 | `scripts/networks/cube_calibration.py` | `python scripts/networks/cube_calibration.py` | `main` | hoch; Keine neue vollständige Workflowregression; unverändert erhalten. |
| WF-030 | `scripts/networks/cube_measured.py` | `python scripts/networks/cube_measured.py` | `main` | hoch; Keine neue vollständige Workflowregression; unverändert erhalten. |
| WF-031 | `scripts/pores/sem_rod_pores3d.py` | `python scripts/pores/sem_rod_pores3d.py` | `main` | hoch; Keine neue vollständige Workflowregression; unverändert erhalten. |
| WF-032 | `scripts/pores/threshold_rule_sensitivity.py` | `$env:HYDROSIM_THRESHOLD_WORKFLOW='sensitivity'; python scripts/pores/threshold_user_rule.py` | `run_sensitivity` | hoch; Keine neue vollständige Workflowregression; unverändert erhalten. |
| WF-033 | `scripts/pores/threshold_user_rule.py` | `$env:HYDROSIM_THRESHOLD_WORKFLOW='user_rule'; python scripts/pores/threshold_user_rule.py` | `main` | hoch; Keine neue vollständige Workflowregression; unverändert erhalten. |
| WF-034 | `scripts/printing/cube_print.py` | `python scripts/printing/cube_print.py` | `main` | hoch; Keine neue vollständige Workflowregression; unverändert erhalten. |
| WF-035 | `scripts/printing/cube_print_pores.py` | `python scripts/printing/cube_print_pores.py` | `main` | hoch; Keine neue vollständige Workflowregression; unverändert erhalten. |
| WF-036 | `scripts/printing/sem_print_model.py` | `python scripts/printing/sem_print_model.py` | `main` | hoch; Keine neue vollständige Workflowregression; unverändert erhalten. |
| WF-037 | `scripts/reconstruction/renderer_calibration_auto.py` | `python scripts/reconstruction/renderer_calibration_auto.py` | `main` | hoch; Keine neue vollständige Workflowregression; unverändert erhalten. |
| WF-038 | `scripts/reconstruction/renderer_calibration_image.py` | `python scripts/reconstruction/renderer_calibration_image.py` | `main` | hoch; Keine neue vollständige Workflowregression; unverändert erhalten. |
| WF-039 | `scripts/reconstruction/run_pipeline.py` | `python scripts/reconstruction/run_pipeline.py` | `main` | hoch; Keine neue vollständige Workflowregression; unverändert erhalten. |
| WF-040 | `scripts/printing/sem_fibres_convergence.py` | `python scripts/printing/sem_fibres_convergence.py` | `main` | hoch; Keine neue vollständige Workflowregression; unverändert erhalten. |
| WF-041 | `scripts/printing/sem_fibres_iterative.py` | `python scripts/printing/sem_fibres_iterative.py` | `main` | hoch; Keine neue vollständige Workflowregression; unverändert erhalten. |
| WF-042 | `scripts/reconstruction/sem_interactive.py` | `python scripts/reconstruction/sem_interactive.py` | `main` | hoch; Keine neue vollständige Workflowregression; unverändert erhalten. |
| WF-043 | `scripts/printing/sem_joint_bse_se.py` | `python scripts/printing/sem_joint_bse_se.py` | `main` | hoch; Keine neue vollständige Workflowregression; unverändert erhalten. |
| WF-044 | `scripts/reconstruction/sem_rod_batch.py` | `python scripts/reconstruction/sem_rod_batch.py` | `main` | hoch; Keine neue vollständige Workflowregression; unverändert erhalten. |
| WF-045 | `scripts/reconstruction/sem_rod_calibration_iter1.py` | `python scripts/reconstruction/sem_rod_calibration_iter1.py` | `main` | hoch; Keine neue vollständige Workflowregression; unverändert erhalten. |
| WF-046 | `scripts/reconstruction/sem_rod_full_image.py` | `python scripts/reconstruction/sem_rod_full_image.py` | `main` | hoch; Keine neue vollständige Workflowregression; unverändert erhalten. |
| WF-047 | `scripts/reconstruction/sem_rod_full_recalibration.py` | `python scripts/reconstruction/sem_rod_full_recalibration.py` | `main` | hoch; Keine neue vollständige Workflowregression; unverändert erhalten. |
| WF-048 | `scripts/validation/detection_vs_manual.py` | `python scripts/validation/detection_vs_manual.py` | `main` | hoch; Keine neue vollständige Workflowregression; unverändert erhalten. |
| WF-049 | `scripts/validation/dummy_crop.py` | `python scripts/validation/dummy_crop.py` | `main` | hoch; Keine neue vollständige Workflowregression; unverändert erhalten. |
| WF-050 | `scripts/validation/position_refinement_test.py` | `python scripts/validation/position_refinement_test.py` | `main` | hoch; Keine neue vollständige Workflowregression; unverändert erhalten. |
| WF-051 | `scripts/validation/renderer_transfer_test.py` | `python scripts/validation/renderer_transfer_test.py` | `main` | hoch; Keine neue vollständige Workflowregression; unverändert erhalten. |
| WF-052 | `scripts/validation/sem_synthetic_check.py` | `python scripts/validation/sem_synthetic_check.py` | `main` | hoch; Keine neue vollständige Workflowregression; unverändert erhalten. |
| NEU-2026-11-20-1 | `scripts/analysis/sem_crops_resolution.py` | `python scripts/analysis/sem_crops_resolution.py` | `main` | neu (tests/fixtures/workflow_additions.json) |
| NEU-2026-11-20-2 | `scripts/diffusion/sem013_expanded_diffusion.py` | `python scripts/diffusion/sem013_expanded_diffusion.py` | `main` | neu (tests/fixtures/workflow_additions.json) |
| NEU-2026-11-24-1 | `obsolete/scripts/reconstruction/rod_renderer_simplification.py` | `python scripts/reconstruction/rod_renderer_simplification.py` | `main` | neu (tests/fixtures/workflow_additions.json)  ausgemustert 2026-12-10 (obsolete/, nicht mehr gepflegt) |
| NEU-2026-11-24-2 | `obsolete/scripts/reconstruction/rod_renderer_compare.py` | `python scripts/reconstruction/rod_renderer_compare.py [<lauf_a> <lauf_b>]` | `main` | neu (tests/fixtures/workflow_additions.json)  ausgemustert 2026-12-10 (obsolete/, nicht mehr gepflegt) |
| NEU-2026-12-02-1 | `obsolete/scripts/reconstruction/occlusion_reconstruction.py` | `python scripts/reconstruction/occlusion_reconstruction.py` | `main` | neu (tests/fixtures/workflow_additions.json)  ausgemustert 2026-12-10 (obsolete/, nicht mehr gepflegt) |
| NEU-2026-12-02-2 | `scripts/reconstruction/occlusion_batch.py` | `python scripts/reconstruction/occlusion_batch.py [--only <bild> ...] [--alle] [--pores-only]` | `main` | neu (tests/fixtures/workflow_additions.json) |
| NEU-2026-12-02-3 | `obsolete/scripts/reconstruction/occlusion_depth_profile.py` | `python scripts/reconstruction/occlusion_depth_profile.py [--only <bild> ...] [--html-name NN_name.html]` | `main` | neu (tests/fixtures/workflow_additions.json)  ausgemustert 2026-12-10 (obsolete/, nicht mehr gepflegt) |
| NEU-2026-12-03-1 | `obsolete/scripts/reconstruction/occlusion_cube_views.py` | `python scripts/reconstruction/occlusion_cube_views.py [--profile alpha\|v1] [--law exp stretched] [--faces +z -z ...] [--analyse-only]` | `main` | neu (tests/fixtures/workflow_additions.json)  ausgemustert 2026-12-10 (obsolete/, nicht mehr gepflegt) |
