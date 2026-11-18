# Katalog tatsächlicher Skriptimplementierungen

Stand 2026-11-16: 47 Startdateien, 52 Varianten. [Verträge](../WORKFLOW_INVENTORY.md), [Matrix](../WORKFLOW_MIGRATION_MATRIX.md).

## scripts/analysis/data_chapter_crops.py

[Code](../scripts/analysis/data_chapter_crops.py)

Crops for the data chapter (user, 2026-11-10, docs/task_data_chapter_expansion.md, second and third message): the user's square crops

- crop_hand_drawn()
- batch_image(name)
- locate(crop, image)
- main()

## scripts/analysis/diameter_comparison.py

[Code](../scripts/analysis/diameter_comparison.py)

Fibril diameter comparison (user, 2026-11-10): the running fibril diameter 10 nm against 3, 7 and 14 nm, only for the mean pore size

- cfg_for(d)
- skeleton_network(d)
- row_of(d, s)
- main()

## scripts/diffusion/amsden_fit.py

[Code](../scripts/diffusion/amsden_fit.py)

Normalised D_eff / D0, anomalous exponent n and Amsden fit of the pore size, for the simulated cube and the measured

- simulate_groups(F, h, box, phi)
- main()

## scripts/diffusion/cube_complete_run.py

[Code](../scripts/diffusion/cube_complete_run.py)

