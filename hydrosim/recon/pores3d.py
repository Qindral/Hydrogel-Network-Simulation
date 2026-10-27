"""
3D pore sizes of a reconstructed SEM slab: local thickness (largest inscribed sphere, Hildebrand &
Rueegsegger 1997, the 3D version of HyPoPy's local thickness) of the space between the fibrils.

Solid: every rod is a tube of the true fibril thickness (RECON_FIBRIL_THICKNESS_NM, decided by user)
around its centre line (x, y from the image, depth from the fit, report_batch.rod_depth_lines).
Grid h nm; F = distance to the nearest centre line - r (Euclidean distance transform of the
voxelised centre lines, error <= h / 2). The slab is not periodic and incomplete: above the top
fibril layer is free space, below the visible depth the fibrils are not seen. The domain faces are
treated as walls (spheres cannot cross them) and only the core is evaluated (depth 0.25-0.75 D_vis,
CORE_MARGIN_NM from the image border), where the detection is most complete and a wall is at least
0.25 D_vis away. Missing fibrils make the pores larger, the walls cut the largest spheres: both
biases are discussed in the report.
"""
from __future__ import annotations

import edt
import numpy as np

from .. import config as C
from ..geometry import lt_radii


def slab_field(rods, width_nm, height_nm, depth_nm, h, radius, z_top_pad=None):
    """F on a grid over x in [0, W], y in [0, H], z in [-pad, D]; walls at the domain faces."""
    pad = radius if z_top_pad is None else z_top_pad
    nx, ny, nz = int(np.ceil(width_nm / h)) + 1, int(np.ceil(height_nm / h)) + 1, int(np.ceil((depth_nm + pad) / h)) + 1
    axis = np.zeros((nx, ny, nz), bool)
    for xyz in rods:
        seg = np.linalg.norm(np.diff(xyz, axis=0), axis=1)
        a = np.concatenate([[0], np.cumsum(seg)])
        t = np.arange(0, a[-1] + 1e-9, 0.4 * h)
        p = np.column_stack([np.interp(t, a, xyz[:, i]) for i in range(3)])
        i = np.round(p[:, 0] / h).astype(int)
        j = np.round(p[:, 1] / h).astype(int)
        k = np.round((p[:, 2] + pad) / h).astype(int)
        ok = (i >= 0) & (i < nx) & (j >= 0) & (j < ny) & (k >= 0) & (k < nz)
        axis[i[ok], j[ok], k[ok]] = True
    F = (edt.edt(~axis, anisotropy=(h, h, h), black_border=False, parallel=16) - radius).astype(np.float32)
    # walls: distance to the domain faces
    gx = np.minimum(np.arange(nx), nx - 1 - np.arange(nx)) * h
    gy = np.minimum(np.arange(ny), ny - 1 - np.arange(ny)) * h
    gz = np.minimum(np.arange(nz), nz - 1 - np.arange(nz)) * h
    wall = np.minimum(np.minimum(gx[:, None, None], gy[None, :, None]), gz[None, None, :]).astype(np.float32)
    np.minimum(F, wall, out=F)
    zc = np.arange(nz) * h - pad
    return F, zc


def local_thickness(F, h):
    """Per-voxel cavity diameter (nm) of the pore space (F > 0), non-periodic, walls as solid."""
    void = F > 0
    lt = np.zeros(F.shape, np.float32)
    for r in lt_radii(float(F.max())):
        core = F >= r
        if not core.any():
            break
        d = edt.edt(~core, anisotropy=(h, h, h), black_border=False, parallel=16)
        lt[(d <= r) & void] = 2.0 * r
    return lt


def analyse(rods, width_nm, height_nm, D_vis, h=None, radius=None, margin=None):
    h = C.RECON_PORES_H_NM if h is None else h
    radius = 0.5 * C.RECON_FIBRIL_THICKNESS_NM if radius is None else radius
    margin = C.RECON_PORES_CORE_MARGIN_NM if margin is None else margin
    F, zc = slab_field(rods, width_nm, height_nm, D_vis, h, radius)
    lt = local_thickness(F, h)
    nx, ny, nz = F.shape
    xs, ys = np.arange(nx) * h, np.arange(ny) * h
    cx = (xs >= margin) & (xs <= width_nm - margin)
    cy = (ys >= margin) & (ys <= height_nm - margin)
    cz = (zc >= 0.25 * D_vis) & (zc <= 0.75 * D_vis)
    sub = np.ix_(cx, cy, cz)
    Fc, ltc = F[sub], lt[sub]
    void = Fc > 0
    v = ltc[void]
    hist, edges = np.histogram(v, bins=np.arange(0, max(v.max(), 1) + 2 * h, 2.0 * h))   # diameters are steps of 2 h
    return {"porosity_core": float(void.mean()), "solid_fraction_core": float(1 - void.mean()),
            "lt_mean_nm": float(v.mean()), "lt_median_nm": float(np.median(v)), "lt_p10_nm": float(np.percentile(v, 10)),
            "lt_p90_nm": float(np.percentile(v, 90)), "largest_sphere_nm": float(2 * Fc.max()),
            "free_distance_mean_nm": float(2 * Fc[void].mean()),
            "hist_edges": edges.tolist(), "hist_volume": (hist / max(hist.sum(), 1)).tolist(),
            "grid": [nx, ny, nz], "h_nm": h}


def rods_3d(img_dir, window_nm=None):
    """Rods of a batch image as (N x 3) arrays in nm (x, y, depth below the top layer), inside a
    central window of window_nm x window_nm (RECON_PORES_WINDOW_NM), shifted to start at 0."""
    from .report_batch import rod_depth_lines
    window_nm = C.RECON_PORES_WINDOW_NM if window_nm is None else window_nm
    rl, s = rod_depth_lines(img_dir)
    px = s["pixel_nm"]
    W, H = s["shape"][1] * px, s["shape"][0] * px
    Lx, Ly = min(W, window_nm), min(H, window_nm)
    x0, y0 = 0.5 * (W - Lx), 0.5 * (H - Ly)
    reach = C.RECON_FIBRIL_THICKNESS_NM
    rods = []
    for v, dep, _ in rl:
        xyz = np.column_stack([v * px - [x0, y0], dep])
        inside = (xyz[:, 0] > -reach) & (xyz[:, 0] < Lx + reach) & (xyz[:, 1] > -reach) & (xyz[:, 1] < Ly + reach)
        if inside.sum() >= 2:
            rods.append(xyz)
    f = C.RECON_FIBRIL_THICKNESS_NM / (s.get("thickness_assumed_nm") or s["thickness_nm"])
    return rods, Lx, Ly, s["visible_depth_nm"] * f, s
