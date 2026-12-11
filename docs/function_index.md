# Funktionsindex der Bibliothek

Stand 15.11.2026: tatsächliche Implementierungen unter src/hydrosim; öffentliche Modulnamen bleiben hydrosim.*.

[Architektur](architecture.md) · [Migrationsnachweis](migration_2026-11-15/report.md)

## src/hydrosim/__init__.py

[Funktionscode](../src/hydrosim/__init__.py)

Package-Initialisierung


## src/hydrosim/apartment.py

[Funktionscode](../src/hydrosim/apartment.py)

Dummy geometry for the diffusion and pore tools (user, 2026-10-28): instead of fibrils an apartment of rooms connected by doors,

- class Plan
  - clear(self, r)
  - areas_m2(self)
- _split(rect, rng, a_min, a_max, side_min, t, h, p_stop, out)
- _overlap(a0, a1, b0, b1, W)
- candidates(plan, w_door, margin)
- _windings(n, doors)
- _percolates(n, doors)
- make_plan(W, t, a_min, a_max, side_min, w_door, margin, p_stop, p_extra, h, seed)
- voxels(plan, h, h_room, h_door, t_slab)
- distance_field(pore, h, pad)

## src/hydrosim/config.py

[Funktionscode](../src/hydrosim/config.py)

Configuration of the hydrogel network simulation: paths, physical parameters and

- polymer_volume_fraction(concentration_mg_per_ml: float=CONCENTRATION_MG_PER_ML, density_g_per_cm3: float=POLYMER_DENSITY_G_PER_CM3)
- stokes_einstein_nm2_per_s(diameter_nm: float)

## src/hydrosim/diffusion.py

[Funktionscode](../src/hydrosim/diffusion.py)

Diffusion of spherical particles through the periodic network (GPU, numba CUDA).

- _trilinear(F, x, y, z, h, nx, ny, nz)
- _bd(pos, img, steps, target, F, h, L, a, sigma, safety, max_sub, max_iter, states, rejected, path_check)
- _place(pos, F, h, L, a, states, max_try, ok)
- simulate(F, h, box, diameter_nm, n_particles=C.BD_N_PARTICLES, total_steps=3000000, n_records=40, sigma=C.BD_SIGMA_NM, safety=C.BD_SAFETY, max_sub=C.BD_MAX_FREE_SUBSTEPS, seed=1, max_iter=4000, verbose=False, records=None, path_check=0.0)
- d_eff_ratio(res, fit_from=0.25, n_boot=200, seed=0)
- brinkman_factor(diameter_nm, phi, fibril_radius_nm)

## src/hydrosim/dynamic.py

[Funktionscode](../src/hydrosim/dynamic.py)

Dynamic network (docs/task_dynamic_network.md, user 2026-10-13): Metropolis Monte Carlo of fibril beads and spheres in

- _mi(d, L)
- _dist2(p, q, L)
- _cell_of(p, L, nc)
- _cell_insert(c, i, head, nxt, prv, cell)
- _cell_remove(i, head, nxt, prv, cell)
- _bend(pos, prev, nxt_b, j, L, kappa)
- _excluded(i, j, chain, idx, excl)
- _run(pos, rad, chain, idx, prev, nxt_b, bonds, sph, sR, L, kappa, tmin, tmax, gap, p_open, p_form, jitter, sstep, sweeps, rec_every, excl, seed, sph_unw, bead_unw, nc, head, cnext, cprev, cell)
- beads_from_network(net, b=C.DYN_BEAD_NM)
- initial_bonds(pos, rad, chain, idx, box, gap=C.DYN_BOND_GAP_NM, excl=None, maxb=C.DYN_MAX_BONDS)
- place_spheres(pos, rad, box, diameters_counts, rng, max_try=200000)
- run(net, jitter_nm, p_open, sphere_counts, sweeps, rec_every, seed, sphere_step=C.DYN_SPHERE_STEP_NM, lp_nm=None, b=C.DYN_BEAD_NM)
- run_arrays(pos, rad, chain, idx, prev, nxt, bonds, excl, sph, sR, box, jitter_nm, p_open, sweeps, rec_every, seed, sphere_step, kappa, b=C.DYN_BEAD_NM, gap=C.DYN_BOND_GAP_NM, p_form=C.DYN_P_FORM)
- tamsd(traj, max_lag)
- tamsd_analysis(results, diameter_nm, lag_window=(0.05, 0.25))
- msd_analysis(res, diameter_nm, fit_window=(0.3, 1.0))

