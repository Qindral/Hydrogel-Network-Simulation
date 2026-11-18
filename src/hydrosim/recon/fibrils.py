"""
Fibrils from rod segments: segments end at junctions and gaps (centerlines.py); here segments whose
ends face each other are joined when direction AND depth continue, which the 2D linking could not
use. A fibril passing over a crossing keeps its depth, the fibril passing under it keeps its own.

Link criteria for two segment ends a, b (all RECON_FIB_*):
  distance <= LINK_PX, ends anti-parallel within acos(COS), each end in front of the other,
  lateral offset <= 4 px + 0.2 distance, depth step |z_a - z_b| <= max(DZ_NM, 2 sqrt(sd_a^2 + sd_b^2)).
Cost = (1 - cos) / (1 - COS) + (dz / dz_max)^2 + distance / LINK_PX; greedy, lowest cost first, every
end used once.

Persistence length from the tangent correlation along the fibrils (contour step 1 nm, tangents over
2 nm): 3D (x, y and z in the estimated depth scale) <t(s) . t(s + ds)> = A exp(-ds / Lp), and the 2D
projection, which for a chain lying flat (CPT-collapsed) follows A exp(-ds / (2 Lp)). Fit of ln <cos>
with intercept (A absorbs centre-line noise) on 2 nm < ds <= FIT_NM, bootstrap over fibrils.
"""
from __future__ import annotations

import numpy as np

from .. import config as C


def rod_ends(rods, z_lines, sd, n_dir=None):
    """End points (px), outward unit directions (over RECON_FIB_DIR_NM) and depths (nm) of every rod."""
    if n_dir is None:
        n_dir = max(int(round(C.RECON_FIB_DIR_NM / C.RECON_PIXEL_NM / C.RECON_RESAMPLE_PX)), 4)
    ends = []
    for k, (r, z) in enumerate(zip(rods, z_lines)):
        L = r.line_px
        m = min(n_dir, len(L) - 1)
        for side in (0, 1):
            p = L[0] if side == 0 else L[-1]
            q = L[m] if side == 0 else L[-1 - m]
            d = p - q
            d = d / max(np.linalg.norm(d), 1e-9)
            ends.append((k, side, p, d, float(z[0] if side == 0 else z[-1]), float(sd[k])))
    return ends


def link(rods, z_lines, sd, link_px=None, cos_min=None, dz_nm=None, accept=None):
    """accept: optional function (end point a, end point b) -> bool (px, x y); a candidate link is dropped where it
    returns False (fibres_iter.bright_bridge: the gap must be covered by something at least as bright as the ends)."""
    link_px = C.RECON_FIB_LINK_PX if link_px is None else link_px
    cos_min = C.RECON_FIB_COS if cos_min is None else cos_min
    dz_nm = C.RECON_FIB_DZ_NM if dz_nm is None else dz_nm
    ends = rod_ends(rods, z_lines, sd)
    P = np.array([e[2] for e in ends])
    from scipy.spatial import cKDTree
    tree = cKDTree(P)
    cand = []
    for i, j in tree.query_pairs(link_px):
        ka, sa, pa, da, za, sda = ends[i]
        kb, sb, pb, db, zb, sdb = ends[j]
        if ka == kb:
            continue
        gap = pb - pa
        dist = float(np.linalg.norm(gap))
        cos = -float(da @ db)
        if cos < cos_min or da @ gap < -2.0 or db @ (-gap) < -2.0:
            continue
        if abs(da[0] * gap[1] - da[1] * gap[0]) > C.RECON_FULL_LATERAL_PX + 0.2 * dist:
            continue
        if accept is not None and not accept(pa, pb):
            continue
        dz_max = max(dz_nm, 2.0 * np.hypot(sda, sdb))
        dz = abs(za - zb)
        if dz > dz_max:
            continue
        cost = (1 - cos) / (1 - cos_min) + (dz / dz_max) ** 2 + dist / link_px
        cand.append((cost, i, j))
    partner, used = {}, set()
    for cost, i, j in sorted(cand):
        if i in used or j in used:
            continue
        used |= {i, j}
        partner[(ends[i][0], ends[i][1])] = (ends[j][0], ends[j][1])
        partner[(ends[j][0], ends[j][1])] = (ends[i][0], ends[i][1])
    # chains of rods
    fibrils, done = [], set()
    for k in range(len(rods)):
        if k in done:
            continue
        cur, side = k, 0
        seen = {k}
        while (cur, side) in partner:                       # walk to one end
            nk, ns = partner[(cur, side)]
            if nk in seen:
                break
            seen.add(nk)
            cur, side = nk, 1 - ns
        seq, visit = [], set()
        enter = side
        while True:
            visit.add(cur)
            seq.append((cur, enter == 1))                    # reversed if we enter at its end 1
            exit_side = 1 - enter
            if (cur, exit_side) not in partner:
                break
            nk, ns = partner[(cur, exit_side)]
            if nk in visit:
                break
            cur, enter = nk, ns
        done |= visit
        fibrils.append(seq)
    return fibrils, len(cand), len(partner) // 2


