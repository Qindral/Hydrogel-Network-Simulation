"""
Fibrils as closed tubes for final renders (user decision, 2026-12-14: "immer die Fibrillen in einem geschlossenen Rohr rendern und nicht
aneinander gesetzten Kugeln. Für finale PNG und PDF-Bilder").

  mesh        every centre line becomes ONE closed triangle mesh: rings of `sides` vertices around the line at every centre-line point,
              oriented by rotation-minimising frames (double reflection, Wang et al. 2008, no twist), closed by hemispherical caps;
              vertex normals are the exact radial directions of the tube (tube_mesh, also used by scripts/netzwerke/blender_export.py);
  smoothing   smooth_line: Gaussian along the arc length (display only), resampled at a fixed step;
  rasterizer  orthographic, rays along +w of a camera frame: every triangle facing the rays (outward vertex normals) is tested at the
              pixel centres of its bounding box (edge functions, barycentric coordinates), the nearest depth per pixel is kept
              (scatter amin) and, in a second pass, the triangle that gave it; position and normal of the hit are interpolated
              barycentrically (Phong normals: a smooth tube, no facets, no beads);
  shadow map  the same rasterizer from a light direction; lit() gives the fraction of light reaching world points (percentage-closer
              filtering over pcf x pcf texels).

Known-answer test: tests/test_validation.py::test_tube_render_known_answer.
"""
import numpy as np
import torch
from scipy.ndimage import gaussian_filter1d

DEV = "cuda" if torch.cuda.is_available() else "cpu"


class Grid:
    def __init__(self, x0, y0, g, nx, ny):
        self.x0, self.y0, self.g, self.nx, self.ny = x0, y0, g, nx, ny


def basis_along(f):
    """Rows e1, e2, f: orthonormal frame whose third axis is the ray direction f."""
    f = np.asarray(f, float) / np.linalg.norm(f)
    a = np.array([1.0, 0.0, 0.0]) if abs(f[0]) < 0.9 else np.array([0.0, 1.0, 0.0])
    e1 = np.cross(f, a)
    e1 /= np.linalg.norm(e1)
    return np.vstack([e1, np.cross(f, e1), f])


def smooth_line(p, sigma_nm, step_nm):
    """Centre line resampled every step_nm along its arc and smoothed with a Gaussian of SD sigma_nm (ends held by 'nearest')."""
    p = np.asarray(p, float)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    t = np.unique(np.r_[np.arange(0, s[-1], step_nm), s[-1]])
    q = np.column_stack([np.interp(t, s, p[:, i]) for i in range(3)])
    if sigma_nm > 0 and len(q) > 3:
        q = np.column_stack([gaussian_filter1d(q[:, i], sigma_nm / step_nm, mode="nearest") for i in range(3)])
    return q


