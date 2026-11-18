# Repository-Audit – 15. November 2026

## Ergebnis und Reichweite

Die wissenschaftlichen Kernbereiche sind bereits sinnvoll getrennt. Eine Veröffentlichung ist vor allem durch die installationsabhängigen Nachbar-Repositories, fehlende Paketmetadaten, nicht vollständig deklarierte Abhängigkeiten, globale Zustände und nicht ausreichend identifizierte Caches erschwert. Ein pauschales Zusammenlegen ähnlich benannter Methoden wäre wissenschaftlich riskant. Keine Entfernung wird in diesem Audit freigegeben.

Untersucht: **113 Python-Dateien**, **20.431 Textzeilen** (inklusive Leerzeilen; kein SLOC-Wert), **844 lexikalisch erkannte Definitionen** einschließlich lokaler Funktionen/Methoden und **52 __main__-Guards**. Keine .ipynb-Dateien gefunden. Fremdrepositories, Messdaten, Ergebnisordner und virtuelle Umgebung wurden nicht rekursiv untersucht. Vorhandene Dokumentation wurde als Kontext, nicht als unabhängiger Codebeweis verwendet.

[Dateiinventar](inventory.md) enthält je Datei Zweck/Methoden laut Docstring, Definitionen, deklarierte Imports, Aufrufkandidaten, I/O-Fundstellen, Einstieg, Testbezüge und Migrationsziel. [Maschinenlesbare Daten](inventory.json) enthalten zusätzlich sämtliche extrahierten Funktionskörper, Modulgraphkandidaten, Duplikatgruppen und SHA-256 der gelesenen Quellen. [Vollständige Zuordnung](migration_map.md) deckt jede bestehende Python-Datei ab. Die maschinelle Fülle ersetzt keine manuelle wissenschaftliche Validierung.

## Prüfmethode, Konfidenz und Einschränkungen

**Belegt/hoch** bedeutet direkt im gelesenen Quelltext oder Dateibestand nachprüfbar. **Abgeleitet/mittel** bedeutet eine plausible Konsequenz des Codes ohne Laufzeitnachweis. **Kandidat/niedrig** verlangt AST-, Laufzeit- oder fachliche Prüfung. Empfehlungen sind ausdrücklich Entwürfe.

Alle eigenen Python-Dateien wurden vollständig in den Analysespeicher gelesen. Definitionen, Imports, Call-Ausdrücke und Seiteneffektzeilen wurden mittels JavaScript-Textanalyse inventarisiert; Duplikate über zeilenweise getrimmte Funktionskörper gesucht. Das ist **keine AST-Analyse**: Strings/Kommentare können Treffer erzeugen, mehrzeilige Imports und Signaturen können fehlen, gleicher Name bedeutet keine gleiche Bindung. Der Modulgraph löst erkannte relative und qualifizierte Imports auf, aber keine vollständigen sys.path-/Alias-/dynamischen Beziehungen. Kein vollständiger Callgraph, keine Coverage-Messung, kein formaler Dead-Code-Nachweis und keine belastbare zyklomatische Komplexitätsmessung.

Prozessstarts scheiterten: exec_command mit CreateProcessAsUserW/Zugriff verweigert; alternativer Start von .venv/Scripts/python.exe über Node mit spawn EPERM. Daher **pytest, Ruff, Vulture und Python-AST in dieser Sitzung nicht ausgeführt**. Keine Pakete installiert, keine Produktivläufe gestartet. Das ist eine technische Ausführungsbeschränkung, keine automatische Approval-Rejection.

PLAN.md/A20 berichtet historisch 58 bestandene Tests, 11 Warnungen und 307,42 s am 15.11.2026; dieser Befund wurde hier nicht reproduziert. Aktuell lexikalisch erkennbar: 48 test_-Definitionen in test_validation.py und 6 in test_architecture.py; Definitionen sind nicht gleich pytest-Fälle. Parametrisierung/Collection kann die Zahlen erklären, wurde nicht verifiziert. Ein historischer grüner Stand beweist keine vollständige Abdeckung.

## Priorisierte Befunde

