"""
Figures of the parameter-defined cube and its particles (consumer of scripts/3_cube_diffusion_hypopy/cube_particles.py, reads
OUTPUT_ROOT/cube_particles/<SIM_CUBE_NAME> only):
  cube_particles.pdf   A D_eff/D0 vs particle diameter: long-time BD (steric x F_hydro), SPT K/D0 (user's pipeline), measured
                       SPT and FRAP, Amsden curves; B exponent n of the SPT fit; C 2D MSD of the blurred tracks vs lag time;
                       D pore-size distributions (3D maximum inscribed sphere, SNOW pores, HyPoPy LT of the cross-sections)
  cross_section.png    geometric cross-section of the cube (pore white, fibrils black)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from hydrosim import config as C  # noqa: E402
from hydrosim import plotting as P  # noqa: E402
from hydrosim.plotting import plt  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
OUT = C.OUTPUT_ROOT / "cube_particles" / C.SIM_CUBE_NAME


def user_amsden():
    for p in (C.HYDRO_ANALYSIS_ROOT, C.HYDRO_ANALYSIS_ROOT / "hydro_analysis" / "MSD_Trackmate"):
        if str(p) not in sys.path:
            sys.path.insert(0, str(p))
    import MSD_Deff_over_D0_vs_Size_20mg_Amsden as A
    return A


def density(hist, k=2):
    c, e = np.array(hist[0], float), np.array(hist[1], float)
    m = len(c) // k * k
    c, e = c[:m].reshape(-1, k).sum(axis=1), e[:m + 1:k]
    return 0.5 * (e[1:] + e[:-1]), c / c.sum() / np.diff(e)


def main():
    A = user_amsden()
    summ = json.loads((OUT / "summary.json").read_text(encoding="utf-8"))
    cube = json.loads((OUT / "cube.json").read_text(encoding="utf-8"))
    rows = [json.loads((OUT / f"particle_d{d:g}.json").read_text(encoding="utf-8")) for d, _ in C.SIM_CUBE_PARTICLES]
    meas = summ["measured"]
    cols = plt.cm.viridis(np.linspace(0.05, 0.85, len(rows)))
    with P.style():
        fig, axs = plt.subplots(2, 2, figsize=(P.WIDTH["full"], 0.78 * P.WIDTH["full"]))
        ax = axs[0, 0]
        xl = np.linspace(0, max(r["diameter_nm"] for r in rows) * 1.1, 300)
        for r, c in zip(rows, cols):
            if "long_time" in r:
                ax.errorbar(r["diameter_nm"], r["long_time"]["ratio"], yerr=r["long_time"]["ratio_se"], fmt="o", color=c, ms=4, capsize=2)
            elif r["status"] == "no room":
                ax.plot(r["diameter_nm"], 0, "x", color=c, ms=5)
            if "spt" in r:
                ax.errorbar(r["diameter_nm"], r["spt"]["K_ratio"], yerr=r["spt"]["K_ratio_se"], fmt="s", color=c, mfc="white", ms=4, capsize=2)
        ax.plot([], [], "o", color="0.3", ms=4, label="long-time BD")
        ax.plot([], [], "s", color="0.3", mfc="white", ms=4, label="SPT-like, user pipeline")
        ax.errorbar(meas["sizes_dls_nm"], meas["K_ratio"], yerr=meas["K_ratio_err"], fmt="D", color=P.REFERENCE[1], mfc=P.REFERENCE[0],
                    ms=4, capsize=2, label=f"measured SPT (ξ {meas['xi_nm']:.1f} nm)")
        ax.errorbar([C.CHAPTER_FRAP[0]], [C.CHAPTER_FRAP[1]], yerr=[C.CHAPTER_FRAP[2]], fmt="D", color=P.REFERENCE[1], mfc="white", ms=4,
                    capsize=2, label="measured FRAP")
        ax.plot(xl, A.amsden_ratio(xl / 2, meas["xi_nm"], meas["r_f_nm"]), color=P.REFERENCE[1], lw=1)
        for key, ls in (("amsden_long_time", "-"), ("amsden_spt", P.DASH_THEORY)):
            f = summ[key]
            if f:
                ax.plot(xl, A.amsden_ratio(xl / 2, f["xi_nm"], f["r_f_nm"]), color="0.3", lw=1, ls=ls,
                        label=f"Amsden {'BD' if key.endswith('time') else 'SPT'}: ξ {f['xi_nm']:.1f} nm")
        ax.set_xlabel("Particle diameter (nm)"); ax.set_ylabel(r"$D_\mathrm{eff}$ / $D_0$")
        ax.set_xlim(0, xl[-1]); ax.set_ylim(-0.02, 1.02); ax.legend(fontsize=6)
        ax = axs[0, 1]
        for r, c in zip(rows, cols):
            if "spt" in r:
                ax.errorbar(r["diameter_nm"], r["spt"]["n"], yerr=r["spt"]["n_se"], fmt="s", color=c, mfc="white", ms=4, capsize=2)
        ax.errorbar(meas["sizes_dls_nm"], meas["n"], yerr=meas["n_err"], fmt="D", color=P.REFERENCE[1], mfc=P.REFERENCE[0], ms=4, capsize=2,
                    label="measured SPT")
        ax.axhline(1, color="black", lw=1, ls=P.DASH_THEORY)
        ax.set_xlabel("Particle diameter (nm)"); ax.set_ylabel("Exponent n"); ax.set_ylim(0, 1.2); ax.set_xlim(0, xl[-1])
        ax.legend(fontsize=6, loc="lower left")
        ax = axs[1, 0]
        for r, c in zip(rows, cols):
            if "spt" in r:
                t, m = np.array(r["spt"]["t_s"][1:]), np.array(r["spt"]["msd_2d_nm2"][1:]) * 1e-6
                ax.plot(t, m, "o-", color=c, ms=3, lw=1, label=f"{r['diameter_nm']:g} nm")
                ax.plot(t, 4 * r["D0_um2_s"] * r["F_hydro"] * t, color=c, lw=0.8, ls=P.DASH_THEORY)
        ax.set_xscale("log"); ax.set_yscale("log"); P.add_log_minor_ticks(ax)
        ax.set_xlabel("Lag time (s)"); ax.set_ylabel(r"2D MSD (µm$^2$)"); ax.legend(fontsize=6, ncol=2)
        ax = axs[1, 1]
        for hist, ls, lab in ((cube["lt_hist"], "-", "3D max. inscribed sphere"), (cube["hypopy"]["lt_hist"], P.DASH_THEORY, "HyPoPy LT (cuts)")):
            x, y = density(hist)
            ax.step(x, y, where="mid", color=P.SINGLE[1], lw=1.1, ls=ls, label=lab)
        pd_ = np.array(cube["pore_network"]["pore_d_nm"])
        ax.hist(pd_, bins=np.arange(0, pd_.max() + 8, 8), density=True, color=P.CAT_B[0], alpha=0.5, label="SNOW pores")
        ax.axvline(cube["throat_1nm_nm"], color="0.3", lw=0.8, ls=":", label=f"throat {cube['throat_1nm_nm']:.0f} nm")
        ax.set_xlabel("Pore diameter (nm)"); ax.set_ylabel("Volume / area density (1/nm)"); ax.set_xlim(0, None)
        ax.legend(fontsize=6)
        for ax, l in zip(axs.ravel(), "ABCD"):
            P.panel_label(ax, l, x=-0.2, y=1.1)
        fig.subplots_adjust(hspace=0.45, wspace=0.32)
        P.save(fig, OUT / "cube_particles.pdf")
    with P.style():
        ex = np.load(OUT / "cross_sections_examples.npz")
        fig, ax = plt.subplots(figsize=(P.WIDTH["third"], P.WIDTH["third"]))
        ax.imshow(ex["z"].T, cmap="gray", origin="lower", interpolation="nearest")
        ax.set_axis_off()
        P.scalebar(ax, 100 / C.FIELD_H_NM, "100 nm", color="#d00000")
        P.save(fig, OUT / "cross_section.png")
    print("done", OUT)


if __name__ == "__main__":
    main()
