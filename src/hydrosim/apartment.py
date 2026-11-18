"""
Dummy geometry for the diffusion and pore tools (user, 2026-10-28): instead of fibrils an apartment of rooms connected by doors,
periodic in x and y (an endless floor of apartments), one storey with floor and ceiling. Lengths in cm. The same
pipeline as for the hydrogel runs on its distance field (geometry.py, diffusion.py, HyPoPy), so the outcome can be checked by
eye: pores = rooms, throats = doors, a particle wider than a door is trapped in its room.

Floor plan (periodic guillotine split): the torus W x W is split recursively along the longer side, at a grid-snapped random
position that keeps both parts at a clear floor area >= a_min and a clear side >= side_min; a part stops splitting when its
clear area is <= a_max (with probability p_stop, else it is split further if it can be). Clear = inside the walls of thickness
t, centred on the split lines (the border x = 0 / y = 0 is a wall line as well).
Doors: every pair of rooms sharing a wall of at least door width + 2 margin is a door candidate (also across the periodic
border, with its shift). A random spanning tree of the candidates gets doors; further candidates are added in random order
until the door graph winds around the torus in x and in y (else the long-time D would be 0 for every particle: the lift of a
tree to the plane is a set of disjoint copies), then each remaining candidate with probability p_extra.
Voxels: pore = clear room interiors + door openings (width w_door, height h_door from the floor) below the ceiling h_room;
solid = walls, a floor / ceiling slab of thickness t_slab above h_room (z periodic through the slab, so z never spans).
All coordinates are multiples of the grid step h, so voxel faces coincide with wall faces.
Distance field F = periodic Euclidean distance transform of the pore voxels (distance from a voxel centre to the nearest
solid voxel centre) minus h / 2: the distance to the wall surface, exact along the axes, within h / 2 near corners.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import edt
import numpy as np


@dataclass
class Plan:
    W: float
    t: float
    rooms: list                              # (x0, x1, y0, y1) of the split cells (wall centre lines), cm
    doors: list = field(default_factory=list)   # (room_i, room_j, axis, line, lo, hi, shift) axis = normal of the wall
    windings: list = field(default_factory=list)

    def clear(self, r):
        x0, x1, y0, y1 = r
        return x1 - x0 - self.t, y1 - y0 - self.t

    def areas_m2(self):
        return np.array([np.prod(self.clear(r)) / 1e4 for r in self.rooms])


def _split(rect, rng, a_min, a_max, side_min, t, h, p_stop, out):
    x0, x1, y0, y1 = rect
    cw, cl = x1 - x0 - t, y1 - y0 - t
    if cw * cl <= a_max and rng.random() < p_stop:
        out.append(rect)
        return
    ax = 0 if (x1 - x0) >= (y1 - y0) else 1
    lo, hi = (x0, x1) if ax == 0 else (y0, y1)
    other = (cl if ax == 0 else cw)
    need = max(side_min, a_min / other) + t                 # smallest cell side (wall centre to wall centre)
    cand = np.arange(np.ceil((lo + need) / h) * h, hi - need + 1e-9, h)
    if cand.size == 0:
        if cw * cl > a_max:
            raise RuntimeError(f"cell {rect} larger than a_max cannot be split; check a_min / side_min")
        out.append(rect)
        return
    s = float(rng.choice(cand))
    a, b = ((x0, s, y0, y1), (s, x1, y0, y1)) if ax == 0 else ((x0, x1, y0, s), (x0, x1, s, y1))
    _split(a, rng, a_min, a_max, side_min, t, h, p_stop, out)
    _split(b, rng, a_min, a_max, side_min, t, h, p_stop, out)


def _overlap(a0, a1, b0, b1, W):
    """Overlaps of [a0, a1] with [b0, b1] shifted by -W, 0, W: list of (lo, hi, shift)."""
    out = []
    for k in (-1, 0, 1):
        lo, hi = max(a0, b0 + k * W), min(a1, b1 + k * W)
        if hi > lo:
            out.append((lo, hi, k))
    return out


def candidates(plan, w_door, margin):
    """Door candidates (i, j, axis, line, lo, hi, shift): rooms i and j share the wall line (axis = its normal) over
    [lo, hi] of the other coordinate (in the frame of room i); shift = (sx, sy) cell offset of j seen from i."""
    W, out = plan.W, []
    for i, a in enumerate(plan.rooms):
        for j, b in enumerate(plan.rooms):
            for ax in (0, 1):
                a_hi = a[1] if ax == 0 else a[3]
                b_lo = b[0] if ax == 0 else b[2]
                for k in (0, 1):                                      # b's low wall = a's high wall (k = 1: across the border)
                    if abs(a_hi - (b_lo + k * W)) > 1e-6:
                        continue
                    pa, pb = ((a[2], a[3]), (b[2], b[3])) if ax == 0 else ((a[0], a[1]), (b[0], b[1]))
                    for lo, hi, m in _overlap(pa[0] + plan.t / 2, pa[1] - plan.t / 2, pb[0] + plan.t / 2, pb[1] - plan.t / 2, W):
                        if hi - lo >= w_door + 2 * margin:
                            shift = (k, m) if ax == 0 else (m, k)
                            out.append((i, j, ax, a_hi, lo, hi, shift))
    return out


def _windings(n, doors):
    """Winding vectors of the door graph on the torus (cycles with a net cell shift), via potentials of a BFS tree."""
    adj = [[] for _ in range(n)]
    for d in doors:
        i, j, s = d[0], d[1], np.array(d[6])
        adj[i].append((j, s)); adj[j].append((i, -s))
    pot, wind = [None] * n, []
    for r in range(n):
        if pot[r] is not None:
            continue
        pot[r] = np.zeros(2, int)
        stack = [r]
        while stack:
            u = stack.pop()
            for v, s in adj[u]:
                if pot[v] is None:
                    pot[v] = pot[u] + s
                    stack.append(v)
                elif np.any(pot[v] != pot[u] + s):
                    wind.append(tuple(pot[u] + s - pot[v]))
    return wind


def _percolates(n, doors):
    w = _windings(n, doors)
    return bool(w) and np.linalg.matrix_rank(np.array(w, float)) == 2


def make_plan(W, t, a_min, a_max, side_min, w_door, margin, p_stop, p_extra, h, seed):
    rng = np.random.default_rng(seed)
    rooms = []
    _split((0.0, W, 0.0, W), rng, a_min, a_max, side_min, t, h, p_stop, rooms)
    plan = Plan(W, t, rooms)
    cand = candidates(plan, w_door, margin)
    order = list(rng.permutation(len(cand)))
    parent = list(range(len(rooms)))

    def find(u):
        while parent[u] != u:
            parent[u] = parent[parent[u]]
            u = parent[u]
        return u
    chosen, rest = [], []
    for c in order:                                                  # random spanning tree (Kruskal on a random order)
        i, j = cand[c][0], cand[c][1]
        if find(i) != find(j):
            parent[find(i)] = find(j)
            chosen.append(c)
        else:
            rest.append(c)
    if len({find(u) for u in range(len(rooms))}) != 1:
        raise RuntimeError("rooms not connected by door candidates")
    rest2 = []
    for c in rest:                                                   # until the floor winds in x and y
        if _percolates(len(rooms), [cand[k] for k in chosen]):
            rest2.append(c)
        else:
            chosen.append(c)
    chosen += [c for c in rest2 if rng.random() < p_extra]
    for c in chosen:
        i, j, ax, line, lo, hi, shift = cand[c]
        pos = float(rng.choice(np.arange(np.ceil((lo + margin) / h) * h, hi - margin - w_door + 1e-9, h)))
        plan.doors.append((i, j, ax, line, pos, pos + w_door, shift))
    plan.windings = _windings(len(rooms), plan.doors)
    if not _percolates(len(rooms), plan.doors):
        raise RuntimeError("door graph does not wind around the torus")
    return plan


def voxels(plan, h, h_room, h_door, t_slab):
    """Pore mask (nx, ny, nz) on the grid h: voxel (i, j, k) covers [i h, (i + 1) h) etc."""
    n = int(round(plan.W / h))
    nz = int(round((h_room + t_slab) / h))
    pore2 = np.zeros((n, n), bool)
    door2 = np.zeros((n, n), bool)
    ht = plan.t / 2

    def idx(a, b):
        return int(round(a / h)), int(round(b / h))
    for x0, x1, y0, y1 in plan.rooms:
        i0, i1 = idx(x0 + ht, x1 - ht); j0, j1 = idx(y0 + ht, y1 - ht)
        pore2[i0:i1, j0:j1] = True
    for _, _, ax, line, lo, hi, _ in plan.doors:
        a0, a1 = idx(line - ht, line + ht)
        b0, b1 = idx(lo, hi)
        ia, ib = np.arange(a0, a1) % n, np.arange(b0, b1) % n
        if ax == 0:
            door2[np.ix_(ia, ib)] = True
        else:
            door2[np.ix_(ib, ia)] = True
    pore = np.zeros((n, n, nz), bool)
    kr, kd = int(round(h_room / h)), int(round(h_door / h))
    pore[:, :, :kr] = pore2[:, :, None]
    pore[:, :, :kd] |= door2[:, :, None]
    return pore


def distance_field(pore, h, pad):
    """Periodic distance (cm) from the pore voxel centres to the wall surface: EDT to the nearest solid voxel centre - h / 2,
    0 in the solid. pad (voxels) >= the largest distance in voxels."""
    p = np.pad(pore, pad, mode="wrap")
    d = edt.edt(p, anisotropy=(h, h, h), black_border=False, parallel=16)[pad:-pad, pad:-pad, pad:-pad]
    return np.where(pore, d - 0.5 * h, 0.0).astype(np.float32)
