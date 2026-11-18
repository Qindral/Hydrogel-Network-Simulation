"""
Access to HyPoPy (repository ../HyPoPy, imported read-only, never modified).

All pore measurements of SEM images, simulated or measured, are computed with HyPoPy's
own functions so that both sides use identical code:
  batch_unthresholded.pore_mask            threshold + HyPoPy 3x3 close/open cleanup
  batch_unthresholded.local_thickness_columns   local thickness, loose and restrictive
  Analysis_neu._compute_pore_stats          HyPoPy EDM pore diameter (6 x mean EDT)
  Analysis_neu.threshold_single_mask        pore fraction as in batch_unthresholded
  hypopy_publication.measurements.measure_pores   shape descriptors per pore
The full legacy batch (figures, threshold sweep) is run through run_batch() with
batch_unthresholded.main; its results root is redirected at runtime (module attribute,
no file change) to the simulation output folder.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

import numpy as np
import tifffile
from skimage.measure import label

from . import config as C

os.environ.setdefault("MPLBACKEND", "Agg")
if str(C.HYPOPY_SOFTWARE) not in sys.path:
    sys.path.insert(0, str(C.HYPOPY_SOFTWARE))

import Analysis_neu                                     # noqa: E402
import batch_unthresholded                              # noqa: E402
from hypopy_publication.calibration import read_calibration   # noqa: E402
from hypopy_publication.measurements import measure_pores     # noqa: E402

CATEGORIES = ("lose", "restriktiv")      # HyPoPy names: loose = top-layer pore, restrictive = through pore


def write_sem_tiff(path, image_u16, pixel_nm):
    """OME-TIFF with physical pixel size; verified with both HyPoPy calibration readers."""
    path = Path(path)
    um = pixel_nm / 1000.0
    tifffile.imwrite(path, image_u16, ome=True,
                     metadata={"axes": "YX", "PhysicalSizeX": um, "PhysicalSizeXUnit": "µm",
                               "PhysicalSizeY": um, "PhysicalSizeYUnit": "µm"})
    (px, py), source = read_calibration(path)
    dx, dy = Analysis_neu.extract_scale_info(str(path))
    if not (np.isclose(px, um) and np.isclose(py, um) and np.isclose(1 / dx, um) and np.isclose(1 / dy, um)):
        raise ValueError(f"{path}: HyPoPy reads {px}, {py}, {1 / dx} um/px instead of {um}")
    return path


def cleaned_mask(image, threshold, bright=False):
    return batch_unthresholded.pore_mask(image, threshold, bright)


def shape_summary(mask, pixel_um):
    """Area-weighted medians of HyPoPy shape descriptors over the connected pores."""
    labels = label(mask, connectivity=1)
    if labels.max() == 0:
        return {"n_pores_per_um2": 0.0, "circularity": np.nan, "aspect_ratio": np.nan, "solidity": np.nan,
                "equivalent_diameter_nm": np.nan}
    table = measure_pores(labels, np.zeros(mask.shape), (pixel_um, pixel_um))
    w = table["area_px2"].to_numpy()
    out = {"n_pores_per_um2": len(table) / (mask.size * pixel_um ** 2)}
    for col in ("circularity", "aspect_ratio", "solidity", "equivalent_diameter_nm"):
        v = table[col].to_numpy()
        order = np.argsort(v)
        cw = np.cumsum(w[order]) / w.sum()
        out[col] = float(v[order][np.searchsorted(cw, 0.5)])
    return out


def hypopy_metrics(image, low, high, pixel_um, bright=False, shapes=True):
    """HyPoPy measures for one image at the loose (low) and restrictive (high) threshold."""
    out = {"low": float(low), "high": float(high)}
    dx_res = 1.0 / pixel_um
    edm = {}
    for cat, thr in zip(CATEGORIES, (low, high)):
        raw = Analysis_neu.threshold_single_mask(image, thr, bright)
        clean = cleaned_mask(image, thr, bright)
        out[f"Porenanteil_{cat}"] = float(raw.mean())
        out[f"Porenanteil_bereinigt_{cat}"] = float(clean.mean())
        stats = Analysis_neu._compute_pore_stats(raw, clean.astype(np.uint8), dx_res)
        edm[cat] = stats["expectation_value_um"] * 1000.0
        out[f"edm_{cat}_nm"] = edm[cat]
        if shapes:
            for k, v in shape_summary(clean, pixel_um).items():
                out[f"{k}_{cat}"] = v
    out["hypopy_pore_diameter_nm"] = 0.5 * (edm["lose"] + edm["restriktiv"])
    out.update(batch_unthresholded.local_thickness_columns(image, low, high, bright, pixel_um))
    return out


def run_batch(source, names, thresholds, out_root, prefix):
    """Unchanged HyPoPy batch (legacy analysis, figures, local thickness) on given images."""
    out_root = Path(out_root)
    out_root.mkdir(parents=True, exist_ok=True)
    original = batch_unthresholded.DEFAULT_RESULTS_ROOT
    batch_unthresholded.DEFAULT_RESULTS_ROOT = out_root
    try:
        images = {n: ("Simulation", "simuliertes SEM-Bild") for n in names}
        stored = {n: {"low": thresholds[n]["low"], "high": thresholds[n]["high"], "pores_bright": False,
                      "Status": "belastbar", "Grund": ""} for n in names}
        return batch_unthresholded.main(Path(source), images, prefix, stored)
    finally:
        batch_unthresholded.DEFAULT_RESULTS_ROOT = original

# Geometric cross-sections evaluated with HyPoPy itself.
def cross_sections(F, h, positions=C.CUT_POSITIONS_NM, verbose=True):
    from hydrosim import hypopy_bridge as hb
    LT = hb.batch_unthresholded.lt
    px_um = h / 1000.0
    rows, examples = [], {}
    per_axis = len(positions) == 3 and all(np.ndim(q) == 1 for q in positions)   # one position list per axis (anisotropic box)
    for ax, name in enumerate("xyz"):
        pos_list = positions[ax] if per_axis else positions
        for pos in pos_list:
            i = int(round(pos / h)) % F.shape[ax]
            pore = np.take(F, i, axis=ax) > 0
            lt_mean, lt_median = LT.summary(LT.local_thickness(pore), pore, px_um)
            stats = hb.Analysis_neu._compute_pore_stats(pore.astype(np.uint8), pore.astype(np.uint8), 1.0 / px_um)
            rows.append({"axis": name, "position_nm": pos, "pore_fraction": float(pore.mean()), "lt_mean_nm": lt_mean,
                         "lt_median_nm": lt_median, "edm_nm": stats["expectation_value_um"] * 1000.0})
            if pos == pos_list[len(pos_list) // 2]:
                examples[name] = pore
            if verbose:
                print(f"  cut {name} = {pos:g} nm: pore {pore.mean():.3f}, LT {lt_mean:.1f} nm, EDM {rows[-1]['edm_nm']:.1f} nm", flush=True)
    return rows, examples
