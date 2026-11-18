"""Network reports with calibrated and complete profiles.

Mode complete reads the existing complete_run results and exports pore/MSD figures,
recomputing only the original HyPoPy local-thickness maps of example sections.
Mode calibrated retains the following original contract.

Figures and workbook of the calibrated 20 mg/mL network (consumer stage: reads caches and result files only,
no refits). Style: Styleguide_Figures_Dissertation.md (hydrosim/plotting.py), plots PDF, images PNG 600 dpi,
English labels, no titles.

Reads:  CACHE_DIR/cube_<CUBE_STATE>_{network,geometry,print,diffusion,sem_D<D>}.pkl (cube_measured.py)
        CUBE_CAL_OUT/**/result.json, CUBE_CAL_OUT/block_D<D>/measured_hypopy_rule.json (cube_calibration.py)
        CUBE_CAL_OUT/block_D<D>/<point with the cube parameters>/synthetic_sem.npy (SEM figure, no tiling)
        RECON_BATCH_OUT/network_statistics_20mg.json, pores3d.json (measured images)
        OUTPUT_ROOT/spt_comparison/spt_comparison.json (spt_comparison.py: measured SPT D/D0)
        OUTPUT_ROOT/print_<edge>mm/*_summary.json (cube_print.py)
        the measured image REF (read-only) for the side-by-side panel
Writes: <STATE_DIR>/figures_cube/*.pdf|png, <STATE_DIR>/hydrogel_cube_results.xlsx (STATE_DIR = OUTPUT_ROOT for the D60
        cube, OUTPUT_ROOT/<CUBE_STATE> otherwise)
"""

# Workflow: Figures and tables consuming computed caches.
# Run from file: scripts/figures/network_report.py --mode calibrated|complete.
# Model parameters and result/cache locations remain in hydrosim.config.
from __future__ import annotations

import argparse

import json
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

STATE_DIR = C.OUTPUT_ROOT if C.CUBE_STATE == "measured_20mg_D60" else C.OUTPUT_ROOT / C.CUBE_STATE   # D60 results stay where they are
CUBE_FIG = STATE_DIR / "figures_cube"
REF = "20mg_50nm_500kx_013"
CROP = (360, 512)                       # PROPOSED, rows x cols = 194 x 276 nm at 0.54 nm/px, ratio 1.42
SCALEBAR_NM = 50.0
D = f"D{C.SEM_VISIBLE_DEPTH_NM:g}"
TARGET_LABELS = {"rho_L_core": "Fibre length density (core)", "segment_length_median_nm": "Segment length",
                 "node_degree_mean": "Node degree", "contacts_per_um_fibre": "Contacts per µm fibre",
                 "ends_connected_fraction": "Connected ends", "x_touching_fraction": "Touching crossings",
                 "fibril_length_median_nm": "Visible fibril length", "Lp3d_nm": "Persistence length 3D",
                 "Lp2d_nm": "Persistence length 2D"}


def cache(stage):
    with open(C.CACHE_DIR / f"cube_{C.CUBE_STATE}_{stage}.pkl", "rb") as fh:
        return pickle.load(fh)


def measured():
    m = json.loads((C.RECON_BATCH_OUT / "network_statistics_20mg.json").read_text(encoding="utf-8"))
    return pd.DataFrame([dict(v, image=k) for k, v in m.items() if v["signal"] == "BSE" and v["pixel_nm"] < 1])


def calibration():
    rows = []
    for f in sorted(C.CUBE_CAL_OUT.glob("**/result.json")):
        r = json.loads(f.read_text(encoding="utf-8"))
        grp = f.parent.parent.name
        r["group"] = grp if grp.startswith("block") else "cube300_D85"
        r["D_vis_true_nm"] = float(grp.split("_D")[1]) if "_D" in grp else 85.0
        r["path"] = str(f.parent)
        rows.append(r)
    return pd.DataFrame(rows)


def _crop(a):
    h, w = a.shape[:2]
    r0, c0 = (h - CROP[0]) // 2, (w - CROP[1]) // 2
    return a[r0:r0 + CROP[0], c0:c0 + CROP[1]]


