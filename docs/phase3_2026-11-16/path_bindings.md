# Pfad- und Ergebnisverträge: zusätzliche lokale Bindungen

Stand 16.11.2026. Die vollständigen Datensätze stehen im JSON. Hier ergänzen lokale Pfadzuweisungen die globalen OUT/CACHE-Bindungen des Hauptinventars. Dateinamen im rechten Teil einer Zuweisung beweisen allein noch kein Lesen/Schreiben; zugehörige I/O-Ausdrücke und delegierte Bibliotheksaufrufe stehen im Hauptinventar.

## examples/periodic_coordinates.py


## scripts/analysis/data_chapter_crops.py

- Zeile 36, `<module>`: `OUT = C.OUTPUT_ROOT / 'data_chapter'`
- Zeile 47, `crop_hand_drawn`: `noise = Noise(*pickle.load(open(C.RECON_OUT / 'cache' / 'noise.pkl', 'rb')))`
- Zeile 49, `crop_hand_drawn`: `fin = pickle.load(open(C.RECON_OUT / 'cache' / 'final_lin.pkl', 'rb'))`
- Zeile 57, `crop_hand_drawn`: `js = json.loads((C.RECON_OUT / 'crop_2.json').read_text(encoding='utf-8'))`
- Zeile 72, `batch_image`: `s = json.loads((d / 'summary.json').read_text(encoding='utf-8'))`
- Zeile 74, `batch_image`: `cl = pickle.load(open(d / 'cache' / 'centrelines.pkl', 'rb'))`
- Zeile 75, `batch_image`: `keep = pickle.load(open(d / 'cache' / 'calibration.pkl', 'rb'))['keep']`
- Zeile 76, `batch_image`: `ref = pickle.load(open(d / 'cache' / 'refit.pkl', 'rb'))`
- Zeile 142, `main`: `sc = pickle.load(open(C.RECON_BATCH_OUT / name / 'cache' / 'scale.pkl', 'rb'))['user']`

## scripts/analysis/diameter_comparison.py

- Zeile 36, `<module>`: `OUT = C.OUTPUT_ROOT / 'diameter_comparison'`
- Zeile 55, `skeleton_network`: `path = C.OUTPUT_ROOT / 'cube_particles' / ref['name'] / 'network.pkl'`

## scripts/analysis/sem_final_evaluation.py

- Zeile 30, `<module>`: `OUT = C.RECON_BATCH_OUT / 'final_evaluation'`
- Zeile 38, `load`: `net = json.loads((C.RECON_BATCH_OUT / 'network_statistics_20mg.json').read_text(encoding='utf-8'))`
- Zeile 39, `load`: `pores = json.loads((C.RECON_BATCH_OUT / 'pores3d.json').read_text(encoding='utf-8'))`
- Zeile 57, `figure`: `(fig, axs) = plt.subplots(1, 2, figsize=(PL.WIDTH['full'], PL.WIDTH['full'] / 2.4))`

## scripts/analysis/sem_joint_summary.py

- Zeile 81, `main`: `full = json.loads((C.RECON_JOINT_OUT / '20mg_50nm_500kx_013__20mg_50nm_500kx_014' / 'joint_summary.json').read_text(encoding='utf-8'))`
- Zeile 82, `main`: `out = {'pairs': rows, 'pooled_scale': pools, 'D_fit': D_fit, 'crop': C.RECON_JOINT_CROP, 'reference_whole_image_013': {'q': full['q_se_over_bse'], 'scale': full['scale_joint'], 'n_rods': full['n_rods']}}`
- Zeile 49, `main`: `res = json.loads((d / 'joint_summary.json').read_text(encoding='utf-8'))`
- Zeile 50, `main`: `pk = pickle.load(open(d / 'joint_result.pkl', 'rb'))`

## scripts/diffusion/amsden_fit.py

- Zeile 45, `<module>`: `OUT = C.OUTPUT_ROOT / C.CUBE_STATE / 'complete_run' / 'amsden'`
- Zeile 116, `main`: `cache = lambda st: pickle.load(open(C.CACHE_DIR / f'cube_{C.CUBE_STATE}_{st}.pkl', 'rb'))`
- Zeile 82, `simulate_groups`: `path = OUT / f'tracks_{int(nominal)}nm.npz'`
- Zeile 127, `main`: `nfiles = np.array([stats(g[s_]['n'])[2] if s_ in g else 0 for s_ in nominal], float)`
- Zeile 149, `main`: `(fig, axs) = plt.subplots(1, 2, figsize=(P.WIDTH['full'], P.WIDTH['full'] / 2.3))`

## scripts/diffusion/cube_complete_run.py

- Zeile 29, `<module>`: `OUT = C.OUTPUT_ROOT / C.CUBE_STATE / 'complete_run'`

## scripts/diffusion/cube_particles.py

- Zeile 47, `<module>`: `OUT = C.OUTPUT_ROOT / 'cube_particles' / C.SIM_CUBE_NAME`
- Zeile 99, `build_cube`: `path = out / 'cube.json'`
- Zeile 172, `run_particle`: `path = out / f'particle_d{d:g}.json'`
- Zeile 211, `run_particle`: `(files, failed) = ([], [])`
- Zeile 218, `run_particle`: `row['spt_failed_files'] = failed`
- Zeile 105, `build_cube`: `net = pickle.load(open(out / 'network.pkl', 'rb'))`

## scripts/diffusion/cube_uncertainty.py

- Zeile 31, `<module>`: `OUT = C.OUTPUT_ROOT / 'cube_uncertainty' if C.CUBE_STATE == 'measured_20mg_D60' else C.OUTPUT_ROOT / C.CUBE_STATE / 'uncertainty'`
- Zeile 44, `run`: `path = C.CACHE_DIR / f'unc_phi{phi:g}_Lp{lp:g}_s{seed}.pkl'`
- Zeile 98, `main`: `(fig, ax) = plt.subplots(figsize=(P.WIDTH['half'], P.WIDTH['half'] / P.RATIO))`

## scripts/diffusion/diffusion_match.py

- Zeile 39, `<module>`: `OUT = C.OUTPUT_ROOT / 'diffusion_match'`
- Zeile 46, `water_runs`: `path = OUT / f'water_{int(nominal)}nm.npz'`
- Zeile 69, `run_point`: `path = OUT / name / 'point.json'`
- Zeile 101, `run_point`: `out = {'name': name, 'phi_target': phi, 'phi': phi_m, 'contour_nm': lc, 'fibrils': net.stats['fibrils'], 'length_density_um_per_um3': lv * 1000000.0, 'mesh_nm': lv ** (-0.5), 'cavity_lt_mean_nm': geo['cavity_lt_mean_nm'], 'throat_nm': float(np.nanmean(th)), 'largest_sphere_nm': geo['largest_sphere_diameter_nm'], 'gel': {str(k): v for k, v in gel.items()}, 'info': {str(k): v for k, v in info.items()}, 'minutes': (time.time() - t0) / 60}`
- Zeile 123, `evaluate`: `nfiles = np.array([len(gel[s]['n']) for s in nominal], float)`

## scripts/diffusion/diffusion_match_chapter.py

