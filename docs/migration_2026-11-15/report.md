> Historischer Stand vor der Workflow-Konsolidierung. Aktuelle [Architektur](../../WORKFLOW_ARCHITECTURE.md) und [Regressionen](../../WORKFLOW_REGRESSION_REPORT.md).

# Kontrollierte Repository-Migration – 15.11.2026

## Ergebnis und Grenze dieses Durchgangs

Package-Metadaten und editable Installation sind hergestellt; die Bibliothek liegt unter src/hydrosim bei unveränderten Importnamen hydrosim.*. Zwei Workflowpaare wurden tatsächlich zusammengeführt, anschließend eine identische Ergebnisprojektion in derselben Datei geteilt. **Alle 113 ursprünglichen Python-Dateien sind zugeordnet; alle 52 bisherigen Workflows bleiben in 50 Startdateien erreichbar.** Es gibt keine Weiterleitungsskripte oder neuen numerischen Hilfsmodule.

Der frühere Gesamtentwurf 52→15 Startdateien ist **nicht vollständig umgesetzt**. Dieser Durchgang umfasst zwei überprüfte Konsolidierungen; weitere, stärker gekoppelte Zusammenführungen bleiben offen. Sie sind nicht als erledigt markiert und keine fachliche Variante wurde zur Erreichung einer Dateizahl entfernt. Insbesondere sind historische Fits, Cylinder-Vergleich, Joint-/iterative Rekonstruktion und Apartment erhalten.

[Bilanz jeder ursprünglichen Python-Datei](migration_ledger.md) · [maschinelle Bilanz](migration_ledger.json) · [Referenzhashes](reference_manifest.json).

## 1. Gesicherter Referenzzustand

Referenz ist ausdrücklich das bereits umfangreich geänderte Arbeitsverzeichnis zu Beginn dieses Auftrags, nicht Git HEAD. Keine fremden Änderungen zurückgesetzt, kein Commit erzeugt. 154 eigene Dateien einschließlich 113 Python-Dateien wurden in reference.zip mit SHA-256-Manifest gesichert; .git, .venv und Laufzeitcaches ausgeschlossen. Git-Status, HEAD und pip freeze wurden daneben aufgezeichnet.

Ablage aller Sicherungen, Testlogs und Artefakte: der in [reference_location.txt](reference_location.txt) angegebene Ordner repository_migration_20261115 unter dem vorgeschriebenen externen OUTPUT_ROOT. Die wissenschaftlichen Ergebnisordner und vorhandenen Caches wurden nicht migriert, gelöscht oder neu berechnet.

Referenzsuite tatsächlich ausgeführt: **58 passed, 11 warnings, 323,77 s**. Der normale Prozessstart scheiterte an Zugriff verweigert; die freigegebene erweiterte Ausführungsumgebung funktionierte. Anders als im vorherigen Audit sind dies tatsächlich gelaufene Tests.

## 2. Installation und Metadaten – eigener Schritt

Betroffen: pyproject.toml, requirements.txt, .gitignore, später MANIFEST.in, README.md und .github/workflows/package.yml. Keine wissenschaftlichen Funktionen geändert.

- Neuer Buildvertrag: setuptools.build_meta mit setuptools 78.1.0; Entwicklungskennung 0.1.0.dev0. Keine Release-Veröffentlichung und keine eigenmächtige Lizenzwahl.
- Direkte Basispakete aus dem vorhandenen gepinnten Bestand; Rekonstruktion, CUDA, GUI, SPT und Tests als ausdrücklich benannte Extras. torch 2.11.0 und roifile 2026.9.22 ergänzen die zuvor unvollständige Installationsliste. Die Referenzumgebung verwendet torch 2.11.0+cu128; der GPU-Index muss bei Neuinstallation bewusst passend gewählt werden.
- Tatsächlich zweimal erfolgreich: .venv/Scripts/python.exe -m pip install --no-deps --no-build-isolation -e . – zuerst vor, dann nach dem src-Umzug. Bestehende numerische Abhängigkeiten nicht aktualisiert. pip check: No broken requirements found.
- Aufruf der Skripte weiterhin aus der Datei ohne Konsolenargumente; vorab Package installieren. Das bestehende Einfügen des Checkout-Roots über parents[2] bleibt für Skriptimporte erhalten.

