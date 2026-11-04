"""
Cube defined by parameters, chosen particle sizes simulated through it (user, 2026-10-28). Parameters: the SIM_CUBE_* block of
hydrosim/config.py (fibril diameter, phi, persistence and contour length, cube edge, seed, hydrodynamics, particle list).

Cube (cached as cube.json + network.pkl in OUTPUT_ROOT/cube_particles/<SIM_CUBE_NAME>; a changed parameter set under the same
name is refused, give it a new name):
  network (hydrosim.network), exact distance field on the 1 nm grid;
  3D pores: maximum inscribed sphere (local thickness, 2 nm grid), percolation throat (1 nm grid), SNOW pore network;
  accessible fraction and spanning share of the accessible space per particle;
  HyPoPy local thickness and EDM on geometric cross-sections every SIM_CUBE_CUT_STEP_NM (cube_complete_run.cross_sections).
Per particle (cached as particle_d<d>.json, so a longer particle list only computes the new sizes):
  D0 = Stokes-Einstein (TEMPERATURE_K, VISCOSITY_PA_S); F_hydro = Brinkman (fibril radius d / 2) or 1 (SIM_CUBE_HYDRO);
  long-time D_eff / D0 = steric BD (diffusion.simulate, d_eff_ratio) x F_hydro;
  SPT-like tracks as diffusion_match_chapter: 60 fps, motion blur SPT_EXPOSURE_MS, localisation sigma of the particle list,
  SPT_SIM_PARTICLES tracks of SPT_SIM_FRAMES frames in SPT_SIM_GROUPS 'files' through the user's
  perform_msd_analysis_blur_locerror (spt.analyse_blur): K / D0, exponent n, uncorrected D / D0 and n (mean +- SE of the files);
  2D MSD of the blurred positions without noise (for the figure), trapped = no spanning accessible cluster.
Summary (summary.json): table of all particles, the user's Amsden fit (fit_amsden, r_f 1.5 nm) of the long-time D/D0 and of the
SPT K/D0 of the mobile particles, measured SPT values of the DLS sizes 35 / 50 nm beside them (diffusion_match_chapter.measured).
Figures: scripts/2_parameters_visualisation/figures_cube_particles.py.
"""
from __future__ import annotations

import json
import pickle
import sys
import time
import warnings
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from hydrosim import config as C  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
warnings.filterwarnings("ignore")
OUT = C.OUTPUT_ROOT / "cube_particles" / C.SIM_CUBE_NAME


def params():
    return {"d_nm": C.SIM_CUBE_D_NM, "d_sd_nm": C.SIM_CUBE_D_SD_NM, "phi_target": C.SIM_CUBE_PHI, "persistence_nm": C.SIM_CUBE_PERSISTENCE_NM,
            "contour_nm": C.SIM_CUBE_CONTOUR_NM, "adhesion_gap_nm": C.SIM_CUBE_ADHESION_GAP_NM, "L_nm": C.SIM_CUBE_L_NM,
            "seed": C.SIM_CUBE_SEED, "hydro": C.SIM_CUBE_HYDRO, "cut_step_nm": C.SIM_CUBE_CUT_STEP_NM, "field_h_nm": C.FIELD_H_NM}


def sigma_loc(d, spec):
    """Localisation sigma (nm) of one particle: a number, or 'measured' = the 20 mg SPT fit of the DLS size within 0.5 nm."""
    if spec != "measured":
        return float(spec)
    from diffusion_match_chapter import dls
    _, sizes = dls()
    nominal = [s for s, v in sizes.items() if abs(v - d) <= 0.5]
    res = pickle.load(open(C.SPT_RESULT_FILE, "rb"))
    fit = (res.get(nominal[0]) or {}).get("fit_results_MSD") if nominal else None
    if not fit or not np.isfinite(fit.get("sigma_loc_nm", np.nan)):
        raise ValueError(f"d = {d} nm: no measured SPT sigma of a DLS size within 0.5 nm, give sigma in SIM_CUBE_PARTICLES")
    return float(fit["sigma_loc_nm"])


def f_hydro(d_particle, phi):
    from hydrosim import diffusion
    if C.SIM_CUBE_HYDRO == "none":
        return 1.0
    if C.SIM_CUBE_HYDRO != "brinkman":
        raise ValueError(f"SIM_CUBE_HYDRO = {C.SIM_CUBE_HYDRO!r}, allowed 'brinkman' or 'none'")
    return float(np.squeeze(diffusion.brinkman_factor(d_particle, phi, 0.5 * C.SIM_CUBE_D_NM)[0]))


