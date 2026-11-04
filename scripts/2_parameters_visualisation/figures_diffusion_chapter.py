"""
Figures and table of the network matched to the data chapter (consumer of
scripts/3_cube_diffusion_hypopy/diffusion_match_chapter.py, reads OUTPUT_ROOT/diffusion_match_chapter only):
  scan_vs_phi.pdf          K/D0 (35, 50 nm), Amsden xi and exponent n over phi, one row per fibril diameter, measured bands
  final_amsden_pores.pdf   final networks: D_eff/D0 vs size with the user's Amsden curve (r_f 1.5 nm), n vs size,
                           pore-size distributions (3D maximum inscribed sphere, SNOW pores, HyPoPy LT of the cross-sections)
  final_cross_sections.png one geometric cross-section per final network (pore white, fibrils black)
  table.json               numbers of the HTML page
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
OUT = C.OUTPUT_ROOT / "diffusion_match_chapter"
COL = {"10": P.CAT_A, "20": P.CAT_B}
LAB = {"10": "d = 10 nm", "20": "d = 20 nm (r = 10 nm)"}


def load(name):
    return json.loads((OUT / name / "point.json").read_text(encoding="utf-8"))


def user_amsden():
    for p in (C.HYDRO_ANALYSIS_ROOT, C.HYDRO_ANALYSIS_ROOT / "hydro_analysis" / "MSD_Trackmate"):
        if str(p) not in sys.path:
            sys.path.insert(0, str(p))
    import MSD_Deff_over_D0_vs_Size_20mg_Amsden as A
    return A


def rebin(hist, k):
    """Histogram with k neighbouring bins merged (the 3D radii are sampled in steps, 4 nm bins show the steps)."""
    c, e = np.array(hist[0], float), np.array(hist[1], float)
    m = len(c) // k * k
    return c[:m].reshape(-1, k).sum(axis=1), e[:m + 1:k]


def kr(pt, s, key="K_ratio"):
    return pt["spt"][s].get(key, 0.0)


def scan_figure(summ, meas):
    variants = list(summ["variants"])
    with P.style():
        fig, axs = plt.subplots(len(variants), 3, figsize=(P.WIDTH["full"], 2.1 * len(variants)), squeeze=False)
        for row, v in enumerate(variants):
            info = summ["variants"][v]
            pts = sorted([load(n) for n in info["scan"]] + [load(info["star"])], key=lambda p: p["phi_target"])
            ph = np.array([p["phi"] for p in pts]) * 100
            ax = axs[row, 0]
            for i, (s, mk, lab) in enumerate((("20.0", "o", "35 nm"), ("50.0", "s", "50 nm"))):
                y = np.array([kr(p, s) for p in pts]); e = np.array([p["spt"][s].get("K_ratio_se", 0.0) for p in pts])
                ax.axhspan(meas["K_ratio"][i] - meas["K_ratio_err"][i], meas["K_ratio"][i] + meas["K_ratio_err"][i],
                           color=P.REFERENCE[0], alpha=0.15 if i == 0 else 0.3, lw=0)
                ax.errorbar(ph, y, yerr=e, fmt=mk + "-", color=COL[v][1], mfc=COL[v][0] if i == 0 else "white", ms=4, lw=1,
                            elinewidth=0.8, capsize=2, label=f"{lab} simulated")
            ax.set_xlabel("φ (%)"); ax.set_ylabel(r"$K$ / $D_0$")
            ax.set_ylim(0, None); ax.legend(fontsize=7, loc="upper right")
            ax.set_title(LAB[v], fontsize=9)
            ax = axs[row, 1]
            ax.axhspan(*C.CHAPTER_XI_RANGE_NM, color=P.REFERENCE[0], alpha=0.25, lw=0, label="measured 22–24 nm")
            ax.plot(ph, [p["xi_nm"] for p in pts], "o-", color=COL[v][1], mfc=COL[v][0], ms=4, lw=1, label="simulated")
            ax.set_xlabel("φ (%)"); ax.set_ylabel(r"Amsden $\xi$ (nm)")
            ax.legend(fontsize=7)
            ax = axs[row, 2]
            for i, (s, mk) in enumerate((("20.0", "o"), ("50.0", "s"))):
                ax.axhspan(meas["n"][i] - meas["n_err"][i], meas["n"][i] + meas["n_err"][i], color=P.REFERENCE[0],
                           alpha=0.15 if i == 0 else 0.3, lw=0)
                ax.errorbar(ph, [p["spt"][s].get("n", np.nan) for p in pts], yerr=[p["spt"][s].get("n_se", 0.0) for p in pts],
                            fmt=mk + "-", color=COL[v][1], mfc=COL[v][0] if i == 0 else "white", ms=4, lw=1, elinewidth=0.8, capsize=2,
                            label=("35" if i == 0 else "50") + " nm")
            ax.set_xlabel("φ (%)"); ax.set_ylabel("Exponent n"); ax.set_ylim(0, 1.15)
            ax.legend(fontsize=7, loc="lower left")
            for j, ax in enumerate(axs[row]):
                ax.axvline(info["phi_star"] * 100, color="0.4", lw=0.8, ls=P.DASH_THEORY)
                P.panel_label(ax, "ABCDEF"[3 * row + j], x=-0.25, y=1.12)
        P.save(fig, OUT / "scan_vs_phi.pdf")


def final_figure(summ, meas):
    A = user_amsden()
    finals = {v: load(info["final"]) for v, info in summ["variants"].items()}
    xs = np.array(meas["sizes_dls_nm"])
    with P.style():
        fig, axs = plt.subplots(1, 3, figsize=(P.WIDTH["full"], P.WIDTH["full"] / 2.9))
        ax = axs[0]
        xl = np.linspace(0, 120, 300)
        ax.errorbar(xs, meas["K_ratio"], yerr=meas["K_ratio_err"], fmt="s", color=P.REFERENCE[1], mfc=P.REFERENCE[0], ms=5,
                    capsize=2, elinewidth=0.8, label=f"SPT: ξ {meas['xi_nm']:.1f} nm", zorder=4)
        ax.plot(xl, A.amsden_ratio(xl / 2, meas["xi_nm"], meas["r_f_nm"]), color=P.REFERENCE[1], lw=1.2)
        ax.plot([102.5], [0], "x", color=P.REFERENCE[1], ms=5)
        for v, pt in finals.items():
            y = [kr(pt, s) for s in ("20.0", "50.0")]
            ax.errorbar(xs, y, yerr=[pt["spt"][s].get("K_ratio_se", 0) for s in ("20.0", "50.0")], fmt="o", color=COL[v][1],
                        mfc=COL[v][0], ms=4, capsize=2, elinewidth=0.8, label=f"d {v} nm, φ {pt['phi'] * 100:.1f} %: ξ {pt['xi_nm']:.1f} nm")
            ax.plot(xl, A.amsden_ratio(xl / 2, pt["xi_nm"], meas["r_f_nm"]), color=COL[v][1], lw=1)
            ax.plot([C.CHAPTER_FRAP[0]], [pt["frap"]["ratio"]], "D", color=COL[v][1], mfc=COL[v][0], ms=4)
        ax.errorbar([C.CHAPTER_FRAP[0]], [C.CHAPTER_FRAP[1]], yerr=[C.CHAPTER_FRAP[2]], fmt="D", color=P.REFERENCE[1], mfc="white",
                    ms=4, capsize=2, elinewidth=0.8, label="FRAP 9 nm")
        ax.set_xlim(0, 120); ax.set_ylim(-0.02, 1.02)
        ax.set_xlabel("Particle diameter (nm)"); ax.set_ylabel(r"$D_\mathrm{eff}$ / $D_0$")
        ax.legend(fontsize=6, loc="upper right")
        ax = axs[1]
        ax.errorbar(xs, meas["n"], yerr=meas["n_err"], fmt="s", color=P.REFERENCE[1], mfc=P.REFERENCE[0], ms=5, capsize=2,
                    elinewidth=0.8, label="SPT 20 mg/mL")
        for v, pt in finals.items():
            ax.errorbar(xs, [pt["spt"][s].get("n", np.nan) for s in ("20.0", "50.0")], yerr=[pt["spt"][s].get("n_se", 0) for s in ("20.0", "50.0")],
                        fmt="o", color=COL[v][1], mfc=COL[v][0], ms=4, capsize=2, elinewidth=0.8, label=LAB[v])
        ax.axhline(1, color="black", lw=1, ls=P.DASH_THEORY)
        ax.set_xlim(20, 65); ax.set_ylim(0, 1.15)
        ax.set_xlabel("Particle diameter (nm)"); ax.set_ylabel("Exponent n")
        ax.legend(fontsize=6, loc="lower left")
        ax = axs[2]
        for v, pt in finals.items():
            for hist, ls, lab in ((pt["lt_hist"], "-", "3D max. sphere"), (pt["hypopy"]["lt_hist"], P.DASH_THEORY, "HyPoPy LT 2D")):
                c, e = rebin(hist, 2)
                ax.step(0.5 * (e[1:] + e[:-1]), c / c.sum() / np.diff(e), where="mid", color=COL[v][1], lw=1.1, ls=ls,
                        label=f"{lab}, {LAB[v][:7]}")
        ax.set_xlabel("Pore diameter (nm)"); ax.set_ylabel("Area / volume density (1/nm)")
        ax.set_xlim(0, None); ax.set_ylim(0, None)
        ax.legend(fontsize=6)
        for ax, l in zip(axs, "ABC"):
            P.panel_label(ax, l, x=-0.22, y=1.08)
        P.save(fig, OUT / "final_amsden_pores.pdf")
    with P.style():
        fig, axs = plt.subplots(1, len(finals), figsize=(P.WIDTH["narrow"], P.WIDTH["narrow"] / len(finals)), squeeze=False)
        for ax, (v, pt) in zip(axs[0], finals.items()):
            ex = np.load(OUT / pt["name"] / "cross_sections_examples.npz")
            ax.imshow(ex["z"].T, cmap="gray", origin="lower", interpolation="nearest")
            ax.set_axis_off()
            ax.set_title(f"{LAB[v]}, φ {pt['phi'] * 100:.1f} %", fontsize=8)
            P.scalebar(ax, 100 / C.FIELD_H_NM, "100 nm", color="#d00000")
        P.save(fig, OUT / "final_cross_sections.png")
    return finals


def table(summ, meas, finals):
    rows = {}
    for v, pt in finals.items():
        g, pn, hp = pt["geometry"], pt["pore_network"], pt["hypopy"]
        rows[v] = {"d_nm": pt["d_nm"], "phi": pt["phi"], "L_nm": pt["L_nm"], "mesh_nm": pt["mesh_nm"], "fibrils": pt["fibrils"],
                   "K_ratio": [kr(pt, s) for s in ("20.0", "50.0")], "K_ratio_se": [pt["spt"][s].get("K_ratio_se") for s in ("20.0", "50.0")],
                   "D_uncorr_ratio": [kr(pt, s, "D_uncorr_ratio") for s in ("20.0", "50.0")],
                   "n": [pt["spt"][s].get("n") for s in ("20.0", "50.0")], "n_uncorr": [pt["spt"][s].get("n_uncorr") for s in ("20.0", "50.0")],
                   "xi_nm": pt["xi_nm"], "xi_uncorr_nm": pt["xi_uncorr_nm"], "frap": pt["frap"]["ratio"], "immobile_100": pt["immobile_check"],
                   "lt3d_mean_nm": g["cavity_lt_mean_nm"], "lt3d_median_nm": g["cavity_lt_median_nm"], "lt3d_p90_nm": g["cavity_lt_p90_nm"],
                   "largest_sphere_nm": g["largest_sphere_diameter_nm"], "throat_nm": pt["throat_1nm_nm"],
                   "snow_pore_mean_nm": pn["pore_d_mean_nm"], "snow_pore_median_nm": pn["pore_d_median_nm"],
                   "snow_throat_mean_nm": pn["throat_d_mean_nm"], "snow_n_pores": pn["n_pores"], "snow_coordination": pn["coordination"],
                   "hypopy_lt_nm": hp["lt_mean_nm"], "hypopy_edm_nm": hp["edm_nm"], "hypopy_pore_fraction": hp["pore_fraction"],
                   "phi_star": summ["variants"][v]["phi_star"], "phi_at_xi": summ["variants"][v]["phi_at_xi"], "score": pt["score"]}
    scan = {v: [{k: p[k] for k in ("phi", "mesh_nm", "xi_nm", "score")} | {"K35": kr(p, "20.0"), "K50": kr(p, "50.0"),
                "n35": p["spt"]["20.0"].get("n"), "n50": p["spt"]["50.0"].get("n"), "lt3d": p["geometry"]["cavity_lt_mean_nm"],
                "throat": p["throat_1nm_nm"], "hypopy_lt": p["hypopy"]["lt_mean_nm"][0], "hypopy_edm": p["hypopy"]["edm_nm"][0],
                "frap": p["frap"]["ratio"]}
                for p in sorted([load(n) for n in info["scan"]] + [load(info["star"])], key=lambda p: p["phi"])]
            for v, info in summ["variants"].items()}
    (OUT / "table.json").write_text(json.dumps({"measured": meas, "final": rows, "scan": scan}, indent=1, default=float), encoding="utf-8")
    for v, r in rows.items():
        print(f"d {v} nm, phi {r['phi'] * 100:.2f} %: K/D0 {r['K_ratio'][0]:.3f} / {r['K_ratio'][1]:.3f}, xi {r['xi_nm']:.1f} nm, n {r['n'][0]:.2f} / "
              f"{r['n'][1]:.2f}, FRAP {r['frap']:.3f} | 3D max. sphere mean {r['lt3d_mean_nm']:.1f} nm (median {r['lt3d_median_nm']:.1f}), "
              f"SNOW pores {r['snow_pore_mean_nm']:.1f} nm, throat {r['throat_nm']:.1f} nm | HyPoPy LT {r['hypopy_lt_nm'][0]:.1f} ± "
              f"{r['hypopy_lt_nm'][1]:.1f} nm, EDM {r['hypopy_edm_nm'][0]:.1f} nm")


def main():
    summ = json.loads((OUT / "summary.json").read_text(encoding="utf-8"))
    meas = json.loads((OUT / "measured.json").read_text(encoding="utf-8"))
    scan_figure(summ, meas)
    finals = final_figure(summ, meas)
    table(summ, meas, finals)
    print("done", OUT)


if __name__ == "__main__":
    main()
