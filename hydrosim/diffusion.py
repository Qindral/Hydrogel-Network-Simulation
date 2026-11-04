"""
Diffusion of spherical particles through the periodic network (GPU, numba CUDA).

Model 1, steric only. Overdamped Brownian dynamics of the particle centre with hard-core
exclusion: the centre may not enter {F <= a} (F = distance to the fibril surface,
field.py, trilinear interpolation, a = particle radius). Near walls every step is an
Euler-Maruyama step of rms BD_SIGMA_NM per axis, rejected if it ends in the excluded
region (the particle stays, time advances; converges to reflecting walls for sigma -> 0,
checked in tests). Far from walls k elementary steps are combined into one Gaussian jump
of rms sigma sqrt(k), allowed only while the wall distance exceeds BD_SAFETY times that
rms (probability of an unnoticed wall contact < 1e-8 per jump). Time is counted in
elementary steps, dt = sigma^2 / (2 D0), so D_eff / D0 does not depend on D0.
Optional path check (path_check > 0): a near-wall step is also rejected if its straight path crosses the excluded
region, for steps comparable to the wall thickness (apartment dummy, 10 cm steps, 12 cm walls); off by default.

Model 2, steric x hydrodynamic (Phillips/Brinkman, chosen by user 2026-10-12):
  D / D0 = F_hydro * S_steric,  S_steric from model 1,
  F_hydro = 1 / (1 + kappa a + (kappa a)^2 / 3)     (Brinkman effective medium,
            Phillips, Deen & Brady, AIChE J. 1989; Phillips, Biomacromolecules 2000)
  kappa = k^(-1/2), Darcy permeability of a fibre network (Jackson & James 1986):
  k = r_f^2 * 3 / (20 phi) * (-ln phi - 0.931)
"""
from __future__ import annotations

import math

import numpy as np
from numba import cuda
from numba.cuda.random import (create_xoroshiro128p_states, xoroshiro128p_normal_float32,
                               xoroshiro128p_uniform_float32)

from . import config as C


@cuda.jit(device=True, inline=True)
def _trilinear(F, x, y, z, h, nx, ny, nz):
    gx, gy, gz = x / h, y / h, z / h
    i0, j0, k0 = int(math.floor(gx)), int(math.floor(gy)), int(math.floor(gz))
    fx, fy, fz = gx - i0, gy - j0, gz - k0
    i0 %= nx; j0 %= ny; k0 %= nz
    i1, j1, k1 = (i0 + 1) % nx, (j0 + 1) % ny, (k0 + 1) % nz
    c00 = F[i0, j0, k0] * (1 - fx) + F[i1, j0, k0] * fx
    c10 = F[i0, j1, k0] * (1 - fx) + F[i1, j1, k0] * fx
    c01 = F[i0, j0, k1] * (1 - fx) + F[i1, j0, k1] * fx
    c11 = F[i0, j1, k1] * (1 - fx) + F[i1, j1, k1] * fx
    c0 = c00 * (1 - fy) + c10 * fy
    c1 = c01 * (1 - fy) + c11 * fy
    return c0 * (1 - fz) + c1 * fz


@cuda.jit
def _bd(pos, img, steps, target, F, h, L, a, sigma, safety, max_sub, max_iter, states, rejected, path_check):
    p = cuda.grid(1)
    if p >= pos.shape[0]:
        return
    nx, ny, nz = F.shape
    x, y, z = pos[p, 0], pos[p, 1], pos[p, 2]
    t = steps[p]
    rej = 0
    it = 0
    while t < target and it < max_iter:
        it += 1
        clear = _trilinear(F, x, y, z, h, nx, ny, nz) - a
        k = 1
        if clear > safety * sigma:
            kk = clear / (safety * sigma)
            k = int(kk * kk)
            k = max(1, min(k, max_sub, target - t))
        s = sigma * math.sqrt(float(k))
        x1 = x + s * xoroshiro128p_normal_float32(states, p)
        y1 = y + s * xoroshiro128p_normal_float32(states, p)
        z1 = z + s * xoroshiro128p_normal_float32(states, p)
        ok = _trilinear(F, x1, y1, z1, h, nx, ny, nz) > a
        if ok and k == 1 and path_check > 0:
            m = int(math.sqrt((x1 - x) ** 2 + (y1 - y) ** 2 + (z1 - z) ** 2) / path_check) + 1
            for i in range(1, m):
                f = i / m
                if _trilinear(F, x + f * (x1 - x), y + f * (y1 - y), z + f * (z1 - z), h, nx, ny, nz) <= a:
                    ok = False
                    break
        if ok:
            x, y, z = x1, y1, z1
            if x >= L[0]:
                x -= L[0]; img[p, 0] += 1
            elif x < 0:
                x += L[0]; img[p, 0] -= 1
            if y >= L[1]:
                y -= L[1]; img[p, 1] += 1
            elif y < 0:
                y += L[1]; img[p, 1] -= 1
            if z >= L[2]:
                z -= L[2]; img[p, 2] += 1
            elif z < 0:
                z += L[2]; img[p, 2] -= 1
        else:
            rej += 1
        t += k
    pos[p, 0], pos[p, 1], pos[p, 2] = x, y, z
    steps[p] = t
    rejected[p] += rej