| ID | Befund und Beleg | Einordnung / Konfidenz | Konsequenz und Empfehlung |
|---|---|---|---|
| F01 | requirements.txt enthält weder torch noch roifile; direkte Imports u. a. recon/backend_full.py:4 und recon/data.py:24 | Belegt / hoch | Installation nur aus requirements ist unvollständig. Direkte Abhängigkeiten und GPU-Installationsprofil explizit deklarieren; frische Umgebung testen. |
| F02 | Kein pyproject.toml, setup.py, LICENSE oder .github/workflows im untersuchten Bestand | Belegt / hoch | Build/Installationsvertrag, Lizenzentscheidung und CI fehlen. README und .gitignore sind vorhanden. Keine Lizenz eigenmächtig auswählen. |
| F03 | hypopy_bridge.py:27–34 verändert MPLBACKEND/sys.path und importiert Nachbarcode; plotting.py importiert Stilfeatures aus Hydrogel-Data-Analysis; spt._analysis lädt Analysecode dynamisch | Belegt / hoch | Importierbarkeit hängt an lokalem Layout. Integrationsgrenzen erhalten, Versionen/Commits festhalten; benötigte Analyseumgebung dokumentieren. Nicht HyPoPy-Algorithmen kopieren. |
| F04 | config.py:21–33 absolute E:/H:-Daten-/Ergebniswege; printing/sem_print_model.py:34 Windows-Font | Belegt / hoch | Öffentliche Installation ist rechnerabhängig. Pfadkonfiguration getrennt von physikalischen Parametern laden; Ursprungsangaben behalten. |
| F05 | pipeline.set_pixel_size setzt C.RECON_PIXEL_NM und zahlreiche Attribute über setattr, Zeilen 33–37 | Belegt / hoch; Parallelitätsfolge mittel | Bildreihenfolge und gleichzeitige Aufrufe im selben Prozess sind riskant. Zunächst Prozessisolation bewahren; später expliziter Pixelkontext mit Regression. |
| F06 | backend_full.DEVICE wird beim Import durch CUDA-Verfügbarkeit gewählt; tiles kann Backend im Worker umstellen; Architekturtest prüft geteilten Zustand | Belegt / hoch | Tensorhelfer nicht blind deduplizieren. Gemeinsame Gerätewahl ist gegenwärtig Teil des Verhaltensvertrags. |
| F07 | pipeline.run_array.cached liest cache/name.pkl bei exists() ohne Vergleich von Bildinhalt, Parametern oder Codeversion, Zeilen 103 ff. | Belegt / hoch; konkrete alte Resultate ungeprüft | Änderungen können alte Stufen wiederverwenden. Künftige Cacheidentität aus Eingangshash, Parametern, Versionen, Schema und Seed; alte Caches bewahren. |
| F08 | pipeline.fib skaliert z mit 1, wenn c nicht endlich ist; _figures nutzt ebenfalls 1.0 | Belegt / hoch | Fehlende Tiefeneichung kann trotzdem numerische Kontur-/Persistenz- und Plotwerte erzeugen. Fachlich entscheiden, ob bedingte Fit-Einheiten erlaubt oder Auswertung ungültig sein soll. Nicht still ändern. |
| F09 | transport_analysis.exponent_model = 1-c(r/xi)^2 | Mathematisch abgeleitet / hoch | Nur c/xi² ist aus diesem Modell identifizierbar, unabhängig von der Anzahl der Größen. c und xi können ohne Zusatzinformation nicht separat geschätzt werden. d_zero=2xi/sqrt(c) bleibt identifizierbar. Multi-Start beseitigt diese Symmetrie nicht. |
| F10 | fit_amsden gibt bei nichtendlicher Kovarianz einen Fehlerwert 0.0 zurück; ungültige Gewichte führen zu sigma=None; fit_exponent unterdrückt OptimizeWarning und fängt Exception | Belegt / hoch; Dateneffekt ungeprüft | Null suggeriert Präzision, ungewichteter Ersatz verändert Schätzer. Fehlende Unsicherheit/Status explizit kennzeichnen; fachliche Änderung separat genehmigen. |
| F11 | ratio_err dividiert durch dn und dd ohne Nullprüfung; Poren-summary/analyse verwenden Perzentile/max auf möglicherweise leeren Arrays | Belegt / hoch; Erreichbarkeit mittel | Null-Diffusion, leerer Kern und vollständig fester/leerer Raum brauchen spezifizierte Randfälle und Known-answer-Tests. Kein belegter Fehler im bisherigen Messlauf. |
| F12 | geometry.spanning nutzt nichtperiodische cc3d-Komponenten mit gegenüberliegenden Flächen; local_thickness_3d verwendet wrap-Padding | Belegt / hoch | Face-to-face-Spanning ist kein vollständiger periodischer Winding-Test. Beide Messgrößen benennen und mit periodischen Randfällen vergleichen; keine automatische Änderung des Perkolationsmodells. |
| F13 | recon/pores3d beschreibt EDT-Voxelachsenfehler <=h/2 | Aussage im Docstring belegt; Zweifel mathematisch begründet / mittel | In 3D kann allein nächster-Gitterpunkt-Abstand bis sqrt(3)h/2 betragen; Sampling und Interpolation gesondert untersuchen. Die angegebene globale Fehlerschranke ist hier nicht bewiesen. |
| F14 | pipeline docstring und Implementierung verwenden Serienmodell mit freien Größen; PLAN A15 dokumentiert spätere akzeptierte exp-Eichung als noch nicht übernommen | Code + historischer Kontext / hoch | Modellwechsel ist keine Strukturmigration. Ergebnisstände und Cachegenerationen trennen; neue Serienwerte benötigen separate wissenschaftliche Freigabe. |
| F15 | scripts/reconstruction/sem_rod_calibration_iter1.py führt sys.stdout.reconfigure bereits auf Modulebene aus; expansion_network.py setzt Thread-Umgebung; hypopy_bridge setzt Umgebung | Belegt / hoch | Imports sind nicht vollständig nebenwirkungsfrei; unter umgeleitetem stdout könnte reconfigure fehlen. Import-Smoke-Test in sauberem Prozess und Notebookkontext vorsehen. |
| F16 | Geometrie-Defaults z. B. lt_radii(fine_step=0.5, fine_max=16, growth=1.04), throat_radius(tol=0.05), pore_network(sigma=0.4,r_max=4) leben außerhalb config.py | Belegt / hoch | Numerische Toleranzen von physikalischen Parametern unterscheiden und Herkunft dokumentieren. Kein pauschaler Nachweis, dass alle Literale gegen Regel 4 verstoßen. |

