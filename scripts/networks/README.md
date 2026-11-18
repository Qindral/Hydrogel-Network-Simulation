# Netzwerkerzeugung, Kalibrierung und kombinierte Geometrieläufe

Aktuelle Implementierungen; Aufruf direkt aus der Datei, ohne Konsolenargumente.
Parameter und Ausgabepfade: hydrosim/config.py. Die mathematischen Funktionen bleiben unverändert.

| Skript | Art | Zweck |
|---|---|---|
| [apartment_dummy.py](apartment_dummy.py) | Rechenlauf | Dummy cube (user, 2026-10-28): an apartment of rooms (3-17 m^2, 2.60 m high) connected by doors instead of fibrils, run through the same pore and diffusion tools as the hydrogel; p… |
| [cube_calibration.py](cube_calibration.py) | Rechenlauf | Calibration of the network generator against the measured 20 mg/mL images (user, 2026-10-12: volume fraction as the dry measured sample, contact rules may change for more contacts … |
| [cube_measured.py](cube_measured.py) | Rechenlauf | 3D cube of the measured 20 mg/mL network and the original program on it (docs/task_network_from_sem.md; user, 2026-10-12: no swelling or shrinking, i.e. the SEM network is the gel … |

Datenabhängigkeiten und Reihenfolge: [Skriptführer](../README.md).
Funktionen und Zuständigkeiten: [Architektur](../../docs/architecture.md).
