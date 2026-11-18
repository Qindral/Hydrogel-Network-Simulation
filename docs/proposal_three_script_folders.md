Könntest du einen Vorschlag machen wie die Funktionen in den Skripten und die Skripte in den Ordner angeordnet werdne könnten.# Vorschlag: drei Skriptordner mit höchstens fünf Startskripten

Stand: 2026-11-15. **Vorschlag, noch nicht umgesetzt.** Grundlage ist die erneute statische Durchsicht aller 52 ausführbaren Skripte sowie der Bibliothek und Tests.

Nutzerpräzisierung: Die Grenze gilt für ausführbare Skripte. Bibliotheksmodule, Tests und Dokumentation bleiben separat. Vorschlag: **14 Startskripte, verteilt auf 5 + 5 + 4**. Technische Paketmarker sind keine Startskripte.

## 1. Empfohlene Ordnung

| Bereich | Startskript | Aufgabe |
|---|---|---|
| Rekonstruktion | reconstruct.py | Einzelbild, Serie und bisherige vollständige Referenzpipeline |
| Rekonstruktion | calibrate_renderer.py | Bisherige Ausschnitt-, automatische und Ganzbild-Kalibrierungen als explizite Varianten |
| Rekonstruktion | joint_bse_se.py | BSE/SE-Paare und der vorhandene iterative Fibrillenversuch |
| Rekonstruktion | validate.py | Handlinien-, Positions-, Übertragungs-, synthetische und Konvergenzprüfung |
| Rekonstruktion | interactive.py | Vorhandene GUI |
| Simulation | network.py | Erzeugung, Kalibrierung, Seed-/Parameterunsicherheit, Apartment-Benchmark |
| Simulation | expand.py | Geometrische isotrope und z-Expansion |
| Simulation | diffusion.py | Rigid-scaffold BD, SPT-/Wasserläufe und Transport durch erzeugte/expandierte Netze |
| Simulation | parameter_studies.py | Phi-/Längen-/Durchmesserscans und bisherige Fit-Varianten; historische SEM-Fits nur falls weiter benötigt |
| Simulation | dynamic.py | Vorhandene bewegliche Netzwerke und Bond-/Jitter-Scans |
| Auswertung | pores.py | 2D-HyPoPy, periodische 3D-Poren und endliche Schichten als getrennte Verfahren |
| Auswertung | summary.py | Netzwerkkennzahlen, Kontur/Persistenz/Kreuzungen, bestehende Abschluss- und BSE/SE-Tabellen, Datenkapitel-Daten |
| Auswertung | figures.py | Alle bisherigen Abbildungsserien als benannte Berichtsvarianten |
| Auswertung | export_print.py | Bestehende Koordinaten-/Modell- und Druck-/STL-Exporte |

Die Dateibezeichnungen sind Entwurf. Eine Datei koordiniert einen fachlichen Lauf und enthält dessen Eingaben, Ablauf, Fehlerbehandlung und Ergebnisspeicherung. Wiederverwendbare Berechnungen liegen mit ihrer tatsächlichen Definition in der Bibliothek. Die bisherigen 52 Startdateien werden nach Übernahme ihrer benötigten Inhalte entfernt, nicht als Weiterleitungen aufgehoben.

## 2. Konkrete Funktionskandidaten

### Derzeit ohne erkennbaren Code-Aufrufer

Die Auflösung von Modulimporten, Funktionsreferenzen und Attributzugriffen im Repository fand zwei öffentliche Definitionen ohne erkennbaren Aufrufer:

| Funktion | Befund | Empfehlung |
|---|---|---|
| recon.report_batch.fig_depth_statistics(out, names) | Nur Definition; erzeugt Tiefenbesetzung/Neigungsabbildung, kein Code-Aufruf gefunden | Löschkandidat, **falls diese Abbildung nicht mehr benötigt wird**. Sonst gezielt in figures.py aufnehmen. |
| recon.report_batch.connectivity(out, names, factors=...) | Kein Code-Aufruf gefunden; berechnet zusammenhängende Netzwerkanteile und isolierte Stäbchen | Eher behalten und in summary.py anschließen. Konnektivität ist eine sinnvolle eigenständige Messgröße. |

Statische Nichterreichbarkeit ist kein Beweis fachlicher Überflüssigkeit: externe Notebooks, manuelle Aufrufe und dynamische Registrierungen sind damit nicht ausgeschlossen. Keine dieser Funktionen wurde gelöscht.

