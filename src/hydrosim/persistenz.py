"""
Persistence length of fibril centre lines in 2D and 3D, from the correlation of the direction along the contour, and the selection of
the long, top-lying fibrils (user, 2026-12-15, docs/task_persistenzlaenge.md: "eine Pipeline, die sowohl in 2D als auch in 3D die
Mittellinie der Rods auswertet nach der Persistenzlänge und einen Graphen über die Korrelation der Richtung und der Länge ausgibt";
"für alle Analysen nur auf die langen obenliegenden Fibrillen großer Länge berücksichtigen").

Centre lines: N x 3 arrays (x, y, z nm; z = depth below the surface, larger = deeper), as hydrosim.recon.netzwerke.Network.fibrils.

Selection (select):
  long       xy contour length >= C.LP_MIN_LENGTH_NM;
  top-lying  at its true crossings (the centre lines intersect in xy) the fibril lies below the other one at most C.LP_TOP_MAX_UNDER
             times; below = larger depth, depth = median z within +- C.LP_CROSS_WINDOW_NM of the crossing on each line (crossings);
  complete   both ends at least C.LP_EDGE_NM inside the image field (the length of a fibril cut by the border is not its length).
  Used for Lp: long and top-lying; for the length distribution in addition complete.
Direction correlation (correlation): each line resampled every 1 nm of its arc length (2D: xy arc of the projection; 3D: 3D arc;
  recon/fibrils.resample_3d), tangent = chord over C.LP_TANGENT_NM, <cos theta>(s) = mean of t(s0) . t(s0 + s) over all positions and
  lines (recon/fibrils.tangent_correlation, pairs counted per separation).
Persistence length (fit): ln <cos theta>(s) = ln A - s / (a Lp) with a = 1 in 3D and a = 2 in 2D (a chain lying in a plane), weighted
  least squares (weights sqrt(pair count)) on C.LP_TANGENT_NM < s <= C.LP_FIT_MAX_NM where <cos theta> > 0.05 and at least
  C.LP_MIN_PAIRS pairs; A < 1 takes up the decorrelation by noise of the centre lines at the smallest separations (as
  recon/fibrils.persistence, which fits only up to 40 nm and is kept unchanged for the existing values). 68 % intervals of Lp and of
  the curve: bootstrap over the lines (C.LP_N_BOOT). The 2D value of a 3D chain seen in projection is not its 3D Lp (projection
  shortens bends unevenly); the 2D formula is exact for chains lying flat.
Two further estimators (user, 2026-12-15: "zwei weitere Methoden ...: einmal mit dem mean square end to end distance und mean square
  of deviation to secant midpoints"), on the same resampled lines, all sub-pieces of contour length s of every line:
  MSED  <R^2>(s) = <|r(u + s) - r(u)|^2>; worm-like chain: <R^2> = 2 lam [s - lam (1 - exp(-s / lam))], lam = a Lp (msed_wlc).
  MSMD  <delta^2>(s) = <|r(u + s/2) - (r(u) + r(u + s)) / 2|^2>, the deviation of the contour midpoint from the midpoint of the secant;
        exactly <delta^2>(s) = <R^2>(s/2) - <R^2>(s) / 4 (delta = (A - B) / 2 with A, B the two half-chords, <A.B> from <R^2>(s)),
        -> s^3 / (24 lam) for s << lam, i.e. s^3 / (48 Lp) for a chain lying flat (msmd_wlc). Sensitive to Lp where the chain is
        hardly bent (s < Lp), where MSED ~ s^2 is not.
  Both fitted on the log scale with a noise constant c >= 0 (msed, msmd; all_methods gives all three estimators in 2D and 3D);
  uncertainty of Lp: 68 % interval (ci68) and standard deviation (sd) of the bootstrap over the lines.
2D equilibration test (angle_kurtosis, as Easyworm2): kurtosis of the change of the 2D tangent angle over s; 3 for chains lying flat,
  >> 3 at small s for 3D chains seen in projection.
Export for Easyworm (easyworm_matrices, write_easyworm; user, 2026-12-15: "könntest du das mit Easyworm analysieren"): the "_ew1.mat"
  of Easyworm1 (Lamour et al. 2014, github.com/ubc-msl/easyworm), re-implemented here, for Easyworm2 (needs MATLAB or MATLAB Runtime).
  Fit (fit_model): Lp and an additive constant c >= 0 (positional noise of the centre lines adds a constant to both quantities, as A in
  the correlation fit), least squares on ln(model + c) - ln(data), weights sqrt(pair count), C.LP_TANGENT_NM < s <= C.LP_FIT_MAX_NM,
  at least C.LP_MIN_PAIRS pieces; bootstrap over the lines as above (msed, msmd).
Graph (figure): <cos theta> (figure), <R^2> (MSED) or <delta^2> (MSMD, log-log) against the separation s along the contour, 2D and 3D in
  one axis, data with 68 % band, fit over its range, Lp in the legend; PDF (style guide via hydrosim.plotting).
Tests: tests/test_validation.py::test_persistenz_known_answer (worm-like chains of known Lp in 2D and 3D, crossing order of three lines),
  ::test_persistenz_msed_msmd_known_answer (closed forms against numerical integration, worm-like chains in 2D and 3D).
"""
from __future__ import annotations

