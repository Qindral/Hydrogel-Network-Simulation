"""
Dynamic network (docs/task_dynamic_network.md, user 2026-10-13): Metropolis Monte Carlo of fibril beads and spheres in
the periodic box.

Fibrils are chains of beads (spacing DYN_BEAD_NM, radius of the fibril; the tube is the union of the beads):
  - tether: neighbouring beads of a chain stay within DYN_TETHER * b,
  - bending: E = kappa (1 - cos theta) per inner bead, kappa = Lp / b (in kT; discrete worm-like chain),
  - hard core between beads of different chains (or > excl beads apart on one chain): distance >= r_i + r_j,
  - spheres: hard core against beads (>= R + r) and against each other (>= R_a + R_b).
Initial overlaps of the generator (crossing fibrils may interpenetrate) are tolerated: a move is allowed if it does not
make any overlap deeper (distance >= min(old distance, contact distance)).
Bonds: two beads of different chains (or far apart on one chain) whose surfaces are closer than DYN_BOND_GAP_NM are
bonded. A move that would take a bonded pair beyond that distance is accepted only with probability p_open per bond
(p_open = 1: as without bond); every new contact binds with probability DYN_P_FORM (user: new partners possible).
One sweep = N_beads + N_spheres move attempts on random particles; bead steps uniform in [-jitter, jitter]^3, sphere
steps uniform in [-s, s]^3 (free sphere: MSD = s^2 per sweep). jitter = 0 is the rigid (steric) scaffold.
Cell lists are updated on every accepted move (exact, no skin).
"""
from __future__ import annotations

import math

import numpy as np
from numba import njit

from . import config as C
from .network import resample, wrap


# ── geometry helpers ──

@njit(cache=True, inline="always")
def _mi(d, L):
    return d - L * math.floor(d / L + 0.5)


@njit(cache=True, inline="always")
def _dist2(p, q, L):
    dx = _mi(p[0] - q[0], L[0]); dy = _mi(p[1] - q[1], L[1]); dz = _mi(p[2] - q[2], L[2])
    return dx * dx + dy * dy + dz * dz


@njit(cache=True)
def _cell_of(p, L, nc):
    i = int(p[0] / L[0] * nc[0]) % nc[0]
    j = int(p[1] / L[1] * nc[1]) % nc[1]
    k = int(p[2] / L[2] * nc[2]) % nc[2]
    return (k * nc[1] + j) * nc[0] + i


@njit(cache=True)
def _cell_insert(c, i, head, nxt, prv, cell):
    nxt[i] = head[c]; prv[i] = -1
    if head[c] >= 0:
        prv[head[c]] = i
    head[c] = i; cell[i] = c


@njit(cache=True)
def _cell_remove(i, head, nxt, prv, cell):
    c = cell[i]
    if prv[i] >= 0:
        nxt[prv[i]] = nxt[i]
    else:
        head[c] = nxt[i]
    if nxt[i] >= 0:
        prv[nxt[i]] = prv[i]


@njit(cache=True)
def _bend(pos, prev, nxt_b, j, L, kappa):
    a, b = prev[j], nxt_b[j]
    if a < 0 or b < 0:
        return 0.0
    ux = _mi(pos[j, 0] - pos[a, 0], L[0]); uy = _mi(pos[j, 1] - pos[a, 1], L[1]); uz = _mi(pos[j, 2] - pos[a, 2], L[2])
    vx = _mi(pos[b, 0] - pos[j, 0], L[0]); vy = _mi(pos[b, 1] - pos[j, 1], L[1]); vz = _mi(pos[b, 2] - pos[j, 2], L[2])
    nu = math.sqrt(ux * ux + uy * uy + uz * uz); nv = math.sqrt(vx * vx + vy * vy + vz * vz)
    if nu == 0.0 or nv == 0.0:
        return 0.0
    return kappa * (1.0 - (ux * vx + uy * vy + uz * vz) / (nu * nv))


@njit(cache=True)
def _excluded(i, j, chain, idx, excl):
    return chain[i] == chain[j] and abs(idx[i] - idx[j]) <= excl


# ── Monte Carlo ──

