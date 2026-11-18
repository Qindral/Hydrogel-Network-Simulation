# Workflow-Regressionsbericht und Migrationsbilanz

Stand 2026-11-16, Branch refactor/scientific-workflows-phase3-20261116. Vorhandene uncommittete Änderungen wurden erhalten, keine Commits oder Veröffentlichung vorgenommen. Referenz-ZIP, Git-HEAD/Status/Diff, Umgebung und Konfiguration liegen extern; SHA-256-Manifest und Sicherungsort unter docs/workflow_consolidation_2026-11-16.
## Bilanz

| Kriterium | Ergebnis |
|---|---|
| Ursprüngliche Startdateien / Varianten dieser Phase | 50 / 52 |
| Verbleibende Startdateien / Varianten | 47 / 52 |
| Tatsächlich konsolidiert | 3 Gruppen, 6 Varianten; sechs alte Startdateien durch drei Implementierungen ersetzt |
| Nicht neu konsolidiert | 44 Startdateien mit 46 Varianten; jede Begründung einzeln im Inventar/JSON |
| Tatsächlich ausgeführte volle Suite | 74 bestanden, 0 fehlgeschlagen, 0 übersprungen, 11 Warnungen; 260.89 s |
| Baseline vor Änderungen | 63 bestanden, 11 Warnungen, 297,48 s |
| Neue Tests | 1 bekannte Histogrammantwort plus 10 Quell-/Modus-/Prozessverträge |
| Verifizierte Alt-Neu-Regressionen | 6 reale Berichtsvarianten, 20 Exporte; 85 Inputdateizugriffe in den sechs Verträgen, nicht zwingend 85 unterschiedliche Dateien |
| Packaging | Editable installiert, pip check, Wheel/sdist gebaut, Wheel außerhalb Checkout installiert/importiert, numerischer Helfer daraus ausgeführt |
| Offene Risiken | Private Gesamtdaten/GUI/GPU-Ensembles nicht frisch regressiert; Lizenz/Rechte und externe Integrationen offen |

## Tatsächliche Vergleiche

| Fall | Eingangdateien | Exportdateien | Ergebnis |
|---|---|---|
| chapter | 20 | 4 | bestanden |
| complete | 3 | 3 | bestanden |
| cube | 30 | 7 | bestanden |
| final | 2 | 3 | bestanden |
| joint_summary | 21 | 1 | bestanden |
| particles | 9 | 2 | bestanden |

Die Originalquellen wurden aus dem gesicherten ZIP geladen, Kandidaten aus dem aktuellen Checkout. Die Kandidaten liefen über ihren echten main-Dispatcher mit explizitem Modus. Ein reiner Dateisystemadapter leitete Ausgaben in getrennte Testverzeichnisse unter OUTPUT_ROOT/workflow_consolidation_20261116 um; er blockierte unklassifizierte Schreibzugriffe auf E:/H:. Pandas' Elternverzeichnisprüfung wurde auf dasselbe Testziel abgebildet. Keine wissenschaftliche Berechnungsfunktion wurde durch einen Stub ersetzt.
Exakt verglichen: Inputhashes, Ergebnisnamen/-formate/-strukturen, JSON/CSV-Inhalte, Excel-Blätter/Zellwerte, PNG-Pixel und wissenschaftliche Plotarrays/Labels/Skalen/Grenzen/Kamera. Keine Toleranz nachträglich erhöht. PDF-Export erfolgreich/nichtleer und Plotvertrag identisch; PDF-Bytes wegen variabler Erstellungsmetadaten nicht verglichen. Das belegt keine vollständige visuelle Identität aller PDF-Renderdetails.
Joint-Summary führte die ursprünglichen gepoolten Skalenfits tatsächlich erneut aus (991 Kreuzungen im Referenzlauf). Complete-Bericht berechnete HyPoPy-Local-Thickness-Karten tatsächlich erneut. BD-Trajektorien, private Bildrekonstruktionen und Netzkalibrierung wurden dabei aus vorhandenen Ergebnissen gelesen, nicht neu simuliert. Es handelt sich um vollständige Verbraucherläufe ihrer bestehenden Caches, nicht um vollständige neue wissenschaftliche Gesamtpipeline-Regressionsläufe.
Ein zusätzlicher unveränderter Kapitelbericht erzeugte im Referenzlauf 22 Dateien. Kein Alt-Neu-Vergleich erforderlich, da dieser nicht umgebaut wurde. Apartment-Bericht blockiert an fehlender apartment_dummy/summary.json, historischer Bericht an fehlenden Zustands-Caches; vorhandene Teilprodukte wurden nicht als Erfolg gewertet.
Vollständige Vergleichsverträge und Inputhashes: docs/workflow_consolidation_2026-11-16/regression_contracts und comparison_*.json. Exportdateien bleiben extern, keine Messdatenkopien im Repository. Prüfadapter und Migrationsskripte sind als .py.txt dokumentiert; zur erneuten Nutzung in ein temporäres Verzeichnis kopieren. Nicht blind erneut Finalizer ausführen: sie beschreiben den einmaligen Migrationsschritt und erwarten dessen Ausgangsstand.
## Änderungen und Abhängigkeiten