- Zeile 46, `<module>`: `OUT = C.OUTPUT_ROOT / 'diffusion_match_chapter'`
- Zeile 71, `measured`: `out = {'sizes_dls_nm': [float(sizes[s]) for s in SPT_NOMINAL]}`
- Zeile 77, `measured`: `(out['xi_nm'], out['xi_err_nm'], out['r_f_nm']) = (fit['xi_nm'], fit['xi_err_nm'], fit['r_f_nm'])`
- Zeile 78, `measured`: `out['xi_single_point_nm'] = fit['xi_single_point_nm'].tolist()`
- Zeile 79, `measured`: `out['n'] = [res[s]['fit_results_MSD']['exponent'] for s in SPT_NOMINAL]`
- Zeile 80, `measured`: `out['n_err'] = [res[s]['fit_results_MSD']['exponent_error'] for s in SPT_NOMINAL]`
- Zeile 81, `measured`: `out['sigma_loc_nm'] = [res[s]['fit_results_MSD']['sigma_loc_nm'] for s in SPT_NOMINAL]`
- Zeile 83, `measured`: `files = pickle.load(open(C.SPT_FILES_GEL, 'rb'))`
- Zeile 84, `measured`: `(out['D_uncorr_ratio'], out['n_uncorr']) = ([], [])`
- Zeile 91, `measured`: `out['chapter'] = C.CHAPTER_REFERENCE`
- Zeile 122, `run_point`: `path = folder / 'point.json'`
- Zeile 144, `run_point`: `out = {'name': name, 'd_nm': d, 'phi_target': phi, 'phi': phi_m, 'L_nm': L, 'seed': seed, 'fibrils': net.stats['fibrils'], 'length_density_um_per_um3': lv * 1000000.0, 'mesh_nm': lv ** (-0.5), 'geometry': geo, 'throat_1nm_nm': float(np.nanmean(th)), 'throat_1nm_xyz_nm': th.tolist(), 'access': access, 'lt_hist': [lt_hist[0].tolist(), lt_hist[1].tolist()]}`
- Zeile 150, `run_point`: `out['hypopy'] = {'cuts': cuts, 'lt_mean_nm': [float(lt2.mean()), float(lt2.std(ddof=1))], 'edm_nm': [float(edm.mean()), float(edm.std(ddof=1))], 'pore_fraction': float(np.mean([c['pore_fraction'] for c in cuts]))}`
- Zeile 173, `run_point`: `out['spt'] = {}`
- Zeile 202, `run_point`: `out['frap'] = {'diameter_nm': dF, 'steric': S, 'steric_se': Se, 'F_hydro': fF, 'ratio': S * fF}`
- Zeile 205, `run_point`: `out['immobile_check'] = {'diameter_nm': d100, 'accessible_fraction': a100['accessible_fraction'], 'spanning_share': a100['spanning_share_of_accessible'], 'throat_nm': out['throat_1nm_nm'], 'immobile': bool(out['throat_1nm_nm'] < d100)}`
- Zeile 209, `run_point`: `out['minutes'] = (time.time() - t0) / 60`
- Zeile 75, `measured`: `(out[f'{tag}_ratio'], out[f'{tag}_ratio_err']) = (list(r), list(e))`
- Zeile 163, `run_point`: `out['hypopy']['lt_hist'] = [h2[0].tolist(), h2[1].tolist()]`
- Zeile 165, `run_point`: `out['pore_network'] = {'n_pores': pn['n_pores'], 'n_throats': pn['n_throats'], 'coordination': pn['coordination'], 'pore_d_mean_nm': float(pn['pore_d'].mean()), 'pore_d_median_nm': float(np.median(pn['pore_d'])), 'throat_d_mean_nm': float(pn['throat_d'].mean()), 'throat_d_median_nm': float(np.median(pn['throat_d'])), 'pore_d_nm': pn['pore_d'].tolist(), 'throat_d_nm': pn['throat_d'].tolist()}`
- Zeile 196, `run_point`: `out['spt'][str(s)] = row`
- Zeile 185, `run_point`: `files = spt_files(disp, sig, seed=int(s))`

## scripts/diffusion/diffusion_match_loc.py

- Zeile 41, `main`: `net = pickle.load(open(OUT / name / 'network.pkl', 'rb'))`
- Zeile 48, `main`: `path = OUT / name / f'tracks_{int(nom)}nm.npz'`
- Zeile 58, `main`: `out = {'loc_nm': loc}`
- Zeile 65, `main`: `out['measured'] = {'D_um2_s': m['D_um2_per_s'], 'n': m['exponent']}`
- Zeile 62, `main`: `out[lab] = {'D_ratio': stats(g['D'])[0] / stats(ww['D'])[0], 'n': stats(g['n'])[0], 'n_sd': stats(g['n'])[1], 'D_um2_s': stats(g['D'])[0], 'water_D_um2_s': stats(ww['D'])[0], 'water_n': stats(ww['n'])[0]}`

## scripts/diffusion/dynamic_scan.py

- Zeile 28, `<module>`: `OUT = C.OUTPUT_ROOT / C.CUBE_STATE / 'dynamic'`
- Zeile 41, `one`: `path = OUT / f'run_j{jitter:g}_p{p_open:g}_s{seed}.npz'`
- Zeile 44, `one`: `net = pickle.load(open(C.CACHE_DIR / f'cube_{C.CUBE_STATE}_network.pkl', 'rb'))`
- Zeile 69, `main`: `runs = [load(OUT / f'run_j{j:g}_p{p:g}_s{s}.npz') for s in SEEDS]`

## scripts/diffusion/spt_comparison.py

- Zeile 35, `<module>`: `OUT = C.OUTPUT_ROOT / 'spt_comparison'`
- Zeile 62, `scan_point`: `path = C.CACHE_DIR / f'spt_scan_phi{phi:.3f}_Lp{C.CUBE_PERSISTENCE_NM:g}.pkl'`
- Zeile 85, `scan_point`: `out = {'rows': rows, 'minutes': (time.time() - t0) / 60}`
- Zeile 129, `main`: `(fig, ax) = plt.subplots(figsize=(P.WIDTH['narrow'], P.WIDTH['narrow'] / P.RATIO))`

## scripts/expansion/expansion_diffusion.py

- Zeile 37, `<module>`: `SRC = C.OUTPUT_ROOT / 'expansion' / 'cube_networks'`
- Zeile 38, `<module>`: `OUT = C.OUTPUT_ROOT / 'expansion' / 'diffusion'`
- Zeile 101, `<module>`: `SRC_Z = C.OUTPUT_ROOT / 'expansion' / 'z' / 'cube_networks'`
- Zeile 102, `<module>`: `OUT_Z = C.OUTPUT_ROOT / 'expansion' / 'z' / 'diffusion'`
- Zeile 71, `main`: `path = OUT / 'expansion_diffusion.json'`
- Zeile 107, `run_z`: `jobs = sorted(((float(re.search('lam([\\d.]+)\\.pkl', f.name).group(1)), f) for f in SRC_Z.glob('z_lam*.pkl')), reverse=True)`
- Zeile 110, `run_z`: `path = OUT_Z / 'expansion_z_diffusion.json'`
- Zeile 64, `main`: `lam = float(re.search('lam([\\d.]+)\\.pkl', f.name).group(1))`

## scripts/expansion/expansion_network.py

- Zeile 48, `<module>`: `OUT = C.OUTPUT_ROOT / 'expansion'`
- Zeile 99, `image_curves`: `fb = pickle.load(open(d / 'cache' / 'fibrils.pkl', 'rb'))['fibrils']`
- Zeile 146, `run_task`: `path = TASKS / f"{network}__{variant.replace(' ', '_').replace('+', 'and')}.pkl"`
- Zeile 155, `run_task`: `out = {'network': network, 'variant': variant, 'metrics': [m for _, (_, m) in sorted(res.items())], 'X': {l_: X.astype(np.float32) for l_, (X, _) in res.items()} if keepX else None, 'log': lines, 'minutes': (time.time() - t0) / 60}`
- Zeile 200, `main`: `stats = json.loads((C.RECON_BATCH_OUT / 'network_statistics_20mg.json').read_text(encoding='utf-8'))`
- Zeile 223, `main`: `todo = [t for t in tasks if not (TASKS / f"{t[0]}__{t[1].replace(' ', '_').replace('+', 'and')}.pkl").exists()]`
- Zeile 174, `assemble_cube`: `r = pickle.load(open(TASKS / f"{CUBE}__{v.replace(' ', '_').replace('+', 'and')}.pkl", 'rb'))`
- Zeile 235, `main`: `out = {'summary': {k: s[k] for k in ('pixel_nm', 'visible_depth_nm', 'shape', 'signal')}, 'bounds': bounds, 'inventory': summarise_inventory(inv), 'phi_core_recon': stats[name]['phi_core'], 'lambda_20mg': lam, 'variants': {}}`
- Zeile 241, `main`: `r = pickle.load(open(TASKS / f"{nw}__{v.replace(' ', '_').replace('+', 'and')}.pkl", 'rb'))`
- Zeile 246, `main`: `out['variants'][v] = r['metrics']`

