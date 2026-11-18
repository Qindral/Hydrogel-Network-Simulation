# Hydrogel-Network-Simulation

Simulation of the fibrillar 20 mg/mL peptide/protein hydrogel: from SEM images of critical-point-dried (CPT)
samples to a 3D fibre network, its pores, the diffusion of particles in it and a printable model.

The current state, open questions and the next steps are in `PLAN.md`; the user's assignments and answers,
verbatim, in `docs/`. Guidance for coding agents: `AGENTS.md` (= `CLAUDE.md`).

## Installation (2026-11-15)

Python 3.12 ist lokal geprüft. In der bestehenden Referenzumgebung:

~~~powershell
.venv\Scripts\python.exe -m pip install --no-deps --no-build-isolation -e .
~~~

Für eine neue Umgebung: `python -m pip install -e ".[reconstruction,cuda,interactive,spt,test]"`.
Dies ist eine Anleitung; eine vollständige Neuauflösung dieser Umgebung wurde nicht getestet.
Für GPU-PyTorch ist der zur Referenzumgebung passende CUDA-Index erforderlich.
HyPoPy und Hydrogel-Data-Analysis bleiben separat bereitgestellte Integrationen.
Messdaten und wissenschaftliche Caches werden nicht mitgeliefert.

Bibliothekscode liegt unter `src/hydrosim/`; Importnamen bleiben `hydrosim.*`.
Im editable Checkout bleiben Repository- und Nachbarpfade gleich. Bei Wheel-Installation muss
`HYDROSIM_REPO_ROOT` auf den ursprünglichen Projekt-/Datenkonfigurations-Checkout zeigen.
Physikalische Werte und ihre Herkunft bleiben in `src/hydrosim/config.py`.

[Migrationsbilanz aller 113 ursprünglichen Python-Dateien](docs/migration_2026-11-15/migration_ledger.md)
und [Validierung / offene Veröffentlichungspunkte](docs/migration_2026-11-15/report.md).
52 Workflows bleiben in 47 Startdateien erhalten; sechs weitere Varianten wurden in drei Berichtsdateien konsolidiert.
Aktuelle [Architektur](WORKFLOW_ARCHITECTURE.md), [Aufrufmatrix](WORKFLOW_MIGRATION_MATRIX.md),
[Verträge](WORKFLOW_INVENTORY.md) und [Regressionen](WORKFLOW_REGRESSION_REPORT.md).
Die portable CI prüft Paket-/Migrationsverträge; die volle Suite benötigt CUDA und lokale Integrationen.
Es wurde keine Lizenz ausgewählt und nichts veröffentlicht.

## Aufbau und Einstieg (2026-11-15)

Die Skripte sind nach Aufgabe geordnet: reconstruction, expansion, diffusion, pores,
networks, analysis, figures, printing und validation. Frühere Verdichtungsfits liegen
unter historical_fits.

- [Skriptführer und Reihenfolge](scripts/README.md)
- [Architektur / Zuständigkeiten](docs/architecture.md)
- [Funktionszugänge](src/hydrosim/README.md) und [Funktionsindex](docs/function_index.md)
- [Katalog der tatsächlichen Skriptimplementierungen](docs/script_catalog.md)

Der Hauptlauf startet mit:

~~~powershell
.venv\Scripts\python.exe scripts/reconstruction/run_pipeline.py
~~~

Rekonstruktion: Initial Guess → Rendering ↔ z placement → Struktur- und Porenauswertung.
Die Startwert-, Renderer-, Tiefenfit- und Unsicherheitsdefinitionen liegen in ihren tatsächlichen
Implementierungsmodulen. Gemeinsame Transport- und Querschnittsauswertungen stehen in der Bibliothek.
Die numerischen Implementierungen, Parameter, Cache-Namen und Ergebnisordner bleiben
unverändert. Die Implementierungen liegen direkt in den Fachordnern; zusätzliche Weiterleitungen sind entfernt. Bekannte methodische
und Reproduktionslücken sind im Architekturführer ausdrücklich aufgeführt.

## Key modelling decisions (user)

| Topic | Decision | Date |
|---|---|---|
| Fibril thickness | 9 nm | 2026-10-12 |
| Swelling / shrinking between gel and CPT sample | none: the SEM network is the gel network | 2026-10-12 |
| Volume fraction | as the dry measured sample (calibrated against the reconstruction) | 2026-10-12 |
| Contact rules of the generator | may change (adhesion at crossings tested, not needed) | 2026-10-12 |
| Visible layer of the SEM image | 60 nm, about 3 fibre layers | 2026-10-13 |
| HyPoPy thresholds | restrictive: through pores, no fibre in the visible layer; loose: only the first fibre layer is solid | 2026-10-12/13 |
| Persistence length | 450 nm (from the calibration) | 2026-10-13 |
| Printed model | rod 4 mm, cube 20 × 20 × 20 cm | 2026-10-13 |
| Concentrations | 20 mg/mL only | 2026-10-13 |

Every parameter with its origin is in `hydrosim/config.py` (`decided by user`, `from <source>`, `PROPOSED`).

## Historical result (2026-10-13, details in PLAN.md)

Calibrated network: φ = 0.115, Lp = 450 nm, 9 nm fibrils, visible SEM layer 60 nm. The synthetic SEM image
reproduces the network statistics of the 7 measured 20 mg/mL images (all within 1.6 SD) and the restrictive
HyPoPy pores. 3D pores 37 nm (throat 35 nm); D/D0 0.31 at 10 nm, 0.09 at 20 nm, < 0.01 at 35 nm. The measured
SPT diffusion (D/D0 0.18 at 35 nm, 0.095 at 50 nm) matches only φ ≈ 3.5 %: open question whether the gel shrinks
during critical-point drying (about 3× in volume).

## Rules that matter for results

- Measured data (SEM TIFFs, HyPoPy result folders, SPT results) and the other repositories are read-only.
- Pore measurements of SEM images use HyPoPy's own functions (`hydrosim/hypopy_bridge.py`).
- Every numerical method has a known-answer test: `.venv\Scripts\python.exe -m pytest tests -s`.
- Results, caches and figures go to
  `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation`
  (reconstructions of the SEM images: `E:\Daten Promotion Sicherung\SEM Hydrogel\CPT\Rekonstruktion_*`, `config.SEM_DATA_ROOT`), never into the repository.
- Scripts run from the file (`python scripts/<folder>/<name>.py`), without console arguments; compute scripts write caches,
  figure scripts only read them.

## Order to reproduce

1. scripts/reconstruction/run_pipeline.py – vorhandene Schritte 1a–4; Voraussetzung der Netzwerksammlung für die finale Auswertung beachten.
2. scripts/networks/cube_calibration.py – Kalibrierpunkte aus CUBE_CAL_POINTS; optional scripts/pores/threshold_user_rule.py.
3. scripts/networks/cube_measured.py – kombinierter Cube-Lauf. Weitere Studien liegen in scripts/diffusion, Druckmodelle in scripts/printing.
4. Passende Cache-Consumer aus scripts/figures, z. B. network_report.py --mode calibrated und network_report.py --mode complete.
5. Datenkapitel: scripts/analysis/data_chapter_crops.py, benötigte Läufe aus scripts/expansion und scripts/analysis/diameter_comparison.py; danach scripts/figures/figures_data_chapter.py.

Detaillierte Voraussetzungen und Zuordnungen: [Skriptführer](scripts/README.md).