## src/hydrosim/expand.py

[Funktionscode](../src/hydrosim/expand.py)

Artificial expansion of a fibril network (user, 2026-11-10, docs/task_data_chapter_expansion.md). Purely geometric: no interaction

- resample_chain(P, step)
- _min_image(v, box)
- class Graph
  - n_chains(self)
  - chain(self)
  - chains(self, X=None)
  - d_ref(self)
- find_junctions(X, starts, contact_nm, step, box=None)
- build(curves, radii, contact_nm, step=None, box=None, bounds=None, anchor_margin=None, scales_nm=None, volume0=None)
- topology(G: Graph)
- junction_nodes(G: Graph)
- inventory(G: Graph, T=None)
- volume_fraction(G: Graph, X, lam)
- _parts(X, T, G, lam)
- _weights(T, w)
- _residual_vector(p, wf)
- _terms(p, T, G, wf)
- _jacobian(p, T, G, wf, nbead)
- _gradient(p, T, G, wf, r, nbead)
- energy(G: Graph, T, X, lam, w)
- _solve(G, T, X, lam, w, max_iter)
- expand(G: Graph, lams, weights, T=None, step=None, max_iter=None, log=None, device=None)
- metrics(G: Graph, T, X, lam, weights=None)
- to_network(G: Graph, X, lam, params, kind='fibril')
- expand_z(G: Graph, lam_z, T=None)
- volume_fraction_z(G: Graph, X, lam_z)
- lambda_z_for_phi(G: Graph, phi_target, T=None, lo=1.0, hi=40.0, tol=0.0001)
- metrics_z(G: Graph, T, X, lam_z)
- to_network_z(G: Graph, X, lam_z, params, kind='fibril')

## src/hydrosim/field.py

[Funktionscode](../src/hydrosim/field.py)

Exact distance-to-surface field of a periodic network on a regular grid (GPU, numba CUDA).

- _splat(ax, ay, az, bx, by, bz, rad, nx, ny, nz, h, r_cut, field, first)
- capsules(net: Network, step=None)
- distance_field(net: Network, h: float, r_cut: float, batch=4096)
- field_with_full_range(net: Network, h: float, r_cut: float, max_r_cut: float)
- full_field(net: Network, h: float, r_near: float=16.0, chunk=2000000)

## src/hydrosim/geometry.py

[Funktionscode](../src/hydrosim/geometry.py)

Pore geometry of the 3D network from the exact distance field F (field.py).

- lt_radii(r_max, fine_step=0.5, fine_max=16.0, growth=1.04)
- _dist_to_set_periodic(core, h, pad, threads)
- local_thickness_3d(F, h, threads=16)
- spanning(mask)
- spanning_fraction(F, a)
- throat_radius(F, tol=0.05)
- summary(F, h, length_density_nm2, particle_diameters_nm)
- pore_network(F, h, sigma=0.4, r_max=4, exclude_border=True)

## src/hydrosim/hypopy_bridge.py

[Funktionscode](../src/hydrosim/hypopy_bridge.py)

Access to HyPoPy (repository ../HyPoPy, imported read-only, never modified).

- write_sem_tiff(path, image_u16, pixel_nm)
- cleaned_mask(image, threshold, bright=False)
- shape_summary(mask, pixel_um)
- hypopy_metrics(image, low, high, pixel_um, bright=False, shapes=True)
- run_batch(source, names, thresholds, out_root, prefix)
- cross_sections(F, h, positions=C.CUT_POSITIONS_NM, verbose=True)

## src/hydrosim/network.py

[Funktionscode](../src/hydrosim/network.py)

Fibrillar hydrogel network in a periodic block, in nm. Port of the printable network

