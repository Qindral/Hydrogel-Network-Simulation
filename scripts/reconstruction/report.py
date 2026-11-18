"""Reconstruction reports with separate scientific profiles.

final: aggregate cached reconstruction/pore statistics and export CSV/JSON/PDF.
joint: recompute the original pooled crossing-based depth-scale fits and export JSON.
Input roots, numerical defaults, units and scientific methods remain profile-specific.
"""

# Workflow: Cached reconstruction statistics and parameter comparisons.
# Run from file: scripts/reconstruction/report.py --mode final|joint.
# Model parameters and result/cache locations remain in hydrosim.config.
from __future__ import annotations

import argparse
import pickle
import warnings

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from hydrosim import config as C  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")

OUT = C.RECON_BATCH_OUT / "final_evaluation"
NETWORK_KEYS = ["D_vis_nm", "phi_core", "mesh_core_nm", "segment_length_median_nm", "fibril_length_median_nm", "Lp3d_nm",
                "node_degree_mean", "ends_connected_fraction", "contacts_per_um_fibre"]
PORE_KEYS = ["lt_mean_nm", "lt_median_nm", "lt_p10_nm", "lt_p90_nm", "largest_sphere_nm", "porosity_core"]
HYPOPY_KEYS = ["lt_mean_lose_nm", "lt_mean_restriktiv_nm", "pore_fraction_lose", "pore_fraction_restriktiv"]


def load():
    net = json.loads((C.RECON_BATCH_OUT / "network_statistics_20mg.json").read_text(encoding="utf-8"))
    pores = json.loads((C.RECON_BATCH_OUT / "pores3d.json").read_text(encoding="utf-8"))
    rows = []
    for n in sorted(set(net) & set(pores)):
        p, hp = pores[n], pores[n]["hypopy"] or {}
        r = {"image": n, "signal": p["signal"], "pixel_nm": p["pixel_nm"]}
        r.update({k: net[n][k] for k in NETWORK_KEYS})
        r.update({f"pore3d_{k}": p[k] for k in PORE_KEYS})
        r.update({f"hypopy_{k}": hp.get(k, np.nan) for k in HYPOPY_KEYS})
        rows.append(r)
    missing = sorted(set(net) ^ set(pores))
    if missing:
        print(f"⚠️ only in one of network_statistics / pores3d, left out: {missing}", flush=True)
    return pd.DataFrame(rows), pores


def figure(t, pores):
    from hydrosim import plotting as PL
    import matplotlib.pyplot as plt
    with PL.style():
        fig, axs = plt.subplots(1, 2, figsize=(PL.WIDTH["full"], PL.WIDTH["full"] / 2.4))
        for n in t["image"]:
            p = pores[n]
            e, h = np.asarray(p["hist_edges"]), np.asarray(p["hist_volume"])
            bse = p["signal"] == "BSE"
            axs[0].plot(0.5 * (e[1:] + e[:-1]), h / np.diff(e), color=PL.CAT_A[0] if bse else "grey",
                        lw=1.0 if bse else 0.7, alpha=0.9 if bse else 0.5)
        axs[0].set_xlabel("3D pore diameter (local thickness, nm)")
        axs[0].set_ylabel("pore volume density (nm$^{-1}$)")
        x = np.arange(len(t))
        axs[1].plot(x, t["pore3d_lt_mean_nm"], "o", color=PL.CAT_A[0], ms=4, label="3D, reconstructed layer")
        axs[1].plot(x, t["hypopy_lt_mean_lose_nm"], "s", color=PL.LOOSE_CONTOUR, mec="black", mew=0.4, ms=4,
                    label="HyPoPy 2D, loose")
        axs[1].plot(x, t["hypopy_lt_mean_restriktiv_nm"], "D", color=PL.STRICT_CONTOUR, mec="black", mew=0.4, ms=3.5,
                    label="HyPoPy 2D, restrictive")
        axs[1].set_xticks(x, [f"{n.replace('20mg_', '')} ({s})" for n, s in zip(t["image"], t["signal"])],
                          rotation=60, ha="right", fontsize=6)
        axs[1].set_ylabel("mean pore size (nm)")
        axs[1].set_ylim(0, 1.5 * np.nanmax(t[["pore3d_lt_mean_nm", "hypopy_lt_mean_lose_nm"]].to_numpy()))
        axs[1].legend(frameon=False, fontsize=7, loc="upper left", bbox_to_anchor=(0.08, 1.0))
        PL.panel_label(axs[0], "a")
        PL.panel_label(axs[1], "b")
        fig.tight_layout()
        PL.save(fig, OUT / "final_evaluation.pdf")


