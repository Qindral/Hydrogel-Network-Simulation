"""
Figures and the result workbook (consumer stage: reads caches only, never raw data, no refits).

Reads:  cache/reference.pkl, cache/sem_sweep.pkl (sem_parameter_fit.py),
        cache/state_wet.pkl, cache/state_sem_fit.pkl (network_states.py)
Writes: figures/*.pdf (plots), figures/*.png (images, 600 dpi), hydrogel_simulation_results.xlsx
Raw reference SEM image for the side-by-side panel is read once, read-only.
"""

# Workflow: Figures and tables consuming computed caches.
# Run from file: scripts/figures/figures.py (no command-line arguments).
# Model parameters and result/cache locations remain in hydrosim.config.
from __future__ import annotations

import pickle
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from hydrosim import config as C  # noqa: E402
from hydrosim import plotting as P  # noqa: E402
from hydrosim.plotting import plt  # noqa: E402
from matplotlib.ticker import FormatStrFormatter, ScalarFormatter  # noqa: E402

# ── Configuration ──
FIG_DIR = C.OUTPUT_ROOT / "figures"
EXAMPLE_REFERENCE = "20mg_50nm_350kx_011.tif"      # example image of the HyPoPy run (Beispiele/CPT_20mg)
CROP = (360, 512)                                  # PROPOSED, crop (rows, cols) = 277 x 395 nm, ratio 1.42
SCALEBAR_NM = 50.0
STATES = ("wet", "sem_fit")
PAIRS = [("Porenanteil", "Pore fraction", ""), ("lt_mean", "Local thickness (nm)", "_nm"),
         ("edm", "EDM diameter (nm)", "_nm"), ("circularity", "Circularity", ""),
         ("aspect_ratio", "Aspect ratio", ""), ("solidity", "Solidity", "")]


def load(name):
    with open(C.CACHE_DIR / name, "rb") as fh:
        return pickle.load(fh)


def col(base, cat, suffix):
    return f"{base}_{cat}{suffix}"


def fig_fit(sweep, ref):
    score = sweep["score"]
    lps = sorted(score["persistence_nm"].unique())
    markers = ["o", "s", "^"]
    with P.style():
        fig, axes = plt.subplots(2, 3, figsize=(P.WIDTH["full"], 4.6))
        for ax, (base, label, suf) in zip(axes.ravel(), PAIRS):
            for cat, (fc, ec), ls in (("lose", P.CAT_A, "-"), ("restriktiv", P.CAT_B, "--")):
                c = col(base, cat, suf)
                mu, sd = ref[c].mean(), ref[c].std(ddof=1)
                ax.axhspan(mu - sd, mu + sd, color=fc, alpha=0.18, lw=0)
                ax.axhline(mu, color=ec, lw=0.8, ls=":")
                for lp, m in zip(lps, markers):
                    g = score[score["persistence_nm"] == lp].sort_values("q")
                    ax.plot(g["q"], g[c], marker=m, ls=ls, color=ec, mfc=fc, mec=ec, lw=1.0,
                            label=f"{'loose' if cat == 'lose' else 'restrictive'}, Lp = {lp:.0f} nm")
            ax.set_xlabel("Densification q")
            ax.set_ylabel(label)
            if suf == "_nm":
                ax.set_yscale("log")
                P.add_log_minor_ticks(ax, "y")
                ax.set_yticks([10, 20, 50, 100, 200, 400])
                ax.yaxis.set_major_formatter(ScalarFormatter())
        handles, labels = axes[0, 0].get_legend_handles_labels()
        fig.legend(handles, labels, loc="outside lower center", ncol=3, fontsize=7)
        for ax, l in zip(axes.ravel(), "ABCDEF"):
            P.panel_label(ax, l, x=-0.3, y=1.06)
        P.save(fig, FIG_DIR / "sem_fit_measures_vs_densification.pdf")

        fig, ax = plt.subplots(figsize=(P.WIDTH["half"], P.WIDTH["half"] / P.RATIO))
        for lp, m in zip(lps, markers):
            g = score[score["persistence_nm"] == lp].sort_values("q")
            ax.plot(g["q"], g["score_mean_z2"], marker=m, color=P.SINGLE[1], mfc=P.SINGLE[0], lw=1.0,
                    label=f"Lp = {lp:.0f} nm")
        ax.set_yscale("log")
        P.add_log_minor_ticks(ax, "y")
        ax.set_xlabel("Densification q")
        ax.set_ylabel("Mean squared z-score")
        ax.legend()
        P.save(fig, FIG_DIR / "sem_fit_score.pdf")