## Nichtverwendung, Komplexität und Zustände

fig_depth_statistics in recon/report_batch.py:171 hat im Python-Korpus nur einen lexikalischen Namensfund (seine Definition). **Kandidat/mittel** für fehlende Einbindung; dynamische/externe Aufrufe und Nutzung aus Notebooks sind nicht ausgeschlossen. Der frühere Vorschlag nennt außerdem connectivity; dessen Name kommt mehrfach vor und wurde hier nicht als bewiesen unbenutzt bestätigt. Klassen/öffentliche API allein wegen fehlendem lokalem Aufruf zu entfernen ist unzulässig.

Unbenutzte Imports/Variablen sind ohne Scope-Auflösung nicht vollständig bewertbar. Wildcard-/mehrzeilige Imports, Dekoratoren, pytest-Fixtures, Re-Exports und Seiteneffektimporte müssen vor Entfernung berücksichtigt werden. Der ausdrücklich kommentierte sem-Import im historischen Fit darf beispielsweise nicht allein mit einem Texttrefferzähler gelöscht werden. Ruff-F401/F841 und Vulture bleiben offene Werkzeugprüfungen; es gibt keinen vorgetäuschten bereinigten Befund.

Die umfangreichen Dateien test_validation.py (1299 Zeilen), figures_data_chapter.py (791), expand.py (624), config.py (606) und sem_interactive.py (557) sind **Review-Prioritäten**, kein automatischer Nachweis unnötiger Komplexität. Die Bibliothekskette pipeline → Initialisierung → FullFit → Sparse-Renderer → Score ist fachlich plausibel. Problematischer sind Kombinationen aus Orchestrierung, Cachelogik, Figuren und globalen Konfigurationsänderungen in einem Ablauf. Figurenkatalog und GUI bündeln mehrere Verantwortlichkeiten; eine Aufteilung soll an fachlichen Datenverträgen erfolgen, nicht an Zeilenzahlen.

Im erkannten qualifizierten/relativen Importgraph existiert nur eine Selbstkante von hypopy_bridge.cross_sections, das sein eigenes Modul lokal als hb importiert. Das ist kein nachgewiesener problematischer Importzyklus. Für nackte Skriptimporte über sys.path und dynamische Imports ist die Zyklusprüfung unvollständig; daher kein globales Urteil „zyklusfrei“. inventory.json enthält sämtliche erkannten Kanten.

