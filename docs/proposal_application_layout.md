> Historischer Stand vor der Workflow-Konsolidierung. Aktuelle [Architektur](../WORKFLOW_ARCHITECTURE.md) und [Regressionen](../WORKFLOW_REGRESSION_REPORT.md).

# Vorschlag: vollständige Anwendungen statt globaler Arbeitsschritt-Ordner

Stand: 2026-11-15. **Nur Vorschlag, nicht umgesetzt.** Dieser Entwurf ersetzt fachlich die Struktur im früheren Vorschlag proposal_three_script_folders.md.

## 1. Ziel

Drei Hauptanwendungen bündeln jeweils Eingabe, Berechnung, Auswertung und Darstellung. Ein Sammelbereich enthält eigenständige Zusatzanwendungen. Die Grenze gilt nach Nutzerpräzisierung für ausführbare Skripte; Bibliothek, Tests und Dokumentation bleiben separat.

~~~text
scripts/
  reconstruction/                 5 Startskripte
    run.py
    calibrate.py
    validate.py
    report.py
    interactive.py
  network_expansion/              3 Startskripte
    generate.py
    expand.py
    report.py
  diffusion/                      4 Startskripte
    simulate.py
    fit_parameters.py
    dynamic.py
    report.py
  additional/                     3 optionale Startskripte
    print_models.py
    apartment.py
    historical_sem_fit.py
~~~

Das sind 12 Startskripte für die Hauptanwendungen und höchstens 3 für derzeitige Zusatzanwendungen, insgesamt 15. Kein Ordner überschreitet fünf. Es wird kein zusätzlicher globaler Auswertungs-/Figurenordner benötigt. Der Zusatzbereich wird nur für tatsächlich gewünschte eigenständige Anwendungen angelegt, nicht als Ablage aller verworfenen Zwischenversuche.

## 2. Was im Skript steht und was in der Bibliothek bleibt

Die nachfolgenden run_...-Namen sind **vorgeschlagene Namen für Ablauf-Funktionen**, keine Behauptung, dass sie bereits existieren. Sie übernehmen die benötigte Laufsteuerung der bisherigen main-Blöcke: Eingaben, ursprüngliche Variante, Reihenfolge, Prozess-/Gerätekontext, Cachezugriff, Protokollierung und Speicherung. Sie starten keine alten Skriptdateien als Weiterleitung.

Mathematische Funktionen und wiederverwendbare Datenstrukturen bleiben mit ihren vorhandenen Berechnungen, Signaturen und Defaults in der Bibliothek. Ein gemeinsamer Helfer erhält eine tatsächliche Definition, nicht eine Kopie pro Anwendung.

### Rekonstruktion

| Skript | Zusammengehörige Ablauf-Funktionen im Skript (Entwurf) | Bestehende Berechnungs-/Hilfsfunktionen |
|---|---|---|
| run.py | run_single, run_batch, run_joint_pair, run_iterative, run_reference_pipeline; vorhandenen Batch-Worker integrieren | pipeline.load_image/run_image/run_array; centerlines.extract/refine; data.build_rod; initial_guess.start_scene; initial_guess_full.start_values; renderer.render/renderer_sparse.render; optimize.Fit; z_placement.FullFit; joint.JointFit; bisherige fibres_iter-Funktionen |
| calibrate.py | run_manual_crops, run_automatic_crops, run_full_image; zugehörige Vorbereitungs-/Auswahlschritte bündeln | optimize.calibrate/cross_validate; vorhandene auto_crop, classify, alternate, bin_image, make_rods, depths_only; uncertainty-Funktionen und scale.fit |
| validate.py | compare_manual_lines, check_positions, check_renderer_transfer, check_synthetic_truth, check_convergence, check_threshold_rules | bisherige evaluate/clip_to aus detection_vs_manual; position.fit_position; truthcheck.compare; bestehende Konvergenzschritte; segmentation-HyPoPy-Regeln |
| report.py | write_image_summary, write_series_summary, plot_reconstruction, plot_depth_and_crossings, plot_detector_comparison | vorhandene Kontur-/Persistenz-/Kreuzungsdaten und report*-Ausgaben lesen; bestehende Abschluss- und Joint-Tabellen; fig_hand, crop_figure, fig_ladder |
| interactive.py | bestehende Klasse App, segments und main zusammen belassen | recon.interactive.reconstruct/depth_factor/fibrils/polylines/pores |