def fibril_geometry(fib, rods, z_lines, px_nm):
    """Polyline (x, y in nm) and depth along a fibril, gaps filled linearly."""
    xs, zs = [], []
    for k, rev in fib:
        r = rods[k]
        z = z_lines[k]
        idx = np.linspace(0, len(r.line_px) - 1, len(z)).astype(int)
        p = r.line_px[idx] * px_nm
        if rev:
            p, z = p[::-1], z[::-1]
        if xs:
            a, b = xs[-1][-1], p[0]
            za, zb = zs[-1][-1], z[0]
            n = int(np.ceil(np.linalg.norm(b - a) / 0.5))
            if n > 1:
                t = np.arange(1, n) / n
                xs.append(a + np.outer(t, b - a))
                zs.append(za + t * (zb - za))
        xs.append(p)
        zs.append(z)
    return np.vstack(xs), np.concatenate(zs)


def resample_3d(xy, z, step):
    P = np.column_stack([xy, z])
    seg = np.linalg.norm(np.diff(P, axis=0), axis=1)
    s = np.concatenate([[0], np.cumsum(seg)])
    if s[-1] < 2 * step:
        return None
    t = np.arange(0, s[-1], step)
    return np.column_stack([np.interp(t, s, P[:, i]) for i in range(3)])


def tangent_correlation(curves, step=1.0, tan_nm=2.0, max_ds=60.0, dims=3):
    """Mean <t(s).t(s + ds)> over all curves (list of N x 3 arrays sampled every `step` nm)."""
    nlag = int(max_ds / step)
    num = np.zeros(nlag + 1)
    cnt = np.zeros(nlag + 1)
    h = max(int(round(tan_nm / step / 2)), 1)
    per_curve = []
    for P in curves:
        Q = P[:, :dims]
        if len(Q) < 2 * h + 3:
            per_curve.append((np.zeros(nlag + 1), np.zeros(nlag + 1)))
            continue
        t = Q[2 * h:] - Q[:-2 * h]
        t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-12)
        n_c = np.zeros(nlag + 1)
        c_c = np.zeros(nlag + 1)
        for lag in range(min(nlag, len(t) - 1) + 1):
            v = np.sum(t[:len(t) - lag] * t[lag:], axis=1)
            n_c[lag] = v.sum()
            c_c[lag] = len(v)
        per_curve.append((n_c, c_c))
        num += n_c
        cnt += c_c
    return np.arange(nlag + 1) * step, num / np.maximum(cnt, 1), per_curve


def persistence(curves, dims, fit_nm=None, n_boot=200, seed=0, tan_nm=2.0):
    """Lp from ln<cos> = ln A - ds / (a Lp) on tan_nm < ds <= fit_nm; a = 1 (3D), 2 (2D, chain lying
    flat). The intercept A < 1 absorbs the decorrelation by noise of the centre lines at the
    smallest separations, which a fit through the origin would read as bending."""
    fit_nm = C.RECON_FIB_FIT_NM if fit_nm is None else fit_nm
    ds, corr, per = tangent_correlation(curves, dims=dims)
    a = 1.0 if dims == 3 else 2.0
    sel = (ds > tan_nm) & (ds <= fit_nm)

    def lp_of(num, cnt):
        cc = num / np.maximum(cnt, 1)
        ok = sel & (cc > 0.05) & (cnt > 0)
        if ok.sum() < 3:
            return np.nan
        slope = -np.polyfit(ds[ok], np.log(cc[ok]), 1, w=np.sqrt(cnt[ok]))[0]
        return 1.0 / (a * slope) if slope > 0 else np.inf
    nums = np.array([p[0] for p in per])
    cnts = np.array([p[1] for p in per])
    lp = lp_of(nums.sum(0), cnts.sum(0))
    rng = np.random.default_rng(seed)
    boot = []
    for _ in range(n_boot):
        i = rng.integers(0, len(per), len(per))
        boot.append(lp_of(nums[i].sum(0), cnts[i].sum(0)))
    boot = np.asarray(boot)
    boot = boot[np.isfinite(boot)]
    return {"Lp": float(lp), "ci68": (float(np.percentile(boot, 16)), float(np.percentile(boot, 84))) if len(boot) else (np.nan, np.nan),
            "ds": ds, "corr": corr, "dims": dims}
