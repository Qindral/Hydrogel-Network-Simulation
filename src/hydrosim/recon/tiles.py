"""
Tiled fit of the whole image: the image is cut into tiles that are fitted independently and in
parallel (CPU processes), which is possible because a rod only touches pixels within
RECON_FULL_ENTRY_NM of its centre line.

Per tile: the rods whose centre-line midpoint lies in the tile are free; every other rod that
reaches into the tile plus a halo of RECON_FULL_TILE_HALO_PX is rendered with its current z
(fixed). The score counts only profile bins and window pixels inside the tile itself, the halo
only provides the correct surroundings. The rods keep their global geometry (same knots as in the
global fit); only their pixel entries are cut to the tile region. Each tile has its own smooth
background grid. Sweeps run as Jacobi iterations (all tiles from the previous state); a final
short global polishing step (all rods, global background) removes the tile seams.
"""
from __future__ import annotations

import os
import time
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace

import numpy as np

from .. import config as C
import hydrosim.recon.backend_full as B
import hydrosim.recon.z_placement as ZP


def assign(rods, shape, tile_px):
    h, w = shape
    ny, nx = int(np.ceil(h / tile_px)), int(np.ceil(w / tile_px))
    mids = np.array([r.line_px[len(r.line_px) // 2] for r in rods])
    tx = np.clip((mids[:, 0] // tile_px).astype(int), 0, nx - 1)
    ty = np.clip((mids[:, 1] // tile_px).astype(int), 0, ny - 1)
    return ty * nx + tx, ny, nx


def _cut_rod(r, y0, y1, x0, x1, w_full):
    """Copy of a rod with its entries restricted to the region and re-indexed to it."""
    py, px = r.pix // w_full, r.pix % w_full
    keep = (py >= y0) & (py < y1) & (px >= x0) & (px < x1)
    if not keep.any():
        return None
    return replace(r, pix=((py[keep] - y0) * (x1 - x0) + (px[keep] - x0)).astype(np.int64),
                   d_nm=r.d_nm[keep], u0_nm=r.u0_nm[keep], u1_nm=r.u1_nm[keep], s_nm=r.s_nm[keep],
                   basis=r.basis[keep])


def tile_jobs(image, rods, knots, bg_field, tile_px, halo_px):
    h, w = image.shape
    tile_of, ny, nx = assign(rods, image.shape, tile_px)
    jobs = []
    for t in range(ny * nx):
        free_idx = np.nonzero(tile_of == t)[0]
        if not len(free_idx):
            continue
        ty, tx = divmod(t, nx)
        y0, y1 = max(ty * tile_px - halo_px, 0), min((ty + 1) * tile_px + halo_px, h)
        x0, x1 = max(tx * tile_px - halo_px, 0), min((tx + 1) * tile_px + halo_px, w)
        idx, cut = [], []
        for k, r in enumerate(rods):
            c = _cut_rod(r, y0, y1, x0, x1, w)
            if c is not None:
                idx.append(k)
                cut.append(c)
        idx = np.asarray(idx)
        core = np.zeros((y1 - y0, x1 - x0), bool)
        core[ty * tile_px - y0:min((ty + 1) * tile_px, h) - y0, tx * tile_px - x0:min((tx + 1) * tile_px, w) - x0] = True
        jobs.append({"tile": t, "region": (y0, y1, x0, x1), "rod_idx": idx, "rods": cut,
                     "free": np.isin(idx, free_idx), "core": core, "image": image[y0:y1, x0:x1],
                     "knots": knots[idx], "bg_field": bg_field[y0:y1, x0:x1]})
    return jobs


def _run_tile(job, spec, g_nat, noise_ab, max_iter, threads, device="cpu"):
    import torch
    if device == "cpu":
        torch.set_num_threads(threads)
    from hydrosim.recon import renderer_sparse as SP
    from .renderer import Noise
    B.DEVICE = device
    si = SP.SparseImage(job["image"], job["rods"], Noise(*noise_ab), free=job["free"], core=job["core"])
    ny, nx = si.bg_shape
    ys = np.linspace(0, si.h - 1, ny).round().astype(int)
    xs = np.linspace(0, si.w - 1, nx).round().astype(int)
    bg = torch.as_tensor(job["bg_field"][np.ix_(ys, xs)], dtype=B.DT, device=device)
    g = {k: torch.tensor(v, dtype=B.DT, device=device) for k, v in g_nat.items()}
    fit = ZP.FullFit(si, spec, g, torch.as_tensor(job["knots"], dtype=B.DT, device=device), bg)
    t0 = time.time()
    fit.optimise(max_iter=max_iter, log=lambda *a: None)
    return job["tile"], job["rod_idx"][job["free"]], fit.knots.cpu().numpy()[job["free"]], time.time() - t0


def tiled_fit(image, rods, noise, spec, g_nat, knots, bg_field, tile_px=None, halo_px=None, sweeps=None,
              workers=None, max_iter=400, device="cpu", log=print):
    """Jacobi sweeps over all tiles; on the CPU in parallel processes, on the GPU one after the
    other in this process. Returns the updated knots (R x 4)."""
    tile_px = C.RECON_FULL_TILE_PX if tile_px is None else tile_px
    halo_px = C.RECON_FULL_TILE_HALO_PX if halo_px is None else halo_px
    sweeps = C.RECON_FULL_TILE_SWEEPS if sweeps is None else sweeps
    workers = workers or max(1, (os.cpu_count() or 2) // 2)
    threads = max(1, (os.cpu_count() or 2) // workers)
    knots = np.array(knots, float)
    for sw in range(sweeps):
        t0 = time.time()
        jobs = tile_jobs(image, rods, knots, bg_field, tile_px, halo_px)
        new = knots.copy()
        times = []
        if device == "cpu":
            with ProcessPoolExecutor(max_workers=workers) as ex:
                futs = [ex.submit(_run_tile, j, spec, g_nat, (noise.a, noise.b), max_iter, threads) for j in jobs]
                results = [f.result() for f in futs]
        else:
            results = [_run_tile(j, spec, g_nat, (noise.a, noise.b), max_iter, threads, device) for j in jobs]
        for t, idx, kn, dt in results:
            new[idx] = kn
            times.append(dt)
        change = np.abs(new - knots).max()
        knots = new
        log(f"    tiled sweep {sw + 1}: {len(jobs)} tiles ({tile_px} px + {halo_px} px halo), "
            f"{time.time() - t0:.0f} s wall, tile fits {np.median(times):.1f} s median, max |dz knot| = {change:.2f} nm")
    return knots
