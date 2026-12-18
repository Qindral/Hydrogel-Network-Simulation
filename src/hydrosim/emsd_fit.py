"""
Power-law fit of an ensemble MSD (2026-12-17): the SPT estimator of Hydrogel-Data-Analysis (core.analysis.fit_powerlaw_with_errors,
MSD = 4 D tau^n in log space over the first lags), re-implemented here because that repository is read-only, so that the simulated
eMSD can be evaluated the same way as the measured one (scripts/auswertung_dez/diffusion_deff_d0_lambda.py).
Test: tests/test_validation.py::test_emsd_power_fit_known_answer.
"""
import numpy as np


def emsd_power_fit(t_s, msd, t_lo_s, t_hi_s, dim=3):
    """Power law MSD = 2 dim D t^n fitted to an ensemble MSD over t_lo_s <= t <= t_hi_s, by least squares of ln MSD on ln t with the
    covariance of np.polyfit (the SPT estimator of Hydrogel-Data-Analysis core.analysis.fit_powerlaw_with_errors, re-implemented here
    because that repository is read-only; there dim = 2, MSD = 4 D tau^n). Returns dict D (units of msd / s^n), D_se, n, n_se, points.
    D_se = D * se(ln A) as in the original. Needs at least 4 points in the window (polyfit's covariance needs > deg + 2)."""
    t, m = np.asarray(t_s, float), np.asarray(msd, float)
    sel = (t >= t_lo_s * (1 - 1e-9)) & (t <= t_hi_s * (1 + 1e-9)) & (m > 0)
    if sel.sum() < 4:
        raise ValueError(f"only {int(sel.sum())} MSD points in {t_lo_s:g}-{t_hi_s:g} s, need >= 4")
    (n, ln_a), cov = np.polyfit(np.log(t[sel]), np.log(m[sel]), 1, cov=True)
    se = np.sqrt(np.diag(cov))
    D = float(np.exp(ln_a)) / (2 * dim)
    return {"D": D, "D_se": D * float(se[1]), "n": float(n), "n_se": float(se[0]), "points": int(sel.sum())}