- wrap(x, box)
- min_image(v, box)
- _normalize(v)
- bezier(p0, p1, p2, p3, step)
- resample(line, step)
- class NetworkParams
- class Network
  - box(self)
  - spheres(self, spacing=C.SPHERE_SPACING_NM)
  - segments(self, step=C.STEP_NM)
  - total_length_nm(self)
- grow_fibrils(rng, p: NetworkParams, n, radii)
- closest_segments(a0, a1, b0, b1)
- adhere_crossings(p: NetworkParams, fibrils, radii)
- _tangent(fibrils, c, i)
- _perp_towards(q, tq, target)
- connect_free_ends(p, fibrils, radii, tree, owner, index, unwrapped)
- contact_bridges(p, radii, tree, owner, index, unwrapped)
- _components(n, edges, skip=None)
- _cut_edges(n, edges)
- reinforce(p, fibrils, radii, owner, index, unwrapped, edges)
- measure_volume_fraction(net: Network, n_points=2000000, seed=0)
- _build_once(p: NetworkParams, n: int)
- build_network(p: NetworkParams, max_iter=8, verbose=True)

## src/hydrosim/plotting.py

[Funktionscode](../src/hydrosim/plotting.py)

Figure helpers following Styleguide_Figures_Dissertation.md (v2) of Hydrogel-Data-Analysis:

- style()
- size_color(dls_label_nm, dls_map)
- add_log_minor_ticks(ax, axis='both')
- panel_label(ax, text, x=0.03, y=0.97, color='black')
- scalebar(ax, length_px, label, color='white', pad=0.04, height_frac=0.012)
- save(fig, path)

## src/hydrosim/printing/printmodel.py

[Funktionscode](../src/hydrosim/printing/printmodel.py)

Printable model of a reconstructed SEM image (user, 2026-10-16): a base plate with the binary SEM image engraved, a

- resample_polyline(p, step)
- class Grid
  - __init__(self, lo, hi, h)
  - full(self, value)
- tubes_sdf(grid, lines, radius, F=None, step=None)
- interval_sdf(v, a, b)
- box_sdf(grid, lo, hi)
- mask_sdf_2d(grid, mask, x0, y0, pix)
- extrude(grid, d2, z0, z1)
- cylinder_sdf(grid, xy, r, z0, z1)
- fibre_groups(lines, radius, plate_z, overlap, step=0.1)
- surface(F, grid)
- write_stl(path, verts, faces, title)
- stamp_cylinder(F, grid, xy, r, z0, z1)
- weld(verts, faces, tol=0.0001)
- sink_for_groups(lowest_z, n, floor, radius, overlap, margin=0.2)
- fill_cavities(F, h)

## src/hydrosim/recon/__init__.py

[Funktionscode](../src/hydrosim/recon/__init__.py)

SEM reconstruction: actual initialization, rendering, depth-fit and uncertainty modules; see README.md.


## src/hydrosim/recon/backend_full.py

[Funktionscode](../src/hydrosim/recon/backend_full.py)

Shared whole-image tensor state and tensor construction. Tile workers update DEVICE here.

- _t(a, dtype=DT)

## src/hydrosim/recon/centerlines.py

[Funktionscode](../src/hydrosim/recon/centerlines.py)

Automatic XY centre lines of the fibrils in a whole SEM image (no manual segmentation).

- ridge_strength(image, scale=None, normals=False)
- ridge_core(R, v)
- noise_ridge_level(noise, level, scale=None, shape=(512, 512), seed=0)
- _neighbours(sk, y, x)
- _order_chain(pixels)
- skeleton_branches(mask)
- _direction(chain, at_start, n=10)
- prune_spurs(branches, min_len)
- merge_close_junctions(branches, junctions, max_len)
- link_through_junctions(branches, junctions, cos_min)
- split_at_kinks(chains, half_window_px, max_angle_deg)
- bridge_gaps(chains, max_gap, cos_min, lateral_px=None)
- refine(chain_rc, image, step_px=None, smooth_px=None, max_shift=None)
- extract(image, noise, log=print)
- compare_to_manual(rods, manual, tol_px=3.0)

## src/hydrosim/recon/data.py

[Funktionscode](../src/hydrosim/recon/data.py)

