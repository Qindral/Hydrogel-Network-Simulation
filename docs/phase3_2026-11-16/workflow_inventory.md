# Phase 3: tatsächlicher Workflowbestand am 16.11.2026

50 Startdateien unter scripts/ enthalten 52 eindeutig aufrufbare Workflowvarianten. Hinzu kommt das eigenständige Beispiel examples/periodic_coordinates.py. Alle 52 bisherigen Migrationszuordnungen sind gegen die tatsächlichen Startblöcke geprüft.

Alle 113 eigenen Python-Dateien wurden per AST eingelesen. Keine Produktionsworkflows importiert/ausgeführt. Keine Quell- oder Parameteränderung.

[Maschinenlesbares vollständiges Inventar](workflow_inventory.json) · [Abhängigkeitsübersicht](dependencies.md)

## Grenzen

Statische Import-/Aufruf- und I/O-Kandidaten beweisen keine Ausführung. Konfigurationslisten erfassen direkte Skriptverweise einschließlich Hilfsfunktionen; Bibliotheksdefaults und externe dynamische Analysen stehen zusätzlich am Zielcode. Pfadauflösung ist bewusst auf literale AST-Ausdrücke begrenzt. Ein nicht aufgelöster Wert ist kein physikalischer Ersatzwert.

## Übersicht

| Startdatei | Tatsächlicher Einstieg / Auswahl | Explizite Skriptabhängigkeiten |
|---|---|---|
| [scripts/analysis/data_chapter_crops.py](../../scripts/analysis/data_chapter_crops.py) | `main()` | `scripts/reconstruction/sem_rod_calibration_iter1.py` |
| [scripts/analysis/diameter_comparison.py](../../scripts/analysis/diameter_comparison.py) | `main()` | `scripts/diffusion/cube_particles.py` |
| [scripts/analysis/sem_final_evaluation.py](../../scripts/analysis/sem_final_evaluation.py) | `main()` |  |
| [scripts/analysis/sem_joint_summary.py](../../scripts/analysis/sem_joint_summary.py) | `main()` |  |
| [scripts/diffusion/amsden_fit.py](../../scripts/diffusion/amsden_fit.py) | `main()` |  |
| [scripts/diffusion/cube_complete_run.py](../../scripts/diffusion/cube_complete_run.py) | `main()` |  |
| [scripts/diffusion/cube_particles.py](../../scripts/diffusion/cube_particles.py) | `main()` | `scripts/diffusion/diffusion_match_chapter.py` |
| [scripts/diffusion/cube_uncertainty.py](../../scripts/diffusion/cube_uncertainty.py) | `main()` |  |
| [scripts/diffusion/diffusion_match.py](../../scripts/diffusion/diffusion_match.py) | `main()` |  |
| [scripts/diffusion/diffusion_match_chapter.py](../../scripts/diffusion/diffusion_match_chapter.py) | `main()` |  |
| [scripts/diffusion/diffusion_match_loc.py](../../scripts/diffusion/diffusion_match_loc.py) | `main()` | `scripts/diffusion/diffusion_match.py` |
| [scripts/diffusion/dynamic_scan.py](../../scripts/diffusion/dynamic_scan.py) | `main()` |  |
| [scripts/diffusion/spt_comparison.py](../../scripts/diffusion/spt_comparison.py) | `main()` |  |
| [scripts/expansion/expansion_diffusion.py](../../scripts/expansion/expansion_diffusion.py) | `main()` – `HYDROSIM_EXPANSION_WORKFLOW=isotropic` (Standard); `run_z()` – `HYDROSIM_EXPANSION_WORKFLOW=z` | `scripts/diffusion/cube_particles.py` |
| [scripts/expansion/expansion_network.py](../../scripts/expansion/expansion_network.py) | `main()` |  |
| [scripts/expansion/expansion_z.py](../../scripts/expansion/expansion_z.py) | `main()` | `scripts/expansion/expansion_network.py` |
| [scripts/figures/figures.py](../../scripts/figures/figures.py) | `main()` |  |
| [scripts/figures/figures_apartment_dummy.py](../../scripts/figures/figures_apartment_dummy.py) | `main()` |  |
| [scripts/figures/figures_complete_run.py](../../scripts/figures/figures_complete_run.py) | `main()` |  |
| [scripts/figures/figures_cube.py](../../scripts/figures/figures_cube.py) | `main()` |  |
| [scripts/figures/figures_cube_particles.py](../../scripts/figures/figures_cube_particles.py) | `main()` |  |
| [scripts/figures/figures_data_chapter.py](../../scripts/figures/figures_data_chapter.py) | `main()` |  |
| [scripts/figures/figures_diffusion_chapter.py](../../scripts/figures/figures_diffusion_chapter.py) | `main()` |  |
| [scripts/historical_fits/network_states.py](../../scripts/historical_fits/network_states.py) | `main()` |  |
| [scripts/historical_fits/sem_parameter_fit.py](../../scripts/historical_fits/sem_parameter_fit.py) | `main()` |  |
| [scripts/historical_fits/sem_parameter_refine.py](../../scripts/historical_fits/sem_parameter_refine.py) | `main()` | `scripts/historical_fits/sem_parameter_fit.py` |
| [scripts/networks/apartment_dummy.py](../../scripts/networks/apartment_dummy.py) | `main()` | `scripts/diffusion/diffusion_match_chapter.py` |
| [scripts/networks/cube_calibration.py](../../scripts/networks/cube_calibration.py) | `main()` |  |
| [scripts/networks/cube_measured.py](../../scripts/networks/cube_measured.py) | `main()` |  |
| [scripts/pores/sem_rod_pores3d.py](../../scripts/pores/sem_rod_pores3d.py) | `main()` |  |
| [scripts/pores/threshold_user_rule.py](../../scripts/pores/threshold_user_rule.py) | `main()` – `HYDROSIM_THRESHOLD_WORKFLOW=user_rule` (Standard); `run_sensitivity()` – `HYDROSIM_THRESHOLD_WORKFLOW=sensitivity` |  |
| [scripts/printing/cube_print.py](../../scripts/printing/cube_print.py) | `main()` | `scripts/networks/cube_measured.py` |
| [scripts/printing/cube_print_pores.py](../../scripts/printing/cube_print_pores.py) | `main()` |  |
| [scripts/printing/sem_print_model.py](../../scripts/printing/sem_print_model.py) | `main()` |  |
| [scripts/reconstruction/renderer_calibration_auto.py](../../scripts/reconstruction/renderer_calibration_auto.py) | `main()` |  |
| [scripts/reconstruction/renderer_calibration_image.py](../../scripts/reconstruction/renderer_calibration_image.py) | `main()` | `scripts/reconstruction/renderer_calibration_auto.py` |
| [scripts/reconstruction/run_pipeline.py](../../scripts/reconstruction/run_pipeline.py) | `main()` | `scripts/analysis/sem_final_evaluation.py`, `scripts/pores/sem_rod_pores3d.py`, `scripts/reconstruction/sem_rod_batch.py`, `scripts/reconstruction/sem_rod_calibration_iter1.py`, `scripts/reconstruction/sem_rod_full_image.py`, `scripts/reconstruction/sem_rod_full_recalibration.py` |
| [scripts/reconstruction/sem_fibres_convergence.py](../../scripts/reconstruction/sem_fibres_convergence.py) | `main()` | `scripts/reconstruction/sem_fibres_iterative.py` |
| [scripts/reconstruction/sem_fibres_iterative.py](../../scripts/reconstruction/sem_fibres_iterative.py) | `main()` | `scripts/reconstruction/sem_joint_bse_se.py` |
| [scripts/reconstruction/sem_interactive.py](../../scripts/reconstruction/sem_interactive.py) | `main()` |  |
| [scripts/reconstruction/sem_joint_bse_se.py](../../scripts/reconstruction/sem_joint_bse_se.py) | `main()` |  |
| [scripts/reconstruction/sem_rod_batch.py](../../scripts/reconstruction/sem_rod_batch.py) | `main()` |  |
| [scripts/reconstruction/sem_rod_calibration_iter1.py](../../scripts/reconstruction/sem_rod_calibration_iter1.py) | `main()` |  |
| [scripts/reconstruction/sem_rod_full_image.py](../../scripts/reconstruction/sem_rod_full_image.py) | `main()` |  |
| [scripts/reconstruction/sem_rod_full_recalibration.py](../../scripts/reconstruction/sem_rod_full_recalibration.py) | `main()` | `scripts/reconstruction/sem_rod_full_image.py` |
| [scripts/validation/detection_vs_manual.py](../../scripts/validation/detection_vs_manual.py) | `main()` |  |
| [scripts/validation/dummy_crop.py](../../scripts/validation/dummy_crop.py) | `main()` | `scripts/validation/detection_vs_manual.py` |
| [scripts/validation/position_refinement_test.py](../../scripts/validation/position_refinement_test.py) | `main()` |  |
| [scripts/validation/renderer_transfer_test.py](../../scripts/validation/renderer_transfer_test.py) | `main()` | `scripts/validation/detection_vs_manual.py` |
| [scripts/validation/sem_synthetic_check.py](../../scripts/validation/sem_synthetic_check.py) | `main()` |  |

## examples/periodic_coordinates.py

Synthetic periodic-coordinate example: no private data and no result files.

### Einstieg und Varianten

[examples/periodic_coordinates.py:15](../../examples/periodic_coordinates.py)

~~~python
if __name__ == '__main__':
    main()
~~~

### Funktionen und Klassen

- `main()` — Zeile 7

### Eingabeparameter / Konfiguration

Direkte Verweise auf hydrosim.config; kein vollständiger transitiver Defaultvertrag:

- `CUBE_L_NM` = `300.0` — `main`

Globale Pfad-/Dateibindungen und Defaults:


### Interne Skriptabhängigkeiten

Keine explizite Skriptkante erkannt; Daten-/Bibliotheksabhängigkeiten sind davon unabhängig.

### Ein-/Ausgaben und Formate

Quellzeilen und konkrete Ausdrücke; Pfadkontext siehe obige Bindungen. Serialisierung im Speicher im JSON gesondert erfasst.

Keine direkte Dateifunktion erkannt; delegierte Ausgaben über Bibliotheks-/Skriptaufrufe im JSON prüfen.

Datei-/Formatsignale im gesamten Skript (einschließlich lokal gebundener Pfade und delegierter Ausgabeziele; auch Docstring-Hinweise, daher Kandidaten):


### Importseiteneffekte / globaler Kontext

Keine bekannte Config-/Backendmutation durch die Suchregeln erkannt; keine Garantie von Nebenwirkungsfreiheit.

## scripts/analysis/data_chapter_crops.py

Crops for the data chapter (user, 2026-11-10, docs/task_data_chapter_expansion.md, second and third message): the user's square crops
(DATA_CHAPTER_CROPS) with the measured SEM image, the simulated (rendered) SEM image and the 3D model.

  demo     "DemonstrationsAusschnitt" 20mg_50nm_500kx_013-2.tif = crop 2 of iteration 1 (76 x 76 px, one hand-drawn polyline as ImageJ
           overlay), rendered with the final renderer of iteration 1 (RECON_OUT/cache/final_lin.pkl), depth profile of the rod
           (knots of crop_2.json)
  ladder   "Ausschnitt Ladder" and
  example  "Ausschnitt Example": crops of DATA_CHAPTER_IMAGE; their position in the original is found by template matching and must be
           pixel-identical (else the script stops). Measured image, simulated image of the whole-image reconstruction (Rekonstruktion_Batch,
           refit.pkl 'sim'), rods (x, y, depth in nm) and the X crossings inside the crop with their depth difference.
  ladder statistics: all X crossings of the 7 BSE images with their depth difference (fit frame and nm) and the depth-scale fit
           (scale.pkl: c, f, g, profile likelihood) of every image.
Everything is read from the reconstruction caches and the SEM files (read-only); output OUTPUT_ROOT/data_chapter/crops.npz + crops.json.
Figures: scripts/figures/figures_data_chapter.py.

### Einstieg und Varianten

[scripts/analysis/data_chapter_crops.py:155](../../scripts/analysis/data_chapter_crops.py)

~~~python
if __name__ == '__main__':
    main()
~~~

### Funktionen und Klassen

- `crop_hand_drawn()` — Zeile 40
- `batch_image(name)` — Zeile 68
- `locate(crop, image)` — Zeile 89
- `main()` — Zeile 98

### Eingabeparameter / Konfiguration

Direkte Verweise auf hydrosim.config; kein vollständiger transitiver Defaultvertrag:

- `DATA_CHAPTER_CROPS` = `{'demo': WindowsPath('E:/Daten Promotion Sicherung/SEM Hydrogel/CPT/Ausschnitte_Segmentiert/20mg_50nm_500kx_013-2.tif'), 'ladder': WindowsPath('E:/Daten Promotion Sicherung/SEM Hydrogel/CPT/20mg_50nm_350kx_011_Ladder.tif'), 'example': WindowsPath('E:/Daten Promotion Sicherung/SEM Hydrogel/CPT/20mg_50nm_350kx_011_Excample.tif')}` — `crop_hand_drawn`, `main`
- `DATA_CHAPTER_IMAGE` = `20mg_50nm_350kx_011` — `<module>`
- `EXPAND_IMAGES` = `['20mg_50nm_500kx_013', '20mg_50nm_500kx_009', '20mg_50nm_350kx_007', '20mg_50nm_350kx_011', '20mg_100nm_80kx_007', '20mg_100nm_80kx_011', '20mg_350nm_80kx_005']` — `main`
- `OUTPUT_ROOT` = `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation` — `<module>`
- `RECON_BATCH_IN` = `E:\Daten Promotion Sicherung\SEM Hydrogel\CPT` — `main`
- `RECON_BATCH_OUT` = `E:\Daten Promotion Sicherung\SEM Hydrogel\CPT\Rekonstruktion_Batch` — `batch_image`, `main`
- `RECON_CROP_ORIGIN` = `{1: [1138, 224], 2: [1029, 30], 3: [1404, 820], 4: [768, 180]}` — `main`
- `RECON_FIT_DEPTH_NM` = `33.0` — `crop_hand_drawn`
- `RECON_FULL_ENTRY_NM` = `22.0` — `batch_image`
- `RECON_FULL_SYS_SD_NM` = `1.5` — `main`
- `RECON_OUT` = `E:\Daten Promotion Sicherung\SEM Hydrogel\CPT\Rekonstruktion_Iteration1` — `crop_hand_drawn`
- `RECON_PIXEL_NM` = `0.539583` — `batch_image`, `crop_hand_drawn`
- `RECON_TRAIN_CROPS` = `[1, 2, 3]` — `crop_hand_drawn`

Globale Pfad-/Dateibindungen und Defaults:

- `OUT = C.OUTPUT_ROOT / 'data_chapter'` → `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation\data_chapter`
- `IMAGE = C.DATA_CHAPTER_IMAGE` → `20mg_50nm_350kx_011`

### Interne Skriptabhängigkeiten

- [scripts/reconstruction/sem_rod_calibration_iter1.py](../../scripts/reconstruction/sem_rod_calibration_iter1.py) — direct_call_candidate: scripts.reconstruction.sem_rod_calibration_iter1.rebuild, import_candidate: scripts.reconstruction.sem_rod_calibration_iter1

### Ein-/Ausgaben und Formate

Quellzeilen und konkrete Ausdrücke; Pfadkontext siehe obige Bindungen. Serialisierung im Speicher im JSON gesondert erfasst.

- Zeile 47, `crop_hand_drawn`, `read_candidate`: `pickle.load(open(C.RECON_OUT / 'cache' / 'noise.pkl', 'rb'))`; Format .pkl
- Zeile 47, `crop_hand_drawn`, `read`: `open(C.RECON_OUT / 'cache' / 'noise.pkl', 'rb')`; Format .pkl
- Zeile 49, `crop_hand_drawn`, `read_candidate`: `pickle.load(open(C.RECON_OUT / 'cache' / 'final_lin.pkl', 'rb'))`; Format .pkl
- Zeile 49, `crop_hand_drawn`, `read`: `open(C.RECON_OUT / 'cache' / 'final_lin.pkl', 'rb')`; Format .pkl
- Zeile 53, `crop_hand_drawn`, `read_candidate`: `tifffile.imread(C.DATA_CHAPTER_CROPS['demo'])`
- Zeile 57, `crop_hand_drawn`, `read_candidate`: `(C.RECON_OUT / 'crop_2.json').read_text(encoding='utf-8')`; Format .json
- Zeile 72, `batch_image`, `read_candidate`: `(d / 'summary.json').read_text(encoding='utf-8')`; Format .json
- Zeile 74, `batch_image`, `read_candidate`: `pickle.load(open(d / 'cache' / 'centrelines.pkl', 'rb'))`; Format .pkl
- Zeile 74, `batch_image`, `read`: `open(d / 'cache' / 'centrelines.pkl', 'rb')`; Format .pkl
- Zeile 75, `batch_image`, `read_candidate`: `pickle.load(open(d / 'cache' / 'calibration.pkl', 'rb'))`; Format .pkl
- Zeile 75, `batch_image`, `read`: `open(d / 'cache' / 'calibration.pkl', 'rb')`; Format .pkl
- Zeile 76, `batch_image`, `read_candidate`: `pickle.load(open(d / 'cache' / 'refit.pkl', 'rb'))`; Format .pkl
- Zeile 76, `batch_image`, `read`: `open(d / 'cache' / 'refit.pkl', 'rb')`; Format .pkl
- Zeile 101, `main`, `create_directory`: `OUT.mkdir(parents=True, exist_ok=True)`
- Zeile 124, `main`, `read_candidate`: `tifffile.imread(C.DATA_CHAPTER_CROPS[key])`
- Zeile 142, `main`, `read_candidate`: `pickle.load(open(C.RECON_BATCH_OUT / name / 'cache' / 'scale.pkl', 'rb'))`; Format .pkl
- Zeile 142, `main`, `read`: `open(C.RECON_BATCH_OUT / name / 'cache' / 'scale.pkl', 'rb')`; Format .pkl
- Zeile 150, `main`, `write_candidate`: `np.savez_compressed(OUT / 'crops.npz', **arrays)`; Format .npz
- Zeile 151, `main`, `write_candidate`: `(OUT / 'crops.json').write_text(json.dumps(meta, indent=1, default=float), encoding='utf-8')`; Format .json

Datei-/Formatsignale im gesamten Skript (einschließlich lokal gebundener Pfade und delegierter Ausgabeziele; auch Docstring-Hinweise, daher Kandidaten):

- Zeile 1: ` Crops for the data chapter (user, 2026-11-10, docs/task_data_chapter_expansion.md, second and third message): the user's square crops (DATA_CHAPTER_CROPS) with the measured SEM image, the simulated (rendered) SEM ima...`; .json, .md, .npz, .pkl, .tif
- Zeile 150: `crops.npz`; .npz
- Zeile 49: `final_lin.pkl`; .pkl
- Zeile 74: `centrelines.pkl`; .pkl
- Zeile 76: `refit.pkl`; .pkl
- Zeile 151: `crops.json`; .json
- Zeile 57: `crop_2.json`; .json
- Zeile 72: `summary.json`; .json
- Zeile 75: `calibration.pkl`; .pkl
- Zeile 47: `noise.pkl`; .pkl
- Zeile 142: `scale.pkl`; .pkl

### Importseiteneffekte / globaler Kontext

- Zeile 30: `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- Zeile 31: `sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'reconstruction'))`
- Zeile 32: `sys.path.insert(0, str(Path(__file__).resolve().parent))`
- Zeile 35: `sys.stdout.reconfigure(encoding='utf-8')`

## scripts/analysis/diameter_comparison.py

Fibril diameter comparison (user, 2026-11-10): the running fibril diameter 10 nm against 3, 7 and 14 nm, only for the mean pore size
(HyPoPy d_EDM on the geometric cross-sections, not local thickness) and xi of the Amsden fit of the simulation.

Every diameter is one cube of cube_particles.run. DIAM_CMP_MODE "same skeleton" (user, 2026-11-11): the network of chapter_d10
(SIM_CUBE_* parameters, d 10 nm, phi 4.29 %) is kept line by line and only every radius is scaled by d / 10 nm, so phi ~ d^2
(the volume fraction is measured again by Monte Carlo). Mode "same phi" (first run, 2026-11-10): a new network per d at phi
DIAM_CMP_PHI. Diameter sd DIAM_CMP_SD_REL x d, same particle list. d = 10 nm is the cube chapter_d10 in both modes (cached).
Output: OUTPUT_ROOT/cube_particles/chapter_skel_d<d> or chapter_d<d> (cube + particles, see cube_particles.py) and
OUTPUT_ROOT/diameter_comparison/diameter_comparison.json: per diameter phi, fibril length density, HyPoPy d_EDM (mean +- SD over the
cross-sections), xi of the Amsden fit of the long-time D/D0 and of the SPT-like K/D0, each with r_f = d / 2 (the user's _fit_xi) and
with the r_f of the user's script (fit_amsden). Figure: scripts/2_parameters_visualisation/figures_diameter_comparison.py.

### Einstieg und Varianten

[scripts/analysis/diameter_comparison.py:96](../../scripts/analysis/diameter_comparison.py)

~~~python
if __name__ == '__main__':
    main()
~~~

### Funktionen und Klassen

- `cfg_for(d)` — Zeile 42
- `skeleton_network(d)` — Zeile 52
- `row_of(d, s)` — Zeile 66
- `xi(key)` — Zeile 67, in `row_of`
- `main()` — Zeile 77

### Eingabeparameter / Konfiguration

Direkte Verweise auf hydrosim.config; kein vollständiger transitiver Defaultvertrag:

- `DIAM_CMP_D_NM` = `[10.0, 14.0, 7.0, 3.0]` — `main`
- `DIAM_CMP_MODE` = `same skeleton` — `cfg_for`, `main`
- `DIAM_CMP_PHI` = `0.0429` — `cfg_for`, `main`
- `DIAM_CMP_PORE` = `hypopy_edm` — `main`
- `DIAM_CMP_SD_REL` = `0.075` — `cfg_for`, `skeleton_network`
- `OUTPUT_ROOT` = `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation` — `<module>`, `main`, `skeleton_network`

Globale Pfad-/Dateibindungen und Defaults:

- `OUT = C.OUTPUT_ROOT / 'diameter_comparison'` → `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation\diameter_comparison`
- `D_REF = 10.0` → `10.0`

### Interne Skriptabhängigkeiten

- [scripts/diffusion/cube_particles.py](../../scripts/diffusion/cube_particles.py) — direct_call_candidate: scripts.diffusion.cube_particles.default_cfg, direct_call_candidate: scripts.diffusion.cube_particles.run, import_candidate: scripts.diffusion.cube_particles

### Ein-/Ausgaben und Formate

Quellzeilen und konkrete Ausdrücke; Pfadkontext siehe obige Bindungen. Serialisierung im Speicher im JSON gesondert erfasst.

- Zeile 58, `skeleton_network`, `read_candidate`: `pickle.load(open(path, 'rb'))`
- Zeile 58, `skeleton_network`, `read`: `open(path, 'rb')`
- Zeile 78, `main`, `create_directory`: `OUT.mkdir(parents=True, exist_ok=True)`
- Zeile 91, `main`, `write_candidate`: `(OUT / 'diameter_comparison.json').write_text(json.dumps({'mode': C.DIAM_CMP_MODE, 'phi_target': C.DIAM_CMP_PHI, 'pore': C.DIAM_CMP_PORE, 'rows': rows, 'measured': s['measured']}, indent=1, default=float), encoding='utf-8')`; Format .json

Datei-/Formatsignale im gesamten Skript (einschließlich lokal gebundener Pfade und delegierter Ausgabeziele; auch Docstring-Hinweise, daher Kandidaten):

- Zeile 1: ` Fibril diameter comparison (user, 2026-11-10): the running fibril diameter 10 nm against 3, 7 and 14 nm, only for the mean pore size (HyPoPy d_EDM on the geometric cross-sections, not local thickness) and xi of the A...`; .json
- Zeile 55: `network.pkl`; .pkl
- Zeile 91: `diameter_comparison.json`; .json

### Importseiteneffekte / globaler Kontext

- Zeile 27: `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- Zeile 28: `sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'diffusion'))`
- Zeile 29: `sys.path.insert(0, str(Path(__file__).resolve().parent))`
- Zeile 35: `sys.stdout.reconfigure(encoding='utf-8')`

## scripts/analysis/sem_final_evaluation.py

Final evaluation of the main pipeline 2D SEM image -> 3D reconstruction -> 3D pore size (consumer: reads the results
of sem_rod_batch.py and sem_rod_pores3d.py only, no refits). One row per reconstructed 20 mg/mL image: depth and
network of the visible layer (network_statistics_20mg.json), 3D pore size of the layer (pores3d.json: local thickness,
largest sphere, porosity) and HyPoPy's 2D local thickness of the same image (reference run, loose / restrictive).
Group mean +- SD over the 20 mg/mL BSE images (T1; as the batch report, the SE images are listed but not pooled).
Figure: volume-weighted 3D pore-size distribution per image and 3D mean vs HyPoPy 2D per image.

Runs from the file; output RECON_BATCH_OUT/final_evaluation (table CSV, JSON, figure PDF).

### Einstieg und Varianten

[scripts/analysis/sem_final_evaluation.py:102](../../scripts/analysis/sem_final_evaluation.py)

~~~python
if __name__ == '__main__':
    main()
~~~

### Funktionen und Klassen

- `load()` — Zeile 37
- `figure(t, pores)` — Zeile 54
- `main()` — Zeile 83

### Eingabeparameter / Konfiguration

Direkte Verweise auf hydrosim.config; kein vollständiger transitiver Defaultvertrag:

- `RECON_BATCH_OUT` = `E:\Daten Promotion Sicherung\SEM Hydrogel\CPT\Rekonstruktion_Batch` — `<module>`, `load`

Globale Pfad-/Dateibindungen und Defaults:

- `OUT = C.RECON_BATCH_OUT / 'final_evaluation'` → `E:\Daten Promotion Sicherung\SEM Hydrogel\CPT\Rekonstruktion_Batch\final_evaluation`
- `NETWORK_KEYS = ['D_vis_nm', 'phi_core', 'mesh_core_nm', 'segment_length_median_nm', 'fibril_length_median_nm', 'Lp3d_nm', 'node_degree_mean', 'ends_connected_fraction', 'contacts_per_um_fibre']` → `['D_vis_nm', 'phi_core', 'mesh_core_nm', 'segment_length_median_nm', 'fibril_length_median_nm', 'Lp3d_nm', 'node_degree_mean', 'ends_connected_fraction', 'contacts_per_um_fibre']`
- `PORE_KEYS = ['lt_mean_nm', 'lt_median_nm', 'lt_p10_nm', 'lt_p90_nm', 'largest_sphere_nm', 'porosity_core']` → `['lt_mean_nm', 'lt_median_nm', 'lt_p10_nm', 'lt_p90_nm', 'largest_sphere_nm', 'porosity_core']`
- `HYPOPY_KEYS = ['lt_mean_lose_nm', 'lt_mean_restriktiv_nm', 'pore_fraction_lose', 'pore_fraction_restriktiv']` → `['lt_mean_lose_nm', 'lt_mean_restriktiv_nm', 'pore_fraction_lose', 'pore_fraction_restriktiv']`

### Interne Skriptabhängigkeiten

Keine explizite Skriptkante erkannt; Daten-/Bibliotheksabhängigkeiten sind davon unabhängig.

### Ein-/Ausgaben und Formate

Quellzeilen und konkrete Ausdrücke; Pfadkontext siehe obige Bindungen. Serialisierung im Speicher im JSON gesondert erfasst.

- Zeile 38, `load`, `read_candidate`: `(C.RECON_BATCH_OUT / 'network_statistics_20mg.json').read_text(encoding='utf-8')`; Format .json
- Zeile 39, `load`, `read_candidate`: `(C.RECON_BATCH_OUT / 'pores3d.json').read_text(encoding='utf-8')`; Format .json
- Zeile 80, `figure`, `write_candidate`: `PL.save(fig, OUT / 'final_evaluation.pdf')`; Format .pdf
- Zeile 84, `main`, `read_candidate`: `load()`
- Zeile 88, `main`, `create_directory`: `OUT.mkdir(parents=True, exist_ok=True)`
- Zeile 89, `main`, `write_candidate`: `t.to_csv(OUT / 'final_evaluation_per_image.csv', sep=';', index=False)`; Format .csv
- Zeile 90, `main`, `write_candidate`: `(OUT / 'final_evaluation.json').write_text(json.dumps({'per_image': t.to_dict('records'), '20mg_bse': group}, indent=1, default=float), encoding='utf-8')`; Format .json

Datei-/Formatsignale im gesamten Skript (einschließlich lokal gebundener Pfade und delegierter Ausgabeziele; auch Docstring-Hinweise, daher Kandidaten):

- Zeile 1: ` Final evaluation of the main pipeline 2D SEM image -> 3D reconstruction -> 3D pore size (consumer: reads the results of sem_rod_batch.py and sem_rod_pores3d.py only, no refits). One row per reconstructed 20 mg/mL ima...`; .json
- Zeile 89: `final_evaluation_per_image.csv`; .csv
- Zeile 80: `final_evaluation.pdf`; .pdf
- Zeile 90: `final_evaluation.json`; .json
- Zeile 38: `network_statistics_20mg.json`; .json
- Zeile 39: `pores3d.json`; .json

### Importseiteneffekte / globaler Kontext

- Zeile 24: `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- Zeile 28: `sys.stdout.reconfigure(encoding='utf-8')`

## scripts/analysis/sem_joint_summary.py

Summary of the joint BSE + SE fits of all pairs on the crop (sem_joint_bse_se.py). A crop has few X crossings, so the
depth scale c of a single crop is poorly determined; here c is also fitted to the pooled crossings (all pairs, and per
pixel size, PROPOSED), each image keeping its own top depth z_top: D_vis = (D_fit - z_top) c of the BSE signal ((q_fit D_fit - z_top) c for the
swapped pairs, whose knots are in the frame of the SE image). Reference: the whole-image fit of
013/014 (170 crossings). Output RECON_JOINT_OUT/summary_pairs.json. Runs from the file; only reads the fit results.

### Einstieg und Varianten

[scripts/analysis/sem_joint_summary.py:92](../../scripts/analysis/sem_joint_summary.py)

~~~python
if __name__ == '__main__':
    main()
~~~

### Funktionen und Klassen

- `crossings(res, pk)` — Zeile 29
- `main()` — Zeile 40
- `pooled(keys)` — Zeile 67, in `main`

### Eingabeparameter / Konfiguration

Direkte Verweise auf hydrosim.config; kein vollständiger transitiver Defaultvertrag:

- `RECON_FIBRIL_THICKNESS_NM` = `9.0` — `main.pooled`
- `RECON_FULL_ENTRY_NM` = `22.0` — `crossings`
- `RECON_FULL_LAW` = `lin` — `main`
- `RECON_FULL_SYS_SD_NM` = `1.5` — `main`
- `RECON_JOINT_CROP` = `[512, 768]` — `main`
- `RECON_JOINT_OUT` = `E:\Daten Promotion Sicherung\SEM Hydrogel\CPT\Rekonstruktion_BSE_SE` — `main`
- `RECON_JOINT_PAIRS` = `[['20mg_50nm_500kx_013', '20mg_50nm_500kx_014'], ['20mg_50nm_500kx_009', '20mg_50nm_500kx_010'], ['20mg_50nm_350kx_007', '20mg_50nm_350kx_008'], ['20mg_50nm_350kx_011', '20mg_50nm_350kx_012'], ['20mg_100nm_80kx_007', '20mg_100nm_80kx_008'], ['20mg_100nm_80kx_011', '20mg_100nm_80kx_012'], ['20mg_350nm_80kx_005', '20mg_350nm_80kx_006']]` — `main`
- `RECON_JOINT_PAIRS_SWAPPED` = `[['20mg_100nm_80kx_004', '20mg_100nm_80kx_003'], ['20mg_100nm_80kx_006', '20mg_100nm_80kx_005'], ['20mg_50nm_80kx_016', '20mg_50nm_80kx_015']]` — `main`
- `RECON_PIXEL_NM` = `0.539583` — `crossings`

Globale Pfad-/Dateibindungen und Defaults:


### Interne Skriptabhängigkeiten

Keine explizite Skriptkante erkannt; Daten-/Bibliotheksabhängigkeiten sind davon unabhängig.

### Ein-/Ausgaben und Formate

Quellzeilen und konkrete Ausdrücke; Pfadkontext siehe obige Bindungen. Serialisierung im Speicher im JSON gesondert erfasst.

- Zeile 49, `main`, `read_candidate`: `(d / 'joint_summary.json').read_text(encoding='utf-8')`; Format .json
- Zeile 50, `main`, `read_candidate`: `pickle.load(open(d / 'joint_result.pkl', 'rb'))`; Format .pkl
- Zeile 50, `main`, `read`: `open(d / 'joint_result.pkl', 'rb')`; Format .pkl
- Zeile 81, `main`, `read_candidate`: `(C.RECON_JOINT_OUT / '20mg_50nm_500kx_013__20mg_50nm_500kx_014' / 'joint_summary.json').read_text(encoding='utf-8')`; Format .json
- Zeile 84, `main`, `write_candidate`: `(C.RECON_JOINT_OUT / 'summary_pairs.json').write_text(json.dumps(out, indent=1, default=float), encoding='utf-8')`; Format .json

Datei-/Formatsignale im gesamten Skript (einschließlich lokal gebundener Pfade und delegierter Ausgabeziele; auch Docstring-Hinweise, daher Kandidaten):

- Zeile 1: ` Summary of the joint BSE + SE fits of all pairs on the crop (sem_joint_bse_se.py). A crop has few X crossings, so the depth scale c of a single crop is poorly determined; here c is also fitted to the pooled crossings...`; .json
- Zeile 84: `summary_pairs.json`; .json
- Zeile 50: `joint_result.pkl`; .pkl
- Zeile 81: `joint_summary.json`; .json
- Zeile 47: `joint_summary.json`; .json
- Zeile 49: `joint_summary.json`; .json

### Importseiteneffekte / globaler Kontext

- Zeile 22: `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- Zeile 25: `sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)`
- Zeile 26: `warnings.filterwarnings('ignore')`

## scripts/diffusion/amsden_fit.py

Normalised D_eff / D0, anomalous exponent n and Amsden fit of the pore size, for the simulated cube and the measured
20 mg/mL SPT data, the same way as Hydrogel-Data-Analysis MSD_Normalize_Hydrogel_vs_Water.py (re-implemented here,
that file is read-only and plots on import of its main):

  D per file (perform_msd_analysis), mean and SD over files per size; ratio D_gel / D_water with Gaussian error
  propagation; nominal sizes > AMSDEN_IMMOBILE_NOMINAL_NM enter with ratio 0 (not fitted, the fit uses ratio > 0);
  x = DLS size (size_override_nm); Amsden D/D0 = exp(-pi ((r_s + r_f) / (xi + r_f))^2), r_s = d / 2,
  r_f = AMSDEN_RF_NM, curve_fit with sigma = errors, absolute_sigma False.

Simulation: tracks of the accessible sizes in the cube (hydrosim/spt.py, BD + Brinkman, 60 fps, SPT_SIM_FRAMES frames),
'water' = free diffusion with the same D0 and the same evaluation; the SPT_SIM_PARTICLES tracks are split into
SPT_SIM_GROUPS groups that play the role of files. Variants without and with the measured localisation error.
Output OUTPUT_ROOT/<CUBE_STATE>/complete_run/amsden (JSON, tracks, figure).

### Einstieg und Varianten

[scripts/diffusion/amsden_fit.py:181](../../scripts/diffusion/amsden_fit.py)

~~~python
if __name__ == '__main__':
    main()
~~~

### Funktionen und Klassen

- `simulate_groups(F, h, box, phi)` — Zeile 66
- `main()` — Zeile 107

### Eingabeparameter / Konfiguration

Direkte Verweise auf hydrosim.config; kein vollständiger transitiver Defaultvertrag:

- `AMSDEN_IMMOBILE_NOMINAL_NM` = `99.0` — `main`, `simulate_groups`
- `AMSDEN_RF_NM` = `4.0` — `main`
- `CACHE_DIR` = `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation\cache` — `main`
- `CUBE_D_MEAN_NM` = `9.0` — `main`, `simulate_groups`
- `CUBE_STATE` = `measured_20mg_D105` — `<module>`, `main`
- `FIELD_H_NM` = `1.0` — `main`
- `HYDRO_ANALYSIS_ROOT` = `C:\Users\Jonas\Documents\GitHub\Hydrogel-Data-Analysis` — `main`, `simulate_groups`
- `OUTPUT_ROOT` = `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation` — `<module>`
- `SPT_FILES_GEL` = `C:\Users\Jonas\Documents\GitHub\Hydrogel-Data-Analysis\hydro_analysis\MSD_Trackmate\cache\msd_20mg_files.pkl` — `main`
- `SPT_FILES_WATER` = `C:\Users\Jonas\Documents\GitHub\Hydrogel-Data-Analysis\hydro_analysis\MSD_Trackmate\cache\msd_d0_results.pkl` — `main`
- `SPT_FPS` = `60.0` — `simulate_groups`
- `SPT_MPP_UM` = `0.3` — `simulate_groups`
- `SPT_RESULT_FILE` = `C:\Users\Jonas\Documents\GitHub\Hydrogel-Data-Analysis\hydro_analysis\MSD_Trackmate\cache\msd_20mg_result.pkl` — `main`, `simulate_groups`
- `SPT_SIM_FRAMES` = `15` — `simulate_groups`
- `SPT_SIM_GROUPS` = `12` — `simulate_groups`
- `SPT_SIM_PARTICLES` = `2048` — `simulate_groups`

Globale Pfad-/Dateibindungen und Defaults:

- `OUT = C.OUTPUT_ROOT / C.CUBE_STATE / 'complete_run' / 'amsden'` → `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation\measured_20mg_D105\complete_run\amsden`

### Interne Skriptabhängigkeiten

Keine explizite Skriptkante erkannt; Daten-/Bibliotheksabhängigkeiten sind davon unabhängig.

### Ein-/Ausgaben und Formate

Quellzeilen und konkrete Ausdrücke; Pfadkontext siehe obige Bindungen. Serialisierung im Speicher im JSON gesondert erfasst.

- Zeile 72, `simulate_groups`, `read_candidate`: `pickle.load(open(C.SPT_RESULT_FILE, 'rb'))`
- Zeile 72, `simulate_groups`, `read`: `open(C.SPT_RESULT_FILE, 'rb')`
- Zeile 86, `simulate_groups`, `read_candidate`: `np.load(path)`
- Zeile 92, `simulate_groups`, `write_candidate`: `np.savez_compressed(path, gel=dg, water=dw)`
- Zeile 110, `main`, `create_directory`: `OUT.mkdir(parents=True, exist_ok=True)`
- Zeile 116, `main`, `read_candidate`: `pickle.load(open(C.CACHE_DIR / f'cube_{C.CUBE_STATE}_{st}.pkl', 'rb'))`; Format .pkl
- Zeile 116, `main`, `read`: `open(C.CACHE_DIR / f'cube_{C.CUBE_STATE}_{st}.pkl', 'rb')`; Format .pkl
- Zeile 130, `main`, `read_candidate`: `pickle.load(open(C.SPT_RESULT_FILE, 'rb'))`
- Zeile 130, `main`, `read`: `open(C.SPT_RESULT_FILE, 'rb')`
- Zeile 145, `main`, `write_candidate`: `(OUT / 'amsden.json').write_text(json.dumps(res, indent=1, default=float), encoding='utf-8')`; Format .json
- Zeile 177, `main`, `write_candidate`: `P.save(fig, OUT / 'deff_d0_and_exponent_amsden.pdf')`; Format .pdf

Datei-/Formatsignale im gesamten Skript (einschließlich lokal gebundener Pfade und delegierter Ausgabeziele; auch Docstring-Hinweise, daher Kandidaten):

- Zeile 82: `nm.npz`; .npz
- Zeile 145: `amsden.json`; .json
- Zeile 177: `deff_d0_and_exponent_amsden.pdf`; .pdf
- Zeile 116: `.pkl`; .pkl

### Importseiteneffekte / globaler Kontext

- Zeile 33: `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- Zeile 43: `sys.stdout.reconfigure(encoding='utf-8')`
- Zeile 44: `warnings.filterwarnings('ignore')`

## scripts/diffusion/cube_complete_run.py

Complete run on the calibrated cube (user, 2026-10-13): geometric cross-sections in x, y and z (pore = outside the
fibrils, no SEM grey image, no thresholds) -> HyPoPy local thickness and EDM pore size; comparison with the 3D pore
size of the volume (largest inscribed sphere, throat); SPT-like diffusion of the six DLS particle sizes evaluated with
the measured-data pipeline (hydrosim/spt.py): D and anomalous exponent, with and without the measured localisation error.
Reads the cube caches of cube_measured.py; output OUTPUT_ROOT/<CUBE_STATE>/complete_run.

### Einstieg und Varianten

[scripts/diffusion/cube_complete_run.py:113](../../scripts/diffusion/cube_complete_run.py)

~~~python
if __name__ == '__main__':
    main()
~~~

### Funktionen und Klassen

- `cache(stage)` — Zeile 32
- `spt_runs(F, h, box, phi)` — Zeile 39
- `main()` — Zeile 88

### Eingabeparameter / Konfiguration

Direkte Verweise auf hydrosim.config; kein vollständiger transitiver Defaultvertrag:

- `BD_SIGMA_NM` = `0.2` — `spt_runs`
- `CACHE_DIR` = `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation\cache` — `cache`
- `CUBE_D_MEAN_NM` = `9.0` — `main`, `spt_runs`
- `CUBE_L_NM` = `300.0` — `main`
- `CUBE_PERSISTENCE_NM` = `450.0` — `main`
- `CUBE_STATE` = `measured_20mg_D105` — `<module>`, `cache`
- `FIELD_H_NM` = `1.0` — `main`
- `HYDRO_ANALYSIS_ROOT` = `C:\Users\Jonas\Documents\GitHub\Hydrogel-Data-Analysis` — `spt_runs`
- `OUTPUT_ROOT` = `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation` — `<module>`
- `SPT_FPS` = `60.0` — `spt_runs`
- `SPT_MPP_UM` = `0.3` — `spt_runs`
- `SPT_RESULT_FILE` = `C:\Users\Jonas\Documents\GitHub\Hydrogel-Data-Analysis\hydro_analysis\MSD_Trackmate\cache\msd_20mg_result.pkl` — `spt_runs`
- `SPT_SIM_FRAMES` = `15` — `spt_runs`
- `SPT_SIM_PARTICLES` = `2048` — `spt_runs`

Globale Pfad-/Dateibindungen und Defaults:

- `OUT = C.OUTPUT_ROOT / C.CUBE_STATE / 'complete_run'` → `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation\measured_20mg_D105\complete_run`

### Interne Skriptabhängigkeiten

Keine explizite Skriptkante erkannt; Daten-/Bibliotheksabhängigkeiten sind davon unabhängig.

### Ein-/Ausgaben und Formate

Quellzeilen und konkrete Ausdrücke; Pfadkontext siehe obige Bindungen. Serialisierung im Speicher im JSON gesondert erfasst.

- Zeile 33, `cache`, `read`: `open(C.CACHE_DIR / f'cube_{C.CUBE_STATE}_{stage}.pkl', 'rb')`; Format .pkl
- Zeile 34, `cache`, `read_candidate`: `pickle.load(fh)`
- Zeile 44, `spt_runs`, `read_candidate`: `pickle.load(open(C.SPT_RESULT_FILE, 'rb'))`
- Zeile 44, `spt_runs`, `read`: `open(C.SPT_RESULT_FILE, 'rb')`
- Zeile 89, `main`, `create_directory`: `OUT.mkdir(parents=True, exist_ok=True)`
- Zeile 94, `main`, `write_candidate`: `np.savez_compressed(OUT / 'cross_sections_examples.npz', **examples)`; Format .npz
- Zeile 107, `main`, `write_candidate`: `(OUT / 'complete_run.json').write_text(json.dumps(summary, indent=1, default=float), encoding='utf-8')`; Format .json

Datei-/Formatsignale im gesamten Skript (einschließlich lokal gebundener Pfade und delegierter Ausgabeziele; auch Docstring-Hinweise, daher Kandidaten):

- Zeile 94: `cross_sections_examples.npz`; .npz
- Zeile 107: `complete_run.json`; .json
- Zeile 33: `.pkl`; .pkl

### Importseiteneffekte / globaler Kontext

- Zeile 23: `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- Zeile 27: `sys.stdout.reconfigure(encoding='utf-8')`
- Zeile 28: `warnings.filterwarnings('ignore')`

## scripts/diffusion/cube_particles.py

Cube defined by parameters, chosen particle sizes simulated through it (user, 2026-10-28). Parameters: the SIM_CUBE_* block of
hydrosim/config.py (fibril diameter, phi, persistence and contour length, cube edge, seed, hydrodynamics, particle list).
Other scripts call run(cfg, out, net) with their own parameter set (diameter_comparison.py) or with a network built elsewhere
(expansion_network.py: expanded SEM cube).

Cube (cached as cube.json + network.pkl in OUTPUT_ROOT/cube_particles/<SIM_CUBE_NAME>; a changed parameter set under the same
name is refused, give it a new name):
  network (hydrosim.network), exact distance field on the 1 nm grid;
  3D pores: maximum inscribed sphere (local thickness, 2 nm grid), percolation throat (1 nm grid), SNOW pore network;
  accessible fraction and spanning share of the accessible space per particle;
  HyPoPy local thickness and EDM on geometric cross-sections every SIM_CUBE_CUT_STEP_NM (hypopy_bridge.cross_sections).
Per particle (cached as particle_d<d>.json, so a longer particle list only computes the new sizes):
  D0 = Stokes-Einstein (TEMPERATURE_K, VISCOSITY_PA_S); F_hydro = Brinkman (fibril radius d / 2) or 1 (SIM_CUBE_HYDRO);
  long-time D_eff / D0 = steric BD (diffusion.simulate, d_eff_ratio) x F_hydro;
  SPT-like tracks as diffusion_match_chapter: 60 fps, motion blur SPT_EXPOSURE_MS, localisation sigma of the particle list,
  SPT_SIM_PARTICLES tracks of SPT_SIM_FRAMES frames in SPT_SIM_GROUPS 'files' through the user's
  perform_msd_analysis_blur_locerror (spt.analyse_blur): K / D0, exponent n, uncorrected D / D0 and n (mean +- SE of the files);
  2D MSD of the blurred positions without noise (for the figure), trapped = no spanning accessible cluster.
Summary (summary.json): table of all particles, the user's Amsden fit (fit_amsden, r_f of the user's script) of the long-time D/D0
and of the SPT K/D0 of the mobile particles, the same with r_f = d / 2 of the simulated fibrils (keys *_rf_d, the user's _fit_xi),
measured SPT values of the DLS sizes 35 / 50 nm beside them (diffusion_match_chapter.measured).
Figures: scripts/figures/figures_cube_particles.py.

### Einstieg und Varianten

[scripts/diffusion/cube_particles.py:303](../../scripts/diffusion/cube_particles.py)

~~~python
if __name__ == '__main__':
    main()
~~~

### Funktionen und Klassen

- `default_cfg()` — Zeile 50
- `params(cfg)` — Zeile 59
- `sigma_loc(d, spec)` — Zeile 68
- `f_hydro(d_particle, phi, cfg)` — Zeile 82
- `build_cube(cfg, out, net=None)` — Zeile 91
- `run_particle(net, F, cube, d, spec, k, cfg, out)` — Zeile 168
- `amsden(rows, key, err, r_f_nm=None)` — Zeile 246
- `run(cfg, out, net=None)` — Zeile 265
- `main()` — Zeile 299

### Eingabeparameter / Konfiguration

Direkte Verweise auf hydrosim.config; kein vollständiger transitiver Defaultvertrag:

- `BD_N_PARTICLES` = `16384` — `run_particle`
- `BD_SIGMA_NM` = `0.2` — `run_particle`
- `FIELD_H_NM` = `1.0` — `build_cube`, `params`, `run_particle`
- `OUTPUT_ROOT` = `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation` — `<module>`
- `SIM_CUBE_ADHESION_GAP_NM` = `0.0` — `default_cfg`
- `SIM_CUBE_CONTOUR_NM` = `600.0` — `default_cfg`
- `SIM_CUBE_CUT_STEP_NM` = `60.0` — `default_cfg`
- `SIM_CUBE_D_NM` = `10.0` — `default_cfg`
- `SIM_CUBE_D_SD_NM` = `0.75` — `default_cfg`
- `SIM_CUBE_HYDRO` = `brinkman` — `default_cfg`
- `SIM_CUBE_L_NM` = `600.0` — `default_cfg`
- `SIM_CUBE_NAME` = `chapter_d10` — `<module>`, `default_cfg`
- `SIM_CUBE_PARTICLES` = `[[9.0, 0.0], [20.0, 0.0], [34.8, 'measured'], [50.5, 'measured'], [70.0, 0.0], [102.5, 0.0]]` — `default_cfg`
- `SIM_CUBE_PERSISTENCE_NM` = `450.0` — `default_cfg`
- `SIM_CUBE_PHI` = `0.0429` — `default_cfg`
- `SIM_CUBE_SEED` = `71` — `default_cfg`
- `SPT_EXPOSURE_MS` = `16.666` — `run_particle`
- `SPT_FPS` = `60.0` — `run_particle`
- `SPT_MPP_UM` = `0.3` — `run_particle`
- `SPT_RESULT_FILE` = `C:\Users\Jonas\Documents\GitHub\Hydrogel-Data-Analysis\hydro_analysis\MSD_Trackmate\cache\msd_20mg_result.pkl` — `sigma_loc`
- `SPT_SIM_FRAMES` = `15` — `run_particle`
- `SPT_SIM_GROUPS` = `12` — `run_particle`
- `SPT_SIM_PARTICLES` = `2048` — `run_particle`
- `stokes_einstein_nm2_per_s` = `dynamisch / nicht aufgelöst` — `run_particle`

Globale Pfad-/Dateibindungen und Defaults:

- `OUT = C.OUTPUT_ROOT / 'cube_particles' / C.SIM_CUBE_NAME` → `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation\cube_particles\chapter_d10`

### Interne Skriptabhängigkeiten

- [scripts/diffusion/diffusion_match_chapter.py](../../scripts/diffusion/diffusion_match_chapter.py) — direct_call_candidate: scripts.diffusion.diffusion_match_chapter.dls, direct_call_candidate: scripts.diffusion.diffusion_match_chapter.mean_se, direct_call_candidate: scripts.diffusion.diffusion_match_chapter.measured, direct_call_candidate: scripts.diffusion.diffusion_match_chapter.user_amsden, import_candidate: scripts.diffusion.diffusion_match_chapter.dls, import_candidate: scripts.diffusion.diffusion_match_chapter.mean_se, import_candidate: scripts.diffusion.diffusion_match_chapter.measured, import_candidate: scripts.diffusion.diffusion_match_chapter.user_amsden

### Ein-/Ausgaben und Formate

Quellzeilen und konkrete Ausdrücke; Pfadkontext siehe obige Bindungen. Serialisierung im Speicher im JSON gesondert erfasst.

- Zeile 75, `sigma_loc`, `read_candidate`: `pickle.load(open(C.SPT_RESULT_FILE, 'rb'))`
- Zeile 75, `sigma_loc`, `read`: `open(C.SPT_RESULT_FILE, 'rb')`
- Zeile 100, `build_cube`, `read_candidate`: `path.read_text(encoding='utf-8')`
- Zeile 105, `build_cube`, `read_candidate`: `pickle.load(open(out / 'network.pkl', 'rb'))`; Format .pkl
- Zeile 105, `build_cube`, `read`: `open(out / 'network.pkl', 'rb')`; Format .pkl
- Zeile 110, `build_cube`, `write_candidate`: `pickle.dump(net, open(out / 'network.pkl', 'wb'))`; Format .pkl
- Zeile 110, `build_cube`, `write`: `open(out / 'network.pkl', 'wb')`; Format .pkl
- Zeile 118, `build_cube`, `write_candidate`: `pickle.dump(net, open(out / 'network.pkl', 'wb'))`; Format .pkl
- Zeile 118, `build_cube`, `write`: `open(out / 'network.pkl', 'wb')`; Format .pkl
- Zeile 131, `build_cube`, `write_candidate`: `np.save(out / 'lt3d_2nm.npy', lt.astype(np.float16))`; Format .npy
- Zeile 143, `build_cube`, `write_candidate`: `np.savez_compressed(out / 'cross_sections_examples.npz', **examples)`; Format .npz
- Zeile 163, `build_cube`, `write_candidate`: `path.write_text(json.dumps(cube, indent=1, default=float), encoding='utf-8')`
- Zeile 174, `run_particle`, `read_candidate`: `path.read_text(encoding='utf-8')`
- Zeile 190, `run_particle`, `write_candidate`: `path.write_text(json.dumps(row, indent=1, default=float), encoding='utf-8')`
- Zeile 199, `run_particle`, `write_candidate`: `path.write_text(json.dumps(row, indent=1, default=float), encoding='utf-8')`
- Zeile 209, `run_particle`, `write_candidate`: `path.write_text(json.dumps(row, indent=1, default=float), encoding='utf-8')`
- Zeile 222, `run_particle`, `write_candidate`: `path.write_text(json.dumps(row, indent=1, default=float), encoding='utf-8')`
- Zeile 239, `run_particle`, `write_candidate`: `path.write_text(json.dumps(row, indent=1, default=float), encoding='utf-8')`
- Zeile 268, `run`, `create_directory`: `out.mkdir(parents=True, exist_ok=True)`
- Zeile 289, `run`, `write_candidate`: `(out / 'summary.json').write_text(json.dumps(summary, indent=1, default=float), encoding='utf-8')`; Format .json

Datei-/Formatsignale im gesamten Skript (einschließlich lokal gebundener Pfade und delegierter Ausgabeziele; auch Docstring-Hinweise, daher Kandidaten):

- Zeile 1: ` Cube defined by parameters, chosen particle sizes simulated through it (user, 2026-10-28). Parameters: the SIM_CUBE_* block of hydrosim/config.py (fibril diameter, phi, persistence and contour length, cube edge, seed...`; .json, .pkl
- Zeile 92: `Network and distance field; cube.json with the 3D and HyPoPy pores (computed once per parameter set). A network handed in     (net) is used as it is; its box edge must be cfg['L_nm'] (a number, or (Lx, Ly, Lz) for a b...`; .json
- Zeile 169: `Long-time BD and SPT-like tracks of one particle size; cached as particle_d<d>.json.`; .json
- Zeile 266: `Cube + all particles of cfg['particles'] + summary.json in out; returns the summary.`; .json
- Zeile 99: `cube.json`; .json
- Zeile 131: `lt3d_2nm.npy`; .npy
- Zeile 143: `cross_sections_examples.npz`; .npz
- Zeile 172: `.json`; .json
- Zeile 104: `network.pkl`; .pkl
- Zeile 289: `summary.json`; .json
- Zeile 105: `network.pkl`; .pkl
- Zeile 110: `network.pkl`; .pkl
- Zeile 118: `network.pkl`; .pkl

### Importseiteneffekte / globaler Kontext

- Zeile 40: `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- Zeile 41: `sys.path.insert(0, str(Path(__file__).resolve().parent))`
- Zeile 45: `sys.stdout.reconfigure(encoding='utf-8')`
- Zeile 46: `warnings.filterwarnings('ignore')`

## scripts/diffusion/cube_uncertainty.py

Uncertainty of the 3D pore sizes and of the diffusion of the calibrated cube: network realisations (UNC_SEEDS at
the cube parameters) and the ranges of the calibration (UNC_PHI, UNC_LP_NM, one at a time, other parameters at
the cube values). Per point: periodic cube CUBE_L_NM, exact distance field, cavity size (local thickness),
throat, Brownian dynamics at UNC_DIAMETERS_NM times the Brinkman factor (as cube_measured.py).

Runs from the file; caches CACHE_DIR/unc_*.pkl, output OUTPUT_ROOT/cube_uncertainty (D60) or
OUTPUT_ROOT/<CUBE_STATE>/uncertainty (table, JSON, figure).

### Einstieg und Varianten

[scripts/diffusion/cube_uncertainty.py:114](../../scripts/diffusion/cube_uncertainty.py)

~~~python
if __name__ == '__main__':
    main()
~~~

### Funktionen und Klassen

- `points()` — Zeile 34
- `run(kind, phi, lp, seed)` — Zeile 41
- `main()` — Zeile 77

### Eingabeparameter / Konfiguration

Direkte Verweise auf hydrosim.config; kein vollständiger transitiver Defaultvertrag:

- `BD_SIGMA_NM` = `0.2` — `run`
- `CACHE_DIR` = `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation\cache` — `run`
- `CUBE_ADHESION_GAP_NM` = `0.0` — `run`
- `CUBE_BD_PARTICLES` = `32768` — `run`
- `CUBE_BD_STEPS` = `1500000` — `run`
- `CUBE_CONTOUR_NM` = `600.0` — `run`
- `CUBE_D_MEAN_NM` = `9.0` — `run`
- `CUBE_D_SD_NM` = `0.75` — `run`
- `CUBE_L_NM` = `300.0` — `run`
- `CUBE_PERSISTENCE_NM` = `450.0` — `points`
- `CUBE_PHI` = `0.12` — `points`
- `CUBE_STATE` = `measured_20mg_D105` — `<module>`
- `FIELD_H_NM` = `1.0` — `run`
- `OUTPUT_ROOT` = `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation` — `<module>`
- `UNC_DIAMETERS_NM` = `[5.0, 10.0, 20.0, 34.8, 50.5]` — `main`, `run`
- `UNC_LP_NM` = `[250.0, 900.0]` — `points`
- `UNC_PHI` = `[0.1, 0.14]` — `points`
- `UNC_SEEDS` = `[21, 22, 23]` — `points`

Globale Pfad-/Dateibindungen und Defaults:

- `OUT = C.OUTPUT_ROOT / 'cube_uncertainty' if C.CUBE_STATE == 'measured_20mg_D60' else C.OUTPUT_ROOT / C.CUBE_STATE / 'uncertainty'` → `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation\measured_20mg_D105\uncertainty`

### Interne Skriptabhängigkeiten

Keine explizite Skriptkante erkannt; Daten-/Bibliotheksabhängigkeiten sind davon unabhängig.

### Ein-/Ausgaben und Formate

Quellzeilen und konkrete Ausdrücke; Pfadkontext siehe obige Bindungen. Serialisierung im Speicher im JSON gesondert erfasst.

- Zeile 46, `run`, `read_candidate`: `pickle.load(open(path, 'rb'))`
- Zeile 46, `run`, `read`: `open(path, 'rb')`
- Zeile 73, `run`, `write_candidate`: `pickle.dump(row, open(path, 'wb'))`
- Zeile 73, `run`, `write`: `open(path, 'wb')`
- Zeile 80, `main`, `create_directory`: `OUT.mkdir(parents=True, exist_ok=True)`
- Zeile 93, `main`, `write_candidate`: `df.to_csv(OUT / 'uncertainty_points.csv', index=False)`; Format .csv
- Zeile 94, `main`, `write_candidate`: `(OUT / 'uncertainty_summary.json').write_text(json.dumps(summary, indent=1), encoding='utf-8')`; Format .json
- Zeile 110, `main`, `write_candidate`: `P.save(fig, OUT / 'diffusion_uncertainty.pdf')`; Format .pdf

Datei-/Formatsignale im gesamten Skript (einschließlich lokal gebundener Pfade und delegierter Ausgabeziele; auch Docstring-Hinweise, daher Kandidaten):

- Zeile 1: ` Uncertainty of the 3D pore sizes and of the diffusion of the calibrated cube: network realisations (UNC_SEEDS at the cube parameters) and the ranges of the calibration (UNC_PHI, UNC_LP_NM, one at a time, other parame...`; .pkl
- Zeile 44: `.pkl`; .pkl
- Zeile 93: `uncertainty_points.csv`; .csv
- Zeile 94: `uncertainty_summary.json`; .json
- Zeile 110: `diffusion_uncertainty.pdf`; .pdf

### Importseiteneffekte / globaler Kontext

- Zeile 26: `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- Zeile 29: `sys.stdout.reconfigure(encoding='utf-8')`
- Zeile 30: `warnings.filterwarnings('ignore')`

## scripts/diffusion/diffusion_match.py

Network matched to the measured particle diffusion (user, 2026-10-13): vary fibre volume fraction and fibril (contour)
length (MATCH_POINTS) of the rigid network until D/D0 and the anomalous exponent n of the six SPT particle sizes agree
with the measurement. Every point: periodic cube MATCH_L_NM -> distance field -> 3D pore size -> SPT-like tracks of every
size that fits (hydrosim/spt.py: BD + Brinkman, 60 fps, SPT_SIM_FRAMES frames, SPT_SIM_PARTICLES tracks in
SPT_SIM_GROUPS 'files') -> D_gel / D_water, n, Amsden and exponent fit exactly as amsden_fit.py (functions imported).

Score: sqrt(mean z^2) over D/D0 (35, 50 nm; z with the measured file-to-file SD), n (35, 50 nm; same) and the 100 nm
particles (measured immobile: z = D/D0 / 0.02, PROPOSED tolerance). Output OUTPUT_ROOT/diffusion_match.

### Einstieg und Varianten

[scripts/diffusion/diffusion_match.py:173](../../scripts/diffusion/diffusion_match.py)

~~~python
if __name__ == '__main__':
    main()
~~~

### Funktionen und Klassen

- `water_runs(nominal, d, D0)` — Zeile 43
- `groups(disp, loc=0.0)` — Zeile 56
- `run_point(phi, lc, maps, nominal)` — Zeile 65
- `evaluate(pt, water, nominal, xs, dsz, meas)` — Zeile 109
- `main()` — Zeile 137

### Eingabeparameter / Konfiguration

Direkte Verweise auf hydrosim.config; kein vollständiger transitiver Defaultvertrag:

- `AMSDEN_IMMOBILE_NOMINAL_NM` = `99.0` — `evaluate`
- `BD_SIGMA_NM` = `0.2` — `run_point`
- `CUBE_ADHESION_GAP_NM` = `0.0` — `run_point`
- `CUBE_D_MEAN_NM` = `9.0` — `run_point`
- `CUBE_D_SD_NM` = `0.75` — `run_point`
- `CUBE_PERSISTENCE_NM` = `450.0` — `run_point`
- `FIELD_H_NM` = `1.0` — `run_point`
- `HYDRO_ANALYSIS_ROOT` = `C:\Users\Jonas\Documents\GitHub\Hydrogel-Data-Analysis` — `main`
- `MATCH_L_NM` = `300.0` — `run_point`
- `MATCH_POINTS` = `[(phi, lc) for phi in (0.03, 0.04, 0.05) for lc in (200.0, 600.0, 2000.0)] + [(0.025, 200.0), (0.0275, 200.0)]` — `main`
- `MATCH_SEED` = `61` — `run_point`
- `OUTPUT_ROOT` = `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation` — `<module>`
- `SPT_FILES_GEL` = `C:\Users\Jonas\Documents\GitHub\Hydrogel-Data-Analysis\hydro_analysis\MSD_Trackmate\cache\msd_20mg_files.pkl` — `main`
- `SPT_FILES_WATER` = `C:\Users\Jonas\Documents\GitHub\Hydrogel-Data-Analysis\hydro_analysis\MSD_Trackmate\cache\msd_d0_results.pkl` — `main`
- `SPT_FPS` = `60.0` — `groups`, `run_point`, `water_runs`
- `SPT_MPP_UM` = `0.3` — `groups`
- `SPT_SIM_FRAMES` = `15` — `run_point`, `water_runs`
- `SPT_SIM_GROUPS` = `12` — `groups`
- `SPT_SIM_PARTICLES` = `2048` — `run_point`, `water_runs`

Globale Pfad-/Dateibindungen und Defaults:

- `OUT = C.OUTPUT_ROOT / 'diffusion_match'` → `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation\diffusion_match`
- `IMMOBILE_TOL = 0.02` → `0.02`

### Interne Skriptabhängigkeiten

Keine explizite Skriptkante erkannt; Daten-/Bibliotheksabhängigkeiten sind davon unabhängig.

### Ein-/Ausgaben und Formate

Quellzeilen und konkrete Ausdrücke; Pfadkontext siehe obige Bindungen. Serialisierung im Speicher im JSON gesondert erfasst.

- Zeile 48, `water_runs`, `read_candidate`: `np.load(path)`
- Zeile 52, `water_runs`, `write_candidate`: `np.savez_compressed(path, disp=disp)`
- Zeile 71, `run_point`, `read_candidate`: `path.read_text(encoding='utf-8')`
- Zeile 72, `run_point`, `create_directory`: `(OUT / name).mkdir(parents=True, exist_ok=True)`
- Zeile 78, `run_point`, `write_candidate`: `pickle.dump(net, open(OUT / name / 'network.pkl', 'wb'))`; Format .pkl
- Zeile 78, `run_point`, `write`: `open(OUT / name / 'network.pkl', 'wb')`; Format .pkl
- Zeile 105, `run_point`, `write_candidate`: `path.write_text(json.dumps(out, indent=1, default=float), encoding='utf-8')`
- Zeile 140, `main`, `create_directory`: `OUT.mkdir(parents=True, exist_ok=True)`
- Zeile 168, `main`, `write_candidate`: `(OUT / 'diffusion_match.json').write_text(json.dumps({'measured': meas, 'rows': rows}, indent=1, default=float), encoding='utf-8')`; Format .json

Datei-/Formatsignale im gesamten Skript (einschließlich lokal gebundener Pfade und delegierter Ausgabeziele; auch Docstring-Hinweise, daher Kandidaten):

- Zeile 69: `point.json`; .json
- Zeile 46: `nm.npz`; .npz
- Zeile 78: `network.pkl`; .pkl
- Zeile 168: `diffusion_match.json`; .json

### Importseiteneffekte / globaler Kontext

- Zeile 27: `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- Zeile 28: `sys.path.insert(0, str(Path(__file__).resolve().parent))`
- Zeile 37: `sys.stdout.reconfigure(encoding='utf-8')`
- Zeile 38: `warnings.filterwarnings('ignore')`

## scripts/diffusion/diffusion_match_chapter.py

Network matched to the Amsden fit of the data chapter (user, 2026-10-27): fibril diameter 10 nm (CHAPTER_D_NM, variant
20 nm = literal 'radius 10 nm'), fibre volume fraction phi scanned (CHAPTER_PHI) until the simulated SPT D_eff/D0 of the
35 and 50 nm particles - the inputs of the user's Amsden fit - agree with the measurement; then the pore sizes of the
matched network: 3D maximum inscribed sphere (local thickness, SNOW pore network) and HyPoPy on geometric cross-sections.

Measurement (read-only caches, recomputed here; the values of the data chapter are shown beside them):
  K / D0  per size = fit_results_MSD of msd_20mg_result.pkl (user's pipeline 2026-10-27: general motion-blur + fixed
          sigma model, E046 B) / DLS D0, error propagated with the user's _ratio_with_error;
  xi      = the user's fit_amsden (MSD_Deff_over_D0_vs_Size_20mg_Amsden.py, imported read-only: Amsden 2022 eq 3,
          r_f = 1.5 nm, weighted with absolute errors);
  n       = exponent of the same fit (0.80 / 0.31).
Simulation per network (periodic cube CHAPTER_L_NM, seed CHAPTER_SEED, Lp CUBE_PERSISTENCE_NM, contour CHAPTER_CONTOUR_NM):
  BD + Brinkman (fibril radius d / 2) at 60 fps with continuous exposure SPT_EXPOSURE_MS (motion blur, hydrosim/spt.py),
  Gaussian localisation noise = the measured sigma of each size, SPT_SIM_PARTICLES tracks of SPT_SIM_FRAMES frames in
  SPT_SIM_GROUPS 'files', each evaluated with the user's perform_msd_analysis_blur_locerror (spt.analyse_blur);
  K / D0 = mean K over the files / DLS D0; xi with the user's fit_amsden and the MEASURED error bars as weights (the fit
  sees the simulation with the weighting of the measurement). Checks (not in the score): n, the 100 nm particle (throat
  and spanning share of the accessible space), FRAP d = 9 nm (long-time BD D/D0 x Brinkman, CHAPTER_FRAP).
Score (PROPOSED): sqrt(mean z^2) of K/D0 at 35 and 50 nm, z with the measured error bars. phi* = minimum of the score
interpolated over the scan (log K/D0 linear in phi), recomputed as an extra point and as the final network
(CHAPTER_FINAL_L_NM). Output OUTPUT_ROOT/diffusion_match_chapter.

### Einstieg und Varianten

[scripts/diffusion/diffusion_match_chapter.py:272](../../scripts/diffusion/diffusion_match_chapter.py)

~~~python
if __name__ == '__main__':
    main()
~~~

### Funktionen und Klassen

- `user_amsden()` — Zeile 51
- `dls()` — Zeile 61
- `measured()` — Zeile 67
- `spt_files(disp, sigma, seed)` — Zeile 95
- `mean_se(a)` — Zeile 105
- `point_name(d, phi, L, seed)` — Zeile 111
- `run_point(d, phi, L, seed, meas, final=False)` — Zeile 115
- `evaluate(pt, meas)` — Zeile 218
- `best_phi(rows, meas)` — Zeile 231
- `main()` — Zeile 251

### Eingabeparameter / Konfiguration

Direkte Verweise auf hydrosim.config; kein vollständiger transitiver Defaultvertrag:

- `BD_N_PARTICLES` = `16384` — `run_point`
- `BD_SIGMA_NM` = `0.2` — `run_point`
- `CHAPTER_CONTOUR_NM` = `600.0` — `run_point`
- `CHAPTER_CUT_STEP_NM` = `60.0` — `run_point`
- `CHAPTER_D_NM` = `[10.0, 20.0]` — `main`
- `CHAPTER_D_SD_NM` = `0.75` — `run_point`
- `CHAPTER_FINAL_L_NM` = `600.0` — `main`
- `CHAPTER_FRAP` = `[9.0, 0.9, 0.04]` — `run_point`
- `CHAPTER_L_NM` = `300.0` — `main`
- `CHAPTER_PHI` = `{10.0: [0.03, 0.035, 0.04, 0.045, 0.05, 0.055], 20.0: [0.1, 0.13, 0.16, 0.19, 0.22, 0.25]}` — `main`
- `CHAPTER_REFERENCE` = `{'Deff/D0 35 nm': '0.18 (0.13)', 'Deff/D0 50 nm': '0.09 (0.07)', 'n 35 nm': '0.80 ± 0.06', 'n 50 nm': '0.31 ± 0.06', 'dH >= 100 nm': 'immobile', 'xi Amsden (r_f 1.5 nm)': '22-24 nm', 'FRAP Deff/D0, d = 9 nm': '0.90 ± 0.04'}` — `measured`
- `CHAPTER_SEED` = `71` — `main`
- `CUBE_PERSISTENCE_NM` = `450.0` — `run_point`
- `FIELD_H_NM` = `1.0` — `run_point`
- `HYDRO_ANALYSIS_ROOT` = `C:\Users\Jonas\Documents\GitHub\Hydrogel-Data-Analysis` — `dls`, `user_amsden`
- `OUTPUT_ROOT` = `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation` — `<module>`
- `SPT_EXPOSURE_MS` = `16.666` — `run_point`, `spt_files`
- `SPT_FILES_GEL` = `C:\Users\Jonas\Documents\GitHub\Hydrogel-Data-Analysis\hydro_analysis\MSD_Trackmate\cache\msd_20mg_files.pkl` — `measured`
- `SPT_FPS` = `60.0` — `run_point`, `spt_files`
- `SPT_MPP_UM` = `0.3` — `spt_files`
- `SPT_RESULT_FILE` = `C:\Users\Jonas\Documents\GitHub\Hydrogel-Data-Analysis\hydro_analysis\MSD_Trackmate\cache\msd_20mg_result.pkl` — `measured`
- `SPT_SIM_FRAMES` = `15` — `run_point`
- `SPT_SIM_GROUPS` = `12` — `spt_files`
- `SPT_SIM_PARTICLES` = `2048` — `run_point`

Globale Pfad-/Dateibindungen und Defaults:

- `OUT = C.OUTPUT_ROOT / 'diffusion_match_chapter'` → `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation\diffusion_match_chapter`
- `SPT_NOMINAL = (20.0, 50.0)` → `[20.0, 50.0]`
- `IMMOBILE_NOMINAL = 100.0` → `100.0`

### Interne Skriptabhängigkeiten

Keine explizite Skriptkante erkannt; Daten-/Bibliotheksabhängigkeiten sind davon unabhängig.

### Ein-/Ausgaben und Formate

Quellzeilen und konkrete Ausdrücke; Pfadkontext siehe obige Bindungen. Serialisierung im Speicher im JSON gesondert erfasst.

- Zeile 70, `measured`, `read_candidate`: `pickle.load(open(C.SPT_RESULT_FILE, 'rb'))`
- Zeile 70, `measured`, `read`: `open(C.SPT_RESULT_FILE, 'rb')`
- Zeile 83, `measured`, `read_candidate`: `pickle.load(open(C.SPT_FILES_GEL, 'rb'))`
- Zeile 83, `measured`, `read`: `open(C.SPT_FILES_GEL, 'rb')`
- Zeile 124, `run_point`, `read_candidate`: `path.read_text(encoding='utf-8')`
- Zeile 125, `run_point`, `create_directory`: `folder.mkdir(parents=True, exist_ok=True)`
- Zeile 131, `run_point`, `write_candidate`: `pickle.dump(net, open(folder / 'network.pkl', 'wb'))`; Format .pkl
- Zeile 131, `run_point`, `write`: `open(folder / 'network.pkl', 'wb')`; Format .pkl
- Zeile 153, `run_point`, `write_candidate`: `np.savez_compressed(folder / 'cross_sections_examples.npz', **examples)`; Format .npz
- Zeile 169, `run_point`, `write_candidate`: `np.save(folder / 'lt3d_2nm.npy', lt.astype(np.float16))`; Format .npy
- Zeile 210, `run_point`, `write_candidate`: `path.write_text(json.dumps(out, indent=1, default=float), encoding='utf-8')`
- Zeile 252, `main`, `create_directory`: `OUT.mkdir(parents=True, exist_ok=True)`
- Zeile 254, `main`, `write_candidate`: `(OUT / 'measured.json').write_text(json.dumps(meas, indent=1, default=float), encoding='utf-8')`; Format .json
- Zeile 268, `main`, `write_candidate`: `(OUT / 'summary.json').write_text(json.dumps(summary, indent=1, default=float), encoding='utf-8')`; Format .json

Datei-/Formatsignale im gesamten Skript (einschließlich lokal gebundener Pfade und delegierter Ausgabeziele; auch Docstring-Hinweise, daher Kandidaten):

- Zeile 1: ` Network matched to the Amsden fit of the data chapter (user, 2026-10-27): fibril diameter 10 nm (CHAPTER_D_NM, variant 20 nm = literal 'radius 10 nm'), fibre volume fraction phi scanned (CHAPTER_PHI) until the simula...`; .pkl
- Zeile 116: `One network: geometry, HyPoPy cross-sections, SPT (35 / 50 nm), FRAP probe, 100 nm check. Cached as point.json.`; .json
- Zeile 122: `point.json`; .json
- Zeile 131: `network.pkl`; .pkl
- Zeile 153: `cross_sections_examples.npz`; .npz
- Zeile 169: `lt3d_2nm.npy`; .npy
- Zeile 254: `measured.json`; .json
- Zeile 268: `summary.json`; .json

### Importseiteneffekte / globaler Kontext

- Zeile 39: `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- Zeile 40: `sys.path.insert(0, str(Path(__file__).resolve().parent))`
- Zeile 44: `sys.stdout.reconfigure(encoding='utf-8')`
- Zeile 45: `warnings.filterwarnings('ignore')`

## scripts/diffusion/diffusion_match_loc.py

Does the measured localisation error explain the measured anomalous exponent? For selected networks of the diffusion
match (diffusion_match.py), the tracks of 35 and 50 nm particles are simulated again (same network, same settings) and
evaluated without and with Gaussian localisation noise equal to the measured sigma_loc of each size (from the
intercept of the user's linear MSD fit, msd_20mg_result.pkl). Output OUTPUT_ROOT/diffusion_match/loc_error.json.

### Einstieg und Varianten

[scripts/diffusion/diffusion_match_loc.py:74](../../scripts/diffusion/diffusion_match_loc.py)

~~~python
if __name__ == '__main__':
    main()
~~~

### Funktionen und Klassen

- `main()` — Zeile 33

### Eingabeparameter / Konfiguration

Direkte Verweise auf hydrosim.config; kein vollständiger transitiver Defaultvertrag:

- `CUBE_D_MEAN_NM` = `9.0` — `main`
- `FIELD_H_NM` = `1.0` — `main`
- `HYDRO_ANALYSIS_ROOT` = `C:\Users\Jonas\Documents\GitHub\Hydrogel-Data-Analysis` — `main`
- `SPT_FPS` = `60.0` — `main`
- `SPT_RESULT_FILE` = `C:\Users\Jonas\Documents\GitHub\Hydrogel-Data-Analysis\hydro_analysis\MSD_Trackmate\cache\msd_20mg_result.pkl` — `main`
- `SPT_SIM_FRAMES` = `15` — `main`
- `SPT_SIM_PARTICLES` = `2048` — `main`

Globale Pfad-/Dateibindungen und Defaults:

- `POINTS = ('phi0.030_Lc200', 'phi0.040_Lc600', 'phi0.050_Lc600', 'phi0.025_Lc200', 'phi0.028_Lc200')` → `['phi0.030_Lc200', 'phi0.040_Lc600', 'phi0.050_Lc600', 'phi0.025_Lc200', 'phi0.028_Lc200']`

### Interne Skriptabhängigkeiten

- [scripts/diffusion/diffusion_match.py](../../scripts/diffusion/diffusion_match.py) — direct_call_candidate: scripts.diffusion.diffusion_match.groups, direct_call_candidate: scripts.diffusion.diffusion_match.water_runs, import_candidate: scripts.diffusion.diffusion_match.OUT, import_candidate: scripts.diffusion.diffusion_match.groups, import_candidate: scripts.diffusion.diffusion_match.water_runs

### Ein-/Ausgaben und Formate

Quellzeilen und konkrete Ausdrücke; Pfadkontext siehe obige Bindungen. Serialisierung im Speicher im JSON gesondert erfasst.

- Zeile 38, `main`, `read_candidate`: `pickle.load(open(C.SPT_RESULT_FILE, 'rb'))`
- Zeile 38, `main`, `read`: `open(C.SPT_RESULT_FILE, 'rb')`
- Zeile 41, `main`, `read_candidate`: `pickle.load(open(OUT / name / 'network.pkl', 'rb'))`; Format .pkl
- Zeile 41, `main`, `read`: `open(OUT / name / 'network.pkl', 'rb')`; Format .pkl
- Zeile 50, `main`, `read_candidate`: `np.load(path)`
- Zeile 54, `main`, `write_candidate`: `np.savez_compressed(path, disp=disp)`
- Zeile 70, `main`, `write_candidate`: `(OUT / 'loc_error.json').write_text(json.dumps(res, indent=1, default=float), encoding='utf-8')`; Format .json

Datei-/Formatsignale im gesamten Skript (einschließlich lokal gebundener Pfade und delegierter Ausgabeziele; auch Docstring-Hinweise, daher Kandidaten):

- Zeile 1: ` Does the measured localisation error explain the measured anomalous exponent? For selected networks of the diffusion match (diffusion_match.py), the tracks of 35 and 50 nm particles are simulated again (same network,...`; .json, .pkl
- Zeile 70: `loc_error.json`; .json
- Zeile 41: `network.pkl`; .pkl
- Zeile 48: `nm.npz`; .npz

### Importseiteneffekte / globaler Kontext

- Zeile 21: `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- Zeile 22: `sys.path.insert(0, str(Path(__file__).resolve().parent))`
- Zeile 28: `sys.stdout.reconfigure(encoding='utf-8')`
- Zeile 29: `warnings.filterwarnings('ignore')`

## scripts/diffusion/dynamic_scan.py

Dynamic network scan (docs/task_dynamic_network.md, user 2026-10-13): Monte-Carlo jitter of the fibrils of the calibrated
cube (DYN_JITTER_NM) with dynamic bonds (open with DYN_P_OPEN per breaking move, every new contact binds), and the rigid
scaffold (jitter 0) as reference. Spheres of the SPT sizes (DYN_SPHERES) move by MC steps of DYN_SPHERE_STEP_NM;
D/D0 and the anomalous exponent from the time-averaged MSD pooled over DYN_SEEDS runs (hydrosim/dynamic.py).
Runs in parallel processes; each run cached as npz. Output OUTPUT_ROOT/<CUBE_STATE>/dynamic.

### Einstieg und Varianten

[scripts/diffusion/dynamic_scan.py:89](../../scripts/diffusion/dynamic_scan.py)

~~~python
if __name__ == '__main__':
    main()
~~~

### Funktionen und Klassen

- `configs()` — Zeile 32
- `one(args)` — Zeile 38
- `load(path)` — Zeile 53
- `main()` — Zeile 58

### Eingabeparameter / Konfiguration

Direkte Verweise auf hydrosim.config; kein vollständiger transitiver Defaultvertrag:

- `CACHE_DIR` = `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation\cache` — `one`
- `CUBE_STATE` = `measured_20mg_D105` — `<module>`, `one`
- `DYN_JITTER_NM` = `[0.25, 0.5, 1.0]` — `configs`
- `DYN_P_OPEN` = `[0.01, 0.1, 1.0]` — `configs`
- `DYN_RECORD_EVERY` = `50` — `one`
- `DYN_SEED` = `51` — `one`
- `DYN_SPHERES` = `{34.8: 8, 50.5: 8}` — `main`, `one`
- `DYN_SPHERE_STEP_NM` = `1.0` — `main`
- `DYN_SWEEPS` = `20000` — `main`, `one`
- `OUTPUT_ROOT` = `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation` — `<module>`

Globale Pfad-/Dateibindungen und Defaults:

- `OUT = C.OUTPUT_ROOT / C.CUBE_STATE / 'dynamic'` → `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation\measured_20mg_D105\dynamic`
- `SEEDS = (1, 2, 3)` → `[1, 2, 3]`

### Interne Skriptabhängigkeiten

Keine explizite Skriptkante erkannt; Daten-/Bibliotheksabhängigkeiten sind davon unabhängig.

### Ein-/Ausgaben und Formate

Quellzeilen und konkrete Ausdrücke; Pfadkontext siehe obige Bindungen. Serialisierung im Speicher im JSON gesondert erfasst.

- Zeile 44, `one`, `read_candidate`: `pickle.load(open(C.CACHE_DIR / f'cube_{C.CUBE_STATE}_network.pkl', 'rb'))`; Format .pkl
- Zeile 44, `one`, `read`: `open(C.CACHE_DIR / f'cube_{C.CUBE_STATE}_network.pkl', 'rb')`; Format .pkl
- Zeile 47, `one`, `write_candidate`: `np.savez_compressed(path, sphere_traj=res['sphere_traj'], sphere_R=res['sphere_R'], bonds=res['bonds'], bead_msd=res['bead_msd'], stats=res['stats'], sweeps=res['sweeps'], sphere_step=res['sphere_step'], n_beads=res['n_beads'], minutes=(time.time() - t0) / 60)`
- Zeile 54, `load`, `read_candidate`: `np.load(path)`
- Zeile 61, `main`, `create_directory`: `OUT.mkdir(parents=True, exist_ok=True)`
- Zeile 69, `main`, `read_candidate`: `load(OUT / f'run_j{j:g}_p{p:g}_s{s}.npz')`; Format .npz
- Zeile 82, `main`, `write_candidate`: `(OUT / 'dynamic_scan.json').write_text(json.dumps({'rows': rows, 'sweeps': C.DYN_SWEEPS, 'seeds': SEEDS, 'spheres': {f'{k:g}': v for k, v in C.DYN_SPHERES.items()}, 'sphere_step_nm': C.DYN_SPHERE_STEP_NM}, indent=1, default=float), encoding='utf-8')`; Format .json

Datei-/Formatsignale im gesamten Skript (einschließlich lokal gebundener Pfade und delegierter Ausgabeziele; auch Docstring-Hinweise, daher Kandidaten):

- Zeile 1: ` Dynamic network scan (docs/task_dynamic_network.md, user 2026-10-13): Monte-Carlo jitter of the fibrils of the calibrated cube (DYN_JITTER_NM) with dynamic bonds (open with DYN_P_OPEN per breaking move, every new con...`; .md
- Zeile 41: `.npz`; .npz
- Zeile 82: `dynamic_scan.json`; .json
- Zeile 44: `_network.pkl`; .pkl
- Zeile 69: `.npz`; .npz

### Importseiteneffekte / globaler Kontext

- Zeile 24: `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- Zeile 27: `warnings.filterwarnings('ignore')`

## scripts/diffusion/spt_comparison.py

Comparison of the simulated particle diffusion with the measured one (SPT, 20 mg/mL) and a diagnostic of the
assumption "no swelling or shrinking" (user, 2026-10-12): at which fibre volume fraction does a network of the
calibrated kind (9 nm fibrils, Lp CUBE_PERSISTENCE_NM, isotropic) give the measured D/D0?

Measured: D_eff (SPT, MSD fit, trajectory-weighted, SPT_RESULT_FILE, read-only) / D0 (DLS, water) per particle
size, with Gaussian ratio-error propagation, as Hydrogel-Data-Analysis
MSD_Deff_over_D0_vs_Size_20mg_WeightedAvg.py (re-implemented here: two lines, the file is not imported).
Simulated: for every phi in SPT_SCAN_PHI a periodic cube CUBE_L_NM, exact distance field, Brownian dynamics
(steric D/D0) at the DLS diameters of the measured sizes, times the Brinkman factor (hydrodynamic).

Runs from the file; caches in CACHE_DIR/spt_scan_*.pkl, output OUTPUT_ROOT/spt_comparison.

### Einstieg und Varianten

[scripts/diffusion/spt_comparison.py:148](../../scripts/diffusion/spt_comparison.py)

~~~python
if __name__ == '__main__':
    main()
~~~

### Funktionen und Klassen

- `measured_spt()` — Zeile 38
- `scan_point(phi, diameters)` — Zeile 59
- `main()` — Zeile 90

### Eingabeparameter / Konfiguration

Direkte Verweise auf hydrosim.config; kein vollständiger transitiver Defaultvertrag:

- `BD_SIGMA_NM` = `0.2` — `scan_point`
- `CACHE_DIR` = `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation\cache` — `scan_point`
- `CUBE_ADHESION_GAP_NM` = `0.0` — `scan_point`
- `CUBE_BD_PARTICLES` = `32768` — `scan_point`
- `CUBE_BD_STEPS` = `1500000` — `scan_point`
- `CUBE_CONTOUR_NM` = `600.0` — `scan_point`
- `CUBE_D_MEAN_NM` = `9.0` — `scan_point`
- `CUBE_D_SD_NM` = `0.75` — `scan_point`
- `CUBE_L_NM` = `300.0` — `scan_point`
- `CUBE_PERSISTENCE_NM` = `450.0` — `scan_point`
- `CUBE_PHI` = `0.12` — `main`
- `FIELD_H_NM` = `1.0` — `scan_point`
- `HYDRO_ANALYSIS_ROOT` = `C:\Users\Jonas\Documents\GitHub\Hydrogel-Data-Analysis` — `main`, `measured_spt`
- `OUTPUT_ROOT` = `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation` — `<module>`
- `PHI_WET` = `polymer_volume_fraction()` — `main`
- `SPT_RESULT_FILE` = `C:\Users\Jonas\Documents\GitHub\Hydrogel-Data-Analysis\hydro_analysis\MSD_Trackmate\cache\msd_20mg_result.pkl` — `measured_spt`
- `SPT_SCAN_PHI` = `[0.015, 0.03, 0.05, 0.07, 0.1]` — `main`
- `SPT_SCAN_SEED` = `41` — `scan_point`

Globale Pfad-/Dateibindungen und Defaults:

- `OUT = C.OUTPUT_ROOT / 'spt_comparison'` → `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation\spt_comparison`

### Interne Skriptabhängigkeiten

Keine explizite Skriptkante erkannt; Daten-/Bibliotheksabhängigkeiten sind davon unabhängig.

### Ein-/Ausgaben und Formate

Quellzeilen und konkrete Ausdrücke; Pfadkontext siehe obige Bindungen. Serialisierung im Speicher im JSON gesondert erfasst.

- Zeile 41, `measured_spt`, `read`: `open(C.SPT_RESULT_FILE, 'rb')`
- Zeile 42, `measured_spt`, `read_candidate`: `pickle.load(fh)`
- Zeile 64, `scan_point`, `read_candidate`: `pickle.load(open(path, 'rb'))`
- Zeile 64, `scan_point`, `read`: `open(path, 'rb')`
- Zeile 86, `scan_point`, `write_candidate`: `pickle.dump(out, open(path, 'wb'))`
- Zeile 86, `scan_point`, `write`: `open(path, 'wb')`
- Zeile 93, `main`, `create_directory`: `OUT.mkdir(parents=True, exist_ok=True)`
- Zeile 119, `main`, `write_candidate`: `pd.ExcelWriter(OUT / 'spt_comparison.xlsx')`; Format .xlsx
- Zeile 120, `main`, `write_candidate`: `meas.to_excel(xw, sheet_name='measured_spt', index=False)`
- Zeile 121, `main`, `write_candidate`: `sim.to_excel(xw, sheet_name='simulated_scan', index=False)`
- Zeile 122, `main`, `write_candidate`: `est.to_excel(xw, sheet_name='phi_matching', index=False)`
- Zeile 123, `main`, `write_candidate`: `(OUT / 'spt_comparison.json').write_text(json.dumps({'measured': meas.to_dict('records'), 'simulated': sim.to_dict('records'), 'phi_matching': est.to_dict('records')}, indent=1, default=float), encoding='utf-8')`; Format .json
- Zeile 144, `main`, `write_candidate`: `P.save(fig, OUT / 'spt_vs_simulation_phi_scan.pdf')`; Format .pdf

Datei-/Formatsignale im gesamten Skript (einschließlich lokal gebundener Pfade und delegierter Ausgabeziele; auch Docstring-Hinweise, daher Kandidaten):

- Zeile 1: ` Comparison of the simulated particle diffusion with the measured one (SPT, 20 mg/mL) and a diagnostic of the assumption "no swelling or shrinking" (user, 2026-10-12): at which fibre volume fraction does a network of ...`; .pkl
- Zeile 62: `.pkl`; .pkl
- Zeile 119: `spt_comparison.xlsx`; .xlsx
- Zeile 123: `spt_comparison.json`; .json
- Zeile 144: `spt_vs_simulation_phi_scan.pdf`; .pdf

### Importseiteneffekte / globaler Kontext

- Zeile 30: `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- Zeile 33: `sys.stdout.reconfigure(encoding='utf-8')`
- Zeile 34: `warnings.filterwarnings('ignore')`

## scripts/expansion/expansion_diffusion.py

Diffusion through the expanded gel (user, 2026-11-10, docs/task_data_chapter_expansion.md: "dem Aufblähen wie die Partikel durch das
Gel diffundieren"). Reads the expanded SEM cubes of expansion_network.py (OUTPUT_ROOT/expansion/cube_networks/<variant>_lam<lambda>.pkl,
variants EXPAND_CUBE_VARIANTS, one per phi of EXPAND_CUBE_PHI; lambda = 1 only once) and runs every one through cube_particles.run: 3D pores, HyPoPy d_EDM
on the cross-sections, long-time BD and SPT-like tracks of SIM_CUBE_PARTICLES (user's pipeline), Amsden fit (r_f = d / 2 = 4.5 nm and
the user's r_f).
The distance field needs a box edge that is a whole number of grid steps: every network is scaled by kappa = round(lambda L) / (lambda L)
(|kappa - 1| <= 0.002, stored as 'grid_kappa'); its volume fraction is measured again (Monte Carlo) by cube_particles.
Output OUTPUT_ROOT/expansion/diffusion/<name>/ (cube_particles layout) and expansion/diffusion/expansion_diffusion.json.
Figure: 2_parameters_visualisation/figures_data_chapter.py (expansion_diffusion.pdf).

### Einstieg und Varianten

[scripts/expansion/expansion_diffusion.py:135](../../scripts/expansion/expansion_diffusion.py)

~~~python
if __name__ == '__main__':
    {'isotropic': main, 'z': run_z}[os.environ.get('HYDROSIM_EXPANSION_WORKFLOW', 'isotropic')]()
~~~

### Funktionen und Klassen

- `on_grid(net, h=C.FIELD_H_NM)` — Zeile 41
- `xi_summary(s, key)` — Zeile 53
- `main()` — Zeile 58
- `run_z()` — Zeile 105

### Eingabeparameter / Konfiguration

Direkte Verweise auf hydrosim.config; kein vollständiger transitiver Defaultvertrag:

- `CUBE_ADHESION_GAP_NM` = `0.0` — `main`, `run_z`
- `CUBE_CONTOUR_NM` = `600.0` — `main`, `run_z`
- `CUBE_D_MEAN_NM` = `9.0` — `main`, `run_z`
- `CUBE_D_SD_NM` = `0.75` — `main`, `run_z`
- `CUBE_PERSISTENCE_NM` = `450.0` — `main`, `run_z`
- `CUBE_SEED` = `21` — `main`, `run_z`
- `EXPAND_CUBE_STATE` = `measured_20mg_D105` — `main`, `run_z`
- `EXPAND_CUBE_VARIANTS` = `['balanced', 'contacts released']` — `main`
- `EXPAND_PHI_TARGET` = `PHI_WET` — `main`
- `EXPAND_Z_PHI_TARGET` = `PHI_WET` — `run_z`
- `FIELD_H_NM` = `1.0` — `on_grid`
- `OUTPUT_ROOT` = `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation` — `<module>`

Globale Pfad-/Dateibindungen und Defaults:

- `SRC = C.OUTPUT_ROOT / 'expansion' / 'cube_networks'` → `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation\expansion\cube_networks`
- `OUT = C.OUTPUT_ROOT / 'expansion' / 'diffusion'` → `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation\expansion\diffusion`
- `SRC_Z = C.OUTPUT_ROOT / 'expansion' / 'z' / 'cube_networks'` → `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation\expansion\z\cube_networks`
- `OUT_Z = C.OUTPUT_ROOT / 'expansion' / 'z' / 'diffusion'` → `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation\expansion\z\diffusion`

### Interne Skriptabhängigkeiten

- [scripts/diffusion/cube_particles.py](../../scripts/diffusion/cube_particles.py) — direct_call_candidate: scripts.diffusion.cube_particles.default_cfg, direct_call_candidate: scripts.diffusion.cube_particles.run, import_candidate: scripts.diffusion.cube_particles

### Ein-/Ausgaben und Formate

Quellzeilen und konkrete Ausdrücke; Pfadkontext siehe obige Bindungen. Serialisierung im Speicher im JSON gesondert erfasst.

- Zeile 59, `main`, `create_directory`: `OUT.mkdir(parents=True, exist_ok=True)`
- Zeile 63, `main`, `filesystem_enumeration`: `SRC.glob(f'{tag}_lam*.pkl')`; Format .pkl
- Zeile 72, `main`, `read_candidate`: `path.read_text(encoding='utf-8')`
- Zeile 78, `main`, `read_candidate`: `pickle.load(open(f, 'rb'))`
- Zeile 78, `main`, `read`: `open(f, 'rb')`
- Zeile 95, `main`, `write_candidate`: `path.write_text(json.dumps({'variants': list(C.EXPAND_CUBE_VARIANTS), 'state': C.EXPAND_CUBE_STATE, 'phi_target_20mg': C.EXPAND_PHI_TARGET, 'rows': rows, 'measured': s['measured']}, indent=1, default=float), encoding='utf-8')`
- Zeile 106, `run_z`, `create_directory`: `OUT_Z.mkdir(parents=True, exist_ok=True)`
- Zeile 107, `run_z`, `filesystem_enumeration`: `SRC_Z.glob('z_lam*.pkl')`; Format .pkl
- Zeile 111, `run_z`, `read_candidate`: `path.read_text(encoding='utf-8')`
- Zeile 115, `run_z`, `read_candidate`: `pickle.load(open(f, 'rb'))`
- Zeile 115, `run_z`, `read`: `open(f, 'rb')`
- Zeile 131, `run_z`, `write_candidate`: `path.write_text(json.dumps({'state': C.EXPAND_CUBE_STATE, 'phi_target_20mg': C.EXPAND_Z_PHI_TARGET, 'rows': rows, 'measured': s['measured']}, indent=1, default=float), encoding='utf-8')`

Datei-/Formatsignale im gesamten Skript (einschließlich lokal gebundener Pfade und delegierter Ausgabeziele; auch Docstring-Hinweise, daher Kandidaten):

- Zeile 1: ` Diffusion through the expanded gel (user, 2026-11-10, docs/task_data_chapter_expansion.md: "dem Aufblähen wie die Partikel durch das Gel diffundieren"). Reads the expanded SEM cubes of expansion_network.py (OUTPUT_RO...`; .json, .md, .pdf, .pkl
- Zeile 71: `expansion_diffusion.json`; .json
- Zeile 110: `expansion_z_diffusion.json`; .json
- Zeile 63: `_lam*.pkl`; .pkl
- Zeile 107: `z_lam*.pkl`; .pkl
- Zeile 64: `lam([\d.]+)\.pkl`; .pkl
- Zeile 107: `lam([\d.]+)\.pkl`; .pkl

### Importseiteneffekte / globaler Kontext

- Zeile 29: `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- Zeile 30: `sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'diffusion'))`
- Zeile 31: `sys.path.insert(0, str(Path(__file__).resolve().parent))`
- Zeile 36: `sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)`
- Zeile 136: `os.environ.get('HYDROSIM_EXPANSION_WORKFLOW', 'isotropic')`

## scripts/expansion/expansion_network.py

Artificial expansion of the network (user, 2026-11-10, docs/task_data_chapter_expansion.md), geometry part (hydrosim/expand.py).

A  Experimental network geometry: the 3D reconstructions of the 7 BSE 20 mg/mL images (Rekonstruktion_Batch, read-only):
   fibrils = chains of rods joined by recon/fibrils.link (cache fibrils.pkl), x, y in nm, depth below the top layer in nm
   (report_batch.rod_depth_lines, fibril thickness 9 nm); junctions = axes closer than EXPAND_CONTACT_FACTOR x 9 nm (the contact rule
   of the reconstruction statistics). Inventory: fibril lengths, segments between junctions (contour, end-to-end, slack), curvature on
   EXPAND_CURV_SCALES_NM, junction degree, components, Maxwell counts, phi of the slab (field of view x visible depth).
   Expansion of the open slab (beads within EXPAND_ANCHOR_MARGIN_NM of a face follow the affine map) over a lambda grid up to beyond the
   factor of the cube: all EXPAND_WEIGHTS variants for EXPAND_DETAIL_IMAGE, "balanced", EXPAND_FIGURE_VARIANT and "contacts released"
   for the others. Residuals of the open slab count only elements with at least one free (non-anchor) bead.
B  The periodic SEM cube EXPAND_CUBE_STATE (phi 0.12, d 9 nm; the 3D stand-in of the experimental network, calibrated against the
   reconstruction statistics incl. its detection losses): chains = fibrils and end bridges, junctions by the same contact rule;
   expansion of the box for all variants to the lambdas of EXPAND_CUBE_PHI, lambda = (phi_MC(1) / phi)^(1/3) with phi_MC the Monte-Carlo
   volume fraction of the tube union; the expanded networks of EXPAND_CUBE_VARIANTS are written for expansion_diffusion.py.
Factor of the expansion: lambda_20mg = (phi0 / EXPAND_PHI_TARGET)^(1/3), given for the reconstructed slab, its core (middle half of
D_vis, network_statistics_20mg.json) and the cube.

Every (network, variant) pair is one task in its own process (numpy is single-threaded here); results cached in OUTPUT_ROOT/expansion/
tasks/<network>__<variant>.pkl, assembled into expansion_images.json, expansion_cube.json, detail_<image>.npz (beads before / after of
the detail image for the crops) and cube_networks/<variant>_lam<lambda>.pkl (EXPAND_CUBE_VARIANTS; assemble_cube() can run as soon as the cube tasks are done). Figures: 2_parameters_visualisation/figures_data_chapter.py.

### Einstieg und Varianten

[scripts/expansion/expansion_network.py:260](../../scripts/expansion/expansion_network.py)

~~~python
if __name__ == '__main__':
    main()
~~~

### Funktionen und Klassen

- `log(msg)` — Zeile 55
- `jsonable(o)` — Zeile 61
- `summarise_inventory(inv)` — Zeile 75
- `image_curves(name)` — Zeile 94
- `image_graph(name)` — Zeile 116
- `cube_network()` — Zeile 122
- `cube_graph(net)` — Zeile 126
- `lambda_grid(extra)` — Zeile 131
- `cube_lambdas(net)` — Zeile 137
- `run_task(task)` — Zeile 144
- `assemble_cube(net=None, Gc=None, inv_c=None, lams=None)` — Zeile 162
- `main()` — Zeile 192

### Eingabeparameter / Konfiguration

Direkte Verweise auf hydrosim.config; kein vollständiger transitiver Defaultvertrag:

- `CACHE_DIR` = `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation\cache` — `cube_network`
- `CUBE_SEED` = `21` — `assemble_cube`
- `EXPAND_ANCHOR_MARGIN_NM` = `10.0` — `image_graph`
- `EXPAND_CONTACT_FACTOR` = `1.5` — `<module>`
- `EXPAND_CUBE_PHI` = `(0.12, 0.06, 0.0429, 0.03, PHI_WET)` — `cube_lambdas`
- `EXPAND_CUBE_STATE` = `measured_20mg_D105` — `assemble_cube`, `cube_network`, `main`
- `EXPAND_CUBE_VARIANTS` = `['balanced', 'contacts released']` — `assemble_cube`
- `EXPAND_DETAIL_IMAGE` = `20mg_50nm_350kx_011` — `main`
- `EXPAND_FIGURE_VARIANT` = `only junctions held` — `main`
- `EXPAND_IMAGES` = `['20mg_50nm_500kx_013', '20mg_50nm_500kx_009', '20mg_50nm_350kx_007', '20mg_50nm_350kx_011', '20mg_100nm_80kx_007', '20mg_100nm_80kx_011', '20mg_350nm_80kx_005']` — `main`
- `EXPAND_LAMBDA_STEP` = `0.1` — `lambda_grid`
- `EXPAND_PHI_TARGET` = `PHI_WET` — `main`
- `EXPAND_PROCESSES` = `12` — `main`
- `EXPAND_WEIGHTS` = `{'balanced': {'length': 1.0, 'curvature': 1.0, 'junction_distance': 1.0, 'contact': 100.0}, 'length+curvature held': {'length': 100.0, 'curvature': 100.0, 'junction_distance': 1.0, 'contact': 100.0}, 'junction distances held': {'length': 1.0, 'curvature': 1.0, 'junction_distance': 100.0, 'contact': 100.0}, 'only junctions held': {'length': 0.01, 'curvature': 0.01, 'junction_distance': 0.01, 'contact': 100.0}, 'contacts released': {'length': 1.0, 'curvature': 1.0, 'junction_distance': 0.0, 'contact': 0.0}}` — `assemble_cube`, `main`, `run_task`
- `OUTPUT_ROOT` = `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation` — `<module>`
- `RECON_BATCH_OUT` = `E:\Daten Promotion Sicherung\SEM Hydrogel\CPT\Rekonstruktion_Batch` — `image_curves`, `main`
- `RECON_FIBRIL_THICKNESS_NM` = `9.0` — `<module>`

Globale Pfad-/Dateibindungen und Defaults:

- `OUT = C.OUTPUT_ROOT / 'expansion'` → `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation\expansion`
- `TASKS = OUT / 'tasks'` → `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation\expansion\tasks`
- `D_F = C.RECON_FIBRIL_THICKNESS_NM` → `9.0`
- `CONTACT = C.EXPAND_CONTACT_FACTOR * D_F` → `13.5`
- `CUBE = 'cube'` → `cube`

### Interne Skriptabhängigkeiten

Keine explizite Skriptkante erkannt; Daten-/Bibliotheksabhängigkeiten sind davon unabhängig.

### Ein-/Ausgaben und Formate

Quellzeilen und konkrete Ausdrücke; Pfadkontext siehe obige Bindungen. Serialisierung im Speicher im JSON gesondert erfasst.

- Zeile 57, `log`, `write`: `open(OUT / 'run_log.txt', 'a', encoding='utf-8')`; Format .txt
- Zeile 99, `image_curves`, `read_candidate`: `pickle.load(open(d / 'cache' / 'fibrils.pkl', 'rb'))`; Format .pkl
- Zeile 99, `image_curves`, `read`: `open(d / 'cache' / 'fibrils.pkl', 'rb')`; Format .pkl
- Zeile 123, `cube_network`, `read_candidate`: `pickle.load(open(C.CACHE_DIR / f'cube_{C.EXPAND_CUBE_STATE}_network.pkl', 'rb'))`; Format .pkl
- Zeile 123, `cube_network`, `read`: `open(C.CACHE_DIR / f'cube_{C.EXPAND_CUBE_STATE}_network.pkl', 'rb')`; Format .pkl
- Zeile 158, `run_task`, `write_candidate`: `pickle.dump(out, open(path, 'wb'))`
- Zeile 158, `run_task`, `write`: `open(path, 'wb')`
- Zeile 172, `assemble_cube`, `create_directory`: `(OUT / 'cube_networks').mkdir(exist_ok=True)`
- Zeile 174, `assemble_cube`, `read_candidate`: `pickle.load(open(TASKS / f"{CUBE}__{v.replace(' ', '_').replace('+', 'and')}.pkl", 'rb'))`; Format .pkl
- Zeile 174, `assemble_cube`, `read`: `open(TASKS / f"{CUBE}__{v.replace(' ', '_').replace('+', 'and')}.pkl", 'rb')`; Format .pkl
- Zeile 184, `assemble_cube`, `write_candidate`: `pickle.dump(enet, open(OUT / 'cube_networks' / f"{v.replace(' ', '_')}_lam{l_:.4f}.pkl", 'wb'))`; Format .pkl
- Zeile 184, `assemble_cube`, `write`: `open(OUT / 'cube_networks' / f"{v.replace(' ', '_')}_lam{l_:.4f}.pkl", 'wb')`; Format .pkl
- Zeile 188, `assemble_cube`, `write_candidate`: `(OUT / 'expansion_cube.json').write_text(json.dumps(jsonable(cube), indent=1), encoding='utf-8')`; Format .json
- Zeile 194, `main`, `create_directory`: `OUT.mkdir(parents=True, exist_ok=True)`
- Zeile 195, `main`, `create_directory`: `TASKS.mkdir(exist_ok=True)`
- Zeile 200, `main`, `read_candidate`: `(C.RECON_BATCH_OUT / 'network_statistics_20mg.json').read_text(encoding='utf-8')`; Format .json
- Zeile 228, `main`, `read_candidate`: `pickle.load(open(p, 'rb'))`
- Zeile 228, `main`, `read`: `open(p, 'rb')`
- Zeile 241, `main`, `read_candidate`: `pickle.load(open(TASKS / f"{nw}__{v.replace(' ', '_').replace('+', 'and')}.pkl", 'rb'))`; Format .pkl
- Zeile 241, `main`, `read`: `open(TASKS / f"{nw}__{v.replace(' ', '_').replace('+', 'and')}.pkl", 'rb')`; Format .pkl
- Zeile 251, `main`, `write_candidate`: `np.savez_compressed(OUT / f'detail_{name}.npz', X0=G.X0, starts=G.starts, junctions=G.junctions, anchors=G.anchors, centre=G.centre, chain_rods=np.array(json.dumps(rod_of)), kept_chains=np.array(G.extra['kept_chains']), bounds=np.array(bounds), **keepX)`; Format .npz
- Zeile 255, `main`, `write_candidate`: `(OUT / 'expansion_images.json').write_text(json.dumps(res, indent=1), encoding='utf-8')`; Format .json

Datei-/Formatsignale im gesamten Skript (einschließlich lokal gebundener Pfade und delegierter Ausgabeziele; auch Docstring-Hinweise, daher Kandidaten):

- Zeile 1: ` Artificial expansion of the network (user, 2026-11-10, docs/task_data_chapter_expansion.md), geometry part (hydrosim/expand.py).  A  Experimental network geometry: the 3D reconstructions of the 7 BSE 20 mg/mL images ...`; .json, .md, .npz, .pkl
- Zeile 163: `expansion_cube.json from the cube task caches; Monte-Carlo phi of the tube union at the target lambdas; networks of the     EXPAND_CUBE_VARIANTS at these lambdas for expansion_diffusion.py. Callable on its own once th...`; .json
- Zeile 146: `.pkl`; .pkl
- Zeile 57: `run_log.txt`; .txt
- Zeile 188: `expansion_cube.json`; .json
- Zeile 255: `expansion_images.json`; .json
- Zeile 99: `fibrils.pkl`; .pkl
- Zeile 123: `_network.pkl`; .pkl
- Zeile 200: `network_statistics_20mg.json`; .json
- Zeile 174: `.pkl`; .pkl
- Zeile 251: `.npz`; .npz
- Zeile 241: `.pkl`; .pkl
- Zeile 223: `.pkl`; .pkl
- Zeile 184: `.pkl`; .pkl

### Importseiteneffekte / globaler Kontext

- Zeile 37: `os.environ.setdefault('OMP_NUM_THREADS', '1')`
- Zeile 38: `os.environ.setdefault('MKL_NUM_THREADS', '1')`
- Zeile 39: `os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')`
- Zeile 42: `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- Zeile 46: `sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)`
- Zeile 47: `warnings.filterwarnings('ignore')`

## scripts/expansion/expansion_z.py

Expansion of the reconstructed network along z only (user, 2026-11-11: "eine Version, in der nur z aufgebläht wird. Das ist plausibel.
Die Parameter, die man aus dem SEM-Bild herauslesen kann bezüglich der Länge zwischen den Kreuzungen und auch die Kurvigkeit, soll
erhalten bleiben"; "Ich bin eher für Kontakterhalt als Längenerhalt").

Model (hydrosim/expand.expand_z): x and y of every bead stay as reconstructed, so the projected lengths between crossings and the
projected curvature - everything the SEM image shows - are kept exactly; every junction keeps its contact (the z offset of its two
beads); every bond takes the z increment of the affine expansion lambda_z as far as the contacts allow.
lambda_z from the polymer amount: the gel holds a fixed amount of polymer (20 mg/mL), so the volume has to grow by phi0 / 1.48 %
(lambda_z = phi0 / EXPAND_Z_PHI_TARGET, as lambda^3 = phi0 / phi of the isotropic expansion). The tilted fibrils get longer in 3D on
the way; with their radius kept, the tubes then hold more volume than the polymer can fill: phi_tube(lambda_z) is reported, and its
limit for lambda_z -> infinity, phi_inf = sum(pi r^2 |dz0|) / V0 (only the z increments grow), shows whether 1.48 % can be reached
as a tube volume at all (lambda_z_tube, None if phi_inf >= 1.48 %).

Networks: the 7 reconstructed BSE slabs (as expansion_network.py; open, no anchors needed because x, y do not move) and the periodic
SEM cube (EXPAND_CUBE_STATE; Lz -> lambda_z Lz). For the cube the target is set on the Monte Carlo volume fraction of the tube union:
the tube sum is scaled by phi_MC0 / phi_sum0 of the start (overlaps of touching fibrils); cube_particles measures phi again.

Output OUTPUT_ROOT/expansion/z/: expansion_z.json (per network: phi0, lambda_z for 1.48 %, metrics over lambda_z), detail_<image>.npz
(beads before / after for the figure), cube_networks/z_lam<lambda_z>.pkl (one per EXPAND_Z_CUBE_PHI, for expansion_z_diffusion.py).
Figure: scripts/figures/figures_data_chapter.py.

### Einstieg und Varianten

[scripts/expansion/expansion_z.py:106](../../scripts/expansion/expansion_z.py)

~~~python
if __name__ == '__main__':
    main()
~~~

### Funktionen und Klassen

- `phi_inf(G)` — Zeile 46
- `series(G, T, lam_star)` — Zeile 52
- `main()` — Zeile 61

### Eingabeparameter / Konfiguration

Direkte Verweise auf hydrosim.config; kein vollständiger transitiver Defaultvertrag:

- `EXPAND_DETAIL_IMAGE` = `20mg_50nm_350kx_011` — `main`
- `EXPAND_IMAGES` = `['20mg_50nm_500kx_013', '20mg_50nm_500kx_009', '20mg_50nm_350kx_007', '20mg_50nm_350kx_011', '20mg_100nm_80kx_007', '20mg_100nm_80kx_011', '20mg_350nm_80kx_005']` — `main`
- `EXPAND_Z_CUBE_PHI` = `(0.06, 0.0429, 0.03, PHI_WET)` — `main`
- `EXPAND_Z_GRID_N` = `12` — `series`
- `EXPAND_Z_PHI_TARGET` = `PHI_WET` — `main`
- `OUTPUT_ROOT` = `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation` — `<module>`

Globale Pfad-/Dateibindungen und Defaults:

- `OUT = C.OUTPUT_ROOT / 'expansion' / 'z'` → `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation\expansion\z`

### Interne Skriptabhängigkeiten

- [scripts/expansion/expansion_network.py](../../scripts/expansion/expansion_network.py) — direct_call_candidate: scripts.expansion.expansion_network.cube_graph, direct_call_candidate: scripts.expansion.expansion_network.cube_network, direct_call_candidate: scripts.expansion.expansion_network.image_graph, import_candidate: scripts.expansion.expansion_network

### Ein-/Ausgaben und Formate

Quellzeilen und konkrete Ausdrücke; Pfadkontext siehe obige Bindungen. Serialisierung im Speicher im JSON gesondert erfasst.

- Zeile 62, `main`, `create_directory`: `OUT.mkdir(parents=True, exist_ok=True)`
- Zeile 63, `main`, `create_directory`: `(OUT / 'cube_networks').mkdir(exist_ok=True)`
- Zeile 82, `main`, `write_candidate`: `np.savez_compressed(OUT / f'detail_{name}.npz', X0=G.X0, X=X, starts=G.starts, junctions=G.junctions, lambda_z=lz)`; Format .npz
- Zeile 95, `main`, `write_candidate`: `pickle.dump(nz, open(OUT / 'cube_networks' / f'z_lam{lz:.4f}.pkl', 'wb'))`; Format .pkl
- Zeile 95, `main`, `write`: `open(OUT / 'cube_networks' / f'z_lam{lz:.4f}.pkl', 'wb')`; Format .pkl
- Zeile 102, `main`, `write_candidate`: `(OUT / 'expansion_z.json').write_text(json.dumps(res, indent=1, default=float), encoding='utf-8')`; Format .json

Datei-/Formatsignale im gesamten Skript (einschließlich lokal gebundener Pfade und delegierter Ausgabeziele; auch Docstring-Hinweise, daher Kandidaten):

- Zeile 1: ` Expansion of the reconstructed network along z only (user, 2026-11-11: "eine Version, in der nur z aufgebläht wird. Das ist plausibel. Die Parameter, die man aus dem SEM-Bild herauslesen kann bezüglich der Länge zwis...`; .json, .npz, .pkl
- Zeile 102: `expansion_z.json`; .json
- Zeile 82: `.npz`; .npz
- Zeile 95: `.pkl`; .pkl

### Importseiteneffekte / globaler Kontext

- Zeile 37: `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- Zeile 38: `sys.path.insert(0, str(Path(__file__).resolve().parent))`
- Zeile 42: `sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)`

## scripts/figures/figures.py

Figures and the result workbook (consumer stage: reads caches only, never raw data, no refits).

Reads:  cache/reference.pkl, cache/sem_sweep.pkl (sem_parameter_fit.py),
        cache/state_wet.pkl, cache/state_sem_fit.pkl (network_states.py)
Writes: figures/*.pdf (plots), figures/*.png (images, 600 dpi), hydrogel_simulation_results.xlsx
Raw reference SEM image for the side-by-side panel is read once, read-only.

### Einstieg und Varianten

[scripts/figures/figures.py:392](../../scripts/figures/figures.py)

~~~python
if __name__ == '__main__':
    main()
~~~

### Funktionen und Klassen

- `load(name)` — Zeile 40
- `col(base, cat, suffix)` — Zeile 45
- `fig_fit(sweep, ref)` — Zeile 49
- `fig_refine(refine)` — Zeile 91
- `_crop(a)` — Zeile 122
- `_gray(ax, img, lo=0.5, hi=99.9)` — Zeile 128
- `fig_sem(state, ref)` — Zeile 134
- `matplotlib_cmap()` — Zeile 177
- `_ref_row(row)` — Zeile 182
- `fig_iou(state)` — Zeile 189
- `pore_table(states, ref)` — Zeile 205
- `fig_pores(table)` — Zeile 232
- `fig_diffusion(states, dls)` — Zeile 255
- `fig_ratio(states, table)` — Zeile 303
- `fig_network(states)` — Zeile 331
- `workbook(sweep, refine, ref, states, table)` — Zeile 350
- `main()` — Zeile 369

### Eingabeparameter / Konfiguration

Direkte Verweise auf hydrosim.config; kein vollständiger transitiver Defaultvertrag:

- `CACHE_DIR` = `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation\cache` — `load`, `main`
- `OUTPUT_ROOT` = `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation` — `<module>`, `workbook`
- `REFERENCE_RUN` = `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\HyPoPy Results\Porenanalyse_Auswertungsbilder_20261008_205336` — `_ref_row`
- `SEM_FIT_Q` = `30.0` — `fig_refine`
- `SEM_PIXEL_NM` = `0.770833` — `fig_sem`
- `SEM_VISIBLE_DEPTH_NM` = `105.0` — `fig_sem`

Globale Pfad-/Dateibindungen und Defaults:

- `FIG_DIR = C.OUTPUT_ROOT / 'figures'` → `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation\figures`
- `EXAMPLE_REFERENCE = '20mg_50nm_350kx_011.tif'` → `20mg_50nm_350kx_011.tif`
- `CROP = (360, 512)` → `[360, 512]`
- `SCALEBAR_NM = 50.0` → `50.0`
- `STATES = ('wet', 'sem_fit')` → `['wet', 'sem_fit']`
- `PAIRS = [('Porenanteil', 'Pore fraction', ''), ('lt_mean', 'Local thickness (nm)', '_nm'), ('edm', 'EDM diameter (nm)', '_nm'), ('circularity', 'Circularity', ''), ('aspect_ratio', 'Aspect ratio', ''), ('solidity', 'Solidity', '')]` → `[['Porenanteil', 'Pore fraction', ''], ['lt_mean', 'Local thickness (nm)', '_nm'], ['edm', 'EDM diameter (nm)', '_nm'], ['circularity', 'Circularity', ''], ['aspect_ratio', 'Aspect ratio', ''], ['solidity', 'Solidity', '']]`

### Interne Skriptabhängigkeiten

Keine explizite Skriptkante erkannt; Daten-/Bibliotheksabhängigkeiten sind davon unabhängig.

### Ein-/Ausgaben und Formate

Quellzeilen und konkrete Ausdrücke; Pfadkontext siehe obige Bindungen. Serialisierung im Speicher im JSON gesondert erfasst.

- Zeile 41, `load`, `read`: `open(C.CACHE_DIR / name, 'rb')`
- Zeile 42, `load`, `read_candidate`: `pickle.load(fh)`
- Zeile 76, `fig_fit`, `write_candidate`: `P.save(fig, FIG_DIR / 'sem_fit_measures_vs_densification.pdf')`; Format .pdf
- Zeile 88, `fig_fit`, `write_candidate`: `P.save(fig, FIG_DIR / 'sem_fit_score.pdf')`; Format .pdf
- Zeile 119, `fig_refine`, `write_candidate`: `P.save(fig, FIG_DIR / 'sem_fit_refinement_score.pdf')`; Format .pdf
- Zeile 173, `fig_sem`, `write_candidate`: `P.save(fig, FIG_DIR / f"sem_simulated_vs_measured_{state['name']}.png")`; Format .png
- Zeile 184, `_ref_row`, `read_candidate`: `pd.read_csv(C.REFERENCE_RUN / 'Zusammenfassung_unthresholded.csv')`; Format .csv
- Zeile 202, `fig_iou`, `write_candidate`: `P.save(fig, FIG_DIR / f"sem_threshold_iou_{state['name']}.pdf")`; Format .pdf
- Zeile 252, `fig_pores`, `write_candidate`: `P.save(fig, FIG_DIR / 'pore_size_comparison.pdf')`; Format .pdf
- Zeile 273, `fig_diffusion`, `write_candidate`: `P.save(fig, FIG_DIR / 'diffusion_msd_dls_sizes.pdf')`; Format .pdf
- Zeile 300, `fig_diffusion`, `write_candidate`: `P.save(fig, FIG_DIR / 'diffusion_vs_particle_size.pdf')`; Format .pdf
- Zeile 328, `fig_ratio`, `write_candidate`: `P.save(fig, FIG_DIR / 'diffusion_vs_size_over_pore_size.pdf')`; Format .pdf
- Zeile 347, `fig_network`, `write_candidate`: `P.save(fig, FIG_DIR / f"network_block_{s['name']}.png")`; Format .png
- Zeile 352, `workbook`, `write_candidate`: `pd.ExcelWriter(path)`
- Zeile 353, `workbook`, `write_candidate`: `pd.DataFrame([{'parameter': k, 'value': getattr(C, k)} for k in dir(C) if k.isupper()]).astype(str).to_excel(xw, sheet_name='config', index=False)`
- Zeile 355, `workbook`, `write_candidate`: `ref.drop(columns=[c for c in ref.columns if c.startswith('app_')]).to_excel(xw, sheet_name='reference_measured', index=False)`
- Zeile 356, `workbook`, `write_candidate`: `sweep['score'].to_excel(xw, sheet_name='fit_score', index=False)`
- Zeile 357, `workbook`, `write_candidate`: `sweep['images'].to_excel(xw, sheet_name='fit_images', index=False)`
- Zeile 358, `workbook`, `write_candidate`: `refine['score'].to_excel(xw, sheet_name='refine_score', index=False)`
- Zeile 359, `workbook`, `write_candidate`: `table.to_excel(xw, sheet_name='pore_size_comparison', index=False)`
- Zeile 361, `workbook`, `write_candidate`: `s['sem_table'].to_excel(xw, sheet_name=f"{s['name']}_sem", index=False)`
- Zeile 362, `workbook`, `write_candidate`: `pd.DataFrame([s['cube']['geometry']]).to_excel(xw, sheet_name=f"{s['name']}_geometry3d", index=False)`
- Zeile 363, `workbook`, `write_candidate`: `pd.DataFrame(s['cube']['access']).to_excel(xw, sheet_name=f"{s['name']}_accessible", index=False)`
- Zeile 364, `workbook`, `write_candidate`: `pd.DataFrame([{k: v for k, v in r.items() if k not in ('records', 'msd')} for r in s['cube']['bd']]).to_excel(xw, sheet_name=f"{s['name']}_diffusion", index=False)`
- Zeile 371, `main`, `read_candidate`: `load('reference.pkl')`; Format .pkl
- Zeile 372, `main`, `read_candidate`: `load('sem_sweep.pkl')`; Format .pkl
- Zeile 374, `main`, `read_candidate`: `load('sem_refine.pkl')`; Format .pkl
- Zeile 376, `main`, `read_candidate`: `load(f'state_{n}.pkl')`; Format .pkl

Datei-/Formatsignale im gesamten Skript (einschließlich lokal gebundener Pfade und delegierter Ausgabeziele; auch Docstring-Hinweise, daher Kandidaten):

- Zeile 1: ` Figures and the result workbook (consumer stage: reads caches only, never raw data, no refits).  Reads:  cache/reference.pkl, cache/sem_sweep.pkl (sem_parameter_fit.py),         cache/state_wet.pkl, cache/state_sem_f...`; .pdf, .pkl, .png, .xlsx
- Zeile 31: `20mg_50nm_350kx_011.tif`; .tif
- Zeile 351: `hydrogel_simulation_results.xlsx`; .xlsx
- Zeile 371: `reference.pkl`; .pkl
- Zeile 372: `sem_sweep.pkl`; .pkl
- Zeile 374: `sem_refine.pkl`; .pkl
- Zeile 184: `Zusammenfassung_unthresholded.csv`; .csv
- Zeile 76: `sem_fit_measures_vs_densification.pdf`; .pdf
- Zeile 88: `sem_fit_score.pdf`; .pdf
- Zeile 119: `sem_fit_refinement_score.pdf`; .pdf
- Zeile 252: `pore_size_comparison.pdf`; .pdf
- Zeile 273: `diffusion_msd_dls_sizes.pdf`; .pdf
- Zeile 300: `diffusion_vs_particle_size.pdf`; .pdf
- Zeile 328: `diffusion_vs_size_over_pore_size.pdf`; .pdf
- Zeile 376: `.pkl`; .pkl
- Zeile 173: `.png`; .png
- Zeile 202: `.pdf`; .pdf
- Zeile 347: `.png`; .png
- Zeile 376: `.pkl`; .pkl

### Importseiteneffekte / globaler Kontext

- Zeile 23: `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- Zeile 353, `workbook`: `getattr(C, k)`

## scripts/figures/figures_apartment_dummy.py

Figures of the apartment dummy (consumer of scripts/networks/apartment_dummy.py, reads OUTPUT_ROOT/apartment_dummy;
panel F also reads OUTPUT_ROOT/cube_particles/<SIM_CUBE_NAME> of cube_particles.py when it exists):
  apartment_dummy.pdf  A floor plan at z = 1 m (cut through the doors); B clear room areas; C pore-size distributions
                       (3D maximum inscribed sphere, SNOW pores, HyPoPy LT of the floor plan) with door width and particle sizes;
                       D D(t)/D0 = MSD / (6 D0 t); E long-time D/D0 vs particle diameter, step check;
                       F D/D0 vs particle diameter / throat diameter: apartment and hydrogel cube
  floor_plan.png       the floor plan alone

### Einstieg und Varianten

[scripts/figures/figures_apartment_dummy.py:107](../../scripts/figures/figures_apartment_dummy.py)

~~~python
if __name__ == '__main__':
    main()
~~~

### Funktionen und Klassen

- `load(name)` — Zeile 32
- `floor(ax, img)` — Zeile 36
- `main()` — Zeile 42

### Eingabeparameter / Konfiguration

Direkte Verweise auf hydrosim.config; kein vollständiger transitiver Defaultvertrag:

- `APT_DOOR_CM` = `[86.0, 200.0]` — `main`
- `APT_GRID_CM` = `2.0` — `floor`
- `APT_PARTICLES_CM` = `[1.0, 50.0, 80.0, 100.0]` — `main`
- `APT_ROOM_AREA_M2` = `[3.0, 17.0]` — `main`
- `APT_STEP_CHECK_CM` = `[5.0, 2.5]` — `main`
- `APT_STEP_CM` = `10.0` — `main`
- `OUTPUT_ROOT` = `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation` — `<module>`
- `SIM_CUBE_NAME` = `chapter_d10` — `<module>`

Globale Pfad-/Dateibindungen und Defaults:

- `OUT = C.OUTPUT_ROOT / 'apartment_dummy'` → `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation\apartment_dummy`
- `CUBE = C.OUTPUT_ROOT / 'cube_particles' / C.SIM_CUBE_NAME` → `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation\cube_particles\chapter_d10`

### Interne Skriptabhängigkeiten

Keine explizite Skriptkante erkannt; Daten-/Bibliotheksabhängigkeiten sind davon unabhängig.

### Ein-/Ausgaben und Formate

Quellzeilen und konkrete Ausdrücke; Pfadkontext siehe obige Bindungen. Serialisierung im Speicher im JSON gesondert erfasst.

- Zeile 33, `load`, `read_candidate`: `(OUT / name).read_text(encoding='utf-8')`
- Zeile 43, `main`, `read_candidate`: `load('summary.json')`; Format .json
- Zeile 43, `main`, `read_candidate`: `load('pores.json')`; Format .json
- Zeile 44, `main`, `read_candidate`: `np.load(OUT / 'cuts.npz')`; Format .npz
- Zeile 45, `main`, `read_candidate`: `load(f"bd_d{r['diameter_cm']:g}_step{r['step_cm']:g}.json")`; Format .json
- Zeile 89, `main`, `read_candidate`: `(CUBE / 'summary.json').read_text(encoding='utf-8')`; Format .json
- Zeile 99, `main`, `write_candidate`: `P.save(fig, OUT / 'apartment_dummy.pdf')`; Format .pdf
- Zeile 103, `main`, `write_candidate`: `P.save(fig, OUT / 'floor_plan.png')`; Format .png

Datei-/Formatsignale im gesamten Skript (einschließlich lokal gebundener Pfade und delegierter Ausgabeziele; auch Docstring-Hinweise, daher Kandidaten):

- Zeile 1: ` Figures of the apartment dummy (consumer of scripts/networks/apartment_dummy.py, reads OUTPUT_ROOT/apartment_dummy; panel F also reads OUTPUT_ROOT/cube_particles/<SIM_CUBE_NAME> of cube_particles.py when it exists): ...`; .pdf, .png
- Zeile 43: `summary.json`; .json
- Zeile 43: `pores.json`; .json
- Zeile 44: `cuts.npz`; .npz
- Zeile 45: `.json`; .json
- Zeile 99: `apartment_dummy.pdf`; .pdf
- Zeile 103: `floor_plan.png`; .png
- Zeile 88: `summary.json`; .json
- Zeile 89: `summary.json`; .json

### Importseiteneffekte / globaler Kontext

- Zeile 22: `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- Zeile 27: `sys.stdout.reconfigure(encoding='utf-8')`

## scripts/figures/figures_complete_run.py

Figures of the complete run on the calibrated cube (consumer: reads complete_run.json, the example cross-sections and
the cube geometry cache; no computation besides the HyPoPy local-thickness map of the three example sections).
Style: Styleguide_Figures_Dissertation.md (hydrosim/plotting.py). Output OUTPUT_ROOT/<CUBE_STATE>/complete_run/figures.

### Einstieg und Varianten

[scripts/figures/figures_complete_run.py:124](../../scripts/figures/figures_complete_run.py)

~~~python
if __name__ == '__main__':
    main()
~~~

### Funktionen und Klassen

- `fig_sections(examples)` — Zeile 29
- `fig_pores(run, geo)` — Zeile 52
- `fig_msd(run)` — Zeile 78
- `main()` — Zeile 113

### Eingabeparameter / Konfiguration

Direkte Verweise auf hydrosim.config; kein vollständiger transitiver Defaultvertrag:

- `CACHE_DIR` = `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation\cache` — `main`
- `CUBE_STATE` = `measured_20mg_D105` — `<module>`, `main`
- `FIELD_H_NM` = `1.0` — `fig_sections`
- `HYDRO_ANALYSIS_ROOT` = `C:\Users\Jonas\Documents\GitHub\Hydrogel-Data-Analysis` — `fig_msd`
- `OUTPUT_ROOT` = `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation` — `<module>`

Globale Pfad-/Dateibindungen und Defaults:

- `RUN = C.OUTPUT_ROOT / C.CUBE_STATE / 'complete_run'` → `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation\measured_20mg_D105\complete_run`
- `FIG = RUN / 'figures'` → `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation\measured_20mg_D105\complete_run\figures`

### Interne Skriptabhängigkeiten

Keine explizite Skriptkante erkannt; Daten-/Bibliotheksabhängigkeiten sind davon unabhängig.

### Ein-/Ausgaben und Formate

Quellzeilen und konkrete Ausdrücke; Pfadkontext siehe obige Bindungen. Serialisierung im Speicher im JSON gesondert erfasst.

- Zeile 37, `fig_sections`, `write_candidate`: `plt.get_cmap('viridis').copy()`
- Zeile 49, `fig_sections`, `write_candidate`: `P.save(fig, FIG / 'cross_sections_local_thickness.png')`; Format .png
- Zeile 75, `fig_pores`, `write_candidate`: `P.save(fig, FIG / 'pore_size_2d_vs_3d.pdf')`; Format .pdf
- Zeile 110, `fig_msd`, `write_candidate`: `P.save(fig, FIG / 'msd_simulated_vs_spt.pdf')`; Format .pdf
- Zeile 115, `main`, `read_candidate`: `(RUN / 'complete_run.json').read_text(encoding='utf-8')`; Format .json
- Zeile 116, `main`, `read_candidate`: `np.load(RUN / 'cross_sections_examples.npz')`; Format .npz
- Zeile 117, `main`, `read_candidate`: `pickle.load(open(C.CACHE_DIR / f'cube_{C.CUBE_STATE}_geometry.pkl', 'rb'))`; Format .pkl
- Zeile 117, `main`, `read`: `open(C.CACHE_DIR / f'cube_{C.CUBE_STATE}_geometry.pkl', 'rb')`; Format .pkl

Datei-/Formatsignale im gesamten Skript (einschließlich lokal gebundener Pfade und delegierter Ausgabeziele; auch Docstring-Hinweise, daher Kandidaten):

- Zeile 1: ` Figures of the complete run on the calibrated cube (consumer: reads complete_run.json, the example cross-sections and the cube geometry cache; no computation besides the HyPoPy local-thickness map of the three exampl...`; .json, .md
- Zeile 49: `cross_sections_local_thickness.png`; .png
- Zeile 75: `pore_size_2d_vs_3d.pdf`; .pdf
- Zeile 110: `msd_simulated_vs_spt.pdf`; .pdf
- Zeile 116: `cross_sections_examples.npz`; .npz
- Zeile 115: `complete_run.json`; .json
- Zeile 117: `_geometry.pkl`; .pkl

### Importseiteneffekte / globaler Kontext

- Zeile 20: `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`

## scripts/figures/figures_cube.py

Figures and workbook of the calibrated 20 mg/mL network (consumer stage: reads caches and result files only,
no refits). Style: Styleguide_Figures_Dissertation.md (hydrosim/plotting.py), plots PDF, images PNG 600 dpi,
English labels, no titles.

Reads:  CACHE_DIR/cube_<CUBE_STATE>_{network,geometry,print,diffusion,sem_D<D>}.pkl (cube_measured.py)
        CUBE_CAL_OUT/**/result.json, CUBE_CAL_OUT/block_D<D>/measured_hypopy_rule.json (cube_calibration.py)
        CUBE_CAL_OUT/block_D<D>/<point with the cube parameters>/synthetic_sem.npy (SEM figure, no tiling)
        RECON_BATCH_OUT/network_statistics_20mg.json, pores3d.json (measured images)
        OUTPUT_ROOT/spt_comparison/spt_comparison.json (spt_comparison.py: measured SPT D/D0)
        OUTPUT_ROOT/print_<edge>mm/*_summary.json (cube_print.py)
        the measured image REF (read-only) for the side-by-side panel
Writes: <STATE_DIR>/figures_cube/*.pdf|png, <STATE_DIR>/hydrogel_cube_results.xlsx (STATE_DIR = OUTPUT_ROOT for the D60
        cube, OUTPUT_ROOT/<CUBE_STATE> otherwise)

### Einstieg und Varianten

[scripts/figures/figures_cube.py:290](../../scripts/figures/figures_cube.py)

~~~python
if __name__ == '__main__':
    main()
~~~

### Funktionen und Klassen

- `cache(stage)` — Zeile 49
- `measured()` — Zeile 54
- `calibration()` — Zeile 59
- `_crop(a)` — Zeile 71
- `fig_sem(img_meas, img_syn, thr_meas, thr_syn, px)` — Zeile 77
- `fig_calibration(cal, meas)` — Zeile 96
- `fig_lp(cal, meas)` — Zeile 132
- `fig_pores(geo, hyp_cube, hyp_meas, pores3d_meas)` — Zeile 156
- `fig_diffusion(bd, geo, dls, spt)` — Zeile 183
- `fig_network(net)` — Zeile 211
- `main()` — Zeile 237

### Eingabeparameter / Konfiguration

Direkte Verweise auf hydrosim.config; kein vollständiger transitiver Defaultvertrag:

- `CACHE_DIR` = `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation\cache` — `cache`
- `CUBE_ADHESION_GAP_NM` = `0.0` — `fig_calibration`, `main`
- `CUBE_CAL_OUT` = `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation\cube_calibration` — `calibration`, `main`
- `CUBE_CAL_TARGETS` = `['rho_L_core', 'segment_length_median_nm', 'node_degree_mean', 'contacts_per_um_fibre', 'ends_connected_fraction', 'x_touching_fraction', 'fibril_length_median_nm', 'Lp3d_nm', 'Lp2d_nm']` — `fig_calibration`
- `CUBE_PERSISTENCE_NM` = `450.0` — `fig_calibration`, `fig_lp`, `main`
- `CUBE_PHI` = `0.12` — `fig_calibration`, `main`
- `CUBE_STATE` = `measured_20mg_D105` — `<module>`, `cache`, `main`
- `HYDRO_ANALYSIS_ROOT` = `C:\Users\Jonas\Documents\GitHub\Hydrogel-Data-Analysis` — `main`
- `OUTPUT_ROOT` = `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation` — `<module>`, `main`
- `PRINT_EDGE_MM` = `200.0` — `main`
- `RECON_BATCH_IN` = `E:\Daten Promotion Sicherung\SEM Hydrogel\CPT` — `main`
- `RECON_BATCH_OUT` = `E:\Daten Promotion Sicherung\SEM Hydrogel\CPT\Rekonstruktion_Batch` — `main`, `measured`
- `SEM_VISIBLE_DEPTH_NM` = `105.0` — `<module>`, `fig_calibration`

Globale Pfad-/Dateibindungen und Defaults:

- `STATE_DIR = C.OUTPUT_ROOT if C.CUBE_STATE == 'measured_20mg_D60' else C.OUTPUT_ROOT / C.CUBE_STATE` → `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation\measured_20mg_D105`
- `FIG = STATE_DIR / 'figures_cube'` → `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation\measured_20mg_D105\figures_cube`
- `REF = '20mg_50nm_500kx_013'` → `20mg_50nm_500kx_013`
- `CROP = (360, 512)` → `[360, 512]`
- `SCALEBAR_NM = 50.0` → `50.0`
- `D = f'D{C.SEM_VISIBLE_DEPTH_NM:g}'` → `D105`
- `TARGET_LABELS = {'rho_L_core': 'Fibre length density (core)', 'segment_length_median_nm': 'Segment length', 'node_degree_mean': 'Node degree', 'contacts_per_um_fibre': 'Contacts per µm fibre', 'ends_connected_fraction': 'Connected ends', 'x_touching_fraction': 'Touching crossings', 'fibril_length_median_nm': 'Visible fibril length', 'Lp3d_nm': 'Persistence length 3D', 'Lp2d_nm': 'Persistence length 2D'}` → `{'rho_L_core': 'Fibre length density (core)', 'segment_length_median_nm': 'Segment length', 'node_degree_mean': 'Node degree', 'contacts_per_um_fibre': 'Contacts per µm fibre', 'ends_connected_fraction': 'Connected ends', 'x_touching_fraction': 'Touching crossings', 'fibril_length_median_nm': 'Visible fibril length', 'Lp3d_nm': 'Persistence length 3D', 'Lp2d_nm': 'Persistence length 2D'}`

### Interne Skriptabhängigkeiten

Keine explizite Skriptkante erkannt; Daten-/Bibliotheksabhängigkeiten sind davon unabhängig.

### Ein-/Ausgaben und Formate

Quellzeilen und konkrete Ausdrücke; Pfadkontext siehe obige Bindungen. Serialisierung im Speicher im JSON gesondert erfasst.

- Zeile 50, `cache`, `read`: `open(C.CACHE_DIR / f'cube_{C.CUBE_STATE}_{stage}.pkl', 'rb')`; Format .pkl
- Zeile 51, `cache`, `read_candidate`: `pickle.load(fh)`
- Zeile 55, `measured`, `read_candidate`: `(C.RECON_BATCH_OUT / 'network_statistics_20mg.json').read_text(encoding='utf-8')`; Format .json
- Zeile 61, `calibration`, `filesystem_enumeration`: `C.CUBE_CAL_OUT.glob('**/result.json')`; Format .json
- Zeile 62, `calibration`, `read_candidate`: `f.read_text(encoding='utf-8')`
- Zeile 93, `fig_sem`, `write_candidate`: `P.save(fig, FIG / 'sem_measured_vs_synthetic.png')`; Format .png
- Zeile 129, `fig_calibration`, `write_candidate`: `P.save(fig, FIG / 'calibration_z_scores.pdf')`; Format .pdf
- Zeile 153, `fig_lp`, `write_candidate`: `P.save(fig, FIG / 'persistence_length_calibration.pdf')`; Format .pdf
- Zeile 180, `fig_pores`, `write_candidate`: `P.save(fig, FIG / 'pore_sizes_cube_vs_measured.pdf')`; Format .pdf
- Zeile 208, `fig_diffusion`, `write_candidate`: `P.save(fig, FIG / 'diffusion_vs_particle_size.pdf')`; Format .pdf
- Zeile 234, `fig_network`, `write_candidate`: `P.save(fig, FIG / 'cube_network_3d.png')`; Format .png
- Zeile 242, `main`, `create_directory`: `FIG.mkdir(parents=True, exist_ok=True)`
- Zeile 246, `main`, `read_candidate`: `(C.CUBE_CAL_OUT / f'block_{D}' / 'measured_hypopy_rule.json').read_text(encoding='utf-8')`; Format .json
- Zeile 250, `main`, `read_candidate`: `(C.RECON_BATCH_OUT / 'pores3d.json').read_text(encoding='utf-8')`; Format .json
- Zeile 259, `main`, `read_candidate`: `np.load(Path(r['path']) / 'synthetic_sem.npy')`; Format .npy
- Zeile 262, `main`, `read_candidate`: `np.load(C.OUTPUT_ROOT / C.CUBE_STATE / f'synthetic_sem_{D}.npy')`; Format .npy
- Zeile 269, `main`, `read_candidate`: `(C.OUTPUT_ROOT / 'spt_comparison' / 'spt_comparison.json').read_text(encoding='utf-8')`; Format .json
- Zeile 272, `main`, `read_candidate`: `next((C.OUTPUT_ROOT / f'print_{C.PRINT_EDGE_MM:g}mm').glob('*_summary.json')).read_text(encoding='utf-8')`; Format .json
- Zeile 272, `main`, `filesystem_enumeration`: `(C.OUTPUT_ROOT / f'print_{C.PRINT_EDGE_MM:g}mm').glob('*_summary.json')`; Format .json
- Zeile 274, `main`, `write_candidate`: `pd.ExcelWriter(path)`
- Zeile 275, `main`, `write_candidate`: `pd.DataFrame([{'parameter': k, 'value': getattr(C, k)} for k in dir(C) if k.isupper()]).astype(str).to_excel(xw, sheet_name='config', index=False)`
- Zeile 277, `main`, `write_candidate`: `meas.to_excel(xw, sheet_name='measured_network_stats', index=False)`
- Zeile 278, `main`, `write_candidate`: `rule.to_excel(xw, sheet_name='measured_hypopy_rule', index=False)`
- Zeile 279, `main`, `write_candidate`: `cal.drop(columns=['path']).to_excel(xw, sheet_name='calibration_points', index=False)`
- Zeile 280, `main`, `write_candidate`: `pd.DataFrame([geo['geometry']]).to_excel(xw, sheet_name='cube_geometry_3d', index=False)`
- Zeile 281, `main`, `write_candidate`: `pd.DataFrame(geo['access']).to_excel(xw, sheet_name='cube_accessible_volume', index=False)`
- Zeile 282, `main`, `write_candidate`: `pd.DataFrame(bd).to_excel(xw, sheet_name='cube_diffusion', index=False)`
- Zeile 283, `main`, `write_candidate`: `pd.DataFrame([{k: v for k, v in sem['hypopy'].items() if np.isscalar(v)}]).to_excel(xw, sheet_name='cube_hypopy_rule', index=False)`
- Zeile 284, `main`, `write_candidate`: `pd.DataFrame([{k: v for k, v in pr.items() if np.isscalar(v)}]).to_excel(xw, sheet_name='cube_print_check', index=False)`
- Zeile 285, `main`, `write_candidate`: `pd.DataFrame([{k: v for k, v in print_sum.items() if np.isscalar(v)}]).to_excel(xw, sheet_name='print_200mm', index=False)`

Datei-/Formatsignale im gesamten Skript (einschließlich lokal gebundener Pfade und delegierter Ausgabeziele; auch Docstring-Hinweise, daher Kandidaten):

- Zeile 1: ` Figures and workbook of the calibrated 20 mg/mL network (consumer stage: reads caches and result files only, no refits). Style: Styleguide_Figures_Dissertation.md (hydrosim/plotting.py), plots PDF, images PNG 600 dpi...`; .json, .md, .npy, .pdf, .pkl, .xlsx
- Zeile 273: `hydrogel_cube_results.xlsx`; .xlsx
- Zeile 61: `**/result.json`; .json
- Zeile 93: `sem_measured_vs_synthetic.png`; .png
- Zeile 129: `calibration_z_scores.pdf`; .pdf
- Zeile 153: `persistence_length_calibration.pdf`; .pdf
- Zeile 180: `pore_sizes_cube_vs_measured.pdf`; .pdf
- Zeile 208: `diffusion_vs_particle_size.pdf`; .pdf
- Zeile 234: `cube_network_3d.png`; .png
- Zeile 256: `.tif`; .tif
- Zeile 259: `synthetic_sem.npy`; .npy
- Zeile 50: `.pkl`; .pkl
- Zeile 55: `network_statistics_20mg.json`; .json
- Zeile 246: `measured_hypopy_rule.json`; .json
- Zeile 250: `pores3d.json`; .json
- Zeile 262: `.npy`; .npy
- Zeile 269: `spt_comparison.json`; .json
- Zeile 272: `*_summary.json`; .json

### Importseiteneffekte / globaler Kontext

- Zeile 31: `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- Zeile 275, `main`: `getattr(C, k)`

## scripts/figures/figures_cube_particles.py

Figures of the parameter-defined cube and its particles (consumer of scripts/diffusion/cube_particles.py, reads
OUTPUT_ROOT/cube_particles/<SIM_CUBE_NAME> only):
  cube_particles.pdf   A D_eff/D0 vs particle diameter: long-time BD (steric x F_hydro), SPT K/D0 (user's pipeline), measured
                       SPT and FRAP, Amsden curves; B exponent n of the SPT fit; C 2D MSD of the blurred tracks vs lag time;
                       D pore-size distributions (3D maximum inscribed sphere, SNOW pores, HyPoPy LT of the cross-sections)
  cross_section.png    geometric cross-section of the cube (pore white, fibrils black)

### Einstieg und Varianten

[scripts/figures/figures_cube_particles.py:117](../../scripts/figures/figures_cube_particles.py)

~~~python
if __name__ == '__main__':
    main()
~~~

### Funktionen und Klassen

- `user_amsden()` — Zeile 30
- `density(hist, k=2)` — Zeile 38
- `main()` — Zeile 45

### Eingabeparameter / Konfiguration

Direkte Verweise auf hydrosim.config; kein vollständiger transitiver Defaultvertrag:

- `CHAPTER_FRAP` = `[9.0, 0.9, 0.04]` — `main`
- `FIELD_H_NM` = `1.0` — `main`
- `HYDRO_ANALYSIS_ROOT` = `C:\Users\Jonas\Documents\GitHub\Hydrogel-Data-Analysis` — `user_amsden`
- `OUTPUT_ROOT` = `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation` — `<module>`
- `SIM_CUBE_NAME` = `chapter_d10` — `<module>`
- `SIM_CUBE_PARTICLES` = `[[9.0, 0.0], [20.0, 0.0], [34.8, 'measured'], [50.5, 'measured'], [70.0, 0.0], [102.5, 0.0]]` — `main`

Globale Pfad-/Dateibindungen und Defaults:

- `OUT = C.OUTPUT_ROOT / 'cube_particles' / C.SIM_CUBE_NAME` → `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation\cube_particles\chapter_d10`

### Interne Skriptabhängigkeiten

Keine explizite Skriptkante erkannt; Daten-/Bibliotheksabhängigkeiten sind davon unabhängig.

### Ein-/Ausgaben und Formate

Quellzeilen und konkrete Ausdrücke; Pfadkontext siehe obige Bindungen. Serialisierung im Speicher im JSON gesondert erfasst.

- Zeile 47, `main`, `read_candidate`: `(OUT / 'summary.json').read_text(encoding='utf-8')`; Format .json
- Zeile 48, `main`, `read_candidate`: `(OUT / 'cube.json').read_text(encoding='utf-8')`; Format .json
- Zeile 49, `main`, `read_candidate`: `(OUT / f'particle_d{d:g}.json').read_text(encoding='utf-8')`; Format .json
- Zeile 106, `main`, `write_candidate`: `P.save(fig, OUT / 'cube_particles.pdf')`; Format .pdf
- Zeile 108, `main`, `read_candidate`: `np.load(OUT / 'cross_sections_examples.npz')`; Format .npz
- Zeile 113, `main`, `write_candidate`: `P.save(fig, OUT / 'cross_section.png')`; Format .png

Datei-/Formatsignale im gesamten Skript (einschließlich lokal gebundener Pfade und delegierter Ausgabeziele; auch Docstring-Hinweise, daher Kandidaten):

- Zeile 1: ` Figures of the parameter-defined cube and its particles (consumer of scripts/diffusion/cube_particles.py, reads OUTPUT_ROOT/cube_particles/<SIM_CUBE_NAME> only):   cube_particles.pdf   A D_eff/D0 vs particle diameter...`; .pdf, .png
- Zeile 106: `cube_particles.pdf`; .pdf
- Zeile 108: `cross_sections_examples.npz`; .npz
- Zeile 113: `cross_section.png`; .png
- Zeile 47: `summary.json`; .json
- Zeile 48: `cube.json`; .json
- Zeile 49: `.json`; .json

### Importseiteneffekte / globaler Kontext

- Zeile 21: `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- Zeile 26: `sys.stdout.reconfigure(encoding='utf-8')`

## scripts/figures/figures_data_chapter.py

Figures of the data chapter (user, 2026-11-10, docs/task_data_chapter_expansion.md); consumer, only reads:
  OUTPUT_ROOT/data_chapter/crops.npz|json        (scripts/analysis/data_chapter_crops.py)
  OUTPUT_ROOT/expansion/*                         (scripts/expansion/expansion_network.py, expansion_diffusion.py)
  OUTPUT_ROOT/diameter_comparison/*.json          (scripts/analysis/diameter_comparison.py)
Output OUTPUT_ROOT/data_chapter/figures (crops PNG 600 dpi, plots PDF; sidecar JSON with the numbers shown):
  crop_hand_drawn.png            demonstration crop, hand-drawn fibril (013-2 = crop 2 of iteration 1): measured + user's polyline | simulated | 3D model
  crop_ladder.png                ladder system, the user's "Ladder" crop: measured (X crossings with depth step) | simulated | 3D
                                 model with the rungs (depth step at every crossing)
  ladder_depth_scale.pdf         depth differences at all X crossings of 013 with the fitted mixture (fused / free, rung d_f), profile
                                 likelihood of the visible depth, visible depth of the 7 BSE images
  crop_example.png               the user's "Example" crop: measured (X crossings) | simulated | 3D model
  crop_example_expanded.png      the same crop: 3D original | expanded by lambda_20mg (only the junctions held) | bond strain
  expansion_inventory.pdf        segment slack, junction degree, fibril length (7 images + cube)
  expansion_consistency.pdf      residuals of length, curvature, junction distance vs lambda for every weighting (013 slab, cube)
  expansion_phi.pdf              polymer volume fraction vs lambda (slabs, cube) against 20 mg/mL
  expansion_diffusion.pdf        D/D0 vs particle size and xi / HyPoPy d_EDM vs phi of the expanded cube (if expansion_diffusion ran)
  diameter_comparison.pdf        HyPoPy d_EDM and Amsden xi vs fibril diameter 3 / 7 / 10 / 14 nm

### Einstieg und Varianten

[scripts/figures/figures_data_chapter.py:789](../../scripts/figures/figures_data_chapter.py)

~~~python
if __name__ == '__main__':
    main()
~~~

### Funktionen und Klassen

- `sidecar(name, data)` — Zeile 49
- `render3d(tubes, clim, radius, spheres=(), box=None, size=1400, elev=40.0, azim=20.0, colors_=None, cmap=DEPTH_CMAP, zoom=1.0, rungs=(), opacity=1.0)` — Zeile 55
- `smooth_line(P, sc, step=1.0, width=3)` — Zeile 108
- `to_plot(P_nm)` — Zeile 124
- `clip_runs(P, lo, hi, margin=0.0)` — Zeile 129
- `sem_panel(ax, img, lo, hi, px_nm, bar_nm, label)` — Zeile 146
- `img_panel(ax, img, label)` — Zeile 157
- `depth_colorbar(fig, ax, clim, text='Depth below top layer (nm)')` — Zeile 163
- `three_panels()` — Zeile 167
- `colorbar_below(fig, ax, sm, label)` — Zeile 177
- `fig_hand(A, M)` — Zeile 189
- `rods_in_window(A, M, lo_nm, hi_nm, margin_nm)` — Zeile 222
- `crop_figure(A, M, x0, y0, side_px, name, label_extra=None, crossings=None, rungs=False, local_depth=False, focus=None, label_dz=False)` — Zeile 231
- `fig_ladder(M)` — Zeile 296
- `fig_expanded_crop(M, info)` — Zeile 357
- `fig_expansion()` — Zeile 430
- `fig_expansion_diffusion()` — Zeile 525
- `fig_diameter()` — Zeile 618
- `crop_runs(X, st, inside)` — Zeile 662
- `fig_expanded_crop_z(M, info)` — Zeile 678
- `fig_expansion_z()` — Zeile 730
- `main()` — Zeile 767

### Eingabeparameter / Konfiguration

Direkte Verweise auf hydrosim.config; kein vollständiger transitiver Defaultvertrag:

- `EXPAND_CUBE_VARIANTS` = `['balanced', 'contacts released']` — `fig_expansion`
- `EXPAND_DETAIL_IMAGE` = `20mg_50nm_350kx_011` — `fig_expanded_crop_z`, `fig_expanded_crop`, `fig_expansion`, `fig_ladder`
- `EXPAND_FIGURE_VARIANT` = `only junctions held` — `fig_expanded_crop`
- `EXPAND_PHI_TARGET` = `PHI_WET` — `fig_expansion_diffusion`, `fig_expansion`
- `EXPAND_WEIGHTS` = `{'balanced': {'length': 1.0, 'curvature': 1.0, 'junction_distance': 1.0, 'contact': 100.0}, 'length+curvature held': {'length': 100.0, 'curvature': 100.0, 'junction_distance': 1.0, 'contact': 100.0}, 'junction distances held': {'length': 1.0, 'curvature': 1.0, 'junction_distance': 100.0, 'contact': 100.0}, 'only junctions held': {'length': 0.01, 'curvature': 0.01, 'junction_distance': 0.01, 'contact': 100.0}, 'contacts released': {'length': 1.0, 'curvature': 1.0, 'junction_distance': 0.0, 'contact': 0.0}}` — `fig_expanded_crop`
- `OUTPUT_ROOT` = `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation` — `<module>`, `fig_diameter`
- `RECON_FIBRIL_THICKNESS_NM` = `9.0` — `crop_figure`, `fig_expanded_crop_z`, `fig_expanded_crop`, `fig_hand`, `fig_ladder`
- `SEM_VISIBLE_DEPTH_NM` = `105.0` — `fig_ladder`

Globale Pfad-/Dateibindungen und Defaults:

- `SRC = C.OUTPUT_ROOT / 'data_chapter'` → `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation\data_chapter`
- `EXP = C.OUTPUT_ROOT / 'expansion'` → `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation\expansion`
- `OUT = SRC / 'figures'` → `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation\data_chapter\figures`
- `DEPTH_CMAP = 'viridis'` → `viridis`
- `ACCENT = '#da00bd'` → `#da00bd`
- `VARIANT_STYLE = {'balanced': ('#3B6E8C', '-'), 'length+curvature held': ('#D98C3D', '-'), 'junction distances held': ('#237735', '-'), 'only junctions held': ('#da00bd', '-'), 'contacts released': ('grey', (0, (4, 3)))}` → `{'balanced': ['#3B6E8C', '-'], 'length+curvature held': ['#D98C3D', '-'], 'junction distances held': ['#237735', '-'], 'only junctions held': ['#da00bd', '-'], 'contacts released': ['grey', [0, [4, 3]]]}`
- `IMG_W = PL.WIDTH['full']`

### Interne Skriptabhängigkeiten

Keine explizite Skriptkante erkannt; Daten-/Bibliotheksabhängigkeiten sind davon unabhängig.

### Ein-/Ausgaben und Formate

Quellzeilen und konkrete Ausdrücke; Pfadkontext siehe obige Bindungen. Serialisierung im Speicher im JSON gesondert erfasst.

- Zeile 50, `sidecar`, `write_candidate`: `(OUT / f'{name}.json').write_text(json.dumps(data, indent=1, default=float), encoding='utf-8')`; Format .json
- Zeile 213, `fig_hand`, `write_candidate`: `PL.save(fig, OUT / 'crop_hand_drawn.png')`; Format .png
- Zeile 284, `crop_figure`, `write_candidate`: `PL.save(fig, OUT / f'{name}.png')`; Format .png
- Zeile 349, `fig_ladder`, `write_candidate`: `PL.save(fig, OUT / 'ladder_depth_scale.pdf')`; Format .pdf
- Zeile 358, `fig_expanded_crop`, `read_candidate`: `(EXP / 'expansion_images.json').read_text(encoding='utf-8')`; Format .json
- Zeile 359, `fig_expanded_crop`, `read_candidate`: `np.load(EXP / f'detail_{C.EXPAND_DETAIL_IMAGE}.npz')`; Format .npz
- Zeile 419, `fig_expanded_crop`, `write_candidate`: `PL.save(fig, OUT / 'crop_example_expanded.png')`; Format .png
- Zeile 431, `fig_expansion`, `read_candidate`: `(EXP / 'expansion_images.json').read_text(encoding='utf-8')`; Format .json
- Zeile 432, `fig_expansion`, `read_candidate`: `(EXP / 'expansion_cube.json').read_text(encoding='utf-8')`; Format .json
- Zeile 457, `fig_expansion`, `write_candidate`: `PL.save(fig, OUT / 'expansion_consistency.pdf')`; Format .pdf
- Zeile 479, `fig_expansion`, `write_candidate`: `PL.save(fig, OUT / 'expansion_phi.pdf')`; Format .pdf
- Zeile 509, `fig_expansion`, `write_candidate`: `PL.save(fig, OUT / 'expansion_inventory.pdf')`; Format .pdf
- Zeile 530, `fig_expansion_diffusion`, `read_candidate`: `p.read_text(encoding='utf-8')`
- Zeile 579, `fig_expansion_diffusion`, `read_candidate`: `pz.read_text(encoding='utf-8')`
- Zeile 612, `fig_expansion_diffusion`, `write_candidate`: `PL.save(fig, OUT / 'expansion_diffusion.pdf')`; Format .pdf
- Zeile 623, `fig_diameter`, `read_candidate`: `p.read_text(encoding='utf-8')`
- Zeile 653, `fig_diameter`, `write_candidate`: `PL.save(fig, OUT / 'diameter_comparison.pdf')`; Format .pdf
- Zeile 684, `fig_expanded_crop_z`, `read_candidate`: `np.load(p)`
- Zeile 720, `fig_expanded_crop_z`, `write_candidate`: `PL.save(fig, OUT / 'crop_example_expanded_z.png')`; Format .png
- Zeile 734, `fig_expansion_z`, `read_candidate`: `p.read_text(encoding='utf-8')`
- Zeile 760, `fig_expansion_z`, `write_candidate`: `PL.save(fig, OUT / 'expansion_z.pdf')`; Format .pdf
- Zeile 768, `main`, `create_directory`: `OUT.mkdir(parents=True, exist_ok=True)`
- Zeile 769, `main`, `read_candidate`: `np.load(SRC / 'crops.npz')`; Format .npz
- Zeile 770, `main`, `read_candidate`: `(SRC / 'crops.json').read_text(encoding='utf-8')`; Format .json

Datei-/Formatsignale im gesamten Skript (einschließlich lokal gebundener Pfade und delegierter Ausgabeziele; auch Docstring-Hinweise, daher Kandidaten):

- Zeile 1: ` Figures of the data chapter (user, 2026-11-10, docs/task_data_chapter_expansion.md); consumer, only reads:   OUTPUT_ROOT/data_chapter/crops.npz|json        (scripts/analysis/data_chapter_crops.py)   OUTPUT_ROOT/expan...`; .json, .md, .npz, .pdf, .png
- Zeile 526: `expansion_diffusion.json`; .json
- Zeile 619: `diameter_comparison.json`; .json
- Zeile 731: `expansion_z.json`; .json
- Zeile 528: `expansion_diffusion.json missing: run expansion_diffusion.py first`; .json
- Zeile 578: `expansion_z_diffusion.json`; .json
- Zeile 621: `diameter_comparison.json missing`; .json
- Zeile 680: `.npz`; .npz
- Zeile 769: `crops.npz`; .npz
- Zeile 213: `crop_hand_drawn.png`; .png
- Zeile 349: `ladder_depth_scale.pdf`; .pdf
- Zeile 359: `.npz`; .npz
- Zeile 419: `crop_example_expanded.png`; .png
- Zeile 457: `expansion_consistency.pdf`; .pdf
- Zeile 479: `expansion_phi.pdf`; .pdf
- Zeile 509: `expansion_inventory.pdf`; .pdf
- Zeile 612: `expansion_diffusion.pdf`; .pdf
- Zeile 653: `diameter_comparison.pdf`; .pdf
- Zeile 720: `crop_example_expanded_z.png`; .png
- Zeile 760: `expansion_z.pdf`; .pdf
- Zeile 779: `expansion_images.json`; .json
- Zeile 50: `.json`; .json
- Zeile 284: `.png`; .png
- Zeile 431: `expansion_images.json`; .json
- Zeile 432: `expansion_cube.json`; .json
- Zeile 770: `crops.json`; .json
- Zeile 358: `expansion_images.json`; .json

### Importseiteneffekte / globaler Kontext

- Zeile 32: `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- Zeile 38: `sys.stdout.reconfigure(encoding='utf-8')`

## scripts/figures/figures_diffusion_chapter.py

Figures and table of the network matched to the data chapter (consumer of
scripts/diffusion/diffusion_match_chapter.py, reads OUTPUT_ROOT/diffusion_match_chapter only):
  scan_vs_phi.pdf          K/D0 (35, 50 nm), Amsden xi and exponent n over phi, one row per fibril diameter, measured bands
  final_amsden_pores.pdf   final networks: D_eff/D0 vs size with the user's Amsden curve (r_f 1.5 nm), n vs size,
                           pore-size distributions (3D maximum inscribed sphere, SNOW pores, HyPoPy LT of the cross-sections)
  final_cross_sections.png one geometric cross-section per final network (pore white, fibrils black)
  table.json               numbers of the HTML page

### Einstieg und Varianten

[scripts/figures/figures_diffusion_chapter.py:189](../../scripts/figures/figures_diffusion_chapter.py)

~~~python
if __name__ == '__main__':
    main()
~~~

### Funktionen und Klassen

- `load(name)` — Zeile 33
- `user_amsden()` — Zeile 37
- `rebin(hist, k)` — Zeile 45
- `kr(pt, s, key='K_ratio')` — Zeile 52
- `scan_figure(summ, meas)` — Zeile 56
- `final_figure(summ, meas)` — Zeile 94
- `table(summ, meas, finals)` — Zeile 151
- `main()` — Zeile 180

### Eingabeparameter / Konfiguration

Direkte Verweise auf hydrosim.config; kein vollständiger transitiver Defaultvertrag:

- `CHAPTER_FRAP` = `[9.0, 0.9, 0.04]` — `final_figure`
- `CHAPTER_XI_RANGE_NM` = `[22.0, 24.0]` — `scan_figure`
- `FIELD_H_NM` = `1.0` — `final_figure`
- `HYDRO_ANALYSIS_ROOT` = `C:\Users\Jonas\Documents\GitHub\Hydrogel-Data-Analysis` — `user_amsden`
- `OUTPUT_ROOT` = `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation` — `<module>`

Globale Pfad-/Dateibindungen und Defaults:

- `OUT = C.OUTPUT_ROOT / 'diffusion_match_chapter'` → `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation\diffusion_match_chapter`
- `COL = {'10': P.CAT_A, '20': P.CAT_B}`
- `LAB = {'10': 'd = 10 nm', '20': 'd = 20 nm (r = 10 nm)'}` → `{'10': 'd = 10 nm', '20': 'd = 20 nm (r = 10 nm)'}`

### Interne Skriptabhängigkeiten

Keine explizite Skriptkante erkannt; Daten-/Bibliotheksabhängigkeiten sind davon unabhängig.

### Ein-/Ausgaben und Formate

Quellzeilen und konkrete Ausdrücke; Pfadkontext siehe obige Bindungen. Serialisierung im Speicher im JSON gesondert erfasst.

- Zeile 34, `load`, `read_candidate`: `(OUT / name / 'point.json').read_text(encoding='utf-8')`; Format .json
- Zeile 62, `scan_figure`, `read_candidate`: `load(n)`
- Zeile 62, `scan_figure`, `read_candidate`: `load(info['star'])`
- Zeile 91, `scan_figure`, `write_candidate`: `P.save(fig, OUT / 'scan_vs_phi.pdf')`; Format .pdf
- Zeile 96, `final_figure`, `read_candidate`: `load(info['final'])`
- Zeile 138, `final_figure`, `write_candidate`: `P.save(fig, OUT / 'final_amsden_pores.pdf')`; Format .pdf
- Zeile 142, `final_figure`, `read_candidate`: `np.load(OUT / pt['name'] / 'cross_sections_examples.npz')`; Format .npz
- Zeile 147, `final_figure`, `write_candidate`: `P.save(fig, OUT / 'final_cross_sections.png')`; Format .png
- Zeile 170, `table`, `read_candidate`: `load(n)`
- Zeile 170, `table`, `read_candidate`: `load(info['star'])`
- Zeile 172, `table`, `write_candidate`: `(OUT / 'table.json').write_text(json.dumps({'measured': meas, 'final': rows, 'scan': scan}, indent=1, default=float), encoding='utf-8')`; Format .json
- Zeile 181, `main`, `read_candidate`: `(OUT / 'summary.json').read_text(encoding='utf-8')`; Format .json
- Zeile 182, `main`, `read_candidate`: `(OUT / 'measured.json').read_text(encoding='utf-8')`; Format .json

Datei-/Formatsignale im gesamten Skript (einschließlich lokal gebundener Pfade und delegierter Ausgabeziele; auch Docstring-Hinweise, daher Kandidaten):

- Zeile 1: ` Figures and table of the network matched to the data chapter (consumer of scripts/diffusion/diffusion_match_chapter.py, reads OUTPUT_ROOT/diffusion_match_chapter only):   scan_vs_phi.pdf          K/D0 (35, 50 nm), Am...`; .json, .pdf, .png
- Zeile 91: `scan_vs_phi.pdf`; .pdf
- Zeile 138: `final_amsden_pores.pdf`; .pdf
- Zeile 147: `final_cross_sections.png`; .png
- Zeile 172: `table.json`; .json
- Zeile 34: `point.json`; .json
- Zeile 142: `cross_sections_examples.npz`; .npz
- Zeile 181: `summary.json`; .json
- Zeile 182: `measured.json`; .json

### Importseiteneffekte / globaler Kontext

- Zeile 22: `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- Zeile 27: `sys.stdout.reconfigure(encoding='utf-8')`

## scripts/historical_fits/network_states.py

Full pipeline for two network states (compute stage):
  wet      phi = c / rho = 1.48 % (20 mg/mL, 1.35 g/cm^3), the hydrated gel
  sem_fit  phi = q * 1.48 % with the best-fitting q and Lp of sem_parameter_fit.py,
           the network whose simulated SEM images match the measured HyPoPy results
Both use the fitted persistence length and the same SEM detector model (calibrated on sem_fit).

Per state:
 1. SEM: three network realisations of the periodic SEM block, two cuts each (6 images);
    detector model calibrated against the reference images; thresholds from the geometry
    (max IoU with the top-layer and through-pore truth masks); images written as calibrated
    OME-TIFF and measured by HyPoPy (unchanged legacy batch with figures, plus the same
    HyPoPy functions on the truth masks = pore size from the geometry in 2D).
 2. Geometry: periodic cube, exact distance field (1 nm grid), 3D cavity size (local
    thickness), throat diameter (percolation), accessible and spanning volume per particle
    size, mesh size; STL of the block scaled for 3D printing.
 3. Diffusion: BD of particles (steric) in the cube, D_eff / D0 per diameter, MSD in physical
    time (Stokes-Einstein D0 at 20 degC in water); steric x hydrodynamic (Phillips/Brinkman).

Reads:  cache/reference.pkl, cache/sem_sweep.pkl (from sem_parameter_fit.py)
Writes: cache/state_<name>.pkl, sem_images/<name>/*.tif and a HyPoPy result folder,
        geometry/<name>_block.stl, tables in <state> subfolders, network_states_exclusions.csv
Used by: figures.py

### Einstieg und Varianten

[scripts/historical_fits/network_states.py:266](../../scripts/historical_fits/network_states.py)

~~~python
if __name__ == '__main__':
    main()
~~~

### Funktionen und Klassen

- `dls_diameters()` — Zeile 60
- `best_fit()` — Zeile 66
- `sem_job(q, lp, seed)` — Zeile 71
- `measure_job(image, truth_top, truth_through, low, high, prep)` — Zeile 85
- `run_sem(name, q, lp, ref, acfs, pool, excl, app=None)` — Zeile 111
- `write_stl(path, F, h, scale_mm_per_nm, name)` — Zeile 154
- `run_cube(name, q, lp, diameters, excl)` — Zeile 172
- `main()` — Zeile 233

### Eingabeparameter / Konfiguration

Direkte Verweise auf hydrosim.config; kein vollständiger transitiver Defaultvertrag:

- `BD_SIGMA_NM` = `0.2` — `run_cube`
- `CACHE_DIR` = `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation\cache` — `main`
- `FIBRIL_DIAMETER_MEAN_NM` = `12.5` — `run_cube`
- `FIELD_H_NM` = `1.0` — `run_cube`
- `HYDRO_ANALYSIS_ROOT` = `C:\Users\Jonas\Documents\GitHub\Hydrogel-Data-Analysis` — `dls_diameters`
- `OUTPUT_ROOT` = `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation` — `main`, `run_cube`, `run_sem`
- `PHI_WET` = `polymer_volume_fraction()` — `main`, `run_cube`, `sem_job`
- `SEM_BOX_NM` = `[1200.0, 800.0, 200.0]` — `sem_job`
- `SEM_CUT_PLANES_NM` = `[50.0, 150.0]` — `sem_job`
- `SEM_FIT_PERSISTENCE_NM` = `500.0` — `best_fit`
- `SEM_FIT_Q` = `30.0` — `best_fit`
- `SEM_PIXEL_NM` = `0.770833` — `measure_job`, `run_sem`
- `stokes_einstein_nm2_per_s` = `dynamisch / nicht aufgelöst` — `run_cube`

Globale Pfad-/Dateibindungen und Defaults:

- `STATE_CUBE_NM = {'wet': 600.0, 'sem_fit': 300.0}` → `{'wet': 600.0, 'sem_fit': 300.0}`
- `SEM_SEEDS = (11, 12, 13)` → `[11, 12, 13]`
- `CUBE_SEED = 21` → `21`
- `BD_STEPS = {'wet': 3000000, 'sem_fit': 1500000}` → `{'wet': 3000000, 'sem_fit': 1500000}`
- `BD_PARTICLES = 32768` → `32768`
- `BD_DIAMETERS_FINE = {'wet': (2, 5, 10, 15, 20, 30, 40, 50, 60, 70, 80, 90, 100, 110, 120, 140, 160), 'sem_fit': (1, 2, 3, 4, 5, 6, 8, 10, 12, 14, 16, 18, 20, 24, 28, 32, 40)}` → `{'wet': [2, 5, 10, 15, 20, 30, 40, 50, 60, 70, 80, 90, 100, 110, 120, 140, 160], 'sem_fit': [1, 2, 3, 4, 5, 6, 8, 10, 12, 14, 16, 18, 20, 24, 28, 32, 40]}`
- `N_WORKERS = 6` → `6`
- `PREP = {'rolling_ball_px': 0.0, 'blur_sigma_px': 3.1, 'sharpen_amount': 1.9, 'contrast_clip': 0.04}` → `{'rolling_ball_px': 0.0, 'blur_sigma_px': 3.1, 'sharpen_amount': 1.9, 'contrast_clip': 0.04}`

### Interne Skriptabhängigkeiten

Keine explizite Skriptkante erkannt; Daten-/Bibliotheksabhängigkeiten sind davon unabhängig.

### Ein-/Ausgaben und Formate

Quellzeilen und konkrete Ausdrücke; Pfadkontext siehe obige Bindungen. Serialisierung im Speicher im JSON gesondert erfasst.

- Zeile 121, `run_sem`, `create_directory`: `folder.mkdir(parents=True, exist_ok=True)`
- Zeile 130, `run_sem`, `write_candidate`: `write_sem_tiff(folder / fname, img, C.SEM_PIXEL_NM)`
- Zeile 165, `write_stl`, `write`: `open(path, 'wb')`
- Zeile 194, `run_cube`, `create_directory`: `stl_dir.mkdir(parents=True, exist_ok=True)`
- Zeile 196, `run_cube`, `write_candidate`: `write_stl(stl_dir / f'{name}_block_{int(L)}nm_120mm.stl', Fc, 2.0, scale, f'hydrogel {name}')`; Format .stl
- Zeile 226, `run_cube`, `write_candidate`: `F[:, :, F.shape[2] // 2].copy()`
- Zeile 226, `run_cube`, `write_candidate`: `lt[:, :, lt.shape[2] // 2].copy()`
- Zeile 236, `main`, `read`: `open(C.CACHE_DIR / 'reference.pkl', 'rb')`; Format .pkl
- Zeile 237, `main`, `read_candidate`: `pickle.load(fh)`
- Zeile 252, `main`, `write`: `open(C.CACHE_DIR / f'state_{name}.pkl', 'wb')`; Format .pkl
- Zeile 253, `main`, `write_candidate`: `pickle.dump(out, fh)`
- Zeile 255, `main`, `create_directory`: `d.mkdir(parents=True, exist_ok=True)`
- Zeile 256, `main`, `write_candidate`: `sem_table.to_csv(d / f'{name}_sem_hypopy_and_geometry.csv', index=False)`; Format .csv
- Zeile 257, `main`, `write_candidate`: `pd.DataFrame([cube['geometry']]).to_csv(d / f'{name}_geometry_3d.csv', index=False)`; Format .csv
- Zeile 258, `main`, `write_candidate`: `pd.DataFrame(cube['access']).to_csv(d / f'{name}_accessible_volume.csv', index=False)`; Format .csv
- Zeile 259, `main`, `write_candidate`: `pd.DataFrame([{k: v for k, v in r.items() if k not in ('records', 'msd')} for r in cube['bd']]).to_csv(d / f'{name}_diffusion.csv', index=False)`; Format .csv
- Zeile 262, `main`, `write_candidate`: `pd.DataFrame(excl, columns=['file', 'step', 'parameter', 'n_before', 'n_after', 'reason']).to_csv(C.OUTPUT_ROOT / 'network_states_exclusions.csv', index=False)`; Format .csv

Datei-/Formatsignale im gesamten Skript (einschließlich lokal gebundener Pfade und delegierter Ausgabeziele; auch Docstring-Hinweise, daher Kandidaten):

- Zeile 1: ` Full pipeline for two network states (compute stage):   wet      phi = c / rho = 1.48 % (20 mg/mL, 1.35 g/cm^3), the hydrated gel   sem_fit  phi = q * 1.48 % with the best-fitting q and Lp of sem_parameter_fit.py,   ...`; .csv, .pkl, .stl, .tif
- Zeile 129: `.tif`; .tif
- Zeile 263: `network_states_exclusions.csv`; .csv
- Zeile 196: `nm_120mm.stl`; .stl
- Zeile 236: `reference.pkl`; .pkl
- Zeile 256: `_sem_hypopy_and_geometry.csv`; .csv
- Zeile 257: `_geometry_3d.csv`; .csv
- Zeile 258: `_accessible_volume.csv`; .csv
- Zeile 260: `_diffusion.csv`; .csv
- Zeile 252: `.pkl`; .pkl

### Importseiteneffekte / globaler Kontext

- Zeile 42: `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`

## scripts/historical_fits/sem_parameter_fit.py

Fit of the network parameters against the measured SEM pore analysis (compute stage).

Question: which densification q = phi_SEM / phi_wet and persistence length Lp make the
simulated SEM cross-sections give the same HyPoPy results (pore fractions, pore sizes,
pore shapes, loose and restrictive category) as the 11 measured CPT images of the
20 mg/mL gel at 0.77 nm/px (HyPoPy run 20261008_205336)?

Per sweep point (q, Lp): two network realisations (seeds) in the periodic SEM block, two
cuts each (4 images). The detector model (probe blur, intensity mapping, noise) is
calibrated per point against the reference images; the loose / restrictive thresholds are
set from the geometry (maximum IoU with the top-layer / through-pore truth masks); then
HyPoPy measures the images with the same functions as the reference.

Reads:  cache/reference.pkl (written here if missing, from the raw reference TIFFs, read-only)
Writes: cache/sem_sweep.pkl, sem_fit/sem_sweep_images.csv, sem_fit/sem_sweep_score.csv,
        sem_fit/sem_fit_exclusions.csv
Used by: sem_fit_figures.py, network_states.py (best-fit parameters).

### Einstieg und Varianten

[scripts/historical_fits/sem_parameter_fit.py:139](../../scripts/historical_fits/sem_parameter_fit.py)

~~~python
if __name__ == '__main__':
    main()
~~~

### Funktionen und Klassen

- `load_reference()` — Zeile 46
- `run_point(q, lp, seeds)` — Zeile 57
- `score_table(df, ref)` — Zeile 94
- `main()` — Zeile 109

### Eingabeparameter / Konfiguration

Direkte Verweise auf hydrosim.config; kein vollständiger transitiver Defaultvertrag:

- `CACHE_DIR` = `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation\cache` — `load_reference`, `main`
- `FIT_TARGETS` = `['Porenanteil_lose', 'Porenanteil_restriktiv', 'lt_mean_lose_nm', 'lt_mean_restriktiv_nm', 'edm_lose_nm', 'edm_restriktiv_nm', 'circularity_lose', 'circularity_restriktiv', 'aspect_ratio_lose', 'aspect_ratio_restriktiv', 'solidity_lose', 'solidity_restriktiv']` — `main`, `score_table`
- `OUTPUT_ROOT` = `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation` — `<module>`
- `PHI_WET` = `polymer_volume_fraction()` — `run_point`
- `SEM_BOX_NM` = `[1200.0, 800.0, 200.0]` — `run_point`
- `SEM_CUT_PLANES_NM` = `[50.0, 150.0]` — `run_point`
- `SEM_PIXEL_NM` = `0.770833` — `run_point`
- `SWEEP_PERSISTENCE_NM` = `[50.0, 150.0, 500.0]` — `main`
- `SWEEP_Q` = `[1, 2, 4, 8, 12, 16, 20, 24, 28, 32, 40]` — `main`

Globale Pfad-/Dateibindungen und Defaults:

- `SEEDS = (11, 12)` → `[11, 12]`
- `N_WORKERS = 14` → `14`
- `OUT_DIR = C.OUTPUT_ROOT / 'sem_fit'` → `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation\sem_fit`

### Interne Skriptabhängigkeiten

Keine explizite Skriptkante erkannt; Daten-/Bibliotheksabhängigkeiten sind davon unabhängig.

### Ein-/Ausgaben und Formate

Quellzeilen und konkrete Ausdrücke; Pfadkontext siehe obige Bindungen. Serialisierung im Speicher im JSON gesondert erfasst.

- Zeile 50, `load_reference`, `create_directory`: `C.CACHE_DIR.mkdir(parents=True, exist_ok=True)`
- Zeile 51, `load_reference`, `write`: `open(path, 'wb')`
- Zeile 52, `load_reference`, `write_candidate`: `pickle.dump(R.analyse_reference(), fh)`
- Zeile 53, `load_reference`, `read`: `open(path, 'rb')`
- Zeile 54, `load_reference`, `read_candidate`: `pickle.load(fh)`
- Zeile 111, `main`, `create_directory`: `OUT_DIR.mkdir(parents=True, exist_ok=True)`
- Zeile 129, `main`, `write`: `open(C.CACHE_DIR / 'sem_sweep.pkl', 'wb')`; Format .pkl
- Zeile 130, `main`, `write_candidate`: `pickle.dump({'images': df, 'score': score, 'seeds': SEEDS}, fh)`
- Zeile 131, `main`, `write_candidate`: `df.to_csv(OUT_DIR / 'sem_sweep_images.csv', index=False)`; Format .csv
- Zeile 132, `main`, `write_candidate`: `score.to_csv(OUT_DIR / 'sem_sweep_score.csv', index=False)`; Format .csv
- Zeile 133, `main`, `write_candidate`: `excl.to_csv(OUT_DIR / 'sem_fit_exclusions.csv', index=False)`; Format .csv

Datei-/Formatsignale im gesamten Skript (einschließlich lokal gebundener Pfade und delegierter Ausgabeziele; auch Docstring-Hinweise, daher Kandidaten):

- Zeile 1: ` Fit of the network parameters against the measured SEM pore analysis (compute stage).  Question: which densification q = phi_SEM / phi_wet and persistence length Lp make the simulated SEM cross-sections give the same...`; .csv, .pkl
- Zeile 47: `reference.pkl`; .pkl
- Zeile 131: `sem_sweep_images.csv`; .csv
- Zeile 132: `sem_sweep_score.csv`; .csv
- Zeile 133: `sem_fit_exclusions.csv`; .csv
- Zeile 129: `sem_sweep.pkl`; .pkl

### Importseiteneffekte / globaler Kontext

- Zeile 37: `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`

## scripts/historical_fits/sem_parameter_refine.py

Refinement of the SEM fit (compute stage), after sem_parameter_fit.py showed that
(a) the loose category matches at q ~ 20 and the restrictive one at q ~ 30, and
(b) the shape targets (circularity, solidity of the restrictive pores) dominate the
    equal-weight score and push the optimum to the grid edge (q = 40).

Varied here, on the same simulated images per sweep point:
  q x Lp                  finer grid around the restrictive match
  top-layer depth         5.5 / 8 / 11 nm (truth mask of the loose category; PROPOSED value 11 nm)
  preprocessing           "none" (user, 2026-10-12) and, as a sensitivity check only,
                          "reference median": HyPoPy preprocessing with the median settings of
                          the 11 reference images, before thresholding (the measured thresholds
                          were set on preprocessed images)
Two scores: all 12 targets ("all"), and pore fraction + pore size only ("size").

Reads:  cache/reference.pkl; reference run summary (preprocessing settings)
Writes: cache/sem_refine.pkl, sem_fit/sem_refine_images.csv, sem_fit/sem_refine_score.csv
Used by: network_states.py (state "sem_fit"), figures.py

### Einstieg und Varianten

[scripts/historical_fits/sem_parameter_refine.py:143](../../scripts/historical_fits/sem_parameter_refine.py)

~~~python
if __name__ == '__main__':
    main()
~~~

### Funktionen und Klassen

- `reference_preprocessing()` — Zeile 52
- `run_point(q, lp, prep)` — Zeile 60
- `scores(df, ref)` — Zeile 99
- `main()` — Zeile 113

### Eingabeparameter / Konfiguration

Direkte Verweise auf hydrosim.config; kein vollständiger transitiver Defaultvertrag:

- `CACHE_DIR` = `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation\cache` — `main`
- `FIT_TARGETS` = `['Porenanteil_lose', 'Porenanteil_restriktiv', 'lt_mean_lose_nm', 'lt_mean_restriktiv_nm', 'edm_lose_nm', 'edm_restriktiv_nm', 'circularity_lose', 'circularity_restriktiv', 'aspect_ratio_lose', 'aspect_ratio_restriktiv', 'solidity_lose', 'solidity_restriktiv']` — `<module>`, `main`, `scores`
- `OUTPUT_ROOT` = `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation` — `<module>`
- `PHI_WET` = `polymer_volume_fraction()` — `run_point`
- `REFERENCE_RUN` = `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\HyPoPy Results\Porenanalyse_Auswertungsbilder_20261008_205336` — `reference_preprocessing`
- `SEM_BOX_NM` = `[1200.0, 800.0, 200.0]` — `run_point`
- `SEM_CUT_PLANES_NM` = `[50.0, 150.0]` — `run_point`
- `SEM_PIXEL_NM` = `0.770833` — `run_point`

Globale Pfad-/Dateibindungen und Defaults:

- `REFINE_Q = (24, 26, 28, 30, 32, 34, 36, 40)` → `[24, 26, 28, 30, 32, 34, 36, 40]`
- `REFINE_LP = (150.0, 500.0)` → `[150.0, 500.0]`
- `TOP_DEPTHS_NM = (5.5, 8.0, 11.0)` → `[5.5, 8.0, 11.0]`
- `SEEDS = (11, 12)` → `[11, 12]`
- `N_WORKERS = 14` → `14`
- `SIZE_TARGETS = C.FIT_TARGETS[:6]`
- `OUT_DIR = C.OUTPUT_ROOT / 'sem_fit'` → `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation\sem_fit`

### Interne Skriptabhängigkeiten

- [scripts/historical_fits/sem_parameter_fit.py](../../scripts/historical_fits/sem_parameter_fit.py) — direct_call_candidate: scripts.historical_fits.sem_parameter_fit.load_reference, import_candidate: scripts.historical_fits.sem_parameter_fit.load_reference

### Ein-/Ausgaben und Formate

Quellzeilen und konkrete Ausdrücke; Pfadkontext siehe obige Bindungen. Serialisierung im Speicher im JSON gesondert erfasst.

- Zeile 53, `reference_preprocessing`, `read_candidate`: `pd.read_csv(C.REFERENCE_RUN / 'Zusammenfassung_unthresholded.csv')`; Format .csv
- Zeile 130, `main`, `write`: `open(C.CACHE_DIR / 'sem_refine.pkl', 'wb')`; Format .pkl
- Zeile 131, `main`, `write_candidate`: `pickle.dump({'images': df, 'score': sc, 'preprocessing': prep, 'seeds': SEEDS}, fh)`
- Zeile 132, `main`, `write_candidate`: `df.to_csv(OUT_DIR / 'sem_refine_images.csv', index=False)`; Format .csv
- Zeile 133, `main`, `write_candidate`: `sc.to_csv(OUT_DIR / 'sem_refine_score.csv', index=False)`; Format .csv

Datei-/Formatsignale im gesamten Skript (einschließlich lokal gebundener Pfade und delegierter Ausgabeziele; auch Docstring-Hinweise, daher Kandidaten):

- Zeile 1: ` Refinement of the SEM fit (compute stage), after sem_parameter_fit.py showed that (a) the loose category matches at q ~ 20 and the restrictive one at q ~ 30, and (b) the shape targets (circularity, solidity of the re...`; .csv, .pkl
- Zeile 53: `Zusammenfassung_unthresholded.csv`; .csv
- Zeile 132: `sem_refine_images.csv`; .csv
- Zeile 133: `sem_refine_score.csv`; .csv
- Zeile 130: `sem_refine.pkl`; .pkl

### Importseiteneffekte / globaler Kontext

- Zeile 37: `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- Zeile 38: `sys.path.insert(0, str(Path(__file__).resolve().parent))`

## scripts/networks/apartment_dummy.py

Dummy cube (user, 2026-10-28): an apartment of rooms (3-17 m^2, 2.60 m high) connected by doors instead of fibrils, run through
the same pore and diffusion tools as the hydrogel; particles 1, 50, 80 and 100 cm, free diffusion constants, BD step ~10 cm.
Geometry: hydrosim/apartment.py (periodic floor, lengths in cm), parameters APT_* in hydrosim/config.py.

Pores (geometric):
  rooms           clear floor areas of the plan (the truth), doors per room;
  3D              maximum inscribed sphere (local thickness, grid 2 x APT_GRID_CM), percolation throat (APT_GRID_CM),
                  SNOW pore network, accessible fraction and spanning share per particle;
  HyPoPy          local thickness and EDM on cuts at APT_CUT_Z_CM (horizontal = floor plan) and at the same x, y (vertical).
Mesh size (three readings, none is the fibril L_V^-1/2 of the hydrogel):
  chord           mean free chord 4 V_pore / S_wall (Cauchy; S from the voxel faces, exact for the axis-aligned walls);
  room spacing    sqrt(mean clear room area);
  Amsden xi       the user's _fit_xi (Amsden 2022 eq 3) of the long-time D/D0 of the mobile particles with r_f = half the
                  wall thickness (an analogue only: walls are plates, not fibres).
Diffusion: steric BD (diffusion.simulate, path check h / 2 against tunnelling through the 12 cm walls with 10 cm steps),
APT_BD_PARTICLES particles, APT_BD_STEPS steps at APT_STEP_CM; long-time D/D0 (d_eff_ratio) and D(t)/D0 = MSD / (6 D0 t),
t = steps * step^2 / (2 D0) with the free APT_D0_CM2_S. Step check: 1 and 80 cm again with APT_STEP_CHECK_CM (steps scaled
with (APT_STEP_CM / step)^2, same physical time). No hydrodynamics. Output OUTPUT_ROOT/apartment_dummy (cached per stage).
Figures: scripts/figures/figures_apartment_dummy.py.

### Einstieg und Varianten

[scripts/networks/apartment_dummy.py:176](../../scripts/networks/apartment_dummy.py)

~~~python
if __name__ == '__main__':
    main()
~~~

### Funktionen und Klassen

- `build()` — Zeile 49
- `wall_area_cm2(pore)` — Zeile 63
- `pores(plan, pore, F)` — Zeile 68
- `run_bd(F, d, step, steps, seed)` — Zeile 116
- `amsden_xi(rows, pore_out)` — Zeile 138
- `main()` — Zeile 151

### Eingabeparameter / Konfiguration

Direkte Verweise auf hydrosim.config; kein vollständiger transitiver Defaultvertrag:

- `APT_BD_PARTICLES` = `8192` — `run_bd`
- `APT_BD_STEPS` = `3000000` — `main`
- `APT_CUT_Z_CM` = `[100.0, 230.0]` — `pores`
- `APT_D0_CM2_S` = `{1.0: 1000.0, 50.0: 20.0, 80.0: 12.5, 100.0: 10.0}` — `run_bd`
- `APT_DOOR_CM` = `[86.0, 200.0]` — `build`
- `APT_DOOR_MARGIN_CM` = `16.0` — `build`
- `APT_GRID_CM` = `2.0` — `<module>`
- `APT_PARTICLES_CM` = `[1.0, 50.0, 80.0, 100.0]` — `main`, `pores`
- `APT_P_EXTRA_DOOR` = `0.3` — `build`
- `APT_P_STOP` = `0.75` — `build`
- `APT_ROOM_AREA_M2` = `[3.0, 17.0]` — `build`
- `APT_ROOM_HEIGHT_CM` = `260.0` — `build`
- `APT_SEED` = `5` — `build`
- `APT_SIDE_MIN_CM` = `150.0` — `build`
- `APT_SLAB_CM` = `20.0` — `build`, `pores`
- `APT_STEP_CHECK_CM` = `[5.0, 2.5]` — `main`
- `APT_STEP_CM` = `10.0` — `main`
- `APT_WALL_CM` = `12.0` — `amsden_xi`, `build`
- `APT_W_CM` = `1200.0` — `build`
- `OUTPUT_ROOT` = `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation` — `<module>`

Globale Pfad-/Dateibindungen und Defaults:

- `OUT = C.OUTPUT_ROOT / 'apartment_dummy'` → `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation\apartment_dummy`
- `H = C.APT_GRID_CM` → `2.0`

### Interne Skriptabhängigkeiten

- [scripts/diffusion/diffusion_match_chapter.py](../../scripts/diffusion/diffusion_match_chapter.py) — direct_call_candidate: scripts.diffusion.diffusion_match_chapter.user_amsden, import_candidate: scripts.diffusion.diffusion_match_chapter.user_amsden

### Ein-/Ausgaben und Formate

Quellzeilen und konkrete Ausdrücke; Pfadkontext siehe obige Bindungen. Serialisierung im Speicher im JSON gesondert erfasst.

- Zeile 53, `build`, `read_candidate`: `pickle.load(open(path, 'rb'))`
- Zeile 53, `build`, `read`: `open(path, 'rb')`
- Zeile 57, `build`, `write_candidate`: `pickle.dump(plan, open(path, 'wb'))`
- Zeile 57, `build`, `write`: `open(path, 'wb')`
- Zeile 73, `pores`, `read_candidate`: `path.read_text(encoding='utf-8')`
- Zeile 98, `pores`, `write_candidate`: `np.save(OUT / 'lt3d.npy', lt.astype(np.float16))`; Format .npy
- Zeile 104, `pores`, `write_candidate`: `np.savez_compressed(OUT / 'cuts.npz', **{f'z{z:g}': np.take(F, int(round(z / H)), axis=2) > 0 for z in C.APT_CUT_Z_CM})`; Format .npz
- Zeile 112, `pores`, `write_candidate`: `path.write_text(json.dumps(out, indent=1, default=float), encoding='utf-8')`
- Zeile 120, `run_bd`, `read_candidate`: `path.read_text(encoding='utf-8')`
- Zeile 132, `run_bd`, `write_candidate`: `path.write_text(json.dumps(out, indent=1, default=float), encoding='utf-8')`
- Zeile 152, `main`, `create_directory`: `OUT.mkdir(parents=True, exist_ok=True)`
- Zeile 170, `main`, `write_candidate`: `(OUT / 'summary.json').write_text(json.dumps(summary, indent=1, default=float), encoding='utf-8')`; Format .json

Datei-/Formatsignale im gesamten Skript (einschließlich lokal gebundener Pfade und delegierter Ausgabeziele; auch Docstring-Hinweise, daher Kandidaten):

- Zeile 51: `plan.pkl`; .pkl
- Zeile 71: `pores.json`; .json
- Zeile 98: `lt3d.npy`; .npy
- Zeile 104: `cuts.npz`; .npz
- Zeile 118: `.json`; .json
- Zeile 170: `summary.json`; .json

### Importseiteneffekte / globaler Kontext

- Zeile 37: `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- Zeile 38: `sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'diffusion'))`
- Zeile 39: `sys.path.insert(0, str(Path(__file__).resolve().parent))`
- Zeile 43: `sys.stdout.reconfigure(encoding='utf-8')`
- Zeile 44: `warnings.filterwarnings('ignore')`
- Zeile 169, `main`: `getattr(C, k)`

## scripts/networks/cube_calibration.py

Calibration of the network generator against the measured 20 mg/mL images (user, 2026-10-12: volume fraction as
the dry measured sample, contact rules may change for more contacts and connected ends; visible depth 85 nm;
HyPoPy thresholds by the rule through pores / first fibril layer).

Every point of CUBE_CAL_POINTS (phi, adhesion gap, Lp, contour length[, seed]): periodic block CUBE_CAL_BOX_NM
(first round: cube CUBE_L_NM, results in CUBE_CAL_OUT, the block in CUBE_CAL_OUT/block) -> synthetic SEM
image with the renderer of image 013 -> the same reconstruction as the measured images -> network statistics
(report_batch.network_statistics), truth check, HyPoPy by the rule with the true axes and with the
reconstructed axes. The measured images get HyPoPy by the rule with their reconstructed axes, so that the
comparison uses the same rule and the same detection on both sides.

Score: sqrt(mean z^2) over CUBE_CAL_TARGETS, z = (sim - mean) / sd of the 7 BSE 20 mg images.
Runs from the file; caches and results in CUBE_CAL_OUT (never in the repository).

### Einstieg und Varianten

[scripts/networks/cube_calibration.py:169](../../scripts/networks/cube_calibration.py)

~~~python
if __name__ == '__main__':
    main()
~~~

### Funktionen und Klassen

- `log(msg)` — Zeile 44
- `measured_images()` — Zeile 52
- `hypopy_keys(h, prefix)` — Zeile 57
- `measured_rule()` — Zeile 64
- `point_name(pt)` — Zeile 85
- `run_point(pt)` — Zeile 90
- `main()` — Zeile 137

### Eingabeparameter / Konfiguration

Direkte Verweise auf hydrosim.config; kein vollständiger transitiver Defaultvertrag:

- `CUBE_CAL_BOX_NM` = `[900.0, 600.0, 300.0]` — `run_point`
- `CUBE_CAL_OUT` = `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation\cube_calibration` — `<module>`
- `CUBE_CAL_POINTS` = `[[0.08, 0.0, 450.0, 600.0], [0.1, 0.0, 450.0, 600.0], [0.12, 0.0, 450.0, 600.0], [0.08, 0.0, 450.0, 600.0, 22], [0.1, 0.0, 450.0, 600.0, 22], [0.14, 0.0, 450.0, 600.0], [0.12, 0.0, 450.0, 600.0, 22]]` — `main`
- `CUBE_CAL_TARGETS` = `['rho_L_core', 'segment_length_median_nm', 'node_degree_mean', 'contacts_per_um_fibre', 'ends_connected_fraction', 'x_touching_fraction', 'fibril_length_median_nm', 'Lp3d_nm', 'Lp2d_nm']` — `main`
- `CUBE_D_MEAN_NM` = `9.0` — `run_point`
- `CUBE_D_SD_NM` = `0.75` — `run_point`
- `CUBE_SEED` = `21` — `run_point`
- `RECON_BATCH_IN` = `E:\Daten Promotion Sicherung\SEM Hydrogel\CPT` — `measured_rule`
- `RECON_BATCH_OUT` = `E:\Daten Promotion Sicherung\SEM Hydrogel\CPT\Rekonstruktion_Batch` — `measured_images`, `measured_rule`
- `SEM_VISIBLE_DEPTH_NM` = `105.0` — `<module>`

Globale Pfad-/Dateibindungen und Defaults:

- `REF = '20mg_50nm_500kx_013'` → `20mg_50nm_500kx_013`
- `OUT = C.CUBE_CAL_OUT / f'block_D{C.SEM_VISIBLE_DEPTH_NM:g}'` → `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation\cube_calibration\block_D105`
- `LOG = []` → `[]`

### Interne Skriptabhängigkeiten

Keine explizite Skriptkante erkannt; Daten-/Bibliotheksabhängigkeiten sind davon unabhängig.

### Ein-/Ausgaben und Formate

Quellzeilen und konkrete Ausdrücke; Pfadkontext siehe obige Bindungen. Serialisierung im Speicher im JSON gesondert erfasst.

- Zeile 48, `log`, `create_directory`: `OUT.mkdir(parents=True, exist_ok=True)`
- Zeile 49, `log`, `write_candidate`: `(OUT / 'run_log.txt').write_text('\n'.join(LOG) + '\n', encoding='utf-8')`; Format .txt
- Zeile 53, `measured_images`, `read_candidate`: `(C.RECON_BATCH_OUT / 'network_statistics_20mg.json').read_text(encoding='utf-8')`; Format .json
- Zeile 68, `measured_rule`, `read_candidate`: `path.read_text(encoding='utf-8')`
- Zeile 81, `measured_rule`, `write_candidate`: `path.write_text(json.dumps(res, indent=1, default=float), encoding='utf-8')`
- Zeile 99, `run_point`, `read_candidate`: `res_path.read_text(encoding='utf-8')`
- Zeile 100, `run_point`, `create_directory`: `d.mkdir(parents=True, exist_ok=True)`
- Zeile 106, `run_point`, `read_candidate`: `pickle.load(open(net_path, 'rb'))`
- Zeile 106, `run_point`, `read`: `open(net_path, 'rb')`
- Zeile 111, `run_point`, `write_candidate`: `pickle.dump(net, open(net_path, 'wb'))`
- Zeile 111, `run_point`, `write`: `open(net_path, 'wb')`
- Zeile 117, `run_point`, `create_directory`: `rec.mkdir(exist_ok=True)`
- Zeile 118, `run_point`, `write_candidate`: `np.save(d / 'synthetic_sem.npy', sc['image'].astype(np.float32))`; Format .npy
- Zeile 119, `run_point`, `write_candidate`: `pickle.dump({'truth': sc['truth'], 'c': sc['c'], 'z_top': sc['z_top'], 'D_vis': sc['D_vis'], 'net': {'Lp_nm': lp}}, open(rec / 'truth.pkl', 'wb'))`; Format .pkl
- Zeile 120, `run_point`, `write`: `open(rec / 'truth.pkl', 'wb')`; Format .pkl
- Zeile 133, `run_point`, `write_candidate`: `res_path.write_text(json.dumps(out, indent=1, default=float), encoding='utf-8')`
- Zeile 162, `main`, `write_candidate`: `mean.to_csv(OUT / 'calibration_by_parameters.csv')`; Format .csv
- Zeile 164, `main`, `write_candidate`: `df.to_csv(OUT / 'calibration_points.csv', index=False)`; Format .csv
- Zeile 165, `main`, `write_candidate`: `(OUT / 'measured_reference.json').write_text(json.dumps({'targets': ref, 'hypopy_rule': href}, indent=1), encoding='utf-8')`; Format .json

Datei-/Formatsignale im gesamten Skript (einschließlich lokal gebundener Pfade und delegierter Ausgabeziele; auch Docstring-Hinweise, daher Kandidaten):

- Zeile 66: `measured_hypopy_rule.json`; .json
- Zeile 97: `result.json`; .json
- Zeile 104: `network.pkl`; .pkl
- Zeile 118: `synthetic_sem.npy`; .npy
- Zeile 162: `calibration_by_parameters.csv`; .csv
- Zeile 164: `calibration_points.csv`; .csv
- Zeile 49: `run_log.txt`; .txt
- Zeile 120: `truth.pkl`; .pkl
- Zeile 165: `measured_reference.json`; .json
- Zeile 53: `network_statistics_20mg.json`; .json
- Zeile 74: `.tif`; .tif
- Zeile 166: `calibration_points.csv`; .csv

### Importseiteneffekte / globaler Kontext

- Zeile 32: `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- Zeile 36: `sys.stdout.reconfigure(encoding='utf-8')`
- Zeile 37: `warnings.filterwarnings('ignore')`

## scripts/networks/cube_measured.py

3D cube of the measured 20 mg/mL network and the original program on it (docs/task_network_from_sem.md;
user, 2026-10-12: no swelling or shrinking, i.e. the SEM network is the gel network).

Runs from the file, no console arguments. Stages cached in CACHE_DIR/cube_<state>_*.pkl, output to
OUTPUT_ROOT/<CUBE_STATE> (never into the repository).

  1  network: periodic cube CUBE_L_NM, fibre volume fraction CUBE_PHI, thickness 9 nm, persistence length
  2  exact distance field (GPU), 3D geometry: cavity size (local thickness), throats, accessible and
     spanning volume per particle diameter (hydrosim/geometry.py, as network_states.run_cube)
  3  print check: solid connected components of the cube cut out of the periodic network (26-connected);
     STL of the whole cube and of its largest component only, printed at CUBE_PRINT_MM
  4  diffusion: Brownian dynamics per particle diameter (DLS sizes + fine list), steric x Brinkman
  5  SEM: synthetic image of the cube (tiled periodically over the field of view of image 013) with the
     renderer calibrated on 013 (recon/synthetic.scene, visible depth 85 nm); reconstruction with the same
     pipeline as the real images; HyPoPy with the user's threshold rule (segmentation.hypopy_by_rule) from the
     reconstructed axes (as for the measured images) and from the true axes

### Einstieg und Varianten

[scripts/networks/cube_measured.py:236](../../scripts/networks/cube_measured.py)

~~~python
if __name__ == '__main__':
    main()
~~~

### Funktionen und Klassen

- `log(msg)` — Zeile 48
- `done(msg)` — Zeile 56
- `cached(name, fn)` — Zeile 60
- `write_stl(path, G, h, scale_mm_per_nm, title)` — Zeile 74
- `dls_diameters()` — Zeile 93
- `main()` — Zeile 99
- `net_stage()` — Zeile 107, in `main`
- `field_stage()` — Zeile 121, in `main`
- `geo_stage()` — Zeile 127, in `main`
- `print_stage()` — Zeile 145, in `main`
- `bd_stage()` — Zeile 173, in `main`
- `sem_stage()` — Zeile 199, in `main`

### Eingabeparameter / Konfiguration

Direkte Verweise auf hydrosim.config; kein vollständiger transitiver Defaultvertrag:

- `BD_SIGMA_NM` = `0.2` — `main.bd_stage`
- `CACHE_DIR` = `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation\cache` — `cached`
- `CUBE_ADHESION_GAP_NM` = `0.0` — `main.net_stage`
- `CUBE_BD_DIAMETERS_NM` = `[1, 2, 3, 4, 5, 6, 8, 10, 12, 14, 16, 18, 20, 24, 28, 32, 40]` — `main`
- `CUBE_BD_PARTICLES` = `32768` — `main.bd_stage`
- `CUBE_BD_STEPS` = `1500000` — `main.bd_stage`
- `CUBE_CONTOUR_NM` = `600.0` — `main.net_stage`
- `CUBE_D_MEAN_NM` = `9.0` — `main.bd_stage`, `main.net_stage`, `main.print_stage`, `main`
- `CUBE_D_SD_NM` = `0.75` — `main.net_stage`, `main`
- `CUBE_L_NM` = `300.0` — `main`
- `CUBE_PERSISTENCE_NM` = `450.0` — `main.net_stage`, `main.sem_stage`, `main`
- `CUBE_PHI` = `0.12` — `main.net_stage`, `main`
- `CUBE_PRINT_MM` = `120.0` — `main.print_stage`
- `CUBE_SEED` = `21` — `main.net_stage`, `main.sem_stage`
- `CUBE_STATE` = `measured_20mg_D105` — `<module>`
- `FIELD_H_NM` = `1.0` — `main.bd_stage`, `main.field_stage`, `main.print_stage`
- `HYDRO_ANALYSIS_ROOT` = `C:\Users\Jonas\Documents\GitHub\Hydrogel-Data-Analysis` — `dls_diameters`
- `OUTPUT_ROOT` = `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation` — `<module>`
- `SEM_VISIBLE_DEPTH_NM` = `105.0` — `main.sem_stage`, `main`
- `stokes_einstein_nm2_per_s` = `dynamisch / nicht aufgelöst` — `main.bd_stage`

Globale Pfad-/Dateibindungen und Defaults:

- `NAME = C.CUBE_STATE` → `measured_20mg_D105`
- `OUT = C.OUTPUT_ROOT / NAME` → `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation\measured_20mg_D105`
- `LOG = []` → `[]`

### Interne Skriptabhängigkeiten

Keine explizite Skriptkante erkannt; Daten-/Bibliotheksabhängigkeiten sind davon unabhängig.

### Ein-/Ausgaben und Formate

Quellzeilen und konkrete Ausdrücke; Pfadkontext siehe obige Bindungen. Serialisierung im Speicher im JSON gesondert erfasst.

- Zeile 52, `log`, `create_directory`: `OUT.mkdir(parents=True, exist_ok=True)`
- Zeile 53, `log`, `write_candidate`: `(OUT / 'run_log.txt').write_text('\n'.join(LOG) + '\n', encoding='utf-8')`; Format .txt
- Zeile 63, `cached`, `read`: `open(path, 'rb')`
- Zeile 64, `cached`, `read_candidate`: `pickle.load(fh)`
- Zeile 67, `cached`, `create_directory`: `path.parent.mkdir(parents=True, exist_ok=True)`
- Zeile 68, `cached`, `write`: `open(path, 'wb')`
- Zeile 69, `cached`, `write_candidate`: `pickle.dump(res, fh)`
- Zeile 86, `write_stl`, `write`: `open(path, 'wb')`
- Zeile 136, `main.geo_stage`, `write_candidate`: `lt[:, :, lt.shape[2] // 2].copy()`
- Zeile 156, `main.print_stage`, `create_directory`: `stl_dir.mkdir(parents=True, exist_ok=True)`
- Zeile 157, `main.print_stage`, `write_candidate`: `write_stl(stl_dir / f'{NAME}_cube_{int(L)}nm_{int(C.CUBE_PRINT_MM)}mm_all.stl', F, h, scale, f'hydrogel {NAME}')`; Format .stl
- Zeile 158, `main.print_stage`, `write_candidate`: `F.copy()`
- Zeile 160, `main.print_stage`, `write_candidate`: `write_stl(stl_dir / f'{NAME}_cube_{int(L)}nm_{int(C.CUBE_PRINT_MM)}mm_connected.stl', G, h, scale, f'hydrogel {NAME} connected')`; Format .stl
- Zeile 206, `main.sem_stage`, `write_candidate`: `np.save(OUT / f'synthetic_sem_D{C.SEM_VISIBLE_DEPTH_NM:g}.npy', img.astype(np.float32))`; Format .npy
- Zeile 208, `main.sem_stage`, `create_directory`: `rec_dir.mkdir(parents=True, exist_ok=True)`
- Zeile 209, `main.sem_stage`, `write_candidate`: `pickle.dump({'truth': truth, 'c': sc['c'], 'z_top': sc['z_top'], 'D_vis': sc['D_vis'], 'net': {'Lp_nm': C.CUBE_PERSISTENCE_NM}}, open(rec_dir / 'truth.pkl', 'wb'))`; Format .pkl
- Zeile 210, `main.sem_stage`, `write`: `open(rec_dir / 'truth.pkl', 'wb')`; Format .pkl
- Zeile 225, `main`, `create_directory`: `OUT.mkdir(parents=True, exist_ok=True)`
- Zeile 226, `main`, `write_candidate`: `pd.DataFrame([g]).to_csv(OUT / f'{NAME}_geometry_3d.csv', index=False)`; Format .csv
- Zeile 227, `main`, `write_candidate`: `pd.DataFrame(geo['access']).to_csv(OUT / f'{NAME}_accessible_volume.csv', index=False)`; Format .csv
- Zeile 228, `main`, `write_candidate`: `pd.DataFrame(bd).to_csv(OUT / f'{NAME}_diffusion.csv', index=False)`; Format .csv
- Zeile 232, `main`, `write_candidate`: `(OUT / f'{NAME}_summary.json').write_text(json.dumps(summary, indent=1, default=float), encoding='utf-8')`; Format .json

Datei-/Formatsignale im gesamten Skript (einschließlich lokal gebundener Pfade und delegierter Ausgabeziele; auch Docstring-Hinweise, daher Kandidaten):

- Zeile 1: ` 3D cube of the measured 20 mg/mL network and the original program on it (docs/task_network_from_sem.md; user, 2026-10-12: no swelling or shrinking, i.e. the SEM network is the gel network).  Runs from the file, no co...`; .md, .pkl
- Zeile 61: `.pkl`; .pkl
- Zeile 53: `run_log.txt`; .txt
- Zeile 226: `_geometry_3d.csv`; .csv
- Zeile 227: `_accessible_volume.csv`; .csv
- Zeile 228: `_diffusion.csv`; .csv
- Zeile 157: `mm_all.stl`; .stl
- Zeile 160: `mm_connected.stl`; .stl
- Zeile 206: `.npy`; .npy
- Zeile 210: `truth.pkl`; .pkl
- Zeile 232: `_summary.json`; .json

### Importseiteneffekte / globaler Kontext

- Zeile 35: `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- Zeile 36: `sys.path.insert(0, str(Path(__file__).resolve().parent))`
- Zeile 40: `sys.stdout.reconfigure(encoding='utf-8')`
- Zeile 41: `warnings.filterwarnings('ignore')`

## scripts/pores/sem_rod_pores3d.py

3D pore sizes (largest inscribed sphere / local thickness) of the reconstructed 20 mg/mL CPT images,
compared with HyPoPy's 2D local thickness of the same images (reference run). Runs from the file;
reads RECON_BATCH_OUT, writes RECON_BATCH_OUT/pores3d.json. Method: hydrosim/recon/pores3d.py.

### Einstieg und Varianten

[scripts/pores/sem_rod_pores3d.py:55](../../scripts/pores/sem_rod_pores3d.py)

~~~python
if __name__ == '__main__':
    main()
~~~

### Funktionen und Klassen

- `hypopy_values()` — Zeile 27
- `main()` — Zeile 35

### Eingabeparameter / Konfiguration

Direkte Verweise auf hydrosim.config; kein vollständiger transitiver Defaultvertrag:

- `RECON_BATCH_OUT` = `E:\Daten Promotion Sicherung\SEM Hydrogel\CPT\Rekonstruktion_Batch` — `main`
- `REFERENCE_RUN` = `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\HyPoPy Results\Porenanalyse_Auswertungsbilder_20261008_205336` — `hypopy_values`

Globale Pfad-/Dateibindungen und Defaults:


### Interne Skriptabhängigkeiten

Keine explizite Skriptkante erkannt; Daten-/Bibliotheksabhängigkeiten sind davon unabhängig.

### Ein-/Ausgaben und Formate

Quellzeilen und konkrete Ausdrücke; Pfadkontext siehe obige Bindungen. Serialisierung im Speicher im JSON gesondert erfasst.

- Zeile 28, `hypopy_values`, `read_candidate`: `pd.read_csv(C.REFERENCE_RUN / 'Zusammenfassung_unthresholded.csv')`; Format .csv
- Zeile 38, `main`, `read_candidate`: `out_path.read_text(encoding='utf-8')`
- Zeile 39, `main`, `filesystem_enumeration`: `C.RECON_BATCH_OUT.iterdir()`
- Zeile 49, `main`, `write_candidate`: `out_path.write_text(json.dumps(res, indent=1, default=float), encoding='utf-8')`

Datei-/Formatsignale im gesamten Skript (einschließlich lokal gebundener Pfade und delegierter Ausgabeziele; auch Docstring-Hinweise, daher Kandidaten):

- Zeile 1: ` 3D pore sizes (largest inscribed sphere / local thickness) of the reconstructed 20 mg/mL CPT images, compared with HyPoPy's 2D local thickness of the same images (reference run). Runs from the file; reads RECON_BATCH...`; .json
- Zeile 37: `pores3d.json`; .json
- Zeile 28: `Zusammenfassung_unthresholded.csv`; .csv
- Zeile 40: `refit.pkl`; .pkl

### Importseiteneffekte / globaler Kontext

- Zeile 19: `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- Zeile 24: `sys.stdout.reconfigure(encoding='utf-8')`

## scripts/pores/threshold_user_rule.py

HyPoPy with the threshold rule derived from the user's own thresholds (2026-10-13, config THRESH_USER_THRESHOLDS,
THRESH_STRICT_RADIUS_NM, THRESH_LOOSE_*): the 7 measured 20 mg/mL BSE images and the synthetic image of the calibrated
network (block, reconstructed and true axes), plus HyPoPy at the user's thresholds themselves for comparison.
Runs from the file; output CUBE_CAL_OUT/block_D<D>/hypopy_user_rule.json.

### Einstieg und Varianten

[scripts/pores/threshold_user_rule.py:111](../../scripts/pores/threshold_user_rule.py)

~~~python
if __name__ == '__main__':
    {'user_rule': main, 'sensitivity': run_sensitivity}[os.environ.get('HYDROSIM_THRESHOLD_WORKFLOW', 'user_rule')]()
~~~

### Funktionen und Klassen

- `d_vis(s)` — Zeile 32
- `main()` — Zeile 36
- `run_sensitivity()` — Zeile 83

### Eingabeparameter / Konfiguration

Direkte Verweise auf hydrosim.config; kein vollständiger transitiver Defaultvertrag:

- `CUBE_CAL_OUT` = `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation\cube_calibration` — `main`, `run_sensitivity`
- `CUBE_PHI` = `0.12` — `main`
- `RECON_BATCH_IN` = `E:\Daten Promotion Sicherung\SEM Hydrogel\CPT` — `main`, `run_sensitivity`
- `RECON_BATCH_OUT` = `E:\Daten Promotion Sicherung\SEM Hydrogel\CPT\Rekonstruktion_Batch` — `main`, `run_sensitivity`
- `RECON_FIBRIL_THICKNESS_NM` = `9.0` — `d_vis`, `run_sensitivity`
- `SEM_VISIBLE_DEPTH_NM` = `105.0` — `main`
- `THRESH_FIRST_LAYER_SENSITIVITY_NM` = `[9.0, 18.0, 27.0, 36.0]` — `run_sensitivity`
- `THRESH_USER_THRESHOLDS` = `{'synthetic_block_phi0.115': [26863, 6786], '20mg_50nm_500kx_013': [32573, 7888]}` — `main`

Globale Pfad-/Dateibindungen und Defaults:

- `KEYS = ('low', 'high', 'iou_lose', 'iou_restriktiv', 'Porenanteil_lose', 'Porenanteil_restriktiv', 'lt_mean_lose_nm', 'lt_mean_restriktiv_nm', 'edm_lose_nm', 'edm_restriktiv_nm', 'rule_pore_fraction_lose', 'rule_pore_fraction_restriktiv')` → `['low', 'high', 'iou_lose', 'iou_restriktiv', 'Porenanteil_lose', 'Porenanteil_restriktiv', 'lt_mean_lose_nm', 'lt_mean_restriktiv_nm', 'edm_lose_nm', 'edm_restriktiv_nm', 'rule_pore_fraction_lose', 'rule_pore_fraction_restriktiv']`

### Interne Skriptabhängigkeiten

Keine explizite Skriptkante erkannt; Daten-/Bibliotheksabhängigkeiten sind davon unabhängig.

### Ein-/Ausgaben und Formate

Quellzeilen und konkrete Ausdrücke; Pfadkontext siehe obige Bindungen. Serialisierung im Speicher im JSON gesondert erfasst.

- Zeile 43, `main`, `filesystem_enumeration`: `blk.glob('*/result.json')`; Format .json
- Zeile 44, `main`, `read_candidate`: `f.read_text(encoding='utf-8')`
- Zeile 45, `main`, `read_candidate`: `(C.RECON_BATCH_OUT / 'network_statistics_20mg.json').read_text(encoding='utf-8')`; Format .json
- Zeile 48, `main`, `read_candidate`: `np.load(point / 'synthetic_sem.npy')`; Format .npy
- Zeile 50, `main`, `read_candidate`: `pickle.load(open(point / 'reconstruction' / 'truth.pkl', 'rb'))`; Format .pkl
- Zeile 50, `main`, `read`: `open(point / 'reconstruction' / 'truth.pkl', 'rb')`; Format .pkl
- Zeile 79, `main`, `write_candidate`: `(blk / 'hypopy_user_rule.json').write_text(json.dumps(out, indent=1, default=float), encoding='utf-8')`; Format .json
- Zeile 88, `run_sensitivity`, `read_candidate`: `(C.RECON_BATCH_OUT / 'network_statistics_20mg.json').read_text(encoding='utf-8')`; Format .json
- Zeile 107, `run_sensitivity`, `create_directory`: `C.CUBE_CAL_OUT.mkdir(parents=True, exist_ok=True)`
- Zeile 108, `run_sensitivity`, `write_candidate`: `df.to_csv(C.CUBE_CAL_OUT / 'threshold_first_layer_sensitivity.csv', index=False)`; Format .csv

Datei-/Formatsignale im gesamten Skript (einschließlich lokal gebundener Pfade und delegierter Ausgabeziele; auch Docstring-Hinweise, daher Kandidaten):

- Zeile 1: ` HyPoPy with the threshold rule derived from the user's own thresholds (2026-10-13, config THRESH_USER_THRESHOLDS, THRESH_STRICT_RADIUS_NM, THRESH_LOOSE_*): the 7 measured 20 mg/mL BSE images and the synthetic image o...`; .json
- Zeile 48: `synthetic_sem.npy`; .npy
- Zeile 80: `hypopy_user_rule.json`; .json
- Zeile 108: `threshold_first_layer_sensitivity.csv`; .csv
- Zeile 79: `hypopy_user_rule.json`; .json
- Zeile 43: `*/result.json`; .json
- Zeile 45: `network_statistics_20mg.json`; .json
- Zeile 50: `truth.pkl`; .pkl
- Zeile 55: `.tif`; .tif
- Zeile 88: `network_statistics_20mg.json`; .json
- Zeile 92: `.tif`; .tif

### Importseiteneffekte / globaler Kontext

- Zeile 23: `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- Zeile 26: `sys.stdout.reconfigure(encoding='utf-8')`
- Zeile 27: `warnings.filterwarnings('ignore')`
- Zeile 112: `os.environ.get('HYDROSIM_THRESHOLD_WORKFLOW', 'user_rule')`

## scripts/printing/cube_print.py

Printable cube of the calibrated 20 mg/mL network (user, 2026-10-13: rod diameter 4 mm, cube 20 x 20 x 20 cm,
scaled / cut out, saved as STL).

Scale: PRINT_ROD_DIAMETER_MM per CUBE_D_MEAN_NM (4 mm per 9 nm = 0.444 mm/nm); edge of network cut out:
PRINT_EDGE_MM / scale = 450 nm. The network is generated periodic with that edge (same parameters as the
analysed cube, seed PRINT_SEED) and cut at the periodic faces, so the cube faces cut through fibrils as a
block cut out of a larger gel would. Surface: exact distance field (grid FIELD_H_NM), marching cubes, faces
closed. Two STL files: the whole cube and its largest connected part only (loose pieces dropped).

Runs from the file; output OUTPUT_ROOT/print_<edge>mm (never into the repository).

### Einstieg und Varianten

[scripts/printing/cube_print.py:89](../../scripts/printing/cube_print.py)

~~~python
if __name__ == '__main__':
    main()
~~~

### Funktionen und Klassen

- `main()` — Zeile 41

### Eingabeparameter / Konfiguration

Direkte Verweise auf hydrosim.config; kein vollständiger transitiver Defaultvertrag:

- `CACHE_DIR` = `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation\cache` — `main`
- `CUBE_ADHESION_GAP_NM` = `0.0` — `main`
- `CUBE_CONTOUR_NM` = `600.0` — `main`
- `CUBE_D_MEAN_NM` = `9.0` — `<module>`, `main`
- `CUBE_D_SD_NM` = `0.75` — `main`
- `CUBE_PERSISTENCE_NM` = `450.0` — `main`
- `CUBE_PHI` = `0.12` — `main`
- `FIELD_H_NM` = `1.0` — `main`
- `OUTPUT_ROOT` = `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation` — `<module>`
- `PRINT_EDGE_MM` = `200.0` — `<module>`, `main`
- `PRINT_ROD_DIAMETER_MM` = `4.0` — `<module>`, `main`
- `PRINT_SEED` = `31` — `main`

Globale Pfad-/Dateibindungen und Defaults:

- `SCALE = C.PRINT_ROD_DIAMETER_MM / C.CUBE_D_MEAN_NM` → `0.4444444444444444`
- `L = C.PRINT_EDGE_MM / SCALE` → `450.0`
- `OUT = C.OUTPUT_ROOT / f'print_{C.PRINT_EDGE_MM:g}mm'` → `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation\print_200mm`

### Interne Skriptabhängigkeiten

- [scripts/networks/cube_measured.py](../../scripts/networks/cube_measured.py) — direct_call_candidate: scripts.networks.cube_measured.write_stl, import_candidate: scripts.networks.cube_measured.write_stl

### Ein-/Ausgaben und Formate

Quellzeilen und konkrete Ausdrücke; Pfadkontext siehe obige Bindungen. Serialisierung im Speicher im JSON gesondert erfasst.

- Zeile 45, `main`, `create_directory`: `OUT.mkdir(parents=True, exist_ok=True)`
- Zeile 51, `main`, `read_candidate`: `pickle.load(open(net_path, 'rb'))`
- Zeile 51, `main`, `read`: `open(net_path, 'rb')`
- Zeile 57, `main`, `write_candidate`: `pickle.dump(net, open(net_path, 'wb'))`
- Zeile 57, `main`, `write`: `open(net_path, 'wb')`
- Zeile 70, `main`, `write_candidate`: `write_stl(OUT / f'{tag}_all.stl', F, h, SCALE, f'{tag} all')`; Format .stl
- Zeile 72, `main`, `write_candidate`: `F.copy()`
- Zeile 75, `main`, `write_candidate`: `write_stl(OUT / f'{tag}_connected.stl', G, h, SCALE, f'{tag} connected')`; Format .stl
- Zeile 84, `main`, `write_candidate`: `(OUT / f'{tag}_summary.json').write_text(json.dumps(summary, indent=1), encoding='utf-8')`; Format .json

Datei-/Formatsignale im gesamten Skript (einschließlich lokal gebundener Pfade und delegierter Ausgabeziele; auch Docstring-Hinweise, daher Kandidaten):

- Zeile 49: `_network.pkl`; .pkl
- Zeile 70: `_all.stl`; .stl
- Zeile 75: `_connected.stl`; .stl
- Zeile 83: `_all.stl`; .stl
- Zeile 83: `_connected.stl`; .stl
- Zeile 84: `_summary.json`; .json

### Importseiteneffekte / globaler Kontext

- Zeile 27: `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- Zeile 28: `sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'networks'))`
- Zeile 29: `sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'networks'))`
- Zeile 34: `sys.stdout.reconfigure(encoding='utf-8')`

## scripts/printing/cube_print_pores.py

Printed cubes of the SEM-calibrated network PRINT_CUBE_STATE (user, 2026-10-16): edge PRINT_CUBE_EDGE_MM, scaled
(PRINT_CUBE_VARIANTS) so that the mean rod diameter is 5 mm, and so that the mean 3D pore (cavity local thickness of the
analysed cube) is 20 mm. The cube is cut out of the periodic network at PRINT_CUBE_ORIGIN_NM; every fibre, end piece
and contact bridge is a rod of its own diameter (scaled). Parts that the cut separates from the network are dropped
(no floating part), enclosed air pockets filled; surface by marching cubes (hydrosim/printmodel.py), watertight STL.

Pore network of the printed piece (hydrosim/geometry.pore_network on the exact distance field of the network, 1 nm grid,
pores cut by the cube faces left out): pore diameters, throats between neighbouring pores (smallest, quantiles),
coordination, scaled to mm.

Runs from the file; output OUTPUT_ROOT/print_cube_<state>.

### Einstieg und Varianten

[scripts/printing/cube_print_pores.py:152](../../scripts/printing/cube_print_pores.py)

~~~python
if __name__ == '__main__':
    main()
~~~

### Funktionen und Klassen

- `log(msg)` — Zeile 37
- `pieces_in_window(net, lo, hi, margin)` — Zeile 41
- `build(net, tag, s, edge_nm, origin, F_nm, t0)` — Zeile 62
- `main()` — Zeile 129

### Eingabeparameter / Konfiguration

Direkte Verweise auf hydrosim.config; kein vollständiger transitiver Defaultvertrag:

- `CACHE_DIR` = `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation\cache` — `main`
- `FIELD_H_NM` = `1.0` — `build`, `main`
- `OUTPUT_ROOT` = `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation` — `<module>`, `main`
- `PRINT_CUBE_EDGE_MM` = `120.0` — `build`, `main`
- `PRINT_CUBE_GRID_MM` = `0.25` — `build`
- `PRINT_CUBE_ORIGIN_NM` = `[0.0, 0.0, 0.0]` — `main`
- `PRINT_CUBE_STATE` = `measured_20mg_D105` — `<module>`, `build`, `main`
- `PRINT_CUBE_VARIANTS` = `[['rod5mm', 'rod', 5.0], ['pore20mm', 'pore', 20.0]]` — `main`

Globale Pfad-/Dateibindungen und Defaults:

- `OUT = C.OUTPUT_ROOT / f'print_cube_{C.PRINT_CUBE_STATE}'` → `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation\print_cube_measured_20mg_D105`

### Interne Skriptabhängigkeiten

Keine explizite Skriptkante erkannt; Daten-/Bibliotheksabhängigkeiten sind davon unabhängig.

### Ein-/Ausgaben und Formate

Quellzeilen und konkrete Ausdrücke; Pfadkontext siehe obige Bindungen. Serialisierung im Speicher im JSON gesondert erfasst.

- Zeile 94, `build`, `write_candidate`: `PM.write_stl(stl, verts, faces, f'20 mg/ml C16 hydrogel cube {tag}')`
- Zeile 131, `main`, `create_directory`: `OUT.mkdir(parents=True, exist_ok=True)`
- Zeile 133, `main`, `read_candidate`: `pickle.load(open(C.CACHE_DIR / f'cube_{C.PRINT_CUBE_STATE}_network.pkl', 'rb'))`; Format .pkl
- Zeile 133, `main`, `read`: `open(C.CACHE_DIR / f'cube_{C.PRINT_CUBE_STATE}_network.pkl', 'rb')`; Format .pkl
- Zeile 134, `main`, `read_candidate`: `(C.OUTPUT_ROOT / C.PRINT_CUBE_STATE / f'{C.PRINT_CUBE_STATE}_summary.json').read_text(encoding='utf-8')`; Format .json
- Zeile 146, `main`, `write_candidate`: `(OUT / 'summary.json').write_text(json.dumps({'state': C.PRINT_CUBE_STATE, 'edge_mm': C.PRINT_CUBE_EDGE_MM, 'mean_3d_pore_nm': pore_nm, 'fibril_diameter_nm': d_mean, 'variants': results}, indent=1, default=float), encoding='utf-8')`; Format .json

Datei-/Formatsignale im gesamten Skript (einschließlich lokal gebundener Pfade und delegierter Ausgabeziele; auch Docstring-Hinweise, daher Kandidaten):

- Zeile 93: `.stl`; .stl
- Zeile 133: `_network.pkl`; .pkl
- Zeile 146: `summary.json`; .json
- Zeile 123: `_render.png`; .png
- Zeile 134: `_summary.json`; .json

### Importseiteneffekte / globaler Kontext

- Zeile 29: `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- Zeile 32: `sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)`
- Zeile 33: `warnings.filterwarnings('ignore')`

## scripts/printing/sem_print_model.py

Printable STL of the reconstructed SEM image (user, 2026-10-16): base plate with the binary SEM image engraved
(PRINT_SEM_ENGRAVE_MM, the user's loose threshold of the image), a margin below it with the raised label PRINT_SEM_LABEL
and a scale bar, and above the plate the reconstructed fibres (iterative fibres PRINT_SEM_SOURCE incl. the invisible
prolongations) as rods of PRINT_SEM_ROD_DIAMETER_MM (scale = rod / fibril thickness; the field is a crop of the image with
longest side PRINT_SEM_LONG_SIDE_MM), depth at PRINT_SEM_Z_FACTOR of the xy scale. The top fibre layer is on top; the
network is sunk into the plate until PRINT_SEM_GROUND_GROUPS groups reach it, and cut flat at the plate underside.
Every connected group of fibres without contact to the plate gets a vertical pillar from its lowest point into the plate
(hydrosim/printmodel.py), so nothing floats.

Output OUTPUT_ROOT/print_sem_<image>: STL, preview figure, summary JSON. Runs from the file; the measured image is only
read.

### Einstieg und Varianten

[scripts/printing/sem_print_model.py:204](../../scripts/printing/sem_print_model.py)

~~~python
if __name__ == '__main__':
    main()
~~~

### Funktionen und Klassen

- `log(msg)` — Zeile 37
- `label_mask(width_mm, height_mm, pix, lines, bar_mm, bar_text)` — Zeile 41
- `main()` — Zeile 61
- `preview(out, lines, r, pillars, mask, lm, W, H, B, M, pix, lp, name)` — Zeile 180

### Eingabeparameter / Konfiguration

Direkte Verweise auf hydrosim.config; kein vollständiger transitiver Defaultvertrag:

- `FIBRE_OUT` = `E:\Daten Promotion Sicherung\SEM Hydrogel\CPT\Rekonstruktion_BSE_SE\fibres_iterative` — `main`
- `OUTPUT_ROOT` = `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation` — `main`
- `PRINT_SEM_BORDER_MM` = `3.0` — `main`
- `PRINT_SEM_CROP_CENTRE` = `[0.5, 0.5]` — `main`
- `PRINT_SEM_ENGRAVE_MM` = `1.0` — `main`
- `PRINT_SEM_GRID_MM` = `0.25` — `main`
- `PRINT_SEM_GROUND_GROUPS` = `8` — `main`
- `PRINT_SEM_LABEL` = `['20 mg/ml C16 Hydrogel', '20mg_50nm_500kx_013/014']` — `main`
- `PRINT_SEM_LABEL_MARGIN_MM` = `20.0` — `main`
- `PRINT_SEM_LONG_SIDE_MM` = `160.0` — `main`
- `PRINT_SEM_MIN_PIECE_NM` = `9.0` — `main`
- `PRINT_SEM_MIN_SPECK_MM2` = `0.5` — `main`
- `PRINT_SEM_OVERLAP_MM` = `0.3` — `main`
- `PRINT_SEM_PAIR` = `['20mg_50nm_500kx_013', '20mg_50nm_500kx_014']` — `main`
- `PRINT_SEM_PILLAR_MM` = `None` — `main`
- `PRINT_SEM_PLATE_MM` = `4.0` — `main`, `preview`
- `PRINT_SEM_RAISE_MM` = `1.0` — `main`
- `PRINT_SEM_ROD_DIAMETER_MM` = `5.0` — `main`
- `PRINT_SEM_SCALEBAR_NM` = `50.0` — `main`
- `PRINT_SEM_SOURCE` = `['tails', 4]` — `main`
- `PRINT_SEM_Z_FACTOR` = `0.5` — `main`
- `RECON_BATCH_IN` = `E:\Daten Promotion Sicherung\SEM Hydrogel\CPT` — `main`
- `RECON_FIBRIL_THICKNESS_NM` = `9.0` — `main`
- `THRESH_USER_THRESHOLDS` = `{'synthetic_block_phi0.115': [26863, 6786], '20mg_50nm_500kx_013': [32573, 7888]}` — `main`

Globale Pfad-/Dateibindungen und Defaults:

- `FONT = 'C:\\Windows\\Fonts\\arialbd.ttf'` → `C:\Windows\Fonts\arialbd.ttf`

### Interne Skriptabhängigkeiten

Keine explizite Skriptkante erkannt; Daten-/Bibliotheksabhängigkeiten sind davon unabhängig.

### Ein-/Ausgaben und Formate

Quellzeilen und konkrete Ausdrücke; Pfadkontext siehe obige Bindungen. Serialisierung im Speicher im JSON gesondert erfasst.

- Zeile 70, `main`, `create_directory`: `out.mkdir(parents=True, exist_ok=True)`
- Zeile 72, `main`, `read_candidate`: `(src / 'iterations.json').read_text(encoding='utf-8')`; Format .json
- Zeile 73, `main`, `read_candidate`: `pickle.load(open(src / 'fibres.pkl', 'rb'))`; Format .pkl
- Zeile 73, `main`, `read`: `open(src / 'fibres.pkl', 'rb')`; Format .pkl
- Zeile 164, `main`, `write_candidate`: `PM.write_stl(stl, np.asarray(mesh.points), tri, f'{C.PRINT_SEM_LABEL[0]} {bse}')`
- Zeile 175, `main`, `write_candidate`: `(out / 'summary.json').write_text(json.dumps(summary, indent=1, default=float), encoding='utf-8')`; Format .json
- Zeile 201, `preview`, `write_candidate`: `P.save(fig, out / f'{name}_print_preview.png')`; Format .png

Datei-/Formatsignale im gesamten Skript (einschließlich lokal gebundener Pfade und delegierter Ausgabeziele; auch Docstring-Hinweise, daher Kandidaten):

- Zeile 163: `.stl`; .stl
- Zeile 74: `.tif`; .tif
- Zeile 175: `summary.json`; .json
- Zeile 72: `iterations.json`; .json
- Zeile 73: `fibres.pkl`; .pkl
- Zeile 201: `_print_preview.png`; .png

### Importseiteneffekte / globaler Kontext

- Zeile 29: `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- Zeile 32: `sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)`
- Zeile 33: `warnings.filterwarnings('ignore')`

## scripts/reconstruction/renderer_calibration_auto.py

Renderer calibration on the AUTOMATIC centre lines (user, 2026-11-11: "das blaue ist wesentlich besser als das handgezeichnete.
könntest du anhand des Blauen, den rendrer optimieren. d.h. -> rods in z verschieben, dann den renderer bzgl dieser z Höhe
anpassen"). Blue = the cached automatic centre lines of the whole image (batch, recon/centerlines.extract), as they are (the
shifted 'green' lines of position_refinement_test.py are not used), including lines that pass up to RECON_AUTO_MARGIN_NM
outside a crop.

Decided by the user (2026-11-11): the width growth k stays at 0 (RECON_AUTO_FIX_K); the reference z = 0 comes only from rods
whose axis is visible in the crop (RECON_AUTO_GAUGE_MIN_NM); deep, fragmented rods do not calibrate the renderer; no rods are
added from the residual; law exp only.
Loop on the three training crops of image 013 (RECON_TRAIN_CROPS), at most RECON_AUTO_ROUNDS rounds, stop when the objective
of the whole crops changes by less than RECON_AUTO_STOP_REL in a round:
  1. z step      depth knots of every rod + background on the whole crops, renderer fixed (recon/optimize.Fit.z_step; round 1
                 with the per-rod hops RECON_Z_HOPS_NM)
  2. renderer step  A0 and sigma0 with these depths fixed, scored only around the calibration rods (axis >= RECON_AUTO_CAL_MIN_NM
                 inside the crop, brightness >= RECON_AUTO_CAL_MIN_BRIGHT of the brightest): pixels closer than
                 RECON_MASK_OTHER_NM to any other rod are masked (they are still rendered)
  no joint polish (it would let the masked rods act on the renderer again).
Test: crop RECON_TEST_CROP with the renderer fixed (z and background only, without hops), with the automatic lines and the
renderer of this run, and with the hand lines and the renderer of the hand-line run (final_<law>.pkl of RECON_ITER1_OUT).
Compared per crop: score S of recon/score.py (profile bins around the rods of each line set: not the same pixels for the two
sets) and chi2 per pixel over the WHOLE crop ((image - simulated)^2 / var, var from the smoothed image: the same pixels).
CPU (dense renderer of iteration 1). Output RECON_AUTO_OUT: cache/, calibration.json, run_log.txt, crop_<n>.png.

### Einstieg und Varianten

[scripts/reconstruction/renderer_calibration_auto.py:392](../../scripts/reconstruction/renderer_calibration_auto.py)

~~~python
if __name__ == '__main__':
    main()
~~~

### Funktionen und Klassen

- `log(msg)` — Zeile 58
- `cached(name, fn)` — Zeile 65
- `state(fit)` — Zeile 76
- `rebuild(st, cts)` — Zeile 81
- `auto_crop(index, original, lines)` — Zeile 87
- `linked_lines(lines, depth=None, image=None, max_nm=None)` — Zeile 107
- `resampled(p, z)` — Zeile 118, in `linked_lines`
- `inside_length(crop)` — Zeile 145
- `classify(crops, noise)` — Zeile 156
- `alternate(full, masked, rounds)` — Zeile 189
- `pixel_chi2(fit, noise)` — Zeile 213
- `figure(index, image, hand, auto, noise, path)` — Zeile 227
- `export_3d(path, variants, extra)` — Zeile 256
- `figure_links(index, original, raw, linked, path)` — Zeile 275
- `main()` — Zeile 319
- `run()` — Zeile 342, in `main`
- `test(fit, ct)` — Zeile 352, in `main`

### Eingabeparameter / Konfiguration

Direkte Verweise auf hydrosim.config; kein vollständiger transitiver Defaultvertrag:

- `FIBRE_LINK_SCHEDULE` = `[[1.0, 0.8, 3.0], [1.5, 0.75, 4.0], [2.0, 0.7, 5.0], [2.5, 0.65, 6.0]]` — `linked_lines`
- `FIBRE_MIN_NM` = `70.0` — `linked_lines`
- `RECON_AUTO_BRIDGE_BRIGHT` = `True` — `<module>`, `main`
- `RECON_AUTO_BRIDGE_MAX_NM` = `15.0` — `<module>`, `main`
- `RECON_AUTO_BRIDGE_REL` = `0.9` — `<module>`, `linked_lines`
- `RECON_AUTO_CAL_MIN_BRIGHT` = `0.1` — `<module>`, `classify`
- `RECON_AUTO_CAL_MIN_NM` = `15.0` — `<module>`, `classify`
- `RECON_AUTO_FIX_K` = `True` — `<module>`, `alternate`
- `RECON_AUTO_GAUGE_MIN_NM` = `10.0` — `classify`
- `RECON_AUTO_K_FIXED` = `1e-06` — `alternate`
- `RECON_AUTO_LINK` = `False` — `<module>`, `main`
- `RECON_AUTO_LINK_DEPTH` = `True` — `<module>`, `linked_lines`
- `RECON_AUTO_MARGIN_NM` = `15.0` — `<module>`, `auto_crop`
- `RECON_AUTO_MIN_PIECE_NM` = `2.0` — `auto_crop`
- `RECON_AUTO_OUT` = `E:\Daten Promotion Sicherung\SEM Hydrogel\CPT\Rekonstruktion_Iteration1_Auto` — `<module>`
- `RECON_AUTO_ROUNDS` = `80` — `<module>`, `main`
- `RECON_AUTO_STOP_REL` = `0.001` — `alternate`
- `RECON_BATCH_OUT` = `E:\Daten Promotion Sicherung\SEM Hydrogel\CPT\Rekonstruktion_Batch` — `linked_lines`, `main`
- `RECON_CROP_ORIGIN` = `{1: [1138, 224], 2: [1029, 30], 3: [1404, 820], 4: [768, 180]}` — `auto_crop`, `figure_links`
- `RECON_FIB_LINK_PX` = `40` — `linked_lines`
- `RECON_ITER1_OUT` = `E:\Daten Promotion Sicherung\SEM Hydrogel\CPT\Rekonstruktion_Iteration1_Seg2` — `<module>`
- `RECON_LAMBDA_NM` = `RECON_FIT_DEPTH_NM / np.log(10.0)` — `export_3d`
- `RECON_MASK_OTHER_NM` = `9.0` — `classify`
- `RECON_ORIGINAL` = `E:\Daten Promotion Sicherung\SEM Hydrogel\CPT\20mg_50nm_500kx_013.tif` — `linked_lines`, `main`
- `RECON_PIXEL_NM` = `0.539583` — `auto_crop`, `export_3d`, `figure_links`, `inside_length`, `linked_lines`
- `RECON_RESAMPLE_PX` = `0.25` — `inside_length`, `linked_lines.resampled`, `linked_lines`
- `RECON_TEST_CROP` = `4` — `main`
- `RECON_TRAIN_CROPS` = `[1, 2, 3]` — `main`

Globale Pfad-/Dateibindungen und Defaults:

- `OUT = C.RECON_AUTO_OUT` → `E:\Daten Promotion Sicherung\SEM Hydrogel\CPT\Rekonstruktion_Iteration1_Auto`
- `CACHE = OUT / 'cache'` → `E:\Daten Promotion Sicherung\SEM Hydrogel\CPT\Rekonstruktion_Iteration1_Auto\cache`
- `HAND = C.RECON_ITER1_OUT / 'cache'` → `E:\Daten Promotion Sicherung\SEM Hydrogel\CPT\Rekonstruktion_Iteration1_Seg2\cache`
- `LAW = 'exp'` → `exp`
- `LINK_TAG = ('_dz' if C.RECON_AUTO_LINK_DEPTH else '') + (f'_b{C.RECON_AUTO_BRIDGE_REL:g}' if C.RECON_AUTO_BRIDGE_BRIGHT else '') + f'_g{C.RECON_AUTO_BRIDGE_MAX_NM:g}'` → `_dz_b0.9_g15`
- `TAG = f'_m{C.RECON_AUTO_MARGIN_NM:g}' + ('_kfix' if C.RECON_AUTO_FIX_K else '') + '_cal' + ('_link' + LINK_TAG if C.RECON_AUTO_LINK else '') + f'_c{C.RECON_AUTO_CAL_MIN_NM:g}_{C.RECON_AUTO_CAL_MIN_BRIGHT:g}_r{C.RECON_AUTO_ROUNDS}'` → `_m15_kfix_cal_c15_0.1_r80`
- `LOG = []` → `[]`

### Interne Skriptabhängigkeiten

Keine explizite Skriptkante erkannt; Daten-/Bibliotheksabhängigkeiten sind davon unabhängig.

### Ein-/Ausgaben und Formate

Quellzeilen und konkrete Ausdrücke; Pfadkontext siehe obige Bindungen. Serialisierung im Speicher im JSON gesondert erfasst.

- Zeile 62, `log`, `write_candidate`: `(OUT / 'run_log.txt').write_text('\n'.join(LOG) + '\n', encoding='utf-8')`; Format .txt
- Zeile 68, `cached`, `read_candidate`: `pickle.load(open(path, 'rb'))`
- Zeile 68, `cached`, `read`: `open(path, 'rb')`
- Zeile 71, `cached`, `write_candidate`: `pickle.dump(res, open(path, 'wb'))`
- Zeile 71, `cached`, `write`: `open(path, 'wb')`
- Zeile 93, `auto_crop`, `read_candidate`: `tifffile.imread(data.crop_files()[index])`
- Zeile 116, `linked_lines`, `read_candidate`: `pickle.load(open(C.RECON_BATCH_OUT / Path(C.RECON_ORIGINAL).stem / 'cache' / 'calibration.pkl', 'rb'))`; Format .pkl
- Zeile 116, `linked_lines`, `read`: `open(C.RECON_BATCH_OUT / Path(C.RECON_ORIGINAL).stem / 'cache' / 'calibration.pkl', 'rb')`; Format .pkl
- Zeile 250, `figure`, `write_candidate`: `fig.savefig(path, dpi=300)`
- Zeile 252, `figure`, `write_candidate`: `fig.savefig(path.with_name(path.stem + '_new.png'), dpi=300)`; Format .png
- Zeile 272, `export_3d`, `write_candidate`: `path.write_text(json.dumps(out), encoding='utf-8')`
- Zeile 282, `figure_links`, `read_candidate`: `tifffile.imread(data.crop_files()[index])`
- Zeile 313, `figure_links`, `write_candidate`: `fig.savefig(path, dpi=300)`
- Zeile 315, `figure_links`, `write_candidate`: `fig.savefig(path.with_name(path.stem + '_new.png'), dpi=300)`; Format .png
- Zeile 320, `main`, `create_directory`: `OUT.mkdir(parents=True, exist_ok=True)`
- Zeile 321, `main`, `create_directory`: `CACHE.mkdir(exist_ok=True)`
- Zeile 323, `main`, `read_candidate`: `pickle.load(open(HAND / 'noise.pkl', 'rb'))`; Format .pkl
- Zeile 323, `main`, `read`: `open(HAND / 'noise.pkl', 'rb')`; Format .pkl
- Zeile 324, `main`, `read_candidate`: `pickle.load(open(C.RECON_BATCH_OUT / Path(C.RECON_ORIGINAL).stem / 'cache' / 'centrelines.pkl', 'rb'))`; Format .pkl
- Zeile 324, `main`, `read`: `open(C.RECON_BATCH_OUT / Path(C.RECON_ORIGINAL).stem / 'cache' / 'centrelines.pkl', 'rb')`; Format .pkl
- Zeile 325, `main`, `read_candidate`: `pickle.load(open(HAND / f'final_{LAW}.pkl', 'rb'))`; Format .pkl
- Zeile 325, `main`, `read`: `open(HAND / f'final_{LAW}.pkl', 'rb')`; Format .pkl
- Zeile 386, `main`, `write_candidate`: `(OUT / 'calibration.json').write_text(json.dumps({'law': LAW, 'rounds': rounds, 'renderer_hand': g_h, 'renderer_automatic': g_a, 'history_automatic': fin['history'], 'crops': rows}, indent=1, default=float), encoding='utf-8')`; Format .json

Datei-/Formatsignale im gesamten Skript (einschließlich lokal gebundener Pfade und delegierter Ausgabeziele; auch Docstring-Hinweise, daher Kandidaten):

- Zeile 1: ` Renderer calibration on the AUTOMATIC centre lines (user, 2026-11-11: "das blaue ist wesentlich besser als das handgezeichnete. könntest du anhand des Blauen, den rendrer optimieren. d.h. -> rods in z verschieben, da...`; .json, .pkl, .png, .txt
- Zeile 108: `The automatic lines of the whole image joined into longer fibres (user, 2026-11-11: "die faserenden die verdeckt werden     länger ziehen und mit einer anderen Faser verbinden"): recon/fibres_iter.chain_units with the...`; .pkl
- Zeile 66: `.pkl`; .pkl
- Zeile 364: `model3d.json`; .json
- Zeile 62: `run_log.txt`; .txt
- Zeile 324: `centrelines.pkl`; .pkl
- Zeile 386: `calibration.json`; .json
- Zeile 116: `calibration.pkl`; .pkl
- Zeile 325: `.pkl`; .pkl
- Zeile 369: `.png`; .png
- Zeile 323: `noise.pkl`; .pkl
- Zeile 383: `.png`; .png
- Zeile 252: `_new.png`; .png
- Zeile 315: `_new.png`; .png

### Importseiteneffekte / globaler Kontext

- Zeile 40: `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- Zeile 43: `sys.stdout.reconfigure(encoding='utf-8')`

## scripts/reconstruction/renderer_calibration_image.py

Renderer calibration on the WHOLE image 013 (user, 2026-11-13: "der unterschied ist nur marginal evtl ändert sich das mit einer
Eichung auf größerer Fläche"), for the automatic centre lines as they are and linked (bright bridges <= RECON_AUTO_BRIDGE_MAX_NM,
depth rule; renderer_calibration_auto.linked_lines). Same decisions as on the crops: law exp, width growth k fixed at 0, one
width for all rods, deep / fragmented rods do not calibrate the renderer, no rods from the residual.

Image binned RECON_IMG_BIN x RECON_IMG_BIN (pixel lengths from nm, recon/pipeline.set_pixel_size), sparse renderer on the GPU
(recon/renderer_sparse.py). Loop, at most RECON_AUTO_ROUNDS rounds, stop below RECON_AUTO_STOP_REL:
  1. z step         depth knots of all rods + background grid, renderer fixed, all pixels
  2. renderer step  A0 and sigma0 with depths and background fixed (FullFit fit_knots=False), scored only around the
                    calibration rods (length >= RECON_AUTO_CAL_MIN_NM, on-axis brightness above the local background
                    >= RECON_AUTO_CAL_MIN_BRIGHT of the brightest rod); pixels closer than RECON_MASK_OTHER_NM to another rod
                    do not count
Reference z = 0 afterwards: the RECON_IMG_TOP_QUANTILE length-weighted quantile of all depths; A0 is given at that depth.
Compared: chi2 per pixel of the whole image and inside the windows of the four hand-drawn crops, for both line sets, each
with its own renderer and with the renderer of the other (the effect of the linking alone).
Output RECON_IMG_OUT: cache/, calibration.json, run_log.txt, image_<set>.png (measured / simulated / residual).

### Einstieg und Varianten

[scripts/reconstruction/renderer_calibration_image.py:253](../../scripts/reconstruction/renderer_calibration_image.py)

~~~python
if __name__ == '__main__':
    main()
~~~

### Funktionen und Klassen

- `log(msg)` — Zeile 49
- `cached(name, fn)` — Zeile 56
- `bin_image(img, f)` — Zeile 67
- `make_rods(image, lines)` — Zeile 72
- `build(image, noise, lines)` — Zeile 79
- `calibrate(image, noise, lines)` — Zeile 107
- `depths_only(image, noise, lines, gu)` — Zeile 136
- `evaluate(image, noise, lines, st, windows)` — Zeile 148
- `figure(image, sim, noise, title, path)` — Zeile 175
- `main()` — Zeile 199

### Eingabeparameter / Konfiguration

Direkte Verweise auf hydrosim.config; kein vollständiger transitiver Defaultvertrag:

- `FIBRE_MIN_NM` = `70.0` — `evaluate`, `main`
- `RECON_AUTO_BRIDGE_BRIGHT` = `True` — `main`
- `RECON_AUTO_BRIDGE_MAX_NM` = `15.0` — `<module>`, `main`
- `RECON_AUTO_BRIDGE_REL` = `0.9` — `<module>`
- `RECON_AUTO_CAL_MIN_BRIGHT` = `0.1` — `<module>`, `build`
- `RECON_AUTO_CAL_MIN_NM` = `15.0` — `<module>`, `build`
- `RECON_AUTO_K_FIXED` = `1e-06` — `build`, `calibrate`, `depths_only`, `evaluate`
- `RECON_AUTO_LINK` = `False` — `main`
- `RECON_AUTO_ROUNDS` = `80` — `calibrate`
- `RECON_AUTO_STOP_REL` = `0.001` — `calibrate`
- `RECON_BATCH_OUT` = `E:\Daten Promotion Sicherung\SEM Hydrogel\CPT\Rekonstruktion_Batch` — `main`
- `RECON_BATCH_START_SIGMA0_NM` = `4.2` — `build`, `calibrate`
- `RECON_CROP_ORIGIN` = `{1: [1138, 224], 2: [1029, 30], 3: [1404, 820], 4: [768, 180]}` — `main`
- `RECON_FULL_ENTRY_NM` = `22.0` — `make_rods`
- `RECON_FULL_MIN_LENGTH_NM` = `10.0` — `make_rods`
- `RECON_IMG_BIN` = `4` — `<module>`, `main`
- `RECON_IMG_OUT` = `E:\Daten Promotion Sicherung\SEM Hydrogel\CPT\Rekonstruktion_Renderer_Bild` — `<module>`
- `RECON_IMG_R_ITER` = `100` — `calibrate`
- `RECON_IMG_TOP_QUANTILE` = `0.01` — `evaluate`
- `RECON_IMG_Z_ITER` = `300` — `calibrate`, `depths_only`
- `RECON_LAMBDA_NM` = `RECON_FIT_DEPTH_NM / np.log(10.0)` — `evaluate`
- `RECON_MASK_OTHER_NM` = `9.0` — `build`
- `RECON_ORIGINAL` = `E:\Daten Promotion Sicherung\SEM Hydrogel\CPT\20mg_50nm_500kx_013.tif` — `main`
- `RECON_PIXEL_NM` = `0.539583` — `build`, `main`, `make_rods`

Globale Pfad-/Dateibindungen und Defaults:

- `OUT = C.RECON_IMG_OUT` → `E:\Daten Promotion Sicherung\SEM Hydrogel\CPT\Rekonstruktion_Renderer_Bild`
- `CACHE = OUT / 'cache'` → `E:\Daten Promotion Sicherung\SEM Hydrogel\CPT\Rekonstruktion_Renderer_Bild\cache`
- `LAW = 'exp'` → `exp`
- `TAG = f'_bin{C.RECON_IMG_BIN}_c{C.RECON_AUTO_CAL_MIN_NM:g}_{C.RECON_AUTO_CAL_MIN_BRIGHT:g}_g{C.RECON_AUTO_BRIDGE_MAX_NM:g}_b{C.RECON_AUTO_BRIDGE_REL:g}'` → `_bin4_c15_0.1_g15_b0.9`
- `LOG = []` → `[]`

### Interne Skriptabhängigkeiten

- [scripts/reconstruction/renderer_calibration_auto.py](../../scripts/reconstruction/renderer_calibration_auto.py) — direct_call_candidate: scripts.reconstruction.renderer_calibration_auto.linked_lines, import_candidate: scripts.reconstruction.renderer_calibration_auto

### Ein-/Ausgaben und Formate

Quellzeilen und konkrete Ausdrücke; Pfadkontext siehe obige Bindungen. Serialisierung im Speicher im JSON gesondert erfasst.

- Zeile 53, `log`, `write_candidate`: `(OUT / 'run_log.txt').write_text('\n'.join(LOG) + '\n', encoding='utf-8')`; Format .txt
- Zeile 59, `cached`, `read_candidate`: `pickle.load(open(path, 'rb'))`
- Zeile 59, `cached`, `read`: `open(path, 'rb')`
- Zeile 62, `cached`, `write_candidate`: `pickle.dump(res, open(path, 'wb'))`
- Zeile 62, `cached`, `write`: `open(path, 'wb')`
- Zeile 193, `figure`, `write_candidate`: `fig.savefig(path, dpi=300)`
- Zeile 195, `figure`, `write_candidate`: `fig.savefig(path.with_name(path.stem + '_new.png'), dpi=300)`; Format .png
- Zeile 205, `main`, `create_directory`: `OUT.mkdir(parents=True, exist_ok=True)`
- Zeile 206, `main`, `create_directory`: `CACHE.mkdir(exist_ok=True)`
- Zeile 209, `main`, `read_candidate`: `pickle.load(open(cl, 'rb'))`
- Zeile 209, `main`, `read`: `open(cl, 'rb')`
- Zeile 217, `main`, `read_candidate`: `tifffile.imread(p)`
- Zeile 247, `main`, `write_candidate`: `(OUT / 'calibration.json').write_text(json.dumps({'law': LAW, 'bin': f, 'pixel_nm': C.RECON_PIXEL_NM, 'results': res, 'history': {k: v['history'] for k, v in fits.items()}}, indent=1, default=float), encoding='utf-8')`; Format .json

Datei-/Formatsignale im gesamten Skript (einschließlich lokal gebundener Pfade und delegierter Ausgabeziele; auch Docstring-Hinweise, daher Kandidaten):

- Zeile 1: ` Renderer calibration on the WHOLE image 013 (user, 2026-11-13: "der unterschied ist nur marginal evtl ändert sich das mit einer Eichung auf größerer Fläche"), for the automatic centre lines as they are and linked (br...`; .json, .png, .txt
- Zeile 208: `centrelines.pkl`; .pkl
- Zeile 57: `.pkl`; .pkl
- Zeile 53: `run_log.txt`; .txt
- Zeile 247: `calibration.json`; .json
- Zeile 234: `.png`; .png
- Zeile 195: `_new.png`; .png

### Importseiteneffekte / globaler Kontext

- Zeile 34: `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- Zeile 40: `sys.stdout.reconfigure(encoding='utf-8')`

## scripts/reconstruction/run_pipeline.py

Main pipeline, in order: 2D SEM image -> 3D reconstruction -> 3D pore size -> final evaluation (scripts/README.md).
Every step runs as its own process (sem_rod_batch.py uses multiprocessing) and caches its stages, so a rerun skips
finished work and only computes what is missing. Stops at the first failing step. Runs from the file.

### Einstieg und Varianten

[scripts/reconstruction/run_pipeline.py:36](../../scripts/reconstruction/run_pipeline.py)

~~~python
if __name__ == '__main__':
    main()
~~~

### Funktionen und Klassen

- `main()` — Zeile 28

### Eingabeparameter / Konfiguration

Direkte Verweise auf hydrosim.config; kein vollständiger transitiver Defaultvertrag:


Globale Pfad-/Dateibindungen und Defaults:

- `HERE = Path(__file__).resolve().parent` → `C:\Users\Jonas\Documents\GitHub\Hydrogel-Network-Simulation\scripts\reconstruction`
- `STEPS = [('sem_rod_calibration_iter1.py', '1a renderer calibrated on the segmented crops of image 013'), ('sem_rod_full_image.py', '1b centre lines + depth fit of the whole image 013'), ('sem_rod_full_recalibration.py', '1c renderer recalibrated on the whole image, depth scale, fibrils'), ('sem_rod_batch.py', '2  3D reconstruction (centre lines + depth) of all CPT images, network statistics'), ('../pores/sem_rod_pores3d.py', '3  3D pore sizes of the reconstructed visible layers'), ('../analysis/sem_final_evaluation.py', '4  final evaluation: table, group mean, figure')]`

### Interne Skriptabhängigkeiten

- [scripts/analysis/sem_final_evaluation.py](../../scripts/analysis/sem_final_evaluation.py) — subprocess_step: STEPS
- [scripts/pores/sem_rod_pores3d.py](../../scripts/pores/sem_rod_pores3d.py) — subprocess_step: STEPS
- [scripts/reconstruction/sem_rod_batch.py](../../scripts/reconstruction/sem_rod_batch.py) — subprocess_step: STEPS
- [scripts/reconstruction/sem_rod_calibration_iter1.py](../../scripts/reconstruction/sem_rod_calibration_iter1.py) — subprocess_step: STEPS
- [scripts/reconstruction/sem_rod_full_image.py](../../scripts/reconstruction/sem_rod_full_image.py) — subprocess_step: STEPS
- [scripts/reconstruction/sem_rod_full_recalibration.py](../../scripts/reconstruction/sem_rod_full_recalibration.py) — subprocess_step: STEPS

### Ein-/Ausgaben und Formate

Quellzeilen und konkrete Ausdrücke; Pfadkontext siehe obige Bindungen. Serialisierung im Speicher im JSON gesondert erfasst.

Keine direkte Dateifunktion erkannt; delegierte Ausgaben über Bibliotheks-/Skriptaufrufe im JSON prüfen.

Datei-/Formatsignale im gesamten Skript (einschließlich lokal gebundener Pfade und delegierter Ausgabeziele; auch Docstring-Hinweise, daher Kandidaten):

- Zeile 1: ` Main pipeline, in order: 2D SEM image -> 3D reconstruction -> 3D pore size -> final evaluation (scripts/README.md). Every step runs as its own process (sem_rod_batch.py uses multiprocessing) and caches its stages, so...`; .md

### Importseiteneffekte / globaler Kontext

Keine bekannte Config-/Backendmutation durch die Suchregeln erkannt; keine Garantie von Nebenwirkungsfreiheit.

## scripts/reconstruction/sem_fibres_convergence.py

Convergence check of the iterative fibre reconstruction: the last iteration of the variant FIBRE_READING (user,
2026-10-15) is fitted further in FIBRE_CONV_BLOCKS (blocks x L-BFGS iterations, the same objective and fibres); after
every block F and the fixed residual measure (residual_stats on the whole image) are recorded. Small changes = the
residuals per iteration of sem_fibres_iterative.py are not limited by the iteration budget of the fits.
Start: fibres.pkl and checkpoint.pkl of that iteration (renderers, backgrounds, q). Output FIBRE_OUT/<pair>/<variant>/
convergence.json. Runs from the file.

### Einstieg und Varianten

[scripts/reconstruction/sem_fibres_convergence.py:68](../../scripts/reconstruction/sem_fibres_convergence.py)

~~~python
if __name__ == '__main__':
    main()
~~~

### Funktionen und Klassen

- `main()` — Zeile 31
- `measure(block, seconds)` — Zeile 50, in `main`

### Eingabeparameter / Konfiguration

Direkte Verweise auf hydrosim.config; kein vollständiger transitiver Defaultvertrag:

- `FIBRE_CONV_BLOCKS` = `[7, 100]` — `main`
- `FIBRE_READING` = `tails` — `main`
- `RECON_FULL_ENTRY_NM` = `22.0` — `main`

Globale Pfad-/Dateibindungen und Defaults:


### Interne Skriptabhängigkeiten

- [scripts/reconstruction/sem_fibres_iterative.py](../../scripts/reconstruction/sem_fibres_iterative.py) — direct_call_candidate: scripts.reconstruction.sem_fibres_iterative.load_pair, direct_call_candidate: scripts.reconstruction.sem_fibres_iterative.log, import_candidate: scripts.reconstruction.sem_fibres_iterative.load_pair, import_candidate: scripts.reconstruction.sem_fibres_iterative.log

### Ein-/Ausgaben und Formate

Quellzeilen und konkrete Ausdrücke; Pfadkontext siehe obige Bindungen. Serialisierung im Speicher im JSON gesondert erfasst.

- Zeile 35, `main`, `read_candidate`: `pickle.load(open(out / 'checkpoint.pkl', 'rb'))`; Format .pkl
- Zeile 35, `main`, `read`: `open(out / 'checkpoint.pkl', 'rb')`; Format .pkl
- Zeile 37, `main`, `read_candidate`: `pickle.load(open(out / 'fibres.pkl', 'rb'))`; Format .pkl
- Zeile 37, `main`, `read`: `open(out / 'fibres.pkl', 'rb')`; Format .pkl
- Zeile 63, `main`, `write_candidate`: `(out / 'convergence.json').write_text(json.dumps({'variant': C.FIBRE_READING, 'iteration': it, 'n_fibres': len(rods), 'blocks': rec}, indent=1, default=float), encoding='utf-8')`; Format .json

Datei-/Formatsignale im gesamten Skript (einschließlich lokal gebundener Pfade und delegierter Ausgabeziele; auch Docstring-Hinweise, daher Kandidaten):

- Zeile 1: ` Convergence check of the iterative fibre reconstruction: the last iteration of the variant FIBRE_READING (user, 2026-10-15) is fitted further in FIBRE_CONV_BLOCKS (blocks x L-BFGS iterations, the same objective and f...`; .json, .pkl
- Zeile 35: `checkpoint.pkl`; .pkl
- Zeile 37: `fibres.pkl`; .pkl
- Zeile 63: `convergence.json`; .json
- Zeile 65: `convergence.json`; .json

### Importseiteneffekte / globaler Kontext

- Zeile 24: `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- Zeile 25: `sys.path.insert(0, str(Path(__file__).resolve().parent))`

## scripts/reconstruction/sem_fibres_iterative.py

Iterative fibre reconstruction of one SEM image pair with the joint BSE + SE fit (user, 2026-10-15): FIBRE_ITERATIONS
iterations, as few fibres as possible, fibre length FIBRE_MIN_NM..FIBRE_MAX_NM (hydrosim/recon/fibres_iter.py).
Starts from the joint reconstruction (sem_joint_bse_se.py). Iteration 0 = the joint fit of the segments.
Two readings of the length rule (FIBRE_VARIANTS): 'literal' (pieces < FIBRE_MIN_NM are not drawn, they wait in the
reservoir for a later link) and 'tails' (such a piece is the visible part of a fibre of at least FIBRE_MIN_NM whose
prolongation may lie below the visible limit or outside the image).
Residuals per iteration: objective chi2 per profile bin (its bins depend on the fibres) and the fixed yardstick
(residual_stats on the band around all segments of iteration 0 and on the whole image).
Output FIBRE_OUT/<pair>/<variant>: iterations.json, fibres.pkl (per iteration), maps_<it>.npz (residual maps).
Runs from the file.

### Einstieg und Varianten

[scripts/reconstruction/sem_fibres_iterative.py:249](../../scripts/reconstruction/sem_fibres_iterative.py)

~~~python
if __name__ == '__main__':
    main()
~~~

### Funktionen und Klassen

- `log(msg)` — Zeile 43
- `class Ctx` — Zeile 47
- `record(ctx, fit, rods, it, label, out, extra)` — Zeile 51
- `resume(out, FI, img_b, img_s, noise_b, noise_s, px, state0)` — Zeile 78
- `load_pair()` — Zeile 115
- `main()` — Zeile 164
- `segments_start()` — Zeile 172, in `main`

### Eingabeparameter / Konfiguration

Direkte Verweise auf hydrosim.config; kein vollständiger transitiver Defaultvertrag:

- `FIBRE_FIT_ITER` = `300` — `main.segments_start`, `main`, `resume`
- `FIBRE_ITERATIONS` = `4` — `main`, `resume`
- `FIBRE_LINK_SCHEDULE` = `[[1.0, 0.8, 3.0], [1.5, 0.75, 4.0], [2.0, 0.7, 5.0], [2.5, 0.65, 6.0]]` — `main`
- `FIBRE_MAX_NM` = `800.0` — `main`
- `FIBRE_MIN_NM` = `70.0` — `main`
- `FIBRE_OUT` = `E:\Daten Promotion Sicherung\SEM Hydrogel\CPT\Rekonstruktion_BSE_SE\fibres_iterative` — `load_pair`
- `FIBRE_TAIL_DEEP` = `1.1` — `main`
- `FIBRE_VARIANTS` = `['literal', 'tails']` — `main`
- `RECON_BATCH_IN` = `E:\Daten Promotion Sicherung\SEM Hydrogel\CPT` — `load_pair`
- `RECON_BATCH_OUT` = `E:\Daten Promotion Sicherung\SEM Hydrogel\CPT\Rekonstruktion_Batch` — `load_pair`
- `RECON_FULL_ENTRY_NM` = `22.0` — `load_pair`
- `RECON_FULL_LAW` = `lin` — `load_pair`, `record`
- `RECON_JOINT_OUT` = `E:\Daten Promotion Sicherung\SEM Hydrogel\CPT\Rekonstruktion_BSE_SE` — `load_pair`
- `RECON_PIXEL_NM` = `0.539583` — `load_pair`
- `RECON_SMOOTH_PX` = `1.5` — `load_pair`

Globale Pfad-/Dateibindungen und Defaults:

- `PAIR = ('20mg_50nm_500kx_013', '20mg_50nm_500kx_014')` → `['20mg_50nm_500kx_013', '20mg_50nm_500kx_014']`
- `RESUME = True` → `True`

### Interne Skriptabhängigkeiten

- [scripts/reconstruction/sem_joint_bse_se.py](../../scripts/reconstruction/sem_joint_bse_se.py) — direct_call_candidate: scripts.reconstruction.sem_joint_bse_se.find_raw, import_candidate: scripts.reconstruction.sem_joint_bse_se.find_raw

### Ein-/Ausgaben und Formate

Quellzeilen und konkrete Ausdrücke; Pfadkontext siehe obige Bindungen. Serialisierung im Speicher im JSON gesondert erfasst.

- Zeile 58, `record`, `write_candidate`: `np.savez_compressed(out / f'maps_{it}.npz', res_b=rb.astype(np.float16), res_s=rs.astype(np.float16), sim_b=sb.astype(np.float32), sim_s=ss.astype(np.float32))`; Format .npz
- Zeile 86, `resume`, `read_candidate`: `p.read_text(encoding='utf-8')`
- Zeile 87, `resume`, `read_candidate`: `pickle.load(open(out / 'fibres.pkl', 'rb'))`; Format .pkl
- Zeile 87, `resume`, `read`: `open(out / 'fibres.pkl', 'rb')`; Format .pkl
- Zeile 95, `resume`, `read_candidate`: `pickle.load(open(cp, 'rb'))`
- Zeile 95, `resume`, `read`: `open(cp, 'rb')`
- Zeile 123, `load_pair`, `create_directory`: `root.mkdir(parents=True, exist_ok=True)`
- Zeile 125, `load_pair`, `read_candidate`: `(jdir / 'joint_summary.json').read_text(encoding='utf-8')`; Format .json
- Zeile 126, `load_pair`, `read_candidate`: `pickle.load(open(jdir / 'joint_result.pkl', 'rb'))`; Format .pkl
- Zeile 126, `load_pair`, `read`: `open(jdir / 'joint_result.pkl', 'rb')`; Format .pkl
- Zeile 129, `load_pair`, `read_candidate`: `tifffile.imread(find_raw(se))`
- Zeile 136, `load_pair`, `read_candidate`: `pickle.load(open(bdir / 'noise.pkl', 'rb'))`; Format .pkl
- Zeile 136, `load_pair`, `read`: `open(bdir / 'noise.pkl', 'rb')`; Format .pkl
- Zeile 140, `load_pair`, `read_candidate`: `pickle.load(open(bdir / 'centrelines.pkl', 'rb'))`; Format .pkl
- Zeile 140, `load_pair`, `read`: `open(bdir / 'centrelines.pkl', 'rb')`; Format .pkl
- Zeile 141, `load_pair`, `read_candidate`: `pickle.load(open(bdir / 'calibration.pkl', 'rb'))`; Format .pkl
- Zeile 141, `load_pair`, `read`: `open(bdir / 'calibration.pkl', 'rb')`; Format .pkl
- Zeile 186, `main`, `create_directory`: `out.mkdir(exist_ok=True)`
- Zeile 238, `main`, `write_candidate`: `(out / 'iterations.json').write_text(json.dumps(dict(meta_out, variant=variant, history=hist), indent=1, default=float), encoding='utf-8')`; Format .json
- Zeile 240, `main`, `write_candidate`: `pickle.dump(fibres_per_it, open(out / 'fibres.pkl', 'wb'))`; Format .pkl
- Zeile 240, `main`, `write`: `open(out / 'fibres.pkl', 'wb')`; Format .pkl
- Zeile 241, `main`, `write_candidate`: `pickle.dump({'iteration': it, 'state': {k: v.cpu().numpy() if torch.is_tensor(v) else v for k, v in state.items()}, 'units': units, 'reservoir': reservoir}, open(out / 'checkpoint.pkl', 'wb'))`; Format .pkl
- Zeile 242, `main`, `write`: `open(out / 'checkpoint.pkl', 'wb')`; Format .pkl

Datei-/Formatsignale im gesamten Skript (einschließlich lokal gebundener Pfade und delegierter Ausgabeziele; auch Docstring-Hinweise, daher Kandidaten):

- Zeile 1: ` Iterative fibre reconstruction of one SEM image pair with the joint BSE + SE fit (user, 2026-10-15): FIBRE_ITERATIONS iterations, as few fibres as possible, fibre length FIBRE_MIN_NM..FIBRE_MAX_NM (hydrosim/recon/fib...`; .json, .npz, .pkl
- Zeile 79: `State after the last finished iteration of a variant, or None (start from iteration 0). From checkpoint.pkl if     present; otherwise (runs before checkpoints existed) rebuilt from fibres.pkl: units from the saved fib...`; .pkl
- Zeile 83: `iterations.json`; .json
- Zeile 93: `checkpoint.pkl`; .pkl
- Zeile 58: `.npz`; .npz
- Zeile 126: `joint_result.pkl`; .pkl
- Zeile 128: `.tif`; .tif
- Zeile 136: `noise.pkl`; .pkl
- Zeile 140: `centrelines.pkl`; .pkl
- Zeile 125: `joint_summary.json`; .json
- Zeile 141: `calibration.pkl`; .pkl
- Zeile 238: `iterations.json`; .json
- Zeile 240: `fibres.pkl`; .pkl
- Zeile 242: `checkpoint.pkl`; .pkl
- Zeile 87: `fibres.pkl`; .pkl

### Importseiteneffekte / globaler Kontext

- Zeile 30: `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- Zeile 31: `sys.path.insert(0, str(Path(__file__).resolve().parent))`
- Zeile 37: `sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)`
- Zeile 38: `warnings.filterwarnings('ignore')`

## scripts/reconstruction/sem_interactive.py

Interactive tool for one SEM image (user, 2026-10-26): open an image and reconstruct it in 3D (the method of
sem_rod_batch.py, cached), or open a finished reconstruction; then with sliders fibril thickness, fibril length
(joining distance, minimum and maximum length) and depth scale, 3D view, and the 3D pore size of the current setting.
Post-processing without refit: hydrosim/recon/interactive.py.

Resolution profiles: "CPT (nm)" and "Lyo (µm)" (lyophilised samples: strands instead of fibrils, reconstructed in model
units with unit scale LYO_STRAND_THICKNESS_NM / RECON_FIBRIL_THICKNESS_NM, lengths LYO_LENGTH_RANGE_NM allowed). The
profile is chosen from the pixel size (LYO_PIXEL_MIN_NM) and can be changed before reconstructing.

Runs from the file (window, no console arguments). The image is only read. Output OUTPUT_ROOT/single_image/<image>
(Lyo: <image>_lyo): cache of the reconstruction and, after "Speichern", interactive/pore_runs.csv|json and the figures.

### Einstieg und Varianten

[scripts/reconstruction/sem_interactive.py:555](../../scripts/reconstruction/sem_interactive.py)

~~~python
if __name__ == '__main__':
    main()
~~~

### Funktionen und Klassen

- `segments(lines, cols=(0, 1), scale=1.0)` — Zeile 55
- `class App` — Zeile 62
- `__init__(self, root)` — Zeile 63, in `App`
- `slider(self, parent, key, hint)` — Zeile 156, in `App`
- `P(self)` — Zeile 167, in `App`
- `val_nm(self, key)` — Zeile 170, in `App`
- `apply_profile(self, reload)` — Zeile 173, in `App`
- `say(self, msg)` — Zeile 203, in `App`
- `poll(self)` — Zeile 206, in `App`
- `buttons(self)` — Zeile 230, in `App`
- `open_image(self)` — Zeile 238, in `App`
- `reconstruct(self)` — Zeile 272, in `App`
- `work()` — Zeile 279, in `App.reconstruct`
- `open_result(self)` — Zeile 288, in `App`
- `load_rec(self, folder)` — Zeile 317, in `App`
- `schedule(self)` — Zeile 335, in `App`
- `factor(self)` — Zeile 340, in `App`
- `set_dvis(self)` — Zeile 346, in `App`
- `clear_dvis(self)` — Zeile 356, in `App`
- `crossings_ci(self)` — Zeile 361, in `App`
- `update_model(self)` — Zeile 370, in `App`
- `redraw(self)` — Zeile 395, in `App`
- `draw_image(self)` — Zeile 400, in `App`
- `draw_3d(self)` — Zeile 417, in `App`
- `draw_lengths(self)` — Zeile 436, in `App`
- `settings(self)` — Zeile 453, in `App`
- `run_pores(self)` — Zeile 458, in `App`
- `work()` — Zeile 472, in `App.run_pores`
- `show_pores(self, r)` — Zeile 483, in `App`
- `open_3d(self)` — Zeile 509, in `App`
- `save(self)` — Zeile 528, in `App`
- `main()` — Zeile 543

### Eingabeparameter / Konfiguration

Direkte Verweise auf hydrosim.config; kein vollständiger transitiver Defaultvertrag:

- `FIBRE_MAX_NM` = `800.0` — `<module>`
- `LYO_LENGTH_RANGE_NM` = `[12000.0, 300000.0]` — `<module>`
- `LYO_PIXEL_MIN_NM` = `10.0` — `App.open_image`
- `LYO_STRAND_THICKNESS_NM` = `1000.0` — `<module>`, `App.open_image`
- `OUTPUT_ROOT` = `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation` — `<module>`
- `RECON_BATCH_PX_FROM_NM` = `{'RECON_FULL_RIDGE_SCALE_PX': [3.24, 1.5], 'RECON_FULL_SPUR_PX': [8.6, 4], 'RECON_FULL_JUNCTION_MERGE_PX': [6.5, 3], 'RECON_FULL_GAP_PX': [21.6, 6], 'RECON_FULL_KINK_HALF_PX': [4.3, 3], 'RECON_FULL_MAX_SHIFT_PX': [2.2, 1.0], 'RECON_FULL_BG_SPACING_PX': [52.0, 16], 'RECON_BORDER_PX': [4.3, 2], 'RECON_EXTEND_PX': [8.6, 3], 'RECON_FIB_LINK_PX': [21.6, 6], 'RECON_FULL_LATERAL_PX': [2.16, 1.5], 'RECON_FULL_REFINE_STEP_PX': [1.08, 1.0], 'RECON_FULL_REFINE_SMOOTH_PX': [3.24, 3.0]}` — `<module>`
- `RECON_FIBRIL_THICKNESS_NM` = `9.0` — `<module>`
- `RECON_PORES_H_NM` = `1.0` — `App.run_pores`
- `RECON_PORES_WINDOW_NM` = `600.0` — `App.run_pores`
- `SEM_VISIBLE_DEPTH_NM` = `105.0` — `App.apply_profile`

Globale Pfad-/Dateibindungen und Defaults:

- `OUT_ROOT = C.OUTPUT_ROOT / 'single_image'` → `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation\single_image`
- `LINK_PIPELINE_NM = C.RECON_BATCH_PX_FROM_NM['RECON_FIB_LINK_PX'][0]` → `21.6`
- `CMAP = 'viridis'` → `viridis`
- `PROFILES = {'CPT (nm)': {'unit': 'nm', 'u': 1.0, 'k': 1.0, 'suffix': '', 'd': (4, 20, 0.5, C.RECON_FIBRIL_THICKNESS_NM), 'link': (0, 120, 1, 0.0), 'min': (0, 400, 5, 0.0), 'max': (50, 1000, 10, C.FIBRE_MAX_NM)}, 'Lyo (µm)': {'unit': 'µm', 'u': 1000.0, 'k': C.LYO_STRAND_THICKNESS_NM / C.RECON_FIBRIL_THICKNESS_NM, 'suffix': '_lyo', 'd': (0.1, 5, 0.05, C.LYO_STRAND_THICKNESS_NM / 1000), 'link': (0, 60, 0.5, 0.0), 'min': (0, 300, 1, C.LYO_LENGTH_RANGE_NM[0] / 1000), 'max': (10, 400, 5, C.LYO_LENGTH_RANGE_NM[1] / 1000)}}` → `{'CPT (nm)': {'unit': 'nm', 'u': 1.0, 'k': 1.0, 'suffix': '', 'd': [4, 20, 0.5, 9.0], 'link': [0, 120, 1, 0.0], 'min': [0, 400, 5, 0.0], 'max': [50, 1000, 10, 800.0]}, 'Lyo (µm)': {'unit': 'µm', 'u': 1000.0, 'k': 111.11111111111111, 'suffix': '_lyo', 'd': [0.1, 5, 0.05, 1.0], 'link': [0, 60, 0.5, 0.0], 'min': [0, 300, 1, 12.0], 'max': [10, 400, 5, 300.0]}}`
- `LABELS = {'d': 'Faserdicke d', 'link': 'Verbindungsabstand', 'min': 'Mindestlänge Fibrille', 'max': 'Höchstlänge Fibrille'}` → `{'d': 'Faserdicke d', 'link': 'Verbindungsabstand', 'min': 'Mindestlänge Fibrille', 'max': 'Höchstlänge Fibrille'}`

### Interne Skriptabhängigkeiten

Keine explizite Skriptkante erkannt; Daten-/Bibliotheksabhängigkeiten sind davon unabhängig.

### Ein-/Ausgaben und Formate

Quellzeilen und konkrete Ausdrücke; Pfadkontext siehe obige Bindungen. Serialisierung im Speicher im JSON gesondert erfasst.

- Zeile 296, `App.open_result`, `read_candidate`: `(p / 'summary.json').read_text(encoding='utf-8')`; Format .json
- Zeile 307, `App.open_result`, `read_candidate`: `prof.read_text(encoding='utf-8')`
- Zeile 318, `App.load_rec`, `read_candidate`: `IA.Recon.load(folder)`
- Zeile 530, `App.save`, `create_directory`: `d.mkdir(parents=True, exist_ok=True)`
- Zeile 535, `App.save`, `write_candidate`: `pd.DataFrame(rows).to_csv(d / f'pore_runs_{stamp}.csv', sep=';', index=False)`; Format .csv
- Zeile 536, `App.save`, `write_candidate`: `(d / f'pore_runs_{stamp}.json').write_text(json.dumps({'image': self.name, 'profile': self.v_prof.get(), 'runs': self.runs}, indent=1, default=float), encoding='utf-8')`; Format .json
- Zeile 539, `App.save`, `write_candidate`: `self.fig[key].savefig(d / f'{key}_{stamp}.png', dpi=200)`; Format .png

Datei-/Formatsignale im gesamten Skript (einschließlich lokal gebundener Pfade und delegierter Ausgabeziele; auch Docstring-Hinweise, daher Kandidaten):

- Zeile 1: ` Interactive tool for one SEM image (user, 2026-10-26): open an image and reconstruct it in 3D (the method of sem_rod_batch.py, cached), or open a finished reconstruction; then with sliders fibril thickness, fibril le...`; .csv
- Zeile 289: `Ordner einer Rekonstruktion (mit summary.json und cache/)`; .json
- Zeile 294: `summary.json oder cache/refit.pkl fehlt.`; .json, .pkl
- Zeile 306: `profile.json`; .json
- Zeile 535: `.csv`; .csv
- Zeile 195: `summary.json`; .json
- Zeile 239: `*.tif *.tiff`; .tif, .tiff
- Zeile 296: `summary.json`; .json
- Zeile 536: `.json`; .json
- Zeile 539: `.png`; .png
- Zeile 293: `summary.json`; .json
- Zeile 293: `refit.pkl`; .pkl
- Zeile 302: `*.tif *.tiff`; .tif, .tiff

### Importseiteneffekte / globaler Kontext

- Zeile 36: `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`

## scripts/reconstruction/sem_joint_bse_se.py

Joint BSE + SE depth reconstruction (user, 2026-10-15): the T1 (BSE) and T2 (SE) images of the same scan share the
depth of every fibril (hydrosim/recon/joint.py). Starts from the BSE-only reconstruction of the batch (centre lines,
kept rods, knots, widths, renderer); SE renderer, background and noise model are new; q = SE / BSE visible-depth ratio
is fitted. Compared: depths (joint vs BSE only), width-depth coupling, how well the SE image is explained by the
BSE-only depths vs the joint depths, and the depth scale from the X crossings (same rule as the pipeline).
All pairs of RECON_JOINT_PAIRS (and RECON_JOINT_PAIRS_SWAPPED, roles swapped) on the central RECON_JOINT_CROP of the images (user, 2026-10-15: subset to save time;
the first whole-image fit of 013/014 is in RECON_JOINT_OUT/<pair> without the _crop suffix).
Output RECON_JOINT_OUT/<pair>_crop. Runs from the file; measured images are only read.

### Einstieg und Varianten

[scripts/reconstruction/sem_joint_bse_se.py:189](../../scripts/reconstruction/sem_joint_bse_se.py)

~~~python
if __name__ == '__main__':
    main()
~~~

### Funktionen und Klassen

- `find_raw(name)` — Zeile 38
- `depth_scale(rods, knots, z_lines, D_fit)` — Zeile 45
- `crop_window(shape, crop)` — Zeile 58
- `crop_rods(rods, ref, window, shape)` — Zeile 66
- `run_pair(bse, se, crop=None, swapped=False)` — Zeile 91
- `main()` — Zeile 179

### Eingabeparameter / Konfiguration

Direkte Verweise auf hydrosim.config; kein vollständiger transitiver Defaultvertrag:

- `RECON_BATCH_IN` = `E:\Daten Promotion Sicherung\SEM Hydrogel\CPT` — `run_pair`
- `RECON_BATCH_OUT` = `E:\Daten Promotion Sicherung\SEM Hydrogel\CPT\Rekonstruktion_Batch` — `run_pair`
- `RECON_FIBRIL_THICKNESS_NM` = `9.0` — `depth_scale`
- `RECON_FULL_ENTRY_NM` = `22.0` — `crop_rods`, `run_pair`
- `RECON_FULL_LAW` = `lin` — `run_pair`
- `RECON_FULL_SYS_SD_NM` = `1.5` — `depth_scale`
- `RECON_FULL_TEST_ITER` = `500` — `run_pair`
- `RECON_JOINT_CROP` = `[512, 768]` — `main`
- `RECON_JOINT_MIN_NM` = `5.0` — `crop_rods`
- `RECON_JOINT_OUT` = `E:\Daten Promotion Sicherung\SEM Hydrogel\CPT\Rekonstruktion_BSE_SE` — `main`, `run_pair`
- `RECON_JOINT_PAIRS` = `[['20mg_50nm_500kx_013', '20mg_50nm_500kx_014'], ['20mg_50nm_500kx_009', '20mg_50nm_500kx_010'], ['20mg_50nm_350kx_007', '20mg_50nm_350kx_008'], ['20mg_50nm_350kx_011', '20mg_50nm_350kx_012'], ['20mg_100nm_80kx_007', '20mg_100nm_80kx_008'], ['20mg_100nm_80kx_011', '20mg_100nm_80kx_012'], ['20mg_350nm_80kx_005', '20mg_350nm_80kx_006']]` — `main`
- `RECON_JOINT_PAIRS_SWAPPED` = `[['20mg_100nm_80kx_004', '20mg_100nm_80kx_003'], ['20mg_100nm_80kx_006', '20mg_100nm_80kx_005'], ['20mg_50nm_80kx_016', '20mg_50nm_80kx_015']]` — `main`
- `RECON_PIXEL_NM` = `0.539583` — `crop_rods`, `run_pair`
- `SEM_DATA_ROOT` = `E:\Daten Promotion Sicherung\SEM Hydrogel\CPT` — `find_raw`

Globale Pfad-/Dateibindungen und Defaults:


### Interne Skriptabhängigkeiten

Keine explizite Skriptkante erkannt; Daten-/Bibliotheksabhängigkeiten sind davon unabhängig.

### Ein-/Ausgaben und Formate

Quellzeilen und konkrete Ausdrücke; Pfadkontext siehe obige Bindungen. Serialisierung im Speicher im JSON gesondert erfasst.

- Zeile 39, `find_raw`, `filesystem_enumeration`: `glob.glob(str(C.SEM_DATA_ROOT / '**' / f'{name}.tif'), recursive=True)`; Format .tif
- Zeile 99, `run_pair`, `create_directory`: `out.mkdir(parents=True, exist_ok=True)`
- Zeile 102, `run_pair`, `read_candidate`: `tifffile.imread(find_raw(se))`
- Zeile 107, `run_pair`, `read_candidate`: `pickle.load(open(bdir / 'centrelines.pkl', 'rb'))`; Format .pkl
- Zeile 107, `run_pair`, `read`: `open(bdir / 'centrelines.pkl', 'rb')`; Format .pkl
- Zeile 108, `run_pair`, `read_candidate`: `pickle.load(open(bdir / 'calibration.pkl', 'rb'))`; Format .pkl
- Zeile 108, `run_pair`, `read`: `open(bdir / 'calibration.pkl', 'rb')`; Format .pkl
- Zeile 109, `run_pair`, `read_candidate`: `pickle.load(open(bdir / 'refit.pkl', 'rb'))`; Format .pkl
- Zeile 109, `run_pair`, `read`: `open(bdir / 'refit.pkl', 'rb')`; Format .pkl
- Zeile 110, `run_pair`, `read_candidate`: `pickle.load(open(bdir / 'noise.pkl', 'rb'))`; Format .pkl
- Zeile 110, `run_pair`, `read`: `open(bdir / 'noise.pkl', 'rb')`; Format .pkl
- Zeile 168, `run_pair`, `write_candidate`: `(out / 'joint_summary.json').write_text(json.dumps(res, indent=1, default=float), encoding='utf-8')`; Format .json
- Zeile 169, `run_pair`, `write_candidate`: `pickle.dump({'knots_joint': kj, 'eta_joint': eta_j, 'knots_bse': knots_np, 'eta_bse': eta_np, 'z_mean_bse': zb_m, 'z_mean_joint': zj_m, 'sim_bse': sim_b.cpu().numpy().astype(np.float32), 'sim_se': sim_s.cpu().numpy().astype(np.float32), 'scale_bse': sb, 'scale_joint': sj, 'crop': window, 'lines_px': [r.line_px for r in rods2]}, open(out / 'joint_result.pkl', 'wb'))`; Format .pkl
- Zeile 172, `run_pair`, `write`: `open(out / 'joint_result.pkl', 'wb')`; Format .pkl

Datei-/Formatsignale im gesamten Skript (einschließlich lokal gebundener Pfade und delegierter Ausgabeziele; auch Docstring-Hinweise, daher Kandidaten):

- Zeile 101: `.tif`; .tif
- Zeile 107: `centrelines.pkl`; .pkl
- Zeile 109: `refit.pkl`; .pkl
- Zeile 110: `noise.pkl`; .pkl
- Zeile 168: `joint_summary.json`; .json
- Zeile 172: `joint_result.pkl`; .pkl
- Zeile 39: `.tif`; .tif
- Zeile 108: `calibration.pkl`; .pkl
- Zeile 182: `joint_summary.json`; .json

### Importseiteneffekte / globaler Kontext

- Zeile 29: `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- Zeile 34: `sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)`
- Zeile 35: `warnings.filterwarnings('ignore')`

## scripts/reconstruction/sem_rod_batch.py

Rod reconstruction on all CPT evaluation images (task docs/task_sem_rod_batch.md).

Runs from the file, no console arguments. Input RECON_BATCH_IN (read-only, TIFF files of the top
folder; the PNG and the folder "obsolete" are not used), output RECON_BATCH_OUT/<image>/ plus
summary.csv, summary.json and report.md in RECON_BATCH_OUT. Each image runs in its own process
(recon/pipeline.py, pixel parameters from nm); finished images are cached and skipped.

### Einstieg und Varianten

[scripts/reconstruction/sem_rod_batch.py:81](../../scripts/reconstruction/sem_rod_batch.py)

~~~python
if __name__ == '__main__':
    main()
~~~

### Funktionen und Klassen

- `log(msg)` — Zeile 30
- `_worker(path)` — Zeile 38
- `wlog(m)` — Zeile 44, in `_worker`
- `main()` — Zeile 54

### Eingabeparameter / Konfiguration

Direkte Verweise auf hydrosim.config; kein vollständiger transitiver Defaultvertrag:

- `RECON_BATCH_IN` = `E:\Daten Promotion Sicherung\SEM Hydrogel\CPT` — `main`
- `RECON_BATCH_OUT` = `E:\Daten Promotion Sicherung\SEM Hydrogel\CPT\Rekonstruktion_Batch` — `_worker`, `log`, `main`

Globale Pfad-/Dateibindungen und Defaults:

- `LOG = []` → `[]`

### Interne Skriptabhängigkeiten

Keine explizite Skriptkante erkannt; Daten-/Bibliotheksabhängigkeiten sind davon unabhängig.

### Ein-/Ausgaben und Formate

Quellzeilen und konkrete Ausdrücke; Pfadkontext siehe obige Bindungen. Serialisierung im Speicher im JSON gesondert erfasst.

- Zeile 34, `log`, `create_directory`: `C.RECON_BATCH_OUT.mkdir(parents=True, exist_ok=True)`
- Zeile 35, `log`, `write_candidate`: `(C.RECON_BATCH_OUT / 'run_log.txt').write_text('\n'.join(LOG) + '\n', encoding='utf-8')`; Format .txt
- Zeile 56, `main`, `filesystem_enumeration`: `C.RECON_BATCH_IN.glob('*.tif')`; Format .tif
- Zeile 75, `main`, `write_candidate`: `(C.RECON_BATCH_OUT / 'summary.json').write_text(json.dumps(results, indent=1, default=float), encoding='utf-8')`; Format .json

Datei-/Formatsignale im gesamten Skript (einschließlich lokal gebundener Pfade und delegierter Ausgabeziele; auch Docstring-Hinweise, daher Kandidaten):

- Zeile 1: ` Rod reconstruction on all CPT evaluation images (task docs/task_sem_rod_batch.md).  Runs from the file, no console arguments. Input RECON_BATCH_IN (read-only, TIFF files of the top folder; the PNG and the folder "obs...`; .csv, .json, .md
- Zeile 35: `run_log.txt`; .txt
- Zeile 56: `*.tif`; .tif
- Zeile 75: `summary.json`; .json

### Importseiteneffekte / globaler Kontext

- Zeile 23: `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`

## scripts/reconstruction/sem_rod_calibration_iter1.py

SEM rod renderer, iteration 1: calibration of the imaging model on segmented crops.
Task: docs/task_sem_rod_renderer_iteration1.md, decisions of the user in PLAN.md (A.1).

Runs from the file, no console arguments. All output goes to RECON_ITER1_OUT (never into the
repository); the input crops and the original image are only read. Every stage is cached
in RECON_ITER1_OUT/cache, delete a cache file to recompute that stage (first run 2026-10-12: RECON_OUT).

Stages
  1  data: crops 1-3 (training, all rods incl. border pieces), crop 4 (test), noise model
  2  shape comparison: cylinder cross-section (beta fixed, lam free) vs Gaussian stroke
  3  leave-one-crop-out cross-validation of the brightness laws "exp" and "lin"
  4  final calibration on crops 1-3 with the better law
  5  uncertainties: Laplace (Hessian), profile likelihoods (renderer, rod depths, depth scale)
  6  crop 4 with the renderer fixed: 4a (2 selected rods, rest masked), 4b (all rods)
  7  steric check of the depth scale at crossings
  8  figures, JSON per crop, report.md (recon/report.py), copy of the code

### Einstieg und Varianten

[scripts/reconstruction/sem_rod_calibration_iter1.py:311](../../scripts/reconstruction/sem_rod_calibration_iter1.py)

~~~python
if __name__ == '__main__':
    main()
~~~

### Funktionen und Klassen

- `log(msg)` — Zeile 50
- `done(msg)` — Zeile 57
- `cached(name, fn)` — Zeile 61
- `state(fit)` — Zeile 75
- `rebuild(st, cts)` — Zeile 81
- `crossings(fit)` — Zeile 87
- `main()` — Zeile 109
- `shape_comparison()` — Zeile 131, in `main`
- `run_cv(law=law)` — Zeile 161, in `main`
- `final()` — Zeile 181, in `main`
- `uncertainties()` — Zeile 192, in `main`
- `shift_check()` — Zeile 221, in `main`
- `crop4_stage(ct)` — Zeile 244, in `main`
- `profile_scale(fit, law, scale_tau=False)` — Zeile 282

### Eingabeparameter / Konfiguration

Direkte Verweise auf hydrosim.config; kein vollständiger transitiver Defaultvertrag:

- `RECON_ITER1_OUT` = `E:\Daten Promotion Sicherung\SEM Hydrogel\CPT\Rekonstruktion_Iteration1_Seg2` — `<module>`
- `RECON_LAMBDA_NM` = `RECON_FIT_DEPTH_NM / np.log(10.0)` — `main.shape_comparison`
- `RECON_ORDER_TAU_NM` = `1.0` — `profile_scale`
- `RECON_PIXEL_NM` = `0.539583` — `crossings`
- `RECON_PROFILE_LIK_POINTS` = `9` — `main.uncertainties`
- `RECON_START` = `{'sigma0': 3.0, 'k': 0.05, 'r': 6.25, 'beta': 0.5}` — `main.shape_comparison`
- `RECON_STERIC_DIAMETER_NM` = `12.5` — `main`
- `RECON_TEST_CROP` = `4` — `main`
- `RECON_TRAIN_CROPS` = `[1, 2, 3]` — `main.shape_comparison`, `main`
- `__file__` = `dynamisch / nicht aufgelöst` — `main`

Globale Pfad-/Dateibindungen und Defaults:

- `OUT = C.RECON_ITER1_OUT` → `E:\Daten Promotion Sicherung\SEM Hydrogel\CPT\Rekonstruktion_Iteration1_Seg2`
- `CACHE = OUT / 'cache'` → `E:\Daten Promotion Sicherung\SEM Hydrogel\CPT\Rekonstruktion_Iteration1_Seg2\cache`
- `LAWS = ('exp', 'lin')` → `['exp', 'lin']`
- `LOG = []` → `[]`

### Interne Skriptabhängigkeiten

Keine explizite Skriptkante erkannt; Daten-/Bibliotheksabhängigkeiten sind davon unabhängig.

### Ein-/Ausgaben und Formate

Quellzeilen und konkrete Ausdrücke; Pfadkontext siehe obige Bindungen. Serialisierung im Speicher im JSON gesondert erfasst.

- Zeile 54, `log`, `write_candidate`: `(OUT / 'run_log.txt').write_text('\n'.join(LOG) + '\n', encoding='utf-8')`; Format .txt
- Zeile 64, `cached`, `read`: `open(path, 'rb')`
- Zeile 65, `cached`, `read_candidate`: `pickle.load(fh)`
- Zeile 68, `cached`, `write`: `open(path, 'wb')`
- Zeile 69, `cached`, `write_candidate`: `pickle.dump(res, fh)`
- Zeile 110, `main`, `create_directory`: `OUT.mkdir(parents=True, exist_ok=True)`
- Zeile 111, `main`, `create_directory`: `CACHE.mkdir(exist_ok=True)`
- Zeile 271, `main`, `create_directory`: `code.mkdir(exist_ok=True)`
- Zeile 277, `main`, `write_candidate`: `shutil.copy2(src, dst)`
- Zeile 278, `main`, `write_candidate`: `shutil.copy2(Path(C.__file__), code / 'config.py')`

Datei-/Formatsignale im gesamten Skript (einschließlich lokal gebundener Pfade und delegierter Ausgabeziele; auch Docstring-Hinweise, daher Kandidaten):

- Zeile 1: ` SEM rod renderer, iteration 1: calibration of the imaging model on segmented crops. Task: docs/task_sem_rod_renderer_iteration1.md, decisions of the user in PLAN.md (A.1).  Runs from the file, no console arguments. A...`; .md
- Zeile 62: `.pkl`; .pkl
- Zeile 279: `Abbildungen, JSON je Ausschnitt, report.md und Code-Kopie in `; .md
- Zeile 54: `run_log.txt`; .txt

### Importseiteneffekte / globaler Kontext

- Zeile 34: `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- Zeile 38: `sys.stdout.reconfigure(encoding='utf-8')`
- Zeile 287, `profile_scale`: `getattr(C, attr)`
- Zeile 294, `profile_scale`: `setattr(C, attr, base * c)`
- Zeile 305, `profile_scale`: `setattr(C, attr, base)`

## scripts/reconstruction/sem_rod_full_image.py

SEM rod renderer on the whole image 20mg_50nm_500kx_013 (task docs/task_sem_rod_full_image.md).

Runs from the file, no console arguments. The renderer of iteration 1 is held fixed (law
RECON_FULL_LAW, A0, sigma0, k from <RECON_OUT>/cache/final_<law>.pkl); free are the depth
profiles z(s) of all automatically found rods and a smooth background field. Output only to
RECON_FULL_OUT, stages cached in RECON_FULL_OUT/cache (delete a file to recompute it).

Stages
  1  centre lines (recon/centerlines.py), comparison with the manual polylines of crops 1-4
  2  sparse image and start values (recon/renderer_sparse.py)
  3  fit of z and background (L-BFGS on the GPU)
  4  uncertainties: block Hessian per rod (reduced chi2), refits for renderer draws
  5  comparison with iteration 1 on the manually segmented rods
  6  figures, rods.json / rods.csv, report.md (recon/report_full.py)

### Einstieg und Varianten

[scripts/reconstruction/sem_rod_full_image.py:189](../../scripts/reconstruction/sem_rod_full_image.py)

~~~python
if __name__ == '__main__':
    main()
~~~

### Funktionen und Klassen

- `log(msg)` — Zeile 50
- `done(msg)` — Zeile 57
- `cached(name, fn)` — Zeile 61
- `iteration1()` — Zeile 74
- `build_rods(lines, shape)` — Zeile 83
- `g_tensor(law, gu)` — Zeile 88
- `main()` — Zeile 92
- `centre_lines()` — Zeile 102, in `main`
- `fit_stage()` — Zeile 127, in `main`
- `unc_stage()` — Zeile 141, in `main`
- `tiled_stage()` — Zeile 159, in `main`

### Eingabeparameter / Konfiguration

Direkte Verweise auf hydrosim.config; kein vollständiger transitiver Defaultvertrag:

- `RECON_CROP_ORIGIN` = `{1: [1138, 224], 2: [1029, 30], 3: [1404, 820], 4: [768, 180]}` — `main.centre_lines`
- `RECON_FULL_ENTRY_NM` = `22.0` — `build_rods`
- `RECON_FULL_GLOBAL_FIT_S` = `1289.0` — `main`
- `RECON_FULL_LAW` = `lin` — `iteration1`
- `RECON_FULL_OUT` = `E:\Daten Promotion Sicherung\SEM Hydrogel\CPT\Rekonstruktion_Gesamtbild` — `<module>`
- `RECON_FULL_POLISH_ITER` = `300` — `main.tiled_stage`
- `RECON_OUT` = `E:\Daten Promotion Sicherung\SEM Hydrogel\CPT\Rekonstruktion_Iteration1` — `iteration1`
- `RECON_PIXEL_NM` = `0.539583` — `build_rods`, `main`

Globale Pfad-/Dateibindungen und Defaults:

- `OUT = C.RECON_FULL_OUT` → `E:\Daten Promotion Sicherung\SEM Hydrogel\CPT\Rekonstruktion_Gesamtbild`
- `CACHE = OUT / 'cache'` → `E:\Daten Promotion Sicherung\SEM Hydrogel\CPT\Rekonstruktion_Gesamtbild\cache`
- `LOG = []` → `[]`
- `N_DRAWS = 8` → `8`

### Interne Skriptabhängigkeiten

Keine explizite Skriptkante erkannt; Daten-/Bibliotheksabhängigkeiten sind davon unabhängig.

### Ein-/Ausgaben und Formate

Quellzeilen und konkrete Ausdrücke; Pfadkontext siehe obige Bindungen. Serialisierung im Speicher im JSON gesondert erfasst.

- Zeile 54, `log`, `write_candidate`: `(OUT / 'run_log.txt').write_text('\n'.join(LOG) + '\n', encoding='utf-8')`; Format .txt
- Zeile 64, `cached`, `read`: `open(path, 'rb')`
- Zeile 65, `cached`, `read_candidate`: `pickle.load(fh)`
- Zeile 68, `cached`, `write`: `open(path, 'wb')`
- Zeile 69, `cached`, `write_candidate`: `pickle.dump(res, fh)`
- Zeile 76, `iteration1`, `read_candidate`: `pickle.load(open(C.RECON_OUT / 'cache' / f'{n}.pkl', 'rb'))`; Format .pkl
- Zeile 76, `iteration1`, `read`: `open(C.RECON_OUT / 'cache' / f'{n}.pkl', 'rb')`; Format .pkl
- Zeile 78, `iteration1`, `read_candidate`: `load(f'final_{law}')`
- Zeile 79, `iteration1`, `read_candidate`: `load(f'uncertainty_{law}')`
- Zeile 80, `iteration1`, `read_candidate`: `load('noise')`
- Zeile 93, `main`, `create_directory`: `OUT.mkdir(parents=True, exist_ok=True)`
- Zeile 94, `main`, `create_directory`: `CACHE.mkdir(exist_ok=True)`

Datei-/Formatsignale im gesamten Skript (einschließlich lokal gebundener Pfade und delegierter Ausgabeziele; auch Docstring-Hinweise, daher Kandidaten):

- Zeile 1: ` SEM rod renderer on the whole image 20mg_50nm_500kx_013 (task docs/task_sem_rod_full_image.md).  Runs from the file, no console arguments. The renderer of iteration 1 is held fixed (law RECON_FULL_LAW, A0, sigma0, k ...`; .csv, .json, .md, .pkl
- Zeile 62: `.pkl`; .pkl
- Zeile 186: `Abbildungen, rods.json/csv, report.md in `; .json, .md
- Zeile 54: `run_log.txt`; .txt
- Zeile 76: `.pkl`; .pkl

### Importseiteneffekte / globaler Kontext

- Zeile 31: `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- Zeile 35: `sys.stdout.reconfigure(encoding='utf-8')`

## scripts/reconstruction/sem_rod_full_recalibration.py

Whole image, step 2: renderer recalibrated on the whole image, model corrections, depth scale and
fibril thickness from the data, fibrils and persistence length.
Task and user answers: docs/task_sem_rod_full_image.md (answers of 2026-10-12).

Runs from the file, no console arguments. Starts from the cached results of
scripts/reconstruction/sem_rod_full_image.py (centre lines, fit with the renderer of iteration 1). Output only to
RECON_FULL_OUT / RECON_FULL_RECAL_DIR, stages cached there.

Stages
  1  prune: rods below the visible depth or not brighter than their background are dropped
  2  checkerboard cross-validation over the 24 tiles: renderer (A0, sigma0, k) + widths + z fitted on
     one colour, only widths + z on the other; test score vs the renderer of iteration 1
  3  final calibration on the whole image (renderer, per-rod widths, z, background, visibility limit),
     prune again, refit
  4  uncertainties: block Hessian per rod, refits with the two cross-validation renderers
  5  fibril thickness from the per-rod widths; depth scale D from the X crossings (scale.py)
  6  fibrils (fibrils.py) and persistence length in the estimated scale
  7  figures, JSON, report (recon/report_recal.py)

### Einstieg und Varianten

[scripts/reconstruction/sem_rod_full_recalibration.py:285](../../scripts/reconstruction/sem_rod_full_recalibration.py)

~~~python
if __name__ == '__main__':
    main()
~~~

### Funktionen und Klassen

- `log(msg)` — Zeile 53
- `done(msg)` — Zeile 60
- `cached(name, fn)` — Zeile 64
- `free_gpu()` — Zeile 77
- `tile_colour(shape)` — Zeile 83
- `rod_colour(rods, shape)` — Zeile 89
- `mean_z(rods, knots)` — Zeile 94
- `prune(rods, knots, bg_field, g_nat, noise, spec)` — Zeile 98
- `main()` — Zeile 112
- `prune0()` — Zeile 125, in `main`
- `make_fit(free, core, gu, fit_globals, knots, bg, eta=None)` — Zeile 142, in `main`
- `cv_stage(train=train, test=test)` — Zeile 154, in `main`
- `final_stage()` — Zeile 178, in `main`
- `refit_stage()` — Zeile 192, in `main`
- `unc_stage()` — Zeile 209, in `main`
- `scale_stage()` — Zeile 240, in `main`
- `fib_stage()` — Zeile 257, in `main`

### Eingabeparameter / Konfiguration

Direkte Verweise auf hydrosim.config; kein vollständiger transitiver Defaultvertrag:

- `FIBRIL_DIAMETER_MEAN_NM` = `12.5` — `main.scale_stage`
- `RECON_FIBRIL_THICKNESS_NM` = `9.0` — `main.scale_stage`, `main`
- `RECON_FULL_OUT` = `E:\Daten Promotion Sicherung\SEM Hydrogel\CPT\Rekonstruktion_Gesamtbild` — `<module>`, `main`
- `RECON_FULL_PRUNE_SD` = `1.0` — `prune`
- `RECON_FULL_RECAL_DIR` = `recalibration` — `<module>`
- `RECON_FULL_RECAL_ITER` = `1000` — `main.cv_stage`, `main.final_stage`
- `RECON_FULL_SYS_SD_NM` = `1.5` — `main.scale_stage`
- `RECON_FULL_TEST_ITER` = `500` — `main.cv_stage`, `main.refit_stage`, `main.unc_stage`
- `RECON_FULL_TILE_PX` = `256` — `rod_colour`, `tile_colour`
- `RECON_FULL_VIS_MARGIN_NM` = `2.0` — `prune`
- `RECON_PIXEL_NM` = `0.539583` — `main.fib_stage`

Globale Pfad-/Dateibindungen und Defaults:

- `OUT = C.RECON_FULL_OUT / C.RECON_FULL_RECAL_DIR` → `E:\Daten Promotion Sicherung\SEM Hydrogel\CPT\Rekonstruktion_Gesamtbild\recalibration`
- `CACHE = OUT / 'cache'` → `E:\Daten Promotion Sicherung\SEM Hydrogel\CPT\Rekonstruktion_Gesamtbild\recalibration\cache`
- `LOG = []` → `[]`

### Interne Skriptabhängigkeiten

- [scripts/reconstruction/sem_rod_full_image.py](../../scripts/reconstruction/sem_rod_full_image.py) — direct_call_candidate: scripts.reconstruction.sem_rod_full_image.build_rods, direct_call_candidate: scripts.reconstruction.sem_rod_full_image.iteration1, import_candidate: scripts.reconstruction.sem_rod_full_image

### Ein-/Ausgaben und Formate

Quellzeilen und konkrete Ausdrücke; Pfadkontext siehe obige Bindungen. Serialisierung im Speicher im JSON gesondert erfasst.

- Zeile 57, `log`, `write_candidate`: `(OUT / 'run_log.txt').write_text('\n'.join(LOG) + '\n', encoding='utf-8')`; Format .txt
- Zeile 67, `cached`, `read`: `open(path, 'rb')`
- Zeile 68, `cached`, `read_candidate`: `pickle.load(fh)`
- Zeile 71, `cached`, `write`: `open(path, 'wb')`
- Zeile 72, `cached`, `write_candidate`: `pickle.dump(res, fh)`
- Zeile 113, `main`, `create_directory`: `OUT.mkdir(parents=True, exist_ok=True)`
- Zeile 114, `main`, `create_directory`: `CACHE.mkdir(exist_ok=True)`
- Zeile 120, `main`, `read_candidate`: `pickle.load(open(base_cache / 'centrelines.pkl', 'rb'))`; Format .pkl
- Zeile 120, `main`, `read`: `open(base_cache / 'centrelines.pkl', 'rb')`; Format .pkl
- Zeile 121, `main`, `read_candidate`: `pickle.load(open(base_cache / f'fit_{law}.pkl', 'rb'))`; Format .pkl
- Zeile 121, `main`, `read`: `open(base_cache / f'fit_{law}.pkl', 'rb')`; Format .pkl

Datei-/Formatsignale im gesamten Skript (einschließlich lokal gebundener Pfade und delegierter Ausgabeziele; auch Docstring-Hinweise, daher Kandidaten):

- Zeile 1: ` Whole image, step 2: renderer recalibrated on the whole image, model corrections, depth scale and fibril thickness from the data, fibrils and persistence length. Task and user answers: docs/task_sem_rod_full_image.md...`; .md
- Zeile 65: `.pkl`; .pkl
- Zeile 282: `Abbildungen, JSON, report.md in `; .md
- Zeile 57: `run_log.txt`; .txt
- Zeile 120: `centrelines.pkl`; .pkl
- Zeile 121: `.pkl`; .pkl

### Importseiteneffekte / globaler Kontext

- Zeile 36: `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- Zeile 37: `sys.path.insert(0, str(Path(__file__).resolve().parent))`
- Zeile 41: `sys.stdout.reconfigure(encoding='utf-8')`

## scripts/validation/detection_vs_manual.py

Automatic centre lines against the user's hand-drawn polylines (user, 2026-11-11: "wie läuft der Test nun auf dem neuen Bild?
Wieviele Fasern werden gefunden").

For every crop <image>[-n].tif in MANUAL_TEST_DIRS (ImageJ overlay polylines, read-only): the original <image>.tif in SEM_DATA_ROOT,
the crop position in it (template matching, then the share of identical pixels), the automatic centre lines of the whole image
(recon/centerlines.extract with the pixel parameters of the batch, recon/pipeline.set_pixel_size) and, where the image has a batch
reconstruction, also the rods kept after the depth fit (calibration.pkl 'keep'; images without one are reconstructed here the same way, OUTPUT_ROOT/detection_test/recon). Inside the crop:
  hand fibrils (number, length), automatic lines touching the crop,
  recall = share of the hand-drawn length closer than DETECT_TOL_NM to an automatic line, found fibrils = hand fibrils with at
  least DETECT_FOUND_SHARE of their length covered, precision = share of the automatic length inside the crop closer than
  DETECT_TOL_NM to a hand line (meaningful only if every visible fibril of the crop is drawn), mean distance of the covered part.
Output OUTPUT_ROOT/detection_test/: detection.json, one overlay PNG per crop (hand magenta, automatic cyan, kept after the fit: solid).

### Einstieg und Varianten

[scripts/validation/detection_vs_manual.py:186](../../scripts/validation/detection_vs_manual.py)

~~~python
if __name__ == '__main__':
    main()
~~~

### Funktionen und Klassen

- `crops()` — Zeile 38
- `locate(crop, image)` — Zeile 44
- `auto_lines(name, image, meta)` — Zeile 52
- `clip_to(xy, x0, y0, w, h)` — Zeile 81
- `evaluate(hand, auto, keep, win, px)` — Zeile 89
- `figure(img, hand, A, touch, keep, win, px, title, path)` — Zeile 126
- `main()` — Zeile 151

### Eingabeparameter / Konfiguration

Direkte Verweise auf hydrosim.config; kein vollständiger transitiver Defaultvertrag:

- `DETECT_FOUND_SHARE` = `0.5` — `evaluate`, `main`
- `DETECT_TOL_NM` = `4.5` — `evaluate`, `main`
- `MANUAL_TEST_DIRS` = `[WindowsPath('E:/Daten Promotion Sicherung/SEM Hydrogel/CPT/Ausschnitte_Segmentiert'), WindowsPath('E:/Daten Promotion Sicherung/SEM Hydrogel/CPT/erster Test')]` — `crops`
- `OUTPUT_ROOT` = `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation` — `<module>`
- `RECON_BATCH_OUT` = `E:\Daten Promotion Sicherung\SEM Hydrogel\CPT\Rekonstruktion_Batch` — `auto_lines`
- `SEM_DATA_ROOT` = `E:\Daten Promotion Sicherung\SEM Hydrogel\CPT` — `auto_lines`, `main`

Globale Pfad-/Dateibindungen und Defaults:

- `OUT = C.OUTPUT_ROOT / 'detection_test'` → `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation\detection_test`
- `RUN_PIPELINE = True` → `True`

### Interne Skriptabhängigkeiten

Keine explizite Skriptkante erkannt; Daten-/Bibliotheksabhängigkeiten sind davon unabhängig.

### Ein-/Ausgaben und Formate

Quellzeilen und konkrete Ausdrücke; Pfadkontext siehe obige Bindungen. Serialisierung im Speicher im JSON gesondert erfasst.

- Zeile 40, `crops`, `filesystem_enumeration`: `Path(d).glob('*.tif')`; Format .tif
- Zeile 60, `auto_lines`, `read_candidate`: `pickle.load(open(bd / 'centrelines.pkl', 'rb'))`; Format .pkl
- Zeile 60, `auto_lines`, `read`: `open(bd / 'centrelines.pkl', 'rb')`; Format .pkl
- Zeile 61, `auto_lines`, `read_candidate`: `pickle.load(open(bd / 'calibration.pkl', 'rb'))`; Format .pkl
- Zeile 61, `auto_lines`, `read`: `open(bd / 'calibration.pkl', 'rb')`; Format .pkl
- Zeile 67, `auto_lines`, `read_candidate`: `pickle.load(open(rd / 'cache' / 'centrelines.pkl', 'rb'))`; Format .pkl
- Zeile 67, `auto_lines`, `read`: `open(rd / 'cache' / 'centrelines.pkl', 'rb')`; Format .pkl
- Zeile 68, `auto_lines`, `read_candidate`: `pickle.load(open(rd / 'cache' / 'calibration.pkl', 'rb'))`; Format .pkl
- Zeile 68, `auto_lines`, `read`: `open(rd / 'cache' / 'calibration.pkl', 'rb')`; Format .pkl
- Zeile 72, `auto_lines`, `read_candidate`: `pickle.load(open(cache, 'rb'))`
- Zeile 72, `auto_lines`, `read`: `open(cache, 'rb')`
- Zeile 76, `auto_lines`, `create_directory`: `cache.parent.mkdir(parents=True, exist_ok=True)`
- Zeile 77, `auto_lines`, `write_candidate`: `pickle.dump(cl, open(cache, 'wb'))`
- Zeile 77, `auto_lines`, `write`: `open(cache, 'wb')`
- Zeile 147, `figure`, `write_candidate`: `fig.savefig(path, dpi=300)`
- Zeile 154, `main`, `create_directory`: `OUT.mkdir(parents=True, exist_ok=True)`
- Zeile 164, `main`, `read_candidate`: `tifffile.imread(path)`
- Zeile 181, `main`, `write_candidate`: `(OUT / 'detection.json').write_text(json.dumps({'tol_nm': C.DETECT_TOL_NM, 'found_share': C.DETECT_FOUND_SHARE, 'total': tot, 'crops': rows}, indent=1, default=float), encoding='utf-8')`; Format .json

Datei-/Formatsignale im gesamten Skript (einschließlich lokal gebundener Pfade und delegierter Ausgabeziele; auch Docstring-Hinweise, daher Kandidaten):

- Zeile 1: ` Automatic centre lines against the user's hand-drawn polylines (user, 2026-11-11: "wie läuft der Test nun auf dem neuen Bild? Wieviele Fasern werden gefunden").  For every crop <image>[-n].tif in MANUAL_TEST_DIRS (Im...`; .json, .pkl, .tif
- Zeile 70: `_centrelines.pkl`; .pkl
- Zeile 40: `*.tif`; .tif
- Zeile 59: `centrelines.pkl`; .pkl
- Zeile 157: `.tif`; .tif
- Zeile 181: `detection.json`; .json
- Zeile 60: `centrelines.pkl`; .pkl
- Zeile 67: `centrelines.pkl`; .pkl
- Zeile 174: `.png`; .png
- Zeile 61: `calibration.pkl`; .pkl
- Zeile 65: `summary.json`; .json
- Zeile 66: `.tif`; .tif
- Zeile 68: `calibration.pkl`; .pkl
- Zeile 61: `calibration.pkl`; .pkl

### Importseiteneffekte / globaler Kontext

- Zeile 29: `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- Zeile 32: `sys.stdout.reconfigure(encoding='utf-8')`

## scripts/validation/dummy_crop.py

Dummy example: the whole reconstruction chain on one small real crop (user, 2026-11-11, DUMMY_CROP = "erster Test"/
20mg_50nm_350kx_012.tif, 168 x 135 px, 0.77 nm/px, 17 hand-drawn fibrils).

The crop (pixels of the original at the matched position) runs through recon/pipeline.run_array - the same function as every batch
image - twice:
  auto   centre lines found automatically (recon/centerlines.extract) on the crop,
  hand   the user's polylines as centre lines (written into the pipeline cache before the run),
  snap   the user's polylines moved onto the ridge centre (recon/centerlines.refine, the sub-pixel step of the automatic lines:
         densified, smoothed, every vertex shifted across the line to the brightness peak, at most RECON_FULL_MAX_SHIFT_PX),
so that the line finding and the renderer / depth fit can be judged separately. The noise model is taken from the whole original
(a crop is too small for it) and written into both caches. The steps are then shown one by one: measured crop, ridge strength and
ridge mask, skeleton, automatic vs hand lines, simulated image, residual, depth along the lines, X crossings with the depth
difference. The depth scale needs >= 20 X crossings (pipeline); with fewer, depths stay in the internal fit frame (D_fit).
Output OUTPUT_ROOT/dummy_crop/: auto/, hand/ (pipeline layout), steps.png, dummy_crop.json.

### Einstieg und Varianten

[scripts/validation/dummy_crop.py:181](../../scripts/validation/dummy_crop.py)

~~~python
if __name__ == '__main__':
    main()
~~~

### Funktionen und Klassen

- `load()` — Zeile 39
- `run_variant(tag, sub, meta, noise_ab, lines=None)` — Zeile 55
- `crossings(tag, sub_shape, meta)` — Zeile 70
- `snap(hand, sub, meta)` — Zeile 85
- `figure(sub, meta, noise, hand, res, path)` — Zeile 97
- `img(ax, a, title, cmap='gray', vmin=lo, vmax=hi)` — Zeile 113, in `figure`
- `main()` — Zeile 153

### Eingabeparameter / Konfiguration

Direkte Verweise auf hydrosim.config; kein vollständiger transitiver Defaultvertrag:

- `DUMMY_CROP` = `E:\Daten Promotion Sicherung\SEM Hydrogel\CPT\erster Test\20mg_50nm_350kx_012.tif` — `load`, `main`, `run_variant`
- `OUTPUT_ROOT` = `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation` — `<module>`
- `RECON_FULL_ENTRY_NM` = `22.0` — `crossings`
- `RECON_FULL_RIDGE_HIGH` = `4.0` — `figure`
- `RECON_FULL_RIDGE_LOW` = `2.0` — `figure`
- `RECON_PIXEL_NM` = `0.539583` — `crossings`
- `SEM_DATA_ROOT` = `E:\Daten Promotion Sicherung\SEM Hydrogel\CPT` — `load`

Globale Pfad-/Dateibindungen und Defaults:

- `OUT = C.OUTPUT_ROOT / 'dummy_crop'` → `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation\dummy_crop`

### Interne Skriptabhängigkeiten

- [scripts/validation/detection_vs_manual.py](../../scripts/validation/detection_vs_manual.py) — direct_call_candidate: scripts.validation.detection_vs_manual.locate, import_candidate: scripts.validation.detection_vs_manual.locate

### Ein-/Ausgaben und Formate

Quellzeilen und konkrete Ausdrücke; Pfadkontext siehe obige Bindungen. Serialisierung im Speicher im JSON gesondert erfasst.

- Zeile 45, `load`, `read_candidate`: `tifffile.imread(C.DUMMY_CROP)`
- Zeile 49, `load`, `write_candidate`: `image[y0:y0 + raw.shape[0], x0:x0 + raw.shape[1]].copy()`
- Zeile 58, `run_variant`, `create_directory`: `(d / 'cache').mkdir(parents=True, exist_ok=True)`
- Zeile 59, `run_variant`, `write_candidate`: `pickle.dump(noise_ab, open(d / 'cache' / 'noise.pkl', 'wb'))`; Format .pkl
- Zeile 59, `run_variant`, `write`: `open(d / 'cache' / 'noise.pkl', 'wb')`; Format .pkl
- Zeile 61, `run_variant`, `write_candidate`: `pickle.dump([np.asarray(v, float) for v in lines], open(d / 'cache' / 'centrelines.pkl', 'wb'))`; Format .pkl
- Zeile 61, `run_variant`, `write`: `open(d / 'cache' / 'centrelines.pkl', 'wb')`; Format .pkl
- Zeile 63, `run_variant`, `read_candidate`: `(d / 'rods.json').read_text(encoding='utf-8')`; Format .json
- Zeile 64, `run_variant`, `read_candidate`: `pickle.load(open(d / 'cache' / 'calibration.pkl', 'rb'))`; Format .pkl
- Zeile 64, `run_variant`, `read`: `open(d / 'cache' / 'calibration.pkl', 'rb')`; Format .pkl
- Zeile 65, `run_variant`, `read_candidate`: `pickle.load(open(d / 'cache' / 'refit.pkl', 'rb'))`; Format .pkl
- Zeile 65, `run_variant`, `read`: `open(d / 'cache' / 'refit.pkl', 'rb')`; Format .pkl
- Zeile 66, `run_variant`, `read_candidate`: `pickle.load(open(d / 'cache' / 'centrelines.pkl', 'rb'))`; Format .pkl
- Zeile 66, `run_variant`, `read`: `open(d / 'cache' / 'centrelines.pkl', 'rb')`; Format .pkl
- Zeile 75, `crossings`, `read_candidate`: `pickle.load(open(d / 'cache' / 'centrelines.pkl', 'rb'))`; Format .pkl
- Zeile 75, `crossings`, `read`: `open(d / 'cache' / 'centrelines.pkl', 'rb')`; Format .pkl
- Zeile 76, `crossings`, `read_candidate`: `pickle.load(open(d / 'cache' / 'calibration.pkl', 'rb'))`; Format .pkl
- Zeile 76, `crossings`, `read`: `open(d / 'cache' / 'calibration.pkl', 'rb')`; Format .pkl
- Zeile 77, `crossings`, `read_candidate`: `pickle.load(open(d / 'cache' / 'refit.pkl', 'rb'))`; Format .pkl
- Zeile 77, `crossings`, `read`: `open(d / 'cache' / 'refit.pkl', 'rb')`; Format .pkl
- Zeile 149, `figure`, `write_candidate`: `fig.savefig(path, dpi=400)`
- Zeile 156, `main`, `create_directory`: `OUT.mkdir(parents=True, exist_ok=True)`
- Zeile 157, `main`, `read_candidate`: `load()`
- Zeile 177, `main`, `write_candidate`: `(OUT / 'dummy_crop.json').write_text(json.dumps(out, indent=1, default=float), encoding='utf-8')`; Format .json

Datei-/Formatsignale im gesamten Skript (einschließlich lokal gebundener Pfade und delegierter Ausgabeziele; auch Docstring-Hinweise, daher Kandidaten):

- Zeile 1: ` Dummy example: the whole reconstruction chain on one small real crop (user, 2026-11-11, DUMMY_CROP = "erster Test"/ 20mg_50nm_350kx_012.tif, 168 x 135 px, 0.77 nm/px, 17 hand-drawn fibrils).  The crop (pixels of the ...`; .json, .png, .tif
- Zeile 176: `steps.png`; .png
- Zeile 44: `.tif`; .tif
- Zeile 59: `noise.pkl`; .pkl
- Zeile 64: `calibration.pkl`; .pkl
- Zeile 65: `refit.pkl`; .pkl
- Zeile 66: `centrelines.pkl`; .pkl
- Zeile 75: `centrelines.pkl`; .pkl
- Zeile 77: `refit.pkl`; .pkl
- Zeile 177: `dummy_crop.json`; .json
- Zeile 61: `centrelines.pkl`; .pkl
- Zeile 76: `calibration.pkl`; .pkl
- Zeile 63: `rods.json`; .json

### Importseiteneffekte / globaler Kontext

- Zeile 31: `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- Zeile 32: `sys.path.insert(0, str(Path(__file__).resolve().parent))`
- Zeile 35: `sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)`

## scripts/validation/position_refinement_test.py

Position of the centre lines (user, 2026-11-11: "before changing the renderer we must improve the position of the rods - make
some improvements"): recon/position.fit_position (one lateral shift per rod, chosen by the fit of additive Gaussian strokes)
applied to the user's hand-drawn polylines and to the automatic centre lines, on every crop <image>[-n].tif of MANUAL_TEST_DIRS
(read-only). CPU only.

Per crop and line set (hand; automatic = cached centre lines of the batch / detection test, pieces inside the crop):
  chi2 per pixel of the stroke fit with the lines as they are and with the fitted shifts (both with their own best width),
  the shift of every rod (nm; rods shorter than POS_FIT_MIN_LENGTH_NM are not moved), the fitted apparent width.
Output OUTPUT_ROOT/position_test/: position.json, one overlay PNG per crop (lines as they are: magenta / cyan, shifted: yellow /
green). The pipeline (centerlines.extract, the depth fit) is not changed by this script.

### Einstieg und Varianten

[scripts/validation/position_refinement_test.py:135](../../scripts/validation/position_refinement_test.py)

~~~python
if __name__ == '__main__':
    main()
~~~

### Funktionen und Klassen

- `cached_centrelines(name)` — Zeile 35
- `clip_pieces(xy, shape, min_pts=8)` — Zeile 45
- `summary(res)` — Zeile 53
- `figure(sub, sets, title, path)` — Zeile 62
- `main()` — Zeile 86

### Eingabeparameter / Konfiguration

Direkte Verweise auf hydrosim.config; kein vollständiger transitiver Defaultvertrag:

- `MANUAL_TEST_DIRS` = `[WindowsPath('E:/Daten Promotion Sicherung/SEM Hydrogel/CPT/Ausschnitte_Segmentiert'), WindowsPath('E:/Daten Promotion Sicherung/SEM Hydrogel/CPT/erster Test')]` — `main`
- `OUTPUT_ROOT` = `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation` — `<module>`, `cached_centrelines`
- `RECON_BATCH_OUT` = `E:\Daten Promotion Sicherung\SEM Hydrogel\CPT\Rekonstruktion_Batch` — `cached_centrelines`
- `SEM_DATA_ROOT` = `E:\Daten Promotion Sicherung\SEM Hydrogel\CPT` — `main`

Globale Pfad-/Dateibindungen und Defaults:

- `OUT = C.OUTPUT_ROOT / 'position_test'` → `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation\position_test`

### Interne Skriptabhängigkeiten

Keine explizite Skriptkante erkannt; Daten-/Bibliotheksabhängigkeiten sind davon unabhängig.

### Ein-/Ausgaben und Formate

Quellzeilen und konkrete Ausdrücke; Pfadkontext siehe obige Bindungen. Serialisierung im Speicher im JSON gesondert erfasst.

- Zeile 41, `cached_centrelines`, `read_candidate`: `pickle.load(open(p, 'rb'))`
- Zeile 41, `cached_centrelines`, `read`: `open(p, 'rb')`
- Zeile 82, `figure`, `write_candidate`: `fig.savefig(path, dpi=300)`
- Zeile 93, `main`, `create_directory`: `OUT.mkdir(parents=True, exist_ok=True)`
- Zeile 97, `main`, `filesystem_enumeration`: `Path(d).glob('*.tif')`; Format .tif
- Zeile 106, `main`, `read_candidate`: `tifffile.imread(path)`
- Zeile 130, `main`, `write_candidate`: `(OUT / 'position.json').write_text(json.dumps({'parameters': {k: getattr(C, k) for k in dir(C) if k.startswith('POS_FIT_')}, 'crops': rows}, indent=1, default=float), encoding='utf-8')`; Format .json

Datei-/Formatsignale im gesamten Skript (einschließlich lokal gebundener Pfade und delegierter Ausgabeziele; auch Docstring-Hinweise, daher Kandidaten):

- Zeile 1: ` Position of the centre lines (user, 2026-11-11: "before changing the renderer we must improve the position of the rods - make some improvements"): recon/position.fit_position (one lateral shift per rod, chosen by the...`; .json, .tif
- Zeile 37: `centrelines.pkl`; .pkl
- Zeile 38: `centrelines.pkl`; .pkl
- Zeile 39: `_centrelines.pkl`; .pkl
- Zeile 97: `*.tif`; .tif
- Zeile 130: `position.json`; .json
- Zeile 128: `.png`; .png
- Zeile 100: `.tif`; .tif

### Importseiteneffekte / globaler Kontext

- Zeile 28: `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- Zeile 31: `sys.stdout.reconfigure(encoding='utf-8')`
- Zeile 130, `main`: `getattr(C, k)`

## scripts/validation/renderer_transfer_test.py

Renderer of iteration 1 on crops of other images (user, 2026-11-11: "Evtl kannst du damit den Renderer Testen und verbessern").

Renderer: final calibration of iteration 1 (law RECON_FULL_LAW) of the run with the corrected segmentation (RECON_ITER1_OUT) and,
for comparison, of the first run (RECON_OUT). Test crops: every crop of MANUAL_TEST_DIRS[1] ("erster Test", other images than 013) with
the user's polylines as rods (geometry as in iteration 1, pixel parameters from nm via recon/pipeline.set_pixel_size), and crop 4 of
013 (the test crop of iteration 1) as reference. Per crop and renderer:
  fixed   renderer fixed (A0, sigma0, k), only depths and background fitted (as the crop-4 test of iteration 1);
  own     renderer calibrated on this crop alone (lower bound of the score for this model);
  shape   A0 of 'own', sigma0 and k of iteration 1, depths and background refitted (does the shape of the renderer transfer when
          only the brightness scale of the image differs?).
Score S as in iteration 1 (~1 for a perfect model). Output OUTPUT_ROOT/detection_test/renderer_transfer.json.

### Einstieg und Varianten

[scripts/validation/renderer_transfer_test.py:101](../../scripts/validation/renderer_transfer_test.py)

~~~python
if __name__ == '__main__':
    main()
~~~

### Funktionen und Klassen

- `test_crop(path, k)` — Zeile 37
- `main()` — Zeile 56

### Eingabeparameter / Konfiguration

Direkte Verweise auf hydrosim.config; kein vollständiger transitiver Defaultvertrag:

- `MANUAL_TEST_DIRS` = `[WindowsPath('E:/Daten Promotion Sicherung/SEM Hydrogel/CPT/Ausschnitte_Segmentiert'), WindowsPath('E:/Daten Promotion Sicherung/SEM Hydrogel/CPT/erster Test')]` — `main`
- `OUTPUT_ROOT` = `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation` — `<module>`
- `RECON_FULL_LAW` = `lin` — `main`
- `RECON_ITER1_OUT` = `E:\Daten Promotion Sicherung\SEM Hydrogel\CPT\Rekonstruktion_Iteration1_Seg2` — `main`
- `RECON_OUT` = `E:\Daten Promotion Sicherung\SEM Hydrogel\CPT\Rekonstruktion_Iteration1` — `main`
- `RECON_PIXEL_NM` = `0.539583` — `main`
- `RECON_TEST_CROP` = `4` — `main`
- `SEM_DATA_ROOT` = `E:\Daten Promotion Sicherung\SEM Hydrogel\CPT` — `test_crop`

Globale Pfad-/Dateibindungen und Defaults:

- `OUT = C.OUTPUT_ROOT / 'detection_test'` → `E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Hydrogel_Simulation\detection_test`
- `ROUNDS_OWN = 3` → `3`

### Interne Skriptabhängigkeiten

- [scripts/validation/detection_vs_manual.py](../../scripts/validation/detection_vs_manual.py) — direct_call_candidate: scripts.validation.detection_vs_manual.locate, import_candidate: scripts.validation.detection_vs_manual.locate

### Ein-/Ausgaben und Formate

Quellzeilen und konkrete Ausdrücke; Pfadkontext siehe obige Bindungen. Serialisierung im Speicher im JSON gesondert erfasst.

- Zeile 47, `test_crop`, `read_candidate`: `tifffile.imread(path)`
- Zeile 65, `main`, `read_candidate`: `pickle.load(open(p, 'rb'))`
- Zeile 65, `main`, `read`: `open(p, 'rb')`
- Zeile 72, `main`, `read_candidate`: `pickle.load(open((C.RECON_ITER1_OUT if (C.RECON_ITER1_OUT / 'cache' / 'noise.pkl').exists() else C.RECON_OUT) / 'cache' / 'noise.pkl', 'rb'))`; Format .pkl
- Zeile 72, `main`, `read`: `open((C.RECON_ITER1_OUT if (C.RECON_ITER1_OUT / 'cache' / 'noise.pkl').exists() else C.RECON_OUT) / 'cache' / 'noise.pkl', 'rb')`; Format .pkl
- Zeile 75, `main`, `filesystem_enumeration`: `Path(C.MANUAL_TEST_DIRS[1]).glob('*.tif')`; Format .tif
- Zeile 96, `main`, `write_candidate`: `(OUT / 'renderer_transfer.json').write_text(json.dumps({'law': law, 'renderers': list(renderers), 'rows': rows}, indent=1, default=float), encoding='utf-8')`; Format .json

Datei-/Formatsignale im gesamten Skript (einschließlich lokal gebundener Pfade und delegierter Ausgabeziele; auch Docstring-Hinweise, daher Kandidaten):

- Zeile 1: ` Renderer of iteration 1 on crops of other images (user, 2026-11-11: "Evtl kannst du damit den Renderer Testen und verbessern").  Renderer: final calibration of iteration 1 (law RECON_FULL_LAW) of the run with the cor...`; .json
- Zeile 45: `.tif`; .tif
- Zeile 63: `.pkl`; .pkl
- Zeile 75: `*.tif`; .tif
- Zeile 96: `renderer_transfer.json`; .json
- Zeile 73: `noise.pkl`; .pkl
- Zeile 72: `noise.pkl`; .pkl

### Importseiteneffekte / globaler Kontext

- Zeile 28: `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- Zeile 29: `sys.path.insert(0, str(Path(__file__).resolve().parent))`
- Zeile 32: `sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)`

## scripts/validation/sem_synthetic_check.py

End-to-end check with known truth (task docs/task_network_from_sem.md): generate a 3D network with the
measured 20 mg/mL statistics, render a synthetic SEM image with the renderer calibrated on image 013,
run the same reconstruction pipeline and compare (a) with the truth of the network, (b) with the
measured images. Runs from the file; output RECON_BATCH_OUT/../Synthetisch/<name>.

### Einstieg und Varianten

[scripts/validation/sem_synthetic_check.py:83](../../scripts/validation/sem_synthetic_check.py)

~~~python
if __name__ == '__main__':
    main()
~~~

### Funktionen und Klassen

- `main()` — Zeile 37

### Eingabeparameter / Konfiguration

Direkte Verweise auf hydrosim.config; kein vollständiger transitiver Defaultvertrag:

- `RECON_BATCH_IN` = `E:\Daten Promotion Sicherung\SEM Hydrogel\CPT` — `main`
- `RECON_BATCH_OUT` = `E:\Daten Promotion Sicherung\SEM Hydrogel\CPT\Rekonstruktion_Batch` — `<module>`, `main`
- `RECON_FIBRIL_THICKNESS_NM` = `9.0` — `<module>`
- `RECON_FIT_DEPTH_NM` = `33.0` — `main`

Globale Pfad-/Dateibindungen und Defaults:

- `OUT = C.RECON_BATCH_OUT.parent / 'Synthetisch'` → `E:\Daten Promotion Sicherung\SEM Hydrogel\CPT\Synthetisch`
- `REF = '20mg_50nm_500kx_013'` → `20mg_50nm_500kx_013`
- `NET = {'phi': 0.08, 'd_nm': C.RECON_FIBRIL_THICKNESS_NM, 'd_sd_nm': 0.75, 'Lp_nm': 54.0, 'box_nm': (900.0, 600.0, 300.0), 'seed': 1}` → `{'phi': 0.08, 'd_nm': 9.0, 'd_sd_nm': 0.75, 'Lp_nm': 54.0, 'box_nm': [900.0, 600.0, 300.0], 'seed': 1}`

### Interne Skriptabhängigkeiten

Keine explizite Skriptkante erkannt; Daten-/Bibliotheksabhängigkeiten sind davon unabhängig.

### Ein-/Ausgaben und Formate

Quellzeilen und konkrete Ausdrücke; Pfadkontext siehe obige Bindungen. Serialisierung im Speicher im JSON gesondert erfasst.

- Zeile 40, `main`, `create_directory`: `(out / 'cache').mkdir(parents=True, exist_ok=True)`
- Zeile 42, `main`, `read_candidate`: `(ref_dir / 'summary.json').read_text(encoding='utf-8')`; Format .json
- Zeile 43, `main`, `read_candidate`: `pickle.load(open(ref_dir / 'cache' / 'refit.pkl', 'rb'))`; Format .pkl
- Zeile 43, `main`, `read`: `open(ref_dir / 'cache' / 'refit.pkl', 'rb')`; Format .pkl
- Zeile 44, `main`, `read_candidate`: `pickle.load(open(ref_dir / 'cache' / 'noise.pkl', 'rb'))`; Format .pkl
- Zeile 44, `main`, `read`: `open(ref_dir / 'cache' / 'noise.pkl', 'rb')`; Format .pkl
- Zeile 56, `main`, `read_candidate`: `pickle.load(open(net_path, 'rb'))`
- Zeile 56, `main`, `read`: `open(net_path, 'rb')`
- Zeile 61, `main`, `write_candidate`: `pickle.dump(net, open(net_path, 'wb'))`
- Zeile 61, `main`, `write`: `open(net_path, 'wb')`
- Zeile 71, `main`, `write_candidate`: `np.save(out / 'synthetic.npy', img.astype(np.float32))`; Format .npy
- Zeile 72, `main`, `write_candidate`: `pickle.dump({'truth': truth, 'rods_vertices': [r.vertices_px for r in rods], 'c': c, 'z_top': z_top, 'D_vis': D_vis, 'net': NET}, open(out / 'truth.pkl', 'wb'))`; Format .pkl
- Zeile 73, `main`, `write`: `open(out / 'truth.pkl', 'wb')`; Format .pkl

Datei-/Formatsignale im gesamten Skript (einschließlich lokal gebundener Pfade und delegierter Ausgabeziele; auch Docstring-Hinweise, daher Kandidaten):

- Zeile 1: ` End-to-end check with known truth (task docs/task_network_from_sem.md): generate a 3D network with the measured 20 mg/mL statistics, render a synthetic SEM image with the renderer calibrated on image 013, run the sam...`; .md
- Zeile 54: `network.pkl`; .pkl
- Zeile 71: `synthetic.npy`; .npy
- Zeile 43: `refit.pkl`; .pkl
- Zeile 44: `noise.pkl`; .pkl
- Zeile 73: `truth.pkl`; .pkl
- Zeile 42: `summary.json`; .json
- Zeile 75: `.tif`; .tif

### Importseiteneffekte / globaler Kontext

- Zeile 21: `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- Zeile 25: `sys.stdout.reconfigure(encoding='utf-8')`