def run_final():
    t, pores = load()
    bse = t[t["signal"] == "BSE"]
    num = [c for c in t.columns if c not in ("image", "signal")]
    group = {"images": bse["image"].tolist(), "mean": bse[num].mean().to_dict(), "sd": bse[num].std(ddof=1).to_dict()}
    OUT.mkdir(parents=True, exist_ok=True)
    t.to_csv(OUT / "final_evaluation_per_image.csv", sep=";", index=False)
    (OUT / "final_evaluation.json").write_text(json.dumps({"per_image": t.to_dict("records"), "20mg_bse": group},
                                                          indent=1, default=float), encoding="utf-8")
    figure(t, pores)
    m, s = group["mean"], group["sd"]
    print(f"✅ {len(t)} images, {len(bse)} BSE pooled; output {OUT}", flush=True)
    for k, label in [("D_vis_nm", "visible depth (nm)"), ("phi_core", "fibre volume fraction, core"),
                     ("mesh_core_nm", "mesh size, core (nm)"), ("Lp3d_nm", "persistence length 3D (nm)"),
                     ("pore3d_lt_mean_nm", "3D pore size, mean (nm)"), ("pore3d_lt_p90_nm", "3D pore size, p90 (nm)"),
                     ("hypopy_lt_mean_lose_nm", "HyPoPy 2D loose (nm)"), ("hypopy_lt_mean_restriktiv_nm", "HyPoPy 2D restrictive (nm)")]:
        print(f"   {label:32s} {m[k]:8.3g} ± {s[k]:.2g}", flush=True)


def crossings(res, pk):
    """Depth differences (fit units) at the X crossings of the joint depths of one crop."""
    from hydrosim.recon import data, pipeline, scale as SC
    pipeline.set_pixel_size(res["pixel_nm"])
    y0, y1, x0, x1 = res["crop"]
    shape = (y1 - y0, x1 - x0)
    rods = [data.build_rod(0, i, xy, shape, C.RECON_PIXEL_NM, window_nm=C.RECON_FULL_ENTRY_NM) for i, xy in enumerate(pk["lines_px"])]
    xs = SC.x_crossings(rods, pk["knots_joint"])
    return np.array([abs(x["z"][0] - x["z"][1]) for x in xs])