@njit(cache=True)
def _run(pos, rad, chain, idx, prev, nxt_b, bonds, sph, sR, L, kappa, tmin, tmax, gap, p_open, p_form, jitter, sstep,
         sweeps, rec_every, excl, seed, sph_unw, bead_unw, nc, head, cnext, cprev, cell):
    np.random.seed(seed)
    nb, ns, maxb = pos.shape[0], sph.shape[0], bonds.shape[1]
    nrec = sweeps // rec_every + 1
    rec_sph = np.zeros((nrec, ns, 3))
    rec_bonds = np.zeros(nrec, np.int64)
    rec_bead_msd = np.zeros(nrec)
    stats = np.zeros(6, np.int64)          # bead tried, bead accepted, sphere tried, sphere accepted, opened, formed
    bead0 = bead_unw.copy()
    rmax = 0.0
    for i in range(nb):
        rmax = max(rmax, rad[i])
    smax = 0.0
    for s in range(ns):
        smax = max(smax, sR[s])
    csz = L[0] / nc[0]
    newp = np.zeros(3)
    r = 0
    for s in range(ns):
        rec_sph[0, s] = sph_unw[s]
    nbond = 0
    for i in range(nb):
        for k in range(maxb):
            if bonds[i, k] >= 0:
                nbond += 1
    rec_bonds[0] = nbond // 2
    for sweep in range(1, sweeps + 1):
        for _ in range(nb + ns):
            u = np.random.randint(0, nb + ns)
            if u < nb:
                i = u
                stats[0] += 1
                if jitter <= 0.0:
                    continue
                for a in range(3):
                    newp[a] = pos[i, a] + jitter * (2.0 * np.random.random() - 1.0)
                    newp[a] -= L[a] * math.floor(newp[a] / L[a])
                ok = True
                # tether
                for nb_ in (prev[i], nxt_b[i]):
                    if nb_ >= 0:
                        d = math.sqrt(_dist2(newp, pos[nb_], L))
                        if d < tmin or d > tmax:
                            ok = False
                if not ok:
                    continue
                # spheres
                for s in range(ns):
                    cd = sR[s] + rad[i]
                    dn = _dist2(newp, sph[s], L)
                    if dn < cd * cd and dn < _dist2(pos[i], sph[s], L):
                        ok = False; break
                if not ok:
                    continue
                # beads in neighbouring cells: hard core
                ci = int(newp[0] / csz) % nc[0]; cj = int(newp[1] / csz) % nc[1]; ck = int(newp[2] / csz) % nc[2]
                for dk in range(-1, 2):
                    for dj in range(-1, 2):
                        for di in range(-1, 2):
                            c = (((ck + dk) % nc[2]) * nc[1] + (cj + dj) % nc[1]) * nc[0] + (ci + di) % nc[0]
                            j = head[c]
                            while j >= 0:
                                if j != i and not _excluded(i, j, chain, idx, excl):
                                    cd = rad[i] + rad[j]
                                    dn = _dist2(newp, pos[j], L)
                                    if dn < cd * cd and dn < _dist2(pos[i], pos[j], L):
                                        ok = False
                                j = cnext[j]
                            if not ok:
                                break
                        if not ok:
                            break
                    if not ok:
                        break
                if not ok:
                    continue
                # bonds that would open
                for k in range(maxb):
                    j = bonds[i, k]
                    if j >= 0:
                        lim = rad[i] + rad[j] + gap
                        if _dist2(newp, pos[j], L) > lim * lim and np.random.random() >= p_open:
                            ok = False; break
                if not ok:
                    continue
                # bending (Metropolis)
                e0 = _bend(pos, prev, nxt_b, i, L, kappa)
                if prev[i] >= 0:
                    e0 += _bend(pos, prev, nxt_b, prev[i], L, kappa)
                if nxt_b[i] >= 0:
                    e0 += _bend(pos, prev, nxt_b, nxt_b[i], L, kappa)
                old0, old1, old2 = pos[i, 0], pos[i, 1], pos[i, 2]
                pos[i, 0], pos[i, 1], pos[i, 2] = newp[0], newp[1], newp[2]
                e1 = _bend(pos, prev, nxt_b, i, L, kappa)
                if prev[i] >= 0:
                    e1 += _bend(pos, prev, nxt_b, prev[i], L, kappa)
                if nxt_b[i] >= 0:
                    e1 += _bend(pos, prev, nxt_b, nxt_b[i], L, kappa)
                if e1 > e0 and np.random.random() >= math.exp(-(e1 - e0)):
                    pos[i, 0], pos[i, 1], pos[i, 2] = old0, old1, old2
                    continue
                stats[1] += 1
                for a in range(3):
                    bead_unw[i, a] += _mi(pos[i, a] - (old0, old1, old2)[a], L[a])
                c_new = _cell_of(pos[i], L, nc)
                if c_new != cell[i]:
                    _cell_remove(i, head, cnext, cprev, cell)
                    _cell_insert(c_new, i, head, cnext, cprev, cell)
                # remove opened bonds
                for k in range(maxb):
                    j = bonds[i, k]
                    if j >= 0:
                        lim = rad[i] + rad[j] + gap
                        if _dist2(pos[i], pos[j], L) > lim * lim:
                            bonds[i, k] = -1
                            for kk in range(maxb):
                                if bonds[j, kk] == i:
                                    bonds[j, kk] = -1
                            stats[4] += 1
                # new contacts bind
                for dk in range(-1, 2):
                    for dj in range(-1, 2):
                        for di in range(-1, 2):
                            c = (((ck + dk) % nc[2]) * nc[1] + (cj + dj) % nc[1]) * nc[0] + (ci + di) % nc[0]
                            j = head[c]
                            while j >= 0:
                                if j != i and not _excluded(i, j, chain, idx, excl):
                                    lim = rad[i] + rad[j] + gap
                                    if _dist2(pos[i], pos[j], L) <= lim * lim:
                                        have = False
                                        for k in range(maxb):
                                            if bonds[i, k] == j:
                                                have = True
                                        if not have and np.random.random() < p_form:
                                            si = -1; sj = -1
                                            for k in range(maxb):
                                                if bonds[i, k] < 0 and si < 0:
                                                    si = k
                                                if bonds[j, k] < 0 and sj < 0:
                                                    sj = k
                                            if si >= 0 and sj >= 0:
                                                bonds[i, si] = j; bonds[j, sj] = i
                                                stats[5] += 1
                                j = cnext[j]
            else:
                s = u - nb
                stats[2] += 1
                for a in range(3):
                    newp[a] = sph[s, a] + sstep * (2.0 * np.random.random() - 1.0)
                    newp[a] -= L[a] * math.floor(newp[a] / L[a])
                ok = True
                for t in range(ns):
                    if t != s:
                        cd = sR[s] + sR[t]
                        dn = _dist2(newp, sph[t], L)
                        if dn < cd * cd and dn < _dist2(sph[s], sph[t], L):
                            ok = False; break
                if not ok:
                    continue
                reach = sR[s] + rmax
                m = int(math.ceil(reach / csz))
                ci = int(newp[0] / csz) % nc[0]; cj = int(newp[1] / csz) % nc[1]; ck = int(newp[2] / csz) % nc[2]
                for dk in range(-m, m + 1):
                    for dj in range(-m, m + 1):
                        for di in range(-m, m + 1):
                            c = (((ck + dk) % nc[2]) * nc[1] + (cj + dj) % nc[1]) * nc[0] + (ci + di) % nc[0]
                            j = head[c]
                            while j >= 0:
                                cd = sR[s] + rad[j]
                                dn = _dist2(newp, pos[j], L)
                                if dn < cd * cd and dn < _dist2(sph[s], pos[j], L):
                                    ok = False
                                    break
                                j = cnext[j]
                            if not ok:
                                break
                        if not ok:
                            break
                    if not ok:
                        break
                if not ok:
                    continue
                stats[3] += 1
                for a in range(3):
                    sph_unw[s, a] += _mi(newp[a] - sph[s, a], L[a])
                    sph[s, a] = newp[a]
        if sweep % rec_every == 0:
            r += 1
            for s in range(ns):
                rec_sph[r, s] = sph_unw[s]
            nbond = 0
            for i in range(nb):
                for k in range(maxb):
                    if bonds[i, k] >= 0:
                        nbond += 1
            rec_bonds[r] = nbond // 2
            # bead MSD relative to the beads' centre of mass (removes collective drift)
            cx = 0.0; cy = 0.0; cz = 0.0
            for i in range(nb):
                cx += bead_unw[i, 0] - bead0[i, 0]; cy += bead_unw[i, 1] - bead0[i, 1]; cz += bead_unw[i, 2] - bead0[i, 2]
            cx /= nb; cy /= nb; cz /= nb
            acc = 0.0
            for i in range(nb):
                dx = bead_unw[i, 0] - bead0[i, 0] - cx; dy = bead_unw[i, 1] - bead0[i, 1] - cy; dz = bead_unw[i, 2] - bead0[i, 2] - cz
                acc += dx * dx + dy * dy + dz * dz
            rec_bead_msd[r] = acc / nb
    return rec_sph, rec_bonds, rec_bead_msd, stats


