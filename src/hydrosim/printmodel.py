"""
Printable model of a reconstructed SEM image (user, 2026-10-16): a base plate with the binary SEM image engraved, a
margin with raised label and scale bar, and the reconstructed fibres above it, joined to the plate. Every connected
group of fibres that does not reach the plate gets a vertical pillar from its lowest point down into the plate, so no
part floats.

Geometry in mm, z up (plate top at z = 0). The solid is the region F < 0 of a signed distance field on a regular grid
(union = minimum, subtraction = maximum with the negated field); the surface is extracted with marching cubes, which
gives a closed (watertight) mesh.
"""
from __future__ import annotations

import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree


def resample_polyline(p, step):
    """Points along a polyline (N x 3) with spacing <= step, end points kept."""
    p = np.asarray(p, float)
    seg = np.linalg.norm(np.diff(p, axis=0), axis=1)
    s = np.concatenate([[0], np.cumsum(seg)])
    if s[-1] == 0:
        return p[:1]
    t = np.linspace(0, s[-1], max(2, int(np.ceil(s[-1] / step)) + 1))
    return np.column_stack([np.interp(t, s, p[:, k]) for k in range(3)])


class Grid:
    """Regular grid of voxel centres x_i = x0 + i h (mm)."""

    def __init__(self, lo, hi, h):
        self.h = float(h)
        self.lo = np.asarray(lo, float)
        self.shape = tuple(int(np.ceil((b - a) / h)) + 1 for a, b in zip(lo, hi))
        self.axes = [self.lo[k] + h * np.arange(n) for k, n in enumerate(self.shape)]

    def full(self, value):
        return np.full(self.shape, value, dtype=np.float32)


def tubes_sdf(grid, lines, radius, F=None, step=None):
    """Union of tubes of the given radius around the polylines (N x 3, mm) into F (distance to the tube surface, exact up
    to the axis sampling: points every step <= h/4, error <= step^2 / (8 r)). Computed slab by slab over z with a KD tree
    on the axis points, only within radius + 2h of an axis."""
    F = grid.full(np.inf) if F is None else F
    step = grid.h / 4 if step is None else step
    pts = np.vstack([resample_polyline(l, step) for l in lines])
    tree = cKDTree(pts)
    band = radius + 2 * grid.h
    xs, ys, zs = grid.axes
    X, Y = np.meshgrid(xs, ys, indexing="ij")
    XY = np.column_stack([X.ravel(), Y.ravel()])
    zmin, zmax = pts[:, 2].min() - band, pts[:, 2].max() + band
    for k, z in enumerate(zs):
        if z < zmin or z > zmax:
            continue
        sel = np.abs(pts[:, 2] - z) <= band                       # only xy near axis points of this height
        if not sel.any():
            continue
        lo, hi = pts[sel, :2].min(0) - band, pts[sel, :2].max(0) + band
        m = (XY[:, 0] >= lo[0]) & (XY[:, 0] <= hi[0]) & (XY[:, 1] >= lo[1]) & (XY[:, 1] <= hi[1])
        q = np.column_stack([XY[m], np.full(int(m.sum()), z)])
        d, _ = tree.query(q, distance_upper_bound=band, workers=-1)
        d = np.where(np.isfinite(d), d - radius, np.inf).astype(np.float32)
        sl = F[:, :, k].reshape(-1)
        sl[m] = np.minimum(sl[m], d)
        F[:, :, k] = sl.reshape(F.shape[:2])
    return F


def interval_sdf(v, a, b):
    """Signed distance to the interval [a, b] along one coordinate."""
    return np.maximum(a - v, v - b)


def box_sdf(grid, lo, hi):
    """Exact signed distance to an axis-aligned box (float32, broadcast over the axes to save memory)."""
    q = [interval_sdf(ax, a, b).astype(np.float32) for ax, a, b in zip(grid.axes, lo, hi)]
    qx, qy, qz = q[0][:, None, None], q[1][None, :, None], q[2][None, None, :]
    out = np.sqrt(np.maximum(qx, 0) ** 2 + np.maximum(qy, 0) ** 2 + np.maximum(qz, 0) ** 2)
    out += np.minimum(np.maximum(np.maximum(qx, qy), qz), 0)
    return out.astype(np.float32, copy=False)


