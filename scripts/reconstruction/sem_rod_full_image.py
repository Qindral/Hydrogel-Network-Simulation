"""
SEM rod renderer on the whole image 20mg_50nm_500kx_013 (task docs/task_sem_rod_full_image.md).

Runs from the file, no console arguments. The renderer of iteration 1 is held fixed (law
RECON_FULL_LAW, A0, sigma0, k from <RECON_OUT>/cache/final_<law>.pkl); free are the depth
profiles z(s) of all automatically found rods and a smooth background field. Output only to
RECON_FULL_OUT, stages cached in RECON_FULL_OUT/cache (delete a file to recompute it).

Stages
  1  centre lines (recon/centerlines.py), comparison with the manual polylines of crops 1-4
  2  sparse image and start values (recon/renderer_sparse.py)
  3  fit of z and background (L-BFGS on the GPU)
  4  uncertainties: block Hessian per rod (reduced chi2), refits for renderer draws
  5  comparison with iteration 1 on the manually segmented rods
  6  figures, rods.json / rods.csv, report.md (recon/report_full.py)
"""

# Workflow: SEM reconstruction and renderer calibration.
# Run from file: scripts/reconstruction/sem_rod_full_image.py (no command-line arguments).
# Model parameters and result/cache locations remain in hydrosim.config.
from __future__ import annotations

import pickle
import sys
import time
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from hydrosim import config as C  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")

from hydrosim.recon import centerlines as CL, data, model as M, renderer_sparse as SP, tiles as TL  # noqa: E402
from hydrosim.recon import report_full as REP  # noqa: E402
from hydrosim.recon.renderer import Noise  # noqa: E402
import hydrosim.recon.backend_full as B
import hydrosim.recon.initial_guess_full as IGF
import hydrosim.recon.z_placement as ZP

OUT = C.RECON_FULL_OUT
CACHE = OUT / "cache"
LOG = []
N_DRAWS = 8                                  # PROPOSED, renderer draws (each a full refit)


def log(msg):
    line = f"[{time.strftime('%H:%M:%S')}] {msg}"
    print(line, flush=True)
    LOG.append(line)
    (OUT / "run_log.txt").write_text("\n".join(LOG) + "\n", encoding="utf-8")


def done(msg):
    log(f"✅ {msg}")


def cached(name, fn):
    path = CACHE / f"{name}.pkl"
    if path.exists():
        with open(path, "rb") as fh:
            return pickle.load(fh)
    t0 = time.time()
    res = fn()
    with open(path, "wb") as fh:
        pickle.dump(res, fh)
    log(f"  stage {name}: {time.time() - t0:.0f} s")
    return res


def iteration1():
    """Renderer of iteration 1 (unconstrained vector and its Laplace covariance) and the noise model."""
    load = lambda n: pickle.load(open(C.RECON_OUT / "cache" / f"{n}.pkl", "rb"))
    law = C.RECON_FULL_LAW
    fin = load(f"final_{law}")
    unc = load(f"uncertainty_{law}")
    return law, np.asarray(fin["state"]["gu"]), np.asarray(unc["cov_u"]), Noise(*load("noise"))


def build_rods(lines, shape):
    return [data.build_rod(0, k, v, shape, C.RECON_PIXEL_NM, window_nm=C.RECON_FULL_ENTRY_NM)
            for k, v in enumerate(lines)]


