"""
Whole image with many rods: sparse version of renderer.py and score.py (GPU).

Each rod only touches pixels within RECON_FULL_ENTRY_NM of its centre line (its "entries";
exp(-d^2 / 2 sigma0^2) < 1e-6 beyond); occlusion pairs are formed only between entries closer
than RECON_FULL_PAIR_NM (error <= 83 counts, < 0.1 noise sd). The image is the same "over" composition as in
renderer.py, written per entry:
  log T(pixel)   = sum over entries of log(1 - alpha_e)                (background visibility)
  log O_e        = sum over the other entries b at the same pixel of
                   log(1 - alpha_b sigmoid((z_e - z_b) / tau))         (occlusion of entry e)
  I(pixel)       = b(pixel) T(pixel) + sum_e E_e O_e
with alpha, E, the censored mean and the brightness law exactly as in renderer.py
(tests: identical to the dense renderer on a crop). The background b(pixel) is a smooth field,
bilinear between nodes every RECON_FULL_BG_SPACING_PX (deeper, unresolved material varies over
the image), with a second-difference prior.

Score as score.py: perpendicular profiles (chi2 with detector noise), NCC and gradient
similarity of the smoothed images within the rod window, worm-like-chain prior on z(s).
"""
from __future__ import annotations

import math

import numpy as np
import torch
import torch.nn.functional as F

from .. import config as C
from . import model as M
from .renderer import _phi_cdf
from hydrosim.recon.backend_full import _t
import hydrosim.recon.backend_full as B





