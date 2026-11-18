"""Crop z placement and renderer calibration: Fit, L-BFGS and alternating/cross-validation loops.

Initial estimates live in initial_guess.py; uncertainty and profile evaluation
live in uncertainty.py. Existing objective, gauge, hops and convergence settings
are retained. This module contains the original crop optimizer implementation.
"""
from __future__ import annotations

import time

import numpy as np
import torch

from .. import config as C
from . import model as M
from . import score as SC
from .renderer import DEVICE, DT, CropTensors, render
from hydrosim.recon.initial_guess import background_start
from hydrosim.recon.initial_guess import rod_brightness
from hydrosim.recon.initial_guess import start_scene

B_SCALE = 1000.0


class Fit:
    """Renderer parameters + scenes of a set of crops."""

    def __init__(self, spec, cts, gu, scenes, gauge):
        self.spec, self.cts, self.gu, self.scenes, self.gauge = spec, cts, gu, scenes, gauge

    def z_ref(self, scenes):
        if not self.gauge:
            return torch.zeros((), dtype=DT, device=DEVICE)
        return torch.stack([ct.z_gauge(s.knots).min() for ct, s in zip(self.cts, scenes)]).min()

    def objective(self, gu, scenes, detail=False):
        g = M.natural(self.spec, gu)
        zr = self.z_ref(scenes)
        total, comps = 0.0, []
        for ct, sc in zip(self.cts, scenes):
            sim = render(ct, self.spec, g, sc, zr)
            c = SC.components(ct, sim, sc)
            total = total + 0.5 * ct.n_bins * c["S"]
            if sc.shift is not None:
                total = total + 0.5 * ((sc.shift / C.RECON_SHIFT_PRIOR_NM) ** 2).sum()
            comps.append(c)
        return (total, comps) if detail else total

    def normalise_gauge(self):
        if not self.gauge:
            return
        with torch.no_grad():
            zr = self.z_ref(self.scenes)
            for s in self.scenes:
                s.knots[s.mask] -= zr

    def evaluate(self):
        with torch.no_grad():
            F, comps = self.objective(self.gu, self.scenes, detail=True)
        return float(F), [SC.as_floats(c) for c in comps]

    # ── packing ──
    def pack(self, free_global, fit_scene, gu=None, scenes=None):
        gu = self.gu if gu is None else gu
        scenes = self.scenes if scenes is None else scenes
        parts = [gu[free_global]]
        if fit_scene:
            for s in scenes:
                parts += [s.knots[s.mask], (s.b / B_SCALE).reshape(1)]
                if s.shift is not None:
                    parts.append(s.shift)
        return torch.cat(parts).detach().clone()

    def unpack(self, x, free_global, fit_scene):
        n = int(free_global.sum())
        gu = self.gu.clone()
        gu = torch.where(free_global, torch.zeros_like(gu), gu)
        gu = gu.index_put((free_global.nonzero().flatten(),), x[:n])
        scenes, i = [], n
        for s in self.scenes:
            if fit_scene:
                m = int(s.mask.sum())
                knots = torch.zeros_like(s.knots).masked_scatter(s.mask, x[i:i + m])
                b = x[i + m] * B_SCALE
                i += m + 1
                shift = None
                if s.shift is not None:
                    shift = x[i:i + s.shift.numel()]
                    i += s.shift.numel()
                scenes.append(M.Scene(knots, s.mask, b, shift))
            else:
                scenes.append(s)
        return gu, scenes

    def optimise(self, free_global, fit_scene, max_iter=400):
        free_global = torch.as_tensor(free_global, dtype=torch.bool, device=DEVICE)
        x0 = self.pack(free_global, fit_scene)
        if x0.numel() == 0:
            return self.evaluate()[0]

        def fun(x):
            gu, sc = self.unpack(x, free_global, fit_scene)
            return self.objective(gu, sc)

        x = lbfgs(fun, x0, max_iter)
        gu, sc = self.unpack(x, free_global, fit_scene)
        self.gu = gu.detach()
        self.scenes = [M.Scene(s.knots.detach(), s.mask, s.b.detach(),
                               None if s.shift is None else s.shift.detach()) for s in sc]
        self.normalise_gauge()
        return self.evaluate()[0]

    def n_global(self):
        return len(M.SPECS[self.spec])

    def z_step(self, hops=True):
        none = np.zeros(self.n_global(), bool)
        F = self.optimise(none, True)
        if not hops:
            return F
        for c, s in enumerate(self.scenes):
            for k in range(s.knots.shape[0]):
                for dz in C.RECON_Z_HOPS_NM:
                    keep = [x.clone() for x in self.scenes]
                    self.scenes[c].knots[k][s.mask[k]] += dz
                    Fn = self.optimise(none, True)
                    if Fn < F - 1e-6 * abs(F):
                        F = Fn
                    else:
                        self.scenes = keep
        return F

    def renderer_step(self):
        return self.optimise(np.ones(self.n_global(), bool), False)

    def joint_step(self, free_global=None):
        free_global = np.ones(self.n_global(), bool) if free_global is None else free_global
        return self.optimise(free_global, True)


