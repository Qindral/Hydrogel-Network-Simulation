"""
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
"""

# Workflow: Brownian dynamics, SPT and transport fits.
# Run from file: scripts/diffusion/diffusion_match_chapter.py (no command-line arguments).
# Model parameters and result/cache locations remain in hydrosim.config.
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
from hydrosim.hypopy_bridge import cross_sections

sys.stdout.reconfigure(encoding="utf-8")
warnings.filterwarnings("ignore")
OUT = C.OUTPUT_ROOT / "diffusion_match_chapter"
SPT_NOMINAL = (20.0, 50.0)          # nominal sizes of the 20 mg SPT data (DLS 34.8 / 50.5 nm)
IMMOBILE_NOMINAL = 100.0            # measured immobile (dH >= 100 nm)


def user_amsden():
    import matplotlib
    matplotlib.use("Agg")
    for p in (C.HYDRO_ANALYSIS_ROOT, C.HYDRO_ANALYSIS_ROOT / "hydro_analysis" / "MSD_Trackmate"):
        if str(p) not in sys.path:
            sys.path.insert(0, str(p))
    import MSD_Deff_over_D0_vs_Size_20mg_Amsden as A
    return A


def dls():
    sys.path.insert(0, str(C.HYDRO_ANALYSIS_ROOT))
    from hydro_analysis.core.io import get_dls_reference_maps, get_dls_sizes
    return get_dls_reference_maps(), get_dls_sizes()


def measured():
    A = user_amsden()
    maps, sizes = dls()
    res = pickle.load(open(C.SPT_RESULT_FILE, "rb"))
    out = {"sizes_dls_nm": [float(sizes[s]) for s in SPT_NOMINAL]}
    for key, ekey, tag in (("D_um2_per_s", "D_error", "K"),):
        r, e = zip(*[A._ratio_with_error(res[s]["fit_results_MSD"][key], maps["dls_D_um2_per_s"][s], res[s]["fit_results_MSD"][ekey],
                                         maps["dls_D_err_um2_per_s"][s]) for s in SPT_NOMINAL])
        out[f"{tag}_ratio"], out[f"{tag}_ratio_err"] = list(r), list(e)
    fit = A.fit_amsden(np.array(out["sizes_dls_nm"]) / 2, np.array(out["K_ratio"]), np.array(out["K_ratio_err"]))
    out["xi_nm"], out["xi_err_nm"], out["r_f_nm"] = fit["xi_nm"], fit["xi_err_nm"], fit["r_f_nm"]
    out["xi_single_point_nm"] = fit["xi_single_point_nm"].tolist()
    out["n"] = [res[s]["fit_results_MSD"]["exponent"] for s in SPT_NOMINAL]
    out["n_err"] = [res[s]["fit_results_MSD"]["exponent_error"] for s in SPT_NOMINAL]
    out["sigma_loc_nm"] = [res[s]["fit_results_MSD"]["sigma_loc_nm"] for s in SPT_NOMINAL]
    # uncorrected power law, file average weighted with the tracks in the fit (as the chapter's 0.18 / 0.09)
    files = pickle.load(open(C.SPT_FILES_GEL, "rb"))
    out["D_uncorr_ratio"], out["n_uncorr"] = [], []
    for s in SPT_NOMINAL:
        v = [(f["fit_results_MSD"]["D_uncorrected"], f["fit_results_MSD"]["exponent_uncorrected"], f["num_tracks_fit"])
             for f in files.values() if f.get("particle_size_nm") == s]
        D, n, w = map(np.array, zip(*v))
        out["D_uncorr_ratio"].append(float((w * D).sum() / w.sum() / maps["dls_D_um2_per_s"][s]))
        out["n_uncorr"].append(float((w * n).sum() / w.sum()))
    out["chapter"] = C.CHAPTER_REFERENCE
    return out


def spt_files(disp, sigma, seed):
    """The simulated tracks split into SPT_SIM_GROUPS 'files', each through the user's pipeline."""
    from hydrosim import spt
    rows = []
    for g in np.array_split(np.arange(disp.shape[1]), C.SPT_SIM_GROUPS):
        rows.append(spt.analyse_blur(spt.tracks_dataframe(disp[:, g], C.SPT_MPP_UM, loc_sd_nm=sigma, seed=seed + int(g[0])),
                                     C.SPT_MPP_UM, C.SPT_FPS, sigma, C.SPT_EXPOSURE_MS))
    return rows


def mean_se(a):
    a = np.asarray(a, float)
    a = a[np.isfinite(a)]
    return (float(a.mean()), float(a.std(ddof=1) / np.sqrt(len(a)))) if len(a) > 1 else (np.nan, np.nan)