Die fachlichen Abschnitte innerhalb run.py sind lesbar in ihrer Reihenfolge: Bild/Metadaten -> XY Initial Guess -> Startzustand -> Projektion/Tiefenfit -> nachgelagerte Geometrie-/Porendaten -> Speicherung. Der Renderer bleibt die wiederholt aufgerufene Vorwärtsfunktion; es wird kein zusätzlicher Berechnungsschritt erfunden.

Geometrie-/HyPoPy-Berechnungen erzeugen ihre bisherigen Caches im Rechenlauf oder in einer expliziten Rechenvariante. report.py liest diese Caches und schreibt Tabellen/Figuren; es startet keinen neuen Bildfit. Die noch fehlende automatische Erstellung von network_statistics_20mg.json bleibt eine gesonderte fachliche Entscheidung.

### Netzwerk und Expansion

| Skript | Ablauf-Funktionen im Skript (Entwurf) | Bestehende Berechnungs-/Hilfsfunktionen |
|---|---|---|
| generate.py | run_generator_calibration, build_reference_cube, run_seed_series; bisherige Generator-/Unsicherheitsfälle benannt auswählen | NetworkParams, network.build_network, measure_volume_fraction; derzeitige measured_images, measured_rule, run_point; bisherige Cube-/Unsicherheitsfunktionen |
| expand.py | prepare_reconstructed_slab, prepare_cube, run_isotropic_expansion, run_z_expansion, save_expanded_networks | bisherige image_curves/image_graph/cube_graph/lambda_grid/cube_lambdas/run_task/assemble_cube; expand.build/expand/expand_z/lambda_z_for_phi/to_network/to_network_z |
| report.py | summarize_network, summarize_expansion, plot_network, plot_expansion, write_network_workbook | zwischengespeicherte inventory/metrics/metrics_z/topology und Geometrie-/Porendaten; fig_calibration, fig_lp, fig_network, Netzwerk-Poren- und Expansionsabbildungen |

Der Aufbau und die bisherigen geometrischen Messungen werden vor dem Speichern abgeschlossen. Die Berichterstattung konsumiert die Resultate. Wenn ein bestehender kombinierter Cube-Lauf zusätzlich Transport rechnet, bleibt seine vollständige Reihenfolge als ausdrücklich benannter Gesamtlauf verfügbar; sie wird nicht als neuer Standard für jede Netzwerkerzeugung ausgeführt.

### Diffusionssimulation

| Skript | Ablauf-Funktionen im Skript (Entwurf) | Bestehende Berechnungs-/Hilfsfunktionen |
|---|---|---|
| simulate.py | run_particle_series, run_spt_cases, run_expanded_networks, run_reference_water_cases | bisherige cube_particles.build_cube/run_particle/run, cube_complete_run.spt_runs, amsden_fit.simulate_groups, expansion_diffusion.on_grid; diffusion.simulate/brinkman_factor; spt.simulate_tracks/tracks_dataframe/analyse/analyse_blur |
| fit_parameters.py | run_phi_scan, run_length_scan, run_localization_case, run_diameter_comparison, run_chapter_fit | bisherige run_point/evaluate/best_phi, sigma_loc, f_hydro und Vergleichsfunktionen; jede bisherige Zielfunktion und Partikel-/Fehlervariante getrennt erhalten |
| dynamic.py | build_scan_cases, run_dynamic_case, run_dynamic_scan | bisherige configs/one/load; numerischer Kern in hydrosim.dynamic unverändert |
| report.py | summarize_diffusion, compare_measured_tracks, plot_msd, plot_amsden, plot_expansion_transport, write_transport_tables | gespeicherte d_eff_ratio-/SPT-/Fit-Ergebnisse; vorhandene Transport-Abbildungen; fig_msd, fig_diffusion, fig_expansion_diffusion, fig_diameter; Bibliothek transport_analysis |

