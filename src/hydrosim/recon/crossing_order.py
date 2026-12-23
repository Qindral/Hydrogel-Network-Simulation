"""
Which fibril lies on top at a crossing, read from the SEM image, and the depth fit that keeps this order (user, 2026-12-21: order at
crossings "aus dem SEM-Bild": render both orders, the better one becomes a condition of the depth fit).

x_crossings   two centre lines cross and both go on for at least CROSS_ARM_NM on either side (a fibril passing over another, as in the
              crossing fit recon/scale.py; ends and branches are not crossings: there the fibrils may be joined).
image_order   both orders are predicted from the image outside the crossing: the axis brightness of each fibril is interpolated linearly
              across the crossing from where the other fibril is further away than CROSS_CLEAR_NM. In the pixels that lie within the
              fibril radius of both axes (and not under a third fibril) the upper fibril alone is seen: predicted I(d) = I_axis exp(-d^2 / 2 sigma^2) of
              fibril a (a on top) or b. ratio = sum of squares of the worse / the better prediction; clear if ratio >= the threshold.
fit_depths    all knot depths of an image at once: the sum over the lines of the knot_fit objective (brightness depth + bending
              penalty, per unit noise) under z_lower - z_upper >= gap at every clear crossing and z >= 0 at the knots. Solved through
              the dual (non-negative multipliers); a small slack keeps it solvable if conditions contradict each other.
Tests: test_crossing_order_* in tests/test_validation.py.
"""
from __future__ import annotations

import numpy as np
from scipy import sparse
from scipy.optimize import minimize
from scipy.spatial import cKDTree

from .. import config as C

STEP = 0.5                       # nm, sampling of the lines (netzwerke.brightness_along)


def _arc(q):
    return np.r_[0.0, np.cumsum(np.hypot(*np.diff(np.asarray(q)[:, :2], axis=0).T))]


def x_crossings(lines, arm_nm, tol_nm=0.4):
    """List of (a, b, index on a, index on b) of the crossings of lines sampled every STEP nm; one per place."""
    P = np.vstack([q[:, :2] for q in lines])
    O = np.concatenate([np.full(len(q), k) for k, q in enumerate(lines)])
    I = np.concatenate([np.arange(len(q)) for q in lines])
    pairs = cKDTree(P).query_pairs(tol_nm, output_type="ndarray")
    pairs = pairs[O[pairs[:, 0]] != O[pairs[:, 1]]]
    d = np.linalg.norm(P[pairs[:, 0]] - P[pairs[:, 1]], axis=1)
    out, seen = [], {}
    for p, q in pairs[np.argsort(d, kind="stable")]:
        if O[p] > O[q]:
            p, q = q, p
        a, b, i, j = int(O[p]), int(O[q]), int(I[p]), int(I[q])
        if min(i, len(lines[a]) - 1 - i, j, len(lines[b]) - 1 - j) * STEP < arm_nm:
            continue
        old = seen.setdefault((a, b), [])
        if any(np.hypot(*(P[p] - x)) < 2 * arm_nm for x in old):
            continue
        old.append(P[p])
        out.append((a, b, i, j))
    return out


def _across(I, near, k):
    """Brightness I along a line with the connected stretch of `near` around index k replaced by a straight line; None if one side is missing."""
    lo = hi = k
    while lo > 0 and near[lo]:
        lo -= 1
    while hi < len(I) - 1 and near[hi]:
        hi += 1
    if near[lo] or near[hi]:
        return None, (lo, hi)
    J = I.copy()
    J[lo:hi + 1] = np.interp(np.arange(lo, hi + 1), [lo, hi], [I[lo], I[hi]])
    return J, (lo, hi)


def image_order(observed, lines, px, i_max, crossings, sigma_nm, radius_nm, clear_nm, smooth_nm=2.0):
    """For every crossing: dict with upper (0: a, 1: b), ratio (worse / better sum of squares), axis brightness Ia, Ib predicted at the
    crossing, n pixels; ratio NaN where the crossing cannot be judged. lines in field nm (N x 2, every STEP nm)."""
    from scipy.ndimage import gaussian_filter, gaussian_filter1d, map_coordinates
    img = np.asarray(observed, float) / i_max
    sm = gaussian_filter(img, 1.0)
    I = [gaussian_filter1d(map_coordinates(sm, [q[:, 1] / px, q[:, 0] / px], order=1, mode="nearest"), smooth_nm / STEP, mode="nearest") for q in lines]
    trees = [cKDTree(q[:, :2]) for q in lines]
    every = cKDTree(np.vstack([q[:, :2] for q in lines]))
    owner = np.concatenate([np.full(len(q), k) for k, q in enumerate(lines)])
    out = []
    m = int(np.ceil(3 * radius_nm / px))
    for a, b, i, j in crossings:
        r = {"a": a, "b": b, "ia": i, "ib": j, "x_nm": lines[a][i, 0], "y_nm": lines[a][i, 1], "upper": -1, "ratio": np.nan, "n": 0, "Ia": np.nan, "Ib": np.nan}
        out.append(r)
        Ja, _ = _across(I[a], trees[b].query(lines[a][:, :2])[0] < clear_nm, i)
        Jb, _ = _across(I[b], trees[a].query(lines[b][:, :2])[0] < clear_nm, j)
        if Ja is None or Jb is None:
            continue
        r["Ia"], r["Ib"] = Ja[i], Jb[j]
        cx, cy = int(round(r["x_nm"] / px)), int(round(r["y_nm"] / px))
        yy, xx = np.mgrid[max(cy - m, 0):min(cy + m + 1, img.shape[0]), max(cx - m, 0):min(cx + m + 1, img.shape[1])]
        X = np.column_stack([xx.ravel(), yy.ravel()]) * px
        da, ka = trees[a].query(X)
        db, kb = trees[b].query(X)
        ok = (da <= radius_nm) & (db <= radius_nm)
        if not ok.any():
            continue
        third = np.array([any(owner[t] not in (a, b) for t in h) for h in every.query_ball_point(X[ok], radius_nm)])
        sel = np.flatnonzero(ok)[~third]
        r["n"] = len(sel)
        if len(sel) * px * px < radius_nm ** 2:                       # less than a quarter of the overlap (2 r)^2 is free
            continue
        o = img[yy.ravel()[sel], xx.ravel()[sel]]
        ss = [np.sum((o - J[k[sel]] * np.exp(-0.5 * (d[sel] / sigma_nm) ** 2)) ** 2) for J, k, d in ((Ja, ka, da), (Jb, kb, db))]
        r["upper"], r["ratio"] = int(np.argmin(ss)), max(ss) / min(ss)
    return out


