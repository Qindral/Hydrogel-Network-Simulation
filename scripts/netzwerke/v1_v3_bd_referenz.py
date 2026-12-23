"""
Reference table of the long-time BD of the Torch (V1) and Gauss (V3) Simulation networks (user, 2026-12-22: "Simuliere alle V1 Netze
das BD für 35 und 50 nm für Lambda 1, 1.2, 1.3 und speichere sie als referenz ab").
Reads the states of scripts/netzwerke/netzwerke_diffusion.py (NET_STATE_OUT/<pipeline>/<image>/lam<lambda>: state.json, lang_d35.json,
lang_d50.json; V1 working copies in Zustaende/torch, the frozen archive is not read here) for the 20 mg/mL images C.NET_IMAGES at every
computed lambda of C.NET_LAMBDAS, and for 42 mg/mL C.NET_IMAGES_CPD_42 at C.NET_LAMBDAS_42_SHOWN only (user 2026-12-22: no 42 mg/mL
with lambda > 1).
Per network and lambda: fibril volume fraction, z height of the periodic mirror box (box_nm[2]), D_eff/D0 of 35 and 50 nm (series stop rule netzwerke.series_points).
Pooled (20 mg/mL): mean over the networks (abb_aufblaehung_diffusion.pooled) and lambda* against SPT (lambda_spt_abgleich.crossing per
size, joint_lambda for both sizes), for V1 and V3 separately. A pipeline is pooled only at the lambdas where every network is complete.
Output: <NET_OUT>/Vergleich/v1_v3_bd_referenz.csv (per network), v1_v3_bd_referenz_gemittelt.csv (pooled), v1_v3_bd_referenz_lambda.csv.
Run from file: scripts/netzwerke/v1_v3_bd_referenz.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "auswertung_dez"))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import _dez as Z  # noqa: E402
import abb_aufblaehung_diffusion as A  # noqa: E402
import lambda_spt_abgleich as LS  # noqa: E402
from hydrosim.recon import netzwerke as NW  # noqa: E402

C = Z.C
SIZES = A.SHOWN
NAME = {"torch": "V1 (Torch)", "gauss": "V3 (Gauss)"}


def rows(pipeline, image, lams):
    out = []
    for lam in lams:
        d = Path(C.NET_STATE_OUT) / pipeline / image / f"lam{lam:.6f}"
        if not (d / "state.json").exists():
            continue
        st = json.loads((d / "state.json").read_text(encoding="utf-8"))
        raw = {s: (json.loads((d / f"lang_d{s:g}.json").read_text(encoding="utf-8")) if (d / f"lang_d{s:g}.json").exists() else None)
               for s in SIZES}
        sp = NW.series_points(raw, SIZES)
        if sp is None:
            continue
        box = st.get("box_nm") or st.get("params", {}).get("box_nm")
        for s in SIZES:
            r = raw[s] or {}
            out.append({"pipeline": NAME[pipeline], "image": image, "conc_mg_ml": int(image.split("mg_")[0]), "lambda": lam, "diameter_nm": s,
                        "D_eff_over_D0": sp[s][0], "se": sp[s][1], "stuck": sp[s][2], "phi": st["phi"],
                        "box_z_nm": float(box[2]) if box else np.nan, "t_sim_s": r.get("t_sim_s"), "n_tracers": r.get("n_tracers"),
                        "trapped_fraction": 1 - r["fraction_percolating"] if "fraction_percolating" in r else np.nan,   # as abb_aufblaehung
                        "state": str(d)})
    return out


def main():
    out = Path(C.NET_OUT) / "Vergleich"
    out.mkdir(parents=True, exist_ok=True)
    allr = pd.DataFrame([r for p in ("torch", "gauss")
                         for im, lams in [*((i, C.NET_LAMBDAS) for i in C.NET_IMAGES), *((i, C.NET_LAMBDAS_42_SHOWN) for i in C.NET_IMAGES_CPD_42)]
                         for r in rows(p, im, lams)])
    Z.write_data(allr, out / "v1_v3_bd_referenz")
    s = LS.spt()
    pools, lam_rows = [], []
    for pipe, g in allr[allr["conc_mg_ml"] == 20].groupby("pipeline"):
        n_img = g["image"].nunique()
        full = [lam for lam, t in g.groupby("lambda") if t["image"].nunique() == len(C.NET_IMAGES)]
        p = A.pooled(g[g["lambda"].isin(full)]).assign(pipeline=pipe, networks_total=n_img)
        pools.append(p)
        lams = np.array(sorted(full))
        ys, es, ts, tes = [], [], [], []
        for r in s.itertuples():
            d = LS.SIM_OF_NOMINAL[float(r.nominal_size_nm)]
            q = p[p["diameter_nm"] == d].sort_values("lambda")
            y, e = q["D_eff_over_D0"].to_numpy(), q["se"].to_numpy()
            ys.append(y); es.append(e); ts.append(r.deff_over_d0); tes.append(r.deff_over_d0_err)
            lam_rows.append({"pipeline": pipe, "row": f"{d:g} nm", "lambdas": " ".join(f"{v:g}" for v in lams),
                             "lambda_star": LS.crossing(lams, y, r.deff_over_d0) if len(lams) > 1 else np.nan,
                             "spt_deff_over_d0": r.deff_over_d0, "spt_err": r.deff_over_d0_err})
        if len(lams) > 1:
            lam, lo, hi, c2, _, _ = LS.joint_lambda(lams, ys, es, ts, tes)
            lam_rows.append({"pipeline": pipe, "row": "both sizes (chi2)", "lambdas": " ".join(f"{v:g}" for v in lams), "lambda_star": lam,
                             "lambda_low": lo, "lambda_high": hi, "chi2_min": c2})
    P = pd.concat(pools, ignore_index=True)
    phi = allr.groupby(["pipeline", "conc_mg_ml", "lambda"]).agg(phi_mean=("phi", "mean"), box_z_mean_nm=("box_z_nm", "mean"),
                                                                 networks=("image", "nunique")).reset_index()
    Z.write_data(P, out / "v1_v3_bd_referenz_gemittelt")
    Z.write_data(pd.DataFrame(lam_rows), out / "v1_v3_bd_referenz_lambda")
    Z.write_data(phi, out / "v1_v3_bd_referenz_phi")
    pd.set_option("display.width", 250)
    print(phi.round(4).to_string(index=False))
    print(P[["pipeline", "lambda", "diameter_nm", "D_eff_over_D0", "se", "networks"]].round(4).to_string(index=False))
    print(pd.DataFrame(lam_rows).round(4).to_string(index=False))


if __name__ == "__main__":
    main()