from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

from . import config as C
from .recon import fibrils as FB


def _arc(q, cols=2):
    q = np.asarray(q, float)
    return np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(q[:, :cols], axis=0), axis=1))]


def length_xy(q):
    return float(_arc(q, 2)[-1])


def length_3d(q):
    return float(_arc(q, 3)[-1])


def _resample_xy(q, step):
    q = np.asarray(q, float)
    a = _arc(q, 2)
    if a[-1] <= 0:
        return q[:1], np.zeros(1)
    t = np.unique(np.r_[np.arange(0, a[-1], step), a[-1]])
    return np.column_stack([np.interp(t, a, q[:, i]) for i in range(q.shape[1])]), t


# ── selection ──
def crossings(lines, window_nm=None, step=1.0, merge_nm=3.0):
    """True xy crossings between different centre lines (N x 3): segments of the lines resampled every `step` nm that intersect.
    Returns per line a list of dicts {s: arc position nm, z_self, z_other (median depth within +- window_nm), other: index};
    crossings of the same pair closer than merge_nm along the line count once."""
    window_nm = C.LP_CROSS_WINDOW_NM if window_nm is None else window_nm
    R, S = [], []
    for q in lines:
        r, t = _resample_xy(q, step)
        R.append(r)
        S.append(t)
    A, B, ID, K = [], [], [], []
    for k, r in enumerate(R):
        if len(r) < 2:
            continue
        A.append(r[:-1, :2])
        B.append(r[1:, :2])
        ID.append(np.full(len(r) - 1, k))
        K.append(np.arange(len(r) - 1))
    out = {k: [] for k in range(len(lines))}
    if not A:
        return out
    A, B, ID, K = np.vstack(A), np.vstack(B), np.concatenate(ID), np.concatenate(K)
    M = 0.5 * (A + B)
    pairs = cKDTree(M).query_pairs(1.01 * step, output_type="ndarray")
    if len(pairs) == 0:
        return out
    pairs = pairs[ID[pairs[:, 0]] != ID[pairs[:, 1]]]
    found = defaultdict(list)
    for a, b in pairs:
        p, r_ = A[a], B[a] - A[a]
        q, s_ = A[b], B[b] - A[b]
        den = r_[0] * s_[1] - r_[1] * s_[0]
        if abs(den) < 1e-12:
            continue
        d = q - p
        t1 = (d[0] * s_[1] - d[1] * s_[0]) / den
        t2 = (d[0] * r_[1] - d[1] * r_[0]) / den
        if not (0.0 <= t1 <= 1.0 and 0.0 <= t2 <= 1.0):
            continue
        i, j, ki, kj = ID[a], ID[b], K[a], K[b]
        si, sj = S[i][ki] + t1 * (S[i][ki + 1] - S[i][ki]), S[j][kj] + t2 * (S[j][kj + 1] - S[j][kj])
        if i > j:
            i, j, si, sj = j, i, sj, si
        found[(i, j)].append((si, sj))
    for (i, j), lst in found.items():
        lst.sort()
        kept = []
        for si, sj in lst:
            if kept and abs(si - kept[-1][0]) < merge_nm:
                continue
            kept.append((si, sj))
        for si, sj in kept:
            zi = float(np.median(R[i][np.abs(S[i] - si) <= window_nm, 2]))
            zj = float(np.median(R[j][np.abs(S[j] - sj) <= window_nm, 2]))
            out[i].append({"s": si, "z_self": zi, "z_other": zj, "other": j})
            out[j].append({"s": sj, "z_self": zj, "z_other": zi, "other": i})
    return out


