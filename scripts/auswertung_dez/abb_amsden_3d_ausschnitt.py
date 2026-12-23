r"""
Dissertation figure 4.27 (file abb_amsden_3d.pdf of obsolete/grafiken_data/abb_amsden_3d.py, retired 2026-12-10; its Gauss successor
for all networks is scripts/grafiken_data/abb_rek3_diffusion_lambda.py): Amsden fit of the simulated diffusion. Change requested by the
user (2026-12-17, list number 4.27): "Nur Simulation (Ausschnitt 4.24) + Expansion 20 %, kein FRAP". Read as: only the simulation, of
the network crop of figure 4.24 (D13_IMAGE, 300 x 300 nm window = the box the diffusion ran in), native (lambda 1) and expanded by 20 %
(lambda 1.2) in one graph; no FRAP. Later the same day (user): "bei den Amsdenfits soll noch die originalen SPT-Daten und deren
Amsdenfit ohne Fehlerwerte dargestellt sein" and "Alle Bilder dieses Ordners (Diffusion 3D) sollen für die Größe 1\linewidth (mit Höhe
0.704) gelten, linear dargestellt sein": full text width, height = width / 1.42, linear axes only (the log version is dropped).
SPT (user, 2026-12-17: "Die Daten sind nicht die aktuellen. xi ist jetzt bei 20 nm, die daten dafür sind im ... spt_figure_data.pkl";
"stelle die beiden SPT Messdaten als Sterne in Pink mit pinken Amsdenfit dar"): the two measured points of C.GD_SPT_FIGURE_PKL (table
amsden_ratios, x = DLS diameter; _spt_pkl.table) as pink stars without error bars, and their Amsden fit with the fit function of
Hydrogel-Data-Analysis (_spt_pkl.amsden_fit, r_f 5 nm fixed; xi = 20.1 nm) as a pink dashed line, no band.

Data: the states of D13_IMAGE (pipeline C.RECON_PIPELINE = Gauss Simulation) at lambda 1 and 1.2 (network.pkl + state.json + the long
BD runs lang_d<d>.json of scripts/netzwerke/netzwerke_diffusion.py; nothing is recomputed): D_eff/D0 = long-time BD (steric) x
F_hydro (Brinkman), error = its standard error over the tracers; sizes C.NET_PARTICLES_NM; stop rule hydrosim.recon.netzwerke.
series_points (first stuck particle and all larger ones count as stuck with D/D0 = NET_STUCK_RATIO). Tracers start in all pores the particle fits into (C.NET_LONG_START_ALL_PORES, user 2026-12-18), C.GD_LONG_T_SIM_S BD.
Amsden fit: the user's _fit_xi (netzwerke.amsden_xi), r_f = C.GD_AMSDEN_RF_NM, D/D0 = exp(-pi ((r_s + r_f) / (xi + 2 r_f))^2), over the
sizes that are not stuck, weighted with the errors. Colours: native = category A, expanded orange-red, fit in the dark tone (as
abb_rek3_diffusion_lambda.py). Figure rules of 2026-12-17: legend "Native (xi = ...)", no other text.

Output AUSWERTUNG_DEZ/Diffusion_3D (file names of the original figure for LaTeX, user 2026-12-17): abb_amsden_3d.pdf,
abb_amsden_3d.csv (same stem as the figure; simulation and SPT rows), abb_amsden_3d_caption.txt.

Run from file: scripts/auswertung_dez/abb_amsden_3d_ausschnitt.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import _dez as Z  # noqa: E402
import _spt_pkl as SP  # noqa: E402
from hydrosim.recon import netzwerke as NW  # noqa: E402

C, PL, plt = Z.C, Z.PL, Z.plt
LAMS = C.NET_LAMBDAS_PAAR                                 # user, 2026-12-22: two suitable lambdas, all sizes (before 1.0 / 1.2, 2026-12-17)
LAM_COLOR = {LAMS[0]: PL.CAT_A, LAMS[1]: ("#E2583A", "#B23E26")}  # as abb_rek3_diffusion_lambda.py
LAM_MARKER = {LAMS[0]: "o", LAMS[1]: "s"}
LAM_LABEL = {LAMS[0]: "Native", LAMS[1]: f"Expanded {100 * (LAMS[1] - 1):.0f} %"}
SIZES = tuple(float(d) for d in C.NET_PARTICLES_NM)
XLIN = (0.0, 75.0)                                        # as the original


def series(image, lam):
    d = NW.state_dir(image, lam)
    st = json.loads((d / "state.json").read_text(encoding="utf-8"))
    if st["params"]["image"] != image or abs(st["params"]["lambda"] - lam) > 1e-9:
        raise ValueError(f"{d}: state of {st['params']['image']}, lambda {st['params']['lambda']}")
    rows = {s: (json.loads((d / f"lang_d{s:g}.json").read_text(encoding="utf-8")) if (d / f"lang_d{s:g}.json").exists() else None)
            for s in SIZES}
    sp = NW.series_points(rows, SIZES)
    if sp is None:
        raise FileNotFoundError(f"{d}: size series incomplete; run scripts/netzwerke/netzwerke_diffusion.py")
    free = [s for s in SIZES if not sp[s][2]]
    xi = NW.amsden_xi(free, [sp[s][0] for s in free], [sp[s][1] for s in free])
    return {"points": sp, "raw": rows, "xi": xi, "state": st}


def spt():
    """Current SPT points and their Amsden fit (C.GD_SPT_FIGURE_PKL, read-only; _spt_pkl)."""
    t = SP.table()
    f = SP.amsden_fit(t)
    return t, f["xi_nm"], f["xi_err_nm"], f["r_f_nm"]


def figure(data, sp, path):
    from matplotlib.legend_handler import HandlerTuple
    from matplotlib.lines import Line2D
    t, xi_spt, _, rf_spt = sp
    dd = np.linspace(*XLIN, 400)
    with Z.style():
        fig, ax = plt.subplots(figsize=Z.figsize("full"), layout="constrained")
        hs, labels = [], []
        for lam in LAMS:
            r = data[lam]
            base, dark = LAM_COLOR[lam]
            s = np.array(SIZES)
            y = np.array([r["points"][k][0] for k in SIZES])
            e = np.array([r["points"][k][1] for k in SIZES])
            ln, = ax.plot(dd, NW.amsden_curve(dd, r["xi"][0]), color=dark, lw=Z.FIT_LW, zorder=2)
            ax.errorbar(s, y, yerr=e, fmt=LAM_MARKER[lam], color=base, mfc=base, mec=dark, ecolor=dark, **Z.MARK, **Z.ERR, zorder=3)
            hs.append((ln, Line2D([], [], ls="none", marker=LAM_MARKER[lam], mfc=base, mec=dark, **Z.MARK)))
            labels.append(f"{LAM_LABEL[lam]}\n(ξ = {r['xi'][0]:.1f} nm)")
        base, dark = SP.SPT_COLOR
        star = dict(ls="none", marker=SP.SPT_MARKER, mfc=base, mec=dark, ms=SP.SPT_MS, mew=Z.MARK["mew"])
        ref, = ax.plot(dd, NW.amsden_curve(dd, xi_spt, rf_spt), color=dark, lw=Z.FIT_LW, ls=PL.DASH_THEORY, zorder=2)
        ax.plot(t["dls_diameter_nm"], t["deff_over_d0"], **star, zorder=4)
        hs.append((ref, Line2D([], [], **star)))
        labels.append(f"SPT\n(ξ = {xi_spt:.1f} nm)")
        ax.set_ylim(0, 1.0)
        ax.set_xlim(*XLIN)
        ax.set_xlabel("Particle diameter $d$ (nm)")
        ax.set_ylabel(r"$D_\mathrm{eff}/D_0$")
        Z.legend(ax, handles=hs, labels=labels, loc="upper right", handlelength=2.4,
                 handler_map={tuple: HandlerTuple(ndivide=None, pad=0.3)})
        Z.save_plot(fig, path)


def main():
    print(f"Figure 4.27: Amsden fit of the simulation in the crop of 4.24 ({C.D13_IMAGE}), lambda {LAMS}")
    data = {lam: series(C.D13_IMAGE, lam) for lam in LAMS}
    out = Z.folder("Diffusion_3D")
    sp = spt()
    figure(data, sp, out / "abb_amsden_3d")
    rows = []
    for lam, r in data.items():
        for s in SIZES:
            raw = r["raw"][s] or {}                       # no run: the size after a stuck one (series_points, stuck rule)
            rows.append({"image": C.D13_IMAGE, "lambda": lam, "diameter_nm": s, "D_eff_over_D0": r["points"][s][0],
                         "se": r["points"][s][1], "stuck": r["points"][s][2], "steric": raw.get("steric"), "F_hydro": raw.get("F_hydro"),
                         "fraction_percolating": raw.get("fraction_percolating"), "tracers": raw.get("n_tracers"), "t_sim_s": raw.get("t_sim_s"),
                         "phi": r["state"]["phi"], "xi_amsden_nm": r["xi"][0], "xi_err_nm": r["xi"][1], "r_f_nm": C.GD_AMSDEN_RF_NM})
    t, xi_spt, xi_spt_err, rf_spt = sp
    rows += [{"image": "SPT (measured, 20 mg/mL)", "lambda": np.nan, "diameter_nm": r.dls_diameter_nm, "D_eff_over_D0": r.deff_over_d0,
              "se": r.deff_over_d0_err, "xi_amsden_nm": xi_spt, "xi_err_nm": xi_spt_err, "r_f_nm": rf_spt,
              "source": f"{C.GD_SPT_FIGURE_PKL} (created {r.pkl_created})"} for r in t.itertuples()]
    Z.write_data(pd.DataFrame(rows), out / "abb_amsden_3d")
    Z.write_caption(out / "abb_amsden_3d", "Diffusion in the reconstructed 3D network: Amsden fit, native and expanded", [
        f"3D simulation ({C.RECON_PIPELINE_NAMES[C.RECON_PIPELINE]}) of the crop of figure 4.24 ({C.D13_IMAGE}, 300 x 300 nm window "
        f"x slab depth, periodic mirror box, fibril diameter {C.D13_FIBRIL_D_NM:g} nm).",
        "Points: long-time D_eff/D0 of Brownian dynamics (steric) x Brinkman hydrodynamic factor, ± standard error over "
        f"{rows[0]['tracers']} tracers ({rows[0]['t_sim_s']:.1f} s each); lines: Amsden fit D/D0 = exp(-pi ((r_s + r_f) / "
        f"(xi + 2 r_f))^2), r_f = {C.GD_AMSDEN_RF_NM:g} nm.",
        *[f"{LAM_LABEL[lam]} (lambda {lam:g}): xi = {r['xi'][0]:.1f} ± {r['xi'][1]:.1f} nm, fibril volume fraction "
          f"{r['state']['phi']:.4f}." for lam, r in data.items()],
        f"Expanded = isotropic expansion of the reconstructed network by {100 * (LAMS[1] - 1):.0f} % (lambda {LAMS[1]:g}, next computed "
        "lambda to lambda* of lambda_spt_abgleich), fibril diameter kept (model assumption).",
        "SPT (pink stars): measured D_eff/D0 in the native 20 mg/mL gel at the DLS diameters "
        + ", ".join(f"{r.dls_diameter_nm:.1f} nm: {r.deff_over_d0:.3f} ± {r.deff_over_d0_err:.3f}" for r in t.itertuples())
        + f" (error bars not shown); pink dashed: their Amsden fit, xi = {xi_spt:.1f} ± {xi_spt_err:.1f} nm, r_f = {rf_spt:g} nm "
        "(fit function and data of Hydrogel-Data-Analysis, spt_figure_data.pkl, as figure 4.7).",
    ])
    for lam, r in data.items():
        print(f"  lambda {lam:g}: xi {r['xi'][0]:.2f} ± {r['xi'][1]:.2f} nm")


if __name__ == "__main__":
    main()
