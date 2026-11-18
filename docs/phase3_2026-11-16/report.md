> Historischer Stand vor der Workflow-Konsolidierung. Aktuelle [Architektur](../../WORKFLOW_ARCHITECTURE.md) und [Regressionen](../../WORKFLOW_REGRESSION_REPORT.md).

# Phase 3 – Bestandsaufnahme des tatsächlichen Workflowstands

Stand: 16.11.2026. Bearbeitet ist der vollständig übermittelte Abschnitt 1 des Auftrags: bestehende Architektur/Migration prüfen und aktuelle Skripte, Einstiegspunkte, Aufrufabhängigkeiten, Parameter sowie Ausgabeformate/-verzeichnisse erfassen. Es wurden keine Quellcodedateien, numerischen Parameter, Modelle, Tests oder bisherigen Referenz-Fixtures verändert. Eine weitere Workflowkonsolidierung ist hier noch nicht umgesetzt.

## Ergebnis

- **113 aktuelle Python-Dateien** per Python-AST eingelesen.
- **50 ausführbare Studien-/Analyse-/Figur-/Druckskripte**, verteilt auf zehn Fachordner.
- **52 Workflowvarianten**, da zwei Dateien jeweils zwei ausdrücklich auswählbare Funktionen enthalten.
- Zusätzlich **ein eigenständiges Beispielskript** unter examples; es gehört nicht zur Bilanz der 52 wissenschaftlichen Workflows.
- Alle 52 alten Workfloweinträge aus der bestehenden JSON-Migrationsbilanz stimmen bijektiv mit tatsächlichen Datei-/Funktionspaaren der heutigen Startblöcke überein. Keine fehlenden oder doppelt zugeordneten Workflowziele.
- 340 Funktions-/Klassendefinitionen einschließlich lokaler Definitionen in den Startskripten erfasst; 351 globale Config-Deklarationen, 385 lokale/globale Pfadbindungen und 47 Bibliotheksmodule mit zusätzlicher I/O-/Parameter-Evidenz dokumentiert.

## Ergebnisdateien

| Datei | Inhalt |
|---|---|
| [workflow_overview.md](workflow_overview.md) | Kompakte Liste aller Startdateien, Einstiege, Konfigurations-/Ergebniswurzeln und Formatsignale |
| [workflow_inventory.md](workflow_inventory.md) | Je ausführbarer Datei: Zweck laut Docstring, echter Startblock, alle Definitionen/Signaturen, direkte Config-Parameter, globale Bindungen, I/O-Fundstellen, Seiteneffekte |
| [workflow_inventory.json](workflow_inventory.json) | Strukturierte vollständige AST-Belege einschließlich alter Zuordnungen, direkter Call-/Importauflösung, Bibliotheks-I/O, Config-Ausdrücken, Varianten und Quellhashes |
| [dependencies.md](dependencies.md) | Tatsächliche sechs Subprozessschritte des SEM-Hauptlaufs; explizite Skriptimport-/Aufrufkanten und Callbackkandidaten |
| [dataflows.md](dataflows.md) | Manuell am Code geprüfte Produzenten-/Konsumentenbeziehungen sowie Prozess-, Backend- und Modellprofilverträge |
| [path_bindings.md](path_bindings.md) | Lokale Dateinamen/-templates und Ergebnisverzeichnisse, die eine reine Suche nach globalem OUT übersieht |
| [source_sha256.json](source_sha256.json) | Referenzhashes aller 113 heutigen Python-Dateien für nachfolgende Konsolidierungsschritte |

Formate sind differenziert erfasst: konkrete Read-/Write-Ausdrücke, lokale Pfadbindings, Datei-/Suffixsignale im übrigen Code/Docstring und delegierte Bibliotheksausgaben. Ein Dateiname im Docstring ist kein Nachweis, dass er in jeder Variante geschrieben wird. Parametrisierte JSON-/PKL-/NPZ-/TIFF-/STL-/Excel-/Figurdateien werden deshalb mit ihrem Ausdruck und Quellkontext geführt, nicht durch erfundene feste Dateinamen ersetzt.

## Tatsächlich vorhandene Dokumentation

