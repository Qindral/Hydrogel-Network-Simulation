"""
Geometry-informed thresholds of the two HyPoPy categories (user, 2026-10-12): the
restrictive threshold segments the through pores (no fibril within the visible layer
THRESH_THROUGH_DEPTH_NM becomes pore); the loose threshold segments only the first fibril
layer as solid, the rest is pore (THRESH_FIRST_LAYER_DEPTH_NM). Each threshold is the one
whose HyPoPy mask (threshold + HyPoPy 3x3 cleanup, the mask HyPoPy measures) has the largest
overlap (intersection over union) with the rule mask drawn from the fibril axes.
The axes are the true ones of a synthetic image, or the reconstructed ones (recon/), which
exist for measured and synthetic images alike, so both sides can use the same rule.
"""
from __future__ import annotations

import numpy as np
from scipy.spatial import cKDTree

from . import config as C
from .hypopy_bridge import cleaned_mask, hypopy_metrics


def iou(a, b):
    union = np.count_nonzero(a | b)
    return np.count_nonzero(a & b) / union if union else np.nan


def calibrate_threshold(image, truth, n_coarse=64, n_fine=48):
    """Threshold (dark pores: image <= T) maximising IoU with the truth mask."""
    levels = np.unique(np.quantile(image, np.linspace(0.002, 0.998, n_coarse)).round())
    curve = {float(t): iou(cleaned_mask(image, t), truth) for t in levels}
    keys = np.array(sorted(curve))
    k = int(np.nanargmax([curve[t] for t in keys]))
    lo, hi = keys[max(k - 1, 0)], keys[min(k + 1, len(keys) - 1)]
    for t in np.unique(np.linspace(lo, hi, n_fine).round()):
        if float(t) not in curve:
            curve[float(t)] = iou(cleaned_mask(image, t), truth)
    keys = np.array(sorted(curve))
    vals = np.array([curve[t] for t in keys])
    best = float(keys[int(np.nanargmax(vals))])
    return best, float(np.nanmax(vals)), keys, vals


def rule_mask(lines, shape, pixel_nm, radius_nm, max_depth_nm, spacing_px=0.25):
    """Pore mask of the rule: a pixel (centre at integer x = column, y = row) is pore unless the projected
    axis of a fibril with depth <= max_depth_nm passes within radius_nm. lines: (xy_px (N x 2), depth_nm (N,)).
    Axes are resampled at spacing_px (distance error <= spacing^2 / (8 r))."""
    pts = []
    for xy, dep in lines:
        xy, dep = np.asarray(xy, float), np.asarray(dep, float)
        if len(xy) < 2:
            continue
        a = np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(xy, axis=0).T))])
        t = np.linspace(0.0, a[-1], max(int(np.ceil(a[-1] / spacing_px)), 1) + 1)
        q = np.column_stack([np.interp(t, a, xy[:, 0]), np.interp(t, a, xy[:, 1])])
        pts.append(q[np.interp(t, a, dep) <= max_depth_nm])
    pore = np.ones(shape, bool)
    pts = np.vstack(pts) if pts else np.zeros((0, 2))
    if len(pts) == 0:
        return pore
    r_px = radius_nm / pixel_nm
    yy, xx = np.mgrid[0:shape[0], 0:shape[1]]
    d, _ = cKDTree(pts).query(np.column_stack([xx.ravel(), yy.ravel()]), distance_upper_bound=r_px, workers=-1)
    pore.ravel()[d <= r_px] = False
    return pore


def hypopy_by_rule(image, lines, pixel_nm, radius_nm=None, through_nm=None, first_nm=None, shapes=True):
    """HyPoPy measures with both thresholds from the user's rule; also the rule masks' own pore fraction."""
    radius_nm = 0.5 * C.RECON_FIBRIL_THICKNESS_NM if radius_nm is None else radius_nm
    through_nm = C.THRESH_THROUGH_DEPTH_NM if through_nm is None else through_nm
    first_nm = C.THRESH_FIRST_LAYER_DEPTH_NM if first_nm is None else first_nm
    through = rule_mask(lines, image.shape, pixel_nm, radius_nm, through_nm)
    first = rule_mask(lines, image.shape, pixel_nm, radius_nm, first_nm)
    low, iou_low, _, _ = calibrate_threshold(image, first)
    high, iou_high, _, _ = calibrate_threshold(image, through)
    out = hypopy_metrics(image, low, high, pixel_nm / 1000.0, shapes=shapes)
    out.update({"iou_lose": iou_low, "iou_restriktiv": iou_high, "rule_pore_fraction_lose": float(first.mean()),
                "rule_pore_fraction_restriktiv": float(through.mean())})
    return out


def reconstructed_rule_depths(summary):
    """Rule depths for reconstructed axes (user, 2026-10-13: the reconstructed depth scale is tied to the image
    model): restrictive = every visible fibril (inf), loose = top 1 / THRESH_LAYERS of the reconstructed visible
    depth (depths in the scale of the user's fibril thickness, as recon/report_batch.rod_depth_lines)."""
    f = C.RECON_FIBRIL_THICKNESS_NM / (summary.get("thickness_assumed_nm") or summary["thickness_nm"])
    return np.inf, summary["visible_depth_nm"] * f / C.THRESH_LAYERS


def hypopy_by_user_rule(image, lines, pixel_nm, D_vis_nm, shapes=False):
    """HyPoPy with the rule derived from the user's own thresholds (config THRESH_STRICT_RADIUS_NM,
    THRESH_LOOSE_RADIUS_NM, THRESH_LOOSE_DEPTH_FRACTION): restrictive = no visible fibril incl. blur halo,
    loose = fibrils in the top fraction of the visible depth D_vis_nm are solid."""
    through = rule_mask(lines, image.shape, pixel_nm, C.THRESH_STRICT_RADIUS_NM, np.inf)
    first = rule_mask(lines, image.shape, pixel_nm, C.THRESH_LOOSE_RADIUS_NM, C.THRESH_LOOSE_DEPTH_FRACTION * D_vis_nm)
    low, iou_low, _, _ = calibrate_threshold(image, first)
    high, iou_high, _, _ = calibrate_threshold(image, through)
    out = hypopy_metrics(image, low, high, pixel_nm / 1000.0, shapes=shapes)
    out.update({"iou_lose": iou_low, "iou_restriktiv": iou_high, "rule_pore_fraction_lose": float(first.mean()),
                "rule_pore_fraction_restriktiv": float(through.mean())})
    return out