def build_cube():
    """Network and distance field; cube.json with the 3D and HyPoPy pores (computed once per parameter set)."""
    from hydrosim import field, geometry
    from hydrosim.network import NetworkParams, build_network
    from cube_complete_run import cross_sections
    p, L, h = params(), C.SIM_CUBE_L_NM, C.FIELD_H_NM
    path = OUT / "cube.json"
    cube = json.loads(path.read_text(encoding="utf-8")) if path.exists() else None
    if cube is not None and cube["params"] != p:
        raise ValueError(f"{OUT} holds a cube with other parameters {cube['params']}; set a new SIM_CUBE_NAME")
    t0 = time.time()
    if (OUT / "network.pkl").exists():
        net = pickle.load(open(OUT / "network.pkl", "rb"))
    else:
        net = build_network(NetworkParams(box=(L, L, L), phi_target=C.SIM_CUBE_PHI, persistence_nm=C.SIM_CUBE_PERSISTENCE_NM,
                                          contour_nm=C.SIM_CUBE_CONTOUR_NM, d_mean_nm=C.SIM_CUBE_D_NM, d_sd_nm=C.SIM_CUBE_D_SD_NM,
                                          adhesion_gap_nm=C.SIM_CUBE_ADHESION_GAP_NM, seed=C.SIM_CUBE_SEED), verbose=False)
        pickle.dump(net, open(OUT / "network.pkl", "wb"))
    F = field.full_field(net, h).astype(np.float32)
    print(f"cube {C.SIM_CUBE_NAME}: phi {net.stats['phi measured']:.4f}, {net.stats['fibrils']} fibrils, field max {F.max():.1f} nm "
          f"({(time.time() - t0) / 60:.1f} min)", flush=True)
    if cube is not None:
        return net, F, cube
    lv = sum(np.linalg.norm(np.diff(l_, axis=0), axis=1).sum() for l_, k in zip(net.lines, net.kinds) if k in ("fibril", "end")) / L ** 3
    F2 = np.ascontiguousarray(F[::2, ::2, ::2])
    geo, lt, _ = geometry.summary(F2, 2.0, lv, [])
    v = lt[F2 > 0]
    lt_hist = np.histogram(v, bins=np.arange(0, v.max() + 4, 4))
    th = 2 * geometry.throat_radius(F, tol=0.05)
    pn = geometry.pore_network(F2, 2.0)
    np.save(OUT / "lt3d_2nm.npy", lt.astype(np.float16))
    print(f"  3D pores: max. inscribed sphere mean {geo['cavity_lt_mean_nm']:.1f} nm, throat {np.nanmean(th):.1f} nm, "
          f"SNOW pores {pn['pore_d'].mean():.1f} nm ({(time.time() - t0) / 60:.1f} min)", flush=True)
    from hydrosim import hypopy_bridge as hb
    pos = tuple(np.arange(0.5 * C.SIM_CUBE_CUT_STEP_NM, L, C.SIM_CUBE_CUT_STEP_NM))
    cuts, examples = cross_sections(F, h, pos, verbose=False)
    np.savez_compressed(OUT / "cross_sections_examples.npz", **examples)
    pooled = []
    for ax in range(3):
        for x in pos:
            pore = np.take(F, int(round(x / h)) % F.shape[ax], axis=ax) > 0
            pooled.append(hb.batch_unthresholded.lt.local_thickness(pore)[pore] * h)
    pooled = np.concatenate(pooled)
    lt2, edm = np.array([c["lt_mean_nm"] for c in cuts]), np.array([c["edm_nm"] for c in cuts])
    h2 = np.histogram(pooled, bins=np.arange(0, pooled.max() + 4, 4))
    cube = {"params": p, "phi": net.stats["phi measured"], "fibrils": net.stats["fibrils"], "length_density_um_per_um3": lv * 1e6,
            "mesh_nm": lv ** -0.5, "geometry": geo, "throat_1nm_nm": float(np.nanmean(th)), "throat_1nm_xyz_nm": th.tolist(),
            "lt_hist": [lt_hist[0].tolist(), lt_hist[1].tolist()],
            "pore_network": {"n_pores": pn["n_pores"], "n_throats": pn["n_throats"], "coordination": pn["coordination"],
                             "pore_d_mean_nm": float(pn["pore_d"].mean()), "pore_d_median_nm": float(np.median(pn["pore_d"])),
                             "throat_d_mean_nm": float(pn["throat_d"].mean()), "throat_d_median_nm": float(np.median(pn["throat_d"])),
                             "pore_d_nm": pn["pore_d"].tolist(), "throat_d_nm": pn["throat_d"].tolist()},
            "hypopy": {"cuts": cuts, "lt_mean_nm": [float(lt2.mean()), float(lt2.std(ddof=1))],
                       "edm_nm": [float(edm.mean()), float(edm.std(ddof=1))],
                       "pore_fraction": float(np.mean([c["pore_fraction"] for c in cuts])), "lt_hist": [h2[0].tolist(), h2[1].tolist()]},
            "minutes": (time.time() - t0) / 60}
    path.write_text(json.dumps(cube, indent=1, default=float), encoding="utf-8")
    print(f"  HyPoPy LT {lt2.mean():.1f} ± {lt2.std(ddof=1):.1f} nm, EDM {edm.mean():.1f} nm ({cube['minutes']:.1f} min)", flush=True)
    return net, F, cube


