"""
Pore geometry of the 3D network from the exact distance field F (field.py).

  accessible fraction f(a)    share of the total volume where the centre of a sphere of
                              radius a fits: P(F > a)
  cavity size (3D local thickness, Hildebrand & Rueegsegger 1997): for every pore node the
                              diameter of the largest empty sphere that contains it; the
                              volume-weighted distribution, mean and median. Same algorithm
                              as HyPoPy local_thickness.py, in 3D and periodic, with exact
                              F instead of a voxel EDT for the sphere centres.
  throat size                 largest sphere diameter 2 a* for which {F > a*} spans the block
                              from face to face (6-connected grid nodes), per axis; above it a
                              particle cannot cross the block (no long-range diffusion).
  spanning fraction           share of the accessible volume that belongs to a spanning cluster
                              (the rest are closed pockets that trap a particle).
  mesh size                   xi = L_V^(-1/2) with the fibril length density L_V.
"""
from __future__ import annotations

import cc3d
import edt
import numpy as np


def lt_radii(r_max, fine_step=0.5, fine_max=16.0, growth=1.04):
    """Radius samples as in HyPoPy local_thickness.radii (nm instead of px)."""
    fine = np.arange(fine_step, min(r_max, fine_max) + 1e-9, fine_step)
    coarse = (np.geomspace(fine_max, r_max, max(2, int(np.ceil(np.log(r_max / fine_max) / np.log(growth))) + 1))
              if r_max > fine_max else np.array([]))
    return np.unique(np.concatenate([fine, coarse, [r_max]]))


def _dist_to_set_periodic(core, h, pad, threads):
    p = np.pad(core, pad, mode="wrap")
    d = edt.edt(~p, anisotropy=(h, h, h), black_border=False, parallel=threads)
    return d[pad:-pad, pad:-pad, pad:-pad]


def local_thickness_3d(F, h, threads=16):
    """Per-node cavity diameter (nm) of the pore space, 0 in the solid."""
    void = F > 0
    lt = np.zeros(F.shape, dtype=np.float32)
    for r in lt_radii(float(F.max())):
        core = F >= r
        if not core.any():
            break
        pad = int(np.ceil(r / h)) + 2
        covered = (_dist_to_set_periodic(core, h, pad, threads) <= r) & void
        lt[covered] = 2.0 * r
    return lt


def spanning(mask):
    """Does a 6-connected cluster touch both opposite faces, per axis (x, y, z)?"""
    lab = cc3d.connected_components(mask, connectivity=6)
    out = []
    for ax in range(3):
        a, b = np.unique(np.take(lab, 0, axis=ax)), np.unique(np.take(lab, -1, axis=ax))
        out.append(np.intersect1d(a[a > 0], b[b > 0]).size > 0)
    return out, lab


def spanning_fraction(F, a):
    """Share of the accessible nodes (F > a) in clusters that span the block in any axis."""
    mask = F > a
    n = np.count_nonzero(mask)
    if n == 0:
        return 0.0
    _, lab = spanning(mask)
    keep = set()
    for ax in range(3):
        a0, a1 = np.unique(np.take(lab, 0, axis=ax)), np.unique(np.take(lab, -1, axis=ax))
        keep |= set(np.intersect1d(a0[a0 > 0], a1[a1 > 0]).tolist())
    if not keep:
        return 0.0
    counts = np.bincount(lab.ravel())
    return float(counts[list(keep)].sum() / n)


def throat_radius(F, tol=0.05):
    """Largest a (nm) with a spanning cluster of {F > a}, per axis, by bisection."""
    out = []
    for ax in range(3):
        lo, hi = 0.0, float(F.max())
        if not spanning(F > lo)[0][ax]:
            out.append(np.nan)
            continue
        while hi - lo > tol:
            mid = 0.5 * (lo + hi)
            if spanning(F > mid)[0][ax]:
                lo = mid
            else:
                hi = mid
        out.append(lo)
    return np.asarray(out)


def summary(F, h, length_density_nm2, particle_diameters_nm):
    void = F > 0
    lt = local_thickness_3d(F, h)
    v = lt[void]
    throat = throat_radius(F)
    out = {"phi_grid": float(1.0 - void.mean()),
           "mesh_size_nm": float(length_density_nm2 ** -0.5),
           "cavity_lt_mean_nm": float(v.mean()), "cavity_lt_median_nm": float(np.median(v)),
           "cavity_lt_p90_nm": float(np.percentile(v, 90)),
           "largest_sphere_diameter_nm": float(2 * F.max()),
           "mean_free_sphere_diameter_nm": float(2 * F[void].mean()),
           "throat_diameter_x_nm": 2 * throat[0], "throat_diameter_y_nm": 2 * throat[1],
           "throat_diameter_z_nm": 2 * throat[2], "throat_diameter_mean_nm": float(2 * np.nanmean(throat))}
    access = []
    for d in particle_diameters_nm:
        a = 0.5 * d
        access.append({"diameter_nm": d, "accessible_fraction": float(np.mean(F > a)),
                       "spanning_share_of_accessible": spanning_fraction(F, a)})
    return out, lt, access