Nicht überprüft: vollständige frische Auflösung aller Dependencies/Extras, andere Python-Versionen, Betriebssysteme oder CUDA-Versionen. requires-python erlaubt ab 3.12; lokal wurde ausschließlich Python 3.12.10 geprüft. Die CI-Konfiguration ist erstellt, aber nicht auf GitHub ausgeführt.

## 3. Bibliotheksumzug – eigener Schritt

Alt: hydrosim/<Datei>.py → neu: src/hydrosim/<Datei>.py. Alle Definitionen, Signaturen, physikalischen Parameter, Formeln, Optimierungsverfahren und Defaultwerte bleiben erhalten. **Sämtliche Bibliotheks-Python-Dateien außer config.py sind bytegleich** zum Referenzstand; tests/test_packaging.py prüft das dauerhaft gegen das ursprüngliche Manifest. Importnamen und Datenklassenidentitäten bleiben hydrosim.*, nicht src.hydrosim.*.

Einzige Codeausnahme: config.REPO_ROOT wird nach der zusätzlichen src-Verzeichnisebene mit parents[2] statt parents[1] berechnet. Eine explizite HYDROSIM_REPO_ROOT-Umgebungsvariable erlaubt denselben Konfigurations-Checkout bei Wheel-Installation. Dies betrifft ausschließlich Infrastrukturpfade; keine Ersatzwerte für physikalische Parameter. [Exakte Ausnahme und Statementhashes](src_path_exception.json). Der AST des gesamten übrigen config.py ist gegen den alten Stand eingefroren: [Konfigurationsvertrag](config_science_ast.json).

Abhängigkeiten: Bibliotheksimporte unverändert. tests/layout_support.module_name entfernt beim physischen Pfad die src-Präfixebene; tests/test_architecture sucht hydrosim-Module unter src. Quellenpfade in tests/fixtures/function_layout.json wurden umgestellt, aber dessen wissenschaftliche Sollwerte nicht pauschal neu erzeugt. Für REPO_ROOT ist genau ein alter Statementhash durch den dokumentierten Infrastrukturhash ersetzt.

Tatsächlich ausgeführte Validierung nach diesem Schritt: **6 Architekturtests bestanden**, anschließend vollständige Suite **58 passed, 11 warnings, 314,76 s**. Logs src_tests.log und src_tests.xml liegen extern.

## 4. Paketimporte, Serialisierung und Workflows

Vor dem Umzug wurden synthetische Network, Rod, Crop und Scene gespeichert. Danach konnten diese alten Pickle-Bytes geladen werden; die qualifizierten Typnamen blieben hydrosim.network.Network, hydrosim.recon.data.Rod, hydrosim.recon.data.Crop und hydrosim.recon.model.Scene. Zusätzlich geprüft: typische Attribute, CPU-Tensor, ursprüngliche Repository-/HyPoPy-/Datenanalyse-/Outputpfade und gespeicherte gewichtete Quantile. Das ist ein tatsächlicher Alt→Neu-Ladetest, nicht bloß ein Roundtrip im neuen Code.

Alle **52 ursprünglichen** Skripte wurden nach src sowohl als Modul als auch mit runpy über den Dateipfad aus einem fremden Arbeitsverzeichnis importiert, ohne ihre main-Blöcke zu starten. Nach den beiden Konsolidierungen wurde dieselbe Prüfung für alle **50 verbliebenen** Startdateien wiederholt. Die sechs Schritte des SEM-Hauptlaufs und ihre Reihenfolge bleiben im bestehenden Architekturtest geprüft.