def g_tensor(law, gu):
    return {k: v.to(B.DEVICE) for k, v in M.natural(law, torch.as_tensor(gu, dtype=B.DT)).items()}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    CACHE.mkdir(exist_ok=True)
    log(f"SEM rod renderer, whole image, device {B.DEVICE}, output {OUT}")
    law, gu, cov_u, noise = iteration1()
    g_nat = {k: float(v) for k, v in M.natural(law, torch.as_tensor(gu)).items()}
    log(f"  renderer of iteration 1 ({law}): " + ", ".join(f"{k} = {v:.4g}" for k, v in g_nat.items()))
    image = data.original_image().astype(float)

    # ── 1 centre lines ──
    def centre_lines():
        lines, info = CL.extract(image, noise, log=log)
        manual = []
        for c in (1, 2, 3, 4):
            x0, y0 = C.RECON_CROP_ORIGIN[c]
            for k, xy in data.read_polylines(data.crop_files()[c]):
                manual.append((f"{c}-R{k}", xy + [x0, y0]))
        return {"lines": lines, "noise_level": info["noise_level"], "manual": manual,
                "comparison": CL.compare_to_manual(lines, manual)}
    cl = cached("centrelines", centre_lines)
    lens = np.array([np.sum(np.hypot(*np.diff(v, axis=0).T)) for v in cl["lines"]]) * C.RECON_PIXEL_NM
    cmp_ = [r for r in cl["comparison"] if r["length_px"] > 30]
    rec = sum(r["recall"] * r["length_px"] for r in cmp_) / sum(r["length_px"] for r in cmp_)
    REP.fig_centrelines(OUT, image, cl)
    done(f"Mittellinien: {len(cl['lines'])} Stäbchen (Länge Median {np.median(lens):.0f} nm, Summe {lens.sum() / 1000:.1f} µm); "
         f"Abdeckung der manuellen Mittellinien (> 30 px) {rec:.0%}")

    # ── 2 sparse image ──
    rods = build_rods(cl["lines"], image.shape)
    si = SP.SparseImage(image, rods, noise)
    log(f"  sparse image: {si.n_entries / 1e6:.1f} M entries, {si.pair_a.numel() / 1e6:.1f} M overlap pairs "
        f"(up to {si.max_overlap} rods per pixel), {si.n_bins} profile bins, background grid {si.bg_shape}")
    g = g_tensor(law, gu)

    # ── 3 fit ──
    def fit_stage():
        knots, bg = IGF.start_values(si, law, g_nat)
        f = ZP.FullFit(si, law, g, knots, bg)
        F0, c0, _ = f.evaluate()
        log(f"    start: F = {F0:.0f}, S = {c0['S']:.3f}")
        f.optimise(log=log)
        return {"knots": f.knots.cpu().numpy(), "bg": f.bg.cpu().numpy()}
    st = cached(f"fit_{law}", fit_stage)
    fit = ZP.FullFit(si, law, g, torch.as_tensor(st["knots"], device=B.DEVICE), torch.as_tensor(st["bg"], device=B.DEVICE))
    F, comp, sim = fit.evaluate()
    done(f"Fit aller Stäbchen (Renderer fest): S = {comp['S']:.3f} (χ²/N = {comp['chi2_per_bin']:.2f}, "
         f"NCC = {comp['ncc']:.3f}, G = {comp['grad']:.3f})")

    # ── 4 uncertainties ──
    def unc_stage():
        groups = ZP.colour_groups(rods, image.shape)
        cov, s2 = ZP.block_covariance(fit, groups, log=log)
        rng = np.random.default_rng(0)
        L = np.linalg.cholesky(cov_u + 1e-12 * np.eye(len(cov_u)))
        draws = []
        for i in range(N_DRAWS):
            gd = g_tensor(law, gu + L @ rng.normal(size=len(gu)))
            fd = ZP.FullFit(si, law, gd, fit.knots.clone(), fit.bg.clone())
            fd.optimise(max_iter=600, log=log)
            draws.append(fd.knots.cpu().numpy())
        return {"cov": cov, "s2": s2, "n_groups": len(groups), "draws": draws}
    unc = cached(f"uncertainty_{law}", unc_stage)
    done(f"Unsicherheiten: Block-Hessian je Stäbchen ({unc['n_groups']} Farbgruppen, s² = {unc['s2']:.2f}), "
         f"{len(unc['draws'])} Refits mit gezogenen Renderer-Parametern")

    # ── 4b tiled fit (speed, user request 2026-10-12): same start values, 24 tiles on the GPU,
    #    then a short global polish; compared with the global fit ──
    def tiled_stage():
        knots0, bg0 = IGF.start_values(si, law, g_nat)
        t0 = time.time()
        kn = TL.tiled_fit(image, rods, noise, law, g_nat, knots0.cpu().numpy(), si.bg_field(bg0).cpu().numpy(),
                          device=B.DEVICE, log=log)
        t_tiles = time.time() - t0
        ft = ZP.FullFit(si, law, g, torch.as_tensor(kn, device=B.DEVICE), bg0)
        F_t, c_t, _ = ft.evaluate()
        ft.optimise(max_iter=C.RECON_FULL_POLISH_ITER, log=log)
        t_total = time.time() - t0
        F_p, c_p, _ = ft.evaluate()
        return {"knots_tiles": kn, "knots": ft.knots.cpu().numpy(), "bg": ft.bg.cpu().numpy(),
                "t_tiles": t_tiles, "t_total": t_total, "S_tiles": c_t["S"], "S_polished": c_p["S"]}
    tl = cached(f"tiled_{law}", tiled_stage)
    D = M.scale(law)                                  # below D the image does not depend on z
    zg = np.array([np.minimum(r.basis_line @ st["knots"][k, :r.n_knots], D).mean() for k, r in enumerate(rods)])
    zt = np.array([np.minimum(r.basis_line @ tl["knots"][k, :r.n_knots], D).mean() for k, r in enumerate(rods)])
    vis = (zg < D - 0.5) & (zt < D - 0.5)
    tl["dz"] = (zt - zg)[vis]
    t_glob = float(next((l.split("stage fit_lin: ")[1].split(" s")[0] for l in LOG if "stage fit_lin:" in l), "nan"))         if any("stage fit_lin:" in l for l in LOG) else C.RECON_FULL_GLOBAL_FIT_S
    tl["t_global"] = t_glob
    done(f"Kachel-Fit: {tl['t_tiles']:.0f} s Kacheln + Politur = {tl['t_total']:.0f} s (global {t_glob:.0f} s); "
         f"S = {tl['S_tiles']:.3f} nach Kacheln, {tl['S_polished']:.3f} poliert (global {comp['S']:.3f}); "
         f"|Δz| Median {np.median(np.abs(tl['dz'])):.2f} nm, 90 % {np.percentile(np.abs(tl['dz']), 90):.2f} nm")

    # ── 5 + 6 outputs ──
    REP.write_all(OUT, image, si, fit, sim, comp, cl, unc, law, g_nat, log, tiled=tl)
    done(f"Abbildungen, rods.json/csv, report.md in {OUT}")


if __name__ == "__main__":
    main()