## Redundanzen und wissenschaftlich notwendige Varianten

A = gleicher normalisierter Textkörper; B = gleiche Zieloperation, andere Implementierung; C = unterschiedliche Mathematik/Randbedingungen; D = historischer Stand; E = experimenteller Zweig. Textgleichheit beinhaltet **nicht** globale Bindungen, Defaults, Closures oder Eingabeverträge. Alle A-Kandidaten stehen zusätzlich vollständig im JSON.

| Kategorie / Kandidat | Annahmen, Ein-/Ausgabe und Unterschiede | Urteil / Konfidenz |
|---|---|---|
| A: pipeline._wq und report_recal._wq | x,w,q → interpoliertes gewichtetes Quantil; gleiche Körper. Nullsumme, negative Gewichte, leere Daten nicht explizit abgesichert. | Gute gemeinsame Hilfsfunktion; hoch für Textgleichheit, mittel für sichere Zusammenführung. |
| A: cube_complete_run.cache und figures_cube.cache | stage → unpickeltes Objekt unter C.CACHE_DIR und C.CUBE_STATE | Read-only-Helfer konsolidierbar; Dateivertrag und Zustand unverändert testen. |
| A: user_amsden in zwei Figurenmodulen | Dynamischer Import der gleichen externen Auswertung; sys.path-Seiteneffekt | Eine Integrationsstelle denkbar; externe Version und Importzustand beachten. |
| A: _crop in figures.py und figures_cube.py | Bild → zentraler Crop; freie Variable CROP | Gleicher Körper, nicht notwendigerweise gleiche Bildgröße. CROP explizit übergeben; kleine/nichtquadratische Bilder testen. |
| A: _t in backend_full und renderer | Array → Tensor mit dtype/device | **Nicht blind vereinigen**: Ganzbild-Gerätezustand versus bewusstes CPU-Crop-Rendering; unterschiedliche Defaults/Globals. |
| A: log/cached/rebuild, lokale xi und Union-Find-find | Wiederholte Körper, aber OUT/CACHE/LOG/DEVICE, Closure-parent oder Fitkontext unterscheiden sich | Textduplikat belegt; fachlicher Gewinn durch neue Abstraktion häufig gering. Zustandsbindung erhalten. |
| B: renderer und renderer_sparse | Gauß-/Verdeckungsmodell, Counts; dichte Crop-Tensoren versus sparse Ganzbildgeometrie | Getrennt behalten; vorhandener dense/sparse-Gleichheitstest ist zentral. Float-/Geräteabweichungen numerisch testen. |
| C: sem.py und recon/renderer.py | Geometrisches Raycasting/Detektorsimulation versus differenzierbarer inverser Stabrenderer | Keine redundanten Algorithmen. Annahmen/Identifizierbarkeit getrennt dokumentieren. |
| C: geometry.local_thickness_3d und recon/pores3d.local_thickness | F in nm → Durchmesser in nm; wrap-periodisch versus endliche Wände/SEM-Kern | Nicht gleichsetzen. Unterschiedliche Diskretisierung und Randbias beibehalten. 2D-SEM weiter ausschließlich HyPoPy. |
| C: lt, EDM, throat, SNOW, xi=L_V^-1/2, Amsden-xi | Verschiedene geometrische/statistische Definitionen; nicht austauschbare Porengrößen | Getrennte Namen/Einheiten/Definitionen in Reports; keine Zusammenführung über ähnliche Ausgabegrößen. |
| C: stats versus mean_se; locate-Varianten | SD/n versus Standardfehler; boolescher Treffer versus Gleichheitsanteil | Unterschiedliche Rückgabeverträge. Namen verbessern, keine Werte austauschen. |
| C: diffusion und dynamic | Starres periodisches BD versus MC-bewegtes Netz mit Bindungen; unterschiedliche Zeitinterpretation | Beide relevant; MC-Schritte nicht ohne Kalibrierung physikalischer Zeit gleichsetzen. |
| C: expand und expand_z | Isotrope Optimierung/L-BFGS-B versus z-only mit fixierten XY/Kontakten und linearer Lösung | Beide bewahren; Energie-/Längen-/Kontaktresiduen separat prüfen. |
| D: historical_fits und alte figures.py | Verdichtungs-/SEM-Parameterstudien und reproduzierbare Altstände | Nur mit fachlicher Freigabe entfernbar; Provenienz und alte Resultatreproduktion vorher sichern. |
| E: Joint BSE/SE, iterative fibres, cylinder-Renderer, Apartment | Zusatzinformation, Modellvergleich bzw. Benchmark; Apartment verwendet cm/m statt nm | Keine Löschfreigabe; Nutzung und Validierungswert entscheiden. Zylinderzweig besitzt einen vorhandenen Validierungstest. |