### Doppelte Definitionen: eine Implementierung genügt

| Gruppe | Gegenprüfung | Vorschlag |
|---|---|---|
| pipeline._wq / report_recal._wq | Identische Signatur und Formel, ausschließlich NumPy als gemeinsamer Rechenkontext | Eine gemeinsame gewichtete Quantilfunktion; eine doppelte Definition entfällt. |
| cube_complete_run.cache / figures_cube.cache | Identischer Code und dieselben config.CACHE_DIR / CUBE_STATE-Abhängigkeiten | Gemeinsamer Cache-Lesehelfer; eine doppelte Definition entfällt. |
| figures_cube_particles.user_amsden / figures_diffusion_chapter.user_amsden | Identischer Importhelfer mit denselben Pfaden | Ein gemeinsamer Importhelfer. Die Variante in diffusion_match_chapter setzt zusätzlich den Matplotlib-Backend und darf nicht stillschweigend gleichgesetzt werden. |
| figures._crop / figures_cube._crop | Identischer Code und derzeit dasselbe CROP=(360,512) | Zusammenführung möglich, wenn die bisherige Crop-Konfiguration je Abbildungsfall erhalten bleibt. Kein unbemerktes Koppeln später unabhängig gewählter Ausschnitte. |

Dabei entfallen Kopien, nicht Fähigkeiten. Keine Änderung von Berechnungen oder bestehenden numerischen Standardwerten.

### Ähnlich, aber nicht gleich: nicht blind löschen

- renderer._t und backend_full._t sehen gleich aus, verwenden aber unterschiedliche Geräte-Kontexte (CPU bzw. gemeinsamer Ganzbild-Kontext).
- Die mehrfachen log/done/cached/rebuild-Helfer hängen an verschiedenen OUT/CACHE/LOG, Geräte- und Rekonstruktionskontexten. Sie sind Kandidaten für gemeinsame Infrastruktur, nicht für ersatzloses Löschen. renderer_calibration_image setzt sogar renderer_calibration_auto.log um.
- Die beiden locate-Funktionen unterscheiden sich: data_chapter_crops liefert vollständige Pixelgleichheit als bool, detection_vs_manual einen Anteil gleicher Pixel als float.
- transport_analysis.stats liefert Standardabweichung und Anzahl; diffusion_match_chapter.mean_se einen Standardfehler. Unterschiedliche Bedeutung und Rückgabewerte.
- STL-Funktionen unterscheiden sich in Eingangsdaten und Randbehandlung (unter anderem periodisches Padding versus Porenrand).
- 2D-HyPoPy, periodische 3D-Local-Thickness und finite Schichtporen müssen getrennt bleiben.

## 3. Nur nach fachlicher Entscheidung entfernbare Verfahren

| Familie | Betroffene Funktionen / Dateien | Bewertung |
|---|---|---|
| Erste SEM-Verdichtungsfits | historical_fits/sem_parameter_fit: load_reference, run_point, score_table; sem_parameter_refine: reference_preprocessing, run_point, scores; network_states: best_fit, sem_job, measure_job, run_sem, run_cube und zugehörige Helfer | Keine aufgelösten Imports aus den übrigen aktuellen Skriptbereichen gefunden. Alte Abbildungen lesen aber die daraus erzeugten Caches. Nur entfernen, wenn die Neuberechnung dieser historischen Ergebnisse nicht mehr gebraucht wird; sonst als benannte Variante im Bibliotheks-/Studiencode erhalten. |
| Zylinder-Vergleichsmodell | renderer._quadrature und der Zylinderpfad von rod_terms/model.SPECS | Kein freier Löschkandidat: Vergleichsmodell wird in sem_rod_calibration_iter1 verwendet und besitzt einen bekannten Test. Entfernung wäre eine Modell-/Schnittstellenentscheidung. |
| Iterative Fibrillen / Konvergenz | sem_fibres_iterative.record, resume, load_pair; sem_fibres_convergence.main | Eigene Startdateien können entfallen, Fähigkeiten sollten als BSE/SE-Variante und Prüfmodus erhalten bleiben. |
| Apartment-Dummy | apartment_dummy.build, pores, run_bd, amsden_xi | Benchmark mit anderen Einheiten und Randbedingungen, keine Dublette des Hydrogels. Eigene Startdatei kann entfallen; Benchmark als Option in network.py oder Validierungsbibliothek behalten. |

