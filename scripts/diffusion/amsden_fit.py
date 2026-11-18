"""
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
"""

# Workflow: Brownian dynamics, SPT and transport fits.
# Run from file: scripts/diffusion/amsden_fit.py (no command-line arguments).
# Model parameters and result/cache locations remain in hydrosim.config.
from __future__ import annotations

import json
import pickle
import sys
import time
import warnings
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.optimize import OptimizeWarning, curve_fit

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from hydrosim import config as C  # noqa: E402
from hydrosim.transport_analysis import amsden
from hydrosim.transport_analysis import exponent_model
from hydrosim.transport_analysis import fit_amsden
from hydrosim.transport_analysis import fit_exponent
from hydrosim.transport_analysis import per_file
from hydrosim.transport_analysis import series
from hydrosim.transport_analysis import stats

sys.stdout.reconfigure(encoding="utf-8")
warnings.filterwarnings("ignore")
OUT = C.OUTPUT_ROOT / C.CUBE_STATE / "complete_run" / "amsden"




















def simulate_groups(F, h, box, phi):
    """Gel and water 'files' of the simulation: per group D and exponent, without / with localisation error."""
    from hydrosim import diffusion, spt
    sys.path.insert(0, str(C.HYDRO_ANALYSIS_ROOT))
    from hydro_analysis.core.io import get_dls_reference_maps
    maps = get_dls_reference_maps()
    meas = pickle.load(open(C.SPT_RESULT_FILE, "rb"))
    gel, gel_loc, water, info = defaultdict(lambda: {"D": [], "n": []}), defaultdict(lambda: {"D": [], "n": []}), \
        defaultdict(lambda: {"D": [], "n": []}), {}
    free = np.full((40, 40, 40), 1e3, dtype=np.float32)
    for nominal in sorted(maps["dls_D_um2_per_s"]):
        d = float(maps["size_override_nm"][nominal])
        D0 = maps["dls_D_um2_per_s"][nominal] * 1e6
        f_h = float(np.squeeze(diffusion.brinkman_factor(d, phi, 0.5 * C.CUBE_D_MEAN_NM)[0]))
        acc = float(np.mean(F > 0.5 * d))
        info[nominal] = {"diameter_nm": d, "accessible_fraction": acc, "F_hydro": f_h}
        path = OUT / f"tracks_{int(nominal)}nm.npz"
        t0 = time.time()
        if nominal <= C.AMSDEN_IMMOBILE_NOMINAL_NM and acc > 0:
            if path.exists():
                z = np.load(path)
                dg, dw = z["gel"], z["water"]
            else:
                dg, _ = spt.simulate_tracks(F, h, box, d, D0, f_h, C.SPT_FPS, C.SPT_SIM_FRAMES, C.SPT_SIM_PARTICLES, seed=int(nominal))
                dw, _ = spt.simulate_tracks(free, 25.0, (1000.0,) * 3, d, D0, 1.0, C.SPT_FPS, C.SPT_SIM_FRAMES,
                                            C.SPT_SIM_PARTICLES, seed=int(nominal) + 7)
                np.savez_compressed(path, gel=dg, water=dw)
            m = (meas.get(nominal) or {}).get("fit_results_MSD") or {}
            loc = m.get("sigma_loc_nm") or 0.0
            for g in np.array_split(np.arange(dg.shape[1]), C.SPT_SIM_GROUPS):
                for store, disp, sd in ((gel, dg, 0.0), (gel_loc, dg, loc), (water, dw, 0.0)):
                    r = spt.analyse(spt.tracks_dataframe(disp[:, g], C.SPT_MPP_UM, loc_sd_nm=sd, seed=int(g[0]) + 1),
                                    C.SPT_MPP_UM, C.SPT_FPS)
                    store[float(nominal)]["D"].append(r["D_um2_per_s"])
                    store[float(nominal)]["n"].append(r["exponent"])
            info[nominal]["loc_sd_nm"] = loc
            print(f"  {d:.1f} nm: gel D {stats(gel[float(nominal)]['D'])[0]:.4g}, water D {stats(water[float(nominal)]['D'])[0]:.4g} "
                  f"um^2/s, n {stats(gel[float(nominal)]['n'])[0]:.3f} ({time.time() - t0:.0f} s)", flush=True)
    return gel, gel_loc, water, info


