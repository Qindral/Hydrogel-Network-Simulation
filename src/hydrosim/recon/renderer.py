"""
Differentiable renderer: rods with depth profile z(s) -> expected SEM counts (PyTorch).

Gaussian stroke (default, model.py). Per rod k and pixel (perpendicular distance d, arc
length s, axial distances u0, u1 to the rod ends, data.py):
  z = z_k(s) - z_ref                           depth of the rod below the reference
  sigma^2 = sigma0^2 + (k max(z, 0))^2         apparent width grows with depth
  alpha_k = exp(-d^2 / 2 sigma^2) T_k          opacity, T_k = Phi(u0/sigma) Phi(u1/sigma) at rod ends
  E_k = A(z) alpha_k                           emission, A(z) = brightness law (model.py)
Comparison model "exp-cyl-free": E_k = int P(t) A(z + r - sqrt(r^2 - t^2)) G_sigma(d - t) dt (t = r sin phi,
Gauss-Legendre in phi), alpha_k = Phi((r - d)/sigma) - Phi((-r - d)/sigma).
Occlusion ("over" compositing, upper rod wins, soft depth order with temperature tau):
  O_k = prod_{j != k} (1 - alpha_j sigmoid((z_k - z_j) / tau))
  I = b prod_j (1 - alpha_j) + sum_k E_k O_k
The width acts across the rod, exact for locally straight rods; along the axis it enters only
at the rod ends. Detector: linear counts, Gaussian noise var = a + b_n I (measured on the whole
original image, reference.noise_model); values below 0 are clipped by the instrument, so the
expected count is the censored mean E[max(X, 0)] = mu Phi(mu/s) + s phi(mu/s).
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
import torch
from scipy import ndimage as ndi

from .. import config as C
from . import model as M

# CPU: the crops are small (< 25 000 px), on the GPU the kernel launches dominate (2x slower)
DEVICE = "cpu"
DT = torch.float64


def _t(a, dtype=DT):
    return torch.as_tensor(np.asarray(a), dtype=dtype, device=DEVICE)


def _phi_cdf(x):
    return 0.5 * (1.0 + torch.erf(x / math.sqrt(2.0)))


@dataclass
# 1. Detector noise and precomputed crop geometry.
class Noise:
    a: float
    b: float

    floor: float = 1.0                       # lower limit of the variance (a < 0 in some SE images)

    def var(self, mean):
        return np.maximum(self.a + self.b * np.maximum(mean, 0.0), self.floor)


class CropTensors:
    """All fixed tensors of one crop: geometry, observation, profile bins, score window."""

    def __init__(self, crop, noise: Noise, rod_ids=None):
        self.crop = crop
        rods = crop.rods
        self.R = len(rods)
        self.h, self.w = crop.shape
        P = self.h * self.w
        self.noise = noise
        self.obs = _t(crop.image.ravel())
        smooth = ndi.gaussian_filter(crop.image, 2.0)
        self.var = _t(noise.var(smooth).ravel())
        self.valid = _t(crop.valid.ravel(), torch.bool)
        basis = np.zeros((self.R, P, 4))
        for k, r in enumerate(rods):
            basis[k, :, :r.n_knots] = r.basis
        self.basis = _t(basis)
        self.d = _t(np.stack([r.d_nm for r in rods]))
        self.u0 = _t(np.stack([r.u0_nm for r in rods]))
        self.u1 = _t(np.stack([r.u1_nm for r in rods]))
        lb, lr = [], []
        for k, r in enumerate(rods):
            b = np.zeros((len(r.s_line_nm), 4))
            b[:, :r.n_knots] = r.basis_line
            lb.append(b)
            lr.append(np.full(len(b), k))
        self.line_basis = _t(np.concatenate(lb))
        self.line_rod = _t(np.concatenate(lr), torch.long)
        cb = np.zeros((self.R, rods[0].curv_basis.shape[0], 4))
        for k, r in enumerate(rods):
            cb[k, :, :r.n_knots] = r.curv_basis
        self.curv_basis = _t(cb)
        self.curv_ds = _t([r.curv_ds_nm for r in rods])
        self.mask = _t(np.array([[j < r.n_knots for j in range(4)] for r in rods]), torch.bool)
        self._profile_bins(rods)
        self._window(rods)

    def _profile_bins(self, rods):
        """Perpendicular intensity profiles: pixels binned by (rod, s bin, d bin)."""
        px = C.RECON_PIXEL_NM
        half = C.RECON_PROFILE_HALF_NM
        bd = C.RECON_PROFILE_BIN_D_PX * px
        nd = int(np.ceil(2 * half / bd))
        valid = self.crop.valid.ravel()
        pix, bins, offset = [], [], 0
        self.bin_rod, self.bin_s, self.bin_d = [], [], []
        for k, r in enumerate(rods):
            s0, s1 = r.knots_s_nm[0], r.knots_s_nm[-1]
            ns = max(int(np.round((s1 - s0) / C.RECON_PROFILE_BIN_S_NM)), 1)
            ds = (s1 - s0) / ns
            sel = (np.abs(r.d_nm) < half) & (r.s_nm >= s0) & (r.s_nm <= s1) & (r.u0_nm >= 0) & (r.u1_nm >= 0) & valid
            p = np.nonzero(sel)[0]
            js = np.clip(((r.s_nm[p] - s0) / ds).astype(int), 0, ns - 1)
            jd = np.clip(((r.d_nm[p] + half) / bd).astype(int), 0, nd - 1)
            pix.append(p)
            bins.append(offset + js * nd + jd)
            self.bin_rod += [k] * (ns * nd)
            self.bin_s += list(np.repeat(s0 + (np.arange(ns) + 0.5) * ds, nd))
            self.bin_d += list(np.tile(-half + (np.arange(nd) + 0.5) * bd, ns))
            offset += ns * nd
        pix, bins = np.concatenate(pix), np.concatenate(bins)
        count = np.bincount(bins, minlength=offset).astype(float)
        used = count > 0
        remap = -np.ones(offset, int)
        remap[used] = np.arange(used.sum())
        self.n_bins = int(used.sum())
        self.prof_pix = _t(pix, torch.long)
        self.prof_bin = _t(remap[bins], torch.long)
        self.prof_count = _t(count[used])
        obs = self.crop.image.ravel()
        var = self.var.cpu().numpy()
        self.prof_obs = _t(np.bincount(remap[bins], obs[pix], self.n_bins) / count[used])
        self.prof_var = _t(np.bincount(remap[bins], var[pix], self.n_bins) / count[used] ** 2)
        self.bin_rod = np.asarray(self.bin_rod)[used]
        self.bin_s = np.asarray(self.bin_s)[used]
        self.bin_d = np.asarray(self.bin_d)[used]

    def _window(self, rods):
        near = np.zeros(self.h * self.w, bool)
        for r in rods:
            near |= (np.abs(r.d_nm) < C.RECON_WINDOW_NM) & (r.u0_nm > -C.RECON_WINDOW_NM) & (r.u1_nm > -C.RECON_WINDOW_NM)
        eroded = ndi.binary_erosion(self.crop.valid, iterations=int(np.ceil(3 * C.RECON_SMOOTH_PX)), border_value=1)
        self.window = _t(near & eroded.ravel(), torch.bool)
        self.near = near

    def z_line(self, knots):
        """z on the dense centre-line samples of all rods."""
        return (self.line_basis * knots[self.line_rod]).sum(-1)

    def set_gauge_rods(self, rods):
        """Only these rod indices define the reference z = 0 (decided by user, 2026-11-11: only rods whose axis is visible
        in the image; a rod with its axis outside the crop shows only a flank, its brightness and distance trade off)."""
        sel = np.isin(self.line_rod.cpu().numpy(), np.asarray(list(rods), int))
        if not sel.any():
            raise ValueError("no rod left for the gauge")
        self.gauge_sel = _t(sel, torch.bool)

    def z_gauge(self, knots):
        """z on the centre-line samples that define the gauge z_ref (all rods unless set_gauge_rods was called)."""
        z = self.z_line(knots)
        sel = getattr(self, "gauge_sel", None)
        return z if sel is None else z[sel]


_NODES = {}


# 2. Forward-model quadrature and rod emission terms.
def _quadrature(n):
    if n not in _NODES:
        x, w = np.polynomial.legendre.leggauss(n)
        _NODES[n] = (_t(0.5 * np.pi * x), _t(0.5 * np.pi * w))
    return _NODES[n]


def rod_terms(spec, g, z, d, n_nodes=C.RECON_QUAD_NODES):
    """E (emission) and alpha (opacity) for depths z and distances d (same shape), without end taper."""
    sig = torch.sqrt(g["sigma0"] ** 2 + (g["k"] * torch.clamp(z, min=0.0)) ** 2)
    if "cyl" not in spec:
        alpha = torch.exp(-0.5 * (d / sig) ** 2)
        return M.brightness(spec, g, z) * alpha, alpha, sig
    phi, wq = _quadrature(n_nodes)
    r, beta = g["r"], g["beta"]
    cphi, sphi = torch.cos(phi), torch.sin(phi)
    zq = z[..., None] + r * (1.0 - cphi)
    gauss = torch.exp(-0.5 * ((d[..., None] - r * sphi) / sig[..., None]) ** 2) / (math.sqrt(2 * math.pi) * sig[..., None])
    E = (wq * r * cphi ** (beta + 1.0) * M.brightness(spec, g, zq) * gauss).sum(-1)
    alpha = _phi_cdf((r - d) / sig) - _phi_cdf((-r - d) / sig)
    return E, alpha, sig


# 3. Crop projection with the original occlusion/noise convention.
def render(ct: CropTensors, spec, g, scene, z_ref, tau=C.RECON_ORDER_TAU_NM, n_nodes=C.RECON_QUAD_NODES,
           return_parts=False):
    """Expected counts (h x w) of a crop."""
    z = (ct.basis * scene.knots[:, None, :]).sum(-1) - z_ref        # R x P
    d = ct.d if scene.shift is None else ct.d - scene.shift[:, None]
    E, alpha, sig = rod_terms(spec, g, z, d, n_nodes)
    taper = _phi_cdf(ct.u0 / sig) * _phi_cdf(ct.u1 / sig)
    E, alpha = E * taper, alpha * taper
    order = torch.sigmoid((z[:, None, :] - z[None, :, :]) / tau)     # [k, j]: rod j above rod k
    cover = 1.0 - alpha[None, :, :] * order
    eye = torch.eye(ct.R, dtype=torch.bool, device=DEVICE)[:, :, None]
    occl = torch.where(eye, torch.ones_like(cover), cover).prod(1)
    mu = scene.b * (1.0 - alpha).prod(0) + (E * occl).sum(0)
    s = torch.sqrt(ct.noise.a + ct.noise.b * torch.clamp(mu, min=0.0))
    x = mu / s
    mu_c = mu * _phi_cdf(x) + s * torch.exp(-0.5 * x * x) / math.sqrt(2 * math.pi)
    if return_parts:
        return mu_c.reshape(ct.h, ct.w), {"z": z, "E": E, "alpha": alpha, "occl": occl, "mu": mu}
    return mu_c.reshape(ct.h, ct.w)