def run_joint():
    sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
    warnings.filterwarnings("ignore")
    from hydrosim.recon import model as M, scale as SC
    D_fit = M.scale(C.RECON_FULL_LAW)
    sd = np.sqrt(2) * C.RECON_FULL_SYS_SD_NM
    rows, deltas = [], {}
    for bse, se in C.RECON_JOINT_PAIRS + C.RECON_JOINT_PAIRS_SWAPPED:
        d = C.RECON_JOINT_OUT / f"{bse}__{se}_crop"
        if not (d / "joint_summary.json").exists():
            continue
        res = json.loads((d / "joint_summary.json").read_text(encoding="utf-8"))
        pk = pickle.load(open(d / "joint_result.pkl", "rb"))
        dl = crossings(res, pk)
        deltas[bse] = dl
        mag = f"{res['pixel_nm']:.2f} nm"                         # group = pixel size (the kx in the names does not
                                                                   # match it: 0.77 nm in 350kx and 80kx images)
        rows.append({"pair": [bse, se], "swapped": bool(res.get("swapped", False)), "q_bse_factor": res.get("q_bse_factor", 1.0),
                     "magnification": mag, "pixel_nm": res["pixel_nm"], "n_rods": res["n_rods"],
                     "q": res["q_se_over_bse"], "q_bse_depths": res["q_with_bse_depths"],
                     "ncc_se_bse_depths": res["fit_bse_only_depths"]["ncc_se"], "ncc_se_joint": res["fit_joint"]["ncc_se"],
                     "ncc_bse_joint": res["fit_joint"]["ncc_bse"], "chi2_se_bse_depths": res["fit_bse_only_depths"]["chi2_bin_se"],
                     "chi2_se_joint": res["fit_joint"]["chi2_bin_se"], "F_drop": 1 - res["fit_joint"]["F"] / res["fit_bse_only_depths"]["F"],
                     "depth_corr": res["depth_change_fit_units"]["corr"], "depth_change_median": res["depth_change_fit_units"]["median_abs"],
                     "scale_own": res["scale_joint"], "z_top": pk["scale_joint"]["z_top"], "n_crossings": int(len(dl)),
                     "minutes": res["minutes"]})
        print(f"{bse}: q {res['q_se_over_bse']:.3f}, {len(dl)} crossings, own c {res['scale_joint']['c']:.2f} "
              f"{np.round(res['scale_joint']['ci95'], 2).tolist()}", flush=True)

    def pooled(keys):
        dl = np.concatenate([deltas[k] for k in keys])
        f = SC.fit(dl, np.full(len(dl), sd), C.RECON_FIBRIL_THICKNESS_NM)
        return {"c": f["c"], "ci95": f["ci95"], "n_crossings": int(len(dl)), "images": list(keys)}
    pools = {"all": pooled(list(deltas))}
    for mag in sorted({r["magnification"] for r in rows}):
        keys = [r["pair"][0] for r in rows if r["magnification"] == mag]
        pools[mag] = pooled(keys)
    for r in rows:
        p = pools[r["magnification"]]
        top = r["q_bse_factor"] * D_fit - r["z_top"]               # BSE signal (swapped pairs: knot frame of the SE image)
        r["D_vis_pooled_mag_nm"] = top * p["c"]
        r["D_vis_pooled_mag_ci95"] = [top * v for v in p["ci95"]]
        r["D_vis_pooled_all_nm"] = top * pools["all"]["c"]
    full = json.loads((C.RECON_JOINT_OUT / "20mg_50nm_500kx_013__20mg_50nm_500kx_014" / "joint_summary.json").read_text(encoding="utf-8"))
    out = {"pairs": rows, "pooled_scale": pools, "D_fit": D_fit, "crop": C.RECON_JOINT_CROP,
           "reference_whole_image_013": {"q": full["q_se_over_bse"], "scale": full["scale_joint"], "n_rods": full["n_rods"]}}
    (C.RECON_JOINT_OUT / "summary_pairs.json").write_text(json.dumps(out, indent=1, default=float), encoding="utf-8")
    for k, p in pools.items():
        print(f"pooled {k}: c {p['c']:.2f} {np.round(p['ci95'], 2).tolist()} from {p['n_crossings']} crossings", flush=True)
    for r in rows:
        print(f"{r['pair'][0]}: D_vis {r['D_vis_pooled_mag_nm']:.0f} nm {np.round(r['D_vis_pooled_mag_ci95']).tolist()} (pooled per "
              f"magnification), {r['D_vis_pooled_all_nm']:.0f} nm (all)", flush=True)


def main(argv=None):
    """Choose final cache-based evaluation or a new pooled joint-depth scale fit."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("final", "joint"), default="final")
    args = parser.parse_args(argv)
    return {"final": run_final, "joint": run_joint}[args.mode]()


if __name__ == "__main__":
    main()
