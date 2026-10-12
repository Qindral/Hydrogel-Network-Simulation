"""
Depth scale (visible depth D) from the crossings of the fibrils.

Brightness and width fix the depth only up to a scale (exact symmetry, iteration 1). Crossings carry
a length: where one fibril passes over another, their axes are at least one fibril thickness d
apart, unless the two are fused. Model for the depth difference at a crossing, measured in the
frame of the fit (scale D_fit) as Delta = |z_a - z_b|:
  true separation T = 0                 with probability f   (fused / merged crossing)
                    = d + G, G ~ Exp(g) otherwise            (free crossing, gap G >= 0)
  Delta = | T / c + e |,  e ~ N(0, s_i^2)                     (c = D_true / D_fit, s_i measurement sd)
T / c + e is exponentially modified Gaussian (closed form); the absolute value folds it at 0.
Maximum likelihood over (c, f, g); profile likelihood of c gives the interval.
Then D_true = c D_fit and every depth scales with c.
"""
from __future__ import annotations

import numpy as np
from scipy import optimize, stats


def _pdf(delta, c, f, g, d, s):
    """Density of the folded observation for each crossing (arrays delta, s)."""
    fused = stats.norm.pdf(delta, 0, s) * 2.0
    mu = d / c
    lam = c / g                                  # rate of the scaled exponential gap
    K = 1.0 / (s * lam)
    free = stats.exponnorm.pdf(delta, K, loc=mu, scale=s) + stats.exponnorm.pdf(-delta, K, loc=mu, scale=s)
    return f * fused + (1 - f) * free


def nll(theta, delta, s, d):
    c, f, g = np.exp(theta[0]), 1 / (1 + np.exp(-theta[1])), np.exp(theta[2])
    p = _pdf(delta, c, f, g, d, s)
    return -np.sum(np.log(np.maximum(p, 1e-300)))


def fit(delta, s, d, c0=1.0):
    """ML estimate of (c, f, g) and the 95 % profile-likelihood interval of c."""
    delta, s = np.asarray(delta, float), np.broadcast_to(np.asarray(s, float), np.shape(delta))
    best = None
    for cs in (0.5, 1.0, 2.0, 4.0):
        for fs in (0.05, 0.3):
            th0 = np.array([np.log(c0 * cs), np.log(fs / (1 - fs)), np.log(d)])
            r = optimize.minimize(nll, th0, args=(delta, s, d), method="Nelder-Mead",
                                  options={"xatol": 1e-6, "fatol": 1e-8, "maxiter": 4000})
            if best is None or r.fun < best.fun:
                best = r
    th = best.x
    c_hat = float(np.exp(th[0]))

    def prof(logc):
        r = optimize.minimize(lambda t: nll(np.array([logc, t[0], t[1]]), delta, s, d), th[1:],
                              method="Nelder-Mead", options={"xatol": 1e-6, "fatol": 1e-8})
        return r.fun - best.fun
    grid = np.log(c_hat) + np.linspace(-1.5, 1.5, 61)
    dl = np.array([prof(v) for v in grid])
    inside = grid[dl <= 1.92]
    ci = (float(np.exp(inside.min())), float(np.exp(inside.max()))) if len(inside) else (np.nan, np.nan)
    return {"c": c_hat, "f": float(1 / (1 + np.exp(-th[1]))), "g": float(np.exp(th[2])), "ci95": ci,
            "profile": (np.exp(grid), dl), "nll": float(best.fun), "n": int(len(delta))}


def x_crossings(rods, knots, min_arm_nm=5.0, tol_px=0.5):
    """X crossings: two centre lines intersect and both continue >= min_arm_nm on both sides
    (a fibril passing over another, not a branch or an end). Depth of both at the crossing."""
    from scipy.spatial import cKDTree
    from .. import config as C
    from .data import spline_basis
    px = C.RECON_PIXEL_NM
    pts, own, sl = [], [], []
    for k, r in enumerate(rods):
        pts.append(r.line_px)
        own.append(np.full(len(r.line_px), k))
        sl.append(np.arange(len(r.line_px)) * C.RECON_RESAMPLE_PX * px)
    P, O, SL = np.vstack(pts), np.concatenate(own), np.concatenate(sl)
    pairs = cKDTree(P).query_pairs(tol_px, output_type="ndarray")
    pairs = pairs[O[pairs[:, 0]] != O[pairs[:, 1]]]
    out = {}
    for a, b in pairs:
        ka, kb = int(O[a]), int(O[b])
        key = (min(ka, kb), max(ka, kb))
        if key in out:
            continue
        ra, rb = rods[ka], rods[kb]
        sa, sb = SL[a], SL[b]
        if min(sa, ra.length_nm - sa) < min_arm_nm or min(sb, rb.length_nm - sb) < min_arm_nm:
            continue
        za = float(spline_basis(ra.knots_s_nm, np.array([ra.knots_s_nm[0] + sa])) @ knots[ka, :ra.n_knots])
        zb = float(spline_basis(rb.knots_s_nm, np.array([rb.knots_s_nm[0] + sb])) @ knots[kb, :rb.n_knots])
        out[key] = {"rods": key, "z": (za, zb) if ka < kb else (zb, za), "point_px": P[a].tolist()}
    return list(out.values())
