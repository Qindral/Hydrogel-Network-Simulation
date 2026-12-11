"""
Views of a periodic fibril cube from its six faces, truth matching of a reconstruction and depth-law calibration
(user, 2026-12-03: "Erst wird ein Stäbchenwürfel erzeugt. Dann werden von allen Seiten mit dem Renderer Bilder gemacht. Und dann wieder
rekonstruiert. Und jetzt wird sechsmal der Tiefenrenderer angepasst bis der Würfel optimal passt. Wichtig, der Würfel wird tiefer sein
als der Renderer rekonstruieren kann. Deswegen berücksichtige die nicht erkannten Stäbchen nicht.").

Geometry (nm): the cube [0, L)^3 is periodic; a face view looks into the cube from one face. In-plane coordinates (u, v) of the image
and depth d below the face:
    +z: (x, y), d = L - z     -z: (x, y), d = z
    +x: (y, z), d = L - x     -x: (y, z), d = x
    +y: (x, z), d = L - y     -y: (x, z), d = y
The cube is cut at the face (fibre parts above it are gone) and tiled periodically in the image plane, not in depth.
Tests: tests/test_validation.py (test_cube_views_*).
"""
from __future__ import annotations

import math

import numpy as np
from scipy.optimize import isotonic_regression
from scipy.spatial import cKDTree

FACES = ("+z", "-z", "+x", "-x", "+y", "-y")
_AXES = {"z": (0, 1, 2), "x": (1, 2, 0), "y": (0, 2, 1)}         # (u, v, depth axis)


def resample3(line, step):
    """Polyline (n, 3) resampled every `step` nm of 3D arc length (ends kept)."""
    p = np.asarray(line, float)
    a = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    if a[-1] <= 0:
        return p[:1]
    t = np.unique(np.r_[np.arange(0, a[-1], step), a[-1]])
    return np.column_stack([np.interp(t, a, p[:, i]) for i in range(3)])


def split_periodic(lines, L, step):
    """Unwrapped centre lines -> pieces inside [0, L)^3: resampled every `step`, wrapped, cut where a coordinate jumps by > L / 2.
    Returns [(piece (n, 3), index of the line)]."""
    out = []
    for i, line in enumerate(lines):
        p = resample3(line, step)
        w = p - L * np.floor(p / L)
        cut = np.flatnonzero(np.any(np.abs(np.diff(w, axis=0)) > 0.5 * L, axis=1)) + 1
        for seg in np.split(w, cut):
            if len(seg) >= 2:
                out.append((seg, i))
    return out


def face_coords(piece, face, L):
    """(u, v, d) of the points of a piece seen from `face`."""
    iu, iv, idp = _AXES[face[1]]
    d = L - piece[:, idp] if face[0] == "+" else piece[:, idp]
    return np.column_stack([piece[:, iu], piece[:, iv], d])


def view(pieces, face, L, W, H, depth_max, margin, min_len_nm=2.0):
    """Pieces seen from `face`, only the parts with d <= depth_max, tiled in the image plane so that [0, W] x [0, H] is covered
    (copies reaching into the field enlarged by `margin`). Parts whose projection is shorter than min_len_nm are dropped (fibres
    along the line of sight). Returns [(uvd (n, 3), line index)]."""
    out = []
    nx, ny = int(math.ceil((W + margin) / L)), int(math.ceil((H + margin) / L))
    for p, i in pieces:
        q = face_coords(p, face, L)
        ok = q[:, 2] <= depth_max
        edges = np.flatnonzero(np.diff(np.r_[0, ok.astype(int), 0]))
        for a, b in zip(edges[::2], edges[1::2]):
            seg = q[a:b]
            if len(seg) < 2 or np.sum(np.hypot(*np.diff(seg[:, :2], axis=0).T)) < min_len_nm:
                continue
            for ix in range(-1, nx + 1):
                for iy in range(-1, ny + 1):
                    c = seg + np.array([ix * L, iy * L, 0.0])
                    if np.any((c[:, 0] > -margin) & (c[:, 0] < W + margin) & (c[:, 1] > -margin) & (c[:, 1] < H + margin)):
                        out.append((c, i))
    return out


