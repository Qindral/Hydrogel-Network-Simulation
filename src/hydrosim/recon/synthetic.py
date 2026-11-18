"""
Synthetic SEM image of a generated 3D network with the calibrated rod renderer (whole-image model):
the forward model of the reconstruction, used to test the reconstruction against a known truth and to
compare generated networks with the measured images.

1. The periodic network (network.py) is cut at height z0; the beam looks along -z, the depth below
   the top fibril layer is depth = z0 - z.
2. Every fibril piece with 0 <= depth <= D_vis inside the field of view (periodic images in x, y) is a
   rod: projected centre line (px) and true depth along it.
3. The depth is mapped into the frame of the renderer fit (lin law, D_fit = RECON_FIT_DEPTH_NM):
   z_fit = z_top + depth / c, with c and z_top of a reference image (summary of the batch), so that
   the synthetic image has the brightness-depth relation measured there. Knots of every rod are the
   least-squares spline fit of that depth profile.
4. Rendered with renderer_sparse.render (visibility limit, per-rod widths, background constant), detector noise
   var = a + b I of the reference, clipped at 0.
"""
from __future__ import annotations

import numpy as np
import torch

from .. import config as C
from ..network import Network, resample, wrap
from . import data
import hydrosim.recon.backend_full as B


def network_pieces(net: Network, z0, D_vis, fov_nm, step=0.5, margin_nm=None, kinds=("fibril", "end")):
    """Visible fibril pieces as (xy_nm (N x 2), depth_nm (N,)) in the field of view. Short contact and
    reinforcement bridges (a few nm between touching fibrils) disappear in the fibrils in an SEM image
    and are not rendered as rods of their own."""
    margin_nm = C.RECON_FULL_ENTRY_NM if margin_nm is None else margin_nm
    box = net.box
    W, H = fov_nm
    pieces = []
    for line, kind in zip(net.lines, net.kinds):
        if kind not in kinds:
            continue
        p = resample(line, step)
        p = p - np.floor(p[0] / box) * box                       # first point inside the box
        dz = z0 - p[:, 2]
        dz = (dz + 0.5 * box[2]) % box[2] - 0.5 * box[2]          # nearest periodic image in z
        for sx in box[0] * np.arange(-1, int(np.ceil(W / box[0])) + 2):
            for sy in box[1] * np.arange(-1, int(np.ceil(H / box[1])) + 2):
                x, y = p[:, 0] + sx, p[:, 1] + sy
                ok = (dz >= -1e-6) & (dz <= D_vis) & (x > -margin_nm) & (x < W + margin_nm) & (y > -margin_nm) & (y < H + margin_nm)
                if not ok.any():
                    continue
                idx = np.nonzero(ok)[0]
                splits = np.nonzero(np.diff(idx) > 1)[0] + 1
                for run in np.split(idx, splits):
                    if len(run) >= 4:
                        pieces.append((np.column_stack([x[run], y[run]]), dz[run]))
    return pieces


def rods_from_pieces(pieces, shape, pixel_nm, min_len_px=4.0):
    """data.Rod objects (sparse geometry) with knots fitted to the true depth, and the truth."""
    rods, truth = [], []
    for xy, dep in pieces:
        v = xy / pixel_nm
        seg = np.hypot(*np.diff(v, axis=0).T)
        if seg.sum() < min_len_px:
            continue
        keep = np.concatenate([[True], seg > 1e-6])
        v, dep = v[keep], dep[keep]
        r = data.build_rod(0, len(rods), v, shape, pixel_nm, window_nm=C.RECON_FULL_ENTRY_NM)
        a = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(v, axis=0).T) * pixel_nm)])
        B = data.spline_basis(r.knots_s_nm, r.knots_s_nm[0] + np.clip(a, 0, r.length_nm))
        kn, *_ = np.linalg.lstsq(B, dep, rcond=None)
        rods.append(r)
        truth.append({"xy_px": v, "depth": dep, "knots_depth": kn})
    return rods, truth


