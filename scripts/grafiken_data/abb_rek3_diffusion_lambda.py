"""
Diffusion in the 3D simulation against the expansion lambda: dissertation figures and table (user, 2026-12-13: "Wir bleiben bei
r_f = 5 nm der Amsden Fit mit Lambda 1 und dem Lambda 1.2 wird gegenüber gestellt. beide Lambda beim Amsden in einen Graph"; "Es wird für
die Dissertationsbilder ausschließlich der Gauss angewandt, als Bezeichnung wird nur 3D Simmulation angegeben"; "Auch Partikel
D_eff_Sim/D_eff_SPT vs L in einem Grafen"; "Eine Tabelle mit Lambda, Protein Fraction, Porösität, xi_mob Simmuliert, Porengröße Hypopy").

Data: only the caches of scripts/netzwerke/netzwerke_diffusion.py for the pipeline C.RECON_PIPELINE (Gauss Simulation, named
C.GD_DIFF_SIM_LABEL in the figures), images C.NET_IMAGES (20 mg/mL, < 2 nm/px), states C.NET_STATE_OUT/<pipeline>/<image>/lam<lambda>/
(state.json, lang_d<d>.json), fibril radius D13_FIBRIL_D_NM / 2 = 5 nm. A state whose size series is not complete is left out and
listed (sidecar "missing").
  Series     hydrosim.recon.netzwerke.series_points: sizes C.NET_PARTICLES_NM up to the first stuck particle; that one and all larger
             count with D/D0 = C.NET_STUCK_RATIO.
  Mean       over the networks, error SD / sqrt(n) (netzwerke.mean_over_networks).
  Amsden     the user's _fit_xi over the means (netzwerke.amsden_xi), r_f = C.GD_AMSDEN_RF_NM; sizes where every network is stuck are
             not fitted. xi_mob = this xi.
  SPT        20 mg/mL, C.GD_SPT_SIZE_DATA rows "SPT" in the fit (DLS diameters 34.8 / 50.5 nm), fitted in the same way (as
             scripts/netzwerke/netzwerke_diffusion_abb.spt_measured).
Outputs C.GD_OUT/02_Rekonstruktion_3D:
  abb_rek3_amsden_lambda.pdf    one panel: mean D_eff/D0 of the 3D simulation at the lambdas C.GD_DIFF_AMSDEN_LAMBDAS (points +- SEM,
                                thin joining line, Amsden curve in the dark tone of the series) and SPT (stars, dashed Amsden curve);
                                y linear 0-1. Data: abb_rek3_amsden_lambda_daten.csv.
  abb_rek4_deff_sim_spt.pdf     one panel: D_eff,sim / D_eff,SPT against lambda (C.NET_LAMBDAS) for the SPT particles; simulated size
                                = the size of C.NET_PARTICLES_NM within SPT_MATCH_NM of the DLS diameter (35 / 50 nm). Ratio of the
                                D/D0 values (D0 of both from the particle diameter; 35 vs 34.8 nm and 50 vs 50.5 nm differ < 1 % in D0),
                                error by Gaussian propagation of the SEM of the simulation and the SPT error; y logarithmic, line at 1.
                                Data: abb_rek4_deff_sim_spt_daten.csv.
  tab_rek_diffusion_lambda.csv  per lambda (user, 2026-12-13: "Hypopy ist EDM es gibt kein Hypopy LT ... wir brauchen LT nicht in der
                                Tabelle ... die Porösität nicht - da sie 1-phi ist und xi_mob benötigt noch einen Fehlerwert"): networks,
                                protein fraction (fibril volume fraction phi of the state, Monte-Carlo, measure_volume_fraction) mean +- SD
                                over the networks; xi_mob (Amsden fit over the network means) +- its fit error (as the SPT xi), and the SD
                                of xi fitted to each network alone (sizes not stuck in that network, errors of its BD run); HyPoPy pore size
                                d_EDM of the 3D cuts (hypopy_bridge.cross_sections every D13_CUT_STEP_NM in x, y, z) mean +- SD over the
                                networks; last row SPT (xi_mob only).
  abb_rek3_diffusion_lambda.json  sidecar with the numbers shown.

Run from file: scripts/grafiken_data/abb_rek3_diffusion_lambda.py   (after scripts/netzwerke/netzwerke_diffusion.py)
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import matplotlib.ticker as mticker  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

import _common as K  # noqa: E402
from hydrosim.recon import netzwerke as NW  # noqa: E402

C, PL, plt = K.C, K.PL, K.plt
PIPE = C.RECON_PIPELINE
LABEL = C.GD_DIFF_SIM_LABEL
SIZES = tuple(float(d) for d in C.NET_PARTICLES_NM)
LAM_COLOR = {1.0: K.NATIVE, 1.2: ("#E2583A", "#B23E26")}   # native = category A (_common.NATIVE); expanded orange-red as the earlier
                                                          # Amsden 3D figure (user, 2026-12-09: "das Coloring mit den expanded soll
                                                          # Orange rot sein")
LAM_MARKER = {1.0: "o", 1.2: "s"}
SPT_MATCH_NM = 3.0                                        # simulated size used for an SPT particle: within this distance of its DLS diameter
XMAX = 80.0


def spt_measured():
    t = pd.read_csv(C.GD_SPT_SIZE_DATA, encoding="utf-8-sig")
    t = t[(t["method"] == "SPT") & t["in_fit"].astype(bool)].sort_values("diameter_nm")
    d, y, e = (t[c].to_numpy(float) for c in ("diameter_nm", "deff_over_d0", "deff_over_d0_err"))
    lab = t["label_dls_nm"].to_numpy(float)
    nominal = t["nominal_size_nm"].to_numpy(float)
    xi, xe = NW.amsden_xi(d, y, e)
    return {"d": d, "y": y, "e": e, "label": lab, "nominal": nominal, "xi": xi, "xi_err": xe}


def collect():
    out = {}
    for lam in C.NET_LAMBDAS:
        pts, states, missing = {}, {}, []
        for im in C.NET_IMAGES:
            d = NW.state_dir(im, lam, PIPE)
            if not (d / "state.json").exists():
                missing.append(im)
                continue
            st = json.loads((d / "state.json").read_text(encoding="utf-8"))
            if abs(st["params"]["fibril_d_nm"] - 2 * C.GD_AMSDEN_RF_NM) > 1e-9:
                raise ValueError(f"{d}: fibril diameter {st['params']['fibril_d_nm']} nm, expected {2 * C.GD_AMSDEN_RF_NM:g} nm")
            rows = {}
            for s in SIZES:
                p = d / f"lang_d{s:g}.json"
                rows[s] = json.loads(p.read_text(encoding="utf-8")) if p.exists() else None
            sp = NW.series_points(rows, SIZES)
            if sp is None:
                missing.append(im)
                continue
            pts[im], states[im] = sp, st
        mean = NW.mean_over_networks(list(pts.values())) if pts else []
        fit = [m for m in mean if m["in_fit"]]
        xi = NW.amsden_xi([m["d_nm"] for m in fit], [m["mean"] for m in fit], [m["err"] for m in fit]) if fit else (np.nan, np.nan)
        out[lam] = {"points": pts, "states": states, "missing": missing, "mean": mean, "xi": xi}
    return out


def lam_text(lam):
    return "λ = 1 (CPD structure)" if lam == 1 else f"λ = {lam:g} (expanded {100 * (lam - 1):.0f} %)"


def fig_amsden(data, spt, path):
    dd = np.linspace(0, XMAX, 400)
    W = PL.WIDTH["narrow"]
    rows, hs = [], []
    with PL.style():
        fig, ax = plt.subplots(figsize=(W, W / PL.RATIO), constrained_layout=True)
        for lam in C.GD_DIFF_AMSDEN_LAMBDAS:
            r = data[lam]
            base, dark = LAM_COLOR[lam]
            d = np.array([m["d_nm"] for m in r["mean"]])
            y = np.array([m["mean"] for m in r["mean"]])
            e = np.array([m["err"] for m in r["mean"]])
            ax.plot(d, y, "-", color=base, lw=0.6, zorder=3)
            ax.errorbar(d, y, yerr=e, fmt=LAM_MARKER[lam], ms=5, color=base, mec=dark, ecolor=dark, elinewidth=0.8, capsize=2, zorder=4)
            ax.plot(dd, NW.amsden_curve(dd, r["xi"][0]), color=dark, lw=1.3, zorder=3)
            hs.append(Line2D([], [], color=dark, lw=1.3, marker=LAM_MARKER[lam], ms=5, mfc=base, mec=dark,
                             label=f"{LABEL}, {lam_text(lam)}: ξ = {r['xi'][0]:.1f} nm"))
            rows += [{"source": LABEL, "lambda": lam, "diameter_nm": m["d_nm"], "D_eff_over_D0": m["mean"], "sem": m["err"],
                      "networks": m["n"], "networks_stuck": m["n_stuck"], "in_fit": m["in_fit"], "xi_mob_nm": r["xi"][0],
                      "xi_mob_err_nm": r["xi"][1]} for m in r["mean"]]
        ax.plot(dd, NW.amsden_curve(dd, spt["xi"]), color=PL.REFERENCE[1], lw=1.0, ls=PL.DASH_THEORY, zorder=2)
        ax.errorbar(spt["d"], spt["y"], yerr=spt["e"], fmt="*", ms=9, color=PL.REFERENCE[0], mec=PL.REFERENCE[1], ecolor=PL.REFERENCE[1],
                    capsize=2, zorder=5)
        hs.append(Line2D([], [], color=PL.REFERENCE[1], lw=1.0, ls=PL.DASH_THEORY, marker="*", ms=9, mfc=PL.REFERENCE[0],
                         mec=PL.REFERENCE[1], label=f"SPT, native gel: ξ = {spt['xi']:.1f} nm"))
        rows += [{"source": "SPT", "lambda": np.nan, "diameter_nm": d, "D_eff_over_D0": y, "sem": e, "networks": np.nan,
                  "networks_stuck": np.nan, "in_fit": True, "xi_mob_nm": spt["xi"], "xi_mob_err_nm": spt["xi_err"]}
                 for d, y, e in zip(spt["d"], spt["y"], spt["e"])]
        ax.set_xlim(0, XMAX)
        ax.set_ylim(0, 1.0)
        ax.set_xlabel("Particle diameter (nm)")
        ax.set_ylabel(r"$D_\mathrm{eff}/D_0$")
        ax.legend(handles=hs, loc="upper right", fontsize=6.5, handlelength=2.6)
        K.save_plot(fig, path)
    return pd.DataFrame(rows)


def ratio_rows(data, spt):
    rows = []
    for k in range(len(spt["d"])):
        j = int(np.argmin([abs(s - spt["d"][k]) for s in SIZES]))
        if abs(SIZES[j] - spt["d"][k]) > SPT_MATCH_NM:
            continue
        s = SIZES[j]
        for lam in C.NET_LAMBDAS:
            m = next((x for x in data[lam]["mean"] if x["d_nm"] == s), None)
            if m is None:
                continue
            q = m["mean"] / spt["y"][k]
            qe = q * np.hypot(m["err"] / m["mean"], spt["e"][k] / spt["y"][k])
            rows.append({"particle_dls_nm": spt["label"][k], "nominal_nm": spt["nominal"][k], "spt_diameter_nm": spt["d"][k],
                         "sim_diameter_nm": s, "lambda": lam, "sim_D_over_D0": m["mean"], "sim_sem": m["err"], "networks": m["n"],
                         "networks_stuck": m["n_stuck"], "spt_D_over_D0": spt["y"][k], "spt_err": spt["e"][k], "ratio_sim_over_spt": q,
                         "ratio_err": qe})
    return pd.DataFrame(rows)


def fig_ratio(df, path):
    W = PL.WIDTH["narrow"]
    lams = sorted(C.NET_LAMBDAS)
    with PL.style():
        fig, ax = plt.subplots(figsize=(W, W / PL.RATIO), constrained_layout=True)
        ax.axhline(1.0, color="0.45", lw=0.8, ls=PL.DASH_THEORY, zorder=1)
        ax.text(lams[0] - 0.02, 1.0, f"{LABEL} = SPT", ha="left", va="bottom", fontsize=6.5, color="0.35")
        for (lab, nom), t in df.groupby(["particle_dls_nm", "nominal_nm"]):
            base, dark = PL.SIZE_COLORS[float(nom)]
            t = t.sort_values("lambda")
            ax.errorbar(t["lambda"], t["ratio_sim_over_spt"], yerr=t["ratio_err"], fmt="o" if lab < 40 else "s", ms=5, ls="-", lw=1.0,
                        color=dark, mfc=base, mec=dark, ecolor=dark, capsize=2, zorder=3, label=f"{lab:g} nm")
        ax.set_yscale("log")
        lo = min(0.15, 0.8 * (df["ratio_sim_over_spt"] - df["ratio_err"]).clip(lower=1e-3).min())
        hi = max(3.0, 1.25 * (df["ratio_sim_over_spt"] + df["ratio_err"]).max())
        ax.set_ylim(lo, hi)
        PL.add_log_minor_ticks(ax, "y")
        ax.yaxis.set_major_locator(mticker.FixedLocator([v for v in (0.01, 0.02, 0.05, 0.1, 0.2, 0.5, 1, 2, 5, 10) if lo <= v <= hi]))
        ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"{v:g}"))
        ax.set_xticks(lams)
        ax.set_xlim(lams[0] - 0.03, lams[-1] + 0.03)
        ax.set_xlabel("Expansion λ")
        ax.set_ylabel(r"$D_\mathrm{eff,sim}\,/\,D_\mathrm{eff,SPT}$")
        ax.legend(title="Particle (DLS)", loc="lower right", fontsize=6.5, title_fontsize=6.5)
        K.save_plot(fig, path)


def xi_per_network(sp):
    """Amsden xi of one network: its sizes that are not stuck, errors of its BD run (series_points); NaN with fewer than one size."""
    d = [k for k, v in sp.items() if not v[2]]
    return NW.amsden_xi(d, [sp[k][0] for k in d], [sp[k][1] for k in d])[0] if d else np.nan


def table(data, spt):
    rows = []
    sd = lambda v: float(np.std(v, ddof=1)) if len(v) > 1 else np.nan  # noqa: E731
    for lam in sorted(C.NET_LAMBDAS):
        st = list(data[lam]["states"].values())
        phi = np.array([s["phi"] for s in st])
        edm = np.array([s["hypopy"]["edm_nm"][0] for s in st])
        xin = np.array([xi_per_network(sp) for sp in data[lam]["points"].values()])
        rows.append({"lambda": lam, "networks": len(st), "protein_fraction_pct": 100 * phi.mean(), "protein_fraction_sd_pct": 100 * sd(phi),
                     "xi_mob_sim_nm": data[lam]["xi"][0], "xi_mob_sim_fit_err_nm": data[lam]["xi"][1],
                     "xi_mob_sim_sd_networks_nm": sd(xin[np.isfinite(xin)]),
                     "hypopy_pore_size_edm_nm": edm.mean(), "hypopy_pore_size_edm_sd_nm": sd(edm)})
    rows.append({"lambda": "SPT (measured, native)", "networks": np.nan, "xi_mob_sim_nm": spt["xi"], "xi_mob_sim_fit_err_nm": spt["xi_err"]})
    return pd.DataFrame(rows)


def main():
    out = K.folder("recon")
    print(f"Diffusion in the {LABEL} ({C.RECON_PIPELINE_NAMES[PIPE]}) against lambda, r_f = {C.GD_AMSDEN_RF_NM:g} nm")
    data, spt = collect(), spt_measured()
    for lam in C.NET_LAMBDAS:
        print(f"  lambda {lam:g}: {len(data[lam]['points'])} networks, xi {data[lam]['xi'][0]:.1f} +- {data[lam]['xi'][1]:.1f} nm"
              + (f", missing {', '.join(data[lam]['missing'])}" if data[lam]["missing"] else ""))
    am = fig_amsden(data, spt, out / "abb_rek3_amsden_lambda.pdf")
    K.write_data(am, out / "abb_rek3_amsden_lambda_daten", "")
    rq = ratio_rows(data, spt)
    fig_ratio(rq, out / "abb_rek4_deff_sim_spt.pdf")
    K.write_data(rq, out / "abb_rek4_deff_sim_spt_daten", "")
    tb = table(data, spt)
    K.write_data(tb, out / "tab_rek_diffusion_lambda", "")
    print(tb.to_string(index=False, float_format=lambda v: f"{v:.2f}"))
    print(rq[["particle_dls_nm", "lambda", "ratio_sim_over_spt", "ratio_err", "networks_stuck"]].to_string(index=False))
    K.sidecar(out / "abb_rek3_diffusion_lambda", {
        "pipeline": PIPE, "label": LABEL, "r_f_nm": C.GD_AMSDEN_RF_NM, "amsden_lambdas": list(C.GD_DIFF_AMSDEN_LAMBDAS),
        "xi_mob_nm": {str(l_): list(data[l_]["xi"]) for l_ in C.NET_LAMBDAS}, "spt_xi_nm": [spt["xi"], spt["xi_err"]],
        "networks": {str(l_): len(data[l_]["points"]) for l_ in C.NET_LAMBDAS},
        "missing": {str(l_): data[l_]["missing"] for l_ in C.NET_LAMBDAS},
        "ratio_sim_over_spt": rq.to_dict(orient="records"), "table": tb.to_dict(orient="records")})


if __name__ == "__main__":
    main()
