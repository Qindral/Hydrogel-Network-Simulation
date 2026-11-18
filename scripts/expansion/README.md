# Isotrope und z-Expansion mit nachgelagertem Transport

Aktuelle Implementierungen; Aufruf direkt aus der Datei, ohne Konsolenargumente.
Parameter und Ausgabepfade: hydrosim/config.py. Die mathematischen Funktionen bleiben unverändert.

| Skript | Art | Zweck |
|---|---|---|
| [expansion_diffusion.py](expansion_diffusion.py) | Rechenlauf | Diffusion through the expanded gel (user, 2026-11-10, docs/task_data_chapter_expansion.md: "dem Aufblähen wie die Partikel durch das Gel diffundieren"). Reads the expanded SEM cube… |
| [expansion_network.py](expansion_network.py) | Rechenlauf | Artificial expansion of the network (user, 2026-11-10, docs/task_data_chapter_expansion.md), geometry part (hydrosim/expand.py). |
| [expansion_z.py](expansion_z.py) | Rechenlauf | Expansion of the reconstructed network along z only (user, 2026-11-11: "eine Version, in der nur z aufgebläht wird. Das ist plausibel. Die Parameter, die man aus dem SEM-Bild herau… |

Datenabhängigkeiten und Reihenfolge: [Skriptführer](../README.md).
Funktionen und Zuständigkeiten: [Architektur](../../docs/architecture.md).

Zusätzliche Varianten werden in der verbliebenen Startdatei ausgewählt: [Migrationsbilanz](../../docs/migration_2026-11-15/migration_ledger.md).