def fig_refine(refine):
    sc = refine["score"]
    depths = sorted(sc["top_depth_nm"].unique())
    colors = ["#b24900", "#33b279", "#0035b2"]
    with P.style():
        fig, axes = plt.subplots(2, 2, figsize=(P.WIDTH["full"], 4.4), sharex=True)
        for i, score in enumerate(("score_all", "score_size")):
            for j, prep in enumerate(("none", "reference median")):
                ax = axes[i, j]
                for td, colr in zip(depths, colors):
                    for lp, ls, m in ((150.0, "--", "s"), (500.0, "-", "o")):
                        g = sc[(sc["preprocessing"] == prep) & (sc["top_depth_nm"] == td)
                               & (sc["persistence_nm"] == lp)].sort_values("q")
                        ax.plot(g["q"], g[score], ls=ls, marker=m, color=colr, lw=1.0, ms=3,
                                label=f"top layer {td:g} nm, Lp = {lp:.0f} nm")
                ax.axvline(C.SEM_FIT_Q, color="black", lw=0.6, ls=P.DASH_THEORY)
                ax.set_yscale("log")
                P.add_log_minor_ticks(ax, "y")
                ax.set_yticks([0.5, 1, 2, 5, 10, 20, 50])
                ax.yaxis.set_major_formatter(FormatStrFormatter("%g"))
                ax.set_ylabel("Score, " + ("12 targets" if score == "score_all" else "size targets"))
                ax.set_title("no preprocessing" if prep == "none" else "reference preprocessing", fontsize=9)
                if i == 1:
                    ax.set_xlabel("Densification q")
        handles, labels = axes[0, 0].get_legend_handles_labels()
        fig.legend(handles, labels, loc="outside lower center", ncol=3, fontsize=7)
        for ax, l in zip(axes.ravel(), "ABCD"):
            P.panel_label(ax, l, x=-0.14, y=1.1)
        P.save(fig, FIG_DIR / "sem_fit_refinement_score.pdf")


def _crop(a):
    h, w = a.shape[:2]
    r0, c0 = (h - CROP[0]) // 2, (w - CROP[1]) // 2
    return a[r0:r0 + CROP[0], c0:c0 + CROP[1]]


def _gray(ax, img, lo=0.5, hi=99.9):
    v0, v1 = np.percentile(img, [lo, hi])
    ax.imshow(img, cmap="gray", vmin=v0, vmax=v1, interpolation="nearest")
    ax.set_axis_off()


