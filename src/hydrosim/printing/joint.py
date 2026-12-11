"""
Joint depth fit of two simultaneously acquired detector images of the same scan (T1 = BSE, T2 = SE; FEI dual
detector, pixel-registered). User, 2026-10-15: use the second signal to constrain the depth.

Shared by both images: centre lines, the depth knots of every rod and its width factor eta (the fibril).
Per image: renderer (A0, sigma0, k), background grid and noise model. The SE signal falls off with depth on its own
scale: it is rendered with z / q (q = SE visible depth / BSE visible depth, fitted), i.e. brightness, visibility limit
and width growth of the SE image follow the stretched depth axis, the depth order (occlusion) is the same.

Objective: F_BSE + F_SE of renderer_sparse.components (Gaussian-stroke renderer, censored mean, var = a + b I), the curvature
prior of the knots counted once, the width prior of eta once.
"""
from __future__ import annotations

import time

import numpy as np
import torch

from .. import config as C
from hydrosim.recon import model as M
from hydrosim.recon import renderer_sparse as SP
import hydrosim.recon.backend_full as B


def clip_lines(lines_px, z_lines, window, px_nm, min_nm):
    """Cut centre lines to an image window (y0, y1, x0, x1) for a fit on a subset of the image (user, 2026-10-15:
    shorter computation). lines_px: list of (N x 2) polylines (x, y) in full-image pixels, z_lines: depth at every
    point. Every run of consecutive points inside the window that is at least min_nm long becomes one piece, in window
    coordinates. Returns [(parent index, xy, z)]."""
    y0, y1, x0, x1 = window
    out = []
    for k, (xy, z) in enumerate(zip(lines_px, z_lines)):
        xy, z = np.asarray(xy, float), np.asarray(z, float)
        inside = (xy[:, 0] >= x0) & (xy[:, 0] <= x1 - 1) & (xy[:, 1] >= y0) & (xy[:, 1] <= y1 - 1)
        edges = np.flatnonzero(np.diff(np.concatenate([[0], inside.astype(int), [0]])))
        for a, b in zip(edges[::2], edges[1::2]):
            p = xy[a:b]
            if len(p) < 2 or np.sum(np.hypot(*np.diff(p, axis=0).T)) * px_nm < min_nm:
                continue
            out.append((k, p - [x0, y0], z[a:b]))
    return out