Reproduzierbarkeit ist durch explizite Seeds in zahlreichen Generator-/BD-Aufrufen und Known-answer-Tests teilweise vorbereitet. Ein Seed allein garantiert bei GPU, Numba, Prozessparallelität und Versionswechsel keine bitweise Gleichheit. Benötigt werden toleranzbasierte Wiederholungsprüfungen, Hardware-/Backendangaben, mehrere Seeds sowie getrennte statistische und systematische Unsicherheiten. Hessian/Laplace, Profil-Likelihood, Renderer-Ziehungen, Seed-Variation und Mess-SD sind verschiedene Unsicherheitsbegriffe und dürfen nicht zu einem beliebigen ±-Wert verschmolzen werden.

## Architektur- und Qualitätsbewertung

| Kriterium | Bewertung und Begründung | Konfidenz |
|---|---|---|
| Separation of Concerns / SRP | Kernmodule bereits nach Physik, Geometrie, Rendering, Fit und Statistik getrennt; Pipeline/GUI/Figuren mischen Ablauf, I/O und Berechnung teilweise | hoch |
| DRY | Mehrere kleine belegte Wiederholungen; wissenschaftliche Varianten dominieren die scheinbare Redundanz | hoch für Kandidaten, mittel für Gesamturteil |
| Kapselung / Modularität | Nachbarimporte, sys.path und mutierbares C/B erzeugen implizite Verträge | hoch |
| Lesbarkeit / Wartbarkeit | Umfangreiche fachliche Moduldocstrings und Herkunftskommentare positiv; große Kapitel-/GUI-Dateien und generische Namen erschweren Navigation | mittel |
| Typisierung / Dokumentation | config.polymer_volume_fraction typisiert; viele numerische öffentliche Funktionen ohne Annotation. Einheiten häufig im Namen/Docstring, Arrayformen und Fehlerverträge uneinheitlich | hoch für Beispiele, mittel für Gesamtheit |
| Testbarkeit | Wertvolle analytische/synthetische Tests; Vermischung mit GPU und lokalen Integrationen erschwert minimale Installation | mittel; Lauf unbekannt |
| Reproduzierbarkeit | Gepinnte Anforderungen und Seeds positiv; fehlende Abhängigkeiten, lokale Daten/Repos, Cacheidentität und Gerätewahl begrenzen Portabilität | hoch |
| Öffentliche API | Kein klar dokumentierter stabiler Export-/Versionsvertrag; direkte Modulnutzung und Skriptimporte sind faktische API | mittel |
| Packaging | Flat-Package vorhanden, aber kein Build-/Metadatenvertrag und keine Lizenz/CI | hoch |

