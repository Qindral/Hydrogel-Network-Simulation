# Migrationsbilanz aller ursprünglichen Python-Dateien

Fortgeschrieben 2026-11-16. Historischer Ausgangsbestand 113 Dateien, sämtliche Schlüssel erhalten. Herkunftspfade sind keine weiterhin vorhandenen Einstiegspunkte. Aktuelle fachliche Varianten: WORKFLOW_MIGRATION_MATRIX.md.
| Ursprung | Ziel | Funktion / Variante | Status / Begründung |
|---|---|---|---|
| `hydrosim/apartment.py` | `src/hydrosim/apartment.py` |   | moved: Physical src relocation; public module names preserved. |
| `hydrosim/config.py` | `src/hydrosim/config.py` |   | moved: Physical src relocation; public module names preserved. |
| `hydrosim/diffusion.py` | `src/hydrosim/diffusion.py` |   | moved: Physical src relocation; public module names preserved. |
| `hydrosim/dynamic.py` | `src/hydrosim/dynamic.py` |   | moved: Physical src relocation; public module names preserved. |
| `hydrosim/expand.py` | `src/hydrosim/expand.py` |   | moved: Physical src relocation; public module names preserved. |
| `hydrosim/field.py` | `src/hydrosim/field.py` |   | moved: Physical src relocation; public module names preserved. |
| `hydrosim/geometry.py` | `src/hydrosim/geometry.py` |   | moved: Physical src relocation; public module names preserved. |
| `hydrosim/hypopy_bridge.py` | `src/hydrosim/hypopy_bridge.py` |   | moved: Physical src relocation; public module names preserved. |
| `hydrosim/network.py` | `src/hydrosim/network.py` |   | moved: Physical src relocation; public module names preserved. |
| `hydrosim/plotting.py` | `src/hydrosim/plotting.py` |   | moved: Physical src relocation; public module names preserved. |
| `hydrosim/printmodel.py` | `src/hydrosim/printmodel.py` |   | moved: Physical src relocation; public module names preserved. |
| `hydrosim/reference.py` | `src/hydrosim/reference.py` |   | moved: Physical src relocation; public module names preserved. |
| `hydrosim/segmentation.py` | `src/hydrosim/segmentation.py` |   | moved: Physical src relocation; public module names preserved. |
| `hydrosim/sem.py` | `src/hydrosim/sem.py` |   | moved: Physical src relocation; public module names preserved. |
| `hydrosim/spt.py` | `src/hydrosim/spt.py` |   | moved: Physical src relocation; public module names preserved. |
| `hydrosim/transport_analysis.py` | `src/hydrosim/transport_analysis.py` |   | moved: Physical src relocation; public module names preserved. |
| `hydrosim/__init__.py` | `src/hydrosim/__init__.py` |   | moved: Physical src relocation; public module names preserved. |
| `scripts/__init__.py` | `scripts/__init__.py` |   | retained: Existing implementation retained; no evidence justifies removing scientific/history variants. |
| `tests/layout_support.py` | `tests/layout_support.py` |   | retained: Existing implementation retained; no evidence justifies removing scientific/history variants. |
| `tests/test_architecture.py` | `tests/test_architecture.py` |   | retained: Existing implementation retained; no evidence justifies removing scientific/history variants. |
| `tests/test_validation.py` | `tests/test_validation.py` |   | retained: Existing implementation retained; no evidence justifies removing scientific/history variants. |
| `hydrosim/recon/backend_full.py` | `src/hydrosim/recon/backend_full.py` |   | moved: Physical src relocation; public module names preserved. |
| `hydrosim/recon/centerlines.py` | `src/hydrosim/recon/centerlines.py` |   | moved: Physical src relocation; public module names preserved. |
| `hydrosim/recon/data.py` | `src/hydrosim/recon/data.py` |   | moved: Physical src relocation; public module names preserved. |
| `hydrosim/recon/fibres_iter.py` | `src/hydrosim/recon/fibres_iter.py` |   | moved: Physical src relocation; public module names preserved. |
| `hydrosim/recon/fibrils.py` | `src/hydrosim/recon/fibrils.py` |   | moved: Physical src relocation; public module names preserved. |
| `hydrosim/recon/initial_guess.py` | `src/hydrosim/recon/initial_guess.py` |   | moved: Physical src relocation; public module names preserved. |
| `hydrosim/recon/initial_guess_full.py` | `src/hydrosim/recon/initial_guess_full.py` |   | moved: Physical src relocation; public module names preserved. |
| `hydrosim/recon/interactive.py` | `src/hydrosim/recon/interactive.py` |   | moved: Physical src relocation; public module names preserved. |
| `hydrosim/recon/joint.py` | `src/hydrosim/recon/joint.py` |   | moved: Physical src relocation; public module names preserved. |
| `hydrosim/recon/model.py` | `src/hydrosim/recon/model.py` |   | moved: Physical src relocation; public module names preserved. |
| `hydrosim/recon/optimize.py` | `src/hydrosim/recon/optimize.py` |   | moved: Physical src relocation; public module names preserved. |
| `hydrosim/recon/pipeline.py` | `src/hydrosim/recon/pipeline.py` |   | moved: Physical src relocation; public module names preserved. |
| `hydrosim/recon/pores3d.py` | `src/hydrosim/recon/pores3d.py` |   | moved: Physical src relocation; public module names preserved. |
| `hydrosim/recon/position.py` | `src/hydrosim/recon/position.py` |   | moved: Physical src relocation; public module names preserved. |
| `hydrosim/recon/renderer.py` | `src/hydrosim/recon/renderer.py` |   | moved: Physical src relocation; public module names preserved. |
| `hydrosim/recon/renderer_sparse.py` | `src/hydrosim/recon/renderer_sparse.py` |   | moved: Physical src relocation; public module names preserved. |
| `hydrosim/recon/report.py` | `src/hydrosim/recon/report.py` |   | moved: Physical src relocation; public module names preserved. |
| `hydrosim/recon/report_batch.py` | `src/hydrosim/recon/report_batch.py` |   | moved: Physical src relocation; public module names preserved. |
| `hydrosim/recon/report_full.py` | `src/hydrosim/recon/report_full.py` |   | moved: Physical src relocation; public module names preserved. |
| `hydrosim/recon/report_full_text.py` | `src/hydrosim/recon/report_full_text.py` |   | moved: Physical src relocation; public module names preserved. |
| `hydrosim/recon/report_recal.py` | `src/hydrosim/recon/report_recal.py` |   | moved: Physical src relocation; public module names preserved. |
| `hydrosim/recon/report_text.py` | `src/hydrosim/recon/report_text.py` |   | moved: Physical src relocation; public module names preserved. |
| `hydrosim/recon/scale.py` | `src/hydrosim/recon/scale.py` |   | moved: Physical src relocation; public module names preserved. |
| `hydrosim/recon/score.py` | `src/hydrosim/recon/score.py` |   | moved: Physical src relocation; public module names preserved. |
| `hydrosim/recon/synthetic.py` | `src/hydrosim/recon/synthetic.py` |   | moved: Physical src relocation; public module names preserved. |
| `hydrosim/recon/tiles.py` | `src/hydrosim/recon/tiles.py` |   | moved: Physical src relocation; public module names preserved. |
| `hydrosim/recon/truthcheck.py` | `src/hydrosim/recon/truthcheck.py` |   | moved: Physical src relocation; public module names preserved. |
| `hydrosim/recon/uncertainty.py` | `src/hydrosim/recon/uncertainty.py` |   | moved: Physical src relocation; public module names preserved. |
| `hydrosim/recon/z_placement.py` | `src/hydrosim/recon/z_placement.py` |   | moved: Physical src relocation; public module names preserved. |
| `hydrosim/recon/__init__.py` | `src/hydrosim/recon/__init__.py` |   | moved: Physical src relocation; public module names preserved. |
| `scripts/analysis/data_chapter_crops.py` | `scripts/analysis/data_chapter_crops.py` | main  | retained: Private TIFF/ROI-Crops, Kreuzungsfits und 3D-Ansichten statt reiner Berichterstellung; kein synthetischer Gesamtvergleich. |
| `scripts/analysis/diameter_comparison.py` | `scripts/analysis/diameter_comparison.py` | main  | retained: Gleiches Skelett gegenüber neu generiertem Netz ist wissenschaftlicher Vergleichsmodus. Wiederverwendung von cube_particles.run bereits vorhanden. |
| `scripts/analysis/sem_final_evaluation.py` | `scripts/reconstruction/report.py` | run_final --mode final | consolidated: Echte Implementierungen in fachlichem Bericht mit getrennten Profilen integriert; ursprüngliche Startdatei erst nach Vergleich entfernt. |
| `scripts/analysis/sem_joint_summary.py` | `scripts/reconstruction/report.py` | run_joint --mode joint | consolidated: Echte Implementierungen in fachlichem Bericht mit getrennten Profilen integriert; ursprüngliche Startdatei erst nach Vergleich entfernt. |
| `scripts/analysis/__init__.py` | `scripts/analysis/__init__.py` |   | retained: Existing implementation retained; no evidence justifies removing scientific/history variants. |
| `scripts/diffusion/amsden_fit.py` | `scripts/diffusion/amsden_fit.py` | main  | retained: Anpassung mit Unsicherheitsauswertung und eigener Mess-/Wassernormalisierung; keine reine Exportvariante. |
| `scripts/diffusion/cube_complete_run.py` | `scripts/diffusion/cube_complete_run.py` | main  | retained: Geometrische Schnitte in drei Richtungen, HyPoPy und sechs SPT-Größen; andere Geometriequelle und Stichprobe als frei parametrierter Würfel. |
| `scripts/diffusion/cube_particles.py` | `scripts/diffusion/cube_particles.py` | main  | retained: Wiederverwendbarer run(cfg,out,net) existiert bereits. Weitere Startfassade bringt keine belegte Redundanzreduktion. |
| `scripts/diffusion/cube_uncertainty.py` | `scripts/diffusion/cube_uncertainty.py` | main  | retained: Seed-/Parameterbereichsensemble; neue statistische Gesamtregression fehlt, Einzel-Seed-Test genügt nicht. |
| `scripts/diffusion/diffusion_match.py` | `scripts/diffusion/diffusion_match.py` | main  | retained: phi-/Konturlängensuche gegen sechs Messgrößen; GPU, Wasser-/Trackcaches und externe MSD-Pipeline. Keine neue Gesamtreferenz der Suche. |
| `scripts/diffusion/diffusion_match_chapter.py` | `scripts/diffusion/diffusion_match_chapter.py` | main  | retained: Andere Zielfunktion und Stichprobe: Durchmesser/phi gegen Kapitel-Amsdenziele der 35/50-nm-Partikel. |
| `scripts/diffusion/diffusion_match_loc.py` | `scripts/diffusion/diffusion_match_loc.py` | main  | retained: Bestehende Netze mit/ohne gemessenen Lokalisierungsfehler, andere Trackseeds und ausgewählte Punkte; keine neue vollständige BD/MSD-Referenz. |
| `scripts/diffusion/dynamic_scan.py` | `scripts/diffusion/dynamic_scan.py` | main  | retained: Monte Carlo beweglicher Fibrillen mit dynamischen Bindungen statt starrer Brownian Dynamics; anderes physikalisches Modell. |
| `scripts/diffusion/spt_comparison.py` | `scripts/diffusion/spt_comparison.py` | main  | retained: Messvergleich und phi-Scan als Schwellungsdiagnostik, eigene Referenzen; andere Zielfunktion als Parameter-Matching. |
| `scripts/diffusion/__init__.py` | `scripts/diffusion/__init__.py` |   | retained: Existing implementation retained; no evidence justifies removing scientific/history variants. |
| `scripts/expansion/expansion_diffusion.py` | `scripts/expansion/expansion_diffusion.py` | main HYDROSIM_EXPANSION_WORKFLOW=isotropic (default) | retained: Zwei Varianten bereits in einer Datei; isotrope/z-expandierte Eingaben und Boxen getrennt erhalten, bisheriger Umgebungsselektor unverändert. |
| `scripts/expansion/expansion_network.py` | `scripts/expansion/expansion_network.py` | main  | retained: Isotrope Expansion von sieben Slabs und SEM-Würfel mit verschiedenen Erhaltungs-/Gewichtungszielen; nicht z-only. |
| `scripts/expansion/expansion_z.py` | `scripts/expansion/expansion_z.py` | main  | retained: Nur z verändert, x/y und Kontakte erhalten; anderes lineares Optimierungsproblem. Zusammenlegung könnte NumPy/BLAS-Initialisierungsreihenfolge durch Thread-Umgebung ändern. |
| `scripts/expansion/expansion_z_diffusion.py` | `scripts/expansion/expansion_diffusion.py` | run_z HYDROSIM_EXPANSION_WORKFLOW=z | consolidated: Bereits früher integriert; z-expandierte anisotrope Box ist nicht isotrope Expansion. |
| `scripts/expansion/__init__.py` | `scripts/expansion/__init__.py` |   | retained: Existing implementation retained; no evidence justifies removing scientific/history variants. |
| `scripts/figures/figures.py` | `scripts/figures/figures.py` | main  | retained: Referenzlauf konkret blockiert: historische state_wet/state_sem_fit-Caches unvollständig. Historische Abbildungen bleiben reproduzierbar erreichbar. |
| `scripts/figures/figures_apartment_dummy.py` | `scripts/figures/figures_apartment_dummy.py` | main  | retained: Referenzlauf konkret blockiert: apartment_dummy/summary.json fehlt. Andere Einheiten (cm/m²) als nm-Netzberichte. |
| `scripts/figures/figures_complete_run.py` | `scripts/figures/network_report.py` | run_complete --mode complete | consolidated: Echte Implementierungen in fachlichem Bericht mit getrennten Profilen integriert; ursprüngliche Startdatei erst nach Vergleich entfernt. |
| `scripts/figures/figures_cube.py` | `scripts/figures/network_report.py` | run_calibrated --mode calibrated | consolidated: Echte Implementierungen in fachlichem Bericht mit getrennten Profilen integriert; ursprüngliche Startdatei erst nach Vergleich entfernt. |
| `scripts/figures/figures_cube_particles.py` | `scripts/figures/transport_report.py` | run_particles --mode particles | consolidated: Echte Implementierungen in fachlichem Bericht mit getrennten Profilen integriert; ursprüngliche Startdatei erst nach Vergleich entfernt. |
| `scripts/figures/figures_data_chapter.py` | `scripts/figures/figures_data_chapter.py` | main  | retained: Eigenes Kapitelbündel aus Crops, Expansion und Durchmessern; echter Referenzexport mit 22 Dateien bestanden. Kein zweiter identischer Ablauf; Sammeldatei wäre unnötig groß. |
| `scripts/figures/figures_diffusion_chapter.py` | `scripts/figures/transport_report.py` | run_chapter --mode chapter | consolidated: Echte Implementierungen in fachlichem Bericht mit getrennten Profilen integriert; ursprüngliche Startdatei erst nach Vergleich entfernt. |
| `scripts/figures/__init__.py` | `scripts/figures/__init__.py` |   | retained: Existing implementation retained; no evidence justifies removing scientific/history variants. |
| `scripts/historical_fits/network_states.py` | `scripts/historical_fits/network_states.py` | main  | retained: Historische wet-/sem_fit-Zustände nach altem SEM-Fit; andere Hypothesen als heutiges kalibriertes Netz. |
| `scripts/historical_fits/sem_parameter_fit.py` | `scripts/historical_fits/sem_parameter_fit.py` | main  | retained: Historische q-/Lp-Gittersuche mit ursprünglicher Scoregewichtung; Entfernung verhindert historische Ergebnisreproduktion. |
| `scripts/historical_fits/sem_parameter_refine.py` | `scripts/historical_fits/sem_parameter_refine.py` | main  | retained: Andere Tiefen-, Preprocessing- und Scorevarianten als erster Fit, keine identischen Zielfunktionen. |
| `scripts/historical_fits/__init__.py` | `scripts/historical_fits/__init__.py` |   | retained: Existing implementation retained; no evidence justifies removing scientific/history variants. |
| `scripts/networks/apartment_dummy.py` | `scripts/networks/apartment_dummy.py` | main  | retained: Benchmark mit periodischen Räumen/Türen in cm statt nm-Netz; andere Geometrie und Partikelgrößen. |
| `scripts/networks/cube_calibration.py` | `scripts/networks/cube_calibration.py` | main  | retained: Generatoroptimierung gegen Rekonstruktionsstatistik, Kontakte und Schwellenwerte; nicht Simulation festgelegter Parameter. |
| `scripts/networks/cube_measured.py` | `scripts/networks/cube_measured.py` | main  | retained: Kalibriertes Netz mit Geometrie, Druckprüfung, BD und SEM; eigener cube_<state>_*.pkl-Cachevertrag. |
| `scripts/networks/__init__.py` | `scripts/networks/__init__.py` |   | retained: Existing implementation retained; no evidence justifies removing scientific/history variants. |
| `scripts/pores/sem_rod_pores3d.py` | `scripts/pores/sem_rod_pores3d.py` | main  | retained: Begrenzter rekonstruierter sichtbarer Slab statt periodischer Würfel oder 2D-Schwellenwertanalyse; vollständige frische Workflowregression fehlt. |
| `scripts/pores/threshold_rule_sensitivity.py` | `scripts/pores/threshold_user_rule.py` | run_sensitivity HYDROSIM_THRESHOLD_WORKFLOW=sensitivity | consolidated: Bereits früher integriert; Tiefen-/Schwellensensitivität bleibt getrennte fachliche Variante. |
| `scripts/pores/threshold_user_rule.py` | `scripts/pores/threshold_user_rule.py` | main HYDROSIM_THRESHOLD_WORKFLOW=user_rule (default) | retained: Nutzerregel und Sensitivität bereits integriert, HyPoPy als einzige Porenmessimplementierung; bestehender Selektor erhalten. |
| `scripts/pores/__init__.py` | `scripts/pores/__init__.py` |   | retained: Existing implementation retained; no evidence justifies removing scientific/history variants. |
| `scripts/printing/cube_print.py` | `scripts/printing/cube_print.py` | main  | retained: Periodisch generierter ausgeschnittener Würfel nach Stabdurchmesser skaliert; anderer Rand-/Skalierungsvertrag als porennormierter Druck. |
| `scripts/printing/cube_print_pores.py` | `scripts/printing/cube_print_pores.py` | main  | retained: Druckwürfel nach Durchmesser oder mittlerer Pore skaliert, beschnittenes Porennetz; nicht identisch mit cube_print. |
| `scripts/printing/sem_print_model.py` | `scripts/printing/sem_print_model.py` | main  | retained: Rekonstruiertes Bild auf gravierter Platte mit Label/Stützen; andere Geometrie als freier Druckwürfel. |
| `scripts/printing/__init__.py` | `scripts/printing/__init__.py` |   | retained: Existing implementation retained; no evidence justifies removing scientific/history variants. |
| `scripts/reconstruction/renderer_calibration_auto.py` | `scripts/reconstruction/renderer_calibration_auto.py` | main  | retained: Automatische Linien auf drei Crops, vierter Testcrop; andere Stichprobe/Linienquelle als Segment- oder Ganzbildkalibrierung. |
| `scripts/reconstruction/renderer_calibration_image.py` | `scripts/reconstruction/renderer_calibration_image.py` | main  | retained: Gebinntes Ganzbild auf GPU, linked/unlinked; andere Auflösung und Optimierungsgröße als Cropkalibrierung. |
| `scripts/reconstruction/run_pipeline.py` | `scripts/reconstruction/run_pipeline.py` | main  | retained: Sechs separate Prozesse bleiben erhalten; letzter Prozess report.py --mode final. Routing getestet, kein frischer privater Sechsschrittlauf. |
| `scripts/reconstruction/sem_fibres_convergence.py` | `scripts/reconstruction/sem_fibres_convergence.py` | main  | retained: Letzten Checkpoint fortsetzen statt neue Rekonstruktion; Zustands-/Checkpointvertrag und blockweise Laufzeiten brauchen eigene Regression. |
| `scripts/reconstruction/sem_fibres_iterative.py` | `scripts/reconstruction/sem_fibres_iterative.py` | main  | retained: BSE/SE-Rekonstruktion mit Linken, Längenlimits und BIC-Pruning; anderer Startzustand als Konvergenzfortsetzung. |
| `scripts/reconstruction/sem_interactive.py` | `scripts/reconstruction/sem_interactive.py` | main  | retained: GUI mit Ereignissen und CPT-nm/Lyo-µm-Profilen; Headless Routing beweist kein interaktives Verhalten. |
| `scripts/reconstruction/sem_joint_bse_se.py` | `scripts/reconstruction/sem_joint_bse_se.py` | main  | retained: Gemeinsame Tiefen zweier Detektoren, SE-Hintergrund/Rauschmodell; andere Unbekannte als BSE-only. |
| `scripts/reconstruction/sem_rod_batch.py` | `scripts/reconstruction/sem_rod_batch.py` | main  | retained: Eigener spawn-Prozess pro Bild und globale Pixelkonfiguration; Prozessisolation darf nicht durch In-Process-Modus ersetzt werden. |
| `scripts/reconstruction/sem_rod_calibration_iter1.py` | `scripts/reconstruction/sem_rod_calibration_iter1.py` | main  | retained: Manuell segmentierte Crops, schreibt RECON_ITER1_OUT (Seg2); eigene Kalibrierung und Bildauswahl. |
| `scripts/reconstruction/sem_rod_full_image.py` | `scripts/reconstruction/sem_rod_full_image.py` | main  | retained: Fixierter Renderer aus historischem RECON_OUT, nicht aktuellem Seg2; Umleitung würde das Referenzmodell ändern. |
| `scripts/reconstruction/sem_rod_full_recalibration.py` | `scripts/reconstruction/sem_rod_full_recalibration.py` | main  | retained: Nachfolgende Pipelinephase mit Renderer-/Skalen-/Dickenfit und anderen freien Parametern, kein Parameteralias. |
| `scripts/reconstruction/__init__.py` | `scripts/reconstruction/__init__.py` |   | retained: Existing implementation retained; no evidence justifies removing scientific/history variants. |
| `scripts/validation/detection_vs_manual.py` | `scripts/validation/detection_vs_manual.py` | main  | retained: Detektion gegen handgezeichnete Linien und Matchingkennzahlen, keine Rendereroptimierung. |
| `scripts/validation/dummy_crop.py` | `scripts/validation/dummy_crop.py` | main  | retained: Kleine reale Crop-Pipeline mit zwei Varianten, kein von privaten Daten unabhängiger synthetischer Datensatz. |
| `scripts/validation/position_refinement_test.py` | `scripts/validation/position_refinement_test.py` | main  | retained: Laterale Linienposition über Gaussian-Strokes/Chi², andere Unbekannte als Tiefen-/Rendererkalibrierung. |
| `scripts/validation/renderer_transfer_test.py` | `scripts/validation/renderer_transfer_test.py` | main  | retained: Vergleicht historische Kalibrierer auf anderen Bildern; externe Validierung statt erneuter Kalibrierung. |
| `scripts/validation/sem_synthetic_check.py` | `scripts/validation/sem_synthetic_check.py` | main  | retained: Bekanntes Netz -> synthetisches SEM -> Rekonstruktion -> Wahrheit; eigener Validierungsworkflow. Gesamtworkflow nicht neu ausgeführt, kleinere bekannte Antworten in Tests. |
| `scripts/validation/__init__.py` | `scripts/validation/__init__.py` |   | retained: Existing implementation retained; no evidence justifies removing scientific/history variants. |