def fig_sem(img_meas, img_syn, thr_meas, thr_syn, px):
    """Measured image 013 and the synthetic image of the calibrated network (block, no tiling), each with the
    HyPoPy masks of the rule thresholds (loose yellow, restrictive blue)."""
    from hydrosim import hypopy_bridge as hb
    lo, hi = np.percentile(img_meas, [0.5, 99.9])
    w = P.WIDTH["full"] / 2
    with P.style():
        fig = plt.figure(figsize=(P.WIDTH["full"], w / P.RATIO), layout=None)
        for i, (img, thr) in enumerate(((img_meas, thr_meas), (img_syn, thr_syn))):
            ax = fig.add_axes([i / 2, 0, 0.5 - 0.004, 1])
            ax.imshow(_crop(img), cmap="gray", vmin=lo, vmax=hi, interpolation="nearest")
            ax.set_axis_off()
            for t, colr in ((thr[0], P.LOOSE_CONTOUR), (thr[1], P.STRICT_CONTOUR)):
                ax.contour(_crop(hb.cleaned_mask(img, t)).astype(float), levels=[0.5], colors=[colr], linewidths=0.4)
            P.panel_label(ax, "AB"[i], color="white")
            P.scalebar(ax, SCALEBAR_NM / px, f"{SCALEBAR_NM:.0f} nm")
        P.save(fig, CUBE_FIG / "sem_measured_vs_synthetic.png")


def fig_calibration(cal, meas):
    """z = (simulation - mean of the measured images) / their sd for every target and calibration network."""
    keys = list(C.CUBE_CAL_TARGETS)
    groups = [("cube300_D85", "cube, 85 nm", "s", P.CAT_A), ("block_D85", "block, 85 nm", "^", P.CAT_B)]
    if D != "D60":                                                  # the previous visible depth for comparison
        groups.append(("block_D60", "block, 60 nm", "D", P.SINGLE))
    groups.append((f"block_{D}", f"block, {C.SEM_VISIBLE_DEPTH_NM:g} nm", "o", P.REFERENCE))
    off = {g[0]: 0.18 * (i - (len(groups) - 1) / 2) for i, g in enumerate(groups)}
    with P.style():
        fig, ax = plt.subplots(figsize=(P.WIDTH["narrow"], P.WIDTH["narrow"] / P.RATIO))
        ax.axvspan(-1, 1, color="0.85", lw=0)
        ax.axvspan(-2, -1, color="0.93", lw=0)
        ax.axvspan(1, 2, color="0.93", lw=0)
        y = np.arange(len(keys))[::-1]
        for gi, (g, lab, mk, (fc, ec)) in enumerate(groups):
            sub = cal[(cal["group"] == g) & (cal["adhesion_gap_nm"] == 0)]
            if sub.empty:
                continue
            for j, (_, r) in enumerate(sub.iterrows()):
                z = [(r[k] - meas[k].mean()) / meas[k].std(ddof=1) for k in keys]
                ax.plot(z, y + off[g], mk, color=ec, mfc=fc, alpha=0.7, label=lab if j == 0 else None)
        sel = cal[(cal["group"] == f"block_{D}") & np.isclose(cal["phi_target"], C.CUBE_PHI)
                  & (cal["Lp_nm"] == C.CUBE_PERSISTENCE_NM) & (cal["adhesion_gap_nm"] == C.CUBE_ADHESION_GAP_NM)]
        for j, (_, r) in enumerate(sel.iterrows()):
            z = [(r[k] - meas[k].mean()) / meas[k].std(ddof=1) for k in keys]
            ax.plot(z, y + off[f"block_{D}"], "o", ms=7, mfc="none", mec="black", mew=1.0,
                    label=f"chosen, φ = {C.CUBE_PHI:g}" if j == 0 else None)
        ax.axvline(0, color="black", lw=0.8)
        ax.set_yticks(y)
        ax.set_yticklabels([TARGET_LABELS[k] for k in keys])
        ax.set_xlabel("(simulation − measured mean) / measured SD")
        ax.set_xlim(-4, 4)
        ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=3, fontsize=7, handletextpad=0.2, columnspacing=0.6)
        P.save(fig, CUBE_FIG / "calibration_z_scores.pdf")


