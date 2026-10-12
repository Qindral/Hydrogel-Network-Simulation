"""
Optimisation: z step (scene) and renderer step, alternating; leave-one-crop-out cross-
validation; uncertainties (Laplace / Hessian, profile likelihood, renderer draws).

Objective F = sum_c N_c S_c / 2 (score.py). L-BFGS (strong Wolfe) in PyTorch, float64 on
the GPU; all parameters are packed into one flat vector with the background in kilo-counts
so the variables have similar scales.

Gauge. In a training set the reference z = 0 is the highest point of all its rods:
z_ref = min over the centre-line samples of z_k(s) (with gradient). Test crops are fitted
with the renderer fixed in the frame of the training set (z_ref = 0), so their z may be
negative (above the highest training rod). After every step the knots of a training set are
shifted so that min z = 0 exactly; the image does not change.

Ambiguity bright/sharp vs dark/blurred: after the first joint z fit every rod is moved by
the hops RECON_Z_HOPS_NM and refitted; a hop is kept when F decreases (basin hopping per rod).
"""
from __future__ import annotations

import time

import numpy as np
import torch

from .. import config as C
from . import model as M
from . import score as SC
from .renderer import DEVICE, DT, CropTensors, render

B_SCALE = 1000.0


class Fit:
    """Renderer parameters + scenes of a set of crops."""

    def __init__(self, spec, cts, gu, scenes, gauge):
        self.spec, self.cts, self.gu, self.scenes, self.gauge = spec, cts, gu, scenes, gauge

    def z_ref(self, scenes):
        if not self.gauge:
            return torch.zeros((), dtype=DT, device=DEVICE)
        return torch.stack([ct.z_line(s.knots).min() for ct, s in zip(self.cts, scenes)]).min()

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


# ── start values ──
def rod_brightness(ct: CropTensors):
    """Median measured counts on the axis of every rod (|d| < 1.5 nm, inside, valid)."""
    out = []
    img = ct.crop.image.ravel()
    for r in ct.crop.rods:
        sel = (np.abs(r.d_nm) < 1.5) & (r.u0_nm >= 0) & (r.u1_nm >= 0) & ct.crop.valid.ravel()
        out.append(float(np.median(img[sel])) if sel.any() else np.nan)
    return np.asarray(out)


def background_start(ct: CropTensors):
    return float(np.percentile(ct.crop.image[ct.crop.valid], 20))


def start_scene(ct, spec, g_nat, b0=None):
    b0 = background_start(ct) if b0 is None else b0
    ratio = (rod_brightness(ct) - b0) / g_nat["A0"]
    ratio = np.where(np.isfinite(ratio), ratio, 0.05)
    z0 = M.depth_from_brightness(spec, g_nat, ratio)
    knots = torch.zeros((ct.R, 4), dtype=DT, device=DEVICE)
    for k, r in enumerate(ct.crop.rods):
        knots[k, :r.n_knots] = float(z0[k])
    return M.Scene(knots, ct.mask, torch.tensor(b0, dtype=DT, device=DEVICE))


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


# ── alternating loop ──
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


# ── uncertainties ──
def flat_all(fit):
    free = torch.ones(fit.n_global(), dtype=torch.bool, device=DEVICE)
    return fit.pack(free, True), free


def hessian(fit):
    """Hessian of F over all parameters (globals unconstrained, knots, background / 1000)."""
    x0, free = flat_all(fit)

    def fun(x):
        gu, sc = fit.unpack(x, free, True)
        return fit.objective(gu, sc)

    H = torch.autograd.functional.hessian(fun, x0)
    return x0, H.detach()


def laplace(fit, scene_only=False):
    """Covariance = s^2 H^+ with the gauge direction (common shift of all knots, training) projected
    out; s^2 = reduced chi2 of the profile term (accounts for model error and fibril texture).
    scene_only: renderer parameters held fixed (conditional covariance of z and b)."""
    x0, H = hessian(fit)
    if scene_only:
        ng = fit.n_global()
        H = H.clone()
        H[:ng, :] = 0.0
        H[:, :ng] = 0.0
    n = x0.numel()
    labels = list(M.SPECS[fit.spec])
    gauge = np.zeros(n)
    i = fit.n_global()
    for c, (ct, s) in enumerate(zip(fit.cts, fit.scenes)):
        for k in range(ct.R):
            for j in range(int(s.mask[k].sum())):
                labels.append(f"{ct.crop.rods[k].name}:z{j}")
                gauge[i] = 1.0
                i += 1
        labels.append(f"crop{ct.crop.index}:b/1000")
        i += 1
    Hn = H.cpu().numpy()
    Hn = 0.5 * (Hn + Hn.T)
    if fit.gauge:
        g = gauge / np.linalg.norm(gauge)
        Pm = np.eye(n) - np.outer(g, g)
        Hn = Pm @ Hn @ Pm
    w, V = np.linalg.eigh(Hn)
    tol = max(abs(w).max() * 1e-12, 1e-12)
    inv = np.where(w > tol, 1.0 / np.where(w > tol, w, 1.0), 0.0)
    cov_unit = (V * inv) @ V.T
    _, comps = fit.evaluate()
    chi2 = sum(c["chi2"] for c in comps)
    nb = sum(c["n_bins"] for c in comps)
    s2 = max(chi2 / max(nb - (n - int(fit.gauge)), 1), 1.0)
    return {"x": x0.cpu().numpy(), "H": Hn, "cov": s2 * cov_unit, "labels": labels, "s2": s2,
            "eig": w, "eigvec": V, "n_neg": int((w < -tol).sum())}