def run_particle(net, F, cube, d, spec, k):
    """Long-time BD and SPT-like tracks of one particle size; cached as particle_d<d>.json."""
    from hydrosim import diffusion, geometry, spt
    from diffusion_match_chapter import mean_se
    path = OUT / f"particle_d{d:g}.json"
    if path.exists():
        row = json.loads(path.read_text(encoding="utf-8"))
        if row["sigma_spec"] != spec:
            raise ValueError(f"{path} was computed with sigma {row['sigma_spec']!r}, now {spec!r}; delete it or set a new SIM_CUBE_NAME")
        return row
    t0 = time.time()
    a, h, phi = 0.5 * d, C.FIELD_H_NM, cube["phi"]
    sig = sigma_loc(d, spec)
    D0 = C.stokes_einstein_nm2_per_s(d)
    fh = f_hydro(d, phi)
    F2 = np.ascontiguousarray(F[::2, ::2, ::2])
    row = {"diameter_nm": d, "sigma_loc_nm": sig, "sigma_spec": spec, "D0_um2_s": D0 * 1e-6, "F_hydro": fh,
           "accessible_fraction": float(np.mean(F > a)), "spanning_share": geometry.spanning_fraction(F2, a)}
    row["trapped"] = row["spanning_share"] == 0.0
    if row["accessible_fraction"] == 0 or F.max() <= a + 2 * C.BD_SIGMA_NM:
        row["status"] = "no room"
        print(f"  d {d:g} nm: no room for the sphere in the network", flush=True)
        path.write_text(json.dumps(row, indent=1, default=float), encoding="utf-8")
        return row
    seed = C.SIM_CUBE_SEED + 100 * k
    bd = diffusion.simulate(F, h, net.box, d, n_particles=C.BD_N_PARTICLES, seed=seed)
    S, Se = diffusion.d_eff_ratio(bd)
    row["long_time"] = {"steric": S, "steric_se": Se, "ratio": S * fh, "ratio_se": Se * fh,
                        "t_s": (bd["records"] * C.BD_SIGMA_NM ** 2 / (2 * D0 * fh)).tolist(), "msd_3d_nm2": bd["msd"].tolist()}
    try:
        disp, info = spt.simulate_tracks(F, h, net.box, d, D0, fh, C.SPT_FPS, C.SPT_SIM_FRAMES, C.SPT_SIM_PARTICLES, seed=seed + 1,
                                         exposure_s=C.SPT_EXPOSURE_MS / 1000.0)
    except (RuntimeError, ValueError) as e:
        row["status"] = f"SPT failed: {e}"
        path.write_text(json.dumps(row, indent=1, default=float), encoding="utf-8")
        return row
    files, failed = [], []
    for g in np.array_split(np.arange(disp.shape[1]), C.SPT_SIM_GROUPS):      # 'files' as diffusion_match_chapter.spt_files
        try:
            files.append(spt.analyse_blur(spt.tracks_dataframe(disp[:, g], C.SPT_MPP_UM, loc_sd_nm=sig, seed=seed + 2 + int(g[0])),
                                          C.SPT_MPP_UM, C.SPT_FPS, sig, C.SPT_EXPOSURE_MS))
        except ValueError as e:                                               # user's fit does not converge (immobile particle)
            failed.append(str(e))
    row["spt_failed_files"] = failed
    if len(files) < 2:
        row["status"] = f"SPT fit failed in {len(failed)} of {C.SPT_SIM_GROUPS} files"
        row["minutes"] = (time.time() - t0) / 60
        path.write_text(json.dumps(row, indent=1, default=float), encoding="utf-8")
        print(f"  d {d:g} nm: long-time D/D0 {S * fh:.4f} (steric {S:.4f}) | {row['status']} | accessible {row['accessible_fraction']:.3f}, "
              f"spanning {row['spanning_share']:.2f}", flush=True)
        return row
    K, Ke = mean_se([f["K_um2_per_s"] for f in files])
    Du, Due = mean_se([f["D_uncorrected_um2_per_s"] for f in files])
    n, ne = mean_se([f["exponent"] for f in files])
    nu, nue = mean_se([f["exponent_uncorrected"] for f in files])
    xy = disp[:, :, :2].astype(np.float64) - disp[:1, :, :2]
    D0u = D0 * 1e-6
    row["spt"] = {"K_ratio": K / D0u, "K_ratio_se": Ke / D0u, "D_uncorr_ratio": Du / D0u, "D_uncorr_ratio_se": Due / D0u,
                  "n": n, "n_se": ne, "n_uncorr": nu, "n_uncorr_se": nue, "steps_per_frame": info["steps_per_frame"],
                  "rms_last_frame_nm": float(np.sqrt(np.mean(np.sum(xy[-1] ** 2, axis=1)))),
                  "t_s": (np.arange(C.SPT_SIM_FRAMES) / C.SPT_FPS).tolist(),
                  "msd_2d_nm2": np.mean(np.sum(xy ** 2, axis=2), axis=1).tolist(), "files": files}
    row["status"] = "simulated" if not failed else f"simulated, SPT fit failed in {len(failed)} files"
    row["minutes"] = (time.time() - t0) / 60
    path.write_text(json.dumps(row, indent=1, default=float), encoding="utf-8")
    print(f"  d {d:g} nm: long-time D/D0 {S * fh:.3f} (steric {S:.3f} x F_hydro {fh:.3f}) | SPT K/D0 {K / D0u:.3f} ± {Ke / D0u:.3f}, "
          f"n {n:.2f} ± {ne:.2f} (uncorrected {Du / D0u:.3f}, n {nu:.2f}), sigma {sig:.0f} nm | accessible {row['accessible_fraction']:.3f}, "
          f"spanning {row['spanning_share']:.2f} ({row['minutes']:.1f} min)", flush=True)
    return row


