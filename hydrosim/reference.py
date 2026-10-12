"""
Measured reference: HyPoPy run Porenanalyse_Auswertungsbilder_20261008_205336 (chosen by
the user, 2026-10-12). Raw SEM TIFFs are read-only. Selection (decided by user, 2026-10-12):
group CPT, 20 mg/mL, pixel size 0.770833 nm, HyPoPy QC "ok". Every row of the run that is
not used is written to the exclusion log with the reason.

For every selected image this module recomputes, with HyPoPy's own functions and the
thresholds and preprocessing stored in the run, the same measures as for the simulated
images (hypopy_bridge.hypopy_metrics), and measures the detector appearance used to
calibrate the SEM model: intensity percentiles, autocorrelation, and the noise variance
as a function of brightness.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from scipy import ndimage as ndi

from . import config as C
from . import hypopy_bridge as hb


def find_raw(name: str) -> Path:
    hits = []
    for root in C.REFERENCE_IMAGE_ROOTS:
        if root.is_dir():
            hits += sorted(root.rglob(name))
        if hits:
            return hits[0]
    raise FileNotFoundError(f"reference image {name} not found below {C.REFERENCE_IMAGE_ROOTS}")


def select_reference():
    """Selected rows of the reference run and an exclusion table for all other rows."""
    table = pd.read_csv(C.REFERENCE_RUN / "Zusammenfassung_unthresholded.csv")
    names = table["Bild"].astype(str).str.replace("\\", "/", regex=False)
    file = names.str.split("/").str[-1]
    reasons = pd.Series("", index=table.index)
    reasons[table["Gruppe"] != C.REFERENCE_GROUP] = "group is not " + C.REFERENCE_GROUP
    reasons[(reasons == "") & ~file.str.startswith(C.REFERENCE_CONCENTRATION_PREFIX)] = "not 20 mg/mL"
    px = pd.to_numeric(table["pixel_size_nm"], errors="coerce")
    reasons[(reasons == "") & ~np.isclose(px, C.REFERENCE_PIXEL_NM, rtol=1e-4)] = "pixel size is not 0.77 nm"
    reasons[(reasons == "") & (table["QC"].astype(str) != "ok")] = "HyPoPy QC not ok"
    sel = table[reasons == ""].copy()
    sel["file"] = file[reasons == ""]
    excl = pd.DataFrame({"file": file[reasons != ""], "step": "reference selection",
                         "parameter": "CPT, 20 mg/mL, 0.770833 nm/px, QC ok",
                         "n_before": len(table), "n_after": len(sel), "reason": reasons[reasons != ""]})
    return sel.reset_index(drop=True), excl


def acf(image, max_lag=40):
    """Normalised autocorrelation along x and y (mean of both), lags 0..max_lag."""
    im = image.astype(float) - image.mean()
    f = np.fft.rfft2(im)
    c = np.fft.irfft2(f * np.conj(f), s=im.shape) / im.size
    return 0.5 * (c[0, :max_lag + 1] + c[:max_lag + 1, 0]) / c[0, 0], float(c[0, 0])


def noise_model(image, n_bins=24):
    """Noise variance vs local mean from the second difference (white noise: var(d2) = 6 sigma^2)."""
    im = image.astype(float)
    d2 = im[:, 2:] - 2 * im[:, 1:-1] + im[:, :-2]
    mu = ndi.gaussian_filter(im, 2.0)[:, 1:-1]
    edges = np.quantile(mu, np.linspace(0.02, 0.98, n_bins + 1))
    xs, vs, ns = [], [], []
    for lo, hi in zip(edges[:-1], edges[1:]):
        m = (mu >= lo) & (mu < hi)
        d = d2[m]
        mad = 1.4826 * np.median(np.abs(d - np.median(d)))
        xs.append(mu[m].mean()); vs.append(mad ** 2 / 6.0); ns.append(m.sum())
    xs, vs, ns = map(np.asarray, (xs, vs, ns))
    A = np.column_stack([np.ones_like(xs), xs]) * np.sqrt(ns)[:, None]
    a, b = np.linalg.lstsq(A, vs * np.sqrt(ns), rcond=None)[0]
    return float(a), float(b)


def appearance_stats(image):
    rho, var0 = acf(image)
    a, b = noise_model(image)
    smooth = ndi.gaussian_filter(image.astype(float), 1.0)
    return {"p1": float(np.percentile(image, 1)), "p50": float(np.percentile(image, 50)),
            "p99": float(np.percentile(image, 99)),
            "p1_smooth": float(np.percentile(smooth, 1)), "p99_smooth": float(np.percentile(smooth, 99)),
            "variance": var0, "noise_a": a, "noise_b": b, "acf": rho}


def analyse_reference(verbose=True):
    """Per-image HyPoPy measures (identical code to the simulation) and appearance."""
    sel, excl = select_reference()
    rows, acfs = [], []
    for _, row in sel.iterrows():
        path = find_raw(row["file"])
        raw, crop = batch_unthresholded_prepare(path)
        image = hb.batch_unthresholded.prepare_processed(path, row)
        px_um = float(row["pixel_size_nm"]) / 1000.0
        m = hb.hypopy_metrics(image, row["low"], row["high"], px_um)
        app = appearance_stats(raw)
        acfs.append(app.pop("acf"))
        rows.append({"file": row["file"], "path": str(path), "crop_bottom_px": crop, **m,
                     **{f"app_{k}": v for k, v in app.items()},
                     "run_Porenanteil_lose": row["Porenanteil_lose"],
                     "run_lt_mean_lose_nm": row["lt_mean_lose_nm"]})
        if verbose:
            print(f"  {row['file']}: phi_l = {m['Porenanteil_lose']:.3f}, phi_r = {m['Porenanteil_restriktiv']:.3f}, "
                  f"LT_l = {m['lt_mean_lose_nm']:.1f} nm, LT_r = {m['lt_mean_restriktiv_nm']:.1f} nm", flush=True)
    table = pd.DataFrame(rows)
    # consistency with the stored run (same HyPoPy code, same thresholds -> identical values)
    dev = np.max(np.abs(table["Porenanteil_lose"] - table["run_Porenanteil_lose"]))
    dlt = np.max(np.abs(table["lt_mean_lose_nm"] - table["run_lt_mean_lose_nm"]))
    if dev > 1e-6 or dlt > 1e-3:
        raise RuntimeError(f"recomputed reference differs from the stored run (pore fraction {dev}, LT {dlt} nm)")
    return table, np.asarray(acfs), excl


def batch_unthresholded_prepare(path):
    return hb.batch_unthresholded.prepare(path)