## scripts/expansion/expansion_z.py

- Zeile 43, `<module>`: `OUT = C.OUTPUT_ROOT / 'expansion' / 'z'`

## scripts/figures/figures.py

- Zeile 30, `<module>`: `FIG_DIR = C.OUTPUT_ROOT / 'figures'`
- Zeile 31, `<module>`: `EXAMPLE_REFERENCE = '20mg_50nm_350kx_011.tif'`
- Zeile 184, `_ref_row`: `table = pd.read_csv(C.REFERENCE_RUN / 'Zusammenfassung_unthresholded.csv')`
- Zeile 351, `workbook`: `path = C.OUTPUT_ROOT / 'hydrogel_simulation_results.xlsx'`
- Zeile 371, `main`: `(ref, _, _) = load('reference.pkl')`
- Zeile 372, `main`: `sweep = load('sem_sweep.pkl')`
- Zeile 374, `main`: `refine = load('sem_refine.pkl')`
- Zeile 376, `main`: `states = {n: load(f'state_{n}.pkl') for n in STATES if (C.CACHE_DIR / f'state_{n}.pkl').exists()}`
- Zeile 54, `fig_fit`: `(fig, axes) = plt.subplots(2, 3, figsize=(P.WIDTH['full'], 4.6))`
- Zeile 78, `fig_fit`: `(fig, ax) = plt.subplots(figsize=(P.WIDTH['half'], P.WIDTH['half'] / P.RATIO))`
- Zeile 96, `fig_refine`: `(fig, axes) = plt.subplots(2, 2, figsize=(P.WIDTH['full'], 4.4), sharex=True)`
- Zeile 145, `fig_sem`: `fig = plt.figure(figsize=(P.WIDTH['full'], 2 * hgt), layout=None)`
- Zeile 192, `fig_iou`: `(fig, ax) = plt.subplots(figsize=(P.WIDTH['half'], P.WIDTH['half'] / P.RATIO))`
- Zeile 234, `fig_pores`: `(fig, axes) = plt.subplots(1, 2, figsize=(P.WIDTH['full'], 3.2), sharex=True)`
- Zeile 257, `fig_diffusion`: `(fig, axes) = plt.subplots(1, 2, figsize=(P.WIDTH['full'], P.WIDTH['full'] / 2 / P.RATIO * 1.1))`
- Zeile 275, `fig_diffusion`: `(fig, axes) = plt.subplots(1, 2, figsize=(P.WIDTH['full'], P.WIDTH['full'] / 2 / P.RATIO * 1.15))`
- Zeile 309, `fig_ratio`: `(fig, axes) = plt.subplots(1, 2, figsize=(P.WIDTH['full'], P.WIDTH['full'] / 2 / P.RATIO * 1.15), sharey=True)`
- Zeile 334, `fig_network`: `fig = plt.figure(figsize=(P.WIDTH['half'], P.WIDTH['half']))`

## scripts/figures/figures_apartment_dummy.py

- Zeile 28, `<module>`: `OUT = C.OUTPUT_ROOT / 'apartment_dummy'`
- Zeile 43, `main`: `(summ, pores) = (load('summary.json'), load('pores.json'))`
- Zeile 44, `main`: `cuts = np.load(OUT / 'cuts.npz')`
- Zeile 45, `main`: `bd = {(r['diameter_cm'], r['step_cm']): load(f"bd_d{r['diameter_cm']:g}_step{r['step_cm']:g}.json") for r in summ['diffusion']}`
- Zeile 50, `main`: `(fig, axs) = plt.subplots(3, 2, figsize=(P.WIDTH['full'], 1.15 * P.WIDTH['full']))`
- Zeile 101, `main`: `(fig, ax) = plt.subplots(figsize=(P.WIDTH['half'], P.WIDTH['half']))`
- Zeile 89, `main`: `cs = json.loads((CUBE / 'summary.json').read_text(encoding='utf-8'))`

## scripts/figures/figures_complete_run.py

- Zeile 26, `<module>`: `FIG = RUN / 'figures'`
- Zeile 115, `main`: `run = json.loads((RUN / 'complete_run.json').read_text(encoding='utf-8'))`
- Zeile 116, `main`: `ex = dict(np.load(RUN / 'cross_sections_examples.npz'))`
- Zeile 117, `main`: `geo = pickle.load(open(C.CACHE_DIR / f'cube_{C.CUBE_STATE}_geometry.pkl', 'rb'))`
- Zeile 36, `fig_sections`: `fig = plt.figure(figsize=(P.WIDTH['full'], P.WIDTH['full'] / 3 + 0.6), layout=None)`
- Zeile 60, `fig_pores`: `(fig, ax) = plt.subplots(figsize=(P.WIDTH['narrow'], P.WIDTH['narrow'] / P.RATIO))`
- Zeile 83, `fig_msd`: `(fig, ax) = plt.subplots(figsize=(P.WIDTH['full'], P.WIDTH['full'] / 2.1))`

## scripts/figures/figures_cube.py

- Zeile 36, `<module>`: `STATE_DIR = C.OUTPUT_ROOT if C.CUBE_STATE == 'measured_20mg_D60' else C.OUTPUT_ROOT / C.CUBE_STATE`
- Zeile 37, `<module>`: `FIG = STATE_DIR / 'figures_cube'`
- Zeile 55, `measured`: `m = json.loads((C.RECON_BATCH_OUT / 'network_statistics_20mg.json').read_text(encoding='utf-8'))`
- Zeile 246, `main`: `rule = json.loads((C.CUBE_CAL_OUT / f'block_{D}' / 'measured_hypopy_rule.json').read_text(encoding='utf-8'))`
- Zeile 250, `main`: `por = json.loads((C.RECON_BATCH_OUT / 'pores3d.json').read_text(encoding='utf-8'))`
- Zeile 256, `main`: `(img_meas, meta) = pipeline.load_image(C.RECON_BATCH_IN / f'{REF}.tif')`
- Zeile 269, `main`: `spt = json.loads((C.OUTPUT_ROOT / 'spt_comparison' / 'spt_comparison.json').read_text(encoding='utf-8'))['measured']`
- Zeile 272, `main`: `print_sum = json.loads(next((C.OUTPUT_ROOT / f'print_{C.PRINT_EDGE_MM:g}mm').glob('*_summary.json')).read_text(encoding='utf-8'))`
- Zeile 273, `main`: `path = STATE_DIR / 'hydrogel_cube_results.xlsx'`
- Zeile 66, `calibration`: `r['path'] = str(f.parent)`
- Zeile 84, `fig_sem`: `fig = plt.figure(figsize=(P.WIDTH['full'], w / P.RATIO), layout=None)`
- Zeile 105, `fig_calibration`: `(fig, ax) = plt.subplots(figsize=(P.WIDTH['narrow'], P.WIDTH['narrow'] / P.RATIO))`
- Zeile 136, `fig_lp`: `(fig, ax) = plt.subplots(figsize=(P.WIDTH['half'], P.WIDTH['half'] / P.RATIO))`
- Zeile 164, `fig_pores`: `(fig, ax) = plt.subplots(figsize=(P.WIDTH['narrow'], P.WIDTH['narrow'] / P.RATIO))`
- Zeile 186, `fig_diffusion`: `(fig, ax) = plt.subplots(figsize=(P.WIDTH['narrow'], P.WIDTH['narrow'] / P.RATIO))`
- Zeile 214, `fig_network`: `fig = plt.figure(figsize=(P.WIDTH['half'], P.WIDTH['half']))`
- Zeile 259, `main`: `img_syn = np.load(Path(r['path']) / 'synthetic_sem.npy')`
- Zeile 262, `main`: `img_syn = np.load(C.OUTPUT_ROOT / C.CUBE_STATE / f'synthetic_sem_{D}.npy')`

