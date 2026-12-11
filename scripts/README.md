# Skripte nach Aufgabe

Alle Dateien in den folgenden Fachordnern enthalten ihre tatsächliche Implementierung.
Die alten nummerierten Ordner und ihre Weiterleitungsdateien sind entfernt.

~~~powershell
.venv\Scripts\python.exe scripts/reconstruction/run_pipeline.py
~~~

| Ordner | Aufgabe |
|---|---|
| [reconstruction](reconstruction/README.md) | Initial Guess, Renderer-Eichung, z placement, Batch und GUI |
| [validation](validation/README.md) | Positions-/Linienchecks, Rendererübertragung, synthetische Prüfung |
| [networks](networks/README.md) | Erzeugung, Kalibrierung und kombinierte Cube-Läufe |
| [expansion](expansion/README.md) | Isotrope/z-Expansion und zugehörige Transportläufe |
| [diffusion](diffusion/README.md) | Brownian Dynamics, SPT, Amsden und Parameterabgleich |
| [pores](pores/README.md) | SEM-Schichtporen und HyPoPy-Schwellenanalysen |
| [analysis](analysis/README.md) | Zusammenfassungen, Datenkapitel, berechnender Durchmesservergleich |
| [figures](figures/README.md) | Abbildungen und Tabellen aus vorhandenen Caches |
| [printing](printing/README.md) | Druckmodelle und STL |
| [historical_fits](historical_fits/README.md) | Bisherige Verdichtungsfits für die Reproduzierbarkeit |

Parameter und Ergebnispfade stehen in hydrosim/config.py. Drei Berichtsdateien bieten --mode-Profile; übrige Aufrufe bleiben erhalten. [Aufrufmatrix](../WORKFLOW_MIGRATION_MATRIX.md).
[Katalog](../docs/script_catalog.md) · [Funktionscode](../src/hydrosim/README.md)

## SEM-Hauptlauf

Die bisherigen sechs Schritte bleiben erhalten:

1. reconstruction/sem_rod_calibration_iter1.py – Ausschnitt-Eichung.
2. reconstruction/sem_rod_full_image.py – Gesamtbild 013.
3. reconstruction/sem_rod_full_recalibration.py – Nachkalibrierung und Struktur.
4. reconstruction/sem_rod_batch.py – Bildserie.
5. pores/sem_rod_pores3d.py – sichtbare SEM-Schicht, 3D-Poren.
6. reconstruction/report.py --mode final – vorhandene Abschlussauswertung.

Die Abschlussauswertung benötigt weiterhin network_statistics_20mg.json; dessen automatische
Erzeugung ist eine bestehende Reproduktionslücke. report_batch.network_statistics liefert ein
Dictionary und verlangt eine explizite Bildauswahl sowie das Speichern des Ergebnisses.
Der zuletzt akzeptierte Renderer wird nicht durch die Ordnerbereinigung in die Serie übernommen.

## Weitere Abläufe

- Netzwerk: networks/cube_calibration.py → networks/cube_measured.py.
- Partikelstudie: diffusion/cube_particles.py → figures/transport_report.py --mode particles.
- Expansion: expansion/expansion_network.py → expansion/expansion_diffusion.py.
- z-Expansion: expansion/expansion_z.py → expansion/expansion_diffusion.py (Variante z).
- Datenkapitel: analysis/data_chapter_crops.py, benötigte Expansion-/Durchmesserläufe → figures/figures_data_chapter.py.
- Durchmesservergleich: analysis/diameter_comparison.py berechnet Geometrie/Poren/Transport.
- BSE/SE: printing/sem_joint_bse_se.py → reconstruction/report.py --mode joint; → printing/sem_fibres_iterative.py → printing/sem_print_model.py (Druckmodell).
- Detailauswertung (2026-11-20): analysis/data_chapter_crops.py → analysis/sem_crops_resolution.py (Example 3D, Ladder-Zoom, Auflösungsserie).
- Diffusion durch 013 (2026-11-20): expansion/expansion_network.py (Cache, optional) → diffusion/sem013_expanded_diffusion.py.
- Rod-Renderer-Vereinfachung auf 013 (2026-11-24; seit 2026-11-25 ganzes Bild, automatische Fibrillen, GPU): reconstruction/rod_renderer_simplification.py (Phasen A–C), reconstruction/rod_renderer_compare.py (Vergleich zweier Läufe). — ausgemustert 2026-12-10, jetzt in obsolete/scripts/reconstruction/

Kombinierte Reproduktionsläufe behalten ihre bisherigen Schritte. Importierte Helfer verwenden
explizite Paketpfade; ihr Import bedeutet nicht, dass ihr gesamter Hauptlauf vorher ausgeführt werden muss.

~~~powershell
.venv\Scripts\python.exe -m pytest tests -s
~~~

## Gemeinsame Funktionsimplementierungen

Startwerte: hydrosim/recon/initial_guess.py und initial_guess_full.py.
Vorwärtsrenderer: renderer.py und renderer_sparse.py.
Tiefenfit: optimize.py (Ausschnitte) und z_placement.py (Gesamtbild).
Ausschnitt-Unsicherheit: uncertainty.py.
Amsden/Exponentenfit und Messstatistik: hydrosim/transport_analysis.py.
Geometrische Querschnitte mit HyPoPy: hydrosim/hypopy_bridge.py.
Die dortigen Funktionen wurden aus den bisherigen Implementierungen übernommen; sie sind keine Weiterleitungen.

## Kontrollierte Migration

Vor Dateiaufrufen das Package installieren: `.venv\Scripts\python.exe -m pip install --no-deps --no-build-isolation -e .`.
Die Bibliothek liegt in `src/hydrosim`; Importnamen bleiben `hydrosim.*`.

52 ursprüngliche Workflows bleiben in 47 Startdateien erhalten: [vollständige Zuordnung](../docs/migration_2026-11-15/migration_ledger.md).

~~~powershell
$env:HYDROSIM_THRESHOLD_WORKFLOW = "sensitivity"
.venv\Scripts\python.exe scripts/pores/threshold_user_rule.py
Remove-Item Env:HYDROSIM_THRESHOLD_WORKFLOW

$env:HYDROSIM_EXPANSION_WORKFLOW = "z"
.venv\Scripts\python.exe scripts/expansion/expansion_diffusion.py
Remove-Item Env:HYDROSIM_EXPANSION_WORKFLOW
~~~

Ohne Variable läuft die bisherige Standardvariante `user_rule` bzw. `isotropic`. Die Selektoren sind unabhängig; keine zusätzlichen Konsolenargumente. `run_sensitivity()` und `run_z()` enthalten die tatsächlichen ursprünglichen Implementierungen und rufen keine entfernten Skripte auf.

## Konsolidierte Berichte

- reconstruction/report.py --mode final / joint
- figures/network_report.py --mode calibrated / complete
- figures/transport_report.py --mode particles / chapter

Bisherige Konfigurationen und Ausgabeprofile bleiben erhalten. [Validierungsgrenzen](../WORKFLOW_REGRESSION_REPORT.md).
