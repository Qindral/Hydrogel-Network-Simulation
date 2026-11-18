"""
Position of the centre lines: lateral shift of every rod that fits the image best (user, 2026-11-11: "before changing the
renderer we must improve the position of the rods"). For a crop or tile with all its lines (hand-drawn or automatic).

Model of the image, only as much renderer as the position needs (additive Gaussian strokes, no depth, no occlusion):
  I(pixel) = b + sum_k A_k(s) exp(-(d_k - delta_k)^2 / 2 sigma^2) T_k
d_k, s: signed perpendicular distance to and arc length along centre line k (data.build_rod), T_k the end taper of data /
renderer, A_k(s) the amplitude along the rod (the spline basis of the depth knots, data.knot_count), b a constant background,
sigma one apparent width for all rods, delta_k one lateral shift per rod. For given (sigma, delta) the model is linear in
(b, amplitude knots): weighted linear least squares (weights 1 / noise sd); only sigma and the delta_k are searched
(scipy least_squares on the projected residual). Rods shorter than POS_FIT_MIN_LENGTH_NM keep delta = 0 (border pieces: their
shift is not determined), |delta| <= POS_FIT_MAX_SHIFT_NM.

Why not the crest of the local cross profile: tested on the user's crops of image 013 (2026-11-11), following the nearest
brightness or ridge-strength crest vertex by vertex lowered chi2 only where a line was grossly beside an isolated fibril
(crop 3) and raised it in the three other crops (wobble along the rod next to crossings and neighbours, border pieces pulled
away). The shift that minimises chi2 lowers it in all four by construction and is one number per rod.
"""
from __future__ import annotations

import numpy as np
from scipy import optimize
from scipy.special import ndtr

from .. import config as C
from . import data


def design(rods, delta, sigma):
    """Columns [1, basis_kj(s) g_k] of the linear problem for shifts delta (nm) and width sigma (nm)."""
    cols = [np.ones(len(rods[0].d_nm))]
    for r, dl in zip(rods, delta):
        g = np.exp(-0.5 * ((r.d_nm - dl) / sigma) ** 2) * ndtr(r.u0_nm / sigma) * ndtr(r.u1_nm / sigma)
        cols += [r.basis[:, j] * g for j in range(r.n_knots)]
    return np.column_stack(cols)


def shift_line(xy, delta_px):
    """Polyline moved by delta_px along its normal (-t_y, t_x) (the direction of positive d in data.pixel_geometry)."""
    p = data.resample(np.asarray(xy, float), 1.0)
    t = np.gradient(p, axis=0)
    t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
    return p + delta_px * np.column_stack([-t[:, 1], t[:, 0]])


def fit_position(image, lines, var, pixel_nm):
    """lines: list of (x, y) vertex arrays in array coordinates of `image`; var: noise variance per pixel (same shape).
    Returns {"lines": shifted lines, "shift_nm", "free" (rods with a fitted shift), "sigma_nm", "sigma0_nm" (width with
    delta = 0), "chi2_before", "chi2_after" (per pixel; before = delta 0 with its own best sigma), "amplitude": knot values}."""
    img = np.asarray(image, float)
    rods = [data.build_rod(0, k, np.asarray(xy, float), img.shape, pixel_nm) for k, xy in enumerate(lines)]
    w = 1.0 / np.sqrt(np.asarray(var, float).ravel())
    y = img.ravel() * w
    free = np.array([r.length_nm >= C.POS_FIT_MIN_LENGTH_NM for r in rods])
    nf = int(free.sum())

    def solve(x):
        delta = np.zeros(len(rods))
        delta[free] = x[1:]
        X = design(rods, delta, np.exp(x[0])) * w[:, None]
        coef = np.linalg.lstsq(X, y, rcond=None)[0]
        return X @ coef - y, coef, delta
    ls0 = np.log(C.RECON_START["sigma0"])
    lim = (np.log(0.3 * C.RECON_START["sigma0"]), np.log(5.0 * C.RECON_START["sigma0"]))
    r0 = optimize.least_squares(lambda x: solve(np.concatenate([x, np.zeros(nf)]))[0], [ls0], bounds=([lim[0]], [lim[1]]),
                                diff_step=1e-3)
    m = C.POS_FIT_MAX_SHIFT_NM
    r1 = optimize.least_squares(lambda x: solve(x)[0], np.concatenate([r0.x, np.zeros(nf)]),
                                bounds=(np.concatenate([[lim[0]], np.full(nf, -m)]), np.concatenate([[lim[1]], np.full(nf, m)])),
                                diff_step=1e-3, max_nfev=C.POS_FIT_MAX_NFEV)
    res, coef, delta = solve(r1.x)
    amp, i = [], 1
    for r in rods:
        amp.append(coef[i:i + r.n_knots])
        i += r.n_knots
    return {"lines": [shift_line(xy, d / pixel_nm) for xy, d in zip(lines, delta)], "shift_nm": delta, "free": free,
            "sigma_nm": float(np.exp(r1.x[0])), "sigma0_nm": float(np.exp(r0.x[0])),
            "chi2_before": float(np.mean(r0.fun ** 2)), "chi2_after": float(np.mean(res ** 2)), "amplitude": amp,
            "background": float(coef[0])}
