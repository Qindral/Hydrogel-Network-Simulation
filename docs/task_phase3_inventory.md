# PHASE 3: Scientific Workflow Consolidation & Repository Refactoring

## Rolle und Zielsetzung

Du agierst als Senior Python Software Architect mit Spezialisierung auf Scientific Software Engineering, numerische Simulation, Reproduzierbarkeit und Open-Source-Software.

Das Repository `hydrosim` wurde bereits teilweise modernisiert. Die wissenschaftlichen Bibliotheksmodule befinden sich unter `src/hydrosim/`. Package-Metadaten, Installation, Tests und grundlegende Continuous Integration wurden eingerichtet.

Die verbleibende Aufgabe besteht darin, die historisch gewachsene Skriptlandschaft in eine übersichtliche, konsistente und reproduzierbare Workflow-Architektur zu überführen.

**Primäres Ziel:** Eine kleine Anzahl klar definierter und konfigurierbarer Workflows, die sämtliche wissenschaftlich relevanten Funktionen der bisherigen Skripte abdecken.

**Sekundäres Ziel:** Reduzierung von Redundanzen, Vereinheitlichung von Ausführungswegen und Verbesserung der langfristigen Wartbarkeit.

Eine Reduktion der ungefähr 50 Startdateien auf 12–15 Einstiegspunkte dient ausschließlich als Orientierung und darf nicht zulasten der wissenschaftlichen Funktionalität erfolgen.

---

## 1. Vorhandenen Migrationsstand vollständig erfassen

Lies zunächst die vorhandene Architektur- und Migrationsdokumentation, insbesondere:

- Repository-Audit und Funktionsinventar
- `migration_ledger.md`
- `migration_ledger.json`
- `REFACTORING_REPORT.md` beziehungsweise den vorhandenen Migrationsbericht
- `TARGET_ARCHITECTURE.md`
- `MIGRATION_PLAN.md`
- `pyproject.toml`
- Bestehende Tests und Referenz-Fixtures

Verwende die tatsächlichen Dateien im Repository als maßgebliche Quelle. Frühere Dokumentationen können einen älteren Zustand beschreiben.

Erfasse:

1. Alle aktuell vorhandenen ausführbaren Python-Skripte.
2. Ihre Einstiegspunkte.
3. Ihre Aufrufabhängigkeiten.
4. Ihre Eingabeparameter.
5. Ihre Ausgabeformate und Ergebnisverzeichnisse.
