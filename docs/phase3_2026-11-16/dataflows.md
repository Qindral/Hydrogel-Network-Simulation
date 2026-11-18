# Datenflüsse und relevante Ausführungsverträge

Stand 16.11.2026. Diese Übersicht ergänzt den AST-Importgraph um explizite Dateiübergaben. Eine Importkante verlangt keinen vorherigen vollständigen Hauptlauf; eine benötigte Cache-/Ergebnisdatei kann dagegen auch ohne Python-Import eine echte Workflowabhängigkeit erzeugen. Die Existenz/inhaltliche Gültigkeit der externen Cache-Dateien wurde nicht behauptet.

| Verbraucher | Benötigte Eingabe / Quelle | Erzeuger / Status |
|---|---|---|
| `sem_rod_full_image.iteration1` | `RECON_OUT/cache/final_<RECON_FULL_LAW>.pkl`, `uncertainty_<law>.pkl`, `noise.pkl` | Historische Kalibrierung von 2026-10-12. Der heute als erster Pipelineschritt ausgeführte Kalibrierer schreibt stattdessen `RECON_ITER1_OUT` (Seg2). Diese Trennung ist in config.py ausdrücklich beabsichtigt; kein automatischer Wechsel auf Seg2. |
| `sem_rod_full_recalibration` | Ganzbild-Caches aus `RECON_FULL_OUT/cache` und Helfer von `sem_rod_full_image` | `sem_rod_full_image`; eigene neue Resultate unter `RECON_FULL_RECAL_DIR`. |
| `sem_rod_batch` | TIFF-Dateien direkt unter `RECON_BATCH_IN` | Externe Messdaten, read-only. Pro Bild eigener spawn-Prozess; Ergebnisse unter `RECON_BATCH_OUT/<Bild>`. |
| `sem_rod_pores3d` | Rekonstruierte Linien/Refit-Caches und `REFERENCE_RUN/Zusammenfassung_unthresholded.csv` | Batch-Rekonstruktion plus externe HyPoPy-Referenz; ergänzt `RECON_BATCH_OUT/pores3d.json`. |
| `sem_final_evaluation`, `cube_calibration`, `threshold_user_rule`, `expansion_network`, `figures_cube` | `RECON_BATCH_OUT/network_statistics_20mg.json` | Bestehende externe/zuvor erzeugte Statistikdatei erforderlich. Der aktuelle Batch-main ruft nur `report_batch.write` auf; dieser schreibt die Übersicht, erzeugt aber diese Datei nicht. `report_batch.network_statistics` ist als Berechnungsfunktion vorhanden. Keine neue Bildauswahl oder Exportregel festgelegt. |
| `sem_joint_bse_se` | BSE-/SE-Bildpaare und BSE-Batch-Caches | Paarliste/Crop aus config; Resultate `joint_summary.json` und `joint_result.pkl` unter `RECON_JOINT_OUT/<Paar>[_crop]`. |
| `sem_joint_summary` | Gespeicherte Joint-Ergebnisse und Kreuzungen | Führt selbst erneut `scale.fit` auf gepoolten Kreuzungen aus. Deshalb kein reiner Renderergebnis-Leser ohne wissenschaftliche Berechnung. |
| `sem_fibres_iterative` | Ganzbild-Joint-Ergebnis des festgelegten Paars und BSE-Batch-Caches | `sem_joint_bse_se` / Batch; Varianten `literal` und `tails`, Reservoir/Resume-Regeln erhalten. |
| `sem_fibres_convergence` | `fibres.pkl` und `checkpoint.pkl` der gewählten Iteration/Variante | Iterative Rekonstruktion; führt zusätzliche Optimierungsblöcke aus und schreibt `convergence.json`. |
| `sem_print_model` | Gespeicherte iterative Fibrillen, gemessenes Bild und Schriftdatei | Iterativer Workflow plus externe Eingaben; STL/PNG/JSON unter `OUTPUT_ROOT/print_sem_<Bild>`. |
| `cube_complete_run`, `amsden_fit`, mehrere Figuren | Parametrisierte Netzwerk-/Geometrie-/Diffusions-/SEM-Caches | `cube_measured` / jeweilige Rechner; `CUBE_STATE` ist aktuell `measured_20mg_D105`, nicht automatisch der historische D60-Stand. |
| `cube_uncertainty` | Kalibrierte Parameter plus `UNC_SEEDS`, `UNC_PHI`, `UNC_LP_NM`, eigene `CACHE_DIR/unc_*.pkl` | Baut fehlende Netzwerke selbst und berechnet Geometrie/BD; kein notwendiger kompletter `cube_measured`-Vorlauf. |
| `cube_particles` und aufrufende Expansions-/Durchmesserläufe | Parameterdictionary, optional übergebenes Netzwerk; externe DLS-/SPT-Referenzen | `cube_particles.run(cfg, out, net)` ist wiederverwendbarer Rechenablauf. Default-main verwendet aktuell `SIM_CUBE_NAME=chapter_d10`. Übergebene Netzwerk-/Boxformen und Zielverzeichnisse gehören zum Vertrag. |
| `expansion_z` | Rekonstruierte Slabs und Cube-Geometrie/Graph-Helfer | Gemeinsame Vorbereitung aus `expansion_network`, eigene z-only-Geometrie und Ausgaben. |
| `expansion_diffusion.main` | `OUTPUT_ROOT/expansion/cube_networks/<Variante>_lam*.pkl` | Isotrope Expansion; `on_grid` passt den Boxrand wie bisher ans Gitter an. |
| `expansion_diffusion.run_z` | `OUTPUT_ROOT/expansion/z/cube_networks/z_lam*.pkl` | z-Expansion; eigene Boxkanten und Ausgaben `expansion/z/diffusion`. Gleiche Grundroutine bedeutet keine austauschbaren Geometrieannahmen. |
| `diffusion_match_loc` | Netzwerke bestimmter Punkte des Diffusionsfits und gemessener Lokalisierungsfehler | Importiert `OUT`, `groups`, `water_runs` aus `diffusion_match`; eigener lokalisierungsbezogener Ergebniszweig. |
| `figures_cube_particles`, `figures_diffusion_chapter`, `figures_data_chapter` | Gespeicherte Particle-/Kapitel-/Expansionsresultate | Consumer der jeweiligen Ergebnisse; Kapiteldatei mischt Rekonstruktions-, Netzwerk- und Diffusionsabbildungen und sollte später auf Funktionsebene betrachtet werden. |
| `apartment_dummy` / zugehörige Figuren | Separate Geometrie-/Partikelparameter in cm/m und Apartment-Caches | Eigenständiger Benchmark; nicht mit nm-Hydrogelparametern zusammenlegen. |
| Historische Fits und `figures.py` | Referenzcache, Verdichtungs-/Verfeinerungssweeps und historische Netzwerkzustände | Historische wissenschaftliche Variante weiterhin ausführbar; keine Löschentscheidung aus fehlenden Aufrufen ableiten. |

