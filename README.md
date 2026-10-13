# Hydrogel-Network-Simulation

Simulation of the fibrillar 20 mg/mL peptide/protein hydrogel: from SEM images of critical-point-dried (CPT)
samples to a 3D fibre network, its pores, the diffusion of particles in it and a printable model.

The current state, open questions and the next steps are in `PLAN.md`; the user's assignments and answers,
verbatim, in `docs/`. Guidance for coding agents: `AGENTS.md` (= `CLAUDE.md`).

## Pipeline

```
SEM images (CPT, read-only)
  │  sem_rod_full_recalibration.py, sem_rod_batch.py      centre lines + depth of every fibril (rod renderer)
  ▼
reconstructed visible layer per image  ── network statistics, 3D pores of the layer (sem_rod_pores3d.py)
  │
  │  cube_calibration.py   generator network → synthetic SEM image (same renderer) → same reconstruction;
  │                        volume fraction and persistence length chosen so that the synthetic image gives
  │                        the statistics of the measured images
  ▼
calibrated network (hydrosim/network.py, periodic)
  │  cube_measured.py      3D pore sizes (largest inscribed sphere, throat), print check + STL,
  │                        Brownian-dynamics diffusion × Brinkman factor, synthetic SEM + HyPoPy
  │  cube_print.py         printable cube (rod 4 mm, edge 200 mm), STL
  │  cube_uncertainty.py   seeds and calibration ranges
  │  spt_comparison.py     simulated D/D0 vs the measured SPT diffusion (20 mg/mL)
  ▼
figures_cube.py            figures (dissertation style guide) and workbook, reads results only
```

Earlier stages (crop calibration `sem_rod_calibration_iter1.py`, whole image `sem_rod_full_image.py`, the first
densification fit `sem_parameter_fit.py` / `sem_parameter_refine.py` / `network_states.py` / `figures.py`) are kept
for the record.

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

## Current result (2026-10-13, details in PLAN.md)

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
  (reconstructions of the SEM images: `E:\Daten Promotion Sicherung\SEM\CPT\Rekonstruktion_*`), never into the repository.
- Scripts run from the file (`python scripts/<name>.py`), without console arguments; compute scripts write caches,
  figure scripts only read them.

## Order to reproduce

1. `scripts/sem_rod_batch.py` (reconstruction of all CPT images; needs the recalibrated renderer of image 013)
2. `scripts/sem_rod_pores3d.py`
3. `scripts/cube_calibration.py` (points in `CUBE_CAL_POINTS`), `scripts/threshold_rule_sensitivity.py` (optional)
4. `scripts/cube_measured.py`, `scripts/cube_print.py`, `scripts/cube_uncertainty.py`, `scripts/spt_comparison.py`
5. `scripts/figures_cube.py`