def fig_sem(state, ref):
    from hydrosim import hypopy_bridge as hb
    from hydrosim import reference as R
    it = state["sem_items"][0]
    row = ref[ref["file"] == EXAMPLE_REFERENCE].iloc[0]
    measured, _ = hb.batch_unthresholded.prepare(R.find_raw(EXAMPLE_REFERENCE))
    meas_proc = hb.batch_unthresholded.prepare_processed(Path(row["path"]), _ref_row(row))
    sb = SCALEBAR_NM / C.SEM_PIXEL_NM
    w = P.WIDTH["full"] / 3
    hgt = w / P.RATIO
    with P.style():
        fig = plt.figure(figsize=(P.WIDTH["full"], 2 * hgt), layout=None)
        panels = []
        for r in range(2):
            for c in range(3):
                panels.append(fig.add_axes([c / 3, 1 - (r + 1) / 2, 1 / 3 - 0.004, 1 / 2 - 0.006]))
        a = panels
        _gray(a[0], _crop(measured))
        _gray(a[1], _crop(it["image"]))
        _gray(a[2], _crop(it["image"]))
        img = _crop(it["image"])
        for thr, colr in ((it["low"], P.LOOSE_CONTOUR), (it["high"], P.STRICT_CONTOUR)):
            m = _crop(hb.cleaned_mask(it["image"], thr))
            a[2].contour(m.astype(float), levels=[0.5], colors=[colr], linewidths=0.5)
        depth = np.where(np.isfinite(it["depth"]), it["depth"], np.nan)
        a[3].imshow(_crop(depth), cmap="viridis", vmin=0, vmax=C.SEM_VISIBLE_DEPTH_NM, interpolation="nearest")
        a[3].set_facecolor("black")
        a[3].set_axis_off()
        truth = _crop(it["truth_top"]).astype(int) + _crop(it["truth_through"]).astype(int)
        a[4].imshow(truth, cmap=matplotlib_cmap(), vmin=0, vmax=2, interpolation="nearest")
        a[4].set_axis_off()
        meas_ax = a[5]
        _gray(meas_ax, _crop(meas_proc))
        for thr, colr in ((row["low"], P.LOOSE_CONTOUR), (row["high"], P.STRICT_CONTOUR)):
            m = _crop(hb.cleaned_mask(meas_proc, thr))
            meas_ax.contour(m.astype(float), levels=[0.5], colors=[colr], linewidths=0.5)
        for ax, l in zip(a, "ABCDEF"):
            P.panel_label(ax, l, color="white")
            P.scalebar(ax, sb, f"{SCALEBAR_NM:.0f} nm")
        P.save(fig, FIG_DIR / f"sem_simulated_vs_measured_{state['name']}.png")
    return img


def matplotlib_cmap():
    from matplotlib.colors import ListedColormap
    return ListedColormap(["#000000", P.LOOSE_CONTOUR, P.STRICT_CONTOUR])


def _ref_row(row):
    keys = ["rolling_ball_px", "blur_sigma_px", "sharpen_amount", "contrast_clip"]
    table = pd.read_csv(C.REFERENCE_RUN / "Zusammenfassung_unthresholded.csv")
    r = table[table["Bild"].astype(str).str.endswith(row["file"])].iloc[0]
    return {k: r[k] for k in keys}


def fig_iou(state):
    it = state["sem_items"][0]
    with P.style():
        fig, ax = plt.subplots(figsize=(P.WIDTH["half"], P.WIDTH["half"] / P.RATIO))
        for key, (fc, ec), lab, t in (("iou_curve_lose", P.CAT_A, "loose / top-layer pores", it["low"]),
                                      ("iou_curve_restriktiv", P.CAT_B, "restrictive / through pores", it["high"])):
            x, y = it[key]
            ax.plot(np.asarray(x) / 1000, y, color=ec, lw=1.2, label=lab)
            ax.axvline(t / 1000, color=ec, lw=0.8, ls=":")
        ax.set_xlabel("Threshold (10³ counts)")
        ax.set_ylabel("IoU with geometry")
        ax.set_ylim(0, 1)
        ax.legend(loc="lower center")
        P.save(fig, FIG_DIR / f"sem_threshold_iou_{state['name']}.pdf")


