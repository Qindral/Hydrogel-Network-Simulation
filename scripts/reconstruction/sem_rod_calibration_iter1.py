"""
SEM rod renderer, iteration 1: calibration of the imaging model on segmented crops.
Task: docs/task_sem_rod_renderer_iteration1.md, decisions of the user in PLAN.md (A.1).

Runs from the file, no console arguments. All output goes to RECON_ITER1_OUT (never into the
repository); the input crops and the original image are only read. Every stage is cached
in RECON_ITER1_OUT/cache, delete a cache file to recompute that stage (first run 2026-10-12: RECON_OUT).

Stages
  1  data: crops 1-3 (training, all rods incl. border pieces), crop 4 (test), noise model
  2  shape comparison: cylinder cross-section (beta fixed, lam free) vs Gaussian stroke
  3  leave-one-crop-out cross-validation of the brightness laws "exp" and "lin"
  4  final calibration on crops 1-3 with the better law
  5  uncertainties: Laplace (Hessian), profile likelihoods (renderer, rod depths, depth scale)
  6  crop 4 with the renderer fixed: 4a (2 selected rods, rest masked), 4b (all rods)
  7  steric check of the depth scale at crossings
  8  figures, JSON per crop, report.md (recon/report.py), copy of the code
"""

# Workflow: SEM reconstruction and renderer calibration.
# Run from file: scripts/reconstruction/sem_rod_calibration_iter1.py (no command-line arguments).
# Model parameters and result/cache locations remain in hydrosim.config.
from __future__ import annotations

import pickle
import shutil
import sys
import time
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from hydrosim import config as C  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
from hydrosim.recon import data, model as M, optimize as OP, report as REP  # noqa: E402
from hydrosim.recon.renderer import DEVICE, DT, CropTensors, Noise  # noqa: E402
from hydrosim.reference import noise_model  # noqa: E402
import hydrosim.recon.uncertainty as UNC

OUT = C.RECON_ITER1_OUT                       # 2026-11-11: corrected segmentation; the first run stays in C.RECON_OUT
CACHE = OUT / "cache"
LAWS = ("exp", "lin")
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


# ── light-weight state of a fit (numpy), rebuilt against the crop tensors ──
def state(fit):
    return {"spec": fit.spec, "gu": fit.gu.cpu().numpy(), "gauge": fit.gauge,
            "crops": [ct.crop.index for ct in fit.cts],
            "knots": [s.knots.cpu().numpy() for s in fit.scenes], "b": [float(s.b) for s in fit.scenes]}


def rebuild(st, cts):
    scenes = [M.Scene(torch.as_tensor(k, dtype=DT, device=DEVICE), ct.mask, torch.tensor(b, dtype=DT, device=DEVICE))
              for k, b, ct in zip(st["knots"], st["b"], cts)]
    return OP.Fit(st["spec"], cts, torch.as_tensor(st["gu"], dtype=DT, device=DEVICE), scenes, st["gauge"])


