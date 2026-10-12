"""
Exact distance-to-surface field of a periodic network on a regular grid (GPU, numba CUDA).

F(x) = min over capsules (|x - segment| - r)  ( < 0 inside the solid, > 0 in the pore space,
equal to the radius of the largest empty sphere centred at x).
Every capsule writes F into all grid nodes within its bounding box enlarged by r_cut
(atomic minimum), so F is exact up to r_cut and capped at r_cut beyond. The caller asks for
r_cut above every distance it needs; field_with_full_range() doubles r_cut until no node is
capped, so the full field is exact (no extrapolation, no fallback value).
Grid nodes sit at x = i h, i = 0 .. n - 1, periodic with n h = L.
"""
from __future__ import annotations

import math

import numpy as np
from numba import cuda

from .network import Network, resample, wrap

CAPSULE_STEP_NM = 1.0     # PROPOSED, capsule length; tested: max |F - brute force| = 0.037 nm (4 nm gave 0.36 nm at tight bridges)


@cuda.jit
def _splat(ax, ay, az, bx, by, bz, rad, nx, ny, nz, h, r_cut, field, first):
    c = first + cuda.blockIdx.x
    if c >= ax.size:
        return
    x0, y0, z0 = ax[c], ay[c], az[c]
    ux, uy, uz = bx[c] - x0, by[c] - y0, bz[c] - z0
    ll = ux * ux + uy * uy + uz * uz
    reach = rad[c] + r_cut
    lo_x = int(math.floor((min(x0, bx[c]) - reach) / h))
    lo_y = int(math.floor((min(y0, by[c]) - reach) / h))
    lo_z = int(math.floor((min(z0, bz[c]) - reach) / h))
    sx = int(math.ceil((max(x0, bx[c]) + reach) / h)) - lo_x + 1
    sy = int(math.ceil((max(y0, by[c]) + reach) / h)) - lo_y + 1
    sz = int(math.ceil((max(z0, bz[c]) + reach) / h)) - lo_z + 1
    total = sx * sy * sz
    for idx in range(cuda.threadIdx.x, total, cuda.blockDim.x):
        k = idx % sz
        j = (idx // sz) % sy
        i = idx // (sz * sy)
        gx, gy, gz = (lo_x + i) * h, (lo_y + j) * h, (lo_z + k) * h
        wx, wy, wz = gx - x0, gy - y0, gz - z0
        t = 0.0
        if ll > 0.0:
            t = (wx * ux + wy * uy + wz * uz) / ll
            t = min(max(t, 0.0), 1.0)
        dx, dy, dz = wx - t * ux, wy - t * uy, wz - t * uz
        val = math.sqrt(dx * dx + dy * dy + dz * dz) - rad[c]
        if val < r_cut:
            ii = (lo_x + i) % nx
            jj = (lo_y + j) % ny
            kk = (lo_z + k) % nz
            if val < field[ii, jj, kk]:
                cuda.atomic.min(field, (ii, jj, kk), val)


def capsules(net: Network, step=None):
    step = CAPSULE_STEP_NM if step is None else step
    a, b, r = [], [], []
    for line, rad in zip(net.lines, net.radii):
        pts = resample(line, step) if len(line) > 2 else line
        a.append(pts[:-1]); b.append(pts[1:]); r.append(np.full(len(pts) - 1, rad))
    a, b = np.vstack(a), np.vstack(b)
    shift = a - wrap(a, net.box)
    return (a - shift).astype(np.float32), (b - shift).astype(np.float32), np.concatenate(r).astype(np.float32)


def distance_field(net: Network, h: float, r_cut: float, batch=4096):
    """Exact F on the grid up to r_cut (capped at r_cut). Returns float32 array on the host."""
    box = net.box
    n = np.round(box / h).astype(int)
    if not np.allclose(n * h, box):
        raise ValueError(f"box {box} is not a multiple of the grid spacing {h}")
    a, b, r = capsules(net)
    dev = [cuda.to_device(np.ascontiguousarray(v)) for v in (a[:, 0], a[:, 1], a[:, 2], b[:, 0], b[:, 1], b[:, 2], r)]
    field = cuda.to_device(np.full(tuple(n), r_cut, dtype=np.float32))
    for first in range(0, len(r), batch):
        _splat[min(batch, len(r) - first), 256](*dev, n[0], n[1], n[2], np.float32(h), np.float32(r_cut),
                                                 field, first)
        cuda.synchronize()
    return field.copy_to_host()


def field_with_full_range(net: Network, h: float, r_cut: float, max_r_cut: float):
    """Double r_cut until no node is capped (F exact everywhere). For small blocks only;
    large blocks use full_field()."""
    while True:
        f = distance_field(net, h, r_cut)
        if f.max() < r_cut:
            return f, r_cut
        if r_cut >= max_r_cut:
            raise RuntimeError(f"distance field still capped at r_cut = {r_cut} nm; raise max_r_cut")
        r_cut = min(2.0 * r_cut, max_r_cut)


FAR_SPHERE_SPACING_NM = 1.0   # PROPOSED, far field: union of spheres on the capsule polyline (tested: 2 nm gave 0.20 nm max error)
FAR_K = 32                    # PROPOSED, nearest sphere centres compared per far node


def full_field(net: Network, h: float, r_near: float = 16.0, chunk=2_000_000):
    """F everywhere: exact capsule field on the GPU where F < r_near, and for the remaining
    (far) nodes the distance to the sphere union, min over the FAR_K nearest centres of
    (|x - c| - r_c) (cKDTree, all cores; k is raised until no farther centre can be closer). Far values are exact within the ripple
    (0.08 nm) and lie where no wall is closer than r_near."""
    F = distance_field(net, h, r_near)
    far = np.flatnonzero(F.ravel() >= r_near)
    if far.size == 0:
        return F
    from scipy.spatial import cKDTree
    centres, rad = net.spheres(FAR_SPHERE_SPACING_NM)
    tree = cKDTree(centres, boxsize=net.box)
    n = np.asarray(F.shape)
    out = F.ravel()
    for s in range(0, far.size, chunk):
        idx = far[s:s + chunk]
        i, j, k = np.unravel_index(idx, tuple(n))
        x = np.column_stack([i, j, k]) * h
        k = FAR_K
        best = np.full(len(idx), np.inf)
        todo = np.arange(len(idx))
        while todo.size:
            d, jj = tree.query(x[todo], k=k, workers=-1)
            best[todo] = np.min(d - rad[np.minimum(jj, len(rad) - 1)], axis=1)
            # a centre beyond the k-th can only win if d_k - r_max < best: query those again
            todo = todo[d[:, -1] - rad.max() < best[todo]]
            k *= 4
        out[idx] = best
    if np.any(out[far] < r_near - 0.1):
        raise RuntimeError("far-field value below the near-field limit; inconsistent field")
    return out.reshape(F.shape)