class JointFit:
    def __init__(self, si_b, si_s, spec, knots, bg_b, bg_s, eta, gu_b=None, gu_s=None, g_b=None, g_s=None, q=1.0,
                 fit_globals=True, fit_q=True, fit_eta=True, vis=True):
        self.si_b, self.si_s, self.spec = si_b, si_s, spec
        self.knots, self.bg_b, self.bg_s = knots, bg_b, bg_s
        self.eta = eta if eta is not None else torch.zeros(si_b.R, dtype=B.DT, device=B.DEVICE)
        self.gu_b, self.gu_s, self.g_b, self.g_s = gu_b, gu_s, g_b, g_s
        self.lq = torch.tensor([float(torch.log(torch.tensor(q)))], dtype=B.DT, device=B.DEVICE)
        self.fit_globals, self.fit_q, self.fit_eta, self.vis = fit_globals, fit_q, fit_eta, vis
        self.obs_b = SP.smooth(si_b.obs.reshape(si_b.h, si_b.w))
        self.obs_s = SP.smooth(si_s.obs.reshape(si_s.h, si_s.w))
        self.free = torch.as_tensor(si_b.free, device=si_b.mask.device)
        self.opt_mask = si_b.mask & self.free[:, None]

    def pack(self):
        parts = []
        if self.fit_globals:
            parts += [self.gu_b, self.gu_s]
        if self.fit_q:
            parts.append(self.lq)
        parts.append(self.knots[self.opt_mask])
        if self.fit_eta:
            parts.append(self.eta[self.free])
        parts += [self.bg_b.reshape(-1) / 1000.0, self.bg_s.reshape(-1) / 1000.0]
        return torch.cat(parts).detach().clone()

    def unpack(self, x):
        i = 0
        gu_b, gu_s = self.gu_b, self.gu_s
        if self.fit_globals:
            n = len(self.gu_b)
            gu_b, gu_s = x[:n], x[n:2 * n]
            i = 2 * n
        lq = self.lq
        if self.fit_q:
            lq = x[i:i + 1]
            i += 1
        n = int(self.opt_mask.sum())
        knots = self.knots.detach().masked_scatter(self.opt_mask, x[i:i + n])
        i += n
        eta = self.eta
        if self.fit_eta:
            m = int(self.free.sum())
            eta = self.eta.detach().masked_scatter(self.free, x[i:i + m])
            i += m
        nb = self.bg_b.numel()
        bg_b = x[i:i + nb].reshape(self.bg_b.shape) * 1000.0
        bg_s = x[i + nb:].reshape(self.bg_s.shape) * 1000.0
        return gu_b, gu_s, lq, knots, eta, bg_b, bg_s

    def globals_(self, gu_b, gu_s):
        if self.fit_globals:
            return M.natural(self.spec, gu_b), M.natural(self.spec, gu_s)
        return self.g_b, self.g_s

    def objective(self, x, detail=False):
        gu_b, gu_s, lq, knots, eta, bg_b, bg_s = self.unpack(x)
        g_b, g_s = self.globals_(gu_b, gu_s)
        q = torch.exp(lq)[0]
        sim_b = SP.render(self.si_b, self.spec, g_b, knots, bg_b, eta=eta, vis=self.vis)
        sim_s = SP.render(self.si_s, self.spec, g_s, knots / q, bg_s, eta=eta, vis=self.vis)
        cb = SP.components(self.si_b, sim_b, knots, bg_b, self.obs_b)
        cs = SP.components(self.si_s, sim_s, knots, bg_s, self.obs_s)
        F_ = cb["F"] + cs["F"] - cs["prior"]
        if eta is not None and self.fit_eta:
            F_ = F_ + 0.5 * ((eta[self.free] / C.RECON_FULL_WIDTH_PRIOR) ** 2).sum()
        return (F_, cb, cs, sim_b, sim_s) if detail else F_

    def part(self, x, which):
        """One image's share of the objective (BSE: with the curvature and width priors; SE: without the curvature
        prior). F = part(b) + part(s); evaluated one after the other so only one image's graph is in memory."""
        gu_b, gu_s, lq, knots, eta, bg_b, bg_s = self.unpack(x)
        g_b, g_s = self.globals_(gu_b, gu_s)
        if which == "b":
            sim = SP.render(self.si_b, self.spec, g_b, knots, bg_b, eta=eta, vis=self.vis)
            c = SP.components(self.si_b, sim, knots, bg_b, self.obs_b)
            F_ = c["F"]
            if eta is not None and self.fit_eta:
                F_ = F_ + 0.5 * ((eta[self.free] / C.RECON_FULL_WIDTH_PRIOR) ** 2).sum()
            return F_
        q = torch.exp(lq)[0]
        sim = SP.render(self.si_s, self.spec, g_s, knots / q, bg_s, eta=eta, vis=self.vis)
        c = SP.components(self.si_s, sim, knots, bg_s, self.obs_s)
        return c["F"] - c["prior"]

    def optimise(self, max_iter=1000, log=print):
        x0 = self.pack().requires_grad_(True)
        opt = torch.optim.LBFGS([x0], lr=1.0, max_iter=max_iter, history_size=50, line_search_fn="strong_wolfe",
                                tolerance_grad=1e-9, tolerance_change=1e-12)
        best = {"f": float("inf"), "x": x0.detach().clone()}
        n = {"evals": 0, "nonfinite": 0}
        t0 = time.time()

        def closure():
            opt.zero_grad()
            n["evals"] += 1
            fb = self.part(x0, "b")
            if not torch.isfinite(fb):
                n["nonfinite"] += 1
                return torch.tensor(1e30, dtype=B.DT, device=x0.device) + 0.0 * x0.sum()
            fb.backward()
            fs = self.part(x0, "s")
            if not torch.isfinite(fs):
                n["nonfinite"] += 1
                x0.grad = None
                return torch.tensor(1e30, dtype=B.DT, device=x0.device) + 0.0 * x0.sum()
            fs.backward()
            f = (fb + fs).detach()
            if not torch.isfinite(x0.grad).all():
                n["nonfinite"] += 1
                x0.grad = torch.nan_to_num(x0.grad, nan=0.0, posinf=0.0, neginf=0.0)
            if f.item() < best["f"]:
                best["f"], best["x"] = f.item(), x0.detach().clone()
            if n["evals"] % 50 == 0:
                log(f"      {n['evals']} evaluations, F = {best['f']:.1f} ({(time.time() - t0) / n['evals']:.2f} s per evaluation)")
            return f
        opt.step(closure)
        gu_b, gu_s, lq, knots, eta, bg_b, bg_s = self.unpack(best["x"])
        self.knots, self.bg_b, self.bg_s, self.lq = knots.detach(), bg_b.detach(), bg_s.detach(), lq.detach()
        self.eta = eta.detach()
        if self.fit_globals:
            self.gu_b, self.gu_s = gu_b.detach().clone(), gu_s.detach().clone()
        log(f"    joint L-BFGS: {n['evals']} evaluations ({n['nonfinite']} non-finite), F = {best['f']:.1f}, q = {self.q:.3f}")
        return best["f"]

    @property
    def q(self):
        return float(torch.exp(self.lq)[0])

    def evaluate(self):
        with torch.no_grad():
            F_, cb, cs, sb, ss = self.objective(self.pack(), detail=True)
        f = lambda c: {k: (float(v) if torch.is_tensor(v) and v.numel() == 1 else v) for k, v in c.items() if k != "chi2_bins"}
        return float(F_), f(cb), f(cs), sb, ss
