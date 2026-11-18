"""Shared measured-data statistics, normalized diffusion, Amsden and exponent fits. Original algorithms."""
from __future__ import annotations
import pickle
import warnings
from collections import defaultdict
import numpy as np
from scipy.optimize import OptimizeWarning, curve_fit
from . import config as C


def amsden(rs, xi, rf=None):
    rf = C.AMSDEN_RF_NM if rf is None else rf
    return np.exp(-np.pi * ((rs + rf) / (xi + rf)) ** 2)


def fit_amsden(sizes_nm, ratios, errors, rf=None):
    rf = C.AMSDEN_RF_NM if rf is None else rf
    m = np.isfinite(ratios) & (ratios > 0) & (sizes_nm > 0)
    if m.sum() < 2:
        return None
    sigma = errors[m] if np.all(np.isfinite(errors[m])) and np.all(errors[m] > 0) else None
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", OptimizeWarning)
        popt, pcov = curve_fit(lambda r, xi: amsden(r, xi, rf), sizes_nm[m] / 2.0, ratios[m], p0=[50.0], sigma=sigma,
                               absolute_sigma=False, bounds=([1e-6], [1e6]), maxfev=10000)
    return float(popt[0]), float(np.sqrt(pcov[0, 0])) if np.isfinite(pcov[0, 0]) else 0.0


QUAD_BOUNDS = ([0.0, 1.0], [10.0, 5000.0])        # from Hydrogel-Data-Analysis MSD_AnomalousExponent_SaxtonFit.py


QUAD_P0 = [(c0, xi0) for c0 in (0.3, 0.7, 1.5, 3.0) for xi0 in np.logspace(0.3, 3.3, 8)]   # same multi-start grid


def exponent_model(r_nm, c, xi_nm):
    """n(r) = 1 - c (r / xi)^2, r = particle radius (MSD_AnomalousExponent_SaxtonFit.py, re-implemented)."""
    return 1.0 - c * (r_nm / xi_nm) ** 2


def fit_exponent(d_nm, n, n_err):
    """Multi-start least squares as the user's script (lowest SSE); also the diameter where n reaches 0,
    d0 = 2 xi / sqrt(c), which is determined even when c and xi are not separately (two sizes)."""
    m = np.isfinite(n) & np.isfinite(n_err)
    r, y, e = np.asarray(d_nm)[m] / 2.0, np.asarray(n)[m], np.asarray(n_err)[m]
    if len(r) < 2:
        return None
    sigma = e if np.all(e > 0) else None
    best = None
    for p0 in QUAD_P0:
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", OptimizeWarning)
                popt, pcov = curve_fit(exponent_model, r, y, p0=p0, sigma=sigma, absolute_sigma=sigma is not None,
                                       bounds=QUAD_BOUNDS, maxfev=20000)
        except Exception:
            continue
        sse = float(np.sum((y - exponent_model(r, *popt)) ** 2))
        if best is None or sse < best[2]:
            best = (popt, pcov, sse)
    if best is None:
        return None
    (c, xi), pcov, sse = best
    return {"c": float(c), "xi_nm": float(xi), "sse": sse, "d_zero_nm": float(2 * xi / np.sqrt(c)) if c > 0 else np.inf}


def ratio_err(dn, dd, en, ed):
    r = dn / dd
    return r, r * np.sqrt((en / dn) ** 2 + (ed / dd) ** 2)


def per_file(path):
    """D_MSD and exponent per file and nominal size from a measured cache (read-only)."""
    out = defaultdict(lambda: {"D": [], "n": []})
    for v in pickle.load(open(path, "rb")).values():
        s, d = v.get("particle_size_nm"), v.get("D_MSD")
        fr = v.get("fit_results_MSD") or {}
        if s is None or d is None:
            continue
        out[float(s)]["D"].append(float(d))
        out[float(s)]["n"].append(float(fr.get("exponent", np.nan)))
    return out


def stats(a):
    a = np.asarray(a, float)
    a = a[np.isfinite(a)]
    return (float(a.mean()), float(a.std(ddof=1)) if len(a) > 1 else np.nan, int(len(a))) if len(a) else (np.nan, np.nan, 0)


def series(gel, water, nominal, xs):
    ratios, errors, n_mean, n_sd = [], [], [], []
    for s, x in zip(nominal, xs):
        if s > C.AMSDEN_IMMOBILE_NOMINAL_NM:
            ratios.append(0.0); errors.append(0.0)
        elif s in gel and s in water and gel[s]["D"] and water[s]["D"]:
            (dg, eg, _), (dw, ew, _) = stats(gel[s]["D"]), stats(water[s]["D"])
            r, e = ratio_err(dg, dw, eg, ew)
            ratios.append(r); errors.append(e)
        else:
            ratios.append(np.nan); errors.append(np.nan)
        nm, nsd, _ = stats(gel[s]["n"]) if s in gel else (np.nan, np.nan, 0)
        n_mean.append(nm); n_sd.append(nsd)
    return np.array(ratios), np.array(errors), np.array(n_mean), np.array(n_sd)


# Plot-data and read-only Amsden integration helpers moved from the report workflows.
import sys



def user_amsden():
    for p in (C.HYDRO_ANALYSIS_ROOT, C.HYDRO_ANALYSIS_ROOT / "hydro_analysis" / "MSD_Trackmate"):
        if str(p) not in sys.path:
            sys.path.insert(0, str(p))
    import MSD_Deff_over_D0_vs_Size_20mg_Amsden as A
    return A


def density(hist, k=2):
    c, e = np.array(hist[0], float), np.array(hist[1], float)
    m = len(c) // k * k
    c, e = c[:m].reshape(-1, k).sum(axis=1), e[:m + 1:k]
    return 0.5 * (e[1:] + e[:-1]), c / c.sum() / np.diff(e)


def rebin(hist, k):
    """Histogram with k neighbouring bins merged (the 3D radii are sampled in steps, 4 nm bins show the steps)."""
    c, e = np.array(hist[0], float), np.array(hist[1], float)
    m = len(c) // k * k
    return c[:m].reshape(-1, k).sum(axis=1), e[:m + 1:k]


def kr(pt, s, key="K_ratio"):
    return pt["spt"][s].get(key, 0.0)