BD, SPT, Wasser-/Lokalisierungsfälle und Parameterfits müssen ihre bisherige Trennung und Reihenfolge behalten. Rechenläufe dürfen ihre bisherigen MSD-/Amsden-Auswertungen vor der Speicherung ausführen. report.py nutzt die gespeicherten Ergebnisse; es simuliert oder kalibriert nicht neu.

### Weitere Anwendungen

| Skript | Funktionsgruppen | Status |
|---|---|---|
| print_models.py | run_sem_model, run_cube_model, run_pore_scaled_cube; vorhandene label_mask, pieces_in_window, build, preview und STL-Schritte | Eigenständiger Modell-/Druckexport; unterschiedliche STL-Randbehandlungen erhalten |
| apartment.py | vorhandene build, wall_area_cm2, pores, run_bd, amsden_xi sowie floor-/Vergleichsabbildung | Eigenständiger Benchmark mit eigenen Einheiten; nicht in Hydrogel-Defaults einmischen |
| historical_sem_fit.py | ältere run_point/score_table/reference_preprocessing/scores/best_fit/run_sem/run_cube sowie zugehörige historische Abbildungen | Nur falls die Neuberechnung alter Ergebnisse noch benötigt wird; sonst nach Sicherung/Freigabe entfernbar |

## 3. Gemischte Dateien auf Funktionsebene aufteilen

Die heutige figures_data_chapter.py enthält Abbildungen aus drei Hauptanwendungen. Sie sollte nicht als Ganzes in einen beliebigen Ordner wandern:

| Bestehende Funktionen | Vorgeschlagener Anwendungsbereich |
|---|---|
| fig_hand, crop_figure, fig_ladder | reconstruction/report.py |
| fig_expanded_crop, fig_expansion, fig_expanded_crop_z, fig_expansion_z, crop_runs | network_expansion/report.py |
| fig_expansion_diffusion, fig_diameter | diffusion/report.py |
| render3d, smooth_line, to_plot, clip_runs, sem_panel, img_panel, depth_colorbar, three_panels, colorbar_below, sidecar, rods_in_window | Gemeinsame tatsächliche Plot-/Geometriehelfer in der Bibliothek; nicht mehrfach pro Bericht kopieren |

Weitere gemischte Abbildungen:

- figures_cube.fig_calibration/fig_lp/fig_pores/fig_network/fig_sem -> Netzwerkbericht; fig_diffusion -> Diffusionsbericht.
- figures_complete_run.fig_sections/fig_pores -> Netzwerkbericht; fig_msd -> Diffusionsbericht.
- Die vollständige mehrteilige Partikel-Abbildung aus figures_cube_particles gehört zum Diffusionsbericht, einschließlich ihres Porenkontexts. Ein wissenschaftlich zusammengehöriges Diagramm wird nicht nur wegen einzelner Achsen zerlegt.
- Bestehende kombinierte Workbooks oder Kapitel-Bündel können als benannter Bericht aus gespeicherten Resultaten mehrerer Anwendungen erzeugt werden. Es wird dafür keine vierte globale Auswertungsanwendung benötigt und keine Simulation neu gestartet.

## 4. Gemeinsame Funktionen nur einmal

| Gruppe | Tatsächlicher Eigentümer |
|---|---|
| CPU-/GPU-Rechenkerne, Initialisierung, Renderer und Fit | vorhandene Bibliotheksmodule; gemeinsamer backend_full-Gerätezustand erhalten |
| 2D-HyPoPy / geometrische Querschnitte | hypopy_bridge und segmentation |
| Periodische 3D-Poren / endliche SEM-Schicht | geometry bzw. recon.pores3d getrennt |
| Transportstatistik und Fit-Funktionen | transport_analysis und spt |
| Gewichtetes Quantil, gemeinsame Plot-Helfer und gleichartige Cache-Lesehelfer | je eine echte, geprüfte Definition; keine Kopien in jedem Startskript |
| Logging und laufbezogener Cachezugriff | ursprünglichen OUT/CACHE/LOG- und Prozesskontext erhalten; keine globalen Zustände verschiedener Altdateien zusammenwerfen |