## Konfiguration und Zustände, die bei einer Konsolidierung erhalten bleiben müssen

- Keine vorhandene CLI: Startskripte laufen aus der Datei; die zwei bisherigen zusätzlichen Varianten werden über `HYDROSIM_THRESHOLD_WORKFLOW` und `HYDROSIM_EXPANSION_WORKFLOW` ausgewählt. Ungesetzte Variablen wählen `user_rule` bzw. `isotropic`. Das Beispiel ist kein wissenschaftlicher Studienworkflow.
- Bildbezogene Pixelparameter werden durch `pipeline.set_pixel_size` am globalen Config-Modul geändert. Der Batch verwendet deshalb weiterhin pro Bild einen eigenen Prozess. Ein Zusammenführen der mains mit Aufrufen im selben Prozess wäre nicht allein eine Dateiumbenennung.
- `backend_full.DEVICE` ist gemeinsam für Startwerte, Sparse-Renderer und Ganzbildfit. Crop-Renderer und Ganzbild-Backend haben bewusst verschiedene Gerätekonventionen.
- `OUT`, `CACHE`, `SRC`, `LOG`, Warnungsfilter, stdout-Konfiguration und Thread-Umgebungswerte binden teilweise schon beim Import Zustand. Dateien mit denselben Namen für diese Globals dürfen nicht einfach aneinanderkopiert werden.
- Die Datenanalyse und HyPoPy werden teilweise dynamisch über lokale Nachbar-Repositories importiert. Der AST-Graph löst diese externen Laufzeitaufrufe nicht vollständig auf.
- `RECON_FULL_LAW=lin` und die später akzeptierte Renderer-Eichung `RECON_RENDERER_LAW=exp` sind gegenwärtig verschiedene Profile; die Serienpipeline verwendet weiterhin `RECON_FULL_LAW`. Eine Workflowbereinigung wählt kein anderes Modell.
- Plot-/Zusammenfassungsskripte schreiben Figuren und Tabellen aus Caches. Einige Zusammenfassungen wie `sem_joint_summary` haben zusätzlich explizite wissenschaftliche Fits; diese Rechenanteile müssen bei einer späteren Trennung sichtbar bleiben.

Belege: Quellzeilen im [AST-Inventar](workflow_inventory.md) und lokale Bindungen in [path_bindings.md](path_bindings.md); die sechs tatsächlichen Subprozessschritte stehen in [dependencies.md](dependencies.md).
