"""
Figures of the complete run on the calibrated cube (consumer: reads complete_run.json, the example cross-sections and
the cube geometry cache; no computation besides the HyPoPy local-thickness map of the three example sections).
Style: Styleguide_Figures_Dissertation.md (hydrosim/plotting.py). Output OUTPUT_ROOT/<CUBE_STATE>/complete_run/figures.
"""
from __future__ import annotations

import json
import pickle
import sys
import warnings
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from hydrosim import config as C  # noqa: E402
from hydrosim import plotting as P  # noqa: E402
from hydrosim.plotting import plt  # noqa: E402

RUN = C.OUTPUT_ROOT / C.CUBE_STATE / "complete_run"
FIG = RUN / "figures"


def fig_sections(examples):
    """Cross-sections x, y, z through the cube centre: fibrils black, pores coloured by HyPoPy local thickness."""
    from hydrosim import hypopy_bridge as hb
    LT = hb.batch_unthresholded.lt
    maps = {k: LT.local_thickness(v) * C.FIELD_H_NM for k, v in examples.items()}
    vmax = max(float(m.max()) for m in maps.values())
    with P.style():
        fig = plt.figure(figsize=(P.WIDTH["full"], P.WIDTH["full"] / 3 + 0.6), layout=None)
        cmap = plt.get_cmap("viridis").copy()
        cmap.set_bad("black")
        for i, (name, m) in enumerate(maps.items()):
            ax = fig.add_axes([i / 3 + 0.005, 0.25, 1 / 3 - 0.01, 0.74])
            img = np.ma.masked_where(~examples[name], m)
            im = ax.imshow(img.T, origin="lower", cmap=cmap, vmin=0, vmax=vmax, interpolation="nearest")
            ax.set_axis_off()
            P.panel_label(ax, "ABC"[i], color="white")
            ax.text(0.97, 0.03, f"{name} = 150 nm", transform=ax.transAxes, color="white", fontsize=8, ha="right", va="bottom")
        cax = fig.add_axes([0.25, 0.19, 0.5, 0.035])
        cb = fig.colorbar(im, cax=cax, orientation="horizontal")
        cb.set_label("Local thickness (nm)")
        P.save(fig, FIG / "cross_sections_local_thickness.png")


def fig_pores(run, geo):
    counts, edges = geo["lt_hist"]
    n2 = len(counts) // 2 * 2
    counts, edges = counts[:n2].reshape(-1, 2).sum(1), edges[:n2 + 1:2]
    x = 0.5 * (edges[1:] + edges[:-1])
    w = counts / counts.sum() / np.diff(edges)
    cuts = run["cuts"]
    with P.style():
        fig, ax = plt.subplots(figsize=(P.WIDTH["narrow"], P.WIDTH["narrow"] / P.RATIO))
        ax.fill_between(x, w, step="mid", color=P.SINGLE[0], alpha=0.6, lw=0.5, ec=P.SINGLE[1], label="3D cavity size (volume)")
        top = 1.15 * w.max()
        v = run["volume"]
        for val, ls, lab in ((v["cavity_lt_mean_nm"], "-", "3D mean"), (v["throat_diameter_mean_nm"], "--", "3D throat")):
            ax.axvline(val, color=P.SINGLE[1], lw=1.2, ls=ls, label=f"{lab}: {val:.0f} nm")
        for i, (axis, (fc, ec), mk) in enumerate((("x", P.CAT_A, "o"), ("y", P.CAT_B, "s"), ("z", P.REFERENCE, "^"))):
            vals = [c["lt_mean_nm"] for c in cuts if c["axis"] == axis]
            ax.plot(vals, np.full(len(vals), top * (0.95 - 0.07 * i)), mk, color=ec, mfc=fc, alpha=0.8,
                    label=f"2D cross-sections normal to {axis} (HyPoPy LT)")
        ax.set_xlabel("Pore size (nm)")
        ax.set_ylabel("Volume fraction density (nm$^{-1}$)")
        ax.set_xlim(0, 130)
        ax.set_ylim(0, 1.05 * top)
        ax.legend(loc="center right", fontsize=7)
        P.save(fig, FIG / "pore_size_2d_vs_3d.pdf")


def fig_msd(run):
    sys.path.insert(0, str(C.HYDRO_ANALYSIS_ROOT))
    from hydro_analysis.core.io import get_dls_labels
    dls = {k: float(v) for k, v in get_dls_labels().items()}
    with P.style():
        fig, ax = plt.subplots(figsize=(P.WIDTH["full"], P.WIDTH["full"] / 2.1))
        for r in run["spt"]:
            if r.get("status") != "simulated":
                continue
            base, dark = P.size_color(dls[r["nominal_nm"]], dls)
            s = r["sim"]
            t = np.asarray(s["emsd_t_s"])
            ax.plot(t, s["emsd_um2"], "o-", color=dark, mfc=base, lw=1.2, label=f"{r['label_nm']} nm, simulated")
            if r.get("sim_with_loc"):
                sl = r["sim_with_loc"]
                ax.plot(sl["emsd_t_s"], sl["emsd_um2"], "o--", color=dark, mfc="none", lw=1.0, alpha=0.8,
                        label=f"{r['label_nm']} nm, simulated + localisation error")
            m = r.get("measured")
            if m and m.get("D_um2_per_s"):
                tt = t[:6]
                ax.plot(tt, 4 * m["D_um2_per_s"] * tt ** m["exponent"], color=dark, lw=1.5, ls=P.DASH_THEORY,
                        label=f"{r['label_nm']} nm, SPT fit (measured)")
        ax.set_xscale("log")
        ax.set_yscale("log")
        P.add_log_minor_ticks(ax)
        from matplotlib.ticker import FixedFormatter, FixedLocator
        ticks = [0.02, 0.05, 0.1, 0.2]
        ax.xaxis.set_major_locator(FixedLocator(ticks))
        ax.xaxis.set_major_formatter(FixedFormatter([f"{t:g}" for t in ticks]))
        ax.set_xlabel(r"Lag time $\tau$ (s)")
        ax.set_ylabel(r"MSD (µm$^2$)")
        ax.legend(loc="upper left", bbox_to_anchor=(1.02, 1.0), fontsize=7)
        P.save(fig, FIG / "msd_simulated_vs_spt.pdf")


def main():
    warnings.filterwarnings("ignore")
    run = json.loads((RUN / "complete_run.json").read_text(encoding="utf-8"))
    ex = dict(np.load(RUN / "cross_sections_examples.npz"))
    geo = pickle.load(open(C.CACHE_DIR / f"cube_{C.CUBE_STATE}_geometry.pkl", "rb"))
    fig_sections(ex)
    fig_pores(run, geo)
    fig_msd(run)
    print("figures:", FIG)


if __name__ == "__main__":
    main()