# ── setup ──

def beads_from_network(net, b=C.DYN_BEAD_NM):
    """Bead chains from the fibril, end and reinforcement lines (contact bridges are replaced by bonds)."""
    pos, rad, chain, idx = [], [], [], []
    for c, (line, k, r) in enumerate(zip(net.lines, net.kinds, net.radii)):
        if k == "contact":
            continue
        p = resample(line, b)
        pos.append(wrap(p, net.box)); rad.append(np.full(len(p), r)); chain.append(np.full(len(p), c)); idx.append(np.arange(len(p)))
    pos, rad, chain, idx = np.vstack(pos), np.concatenate(rad), np.concatenate(chain), np.concatenate(idx)
    prev = np.where(np.r_[False, chain[1:] == chain[:-1]], np.arange(len(pos)) - 1, -1)
    nxt = np.where(np.r_[chain[:-1] == chain[1:], False], np.arange(len(pos)) + 1, -1)
    return pos, rad, chain, idx, prev, nxt


def initial_bonds(pos, rad, chain, idx, box, gap=C.DYN_BOND_GAP_NM, excl=None, maxb=C.DYN_MAX_BONDS):
    """Every contact (surface gap <= gap) between beads of different chains (or > excl apart on a chain) is a bond."""
    from scipy.spatial import cKDTree
    excl = int(math.ceil(2 * rad.max() / C.DYN_BEAD_NM)) + 1 if excl is None else excl
    tree = cKDTree(pos, boxsize=box)
    pairs = tree.query_pairs(2 * rad.max() + gap, output_type="ndarray")
    bonds = -np.ones((len(pos), maxb), np.int64)
    fill = np.zeros(len(pos), np.int64)
    for i, j in pairs:
        if chain[i] == chain[j] and abs(idx[i] - idx[j]) <= excl:
            continue
        d = np.linalg.norm(((pos[i] - pos[j]) + box / 2) % box - box / 2)
        if d <= rad[i] + rad[j] + gap and fill[i] < maxb and fill[j] < maxb:
            bonds[i, fill[i]] = j; bonds[j, fill[j]] = i; fill[i] += 1; fill[j] += 1
    return bonds, excl