class SparseImage:
    """Fixed tensors of a whole image with rods given as data.Rod objects with entries (pix)."""

    def __init__(self, image, rods, noise, valid=None, free=None, core=None):
        """free: rods that are fitted (others are rendered with fixed z, default all);
        core: bool image, the score counts only profile bins and window pixels inside it
        (tiles: the tile without its halo)."""
        from scipy import ndimage as ndi
        self.h, self.w = image.shape
        self.rods = rods
        self.R = len(rods)
        self.K = max(4, max(r.n_knots for r in rods))      # knot columns (4 for segments, more for long fibres)
        self.free = np.ones(self.R, bool) if free is None else np.asarray(free, bool)
        self.core_np = np.ones(image.shape, bool) if core is None else core
        self.noise = noise
        self.image = image
        P = self.h * self.w
        self.valid_np = np.ones(image.shape, bool) if valid is None else valid
        self.obs = _t(image.ravel())
        self.var = _t(noise.var(ndi.gaussian_filter(image, 2.0)).ravel())
        e_pix, e_rod, e_d, e_u0, e_u1, e_s, e_basis = [], [], [], [], [], [], []
        for k, r in enumerate(rods):
            e_pix.append(r.pix)
            e_rod.append(np.full(len(r.pix), k))
            e_d.append(r.d_nm)
            e_u0.append(r.u0_nm)
            e_u1.append(r.u1_nm)
            e_s.append(r.s_nm)
            b = np.zeros((len(r.pix), self.K))
            b[:, :r.n_knots] = r.basis
            e_basis.append(b)
        e_pix = np.concatenate(e_pix)
        e_rod = np.concatenate(e_rod)
        self.n_entries = len(e_pix)
        self.e_pix = _t(e_pix, torch.long)
        self.e_rod = _t(e_rod, torch.long)
        self.e_d = _t(np.concatenate(e_d))
        self.e_u0 = _t(np.concatenate(e_u0))
        self.e_u1 = _t(np.concatenate(e_u1))
        self.e_basis = _t(np.concatenate(e_basis))
        self._pairs(e_pix, np.abs(np.concatenate(e_d)))
        lb, lr = [], []
        for k, r in enumerate(rods):
            b = np.zeros((len(r.s_line_nm), self.K))
            b[:, :r.n_knots] = r.basis_line
            lb.append(b)
            lr.append(np.full(len(b), k))
        self.line_basis = _t(np.concatenate(lb))
        self.line_rod = _t(np.concatenate(lr), torch.long)
        cb = np.zeros((self.R, rods[0].curv_basis.shape[0], self.K))
        for k, r in enumerate(rods):
            cb[k, :, :r.n_knots] = r.curv_basis
        self.curv_basis = _t(cb)
        self.curv_ds = _t([r.curv_ds_nm for r in rods])
        self.mask = _t(np.array([[j < r.n_knots for j in range(self.K)] for r in rods]), torch.bool)
        self._profile_bins(rods, e_pix, e_rod, np.concatenate(e_d), np.concatenate(e_s),
                           np.concatenate(e_u0), np.concatenate(e_u1))
        near = np.zeros(P, bool)
        sel = (np.abs(np.concatenate(e_d)) < C.RECON_WINDOW_NM) & self.free[e_rod]
        near[e_pix[sel]] = True
        near &= self.core_np.ravel()
        border = np.zeros(image.shape, bool)
        m = int(np.ceil(3 * C.RECON_SMOOTH_PX))
        border[m:-m, m:-m] = True
        eroded = ndi.binary_erosion(self.valid_np, iterations=m, border_value=1) & border
        self.window = _t(near & eroded.ravel(), torch.bool)
        self._bg_grid()

    def _pairs(self, e_pix, absd):
        """Ordered pairs of entries at the same pixel, both closer than RECON_FULL_PAIR_NM to their
        rod (beyond, alpha < 0.0017: the occlusion error is <= 0.0017 x A0 = 83 counts)."""
        near = np.nonzero(absd < C.RECON_FULL_PAIR_NM)[0]
        order = near[np.argsort(e_pix[near], kind="stable")]
        sp = e_pix[order]
        a, b = [], []
        o = 1
        while True:
            same = sp[o:] == sp[:-o]
            if not same.any():
                break
            i = np.nonzero(same)[0]
            a += [order[i], order[i + o]]
            b += [order[i + o], order[i]]
            o += 1
        self.pair_a = _t(np.concatenate(a) if a else np.zeros(0, int), torch.long)
        self.pair_b = _t(np.concatenate(b) if b else np.zeros(0, int), torch.long)
        self.max_overlap = o

    def _profile_bins(self, rods, e_pix, e_rod, e_d, e_s, e_u0, e_u1):
        px = C.RECON_PIXEL_NM
        half = C.RECON_PROFILE_HALF_NM
        bd = C.RECON_PROFILE_BIN_D_PX * px
        nd = int(np.ceil(2 * half / bd))
        s0 = np.array([r.knots_s_nm[0] for r in rods])
        s1 = np.array([r.knots_s_nm[-1] for r in rods])
        ns = np.maximum(np.round((s1 - s0) / C.RECON_PROFILE_BIN_S_NM).astype(int), 1)
        ds = (s1 - s0) / ns
        offset = np.concatenate([[0], np.cumsum(ns * nd)])
        valid = self.valid_np.ravel()[e_pix] & self.core_np.ravel()[e_pix] & self.free[e_rod]
        sel = (np.abs(e_d) < half) & (e_s >= s0[e_rod]) & (e_s <= s1[e_rod]) & (e_u0 >= 0) & (e_u1 >= 0) & valid
        idx = np.nonzero(sel)[0]
        r = e_rod[idx]
        js = np.clip(((e_s[idx] - s0[r]) / ds[r]).astype(int), 0, ns[r] - 1)
        jd = np.clip(((e_d[idx] + half) / bd).astype(int), 0, nd - 1)
        bins = offset[r] + js * nd + jd
        count = np.bincount(bins, minlength=offset[-1]).astype(float)
        used = count > 0
        remap = -np.ones(offset[-1], int)
        remap[used] = np.arange(used.sum())
        self.n_bins = int(used.sum())
        self.prof_pix = _t(e_pix[idx], torch.long)
        self.prof_bin = _t(remap[bins], torch.long)
        self.prof_count = _t(count[used])
        obs = self.image.ravel()[e_pix[idx]]
        var = self.var.cpu().numpy()[e_pix[idx]]
        self.prof_obs = _t(np.bincount(remap[bins], obs, self.n_bins) / count[used])
        self.prof_var = _t(np.bincount(remap[bins], var, self.n_bins) / count[used] ** 2)
        rod_of_bin = np.repeat(np.arange(len(rods)), ns * nd)
        self.bin_rod = rod_of_bin[used]

    def _bg_grid(self):
        sp = C.RECON_FULL_BG_SPACING_PX
        self.bg_shape = (int(np.ceil((self.h - 1) / sp)) + 1, int(np.ceil((self.w - 1) / sp)) + 1)

    def bg_field(self, grid):
        return F.interpolate(grid[None, None], size=(self.h, self.w), mode="bilinear", align_corners=True)[0, 0]

    def z_line(self, knots):
        return (self.line_basis * knots[self.line_rod]).sum(-1)


def width_factor(eta):
    """sigma_k / sigma0 = exp(W tanh(eta / W)), W = RECON_FULL_WIDTH_MAX_LOG: the width of a rod stays
    within a factor exp(+-W) of sigma0 (an unbounded width let nearly invisible deep rods act as broad
    haze). Works for numpy arrays and torch tensors."""
    W = C.RECON_FULL_WIDTH_MAX_LOG
    if torch.is_tensor(eta):
        return torch.exp(W * torch.tanh(eta / W))
    return np.exp(W * np.tanh(np.asarray(eta) / W))


