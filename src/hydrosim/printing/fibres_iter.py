"""
Iterative fibre reconstruction from the joint BSE + SE depth fit (user, 2026-10-15): as few fibres as possible, every
fibre between FIBRE_MIN_NM and FIBRE_MAX_NM long, FIBRE_ITERATIONS iterations, residuals recorded per iteration.

One iteration:
 1. link   the current units (fibres of the last iteration + the reservoir of short pieces) into chains with
           fibrils.link (direction, lateral offset, depth step, distance), thresholds relaxed per iteration
           (FIBRE_LINK_SCHEDULE: link distance factor, minimum cos, depth step);
 2. length chains shorter than FIBRE_MIN_NM are not drawn but kept in the reservoir (they come back when a later
           link makes them part of a long enough fibre); chains longer than FIBRE_MAX_NM are split into equal parts;
 3. fit    every fibre is one rod with one depth knot per FIBRE_KNOT_NM (natural cubic spline), start values from
           the depth along the chain; joint BSE + SE fit (recon/joint.py) of depths, widths, renderers, q, backgrounds;
 4. prune  a fibre is removed (to the reservoir) when hiding it raises F by less than the BIC penalty
           0.5 (n_knots + 1) ln(n_bins_BSE + n_bins_SE); refit;
 5. record F, chi2 per profile bin and NCC of both images, number and lengths of the fibres.
Hiding a fibre = pushing its depth below the visible limit (it neither shines nor covers anything).
The profile bins of the objective exist only around the fibres that are modelled, so chi2 per bin is measured on
different pixels in every iteration; residual_stats on fixed_mask (all segments of iteration 0) and on the whole image
is the comparable measure. Variant 'tails' (extend_to_min): pieces < FIBRE_MIN_NM are kept as fibres of the minimum
length whose prolongation the fit may put below the visible limit or that continue outside the image.
"""
from __future__ import annotations

import math

import numpy as np
import torch

from .. import config as C
from hydrosim.recon import data, fibrils as FB, renderer_sparse as SP
from hydrosim.printing import joint as JT
import hydrosim.recon.backend_full as B


def chain_units(units, link, accept=None):
    """units: list of dicts {xy_px (N x 2), z (N)}; returns chains as lists of (unit, reversed)."""
    class U:                                                     # duck type of data.Rod for fibrils.link
        def __init__(self, xy):
            self.line_px = xy
    rods = [U(u["xy_px"]) for u in units]
    z_lines = [u["z"] for u in units]
    sd = np.full(len(units), C.RECON_FULL_SYS_SD_NM)
    fibs, _, n_links = FB.link(rods, z_lines, sd, link_px=link[0] * C.RECON_FIB_LINK_PX, cos_min=link[1], dz_nm=link[2], accept=accept)
    out = []
    for fib in fibs:
        xs, zs = [], []
        for k, rev in fib:
            p, z = units[k]["xy_px"], units[k]["z"]
            if rev:
                p, z = p[::-1], z[::-1]
            if xs:
                a, b = xs[-1][-1], p[0]
                n = int(np.ceil(np.linalg.norm(b - a) / 0.5))
                if n > 1:
                    t = np.arange(1, n) / n
                    xs.append(a + np.outer(t, b - a))
                    zs.append(zs[-1][-1] + t * (z[0] - zs[-1][-1]))
            xs.append(p)
            zs.append(z)
        out.append({"xy_px": np.vstack(xs), "z": np.concatenate(zs), "members": [k for k, _ in fib]})
    return out, n_links


def bright_bridge(image, rel, smooth_px=2.0, end_px=6.0, quantile=0.1):
    """Acceptance test for a link (decided by user, 2026-11-12: a gap is bridged only where the image along the bridge is
    bright, i.e. the fibril runs UNDER another one; a fibril crossing a dark pore would be visible). Returns
    accept(a, b): the `quantile` of the smoothed image (Gaussian sd smooth_px) along the straight line a-b must be at least
    rel x the lower of the two end brightnesses (mean of the smoothed image within end_px of each end point)."""
    from scipy import ndimage as ndi
    sm = ndi.gaussian_filter(np.asarray(image, float), smooth_px)
    h, w = sm.shape

    def at(p):
        return ndi.map_coordinates(sm, [np.clip(p[:, 1], 0, h - 1), np.clip(p[:, 0], 0, w - 1)], order=1, mode="nearest")

    def disc(p):
        yy, xx = np.mgrid[-int(end_px):int(end_px) + 1, -int(end_px):int(end_px) + 1]
        m = xx ** 2 + yy ** 2 <= end_px ** 2
        return float(at(np.column_stack([p[0] + xx[m], p[1] + yy[m]])).mean())

    def accept(a, b):
        a, b = np.asarray(a, float), np.asarray(b, float)
        n = max(int(np.ceil(np.linalg.norm(b - a) * 2)), 2)
        t = np.linspace(0.0, 1.0, n)[:, None]
        return float(np.quantile(at(a + t * (b - a)), quantile)) >= rel * min(disc(a), disc(b))
    return accept