def mask_sdf_2d(grid, mask, x0, y0, pix):
    """Signed 2D distance (mm) to a binary image mask placed with its pixel (row 0, col 0) centre at (x0, y0 + (rows-1)
    pix), rows going down in -y (the image reads correctly from above). Sampled at the grid xy; returns (nx, ny)."""
    inside = ndi.distance_transform_edt(mask) * pix
    outside = ndi.distance_transform_edt(~mask) * pix
    d = np.where(mask, -inside + 0.5 * pix, outside - 0.5 * pix)
    rows, cols = mask.shape
    xs, ys = grid.axes[0], grid.axes[1]
    ci = (xs - x0) / pix
    ri = (rows - 1) - (ys - y0) / pix
    C_, R_ = np.meshgrid(ci, ri, indexing="ij")
    big = float(pix * max(rows, cols))
    out = ndi.map_coordinates(d, [R_, C_], order=1, mode="constant", cval=big)
    return out.astype(np.float32)


def extrude(grid, d2, z0, z1):
    """3D field of a 2D shape (signed distance d2 over xy) extruded between z0 and z1."""
    zs = grid.axes[2]
    return np.maximum(d2[:, :, None], interval_sdf(zs, z0, z1)[None, None, :]).astype(np.float32)


def cylinder_sdf(grid, xy, r, z0, z1):
    """Vertical cylinder of radius r between z0 and z1."""
    xs, ys, zs = grid.axes
    d2 = np.sqrt((xs[:, None] - xy[0]) ** 2 + (ys[None, :] - xy[1]) ** 2) - r
    return np.maximum(d2[:, :, None], interval_sdf(zs, z0, z1)[None, None, :]).astype(np.float32)


def fibre_groups(lines, radius, plate_z, overlap, step=0.1):
    """Connected groups of tubes: two tubes are joined when their axes come closer than 2 radius - overlap; a group
    stands on the plate when one of its axis points is below plate_z + radius - overlap. Returns (labels per line,
    grounded per group, lowest point (x, y, z) per group)."""
    pts = [resample_polyline(l, step) for l in lines]
    owner = np.concatenate([np.full(len(p), i) for i, p in enumerate(pts)])
    P = np.vstack(pts)
    tree = cKDTree(P)
    pairs = tree.query_pairs(2 * radius - overlap, output_type="ndarray")
    a, b = owner[pairs[:, 0]], owner[pairs[:, 1]]
    keep = a != b
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    n = len(lines)
    A = coo_matrix((np.ones(int(keep.sum())), (a[keep], b[keep])), shape=(n, n))
    ng, lab = connected_components(A, directed=False)
    grounded = np.zeros(ng, bool)
    lowest = np.zeros((ng, 3))
    lowest[:, 2] = np.inf
    for i, p in enumerate(pts):
        g = lab[i]
        j = int(np.argmin(p[:, 2]))
        if p[j, 2] < lowest[g, 2]:
            lowest[g] = p[j]
        if p[j, 2] <= plate_z + radius - overlap:
            grounded[g] = True
    return lab, grounded, lowest


def surface(F, grid):
    """Marching cubes of the solid F < 0, the grid padded with empty space so the mesh is closed. Values in (-eps, eps)
    (eps = 0.001 h) are pushed to -eps (solid) or +eps (empty) first: a grid point exactly on the surface would give
    degenerate, non-manifold pieces, and a level other than 0 would give tiny bubbles around points with F ~ -1e-16.
    Returns (verts mm, faces)."""
    from skimage.measure import marching_cubes
    eps = 1e-3 * grid.h
    G = np.where(np.isfinite(F), F, 10 * grid.h).astype(np.float32)
    G = np.where(G < 0, np.minimum(G, -eps), np.maximum(G, eps)).astype(np.float32)
    pad = np.pad(G, 1, mode="constant", constant_values=10 * grid.h)
    verts, faces, _, _ = marching_cubes(-pad, level=0.0, spacing=(grid.h,) * 3)
    return verts - grid.h + grid.lo, faces