Vor einer Entfernung historischer Verfahren müssen vorhandene, auch uncommittete Quellen gesichert sein. Ein zusätzlicher vierter Archiv-Startordner ist nicht vorgesehen.

## 4. Regeln für das Zusammenführen

1. Die bisherigen main-Blöcke nach fachlichem Lauf unterscheiden; nicht mehrere gleichnamige main/run_point/figure-Definitionen in einen globalen Namensraum kopieren.
2. Numerische Rechenfunktionen, Signaturen, Standardwerte, Modellwahl, Seeds und Ergebnis-/Cache-Pfade erhalten. Bisherige Skript-Orchestrierung kann zu klar benannten Laufvarianten werden.
3. Mehrere Varianten nicht unbemerkt im selben globalen Zustand ausführen. Pixelgröße, DEVICE, OUT/CACHE/LOG und die bestehende Prozessisolation müssen erhalten bleiben.
4. Die bisherigen Ziele der phi-/Längen-/Lokalisierungs-/Kapitel-Fits nicht zu einer vermeintlich identischen Zielfunktion zusammenwerfen.
5. Auswahl von Laufvarianten explizit konfigurieren; weiterhin Dateiaufruf ohne Konsolenargumente. Kein automatisches Starten aller teuren historischen Studien.
6. Figuren bleiben Cache-Consumer. Gemischte Simulation-/Abbildungsläufe wie das jetzige amsden_fit gehören unter Simulation; die Berichterstattung wird separat auf vorhandene Ergebnisse angewandt.
7. Den neuesten Renderer nicht nebenbei in die Serie übernehmen; die bekannte Erzeugungslücke von network_statistics_20mg.json ist gesondert zu bearbeiten.
8. Erst nach überprüfter Übernahme alte Startdateien/Kopien löschen und danach bekannte numerische Tests sowie die bisherige Ergebniszuordnung prüfen.

## 5. Vollständige Zuordnung aller 52 derzeitigen Startskripte

Jede Quelldatei hat genau ein primäres Ziel. Gemeinsam nutzbare Funktionen bleiben für andere Ziele über die Bibliothek verfügbar. Die historischen Fits sind im Folgenden erhalten eingeplant; über ihre endgültige Entfernung ist noch nicht entschieden.


### scripts/1_reconstruction/reconstruct.py

| Bisherige Datei | Derzeitige Definitionen |
|---|---|
| [reconstruction/run_pipeline.py](../scripts/reconstruction/run_pipeline.py) | main |
| [reconstruction/sem_rod_full_image.py](../scripts/reconstruction/sem_rod_full_image.py) | log, done, cached, iteration1, build_rods, g_tensor, main |
| [reconstruction/sem_rod_batch.py](../scripts/reconstruction/sem_rod_batch.py) | log, _worker, main |

### scripts/1_reconstruction/calibrate_renderer.py

| Bisherige Datei | Derzeitige Definitionen |
|---|---|
| [reconstruction/sem_rod_calibration_iter1.py](../scripts/reconstruction/sem_rod_calibration_iter1.py) | log, done, cached, state, rebuild, crossings, main, profile_scale |
| [reconstruction/sem_rod_full_recalibration.py](../scripts/reconstruction/sem_rod_full_recalibration.py) | log, done, cached, free_gpu, tile_colour, rod_colour, mean_z, prune, main |
| [reconstruction/renderer_calibration_auto.py](../scripts/reconstruction/renderer_calibration_auto.py) | log, cached, state, rebuild, auto_crop, linked_lines, inside_length, classify, alternate, pixel_chi2, figure, export_3d, figure_links, main |
| [reconstruction/renderer_calibration_image.py](../scripts/reconstruction/renderer_calibration_image.py) | log, cached, bin_image, make_rods, build, calibrate, depths_only, evaluate, figure, main |

### scripts/1_reconstruction/joint_bse_se.py

| Bisherige Datei | Derzeitige Definitionen |
|---|---|
| [reconstruction/sem_joint_bse_se.py](../scripts/reconstruction/sem_joint_bse_se.py) | find_raw, depth_scale, crop_window, crop_rods, run_pair, main |
| [reconstruction/sem_fibres_iterative.py](../scripts/reconstruction/sem_fibres_iterative.py) | log, Ctx, record, resume, load_pair, main |