def main():
    sys.path.insert(0, str(C.HYDRO_ANALYSIS_ROOT))
    from hydro_analysis.core.io import get_dls_reference_maps
    OUT.mkdir(parents=True, exist_ok=True)
    from hydro_analysis.core.io import get_dls_sizes
    maps = get_dls_reference_maps()
    sizes_dls = get_dls_sizes()
    nominal = sorted(maps["size_override_nm"])
    xs = np.array([float(maps["size_override_nm"][s]) for s in nominal])
    cache = lambda st: pickle.load(open(C.CACHE_DIR / f"cube_{C.CUBE_STATE}_{st}.pkl", "rb"))
    net, F = cache("network"), cache("field")
    print("simulation", flush=True)
    gel, gel_loc, water, info = simulate_groups(F, C.FIELD_H_NM, net.box, net.stats["phi measured"])
    res = {"sizes_nominal_nm": nominal, "sizes_dls_nm": xs.tolist(), "rf_nm": C.AMSDEN_RF_NM, "info": info, "series": {}}
    sets = {"simulated": (gel, water), "simulated_loc_error": (gel_loc, water),
            "measured": (per_file(C.SPT_FILES_GEL), per_file(C.SPT_FILES_WATER))}
    for name, (g, w) in sets.items():
        r, e, nm, nsd = series(g, w, nominal, xs)
        fit = fit_amsden(xs, r, e)
        fit45 = fit_amsden(xs, r, e, rf=0.5 * C.CUBE_D_MEAN_NM)
        nfiles = np.array([stats(g[s_]["n"])[2] if s_ in g else 0 for s_ in nominal], float)
        n_se = np.where(nfiles > 1, nsd / np.sqrt(np.maximum(nfiles, 1)), np.nan)
        if name == "measured":                      # the user's trajectory-weighted averages (msd_20mg_result.pkl)
            wavg = pickle.load(open(C.SPT_RESULT_FILE, "rb"))
            for i, s_ in enumerate(nominal):
                fr = (wavg.get(s_) or {}).get("fit_results_MSD") or {}
                if fr.get("exponent") is not None:
                    nm[i], n_se[i] = fr["exponent"], fr["exponent_error"]
        dsz = np.array([float(sizes_dls.get(s_, maps["size_override_nm"][s_])) for s_ in nominal])
        nfit = fit_exponent(dsz, nm, n_se)
        res["series"][name] = {"ratio": r.tolist(), "ratio_err": e.tolist(), "n": nm.tolist(), "n_sd": nsd.tolist(),
                               "n_files": [stats(g[s]["D"])[2] if s in g else 0 for s in nominal],
                               "xi_nm": fit, "xi_nm_rf4.5": fit45, "n_plot": nm.tolist(), "n_se": n_se.tolist(),
                               "sizes_exponent_nm": dsz.tolist(), "exponent_fit": nfit}
        print(f"{name}: D/D0 " + ", ".join(f"{x:.0f} nm {v:.4g}±{er:.2g}" for x, v, er in zip(xs, r, e) if np.isfinite(v))
              + f" | n " + ", ".join(f"{v:.2f}" for v in nm if np.isfinite(v))
              + (f" | Amsden xi = {fit[0]:.1f} ± {fit[1]:.1f} nm (rf 4.0), {fit45[0]:.1f} nm (rf 4.5)" if fit else " | no fit")
              + (f" | exponent fit c {nfit['c']:.3f}, xi {nfit['xi_nm']:.1f} nm, n = 0 at d = {nfit['d_zero_nm']:.1f} nm" if nfit else ""), flush=True)
    (OUT / "amsden.json").write_text(json.dumps(res, indent=1, default=float), encoding="utf-8")
    from hydrosim import plotting as P
    from hydrosim.plotting import plt
    with P.style():
        fig, axs = plt.subplots(1, 2, figsize=(P.WIDTH["full"], P.WIDTH["full"] / 2.3))
        xl = np.logspace(-1, np.log10(150), 200)
        for name, (fc, ec), mk, lab in (("measured", P.REFERENCE, "s", "SPT, 20 mg/mL"), ("simulated", P.CAT_A, "o", "simulated cube"),
                                        ("simulated_loc_error", P.CAT_B, "^", "simulated + loc. error")):
            sres = res["series"][name]
            r, e = np.array(sres["ratio"]), np.array(sres["ratio_err"])
            ok = np.isfinite(r) & (np.array(nominal) <= C.AMSDEN_IMMOBILE_NOMINAL_NM)
            axs[0].errorbar(xs[ok], r[ok], yerr=e[ok], fmt=mk, color=ec, mfc=fc, elinewidth=0.8, capsize=2, capthick=0.8,
                            label=lab + (f": ξ = {sres['xi_nm'][0]:.1f} nm" if sres["xi_nm"] else ""), zorder=3)
            if sres["xi_nm"]:
                axs[0].plot(xl, amsden(xl / 2, sres["xi_nm"][0]), color=ec, lw=1.2)
            n, nse, dsz = np.array(sres["n_plot"]), np.array(sres["n_se"]), np.array(sres["sizes_exponent_nm"])
            okn = np.isfinite(n)
            ef = sres["exponent_fit"]
            axs[1].errorbar(dsz[okn], n[okn], yerr=nse[okn], fmt=mk, color=ec, mfc=fc, elinewidth=0.8, capsize=2, capthick=0.8,
                            label=lab + (f": n = 0 at {ef['d_zero_nm']:.0f} nm" if ef else ""), zorder=3)
            if ef:
                dl = np.linspace(0, min(ef["d_zero_nm"], 120), 200)
                axs[1].plot(dl, exponent_model(dl / 2, ef["c"], ef["xi_nm"]), color=ec, lw=1.2)
        axs[0].set_xlim(0, 120); axs[0].set_ylim(-0.02, 1.0)
        axs[0].set_xlabel("Particle diameter (DLS, nm)"); axs[0].set_ylabel(r"$D_\mathrm{eff}$ / $D_0$")
        axs[0].legend(loc="upper right", fontsize=7)
        axs[1].set_xlim(0, 120); axs[1].set_ylim(-0.05, 1.1)
        axs[1].axhline(1.0, color="black", lw=1.2, ls=P.DASH_THEORY)
        axs[1].set_xlabel("Particle diameter (DLS, nm)"); axs[1].set_ylabel("Anomalous exponent n")
        axs[1].legend(loc="lower left", fontsize=7)
        for ax, l in zip(axs, "AB"):
            P.panel_label(ax, l, x=-0.16, y=1.06)
        P.save(fig, OUT / "deff_d0_and_exponent_amsden.pdf")
    print("done", OUT, flush=True)


if __name__ == "__main__":
    main()