def pore_table(states, ref):
    """Pore size per method, state and category (mean and SD over images)."""
    rows = []
    for cat, catlab in (("lose", "loose (top layer)"), ("restriktiv", "restrictive (through)")):
        for base, lab in (("lt_mean", "Local thickness"), ("edm", "HyPoPy EDM")):
            c = f"{base}_{cat}_nm"
            rows.append({"state": "measured", "method": f"{lab}, measured SEM", "category": catlab,
                         "mean_nm": ref[c].mean(), "sd_nm": ref[c].std(ddof=1), "n": len(ref)})
            for s in states.values():
                t = s["sem_table"]
                for src, slab in (("SEM simulation + HyPoPy", "simulated SEM"),
                                  ("SEM simulation, reference preprocessing + HyPoPy", "simulated SEM, ref. preproc."),
                                  ("geometry truth mask + HyPoPy", "geometry 2D mask")):
                    v = t.loc[t["source"] == src, c]
                    rows.append({"state": s["name"], "method": f"{lab}, {slab}", "category": catlab,
                                 "mean_nm": v.mean(), "sd_nm": v.std(ddof=1), "n": len(v)})
    for s in states.values():
        g = s["cube"]["geometry"]
        for key, lab in (("cavity_lt_mean_nm", "3D cavity (local thickness, mean)"),
                         ("cavity_lt_median_nm", "3D cavity (local thickness, median)"),
                         ("mean_free_sphere_diameter_nm", "3D mean free-sphere diameter"),
                         ("throat_diameter_mean_nm", "3D throat (percolation)"),
                         ("mesh_size_nm", "Mesh size L_V^-1/2")):
            rows.append({"state": s["name"], "method": lab, "category": "3D", "mean_nm": g[key], "sd_nm": np.nan, "n": 1})
    return pd.DataFrame(rows)


def fig_pores(table):
    with P.style():
        fig, axes = plt.subplots(1, 2, figsize=(P.WIDTH["full"], 3.2), sharex=True)
        for ax, state in zip(axes, STATES):
            t = table[(table["state"].isin([state, "measured"]))].reset_index(drop=True)
            y = np.arange(len(t))[::-1]
            for yi, (_, r) in zip(y, t.iterrows()):
                fc, ec = (P.REFERENCE if r["state"] == "measured" else
                          P.CAT_A if "loose" in r["category"] else P.CAT_B if "restrictive" in r["category"] else P.SINGLE)
                ax.errorbar(r["mean_nm"], yi, xerr=r["sd_nm"] if np.isfinite(r["sd_nm"]) else None, fmt="o",
                            color=ec, mfc=fc, mec=ec, elinewidth=0.8, capsize=2.0, capthick=0.8)
            ax.set_yticks(y)
            ax.set_yticklabels([f"{m} [{c.split(' ')[0]}]" if c != "3D" else m for m, c in zip(t["method"], t["category"])],
                               fontsize=6)
            ax.set_xscale("log")
            P.add_log_minor_ticks(ax, "x")
            ax.set_xlabel("Pore size (nm)")
            ax.set_title(P.STATE_LABELS[state], fontsize=9)
        for ax, l in zip(axes, "AB"):
            P.panel_label(ax, l, x=-0.02, y=1.08)
        P.save(fig, FIG_DIR / "pore_size_comparison.pdf")