def select(lines, field, min_length_nm=None, max_under=None, edge_nm=None, window_nm=None):
    """Per line: xy and 3D length, crossings, times below, flags long / top / complete / selected (= long and top).
    field = (x0, x1, y0, y1) nm of the image field."""
    min_length_nm = C.LP_MIN_LENGTH_NM if min_length_nm is None else min_length_nm
    max_under = C.LP_TOP_MAX_UNDER if max_under is None else max_under
    edge_nm = C.LP_EDGE_NM if edge_nm is None else edge_nm
    cr = crossings(lines, window_nm)
    x0, x1, y0, y1 = field
    rows = []
    for k, q in enumerate(lines):
        q = np.asarray(q, float)
        ends = q[[0, -1], :2]
        inner = np.min(np.c_[ends[:, 0] - x0, x1 - ends[:, 0], ends[:, 1] - y0, y1 - ends[:, 1]])
        n_under = sum(c["z_self"] > c["z_other"] for c in cr[k])
        Lxy = length_xy(q)
        rows.append({"index": k, "length_xy_nm": Lxy, "length_3d_nm": length_3d(q), "n_crossings": len(cr[k]), "n_under": int(n_under),
                     "z_median_nm": float(np.median(q[:, 2])), "end_margin_nm": float(inner),
                     "long": bool(Lxy >= min_length_nm), "top": bool(n_under <= max_under), "complete": bool(inner >= edge_nm)})
    for r in rows:
        r["selected"] = bool(r["long"] and r["top"])
    return rows


# ── direction correlation and persistence length ──
def curves_for(lines, dims, step=1.0):
    """Lines resampled every `step` nm of their arc (2D: xy projection, 3D: 3D arc); lines shorter than 2 steps are dropped."""
    out = []
    for q in lines:
        q = np.asarray(q, float)
        z = q[:, 2] if dims == 3 else np.zeros(len(q))
        r = FB.resample_3d(q[:, :2], z, step)
        if r is not None and len(r) >= 5:
            out.append(r)
    return out


def correlation(lines, dims, max_ds=None, tan_nm=None, step=1.0):
    """<cos theta>(s) of the lines: separations s, mean, pair count, per-line sums (n_lines x n_s) and counts."""
    max_ds = C.LP_PLOT_MAX_NM if max_ds is None else max_ds
    tan_nm = C.LP_TANGENT_NM if tan_nm is None else tan_nm
    cs = curves_for(lines, dims, step)
    ds, corr, per = FB.tangent_correlation(cs, step=step, tan_nm=tan_nm, max_ds=max_ds, dims=dims)
    nums = np.array([p[0] for p in per]) if per else np.zeros((0, len(ds)))
    cnts = np.array([p[1] for p in per]) if per else np.zeros((0, len(ds)))
    return {"ds": ds, "corr": corr, "count": cnts.sum(0), "nums": nums, "cnts": cnts, "n_lines": len(cs)}


def _fit(ds, num, cnt, a, lo, hi, min_pairs):
    cc = num / np.maximum(cnt, 1)
    ok = (ds > lo) & (ds <= hi) & (cnt >= min_pairs) & (cc > 0.05)
    if ok.sum() < 3:
        return np.nan, np.nan
    slope, icpt = np.polyfit(ds[ok], np.log(cc[ok]), 1, w=np.sqrt(cnt[ok]))
    slope = -slope
    return (1.0 / (a * slope) if slope > 0 else np.inf), float(np.exp(icpt))