def write_stl(path, verts, faces, title):
    tri = verts[faces].astype(np.float32)
    nrm = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    a2 = np.linalg.norm(nrm, axis=1)
    keep = a2 > 0
    rec = np.zeros(int(keep.sum()), dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("attr", "<u2")])
    rec["n"], rec["v"] = nrm[keep] / a2[keep, None], tri[keep]
    with open(path, "wb") as fh:
        fh.write(title.encode()[:80].ljust(80, b" "))
        fh.write(np.uint32(len(rec)).tobytes())
        fh.write(rec.tobytes())
    return len(rec)


def stamp_cylinder(F, grid, xy, r, z0, z1):
    """Union of a vertical cylinder into F, computed only in its bounding window (same solid as
    np.minimum(F, cylinder_sdf(...)) within the window, F unchanged outside)."""
    xs, ys, zs = grid.axes
    m = r + 2 * grid.h
    i = np.searchsorted(xs, [xy[0] - m, xy[0] + m]); j = np.searchsorted(ys, [xy[1] - m, xy[1] + m])
    k = np.searchsorted(zs, [z0 - 2 * grid.h, z1 + 2 * grid.h])
    d2 = np.sqrt((xs[i[0]:i[1], None] - xy[0]) ** 2 + (ys[None, j[0]:j[1]] - xy[1]) ** 2) - r
    loc = np.maximum(d2[:, :, None], interval_sdf(zs[k[0]:k[1]], z0, z1)[None, None, :]).astype(np.float32)
    sub = F[i[0]:i[1], j[0]:j[1], k[0]:k[1]]
    np.minimum(sub, loc, out=sub)
    return F


def weld(verts, faces, tol=1e-4):
    """Merge vertices closer than tol (mm) and drop triangles that become degenerate (two equal corners). Vertices are
    snapped to a tol lattice and keyed by one int64 (fast unique)."""
    v0 = np.asarray(verts, float)
    k = np.round((v0 - v0.min(0)) / tol).astype(np.int64)
    n = k.max(0) + 1
    if float(n[0]) * n[1] * n[2] < 2 ** 62:
        key = (k[:, 0] * n[1] + k[:, 1]) * n[2] + k[:, 2]
        _, first, inv = np.unique(key, return_index=True, return_inverse=True)
    else:
        _, first, inv = np.unique(k, axis=0, return_index=True, return_inverse=True)
    inv = inv.ravel()
    f = inv[faces]
    ok = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])
    return v0[first], f[ok]


def sink_for_groups(lowest_z, n, floor, radius, overlap, margin=0.2):
    """Downward shift (mm) of the whole network so that the n groups with the lowest points reach the plate: a group
    stands when its lowest axis point is at or below floor + radius - overlap (floor = top of the plate or the floor of
    an engraved groove). Returns 0 when they already stand."""
    z = np.sort(np.asarray(lowest_z, float))
    k = min(n, len(z)) - 1
    return max(0.0, z[k] - (floor + radius - overlap) + margin)


def fill_cavities(F, h):
    """Fill empty regions that are enclosed by the solid (not connected to the grid border): they would become extra
    inner shells of the mesh. Empty space is labelled 6-connected: marching cubes also closes pockets that touch the
    outside only along an edge or a corner, so these are filled as well. Returns the number of filled cavities."""
    import cc3d
    lab = cc3d.connected_components(~(F < 0), connectivity=6)
    border = np.unique(np.concatenate([lab[[0, -1]].ravel(), lab[:, [0, -1]].ravel(), lab[:, :, [0, -1]].ravel()]))
    cav = np.setdiff1d(np.unique(lab), np.concatenate([border, [0]]))
    if len(cav):
        F[np.isin(lab, cav)] = -0.5 * h
    return len(cav)
