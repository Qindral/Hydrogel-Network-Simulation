"""
3D key values of all reconstructed networks, 20 and 42 mg/mL, native and expanded by 30 % (user, 2026-12-08: "die Mesh Size im
nativen Zustand und die Mesh Size im 30%igen viel wichtiger. Und hier nochmal dann die entsprechende Cavity Size beim Strecken. Dies
soll aber auch für die 42 Milligramm/mL gemacht werden"; 3D "mit Cavity und Throat", without neck and pore bodies in the figures).
Mesh size = Amsden xi of the simulated diffusion, not L_V^-1/2 (user, 2026-12-08: "das mit der Umrechnung nicht ... ich möchte das
Mesh-Size aus den SPT-Daten am Amsden-Fit entsteht. Weil der sollte im nativen Zustand unter 20 nm sein und bei den 30% Streckung über
dem"; "Gefittet wird nur die Partikel die mobil sind. Aus dem Mittelwert D_eff/D0 fitten"; 2026-12-09: "Fokussiere dich für die
Diffusionssimmulation nur auf die 20 mg/mL ... MSD größer als 30 Nanometer ... Da sie sonst einfach als eingeschlossen gelten. Simuliere
über 10 Sekunden ... werte nur anhand der diffundieren Partikel aus"; then "Simmuliere für mindestens 2 sec für jeden Track ... es gibt
keine strenge bewertung mehr für mindest MSD"; "erstmal nur 10 14 für nativ und 35 und 50 für 30 Streckung. und für 0.3 sekunden";
evaluation over all tracers).

New version (user, 2026-12-10, docs/task_netzwerke_torch_gauss.md: the scripts run only on the new reconstructions; Gauss
Simulation the standard, Torch Simulation = V1):
Networks: 20 mg/mL = C.NET_IMAGES (< 2 nm/px) of the pipeline C.RECON_PIPELINE; 42 mg/mL = C.NET_IMAGES_CPD_42 (V3 since 2026-12-22;
before: V1 archive of GD_RECON_IMAGES_42). States NET_LAMBDAS_PAAR (1.0 / 1.1 since 2026-12-22) (periodic mirror box of sem013_expanded_diffusion,
isotropic expansion D13_VARIANT, fibril diameter D13_FIBRIL_D_NM kept), found with hydrosim.recon.netzwerke.state_dir (20 mg/mL: built by
scripts/netzwerke/netzwerke_diffusion.py; 42 mg/mL: same script, --nur-zustaende, only NET_LAMBDAS_42_SHOWN = lambda 1 listed), read with the helpers of abb_rek2_porenkennwerte_3d.py.
Per network and lambda:
  d_edm       HyPoPy EDM pore size in 3D of the reconstructed network with walls (poren_3d_waende_lambda.csv of
              scripts/auswertung_dez/poren_3d_waende.py, same lambda; user 2026-12-22: "Alle Cavity werte sollen mit Hypopy berechnet
              werden (d_EDM)"; "es sollen einfach über die rekonstruierten Netzwerke die Cavity ausgewertet werden") - the pore size of the
              figures and tables since 2026-12-22
  d_edm_box   the same measure in the periodic box of the state (abb_rek2 pore_net, cached; kept for comparison, not shown)
  cavity      local thickness mean, volume weighted (largest sphere that contains the point; geometry.cavity_lt_mean_nm of the state)
  throat      median of the throats of the SNOW pore network (largest sphere passing from one pore into the next, number weighted;
              abb_rek2 pore_net on the GD_PORE_GRID_NM grid, cached)
  also: percolation throat (throat_nm), pore bodies median, fibril volume fraction, signal (BSE / SE) and pixel size of the image
  (summary.json of the V1 batch, archive).
Summary per concentration and lambda over all networks and separately over BSE and SE images and (20 mg/mL) over the networks with
complete diffusion (images "diffusion"): n, mean, SD, median, min, max.
Mesh size, 20 mg/mL only (one value per lambda and image group, not per network): Amsden xi of the mean simulated D_eff/D0.
  D_eff/D0    long-time D/D0 of all tracers of a GD_LONG_T_SIM_S run (BD steric x F_hydro; netzwerke_diffusion.py, lang_d<d>.json),
              particles C.NET_PARTICLES_NM. A network enters only when its size series of that lambda is complete (all sizes, or up to
              the first stuck one); n of the summary row = networks in the fit.
  per size    hydrosim.recon.netzwerke.series_points: from the first stuck size on (D/D0 <= C.NET_STUCK_RATIO or no percolating
              pore cluster) D/D0 = C.NET_STUCK_RATIO. Mean per particle size over the networks; error = SD / sqrt(n) over the networks
              (n = 1: the BD bootstrap error). Sizes where every network is stuck are listed but not fitted.
  fit         the user's one-parameter fit _fit_xi (Hydrogel-Data-Analysis, as the measured SPT xi of tab_laengenskalen.py) with
              r_f = GD_AMSDEN_RF_NM over the mean D_eff/D0 against the particle radius (netzwerke.amsden_xi); summary row: mean =
              median = xi, sd = fit error, min / max = xi -+ fit error, n = networks.
A state not yet built is listed as missing and left out; a state without complete diffusion is listed as missing diffusion.
Output GD_OUT/03_Laengenskalen: tab_3d_kennwerte_netzwerke (per network and lambda), tab_3d_kennwerte (summary, long format) and
tab_3d_amsden (mean D_eff/D0 per particle size and the fit), each .csv; sidecar .json. Read by tab_laengenskalen.py and
abb_laengenskalen_streckung.py.

Run from file: scripts/grafiken_data/tab_3d_kennwerte.py (after scripts/netzwerke/netzwerke_diffusion.py)
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import _common as K  # noqa: E402
import abb_rek2_porenkennwerte_3d as R2  # noqa: E402
from hydrosim.recon import netzwerke as NW  # noqa: E402

C = K.C
QUANTITIES = {"d_edm_nm": "HyPoPy d_EDM in 3D (periodic box)", "throat_nm": "Throat (median of the pore-network throats)",
              "percolation_throat_nm": "Percolation throat (mean x, y, z)",
              "pore_bodies_nm": "Pore bodies (median)", "phi": "Fibril volume fraction"}


def networks():
    return ([(20, i) for i in [C.D13_IMAGE] + [i for i in C.NET_IMAGES if i != C.D13_IMAGE]]
            + [(42, i) for i in C.NET_IMAGES_CPD_42])        # V3 states of the 42 mg/mL networks (2026-12-22; before V1 archive)


def image_info(image):
    s = NW.v1_summary(image)
    return s.get("signal"), float(s["pixel_nm"])


def diffusion_points(image, lam):
    """{diameter: (D/D0 of all tracers, bootstrap error, stuck)} of the 0.3 s runs of C.NET_PARTICLES_NM (netzwerke.series_points);
    None without complete diffusion."""
    d = R2.state_dir(image, lam)
    rows = {}
    for dia in C.NET_PARTICLES_NM:
        p = d / f"lang_d{float(dia):g}.json"
        rows[float(dia)] = json.loads(p.read_text(encoding="utf-8")) if p.exists() else None
    return NW.series_points(rows, tuple(float(x) for x in C.NET_PARTICLES_NM))


AMSDEN_NAME = "Mesh size, Amsden xi fitted to the mean D_eff/D0 of the 0.3 s runs (all tracers)"


def amsden_fit(points):
    """Mean D_eff/D0 per particle size over the networks (netzwerke.mean_over_networks) and the user's _fit_xi over the sizes where
    at least one network is not stuck (netzwerke.amsden_xi). points: list of {diameter: (ratio, se, stuck)} (one per network).
    Returns (table of the means, column in_fit; xi, xi_err)."""
    m = NW.mean_over_networks(points)
    t = pd.DataFrame([{"particle_d_nm": r["d_nm"], "mean_D_ratio": r["mean"], "error": r["err"], "n_used": r["n"], "n_stuck": r["n_stuck"],
                       "n_networks": len(points), "in_fit": r["in_fit"]} for r in m])
    f = t[t["in_fit"]] if not t.empty else t
    if f.empty:
        return t, np.nan, np.nan
    xi, xe = NW.amsden_xi(f["particle_d_nm"].to_numpy(), f["mean_D_ratio"].to_numpy(), f["error"].to_numpy())
    return t, xi, xe


def walled_edm():
    """d_EDM,3D with walls of the reconstructed networks per (image, lambda): poren_3d_waende_lambda.csv (scripts/auswertung_dez/
    poren_3d_waende.py, run it first)."""
    import tab_laengenskalen as TL
    p = TL.PORES_3D.with_name("poren_3d_waende_lambda.csv")
    t = pd.read_csv(p, encoding="utf-8-sig", comment="#")
    return {(r.image, round(float(r["lambda"]), 6)): float(r.d_EDM_3D_nm) for _, r in t.iterrows()}


def collect():
    rows, missing, no_xi, pts = [], [], [], {}
    edm = walled_edm()
    for conc, image in networks():
        signal, px = image_info(image)
        for lam in (C.NET_LAMBDAS_PAAR if conc == 20 else C.NET_LAMBDAS_42_SHOWN):   # user 2026-12-22: two lambdas; 42 mg/mL lambda 1 only
            if not (R2.state_dir(image, lam) / "state.json").exists():
                missing.append((image, lam))
                continue
            st, net = R2.native(image, lam)
            pn = R2.pore_net(image, net, lam)
            has_diff = conc == 20                                     # diffusion: 20 mg/mL only (user, 2026-12-09)
            mp_ = diffusion_points(image, lam) if has_diff else None
            if mp_ is None and has_diff:
                no_xi.append((image, lam))
            elif mp_ is not None:
                pts[(image, lam)] = mp_
            r = {"concentration_mg_ml": conc, "image": image, "lambda": float(lam), "signal": signal, "pixel_nm": px,
                 "d_edm_nm": edm[(image, round(float(lam), 6))], "d_edm_box_nm": float(pn["d_edm"]), "cavity_nm": st["geometry"]["cavity_lt_mean_nm"], "throat_nm": float(np.median(pn["throat_d"])),
                 "diffusing_sizes": np.nan if mp_ is None else len(mp_), "percolation_throat_nm": st["throat_nm"],
                 "pore_bodies_nm": float(np.median(pn["pore_d"])), "phi": st["phi"]}
            rows.append(r)
            print(f"  {conc} mg/mL {image} ({signal}, {px:.2f} nm/px), lambda {lam:g}: d_EDM {r['d_edm_nm']:.1f}, cavity {r['cavity_nm']:.1f}, throat "
                  f"{r['throat_nm']:.1f}, diffusing sizes {r['diffusing_sizes']}, phi {r['phi']:.4f}")
    return pd.DataFrame(rows), missing, no_xi, pts


def summary(df, pts):
    out, means = [], []
    for (conc, lam), g in df.groupby(["concentration_mg_ml", "lambda"]):
        groups = [("all", g), ("BSE", g[g["signal"] == "BSE"]), ("SE", g[g["signal"] == "SE"])]
        if conc == 20:                                      # the networks with complete 0.3 s diffusion at this lambda
            groups.append(("diffusion", g[[(i, lam) in pts for i in g["image"]]]))
        for grp, sub in groups:
            if sub.empty:
                continue
            for q, name in QUANTITIES.items():
                v = sub[q].dropna()
                if v.empty:
                    continue
                out.append({"concentration_mg_ml": conc, "lambda": lam, "images": grp, "quantity": q, "name": name, "n": len(v),
                            "mean": v.mean(), "sd": v.std(ddof=1), "median": v.median(), "min": v.min(), "max": v.max()})
            p = [pts[(i, lam)] for i in sub["image"] if (i, lam) in pts]
            if not p:
                continue
            t, xi, xe = amsden_fit(p)
            out.append({"concentration_mg_ml": conc, "lambda": lam, "images": grp, "quantity": "amsden_xi_nm", "name": AMSDEN_NAME,
                        "n": len(p), "mean": xi, "sd": xe, "median": xi, "min": xi - xe, "max": xi + xe})
            means.append(t.assign(concentration_mg_ml=conc, **{"lambda": lam}, images=grp, xi_nm=xi, xi_err_nm=xe))
    return pd.DataFrame(out), (pd.concat(means, ignore_index=True) if means else pd.DataFrame())


def main():
    print(f"3D key values: 20 mg/mL {C.RECON_PIPELINE_NAMES[C.RECON_PIPELINE]}, 42 mg/mL {C.RECON_PIPELINE_NAMES[C.RECON_PIPELINE]}, native and expanded")
    df, missing, no_xi, pts = collect()
    if missing:
        print(f"  WARNING: {len(missing)} states missing (scripts/netzwerke/netzwerke_diffusion.py): " + ", ".join(f"{i} λ{l:g}" for i, l in missing))
    if no_xi:
        print(f"  WARNING: {len(no_xi)} 20 mg/mL states without complete diffusion (netzwerke_diffusion.py; left out of the "
              "Amsden fit): " + ", ".join(f"{i} λ{l:g}" for i, l in no_xi))
    sm, means = summary(df, pts)
    f = K.folder("scales")
    notes = [f"20 mg/mL: {C.RECON_PIPELINE_NAMES[C.RECON_PIPELINE]} (images {', '.join(C.NET_IMAGES)}); 42 mg/mL: {C.RECON_PIPELINE_NAMES[C.RECON_PIPELINE]} (images {', '.join(C.NET_IMAGES_CPD_42)}). "
             f"States lambda = {', '.join(f'{l:g}' for l in C.NET_LAMBDAS_PAAR)} of the periodic boxes (sem013_expanded_diffusion, "
             f"variant {C.D13_VARIANT}, fibril diameter {C.D13_FIBRIL_D_NM:g} nm kept). Cavity = local thickness mean (volume weighted), "
             f"throat = median of the SNOW pore-network throats ({C.GD_PORE_GRID_NM:g} nm grid), mesh size = Amsden xi (the user's _fit_xi, "
             f"r_f = {C.GD_AMSDEN_RF_NM:g} nm) of the simulated long-time D_eff/D0 of all tracers of {C.GD_LONG_T_SIM_S:g} s BD runs "
             f"(sigma {C.GD_LONG_SIGMA_NM:g} nm, {C.GD_LONG_N_TRACERS} tracers), particles " + ", ".join(f"{d:g}" for d in C.NET_PARTICLES_NM)
             + f" nm, stuck from D/D0 <= {C.NET_STUCK_RATIO:g} on (counted with that value), mean per size over the networks (error SD / "
             "sqrt(n)); 20 mg/mL only; one fit per lambda and image group; sd and min / max of that row = fit error."]
    if missing:
        notes.append(f"{len(missing)} states missing at the time of writing: " + ", ".join(f"{i} λ{l:g}" for i, l in missing))
    if no_xi:
        notes.append(f"{len(no_xi)} states without complete diffusion (not in the Amsden fit) at the time of writing: "
                     + ", ".join(f"{i} λ{l:g}" for i, l in no_xi))
    K.write_data(df, f / "tab_3d_kennwerte_netzwerke", "3D key values per reconstructed network and expansion", notes)
    K.write_data(sm, f / "tab_3d_kennwerte", "3D key values per concentration and expansion (all networks, BSE and SE images)", notes)
    K.write_data(means, f / "tab_3d_amsden", f"Mean simulated D_eff/D0 of the {C.GD_LONG_T_SIM_S:g} s runs (20 mg/mL) and the Amsden fit", notes)
    K.sidecar(f / "tab_3d_kennwerte", {"missing": missing, "missing_xi": no_xi, "lambdas": list(C.NET_LAMBDAS_PAAR),
                                       "summary": sm.to_dict(orient="records")})
    show = sm[(sm["images"] == "all") & sm["quantity"].isin(["d_edm_nm", "pore_bodies_nm", "phi", "amsden_xi_nm"])]
    print(show[["concentration_mg_ml", "lambda", "quantity", "n", "mean", "sd", "min", "max"]].round(2).to_string(index=False))


if __name__ == "__main__":
    main()