Complete run on the calibrated cube (user, 2026-10-13): geometric cross-sections in x, y and z (pore = outside the

- cache(stage)
- spt_runs(F, h, box, phi)
- main()

## scripts/diffusion/cube_particles.py

[Code](../scripts/diffusion/cube_particles.py)

Cube defined by parameters, chosen particle sizes simulated through it (user, 2026-10-28). Parameters: the SIM_CUBE_* block of

- default_cfg()
- params(cfg)
- sigma_loc(d, spec)
- f_hydro(d_particle, phi, cfg)
- build_cube(cfg, out, net=None)
- run_particle(net, F, cube, d, spec, k, cfg, out)
- amsden(rows, key, err, r_f_nm=None)
- run(cfg, out, net=None)
- main()

## scripts/diffusion/cube_uncertainty.py

[Code](../scripts/diffusion/cube_uncertainty.py)

Uncertainty of the 3D pore sizes and of the diffusion of the calibrated cube: network realisations (UNC_SEEDS at

- points()
- run(kind, phi, lp, seed)
- main()

## scripts/diffusion/diffusion_match.py

[Code](../scripts/diffusion/diffusion_match.py)

Network matched to the measured particle diffusion (user, 2026-10-13): vary fibre volume fraction and fibril (contour)

- water_runs(nominal, d, D0)
- groups(disp, loc=0.0)
- run_point(phi, lc, maps, nominal)
- evaluate(pt, water, nominal, xs, dsz, meas)
- main()

## scripts/diffusion/diffusion_match_chapter.py

[Code](../scripts/diffusion/diffusion_match_chapter.py)

Network matched to the Amsden fit of the data chapter (user, 2026-10-27): fibril diameter 10 nm (CHAPTER_D_NM, variant

- user_amsden()
- dls()
- measured()
- spt_files(disp, sigma, seed)
- mean_se(a)
- point_name(d, phi, L, seed)
- run_point(d, phi, L, seed, meas, final=False)
- evaluate(pt, meas)
- best_phi(rows, meas)
- main()

## scripts/diffusion/diffusion_match_loc.py

[Code](../scripts/diffusion/diffusion_match_loc.py)

Does the measured localisation error explain the measured anomalous exponent? For selected networks of the diffusion

- main()

## scripts/diffusion/dynamic_scan.py

[Code](../scripts/diffusion/dynamic_scan.py)

Dynamic network scan (docs/task_dynamic_network.md, user 2026-10-13): Monte-Carlo jitter of the fibrils of the calibrated

- configs()
- one(args)
- load(path)
- main()

## scripts/diffusion/spt_comparison.py

[Code](../scripts/diffusion/spt_comparison.py)

Comparison of the simulated particle diffusion with the measured one (SPT, 20 mg/mL) and a diagnostic of the

- measured_spt()
- scan_point(phi, diameters)
- main()

## scripts/expansion/expansion_diffusion.py

[Code](../scripts/expansion/expansion_diffusion.py)

Diffusion through the expanded gel (user, 2026-11-10, docs/task_data_chapter_expansion.md: "dem Aufblähen wie die Partikel durch das

- on_grid(net, h=C.FIELD_H_NM)
- xi_summary(s, key)
- main()
- run_z()

## scripts/expansion/expansion_network.py

[Code](../scripts/expansion/expansion_network.py)

Artificial expansion of the network (user, 2026-11-10, docs/task_data_chapter_expansion.md), geometry part (hydrosim/expand.py).

- log(msg)
- jsonable(o)
- summarise_inventory(inv)
- image_curves(name)
- image_graph(name)
- cube_network()
- cube_graph(net)
- lambda_grid(extra)
- cube_lambdas(net)
- run_task(task)
- assemble_cube(net=None, Gc=None, inv_c=None, lams=None)
- main()

## scripts/expansion/expansion_z.py

[Code](../scripts/expansion/expansion_z.py)

Expansion of the reconstructed network along z only (user, 2026-11-11: "eine Version, in der nur z aufgebläht wird. Das ist plausibel.

- phi_inf(G)
- series(G, T, lam_star)
- main()

## scripts/figures/figures.py

[Code](../scripts/figures/figures.py)

Figures and the result workbook (consumer stage: reads caches only, never raw data, no refits).

- load(name)
- col(base, cat, suffix)
- fig_fit(sweep, ref)
- fig_refine(refine)
- _crop(a)
- _gray(ax, img, lo=0.5, hi=99.9)
- fig_sem(state, ref)
- matplotlib_cmap()
- _ref_row(row)
- fig_iou(state)
- pore_table(states, ref)
- fig_pores(table)
- fig_diffusion(states, dls)
- fig_ratio(states, table)
- fig_network(states)
- workbook(sweep, refine, ref, states, table)
- main()

## scripts/figures/figures_apartment_dummy.py

[Code](../scripts/figures/figures_apartment_dummy.py)

Figures of the apartment dummy (consumer of scripts/networks/apartment_dummy.py, reads OUTPUT_ROOT/apartment_dummy;

- load(name)
- floor(ax, img)
- main()

## scripts/figures/figures_data_chapter.py

[Code](../scripts/figures/figures_data_chapter.py)

Figures of the data chapter (user, 2026-11-10, docs/task_data_chapter_expansion.md); consumer, only reads:

- sidecar(name, data)
- render3d(tubes, clim, radius, spheres=(), box=None, size=1400, elev=40.0, azim=20.0, colors_=None, cmap=DEPTH_CMAP, zoom=1.0, rungs=(), opacity=1.0)
- smooth_line(P, sc, step=1.0, width=3)
- to_plot(P_nm)
- clip_runs(P, lo, hi, margin=0.0)
- sem_panel(ax, img, lo, hi, px_nm, bar_nm, label)
- img_panel(ax, img, label)
- depth_colorbar(fig, ax, clim, text='Depth below top layer (nm)')
- three_panels()
- colorbar_below(fig, ax, sm, label)
- fig_hand(A, M)
- rods_in_window(A, M, lo_nm, hi_nm, margin_nm)
- crop_figure(A, M, x0, y0, side_px, name, label_extra=None, crossings=None, rungs=False, local_depth=False, focus=None, label_dz=False)
- fig_ladder(M)
- fig_expanded_crop(M, info)
- fig_expansion()
- fig_expansion_diffusion()
- fig_diameter()
- crop_runs(X, st, inside)
- fig_expanded_crop_z(M, info)
- fig_expansion_z()
- main()

## scripts/figures/network_report.py

[Code](../scripts/figures/network_report.py)

Figures and workbook of the calibrated 20 mg/mL network (consumer stage: reads caches and result files only,

- cache(stage)
- measured()
- calibration()
- _crop(a)
- fig_sem(img_meas, img_syn, thr_meas, thr_syn, px)
- fig_calibration(cal, meas)
- fig_lp(cal, meas)
- fig_pores(geo, hyp_cube, hyp_meas, pores3d_meas)
- fig_diffusion(bd, geo, dls, spt)
- fig_network(net)
- run_calibrated()
- fig_sections(examples)
- fig_sections_pores(run, geo)
- fig_msd(run)
- run_complete()
- main(argv=None)

## scripts/figures/transport_report.py

[Code](../scripts/figures/transport_report.py)

Transport reports from existing result caches.

- run_particles()
- load(name)
- scan_figure(summ, meas)
- final_figure(summ, meas)
- table(summ, meas, finals)
- run_chapter()
- main(argv=None)

## scripts/historical_fits/network_states.py

[Code](../scripts/historical_fits/network_states.py)

Full pipeline for two network states (compute stage):

- dls_diameters()
- best_fit()
- sem_job(q, lp, seed)
- measure_job(image, truth_top, truth_through, low, high, prep)
- run_sem(name, q, lp, ref, acfs, pool, excl, app=None)
- write_stl(path, F, h, scale_mm_per_nm, name)
- run_cube(name, q, lp, diameters, excl)
- main()

## scripts/historical_fits/sem_parameter_fit.py

[Code](../scripts/historical_fits/sem_parameter_fit.py)

Fit of the network parameters against the measured SEM pore analysis (compute stage).

- load_reference()
- run_point(q, lp, seeds)
- score_table(df, ref)
- main()

## scripts/historical_fits/sem_parameter_refine.py

[Code](../scripts/historical_fits/sem_parameter_refine.py)

Refinement of the SEM fit (compute stage), after sem_parameter_fit.py showed that

- reference_preprocessing()
- run_point(q, lp, prep)
- scores(df, ref)
- main()

## scripts/networks/apartment_dummy.py

[Code](../scripts/networks/apartment_dummy.py)

Dummy cube (user, 2026-10-28): an apartment of rooms (3-17 m^2, 2.60 m high) connected by doors instead of fibrils, run through

- build()
- wall_area_cm2(pore)
- pores(plan, pore, F)
- run_bd(F, d, step, steps, seed)
- amsden_xi(rows, pore_out)
- main()

## scripts/networks/cube_calibration.py

[Code](../scripts/networks/cube_calibration.py)

Calibration of the network generator against the measured 20 mg/mL images (user, 2026-10-12: volume fraction as

- log(msg)
- measured_images()
- hypopy_keys(h, prefix)
- measured_rule()
- point_name(pt)
- run_point(pt)
- main()

## scripts/networks/cube_measured.py

[Code](../scripts/networks/cube_measured.py)

3D cube of the measured 20 mg/mL network and the original program on it (docs/task_network_from_sem.md;

- log(msg)
- done(msg)
- cached(name, fn)
- write_stl(path, G, h, scale_mm_per_nm, title)
- dls_diameters()
- main()

## scripts/pores/sem_rod_pores3d.py

[Code](../scripts/pores/sem_rod_pores3d.py)

3D pore sizes (largest inscribed sphere / local thickness) of the reconstructed 20 mg/mL CPT images,

- hypopy_values()
- main()

## scripts/pores/threshold_user_rule.py

[Code](../scripts/pores/threshold_user_rule.py)

HyPoPy with the threshold rule derived from the user's own thresholds (2026-10-13, config THRESH_USER_THRESHOLDS,

- d_vis(s)
- main()
- run_sensitivity()

## scripts/printing/cube_print.py

[Code](../scripts/printing/cube_print.py)

Printable cube of the calibrated 20 mg/mL network (user, 2026-10-13: rod diameter 4 mm, cube 20 x 20 x 20 cm,

- main()

## scripts/printing/cube_print_pores.py

[Code](../scripts/printing/cube_print_pores.py)

Printed cubes of the SEM-calibrated network PRINT_CUBE_STATE (user, 2026-10-16): edge PRINT_CUBE_EDGE_MM, scaled

- log(msg)
- pieces_in_window(net, lo, hi, margin)
- build(net, tag, s, edge_nm, origin, F_nm, t0)
- main()

## scripts/printing/sem_print_model.py

[Code](../scripts/printing/sem_print_model.py)

Printable STL of the reconstructed SEM image (user, 2026-10-16): base plate with the binary SEM image engraved

- log(msg)
- label_mask(width_mm, height_mm, pix, lines, bar_mm, bar_text)
- main()
- preview(out, lines, r, pillars, mask, lm, W, H, B, M, pix, lp, name)

## scripts/reconstruction/renderer_calibration_auto.py

[Code](../scripts/reconstruction/renderer_calibration_auto.py)

Renderer calibration on the AUTOMATIC centre lines (user, 2026-11-11: "das blaue ist wesentlich besser als das handgezeichnete.

- log(msg)
- cached(name, fn)
- state(fit)
- rebuild(st, cts)
- auto_crop(index, original, lines)
- linked_lines(lines, depth=None, image=None, max_nm=None)
- inside_length(crop)
- classify(crops, noise)
- alternate(full, masked, rounds)
- pixel_chi2(fit, noise)
- figure(index, image, hand, auto, noise, path)
- export_3d(path, variants, extra)
- figure_links(index, original, raw, linked, path)
- main()

## scripts/reconstruction/renderer_calibration_image.py

[Code](../scripts/reconstruction/renderer_calibration_image.py)

Renderer calibration on the WHOLE image 013 (user, 2026-11-13: "der unterschied ist nur marginal evtl ändert sich das mit einer

- log(msg)
- cached(name, fn)
- bin_image(img, f)
- make_rods(image, lines)
- build(image, noise, lines)
- calibrate(image, noise, lines)
- depths_only(image, noise, lines, gu)
- evaluate(image, noise, lines, st, windows)
- figure(image, sim, noise, title, path)
- main()

## scripts/reconstruction/report.py

[Code](../scripts/reconstruction/report.py)

Reconstruction reports with separate scientific profiles.

- load()
- figure(t, pores)
- run_final()
- crossings(res, pk)
- run_joint()
- main(argv=None)

## scripts/reconstruction/run_pipeline.py

[Code](../scripts/reconstruction/run_pipeline.py)

Main pipeline, in order: 2D SEM image -> 3D reconstruction -> 3D pore size -> final evaluation (scripts/README.md).

- main()

## scripts/reconstruction/sem_fibres_convergence.py

[Code](../scripts/reconstruction/sem_fibres_convergence.py)

Convergence check of the iterative fibre reconstruction: the last iteration of the variant FIBRE_READING (user,

- main()

## scripts/reconstruction/sem_fibres_iterative.py

[Code](../scripts/reconstruction/sem_fibres_iterative.py)

Iterative fibre reconstruction of one SEM image pair with the joint BSE + SE fit (user, 2026-10-15): FIBRE_ITERATIONS

- log(msg)
- record(ctx, fit, rods, it, label, out, extra)
- resume(out, FI, img_b, img_s, noise_b, noise_s, px, state0)
- load_pair()
- main()

## scripts/reconstruction/sem_interactive.py

[Code](../scripts/reconstruction/sem_interactive.py)

Interactive tool for one SEM image (user, 2026-10-26): open an image and reconstruct it in 3D (the method of

- segments(lines, cols=(0, 1), scale=1.0)
- main()

## scripts/reconstruction/sem_joint_bse_se.py

[Code](../scripts/reconstruction/sem_joint_bse_se.py)

Joint BSE + SE depth reconstruction (user, 2026-10-15): the T1 (BSE) and T2 (SE) images of the same scan share the

- find_raw(name)
- depth_scale(rods, knots, z_lines, D_fit)
- crop_window(shape, crop)
- crop_rods(rods, ref, window, shape)
- run_pair(bse, se, crop=None, swapped=False)
- main()

## scripts/reconstruction/sem_rod_batch.py

[Code](../scripts/reconstruction/sem_rod_batch.py)

Rod reconstruction on all CPT evaluation images (task docs/task_sem_rod_batch.md).

- log(msg)
- _worker(path)
- main()

## scripts/reconstruction/sem_rod_calibration_iter1.py

[Code](../scripts/reconstruction/sem_rod_calibration_iter1.py)

SEM rod renderer, iteration 1: calibration of the imaging model on segmented crops.

- log(msg)
- done(msg)
- cached(name, fn)
- state(fit)
- rebuild(st, cts)
- crossings(fit)
- main()
- profile_scale(fit, law, scale_tau=False)

## scripts/reconstruction/sem_rod_full_image.py

[Code](../scripts/reconstruction/sem_rod_full_image.py)

SEM rod renderer on the whole image 20mg_50nm_500kx_013 (task docs/task_sem_rod_full_image.md).

- log(msg)
- done(msg)
- cached(name, fn)
- iteration1()
- build_rods(lines, shape)
- g_tensor(law, gu)
- main()

## scripts/reconstruction/sem_rod_full_recalibration.py

[Code](../scripts/reconstruction/sem_rod_full_recalibration.py)

Whole image, step 2: renderer recalibrated on the whole image, model corrections, depth scale and

- log(msg)
- done(msg)
- cached(name, fn)
- free_gpu()
- tile_colour(shape)
- rod_colour(rods, shape)
- mean_z(rods, knots)
- prune(rods, knots, bg_field, g_nat, noise, spec)
- main()

## scripts/validation/detection_vs_manual.py

[Code](../scripts/validation/detection_vs_manual.py)

Automatic centre lines against the user's hand-drawn polylines (user, 2026-11-11: "wie läuft der Test nun auf dem neuen Bild?

- crops()
- locate(crop, image)
- auto_lines(name, image, meta)
- clip_to(xy, x0, y0, w, h)
- evaluate(hand, auto, keep, win, px)
- figure(img, hand, A, touch, keep, win, px, title, path)
- main()

## scripts/validation/dummy_crop.py

[Code](../scripts/validation/dummy_crop.py)

Dummy example: the whole reconstruction chain on one small real crop (user, 2026-11-11, DUMMY_CROP = "erster Test"/

- load()
- run_variant(tag, sub, meta, noise_ab, lines=None)
- crossings(tag, sub_shape, meta)
- snap(hand, sub, meta)
- figure(sub, meta, noise, hand, res, path)
- main()

## scripts/validation/position_refinement_test.py

[Code](../scripts/validation/position_refinement_test.py)

Position of the centre lines (user, 2026-11-11: "before changing the renderer we must improve the position of the rods - make

- cached_centrelines(name)
- clip_pieces(xy, shape, min_pts=8)
- summary(res)
- figure(sub, sets, title, path)
- main()

## scripts/validation/renderer_transfer_test.py

[Code](../scripts/validation/renderer_transfer_test.py)

Renderer of iteration 1 on crops of other images (user, 2026-11-11: "Evtl kannst du damit den Renderer Testen und verbessern").

- test_crop(path, k)
- main()

## scripts/validation/sem_synthetic_check.py

[Code](../scripts/validation/sem_synthetic_check.py)

End-to-end check with known truth (task docs/task_network_from_sem.md): generate a 3D network with the

- main()

