# Kontrollierte Umsetzung des Refactoring-Plans

Nutzerauftrag, 15.11.2026: Repository-Migration in logisch und technisch getrennten Schritten. Prioritäten: bestehendes Verhalten; vollständige eindeutige Workflow-Zuordnung; Nachweis vor Entfernung unter Berücksichtigung dynamischer/externer Aufrufe und historischer Reproduktion; keine unnötigen Fassaden/Hilfsmodule; tatsächlich ausgeführte Validierung jedes Schritts mit Dateien/Funktionen, alten/neuen Pfaden, Abhängigkeiten, Ergebnissen und offenen Risiken.

Reihenfolge: (1) Referenz sichern und Tests ausführen; (2) Installation/Metadaten; (3) Bibliothek unverändert nach src; (4) Importe/Serialisierung/Workflows prüfen; (5) Skripte schrittweise konsolidieren; (6) Redundanzen kontrolliert bereinigen; (7) Veröffentlichungsvoraussetzungen prüfen. Wissenschaftliche Änderungen separat dokumentieren. Abschließend vollständige Bilanz jeder ursprünglichen Python-Datei mit Ziel oder begründeter Entfernung.

Dies ist eine Zusammenfassung des Auftrags; der vollständige Wortlaut steht in der Sitzung. Kein Auftrag zur Modelländerung oder Veröffentlichung.