Die angefragten Dateien REFACTORING_REPORT.md, TARGET_ARCHITECTURE.md und MIGRATION_PLAN.md existieren unter diesen Namen nicht. Entsprechende Inhalte sind vorhanden und wurden berücksichtigt:

- Migrationsbericht: [docs/migration_2026-11-15/report.md](../migration_2026-11-15/report.md).
- Bestehende Zuordnung: [migration_ledger.md](../migration_2026-11-15/migration_ledger.md) und [migration_ledger.json](../migration_2026-11-15/migration_ledger.json).
- Ist-Architektur: [docs/architecture.md](../architecture.md).
- Zielentwurf: [proposal_application_layout.md](../proposal_application_layout.md); der frühere Vorschlag proposal_three_script_folders.md ist fachlich dadurch ersetzt, nicht der aktuelle Ist-Zustand.
- Audit/Funktionsinventar: docs/audit_2026-11-15/report.md und inventory.json sowie die aktuellen docs/function_index.md und docs/script_catalog.md.
- Installation/Prüfungen: pyproject.toml, tests/test_architecture.py, tests/test_packaging.py, tests/test_validation.py, tests/layout_support.py und beide vorhandenen Referenz-Fixtures.

Die vorhandene Architekturdatei enthält weiter unten noch einen historischen Prüfstand mit 58 Tests/52 Skriptdateien. Der aktuelle Bestand ist **63 Testfälle / 50 Startdateien / 52 Varianten**; die historische Passage ist kein heutiger Testnachweis. Die beiden damaligen Zusammenführungen und die spätere src-Verlagerung sind anhand des Codes und der Migrationsbilanz berücksichtigt. Es wurden keine zusätzlichen gleichartigen Berichtsschichten unter den fehlenden Dateinamen angelegt.

## Bestätigte Ausführungsverträge

1. Standardstart ist weiterhin der Dateiaufruf ohne CLI-Argumente. pyproject.toml enthält keine project.scripts-Konsoleinstiege.
2. threshold_user_rule.py wählt über HYDROSIM_THRESHOLD_WORKFLOW zwischen user_rule→main und sensitivity→run_sensitivity; Standard bei fehlender Variable ist user_rule.
3. expansion_diffusion.py wählt über HYDROSIM_EXPANSION_WORKFLOW zwischen isotropic→main und z→run_z; Standard ist isotropic. Die z-Ausgaben behalten ihre eigene SRC_Z-/OUT_Z-Wurzel.
4. run_pipeline.main startet sechs Prozesse in vorhandener Reihenfolge: Ausschnitt-Eichung → Ganzbild → Nachkalibrierung → Batch → SEM-Schichtporen → Abschlussauswertung. Die Prozessgrenzen sind Teil des bisherigen Verhaltens.
5. Der Batch startet pro Bild einen eigenen spawn-Prozess. Rekonstruktionshelfer ändern bildbezogene Config-Attribute; ein bloßes Zusammenlegen von main-Aufrufen im selben Prozess wäre deshalb keine nachgewiesen verhaltensgleiche Migration.
6. Die Kalibrierung schreibt heute RECON_ITER1_OUT (korrigierte Seg2-Daten); Ganzbild.iteration1 liest ausdrücklich weiterhin RECON_OUT (historischer Lauf). Die Trennung ist in config.py kommentiert. Die sichtbare Pipelinefolge bedeutet nicht, dass der aktuelle erste Schritt automatisch genau den Cache des zweiten Schritts erzeugt. Keine automatische Umstellung vorgenommen.
7. network_statistics_20mg.json wird von mehreren Workflows gelesen, aber vom aktuellen Batch-main und dessen report_batch.write nicht automatisch erzeugt. Eine Berechnungsfunktion network_statistics existiert; Bildauswahl und Speicherung dürfen bei einer Konsolidierung nicht stillschweigend erfunden werden.
8. sem_joint_summary führt zusätzlich scale.fit auf gepoolten Kreuzungen aus; sem_fibres_convergence führt zusätzliche Optimierungsblöcke aus. Der Name Summary/Convergence allein macht diese Läufe nicht zu reinen Figur-/Cachelesern.
9. Aktive globale Vorgaben enthalten CUBE_STATE=measured_20mg_D105 und SIM_CUBE_NAME=chapter_d10. Historische D60-Beispiele aus der Dokumentation sind kein aktueller Default. Der Serienrenderer verwendet weiterhin RECON_FULL_LAW=lin, nicht automatisch die separat akzeptierten RECON_RENDERER_*-Werte mit exp.
10. Historische Verdichtungsfits, Joint-/iterative Varianten, Zylindermodell, Printfälle und Apartment-Benchmark bleiben eigenständig sichtbar. Apartment verwendet andere Einheiten; unterschiedliche Porenrandbedingungen und verschiedene Fitziele werden nicht als Redundanzen gewertet.