def frames(p):
    """Rotation-minimising frames (double reflection, Wang et al. 2008) along the polyline p: tangents T and normals N, B."""
    T = np.gradient(p, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    a = np.array([1.0, 0, 0]) if abs(T[0, 0]) < 0.9 else np.array([0, 1.0, 0])
    N = np.zeros_like(p)
    N[0] = np.cross(T[0], a)
    N[0] /= np.linalg.norm(N[0])
    for i in range(len(p) - 1):
        v1 = p[i + 1] - p[i]
        c1 = v1 @ v1
        rL = N[i] - (2 / c1) * (v1 @ N[i]) * v1
        tL = T[i] - (2 / c1) * (v1 @ T[i]) * v1
        v2 = T[i + 1] - tL
        c2 = v2 @ v2
        N[i + 1] = rL - (2 / c2) * (v2 @ rL) * v2 if c2 > 1e-12 else rL
        N[i + 1] /= np.linalg.norm(N[i + 1])
    return T, N, np.cross(T, N)


def tube_mesh(p, r, sides=24, cap=6):
    """Closed tube of radius r around the polyline p: rings at every point plus hemispherical caps; returns vertices, normals, quads
    and triangles (0-based)."""
    T, N, B = frames(p)
    ang = 2 * np.pi * np.arange(sides) / sides
    ca, sa = np.cos(ang), np.sin(ang)
    rings, norms = [], []
    for k in range(cap, 0, -1):                      # start cap, from near the pole to the equator
        th = 0.5 * np.pi * k / (cap + 1)
        d = np.cos(th) * (ca[:, None] * N[0] + sa[:, None] * B[0]) - np.sin(th) * T[0]
        rings.append(p[0] + r * d)
        norms.append(d)
    for i in range(len(p)):
        d = ca[:, None] * N[i] + sa[:, None] * B[i]
        rings.append(p[i] + r * d)
        norms.append(d)
    for k in range(1, cap + 1):                      # end cap, from the equator to near the pole
        th = 0.5 * np.pi * k / (cap + 1)
        d = np.cos(th) * (ca[:, None] * N[-1] + sa[:, None] * B[-1]) + np.sin(th) * T[-1]
        rings.append(p[-1] + r * d)
        norms.append(d)
    V = np.vstack(rings + [p[0] - r * T[0], p[-1] + r * T[-1]])
    Nn = np.vstack(norms + [-T[0], T[-1]])
    nr = len(rings)
    j = np.arange(sides)
    quads = [np.column_stack([i * sides + j, i * sides + (j + 1) % sides, (i + 1) * sides + (j + 1) % sides, (i + 1) * sides + j])
             for i in range(nr - 1)]
    a, b = nr * sides, nr * sides + 1
    tris = np.vstack([np.column_stack([np.full(sides, a), (j + 1) % sides, j]),
                      np.column_stack([np.full(sides, b), (nr - 1) * sides + j, (nr - 1) * sides + (j + 1) % sides])])
    return V, Nn, np.vstack(quads), tris


def mesh_from_lines(lines, radii, sides=24, cap=6):
    """One closed tube per line, all in one triangle mesh: vertices (n x 3), vertex normals (n x 3), triangles (m x 3), line id per
    triangle (m,)."""
    Vs, Ns, Fs, ids = [], [], [], []
    off = 0
    for k, (p, r) in enumerate(zip(lines, radii)):
        V, Nn, Q, Tr = tube_mesh(np.asarray(p, float), float(r), sides, cap)
        F = np.vstack([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]], Tr]) + off
        Vs.append(V)
        Ns.append(Nn)
        Fs.append(F)
        ids.append(np.full(len(F), k))
        off += len(V)
    return np.vstack(Vs), np.vstack(Ns), np.vstack(Fs), np.concatenate(ids)


def _edge(ax, ay, bx, by, px, py):
    return (bx - ax) * (py - ay) - (by - ay) * (px - ax)


