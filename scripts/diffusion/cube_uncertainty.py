"""
Uncertainty of the 3D pore sizes and of the diffusion of the calibrated cube: network realisations (UNC_SEEDS at
the cube parameters) and the ranges of the calibration (UNC_PHI, UNC_LP_NM, one at a time, other parameters at
the cube values). Per point: periodic cube CUBE_L_NM, exact distance field, cavity size (local thickness),
throat, Brownian dynamics at UNC_DIAMETERS_NM times the Brinkman factor (as cube_measured.py).

Runs from the file; caches CACHE_DIR/unc_*.pkl, output OUTPUT_ROOT/cube_uncertainty (D60) or
OUTPUT_ROOT/<CUBE_STATE>/uncertainty (table, JSON, figure).
"""

# Workflow: Brownian dynamics, SPT and transport fits.
# Run from file: scripts/diffusion/cube_uncertainty.py (no command-line arguments).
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
OUT = C.OUTPUT_ROOT / "cube_uncertainty" if C.CUBE_STATE == "measured_20mg_D60" else C.OUTPUT_ROOT / C.CUBE_STATE / "uncertainty"   # D60 results stay where they are


def points():
    pts = [("seed", C.CUBE_PHI, C.CUBE_PERSISTENCE_NM, s) for s in C.UNC_SEEDS]
    pts += [("phi", phi, C.CUBE_PERSISTENCE_NM, C.UNC_SEEDS[0]) for phi in C.UNC_PHI]
    pts += [("Lp", C.CUBE_PHI, lp, C.UNC_SEEDS[0]) for lp in C.UNC_LP_NM]
    return pts


def run(kind, phi, lp, seed):
    from hydrosim import diffusion, field, geometry
    from hydrosim.network import NetworkParams, build_network
    path = C.CACHE_DIR / f"unc_phi{phi:g}_Lp{lp:g}_s{seed}.pkl"
    if path.exists():
        return pickle.load(open(path, "rb"))
    t0 = time.time()
    L = C.CUBE_L_NM
    p = NetworkParams(box=(L, L, L), phi_target=phi, persistence_nm=lp, contour_nm=C.CUBE_CONTOUR_NM,
                      d_mean_nm=C.CUBE_D_MEAN_NM, d_sd_nm=C.CUBE_D_SD_NM, adhesion_gap_nm=C.CUBE_ADHESION_GAP_NM, seed=seed)
    net = build_network(p, verbose=False)
    lv = sum(np.linalg.norm(np.diff(l, axis=0), axis=1).sum() for l, k in zip(net.lines, net.kinds)
             if k in ("fibril", "end")) / L ** 3
    F = field.full_field(net, C.FIELD_H_NM).astype(np.float32)
    Fc = np.ascontiguousarray(F[::2, ::2, ::2])
    geo, lt, _ = geometry.summary(Fc, 2.0, lv, list(C.UNC_DIAMETERS_NM))
    th = 2 * geometry.throat_radius(F, tol=0.05)
    phi_m = net.stats["phi measured"]
    row = {"kind": kind, "phi_target": phi, "phi": phi_m, "Lp_nm": lp, "seed": seed, "mesh_nm": lv ** -0.5,
           "cavity_lt_mean_nm": geo["cavity_lt_mean_nm"], "cavity_lt_median_nm": geo["cavity_lt_median_nm"],
           "cavity_lt_p90_nm": geo["cavity_lt_p90_nm"], "throat_nm": float(np.nanmean(th))}
    for d in C.UNC_DIAMETERS_NM:
        f_h, _ = diffusion.brinkman_factor(d, phi_m, 0.5 * C.CUBE_D_MEAN_NM)
        if np.mean(F > 0.5 * d) == 0.0 or F.max() <= 0.5 * d + 2 * C.BD_SIGMA_NM:
            st = 0.0
        else:
            res = diffusion.simulate(F, C.FIELD_H_NM, net.box, d, n_particles=C.CUBE_BD_PARTICLES,
                                     total_steps=C.CUBE_BD_STEPS, n_records=36, seed=int(d * 10) + seed)
            st, _ = diffusion.d_eff_ratio(res)
        row[f"D_total_{d:g}nm"] = st * float(np.squeeze(f_h))
        row[f"D_steric_{d:g}nm"] = st
    row["minutes"] = (time.time() - t0) / 60
    pickle.dump(row, open(path, "wb"))
    return row


def main():
    from hydrosim import plotting as P
    from hydrosim.plotting import plt
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    for pt in points():
        r = run(*pt)
        rows.append(r)
        print(f"{pt[0]:5s} phi {r['phi']:.4f} Lp {r['Lp_nm']:g} seed {r['seed']}: cavity {r['cavity_lt_mean_nm']:.1f} nm, "
              f"throat {r['throat_nm']:.1f} nm, " + ", ".join(f"D/D0({d:g}) {r[f'D_total_{d:g}nm']:.3f}" for d in C.UNC_DIAMETERS_NM)
              + f" ({r['minutes']:.1f} min)", flush=True)
    df = pd.DataFrame(rows)
    seeds = df[df["kind"] == "seed"]
    num = [c for c in df.columns if c.startswith(("cavity", "throat", "mesh", "D_total"))]
    summary = {c: {"seed_mean": float(seeds[c].mean()), "seed_sd": float(seeds[c].std(ddof=1)),
                   "range_min": float(df[c].min()), "range_max": float(df[c].max())} for c in num}
    df.to_csv(OUT / "uncertainty_points.csv", index=False)
    (OUT / "uncertainty_summary.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
    for c, v in summary.items():
        print(f"{c}: {v['seed_mean']:.4g} ± {v['seed_sd']:.2g} (seeds); range {v['range_min']:.4g} – {v['range_max']:.4g}", flush=True)
    with P.style():
        fig, ax = plt.subplots(figsize=(P.WIDTH["half"], P.WIDTH["half"] / P.RATIO))
        d = np.array(C.UNC_DIAMETERS_NM)
        for kind, (fc, ec), mk in (("seed", P.SINGLE, "o"), ("phi", P.CAT_A, "s"), ("Lp", P.CAT_B, "^")):
            for i, (_, r) in enumerate(df[df["kind"] == kind].iterrows()):
                lab = {"seed": "network realisations", "phi": "φ range", "Lp": "Lp range"}[kind] if i == 0 else None
                ax.plot(d, [r[f"D_total_{x:g}nm"] for x in d], mk + "-", color=ec, mfc=fc, lw=1.0, alpha=0.8, label=lab)
        ax.set_yscale("log")
        P.add_log_minor_ticks(ax, "y")
        ax.set_ylim(1e-4, 1.1)
        ax.set_xlabel("Particle diameter d (nm)")
        ax.set_ylabel("D / D₀")
        ax.legend(loc="lower left", fontsize=7)
        P.save(fig, OUT / "diffusion_uncertainty.pdf")
    print(f"✅ {OUT}", flush=True)


if __name__ == "__main__":
    main()