def render_image(rods, truth, shape, noise, g, c, z_top, bg, eta=None, seed=0):
    """Synthetic SEM image (float counts) and the noise-free expectation."""
    from hydrosim.recon import renderer_sparse as SP
    si = SP.SparseImage(np.zeros(shape), rods, noise)
    kn = torch.zeros((len(rods), 4), dtype=B.DT, device=B.DEVICE)
    for k, (r, t) in enumerate(zip(rods, truth)):
        kn[k, :r.n_knots] = torch.as_tensor(z_top + t["knots_depth"] / c, dtype=B.DT)
    bgt = torch.full(si.bg_shape, float(bg), dtype=B.DT, device=B.DEVICE)
    gt = {k: torch.tensor(v, dtype=B.DT, device=B.DEVICE) for k, v in g.items()}
    et = None if eta is None else torch.as_tensor(eta, dtype=B.DT, device=B.DEVICE)
    with torch.no_grad():
        mu = SP.render(si, C.RECON_FULL_LAW, gt, kn, bgt, eta=et, vis=True).cpu().numpy()
    rng = np.random.default_rng(seed)
    img = np.maximum(mu + rng.normal(size=shape) * np.sqrt(noise.var(mu)), 0)
    return img, mu


def scene(net: Network, ref_name, seed, D_vis=None, z0=None):
    """Synthetic SEM image of a network with the renderer, noise, pixel size and field of view of the
    reconstructed reference image ref_name (RECON_BATCH_OUT/<ref_name>), visible depth D_vis
    (default SEM_VISIBLE_DEPTH_NM, user 2026-10-12), cut at z0 (default mid-height of the block).
    Per-rod width factors are drawn from the reference fit. Returns a dict with the image, the truth of
    the visible pieces and the metadata for pipeline.run_array."""
    import json
    import pickle
    from .renderer import Noise
    ref = C.RECON_BATCH_OUT / ref_name
    s = json.loads((ref / "summary.json").read_text(encoding="utf-8"))
    refit = pickle.load(open(ref / "cache" / "refit.pkl", "rb"))
    a, b = pickle.load(open(ref / "cache" / "noise.pkl", "rb"))
    noise = Noise(a, b, floor=max(0.1 * (a + b * 10000.0), 1.0))
    px, shape = s["pixel_nm"], tuple(s["shape"])
    D_vis = C.SEM_VISIBLE_DEPTH_NM if D_vis is None else D_vis
    z0 = 0.5 * net.box[2] if z0 is None else z0
    # top fibril as bright as in the reference (its z_top in the fit frame), signal zero at depth D_vis:
    # the depth range [0, D_vis] is stretched onto the reference range [z_top, D_fit]
    z_top = C.RECON_FIT_DEPTH_NM - s["visible_depth_nm"] / s["scale_c"]
    c = D_vis / (C.RECON_FIT_DEPTH_NM - z_top)
    pieces = network_pieces(net, z0=z0, D_vis=D_vis, fov_nm=(shape[1] * px, shape[0] * px))
    rods, truth = rods_from_pieces(pieces, shape, px)
    rng = np.random.default_rng(seed)
    eta = rng.choice(refit["eta"], size=len(rods))
    img, mu = render_image(rods, truth, shape, noise, refit["g"], c, z_top, float(np.median(refit["bg"])), eta=eta, seed=seed)
    meta = {"file": "synthetic", "pixel_nm": px, "HV": 2000, "detector": "synthetic", "mode": "", "signal": "BSE",
            "contrast": None, "brightness": None, "dwell_s": None, "WD_m": None, "shape": list(shape)}
    return {"image": img, "truth": truth, "pixel_nm": px, "shape": shape, "c": c, "z_top": z_top, "D_vis": D_vis,
            "meta": meta, "n_pieces": len(rods)}