def length_nm(xy_px, px_nm):
    return float(np.sum(np.hypot(*np.diff(xy_px, axis=0).T)) * px_nm)


def split_long(chain, px_nm, max_nm):
    L = length_nm(chain["xy_px"], px_nm)
    if L <= max_nm:
        return [chain]
    n = int(math.ceil(L / max_nm))
    a = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(chain["xy_px"], axis=0).T))]) * px_nm
    cuts = np.searchsorted(a, np.linspace(0, a[-1], n + 1)[1:-1])
    return [{"xy_px": xy, "z": z, "members": chain["members"]}
            for xy, z in zip(np.split(chain["xy_px"], cuts), np.split(chain["z"], cuts)) if len(xy) >= 2]


def extend_to_min(chain, px_nm, min_nm, shape, z_deep):
    """Variant 'tails' (PROPOSED reading of the length rule): a piece shorter than min_nm is the visible part of a
    fibre that is at least min_nm long. Both ends are prolonged straight along their end direction by half of the
    missing length; the prolongation stops at the image border (the fibre continues outside the field of view, that
    part is counted but not drawn). Start depth of a prolongation: linear from the end depth to z_deep (the fit decides
    whether the image wants it visible or below the visible limit). Returns the chain with the drawn line and
    'assumed_nm' = drawn length + length outside the image."""
    xy, z = np.asarray(chain["xy_px"], float), np.asarray(chain["z"], float)
    L = length_nm(xy, px_nm)
    if L >= min_nm:
        return dict(chain, assumed_nm=L)
    h, w = shape
    tol = C.RECON_BORDER_PX
    half_px = 0.5 * (min_nm - L) / px_nm
    n_dir = max(2, min(len(xy) - 1, int(round(C.RECON_FIB_DIR_NM / px_nm / 0.5))))
    parts, outside = [], 0.0
    for end in (0, 1):
        p = xy[0] if end == 0 else xy[-1]
        q = xy[min(n_dir, len(xy) - 1)] if end == 0 else xy[max(-n_dir - 1, -len(xy))]
        d = p - q
        d = d / max(np.linalg.norm(d), 1e-9)
        lim = []                                               # distance to the border band along d
        for k, hi in ((0, w - 1), (1, h - 1)):
            if d[k] > 1e-9:
                lim.append((hi - tol - p[k]) / d[k])
            elif d[k] < -1e-9:
                lim.append((tol - p[k]) / d[k])
        t_max = max(0.0, min(lim)) if lim else half_px
        t_len = min(half_px, t_max)
        outside += (half_px - t_len) * px_nm
        n = int(np.ceil(t_len / 0.5))
        t = np.arange(1, n + 1) / max(n, 1) * t_len if n else np.zeros(0)
        z_end = z[0] if end == 0 else z[-1]
        zt = z_end + (z_deep - z_end) * (t / max(half_px, 1e-9))
        parts.append((p + np.outer(t, d), zt))
    (x0, z0), (x1, z1) = parts
    xy2 = np.vstack([x0[::-1], xy, x1])
    z2 = np.concatenate([z0[::-1], z, z1])
    return dict(chain, xy_px=xy2, z=z2, assumed_nm=length_nm(xy2, px_nm) + outside)


def fixed_mask(rods, shape):
    """Fixed yardstick for all iterations: pixels closer than RECON_PROFILE_HALF_NM to any of the given rods (the
    segments of iteration 0 = every fibril piece found in the image), without the smoothing border."""
    m = np.zeros(shape[0] * shape[1], bool)
    for r in rods:
        sel = ((np.abs(r.d_nm) < C.RECON_PROFILE_HALF_NM) & (r.s_nm >= r.knots_s_nm[0]) & (r.s_nm <= r.knots_s_nm[-1])
               & (r.u0_nm >= 0) & (r.u1_nm >= 0))
        m[r.pix[sel]] = True                                   # the profile-bin band of the objective
    b = int(np.ceil(3 * C.RECON_SMOOTH_PX))
    m = m.reshape(shape)
    m[:b], m[-b:], m[:, :b], m[:, -b:] = False, False, False, False
    return m


