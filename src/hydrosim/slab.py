"""
Periodic box from a window of an open, reconstructed network slab (user, 2026-11-20, docs/task_sem_resolution_diffusion.md:
diffusion through the network of image 013).

The reconstructed network is an open slab (field of view x visible depth). Brownian dynamics and the distance field need a
periodic box. A window [lo, hi] of the slab is cut out (every centre line clipped at the faces, the crossing point inserted, so a
piece leaving the window ends exactly on the face) and reflected at its faces: the 8 mirror images fill a box of twice the window
in every axis, which is periodic and continuous (a line ending on a face meets its own mirror image there). Diffusion in this box
equals diffusion in the window with reflecting faces; the network around the window is replaced by mirror images of the window.
"""
from __future__ import annotations

import numpy as np


def clip_polyline(P, lo, hi):
    """Pieces of a polyline (n, 3) inside the axis-aligned box [lo, hi], with the face crossings inserted (Liang-Barsky per
    segment). Pieces shorter than two points are dropped."""
    P = np.asarray(P, float)
    lo, hi = np.asarray(lo, float), np.asarray(hi, float)
    pieces, cur = [], []
    for p0, p1 in zip(P[:-1], P[1:]):
        d = p1 - p0
        t0, t1, ok = 0.0, 1.0, True
        for ax in range(3):
            for q, r in ((-d[ax], p0[ax] - lo[ax]), (d[ax], hi[ax] - p0[ax])):
                if q == 0:
                    if r < 0:
                        ok = False
                    continue
                t = r / q
                if q < 0:
                    t0 = max(t0, t)
                else:
                    t1 = min(t1, t)
        if not ok or t0 > t1:
            if len(cur) >= 2:
                pieces.append(np.array(cur))
            cur = []
            continue
        a, b = p0 + t0 * d, p0 + t1 * d
        if t0 > 0 or not cur:
            if len(cur) >= 2:
                pieces.append(np.array(cur))
            cur = [a]
        cur.append(b)
        if t1 < 1:
            pieces.append(np.array(cur))
            cur = []
    if len(cur) >= 2:
        pieces.append(np.array(cur))
    return [q for q in pieces if np.linalg.norm(np.diff(q, axis=0), axis=1).sum() > 0]


def mirror_periodic(pieces, lo, hi):
    """The 8 mirror images of the pieces (window [lo, hi] moved to the origin) and the periodic box 2 (hi - lo).
    Returns (lines, copy index 0..7 of every line, box)."""
    lo, hi = np.asarray(lo, float), np.asarray(hi, float)
    S = hi - lo
    lines, copy = [], []
    for c in range(8):
        flip = np.array([(c >> ax) & 1 for ax in range(3)], bool)
        for P in pieces:
            Q = np.asarray(P, float) - lo
            Q = np.where(flip, 2.0 * S - Q, Q)
            lines.append(Q)
            copy.append(c)
    return lines, np.asarray(copy), 2.0 * S