PEP 8 dient als Stilreferenz, nicht als Ersatz für wissenschaftliche Tests: [Original](https://peps.python.org/pep-0008/). PEP 257 empfiehlt Docstrings für öffentliche Module/Objekte: [Original](https://peps.python.org/pep-0257/). Eine spätere pyproject.toml sollte Buildsystem und Projektmetadaten explizit definieren, orientiert an [PEP 621](https://peps.python.org/pep-0621/) und dem [aktuellen Packaging Guide](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/). Konkrete aktuelle Lizenzmetadaten nach dem Guide wählen; in diesem Audit keine Konfigurationsdatei erzeugt.

## Zielarchitektur – Vorschlag, nicht umgesetzt

~~~text
pyproject.toml
README.md
LICENSE                         # Nutzerentscheidung
.gitignore
src/hydrosim/                   # vorhandene Kernmodule zuerst unverändert
    recon/                      # bestehende fachliche Unterteilung erhalten
tests/                          # Known-answer, Integration, Architektur logisch gruppieren
examples/                       # wenige synthetische Beispiele ohne private Messdaten
scripts/
    reconstruction/             # run, calibrate, validate, report, interactive
    network_expansion/          # generate, expand, report
    diffusion/                  # simulate, fit_parameters, dynamic, report
    additional/                 # print_models, apartment, historical_sem_fit falls gewünscht
docs/                           # Methodik, Datenverträge, Reproduktion, Herkunft
.github/workflows/              # CPU-Build/Tests; GPU gesondert
~~~

Dies übernimmt den bereits vorliegenden [anwendungsbezogenen Entwurf](../proposal_application_layout.md): 12 Hauptstartskripte und bis zu 3 Zusatzstartskripte. Es ist kein Zwang, alle bisherigen Dateien sofort zusammenzufassen. Ein src-Umzug und eine semantische Skriptkonsolidierung sind getrennte Schritte. Bibliotheksmodule brauchen gegenwärtig keine zusätzliche service/repository/factory-Schicht.

Öffentliche Kern-API zunächst klein dokumentieren: Netzwerkparameter/Netzwerkerzeugung, Distanzfeld, Geometrie, BD/SPT sowie rekonstruierbares Bild mit expliziten Metadaten. Bestehende Implementierungen behalten; Exporte erst nach Prüfung der tatsächlichen Nutzer festlegen. Neue Ergebnis-/Konfigurationsklassen nur einführen, wenn sie konkret globale Abhängigkeiten oder unklare Dictionaryverträge ersetzen; keine Pflichtabstraktion.

pyproject: Python-Unterstützung (zunächst vorhandenes 3.12-Profil prüfen), Buildbackend, Name/Version, direkte Laufzeitabhängigkeiten, getrennte optionale GPU-/GUI-/Integrationsanforderungen und Dev-Werkzeuge. Vollständige gepinnte Reproduktionsumgebung zusätzlich erhalten; requirements nicht blind zu direkten API-Abhängigkeiten erklären. Nachbar-Repositories mit Versionsbeleg und Installation/Adapter dokumentieren, ohne sie zu verändern. Beispiele sollen ohne E:/H: und ohne privaten Font lauffähig sein.

Tests zunächst inhaltlich unverändert behalten. Spätere Gruppen: unit/known-answer ohne private Daten, GPU, externe Integrationen und Architektur. pytest-Marker/Fixtures erst in Implementierungsphase ergänzen. CI darf GPU-/Integrationsfälle nur ausdrücklich ausweisen; übersprungene Fälle nicht als vollständigen grünen Nachweis darstellen.

## Migrationsstrategie und Risiken je Änderung

| Änderung | Verhalten / Workflow / Wissenschaft | Abhängigkeiten und Regression | Automatisierung |
|---|---|---|---|
| M0 Referenzstand sichern | Niedrig; keine Neuberechnung/Cachelöschung | Quell-/Config-/Daten-/Nachbarcommit-Hashes, Suite, Beispieloutputs, Umgebung | weitgehend; Laufprüfung noch offen |
| M1 Metadaten/Dependencies/Build | Niedrig bis mittel; Installation kann Importreihenfolge beeinflussen | frische venv; Wheel installieren und von außerhalb Repo importieren; keine privaten Daten im Paket | teilweise; Lizenz/Version Nutzer |
| M2 physischer src-Umzug | Mittel; parents/sys.path, Multiprocessing und __module__/Pickle betroffen | alle 52 Datei-Einstiege, Spawn-Worker, alte Cache-/Objektladefälle, Architekturfixture neu begründet prüfen | Pfade automatisierbar; kein blindes Fixture-Neuschreiben |
| M3 reine Helfer-Deduplikation | Niedrig bis mittel; Globals/Closures können Ergebnisse verändern | Quantilrandfälle, Cropformen, Cachepfade, Logging, CPU/GPU-Kontext | nur kontextfreie A-Helfer nach Tests |
| M4 Skriptkonsolidierung 52 → maximal 15 | Mittel bis hoch; Varianten, Reihenfolge, Prozessisolation, Ausgabeorte | jede alte Variante einem neuen Ablauf zuordnen; Cache-/Datei-Manifest und numerische Resultate vergleichen | Pfadplan ja, Ablaufmigration manuell prüfen |
| M5 globale Config durch expliziten Kontext ersetzen | Hoch; Defaultbindung und Bilderreihenfolge können Ergebnisse ändern | zwei Pixelgrößen in umgekehrter Reihenfolge, parallele Prozesse, Device-Wechsel und Fitvergleich | nein, in kleinen separaten Änderungen |
| M6 Cache-Provenienz und Validierung | Mittel bis hoch; Neuaufbau verändert Laufzeit, kann alte Resultate ersetzen | Hit/Miss/Invalidierung, unterbrochener Schreibvorgang, Schema, unveränderte alte Caches | mechanische Metadaten teilweise; Versionsstrategie entscheiden |
| M7 Unsicherheiten/Identifizierbarkeit/Randfälle korrigieren | Hoch; wissenschaftliche Werte und Interpretation ändern sich | analytisch degeneriertes Exponentenmodell, ungültige Kovarianz, Null-D, leere Geometrien, periodisches Winding | nein; fachliche Freigabe nötig |
| M8 neue Renderer-Eichung in Serie | Hoch; alle Folgewerte und Ergebnisgenerationen betroffen | synthetische Wahrheit, alte/neue Fits, Schicht-/Poren-/Transportvergleich, getrennte Cachegeneration | nein; separater Modellauftrag |
| M9 Historisches/Experimentelles entfernen | Hoch für Reproduktion und externe Nutzer | Aufruf-/Dokumentations-/Resultatnachweis, archivierter reproduzierbarer Stand | **nicht freigegeben** |
| M10 CI/Beispiele/Dokumentation | Niedrig; falsche Testselektion kann Sicherheit vortäuschen | CPU-Minimum, GPU separat, synthetischer End-to-end-Lauf, Paketinhalt | nach festgelegter Umgebung gut |

Reihenfolge M0 → M1 → M2 → M3/M10 → M4 → M5/M6. M7/M8/M9 nur separat nach Nutzerentscheidung. Jede Phase eigener überprüfbarer Diff; Formeln/Schwellwerte/Fitziele nicht zugleich mit Pfaden ändern. Rollback über vorherigen Stand plus getrennte Cachegeneration, niemals alte Messdaten/Resultate überschreiben.

Notwendige spätere Werkzeugläufe (hier nicht ausgeführt): .venv\Scripts\python.exe -m pytest tests -s; Ruff zunächst F/E/I ohne --fix und mit dokumentierten Projekt-Ausnahmen; Vulture als Kandidatenliste, nicht Löschliste; Python-AST für vollständige Scope-/Import-/Def-Erfassung. Toolversionen, Exitcodes und vollständige Logs außerhalb wissenschaftlicher Ergebnisdaten dokumentieren. Für src-Migration Fixture-/Pfadtests bewusst umstellen, bekannte wissenschaftliche Antworten nicht an neue Resultate anpassen.

## Offene Entscheidungen und Restprüfungen

1. Lizenz und Rechte für portierten Code, Nachbar-Integrationen und publizierbare Beispieldaten festlegen; keine rechtliche Prüfung erfolgt.
2. Historische Fits, Zylindervergleich, Joint/iterative Zweige und Apartment weiter öffentlich unterstützen? Keine Löschung vor Entscheidung.
3. Fehlende Eichung: Resultate in Fit-Einheiten zulassen oder strikt als ungültig kennzeichnen? Kein Ersatzmaßstab ohne Freigabe.
4. Exponentenfit: identifizierbare Kombination berichten oder einen Parameter aus externer Information fixieren? Separate c/xi-Werte nicht als unabhängige Messgrößen darstellen.
5. Fehlergewichtung und ungültige Kovarianz: welches wissenschaftliche Ausgabe-/Abbruchverhalten gilt?
6. Periodisches Winding versus endliches Face-Spanning als Zielmessgröße sowie Behandlung leerer Geometrien entscheiden.
7. Neue akzeptierte Renderer-Eichung in Serie übernehmen? Bleibt separater Auftrag.
8. GPU-/CPU-Unterstützung und akzeptierte numerische/statistische Regressionstoleranzen festlegen; keine Schwellen hier erfunden.
9. Laufzeitprüfung, Ruff/Vulture/AST, externer Import-/Zyklusgraph, vollständige Variablen-/Importnutzung und echte Testcoverage stehen technisch aus. Dieser Bericht ist ein umfassendes **statisches Audit mit ausgewiesenen Prüfgrenzen**, kein vollständiges Laufzeit- oder Validitätszertifikat.

Der übermittelte Auftrag bricht nach „Markiere Implementierungen, deren Entfernung oder Zusammenführung“ ab. Vorsorglich sind alle wissenschaftlich riskanten Zusammenführungen/Entfernungen oben ausdrücklich gesperrt bzw. entscheidungsbedürftig markiert; ein fehlender nachfolgender Auftragsteil wurde nicht erfunden.