## scripts/figures/figures_cube_particles.py

- Zeile 27, `<module>`: `OUT = C.OUTPUT_ROOT / 'cube_particles' / C.SIM_CUBE_NAME`
- Zeile 47, `main`: `summ = json.loads((OUT / 'summary.json').read_text(encoding='utf-8'))`
- Zeile 48, `main`: `cube = json.loads((OUT / 'cube.json').read_text(encoding='utf-8'))`
- Zeile 49, `main`: `rows = [json.loads((OUT / f'particle_d{d:g}.json').read_text(encoding='utf-8')) for d, _ in C.SIM_CUBE_PARTICLES]`
- Zeile 53, `main`: `(fig, axs) = plt.subplots(2, 2, figsize=(P.WIDTH['full'], 0.78 * P.WIDTH['full']))`
- Zeile 108, `main`: `ex = np.load(OUT / 'cross_sections_examples.npz')`
- Zeile 109, `main`: `(fig, ax) = plt.subplots(figsize=(P.WIDTH['third'], P.WIDTH['third']))`

## scripts/figures/figures_data_chapter.py

- Zeile 39, `<module>`: `SRC = C.OUTPUT_ROOT / 'data_chapter'`
- Zeile 41, `<module>`: `OUT = SRC / 'figures'`
- Zeile 171, `three_panels`: `fig = plt.figure(figsize=(IMG_W, H))`
- Zeile 223, `rods_in_window`: `out = []`
- Zeile 358, `fig_expanded_crop`: `E = json.loads((EXP / 'expansion_images.json').read_text(encoding='utf-8'))[C.EXPAND_DETAIL_IMAGE]`
- Zeile 359, `fig_expanded_crop`: `Z = np.load(EXP / f'detail_{C.EXPAND_DETAIL_IMAGE}.npz')`
- Zeile 431, `fig_expansion`: `E = json.loads((EXP / 'expansion_images.json').read_text(encoding='utf-8'))`
- Zeile 432, `fig_expansion`: `Cb = json.loads((EXP / 'expansion_cube.json').read_text(encoding='utf-8'))`
- Zeile 526, `fig_expansion_diffusion`: `p = EXP / 'diffusion' / 'expansion_diffusion.json'`
- Zeile 619, `fig_diameter`: `p = C.OUTPUT_ROOT / 'diameter_comparison' / 'diameter_comparison.json'`
- Zeile 664, `crop_runs`: `out = []`
- Zeile 680, `fig_expanded_crop_z`: `p = EXP / 'z' / f'detail_{C.EXPAND_DETAIL_IMAGE}.npz'`
- Zeile 731, `fig_expansion_z`: `p = EXP / 'z' / 'expansion_z.json'`
- Zeile 769, `main`: `A = np.load(SRC / 'crops.npz')`
- Zeile 770, `main`: `M = json.loads((SRC / 'crops.json').read_text(encoding='utf-8'))`
- Zeile 204, `fig_hand`: `(fig, axs) = three_panels()`
- Zeile 270, `crop_figure`: `(fig, axs) = three_panels()`
- Zeile 304, `fig_ladder`: `(fig, axs) = plt.subplots(1, 3, figsize=(IMG_W, IMG_W / 3.0))`
- Zeile 412, `fig_expanded_crop`: `(fig, axs) = three_panels()`
- Zeile 437, `fig_expansion`: `(fig, axs) = plt.subplots(2, 3, figsize=(IMG_W, IMG_W / 1.55), sharex=True)`
- Zeile 459, `fig_expansion`: `(fig, ax) = plt.subplots(figsize=(PL.WIDTH['half'], PL.WIDTH['half'] / PL.RATIO))`
- Zeile 481, `fig_expansion`: `(fig, axs) = plt.subplots(1, 3, figsize=(IMG_W, IMG_W / 3.0))`
- Zeile 538, `fig_expansion_diffusion`: `(fig, axs) = plt.subplots(1, 3, figsize=(IMG_W, IMG_W / 3.0))`
- Zeile 578, `fig_expansion_diffusion`: `pz = EXP / 'z' / 'diffusion' / 'expansion_z_diffusion.json'`
- Zeile 627, `fig_diameter`: `(fig, axs) = plt.subplots(1, 2, figsize=(PL.WIDTH['full'], PL.WIDTH['full'] / 2.6))`
- Zeile 713, `fig_expanded_crop_z`: `(fig, axs) = three_panels()`
- Zeile 737, `fig_expansion_z`: `(fig, axs) = plt.subplots(1, 3, figsize=(IMG_W, IMG_W / 3.0))`

## scripts/figures/figures_diffusion_chapter.py

- Zeile 28, `<module>`: `OUT = C.OUTPUT_ROOT / 'diffusion_match_chapter'`
- Zeile 181, `main`: `summ = json.loads((OUT / 'summary.json').read_text(encoding='utf-8'))`
- Zeile 182, `main`: `meas = json.loads((OUT / 'measured.json').read_text(encoding='utf-8'))`
- Zeile 59, `scan_figure`: `(fig, axs) = plt.subplots(len(variants), 3, figsize=(P.WIDTH['full'], 2.1 * len(variants)), squeeze=False)`
- Zeile 99, `final_figure`: `(fig, axs) = plt.subplots(1, 3, figsize=(P.WIDTH['full'], P.WIDTH['full'] / 2.9))`
- Zeile 140, `final_figure`: `(fig, axs) = plt.subplots(1, len(finals), figsize=(P.WIDTH['narrow'], P.WIDTH['narrow'] / len(finals)), squeeze=False)`
- Zeile 142, `final_figure`: `ex = np.load(OUT / pt['name'] / 'cross_sections_examples.npz')`

## scripts/historical_fits/network_states.py

- Zeile 77, `sem_job`: `out = []`
- Zeile 147, `run_sem`: `hypopy_out = run_batch(folder, names, thresholds, folder, f'HyPoPy_{name}')`
- Zeile 193, `run_cube`: `stl_dir = C.OUTPUT_ROOT / 'geometry'`
- Zeile 196, `run_cube`: `n_tri = write_stl(stl_dir / f'{name}_block_{int(L)}nm_120mm.stl', Fc, 2.0, scale, f'hydrogel {name}')`
- Zeile 129, `run_sem`: `fname = f"sim_{name}_s{it['seed']}_z{int(it['z0_nm'])}.tif"`
- Zeile 249, `main`: `out = {'name': name, 'q': q, 'persistence_nm': lp_best, 'phi_target': C.PHI_WET * q, 'sem_table': sem_table, 'appearance': app, 'appearance_info': app_info, 'sem_items': items, 'hypopy_batch_folder': hypopy_out, 'cube': cube, 'dls': dls}`
- Zeile 247, `main`: `(sem_table, app, app_info, items, hypopy_out) = run_sem(name, q, lp_best, ref, acfs, pool, excl, app)`

## scripts/historical_fits/sem_parameter_fit.py

- Zeile 43, `<module>`: `OUT_DIR = C.OUTPUT_ROOT / 'sem_fit'`
- Zeile 47, `load_reference`: `path = C.CACHE_DIR / 'reference.pkl'`

## scripts/historical_fits/sem_parameter_refine.py

