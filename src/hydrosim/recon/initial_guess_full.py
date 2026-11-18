"""Whole-image initial depth/background estimates; actual implementation, no optimization."""
from __future__ import annotations
import numpy as np
import torch
from .. import config as C
from . import model as M
from hydrosim.recon.backend_full import _t
import hydrosim.recon.backend_full as B
from .renderer_sparse import SparseImage


def start_values(si: SparseImage, spec, g_nat):
    """Background grid from the 10th percentile of the image around each node, z of every rod
    from its brightness on the axis above the local background (inverse brightness law)."""
    img = si.image
    sp = C.RECON_FULL_BG_SPACING_PX
    ny, nx = si.bg_shape
    ys = np.linspace(0, si.h - 1, ny)
    xs = np.linspace(0, si.w - 1, nx)
    grid = np.zeros((ny, nx))
    for i, y in enumerate(ys):
        for j, x in enumerate(xs):
            sl = img[max(int(y) - sp // 2, 0):int(y) + sp // 2 + 1, max(int(x) - sp // 2, 0):int(x) + sp // 2 + 1]
            grid[i, j] = np.percentile(sl, 10)
    bg = _t(grid)
    field = si.bg_field(bg).cpu().numpy().ravel()
    knots = torch.zeros((si.R, si.K), dtype=B.DT, device=B.DEVICE)
    for k, r in enumerate(si.rods):
        sel = (np.abs(r.d_nm) < 1.5) & (r.u0_nm >= 0) & (r.u1_nm >= 0)
        if not sel.any():
            # coarse pixels: no pixel centre within 1.5 nm of the centre line -> the closest pixels
            sel = np.abs(r.d_nm) <= np.partition(np.abs(r.d_nm), min(5, len(r.d_nm) - 1))[min(5, len(r.d_nm) - 1)]
        p = r.pix[sel]
        ratio = (np.median(img.ravel()[p]) - np.median(field[p])) / g_nat["A0"]
        z0 = M.depth_from_brightness(spec, g_nat, np.array([ratio]))[0]
        knots[k, :r.n_knots] = float(z0)
    return knots, bg