def line_terms(xy, z, n_knots, noise, lp_nm):
    """Quadratic form of one line in its knot depths c: 1/2 c' Q c - q' c = int (z(s) - z)^2 ds / (2 noise) + Lp / 2 int z''^2 ds + const;
    returns Q, q, the spline basis at the points of the line (netzwerke.knot_fit: natural cubic spline, equally spaced knots)."""
    from scipy.interpolate import CubicSpline
    s, k = _arc(xy), int(min(n_knots, len(z)))
    if k < 2 or s[-1] <= 0:
        raise ValueError("a line needs two points")
    knots = np.linspace(0.0, s[-1], k)
    basis = [CubicSpline(knots, e, bc_type="natural") for e in np.eye(k)]
    B, w = np.column_stack([f(s) for f in basis]), np.gradient(s)
    h = knots[1]
    M = h / 6.0 * (np.diag(np.r_[2.0, np.full(k - 2, 4.0), 2.0]) + np.eye(k, k=1) + np.eye(k, k=-1))       # int of products of hat functions
    D2 = np.column_stack([f(knots, 2) for f in basis])
    return (B * w[:, None]).T @ B / noise + lp_nm * D2.T @ M @ D2, (B * w[:, None]).T @ np.asarray(z, float) / noise, B


def fit_depths(lines, z_law, n_knots, noise, lp_nm, conditions, gap_nm, slack_nm=0.1):
    """Depth z (array per line) from the brightness depths z_law under the conditions (upper line, index, lower line, index):
    z_lower - z_upper >= gap_nm; and z >= 0 at the knots. slack_nm: SD by which a condition may be missed (one unit of the objective at
    sqrt(2) slack_nm), so contradicting conditions share the error."""
    T = [line_terms(q, z, n, noise, lp_nm) for q, z, n in zip(lines, z_law, n_knots)]
    start = np.r_[0, np.cumsum([len(t[1]) for t in T])]
    Qi = [np.linalg.inv(t[0]) for t in T]
    c0 = np.concatenate([Q @ t[1] for Q, t in zip(Qi, T)])
    m, K = len(conditions), start[-1]
    row, col, val, b = [], [], [], np.r_[np.full(m, float(gap_nm)), np.zeros(K)]
    for r, (u, i, l, j) in enumerate(conditions):
        for k, v in ((l, T[l][2][j]), (u, -T[u][2][i])):
            row += [r] * len(v)
            col += range(start[k], start[k + 1])
            val += list(v)
    A = sparse.vstack([sparse.csr_matrix((val, (row, col)), shape=(m, K)), sparse.identity(K)]).tocsr()
    AQ = (A @ sparse.block_diag(Qi)).tocsr()
    # only rows that can become active: conditions, and knots that are or may be pushed near the surface (iterated)
    act = np.r_[np.arange(m), m + np.flatnonzero(c0 < 0)]
    lam, c = np.zeros(m + K), c0
    for _ in range(20 if len(act) else 0):
        H = (AQ[act] @ A[act].T).toarray() + slack_nm ** 2 * np.eye(len(act))
        g = b[act] - A[act] @ c0
        sc = 1.0 / np.sqrt(np.diag(H))                                # scaled multipliers: unit diagonal
        Hs, gs = H * sc[:, None] * sc[None, :], g * sc
        res = minimize(lambda x: (0.5 * x @ Hs @ x - gs @ x, Hs @ x - gs), lam[act] / sc, jac=True, method="L-BFGS-B",
                       bounds=[(0, None)] * len(act), options={"maxiter": 20000, "maxfun": 40000, "ftol": 1e-15, "gtol": 1e-7})
        lam[:] = 0.0
        lam[act] = res.x * sc
        c = c0 + AQ.T @ lam
        new = np.setdiff1d(m + np.flatnonzero(c < -1e-3), act)
        if not len(new):
            break
        act = np.r_[act, new]
    return [np.clip(t[2] @ c[a:e], 0.0, None) for t, a, e in zip(T, start[:-1], start[1:])]