def place_spheres(pos, rad, box, diameters_counts, rng, max_try=200000):
    """Non-overlapping sphere positions in free space (hard core against beads and spheres)."""
    from scipy.spatial import cKDTree
    tree = cKDTree(pos, boxsize=box)
    sph, sR = [], []
    for d, n in sorted(diameters_counts.items(), reverse=True):
        R = 0.5 * d
        for _ in range(n):
            for _t in range(max_try):
                p = rng.uniform(0, box)
                near = tree.query_ball_point(p, R + rad.max())
                if any(np.linalg.norm(((pos[j] - p) + box / 2) % box - box / 2) < R + rad[j] for j in near):
                    continue
                if any(np.linalg.norm(((q - p) + box / 2) % box - box / 2) < R + Rq for q, Rq in zip(sph, sR)):
                    continue
                sph.append(p); sR.append(R)
                break
            else:
                raise RuntimeError(f"no free position for a {d} nm sphere")
    return np.array(sph, float).reshape(-1, 3), np.array(sR, float)


def run(net, jitter_nm, p_open, sphere_counts, sweeps, rec_every, seed, sphere_step=C.DYN_SPHERE_STEP_NM,
        lp_nm=None, b=C.DYN_BEAD_NM):
    box = np.asarray(net.box, float)
    pos, rad, chain, idx, prev, nxt = beads_from_network(net, b)
    bonds, excl = initial_bonds(pos, rad, chain, idx, box)
    rng = np.random.default_rng(seed)
    sph, sR = place_spheres(pos, rad, box, sphere_counts, rng)
    return run_arrays(pos, rad, chain, idx, prev, nxt, bonds, excl, sph, sR, box, jitter_nm, p_open, sweeps, rec_every,
                      seed, sphere_step, (C.CUBE_PERSISTENCE_NM if lp_nm is None else lp_nm) / b, b)