def persistence(lines, dims, fit_max_nm=None, max_ds=None, tan_nm=None, min_pairs=None, n_boot=None, seed=0):
    """Correlation of the direction and its persistence-length fit (module docstring); dict with Lp, A, ci68, curve and band."""
    fit_max_nm = C.LP_FIT_MAX_NM if fit_max_nm is None else fit_max_nm
    tan_nm = C.LP_TANGENT_NM if tan_nm is None else tan_nm
    min_pairs = C.LP_MIN_PAIRS if min_pairs is None else min_pairs
    n_boot = C.LP_N_BOOT if n_boot is None else n_boot
    a = 1.0 if dims == 3 else 2.0
    co = correlation(lines, dims, max_ds, tan_nm)
    ds, nums, cnts = co["ds"], co["nums"], co["cnts"]
    res = {"method": "cos", "dims": dims, "a": a, "n_lines": co["n_lines"], "ds": ds, "corr": co["corr"], "count": co["count"],
           "fit_range_nm": [tan_nm, fit_max_nm], "Lp": np.nan, "A": np.nan, "ci68": (np.nan, np.nan),
           "band": (np.full(len(ds), np.nan), np.full(len(ds), np.nan))}
    if co["n_lines"] < 2:
        return res
    lp, A = _fit(ds, nums.sum(0), cnts.sum(0), a, tan_nm, fit_max_nm, min_pairs)
    rng = np.random.default_rng(seed)
    boot, curves = [], []
    for _ in range(n_boot):
        i = rng.integers(0, len(nums), len(nums))
        n_, c_ = nums[i].sum(0), cnts[i].sum(0)
        boot.append(_fit(ds, n_, c_, a, tan_nm, fit_max_nm, min_pairs)[0])
        curves.append(n_ / np.maximum(c_, 1))
    boot = np.asarray(boot)
    boot = boot[np.isfinite(boot)]
    curves = np.asarray(curves)
    res.update({"Lp": float(lp), "A": A,
                "ci68": (float(np.percentile(boot, 16)), float(np.percentile(boot, 84))) if len(boot) else (np.nan, np.nan),
                "band": (np.percentile(curves, 16, axis=0), np.percentile(curves, 84, axis=0))})
    return res


def summary(res):
    """JSON-ready numbers of a persistence() result."""
    formula = {"cos": f"<cos theta> = A exp(-s / ({res['a']:g} Lp))",
               "msed": f"<R^2> = 2 lam [s - lam (1 - exp(-s / lam))] + c, lam = {res['a']:g} Lp",
               "msmd": f"<delta^2> = <R^2>(s/2) - <R^2>(s)/4 + c, lam = {res['a']:g} Lp"}[res.get("method", "cos")]
    return {"method": res.get("method", "cos"), "dims": res["dims"], "n_lines": res["n_lines"], "Lp_nm": res["Lp"],
            "Lp_ci68_nm": list(res["ci68"]), "Lp_sd_nm": res.get("sd"), "A": res.get("A"), "c_nm2": res.get("c"), "fit_range_nm": res["fit_range_nm"],
            "formula": formula}


def table(res):
    """Rows (s, <cos>, band, pairs) of a persistence() result for a CSV."""
    lo, hi = res["band"]
    key = {"cos": "cos", "msed": "R2_nm2", "msmd": "delta2_nm2"}[res.get("method", "cos")]
    return [{"method": res.get("method", "cos"), "s_nm": float(s), f"{key}_mean": float(c), f"{key}_p16": float(l),
             f"{key}_p84": float(h), "pairs": int(n)}
            for s, c, l, h, n in zip(res["ds"], res["corr"], lo, hi, res["count"]) if n > 0]


# ── mean square end-to-end distance (MSED) and midpoint deviation from the secant (MSMD) ──
def msed_wlc(s, lp, dims):
    """<R^2>(s) of a worm-like chain (nm^2): 2 lam [s - lam (1 - exp(-s / lam))], lam = 2 Lp in 2D, Lp in 3D."""
    lam = (2.0 if dims == 2 else 1.0) * lp
    s = np.asarray(s, float)
    return 2.0 * lam * (s - lam * (-np.expm1(-s / lam)))


def msmd_wlc(s, lp, dims):
    """<delta^2>(s) of a worm-like chain (nm^2): <R^2>(s/2) - <R^2>(s)/4; s^3 / (48 Lp) for s << Lp in 2D, s^3 / (24 Lp) in 3D."""
    s = np.asarray(s, float)
    return msed_wlc(0.5 * s, lp, dims) - 0.25 * msed_wlc(s, lp, dims)