Segmented SEM crops: pixels, centre lines and the fixed pixel geometry of every rod.

- class Rod
- class Crop
  - shape(self)
- crop_files()
- read_polylines(path)
- resample(xy, step)
- _leaves(p, shape, tol)
- knot_count(length_nm)
- spline_basis(knots, s, deriv=0)
- pixel_geometry(line_nm, s_line, shape, pixel_nm)
- pixel_geometry_window(line_nm, s_line, shape, pixel_nm, window_nm)
- build_rod(crop_index, roi_index, xy, shape, pixel_nm, window_nm=None, n_knots=None)
- original_image()
- load_crop(index, original=None, rois=None)
- select_isolated_rods(crop, n=2)

## src/hydrosim/printing/fibres_iter.py

[Funktionscode](../src/hydrosim/printing/fibres_iter.py)

Iterative fibre reconstruction from the joint BSE + SE depth fit (user, 2026-10-15): as few fibres as possible, every

- chain_units(units, link, accept=None)
- bright_bridge(image, rel, smooth_px=2.0, end_px=6.0, quantile=0.1)
- length_nm(xy_px, px_nm)
- split_long(chain, px_nm, max_nm)
- extend_to_min(chain, px_nm, min_nm, shape, z_deep)
- fixed_mask(rods, shape)
- residual_stats(img, sim, noise, masks)
- build_fibre_rods(chains, shape, px_nm)
- fibre_units(rods, knots)
- metrics(fit: JT.JointFit, rods, px_nm)
- make_fit(img_b, img_s, noise_b, noise_s, rods, knots0, state, eta0=None)
- prune(fit: JT.JointFit, rods, n_bins, log=print)

## src/hydrosim/recon/fibrils.py

[Funktionscode](../src/hydrosim/recon/fibrils.py)

Fibrils from rod segments: segments end at junctions and gaps (centerlines.py); here segments whose

- rod_ends(rods, z_lines, sd, n_dir=None)
- link(rods, z_lines, sd, link_px=None, cos_min=None, dz_nm=None, accept=None)
- fibril_geometry(fib, rods, z_lines, px_nm)
- resample_3d(xy, z, step)
- tangent_correlation(curves, step=1.0, tan_nm=2.0, max_ds=60.0, dims=3)
- persistence(curves, dims, fit_nm=None, n_boot=200, seed=0, tan_nm=2.0)

## src/hydrosim/recon/initial_guess.py

[Funktionscode](../src/hydrosim/recon/initial_guess.py)

Crop initial estimates: measured brightness, background and depth scene (original CPU convention).

- rod_brightness(ct: CropTensors)
- background_start(ct: CropTensors)
- start_scene(ct, spec, g_nat, b0=None)

## src/hydrosim/recon/initial_guess_full.py

[Funktionscode](../src/hydrosim/recon/initial_guess_full.py)

Whole-image initial depth/background estimates; actual implementation, no optimization.

- start_values(si: SparseImage, spec, g_nat)

## src/hydrosim/recon/interactive.py

[Funktionscode](../src/hydrosim/recon/interactive.py)

Post-processing of one reconstructed SEM image (result folder of pipeline.run_image) for the interactive tool

- class Recon
  - load(cls, img_dir)
  - size_nm(self)
  - d_ref_nm(self)
- reconstruct(path, out_dir, unit_scale=1.0, log=print, pixel_nm=None)
- depth_factor(d_nm, z_factor, d_ref_nm=None)
- fibrils(rec, link_nm)
- _length(p)
- polylines(rec, fibs, factor, max_len_nm=None)
- pores(rec, lines, factor, d_nm, window_nm=None, h=None)

## src/hydrosim/printing/joint.py

[Funktionscode](../src/hydrosim/printing/joint.py)