def fig_lp(cal, meas):
    """Reconstructed persistence length against the true one of the network (block, no adhesion)."""
    sub = cal[cal["group"].str.startswith("block") & (cal["adhesion_gap_nm"] == 0)].sort_values("Lp_nm")
    with P.style():
        fig, ax = plt.subplots(figsize=(P.WIDTH["half"], P.WIDTH["half"] / P.RATIO))
        for key, (fc, ec), mk, lab in (("Lp3d_nm", P.CAT_A, "o", "3D"), ("Lp2d_nm", P.CAT_B, "s", "2D")):
            mu, sd = meas[key].mean(), meas[key].std(ddof=1)
            ax.axhspan(mu - sd, mu + sd, color=fc, alpha=0.2, lw=0)
            ax.axhline(mu, color=ec, lw=0.8, ls=":")
            ax.plot(sub["Lp_nm"], sub[key], mk, color=ec, mfc=fc, label=f"{lab}, simulated")
        ax.axvline(C.CUBE_PERSISTENCE_NM, color="black", lw=1.2, ls=P.DASH_THEORY)
        ax.set_xscale("log")
        P.add_log_minor_ticks(ax, "x")
        from matplotlib.ticker import FixedLocator, FixedFormatter
        ticks = [200, 300, 500, 1000]
        ax.xaxis.set_major_locator(FixedLocator(ticks))
        ax.xaxis.set_major_formatter(FixedFormatter([str(t) for t in ticks]))
        ax.set_xlim(220, 1150)
        ax.set_xlabel("True persistence length (nm)")
        ax.set_ylabel("Reconstructed $L_p$ (nm)")
        ax.legend(loc="lower right")
        P.save(fig, CUBE_FIG / "persistence_length_calibration.pdf")


def fig_pores(geo, hyp_cube, hyp_meas, pores3d_meas):
    """3D cavity size distribution of the cube with the 2D HyPoPy local thickness (rule thresholds)."""
    counts, edges = geo["lt_hist"]
    n2 = len(counts) // 2 * 2                      # 2 nm bins: the local thickness lives on the 2 nm grid
    counts, edges = counts[:n2].reshape(-1, 2).sum(1), edges[:n2 + 1:2]
    x = 0.5 * (edges[1:] + edges[:-1])
    w = counts / counts.sum() / np.diff(edges)
    with P.style():
        fig, ax = plt.subplots(figsize=(P.WIDTH["narrow"], P.WIDTH["narrow"] / P.RATIO))
        ax.fill_between(x, w, step="mid", color=P.SINGLE[0], alpha=0.6, lw=0.5, ec=P.SINGLE[1], label="3D cavity size, cube")
        top = 1.15 * w.max()
        rows = [("restrictive, measured", hyp_meas["lt_mean_restriktiv_nm"], P.CAT_B, "s", 0.9),
                ("restrictive, cube", [hyp_cube["lt_mean_restriktiv_nm"], 0], P.CAT_B, "o", 0.8),
                ("loose, measured", hyp_meas["lt_mean_lose_nm"], P.CAT_A, "s", 0.7),
                ("loose, cube", [hyp_cube["lt_mean_lose_nm"], 0], P.CAT_A, "o", 0.6),
                ("3D visible layer, measured", pores3d_meas, P.REFERENCE, "s", 0.5)]
        for lab, (mu, sd), (fc, ec), mk, yf in rows:
            ax.errorbar(mu, yf * top, xerr=sd if sd else None, fmt=mk, color=ec, mfc=fc, elinewidth=0.8, capsize=2.0,
                        capthick=0.8, label=f"{lab}: {mu:.0f} nm", zorder=3)
        ax.set_xlabel("Pore size (nm)")
        ax.set_ylabel("Volume fraction density (nm$^{-1}$)")
        ax.set_xlim(0, max(120.0, hyp_meas["lt_mean_lose_nm"][0] * 1.4))
        ax.set_ylim(0, 1.05 * top)
        ax.legend(loc="upper right", fontsize=7)
        P.save(fig, CUBE_FIG / "pore_sizes_cube_vs_measured.pdf")


