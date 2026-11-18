"""Whole-image depth/background fit, optional renderer calibration and conditional covariance."""
from __future__ import annotations
import numpy as np
import torch
from .. import config as C
from . import model as M
import hydrosim.recon.backend_full as B
from .renderer_sparse import render, components, smooth


class FullFit:
    """z knots of the free rods and the background grid. Optional (whole-image recalibration):
    per-rod width offsets eta (fit_eta), renderer parameters from the unconstrained vector gu
    (fit_globals), visibility limit (vis). Without them: renderer g fixed, as in the first run."""

    def __init__(self, si, spec, g, knots, bg_grid, eta=None, fit_eta=False, gu=None, fit_globals=False,
                 vis=False, fit_bg=True, fit_knots=True, k_fixed=None):
        """fit_knots False: the depth knots stay as given (renderer step of an alternating calibration);
        k_fixed: value of the width growth k that replaces the one in gu (decided by user, 2026-11-11: k = 0)."""
        self.fit_knots, self.k_fixed = fit_knots, k_fixed
        self.si, self.spec, self.g = si, spec, g
        self.knots, self.bg = knots, bg_grid
        self.eta = eta if eta is not None or not fit_eta else torch.zeros(si.R, dtype=B.DT, device=B.DEVICE)
        self.fit_eta, self.gu, self.fit_globals, self.vis, self.fit_bg = fit_eta, gu, fit_globals, vis, fit_bg
        self.obs_smooth = smooth(si.obs.reshape(si.h, si.w))
        self.free = torch.as_tensor(si.free, device=si.mask.device)
        self.opt_mask = si.mask & self.free[:, None]

    def pack(self):
        parts = []
        if self.fit_globals:
            parts.append(self.gu)
        if self.fit_knots:
            parts.append(self.knots[self.opt_mask])
        if self.fit_eta:
            parts.append(self.eta[self.free])
        if self.fit_bg:
            parts.append(self.bg.reshape(-1) / 1000.0)
        return torch.cat(parts).detach().clone()

    def unpack(self, x):
        i = 0
        gu = self.gu
        if self.fit_globals:
            gu = x[:len(self.gu)]
            i = len(self.gu)
        knots = self.knots
        if self.fit_knots:
            n = int(self.opt_mask.sum())
            knots = self.knots.detach().masked_scatter(self.opt_mask, x[i:i + n])
            i += n
        eta = self.eta
        if self.fit_eta:
            m = int(self.free.sum())
            eta = self.eta.detach().masked_scatter(self.free, x[i:i + m])
            i += m
        bg = x[i:].reshape(self.si.bg_shape) * 1000.0 if self.fit_bg else self.bg
        return knots, bg, eta, gu

    def renderer(self, gu):
        g = M.natural(self.spec, gu) if self.fit_globals or gu is not None else self.g
        if self.k_fixed is not None:
            g = dict(g, k=torch.as_tensor(self.k_fixed, dtype=B.DT, device=B.DEVICE))
        return g

    def objective(self, x, detail=False):
        knots, bg, eta, gu = self.unpack(x)
        g = self.renderer(gu)
        sim = render(self.si, self.spec, g, knots, bg, eta=eta, vis=self.vis)
        c = components(self.si, sim, knots, bg, self.obs_smooth)
        F_ = c["F"]
        if eta is not None:
            F_ = F_ + 0.5 * ((eta[self.free] / C.RECON_FULL_WIDTH_PRIOR) ** 2).sum()
        c["F"] = F_
        return (F_, c, sim) if detail else F_

    def optimise(self, max_iter=2000, log=print):
        x0 = self.pack().requires_grad_(True)
        opt = torch.optim.LBFGS([x0], lr=1.0, max_iter=max_iter, history_size=50, line_search_fn="strong_wolfe",
                                tolerance_grad=1e-9, tolerance_change=1e-12)
        n = {"evals": 0, "nonfinite": 0}
        best = {"f": float("inf"), "x": x0.detach().clone()}

        def closure():
            opt.zero_grad()
            f = self.objective(x0)
            n["evals"] += 1
            if not torch.isfinite(f):
                # a non-finite trial point counts as very bad, so the line search steps back
                n["nonfinite"] += 1
                return torch.tensor(1e30, dtype=B.DT, device=x0.device) + 0.0 * x0.sum()
            f.backward()
            if not torch.isfinite(x0.grad).all():
                n["nonfinite"] += 1
                x0.grad = torch.nan_to_num(x0.grad, nan=0.0, posinf=0.0, neginf=0.0)
            if f.item() < best["f"]:
                best["f"], best["x"] = f.item(), x0.detach().clone()
            return f
        opt.step(closure)
        if n["nonfinite"]:
            log(f"    L-BFGS: {n['nonfinite']} non-finite trial points rejected, best point kept")
        knots, bg, eta, gu = self.unpack(best["x"])
        self.knots, self.bg = knots.detach(), bg.detach()
        self.eta = None if eta is None else eta.detach()
        if self.fit_globals:
            self.gu = gu.detach().clone()
        F_, c, _ = self.evaluate()
        log(f"    L-BFGS: {n['evals']} evaluations, F = {F_:.1f}, S = {c['S']:.3f}")
        return F_

    def evaluate(self):
        with torch.no_grad():
            F_, c, sim = self.objective(self.pack(), detail=True)
        return float(F_), {k: (float(v) if torch.is_tensor(v) and v.numel() == 1 else v) for k, v in c.items()}, sim

    def hvp(self, v):
        x = self.pack().requires_grad_(True)
        f = self.objective(x)
        (gr,) = torch.autograd.grad(f, x, create_graph=True)
        (hv,) = torch.autograd.grad(gr @ v, x)
        return hv.detach()


