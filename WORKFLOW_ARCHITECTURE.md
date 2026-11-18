# Wissenschaftliche Workflow-Architektur

Stand 2026-11-16. Die src-Migration bleibt erhalten. 52 ursprüngliche Varianten sind in 47 Studien-Startdateien erreichbar; die Zahl 12–15 wurde zugunsten nachgewiesener Verhaltensgleichheit nicht erzwungen. Vollständige Aufrufe und individuelle Entscheidungen: [Matrix](WORKFLOW_MIGRATION_MATRIX.md), [Verträge](WORKFLOW_INVENTORY.md).

## Tatsächlich konsolidierte Einstiegspunkte

Aus Repositorywurzel, mit installiertem hydrosim und den bisherigen lokalen Integrationen:

~~~powershell
.venv\Scripts\python.exe scripts/reconstruction/report.py --mode final
.venv\Scripts\python.exe scripts/reconstruction/report.py --mode joint
.venv\Scripts\python.exe scripts/figures/network_report.py --mode calibrated
.venv\Scripts\python.exe scripts/figures/network_report.py --mode complete
.venv\Scripts\python.exe scripts/figures/transport_report.py --mode particles
.venv\Scripts\python.exe scripts/figures/transport_report.py --mode chapter
~~~

Ohne Modus gelten final, calibrated beziehungsweise particles. Die CLI wählt ausschließlich das bestehende Parameter-/Ergebnisprofil; keine neuen physikalischen Defaults. Die sechs tatsächlichen Implementierungen wurden integriert, keine Weiterleitung auf alte Dateien und kein universeller Dispatcher eingeführt.

| Einstieg | Eingang / Ausgang und Besonderheit |
|---|---|
| reconstruction/report.py final | RECON_BATCH_OUT/network_statistics_20mg.json und pores3d.json -> final_evaluation/{CSV,JSON,PDF}; reine Auswertung |
| reconstruction/report.py joint | RECON_JOINT_OUT, Kreuzungsdaten und Fitcaches -> summary_pairs.json; berechnet gepoolte Skalenfits erneut |
| figures/network_report.py calibrated | CACHE_DIR/cube_<CUBE_STATE>_*.pkl und Referenzstatistik -> bisheriges figures_cube-Verzeichnis und Workbook |
| figures/network_report.py complete | complete_run-Ergebnisse und Beispiele -> bisheriges figures-Verzeichnis; echte HyPoPy-Local-Thickness-Karten |
| figures/transport_report.py particles | OUTPUT_ROOT/cube_particles/<SIM_CUBE_NAME> -> bisherige Partikelabbildungen |
| figures/transport_report.py chapter | OUTPUT_ROOT/diffusion_match_chapter -> bisherige Scan-/Endabbildungen und Tabelle |

Die genauen Pfadbindungen/Dateinamen stehen in den Quellverträgen und den sechs Exportvergleichen. Keine Ausgabe wurde unter neuem generischem Namen versteckt.

## Fachliche Grenzen

- reconstruction: Kalibrierung, BSE-Ganzbild, Re-Kalibrierung, Batch, Joint, iterative Fibrillen, Konvergenz und GUI bleiben fachlich getrennt.
- networks und expansion: Generator/Statistik und isotrope/z-Expansion. Die lineare z-Expansion ist kein Parameteralias des isotropen Optimierungsproblems.
- diffusion: starre BD, bewegliches Monte-Carlo-Netz, SPT-Auswertung, Messdaten-Matching und Ensembleunsicherheit sind unterschiedliche Verfahren.
- pores: begrenzte SEM-Slabs und 2D-HyPoPy-Schwellenanalyse unterscheiden sich von periodischer Würfelgeometrie.
- figures und analysis: Berichte bleiben von Erzeugung ihrer Eingangscaches getrennt. Joint-Summary und Complete-Bericht enthalten die ausdrücklich genannten Nachberechnungen.
- historical_fits, printing und apartment: historische Modelle, Druckgeometrien und anderer Einheitenbenchmark bleiben eigene Varianten.

Bereits vorher integrierte Varianten bleiben erreichbar: HYDROSIM_THRESHOLD_WORKFLOW=user_rule/sensitivity und HYDROSIM_EXPANSION_WORKFLOW=isotropic/z. Diese Umgebungswahl wurde nicht zugleich durch ein neues Konfigurationssystem ersetzt.

## Bibliothekscode und Zustand

Mathematik bleibt unter src/hydrosim. Vier bestehende Report-Helfer (user_amsden, density, rebin, kr) wurden ohne Formeländerung in das bereits vorhandene transport_analysis.py integriert; die doppelte user_amsden-Implementierung existiert dort einmal. Der gesamte ursprüngliche Bibliotheksinhalt ist als bytegleicher Präfix geschützt. Bekannte Histogrammantwort vor Verwendung am Ergebnisdatensatz tatsächlich getestet.

Die drei Berichtsdateien enthalten zusammengehörige, benannte Varianten. Kein neues Bibliotheks-/Fassadenmodul, keine generische Workflowklasse. Die beiden verschiedenen fig_pores-Funktionen heißen jetzt fig_pores und fig_sections_pores; keine Gleichsetzung ihrer wissenschaftlichen Inhalte.

Die Pipeline bleibt sechs Prozesse lang und bricht beim ersten Fehler ab. Nur der letzte Aufruf ist report.py --mode final. Batch behält spawn pro Bild. Gerätewahl, globale Pixelparameter, Cacheprüfungen und Thread-Umgebung der Rechenworkflows bleiben unverändert.

Beim Rekonstruktionsbericht ist plotting erst für die finale Abbildung erforderlich. Die bisherige stdout-/Warnungsinitialisierung der Joint-Summary erfolgt nur im Joint-Modus. So werden keine neuen Warnungsfilter auf den Finalmodus übertragen.

## Reproduzierbarkeit und Grenzen

Referenzstand inklusive vorhandener Änderungen extern gesichert; Branch refactor/scientific-workflows-phase3-20261116. Manifest und Sicherungsort in docs/workflow_consolidation_2026-11-16. Inputdateien der sechs Vergleiche nach SHA-256 identisch, Ausgabe ausschließlich in getrennte Prüfverzeichnisse umgeleitet. Caches wurden für diese Ergebnisverbraucher absichtlich gelesen; dies ist kein frischer BD-/Rekonstruktionslauf.

Konfigurationsschema, Produktionscache-Struktur, Optimierer und Referenztoleranzen wurden nicht geändert. RECON_ITER1_OUT/Seg2 und historisches RECON_OUT bleiben unterschiedliche Kalibrierungsquellen. network_statistics_20mg.json ist zusätzliche Eingangsvoraussetzung; Batch-main erzeugt diese Datei nicht automatisch.

Die portable CI prüft Installation, Quell-/Routingverträge und Beispiel. GPU-, private Messdaten-, GUI- und externe Integrationsprüfungen bleiben davon getrennt. Veröffentlichung bleibt bis zur Lizenz-/Rechteklärung und portabler Bereitstellung der externen Integrationen offen.

## Auswirkungen auf bisherige Aufrufe

Die sechs ersetzten Skriptdateien sind entfernt. Externe Batchdateien oder Imports dieser Skripte müssen auf die Matrixziele beziehungsweise benannten run-Funktionen umgestellt werden; es gibt bewusst keine zusätzlichen Kompatibilitätsfassaden. Die Paketimporte hydrosim.* bleiben erhalten. Aufrufe aus anderen Repositories konnten hier nicht vollständig inventarisiert oder ausgeführt werden.