def distances(lines, dims, max_ds=None, step=1.0):
    """Per line the sums and counts of |r(u + s) - r(u)|^2 and of |r(u + s/2) - (r(u) + r(u + s)) / 2|^2 (even s / step only) over all
    positions u, lines resampled every `step` nm of their arc (curves_for)."""
    max_ds = C.LP_PLOT_MAX_NM if max_ds is None else max_ds
    nlag = int(max_ds / step)
    cs = curves_for(lines, dims, step)
    r2n, r2c, d2n, d2c = (np.zeros((len(cs), nlag + 1)) for _ in range(4))
    for i, P in enumerate(cs):
        Q = P[:, :dims]
        n = len(Q)
        for k in range(1, min(nlag, n - 1) + 1):
            d = Q[k:] - Q[:-k]
            r2n[i, k] = np.sum(d * d)
            r2c[i, k] = len(d)
            if k % 2 == 0:
                m = k // 2
                e = Q[m:n - m] - 0.5 * (Q[:n - k] + Q[k:])
                d2n[i, k] = np.sum(e * e)
                d2c[i, k] = len(e)
    return {"ds": np.arange(nlag + 1) * step, "r2": (r2n, r2c), "d2": (d2n, d2c), "n_lines": len(cs)}


def fit_model(ds, num, cnt, model, dims, lo, hi, min_pairs, start=None):
    """Lp and the noise constant c >= 0 of data = model(s, Lp, dims) + c: least squares on the logarithm, weights sqrt(count); starts
    at Lp 30, 100, 300, 1000, 3000 nm (best kept), or only at `start` = (Lp, c) (bootstrap: the full fit)."""
    from scipy.optimize import least_squares
    y = num / np.maximum(cnt, 1)
    ok = (ds > lo) & (ds <= hi) & (cnt >= min_pairs) & (y > 0)
    if ok.sum() < 4:
        return np.nan, np.nan
    s, y, w = ds[ok], y[ok], np.sqrt(cnt[ok])

    def res(p):
        return w * (np.log(model(s, np.exp(p[0]), dims) + p[1] ** 2) - np.log(y))
    best = None
    starts = [(lp0, 0.1) for lp0 in (30.0, 100.0, 300.0, 1000.0, 3000.0)] if start is None else [start]
    for lp0, c0 in starts:
        x0 = [np.log(np.clip(lp0, 1.5, 9e5)), np.sqrt(max(c0, 0.0)) + 1e-6]
        r = least_squares(res, x0, bounds=([np.log(1.0), 0.0], [np.log(1e6), np.inf]))
        if best is None or r.cost < best.cost:
            best = r
    return float(np.exp(best.x[0])), float(best.x[1] ** 2)


def _model_estimate(lines, dims, kind, fit_max_nm=None, max_ds=None, tan_nm=None, min_pairs=None, n_boot=None, seed=0, dist=None):
    fit_max_nm = C.LP_FIT_MAX_NM if fit_max_nm is None else fit_max_nm
    tan_nm = C.LP_TANGENT_NM if tan_nm is None else tan_nm
    min_pairs = C.LP_MIN_PAIRS if min_pairs is None else min_pairs
    n_boot = C.LP_N_BOOT if n_boot is None else n_boot
    model = msed_wlc if kind == "msed" else msmd_wlc
    dist = distances(lines, dims, max_ds) if dist is None else dist
    ds = dist["ds"]
    nums, cnts = dist["r2" if kind == "msed" else "d2"]
    cnt = cnts.sum(0) if len(cnts) else np.zeros(len(ds))
    res = {"method": kind, "dims": dims, "a": 1.0 if dims == 3 else 2.0, "n_lines": dist["n_lines"], "ds": ds,
           "corr": (nums.sum(0) / np.maximum(cnt, 1)) if len(nums) else np.full(len(ds), np.nan), "count": cnt,
           "fit_range_nm": [tan_nm, fit_max_nm], "Lp": np.nan, "c": np.nan, "A": np.nan, "ci68": (np.nan, np.nan),
           "band": (np.full(len(ds), np.nan), np.full(len(ds), np.nan))}
    if dist["n_lines"] < 2:
        return res
    lp, c = fit_model(ds, nums.sum(0), cnt, model, dims, tan_nm, fit_max_nm, min_pairs)
    rng = np.random.default_rng(seed)
    boot, curves = [], []
    for _ in range(n_boot):
        i = rng.integers(0, len(nums), len(nums))
        n_, c_ = nums[i].sum(0), cnts[i].sum(0)
        boot.append(fit_model(ds, n_, c_, model, dims, tan_nm, fit_max_nm, min_pairs,
                              start=(lp, c) if np.isfinite(lp) else None)[0])
        curves.append(n_ / np.maximum(c_, 1))
    boot = np.asarray(boot)
    boot = boot[np.isfinite(boot)]
    res.update({"Lp": lp, "c": c,
                "ci68": (float(np.percentile(boot, 16)), float(np.percentile(boot, 84))) if len(boot) else (np.nan, np.nan),
                "sd": float(np.std(boot, ddof=1)) if len(boot) > 1 else np.nan,
                "band": (np.percentile(curves, 16, axis=0), np.percentile(curves, 84, axis=0))})
    return res