def amsden(rows, key, err):
    """The user's Amsden fit (r_f fixed) of the mobile, non-trapped particles; None with fewer than one point."""
    from diffusion_match_chapter import user_amsden
    A = user_amsden()
    pts = [(r["diameter_nm"], v, e) for r in rows if not r["trapped"] for v, e in [(key(r), err(r))] if v is not None and 0 < v < 1]
    if not pts:
        return None
    d, y, e = map(np.array, zip(*pts))
    fit = A.fit_amsden(d / 2, y, e)
    return {"xi_nm": float(fit["xi_nm"]), "xi_err_nm": float(fit["xi_err_nm"]), "r_f_nm": float(fit["r_f_nm"]),
            "diameters_nm": d.tolist(), "xi_single_point_nm": np.asarray(fit["xi_single_point_nm"]).tolist()}


def main():
    from diffusion_match_chapter import measured
    OUT.mkdir(parents=True, exist_ok=True)
    net, F, cube = build_cube()
    rows = [run_particle(net, F, cube, float(d), spec, k) for k, (d, spec) in enumerate(C.SIM_CUBE_PARTICLES)]
    sim = [r for r in rows if "long_time" in r]
    summary = {"params": cube["params"], "cube": {k: cube[k] for k in ("phi", "fibrils", "mesh_nm", "throat_1nm_nm")}
               | {k: cube["geometry"][k] for k in ("cavity_lt_mean_nm", "cavity_lt_median_nm", "cavity_lt_p90_nm", "largest_sphere_diameter_nm")}
               | {"snow_pore_mean_nm": cube["pore_network"]["pore_d_mean_nm"], "snow_throat_mean_nm": cube["pore_network"]["throat_d_mean_nm"],
                  "hypopy_lt_nm": cube["hypopy"]["lt_mean_nm"], "hypopy_edm_nm": cube["hypopy"]["edm_nm"]},
               "particles": [{k: r.get(k) for k in ("diameter_nm", "sigma_loc_nm", "D0_um2_s", "F_hydro", "accessible_fraction", "spanning_share",
                                                    "trapped", "status")}
                             | ({"long_time": r["long_time"]["ratio"], "steric": r["long_time"]["steric"]} if "long_time" in r else {})
                             | ({k: r["spt"][k] for k in ("K_ratio", "K_ratio_se", "D_uncorr_ratio", "n", "n_se", "n_uncorr")} if "spt" in r else {})
                             for r in rows],
               "amsden_long_time": amsden(sim, lambda r: r["long_time"]["ratio"], lambda r: r["long_time"]["ratio_se"]),
               "amsden_spt": amsden([r for r in sim if "spt" in r], lambda r: r["spt"]["K_ratio"], lambda r: r["spt"]["K_ratio_se"]),
               "measured": measured()}
    (OUT / "summary.json").write_text(json.dumps(summary, indent=1, default=float), encoding="utf-8")
    for key in ("amsden_long_time", "amsden_spt"):
        f = summary[key]
        if f:
            print(f"{key}: xi {f['xi_nm']:.1f} ± {f['xi_err_nm']:.1f} nm (r_f {f['r_f_nm']} nm, {len(f['diameters_nm'])} particles)", flush=True)
    print(f"measured SPT: xi {summary['measured']['xi_nm']:.1f} nm", flush=True)
    print("done", OUT, flush=True)


if __name__ == "__main__":
    main()