Nicht überprüft: beliebige historische Cache-Dateien, alle Pickle-Protokoll-/Backendversionen, sämtliche Multiprocessing-Produktionsläufe und externe Benutzer der zwei entfallenen Skriptmodulpfade. Es wurde keine breite Serialisierungskompatibilität behauptet.

## 5. Zwei physische Workflow-Konsolidierungen

| Änderung | Ursprünglicher Aufruf | Tatsächlicher neuer Aufruf | Abhängigkeiten / Ergebnisse | Validierung / Restgrenzen |
|---|---|---|---|---|
| Schwellenempfindlichkeit integriert | scripts/pores/threshold_rule_sensitivity.py → main() | scripts/pores/threshold_user_rule.py → run_sensitivity(); Dateiaufruf mit HYDROSIM_THRESHOLD_WORKFLOW=sensitivity | pandas zusätzlich im Ziel; gemeinsame Imports identisch, user_rule bleibt Standard; alter CSV-/HyPoPy-Vertrag erhalten | Alter und neuer main-Körper AST-identisch nach reiner Umbenennung. Synthetischer Vergleich mit ersetzter Bild-/HyPoPy-Eingabe ergibt bytegleiche CSV. Keine tatsächlichen SEM-Bilder neu ausgewertet. |
| z-Expansionsdiffusion integriert | scripts/expansion/expansion_z_diffusion.py → main() | scripts/expansion/expansion_diffusion.py → run_z(); Dateiaufruf mit HYDROSIM_EXPANSION_WORKFLOW=z | Bereits bestehendes on_grid und CP.run; SRC_Z/OUT_Z halten die bisherigen z-Unterordner getrennt von SRC/OUT der isotropen Variante; isotropic bleibt Standard | Originalkörper AST-identisch nach main→run_z und SRC/OUT→SRC_Z/OUT_Z. Für beide Varianten je ein synthetischer Job gegen Originalcode: Konfiguration, Netzgeometrie, JSON und Ausgabeordner gleich; teure CP.run-Simulation bewusst durch dokumentierten Stub ersetzt. |

Die beiden alten Dateien wurden erst nach Aufnahme ihrer tatsächlichen Implementierungen in die Ziele entfernt. Keine Funktion allein wegen fehlender statischer Aufrufe entfernt. In der [Bilanz](migration_ledger.md) sind beide alten Einstiegspfade samt neuer Variante enthalten. Python-Importe auf die zwei alten Skriptmodule müssen externe Nutzer auf die dokumentierten Ziele umstellen; es wurden ausdrücklich keine Kompatibilitätsfassaden ergänzt. Unbekannte externe Nutzer sind ein verbleibendes Migrationsrisiko.

Ausgeführte Prüfungen vor Bereinigung: **11 Architektur-/Migrationsverträge bestanden**; drei synthetische Alt/Neu-Workflowvergleiche bestanden. [Prüfbare Statementänderungen](consolidation_statement_delta.json) enthalten entfernte und hinzugefügte Anweisungen; sie dokumentieren die bewussten Änderungen der Struktur-Fixture.

## 6. Bewiesene Redundanz – separater Schritt

Betroffen: ausschließlich scripts/expansion/expansion_diffusion.py. Zwei identische lokale xi(key)-Funktionen in main und run_z werden durch **xi_summary(s, key)** in derselben vorhandenen Datei ersetzt. Das bisherige Closure-Objekt s ist jetzt ein explizites Argument; dieselben vier Felder werden kopiert, einschließlich unveränderter None-/Falsy-Behandlung. Keine neue numerische Methode und kein neues Hilfsmodul. Acht Aufrufstellen umgebunden. Andere Textduplikate und Kandidaten für unbenutzte Imports bewusst beibehalten, weil die gewünschte Entfernungssicherheit nicht belegt ist.

AST-Abgleich begrenzt die Änderungen an den beiden umgebenden Funktionen genau auf die lokale Extraktion und den zusätzlichen s-Parameter. Der Helferkörper wurde gegen den ursprünglichen lokalen Körper geprüft. [Expliziter Statementdelta](deduplication_statement_delta.json); tests/fixtures/migration_contracts.json hält die vier übernommenen Funktionsverträge fest.