def msed(lines, dims, **kw):
    """Mean square end-to-end distance <R^2>(s) of all sub-pieces and its worm-like-chain fit (module docstring)."""
    return _model_estimate(lines, dims, "msed", **kw)


def msmd(lines, dims, **kw):
    """Mean square deviation of the contour midpoint from the secant midpoint <delta^2>(s) and its worm-like-chain fit."""
    return _model_estimate(lines, dims, "msmd", **kw)


def all_methods(lines, n_boot=None):
    """Lp of the lines by the three estimators in 2D and 3D: {(method, dims): result}."""
    out = {}
    for dims in (2, 3):
        out[("cos", dims)] = persistence(lines, dims, n_boot=n_boot)
        dist = distances(lines, dims)
        out[("msed", dims)] = msed(lines, dims, dist=dist, n_boot=n_boot)
        out[("msmd", dims)] = msmd(lines, dims, dist=dist, n_boot=n_boot)
    return out


# ── 2D equilibration test (kurtosis of the angle change, as Easyworm2) ──
def angle_kurtosis(lines, s_values=None, step=1.0, tan_nm=None):
    """Kurtosis <dtheta^4> / <dtheta^2>^2 of the change of the 2D tangent angle over the contour separation s (xy projection, tangent
    = chord over tan_nm, angle change wrapped to -pi..pi), for every s in s_values (nm). A chain equilibrated in the plane has Gaussian
    angle changes (kurtosis 3); a 3D chain seen in projection has heavy tails at small s (kurtosis >> 3), Lamour et al. 2014
    (Easyworm2, "2D Equilibration Tests")."""
    s_values = C.LP_KURTOSIS_S_NM if s_values is None else s_values
    tan_nm = C.LP_TANGENT_NM if tan_nm is None else tan_nm
    h = max(int(round(tan_nm / step / 2)), 1)
    ang = []
    for P in curves_for(lines, 2, step):
        t = P[2 * h:, :2] - P[:-2 * h, :2]
        ang.append(np.arctan2(t[:, 1], t[:, 0]))
    out = {}
    for s in s_values:
        k = int(round(s / step))
        d = [np.angle(np.exp(1j * (a[k:] - a[:-k]))) for a in ang if len(a) > k]
        d = np.concatenate(d) if d else np.zeros(0)
        out[float(s)] = float(np.mean(d ** 4) / np.mean(d ** 2) ** 2) if len(d) > 10 else np.nan
    return out


# ── export for Easyworm (Lamour et al. 2014, github.com/ubc-msl/easyworm) ──
def easyworm_matrices(xy):
    """The per-chain matrices of Easyworm1 (re-implemented from Easyworm1.m, not imported: MATLAB) for the 2D points xy (N x 2, nm):
    corel [cos between segment i and segment i+j, contour i..i+j], wormlike [end-to-end distance i..i+j, contour], deviations
    [distance of the midpoint of the secant (point j, point j+n) to the chain: nearest point, refined by the distance to the lines through
    it and its neighbours, as Easyworm1; secant length]; rows ordered by lag, then start point (Easyworm1's packing)."""
    P = np.asarray(xy, float)[:, :2]
    N = len(P)
    seg = np.diff(P, axis=0)
    itv = np.linalg.norm(seg, axis=1)
    cum = np.r_[0.0, np.cumsum(itv)]
    cor, worm, dev = [], [], []
    for j in range(1, N - 1):                                        # lag j (Easyworm: j = 1 .. lastpoint-2)
        i = np.arange(0, N - j - 1)
        a, b = seg[i], seg[i + j]
        cosv = np.sum(a * b, 1) / (np.linalg.norm(a, axis=1) * np.linalg.norm(b, axis=1))
        contour = cum[i + j] - cum[i]
        cor.append(np.c_[cosv, contour])
        worm.append(np.c_[np.linalg.norm(P[i + j] - P[i], axis=1), contour])
    for n in range(2, N):                                            # secant over n segments
        j = np.arange(0, N - n)
        mid = 0.5 * (P[j] + P[j + n])
        sec = np.linalg.norm(P[j + n] - P[j], axis=1)
        dist = np.linalg.norm(mid[:, None, :] - P[None, :, :], axis=2)
        ci = np.argmin(dist[:, ::-1], axis=1)
        ci = N - 1 - ci                                              # last minimum, as Easyworm's "<="
        d = dist[np.arange(len(j)), ci]
        inner = (ci != 0) & (ci <= N - 2)
        for r in np.flatnonzero(inner):
            c = ci[r]
            dd = []
            for nb in (c + 1, c - 1):
                u = P[nb] - P[c]
                v = mid[r] - P[c]
                dd.append(abs(u[0] * v[1] - u[1] * v[0]) / np.linalg.norm(u))
            d[r] = min(dd)
        dev.append(np.c_[d, sec])
    return {"corel": np.vstack(cor), "wormlike": np.vstack(worm), "deviations": np.vstack(dev), "contour": float(cum[-1]),
            "interval_mean": float(itv.mean()), "interval_sd": float(itv.std(ddof=1)) if len(itv) > 1 else 0.0}


