# AGENTS.md / CLAUDE.md

Guidance for AI coding agents working in this repository. `AGENTS.md` and `CLAUDE.md` are
identical on purpose; when one is edited, copy the change to the other.

## Start here

Read `PLAN.md` first: it holds the current state, the active task (with the user's verbatim
assignment in `docs/`), open questions to the user and the next steps. Update it when a step is done.

## Purpose

Simulation of a fibrillar hydrogel (20 mg/mL peptide/protein gel, fibril diameter
12.5 ± 0.75 nm): periodic 3D network (port of the 3D-print generator), simulated SEM
cross-sections of CPT samples, HyPoPy pore analysis of those images, 3D pore geometry,
Brownian-dynamics diffusion of particles, and the fit of the network parameters against the
measured SEM pore analysis.

## Rules

1. The other repositories are read-only. `../HyPoPy` and `../Hydrogel-Data-Analysis` are
   imported (sys.path), never edited. If their behaviour has to differ, re-implement it here and
   say so in the docstring.
2. Measured data (SEM TIFFs on E:/H:, HyPoPy result folders) is read-only.
3. Pore measurements of SEM images, simulated or measured, use HyPoPy's own functions
   (`hydrosim/hypopy_bridge.py`), never a re-implementation.
4. No fallback values for physical parameters. Every parameter lives in `hydrosim/config.py`
   with its origin: `# decided by user, YYYY-MM-DD`, `# from <source>` or
   `# PROPOSED, not approved`.
5. New numerical code gets a test with a known answer in `tests/test_validation.py` before it is
   used on the hydrogel. Run `.venv\Scripts\python.exe -m pytest tests -s`.
6. Results, figures and caches go to
   `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation`,
   never into the repository. Figures follow `../Hydrogel-Data-Analysis/Styleguide_Figures_Dissertation.md`
   (helpers in `hydrosim/plotting.py`).
7. Scripts in `scripts/` run from the file (`if __name__ == "__main__":`), no console arguments.
   Compute scripts write caches, `figures.py` only reads them.
8. Decisions about models, thresholds and fit targets belong to the user; list open ones in the
   end-of-task report.

## Layout

```
hydrosim/
  config.py         parameters with origin
  network.py        periodic fibril network (port of 3D_Print_Hydrogel)
  sem.py            SEM cross-section: exact ray cast, SE signal, detector model, truth masks
  segmentation.py   geometry-informed loose/restrictive thresholds (max IoU)
  hypopy_bridge.py  HyPoPy functions (read-only import), calibrated OME-TIFF writer
  reference.py      measured reference (HyPoPy run 20261008_205336), appearance statistics
  field.py          exact distance-to-surface field (GPU near field + exact kNN far field)
  geometry.py       3D pore sizes: local thickness, throat (percolation), accessible volume
  diffusion.py      Brownian dynamics on the GPU, Phillips/Brinkman hydrodynamic factor
  plotting.py       style-guide helpers
  recon/            SEM rod renderer: data, model, renderer, score, optimize, report (iteration 1);
                    centerlines, sparse, tiles, report_full (whole image)
scripts/
  sem_parameter_fit.py   sweep of densification q and persistence length vs the measured SEM
  network_states.py      full pipeline for the hydrated and the SEM-fitted network
  figures.py             figures and workbook (consumer)
  sem_parameter_refine.py finer fit: top-layer depth, preprocessing sensitivity, two scores
  sem_rod_calibration_iter1.py  rod renderer calibration on segmented crops (output: RECON_OUT)
  sem_rod_full_image.py  automatic centre lines + depth fit of the whole image (output: RECON_FULL_OUT)
tests/test_validation.py known-answer tests
docs/                    verbatim task descriptions of the user
PLAN.md                  current state and next steps
```