def point_name(d, phi, L, seed):
    return f"d{d:g}_phi{phi:.4f}_L{L:g}_s{seed}"


def run_point(d, phi, L, seed, meas, final=False):
    """One network: geometry, HyPoPy cross-sections, SPT (35 / 50 nm), FRAP probe, 100 nm check. Cached as point.json."""
    from hydrosim import diffusion, field, geometry, spt
    from hydrosim.network import NetworkParams, build_network
    from hydrosim.hypopy_bridge import cross_sections
    name = point_name(d, phi, L, seed)
    folder = OUT / name
    path = folder / "point.json"
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    folder.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    maps, sizes = dls()
    p = NetworkParams(box=(L, L, L), phi_target=phi, persistence_nm=C.CUBE_PERSISTENCE_NM, contour_nm=C.CHAPTER_CONTOUR_NM,
                      d_mean_nm=d, d_sd_nm=C.CHAPTER_D_SD_NM, adhesion_gap_nm=0.0, seed=seed)
    net = build_network(p, verbose=False)
    pickle.dump(net, open(folder / "network.pkl", "wb"))
    lv = sum(np.linalg.norm(np.diff(l_, axis=0), axis=1).sum() for l_, k in zip(net.lines, net.kinds) if k in ("fibril", "end")) / L ** 3
    F = field.full_field(net, C.FIELD_H_NM).astype(np.float32)
    phi_m = net.stats["phi measured"]
    print(f"[{name}] network: phi {phi_m:.4f}, {net.stats['fibrils']} fibrils, mesh {lv ** -0.5:.1f} nm "
          f"({(time.time() - t0) / 60:.1f} min)", flush=True)
    # 3D pores: maximum inscribed sphere (local thickness) on the 2 nm grid, throat on the 1 nm grid
    F2 = np.ascontiguousarray(F[::2, ::2, ::2])
    probe = [C.CHAPTER_FRAP[0]] + [float(sizes[s]) for s in SPT_NOMINAL] + [float(sizes[IMMOBILE_NOMINAL])]
    geo, lt, access = geometry.summary(F2, 2.0, lv, probe)
    v = lt[F2 > 0]
    lt_hist = np.histogram(v, bins=np.arange(0, v.max() + 4, 4))
    th = 2 * geometry.throat_radius(F, tol=0.05)
    out = {"name": name, "d_nm": d, "phi_target": phi, "phi": phi_m, "L_nm": L, "seed": seed, "fibrils": net.stats["fibrils"],
           "length_density_um_per_um3": lv * 1e6, "mesh_nm": lv ** -0.5, "geometry": geo, "throat_1nm_nm": float(np.nanmean(th)),
           "throat_1nm_xyz_nm": th.tolist(), "access": access, "lt_hist": [lt_hist[0].tolist(), lt_hist[1].tolist()]}
    # HyPoPy on geometric cross-sections (pore = outside the fibrils), HyPoPy's own local thickness and EDM
    cuts, examples = cross_sections(F, C.FIELD_H_NM, tuple(np.arange(0.5 * C.CHAPTER_CUT_STEP_NM, L, C.CHAPTER_CUT_STEP_NM)), verbose=False)
    lt2 = np.array([c["lt_mean_nm"] for c in cuts]); edm = np.array([c["edm_nm"] for c in cuts])
    out["hypopy"] = {"cuts": cuts, "lt_mean_nm": [float(lt2.mean()), float(lt2.std(ddof=1))], "edm_nm": [float(edm.mean()), float(edm.std(ddof=1))],
                     "pore_fraction": float(np.mean([c["pore_fraction"] for c in cuts]))}
    if final:
        np.savez_compressed(folder / "cross_sections_examples.npz", **examples)
        from hydrosim import hypopy_bridge as hb
        hb_lt = hb.batch_unthresholded.lt
        pooled = []
        for ax in range(3):
            for pos in np.arange(0.5 * C.CHAPTER_CUT_STEP_NM, L, C.CHAPTER_CUT_STEP_NM):
                pore = np.take(F, int(round(pos / C.FIELD_H_NM)) % F.shape[ax], axis=ax) > 0
                pooled.append(hb_lt.local_thickness(pore)[pore] * C.FIELD_H_NM)
        pooled = np.concatenate(pooled)
        h2 = np.histogram(pooled, bins=np.arange(0, pooled.max() + 4, 4))
        out["hypopy"]["lt_hist"] = [h2[0].tolist(), h2[1].tolist()]
        pn = geometry.pore_network(F2, 2.0)
        out["pore_network"] = {"n_pores": pn["n_pores"], "n_throats": pn["n_throats"], "coordination": pn["coordination"],
                               "pore_d_mean_nm": float(pn["pore_d"].mean()), "pore_d_median_nm": float(np.median(pn["pore_d"])),
                               "throat_d_mean_nm": float(pn["throat_d"].mean()), "throat_d_median_nm": float(np.median(pn["throat_d"])),
                               "pore_d_nm": pn["pore_d"].tolist(), "throat_d_nm": pn["throat_d"].tolist()}
        np.save(folder / "lt3d_2nm.npy", lt.astype(np.float16))
    print(f"[{name}] pores: max. inscribed sphere (3D LT) mean {geo['cavity_lt_mean_nm']:.1f} nm, throat {out['throat_1nm_nm']:.1f} nm, "
          f"HyPoPy LT {lt2.mean():.1f} nm, EDM {edm.mean():.1f} nm ({(time.time() - t0) / 60:.1f} min)", flush=True)
    # SPT-like tracks of 35 and 50 nm
    out["spt"] = {}
    for s, sig in zip(SPT_NOMINAL, meas["sigma_loc_nm"]):
        dd = float(sizes[s])
        D0 = maps["dls_D_um2_per_s"][s] * 1e6
        f_h = float(np.squeeze(diffusion.brinkman_factor(dd, phi_m, 0.5 * d)[0]))
        row = {"diameter_nm": dd, "F_hydro": f_h, "accessible_fraction": float(np.mean(F > 0.5 * dd))}
        if row["accessible_fraction"] == 0 or F.max() <= 0.5 * dd + 2 * C.BD_SIGMA_NM:
            row["status"] = "no room"
        else:
            try:
                disp, info = spt.simulate_tracks(F, C.FIELD_H_NM, net.box, dd, D0, f_h, C.SPT_FPS, C.SPT_SIM_FRAMES, C.SPT_SIM_PARTICLES,
                                                 seed=int(s) + seed, exposure_s=C.SPT_EXPOSURE_MS / 1000.0)
                files = spt_files(disp, sig, seed=int(s))
                K, Ke = mean_se([f["K_um2_per_s"] for f in files])
                Du, _ = mean_se([f["D_uncorrected_um2_per_s"] for f in files])
                n, ne = mean_se([f["exponent"] for f in files])
                nu, _ = mean_se([f["exponent_uncorrected"] for f in files])
                rms = float(np.sqrt(np.mean(np.sum((disp[-1] - disp[0]).astype(np.float64) ** 2, axis=1))))
                row |= {"status": "simulated", "K_ratio": K / maps["dls_D_um2_per_s"][s], "K_ratio_se": Ke / maps["dls_D_um2_per_s"][s],
                        "D_uncorr_ratio": Du / maps["dls_D_um2_per_s"][s], "n": n, "n_se": ne, "n_uncorr": nu, "rms_last_frame_nm": rms,
                        "steps_per_frame": info["steps_per_frame"], "files": files}
            except (RuntimeError, ValueError) as e:
                row["status"] = f"failed: {e}"
        out["spt"][str(s)] = row
    # FRAP probe: long-time D/D0 (steric BD x Brinkman)
    dF = C.CHAPTER_FRAP[0]
    bd = diffusion.simulate(F, C.FIELD_H_NM, net.box, dF, n_particles=C.BD_N_PARTICLES, seed=seed + 9)
    S, Se = diffusion.d_eff_ratio(bd)
    fF = float(np.squeeze(diffusion.brinkman_factor(dF, phi_m, 0.5 * d)[0]))
    out["frap"] = {"diameter_nm": dF, "steric": S, "steric_se": Se, "F_hydro": fF, "ratio": S * fF}
    d100 = float(sizes[IMMOBILE_NOMINAL])
    a100 = next(a for a in access if a["diameter_nm"] == d100)
    out["immobile_check"] = {"diameter_nm": d100, "accessible_fraction": a100["accessible_fraction"],
                             "spanning_share": a100["spanning_share_of_accessible"], "throat_nm": out["throat_1nm_nm"],
                             "immobile": bool(out["throat_1nm_nm"] < d100)}
    out |= evaluate(out, meas)
    out["minutes"] = (time.time() - t0) / 60
    path.write_text(json.dumps(out, indent=1, default=float), encoding="utf-8")
    sp = out["spt"]
    print(f"[{name}] K/D0 35 {sp['20.0'].get('K_ratio', 0):.3f}, 50 {sp['50.0'].get('K_ratio', 0):.3f} | xi {out['xi_nm']:.1f} nm | "
          f"n {sp['20.0'].get('n', np.nan):.2f} / {sp['50.0'].get('n', np.nan):.2f} | FRAP 9 nm {out['frap']['ratio']:.3f} | "
          f"100 nm {'immobile' if out['immobile_check']['immobile'] else 'MOBILE'} | score {out['score']:.2f} ({out['minutes']:.1f} min)", flush=True)
    return out


