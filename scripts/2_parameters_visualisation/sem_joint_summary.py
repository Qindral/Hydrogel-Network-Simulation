"""
Summary of the joint BSE + SE fits of all pairs on the crop (sem_joint_bse_se.py). A crop has few X crossings, so the
depth scale c of a single crop is poorly determined; here c is also fitted to the pooled crossings (all pairs, and per
pixel size, PROPOSED), each image keeping its own top depth z_top: D_vis = (D_fit - z_top) c of the BSE signal ((q_fit D_fit - z_top) c for the
swapped pairs, whose knots are in the frame of the SE image). Reference: the whole-image fit of
013/014 (170 crossings). Output RECON_JOINT_OUT/summary_pairs.json. Runs from the file; only reads the fit results.
"""
from __future__ import annotations

import json
import pickle
import sys
import warnings
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from hydrosim import config as C  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
warnings.filterwarnings("ignore")


def crossings(res, pk):
    """Depth differences (fit units) at the X crossings of the joint depths of one crop."""
    from hydrosim.recon import data, pipeline, scale as SC
    pipeline.set_pixel_size(res["pixel_nm"])
    y0, y1, x0, x1 = res["crop"]
    shape = (y1 - y0, x1 - x0)
    rods = [data.build_rod(0, i, xy, shape, C.RECON_PIXEL_NM, window_nm=C.RECON_FULL_ENTRY_NM) for i, xy in enumerate(pk["lines_px"])]
    xs = SC.x_crossings(rods, pk["knots_joint"])
    return np.array([abs(x["z"][0] - x["z"][1]) for x in xs])


def main():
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


if __name__ == "__main__":
    main()