def fig_diffusion(states, dls):
    with P.style():
        fig, axes = plt.subplots(1, 2, figsize=(P.WIDTH["full"], P.WIDTH["full"] / 2 / P.RATIO * 1.1))
        for ax, s in zip(axes, states.values()):
            for r in s["cube"]["bd"]:
                if not r["is_dls_size"] or r["records"] is None:
                    continue
                base, dark = P.size_color(r["diameter_nm"], dls)
                t = r["records"] * r["dt_s"]
                ax.plot(t, r["msd"] / (6 * r["D0_nm2_per_s"] * t), color=dark, lw=1.2, label=f"{r['diameter_nm']:.0f} nm")
            ax.set_xscale("log"); ax.set_yscale("log")
            P.add_log_minor_ticks(ax)
            ax.set_xlabel("Time t (s)")
            ax.set_ylabel("MSD / (6 D₀ t)")
            ax.set_title(P.STATE_LABELS[s["name"]], fontsize=9)
            ax.legend(fontsize=7)
        for ax, l in zip(axes, "AB"):
            P.panel_label(ax, l, x=-0.18, y=1.08)
        P.save(fig, FIG_DIR / "diffusion_msd_dls_sizes.pdf")

        fig, axes = plt.subplots(1, 2, figsize=(P.WIDTH["full"], P.WIDTH["full"] / 2 / P.RATIO * 1.15))
        for ax, s in zip(axes, states.values()):
            bd = pd.DataFrame([{k: v for k, v in r.items() if k not in ("records", "msd")} for r in s["cube"]["bd"]])
            fc, ec = P.STATE_COLORS[s["name"]]
            ax.errorbar(bd["diameter_nm"], bd["D_steric"], yerr=bd["D_steric_err"], fmt="o-", color=ec, mfc=fc,
                        lw=1.0, elinewidth=0.8, capsize=2.0, capthick=0.8, label="steric (BD)", zorder=3)
            if bd["D_total"].notna().any():
                ax.plot(bd["diameter_nm"], bd["D_total"], "s--", color=P.SINGLE[1], mfc=P.SINGLE[0], lw=1.0,
                        label="steric × hydrodynamic")
            g = s["cube"]["geometry"]
            for key, ls, lab in (("throat_diameter_mean_nm", "-", "throat"), ("cavity_lt_mean_nm", "--", "cavity"),
                                 ("mesh_size_nm", ":", "mesh")):
                ax.axvline(g[key], color="black", lw=0.8, ls=ls)
                ax.text(g[key], 1.02, lab, transform=ax.get_xaxis_transform(), fontsize=6, ha="center")
            for d in s["dls"].values():
                base, dark = P.size_color(d, s["dls"])
                ax.axvline(d, color=dark, lw=0.6, alpha=0.6)
            ax.set_xscale("log")
            P.add_log_minor_ticks(ax, "x")
            ax.set_ylim(-0.03, 1.05)
            ax.set_xlabel("Particle diameter d (nm)")
            ax.set_ylabel("D / D₀")
            ax.legend(fontsize=7, loc="lower left")
        for ax, l in zip(axes, "AB"):
            P.panel_label(ax, l, x=-0.18, y=1.1)
        P.save(fig, FIG_DIR / "diffusion_vs_particle_size.pdf")


def fig_ratio(states, table):
    """D/D0 against d / pore size for several pore-size definitions."""
    defs = [("throat_diameter_mean_nm", "3D throat", "-"), ("cavity_lt_mean_nm", "3D cavity", "--"),
            ("mesh_size_nm", "mesh size", ":"), ("sem_lt_restriktiv", "SEM LT restrictive", "-."),
            ("sem_lt_lose", "SEM LT loose", (0, (1, 1)))]
    with P.style():
        fig, axes = plt.subplots(1, 2, figsize=(P.WIDTH["full"], P.WIDTH["full"] / 2 / P.RATIO * 1.15), sharey=True)
        for ax, s in zip(axes, states.values()):
            g = dict(s["cube"]["geometry"])
            t = s["sem_table"][s["sem_table"]["source"] == "SEM simulation + HyPoPy"]
            g["sem_lt_restriktiv"] = t["lt_mean_restriktiv_nm"].mean()
            g["sem_lt_lose"] = t["lt_mean_lose_nm"].mean()
            bd = pd.DataFrame([{k: v for k, v in r.items() if k not in ("records", "msd")} for r in s["cube"]["bd"]])
            for (key, lab, ls), colr in zip(defs, ["#000099", "#0089b2", "#33b279", "#b29600", "#b24900"]):
                ax.plot(bd["diameter_nm"] / g[key], bd["D_steric"], ls=ls, marker="o", ms=2.5, color=colr, lw=1.0,
                        label=f"{lab} ({g[key]:.0f} nm)")
            ax.set_xscale("log")
            P.add_log_minor_ticks(ax, "x")
            ax.axvline(1.0, color="black", lw=0.6, ls=P.DASH_THEORY)
            ax.set_xlabel("d / pore size")
            ax.set_title(P.STATE_LABELS[s["name"]], fontsize=9)
            ax.legend(fontsize=6, loc="lower left")
        axes[0].set_ylabel("D / D₀ (steric)")
        for ax, l in zip(axes, "AB"):
            P.panel_label(ax, l, x=-0.12, y=1.08)
        P.save(fig, FIG_DIR / "diffusion_vs_size_over_pore_size.pdf")