def arc_xy(q):
    return np.r_[0, np.cumsum(np.hypot(*np.diff(q[:, :2], axis=0).T))]


def tangents_xy(q):
    t = np.gradient(q[:, :2], axis=0)
    return t / np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-12)


class Truth:
    """All truth points of one view (resampled every `step` nm of projected length): u, v, d, tangent, piece, line, hidden.
    hidden: another piece passes shallower within `cover_nm` in the image plane (the point is not the top of the image there)."""

    def __init__(self, view_pieces, step, cover_nm):
        P, T, piece, line = [], [], [], []
        for k, (q, i) in enumerate(view_pieces):
            a = arc_xy(q)
            t = np.unique(np.r_[np.arange(0, a[-1], step), a[-1]])
            r = np.column_stack([np.interp(t, a, q[:, j]) for j in range(3)])
            P.append(r)
            T.append(tangents_xy(r) if len(r) > 1 else np.zeros((len(r), 2)))
            piece.append(np.full(len(r), k))
            line.append(np.full(len(r), i))
        self.p, self.t = np.vstack(P), np.vstack(T)
        self.piece, self.line = np.concatenate(piece), np.concatenate(line)
        self.tree = cKDTree(self.p[:, :2])
        hid = np.zeros(len(self.p), bool)
        for a, nb in enumerate(self.tree.query_ball_point(self.p[:, :2], cover_nm)):
            nb = np.asarray(nb, int)
            nb = nb[self.piece[nb] != self.piece[a]]
            hid[a] = bool(np.any(self.p[nb, 2] < self.p[a, 2]))
        self.hidden = hid

    def match(self, xy, tang, r_nm, angle_deg):
        """Index of the matching truth point for every query point (x, y) with unit tangent: among the truth points within r_nm whose
        tangent is within angle_deg (either sense) the shallowest (in projection many fibres overlap; the image shows the top one,
        deeper ones under it are not what the reconstructed line is made of); -1 if none."""
        cmin = math.cos(math.radians(angle_deg))
        out = np.full(len(xy), -1, int)
        for a, nb in enumerate(self.tree.query_ball_point(xy, r_nm)):
            if not nb:
                continue
            nb = np.asarray(nb, int)
            ok = np.abs(self.t[nb] @ tang[a]) >= cmin
            if ok.any():
                nb = nb[ok]
                out[a] = nb[np.argmin(self.p[nb, 2])]
        return out


    def match_rods(self, xy, tang, rod, arc, r_nm, angle_deg, window_nm):
        """As match, but consistent along the reconstructed rods: the candidates of a point are the true lines with a point within
        r_nm and within angle_deg; every point takes the candidate line found most often among the points of its rod within
        +-window_nm of arc length (ties: the shallower), and on it the nearest point. A deep fibre that crosses under a reconstructed
        rod is a candidate at a few points only and loses against the fibre the rod follows. -1: no candidate."""
        cmin = math.cos(math.radians(angle_deg))
        n = len(xy)
        cand = [dict() for _ in range(n)]                      # line -> (truth index of the nearest point of that line)
        for a, nb in enumerate(self.tree.query_ball_point(xy, r_nm)):
            if not nb:
                continue
            nb = np.asarray(nb, int)
            nb = nb[np.abs(self.t[nb] @ tang[a]) >= cmin]
            dist = np.hypot(*(self.p[nb, :2] - xy[a]).T)
            for k in nb[np.argsort(-dist)]:                    # nearest last: it wins per line
                cand[a][int(self.line[k])] = int(k)
        out = np.full(n, -1, int)
        for r in np.unique(rod):
            m = np.flatnonzero(rod == r)
            for i in m:
                if not cand[i]:
                    continue
                w = m[np.abs(arc[m] - arc[i]) <= window_nm]
                best = max(cand[i], key=lambda ln: (sum(ln in cand[j] for j in w), -self.p[cand[i][ln], 2]))
                out[i] = cand[i][best]
        return out


    def match_top(self, xy, rod, arc, top_piece_at, window_nm, r_near_nm):
        """Truth point of every reconstructed point from what the image shows: top_piece_at(xy) = index of the piece on top at
        that pixel (-1: none). Every point takes the piece on top most often among the points of its rod within +-window_nm of arc
        length (so a span under a crossing keeps its own fibre), and on it the nearest point if within r_near_nm; else -1."""
        top = np.asarray(top_piece_at(xy), int)
        out = np.full(len(xy), -1, int)
        by_piece = {}
        for r in np.unique(rod):
            m = np.flatnonzero(rod == r)
            for i in m:
                w = top[m[np.abs(arc[m] - arc[i]) <= window_nm]]
                w = w[w >= 0]
                if not len(w):
                    continue
                k = int(np.bincount(w).argmax())
                if k not in by_piece:
                    sel = np.flatnonzero(self.piece == k)
                    by_piece[k] = (sel, cKDTree(self.p[sel, :2]))
                sel, tr = by_piece[k]
                d, j = tr.query(xy[i])
                if d <= r_near_nm:
                    out[i] = sel[j]
        return out


    def graph(self, link_nm):
        """Sparse graph of the truth points: neighbours along every piece and points of different pieces closer than link_nm in 3D
        (the cuts of the periodic cube and the attachment of the end bridges); weights = 3D distance (nm)."""
        from scipy.sparse import coo_matrix
        n = len(self.p)
        same = np.flatnonzero(self.piece[1:] == self.piece[:-1])
        i, j = list(same), list(same + 1)
        for a, b in cKDTree(self.p).query_pairs(link_nm, output_type="ndarray"):
            if self.piece[a] != self.piece[b]:
                i.append(a); j.append(b)
        i, j = np.asarray(i, int), np.asarray(j, int)
        w = np.maximum(np.linalg.norm(self.p[i] - self.p[j], axis=1), 1e-6)
        return coo_matrix((np.r_[w, w], (np.r_[i, j], np.r_[j, i])), shape=(n, n)).tocsr()