def fig_diffusion(bd, geo, dls, spt):
    t = pd.DataFrame(bd)
    with P.style():
        fig, ax = plt.subplots(figsize=(P.WIDTH["narrow"], P.WIDTH["narrow"] / P.RATIO))
        ax.errorbar(t["diameter_nm"], t["D_steric"], yerr=t["D_steric_err"], fmt="o-", color=P.CAT_A[1], mfc=P.CAT_A[0],
                    lw=1.0, elinewidth=0.8, capsize=2.0, capthick=0.8, label="steric (Brownian dynamics)", zorder=3)
        ax.plot(t["diameter_nm"], t["F_hydro"], "s--", color=P.CAT_B[1], mfc=P.CAT_B[0], lw=1.0, label="hydrodynamic (Brinkman)")
        ax.plot(t["diameter_nm"], t["D_total"], "^-", color=P.SINGLE[1], mfc=P.SINGLE[0], lw=1.2, label="total")
        g = geo["geometry"]
        for key, ls, lab, ha in (("throat_diameter_mean_nm", "-", "throat ", "right"), ("cavity_lt_mean_nm", "--", " cavity", "left")):
            ax.axvline(g[key], color="black", lw=0.8, ls=ls)
            ax.text(g[key], 1.02, lab, transform=ax.get_xaxis_transform(), fontsize=7, ha=ha)
        for d in dls.values():
            ax.axvline(d, color=P.size_color(d, dls)[1], lw=0.8, alpha=0.7)
        for i, m in enumerate(spt):
            ax.errorbar(m["dls_diameter_nm"], m["D_ratio"], yerr=m["D_ratio_err"], fmt="s", ms=5, color=P.REFERENCE[1],
                        mfc=P.REFERENCE[0], elinewidth=0.8, capsize=2.0, capthick=0.8, zorder=4,
                        label="SPT, 20 mg/mL (measured)" if i == 0 else None)
        ax.set_xscale("log")
        P.add_log_minor_ticks(ax, "x")
        ax.set_xlim(0.8, 2000)
        ax.set_ylim(-0.03, 1.05)
        ax.set_xlabel("Particle diameter d (nm)")
        ax.set_ylabel("$D$ / $D_0$")
        ax.legend(loc="upper right", fontsize=7)
        P.save(fig, CUBE_FIG / "diffusion_vs_particle_size.pdf")


def fig_network(net):
    box = net.box
    with P.style():
        fig = plt.figure(figsize=(P.WIDTH["half"], P.WIDTH["half"]))
        ax = fig.add_subplot(111, projection="3d")
        cmap = plt.get_cmap("viridis")
        for line, k in zip(net.lines, net.kinds):
            if k not in ("fibril", "end"):
                continue
            p = line - box * np.floor(line[:1] / box)
            p = p - box * np.floor(p / box)
            cut = np.flatnonzero(np.abs(np.diff(p, axis=0)).max(1) > 0.5 * box.min()) + 1
            for part in np.split(p, cut):
                if len(part) > 1:
                    ax.plot(*part.T, color=cmap(float(part[:, 2].mean() / box[2])), lw=0.4, rasterized=True)
        for setter in (ax.set_xlim, ax.set_ylim, ax.set_zlim):
            setter(0, box[0])
        ax.set_box_aspect((1, 1, 1))
        ax.grid(False)
        ax.set_xlabel("x (nm)", labelpad=-6)
        ax.set_ylabel("y (nm)", labelpad=-6)
        ax.set_zlabel("z (nm)", labelpad=-6)
        ax.tick_params(labelsize=6, pad=-2)
        P.save(fig, CUBE_FIG / "cube_network_3d.png")