Tatsächlich nach Extraktion: drei Alt/Neu-Workflowvergleiche weiterhin gleich; **11 Struktur-/Migrationsverträge bestanden**. Das temporäre Extraktionswerkzeug scheiterte zunächst an einer zu engen Quote-Vorbedingung vor jeder Quelländerung und danach an fehlendem return in seiner Protokollierung. Die Protokollierung wurde korrigiert; exakt zwei Funktionsstatements plus der eine Helfer wurden in die bestehende Vergleichs-Fixture aufgenommen. Alle anschließenden Prüfungen wurden erneut ausgeführt. Keine wissenschaftlichen Sollwerte an neue Ergebnisse angepasst.

## 7. Abschließende Validierung und Veröffentlichungsvoraussetzungen

Vollständiger tatsächlicher Abschlusslauf: **63 passed, 11 warnings, 268,73 s**, keine übersprungenen Tests. Das sind die bisherigen 58 Fälle plus fünf portable Paket-/Migrationsverträge. final_tests.log und final_tests.xml liegen extern. Anschließend wurde eine testseitige Einschränkung auf editable-Pfade zugunsten normaler Wheel-Imports gelockert; die fünf Paketverträge danach erneut tatsächlich bestanden (0,26 s). Keine wissenschaftliche Quelle dadurch verändert.

Die bestehenden Warnungen bleiben ausgewiesen: CUDA-Unterauslastung, numerische Randfälle in Modell-/Mittellinienfunktionen und eine Deprecation im read-only HyPoPy-Code. Keine Warnungsursache im Rahmen der Migration wissenschaftlich verändert. Testlaufzeitunterschiede sind **kein behaupteter Optimierungserfolg**.

Datenunabhängiges Beispiel examples/periodic_coordinates.py: tatsächlich ausgeführt und gegen die periodische Identität geprüft. Ein zunächst falsch benannter Config-Zugriff wurde vor Auslieferung auf den vorhandenen CUBE_L_NM korrigiert. Das Beispiel führt keine privaten Daten-/Cachezugriffe aus.

Wheel und Source-Distribution werden als eigener Buildschritt aus einem temporären Staging-Verzeichnis erzeugt, damit keine Ergebnis-/Buildprodukte im Repository bleiben. Paketprüfung und konkrete Artefaktnamen werden im Abschlussnachtrag festgehalten. Die portable CI testet Installation, die fünf Migrationsverträge, Beispiel und Wheel-Build; sie ist kein Ersatz für die lokal ausgeführte volle CUDA-/Integrationssuite.

Offen vor einer öffentlichen Veröffentlichung: Lizenz und Rechte des portierten Codes klären; benötigte Versionen/Commits der separat bereitgestellten Integrationen verbindlich veröffentlichen; frische Installation mit allen Extras und Plattform-/CUDA-Matrix testen; private Pfade, historische Aufträge und Beispielmaterial redaktionell prüfen; dokumentierte Daten-/Cachevoraussetzungen einschließlich network_statistics_20mg.json vervollständigen. Es wurde nichts veröffentlicht.

## 8. Weitere Änderungen und Grenzen

Aktualisiert: README, Skriptführer, Bibliotheks-READMEs, Architektur, AST-generierter Funktions-/Skriptkatalog und PLAN. AGENTS.md und CLAUDE.md sind identisch angepasst: tatsächliche src-Pfade und aktuelle Ordnerstruktur, Installationsvoraussetzung; fachliche Regeln beibehalten. Der historische Auditbericht bleibt ein Bericht des früheren Dateistands. Neue Dateien neben Metadaten/Dokumentation: tests/test_packaging.py, tests/fixtures/migration_contracts.json, examples/periodic_coordinates.py und die portable CI. Die Bilanz aller ursprünglichen Python-Dateien steht vollständig separat; diese Ergänzungen sind kein Ersatz für alte Workflows.