Insbesondere bleiben SD versus SE, bool-Pixelgleichheit versus Gleichheitsanteil, CPU versus GPU, periodische versus endliche Randbedingungen und die verschiedenen Fit-Ziele verschieden. Numerische Funktionen werden nicht unter einem gleichen Namen vereinheitlicht, wenn sie Unterschiedliches berechnen.

## 5. Was entfallen kann

Nach tatsächlicher Übernahme der Inhalte können die 52 bisherigen Startdateien entfallen. Es bleiben keine Weiterleitungen stehen. Übernommen werden echte Laufsteuerung und benötigte Definitionen, nicht bloß Aufrufe alter main-Dateien.

Doppelte _wq-/cache(stage)-/user_amsden-Definitionen sind Konsolidierungskandidaten; _crop nur mit erhaltener Ausschnittkonfiguration. Keine fachliche Fähigkeit muss dafür gestrichen werden.

fig_depth_statistics und connectivity haben im Repository keine erkennbaren Code-Aufrufer. Für die erste Funktion ist eine Entscheidung über die gewünschte Abbildung nötig; connectivity würde ich als optionale Rekonstruktionskennzahl behalten. Historische SEM-Fits und Vergleichsmodelle nicht ohne fachliche Entscheidung löschen. Die früheren statischen Befunde stehen im ursprünglichen Prüfbericht proposal_three_script_folders.md.

## 6. Vollständige primäre Zuordnung der heutigen 52 Startdateien

Jede alte Datei ist genau einmal primär zugeordnet. Gemischte Inhalte werden zusätzlich nach Abschnitt 3 auf Funktionsebene aufgeteilt. Die primäre Zuordnung ist keine Behauptung, dass sämtliche Funktionen einer gemischten Datei im selben Ziel verbleiben.


### scripts/reconstruction/run.py

| Heutige Quelldatei | Bisherige Definitionen |
|---|---|
| [reconstruction/run_pipeline.py](../scripts/reconstruction/run_pipeline.py) | main |
| [reconstruction/sem_rod_full_image.py](../scripts/reconstruction/sem_rod_full_image.py) | log, done, cached, iteration1, build_rods, g_tensor, main |
| [reconstruction/sem_rod_batch.py](../scripts/reconstruction/sem_rod_batch.py) | log, _worker, main |
| [reconstruction/sem_joint_bse_se.py](../scripts/reconstruction/sem_joint_bse_se.py) | find_raw, depth_scale, crop_window, crop_rods, run_pair, main |
| [reconstruction/sem_fibres_iterative.py](../scripts/reconstruction/sem_fibres_iterative.py) | log, Ctx, record, resume, load_pair, main |
| [analysis/data_chapter_crops.py](../scripts/analysis/data_chapter_crops.py) | crop_hand_drawn, batch_image, locate, main |
| [pores/sem_rod_pores3d.py](../scripts/pores/sem_rod_pores3d.py) | hypopy_values, main |

### scripts/reconstruction/calibrate.py

| Heutige Quelldatei | Bisherige Definitionen |
|---|---|
| [reconstruction/sem_rod_calibration_iter1.py](../scripts/reconstruction/sem_rod_calibration_iter1.py) | log, done, cached, state, rebuild, crossings, main, profile_scale |
| [reconstruction/sem_rod_full_recalibration.py](../scripts/reconstruction/sem_rod_full_recalibration.py) | log, done, cached, free_gpu, tile_colour, rod_colour, mean_z, prune, main |
| [reconstruction/renderer_calibration_auto.py](../scripts/reconstruction/renderer_calibration_auto.py) | log, cached, state, rebuild, auto_crop, linked_lines, inside_length, classify, alternate, pixel_chi2, figure, export_3d, figure_links, main |
| [reconstruction/renderer_calibration_image.py](../scripts/reconstruction/renderer_calibration_image.py) | log, cached, bin_image, make_rods, build, calibrate, depths_only, evaluate, figure, main |

