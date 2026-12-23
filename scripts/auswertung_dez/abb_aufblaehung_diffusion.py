"""
Dissertation figure 4.28 (file abb_aufblaehung_diffusion.pdf of obsolete/grafiken_data/abb_aufblaehung_diffusion.py, retired
2026-12-10): simulated D_eff/D0 of the SPT particle sizes against the isotropic expansion lambda of the 3D structure, with the SPT values
as bands. Change requested by the user (2026-12-17, list number 4.28): "Neue Simulationsdaten, kein Text, Trapping über den Punkten";
later the same day: "Die Prozente würde ich aus dem Bild rausnehmen" - the trapped share is in the table and the caption only.

New simulation data: the Gauss Simulation (C.RECON_PIPELINE, states and long BD runs of scripts/netzwerke/netzwerke_diffusion.py,
network.pkl + state.json + lang_d<d>.json) of all networks C.NET_IMAGES (20 mg/mL, < 2 nm/px), pooled (user, 2026-12-17: "die
Expansion von 1 auf 1,3 bezüglich aller Netze, die dann gepoolt in dem Expansionsgraphen vorliegen sollen"), at every lambda
of C.NET_LAMBDAS (1.0, 1.1, 1.2, 1.3), particles 35 and 50 nm (the simulated sizes next to the SPT DLS diameters 34.8 / 50.5 nm).
D_eff/D0 = long-time BD (steric) x F_hydro (Brinkman) +- standard error over the tracers (the original used the SPT-like tracks of the
V1 states; those are not computed for the new states). Stop rule hydrosim.recon.netzwerke.series_points. Pooled: mean over the
networks per lambda and size with netzwerke.mean_over_networks (error SD / sqrt(n); a network with a stuck particle counts
D_eff/D0 = NET_STUCK_RATIO), as figure 4.27; trapped share = mean over the networks.
Trapping: share of tracers that start outside the periodically percolating pore cluster and cannot
leave their pocket, 1 - fraction_percolating of the BD run (table and caption, not in the figure). SPT 20 mg/mL: table amsden_ratios of C.GD_SPT_FIGURE_PKL (current data, user 2026-12-17; D_eff/D0 +- error), band = value +- error, dashed line = value.
Removed (kein Text): the lambda* line and its text, the crossing lines and texts, the model-assumption note, the top axis.
Colours: particle-size colours of the style guide (PL.SIZE_COLORS by nominal size; lighter = fills and markers, dark = lines, edges,
error bars). Figure rules of 2026-12-17 (_dez.py): full text width, height = width / 1.42, linear axes (user, 2026-12-17: "Alle
Bilder dieses Ordners ... 1\\linewidth (mit Höhe 0.704) ... linear dargestellt"); legend in one row above all data: colour = particle size (marker = simulation,
dashed line with band = SPT).
Variant: D13_IMAGE alone (the crop of figure 4.24; the version of the first 2026-12-17 run).

Output AUSWERTUNG_DEZ/Diffusion_3D (file name of the original figure for LaTeX, user 2026-12-17): abb_aufblaehung_diffusion.pdf
(pooled), abb_aufblaehung_diffusion.csv (pooled points + SPT values), _alle_netze.csv (every network), _caption.txt; variant abb_aufblaehung_diffusion_013.pdf with
_013.csv and _013_caption.txt.

Run from file: scripts/auswertung_dez/abb_aufblaehung_diffusion.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import _dez as Z  # noqa: E402
from hydrosim.recon import netzwerke as NW  # noqa: E402

C, PL, plt = Z.C, Z.PL, Z.plt
SHOWN = (35.0, 50.0)                    # simulated sizes of the SPT particles (DLS 34.8 / 50.5 nm)
MARKER = {35.0: "o", 50.0: "s"}
YTOP = 0.32                             # set by Claude: linear y axis 0 ... YTOP (data <= 0.25, SPT band <= 0.18)


def spt():
    """Current SPT values (C.GD_SPT_FIGURE_PKL, user 2026-12-17; _spt_pkl.table), mapped to the nearest simulated size."""
    import _spt_pkl as SP
    out = {}
    for r in SP.table().itertuples():
        s = min(SHOWN, key=lambda x: abs(x - r.dls_diameter_nm))
        out[s] = {"d": r.dls_diameter_nm, "dls": r.label_dls_nm, "nominal": r.nominal_size_nm, "y": r.deff_over_d0,
                  "e": r.deff_over_d0_err}
    return out


def rows_of(image):
    rows = []
    for lam in C.NET_LAMBDAS:
        d = NW.state_dir(image, lam)
        st = json.loads((d / "state.json").read_text(encoding="utf-8"))
        raw = {s: (json.loads((d / f"lang_d{s:g}.json").read_text(encoding="utf-8")) if (d / f"lang_d{s:g}.json").exists() else None)
               for s in SHOWN}
        # stop rule over the shown sizes only (user 2026-12-22: BD "erst mit den beiden 35 und 50 nm partikeln"); a smaller stuck
        # particle would make 35 nm stuck as well, so the result for 35 / 50 nm does not depend on the other sizes
        sp = NW.series_points(raw, SHOWN)
        if sp is None:
            raise FileNotFoundError(f"{d}: size series incomplete")
        for s in SHOWN:
            r = raw[s]
            rows.append({"image": image, "lambda": lam, "linear_expansion_pct": 100 * (lam - 1), "diameter_nm": s,
                         "D_eff_over_D0": sp[s][0], "se": sp[s][1], "stuck": sp[s][2],
                         "trapped_fraction": 1 - r["fraction_percolating"] if r and "fraction_percolating" in r else np.nan,
                         "steric": r["steric"] if r else np.nan, "F_hydro": r["F_hydro"] if r else np.nan, "phi": st["phi"]})
    return rows


def pooled(allr):
    """Mean over the networks per lambda and size: D_eff/D0 with netzwerke.mean_over_networks (series stop rule, error SD / sqrt(n), as
    figure 4.27), trapped share = mean over the networks."""
    out = []
    for lam in sorted(allr["lambda"].unique()):
        t = allr[allr["lambda"] == lam]
        pts = [{r["diameter_nm"]: (r["D_eff_over_D0"], r["se"], r["stuck"]) for _, r in g.iterrows()} for _, g in t.groupby("image")]
        for mm in NW.mean_over_networks(pts):
            tr = t[t["diameter_nm"] == mm["d_nm"]]["trapped_fraction"]
            out.append({"lambda": lam, "linear_expansion_pct": 100 * (lam - 1), "diameter_nm": mm["d_nm"], "D_eff_over_D0": mm["mean"],
                        "se": mm["err"], "networks": mm["n"], "networks_stuck": mm["n_stuck"],
                        "D_sd_over_networks": float(t[t["diameter_nm"] == mm["d_nm"]]["D_eff_over_D0"].std(ddof=1)),
                        "trapped_fraction": float(tr.mean()), "trapped_sd": float(tr.std(ddof=1))})
    return pd.DataFrame(out)


def plot(df, m, path):
    lams = sorted(df["lambda"].unique())
    with Z.style():
        fig, ax = plt.subplots(figsize=Z.figsize("full"), layout="constrained")
        for s in SHOWN:
            base, dark = PL.SIZE_COLORS[float(m[s]["nominal"])]
            ax.axhspan(m[s]["y"] - m[s]["e"], m[s]["y"] + m[s]["e"], color=base, alpha=0.25, lw=0, zorder=1)
            ax.axhline(m[s]["y"], color=dark, lw=Z.REF_LW, ls=PL.DASH_THEORY, zorder=2, label="SPT")
        for s in SHOWN:
            base, dark = PL.SIZE_COLORS[float(m[s]["nominal"])]
            t = df[df["diameter_nm"] == s].sort_values("lambda")
            ax.plot(t["lambda"], t["D_eff_over_D0"], "-", color=dark, lw=1.0, zorder=3)
            ax.errorbar(t["lambda"], t["D_eff_over_D0"], yerr=t["se"], fmt=MARKER[s], color=base, mfc=base, mec=dark, ecolor=dark,
                        **Z.MARK, **Z.ERR, zorder=4)
        top = float(np.max(np.r_[df["D_eff_over_D0"] + df["se"], [m[x]["y"] + m[x]["e"] for x in SHOWN]]))
        ax.set_ylim(0, YTOP if top < 0.8 * YTOP else 1.25 * top)   # linear (user 2026-12-17); headroom for the legend
        ax.set_xticks(lams)
        ax.set_xlim(lams[0] - 0.03, lams[-1] + 0.03)
        ax.set_xlabel(r"Expansion factor $\lambda$")
        ax.set_ylabel(r"$D_\mathrm{eff}/D_0$")
        from matplotlib.lines import Line2D
        from matplotlib.patches import Patch
        hs = [Line2D([], [], color=PL.SIZE_COLORS[float(m[x]["nominal"])][1], marker=MARKER[x],
                     mfc=PL.SIZE_COLORS[float(m[x]["nominal"])][0], **Z.MARK, lw=1.0, label=f"{m[x]['dls']:g} nm") for x in SHOWN]
        hs.append((Patch(color="0.8", lw=0), Line2D([], [], color="0.3", lw=Z.REF_LW, ls=PL.DASH_THEORY)))
        ax.legend(hs, [h.get_label() for h in hs[:-1]] + ["SPT"], loc="upper left", ncol=3, handlelength=1.5, columnspacing=0.8,
                  handletextpad=0.4, borderaxespad=0.3)   # one row above all data
        Z.save_plot(fig, path)


def caption(df, m, path, what):
    lams = sorted(df["lambda"].unique())
    lines = [f"3D simulation ({C.RECON_PIPELINE_NAMES[C.RECON_PIPELINE]}) of {what}, isotropically expanded by lambda = "
             f"{', '.join(f'{x:g}' for x in lams)} (fibril diameter {C.D13_FIBRIL_D_NM:g} nm kept; model assumption, no swelling "
             "measurement).",
             "Points: long-time D_eff/D0 (Brownian dynamics x Brinkman factor) " + ("± standard error of the mean over the networks "
             f"(a network with a stuck particle counts D_eff/D0 = {C.NET_STUCK_RATIO:g})" if "networks" in df else "± standard error")
             + "; trapped = share of tracers that start in closed pockets (not in the percolating pore cluster)"
             + (", mean over the networks" if "networks" in df else "") + " (values below; not shown in the figure).",
             "Bands: SPT in the native 20 mg/mL gel, D_eff/D0 ± error (dashed: value): "
             + "; ".join(f"{m[s]['dls']:g} nm {m[s]['y']:.3f} ± {m[s]['e']:.3f}" for s in SHOWN) + "."]
    for s in SHOWN:
        t = df[df["diameter_nm"] == s]
        lines.append(f"{s:g} nm: " + ", ".join(f"lambda {r['lambda']:g}: {r['D_eff_over_D0']:.3f} ± {r['se']:.3f} (trapped "
                                               f"{100 * r['trapped_fraction']:.1f} %)" for _, r in t.iterrows()))
    Z.write_caption(path, "Simulated diffusion against the expansion of the 3D network", lines)


def main():
    print(f"Figure 4.28: D_eff/D0 against lambda, pooled over {len(C.NET_IMAGES)} networks (new Gauss data)")
    out = Z.folder("Diffusion_3D")
    m = spt()
    allr = pd.DataFrame([r for im in C.NET_IMAGES for r in rows_of(im)])
    pool = pooled(allr)
    plot(pool, m, out / "abb_aufblaehung_diffusion")
    caption(pool, m, out / "abb_aufblaehung_diffusion", f"the {len(C.NET_IMAGES)} reconstructed networks of C.NET_IMAGES "
            "(20 mg/mL, < 2 nm/px), pooled")
    Z.write_data(pool.assign(spt_json=json.dumps(m)), out / "abb_aufblaehung_diffusion")   # same-stem CSV (user rule 2026-12-22)
    Z.write_data(allr, out / "abb_aufblaehung_diffusion_alle_netze")
    d13 = allr[allr["image"] == C.D13_IMAGE].reset_index(drop=True)          # variant: the crop of figure 4.24 alone
    plot(d13, m, out / "abb_aufblaehung_diffusion_013")
    caption(d13, m, out / "abb_aufblaehung_diffusion_013", f"{C.D13_IMAGE} (crop of figure 4.24)")
    Z.write_data(d13.assign(spt_json=json.dumps(m)), out / "abb_aufblaehung_diffusion_013")
    print(pool[["lambda", "diameter_nm", "D_eff_over_D0", "se", "networks_stuck", "trapped_fraction"]].round(4).to_string(index=False))


if __name__ == "__main__":
    main()
