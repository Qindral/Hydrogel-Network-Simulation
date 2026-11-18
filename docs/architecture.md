# Architektur: Funktionscode nach Aufgabe

Aktueller Migrationsstand: Bibliothek unter src/hydrosim, stabile Importnamen hydrosim.*; 52 Workflows in 47 Startdateien. [Migrationsbericht und tatsächliche Validierung](migration_2026-11-15/report.md). Der nachfolgende fachliche Aufbau bleibt erhalten.

Aktuelle [Workflow-Architektur](../WORKFLOW_ARCHITECTURE.md).

Stand der Bibliotheksaufteilung: 2026-11-15. Grundlage: [Nutzerauftrag und Präzisierung](task_repository_cleanup.md).
Die Definitionen sind physisch verteilt; zusätzliche Weiterleitungs- oder Re-Export-Dateien
werden nicht verwendet.

## Rekonstruktion

| Aufgabe | Funktionscode |
|---|---|
| Eingabe / XY-Linien | recon/data.py, pipeline.py, centerlines.py |
| Initial Guess: Ausschnitt / Gesamtbild | recon/initial_guess.py / initial_guess_full.py |
| Rendern: Ausschnitt / Gesamtbild | recon/renderer.py / renderer_sparse.py |
| z placement: Ausschnitt / Gesamtbild | recon/optimize.py / z_placement.py |
| Gemeinsamer Ganzbild-Gerätezustand | recon/backend_full.py |
| Ausschnitt-Unsicherheit | recon/uncertainty.py |
| Tiefenskala | recon/scale.py |
| Struktur / Persistenz | recon/fibrils.py, fibres_iter.py |
| Orchestrierung / Post-Processing | recon/pipeline.py, interactive.py |

Der Vorwärtsrenderer berechnet ein Bild bei gegebenem Zustand. Die z-/Renderer-Anpassung
ruft diesen Renderer auf. Startwerte, Vorwärtsrechnung und Optimierung sind nun eigene
Implementierungen. FullFit und seine bedingten Hessian-Block-Auswertungen stehen zusammen
in z_placement.py; die Ausschnitt-Unsicherheitsverfahren sind in uncertainty.py.

backend_full.py enthält die vorhandene Geräte-/Datentypauswahl und Tensor-Konstruktion.
Insbesondere bleibt die von CPU-Kachelprozessen gesetzte Gerätewahl gemeinsam wirksam;
sie wird nicht in mehreren getrennten Modulen als unabhängiger Default kopiert.

## Weitere Bereiche

| Aufgabe | Code |
|---|---|
| Netzwerkerzeugung | network.py, apartment.py |
| Expansion | expand.py |
| Distanzfeld / periodische 3D-Poren | field.py, geometry.py |
| Endliche SEM-Schichtporen | recon/pores3d.py |
| 2D-HyPoPy / geometrische Querschnitte | hypopy_bridge.py, segmentation.py |
| Brownian Dynamics / bewegliche Netze | diffusion.py, dynamic.py |
| SPT / MSD | spt.py |
| Amsden, Exponentenfit, Messstatistik, Normalisierung | transport_analysis.py |
| Druck / Stil | printmodel.py, plotting.py |

cross_sections wurde mit unverändertem Funktionscode aus cube_complete_run.py in die
HyPoPy-Brücke verschoben. Die acht gemeinsamen Transport-/Statistikfunktionen und ihre
beiden Fit-Konstanten stehen nun in transport_analysis.py statt im ausführbaren
amsden_fit.py. Rechenläufe importieren diese Definitionen direkt.

2D-HyPoPy, periodische 3D-Local-Thickness und endliche SEM-Schichtporen behalten ihre
unterschiedlichen Randbedingungen. Modellvarianten werden durch die Strukturänderung
nicht automatisch zusammengelegt oder neu ausgewählt.

## Integrität und bestehende fachliche Punkte

- 30 vorhandene Definitionen/Konstanten wurden verlagert; keine Formeln, Defaults oder
  numerischen Bedingungen angepasst.
- Eine vor/während der Verlagerung erstellte Quellcodeprüfung vergleicht 1.320 ausführbare
  Blöcke. Ausschließlich dokumentierte Modulverweise, Importe und Docstrings werden
  normalisiert. Die bisherigen Validierungsfunktionen gehören zum Vergleich.
- Tests prüfen zusätzlich die tatsächlichen Definitionsorte, die sechs Hauptpipeline-Schritte,
  die realen Skriptimplementierungen und den geteilten CPU/GPU-Kontext.
- Rod/Crop-, Scene- und Netzwerk-Datenklassen bleiben an ihren bisherigen Orten. Die
  vorhandenen Skripte speichern ihre Fit-Zustände weiterhin als Dictionaries/Arrays.
- Alte Importstellen werden auf die neuen tatsächlichen Modulorte angepasst; eine künstliche
  Kompatibilitätsschicht wird nicht ergänzt.
- Ergebnisordner und wissenschaftliche Caches werden weder verschoben noch gelöscht.
- Die spätere Renderer-Eichung ist weiterhin nicht automatisch in die Serienpipeline
  übernommen. network_statistics_20mg.json wird im alten Hauptlauf nicht selbst erzeugt.

[Skriptführer](../scripts/README.md) · [Funktionsindex](function_index.md) ·
[Rekonstruktion](../src/hydrosim/recon/README.md)

Prüfstand 2026-11-15: vollständige Suite **58 bestanden**, keine übersprungenen Tests, 11 bestehende Warnungen, 307,42 s. Alle 52 Skriptimplementierungen importiert; Quellcodevergleich, CPU-Backend-Test, Syntax und lokale Dokumentationslinks bestanden.