Joint depth fit of two simultaneously acquired detector images of the same scan (T1 = BSE, T2 = SE; FEI dual

- clip_lines(lines_px, z_lines, window, px_nm, min_nm)
- class JointFit
  - __init__(self, si_b, si_s, spec, knots, bg_b, bg_s, eta, gu_b=None, gu_s=None, g_b=None, g_s=None, q=1.0, fit_globals=True, fit_q=True, fit_eta=True, vis=True)
  - pack(self)
  - unpack(self, x)
  - globals_(self, gu_b, gu_s)
  - objective(self, x, detail=False)
  - part(self, x, which)
  - optimise(self, max_iter=1000, log=print)
  - q(self)
  - evaluate(self)

## src/hydrosim/recon/model.py

[Funktionscode](../src/hydrosim/recon/model.py)

Rod model and renderer parameters.

- natural(spec, gu)
- unconstrained(spec, values, device='cpu')
- natural_jacobian(spec, gu)
- scale(spec, g=None)
- brightness(spec, g, z)
- depth_from_brightness(spec, g, ratio)
- start_values(spec, A0, k)
- class Scene
  - clone(self)

## src/hydrosim/recon/optimize.py

[Funktionscode](../src/hydrosim/recon/optimize.py)

Crop z placement and renderer calibration: Fit, L-BFGS and alternating/cross-validation loops.

- class Fit
  - __init__(self, spec, cts, gu, scenes, gauge)
  - z_ref(self, scenes)
  - objective(self, gu, scenes, detail=False)
  - normalise_gauge(self)
  - evaluate(self)
  - pack(self, free_global, fit_scene, gu=None, scenes=None)
  - unpack(self, x, free_global, fit_scene)
  - optimise(self, free_global, fit_scene, max_iter=400)
  - n_global(self)
  - z_step(self, hops=True)
  - renderer_step(self)
  - joint_step(self, free_global=None)
- lbfgs(fun, x0, max_iter=400)
- start_fit(spec, cts, k0)
- natural_numpy(spec, gu)
- fit_test(spec, gu, ct, hops=True)
- calibrate(spec, cts, rounds=None, test_ct=None, log=print, label='')
- cross_validate(spec, cts_by_crop, log=print)

## src/hydrosim/recon/pipeline.py

[Funktionscode](../src/hydrosim/recon/pipeline.py)

Reconstruction of one SEM image, the method of the whole image 013 (sem_rod_full_image.py +

- set_pixel_size(px_nm)
- tiff_pixel_nm(t)
- load_image(path, pixel_nm=None)
- _wq(x, w, q)
- run_image(path, out_dir, log=print)
- run_array(image, meta, out_dir, log=print, path=None)
- _figures(out_dir, image, rods2, z_lines, z_top, c, D_vis, fb, sim, noise)

## src/hydrosim/recon/pores3d.py

[Funktionscode](../src/hydrosim/recon/pores3d.py)

3D pore sizes of a reconstructed SEM slab: local thickness (largest inscribed sphere, Hildebrand &

- slab_field(rods, width_nm, height_nm, depth_nm, h, radius, z_top_pad=None)
- local_thickness(F, h)
- analyse(rods, width_nm, height_nm, D_vis, h=None, radius=None, margin=None)
- rods_3d(img_dir, window_nm=None)

## src/hydrosim/recon/position.py

[Funktionscode](../src/hydrosim/recon/position.py)

Position of the centre lines: lateral shift of every rod that fits the image best (user, 2026-11-11: "before changing the

- design(rods, delta, sigma)
- shift_line(xy, delta_px)
- fit_position(image, lines, var, pixel_nm)

## src/hydrosim/recon/renderer.py

[Funktionscode](../src/hydrosim/recon/renderer.py)

Differentiable renderer: rods with depth profile z(s) -> expected SEM counts (PyTorch).

- _t(a, dtype=DT)
- _phi_cdf(x)
- class Noise
  - var(self, mean)
- class CropTensors
  - __init__(self, crop, noise: Noise, rod_ids=None)
  - _profile_bins(self, rods)
  - _window(self, rods)
  - z_line(self, knots)
  - set_gauge_rods(self, rods)
  - z_gauge(self, knots)
- _quadrature(n)
- rod_terms(spec, g, z, d, n_nodes=C.RECON_QUAD_NODES)
- render(ct: CropTensors, spec, g, scene, z_ref, tau=C.RECON_ORDER_TAU_NM, n_nodes=C.RECON_QUAD_NODES, return_parts=False)

## src/hydrosim/recon/renderer_sparse.py

[Funktionscode](../src/hydrosim/recon/renderer_sparse.py)

Whole image with many rods: sparse version of renderer.py and score.py (GPU).

- class SparseImage
  - __init__(self, image, rods, noise, valid=None, free=None, core=None)
  - _pairs(self, e_pix, absd)
  - _profile_bins(self, rods, e_pix, e_rod, e_d, e_s, e_u0, e_u1)
  - _bg_grid(self)
  - bg_field(self, grid)
  - z_line(self, knots)
- width_factor(eta)
- render(si: SparseImage, spec, g, knots, bg_grid, tau=C.RECON_ORDER_TAU_NM, eta=None, vis=False)
- _gauss_kernel(sigma, device)
- smooth(img, sigma=C.RECON_SMOOTH_PX)
- sobel(img)
- components(si: SparseImage, sim, knots, bg_grid, obs_smooth=None)

## src/hydrosim/recon/report.py

[Funktionscode](../src/hydrosim/recon/report.py)

Outputs of iteration 1: figures (style guide via hydrosim/plotting.py), one JSON per crop and

- _img(ax, im, title, cmap='gray', vmin=None, vmax=None)
- _lines(ax, crop, labels=True)
- _scalebar(ax, crop, nm=10.0)
- fig_segmentation(out, crops)
- _sim(fit, i)
- fig_crop(out, tag, fit, i, zl, test_zl=None, draws=None, title='')
- fig_profiles(out, fit, tag)
- fig_cv(out, results)
- _interval(x, dF, thr)
- fig_profile_likelihood(out, unc, law)
- _rod_json(e, scale)
- write_all(out, results, cts, rebuild, log)
- crops_name(ct)
- _jd(o)
- write_model3d(out, results, fit, zl, c4)
- _fmt_ci(ci)
- write_report(out, results, fit, zl, comps, renderer, prof_ci, rod_ci, c4, lap, scale)

## src/hydrosim/recon/report_batch.py

[Funktionscode](../src/hydrosim/recon/report_batch.py)

Overview over all CPT images (scripts/reconstruction/sem_rod_batch.py): summary.csv, figures, report.md (German).

- _conc(name)
- _mag(name)
- _f(v, fmt='{:.1f}')
- write(out, results, log)
- rod_depth_lines(img_dir)
- fig_depth_statistics(out, names)
- network_statistics(out, names, contact_factor=1.5, arm_nm=5.0, edge_nm=20.0)
- connectivity(out, names, factors=(1.0, 1.5, 2.0))

## src/hydrosim/recon/report_full.py

[Funktionscode](../src/hydrosim/recon/report_full.py)

Outputs for the whole image (scripts/reconstruction/sem_rod_full_image.py): figures, rods.json / rods.csv,

- _gray(ax, image, extent=None)
- fig_centrelines(out, image, cl)
- rod_profiles(si, knots, cov, draws, D)
- _z_at(r, knots, s_rel_nm)
- compare_iteration1(si, knots, cl)
- fig_images(out, image, sim, si)
- image_frame(prof, D, q=0.01)
- fig_depth_map(out, image, prof, D)
- fig_depth_distribution(out, prof, D)
- fig_compare(out, rows)
- write_all(out, image, si, fit, sim, comp, cl, unc, law, g_nat, log, tiled=None)

## src/hydrosim/recon/report_full_text.py

[Funktionscode](../src/hydrosim/recon/report_full_text.py)

report.md for the whole image (German, language of the user); numbers from report_full.py.

- _wq(x, w, q)
- write_report(out, cl, si, comp, unc, prof, rows, law, g_nat, D, z_top, fac, res, tiled=None)

## src/hydrosim/recon/report_recal.py

[Funktionscode](../src/hydrosim/recon/report_recal.py)

Outputs of the whole-image recalibration (scripts/reconstruction/sem_rod_full_recalibration.py): figures, JSON,

- _gray(ax, image)
- _wq(x, w, q)
- write_all(out, image, rods_all, keep, rods, k2, rods2, cv, fin, ref, unc, sc, fb, g1, g, law, noise, z_rod, sd_stat, sd_rend, sd_tot, widths, d_data, log)

## src/hydrosim/recon/report_text.py

[Funktionscode](../src/hydrosim/recon/report_text.py)

Fixed text blocks of report.md (German, language of the user); numbers come from report.py.

- determinability(results, scale, law)

## src/hydrosim/recon/scale.py

[Funktionscode](../src/hydrosim/recon/scale.py)

Depth scale (visible depth D) from the crossings of the fibrils.

- _pdf(delta, c, f, g, d, s)
- nll(theta, delta, s, d)
- fit(delta, s, d, c0=1.0)
- x_crossings(rods, knots, min_arm_nm=5.0, tol_px=0.5)

## src/hydrosim/recon/score.py

[Funktionscode](../src/hydrosim/recon/score.py)

Score of a rendered crop against the measured crop.

- _gauss_kernel(sigma)
- smooth(img, sigma=C.RECON_SMOOTH_PX)
- sobel(img)
- profile_means(ct: CropTensors, sim)
- prior(ct: CropTensors, scene, lp=C.RECON_PRIOR_LP_NM)
- components(ct: CropTensors, sim, scene)
- as_floats(comp)

## src/hydrosim/recon/synthetic.py

[Funktionscode](../src/hydrosim/recon/synthetic.py)

Synthetic SEM image of a generated 3D network with the calibrated rod renderer (whole-image model):

- network_pieces(net: Network, z0, D_vis, fov_nm, step=0.5, margin_nm=None, kinds=('fibril', 'end'))
- rods_from_pieces(pieces, shape, pixel_nm, min_len_px=4.0)
- render_image(rods, truth, shape, noise, g, c, z_top, bg, eta=None, seed=0)
- scene(net: Network, ref_name, seed, D_vis=None, z0=None)

## src/hydrosim/recon/tiles.py

[Funktionscode](../src/hydrosim/recon/tiles.py)

Tiled fit of the whole image: the image is cut into tiles that are fitted independently and in

- assign(rods, shape, tile_px)
- _cut_rod(r, y0, y1, x0, x1, w_full)
- tile_jobs(image, rods, knots, bg_field, tile_px, halo_px)
- _run_tile(job, spec, g_nat, noise_ab, max_iter, threads, device='cpu')
- tiled_fit(image, rods, noise, spec, g_nat, knots, bg_field, tile_px=None, halo_px=None, sweeps=None, workers=None, max_iter=400, device='cpu', log=print)

## src/hydrosim/recon/truthcheck.py

[Funktionscode](../src/hydrosim/recon/truthcheck.py)

Comparison of a reconstruction of a synthetic image (synthetic.py) with its known truth: depth error of

- compare(out_dir, match_px=2.0)

## src/hydrosim/recon/uncertainty.py

[Funktionscode](../src/hydrosim/recon/uncertainty.py)

Crop-fit uncertainty: Hessian/Laplace, depth profiles, profile likelihood and renderer draws.

- flat_all(fit)
- hessian(fit)
- laplace(fit, scene_only=False)
- global_uncertainty(fit, lap)
- z_lines(fit, cov=None, offset=0)
- profile_global(fit, name, values, log=print)
- rod_mean_depth(fit, scenes, crop_pos, rod_k)
- profile_rod_offset(fit, crop_pos, rod_k, shifts, stiff_nm=0.02)
- renderer_draws(spec, gu, cov_u, ct, n=C.RECON_RENDERER_SAMPLES, seed=0)

## src/hydrosim/recon/z_placement.py

[Funktionscode](../src/hydrosim/recon/z_placement.py)

Whole-image depth/background fit, optional renderer calibration and conditional covariance.

- class FullFit
  - __init__(self, si, spec, g, knots, bg_grid, eta=None, fit_eta=False, gu=None, fit_globals=False, vis=False, fit_bg=True, fit_knots=True, k_fixed=None)
  - pack(self)
  - unpack(self, x)
  - renderer(self, gu)
  - objective(self, x, detail=False)
  - optimise(self, max_iter=2000, log=print)
  - evaluate(self)
  - hvp(self, v)
- block_covariance(fit: FullFit, groups, log=print)
- colour_groups(rods, shape, reach_nm=10.0)

## src/hydrosim/reference.py

[Funktionscode](../src/hydrosim/reference.py)

Measured reference: HyPoPy run Porenanalyse_Auswertungsbilder_20261008_205336 (chosen by

- find_raw(name: str)
- select_reference()
- acf(image, max_lag=40)
- noise_model(image, n_bins=24)
- appearance_stats(image)
- analyse_reference(verbose=True)
- batch_unthresholded_prepare(path)

## src/hydrosim/segmentation.py

[Funktionscode](../src/hydrosim/segmentation.py)

Geometry-informed thresholds of the two HyPoPy categories (user, 2026-10-12): the

- iou(a, b)
- calibrate_threshold(image, truth, n_coarse=64, n_fine=48)
- rule_mask(lines, shape, pixel_nm, radius_nm, max_depth_nm, spacing_px=0.25)
- hypopy_by_rule(image, lines, pixel_nm, radius_nm=None, through_nm=None, first_nm=None, shapes=True)
- reconstructed_rule_depths(summary)
- hypopy_by_user_rule(image, lines, pixel_nm, D_vis_nm, shapes=False)

## src/hydrosim/sem.py

[Funktionscode](../src/hydrosim/sem.py)

Simulated SEM image of a cross-section through the network (CPT sample, 350k x class).

- class DepthMap
- _cast_kernel(x, y, r, zr, pixel_nm, h, w, visible_depth, depth, cos_t)
- cast_depth(net: Network, z0: float, pixel_nm=C.SEM_PIXEL_NM, shape=C.SEM_SHAPE, visible_depth=C.SEM_VISIBLE_DEPTH_NM)
- signal(dm: DepthMap, visible_depth=C.SEM_VISIBLE_DEPTH_NM, gamma=C.SEM_DEPTH_EXPONENT, sec_max=C.SEM_EDGE_SEC_MAX)
- truth_masks(dm: DepthMap, visible_depth=C.SEM_VISIBLE_DEPTH_NM, top_depth=C.SEM_TOP_LAYER_DEPTH_NM)
- class Appearance
- _acf_shape(image, max_lag)
- calibrate_appearance(signals, ref_table, ref_acfs, max_lag=8, sigmas=np.arange(0.5, 10.01, 0.1))
- form_image(s, app: Appearance, rng)

## src/hydrosim/spt.py

[Funktionscode](../src/hydrosim/spt.py)

Simulated single-particle tracking in the network, evaluated exactly as the measured SPT data.

- _analysis(name='perform_msd_analysis')
- steps_per_frame(D0_nm2_s, f_hydro, fps, sigma=C.BD_SIGMA_NM)
- simulate_tracks(F, h, box, diameter_nm, D0_nm2_s, f_hydro, fps, n_frames, n_particles, seed=1, exposure_s=0.0, n_sub=C.SPT_BLUR_SUBSTEPS)
- tracks_dataframe(disp_nm, mpp_um, loc_sd_nm=0.0, seed=0)
- analyse(df, mpp_um, fps)
- analyse_blur(df, mpp_um, fps, sigma_loc_nm, exposure_ms)

## src/hydrosim/transport_analysis.py

[Funktionscode](../src/hydrosim/transport_analysis.py)

Shared measured-data statistics, normalized diffusion, Amsden and exponent fits. Original algorithms.

- amsden(rs, xi, rf=None)
- fit_amsden(sizes_nm, ratios, errors, rf=None)
- exponent_model(r_nm, c, xi_nm)
- fit_exponent(d_nm, n, n_err)
- ratio_err(dn, dd, en, ed)
- per_file(path)
- stats(a)
- series(gel, water, nominal, xs)

## Phase 3 Ergänzung (2026-11-16)

Im bestehenden src/hydrosim/transport_analysis.py liegen zusätzlich die unveränderten Report-Helfer user_amsden(), density(hist,k=2), rebin(hist,k), kr(pt,s,key=K_ratio). Ein identisches user_amsden-Duplikat wurde entfernt. [Funktionsverträge](workflow_consolidation_2026-11-16/transport_function_contracts.json).