def write_easyworm(path, lines, interval_nm=None):
    """Easyworm2 input file (the "_ew1.mat" of Easyworm1) for the 2D projections of the lines, each resampled every interval_nm of its
    xy arc (C.LP_EASYWORM_INTERVAL_NM; Easyworm1 uses its own B-spline of hand-traced points). Coordinates in nm."""
    from scipy.io import savemat
    interval_nm = C.LP_EASYWORM_INTERVAL_NM if interval_nm is None else interval_nm
    fields = {"contour_lengths": "contourL", "intervals_means": "meanitv_fib", "intervals_sd": "meansd_fib", "bsplines_norm": "bspline",
              "bsplines_norm2pl": "bspline", "mat_deviations": "deviafib", "mat_correlations": "corelfib", "mat_wormlike": "wormfib"}
    vals = {k: [] for k in fields}
    for q in lines:
        q = np.asarray(q, float)
        a = _arc(q, 2)
        n = int(np.floor(a[-1] / interval_nm))
        if n < 3:
            continue
        t = np.linspace(0.0, n * interval_nm, n + 1)
        xy = np.column_stack([np.interp(t, a, q[:, 0]), np.interp(t, a, q[:, 1])])
        m = easyworm_matrices(xy)
        vals["contour_lengths"].append(np.array([[m["contour"]]]))
        vals["intervals_means"].append(np.array([[m["interval_mean"]]]))
        vals["intervals_sd"].append(np.array([[m["interval_sd"]]]))
        vals["bsplines_norm"].append(xy.T.copy())
        vals["bsplines_norm2pl"].append(xy[::4].T.copy())
        vals["mat_deviations"].append(m["deviations"])
        vals["mat_correlations"].append(m["corel"])
        vals["mat_wormlike"].append(m["wormlike"])
    out = {}
    for k, f in fields.items():
        arr = np.empty((1, len(vals[k])), dtype=[(f, "O")])
        for i, v in enumerate(vals[k]):
            arr[0, i][f] = v
        out[k] = arr
    savemat(str(path), out)
    return len(vals["mat_wormlike"])


METHOD_LABEL = {"cos": "direction correlation", "msed": "mean square end-to-end distance",
                "msmd": "mean square midpoint deviation from the secant"}


