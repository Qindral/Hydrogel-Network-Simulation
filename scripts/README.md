# scripts

Three folders. Every script runs from the file (`.venv\Scripts\python.exe scripts\<folder>\<name>.py`), without
console arguments; compute scripts cache their stages, figure and summary scripts only read results.

| Folder | Content |
|---|---|
| `1_reconstruction/` | **Main pipeline**: 2D SEM image → 3D reconstruction → 3D pore size → final evaluation |
| `2_parameters_visualisation/` | further parameters of the reconstruction (joint BSE + SE depth, iterative fibres, truth check), figures, printed models |
| `3_cube_diffusion_hypopy/` | calibrated 3D cube, HyPoPy on cross-sections and thresholds, diffusion (BD, SPT-like, Amsden, dynamic network), first densification fit |

## 1 Main pipeline: 2D SEM image → 3D reconstruction → 3D pore size → final evaluation

`1_reconstruction/run_pipeline.py` runs the steps in this order (each cached; a rerun only computes what is missing).

```
measured CPT SEM images (read-only, RECON_BATCH_IN; crops with manual polylines of image 013)
  │
  │ 1a sem_rod_calibration_iter1.py    rod renderer (Gaussian stroke, brightness vs depth) calibrated on the
  │                                    segmented crops of image 013                       → RECON_OUT
  │ 1b sem_rod_full_image.py           automatic centre lines + depth fit of the whole image 013 → RECON_FULL_OUT
  │ 1c sem_rod_full_recalibration.py   renderer recalibrated on the whole image, depth scale from the
  │                                    X crossings (fibril 9 nm), fibrils, persistence length
  ▼
2  sem_rod_batch.py                    3D reconstruction of every CPT image: centre lines, depth z(s) of every rod,
  │                                    visible depth, fibrils, Lp → RECON_BATCH_OUT/<image>, summary.csv
  │                                    (GAP: network_statistics_20mg.json, read by step 4, is written by no script;
  │                                    it comes from a direct call of recon/report_batch.network_statistics)
  ▼
3  sem_rod_pores3d.py                  3D pore size of the reconstructed visible layer (local thickness, largest
  │                                    sphere, porosity) + HyPoPy 2D of the same image → RECON_BATCH_OUT/pores3d.json
  ▼
4  sem_final_evaluation.py             table per image, mean ± SD of the 20 mg/mL BSE images, figure
                                       (3D pore-size distributions, 3D vs HyPoPy 2D) → RECON_BATCH_OUT/final_evaluation
```

**One image, interactive:** `1_reconstruction/sem_interactive.py` (window). Open an SEM image → reconstruct (step 2
for this image, GPU, cached; or open a finished reconstruction folder) → sliders for fibril thickness d, fibril length
(joining distance across gaps, minimum length) and z scaling → 3D view (matplotlib, pyvista tubes) → 3D pore size of
the current setting (step 3), table of all settings, save. Post-processing without refit: `hydrosim/recon/interactive.py`;
with the default settings it reproduces `sem_rod_pores3d.py` exactly. Output OUTPUT_ROOT/single_image/<image>.
Resolution profiles: "CPT (nm)" and "Lyo (µm)" for lyophilised samples (chosen from the pixel size, LYO_PIXEL_MIN_NM).
Lyo is reconstructed in model units in which a strand of LYO_STRAND_THICKNESS_NM (1 µm, PROPOSED) plays the role of the
9 nm fibril, so every length parameter of the CPT method scales with the strand; allowed fibril length 12–300 µm
(LYO_LENGTH_RANGE_NM, user). The FEI data bar of the lyophilised images is cut off (pipeline.load_image).

## 2 Further parameters and visualisation

| Script | What | Needs |
|---|---|---|
| `sem_joint_bse_se.py` | joint BSE (T1) + SE (T2) depth fit of all image pairs on the crop: q, depth | 1 (batch) |
| `sem_joint_summary.py` | pooled depth scale per pixel size of the joint fits | `sem_joint_bse_se.py` |
| `sem_fibres_iterative.py` | iterative fibres of one pair (link, length limits, BIC pruning) | `sem_joint_bse_se.py` |
| `sem_fibres_convergence.py` | convergence check of the last fibre iteration | `sem_fibres_iterative.py` |
| `sem_synthetic_check.py` | synthetic SEM of a generator network → reconstruction → comparison with the truth | 1c |
| `sem_print_model.py` | STL of the reconstructed SEM image (plate, engraving, rods, pillars) | `sem_fibres_iterative.py` |
| `cube_print.py` | printable cube (rod 4 mm, edge 200 mm) | `3/cube_measured.py` |
| `cube_print_pores.py` | printed cubes (rod 5 mm / mean pore 2 cm) + pore network of the piece | `3/cube_measured.py` |
| `figures_cube.py` | figures + workbook of the calibrated cube | folder 3 |
| `figures_complete_run.py` | figures of the complete run on the cube | `3/cube_complete_run.py` |
| `figures_cube_particles.py` | figures of the parameter-defined cube and its particles | `3/cube_particles.py` |
| `figures_apartment_dummy.py` | figures of the apartment dummy, apartment vs hydrogel D/D0 | `3/apartment_dummy.py` |
| `figures.py` | figures of the first densification fit (kept for the record) | `3/network_states.py` |

## 3 Cube, HyPoPy, diffusion

```
cube_calibration.py         generator network calibrated against the reconstruction statistics (folder 1)
  ▼
cube_measured.py            calibrated cube: 3D pores, print check, BD diffusion, synthetic SEM + HyPoPy
  ├─ cube_uncertainty.py    seeds and calibration ranges
  ├─ cube_complete_run.py   cross-sections x/y/z → HyPoPy, 3D pores, SPT-like diffusion (six sizes)
  ├─ amsden_fit.py          D/D0, exponent n, Amsden fit (cube and measured SPT)
  ├─ spt_comparison.py      simulated D/D0 vs measured SPT, phi scan
  ├─ diffusion_match.py     network (phi, fibril length) matched to the measured diffusion (uses amsden_fit.py)
  │   └─ diffusion_match_loc.py  the same with the measured localisation error
  ├─ diffusion_match_chapter.py  fibril d 10 / 20 nm, phi matched to the Amsden fit of the data chapter (user's pipeline with
  │   motion blur, uses cube_complete_run.cross_sections) → 2/figures_diffusion_chapter.py
  ├─ cube_particles.py     cube from parameters (SIM_CUBE_* in config.py), chosen particle sizes: pores, BD, SPT-like, Amsden
  │                        → 2/figures_cube_particles.py (needs no other cache)
  └─ dynamic_scan.py        jittering network with dynamic bonds vs rigid scaffold
apartment_dummy.py          dummy cube: apartment of rooms and doors (APT_*), same pore and BD tools, D/D0 vs the hydrogel
                            → 2/figures_apartment_dummy.py
threshold_rule_sensitivity.py, threshold_user_rule.py   HyPoPy threshold rules on measured and synthetic images
sem_parameter_fit.py → sem_parameter_refine.py → network_states.py   first densification fit (kept for the record)
```
