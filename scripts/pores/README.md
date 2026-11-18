# Poren der SEM-Schicht und HyPoPy-Schwellenauswertung

Aktuelle Implementierungen; Aufruf direkt aus der Datei, ohne Konsolenargumente.
Parameter und Ausgabepfade: hydrosim/config.py. Die mathematischen Funktionen bleiben unverändert.

| Skript | Art | Zweck |
|---|---|---|
| [sem_rod_pores3d.py](sem_rod_pores3d.py) | Rechenlauf | 3D pore sizes (largest inscribed sphere / local thickness) of the reconstructed 20 mg/mL CPT images, compared with HyPoPy's 2D local thickness of the same images (reference run). R… |
| [threshold_user_rule.py](threshold_user_rule.py) | Rechenlauf | HyPoPy with the threshold rule derived from the user's own thresholds (2026-10-13, config THRESH_USER_THRESHOLDS, THRESH_STRICT_RADIUS_NM, THRESH_LOOSE_*): the 7 measured 20 mg/mL … |

Datenabhängigkeiten und Reihenfolge: [Skriptführer](../README.md).
Funktionen und Zuständigkeiten: [Architektur](../../docs/architecture.md).

Zusätzliche Varianten werden in der verbliebenen Startdatei ausgewählt: [Migrationsbilanz](../../docs/migration_2026-11-15/migration_ledger.md).