Nicht umgesetzt: wissenschaftliche Auditvorschläge (Exponenten-Identifizierbarkeit, Kovarianzfehler, Eichungsfallback, Spanning-/Winding-Modell), neue Renderer-Eichung in Serie, globale Konfiguration als neuen Kontext umbauen, Cache-Provenienzsystem oder historisches Material entfernen. Diese würden Verhalten bzw. wissenschaftliche Interpretation ändern oder benötigen weitere Nachweise. Eine Zusammenlegung sämtlicher Skripte auf 15 Dateien bleibt ebenfalls offen.

Die Prüfung belegt Quell-/Vertragserhaltung, bestehende Known-answer-Tests und begrenzte tatsächliche Workflow-/Paketregression. Sie belegt keine vollständige Neuberechnung sämtlicher historischer Messergebnisse.

## Abschlussnachtrag: Paketartefakte und numerische Wiederholbarkeit

Wheel `hydrogel_network_simulation-0.1.0.dev0-py3-none-any.whl` und Source-Distribution `hydrogel_network_simulation-0.1.0.dev0.tar.gz` sind tatsächlich gebaut und im externen Verzeichnis distributions gespeichert. Normale Wheel-Installation in ein separates Ziel, Import mit isoliertem Python-Suchpfad außerhalb des Checkouts und Laden der vor src gespeicherten Objekte: bestanden. Die fünf portablen Migrationsverträge wurden zusätzlich mit diesem Wheel ausgeführt: **5 bestanden, 0,20 s**. Abhängigkeiten stammen weiterhin aus der Referenzumgebung; dies ist keine vollständige frische Dependency-Installation.

Beim ersten Paketprüfversuch lagen Wheel- und Source-Build im selben Backendprozess. Dessen veränderter Argumentzustand führte dazu, dass die Source-Distribution nicht am erwarteten Ausgabeort lag. Nach Trennung in zwei Backendprozesse wurden beide Artefakte erfolgreich am vorgesehenen externen Ort erzeugt und geprüft. Keine Paketquelle oder wissenschaftliche Funktion musste dafür geändert werden.

Der textuelle Vergleich der wissenschaftlichen Testausgaben ist **nicht vollständig identisch**: 94 von 95 nichtleeren Diagnosezeilen stimmen überein. Im unveränderten iterativen Fibrillentest unterscheiden sich dF-Werte: src-Lauf [762481, -189], Abschluss [762947, -205], jeweils Tiefe 5,98 und keep [True, False]. Zwei gezielte Wiederholungen desselben unveränderten Tests ergeben [762333, -188] bei 5,98 sowie [762638, -210] bei 5,99; beide bestanden (27,49 bzw. 26,48 s). Die Auswahlentscheidung und die vorhandene Tiefentoleranz bleiben erfüllt. Eine Variation innerhalb desselben Quellstands ist damit belegt; GPU-Reduktionen im Sparse-Renderer sind eine mögliche Erklärung, aber die genaue Ursache wurde nicht isoliert. Keine deterministischen Flags, Toleranzen, Modelle oder Parameter geändert. **Bitweise Reproduzierbarkeit wird nicht behauptet.**

Endkontrolle: 113 ursprüngliche Dateien vollständig zugeordnet; 113 aktuelle Python-Dateien einschließlich neuem Test und Beispiel syntaktisch per AST geprüft; 46 Bibliotheksdateien und die 48 nicht konsolidierten Workflowdateien bytegleich zum Referenzstand. AGENTS.md/CLAUDE.md identisch. git diff --check ohne Formatfehler; Git weist lediglich auf seine LF/CRLF-Normalisierung hin. [Maschinenlesbare tatsächliche Validierung](validation_results.json).

Die extern abgelegten verification_code/check_install.py, compare_workflows.py und check_build.py dokumentieren die benutzten Laufzeitprüfungen. Historische Produktionsresultate und alle wissenschaftlichen Auditentscheidungen bleiben gesondert offen.