def rasterize(Vc, Nc, F, grid, cull=True, batch_px=6e6):
    """Nearest surface per pixel of the orthographic view along +w. Vc: vertices in the frame (n x 3 tensor), Nc: vertex normals in the
    frame (for culling, may be None), F: triangles (m x 3 long tensor). Returns depth (ny x nx, inf = none) and triangle index (-1)."""
    tri = Vc[F]                                                         # m x 3 x 3
    if cull and Nc is not None:
        keep = Nc[F].mean(1)[:, 2] < 1e-6                               # facing the rays (outward normal points back to the source)
        idx_all = torch.nonzero(keep).squeeze(1)
    else:
        idx_all = torch.arange(len(F), device=Vc.device)
    tri = tri[idx_all]
    g = grid.g
    lo = tri[:, :, :2].min(1).values
    hi = tri[:, :, :2].max(1).values
    i0 = torch.floor((lo[:, 0] - grid.x0) / g - 0.5).long()
    j0 = torch.floor((lo[:, 1] - grid.y0) / g - 0.5).long()
    wb = int(torch.ceil(((hi - lo) / g).max()).item()) + 2
    oy, ox = torch.meshgrid(torch.arange(wb, device=Vc.device), torch.arange(wb, device=Vc.device), indexing="ij")
    batch = max(1, int(batch_px // (wb * wb)))
    depth = torch.full((grid.ny * grid.nx,), float("inf"), device=Vc.device)
    owner = torch.full((grid.ny * grid.nx,), -1, dtype=torch.long, device=Vc.device)

    def hits(s0):
        t = tri[s0:s0 + batch]
        ii = i0[s0:s0 + batch, None, None] + ox[None]
        jj = j0[s0:s0 + batch, None, None] + oy[None]
        X = grid.x0 + (ii.float() + 0.5) * g
        Y = grid.y0 + (jj.float() + 0.5) * g
        ax, ay, bx, by, cx, cy = (t[:, k, c, None, None] for k in range(3) for c in range(2))
        area = _edge(ax, ay, bx, by, cx, cy)
        w0 = _edge(bx, by, cx, cy, X, Y) / area
        w1 = _edge(cx, cy, ax, ay, X, Y) / area
        w2 = 1 - w0 - w1
        eps = -1e-6
        ok = (w0 >= eps) & (w1 >= eps) & (w2 >= eps) & (area.abs() > 1e-12)
        ok &= (ii >= 0) & (ii < grid.nx) & (jj >= 0) & (jj < grid.ny)
        z = w0 * t[:, 0, 2, None, None] + w1 * t[:, 1, 2, None, None] + w2 * t[:, 2, 2, None, None]
        pix = jj * grid.nx + ii
        sid = torch.arange(s0, s0 + t.shape[0], device=Vc.device)[:, None, None].expand_as(pix)
        return pix[ok], z[ok], sid[ok]

    for s0 in range(0, tri.shape[0], batch):
        pix, z, _ = hits(s0)
        depth.scatter_reduce_(0, pix, z, reduce="amin", include_self=True)
    for s0 in range(0, tri.shape[0], batch):
        pix, z, sid = hits(s0)
        w = z <= depth[pix]
        owner[pix[w]] = idx_all[sid[w]]
    return depth.view(grid.ny, grid.nx), owner.view(grid.ny, grid.nx)


def surface(depth, owner, grid, Vc, Nc, F):
    """Hit point and interpolated unit normal (frame coordinates) of every pixel; pixels without a hit get the normal (0, 0, -1)."""
    ys = grid.y0 + (torch.arange(grid.ny, device=Vc.device).float() + 0.5) * grid.g
    xs = grid.x0 + (torch.arange(grid.nx, device=Vc.device).float() + 0.5) * grid.g
    Y, X = torch.meshgrid(ys, xs, indexing="ij")
    hit = owner >= 0
    f = F[owner.clamp(min=0)]                                           # ny x nx x 3
    a, b, c = Vc[f[..., 0]], Vc[f[..., 1]], Vc[f[..., 2]]
    area = _edge(a[..., 0], a[..., 1], b[..., 0], b[..., 1], c[..., 0], c[..., 1])
    area = torch.where(area.abs() > 1e-12, area, torch.ones_like(area))
    w0 = _edge(b[..., 0], b[..., 1], c[..., 0], c[..., 1], X, Y) / area
    w1 = _edge(c[..., 0], c[..., 1], a[..., 0], a[..., 1], X, Y) / area
    w2 = 1 - w0 - w1
    n = w0[..., None] * Nc[f[..., 0]] + w1[..., None] * Nc[f[..., 1]] + w2[..., None] * Nc[f[..., 2]]
    n = n / n.norm(dim=-1, keepdim=True).clamp(min=1e-9)
    n = torch.where(hit[..., None], n, torch.tensor([0.0, 0.0, -1.0], device=Vc.device).expand_as(n))
    P = torch.stack([X, Y, torch.where(hit, depth, torch.zeros_like(depth))], -1)
    return P, n


class ShadowMap:
    """Depth of the nearest tube surface seen along direction f (light travelling along f) on its own grid of spacing g."""
    def __init__(self, f, Vw, Nw, F, centre, g):
        self.R = torch.tensor(basis_along(f), dtype=torch.float32, device=Vw.device)
        self.c = centre
        Vc = (Vw - centre) @ self.R.T
        Nc = Nw @ self.R.T
        lo = Vc.min(0).values - 1
        hi = Vc.max(0).values + 1
        nx, ny = int(np.ceil((hi[0] - lo[0]).item() / g)), int(np.ceil((hi[1] - lo[1]).item() / g))
        self.grid = Grid(lo[0].item(), lo[1].item(), g, nx, ny)
        self.depth, _ = rasterize(Vc, Nc, F, self.grid)

    def lit(self, Pw, bias=0.4, pcf=1):
        """Fraction of light reaching the world points Pw (... x 3)."""
        q = (Pw - self.c) @ self.R.T
        gi = (q[..., 0] - self.grid.x0) / self.grid.g - 0.5
        gj = (q[..., 1] - self.grid.y0) / self.grid.g - 0.5
        acc = torch.zeros(q.shape[:-1], device=Pw.device)
        n = 0
        for dj in range(-pcf + 1, pcf):
            for di in range(-pcf + 1, pcf):
                i = torch.round(gi + di).long()
                j = torch.round(gj + dj).long()
                inside = (i >= 0) & (i < self.grid.nx) & (j >= 0) & (j < self.grid.ny)
                d = self.depth[j.clamp(0, self.grid.ny - 1), i.clamp(0, self.grid.nx - 1)]
                acc += torch.where(inside & (d < q[..., 2] - bias), 0.0, 1.0)
                n += 1
        return acc / n