@cuda.jit
def _place(pos, F, h, L, a, states, max_try, ok):
    p = cuda.grid(1)
    if p >= pos.shape[0]:
        return
    nx, ny, nz = F.shape
    for _ in range(max_try):
        x = xoroshiro128p_uniform_float32(states, p) * L[0]
        y = xoroshiro128p_uniform_float32(states, p) * L[1]
        z = xoroshiro128p_uniform_float32(states, p) * L[2]
        if _trilinear(F, x, y, z, h, nx, ny, nz) > a:
            pos[p, 0], pos[p, 1], pos[p, 2] = x, y, z
            ok[p] = 1
            return
    ok[p] = 0


def simulate(F, h, box, diameter_nm, n_particles=C.BD_N_PARTICLES, total_steps=3_000_000, n_records=40,
             sigma=C.BD_SIGMA_NM, safety=C.BD_SAFETY, max_sub=C.BD_MAX_FREE_SUBSTEPS, seed=1,
             max_iter=4000, verbose=False, records=None, path_check=0.0):
    """Run BD; returns elementary-step record times, MSD (nm^2) and per-particle displacements.
    records: explicit record times in elementary steps (e.g. the frames of an SPT movie); default
    n_records log-spaced times up to total_steps.
    path_check > 0: an elementary step is also rejected if a point of its straight path (sampled every path_check)
    lies in the excluded region (no tunnelling through walls thinner than the step, used by the apartment dummy)."""
    a = 0.5 * diameter_nm
    if F.max() <= a + 2 * sigma:
        raise ValueError(f"field capped at {F.max()} nm, below particle radius {a} nm + margin")
    Fd = cuda.to_device(np.ascontiguousarray(F, dtype=np.float32))
    L = cuda.to_device(np.asarray(box, dtype=np.float32))
    states = create_xoroshiro128p_states(n_particles, seed=seed)
    pos = cuda.device_array((n_particles, 3), dtype=np.float32)
    ok = cuda.device_array(n_particles, dtype=np.int32)
    threads = 128
    blocks = (n_particles + threads - 1) // threads
    _place[blocks, threads](pos, Fd, np.float32(h), L, np.float32(a), states, 100000, ok)
    if not ok.copy_to_host().all():
        raise RuntimeError(f"d = {diameter_nm} nm: no accessible position found for some particles "
                           f"(accessible volume ~0)")
    img = cuda.to_device(np.zeros((n_particles, 3), dtype=np.int32))
    steps = cuda.to_device(np.zeros(n_particles, dtype=np.int64))
    rejected = cuda.to_device(np.zeros(n_particles, dtype=np.int64))
    start = pos.copy_to_host().astype(np.float64)
    boxv = np.asarray(box, dtype=np.float64)
    if records is None:
        records = np.unique(np.round(np.geomspace(10, total_steps, n_records)).astype(np.int64))
    else:
        records = np.unique(np.asarray(records, dtype=np.int64))
    msd, disp = [], []
    for target in records:
        while True:
            _bd[blocks, threads](pos, img, steps, np.int64(target), Fd, np.float32(h), L, np.float32(a),
                                 np.float32(sigma), np.float32(safety), np.int64(max_sub), np.int64(max_iter),
                                 states, rejected, np.float32(path_check))
            cuda.synchronize()
            if steps.copy_to_host().min() >= target:
                break
        cur = pos.copy_to_host().astype(np.float64) + img.copy_to_host() * boxv
        d = cur - start
        disp.append(d.astype(np.float32))
        msd.append(float(np.mean(np.sum(d * d, axis=1))))
        if verbose:
            print(f"    step {target:>9d}: MSD = {msd[-1]:.4g} nm^2", flush=True)
    rej = rejected.copy_to_host()
    return {"records": records, "msd": np.asarray(msd), "disp": np.asarray(disp),
            "rejection_rate": float(rej.sum() / (n_particles * records[-1])), "sigma": sigma, "diameter_nm": diameter_nm}


def d_eff_ratio(res, fit_from=0.25, n_boot=200, seed=0):
    """Long-time D_eff / D0 from the slope of the MSD over the last part (t >= fit_from * t_max).
    Free diffusion: MSD = 6 D0 t = 3 sigma^2 n_steps. Error: bootstrap over particles."""
    t = res["records"].astype(float)
    sel = t >= fit_from * t[-1]
    free_slope = 3.0 * res["sigma"] ** 2
    d2 = np.sum(res["disp"][sel].astype(np.float64) ** 2, axis=2)       # (n_t, n_particles)
    def slope(m):
        return np.polyfit(t[sel], m, 1)[0] / free_slope
    est = slope(d2.mean(axis=1))
    rng = np.random.default_rng(seed)
    n = d2.shape[1]
    boot = [slope(d2[:, rng.integers(0, n, n)].mean(axis=1)) for _ in range(n_boot)]
    return float(est), float(np.std(boot, ddof=1))


def brinkman_factor(diameter_nm, phi, fibril_radius_nm):
    """F_hydro of the Phillips/Brinkman model with the Jackson-James permeability."""
    if not 0 < phi < np.exp(-0.931):
        raise ValueError(f"Jackson-James permeability undefined for phi = {phi}")
    k = fibril_radius_nm ** 2 * 3.0 / (20.0 * phi) * (-np.log(phi) - 0.931)
    ka = 0.5 * np.asarray(diameter_nm, float) / np.sqrt(k)
    return 1.0 / (1.0 + ka + ka ** 2 / 3.0), float(np.sqrt(k))
