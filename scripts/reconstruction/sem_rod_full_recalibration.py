"""
Whole image, step 2: renderer recalibrated on the whole image, model corrections, depth scale and
fibril thickness from the data, fibrils and persistence length.
Task and user answers: docs/task_sem_rod_full_image.md (answers of 2026-10-12).

Runs from the file, no console arguments. Starts from the cached results of
scripts/reconstruction/sem_rod_full_image.py (centre lines, fit with the renderer of iteration 1). Output only to
RECON_FULL_OUT / RECON_FULL_RECAL_DIR, stages cached there.

Stages
  1  prune: rods below the visible depth or not brighter than their background are dropped
  2  checkerboard cross-validation over the 24 tiles: renderer (A0, sigma0, k) + widths + z fitted on
     one colour, only widths + z on the other; test score vs the renderer of iteration 1
  3  final calibration on the whole image (renderer, per-rod widths, z, background, visibility limit),
     prune again, refit
  4  uncertainties: block Hessian per rod, refits with the two cross-validation renderers
  5  fibril thickness from the per-rod widths; depth scale D from the X crossings (scale.py)
  6  fibrils (fibrils.py) and persistence length in the estimated scale
  7  figures, JSON, report (recon/report_recal.py)
"""

# Workflow: SEM reconstruction and renderer calibration.
# Run from file: scripts/reconstruction/sem_rod_full_recalibration.py (no command-line arguments).
# Model parameters and result/cache locations remain in hydrosim.config.
from __future__ import annotations

import gc
import pickle
import sys
import time
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from hydrosim import config as C  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")

from hydrosim.recon import data, fibrils as FB, model as M, scale as SC, renderer_sparse as SP, tiles as TL  # noqa: E402
from scripts.reconstruction import sem_rod_full_image as BASE  # noqa: E402
import hydrosim.recon.backend_full as B
import hydrosim.recon.z_placement as ZP

OUT = C.RECON_FULL_OUT / C.RECON_FULL_RECAL_DIR
CACHE = OUT / "cache"
LOG = []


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


def free_gpu():
    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()


