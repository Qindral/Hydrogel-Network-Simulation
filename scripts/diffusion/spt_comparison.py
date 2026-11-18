"""
Comparison of the simulated particle diffusion with the measured one (SPT, 20 mg/mL) and a diagnostic of the
assumption "no swelling or shrinking" (user, 2026-10-12): at which fibre volume fraction does a network of the
calibrated kind (9 nm fibrils, Lp CUBE_PERSISTENCE_NM, isotropic) give the measured D/D0?

Measured: D_eff (SPT, MSD fit, trajectory-weighted, SPT_RESULT_FILE, read-only) / D0 (DLS, water) per particle
size, with Gaussian ratio-error propagation, as Hydrogel-Data-Analysis
MSD_Deff_over_D0_vs_Size_20mg_WeightedAvg.py (re-implemented here: two lines, the file is not imported).
Simulated: for every phi in SPT_SCAN_PHI a periodic cube CUBE_L_NM, exact distance field, Brownian dynamics
(steric D/D0) at the DLS diameters of the measured sizes, times the Brinkman factor (hydrodynamic).

Runs from the file; caches in CACHE_DIR/spt_scan_*.pkl, output OUTPUT_ROOT/spt_comparison.
"""

# Workflow: Brownian dynamics, SPT and transport fits.
# Run from file: scripts/diffusion/spt_comparison.py (no command-line arguments).
# Model parameters and result/cache locations remain in hydrosim.config.
from __future__ import annotations

import json
import pickle
import sys
import time
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from hydrosim import config as C  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
warnings.filterwarnings("ignore")
OUT = C.OUTPUT_ROOT / "spt_comparison"


def measured_spt():
    sys.path.insert(0, str(C.HYDRO_ANALYSIS_ROOT))
    from hydro_analysis.core.io import get_dls_reference_maps, get_dls_sizes
    with open(C.SPT_RESULT_FILE, "rb") as fh:
        res = pickle.load(fh)
    maps, sizes = get_dls_reference_maps(), get_dls_sizes()
    rows = []
    for nominal in sorted(res):
        fit = res[nominal].get("fit_results_MSD") or {}
        de, ee = fit.get("D_um2_per_s"), fit.get("D_error") or 0.0
        d0, e0 = maps["dls_D_um2_per_s"].get(nominal), maps["dls_D_err_um2_per_s"].get(nominal, 0.0)
        if de is None or d0 is None or not np.isfinite(de):
            continue
        r = de / d0
        rows.append({"nominal_nm": nominal, "dls_diameter_nm": float(sizes.get(nominal, maps["size_override_nm"][nominal])),
                     "D_eff_um2_per_s": de, "D0_dls_um2_per_s": d0, "D_ratio": r,
                     "D_ratio_err": r * np.sqrt((ee / de) ** 2 + (e0 / d0) ** 2), "alpha": fit.get("exponent"),
                     "n_files": res[nominal].get("n_files"), "n_particles": res[nominal].get("n_particles_pooled")})
    return pd.DataFrame(rows)


def scan_point(phi, diameters):
    from hydrosim import diffusion, field
    from hydrosim.network import NetworkParams, build_network
    path = C.CACHE_DIR / f"spt_scan_phi{phi:.3f}_Lp{C.CUBE_PERSISTENCE_NM:g}.pkl"
    if path.exists():
        return pickle.load(open(path, "rb"))
    t0 = time.time()
    L = C.CUBE_L_NM
    p = NetworkParams(box=(L, L, L), phi_target=phi, persistence_nm=C.CUBE_PERSISTENCE_NM, contour_nm=C.CUBE_CONTOUR_NM,
                      d_mean_nm=C.CUBE_D_MEAN_NM, d_sd_nm=C.CUBE_D_SD_NM, adhesion_gap_nm=C.CUBE_ADHESION_GAP_NM,
                      seed=C.SPT_SCAN_SEED)
    net = build_network(p, verbose=False)
    F = field.full_field(net, C.FIELD_H_NM).astype(np.float32)
    phi_m = net.stats["phi measured"]
    rows = []
    for d in diameters:
        f_h, _ = diffusion.brinkman_factor(d, phi_m, 0.5 * C.CUBE_D_MEAN_NM)
        acc = float(np.mean(F > 0.5 * d))
        if acc == 0.0 or F.max() <= 0.5 * d + 2 * C.BD_SIGMA_NM:
            st, err = 0.0, 0.0
        else:
            res = diffusion.simulate(F, C.FIELD_H_NM, net.box, d, n_particles=C.CUBE_BD_PARTICLES,
                                     total_steps=C.CUBE_BD_STEPS, n_records=36, seed=int(d * 10) + 1)
            st, err = diffusion.d_eff_ratio(res)
        rows.append({"phi_target": phi, "phi": phi_m, "diameter_nm": d, "accessible_fraction": acc, "D_steric": st,
                     "D_steric_err": err, "F_hydro": float(np.squeeze(f_h)), "D_total": st * float(np.squeeze(f_h))})
    out = {"rows": rows, "minutes": (time.time() - t0) / 60}
    pickle.dump(out, open(path, "wb"))
    return out