### scripts/reconstruction/validate.py

| Heutige Quelldatei | Bisherige Definitionen |
|---|---|
| [validation/detection_vs_manual.py](../scripts/validation/detection_vs_manual.py) | crops, locate, auto_lines, clip_to, evaluate, figure, main |
| [validation/dummy_crop.py](../scripts/validation/dummy_crop.py) | load, run_variant, crossings, snap, figure, main |
| [validation/position_refinement_test.py](../scripts/validation/position_refinement_test.py) | cached_centrelines, clip_pieces, summary, figure, main |
| [validation/renderer_transfer_test.py](../scripts/validation/renderer_transfer_test.py) | test_crop, main |
| [validation/sem_synthetic_check.py](../scripts/validation/sem_synthetic_check.py) | main |
| [reconstruction/sem_fibres_convergence.py](../scripts/reconstruction/sem_fibres_convergence.py) | main |
| [pores/threshold_rule_sensitivity.py](../scripts/pores/threshold_rule_sensitivity.py) | main |
| [pores/threshold_user_rule.py](../scripts/pores/threshold_user_rule.py) | d_vis, main |

### scripts/reconstruction/report.py

| Heutige Quelldatei | Bisherige Definitionen |
|---|---|
| [analysis/sem_final_evaluation.py](../scripts/analysis/sem_final_evaluation.py) | load, figure, main |
| [analysis/sem_joint_summary.py](../scripts/analysis/sem_joint_summary.py) | crossings, main |
| [figures/figures_data_chapter.py](../scripts/figures/figures_data_chapter.py) | sidecar, render3d, smooth_line, to_plot, clip_runs, sem_panel, img_panel, depth_colorbar, three_panels, colorbar_below, fig_hand, rods_in_window, crop_figure, fig_ladder, fig_expanded_crop, fig_expansion, fig_expansion_diffusion, fig_diameter, crop_runs, fig_expanded_crop_z, fig_expansion_z, main |

### scripts/reconstruction/interactive.py

| Heutige Quelldatei | Bisherige Definitionen |
|---|---|
| [reconstruction/sem_interactive.py](../scripts/reconstruction/sem_interactive.py) | segments, App, main |

### scripts/network_expansion/generate.py

| Heutige Quelldatei | Bisherige Definitionen |
|---|---|
| [networks/cube_calibration.py](../scripts/networks/cube_calibration.py) | log, measured_images, hypopy_keys, measured_rule, point_name, run_point, main |
| [networks/cube_measured.py](../scripts/networks/cube_measured.py) | log, done, cached, write_stl, dls_diameters, main |
| [diffusion/cube_uncertainty.py](../scripts/diffusion/cube_uncertainty.py) | points, run, main |

### scripts/network_expansion/expand.py

| Heutige Quelldatei | Bisherige Definitionen |
|---|---|
| [expansion/expansion_network.py](../scripts/expansion/expansion_network.py) | log, jsonable, summarise_inventory, image_curves, image_graph, cube_network, cube_graph, lambda_grid, cube_lambdas, run_task, assemble_cube, main |
| [expansion/expansion_z.py](../scripts/expansion/expansion_z.py) | phi_inf, series, main |

### scripts/network_expansion/report.py

| Heutige Quelldatei | Bisherige Definitionen |
|---|---|
| [figures/figures_cube.py](../scripts/figures/figures_cube.py) | cache, measured, calibration, _crop, fig_sem, fig_calibration, fig_lp, fig_pores, fig_diffusion, fig_network, main |
| [figures/figures_complete_run.py](../scripts/figures/figures_complete_run.py) | fig_sections, fig_pores, fig_msd, main |

### scripts/diffusion/simulate.py

