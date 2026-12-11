"""
Amsden fits of the simulated diffusion in the 3D networks, native and expanded by 30 %, with the measured SPT values (user,
2026-12-09: "könntest du mir die Amsden Grafiken zeigen?"; then "die Y-Achse beim Amsden-Fit linear zwischen (0 und 1) anzeigen und
eine Version mit X-Achse in log skala (0,250). Zudem soll die Simulationspunkte nicht so dominant sein. Am besten wäre ein simples
Verbinden der Linien und dann in dunkelrot den Amsden-Fit und ohne erstes Perzentil"; then "Zeichne nicht die einzelnen Networks auf,
sondern mach die Datenpunkte noch etwas größer mit Y-Error. Und lass den Frap wieder raus").

Simulation (20 mg/mL, networks GD_LONG_IMAGES): long-time D_eff/D0 of all tracers of the GD_LONG_T_SIM_S BD runs
(rechne_diffusion_lang.py, lang_d<d>.json; BD steric x F_hydro), particles GD_LONG_PARTICLES_NM[lambda] (3-70 nm, both lambdas; the
series stops at the first stuck particle, GD_LONG_STOP_WHEN_STUCK). Drawn: the mean over the networks (stuck networks with
GD_LONG_STUCK_RATIO) as points with y error bar SD / sqrt(n), joined by a thin line; single networks only in the data table. Amsden fit of
the simulation (tab_3d_kennwerte.amsden_fit: the user's _fit_xi, r_f = GD_AMSDEN_RF_NM, over the mean D_eff/D0) in dark red, without
an error band ("ohne erstes Perzentil" read as: no band). Curve: the user's amsden_ratio (Hydrogel-Data-Analysis),
D/D0 = exp(-pi ((r_s + r_f) / (xi + 2 r_f))^2).
Measured, both panels: SPT 20 mg/mL (GD_SPT_SIZE_DATA of the SPT chapter: D_eff/D0 of the particles with DLS diameter 34.8 / 50.5
nm and error; tab_laengenskalen.spt_measured) with its Amsden curve (same fit, r_f = GD_AMSDEN_RF_NM = 5 nm, user 2026-12-09: xi = 22 nm).
  A  lambda = 1 (unchanged CPD structure), B  lambda = 1.3 (isotropically expanded by 30 %, fibril diameter kept).
y axis linear 0-1. Two versions: linear x axis 0-XLIN_MAX nm (abb_amsden_3d.pdf) and logarithmic x axis XLOG nm
(abb_amsden_3d_log.pdf).
Output GD_OUT/03_Laengenskalen: abb_amsden_3d.pdf, abb_amsden_3d_log.pdf (full width, 2 panels), data table abb_amsden_3d_daten
(.csv + .pdf), sidecar .json.

Run from file: scripts/grafiken_data/abb_amsden_3d.py (after rechne_diffusion_lang.py)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import _common as K  # noqa: E402
import tab_3d_kennwerte as T  # noqa: E402

C, PL, plt = K.C, K.PL, K.plt
SIM_COLOR = {1.0: K.DRIED, 1.3: ("#E2583A", "#B23E26")}   # expanded orange-red (user, 2026-12-09: "das Coloring mit den expanded soll Orange rot sein, der Fit die selbe Farbe wie beim nicht expanded")
FIT_COLOR = "#8B1A1A"                        # dark red (user, 2026-12-09: "in dunkelrot den Amsden-Fit")
XLIN_MAX = 75.0                              # linear x axis 0-75 nm (largest particle 70 nm)
XLOG = (1.0, 250.0)                          # user, 2026-12-09: "X-Achse in log skala (0,250)"; log axis cannot start at 0, 1 nm


def lam_label(lam):
    return "native (λ = 1)" if lam == 1 else f"expanded +{100 * (lam - 1):.0f} % (λ = {lam:g})"


def simulated():
    """Per lambda: per-network points, the mean table and the fit (xi, xi_err)."""
    out = {}
    for lam in C.GD_RECON_LAMBDAS:
        pts = {i: T.diffusion_points(i, lam) for i in C.GD_LONG_IMAGES}
        missing = [i for i, p in pts.items() if p is None]
        pts = {i: p for i, p in pts.items() if p is not None}
        if not pts:
            continue
        t, xi, xe = T.amsden_fit(list(pts.values()))
        out[lam] = {"points": pts, "mean": t, "xi": xi, "xi_err": xe, "missing": missing}
    return out


def measured():
    from hydrosim import transport_analysis as TA
    import tab_laengenskalen as TL
    d, y, e = TL.spt_measured()
    xi, xe = TA.user_amsden()._fit_xi(d / 2, y, e, C.GD_AMSDEN_RF_NM)
    return {"d": d, "y": y, "e": e, "xi": xi, "xi_err": xe}


def draw(sim, spt, log_x):
    from hydrosim import transport_analysis as TA
    from matplotlib.lines import Line2D
    A = TA.user_amsden()
    rf = C.GD_AMSDEN_RF_NM
    dd = np.geomspace(*XLOG, 400) if log_x else np.linspace(0, XLIN_MAX, 400)
    W = PL.WIDTH["full"]
    fig, axs = plt.subplots(1, 2, figsize=(W, W / PL.RATIO * 0.62), sharey=True)
    for ax, lam, lab in zip(axs, C.GD_RECON_LAMBDAS, "AB"):
        base, dark = SIM_COLOR[lam]
        ax.plot(dd, A.amsden_ratio(dd / 2, spt["xi"], rf), color=K.NATIVE[1], lw=1.0, ls=PL.DASH_THEORY, zorder=2)
        ax.errorbar(spt["d"], spt["y"], yerr=spt["e"], fmt="*", ms=8, color=K.NATIVE[0], mec=K.NATIVE[1], ecolor=K.NATIVE[1],
                    capsize=2, zorder=5)
        s = sim.get(lam)
        if s is not None:
            t = s["mean"]
            ax.plot(t["particle_d_nm"], t["mean_D_ratio"], "-", color=base, lw=0.8, zorder=3)
            ax.errorbar(t["particle_d_nm"], t["mean_D_ratio"], yerr=t["error"], fmt="o", ms=4, color=base, mec=dark, ecolor=dark,
                        elinewidth=0.8, capsize=1.8, zorder=3)
            ax.plot(dd, A.amsden_ratio(dd / 2, s["xi"], rf), color=FIT_COLOR, lw=1.3, zorder=4)
            ax.text(0.97, 0.80 if log_x else 0.95, f"simulation: ξ = {s['xi']:.1f} ± {s['xi_err']:.1f} nm\nSPT: ξ = {spt['xi']:.1f} ± {spt['xi_err']:.1f} nm",
                    transform=ax.transAxes, ha="right", va="top", fontsize=7)
        ax.set_ylim(0, 1.0)
        if log_x:
            ax.set_xscale("log")
            ax.set_xlim(*XLOG)
            PL.add_log_minor_ticks(ax, "x")
        else:
            ax.set_xlim(0, XLIN_MAX)
        ax.set_xlabel("Particle diameter (nm)")
        ax.set_title(lam_label(lam), fontsize=8)
        PL.panel_label(ax, lab, x=-0.2 if lab == "A" else -0.08, y=1.06)
    axs[0].set_ylabel(r"$D_\mathrm{eff}/D_0$")
    hs = [Line2D([], [], color="0.6", lw=0.8, marker="o", ms=4, mec="0.3",
                 label=f"simulation, mean of {len(C.GD_LONG_IMAGES)} networks ± SEM"),
          Line2D([], [], color=FIT_COLOR, lw=1.3, label="Amsden fit (simulation)"),
          Line2D([], [], ls="", marker="*", ms=8, color=K.NATIVE[0], mec=K.NATIVE[1], label="SPT (native gel)"),
          Line2D([], [], color=K.NATIVE[1], lw=1.0, ls=PL.DASH_THEORY, label="Amsden fit (SPT)")]
    if log_x:                                # no free corner on the log axis: legend below the panels
        fig.set_size_inches(W, W / PL.RATIO * 0.62 + 0.45)
        fig.legend(handles=hs, loc="outside lower center", ncol=2, fontsize=6.5, handlelength=1.8, frameon=False)
    else:
        axs[1].legend(handles=hs, loc="center right", fontsize=6.5, handlelength=1.8)
    return fig


def main():
    rf = C.GD_AMSDEN_RF_NM
    sim, spt = simulated(), measured()
    f = K.folder("scales")
    with PL.style():
        K.save_plot(draw(sim, spt, False), f / "abb_amsden_3d")
        K.save_plot(draw(sim, spt, True), f / "abb_amsden_3d_log")
    rows = [{"source": "SPT measured", "lambda": np.nan, "network": "", "diameter_nm": d_, "D_ratio": y_, "error": e_, "stuck": False,
             "xi_nm": spt["xi"], "xi_err_nm": spt["xi_err"]} for d_, y_, e_ in zip(spt["d"], spt["y"], spt["e"])]
    for lam, s in sim.items():
        for img, p in s["points"].items():
            rows += [{"source": "simulation, network", "lambda": lam, "network": img, "diameter_nm": x, "D_ratio": p[x][0],
                      "error": p[x][1], "stuck": bool(p[x][2]), "xi_nm": s["xi"], "xi_err_nm": s["xi_err"]} for x in sorted(p)]
        rows += [{"source": "simulation, mean", "lambda": lam, "network": f"mean of {int(r.n_used)} ({int(r.n_stuck)} stuck)",
                  "diameter_nm": r.particle_d_nm, "D_ratio": r.mean_D_ratio, "error": r.error, "stuck": not r.in_fit,
                  "xi_nm": s["xi"], "xi_err_nm": s["xi_err"]} for r in s["mean"].itertuples()]
    df = pd.DataFrame(rows)
    K.write_data(df, f / "abb_amsden_3d_daten", "Amsden fits of the simulated diffusion (3D networks, 20 mg/mL) and of SPT",
                 [f"Simulation: {C.GD_LONG_T_SIM_S:g} s BD runs, all tracers, networks {', '.join(C.GD_LONG_IMAGES)}; mean over the "
                  f"networks, error SD / sqrt(n); series stopped at the first stuck particle, stuck networks count with D/D0 = "
                  f"{C.GD_LONG_STUCK_RATIO:g}, sizes with all networks stuck not fitted. Fits: the user's _fit_xi, r_f = {rf:g} nm, "
                  "D/D0 = exp(-pi ((r_s + r_f) / (xi + 2 r_f))^2). SPT: GD_SPT_SIZE_DATA (SPT chapter, DLS diameters). Figure: means "
                  "only; single networks in this table."])
    K.sidecar(f / "abb_amsden_3d", {"xi_sim": {str(l): [v["xi"], v["xi_err"]] for l, v in sim.items()},
                                    "missing": {str(l): v["missing"] for l, v in sim.items()}, "xi_spt": [spt["xi"], spt["xi_err"]],
                                    "versions": ["abb_amsden_3d.pdf (linear x)", "abb_amsden_3d_log.pdf (log x)"]})
    for lam, v in sim.items():
        print(f"  lambda {lam:g}: xi {v['xi']:.2f} +- {v['xi_err']:.2f} nm ({len(v['points'])} networks)")
    print(f"  SPT: xi {spt['xi']:.2f} +- {spt['xi_err']:.2f} nm")


if __name__ == "__main__":
    main()
