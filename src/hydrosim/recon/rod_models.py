"""
Rod renderer variants for the simplification protocol (user plan of 2026-11-24, docs/task_rod_renderer_simplification.md).

renderer.rod_terms and renderer.render stay unchanged; a RodModel selects a variant and the status quo is delegated to them
(identical numbers). All variants keep the signature of rod_terms: E (emission), alpha (opacity), sigma (blur at the rod top).

Cylinder (status quo, renderer.rod_terms "exp-cyl-free"):
  E = int P(t) A(z + h(t)) G_sigma(d - t) dt,  t = r sin(phi),  h = r (1 - cos phi),  P = cos^beta(phi),  A(z) = A0 exp(-z / lam)
  alpha = Phi((r - d) / sigma) - Phi((-r - d) / sigma)
Because A is exponential, A(z + h) = A(z) exp(-h / lam): the cross profile is A(z) (w * G_sigma)(d) with the surface weight
  w(t) = cos^beta(phi) exp(-h / lam), which depends only on the global parameters r, beta, lam.
gauss_moment: w * G_sigma is replaced by the Gaussian with the same area and variance,
  F = int w dt,  m2 = int t^2 w dt / F,  sigma_eff^2 = sigma(z)^2 + m2,  E = A(z) F G_{sigma_eff}(d)
  For lam -> inf, F = r sqrt(pi) Gamma(beta/2 + 1) / Gamma(beta/2 + 3/2) and m2 = r^2 / (beta + 3), the formulas of the plan; with a
  finite lam the attenuation over the surface depth h makes the profile narrower and is included here (plan_moments gives the plan's
  version for comparison). F and m2 use the same Gauss-Legendre nodes, but once per parameter set instead of once per pixel.
  alpha stays the analytic cylinder opacity (two error functions, no quadrature).
gauss_empirical: E = P0 exp(-z / z_att) exp(-d^2 / 2 sigma(z)^2), alpha = exp(-d^2 / 2 sigma(z)^2), the Gaussian stroke of model.py
  (parameter names A0 = P0, lam = z_att, sigma0 = s0). The image is exactly invariant under (z, z_att, k) -> (c z, c z_att, k / c),
  so z_att is held fixed (lam_free = False) at a value given by the run.
hybrid: cylinder for the rods in cyl_rows (rho = r / sigma above a threshold, chosen by the caller), gauss_moment for the others.
depth (growth of the blur): clamp sigma^2 = sigma0^2 + (k max(z, 0))^2 (status quo); abs sigma^2 = sigma0^2 + (k z)^2;
  free_asym sigma^2 = sigma0^2 + (k max(z, 0))^2 + (k_neg min(z, 0))^2.
sigma_per_node: the cylinder nodes use sigma(z + h) instead of sigma(z); gauss_moment uses sigma(z + <h>)^2 + k^2 Var(h) (w-weighted).
stable_alpha: alpha = (erfc((|d| - r) / sqrt2 sigma) - erfc((|d| + r) / sqrt2 sigma)) / 2 (no cancellation of two values near 1).
positive: "exp" (status quo, log parameters) or "softplus" for lam, sigma0, k, r, k_neg; A0 always log (a scale of ~1e5 counts).
render_v renders a crop (renderer.render), render_image a whole image (renderer_sparse.SparseImage, the GPU runs of rod_protocol); the
quadrature nodes follow the device of the computation.
"""
from __future__ import annotations

import math
from dataclasses import asdict, dataclass

import numpy as np
import torch
import torch.nn.functional as F

from .. import config as C
from . import renderer as RD
from .renderer import DEVICE, DT, _phi_cdf

NAMES_CYL = ("A0", "lam", "sigma0", "k", "r", "beta")
NAMES_EMP = ("A0", "lam", "sigma0", "k")
MODELS = ("cylinder", "gauss_moment", "gauss_empirical", "hybrid")
DEPTHS = ("clamp", "abs", "free_asym")
SQRT2 = math.sqrt(2.0)