### scripts/1_reconstruction/validate.py

| Bisherige Datei | Derzeitige Definitionen |
|---|---|
| [validation/detection_vs_manual.py](../scripts/validation/detection_vs_manual.py) | crops, locate, auto_lines, clip_to, evaluate, figure, main |
| [validation/dummy_crop.py](../scripts/validation/dummy_crop.py) | load, run_variant, crossings, snap, figure, main |
| [validation/position_refinement_test.py](../scripts/validation/position_refinement_test.py) | cached_centrelines, clip_pieces, summary, figure, main |
| [validation/renderer_transfer_test.py](../scripts/validation/renderer_transfer_test.py) | test_crop, main |
| [validation/sem_synthetic_check.py](../scripts/validation/sem_synthetic_check.py) | main |
| [reconstruction/sem_fibres_convergence.py](../scripts/reconstruction/sem_fibres_convergence.py) | main |

### scripts/1_reconstruction/interactive.py

| Bisherige Datei | Derzeitige Definitionen |
|---|---|
| [reconstruction/sem_interactive.py](../scripts/reconstruction/sem_interactive.py) | segments, App, main |

### scripts/2_simulation/network.py

| Bisherige Datei | Derzeitige Definitionen |
|---|---|
| [networks/cube_calibration.py](../scripts/networks/cube_calibration.py) | log, measured_images, hypopy_keys, measured_rule, point_name, run_point, main |
| [networks/cube_measured.py](../scripts/networks/cube_measured.py) | log, done, cached, write_stl, dls_diameters, main |
| [networks/apartment_dummy.py](../scripts/networks/apartment_dummy.py) | build, wall_area_cm2, pores, run_bd, amsden_xi, main |
| [diffusion/cube_uncertainty.py](../scripts/diffusion/cube_uncertainty.py) | points, run, main |

### scripts/2_simulation/expand.py

| Bisherige Datei | Derzeitige Definitionen |
|---|---|
| [expansion/expansion_network.py](../scripts/expansion/expansion_network.py) | log, jsonable, summarise_inventory, image_curves, image_graph, cube_network, cube_graph, lambda_grid, cube_lambdas, run_task, assemble_cube, main |
| [expansion/expansion_z.py](../scripts/expansion/expansion_z.py) | phi_inf, series, main |

### scripts/2_simulation/diffusion.py

| Bisherige Datei | Derzeitige Definitionen |
|---|---|
| [diffusion/cube_particles.py](../scripts/diffusion/cube_particles.py) | default_cfg, params, sigma_loc, f_hydro, build_cube, run_particle, amsden, run, main |
| [diffusion/cube_complete_run.py](../scripts/diffusion/cube_complete_run.py) | cache, spt_runs, main |
| [diffusion/amsden_fit.py](../scripts/diffusion/amsden_fit.py) | simulate_groups, main |
| [expansion/expansion_diffusion.py](../scripts/expansion/expansion_diffusion.py) | on_grid, main |
| [expansion/expansion_z_diffusion.py](../scripts/expansion/expansion_z_diffusion.py) | main |

### scripts/2_simulation/parameter_studies.py

| Bisherige Datei | Derzeitige Definitionen |
|---|---|
| [diffusion/diffusion_match.py](../scripts/diffusion/diffusion_match.py) | water_runs, groups, run_point, evaluate, main |
| [diffusion/diffusion_match_loc.py](../scripts/diffusion/diffusion_match_loc.py) | main |
| [diffusion/diffusion_match_chapter.py](../scripts/diffusion/diffusion_match_chapter.py) | user_amsden, dls, measured, spt_files, mean_se, point_name, run_point, evaluate, best_phi, main |
| [diffusion/spt_comparison.py](../scripts/diffusion/spt_comparison.py) | measured_spt, scan_point, main |
| [analysis/diameter_comparison.py](../scripts/analysis/diameter_comparison.py) | cfg_for, skeleton_network, row_of, main |
| [historical_fits/sem_parameter_fit.py](../scripts/historical_fits/sem_parameter_fit.py) | load_reference, run_point, score_table, main |
| [historical_fits/sem_parameter_refine.py](../scripts/historical_fits/sem_parameter_refine.py) | reference_preprocessing, run_point, scores, main |
| [historical_fits/network_states.py](../scripts/historical_fits/network_states.py) | dls_diameters, best_fit, sem_job, measure_job, run_sem, write_stl, run_cube, main |

