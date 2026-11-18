"""Crop-fit uncertainty: Hessian/Laplace, depth profiles, profile likelihood and renderer draws."""
from __future__ import annotations
import numpy as np
import torch
from .. import config as C
from . import model as M
from .renderer import DEVICE, DT
from .optimize import natural_numpy, lbfgs, fit_test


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
