"""
Score of a rendered crop against the measured crop.

  S = (chi2_profile + 2 prior) / N_bins  +  W_NCC (1 - NCC)  +  W_GRAD (1 - G)

1. Perpendicular profiles (main term). Pixels near each rod are binned by arc length
   (RECON_PROFILE_BIN_S_NM, long enough to average the beading of the fibrils) and by
   signed distance to the axis (1 px). Measured and simulated bin means are compared with
   the detector noise of the bin mean: chi2 = sum (o - m)^2 / var(o). This compares
   brightness, width and shape of the cross-profile along the rod, which is exactly where
   the depth information sits (darker and broader = deeper), and ignores everything that
   is not near a segmented rod. chi2 / N = 1 for a perfect model with pure detector noise.
2. NCC on Gaussian-smoothed images (RECON_SMOOTH_PX) within the score window: global
   agreement of the pattern, insensitive to offset and gain, noise suppressed.
3. Gradient similarity G = sum g_o . g_m / sum |g_o| |g_m| (Sobel on the smoothed images):
   edges, ends and crossings (which rod is on top) in the right place and direction.
4. Prior: worm-like chain, (Lp / 2) int z''(s)^2 ds per rod, the negative log density of
   the bending of a chain with persistence length Lp (small slopes).
Weights fixed before the fit (config, PROPOSED). For the fit and for the uncertainties the
crops enter with weight N_bins / 2 (pseudo log-likelihood F = sum_c N_c S_c / 2, so the
profile term is a proper Gaussian log-likelihood).
"""
from __future__ import annotations

import math

import torch
import torch.nn.functional as F

from .. import config as C
from .renderer import DEVICE, DT, CropTensors

_KERNELS = {}


def _gauss_kernel(sigma):
    if sigma not in _KERNELS:
        rad = int(math.ceil(4 * sigma))
        x = torch.arange(-rad, rad + 1, dtype=DT, device=DEVICE)
        k = torch.exp(-0.5 * (x / sigma) ** 2)
        _KERNELS[sigma] = (k / k.sum(), rad)
    return _KERNELS[sigma]


def smooth(img, sigma=C.RECON_SMOOTH_PX):
    k, rad = _gauss_kernel(sigma)
    x = img[None, None]
    x = F.conv2d(F.pad(x, (rad, rad, 0, 0), mode="reflect"), k.view(1, 1, 1, -1))
    x = F.conv2d(F.pad(x, (0, 0, rad, rad), mode="reflect"), k.view(1, 1, -1, 1))
    return x[0, 0]


def sobel(img):
    kx = torch.tensor([[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]], dtype=DT, device=DEVICE) / 8.0
    x = F.pad(img[None, None], (1, 1, 1, 1), mode="replicate")
    gx = F.conv2d(x, kx.view(1, 1, 3, 3))[0, 0]
    gy = F.conv2d(x, kx.t().contiguous().view(1, 1, 3, 3))[0, 0]
    return gx, gy


def profile_means(ct: CropTensors, sim):
    flat = sim.reshape(-1)
    acc = torch.zeros(ct.n_bins, dtype=DT, device=DEVICE).index_add_(0, ct.prof_bin, flat[ct.prof_pix])
    return acc / ct.prof_count


def prior(ct: CropTensors, scene, lp=C.RECON_PRIOR_LP_NM):
    curv = (ct.curv_basis * scene.knots[:, None, :]).sum(-1)
    return 0.5 * lp * ((curv ** 2).sum(-1) * ct.curv_ds).sum()


def components(ct: CropTensors, sim, scene):
    m = profile_means(ct, sim)
    chi2 = ((m - ct.prof_obs) ** 2 / ct.prof_var).sum()
    w = ct.window.reshape(ct.h, ct.w)
    so, sm = smooth(ct.obs.reshape(ct.h, ct.w)), smooth(sim)
    o, s = so[w], sm[w]
    o, s = o - o.mean(), s - s.mean()
    ncc = (o * s).sum() / torch.sqrt((o * o).sum() * (s * s).sum())
    gox, goy = sobel(so)
    gmx, gmy = sobel(sm)
    num = (gox * gmx + goy * gmy)[w].sum()
    den = (torch.sqrt(gox ** 2 + goy ** 2 + 1e-12) * torch.sqrt(gmx ** 2 + gmy ** 2 + 1e-12))[w].sum()
    grad = num / den
    pr = prior(ct, scene)
    S = (chi2 + 2.0 * pr) / ct.n_bins + C.RECON_W_NCC * (1.0 - ncc) + C.RECON_W_GRAD * (1.0 - grad)
    return {"S": S, "chi2": chi2, "chi2_per_bin": chi2 / ct.n_bins, "ncc": ncc, "grad": grad, "prior": pr,
            "n_bins": ct.n_bins}


def as_floats(comp):
    return {k: (float(v.detach()) if torch.is_tensor(v) else v) for k, v in comp.items()}