## Tests und Referenz-Fixtures

Die vollständige Suite wurde heute tatsächlich ausgeführt: **63 bestanden, 11 Warnungen, keine übersprungenen Tests, 297,48 s**. Logs/XML liegen unter dem vorgeschriebenen externen OUTPUT_ROOT im Ordner workflow_inventory_20261116 (baseline_tests.log / baseline_tests.xml). Kein Produktionslauf wurde gestartet und kein historischer Ergebnisbestand neu berechnet. Ein grüner Known-answer-/Strukturtestlauf ist kein Nachweis aller historischen End-to-end-Ergebnisse.

Die aktuelle function_layout-Fixture umfasst **98 Quellpfade und 1.316 ausführbare Anweisungsblöcke**, 30 dokumentierte Definitionsverlagerungen und die Umbenennung sparse→renderer_sparse. Dies ist der heutige Fixturestand; ältere Angaben von 1.320 beziehen sich auf einen früheren Stand. migration_contracts.json enthält vier ausdrücklich geprüfte Funktionsverträge der zwei bisherigen Konsolidierungen.

Wichtig für die nachfolgende Umsetzung: Architekturtests fixieren derzeit 50 physische Startdateien, während die Migrationsabdeckung 52 Varianten erwartet. Die 50 ist eine Layoutassertion, keine wissenschaftliche Zielgröße. Bei einer späteren tatsächlichen Konsolidierung müssen diese Strukturverträge nachvollziehbar angepasst werden; numerische Sollwerte und historische Zuordnungen bleiben erhalten. In dieser Bestandsaufnahme wurde kein Vertrag umgeschrieben.

## Methodische Grenzen und noch nicht ausgeführte Schritte

Der Import-/Callgraph bindet explizite Namen unter Beachtung von Funktionsimports auf. Er ist kein vollständiger Laufzeitgraph: dynamische Imports, getattr, Methoden auf erzeugten Objekten, Registrierungen und Aufrufe aus externen Repositories können fehlen. I/O-Ausdrücke können nur in nicht gewählten Zweigen vorkommen. Es wurde keine globale Nichtbenutzung oder Löschbarkeit aus fehlenden Kanten abgeleitet. Im expliziten Skriptgraph ist keine mehrgliedrige gegenseitige Komponente gefunden; das beweist keine globale Zyklusfreiheit.

Configlisten pro Skript zeigen direkte Referenzen einschließlich Helfern. Die vollständigen Config-Deklarationen und Bibliotheksbelege sind zusätzlich im JSON enthalten; nicht vollständig auflösbare transitive Defaults bleiben ausdrücklich ungeklärt. Literal auflösbare aktuelle Pfade werden angezeigt; externe Datei-/Cacheexistenz und deren Provenienz wurden nicht vorausgesetzt.

Der übermittelte Text endet nach Abschnitt 1. Die darüber hinausgehende Zielbeschreibung zur kleinen Zahl konfigurierbarer Workflows ist festgehalten; eine neue Zielarchitektur, Implementierung oder weitere Zusammenlegung wird in dieser Bestandsaufnahme nicht als erledigt ausgegeben. Die Orientierung 12–15 bleibt nach Nutzerauftrag nachrangig gegenüber wissenschaftlicher Funktionalität. Für weitere Schritte sind insbesondere die dokumentierten Legacy-Cache-/Rendererprofile, Prozessgrenzen und tatsächlichen Artefaktübergaben beizubehalten.