def global_uncertainty(fit, lap):
    ng = fit.n_global()
    jac = M.natural_jacobian(fit.spec, fit.gu).cpu().numpy()
    cov_u = lap["cov"][:ng, :ng]
    cov_nat = cov_u * np.outer(jac, jac)
    nat = natural_numpy(fit.spec, fit.gu)
    sd = np.sqrt(np.clip(np.diag(cov_nat), 0, None))
    corr = cov_nat / np.outer(np.where(sd > 0, sd, 1), np.where(sd > 0, sd, 1))
    return {name: {"value": nat[name], "sd": float(sd[i]), "unit": M.UNITS[name]}
            for i, name in enumerate(M.SPECS[fit.spec])}, corr, cov_u


def z_lines(fit, cov=None, offset=0):
    """z(s) on the centre line of every rod with sd from the covariance block of its knots."""
    out = []
    i = offset
    for ct, s in zip(fit.cts, fit.scenes):
        rods = []
        for k, r in enumerate(ct.crop.rods):
            m = r.n_knots
            kn = s.knots[k, :m].cpu().numpy()
            z = r.basis_line @ kn
            entry = {"rod": r, "knots": kn, "z": z, "s": r.s_line_nm}
            if cov is not None:
                cb = cov[i:i + m, i:i + m]
                entry["knots_sd"] = np.sqrt(np.clip(np.diag(cb), 0, None))
                entry["z_sd"] = np.sqrt(np.clip(np.einsum("ij,jk,ik->i", r.basis_line, cb, r.basis_line), 0, None))
                avg = r.basis_line.mean(0)
                entry["mean_sd"] = float(np.sqrt(max(avg @ cb @ avg, 0)))
            entry["mean"] = float(z.mean())
            i += m
            rods.append(entry)
        out.append({"crop": ct.crop.index, "rods": rods, "b": float(s.b)})
        i += 1
    return out


def profile_global(fit, name, values, log=print):
    """Profile likelihood of one global parameter: fix it, refit all other parameters."""
    idx = M.SPECS[fit.spec].index(name)
    base_gu = fit.gu.clone()
    base_sc = [s.clone() for s in fit.scenes]
    F0 = fit.evaluate()[0]
    out = []
    for v in values:
        fit.gu, fit.scenes = base_gu.clone(), [s.clone() for s in base_sc]
        nat = natural_numpy(fit.spec, fit.gu)
        nat[name] = v
        fit.gu = M.unconstrained(fit.spec, nat, DEVICE)
        free = np.ones(fit.n_global(), bool)
        free[idx] = False
        fit.z_step(hops=False)
        F = fit.joint_step(free)
        out.append(F - F0)
    log(f"    profile {name}: " + ", ".join(f"{v:.3g}:{d:.1f}" for v, d in zip(values, out)))
    fit.gu, fit.scenes = base_gu, base_sc
    return np.asarray(values), np.asarray(out)


def rod_mean_depth(fit, scenes, crop_pos, rod_k):
    """Mean depth of a rod along its centre line, relative to the reference (gauge)."""
    ct = fit.cts[crop_pos]
    z = ct.z_line(scenes[crop_pos].knots)[ct.line_rod == rod_k]
    return z.mean() - fit.z_ref(scenes)


def profile_rod_offset(fit, crop_pos, rod_k, shifts, stiff_nm=0.02):
    """Profile likelihood of the mean depth of one rod relative to the reference: the mean depth
    is held at (fit value + dz) by a stiff quadratic constraint, every other parameter
    (renderer, other rods, slope / curvature of this rod, backgrounds) is refitted."""
    base_gu = fit.gu.clone()
    base_sc = [s.clone() for s in fit.scenes]
    F0 = fit.evaluate()[0]
    q0 = float(rod_mean_depth(fit, base_sc, crop_pos, rod_k))
    free = torch.ones(fit.n_global(), dtype=torch.bool, device=DEVICE)
    out = []
    for dz in shifts:
        fit.gu, fit.scenes = base_gu.clone(), [s.clone() for s in base_sc]
        with torch.no_grad():
            fit.scenes[crop_pos].knots[rod_k][base_sc[crop_pos].mask[rod_k]] += dz
        fit.normalise_gauge()
        target = q0 + dz

        def fun(x):
            gu, sc = fit.unpack(x, free, True)
            q = rod_mean_depth(fit, sc, crop_pos, rod_k)
            return fit.objective(gu, sc) + 0.5 * ((q - target) / stiff_nm) ** 2

        x = lbfgs(fun, fit.pack(free, True))
        with torch.no_grad():
            gu, sc = fit.unpack(x, free, True)
            out.append(float(fit.objective(gu, sc)) - F0)
    fit.gu, fit.scenes = base_gu, base_sc
    return q0, np.asarray(shifts), np.asarray(out)


def renderer_draws(spec, gu, cov_u, ct, n=C.RECON_RENDERER_SAMPLES, seed=0):
    """z of a test crop for renderer parameters drawn from their Laplace covariance:
    propagates the renderer uncertainty into the depths of the test crop."""
    rng = np.random.default_rng(seed)
    L = np.linalg.cholesky(cov_u + 1e-12 * np.eye(len(cov_u)))
    out = []
    for _ in range(n):
        g = gu + torch.as_tensor(L @ rng.normal(size=len(cov_u)), dtype=DT, device=DEVICE)
        f = fit_test(spec, g, ct, hops=False)
        out.append([r["z"] for r in z_lines(f)[0]["rods"]])
    return out
