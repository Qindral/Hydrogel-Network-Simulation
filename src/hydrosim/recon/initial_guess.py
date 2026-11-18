"""Crop initial estimates: measured brightness, background and depth scene (original CPU convention)."""
from __future__ import annotations
import numpy as np
import torch
from . import model as M
from .renderer import DEVICE, DT, CropTensors


def rod_brightness(ct: CropTensors):
    """Median measured counts on the axis of every rod (|d| < 1.5 nm, inside, valid)."""
    out = []
    img = ct.crop.image.ravel()
    for r in ct.crop.rods:
        sel = (np.abs(r.d_nm) < 1.5) & (r.u0_nm >= 0) & (r.u1_nm >= 0) & ct.crop.valid.ravel()
        out.append(float(np.median(img[sel])) if sel.any() else np.nan)
    return np.asarray(out)


def background_start(ct: CropTensors):
    return float(np.percentile(ct.crop.image[ct.crop.valid], 20))


def start_scene(ct, spec, g_nat, b0=None):
    b0 = background_start(ct) if b0 is None else b0
    ratio = (rod_brightness(ct) - b0) / g_nat["A0"]
    ratio = np.where(np.isfinite(ratio), ratio, 0.05)
    z0 = M.depth_from_brightness(spec, g_nat, ratio)
    knots = torch.zeros((ct.R, 4), dtype=DT, device=DEVICE)
    for k, r in enumerate(ct.crop.rods):
        knots[k, :r.n_knots] = float(z0[k])
    return M.Scene(knots, ct.mask, torch.tensor(b0, dtype=DT, device=DEVICE))
