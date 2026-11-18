"""
Comparison of a reconstruction of a synthetic image (synthetic.py) with its known truth: depth error of
the matched centre-line points, estimated vs true visible depth, persistence length measured by the same
estimator on the true visible fibril pieces and on the reconstruction.
"""
from __future__ import annotations

import pickle

import numpy as np
from scipy.spatial import cKDTree

from .. import config as C
from . import fibrils as FB
from .report_batch import rod_depth_lines


def compare(out_dir, match_px=2.0):
    tr = pickle.load(open(out_dir / "truth.pkl", "rb"))
    truth = tr["truth"]
    rl, s = rod_depth_lines(out_dir)
    px = s["pixel_nm"]
    tp = np.vstack([t["xy_px"] for t in truth])
    td = np.concatenate([t["depth"] for t in truth])
    tree = cKDTree(tp)
    rec_d, true_d = [], []
    covered = np.zeros(len(tp), bool)
    for v, dep, L in rl:
        dist, j = tree.query(v)
        ok = dist <= match_px
        rec_d.append(dep[ok])
        true_d.append(td[j[ok]])
    rec_d, true_d = np.concatenate(rec_d), np.concatenate(true_d)
    # recall of the truth: fraction of true centre-line points with a reconstructed point within match_px
    rp = np.vstack([v for v, _, _ in rl])
    d2, _ = cKDTree(rp).query(tp)
    recall = float(np.mean(d2 <= match_px))
    recall_by_depth = [float(np.mean(d2[(td >= a) & (td < a + 10)] <= match_px)) if np.any((td >= a) & (td < a + 10)) else np.nan
                       for a in range(0, int(tr["D_vis"]) + 10, 10)]
    err = rec_d - true_d
    slope = float(np.polyfit(true_d, rec_d, 1)[0]) if len(true_d) > 10 else np.nan

    def lp(curves_xyz, dims):
        cs = [FB.resample_3d(c[:, :2], c[:, 2], 1.0) for c in curves_xyz]
        cs = [q for q in cs if q is not None and len(q) >= 30]
        return FB.persistence(cs, dims=dims, n_boot=50) if len(cs) >= 5 else None
    true_curves = [np.column_stack([t["xy_px"] * px, t["depth"]]) for t in truth]
    rec_curves = [np.column_stack([v * px, dep]) for v, dep, _ in rl]
    out = {"n_true_pieces": len(truth), "n_rec_rods": len(rl), "recall": recall, "recall_by_depth_10nm": recall_by_depth,
           "depth_error_median_nm": float(np.median(err)), "depth_error_mad_nm": float(np.median(np.abs(err - np.median(err)))),
           "depth_error_rms_nm": float(np.sqrt(np.mean(err ** 2))), "depth_slope_rec_vs_true": slope,
           "corr": float(np.corrcoef(true_d, rec_d)[0, 1]) if len(true_d) > 10 else np.nan,
           "D_vis_true_nm": tr["D_vis"], "D_vis_rec_nm": s["visible_depth_nm"], "thickness_apparent_nm": s["thickness_nm"],
           "Lp3d_true_pieces": (lp(true_curves, 3) or {}).get("Lp"), "Lp2d_true_pieces": (lp(true_curves, 2) or {}).get("Lp"),
           "Lp3d_rec": (lp(rec_curves, 3) or {}).get("Lp"), "Lp2d_rec": (lp(rec_curves, 2) or {}).get("Lp"),
           "Lp_generator_nm": tr["net"]["Lp_nm"]}
    return out