| Heutige Quelldatei | Bisherige Definitionen |
|---|---|
| [diffusion/cube_particles.py](../scripts/diffusion/cube_particles.py) | default_cfg, params, sigma_loc, f_hydro, build_cube, run_particle, amsden, run, main |
| [diffusion/cube_complete_run.py](../scripts/diffusion/cube_complete_run.py) | cache, spt_runs, main |
| [diffusion/amsden_fit.py](../scripts/diffusion/amsden_fit.py) | simulate_groups, main |
| [expansion/expansion_diffusion.py](../scripts/expansion/expansion_diffusion.py) | on_grid, main |
| [expansion/expansion_z_diffusion.py](../scripts/expansion/expansion_z_diffusion.py) | main |

### scripts/diffusion/fit_parameters.py

| Heutige Quelldatei | Bisherige Definitionen |
|---|---|
| [diffusion/diffusion_match.py](../scripts/diffusion/diffusion_match.py) | water_runs, groups, run_point, evaluate, main |
| [diffusion/diffusion_match_loc.py](../scripts/diffusion/diffusion_match_loc.py) | main |
| [diffusion/diffusion_match_chapter.py](../scripts/diffusion/diffusion_match_chapter.py) | user_amsden, dls, measured, spt_files, mean_se, point_name, run_point, evaluate, best_phi, main |
| [diffusion/spt_comparison.py](../scripts/diffusion/spt_comparison.py) | measured_spt, scan_point, main |
| [analysis/diameter_comparison.py](../scripts/analysis/diameter_comparison.py) | cfg_for, skeleton_network, row_of, main |

### scripts/diffusion/dynamic.py

| Heutige Quelldatei | Bisherige Definitionen |
|---|---|
| [diffusion/dynamic_scan.py](../scripts/diffusion/dynamic_scan.py) | configs, one, load, main |

### scripts/diffusion/report.py

| Heutige Quelldatei | Bisherige Definitionen |
|---|---|
| [figures/figures_cube_particles.py](../scripts/figures/figures_cube_particles.py) | user_amsden, density, main |
| [figures/figures_diffusion_chapter.py](../scripts/figures/figures_diffusion_chapter.py) | load, user_amsden, rebin, kr, scan_figure, final_figure, table, main |

### scripts/additional/print_models.py

| Heutige Quelldatei | Bisherige Definitionen |
|---|---|
| [printing/cube_print.py](../scripts/printing/cube_print.py) | main |
| [printing/cube_print_pores.py](../scripts/printing/cube_print_pores.py) | log, pieces_in_window, build, main |
| [printing/sem_print_model.py](../scripts/printing/sem_print_model.py) | log, label_mask, main, preview |

### scripts/additional/apartment.py

| Heutige Quelldatei | Bisherige Definitionen |
|---|---|
| [networks/apartment_dummy.py](../scripts/networks/apartment_dummy.py) | build, wall_area_cm2, pores, run_bd, amsden_xi, main |
| [figures/figures_apartment_dummy.py](../scripts/figures/figures_apartment_dummy.py) | load, floor, main |

### scripts/additional/historical_sem_fit.py

| Heutige Quelldatei | Bisherige Definitionen |
|---|---|
| [historical_fits/sem_parameter_fit.py](../scripts/historical_fits/sem_parameter_fit.py) | load_reference, run_point, score_table, main |
| [historical_fits/sem_parameter_refine.py](../scripts/historical_fits/sem_parameter_refine.py) | reference_preprocessing, run_point, scores, main |
| [historical_fits/network_states.py](../scripts/historical_fits/network_states.py) | dls_diameters, best_fit, sem_job, measure_job, run_sem, write_stl, run_cube, main |
| [figures/figures.py](../scripts/figures/figures.py) | load, col, fig_fit, fig_refine, _crop, _gray, fig_sem, matplotlib_cmap, _ref_row, fig_iou, pore_table, fig_pores, fig_diffusion, fig_ratio, fig_network, workbook, main |

## 7. Noch keine Umsetzung

Dieser Entwurf verändert keine Skripte, Rechenfunktionen, Modelle, Parameter oder Ergebnisdateien. Vor einer Umsetzung sind die gewünschten optionalen Anwendungen und die fachlichen Löschkandidaten festzulegen. Die spätere Übernahme des zuletzt akzeptierten Renderers in die Serie ist davon getrennt.