@dataclass(frozen=True)
class RodModel:
    model: str = "cylinder"
    depth: str = "clamp"
    sigma_per_node: bool = False
    n_nodes: int = C.RECON_QUAD_NODES
    positive: str = "exp"
    stable_alpha: bool = False
    beta_free: bool = False
    lam_free: bool = True

    def __post_init__(self):
        if self.model not in MODELS or self.depth not in DEPTHS or self.positive not in ("exp", "softplus"):
            raise ValueError(f"unknown rod model {self}")
        if self.model == "gauss_empirical" and self.lam_free:
            raise ValueError("gauss_empirical: z_att (lam) must be fixed, the image is invariant under (z, z_att, k) -> (c z, c z_att, k / c)")

    @property
    def names(self):
        base = NAMES_EMP if self.model == "gauss_empirical" else NAMES_CYL
        return base + (("k_neg",) if self.depth == "free_asym" else ())

    def status_quo(self):
        return (self.model == "cylinder" and self.depth == "clamp" and not self.sigma_per_node and self.positive == "exp"
                and not self.stable_alpha)

    def free_mask(self):
        return np.array([not ((n == "beta" and not self.beta_free) or (n == "lam" and not self.lam_free)) for n in self.names])

    def as_dict(self):
        return asdict(self)


# ── parameters ──
def _softplus_inv(x):
    return x + np.log(-np.expm1(-x))


def natural(m: RodModel, gu):
    out = {}
    for i, n in enumerate(m.names):
        if n == "beta":
            out[n] = C.RECON_BETA_MIN + F.softplus(gu[i])
        elif n == "A0" or m.positive == "exp":
            out[n] = torch.exp(gu[i])
        else:
            out[n] = F.softplus(gu[i])
    return out


def unconstrained(m: RodModel, values, device=DEVICE):
    v = []
    for n in m.names:
        x = float(values[n])
        if n == "beta":
            v.append(np.log(np.expm1(x - C.RECON_BETA_MIN)))
        elif n == "A0" or m.positive == "exp":
            v.append(np.log(x))
        else:
            v.append(_softplus_inv(x))
    return torch.tensor(v, dtype=DT, device=device)


def jacobian(m: RodModel, gu):
    """d natural / d unconstrained (diagonal), for the delta method."""
    j = []
    for i, n in enumerate(m.names):
        if n == "beta" or (n != "A0" and m.positive == "softplus"):
            j.append(torch.sigmoid(gu[i]))
        else:
            j.append(torch.exp(gu[i]))
    return torch.stack(j)


def brightness(g, z):
    return g["A0"] * torch.exp(-z / g["lam"])


# ── geometry of the blur and the opacity ──
def sigma2(m: RodModel, g, z):
    if m.depth == "clamp":
        return g["sigma0"] ** 2 + (g["k"] * torch.clamp(z, min=0.0)) ** 2
    if m.depth == "abs":
        return g["sigma0"] ** 2 + (g["k"] * z) ** 2
    return g["sigma0"] ** 2 + (g["k"] * torch.clamp(z, min=0.0)) ** 2 + (g["k_neg"] * torch.clamp(z, max=0.0)) ** 2


def cyl_alpha(m: RodModel, r, d, sig):
    if m.stable_alpha:
        a = torch.abs(d)
        return 0.5 * (torch.special.erfc((a - r) / (SQRT2 * sig)) - torch.special.erfc((a + r) / (SQRT2 * sig)))
    return _phi_cdf((r - d) / sig) - _phi_cdf((-r - d) / sig)


_QUAD = {}


def _quad(n_nodes, device):
    """Gauss-Legendre nodes of renderer._quadrature on the device of the computation (the whole-image runs are on the GPU)."""
    key = (n_nodes, str(device))
    if key not in _QUAD:
        phi, wq = RD._quadrature(n_nodes)
        _QUAD[key] = (phi.to(device), wq.to(device))
    return _QUAD[key]