def evaluate(pt, meas):
    A = user_amsden()
    r = np.array([pt["spt"][str(s)].get("K_ratio", 0.0) for s in SPT_NOMINAL])
    z = (r - np.array(meas["K_ratio"])) / np.array(meas["K_ratio_err"])
    xi = np.nan
    if np.all(r > 0):
        fit = A.fit_amsden(np.array(meas["sizes_dls_nm"]) / 2, r, np.array(meas["K_ratio_err"]))
        xi = fit["xi_nm"]
    ru = np.array([pt["spt"][str(s)].get("D_uncorr_ratio", 0.0) for s in SPT_NOMINAL])
    xi_u = A.fit_amsden(np.array(meas["sizes_dls_nm"]) / 2, ru, np.array(meas["K_ratio_err"]))["xi_nm"] if np.all(ru > 0) else np.nan
    return {"z": z.tolist(), "score": float(np.sqrt(np.mean(z ** 2))), "xi_nm": float(xi), "xi_uncorr_nm": float(xi_u)}


def best_phi(rows, meas):
    """phi* minimising the score with log K/D0 interpolated linearly in phi (PROPOSED), and phi where xi = measured xi."""
    rows = sorted(rows, key=lambda r: r["phi_target"])
    ph = np.array([r["phi_target"] for r in rows])
    grid = np.linspace(ph.min(), ph.max(), 2001)
    zz = []
    for i, s in enumerate(SPT_NOMINAL):
        y = np.array([max(r["spt"][str(s)].get("K_ratio", 0.0), 1e-5) for r in rows])
        zz.append((np.exp(np.interp(grid, ph, np.log(y))) - meas["K_ratio"][i]) / meas["K_ratio_err"][i])
    score = np.sqrt(np.mean(np.square(zz), axis=0))
    xi = np.array([r["xi_nm"] for r in rows])
    ok = np.isfinite(xi)
    phi_xi = np.nan
    if ok.sum() > 1:
        o = np.argsort(xi[ok])
        if xi[ok].min() <= meas["xi_nm"] <= xi[ok].max():
            phi_xi = float(np.interp(meas["xi_nm"], xi[ok][o], ph[ok][o]))
    return float(grid[np.argmin(score)]), float(score.min()), phi_xi


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    meas = measured()
    (OUT / "measured.json").write_text(json.dumps(meas, indent=1, default=float), encoding="utf-8")
    print(f"measured: K/D0 {meas['K_ratio'][0]:.3f} ± {meas['K_ratio_err'][0]:.3f}, {meas['K_ratio'][1]:.3f} ± {meas['K_ratio_err'][1]:.3f}; "
          f"xi {meas['xi_nm']:.2f} ± {meas['xi_err_nm']:.2f} nm (r_f {meas['r_f_nm']} nm); n {meas['n'][0]:.2f} / {meas['n'][1]:.2f}; "
          f"uncorrected D/D0 {meas['D_uncorr_ratio'][0]:.3f} / {meas['D_uncorr_ratio'][1]:.3f}", flush=True)
    summary = {"measured": meas, "variants": {}}
    for d in C.CHAPTER_D_NM:
        rows = [run_point(d, phi, C.CHAPTER_L_NM, C.CHAPTER_SEED, meas) for phi in C.CHAPTER_PHI[d]]
        phi_star, sc, phi_xi = best_phi(rows, meas)
        phi_star = round(phi_star, 4)
        print(f"d {d:g} nm: phi* {phi_star:.4f} (interpolated score {sc:.2f}), phi at measured xi {phi_xi:.4f}", flush=True)
        star = run_point(d, phi_star, C.CHAPTER_L_NM, C.CHAPTER_SEED, meas)
        final = run_point(d, phi_star, C.CHAPTER_FINAL_L_NM, C.CHAPTER_SEED, meas, final=True)
        summary["variants"][f"{d:g}"] = {"scan": [r["name"] for r in rows], "phi_star": phi_star, "score_interp": sc, "phi_at_xi": phi_xi,
                                         "star": star["name"], "final": final["name"]}
        (OUT / "summary.json").write_text(json.dumps(summary, indent=1, default=float), encoding="utf-8")
    print("done", OUT, flush=True)


if __name__ == "__main__":
    main()