- Zeile 49, `<module>`: `OUT_DIR = C.OUTPUT_ROOT / 'sem_fit'`
- Zeile 53, `reference_preprocessing`: `t = pd.read_csv(C.REFERENCE_RUN / 'Zusammenfassung_unthresholded.csv')`
- Zeile 100, `scores`: `out = []`

## scripts/networks/apartment_dummy.py

- Zeile 45, `<module>`: `OUT = C.OUTPUT_ROOT / 'apartment_dummy'`
- Zeile 51, `build`: `path = OUT / 'plan.pkl'`
- Zeile 71, `pores`: `path = OUT / 'pores.json'`
- Zeile 86, `pores`: `out = {'rooms': len(plan.rooms), 'doors': len(plan.doors), 'doors_per_room_mean': float(deg.mean()), 'doors_per_room': deg.tolist(), 'room_area_m2': areas.tolist(), 'room_area_mean_m2': float(areas.mean()), 'room_area_median_m2': float(np.median(areas)), 'pore_fraction': float(pore.mean()), 'lt3d_mean_cm': float(v.mean()), 'lt3d_median_cm': float(np.median(v)), 'lt3d_p90_cm': float(np.percentile(v, 90)), 'largest_sphere_cm': float(2 * F.max()), 'lt_hist': [lt_hist[0].tolist(), lt_hist[1].tolist()], 'throat_cm_xyz': th.tolist(), 'throat_cm': float(np.nanmean(th)), 'pore_network': {'n_pores': pn['n_pores'], 'n_throats': pn['n_throats'], 'coordination': pn['coordination'], 'pore_d_mean_cm': float(pn['pore_d'].mean()), 'pore_d_median_cm': float(np.median(pn['pore_d'])), 'throat_d_mean_cm': float(pn['throat_d'].mean()), 'pore_d_cm': pn['pore_d'].tolist(), 'throat_d_cm': pn['throat_d'].tolist()}, 'mesh': {'chord_cm': 4 * pore.mean() * vol / S, 'room_spacing_cm': float(np.sqrt(areas.mean()) * 100), 'wall_area_per_volume_1_cm': S / vol}, 'access': [{'diameter_cm': d, 'accessible_fraction': float(np.mean(F > 0.5 * d)), 'spanning_share': geometry.spanning_fraction(F2, 0.5 * d)} for d in C.APT_PARTICLES_CM]}`
- Zeile 105, `pores`: `out['hypopy'] = {'cuts': cuts}`
- Zeile 118, `run_bd`: `path = OUT / f'bd_d{d:g}_step{step:g}.json'`
- Zeile 128, `run_bd`: `out = {'diameter_cm': d, 'step_cm': step, 'steps': steps, 'D0_cm2_s': D0, 'ratio': r, 'ratio_se': e, 'rejection_rate': res['rejection_rate'], 't_s': t.tolist(), 'msd_cm2': res['msd'].tolist(), 'D_t_ratio': (res['msd'] / (6 * D0 * t)).tolist(), 'rms_end_cm': float(np.sqrt(res['msd'][-1])), 'minutes': (time.time() - t0) / 60}`
- Zeile 108, `pores`: `out['hypopy'][name] = {'lt_mean_cm': [float(lt2.mean()), float(lt2.std(ddof=1))], 'edm_cm': [float(edm.mean()), float(edm.std(ddof=1))]}`

## scripts/networks/cube_calibration.py

- Zeile 40, `<module>`: `OUT = C.CUBE_CAL_OUT / f'block_D{C.SEM_VISIBLE_DEPTH_NM:g}'`
- Zeile 53, `measured_images`: `m = json.loads((C.RECON_BATCH_OUT / 'network_statistics_20mg.json').read_text(encoding='utf-8'))`
- Zeile 66, `measured_rule`: `path = OUT / 'measured_hypopy_rule.json'`
- Zeile 97, `run_point`: `res_path = d / 'result.json'`
- Zeile 104, `run_point`: `net_path = d / 'network.pkl'`
- Zeile 129, `run_point`: `out = {'name': name, 'seed': seed, 'phi_target': phi, 'adhesion_gap_nm': gap, 'Lp_nm': lp, 'contour_nm': lc, **{k: ns[k] for k in ns if k != 'signal'}, 'phi_network': net.stats['phi measured'], 'adhered_crossings': net.stats['adhered crossings'], 'recall': tc['recall'], 'D_vis_rec_nm': tc['D_vis_rec_nm'], **hypopy_keys(h_true, 'hyp_truth_'), **hypopy_keys(h_rec, 'hyp_rec_'), 'minutes': (time.time() - t0) / 60}`
- Zeile 74, `measured_rule`: `(img, meta) = pipeline.load_image(C.RECON_BATCH_IN / f'{name}.tif')`

## scripts/networks/cube_measured.py

- Zeile 44, `<module>`: `OUT = C.OUTPUT_ROOT / NAME`
- Zeile 61, `cached`: `path = C.CACHE_DIR / f'cube_{NAME}_{name}.pkl'`
- Zeile 155, `print_stage`: `stl_dir = OUT / 'stl'`
- Zeile 157, `print_stage`: `n_all = write_stl(stl_dir / f'{NAME}_cube_{int(L)}nm_{int(C.CUBE_PRINT_MM)}mm_all.stl', F, h, scale, f'hydrogel {NAME}')`
- Zeile 160, `print_stage`: `n_big = write_stl(stl_dir / f'{NAME}_cube_{int(L)}nm_{int(C.CUBE_PRINT_MM)}mm_connected.stl', G, h, scale, f'hydrogel {NAME} connected')`
- Zeile 207, `sem_stage`: `rec_dir = OUT / f'reconstruction_D{C.SEM_VISIBLE_DEPTH_NM:g}'`

## scripts/pores/sem_rod_pores3d.py

- Zeile 28, `hypopy_values`: `t = pd.read_csv(C.REFERENCE_RUN / 'Zusammenfassung_unthresholded.csv')`
- Zeile 29, `hypopy_values`: `t['file'] = t['Bild'].astype(str).str.replace('\\', '/', regex=False).str.split('/').str[-1]`
- Zeile 37, `main`: `out_path = C.RECON_BATCH_OUT / 'pores3d.json'`
- Zeile 39, `main`: `names = sorted((p.name for p in C.RECON_BATCH_OUT.iterdir() if p.name.startswith('20mg') and (p / 'cache' / 'refit.pkl').exists()))`

## scripts/pores/threshold_user_rule.py

- Zeile 43, `main`: `point = next((f.parent for f in blk.glob('*/result.json') if abs(json.loads(f.read_text(encoding='utf-8'))['phi_target'] - C.CUBE_PHI) < 1e-09))`
- Zeile 45, `main`: `m = json.loads((C.RECON_BATCH_OUT / 'network_statistics_20mg.json').read_text(encoding='utf-8'))`
- Zeile 47, `main`: `out = {}`
- Zeile 48, `main`: `syn = np.load(point / 'synthetic_sem.npy')`
- Zeile 50, `main`: `truth = pickle.load(open(point / 'reconstruction' / 'truth.pkl', 'rb'))['truth']`
- Zeile 77, `main`: `out['_measured_mean_sd'] = summ`
- Zeile 88, `run_sensitivity`: `m = json.loads((C.RECON_BATCH_OUT / 'network_statistics_20mg.json').read_text(encoding='utf-8'))`
- Zeile 55, `main`: `(img, _) = pipeline.load_image(C.RECON_BATCH_IN / f'{n}.tif')`
- Zeile 68, `main`: `out[name] = row`
- Zeile 92, `run_sensitivity`: `(img, _) = pipeline.load_image(C.RECON_BATCH_IN / f'{name}.tif')`

## scripts/printing/cube_print.py

