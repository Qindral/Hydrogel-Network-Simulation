"""
D_0 and D_eff of every simulated particle size in every 3D network at lambda 1 and 1.2, saved as tables next to the Lp, fibril-length and
HyPoPy tables (user, 2026-12-17: "Speichere natürlich D_eff und D_0. Bezüglich Lambda gleich 1 und Lambda gleich 1.2 ab." and "gebe mir
zum Schluss Rückmeldung wie und ob D und n mit einem eMSD fit bestimmt wird").

Networks C.NET_IMAGES, pipeline C.RECON_PIPELINE (Gauss Simulation), LAMS = (1, 1.2), sizes C.NET_PARTICLES_NM. Source: the cached long
BD runs lang_d<d>.json of scripts/netzwerke/netzwerke_diffusion.py in each state folder (nothing is simulated here).
  D0        Stokes-Einstein, C.stokes_einstein_nm2_per_s (TEMPERATURE_K, VISCOSITY_PA_S), as stored in the run (D0_um2_s)
  D_eff     as in every figure: D_eff/D0 = steric x F_hydro; steric = slope of a straight line (free intercept) through the ensemble MSD
            of all C.GD_LONG_N_TRACERS tracers over the last 75 % of the C.GD_LONG_T_SIM_S BD (t >= 0.25 t_max) / 6 D0 (diffusion.d_eff_ratio, error = bootstrap over
            the tracers); F_hydro = Brinkman (Jackson-James permeability) as a factor. No exponent is fitted: n = 1 is assumed.
            D_eff = D_eff/D0 x D0. Also D_eff of the steric hindrance alone and of the tracers that start in the percolating pore cluster.
  series    hydrosim.recon.netzwerke.series_points (stop rule: from the first stuck size on, D/D0 = NET_STUCK_RATIO); column in_series.
Diagnostics from the stored ensemble MSD (40 log-spaced times; the per-tracer displacements are not stored, so no bootstrap here):
  check     slope of that MSD over the long-time window / 6 D0 (must equal steric)
  n_lang    exponent of MSD = 6 D t^n in log space over the long-time window (1 = normal diffusion reached)
  SPT-like  the SPT estimator (MSD = 4 D tau^n in log space over lag 1-6 at 60 fps, Hydrogel-Data-Analysis; emsd_fit.emsd_power_fit)
            on the simulated eMSD in real time t = t_BD / F_hydro (hydrodynamic hindrance = uniform slower clock), window
            C.BD_EMSD_SPT_LIKE_WINDOW_S; 3D MSD with 6 D t^n gives the same D as the xy projection with 4 D t^n for isotropic motion.
            D_n in um^2/s^n, D_n/D0 as the SPT values (same convention), n with the standard error of the regression.
Mean over the networks per lambda and size: D/D0 with netzwerke.mean_over_networks (as figure 4.27), n over the networks not stuck.

Output AUSWERTUNG_DEZ/Netzwerke_3D/Lp_Laengen_HyPoPy: diffusion_deff_d0_lambda.csv (per network, lambda, size),
diffusion_deff_d0_lambda_mittel.csv (mean over the networks), diffusion_emsd_lambda.csv (the stored eMSD curves, BD and real time),
liesmich_diffusion.txt.

Run from file: scripts/auswertung_dez/diffusion_deff_d0_lambda.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import _dez as Z  # noqa: E402
from hydrosim import emsd_fit as EF  # noqa: E402
from hydrosim.recon import netzwerke as NW  # noqa: E402

C = Z.C
LAMS = (1.0, 1.2)                     # user, 2026-12-17
SIZES = tuple(float(d) for d in C.NET_PARTICLES_NM)
FIT_FROM = 0.25                       # from diffusion.d_eff_ratio (default used by netzwerke_diffusion.long_run)


def runs(image, lam):
    d = NW.state_dir(image, lam)
    st = json.loads((d / "state.json").read_text(encoding="utf-8"))
    raw = {s: (json.loads((d / f"lang_d{s:g}.json").read_text(encoding="utf-8")) if (d / f"lang_d{s:g}.json").exists() else None)
           for s in SIZES}
    return st, raw


def row_of(image, lam, st, r, in_series):
    d0 = r["D0_um2_s"]
    out = {"image": image, "lambda": lam, "diameter_nm": r["diameter_nm"], "status": r["status"], "stuck": NW.is_stuck(r),
           "in_series": in_series, "phi": st["phi"], "D0_um2_s": d0, "F_hydro": r["F_hydro"]}
    if "ratio" not in r:
        return out, None
    fh = r["F_hydro"]
    out |= {"steric": r["steric"], "steric_se": r["steric_se"], "Deff_over_D0": r["ratio"], "Deff_over_D0_se": r["ratio_se"],
            "Deff_um2_s": r["ratio"] * d0, "Deff_se_um2_s": r["ratio_se"] * d0, "Deff_steric_only_um2_s": r["steric"] * d0,
            "Deff_over_D0_percolating": r["ratio_percolating"], "Deff_over_D0_percolating_se": r["ratio_percolating_se"],
            "fraction_percolating": r["fraction_percolating"], "trapped_fraction": 1 - r["fraction_percolating"],
            "n_tracers": r["n_tracers"], "t_BD_s": r["t_sim_s"], "t_real_s": r["t_sim_s"] / fh}
    t, m = np.asarray(r["msd_t_s"], float), np.asarray(r["msd_nm2"], float)
    d0_nm = d0 * 1e6
    sel = t >= FIT_FROM * t[-1]
    out |= {"longtime_fit_real_s": f"{t[sel][0] / fh:.3g}-{t[-1] / fh:.3g}", "longtime_fit_points": int(sel.sum()),
            "check_steric_from_mean_msd": float(np.polyfit(t[sel], m[sel], 1)[0] / (6 * d0_nm))}
    lng = EF.emsd_power_fit(t, m, FIT_FROM * t[-1], t[-1], dim=3)
    out |= {"n_lang": lng["n"], "n_lang_se": lng["n_se"]}
    lo, hi = C.BD_EMSD_SPT_LIKE_WINDOW_S
    spt = EF.emsd_power_fit(t / fh, m, lo, hi, dim=3)
    out |= {"spt_like_D_n_um2_s_n": spt["D"] * 1e-6, "spt_like_D_n_se": spt["D_se"] * 1e-6, "spt_like_D_n_over_D0": spt["D"] * 1e-6 / d0,
            "spt_like_n": spt["n"], "spt_like_n_se": spt["n_se"], "spt_like_points": spt["points"]}
    curve = pd.DataFrame({"image": image, "lambda": lam, "diameter_nm": r["diameter_nm"], "t_BD_s": t, "t_real_s": t / fh, "msd_nm2": m})
    return out, curve


def main():
    out = Z.folder("Netzwerke_3D") / "Lp_Laengen_HyPoPy"
    out.mkdir(parents=True, exist_ok=True)
    rows, curves, series = [], [], {lam: [] for lam in LAMS}
    for im in C.NET_IMAGES:
        for lam in LAMS:
            st, raw = runs(im, lam)
            sp = NW.series_points(raw, SIZES)
            if sp is not None:
                series[lam].append(sp)
            for s in SIZES:
                if raw[s] is None:
                    rows.append({"image": im, "lambda": lam, "diameter_nm": s, "status": "not run (larger than the first stuck size)",
                                 "stuck": True, "in_series": False, "phi": st["phi"], "D0_um2_s": C.stokes_einstein_nm2_per_s(s) * 1e-6})
                    continue
                row, cv = row_of(im, lam, st, raw[s], sp is not None and not sp[s][2])
                rows.append(row)
                if cv is not None:
                    curves.append(cv)
    T = pd.DataFrame(rows)
    mean = []
    for lam in LAMS:
        for m in NW.mean_over_networks(series[lam]):
            ok = T[(T["lambda"] == lam) & (T["diameter_nm"] == m["d_nm"]) & T["in_series"]]
            d0 = C.stokes_einstein_nm2_per_s(m["d_nm"]) * 1e-6
            mean.append({"lambda": lam, "diameter_nm": m["d_nm"], "D0_um2_s": d0, "Deff_over_D0_mean": m["mean"], "Deff_over_D0_err": m["err"],
                         "Deff_um2_s_mean": m["mean"] * d0, "Deff_err_um2_s": m["err"] * d0, "networks": m["n"], "networks_stuck": m["n_stuck"],
                         "n_lang_mean": ok["n_lang"].mean() if len(ok) else np.nan, "n_lang_sd": ok["n_lang"].std(ddof=1) if len(ok) > 1 else np.nan,
                         "spt_like_n_mean": ok["spt_like_n"].mean() if len(ok) else np.nan,
                         "spt_like_n_sd": ok["spt_like_n"].std(ddof=1) if len(ok) > 1 else np.nan,
                         "spt_like_D_n_over_D0_mean": ok["spt_like_D_n_over_D0"].mean() if len(ok) else np.nan})
    M = pd.DataFrame(mean)
    Z.write_data(T, out / "diffusion_deff_d0_lambda")
    Z.write_data(M, out / "diffusion_deff_d0_lambda_mittel")
    Z.write_data(pd.concat(curves, ignore_index=True), out / "diffusion_emsd_lambda")
    lo, hi = C.BD_EMSD_SPT_LIKE_WINDOW_S
    (out / "liesmich_diffusion.txt").write_text((
        "D_0 und D_eff aller Partikelgrößen in den 3D-Netzen (Gauss Simulation, Bilder < 2 nm/px) bei lambda 1 und 1.2.\n"
        "D0: Stokes-Einstein (T = %.2f K, eta = %.4g Pa s). D_eff/D0 = sterisch x F_hydro (Brinkman); sterisch = Steigung einer Geraden "
        "(freier Achsenabschnitt) durch die Ensemble-MSD der " + str(C.GD_LONG_N_TRACERS) + " Tracer (gestartet in allen Poren, in die das "
        "Partikel passt) über die letzten 75 %% der " + f"{C.GD_LONG_T_SIM_S:g}".replace(".", ",") + " s BD / 6 D0, Fehler = Bootstrap "
        "über die Tracer. Kein Exponent gefittet (n = 1 angenommen).\n"
        "in_series: Größe vor dem ersten steckenden Partikel (Abbruchregel NET_STUCK_RATIO = %g).\n"
        "Diagnose aus der gespeicherten Ensemble-MSD: n_lang = Exponent im Langzeitfenster (1 = normale Diffusion erreicht); spt_like_* = "
        "SPT-Schätzer (MSD = 4 D tau^n im log-Raum, Lag 1-6 bei 60 fps = %.4f-%.4f s) auf der Simulations-eMSD in Echtzeit "
        "t = t_BD / F_hydro; D_n in um^2/s^n, D_n/D0 wie die SPT-Werte.\n"
        "Skript: scripts/auswertung_dez/diffusion_deff_d0_lambda.py\n") % (C.TEMPERATURE_K, C.VISCOSITY_PA_S, C.NET_STUCK_RATIO, lo, hi),
        encoding="utf-8")
    pd.set_option("display.width", 250)
    print(M.round(4).to_string(index=False))
    print("max |check - steric|:", float(np.nanmax(np.abs(T["check_steric_from_mean_msd"] - T["steric"]))))


if __name__ == "__main__":
    main()