### scripts/2_simulation/dynamic.py

| Bisherige Datei | Derzeitige Definitionen |
|---|---|
| [diffusion/dynamic_scan.py](../scripts/diffusion/dynamic_scan.py) | configs, one, load, main |

### scripts/3_evaluation/pores.py

| Bisherige Datei | Derzeitige Definitionen |
|---|---|
| [pores/sem_rod_pores3d.py](../scripts/pores/sem_rod_pores3d.py) | hypopy_values, main |
| [pores/threshold_rule_sensitivity.py](../scripts/pores/threshold_rule_sensitivity.py) | main |
| [pores/threshold_user_rule.py](../scripts/pores/threshold_user_rule.py) | d_vis, main |

### scripts/3_evaluation/summary.py

| Bisherige Datei | Derzeitige Definitionen |
|---|---|
| [analysis/sem_final_evaluation.py](../scripts/analysis/sem_final_evaluation.py) | load, figure, main |
| [analysis/sem_joint_summary.py](../scripts/analysis/sem_joint_summary.py) | crossings, main |
| [analysis/data_chapter_crops.py](../scripts/analysis/data_chapter_crops.py) | crop_hand_drawn, batch_image, locate, main |

### scripts/3_evaluation/figures.py

| Bisherige Datei | Derzeitige Definitionen |
|---|---|
| [figures/figures.py](../scripts/figures/figures.py) | load, col, fig_fit, fig_refine, _crop, _gray, fig_sem, matplotlib_cmap, _ref_row, fig_iou, pore_table, fig_pores, fig_diffusion, fig_ratio, fig_network, workbook, main |
| [figures/figures_cube.py](../scripts/figures/figures_cube.py) | cache, measured, calibration, _crop, fig_sem, fig_calibration, fig_lp, fig_pores, fig_diffusion, fig_network, main |
| [figures/figures_complete_run.py](../scripts/figures/figures_complete_run.py) | fig_sections, fig_pores, fig_msd, main |
| [figures/figures_cube_particles.py](../scripts/figures/figures_cube_particles.py) | user_amsden, density, main |
| [figures/figures_diffusion_chapter.py](../scripts/figures/figures_diffusion_chapter.py) | load, user_amsden, rebin, kr, scan_figure, final_figure, table, main |
| [figures/figures_apartment_dummy.py](../scripts/figures/figures_apartment_dummy.py) | load, floor, main |
| [figures/figures_data_chapter.py](../scripts/figures/figures_data_chapter.py) | sidecar, render3d, smooth_line, to_plot, clip_runs, sem_panel, img_panel, depth_colorbar, three_panels, colorbar_below, fig_hand, rods_in_window, crop_figure, fig_ladder, fig_expanded_crop, fig_expansion, fig_expansion_diffusion, fig_diameter, crop_runs, fig_expanded_crop_z, fig_expansion_z, main |

### scripts/3_evaluation/export_print.py

| Bisherige Datei | Derzeitige Definitionen |
|---|---|
| [printing/cube_print.py](../scripts/printing/cube_print.py) | main |
| [printing/cube_print_pores.py](../scripts/printing/cube_print_pores.py) | log, pieces_in_window, build, main |
| [printing/sem_print_model.py](../scripts/printing/sem_print_model.py) | log, label_mask, main, preview |

## 6. Entscheidungspunkte vor einer Umsetzung

- Werden die historischen Verdichtungsfits noch für Neuberechnung gebraucht oder genügt das Lesen ihrer vorhandenen Resultate?
- Wird die bislang unaufgerufene Tiefen-/Neigungsabbildung noch benötigt?
- Soll Konnektivität künftig regulär in die Netzwerktabelle aufgenommen werden?
- Sollen Zylindermodell, dynamisches Netzwerk und Apartment-Benchmark erhalten bleiben? Der Vorschlag erhält sie zunächst ausdrücklich.

Empfohlene Reihenfolge: zuerst alle heutigen Fähigkeiten in die 14 Startabläufe einordnen und reine Duplikate konsolidieren; fachliche Verfahren erst nach Entscheidung entfernen. So bleibt die Strukturverbesserung von einer Änderung der wissenschaftlichen Möglichkeiten getrennt.