- Zeile 38, `<module>`: `OUT = C.OUTPUT_ROOT / f'print_{C.PRINT_EDGE_MM:g}mm'`
- Zeile 49, `main`: `net_path = C.CACHE_DIR / f'print_{C.PRINT_EDGE_MM:g}mm_phi{C.CUBE_PHI:g}_Lp{C.CUBE_PERSISTENCE_NM:g}_network.pkl'`
- Zeile 70, `main`: `n_all = write_stl(OUT / f'{tag}_all.stl', F, h, SCALE, f'{tag} all')`
- Zeile 75, `main`: `n_big = write_stl(OUT / f'{tag}_connected.stl', G, h, SCALE, f'{tag} connected')`
- Zeile 76, `main`: `summary = {'edge_mm': C.PRINT_EDGE_MM, 'edge_nm': L, 'scale_mm_per_nm': SCALE, 'grid_mm': h * SCALE, 'rod_diameter_mm': C.PRINT_ROD_DIAMETER_MM, 'rod_diameter_sd_mm': C.CUBE_D_SD_NM * SCALE, 'phi': net.stats['phi measured'], 'persistence_nm': C.CUBE_PERSISTENCE_NM, 'fibrils': net.stats['fibrils'], 'parts': int(len(vol)), 'largest_share': float(counts[big] / vol.sum()), 'loose_parts': int(len(loose)), 'loose_volume_share': float(loose.sum() / vol.sum()), 'loose_largest_mm3': (loose[:10] * (h * SCALE) ** 3).tolist(), 'triangles_all': n_all, 'triangles_connected': n_big, 'stl_all': str(OUT / f'{tag}_all.stl'), 'stl_connected': str(OUT / f'{tag}_connected.stl')}`

## scripts/printing/cube_print_pores.py

- Zeile 34, `<module>`: `OUT = C.OUTPUT_ROOT / f'print_cube_{C.PRINT_CUBE_STATE}'`
- Zeile 46, `pieces_in_window`: `out = []`
- Zeile 93, `build`: `stl = OUT / f'hydrogel_20mg_{C.PRINT_CUBE_STATE}_cube{E:g}mm_{tag}.stl'`
- Zeile 133, `main`: `net = pickle.load(open(C.CACHE_DIR / f'cube_{C.PRINT_CUBE_STATE}_network.pkl', 'rb'))`
- Zeile 134, `main`: `s_ = json.loads((C.OUTPUT_ROOT / C.PRINT_CUBE_STATE / f'{C.PRINT_CUBE_STATE}_summary.json').read_text(encoding='utf-8'))`

## scripts/printing/sem_print_model.py

- Zeile 69, `main`: `out = C.OUTPUT_ROOT / f'print_sem_{bse}'`
- Zeile 71, `main`: `src = C.FIBRE_OUT / f'{bse}__{se}' / variant`
- Zeile 72, `main`: `meta = json.loads((src / 'iterations.json').read_text(encoding='utf-8'))`
- Zeile 73, `main`: `fib = pickle.load(open(src / 'fibres.pkl', 'rb'))[it]`
- Zeile 74, `main`: `(img, im_meta) = pipeline.load_image(C.RECON_BATCH_IN / f'{bse}.tif')`
- Zeile 163, `main`: `stl = out / f'{bse}_fibres_{variant}_it{it}_rod{C.PRINT_SEM_ROD_DIAMETER_MM:g}mm_z{zf:g}.stl'`
- Zeile 185, `preview`: `(fig, ax) = plt.subplots(1, 2, figsize=(P.WIDTH['full'], P.WIDTH['full'] * 0.42), gridspec_kw={'width_ratios': [1.45, 1]})`

## scripts/reconstruction/renderer_calibration_auto.py

- Zeile 48, `<module>`: `OUT = C.RECON_AUTO_OUT`
- Zeile 49, `<module>`: `CACHE = OUT / 'cache'`
- Zeile 66, `cached`: `path = CACHE / f'{name}.pkl'`
- Zeile 116, `linked_lines`: `kn = pickle.load(open(C.RECON_BATCH_OUT / Path(C.RECON_ORIGINAL).stem / 'cache' / 'calibration.pkl', 'rb'))['knots']`
- Zeile 148, `inside_length`: `out = []`
- Zeile 168, `classify`: `out = {}`
- Zeile 217, `pixel_chi2`: `out = []`
- Zeile 258, `export_3d`: `out = {'pixel_nm': C.RECON_PIXEL_NM, 'lambda_nm': float(C.RECON_LAMBDA_NM), 'variants': {}, 'chi2_px': extra}`
- Zeile 323, `main`: `noise = Noise(*pickle.load(open(HAND / 'noise.pkl', 'rb')))`
- Zeile 324, `main`: `lines = pickle.load(open(C.RECON_BATCH_OUT / Path(C.RECON_ORIGINAL).stem / 'cache' / 'centrelines.pkl', 'rb'))`
- Zeile 325, `main`: `hand_fin = pickle.load(open(HAND / f'final_{LAW}.pkl', 'rb'))`
- Zeile 183, `classify`: `out[c] = (ct, ctm, gauge, cal)`
- Zeile 232, `figure`: `(fig, axs) = plt.subplots(2, 3, figsize=(PL.WIDTH['full'], PL.WIDTH['full'] * 2 / 3 * image.shape[0] / image.shape[1] + 0.6))`
- Zeile 262, `export_3d`: `out['size_nm'] = [w * C.RECON_PIXEL_NM, h * C.RECON_PIXEL_NM]`
- Zeile 271, `export_3d`: `out['variants'][name] = rods`
- Zeile 287, `figure_links`: `(fig, axs) = plt.subplots(1, len(linked), figsize=(PL.WIDTH['full'], PL.WIDTH['full'] / len(linked) * h / w + 0.4), squeeze=False)`

## scripts/reconstruction/renderer_calibration_image.py

- Zeile 41, `<module>`: `OUT = C.RECON_IMG_OUT`
- Zeile 42, `<module>`: `CACHE = OUT / 'cache'`
- Zeile 57, `cached`: `path = CACHE / f'{name}.pkl'`
- Zeile 166, `evaluate`: `out = {'n_rods': len(rods), 'length_median_nm': float(np.median(L)), 'n_70nm': int((L >= C.FIBRE_MIN_NM).sum()), 'chi2_px': float(r2.mean()), 'chi2_windows': {str(k): float(r2[y0:y1, x0:x1].mean()) for k, (y0, y1, x0, x1) in windows.items()}, 'A0_at_top': float(g['A0']) * float(np.exp(-z_top / float(C.RECON_LAMBDA_NM))), 'sigma0': float(g['sigma0']), 'z_top_fit': z_top, 'depth_q10_q50_q90_nm': [float(np.interp(q, cdf, z[o])) - z_top for q in (0.1, 0.5, 0.9)], 'background_median': float(np.median(st['bg']))}`
- Zeile 208, `main`: `cl = C.RECON_BATCH_OUT / Path(C.RECON_ORIGINAL).stem / 'cache' / 'centrelines.pkl'`
- Zeile 180, `figure`: `(fig, axs) = plt.subplots(1, 3, figsize=(PL.WIDTH['full'], PL.WIDTH['full'] / 3 * image.shape[0] / image.shape[1] + 0.4))`

## scripts/reconstruction/run_pipeline.py


## scripts/reconstruction/sem_fibres_convergence.py

- Zeile 34, `main`: `out = ctx.root / C.FIBRE_READING`
- Zeile 35, `main`: `ck = pickle.load(open(out / 'checkpoint.pkl', 'rb'))`
- Zeile 37, `main`: `fib = pickle.load(open(out / 'fibres.pkl', 'rb'))[it]`

## scripts/reconstruction/sem_fibres_iterative.py