def node_spacing(n_nodes):
    """Largest spacing of the Gauss-Legendre nodes in phi (rad): r * spacing must stay below sigma."""
    phi, _ = RD._quadrature(n_nodes)
    p = phi.cpu().numpy()
    return float(np.max(np.diff(np.concatenate([[-0.5 * np.pi], p, [0.5 * np.pi]]))))


def surface_moments(m: RodModel, g):
    """Area F, variance m2 of the attenuated surface weight w(t) and mean / variance of the surface depth h under w."""
    r, beta, lam = g["r"], g["beta"], g["lam"]
    phi, wq = _quad(m.n_nodes, r.device)
    c = torch.cos(phi)
    h = r * (1.0 - c)
    w = wq * r * c * c ** beta * torch.exp(-h / lam)            # dt = r cos(phi) dphi
    Fa = w.sum()
    m2 = (w * (r * torch.sin(phi)) ** 2).sum() / Fa
    hbar = (w * h).sum() / Fa
    var_h = (w * (h - hbar) ** 2).sum() / Fa
    return Fa, m2, hbar, var_h


def plan_moments(r, beta):
    """The plan's formulas (no attenuation over the surface): F = r sqrt(pi) Gamma(beta/2+1) / Gamma(beta/2+3/2), m2 = r^2/(beta+3)."""
    Fa = r * math.sqrt(math.pi) * math.gamma(beta / 2 + 1) / math.gamma(beta / 2 + 1.5)
    return Fa, r * r / (beta + 3.0)


# ── emission terms ──
def _cylinder(m: RodModel, g, z, d):
    if m.status_quo() and z.device == torch.device(DEVICE):
        return RD.rod_terms("exp-cyl-free", g, z, d, m.n_nodes)
    # on another device (GPU) the status quo takes this branch: with clamp, sigma(z) at the rod top and the plain opacity it is the
    # same formula as renderer.rod_terms (test_rod_models_gpu_status_quo_identical)
    phi, wq = _quad(m.n_nodes, z.device)
    r, beta = g["r"], g["beta"]
    cphi, sphi = torch.cos(phi), torch.sin(phi)
    sig = torch.sqrt(sigma2(m, g, z))
    zq = z[..., None] + r * (1.0 - cphi)
    sq = torch.sqrt(sigma2(m, g, zq)) if m.sigma_per_node else sig[..., None]
    gauss = torch.exp(-0.5 * ((d[..., None] - r * sphi) / sq) ** 2) / (math.sqrt(2 * math.pi) * sq)
    E = (wq * r * cphi ** (beta + 1.0) * brightness(g, zq) * gauss).sum(-1)
    return E, cyl_alpha(m, r, d, sig), sig


def _moment(m: RodModel, g, z, d, moments=None):
    Fa, m2, hbar, var_h = surface_moments(m, g) if moments is None else moments
    sig2 = sigma2(m, g, z)
    if m.sigma_per_node:
        zc = z + hbar
        kk = g["k"] if m.depth != "free_asym" else torch.where(zc >= 0, g["k"], g["k_neg"])
        if m.depth == "clamp":
            kk = torch.where(zc >= 0, g["k"], torch.zeros_like(g["k"]))
        s2e = sigma2(m, g, zc) + kk ** 2 * var_h + m2
    else:
        s2e = sig2 + m2
    E = brightness(g, z) * Fa * torch.exp(-0.5 * d * d / s2e) / torch.sqrt(2 * math.pi * s2e)
    sig = torch.sqrt(sig2)
    return E, cyl_alpha(m, g["r"], d, sig), sig


def _empirical(m: RodModel, g, z, d):
    sig = torch.sqrt(sigma2(m, g, z))
    alpha = torch.exp(-0.5 * (d / sig) ** 2)
    return brightness(g, z) * alpha, alpha, sig


