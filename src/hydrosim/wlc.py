"""
Random network of worm-like fibrils in a periodic box (user, 2026-12-13: "einen Würfel von 500 Nanometer mit einem Netz ausfüllen,
gleiche Menge an Fibrillen mit ähnlicher Fibrillen-Persistenzlänge, das Lambda 1 entspricht und einem Netz, das Lambda 1.2 entspricht").

Unlike hydrosim.network (port of the 3D-print generator: fibrils steered around each other, end/contact/reinforcement bridges, which
at phi = 7.5 % bends the fibrils to a measured Lp of ~20 nm for an input of 56 nm), the fibrils here are independent worm-like chains:
  start        uniform in the box, first tangent uniform on the sphere;
  tangent      Markov chain on the unit sphere, each step of length step_nm drawn from the von Mises-Fisher distribution around the
               previous tangent with kappa solving coth(kappa) - 1/kappa = exp(-step / Lp); the kernel is rotationally symmetric, so
               <t(0).t(s)> = exp(-s / Lp) exactly (3D worm-like chain);
  length       every fibril contour_nm, the last one shortened so that the total length equals length_density x volume exactly;
  overlap      fibrils may interpenetrate (random fibres as in Ogston's pore model behind Amsden), no bridges.
Centre lines are unwrapped (hydrosim.network.Network convention; Network.spheres wraps them into the box).
scale(): isotropic affine expansion by lambda (all coordinates and the box x lambda, fibril radius kept): length density / lambda^2,
Lp x lambda, mesh x lambda.
"""
from __future__ import annotations

import numpy as np
from scipy.optimize import brentq

from .network import Network, NetworkParams


def vmf_kappa(step_nm, persistence_nm):
    """kappa of the von Mises-Fisher step kernel with mean cosine exp(-step / Lp) (coth k - 1/k = Langevin function)."""
    target = np.exp(-step_nm / persistence_nm)
    return brentq(lambda k: 1.0 / np.tanh(k) - 1.0 / k - target, 1e-6, 1e8)


def _vmf_step(t, kappa, rng):
    """New unit tangents around the rows of t (n x 3), von Mises-Fisher with concentration kappa."""
    n = len(t)
    u = rng.random(n)
    w = 1.0 + np.log(u + (1.0 - u) * np.exp(-2.0 * kappa)) / kappa
    a = np.cross(t, np.array([1.0, 0.0, 0.0]))
    bad = np.linalg.norm(a, axis=1) < 1e-6
    a[bad] = np.cross(t[bad], np.array([0.0, 1.0, 0.0]))
    a /= np.linalg.norm(a, axis=1, keepdims=True)
    b = np.cross(t, a)
    ph = rng.uniform(0.0, 2.0 * np.pi, n)
    s = np.sqrt(np.clip(1.0 - w * w, 0.0, None))
    v = w[:, None] * t + s[:, None] * (np.cos(ph)[:, None] * a + np.sin(ph)[:, None] * b)
    return v / np.linalg.norm(v, axis=1, keepdims=True)


def wlc_network(box_nm, length_density_nm2, persistence_nm, contour_nm, radius_nm, step_nm=1.0, seed=0):
    """Network of independent worm-like fibrils with total length length_density_nm2 x volume in the periodic box (see module)."""
    box = np.broadcast_to(np.asarray(box_nm, float), (3,)).copy()
    rng = np.random.default_rng(seed)
    total = length_density_nm2 * float(np.prod(box))
    n_full = int(total // contour_nm)
    lengths = [contour_nm] * n_full + ([total - n_full * contour_nm] if total - n_full * contour_nm >= 2 * step_nm else [])
    kappa = vmf_kappa(step_nm, persistence_nm)
    lines = []
    for L in lengths:
        n = int(round(L / step_nm))
        st = L / n
        k = kappa if st == step_nm else vmf_kappa(st, persistence_nm)
        t = np.empty((n, 3))
        v = rng.normal(size=3)
        t[0] = v / np.linalg.norm(v)
        for i in range(1, n):
            t[i] = _vmf_step(t[i - 1:i], k, rng)[0]
        p0 = rng.random(3) * box
        lines.append(np.vstack([p0, p0 + np.cumsum(st * t, axis=0)]))
    params = NetworkParams(box=tuple(box), phi_target=float(np.pi * radius_nm ** 2 * length_density_nm2), persistence_nm=persistence_nm,
                           contour_nm=contour_nm, d_mean_nm=2.0 * radius_nm, d_sd_nm=0.0, step_nm=step_nm, adhesion_gap_nm=0.0, seed=seed)
    net = Network(params, lines, np.full(len(lines), float(radius_nm)), ["fibril"] * len(lines))
    net.stats.update({"fibrils": len(lines), "fibril length density (nm^-2)": total_length(net) / float(np.prod(box)),
                      "persistence input (nm)": persistence_nm, "contour (nm)": contour_nm, "generator": "hydrosim.wlc"})
    return net


def total_length(net):
    return float(sum(np.linalg.norm(np.diff(l_, axis=0), axis=1).sum() for l_ in net.lines))


def scale(net, lam):
    """Isotropic affine expansion by lam: coordinates and box x lam, fibril radii kept."""
    p = net.params
    box = tuple(float(b) * lam for b in p.box)
    params = NetworkParams(box=box, phi_target=p.phi_target / lam ** 2, persistence_nm=p.persistence_nm * lam, contour_nm=p.contour_nm * lam,
                           d_mean_nm=p.d_mean_nm, d_sd_nm=p.d_sd_nm, step_nm=p.step_nm * lam, adhesion_gap_nm=p.adhesion_gap_nm, seed=p.seed)
    out = Network(params, [np.asarray(l_) * lam for l_ in net.lines], np.asarray(net.radii).copy(), list(net.kinds))
    out.stats.update(dict(net.stats))
    out.stats.update({"affine lambda": lam, "fibril length density (nm^-2)": total_length(out) / float(np.prod(box))})
    return out