- Zeile 83, `resume`: `p = out / 'iterations.json'`
- Zeile 87, `resume`: `fibres_per_it = {int(k): v for k, v in pickle.load(open(out / 'fibres.pkl', 'rb')).items()}`
- Zeile 93, `resume`: `cp = out / 'checkpoint.pkl'`
- Zeile 122, `load_pair`: `root = C.FIBRE_OUT / f'{bse}__{se}'`
- Zeile 124, `load_pair`: `jdir = C.RECON_JOINT_OUT / f'{bse}__{se}'`
- Zeile 125, `load_pair`: `jsum = json.loads((jdir / 'joint_summary.json').read_text(encoding='utf-8'))`
- Zeile 126, `load_pair`: `jres = pickle.load(open(jdir / 'joint_result.pkl', 'rb'))`
- Zeile 128, `load_pair`: `(ctx.img_b, meta) = pipeline.load_image(C.RECON_BATCH_IN / f'{bse}.tif')`
- Zeile 135, `load_pair`: `bdir = C.RECON_BATCH_OUT / bse / 'cache'`
- Zeile 136, `load_pair`: `(a, b) = pickle.load(open(bdir / 'noise.pkl', 'rb'))`
- Zeile 140, `load_pair`: `cl = pickle.load(open(bdir / 'centrelines.pkl', 'rb'))`
- Zeile 141, `load_pair`: `keep = pickle.load(open(bdir / 'calibration.pkl', 'rb'))['keep']`
- Zeile 157, `load_pair`: `meta_out = {'pair': PAIR, 'pixel_nm': px, 'scale_c': jsum['scale_joint']['c'], 'D_vis_nm': jsum['scale_joint']['D_vis_nm'], 'D_fit': D_fit, 'mask_px': {k: int(v.sum()) for k, v in ctx.masks.items()}}`
- Zeile 168, `main`: `(root, jres, seg, state0, meta_out, D_fit) = (ctx.root, ctx.jres, ctx.seg, ctx.state0, ctx.meta_out, ctx.D_fit)`
- Zeile 185, `main`: `out = root / variant`

## scripts/reconstruction/sem_interactive.py

- Zeile 40, `<module>`: `OUT_ROOT = C.OUTPUT_ROOT / 'single_image'`
- Zeile 44, `<module>`: `PROFILES = {'CPT (nm)': {'unit': 'nm', 'u': 1.0, 'k': 1.0, 'suffix': '', 'd': (4, 20, 0.5, C.RECON_FIBRIL_THICKNESS_NM), 'link': (0, 120, 1, 0.0), 'min': (0, 400, 5, 0.0), 'max': (50, 1000, 10, C.FIBRE_MAX_NM)}, 'Lyo (µm)': {'unit': 'µm', 'u': 1000.0, 'k': C.LYO_STRAND_THICKNESS_NM / C.RECON_FIBRIL_THICKNESS_NM, 'suffix': '_lyo', 'd': (0.1, 5, 0.05, C.LYO_STRAND_THICKNESS_NM / 1000), 'link': (0, 60, 0.5, 0.0), 'min': (0, 300, 1, C.LYO_LENGTH_RANGE_NM[0] / 1000), 'max': (10, 400, 5, C.LYO_LENGTH_RANGE_NM[1] / 1000)}}`
- Zeile 549, `main`: `root = tk.Tk()`
- Zeile 64, `__init__`: `self.root = root`
- Zeile 67, `__init__`: `(self.image, self.rec, self.out_dir, self.name, self.path, self.pixel_manual) = (None, None, None, None, None, None)`
- Zeile 68, `__init__`: `(self.fib_cache, self.lines, self.lengths, self.dropped, self.runs) = ({}, [], np.zeros(0), np.zeros(0), [])`
- Zeile 136, `__init__`: `(self.fig, self.canvas) = ({}, {})`
- Zeile 239, `open_image`: `p = filedialog.askopenfilename(title='SEM-Bild (FEI-TIFF)', filetypes=[('TIFF', '*.tif *.tiff'), ('alle', '*.*')])`
- Zeile 258, `open_image`: `(self.path, self.name) = (Path(p), Path(p).stem)`
- Zeile 276, `reconstruct`: `(path, out, k, px) = (self.path, self.out_dir, self.P['k'], self.pixel_manual)`
- Zeile 289, `open_result`: `p = filedialog.askdirectory(title='Ordner einer Rekonstruktion (mit summary.json und cache/)')`
- Zeile 296, `open_result`: `s = json.loads((p / 'summary.json').read_text(encoding='utf-8'))`
- Zeile 299, `open_result`: `self.out_dir = p if p.parent == OUT_ROOT else OUT_ROOT / p.name`
- Zeile 326, `load_rec`: `(self.rec, self.fib_cache, self.runs) = (rec, {}, [])`
- Zeile 401, `draw_image`: `fig = self.fig['img']`
- Zeile 437, `draw_lengths`: `fig = self.fig['len']`
- Zeile 495, `show_pores`: `fig = self.fig['pores']`
- Zeile 140, `__init__`: `fig = Figure(figsize=(8, 6), dpi=100)`
- Zeile 143, `__init__`: `(self.fig[key], self.canvas[key]) = (fig, cv)`
- Zeile 194, `apply_profile`: `self.out_dir = OUT_ROOT / f"{self.name}{P['suffix']}"`
- Zeile 302, `open_result`: `f = Path(filedialog.askopenfilename(title=f.name, filetypes=[('TIFF', '*.tif *.tiff')]) or '-')`
- Zeile 306, `open_result`: `prof = p / 'profile.json'`
- Zeile 309, `open_result`: `self.path = f`
- Zeile 376, `update_model`: `self.fib_cache[link] = IA.fibrils(self.rec, link)`

## scripts/reconstruction/sem_joint_bse_se.py

- Zeile 39, `find_raw`: `p = glob.glob(str(C.SEM_DATA_ROOT / '**' / f'{name}.tif'), recursive=True)`
- Zeile 77, `crop_rods`: `(out, kn, eta) = ([], [], [])`
- Zeile 98, `run_pair`: `out = C.RECON_JOINT_OUT / (f'{bse}__{se}' + ('_crop' if crop else ''))`
- Zeile 101, `run_pair`: `(img_b, meta) = pipeline.load_image(C.RECON_BATCH_IN / f'{bse}.tif')`
- Zeile 106, `run_pair`: `bdir = C.RECON_BATCH_OUT / bse / 'cache'`
- Zeile 107, `run_pair`: `cl = pickle.load(open(bdir / 'centrelines.pkl', 'rb'))`
- Zeile 108, `run_pair`: `keep = pickle.load(open(bdir / 'calibration.pkl', 'rb'))['keep']`
- Zeile 109, `run_pair`: `ref = pickle.load(open(bdir / 'refit.pkl', 'rb'))`
- Zeile 110, `run_pair`: `(a, b) = pickle.load(open(bdir / 'noise.pkl', 'rb'))`

## scripts/reconstruction/sem_rod_batch.py

- Zeile 41, `_worker`: `out = C.RECON_BATCH_OUT / Path(path).stem`
- Zeile 56, `main`: `files = sorted((p for p in C.RECON_BATCH_IN.glob('*.tif')))`

## scripts/reconstruction/sem_rod_calibration_iter1.py

- Zeile 44, `<module>`: `OUT = C.RECON_ITER1_OUT`
- Zeile 45, `<module>`: `CACHE = OUT / 'cache'`
- Zeile 62, `cached`: `path = CACHE / f'{name}.pkl'`
- Zeile 89, `crossings`: `out = []`
- Zeile 292, `profile_scale`: `out = []`
- Zeile 163, `run_cv`: `out = {}`
- Zeile 165, `run_cv`: `out[test] = {'state': state(fo['fit']), 'start': fo['start'], 'history': [{k: v for k, v in h.items() if k != 'test_fit'} for h in fo['history']], 'test_state': state(fo['history'][-1]['test_fit'])}`

## scripts/reconstruction/sem_rod_full_image.py

