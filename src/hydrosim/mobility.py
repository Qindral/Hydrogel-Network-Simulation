"""
Which tracers of a Brownian-dynamics run are confined and which can travel without bound. Written 2026-12-09 for the user's criterion
"MSD größer als 30 Nanometer ... Da sie sonst einfach als eingeschlossen gelten"; that criterion was dropped the same day ("es gibt
keine strenge bewertung mehr für mindest MSD"): D/D0 is now taken over all tracers of 0.3 s runs, and this module gives the diagnostic
share of tracers in a percolating cluster and their D/D0 (scripts/grafiken_data/rechne_diffusion_lang.py).
  closed pocket       a tracer in a finite cluster of {F > a} stays in its pocket; mobile_tracers counts it only when its
                      displacement at the end of the run exceeds min_disp_nm (np.inf: never).
  percolating cluster a tracer in a cluster that connects to its own periodic image (wrapping_components) can travel without bound.
diffusion.simulate does not return the start positions; start_positions repeats its placement (same xoroshiro128p states from the
same seed, same kernel diffusion._place, so the same positions). D_eff / D0 of a subset: diffusion.d_eff_ratio on the displacements of
that subset. The library modules diffusion.py and geometry.py are left unchanged (byte-preserved by the migration contract).
Known answers: tests/test_validation.py test_wrapping_components_channel_and_pockets, test_mobile_tracers_channel_and_pockets.
"""
from __future__ import annotations

import cc3d
import numpy as np
from numba import cuda
from numba.cuda.random import create_xoroshiro128p_states

from . import diffusion


def wrapping_components(mask):
    """Periodic percolation of the 6-connected clusters of a periodic box.
    Returns (lab, wraps): lab = labels of the open (non-periodic) labelling (cc3d, as geometry.spanning), wraps[label] = True when
    the cluster, joined across the periodic faces, connects to one of its own periodic images (infinite cluster). Unlike
    geometry.spanning, a closed pocket that only straddles a face is not counted. Union-find over the labels with the image offset
    of every label relative to its root; joining two labels of one root with an inconsistent offset is a wrap."""
    lab = cc3d.connected_components(mask, connectivity=6)
    n = int(lab.max())
    parent = np.arange(n + 1)
    off = np.zeros((n + 1, 3), dtype=np.int64)
    wraps = np.zeros(n + 1, dtype=bool)

    def find(x):
        path = []
        while parent[x] != x:
            path.append(x)
            x = parent[x]
        root = x
        for p in reversed(path):                            # compress: offsets relative to the root
            q = parent[p]
            if q != root:
                off[p] += off[q]
            parent[p] = root
        return root, (off[path[0]].copy() if path else np.zeros(3, dtype=np.int64))

    for ax in range(3):
        hi, lo = np.take(lab, -1, axis=ax).ravel(), np.take(lab, 0, axis=ax).ravel()
        ok = (hi > 0) & (lo > 0)
        e = np.zeros(3, dtype=np.int64)
        e[ax] = 1
        for A, B in np.unique(np.stack([hi[ok], lo[ok]], axis=1), axis=0):   # frame(B) = frame(A) + e
            ra, oa = find(int(A))
            rb, ob = find(int(B))
            if ra == rb:
                if np.any(ob != oa + e):
                    wraps[ra] = True
            else:
                parent[rb] = ra
                off[rb] = oa + e - ob
                wraps[ra] |= wraps[rb]
    roots = np.array([find(i)[0] for i in range(n + 1)])
    return lab, wraps[roots] & (np.arange(n + 1) > 0)


def start_positions(F, h, box, diameter_nm, n_particles, seed):
    """Start positions of diffusion.simulate(F, h, box, diameter_nm, n_particles=n_particles, seed=seed): its placement repeated."""
    a = 0.5 * diameter_nm
    Fd = cuda.to_device(np.ascontiguousarray(F, dtype=np.float32))
    L = cuda.to_device(np.asarray(box, dtype=np.float32))
    states = create_xoroshiro128p_states(n_particles, seed=seed)
    pos = cuda.device_array((n_particles, 3), dtype=np.float32)
    ok = cuda.device_array(n_particles, dtype=np.int32)
    threads = 128
    blocks = (n_particles + threads - 1) // threads
    diffusion._place[blocks, threads](pos, Fd, np.float32(h), L, np.float32(a), states, 100000, ok)
    if not ok.copy_to_host().all():
        raise RuntimeError(f"d = {diameter_nm} nm: no accessible position found for some particles")
    return pos.copy_to_host().astype(np.float64)


def mobile_tracers(res, start, F, h, a, min_disp_nm, lab_wraps=None):
    """Diffusing tracers of a BD run (module docstring): displacement at the last record > min_disp_nm, or start in a periodically
    percolating cluster of {F > a}. Start voxel: of the 8 grid nodes around the start the accessible one with the largest F (BD
    uses the trilinear F, the labelling the nodes). lab_wraps: result of wrapping_components(F > a), if already computed.
    Returns (mask, info)."""
    lab, wraps = lab_wraps if lab_wraps is not None else wrapping_components(F > a)
    g = np.asarray(start, np.float64) / h
    i0 = np.floor(g).astype(np.int64)
    shape = np.array(F.shape)
    best_f = np.full(len(g), -np.inf)
    best_l = np.zeros(len(g), dtype=np.int64)
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                idx = (i0 + np.array([dx, dy, dz])) % shape
                f = F[idx[:, 0], idx[:, 1], idx[:, 2]]
                lb = lab[idx[:, 0], idx[:, 1], idx[:, 2]].astype(np.int64)
                better = (lb > 0) & (f > best_f)
                best_f[better], best_l[better] = f[better], lb[better]
    in_wrap = wraps[best_l] & (best_l > 0)
    far = np.sqrt(np.sum(np.asarray(res["disp"][-1], np.float64) ** 2, axis=1)) > min_disp_nm
    mob = far | in_wrap
    return mob, {"fraction_mobile": float(mob.mean()), "fraction_far": float(far.mean()),
                 "fraction_percolating": float(in_wrap.mean()), "unlabelled": int(np.sum(best_l == 0))}


def d_eff_ratio_subset(res, subset, **kw):
    """diffusion.d_eff_ratio over the tracers of a boolean subset."""
    subset = np.asarray(subset, bool)
    if not subset.any():
        raise ValueError("empty particle subset")
    return diffusion.d_eff_ratio(dict(res, disp=res["disp"][:, :, :][:, subset]), **kw)