| Gruppe | Ursprung → neues Ziel | Änderungen / abgesichert |
|---|---|
| Transportberichte | figures_cube_particles + figures_diffusion_chapter → figures/transport_report.py | Modi particles/chapter; eigene OUT-Wurzeln erhalten. user_amsden, density, rebin, kr im vorhandenen transport_analysis.py; identisches user_amsden-Duplikat einmalig geteilt. Bekannte Histogrammantwort vor Real-Cache-Vergleich bestanden. |
| Netzberichte | figures_cube + figures_complete_run → figures/network_report.py | Modi calibrated/complete; FIG getrennt; verschiedene Porenabbildungen getrennt als fig_pores/fig_sections_pores. Keine algorithmische Gleichsetzung. |
| Rekonstruktionsberichte | sem_final_evaluation + sem_joint_summary → reconstruction/report.py | Modi final/joint; Final-Plotimport erst in figure; zusätzliche Joint-Diagnostik nur im Joint-Modus. Gepoolte Fits unverändert. |
| Hauptpipeline | letzter Prozess bisher analysis/sem_final_evaluation.py → reconstruction/report.py --mode final | Übrige fünf Prozesse unverändert; Reihenfolge/Fehlerabbruch per Routingtests, vollständiger privater Lauf nicht neu ausgeführt. |
| Tests / Metadaten / Dokumentation | bekannte Antwort, Quell-/Profil-/Prozessverträge, CI, MANIFEST und Leitfäden | Kein neues wissenschaftliches Dependency, Modell oder physikalischer Default. Ruff nur in temporärem Toolverzeichnis installiert. |

Funktionsweise/Defaults sind durch individuelle AST-Funktionsverträge und explizite, eng begrenzte Statementdeltas abgesichert. Die alten wissenschaftlichen Bibliotheksdateien bleiben bytegleich; einzig das bereits vorhandene transport_analysis.py bekam geprüfte unveränderte Helfer als Anhang, sein Originalpräfix bleibt gegen den alten Hash geschützt. Der alte Config-Science-AST und alle ursprünglichen 113 Dateizuordnungen werden weiterhin geprüft. Bestehende numerische Referenzwerte wurden nicht geändert.
Exakte Funktionskörper-Duplikatprüfung (oberste Funktionen, nur Funktionsname normalisiert) zeigt keine erhöhten Duplikatmultiplizitäten gegenüber Referenz. Das ist kein Beweis gegen semantische Near-Duplicates. Mehrere historische Unterschiede bleiben bewusst bestehen.
## Testklassen und Grenzen

- Bekannte Antworten und synthetische numerische Tests: tatsächliche Suite tests/test_validation.py einschließlich GPU-/CPU-Fällen; vorhandene Referenzassertions unverändert.
- Reale numerische/Output-Regression: sechs Verbraucherläufe wie oben; keine numerischen Mocks.
- Quell-/Konfigurationsverträge: AST/Hashes, ursprüngliche Defaults, originale Config-Wissenschaft und vollständige Zuordnung.
- Routingtests: subprocess absichtlich gestubbt; beweisen Reihenfolge und Stop-on-error, keine Rekonstruktionsrechnung.
- Portable CI lokal entsprechend mit 15 Packaging-/Workflow-Verträgen bestanden; GitHub-Ausführung hier nicht erfolgt. GPU-/Privatdaten-Gesamtvalidierung wird daraus nicht abgeleitet.
- Datenfreies periodisches Beispiel tatsächlich ausgeführt; drei neue CLI-Hilfen aus echten Prozessen erfolgreich. Frische vollständige Dependencyauflösung und Plattformmatrix nicht getestet.

