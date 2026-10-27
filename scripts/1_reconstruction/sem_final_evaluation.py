"""
Final evaluation of the main pipeline 2D SEM image -> 3D reconstruction -> 3D pore size (consumer: reads the results
of sem_rod_batch.py and sem_rod_pores3d.py only, no refits). One row per reconstructed 20 mg/mL image: depth and
network of the visible layer (network_statistics_20mg.json), 3D pore size of the layer (pores3d.json: local thickness,
largest sphere, porosity) and HyPoPy's 2D local thickness of the same image (reference run, loose / restrictive).
Group mean +- SD over the 20 mg/mL BSE images (T1; as the batch report, the SE images are listed but not pooled).
Figure: volume-weighted 3D pore-size distribution per image and 3D mean vs HyPoPy 2D per image.

Runs from the file; output RECON_BATCH_OUT/final_evaluation (table CSV, JSON, figure PDF).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from hydrosim import config as C  # noqa: E402
from hydrosim import plotting as PL  # noqa: E402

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


def main():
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


if __name__ == "__main__":
    main()