def lbfgs(fun, x0, max_iter=400):
    x = x0.clone().requires_grad_(True)
    opt = torch.optim.LBFGS([x], lr=1.0, max_iter=max_iter, history_size=50, line_search_fn="strong_wolfe",
                            tolerance_grad=1e-9, tolerance_change=1e-12)
    best = {"f": np.inf, "x": x0.clone()}

    def closure():
        opt.zero_grad()
        f = fun(x)
        if not torch.isfinite(f):
            return torch.tensor(1e30, dtype=DT, device=DEVICE, requires_grad=False) + 0 * x.sum()
        f.backward()
        if f.item() < best["f"]:
            best["f"], best["x"] = f.item(), x.detach().clone()
        return f

    opt.step(closure)
    return best["x"]








def start_fit(spec, cts, k0):
    """Training fit from a start value of the width growth k."""
    b0 = [background_start(ct) for ct in cts]
    A0 = max(float(np.nanmax(rod_brightness(ct) - b)) for ct, b in zip(cts, b0))
    g_nat = M.start_values(spec, A0, k0)
    gu = M.unconstrained(spec, g_nat, DEVICE)
    scenes = [start_scene(ct, spec, g_nat, b) for ct, b in zip(cts, b0)]
    f = Fit(spec, cts, gu, scenes, gauge=True)
    f.normalise_gauge()
    return f


def natural_numpy(spec, gu):
    return {k: float(v) for k, v in M.natural(spec, gu).items()}


def fit_test(spec, gu, ct, hops=True):
    """z (and background) of a held-out crop with the renderer fixed, frame of the training set."""
    g_nat = natural_numpy(spec, gu)
    f = Fit(spec, [ct], gu.clone(), [start_scene(ct, spec, g_nat)], gauge=False)
    f.z_step(hops=hops)
    return f


def calibrate(spec, cts, rounds=None, test_ct=None, log=print, label=""):
    """Multi-start (z step without hops + renderer step per start value of k, best F wins), then
    rounds of z step (with per-rod hops in round 1), renderer step and a joint polishing step
    (all parameters; the alternation alone zigzags slowly along the valley of the near-symmetric
    directions, synthetic test: F 1418 after 2 rounds vs 1055 at the optimum). With `test_ct` the held-out crop is
    refitted (z only) after every round and its score is the test score. Stops after
    RECON_MAX_ROUNDS or, if `rounds` is None and a test crop is given, when the test score
    improved by less than RECON_STOP_REL over the last 2 rounds; with `rounds` given exactly
    that many rounds are run."""
    starts = C.RECON_K_STARTS
    best, history = None, []
    for s0 in starts:
        f = start_fit(spec, cts, s0)
        f.z_step(hops=False)
        F = f.renderer_step()
        log(f"    {label} start {s0:g}: F = {F:.1f}")
        if best is None or F < best[0]:
            best = (F, f, s0)
    F, f, s0 = best
    n_max = C.RECON_MAX_ROUNDS if rounds is None else rounds
    for rnd in range(1, n_max + 1):
        t0 = time.time()
        f.z_step(hops=(rnd == 1))
        f.renderer_step()
        F = f.joint_step()
        Ftr, comps = f.evaluate()
        rec = {"round": rnd, "F_train": Ftr, "S_train": [c["S"] for c in comps], "g": natural_numpy(spec, f.gu)}
        if test_ct is not None:
            ft = fit_test(spec, f.gu, test_ct)
            rec["S_test"] = ft.evaluate()[1][0]["S"]
            rec["test_fit"] = ft
        history.append(rec)
        log(f"    {label} round {rnd}: F_train = {Ftr:.1f}, S_train = {np.round(rec['S_train'], 3).tolist()}"
            + (f", S_test = {rec['S_test']:.3f}" if test_ct is not None else "") + f" ({time.time() - t0:.0f} s)")
        if rounds is None and test_ct is not None and rnd >= 3:
            a, b = history[-3]["S_test"], history[-1]["S_test"]
            if (a - b) / abs(a) < C.RECON_STOP_REL:
                break
    return f, history, s0


def cross_validate(spec, cts_by_crop, log=print):
    """Leave-one-crop-out over the training crops; each fold applies the stop rule to its own
    test score."""
    folds = {}
    for test in cts_by_crop:
        train = [ct for c, ct in cts_by_crop.items() if c != test]
        f, hist, s0 = calibrate(spec, train, test_ct=cts_by_crop[test], log=log, label=f"{spec} fold test={test}")
        folds[test] = {"fit": f, "history": hist, "start": s0}
    return folds