def fig_network(states):
    with P.style():
        for s in states.values():
            fig = plt.figure(figsize=(P.WIDTH["half"], P.WIDTH["half"]))
            ax = fig.add_subplot(111, projection="3d")
            box = s["cube"]["box"]
            fc, ec = P.STATE_COLORS[s["name"]]
            for line, r in s["cube"]["lines"]:
                seg = np.split(line, np.flatnonzero(np.any(np.abs(np.diff(np.floor(line / box), axis=0)) > 0, axis=1)) + 1)
                for part in seg:
                    w = part - box * np.floor(part[:1] / box)
                    ax.plot(*w.T, color=ec, lw=0.3, rasterized=True)
            for setter in (ax.set_xlim, ax.set_ylim, ax.set_zlim):
                setter(0, box[0])
            ax.set_xlabel("x (nm)", labelpad=-6); ax.set_ylabel("y (nm)", labelpad=-6); ax.set_zlabel("z (nm)", labelpad=-6)
            ax.tick_params(labelsize=6, pad=-2)
            P.save(fig, FIG_DIR / f"network_block_{s['name']}.png")


def workbook(sweep, refine, ref, states, table):
    path = C.OUTPUT_ROOT / "hydrogel_simulation_results.xlsx"
    with pd.ExcelWriter(path) as xw:
        pd.DataFrame([{"parameter": k, "value": getattr(C, k)} for k in dir(C) if k.isupper()]).astype(str) \
            .to_excel(xw, sheet_name="config", index=False)
        ref.drop(columns=[c for c in ref.columns if c.startswith("app_")]).to_excel(xw, sheet_name="reference_measured", index=False)
        sweep["score"].to_excel(xw, sheet_name="fit_score", index=False)
        sweep["images"].to_excel(xw, sheet_name="fit_images", index=False)
        refine["score"].to_excel(xw, sheet_name="refine_score", index=False)
        table.to_excel(xw, sheet_name="pore_size_comparison", index=False)
        for s in states.values():
            s["sem_table"].to_excel(xw, sheet_name=f"{s['name']}_sem", index=False)
            pd.DataFrame([s["cube"]["geometry"]]).to_excel(xw, sheet_name=f"{s['name']}_geometry3d", index=False)
            pd.DataFrame(s["cube"]["access"]).to_excel(xw, sheet_name=f"{s['name']}_accessible", index=False)
            pd.DataFrame([{k: v for k, v in r.items() if k not in ("records", "msd")} for r in s["cube"]["bd"]]) \
                .to_excel(xw, sheet_name=f"{s['name']}_diffusion", index=False)
    return path


def main():
    warnings.filterwarnings("ignore")
    ref, _, _ = load("reference.pkl")
    sweep = load("sem_sweep.pkl")
    fig_fit(sweep, ref)
    refine = load("sem_refine.pkl")
    fig_refine(refine)
    states = {n: load(f"state_{n}.pkl") for n in STATES if (C.CACHE_DIR / f"state_{n}.pkl").exists()}
    if len(states) < len(STATES):
        raise FileNotFoundError("state caches missing; run scripts/3_cube_diffusion_hypopy/network_states.py first")
    dls = states["wet"]["dls"]
    for s in states.values():
        fig_sem(s, ref)
        fig_iou(s)
    table = pore_table(states, ref)
    fig_pores(table)
    fig_diffusion(states, dls)
    fig_ratio(states, table)
    fig_network(states)
    print("workbook:", workbook(sweep, refine, ref, states, table))
    print("figures:", FIG_DIR)


if __name__ == "__main__":
    main()
