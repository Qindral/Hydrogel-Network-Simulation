# Bisherige SEM-Verdichtungsfits, für Reproduzierbarkeit erhalten

Aktuelle Implementierungen; Aufruf direkt aus der Datei, ohne Konsolenargumente.
Parameter und Ausgabepfade: hydrosim/config.py. Die mathematischen Funktionen bleiben unverändert.

| Skript | Art | Zweck |
|---|---|---|
| [network_states.py](network_states.py) | Historischer Rechenlauf | Full pipeline for two network states (compute stage): wet phi = c / rho = 1.48 % (20 mg/mL, 1.35 g/cm^3), the hydrated gel sem_fit phi = q * 1.48 % with the best-fitting q and Lp o… |
| [sem_parameter_fit.py](sem_parameter_fit.py) | Historischer Rechenlauf | Fit of the network parameters against the measured SEM pore analysis (compute stage). |
| [sem_parameter_refine.py](sem_parameter_refine.py) | Historischer Rechenlauf | Refinement of the SEM fit (compute stage), after sem_parameter_fit.py showed that (a) the loose category matches at q ~ 20 and the restrictive one at q ~ 30, and (b) the shape targ… |

Datenabhängigkeiten und Reihenfolge: [Skriptführer](../README.md).
Funktionen und Zuständigkeiten: [Architektur](../../docs/architecture.md).
