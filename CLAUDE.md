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
   (`src/hydrosim/hypopy_bridge.py`), never a re-implementation.
4. No fallback values for physical parameters. Every parameter lives in `src/hydrosim/config.py`
   with its origin: `# decided by user, YYYY-MM-DD`, `# from <source>` or
   `# PROPOSED, not approved`.
5. New numerical code gets a test with a known answer in `tests/test_validation.py` before it is
   used on the hydrogel. Run `.venv\Scripts\python.exe -m pytest tests -s`.
6. Results, figures and caches go to
   `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation`,
   never into the repository. Figures follow `../Hydrogel-Data-Analysis/Styleguide_Figures_Dissertation.md`
   (helpers in `src/hydrosim/plotting.py`).
7. Scripts run from the file. Three consolidated report entrypoints accept documented
   --mode profiles; other scripts retain original file/environment invocation.
   See WORKFLOW_MIGRATION_MATRIX.md. Keep process/global/device-state contracts.
   Reports read caches, except documented pooled Joint fits and HyPoPy example maps.
   Import installed hydrosim; do not restore the pre-src layout.
8. Decisions about models, thresholds and fit targets belong to the user; list open ones in the
   end-of-task report.

## Layout

```text
src/hydrosim/       scientific implementations; stable imports hydrosim.*
  recon/            initialization, rendering, depth fit, uncertainty, structure, reports
  printing/         print models + BSE/SE joint fit and iterative fibres they print (own area, 2026-12-10)
scripts/            47 migrated entrypoints (52 workflow variants) + 2 added 2026-11-20 + 2 added 2026-11-24 (tests/fixtures/workflow_additions.json)
  reconstruction/   Torch (V1) pipeline, calibration, GUI; Gauss (V3) batch occlusion_batch.py
  validation/       diagnostics and synthetic checks
  networks/         generators and calibrated cubes
  expansion/        isotropic/z expansion; diffusion variants in expansion_diffusion.py
  diffusion/        BD/SPT and transport fits
  pores/            slab pores; both threshold workflows in threshold_user_rule.py
  analysis/         chapter crops and parameter comparisons
  figures/          cache reports; network_report and transport_report profiles
  printing/         printable models; BSE/SE joint fit and iterative fibres feeding sem_print_model (2026-12-10)
  historical_fits/  reproducible historical densification workflows
  netzwerke/        Torch (V1, archive) / Gauss (V3, standard) networks, comparison, diffusion lambda series (2026-12-10)
  grafiken_data/    figures and tables of the Data chapter (alle_grafiken.py)
  grafiken_methoden/ figures and text of the Methods chapter (alle_grafiken.py)
  auswertung_dez/   December 2026 dissertation figures (4.18-4.28 changes, 3D view, figure rules; _dez.py) (2026-12-17)
tests/              known-answer, architecture and portable migration contracts
docs/               methods, tasks and complete migration ledger
examples/           synthetic example without private data
obsolete/           retired scripts, renderers and their tests (not run, not maintained; see obsolete/README.md)
pyproject.toml      package/build metadata
PLAN.md             current state and next steps
```

Exact old/new workflow paths: docs/migration_2026-11-15/migration_ledger.md.
Install before running files: `.venv\Scripts\python.exe -m pip install --no-deps --no-build-isolation -e .`.
Unchanged scientific parameters, assumptions and cache destinations remain in src/hydrosim/config.py.

## Phase 3 contracts (2026-11-16)

WORKFLOW_INVENTORY.md, WORKFLOW_MIGRATION_MATRIX.md, WORKFLOW_ARCHITECTURE.md and
WORKFLOW_REGRESSION_REPORT.md are authoritative for current entrypoints. Dated audit
inventories are historical snapshots. reconstruction/report.py provides final/joint modes.
Do not execute production workflows as routing tests.