# ── depth laws s -> z, fitted to (s, z_true) of the matched points ──────────────────────────────────────────────────────────────
def fit_log(s, z, s_min):
    """z = a - lam ln max(s, s_min), least squares in z. Returns (a, lam)."""
    x = -np.log(np.clip(s, s_min, 1.0))
    lam, a = np.polyfit(x, z, 1)
    return float(a), float(lam)


def law_log(s, a, lam, s_min):
    return a - lam * np.log(np.clip(s, s_min, 1.0))


def cdf_weighted(s_all, w_all):
    """Weighted distribution function F(s) of the brightness of all points of a view (as occlusion_full.rank_depth)."""
    o = np.argsort(s_all, kind="stable")
    F = np.cumsum(w_all[o]) / w_all.sum()
    s_sorted = s_all[o]
    return lambda s: np.interp(s, s_sorted, F)


def fit_rank(F_of_s, z):
    """z = a + Z (1 - F(s)), least squares in z. Returns (a, Z)."""
    Z, a = np.polyfit(1 - F_of_s, z, 1)
    return float(a), float(Z)


def fit_isotonic(s, z):
    """Best non-increasing z(s) (pool adjacent violators): the lower bound of the depth error for any monotone law s -> z.
    Returns the sorted s and the fitted z."""
    o = np.argsort(s)
    res = isotonic_regression(z[o], increasing=False)
    return s[o], res.x


def rms(x):
    x = np.asarray(x, float)
    return float(np.sqrt(np.mean(x ** 2))) if len(x) else float("nan")