def residual_stats(img, sim, noise, masks):
    """Model-independent residual measure, the same pixels in every iteration: chi2 per pixel
    (img - sim)^2 / var with var = noise.var(gaussian_filter(img, 2)) (as SparseImage, independent of the model) and the
    NCC of the smoothed images, for each named boolean mask. Returns ({name: {chi2_px, ncc, n_px}}, normalised residual)."""
    from scipy import ndimage as ndi
    var = noise.var(ndi.gaussian_filter(img, 2.0))
    r = (img - sim) / np.sqrt(var)
    so, sm = ndi.gaussian_filter(img, C.RECON_SMOOTH_PX), ndi.gaussian_filter(sim, C.RECON_SMOOTH_PX)
    out = {}
    for name, m in masks.items():
        o, s = so[m] - so[m].mean(), sm[m] - sm[m].mean()
        out[name] = {"chi2_px": float(np.mean(r[m] ** 2)), "ncc": float((o * s).sum() / np.sqrt((o * o).sum() * (s * s).sum())),
                     "n_px": int(m.sum())}
    return out, r


def build_fibre_rods(chains, shape, px_nm):
    """data.Rod per fibre with one knot per FIBRE_KNOT_NM; start knots by least squares to the chain depth."""
    rods, knots0 = [], []
    for k, ch in enumerate(chains):
        L = length_nm(ch["xy_px"], px_nm)
        nk = int(np.clip(round(L / C.FIBRE_KNOT_NM) + 1, 2, C.FIBRE_MAX_KNOTS))
        r = data.build_rod(0, k, ch["xy_px"], shape, px_nm, window_nm=C.RECON_FULL_ENTRY_NM, n_knots=nk)
        a = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(ch["xy_px"], axis=0).T))]) * px_nm
        B = data.spline_basis(r.knots_s_nm, r.knots_s_nm[0] + np.clip(a, 0, r.length_nm))
        kn, *_ = np.linalg.lstsq(B, ch["z"], rcond=None)
        rods.append(r)
        knots0.append(kn)
    return rods, knots0


def fibre_units(rods, knots):
    """Current fibres as linkable units: centre line (px) and depth along it (fit frame)."""
    units = []
    for k, r in enumerate(rods):
        z = r.basis_line @ knots[k, :r.n_knots]
        idx = np.linspace(0, len(r.line_px) - 1, len(z)).astype(int)
        units.append({"xy_px": r.line_px[idx], "z": z})
    return units


def metrics(fit: JT.JointFit, rods, px_nm):
    F_, cb, cs, sb, ss = fit.evaluate()
    L = np.array([r.length_nm for r in rods])
    return {"F": F_, "chi2_bin_bse": cb["chi2_per_bin"], "chi2_bin_se": cs["chi2_per_bin"], "ncc_bse": cb["ncc"],
            "ncc_se": cs["ncc"], "S_bse": cb["S"], "S_se": cs["S"], "n_fibres": len(rods), "length_total_um": float(L.sum() / 1000),
            "length_median_nm": float(np.median(L)), "length_min_nm": float(L.min()), "length_max_nm": float(L.max()),
            "n_bins": int(cb["n_bins"] + cs["n_bins"]), "q": fit.q}


def make_fit(img_b, img_s, noise_b, noise_s, rods, knots0, state, eta0=None):
    si_b, si_s = SP.SparseImage(img_b, rods, noise_b), SP.SparseImage(img_s, rods, noise_s)
    kn = torch.zeros((si_b.R, si_b.K), dtype=B.DT, device=B.DEVICE)
    for k, v in enumerate(knots0):
        kn[k, :len(v)] = torch.as_tensor(v, dtype=B.DT)
    eta = torch.zeros(si_b.R, dtype=B.DT, device=B.DEVICE) if eta0 is None else torch.as_tensor(eta0, dtype=B.DT, device=B.DEVICE)
    return JT.JointFit(si_b, si_s, C.RECON_FULL_LAW, kn, state["bg_b"].clone(), state["bg_s"].clone(), eta,
                       gu_b=state["gu_b"].clone(), gu_s=state["gu_s"].clone(), q=state["q"], fit_globals=True, fit_eta=True, vis=True)


def prune(fit: JT.JointFit, rods, n_bins, log=print):
    """Delta F of hiding each fibre; returns indices to keep and the deltas."""
    from hydrosim.recon import model as M
    D_hide = 3.0 * M.scale(C.RECON_FULL_LAW)
    x = fit.pack()
    F0 = float(fit.objective(x).detach())
    kn = fit.knots.clone()
    dF = np.zeros(len(rods))
    with torch.no_grad():
        for k in range(len(rods)):
            fit.knots = kn.clone()
            fit.knots[k, :rods[k].n_knots] = D_hide
            dF[k] = float(fit.objective(fit.pack())) - F0
    fit.knots = kn
    pen = np.array([0.5 * (r.n_knots + 1) * math.log(n_bins) for r in rods])
    keep = dF >= pen
    log(f"    prune: {int((~keep).sum())} of {len(rods)} fibres below the BIC penalty (median dF {np.median(dF):.0f}, penalty ~{np.median(pen):.0f})")
    return keep, dF, pen