def crossings(fit):
    """Crossing points of rods within each crop: depth difference at the crossing (nm)."""
    out = []
    for ct, sc in zip(fit.cts, fit.scenes):
        rods = ct.crop.rods
        for i in range(len(rods)):
            for j in range(i + 1, len(rods)):
                a, b = rods[i], rods[j]
                inside = (a.u0_nm > 2) & (a.u1_nm > 2) & (b.u0_nm > 2) & (b.u1_nm > 2)
                cost = np.abs(a.d_nm) + np.abs(b.d_nm)
                cost[~inside] = np.inf
                p = int(np.argmin(cost))
                if not np.isfinite(cost[p]) or cost[p] > C.RECON_PIXEL_NM:
                    continue
                zi = float(ct.basis[i, p] @ sc.knots[i])
                zj = float(ct.basis[j, p] @ sc.knots[j])
                h, w = ct.crop.shape
                out.append({"crop": ct.crop.index, "rods": (a.name, b.name), "pixel": (p % w, p // w),
                            "z": (zi, zj), "dz": abs(zi - zj)})
    return out


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    CACHE.mkdir(exist_ok=True)
    log(f"SEM rod renderer iteration 1, device {DEVICE}, output {OUT}")

    # ── 1 data ──
    original = data.original_image()
    noise = Noise(*cached("noise", lambda: noise_model(original.astype(float))))
    crops = {c: data.load_crop(c, original) for c in C.RECON_TRAIN_CROPS}
    cts = {c: CropTensors(crops[c], noise) for c in C.RECON_TRAIN_CROPS}
    crop4 = data.load_crop(C.RECON_TEST_CROP, original)
    sel4, sel_score = data.select_isolated_rods(crop4, 2)
    crop4a = data.load_crop(C.RECON_TEST_CROP, original, rois=sel4)
    ct4a, ct4b = CropTensors(crop4a, noise), CropTensors(crop4, noise)
    for c, cr in list(crops.items()) + [(4, crop4)]:
        log(f"  crop {c}: {cr.shape}, rods " + ", ".join(f"{r.name} ({r.length_nm:.1f} nm, {r.n_knots} knots)" for r in cr.rods))
    log(f"  noise var = {noise.a:.0f} + {noise.b:.1f} I (whole original), stage 4a rods {sel4}")
    REP.fig_segmentation(OUT, [crops[1], crops[2], crops[3], crop4])
    done("Daten geladen: 3 Trainings-Ausschnitte (inkl. Randstücke als eigene Stäbchen), Ausschnitt 4 als Test; "
         "Mittellinien-Overlay gespeichert")

    # ── 2 shape comparison ──
    def shape_comparison():
        train = [cts[c] for c in C.RECON_TRAIN_CROPS]
        rows = []
        f, _, _ = OP.calibrate("exp", train, rounds=2, log=log, label="gauss")
        F, comps = f.evaluate()
        rows.append({"model": "Gaussian stroke (exp, lam fixed)", "F": F, "S": [c["S"] for c in comps],
                     "params": OP.natural_numpy("exp", f.gu)})
        for beta in (-0.5, 0.0, 1.0, 3.0):
            g = OP.natural_numpy("exp", f.gu)
            g.update({"lam": C.RECON_LAMBDA_NM, "r": C.RECON_START["r"], "beta": beta})
            fc = OP.Fit("exp-cyl-free", train, M.unconstrained("exp-cyl-free", g, DEVICE),
                        [s.clone() for s in f.scenes], gauge=True)
            free = np.ones(6, bool)
            free[5] = False
            for _ in range(3):
                fc.optimise(free, False)
                fc.z_step(hops=False)
            F = fc.joint_step(free)
            _, comps = fc.evaluate()
            rows.append({"model": f"cylinder beta = {beta:g} (lam, r free)", "F": F, "S": [c["S"] for c in comps],
                         "params": OP.natural_numpy("exp-cyl-free", fc.gu)})
            log(f"    cylinder beta {beta}: F = {F:.1f}, " + str({k: round(v, 3) for k, v in rows[-1]["params"].items()}))
        return rows
    shapes = cached("shape_comparison", shape_comparison)
    done("Querschnitt-Vergleich Zylinder (beta fest) vs. Gauß-Strich: " +
         ", ".join(f"{r['model']}: F = {r['F']:.0f}" for r in shapes))

    # ── 3 cross-validation of the brightness laws ──
    cv = {}
    for law in LAWS:
        def run_cv(law=law):
            folds = OP.cross_validate(law, cts, log=log)
            out = {}
            for test, fo in folds.items():
                out[test] = {"state": state(fo["fit"]), "start": fo["start"],
                             "history": [{k: v for k, v in h.items() if k != "test_fit"} for h in fo["history"]],
                             "test_state": state(fo["history"][-1]["test_fit"])}
            return out
        cv[law] = cached(f"cv_{law}", run_cv)
        s_test = [cv[law][t]["history"][-1]["S_test"] for t in C.RECON_TRAIN_CROPS]
        done(f"Kreuzvalidierung {law}: Test-Score je ausgelassenem Ausschnitt "
             + ", ".join(f"{t}: {s:.3f}" for t, s in zip(C.RECON_TRAIN_CROPS, s_test)) + f" (Mittel {np.mean(s_test):.3f})")
    mean_test = {law: np.mean([cv[law][t]["history"][-1]["S_test"] for t in C.RECON_TRAIN_CROPS]) for law in LAWS}
    law = min(LAWS, key=lambda k: mean_test[k])
    n_rounds = int(np.median([len(cv[law][t]["history"]) for t in C.RECON_TRAIN_CROPS]))
    log(f"  chosen brightness law: {law} (mean test score {mean_test})")

    # ── 4 final calibration ──
    train = [cts[c] for c in C.RECON_TRAIN_CROPS]

    def final():
        f, hist, s0 = OP.calibrate(law, train, rounds=n_rounds, log=log, label="final")
        return {"state": state(f), "history": hist, "start": s0}
    fin = cached(f"final_{law}", final)
    fit = rebuild(fin["state"], train)
    F, comps = fit.evaluate()
    done(f"Finale Kalibrierung ({law}, {n_rounds} Runden) auf Ausschnitten 1-3: S = "
         + ", ".join(f"{c['S']:.3f}" for c in comps) + "; Renderer " +
         ", ".join(f"{k} = {v:.4g}" for k, v in OP.natural_numpy(law, fit.gu).items()))

    # ── 5 uncertainties ──
    def uncertainties():
        lap = UNC.laplace(fit)
        glob, corr, cov_u = UNC.global_uncertainty(fit, lap)
        prof = {}
        nat = OP.natural_numpy(law, fit.gu)
        for name in M.SPECS[law]:
            v0, sd = nat[name], glob[name]["sd"]
            span = max(4 * sd, 0.05 * v0) if name != "k" else max(4 * sd, 0.05)
            vals = np.linspace(max(v0 - span, 1e-4 if name == "k" else 0.2 * v0), v0 + span, C.RECON_PROFILE_LIK_POINTS)
            prof[name] = UNC.profile_global(fit, name, vals, log=log)
        rods = {}
        shifts = np.linspace(-6.0, 6.0, C.RECON_PROFILE_LIK_POINTS)
        for c, ct in enumerate(fit.cts):
            for k, r in enumerate(ct.crop.rods):
                q0, sh, dF = UNC.profile_rod_offset(fit, c, k, shifts)
                rods[r.name] = (q0, sh, dF)
                log(f"    profile {r.name}: mean z {q0:.2f} nm, dF at -6/+6 nm = {dF[0]:.1f}/{dF[-1]:.1f}")
        scale = profile_scale(fit, law)
        return {"lap": lap, "glob": glob, "corr": corr, "cov_u": cov_u, "prof_global": prof, "prof_rods": rods,
                "prof_scale": scale}
    unc = cached(f"uncertainty_{law}", uncertainties)
    done("Unsicherheiten: Hessian (Laplace, skaliert mit reduziertem chi2 = "
         f"{unc['lap']['s2']:.2f}), Profil-Likelihoods für Renderer, jede Stäbchentiefe und die Tiefenskala")

    unc["prof_scale_tau"] = cached(f"scale_tau_{law}", lambda: profile_scale(fit, law, scale_tau=True))
    done("Kontrolle Tiefenskala mit mitskaliertem tau: dF = "
         + ", ".join(f"{s:.1f} nm: {d:+.2f}" for s, d in unc["prof_scale_tau"]))

    # ── 5b sensitivity: perpendicular shift of the centre lines ──
    def shift_check():
        fs = rebuild(fin["state"], train)
        z0 = [[e["mean"] for e in c["rods"]] for c in UNC.z_lines(fs)]
        for s, ct in zip(fs.scenes, fs.cts):
            s.shift = torch.zeros(ct.R, dtype=DT, device=DEVICE)
        fs.z_step(hops=False)
        fs.joint_step()
        F1, comps1 = fs.evaluate()
        z1 = [[e["mean"] for e in c["rods"]] for c in UNC.z_lines(fs)]
        rows = []
        for i, ct in enumerate(fs.cts):
            for k, r in enumerate(ct.crop.rods):
                rows.append({"rod": r.name, "shift_nm": float(fs.scenes[i].shift[k]), "z_fixed_xy": z0[i][k],
                             "z_shifted": z1[i][k]})
        return {"rows": rows, "S": [c["S"] for c in comps1], "chi2_per_bin": [c["chi2_per_bin"] for c in comps1],
                "g": OP.natural_numpy(law, fs.gu), "F": F1}
    shift = cached(f"shift_check_{law}", shift_check)
    done("Sensitivität: mit seitlicher Verschiebung je Mittellinie S = "
         + ", ".join(f"{s:.3f}" for s in shift["S"]) + "; |Verschiebung| max "
         + f"{max(abs(r['shift_nm']) for r in shift['rows']):.2f} nm, |Δz| max "
         + f"{max(abs(r['z_shifted'] - r['z_fixed_xy']) for r in shift['rows']):.2f} nm")

    # ── 6 crop 4 ──
    def crop4_stage(ct):
        ft = OP.fit_test(law, fit.gu, ct, hops=True)
        lap = UNC.laplace(ft, scene_only=True)
        draws = UNC.renderer_draws(law, fit.gu, unc["cov_u"], ct)
        return {"state": state(ft), "lap": lap, "draws": draws}
    c4 = {"4a": cached(f"crop4a_{law}", lambda: crop4_stage(ct4a)),
          "4b": cached(f"crop4b_{law}", lambda: crop4_stage(ct4b))}
    for key, ct in (("4a", ct4a), ("4b", ct4b)):
        ft = rebuild(c4[key]["state"], [ct])
        done(f"Ausschnitt {key} (Renderer fest): Test-Score S = {ft.evaluate()[1][0]['S']:.3f}")

    # ── 7 steric check ──
    cross_train = crossings(fit)
    cross_4b = crossings(rebuild(c4["4b"]["state"], [ct4b]))
    scale = M.scale(law)
    for x in cross_train + cross_4b:
        x["scale_min_nm"] = C.RECON_STERIC_DIAMETER_NM * scale / x["dz"] if x["dz"] > 0 else np.inf
    done(f"Sterische Prüfung an {len(cross_train) + len(cross_4b)} Kreuzungen: Untergrenzen der Skala "
         + ", ".join(f"{x['rods'][0]}/{x['rods'][1]}: {x['scale_min_nm']:.0f} nm" for x in cross_train + cross_4b)
         + f" (gesetzt: {scale:.1f} nm)")

    # ── 8 outputs ──
    results = {"law": law, "laws": LAWS, "mean_test": mean_test, "n_rounds": n_rounds, "cv": cv, "final": fin,
               "unc": unc, "crop4": c4, "shift": shift, "sel4": sel4, "sel_score": sel_score, "shapes": shapes, "noise": noise,
               "crossings": {"train": cross_train, "4b": cross_4b}}
    REP.write_all(OUT, results, {"train": train, "cts": cts, "4a": ct4a, "4b": ct4b}, rebuild, log)
    code = OUT / "code"
    code.mkdir(exist_ok=True)
    for src in [Path(data.__file__).parent, Path(__file__)]:
        dst = code / ("hydrosim_recon" if src.is_dir() else src.name)
        if src.is_dir():
            shutil.copytree(src, dst, ignore=shutil.ignore_patterns("__pycache__"), dirs_exist_ok=True)
        else:
            shutil.copy2(src, dst)
    shutil.copy2(Path(C.__file__), code / "config.py")
    done(f"Abbildungen, JSON je Ausschnitt, report.md und Code-Kopie in {OUT}")


def profile_scale(fit, law, scale_tau=False):
    """Profile of the fixed depth scale (lam or D): refit everything for scaled values. By the exact
    symmetry only the curvature prior and the soft depth order (tau) can change F; with
    scale_tau = True the order temperature is scaled along, leaving only the prior."""
    attr = "RECON_LAMBDA_NM" if law == "exp" else "RECON_FIT_DEPTH_NM"
    base = getattr(C, attr)
    tau0 = C.RECON_ORDER_TAU_NM
    import hydrosim.recon.renderer as RDM
    gu0, sc0 = fit.gu.clone(), [s.clone() for s in fit.scenes]
    F0 = fit.evaluate()[0]
    out = []
    for c in (0.5, 0.75, 1.0, 1.5, 2.0):
        setattr(C, attr, base * c)
        if scale_tau:
            RDM.render.__defaults__ = (tau0 * c,) + RDM.render.__defaults__[1:]
        fit.gu, fit.scenes = gu0.clone(), [s.clone() for s in sc0]
        with torch.no_grad():
            for s in fit.scenes:
                s.knots *= c
            fit.gu[M.SPECS[law].index("k")] -= np.log(c)
        F = fit.joint_step()
        out.append((base * c, F - F0))
        log(f"    scale {attr} = {base * c:.2f} nm{' (tau scaled)' if scale_tau else ''}: dF = {F - F0:.2f}")
    setattr(C, attr, base)
    RDM.render.__defaults__ = (tau0,) + RDM.render.__defaults__[1:]
    fit.gu, fit.scenes = gu0, sc0
    return out


if __name__ == "__main__":
    main()
