"""
Rod model and renderer parameters.

Rod: XY centre line fixed (data.Rod). Free is the depth z(s) of the rod top below the
reference along the arc length s, a natural cubic spline through 2-4 knot values
(data.knot_count: 2 knots = offset and slope for the short border pieces). z >= 0 points
into the sample. Reference z = 0: the highest point of all training rods (gauge, see
optimize.py); the absolute depth below the cut surface is not part of the model.

Global renderer parameters (the same for all crops, one image, one detector setting):
  A0      signal of a rod top at z = 0 (counts, profile peak)
  brightness law "exp": A(z) = A0 exp(-z / lam), lam FIXED at RECON_LAMBDA_NM (scale unit)
  brightness law "lin": A(z) = A0 (1 - z / D)_+^gamma as hydrosim/sem.py, D = RECON_FIT_DEPTH_NM (internal unit),
          gamma = SEM_DEPTH_EXPONENT (both fixed)
  sigma0  apparent half width (Gaussian sd, nm) of a rod at z = 0
  k       growth of the width with depth, sigma(z)^2 = sigma0^2 + (k z)^2
Cross-section ("shape"):
  gauss   Gaussian stroke (default): emission A(z) g(d), opacity g(d), g = exp(-d^2 / 2 sigma^2)
  cyl     comparison model, cylinder of radius r with profile P(t) = (1 - (t/r)^2)^(beta/2)
          (beta = 1 projected thickness, 0 flat, < 0 bright SE rims), every surface point
          attenuated with its own depth, blurred with sigma; extra parameters r, beta
Specs: "exp", "lin" (Gaussian stroke), "exp-cyl" (cylinder, lam free, comparison only).
Parameters are optimised in an unconstrained space (log for positive values,
beta = BETA_MIN + softplus(raw)).

Depth scale. For the Gaussian stroke the image is exactly invariant under
(z, lam, k) -> (c z, c lam, k / c) (and (z, D, k) -> (c z, c D, k / c) for "lin"): brightness and
width only fix the optical depth z / lam. With a free exponent gamma the power law is nearly
invariant as well (tests: scale off by a factor 0.4-1.7 between noise realisations). The length
scale is therefore FIXED from outside (lam or D); depths in nm are conditional on that value and
scale linearly with it.
Per crop (scene, not renderer): background level b (counts) of the unsegmented deeper material.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import torch
import torch.nn.functional as F

from .. import config as C

SPECS = {"exp": ("A0", "sigma0", "k"),
         "lin": ("A0", "sigma0", "k"),
         "exp-cyl-free": ("A0", "lam", "sigma0", "k", "r", "beta"),
         "exp-cyl": ("A0", "lam", "sigma0", "k", "r", "beta")}
UNITS = {"A0": "counts", "lam": "nm", "D": "nm", "gamma": "", "sigma0": "nm", "k": "", "r": "nm", "beta": ""}


def natural(spec, gu):
    """Unconstrained vector -> dict of natural parameters (torch, differentiable)."""
    out = {}
    for i, name in enumerate(SPECS[spec]):
        out[name] = C.RECON_BETA_MIN + F.softplus(gu[i]) if name == "beta" else torch.exp(gu[i])
    return out


def unconstrained(spec, values, device="cpu"):
    v = []
    for name in SPECS[spec]:
        x = float(values[name])
        v.append(np.log(np.expm1(x - C.RECON_BETA_MIN)) if name == "beta" else np.log(x))
    return torch.tensor(v, dtype=torch.float64, device=device)


def natural_jacobian(spec, gu):
    """d natural / d unconstrained (diagonal) for the delta method."""
    j = []
    for i, name in enumerate(SPECS[spec]):
        j.append(torch.sigmoid(gu[i]) if name == "beta" else torch.exp(gu[i]))
    return torch.stack(j)


def scale(spec, g=None):
    """Fixed (or, for the cylinder comparison, fitted) depth scale of a spec, nm."""
    if g is not None and "lam" in g:
        return g["lam"]
    return C.RECON_LAMBDA_NM if spec.startswith("exp") else C.RECON_FIT_DEPTH_NM


def brightness(spec, g, z):
    if spec.startswith("exp"):
        return g["A0"] * torch.exp(-z / scale(spec, g))
    return g["A0"] * torch.clamp(1.0 - z / C.RECON_FIT_DEPTH_NM, min=1e-9) ** C.SEM_DEPTH_EXPONENT


def depth_from_brightness(spec, g, ratio):
    """Inverse of A(z) / A0 for the start values of z (numpy)."""
    ratio = np.clip(ratio, 0.02, 1.0)
    if spec.startswith("exp"):
        return -float(scale(spec, g)) * np.log(ratio)
    return C.RECON_FIT_DEPTH_NM * (1.0 - ratio ** (1.0 / C.SEM_DEPTH_EXPONENT))


def start_values(spec, A0, k):
    """Start values with the width growth k from the multi-start list."""
    s = {key: v for key, v in C.RECON_START.items() if key in SPECS[spec]}
    s["A0"], s["k"] = A0, k
    if "lam" in SPECS[spec]:
        s["lam"] = C.RECON_LAMBDA_NM
    return s


@dataclass
class Scene:
    """Free parameters of one crop: z knots (R x 4, unused entries masked) and background.
    shift: optional perpendicular shift of each centre line (nm, sensitivity check only; the
    task keeps XY fixed, so the main fit has shift = None)."""
    knots: torch.Tensor
    mask: torch.Tensor
    b: torch.Tensor
    shift: torch.Tensor = None

    def clone(self):
        return Scene(self.knots.detach().clone(), self.mask, self.b.detach().clone(),
                     None if self.shift is None else self.shift.detach().clone())