- Zeile 44, `<module>`: `OUT = C.RECON_FULL_OUT`
- Zeile 45, `<module>`: `CACHE = OUT / 'cache'`
- Zeile 62, `cached`: `path = CACHE / f'{name}.pkl'`
- Zeile 76, `iteration1`: `load = lambda n: pickle.load(open(C.RECON_OUT / 'cache' / f'{n}.pkl', 'rb'))`

## scripts/reconstruction/sem_rod_full_recalibration.py

- Zeile 48, `<module>`: `OUT = C.RECON_FULL_OUT / C.RECON_FULL_RECAL_DIR`
- Zeile 49, `<module>`: `CACHE = OUT / 'cache'`
- Zeile 65, `cached`: `path = CACHE / f'{name}.pkl'`
- Zeile 119, `main`: `base_cache = C.RECON_FULL_OUT / 'cache'`
- Zeile 120, `main`: `cl = pickle.load(open(base_cache / 'centrelines.pkl', 'rb'))`
- Zeile 121, `main`: `prev = pickle.load(open(base_cache / f'fit_{law}.pkl', 'rb'))`
- Zeile 262, `fib_stage`: `out = {'fibrils': fib, 'n_cand': n_cand, 'n_links': n_links, 'lengths_fitframe': lengths}`
- Zeile 268, `fib_stage`: `out['lp2d_flat'] = FB.persistence([q for q in curves2 if q is not None and len(q) >= 30], dims=2)`
- Zeile 155, `cv_stage`: `out = {}`
- Zeile 159, `cv_stage`: `out['g_train'] = {k: float(v) for k, v in M.natural(law, gu_tr).items()}`
- Zeile 160, `cv_stage`: `out['gu_train'] = gu_tr.cpu().numpy()`
- Zeile 161, `cv_stage`: `out['S_train'] = f.evaluate()[1]['S']`
- Zeile 266, `fib_stage`: `out[f'lp3d_{name}'] = FB.persistence(curves, dims=3)`
- Zeile 167, `cv_stage`: `out[f'S_test_{name}'] = ft.evaluate()[1]['S']`

## scripts/validation/detection_vs_manual.py

- Zeile 33, `<module>`: `OUT = C.OUTPUT_ROOT / 'detection_test'`
- Zeile 70, `auto_lines`: `cache = OUT / 'cache' / f'{name}_centrelines.pkl'`
- Zeile 60, `auto_lines`: `cl = pickle.load(open(bd / 'centrelines.pkl', 'rb'))`
- Zeile 61, `auto_lines`: `keep = pickle.load(open(bd / 'calibration.pkl', 'rb'))['keep'] if (bd / 'calibration.pkl').exists() else None`
- Zeile 67, `auto_lines`: `cl = pickle.load(open(rd / 'cache' / 'centrelines.pkl', 'rb'))`
- Zeile 68, `auto_lines`: `keep = pickle.load(open(rd / 'cache' / 'calibration.pkl', 'rb'))['keep']`
- Zeile 133, `figure`: `(fig, axs) = plt.subplots(1, 2, figsize=(PL.WIDTH['full'], PL.WIDTH['full'] / 2 * h / w + 0.4))`
- Zeile 157, `main`: `orig = C.SEM_DATA_ROOT / f'{name}.tif'`
- Zeile 162, `main`: `(image, meta, auto, keep, src) = images[name]`
- Zeile 160, `main`: `(auto, keep, src) = auto_lines(name, image, meta)`

## scripts/validation/dummy_crop.py

- Zeile 36, `<module>`: `OUT = C.OUTPUT_ROOT / 'dummy_crop'`
- Zeile 44, `load`: `(image, meta) = PP.load_image(C.SEM_DATA_ROOT / f'{name}.tif')`
- Zeile 63, `run_variant`: `rods = json.loads((d / 'rods.json').read_text(encoding='utf-8'))['rods']`
- Zeile 64, `run_variant`: `cal = pickle.load(open(d / 'cache' / 'calibration.pkl', 'rb'))`
- Zeile 65, `run_variant`: `ref = pickle.load(open(d / 'cache' / 'refit.pkl', 'rb'))`
- Zeile 66, `run_variant`: `cl = pickle.load(open(d / 'cache' / 'centrelines.pkl', 'rb'))`
- Zeile 75, `crossings`: `cl = pickle.load(open(d / 'cache' / 'centrelines.pkl', 'rb'))`
- Zeile 76, `crossings`: `keep = pickle.load(open(d / 'cache' / 'calibration.pkl', 'rb'))['keep']`
- Zeile 77, `crossings`: `ref = pickle.load(open(d / 'cache' / 'refit.pkl', 'rb'))`
- Zeile 90, `snap`: `out = []`
- Zeile 162, `main`: `(res, out) = ({}, {'crop': str(C.DUMMY_CROP), 'image': name, 'origin_px': meta['crop_origin_px'], 'pixel_nm': meta['pixel_nm'], 'shape': list(sub.shape), 'n_hand': len(hand), 'variants': {}})`
- Zeile 112, `figure`: `(fig, axs) = plt.subplots(1 + len(tags), 4, figsize=(PL.WIDTH['full'], PL.WIDTH['full'] * 0.21 * (1 + len(tags))))`
- Zeile 169, `main`: `out['variants'][tag] = {'n_lines': len(cl), 'n_kept': int(np.sum(cal['keep'])), 'S': s['S'], 'chi2_per_bin': s['chi2_per_bin'], 'ncc': s['ncc'], 'renderer': s['renderer'], 'fwhm_median_nm': s['fwhm_median_nm'], 'n_x_crossings': len(xs), 'crossing_delta_fit': [abs(x['z'][0] - x['z'][1]) for x in xs], 'scale_c': s['scale_c'], 'visible_depth_nm': s['visible_depth_nm'], 'n_fibrils': s['n_fibrils']}`

## scripts/validation/position_refinement_test.py

- Zeile 32, `<module>`: `OUT = C.OUTPUT_ROOT / 'position_test'`
- Zeile 68, `figure`: `(fig, axs) = plt.subplots(1, len(sets), figsize=(PL.WIDTH['full'], PL.WIDTH['full'] / len(sets) * h / w + 0.4), squeeze=False)`
- Zeile 100, `main`: `(image, meta) = PP.load_image(C.SEM_DATA_ROOT / f'{name}.tif')`

## scripts/validation/renderer_transfer_test.py

- Zeile 33, `<module>`: `OUT = C.OUTPUT_ROOT / 'detection_test'`
- Zeile 45, `test_crop`: `(image, meta) = PP.load_image(C.SEM_DATA_ROOT / f'{name}.tif')`
- Zeile 72, `main`: `n013 = Noise(*pickle.load(open((C.RECON_ITER1_OUT if (C.RECON_ITER1_OUT / 'cache' / 'noise.pkl').exists() else C.RECON_OUT) / 'cache' / 'noise.pkl', 'rb')))`
- Zeile 63, `main`: `p = d / 'cache' / f'final_{law}.pkl'`

## scripts/validation/sem_synthetic_check.py

- Zeile 31, `<module>`: `OUT = C.RECON_BATCH_OUT.parent / 'Synthetisch'`
- Zeile 39, `main`: `out = OUT / name`
- Zeile 41, `main`: `ref_dir = C.RECON_BATCH_OUT / REF`
- Zeile 42, `main`: `s = json.loads((ref_dir / 'summary.json').read_text(encoding='utf-8'))`
- Zeile 43, `main`: `refit = pickle.load(open(ref_dir / 'cache' / 'refit.pkl', 'rb'))`
- Zeile 44, `main`: `(a, b) = pickle.load(open(ref_dir / 'cache' / 'noise.pkl', 'rb'))`
- Zeile 54, `main`: `net_path = out / 'cache' / 'network.pkl'`
