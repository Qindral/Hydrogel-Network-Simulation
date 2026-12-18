"""
HyPoPy pore measurement carried over to 3D (user, 2026-12-13: "evtl wäre der Hypopy Algorythmus gut um in 3D die Porengröße als
Häufigkeitsverteilung darzustellen").

HyPoPy (../HyPoPy, read-only) measures pores in 2D images only: Analysis_neu._compute_pore_stats and
hypopy_publication.segmentation.edt_watershed build their peak footprint as np.ones((s, s)), so they cannot be called on a 3D field.
The two steps are re-implemented here for a 3D distance field, keeping HyPoPy's rules and changing only the dimension:

  EDM pore size      HyPoPy: d = correction_factor x mean(wall distance) over all pore pixels, correction_factor 6 = exact for circular
                     pores (mean distance to the rim of a disc of radius R is R/3). The 3D counterpart for spherical pores is 8 (mean
                     distance to the surface of a ball of radius R is R/4); the factor is a parameter (config.HYPOPY_3D_EDM_FACTOR).
                     The 0.5 px edge correction of HyPoPy (hypopy_publication.edge_correction.wall_distance) belongs to the voxel EDT of
                     a binary image; F here is the exact distance to the fibril surface, so no edge correction is applied.
  single pores       HyPoPy: watershed of -EDM from the maxima of the EDM (skimage peak_local_max, square footprint of s pixels,
                     exclude_border=True), s chosen by the knee (kneed, convex, decreasing) of the number of peaks over the candidate
                     sizes 3..9 and 2^2+6..9^2+6 pixels; pore diameter = 2 x maximum EDM in the pore (largest inscribed circle,
                     labels_max_ws). Here: the same with a cubic footprint of s voxels, the largest inscribed sphere per pore.
"""
from __future__ import annotations

import warnings

import numpy as np

CANDIDATES = np.concatenate((np.arange(3, 10), np.arange(2, 10) ** 2 + 6))   # HyPoPy edt_watershed, in pixels (here voxels)


def edm_pore_diameter(F, factor):
    """HyPoPy EDM pore size of the pore space F > 0 (F = exact distance to the solid): factor x mean F; returns (mean, SD) of the
    scaled per-voxel values, as expectation_value / std_value of HyPoPy."""
    v = factor * np.asarray(F)[np.asarray(F) > 0]
    return float(v.mean()), float(v.std())


def _peaks(F, mask, size):
    from skimage.feature import peak_local_max
    return peak_local_max(F, footprint=np.ones((int(size),) * F.ndim, bool), labels=mask.astype(np.uint8), exclude_border=True)


def knee_footprint(F, mask=None, candidates=CANDIDATES):
    """Footprint (voxels) by HyPoPy's knee rule; returns (footprint, peak counts per candidate)."""
    from kneed import KneeLocator
    mask = F > 0 if mask is None else mask
    counts = [len(_peaks(F, mask, s)) for s in candidates]
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", category=RuntimeWarning, module="kneed")
        knee = KneeLocator(candidates, counts, curve="convex", direction="decreasing").elbow
    return int(knee if knee is not None else candidates[-1]), counts


def edt_watershed_pores(F, h, footprint=None):
    """Single pores of the pore space F > 0 on a grid of spacing h (nm): HyPoPy's EDT watershed in 3D.
    Returns {"labels", "footprint", "counts", "pore_d" (2 max F per pore, nm), "pore_vol_d" (diameter of the sphere of equal
    volume, nm), "n_pores"}."""
    from scipy import ndimage as ndi
    from skimage.segmentation import watershed
    F = np.asarray(F, np.float32)
    mask = F > 0
    counts = None
    if footprint is None:
        footprint, counts = knee_footprint(F, mask)
    pk = _peaks(F, mask, footprint)
    markers = np.zeros(F.shape, np.int32)
    markers[tuple(pk.T)] = np.arange(1, len(pk) + 1)
    lab = watershed(-F, markers, mask=mask)
    idx = np.arange(1, len(pk) + 1)
    pore_d = 2 * np.asarray(ndi.maximum(F, lab, idx), float)
    vol = np.bincount(lab.ravel(), minlength=len(pk) + 1)[1:] * h ** 3
    return {"labels": lab, "footprint": int(footprint), "counts": counts, "pore_d": pore_d,
            "pore_vol_d": (6 * vol / np.pi) ** (1 / 3), "n_pores": int(len(pk))}