def pore_network(F, h, sigma=0.4, r_max=4, exclude_border=True):
    """Pore network of the pore space F > 0 (F = distance to the solid, nm), after the SNOW principle (Gostick 2017),
    re-implemented here (porespy is not installed):
      1. peaks of the (slightly smoothed, sigma voxels) distance map, maximum within a ball of r_max voxels (SNOW
         defaults sigma 0.4, r_max 4); a peak inside the inscribed sphere of a larger peak is dropped (one peak per pore);
      2. watershed of the exact -F from these peaks within the pore space = the pores;
      3. pore diameter = 2 max F in the pore; throat between two touching pores = 2 max over their common boundary of the
         smaller F of the two face-neighbouring voxels (largest sphere that passes from one pore into the other).
    exclude_border: pores touching the grid border (and their throats) are left out (cut by the box, not closed).
    Returns {"pore_d", "throat_d", "pairs", "n_pores", "n_throats", "coordination"} (lengths in nm)."""
    from scipy import ndimage as ndi
    from scipy.spatial import cKDTree
    from skimage.feature import peak_local_max
    from skimage.segmentation import watershed
    pore = F > 0
    Fs = ndi.gaussian_filter(np.where(pore, F, 0).astype(np.float32), sigma) if sigma else F
    zz, yy, xx = np.mgrid[-r_max:r_max + 1, -r_max:r_max + 1, -r_max:r_max + 1]
    ball = (zz ** 2 + yy ** 2 + xx ** 2) <= r_max ** 2
    pk = peak_local_max(Fs, footprint=ball, threshold_abs=h, exclude_border=False, labels=pore.astype(np.uint8))
    val = F[tuple(pk.T)]
    order = np.argsort(-val)
    pk, val = pk[order], val[order]
    tree = cKDTree(pk * h)
    keep = np.ones(len(pk), bool)
    for i in range(len(pk)):
        if keep[i]:
            for j in tree.query_ball_point(pk[i] * h, val[i]):
                if j > i:
                    keep[j] = False
    pk = pk[keep]
    markers = np.zeros(F.shape, np.int32)
    markers[tuple(pk.T)] = np.arange(1, len(pk) + 1)
    lab = watershed(-F, markers, mask=pore)                        # exact field: boundaries at the necks (smoothing only for the peaks)
    n = len(pk)
    idx = np.arange(1, n + 1)
    pore_d = 2 * np.asarray(ndi.maximum(F, lab, idx))
    border = np.zeros(n + 1, bool)
    for ax in range(3):
        for sl in (0, -1):
            border[np.unique(np.take(lab, sl, axis=ax))] = True
    a_all, b_all, v_all = [], [], []
    for ax in range(3):
        A = np.take(lab, np.arange(lab.shape[ax] - 1), axis=ax)
        B = np.take(lab, np.arange(1, lab.shape[ax]), axis=ax)
        FA = np.take(F, np.arange(lab.shape[ax] - 1), axis=ax)
        FB = np.take(F, np.arange(1, lab.shape[ax]), axis=ax)
        m = (A != B) & (A > 0) & (B > 0)
        a_all.append(np.minimum(A[m], B[m])); b_all.append(np.maximum(A[m], B[m])); v_all.append(np.minimum(FA[m], FB[m]))
    a, b, v = np.concatenate(a_all), np.concatenate(b_all), np.concatenate(v_all)
    key = a.astype(np.int64) * (n + 1) + b
    o = np.lexsort((v, key))
    key, v = key[o], v[o]
    last = np.r_[key[1:] != key[:-1], True]
    pairs = np.column_stack([key[last] // (n + 1), key[last] % (n + 1)])
    throat_d = 2 * v[last]
    good_p = ~border[1:] if exclude_border else np.ones(n, bool)
    good_t = ~(border[pairs[:, 0]] | border[pairs[:, 1]]) if exclude_border else np.ones(len(pairs), bool)
    coord = np.bincount(pairs[good_t].ravel(), minlength=n + 1)[1:][good_p]
    return {"pore_d": pore_d[good_p], "throat_d": throat_d[good_t], "pairs": pairs[good_t], "n_pores": int(good_p.sum()),
            "n_throats": int(good_t.sum()), "coordination": float(coord.mean()) if len(coord) else float("nan"),
            "labels": lab}