def tile_colour(shape):
    h, w = shape
    yy, xx = np.mgrid[0:h, 0:w]
    return ((yy // C.RECON_FULL_TILE_PX) + (xx // C.RECON_FULL_TILE_PX)) % 2


def rod_colour(rods, shape):
    tile_of, ny, nx = TL.assign(rods, shape, C.RECON_FULL_TILE_PX)
    return (tile_of // nx + tile_of % nx) % 2


def mean_z(rods, knots):
    return np.array([(r.basis_line @ knots[k, :r.n_knots]).mean() for k, r in enumerate(rods)])


def prune(rods, knots, bg_field, g_nat, noise, spec):
    """Keep rods above the visible-depth margin whose peak exceeds the local background by
    RECON_FULL_PRUNE_SD noise sd (decided by user, 2026-10-12)."""
    D = M.scale(spec)
    z = mean_z(rods, knots)
    keep = np.ones(len(rods), bool)
    for k, r in enumerate(rods):
        m = r.line_px[len(r.line_px) // 2]
        b = float(bg_field[min(max(int(round(m[1])), 0), bg_field.shape[0] - 1), min(max(int(round(m[0])), 0), bg_field.shape[1] - 1)])
        A = g_nat["A0"] * max(1 - z[k] / D, 0.0) if spec == "lin" else g_nat["A0"] * np.exp(-z[k] / M.scale(spec))
        keep[k] = (z[k] < D - C.RECON_FULL_VIS_MARGIN_NM) and (A - b >= C.RECON_FULL_PRUNE_SD * np.sqrt(noise.var(np.array(b))))
    return keep


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    CACHE.mkdir(exist_ok=True)
    log(f"Whole image, recalibration, device {B.DEVICE}, output {OUT}")
    law, gu1, cov_u1, noise = BASE.iteration1()
    g1 = {k: float(v) for k, v in M.natural(law, torch.as_tensor(gu1)).items()}
    image = data.original_image().astype(float)
    base_cache = C.RECON_FULL_OUT / "cache"
    cl = pickle.load(open(base_cache / "centrelines.pkl", "rb"))
    prev = pickle.load(open(base_cache / f"fit_{law}.pkl", "rb"))
    rods_all = BASE.build_rods(cl["lines"], image.shape)

    # ── 1 prune with the previous fit ──
    def prune0():
        si = SP.SparseImage(image, rods_all, noise)
        field = si.bg_field(torch.as_tensor(prev["bg"], device=B.DEVICE)).cpu().numpy()
        del si
        free_gpu()
        return {"keep": prune(rods_all, prev["knots"], field, g1, noise, law), "field": field}
    p0 = cached("prune0", prune0)
    keep = p0["keep"]
    rods = [r for r, k in zip(rods_all, keep) if k]
    knots0 = prev["knots"][keep]
    done(f"Aussortiert vor der Kalibrierung: {int((~keep).sum())} von {len(rods_all)} Stäbchen "
         f"(unter der sichtbaren Tiefe oder nicht heller als der Hintergrund)")

    colour_px = tile_colour(image.shape)
    colour_rod = rod_colour(rods, image.shape)
    gu1_t = torch.as_tensor(gu1, dtype=B.DT, device=B.DEVICE)

    def make_fit(free, core, gu, fit_globals, knots, bg, eta=None):
        si = SP.SparseImage(image, rods, noise, free=free, core=core)
        f = ZP.FullFit(si, law, None, torch.as_tensor(knots, device=B.DEVICE), torch.as_tensor(bg, device=B.DEVICE),
                       eta=None if eta is None else torch.as_tensor(eta, device=B.DEVICE), fit_eta=True,
                       gu=gu.clone(), fit_globals=fit_globals, vis=True)
        return f

    # ── 2 checkerboard cross-validation ──
    cv = {}
    for train in (0, 1):
        test = 1 - train

        def cv_stage(train=train, test=test):
            out = {}
            f = make_fit(colour_rod == train, colour_px == train, gu1_t, True, knots0, prev["bg"])
            f.optimise(max_iter=C.RECON_FULL_RECAL_ITER, log=log)
            gu_tr = f.gu.detach().clone()
            out["g_train"] = {k: float(v) for k, v in M.natural(law, gu_tr).items()}
            out["gu_train"] = gu_tr.cpu().numpy()
            out["S_train"] = f.evaluate()[1]["S"]
            del f
            free_gpu()
            for name, gu in (("recal", gu_tr), ("iter1", gu1_t)):
                ft = make_fit(colour_rod == test, colour_px == test, gu, False, knots0, prev["bg"])
                ft.optimise(max_iter=C.RECON_FULL_TEST_ITER, log=log)
                out[f"S_test_{name}"] = ft.evaluate()[1]["S"]
                del ft
                free_gpu()
            return out
        cv[train] = cached(f"cv_train{train}", cv_stage)
        r = cv[train]
        done(f"Kreuzvalidierung, Training Farbe {train}: Renderer " +
             ", ".join(f"{k} = {v:.4g}" for k, v in r["g_train"].items()) +
             f"; Test-S neu {r['S_test_recal']:.3f} vs. Iteration 1 {r['S_test_iter1']:.3f}")

    # ── 3 final calibration on the whole image ──
    def final_stage():
        f = make_fit(None, None, gu1_t, True, knots0, prev["bg"])
        f.optimise(max_iter=C.RECON_FULL_RECAL_ITER, log=log)
        g_nat = {k: float(v) for k, v in M.natural(law, f.gu).items()}
        field = f.si.bg_field(f.bg).cpu().numpy()
        kn, eta, gu, bg = f.knots.cpu().numpy(), f.eta.cpu().numpy(), f.gu.cpu().numpy(), f.bg.cpu().numpy()
        del f
        free_gpu()
        k2 = prune(rods, kn, field, g_nat, noise, law)
        return {"knots": kn, "eta": eta, "gu": gu, "bg": bg, "keep2": k2, "g": g_nat}
    fin = cached("final", final_stage)
    k2 = fin["keep2"]
    rods2 = [r for r, k in zip(rods, k2) if k]

    def refit_stage():
        si = SP.SparseImage(image, rods2, noise)
        f = ZP.FullFit(si, law, None, torch.as_tensor(fin["knots"][k2], device=B.DEVICE),
                       torch.as_tensor(fin["bg"], device=B.DEVICE), eta=torch.as_tensor(fin["eta"][k2], device=B.DEVICE),
                       fit_eta=True, gu=torch.as_tensor(fin["gu"], device=B.DEVICE), fit_globals=True, vis=True)
        f.optimise(max_iter=C.RECON_FULL_TEST_ITER, log=log)
        F_, c, _ = f.evaluate()
        return {"knots": f.knots.cpu().numpy(), "eta": f.eta.cpu().numpy(), "gu": f.gu.cpu().numpy(),
                "bg": f.bg.cpu().numpy(), "g": {k: float(v) for k, v in M.natural(law, f.gu).items()},
                "comp": {k: v for k, v in c.items() if k != "chi2_bins"}}
    ref = cached("final_refit", refit_stage)
    g = ref["g"]
    done(f"Finale Kalibrierung am Gesamtbild: {len(rods2)} Stäbchen ({int((~k2).sum())} weitere aussortiert); "
         + ", ".join(f"{k} = {v:.4g}" for k, v in g.items()) + f" (Iteration 1: " + ", ".join(f"{k} = {v:.4g}" for k, v in g1.items())
         + f"); S = {ref['comp']['S']:.3f}, χ²/N = {ref['comp']['chi2_per_bin']:.2f}")

    # ── 4 uncertainties ──
    def unc_stage():
        si = SP.SparseImage(image, rods2, noise)
        gu = torch.as_tensor(ref["gu"], device=B.DEVICE)
        f = ZP.FullFit(si, law, None, torch.as_tensor(ref["knots"], device=B.DEVICE), torch.as_tensor(ref["bg"], device=B.DEVICE),
                       eta=torch.as_tensor(ref["eta"], device=B.DEVICE), fit_eta=False, gu=gu, fit_globals=False, vis=True)
        groups = ZP.colour_groups(rods2, image.shape)
        cov, s2 = ZP.block_covariance(f, groups, log=log)
        draws = []
        for train in (0, 1):
            fd = ZP.FullFit(si, law, None, f.knots.clone(), f.bg.clone(), eta=f.eta.clone(), fit_eta=True,
                            gu=torch.as_tensor(cv[train]["gu_train"], device=B.DEVICE), fit_globals=False, vis=True)
            fd.optimise(max_iter=C.RECON_FULL_TEST_ITER, log=log)
            draws.append(fd.knots.cpu().numpy())
        sim = f.evaluate()[2].cpu().numpy()
        return {"cov": cov, "s2": s2, "draws": draws, "sim": sim, "bg_field": si.bg_field(f.bg).cpu().numpy()}
    unc = cached("uncertainty", unc_stage)
    D_fit = M.scale(law)
    z_rod = mean_z(rods2, ref["knots"])
    z_draw = np.array([mean_z(rods2, d) for d in unc["draws"]])
    sd_stat = np.array([np.sqrt(max(r.basis_line.mean(0)[:r.n_knots] @ unc["cov"][k][:r.n_knots, :r.n_knots] @ r.basis_line.mean(0)[:r.n_knots], 0))
                        for k, r in enumerate(rods2)])
    sd_rend = np.abs(z_draw[0] - z_draw[1]) / 2
    sd_tot = np.sqrt(sd_stat ** 2 + sd_rend ** 2)
    done(f"Unsicherheiten (fit frame, D = {D_fit:g} nm): Median statistisch {np.median(sd_stat):.2f} nm, "
         f"Renderer (Kreuzvalidierung) {np.median(sd_rend):.2f} nm, s² = {unc['s2']:.1f}")

    # ── 5 thickness and depth scale ──
    widths = 2.3548 * g["sigma0"] * np.exp(ref["eta"])           # apparent FWHM per rod (nm)
    top_third = z_rod <= np.percentile(z_rod, 33)
    d_data = float(np.median(widths[top_third]))

    def scale_stage():
        xs = SC.x_crossings(rods2, ref["knots"])
        delta = np.array([abs(x["z"][0] - x["z"][1]) for x in xs])
        s_i = np.array([np.sqrt(sd_tot[a] ** 2 + sd_tot[b] ** 2 + 2 * C.RECON_FULL_SYS_SD_NM ** 2) for a, b in (x["rods"] for x in xs)])
        res = {"crossings": xs, "delta": delta, "s": s_i}
        for name, d in (("user", C.RECON_FIBRIL_THICKNESS_NM), ("data", d_data), ("wet", C.FIBRIL_DIAMETER_MEAN_NM)):
            res[name] = SC.fit(delta, s_i, d)
            res[name]["d"] = d
        return res
    sc = cached("scale", scale_stage)
    c_hat = sc["user"]["c"]                                     # true thickness decided by user (9 nm)
    done(f"Faserdicke aus den Breiten (scheinbare FWHM, oberes Drittel): {d_data:.1f} nm "
         f"(alle Stäbchen: Median {np.median(widths):.1f}, 10–90 % {np.percentile(widths, 10):.1f}–{np.percentile(widths, 90):.1f} nm); "
         f"Tiefenskala aus {len(sc['delta'])} X-Kreuzungen mit {C.RECON_FIBRIL_THICKNESS_NM:g} nm Dicke: Faktor c = {c_hat:.2f} "
         f"(95 % {sc['user']['ci95'][0]:.2f}–{sc['user']['ci95'][1]:.2f}), verschmolzen {sc['user']['f']:.0%}")

    # ── 6 fibrils and persistence ──
    def fib_stage():
        z_lines = [r.basis_line @ ref["knots"][k, :r.n_knots] for k, r in enumerate(rods2)]
        fib, n_cand, n_links = FB.link(rods2, z_lines, sd_tot)
        geo = [FB.fibril_geometry(f, rods2, z_lines, C.RECON_PIXEL_NM) for f in fib]
        lengths = np.array([np.sum(np.linalg.norm(np.diff(np.column_stack([xy, z]), axis=0), axis=1)) for xy, z in geo])
        out = {"fibrils": fib, "n_cand": n_cand, "n_links": n_links, "lengths_fitframe": lengths}
        for name, c in (("data", c_hat), ("wet", sc["wet"]["c"]), ("fit", 1.0)):
            curves = [FB.resample_3d(xy, z * c, 1.0) for xy, z in geo]
            curves = [q for q in curves if q is not None and len(q) >= 30]
            out[f"lp3d_{name}"] = FB.persistence(curves, dims=3)
        curves2 = [FB.resample_3d(xy, z * 0, 1.0) for xy, z in geo]
        out["lp2d_flat"] = FB.persistence([q for q in curves2 if q is not None and len(q) >= 30], dims=2)
        return out
    fb = cached("fibrils", fib_stage)
    nf = np.array([len(f) for f in fb["fibrils"]])
    done(f"Fibrillen: {len(rods2)} Abschnitte → {len(fb['fibrils'])} Fibrillen ({fb['n_links']} Verbindungen nach Richtung und Tiefe; "
         f"{(nf > 1).sum()} aus mehreren Abschnitten, bis {nf.max()}); Länge Median {np.median(fb['lengths_fitframe']):.0f} nm, "
         f"90 % {np.percentile(fb['lengths_fitframe'], 90):.0f} nm; Persistenzlänge 3D (Skala aus Kreuzungen) "
         f"{fb['lp3d_data']['Lp']:.0f} nm (68 % {fb['lp3d_data']['ci68'][0]:.0f}–{fb['lp3d_data']['ci68'][1]:.0f}), "
         f"2D flach {fb['lp2d_flat']['Lp']:.0f} nm")

    # ── 7 outputs ──
    from hydrosim.recon import report_recal as REP
    REP.write_all(OUT, image, rods_all, keep, rods, k2, rods2, cv, fin, ref, unc, sc, fb, g1, g, law, noise,
                  z_rod, sd_stat, sd_rend, sd_tot, widths, d_data, log)
    done(f"Abbildungen, JSON, report.md in {OUT}")


if __name__ == "__main__":
    main()