def rod_terms_v(m: RodModel, g, z, d, cyl_rows=None):
    """E, alpha, sigma of the variant m for depths z and distances d (same shape, rods along the first axis for hybrid)."""
    if m.model == "cylinder":
        return _cylinder(m, g, z, d)
    if m.model == "gauss_empirical":
        return _empirical(m, g, z, d)
    E, alpha, sig = _moment(m, g, z, d)
    if m.model == "hybrid" and cyl_rows is not None and len(cyl_rows):
        idx = torch.as_tensor(np.asarray(cyl_rows), dtype=torch.long, device=z.device)
        Ec, _, _ = _cylinder(RodModel(**{**m.as_dict(), "model": "cylinder"}), g, z[idx], d[idx])
        E = E.index_put((idx,), Ec)
    return E, alpha, sig


# ── crop rendering (renderer.render with rod_terms_v) ──
def render_v(ct, m: RodModel, g, scene, z_ref, tau=C.RECON_ORDER_TAU_NM, cyl_rows=None, return_parts=False):
    if m.status_quo():
        return RD.render(ct, "exp-cyl-free", g, scene, z_ref, tau, m.n_nodes, return_parts)
    z = (ct.basis * scene.knots[:, None, :]).sum(-1) - z_ref
    d = ct.d if scene.shift is None else ct.d - scene.shift[:, None]
    E, alpha, sig = rod_terms_v(m, g, z, d, cyl_rows)
    taper = _phi_cdf(ct.u0 / sig) * _phi_cdf(ct.u1 / sig)
    E, alpha = E * taper, alpha * taper
    order = torch.sigmoid((z[:, None, :] - z[None, :, :]) / tau)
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


# ── whole-image rendering (renderer_sparse.render with rod_terms_v) ──
def render_image(si, m: RodModel, g, z, bg_grid, tau=C.RECON_ORDER_TAU_NM, cyl_entries=None):
    """Expected counts (h x w) of a renderer_sparse.SparseImage: z = depth of every entry (frame of the gauge), the profile of the
    variant m, end taper, the "over" composition per entry (background visibility, occlusion pairs) and the censored mean exactly
    as renderer_sparse.render. cyl_entries: hybrid, indices of the entries of the cylinder rods."""
    E, alpha, sig = rod_terms_v(m, g, z, si.e_d, cyl_entries)
    taper = _phi_cdf(si.e_u0 / sig) * _phi_cdf(si.e_u1 / sig)
    E, alpha = E * taper, alpha * taper
    P = si.h * si.w
    log1m = torch.log1p(-torch.clamp(alpha, max=1.0 - 1e-12))
    logT = torch.zeros(P, dtype=z.dtype, device=z.device).index_add_(0, si.e_pix, log1m)
    if si.pair_a.numel():
        cover = torch.log1p(-torch.clamp(alpha[si.pair_b] * torch.sigmoid((z[si.pair_a] - z[si.pair_b]) / tau), max=1.0 - 1e-12))
        logO = torch.zeros_like(z).index_add_(0, si.pair_a, cover)
    else:
        logO = torch.zeros_like(z)
    emit = torch.zeros(P, dtype=z.dtype, device=z.device).index_add_(0, si.e_pix, E * torch.exp(logO))
    mu = si.bg_field(bg_grid).reshape(-1) * torch.exp(logT) + emit
    s = torch.sqrt(torch.clamp(si.noise.a + si.noise.b * torch.clamp(mu, min=0.0), min=si.noise.floor))
    x = mu / s
    mu_c = mu * _phi_cdf(x) + s * torch.exp(-0.5 * x * x) / math.sqrt(2 * math.pi)
    return mu_c.reshape(si.h, si.w)


def as_torch(g):
    return {k: torch.as_tensor(float(v), dtype=DT, device=DEVICE) for k, v in g.items()}
