"""
Expansion factor lambda at which the simulated diffusion matches the SPT values of the Data chapter (user, 2026-12-17: "den Wert haben,
wo Lambda im Diffusionsexperiment am nächsten den Werten aus dem Data Chapter ergeben. Nutze dafür die aktuellsten Datenwerte aus dem
PKL ... cache\\spt_buffer_hydrogel").

SPT (read-only): SPT_PKL = Hydrogel-Data-Analysis .../cache/spt_buffer_hydrogel/spt_figure_data.pkl, table "amsden_ratios": D_eff/D0 of
the 20 mg/mL hydrogel per particle size (weighted mean D of the MSD = 4 D tau^n fits / DLS D0, propagated error), x = DLS diameter.
Simulation: the pooled D_eff/D0 of figure 4.28 (abb_aufblaehung_diffusion.rows_of / pooled: Gauss Simulation, all C.NET_IMAGES,
lambda C.NET_LAMBDAS, long-time BD x Brinkman, mean over the networks +- SD / sqrt(n)); simulated sizes 35 / 50 nm stand for the DLS
diameters 34.8 / 50.5 nm (as figure 4.28).
lambda*:
  per size     crossing(): lambda where the simulated curve, linearly interpolated between the lambda steps, equals the SPT value;
               range from SPT value -+ its error (the curve rises with lambda)
  both sizes   joint_lambda(): minimum of chi2(lambda) = sum over sizes ((sim(lambda) - SPT) / sigma)^2, sigma^2 = SPT error^2 + sim
               error^2 (both interpolated linearly), on a 0.0005 grid; 1-sigma range where chi2 <= chi2_min + 1
  per network  the same per-size crossing for every network (spread of the networks)
Test: tests/test_validation.py::test_lambda_spt_abgleich_known_answer.

Output AUSWERTUNG_DEZ/Diffusion_3D: lambda_spt_abgleich.csv (per size, joint, per network), lambda_spt_abgleich_chi2.csv.

Run from file: scripts/auswertung_dez/lambda_spt_abgleich.py
"""
import pickle
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import _dez as Z  # noqa: E402

C = Z.C
SPT_PKL = C.GD_SPT_FIGURE_PKL                    # from user, 2026-12-17; read-only
SIM_OF_NOMINAL = {20.0: 35.0, 50.0: 50.0}        # SPT nominal size -> simulated diameter (as figure 4.28)
GRID_STEP = 0.0005


def crossing(lams, y, target):
    """lambda where the piecewise-linear curve (lams, y), increasing in lambda, reaches target; nan outside the lambda range."""
    lams, y = np.asarray(lams, float), np.asarray(y, float)
    if not np.all(np.diff(y) > 0):
        raise ValueError("simulated D_eff/D0 must increase with lambda")
    if target < y[0] or target > y[-1]:
        return float("nan")
    return float(np.interp(target, y, lams))


def joint_lambda(lams, ys, es, targets, terrs, step=GRID_STEP):
    """Minimum of chi2(lambda) over the sizes (rows of ys / es, linearly interpolated); returns (lambda*, low, high, chi2_min, grid, chi2)."""
    g = np.arange(lams[0], lams[-1] + step / 2, step)
    chi2 = np.zeros_like(g)
    for y, e, t, te in zip(ys, es, targets, terrs):
        s, se = np.interp(g, lams, y), np.interp(g, lams, e)
        chi2 += (s - t) ** 2 / (te ** 2 + se ** 2)
    k = int(np.argmin(chi2))
    ok = g[chi2 <= chi2[k] + 1.0]
    return float(g[k]), float(ok.min()), float(ok.max()), float(chi2[k]), g, chi2


def spt():
    data = pickle.load(open(SPT_PKL, "rb"))
    t = data["amsden_ratios"].copy()
    t["created"] = str(data["created"])
    return t


def main():
    import abb_aufblaehung_diffusion as A
    out = Z.folder("Diffusion_3D")
    s = spt()
    allr = pd.DataFrame([r for im in C.NET_IMAGES for r in A.rows_of(im)])
    pool = A.pooled(allr)
    lams = np.array(sorted(pool["lambda"].unique()))
    rows, ys, es, ts, tes = [], [], [], [], []
    for r in s.itertuples():
        d = SIM_OF_NOMINAL[float(r.nominal_size_nm)]
        p = pool[pool["diameter_nm"] == d].sort_values("lambda")
        y, e = p["D_eff_over_D0"].to_numpy(), p["se"].to_numpy()
        ys.append(y); es.append(e); ts.append(r.deff_over_d0); tes.append(r.deff_over_d0_err)
        lo, hi = crossing(lams, y, r.deff_over_d0 - r.deff_over_d0_err), crossing(lams, y, r.deff_over_d0 + r.deff_over_d0_err)
        net = []
        for im, g in allr[allr["diameter_nm"] == d].groupby("image"):
            g = g.sort_values("lambda")
            try:
                x = crossing(g["lambda"], g["D_eff_over_D0"], r.deff_over_d0)
            except ValueError:
                x = float("nan")
            net.append(x)
            rows.append({"row": "network", "image": im, "sim_diameter_nm": d, "spt_dls_nm": r.dls_diameter_nm, "lambda_star": x})
        net = np.array(net)
        rows.append({"row": "pooled, per size", "image": "pooled", "sim_diameter_nm": d, "spt_dls_nm": r.dls_diameter_nm,
                     "spt_deff_over_d0": r.deff_over_d0, "spt_err": r.deff_over_d0_err, "lambda_star": crossing(lams, y, r.deff_over_d0),
                     "lambda_low": lo, "lambda_high": hi, "networks_mean": float(np.nanmean(net)), "networks_sd": float(np.nanstd(net, ddof=1)),
                     "networks_n": int(np.isfinite(net).sum()), "spt_pkl_created": r.created})
    lam, lo, hi, c2, g, chi2 = joint_lambda(lams, ys, es, ts, tes)
    rows.append({"row": "pooled, both sizes (chi2)", "image": "pooled", "lambda_star": lam, "lambda_low": lo, "lambda_high": hi,
                 "chi2_min": c2, "spt_pkl_created": s["created"].iloc[0]})
    T = pd.DataFrame(rows)
    Z.write_data(T, out / "lambda_spt_abgleich")
    Z.write_data(pd.DataFrame({"lambda": g, "chi2": chi2}), out / "lambda_spt_abgleich_chi2")
    pd.set_option("display.width", 250)
    print(T[T["row"] != "network"].round(4).to_string(index=False))
    print(T[T["row"] == "network"].pivot(index="image", columns="sim_diameter_nm", values="lambda_star").round(3).to_string())


if __name__ == "__main__":
    main()