def run_arrays(pos, rad, chain, idx, prev, nxt, bonds, excl, sph, sR, box, jitter_nm, p_open, sweeps, rec_every, seed,
               sphere_step, kappa, b=C.DYN_BEAD_NM, gap=C.DYN_BOND_GAP_NM, p_form=C.DYN_P_FORM):
    pos, sph = pos.astype(np.float64).copy(), sph.astype(np.float64).copy()
    L = np.asarray(box, np.float64)
    cmin = 2 * rad.max() + gap
    nc = np.maximum(np.floor(L / cmin).astype(np.int64), 3)
    head = -np.ones(int(np.prod(nc)), np.int64)
    cnext, cprev, cell = -np.ones(len(pos), np.int64), -np.ones(len(pos), np.int64), np.zeros(len(pos), np.int64)
    from_cells = lambda p: ((np.floor(p[:, 2] / L[2] * nc[2]).astype(np.int64) % nc[2]) * nc[1]
                            + np.floor(p[:, 1] / L[1] * nc[1]).astype(np.int64) % nc[1]) * nc[0] \
        + np.floor(p[:, 0] / L[0] * nc[0]).astype(np.int64) % nc[0]
    cs = from_cells(pos)
    for i in range(len(pos)):
        _cell_insert(cs[i], i, head, cnext, cprev, cell)
    tmin, tmax = C.DYN_TETHER[0] * b, C.DYN_TETHER[1] * b
    rec, nbonds, bead_msd, stats = _run(pos, rad.astype(np.float64), chain.astype(np.int64), idx.astype(np.int64),
                                        prev.astype(np.int64), nxt.astype(np.int64), bonds, sph, sR.astype(np.float64), L,
                                        float(kappa), tmin, tmax, float(gap), float(p_open), float(p_form), float(jitter_nm),
                                        float(sphere_step), int(sweeps), int(rec_every), int(excl), int(seed),
                                        sph.copy(), pos.copy(), nc, head, cnext, cprev, cell)
    return {"sphere_traj": rec, "sphere_R": sR, "bonds": nbonds, "bead_msd": bead_msd, "stats": stats,
            "sweeps": np.arange(rec.shape[0]) * rec_every, "n_beads": len(pos), "pos_final": pos, "sphere_step": sphere_step,
            "sph_final": sph, "bonds_final": bonds}


def tamsd(traj, max_lag):
    """Time- and ensemble-averaged MSD (3D) for lags 1..max_lag records; traj (n_rec, n_sph, 3)."""
    out = np.zeros(max_lag)
    for k in range(1, max_lag + 1):
        d = traj[k:] - traj[:-k]
        out[k - 1] = np.mean(np.sum(d * d, axis=2))
    return out


def tamsd_analysis(results, diameter_nm, lag_window=(0.05, 0.25)):
    """Pool runs (seeds): time-averaged MSD in units of the free MSD per sweep. D/D0 = slope of the TAMSD over the lag
    window (fraction of the run), exponent n = log-log slope over the same window."""
    trajs = []
    for res in results:
        sel = np.isclose(2 * res["sphere_R"], diameter_nm)
        trajs.append(res["sphere_traj"][:, sel])
    rec_every = results[0]["sweeps"][1]
    n_rec = min(t.shape[0] for t in trajs)
    max_lag = int(lag_window[1] * (n_rec - 1))
    curves = np.array([tamsd(t[:n_rec], max_lag) for t in trajs])          # per run
    msd = curves.mean(axis=0)
    lag = np.arange(1, max_lag + 1) * rec_every
    w = lag >= lag_window[0] * (n_rec - 1) * rec_every
    free = results[0]["sphere_step"] ** 2
    slope = np.polyfit(lag[w], msd[w], 1)[0] / free
    n = np.polyfit(np.log(lag[w]), np.log(np.maximum(msd[w], 1e-12)), 1)[0]
    per_run = [np.polyfit(lag[w], c[w], 1)[0] / free for c in curves]
    return {"D_over_D0": float(slope), "D_over_D0_sd_runs": float(np.std(per_run, ddof=1)) if len(per_run) > 1 else np.nan,
            "exponent": float(n), "lag_sweeps": lag.tolist(), "tamsd": msd.tolist(),
            "n_spheres": int(sum(t.shape[1] for t in trajs))}


def msd_analysis(res, diameter_nm, fit_window=(0.3, 1.0)):
    """Sphere MSD (3D) in units of the free MSD per sweep (s^2): D/D0 = long-time slope; exponent n from log-log
    fit over the fit window (fraction of the run)."""
    sel = np.isclose(2 * res["sphere_R"], diameter_nm)
    tr = res["sphere_traj"][:, sel]                     # (n_rec, n_sph, 3)
    t = res["sweeps"].astype(float)
    disp = tr - tr[0]
    msd = np.mean(np.sum(disp ** 2, axis=2), axis=1)
    free = res["sphere_step"] ** 2
    w = (t >= fit_window[0] * t[-1]) & (t <= fit_window[1] * t[-1]) & (t > 0)
    slope = np.polyfit(t[w], msd[w], 1)[0]
    n = np.polyfit(np.log(t[w]), np.log(np.maximum(msd[w], 1e-12)), 1)[0]
    per = np.sum(disp[-1] ** 2, axis=1)
    return {"D_over_D0": float(slope / free), "exponent": float(n), "msd": msd.tolist(), "t_sweeps": t.tolist(),
            "final_msd_per_sphere": per.tolist(), "n_spheres": int(sel.sum())}