def figure_model(res2, res3, path, note=None, min_pairs=None, width="narrow", svg=True):
    """<R^2>(s) (MSED, linear axes) or <delta^2>(s) (MSMD, log-log) in 2D and 3D with 68 % band and the worm-like-chain fits."""
    import matplotlib.pyplot as plt
    from . import plotting as PL
    min_pairs = C.LP_MIN_PAIRS if min_pairs is None else min_pairs
    kind = (res2 or res3)["method"]
    model = msed_wlc if kind == "msed" else msmd_wlc
    with PL.style():
        fig, ax = plt.subplots(figsize=(PL.WIDTH[width], PL.WIDTH[width] / PL.RATIO), layout="constrained")
        for res, (base, dark), lab in ((res2, PL.CAT_A, "2D (xy projection)"), (res3, PL.CAT_B, "3D")):
            if res is None or res["n_lines"] < 2:
                continue
            ok = (res["count"] >= min_pairs) & (res["corr"] > 0)
            s = res["ds"][ok]
            ax.fill_between(s, res["band"][0][ok], res["band"][1][ok], color=base, alpha=0.25, lw=0)
            ax.plot(s, res["corr"][ok], color=base, lw=1.2, label=f"{lab}, n = {res['n_lines']}")
            if np.isfinite(res["Lp"]):
                f0, f1 = res["fit_range_nm"]
                sf = np.linspace(max(f0, 1.0), f1, 200)
                ax.plot(sf, model(sf, res["Lp"], res["dims"]) + res["c"], color=dark, lw=1.5,
                        label=f"fit {lab.split(' ')[0]}: $L_p$ = {res['Lp']:.0f} nm ({res['ci68'][0]:.0f}–{res['ci68'][1]:.0f})")
        ax.set_xlabel("Separation along the contour s (nm)")
        if kind == "msed":
            sr = np.linspace(0, max(r["ds"][-1] for r in (res2, res3) if r is not None), 100)
            ax.plot(sr, sr ** 2, color="black", lw=1.2, ls=PL.DASH_THEORY, label="straight rod, $s^2$")
            ax.set_ylabel(r"$\langle R^2(s)\rangle$ (nm$^2$)")
            ax.set_xlim(0, sr[-1])
            top = max(np.nanmax(np.where(r["count"] >= min_pairs, r["corr"], np.nan)) for r in (res2, res3) if r is not None)
            ax.set_ylim(0, 1.15 * top)
            ax.legend(loc="upper left", frameon=False)
            if note:
                ax.text(0.98, 0.03, note, transform=ax.transAxes, fontsize=8, ha="right", va="bottom")
        else:
            ax.set_xscale("log")
            ax.set_yscale("log")
            PL.add_log_minor_ticks(ax)
            ax.set_ylabel(r"$\langle\delta^2(s)\rangle$ (nm$^2$)")
            ax.legend(loc="upper left", frameon=False)
            if note:
                ax.text(0.98, 0.03, note, transform=ax.transAxes, fontsize=8, ha="right", va="bottom")
        if svg:
            fig.savefig(Path(path).with_suffix(".svg"))
        return PL.save(fig, Path(path))


# ── graph ──
def figure(res2, res3, path, note=None, min_pairs=None, width="narrow", svg=True):
    """<cos theta>(s) in 2D and 3D with 68 % band (bootstrap over lines) and the fits A exp(-s / (a Lp)) over their range; PDF at
    path (and an SVG preview next to it if svg)."""
    import matplotlib.pyplot as plt
    from . import plotting as PL
    min_pairs = C.LP_MIN_PAIRS if min_pairs is None else min_pairs
    with PL.style():
        fig, ax = plt.subplots(figsize=(PL.WIDTH[width], PL.WIDTH[width] / PL.RATIO), layout="constrained")
        for res, (base, dark), lab in ((res2, PL.CAT_A, "2D (xy projection)"), (res3, PL.CAT_B, "3D")):
            if res is None or res["n_lines"] < 2:
                continue
            ok = res["count"] >= min_pairs
            s = res["ds"][ok]
            lo, hi = res["band"][0][ok], res["band"][1][ok]
            ax.fill_between(s, lo, hi, color=base, alpha=0.25, lw=0)
            ax.plot(s, res["corr"][ok], color=base, lw=1.2, label=f"{lab}, n = {res['n_lines']}")
            if np.isfinite(res["Lp"]):
                f0, f1 = res["fit_range_nm"]
                sf = np.linspace(0, f1, 200)
                lp_lo, lp_hi = res["ci68"]
                ax.plot(sf, res["A"] * np.exp(-sf / (res["a"] * res["Lp"])), color=dark, lw=1.5,
                        label=f"fit {lab.split(' ')[0]}: $L_p$ = {res['Lp']:.0f} nm ({lp_lo:.0f}–{lp_hi:.0f})")
        ax.axhline(0, color="0.6", lw=0.6)
        ax.set_xlabel("Separation along the contour s (nm)")
        ax.set_ylabel(r"Direction correlation $\langle\cos\theta(s)\rangle$")
        ax.set_xlim(0, max(r["ds"][-1] for r in (res2, res3) if r is not None))
        ax.set_ylim(min(-0.05, ax.get_ylim()[0]), 1.02)
        ax.legend(loc="lower left", frameon=False)
        if note:
            ax.text(0.98, 0.97, note, transform=ax.transAxes, fontsize=8, ha="right", va="top")
        if svg:
            fig.savefig(Path(path).with_suffix(".svg"))
        return PL.save(fig, Path(path))