Erster Volltestversuch: 72 bestanden / 2 fehlgeschlagen / 11 Warnungen. Ausschließlich die neuen Routingtests scheiterten beim Drucken vorhandener Unicode-Statuszeichen unter Windows-CP1252 bei -s/Logumleitung. Ein zweiter Versuch mit alleiniger Erfassung scheiterte bei der Rückgabe der erfassten Ausgabe an denselben CP1252-Logstream (72 bestanden / 2 fehlgeschlagen / 11 Warnungen). Danach Ausgabe explizit ausgelesen und auf Prozessnamen geprüft, sodass pytest sie nicht in den inkompatiblen Stream zurückspielt; alle zehn Vertragstests mit -s bestanden. Produktive Pipeline nicht deshalb verändert. Anschließender vollständiger Lauf: obiges grünes Ergebnis.
Vor Entfernung der Originaldateien fanden Prüfungen zwei Werkzeugprobleme: Windows-Zeilenumbruch beim Zusammenstellen des Netzberichts sowie eine nicht umgeleitete Pandas-Elternverzeichnisprüfung im ersten Final-Referenzversuch. Generator/Adapter korrigiert und vollständige betroffene Vergleiche erneut ausgeführt. Fehlversuche bleiben im externen Prüfverzeichnis erhalten.
## Ruff

Ruff 0.17.5 tatsächlich temporär installiert und ausgeführt, kein automatisches --fix. Neue/angepasste Workflowdateien, transport_analysis und neue Vertragstests bestehen isolierte E9/F63/F7/F82-Prüfung; neue Vertragstests bestehen auch Ruff-Standardprüfung. Zusätzliche Profilprüfung meldet 26 Style-/Wartbarkeitshinweise (ruff.json), unter anderem Importsortierung, Kontextmanager und bestehende breite Exceptions. Daher kein pauschal grüner Gesamt-Lint behauptet.
Gesamte src/scripts/tests-Prüfung mit E9/F63/F7/F82 meldet zwei F821 zu prev/prev_exit in unverändertem recon/centerlines.py: Zuweisung erfolgt am Ende der vorigen Schleifeniteration; der Zugriffsast ist über die nichtleere pts-Liste geschützt. Als bestehender statischer Kontrollflussbefund dokumentiert, keine Modell-/Numerikänderung im Migrationsschritt vorgenommen.
## Warnungen der vollständigen Suite

| Test | Warnung |
|---|---|
| test_distance_field_line | GPU-Auslastung, Grid 1 |
| test_free_diffusion | zweimal GPU-Auslastung, Grid 64 |
| test_cubic_lattice_geometry | GPU-Auslastung, Grid 81 |
| test_apartment_bd_slit_two_thirds | GPU-Auslastung, Grid 32 |
| test_rod_renderer_occlusion | log(0), model.py:63 |
| test_sparse_renderer_matches_dense | log(0), model.py:63 |
| test_iterative_fibres_link_prune_and_length | log(0), model.py:63 |
| test_centerlines_synthetic | zweimal Divisionwarnung, centerlines.py:393 |
| test_threshold_rule_masks | HyPoPy nutzt deprecated min_size bei remove_small_objects |

Dies sind dieselben 11 Warnungen wie vor der Konsolidierung; keine neue wissenschaftliche Warnung der migrierten Berichte im Testsuitelauf. HyPoPy bleibt read-only. Separate Referenz-Plotläufe können vorhandene Layoutwarnungen ausgeben; nicht mit pytest-Warnungszahl verwechseln.
## Verbleibende Arbeit und Entscheidungen

Die sechs alten Skriptpfade sind absichtlich durch die dokumentierten neuen Aufrufe ersetzt. Externe Shelljobs und Imports dieser Skripte müssen ihre Pfade anpassen; deren vollständige Nutzung außerhalb dieses Repositories ist nicht nachgewiesen. Alle fachlichen Varianten/Funktionen sind zugeordnet, stabile hydrosim-Paketimporte bleiben erhalten.
Die 46 nicht neu zusammengeführten Varianten haben individuelle Gründe im WORKFLOW_INVENTORY.md und workflow_contracts.json. Wissenschaftlich verschiedene Modelle werden nicht allein wegen ähnlicher Namen vereinigt. Für weitere Zusammenführungen fehlen vor allem frische zustands-/seed-/GPU-/privatdatenabhängige Alt-Neu-Verträge; GUI braucht Interaktionsprüfung. Eine gemeinsame Fassade hätte allein keine belegte fachliche Redundanz entfernt.
Offen beim Nutzer: Lizenz/Rechte und öffentliche Verfügbarkeit der externen Integrationen; keine neuen Modell-, Schwellen- oder Fitzielfragen durch diese drei Berichtsgruppen eingeführt. Bekannte Voraussetzungen bleiben getrennt: Seg2-Kalibrierung ist nicht historisches RECON_OUT, network_statistics_20mg.json muss vorhanden sein. Keine automatische Änderung dieser Auswahl beschlossen.
Keine Messdaten gelöscht, keine Produktionscaches überschrieben, keine externe Repositoryimplementierung kopiert. Ergebnisse ausschließlich unter dem eigenen externen Prüfverzeichnis. Die Konsolidierung bleibt hinsichtlich ungetesteter Gesamtworkflows ausdrücklich begrenzt, alle ursprünglichen Varianten bleiben erreichbar.