def main():
    from hydrosim import plotting as P
    from hydrosim.plotting import plt
    OUT.mkdir(parents=True, exist_ok=True)
    meas = measured_spt()
    print(meas.round(4).to_string(), flush=True)
    diam = list(meas["dls_diameter_nm"])
    rows = []
    for phi in C.SPT_SCAN_PHI:
        r = scan_point(phi, diam)
        rows += r["rows"]
        print(f"phi {phi}: " + ", ".join(f"{q['diameter_nm']:.1f} nm D/D0 {q['D_total']:.4f} (steric {q['D_steric']:.3f})"
                                          for q in r["rows"]) + f" ({r['minutes']:.1f} min)", flush=True)
    sim = pd.DataFrame(rows)
    # phi at which the simulated D/D0 equals the measured one (log-linear interpolation over the scan)
    est = []
    for _, m in meas.iterrows():
        s = sim[np.isclose(sim["diameter_nm"], m["dls_diameter_nm"])].sort_values("phi")
        y = np.log(np.maximum(s["D_total"].to_numpy(), 1e-6))
        phis = s["phi"].to_numpy()
        val = np.nan
        for i in range(len(y) - 1):
            lo, hi = sorted((y[i], y[i + 1]))
            if lo <= np.log(m["D_ratio"]) <= hi and y[i] != y[i + 1]:
                val = float(np.interp(np.log(m["D_ratio"]), y[i:i + 2][::-1] if y[i] > y[i + 1] else y[i:i + 2],
                                      phis[i:i + 2][::-1] if y[i] > y[i + 1] else phis[i:i + 2]))
        est.append({"dls_diameter_nm": m["dls_diameter_nm"], "D_ratio_measured": m["D_ratio"], "phi_matching": val})
    est = pd.DataFrame(est)
    print(est.to_string(), flush=True)
    with pd.ExcelWriter(OUT / "spt_comparison.xlsx") as xw:
        meas.to_excel(xw, sheet_name="measured_spt", index=False)
        sim.to_excel(xw, sheet_name="simulated_scan", index=False)
        est.to_excel(xw, sheet_name="phi_matching", index=False)
    (OUT / "spt_comparison.json").write_text(json.dumps({"measured": meas.to_dict("records"), "simulated": sim.to_dict("records"),
                                                         "phi_matching": est.to_dict("records")}, indent=1, default=float), encoding="utf-8")
    sys.path.insert(0, str(C.HYDRO_ANALYSIS_ROOT))
    from hydro_analysis.core.io import get_dls_labels
    dls = {k: float(v) for k, v in get_dls_labels().items()}
    with P.style():
        fig, ax = plt.subplots(figsize=(P.WIDTH["narrow"], P.WIDTH["narrow"] / P.RATIO))
        for _, m in meas.iterrows():
            base, dark = P.size_color(dls[m["nominal_nm"]], dls)
            s = sim[np.isclose(sim["diameter_nm"], m["dls_diameter_nm"])].sort_values("phi")
            ax.plot(100 * s["phi"], s["D_total"], "o-", color=dark, mfc=base, lw=1.2, label=f"simulated, {dls[m['nominal_nm']]:.0f} nm")
            ax.axhspan(m["D_ratio"] - m["D_ratio_err"], m["D_ratio"] + m["D_ratio_err"], color=base, alpha=0.3, lw=0)
            ax.axhline(m["D_ratio"], color=dark, lw=0.8, ls=":", label=f"SPT, {dls[m['nominal_nm']]:.0f} nm")
        ax.axvline(100 * C.CUBE_PHI, color="black", lw=1.2, ls=P.DASH_THEORY)
        ax.axvline(100 * C.PHI_WET, color="0.5", lw=0.8, ls=P.DASH_THEORY)
        ax.set_yscale("log")
        P.add_log_minor_ticks(ax, "y")
        ax.set_ylim(1e-3, 1.2)
        ax.set_xlabel("Fibre volume fraction φ (%)")
        ax.set_ylabel("D / D₀")
        ax.legend(loc="lower left", fontsize=7)
        P.save(fig, OUT / "spt_vs_simulation_phi_scan.pdf")
    print(f"✅ {OUT}", flush=True)


if __name__ == "__main__":
    main()