def render(si: SparseImage, spec, g, knots, bg_grid, tau=C.RECON_ORDER_TAU_NM, eta=None, vis=False):
    """eta: per-rod log width offset (sigma_k = sigma0 exp(eta_k)); vis: visibility limit -- the
    opacity fades out between D - VIS_MARGIN and D and z is softly capped at D, so a rod below the
    visible depth neither shines nor covers anything (model correction decided by user, 2026-10-12)."""
    z = (si.e_basis * knots[si.e_rod]).sum(-1)
    s0 = g["sigma0"] if eta is None else g["sigma0"] * width_factor(eta[si.e_rod])
    if vis:
        Dv = M.scale(spec)
        z_c = Dv - F.softplus(Dv - z, beta=2.0)
        visible = torch.sigmoid((Dv - C.RECON_FULL_VIS_MARGIN_NM - z) / C.RECON_FULL_VIS_SOFT_NM)
    else:
        z_c, visible = z, 1.0
    sig = torch.sqrt(s0 ** 2 + (g["k"] * torch.clamp(z_c, min=0.0)) ** 2)
    taper = _phi_cdf(si.e_u0 / sig) * _phi_cdf(si.e_u1 / sig)
    alpha = torch.exp(-0.5 * (si.e_d / sig) ** 2) * taper * visible
    E = M.brightness(spec, g, z_c) * alpha
    P = si.h * si.w
    log1m = torch.log1p(-torch.clamp(alpha, max=1.0 - 1e-12))
    logT = torch.zeros(P, dtype=B.DT, device=B.DEVICE).index_add_(0, si.e_pix, log1m)
    if si.pair_a.numel():
        cover = torch.log1p(-torch.clamp(alpha[si.pair_b] * torch.sigmoid((z[si.pair_a] - z[si.pair_b]) / tau),
                                         max=1.0 - 1e-12))
        logO = torch.zeros_like(z).index_add_(0, si.pair_a, cover)
    else:
        logO = torch.zeros_like(z)
    emit = torch.zeros(P, dtype=B.DT, device=B.DEVICE).index_add_(0, si.e_pix, E * torch.exp(logO))
    mu = si.bg_field(bg_grid).reshape(-1) * torch.exp(logT) + emit
    s = torch.sqrt(torch.clamp(si.noise.a + si.noise.b * torch.clamp(mu, min=0.0), min=si.noise.floor))
    x = mu / s
    mu_c = mu * _phi_cdf(x) + s * torch.exp(-0.5 * x * x) / math.sqrt(2 * math.pi)
    return mu_c.reshape(si.h, si.w)


def _gauss_kernel(sigma, device):
    rad = int(math.ceil(4 * sigma))
    x = torch.arange(-rad, rad + 1, dtype=B.DT, device=device)
    k = torch.exp(-0.5 * (x / sigma) ** 2)
    return k / k.sum(), rad


def smooth(img, sigma=C.RECON_SMOOTH_PX):
    k, rad = _gauss_kernel(sigma, img.device)
    x = img[None, None]
    x = F.conv2d(F.pad(x, (rad, rad, 0, 0), mode="reflect"), k.view(1, 1, 1, -1))
    x = F.conv2d(F.pad(x, (0, 0, rad, rad), mode="reflect"), k.view(1, 1, -1, 1))
    return x[0, 0]


def sobel(img):
    kx = torch.tensor([[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]], dtype=B.DT, device=img.device) / 8.0
    x = F.pad(img[None, None], (1, 1, 1, 1), mode="replicate")
    return F.conv2d(x, kx.view(1, 1, 3, 3))[0, 0], F.conv2d(x, kx.t().contiguous().view(1, 1, 3, 3))[0, 0]


def components(si: SparseImage, sim, knots, bg_grid, obs_smooth=None):
    flat = sim.reshape(-1)
    m = torch.zeros(si.n_bins, dtype=B.DT, device=B.DEVICE).index_add_(0, si.prof_bin, flat[si.prof_pix]) / si.prof_count
    chi2_bins = (m - si.prof_obs) ** 2 / si.prof_var
    chi2 = chi2_bins.sum()
    w = si.window.reshape(si.h, si.w)
    so = smooth(si.obs.reshape(si.h, si.w)) if obs_smooth is None else obs_smooth
    sm = smooth(sim)
    o, s = so[w], sm[w]
    o, s = o - o.mean(), s - s.mean()
    ncc = (o * s).sum() / torch.sqrt((o * o).sum() * (s * s).sum())
    gox, goy = sobel(so)
    gmx, gmy = sobel(sm)
    grad = (gox * gmx + goy * gmy)[w].sum() / (torch.sqrt(gox ** 2 + goy ** 2 + 1e-12) *
                                              torch.sqrt(gmx ** 2 + gmy ** 2 + 1e-12))[w].sum()
    curv = (si.curv_basis * knots[:, None, :]).sum(-1)
    prior = 0.5 * C.RECON_PRIOR_LP_NM * ((curv ** 2).sum(-1) * si.curv_ds).sum()
    d2y = bg_grid[2:, :] - 2 * bg_grid[1:-1, :] + bg_grid[:-2, :]
    d2x = bg_grid[:, 2:] - 2 * bg_grid[:, 1:-1] + bg_grid[:, :-2]
    bg_prior = 0.5 * C.RECON_FULL_BG_SMOOTH * (((d2y / 1000) ** 2).sum() + ((d2x / 1000) ** 2).sum())
    S = (chi2 + 2 * prior) / si.n_bins + C.RECON_W_NCC * (1 - ncc) + C.RECON_W_GRAD * (1 - grad)
    return {"S": S, "F": 0.5 * si.n_bins * S + bg_prior, "chi2": chi2, "chi2_per_bin": chi2 / si.n_bins,
            "ncc": ncc, "grad": grad, "prior": prior, "bg_prior": bg_prior, "n_bins": si.n_bins,
            "chi2_bins": chi2_bins}