def block_covariance(fit: FullFit, groups, log=print):
    """Per-rod covariance of the knots from Hessian-vector products: rods in one group never share
    a pixel, so H v for v = (slot j of every rod in a group) gives each rod's own block
    H[(k, i), (k, j)] (coupling to the background and through the global NCC terms neglected).
    Scaled with the reduced chi2 of the profile term."""
    si = fit.si
    mask = si.mask.cpu().numpy()
    n_k = int(mask.sum())
    flat_index = -np.ones(mask.shape, int)
    flat_index[mask] = np.arange(n_k)
    nx = fit.pack().numel()
    H = np.zeros((si.R, si.K, si.K))
    for gi, grp in enumerate(groups):
        for j in range(4):
            v = torch.zeros(nx, dtype=B.DT, device=B.DEVICE)
            idx = [flat_index[k, j] for k in grp if mask[k, j]]
            if not idx:
                continue
            v[idx] = 1.0
            hv = fit.hvp(v).cpu().numpy()
            for k in grp:
                if mask[k, j]:
                    for i in range(4):
                        if mask[k, i]:
                            H[k, i, j] = hv[flat_index[k, i]]
    _, c, _ = fit.evaluate()
    s2 = max(c["chi2"] / max(c["n_bins"] - nx, 1), 1.0)
    cov = np.zeros_like(H)
    for k in range(si.R):
        m = mask[k]
        Hk = 0.5 * (H[k][np.ix_(m, m)] + H[k][np.ix_(m, m)].T)
        w, V = np.linalg.eigh(Hk)
        inv = np.where(w > 1e-12 * max(abs(w).max(), 1e-30), 1 / np.where(w > 0, w, 1), 0)
        cov[k][np.ix_(m, m)] = s2 * (V * inv) @ V.T
    log(f"    block Hessian: {len(groups)} groups x 4 slots, reduced chi2 s2 = {s2:.2f}")
    return cov, s2


def colour_groups(rods, shape, reach_nm=10.0):
    """Greedy colouring: rods whose cores (|d| < reach) share a pixel get different groups."""
    owner = {}
    adj = [set() for _ in rods]
    for k, r in enumerate(rods):
        for p in r.pix[np.abs(r.d_nm) < reach_nm]:
            for o in owner.get(p, ()):
                adj[k].add(o)
                adj[o].add(k)
            owner.setdefault(p, []).append(k)
    colour = -np.ones(len(rods), int)
    for k in np.argsort([-len(a) for a in adj]):
        used = {colour[o] for o in adj[k] if colour[o] >= 0}
        c = 0
        while c in used:
            c += 1
        colour[k] = c
    return [list(np.nonzero(colour == c)[0]) for c in range(colour.max() + 1)]
