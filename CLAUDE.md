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
7. Scripts in `scripts/<folder>/` run from the file (`if __name__ == "__main__":`), no console arguments.
   Compute scripts write caches, figure and summary scripts only read them. Scripts import the repository
   with `parents[2]`; an import from another script folder adds that folder to `sys.path` explicitly.
8. Decisions about models, thresholds and fit targets belong to the user; list open ones in the
   end-of-task report.

## Layout

```
hydrosim/
  config.py         parameters with origin
  network.py        periodic fibril network (port of 3D_Print_Hydrogel), optional adhesion at crossings
  sem.py            SEM cross-section: exact ray cast, SE signal, detector model, truth masks
  segmentation.py   loose/restrictive thresholds (max IoU) and the user's threshold rule from fibril axes
  hypopy_bridge.py  HyPoPy functions (read-only import), calibrated OME-TIFF writer
  reference.py      measured reference (HyPoPy run 20261008_205336), appearance statistics
  field.py          exact distance-to-surface field (GPU near field + exact kNN far field)
  geometry.py       3D pore sizes: local thickness, throat (percolation), accessible volume, pore network (SNOW)
  diffusion.py      Brownian dynamics on the GPU, Phillips/Brinkman hydrodynamic factor
  spt.py            simulated SPT tracks evaluated with the user's MSD pipeline (D, anomalous exponent)
  dynamic.py        Monte Carlo of a jittering network with dynamic bonds and hard spheres (numba)
  apartment.py      dummy geometry: periodic apartment of rooms and doors (cm), distance field for the same tools
  plotting.py       style-guide helpers
  printmodel.py     printable models: distance fields of plate, engraving, text, rods, pillars; watertight STL
  recon/            SEM rod renderer: data, model, renderer, score, optimize, report (iteration 1);
                    centerlines, sparse, tiles, report_full (whole image); scale, fibrils, report_recal
                    (depth scale, fibrils); pipeline, report_batch (all CPT images); pores3d (3D pores of
                    the visible layer); synthetic, truthcheck (synthetic SEM of a network, check vs truth);
                    joint (joint BSE + SE depth fit), fibres_iter (iterative fibres: link, length limits, BIC pruning);
                    interactive (post-processing of one image: thickness, fibril length, z scale, pores; unit scale for Lyo)
scripts/                 three folders, order and dependencies in scripts/README.md
  1_reconstruction/      MAIN PIPELINE 2D SEM image -> 3D reconstruction -> 3D pore size -> final evaluation
    run_pipeline.py              runs the steps below in order (each in its own process, cached)
    sem_rod_calibration_iter1.py 1a rod renderer calibrated on segmented crops (output: RECON_OUT)
    sem_rod_full_image.py        1b automatic centre lines + depth fit of the whole image (output: RECON_FULL_OUT)
    sem_rod_full_recalibration.py 1c renderer recalibration, depth scale, fibrils on the whole image
    sem_rod_batch.py             2  reconstruction of all CPT images (output: RECON_BATCH_OUT)
    sem_rod_pores3d.py           3  3D pore sizes of the reconstructed visible layers
    sem_final_evaluation.py      4  final evaluation (consumer): table, 20 mg BSE mean, figure
    sem_interactive.py           one image in a window (profiles CPT nm / Lyo µm): reconstruct, sliders d / fibril
                                 length / z scale, 3D view, pores
  2_parameters_visualisation/  further parameters of the reconstruction, figures, printed models
    sem_joint_bse_se.py          joint BSE (T1) + SE (T2) depth fit of all pairs on the crop (output: RECON_JOINT_OUT)
    sem_joint_summary.py         joint fits of all pairs: q, pooled depth scale per pixel size
    sem_fibres_iterative.py      iterative fibre reconstruction of one pair, 4 iterations (output: FIBRE_OUT)
    sem_fibres_convergence.py    convergence check of the last fibre iteration (more L-BFGS blocks)
    sem_synthetic_check.py       synthetic SEM of a network -> reconstruction -> comparison with the truth
    sem_print_model.py           STL of the reconstructed SEM image: plate, engraving, label, rods, pillars
    cube_print.py                printable cube (rod 4 mm, edge 200 mm), STL (imports 3/cube_measured.write_stl)
    cube_print_pores.py          printed cubes (rod 5 mm / mean pore 2 cm, 12 cm) + pore network of the piece
    figures_cube.py              figures and workbook of the calibrated network (consumer)
    figures_complete_run.py      figures of the complete run (consumer)
    figures.py                   figures of the first densification fit (consumer, kept for the record)
    figures_diffusion_chapter.py figures and table of diffusion_match_chapter (consumer)
    figures_cube_particles.py    figures of cube_particles (consumer)
    figures_apartment_dummy.py   figures of apartment_dummy, apartment vs hydrogel D/D0 (consumer)
  3_cube_diffusion_hypopy/     calibrated cube, HyPoPy, diffusion
    cube_calibration.py          generator calibration against the reconstruction statistics (CUBE_CAL_POINTS)
    cube_measured.py             3D cube with the calibrated network: geometry, print check/STL, diffusion, SEM
    cube_uncertainty.py          pores and diffusion over seeds and the calibration ranges of phi and Lp
    cube_complete_run.py         cross-sections -> HyPoPy, 3D pores, SPT-like diffusion (6 sizes)
    amsden_fit.py                normalised D/D0, exponent n and Amsden fit, simulated cube and measured SPT
    spt_comparison.py            simulated D/D0 vs the measured SPT diffusion; phi scan as swelling diagnostic
    diffusion_match.py           network (phi, fibril length) matched to the measured SPT diffusion
    diffusion_match_loc.py       the same with the measured localisation error
    diffusion_match_chapter.py   network (fibril d 10 / 20 nm, phi) matched to the Amsden fit of the data chapter, 3D + HyPoPy pores
    cube_particles.py            cube from parameters (SIM_CUBE_*), chosen particle sizes: 3D + HyPoPy pores, long-time BD,
                                 SPT-like tracks through the user's pipeline, Amsden fit
    apartment_dummy.py           dummy cube: apartment (rooms 3-17 m^2, doors), particles 1-100 cm, pores, mesh size, D/D0
    dynamic_scan.py              dynamic network scan (jitter x bond-opening probability) vs rigid scaffold
    threshold_rule_sensitivity.py loose threshold vs depth of the 'first fibril layer'
    threshold_user_rule.py       HyPoPy with the rule derived from the user's own thresholds, all images
    sem_parameter_fit.py         first fit: densification q and persistence length vs the measured SEM
    sem_parameter_refine.py      finer fit: top-layer depth, preprocessing sensitivity, two scores
    network_states.py            full pipeline for the hydrated and the SEM-fitted network
tests/test_validation.py known-answer tests
docs/                    verbatim task descriptions of the user
PLAN.md                  current state and next steps
README.md                pipeline, decisions, order to reproduce
```