def run_calibrated():
    warnings.filterwarnings("ignore")
    sys.path.insert(0, str(C.HYDRO_ANALYSIS_ROOT))
    from hydro_analysis.core.io import get_dls_labels
    from hydrosim.recon import pipeline
    CUBE_FIG.mkdir(parents=True, exist_ok=True)
    net, geo, pr, bd, sem = cache("network"), cache("geometry"), cache("print"), cache("diffusion"), cache(f"sem_{D}")
    meas = measured()
    cal = calibration()
    rule = json.loads((C.CUBE_CAL_OUT / f"block_{D}" / "measured_hypopy_rule.json").read_text(encoding="utf-8"))
    rule = pd.DataFrame([dict(v, image=k) for k, v in rule.items()])
    hk = ("lt_mean_lose_nm", "lt_mean_restriktiv_nm", "Porenanteil_lose", "Porenanteil_restriktiv")
    hyp_meas = {k: [rule[k].mean(), rule[k].std(ddof=1)] for k in hk}
    por = json.loads((C.RECON_BATCH_OUT / "pores3d.json").read_text(encoding="utf-8"))
    p3 = [v["lt_mean_nm"] for v in por.values() if v["signal"] == "BSE" and v["pixel_nm"] < 1]
    dls = {k: float(v) for k, v in get_dls_labels().items()}
    # SEM figure: block point with the cube parameters (no periodic repetition in the field of view)
    pt = cal[(cal["group"] == f"block_{D}") & np.isclose(cal["phi_target"], C.CUBE_PHI) & (cal["Lp_nm"] == C.CUBE_PERSISTENCE_NM)
             & (cal["adhesion_gap_nm"] == C.CUBE_ADHESION_GAP_NM)]
    img_meas, meta = pipeline.load_image(C.RECON_BATCH_IN / f"{REF}.tif")
    if len(pt):
        r = pt.iloc[0]
        img_syn = np.load(Path(r["path"]) / "synthetic_sem.npy")
        thr_syn = (r["hyp_rec_low"], r["hyp_rec_high"])
    else:
        img_syn = np.load(C.OUTPUT_ROOT / C.CUBE_STATE / f"synthetic_sem_{D}.npy")
        thr_syn = (sem["hypopy"]["low"], sem["hypopy"]["high"])
    thr_meas = (rule.set_index("image").loc[REF, "low"], rule.set_index("image").loc[REF, "high"])
    fig_sem(img_meas, img_syn, thr_meas, thr_syn, meta["pixel_nm"])
    fig_calibration(cal, meas)
    fig_lp(cal, meas)
    fig_pores(geo, sem["hypopy"], hyp_meas, [float(np.mean(p3)), float(np.std(p3, ddof=1))])
    spt = json.loads((C.OUTPUT_ROOT / "spt_comparison" / "spt_comparison.json").read_text(encoding="utf-8"))["measured"]
    fig_diffusion(bd, geo, dls, spt)
    fig_network(net)
    print_sum = json.loads(next((C.OUTPUT_ROOT / f"print_{C.PRINT_EDGE_MM:g}mm").glob("*_summary.json")).read_text(encoding="utf-8"))
    path = STATE_DIR / "hydrogel_cube_results.xlsx"
    with pd.ExcelWriter(path) as xw:
        pd.DataFrame([{"parameter": k, "value": getattr(C, k)} for k in dir(C) if k.isupper()]).astype(str) \
            .to_excel(xw, sheet_name="config", index=False)
        meas.to_excel(xw, sheet_name="measured_network_stats", index=False)
        rule.to_excel(xw, sheet_name="measured_hypopy_rule", index=False)
        cal.drop(columns=["path"]).to_excel(xw, sheet_name="calibration_points", index=False)
        pd.DataFrame([geo["geometry"]]).to_excel(xw, sheet_name="cube_geometry_3d", index=False)
        pd.DataFrame(geo["access"]).to_excel(xw, sheet_name="cube_accessible_volume", index=False)
        pd.DataFrame(bd).to_excel(xw, sheet_name="cube_diffusion", index=False)
        pd.DataFrame([{k: v for k, v in sem["hypopy"].items() if np.isscalar(v)}]).to_excel(xw, sheet_name="cube_hypopy_rule", index=False)
        pd.DataFrame([{k: v for k, v in pr.items() if np.isscalar(v)}]).to_excel(xw, sheet_name="cube_print_check", index=False)
        pd.DataFrame([{k: v for k, v in print_sum.items() if np.isscalar(v)}]).to_excel(xw, sheet_name="print_200mm", index=False)
    print("workbook:", path)
    print("figures:", CUBE_FIG)


RUN = C.OUTPUT_ROOT / C.CUBE_STATE / "complete_run"


COMPLETE_FIG = RUN / "figures"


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
        P.save(fig, COMPLETE_FIG / "cross_sections_local_thickness.png")


def fig_sections_pores(run, geo):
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
        P.save(fig, COMPLETE_FIG / "pore_size_2d_vs_3d.pdf")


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
        P.save(fig, COMPLETE_FIG / "msd_simulated_vs_spt.pdf")


def run_complete():
    warnings.filterwarnings("ignore")
    run = json.loads((RUN / "complete_run.json").read_text(encoding="utf-8"))
    ex = dict(np.load(RUN / "cross_sections_examples.npz"))
    geo = pickle.load(open(C.CACHE_DIR / f"cube_{C.CUBE_STATE}_geometry.pkl", "rb"))
    fig_sections(ex)
    fig_sections_pores(run, geo)
    fig_msd(run)
    print("figures:", COMPLETE_FIG)


def main(argv=None):
    """Export the calibrated network or the complete-run report without changing its profile."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("calibrated", "complete"), default="calibrated")
    args = parser.parse_args(argv)
    return {"calibrated": run_calibrated, "complete": run_complete}[args.mode]()


if __name__ == "__main__":
    main()
