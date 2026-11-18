"""
Fit of the network parameters against the measured SEM pore analysis (compute stage).

Question: which densification q = phi_SEM / phi_wet and persistence length Lp make the
simulated SEM cross-sections give the same HyPoPy results (pore fractions, pore sizes,
pore shapes, loose and restrictive category) as the 11 measured CPT images of the
20 mg/mL gel at 0.77 nm/px (HyPoPy run 20261008_205336)?

Per sweep point (q, Lp): two network realisations (seeds) in the periodic SEM block, two
cuts each (4 images). The detector model (probe blur, intensity mapping, noise) is
calibrated per point against the reference images; the loose / restrictive thresholds are
set from the geometry (maximum IoU with the top-layer / through-pore truth masks); then
HyPoPy measures the images with the same functions as the reference.

Reads:  cache/reference.pkl (written here if missing, from the raw reference TIFFs, read-only)
Writes: cache/sem_sweep.pkl, sem_fit/sem_sweep_images.csv, sem_fit/sem_sweep_score.csv,
        sem_fit/sem_fit_exclusions.csv
Used by: sem_fit_figures.py, network_states.py (best-fit parameters).
"""

# Workflow: Historical SEM densification experiments (kept reproducible).
# Run from file: scripts/historical_fits/sem_parameter_fit.py (no command-line arguments).
# Model parameters and result/cache locations remain in hydrosim.config.
from __future__ import annotations

import os
import pickle
import sys
import time
import warnings
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from hydrosim import config as C  # noqa: E402

# ── Configuration ──
SEEDS = (11, 12)                       # PROPOSED, realisations per sweep point
N_WORKERS = 14                         # 16 logical cores, two left for the system
OUT_DIR = C.OUTPUT_ROOT / "sem_fit"


def load_reference():
    path = C.CACHE_DIR / "reference.pkl"
    if not path.exists():
        from hydrosim import reference as R
        C.CACHE_DIR.mkdir(parents=True, exist_ok=True)
        with open(path, "wb") as fh:
            pickle.dump(R.analyse_reference(), fh)
    with open(path, "rb") as fh:
        return pickle.load(fh)


def run_point(q, lp, seeds):
    warnings.filterwarnings("ignore")
    os.environ["OMP_NUM_THREADS"] = "1"
    from hydrosim import sem
    from hydrosim.hypopy_bridge import hypopy_metrics
    from hydrosim.network import NetworkParams, build_network
    from hydrosim.segmentation import calibrate_threshold
    ref, acfs, _ = load_reference()
    t0 = time.perf_counter()
    items = []
    for seed in seeds:
        net = build_network(NetworkParams(box=C.SEM_BOX_NM, phi_target=C.PHI_WET * q,
                                          persistence_nm=lp, seed=seed), verbose=False)
        for z0 in C.SEM_CUT_PLANES_NM:
            dm = sem.cast_depth(net, z0)
            items.append((seed, z0, net.stats, dm, sem.signal(dm)))
    app, _ = sem.calibrate_appearance([it[4] for it in items], ref, acfs)
    rng = np.random.default_rng([int(q * 1000), int(lp), 7])
    rows = []
    for seed, z0, stats, dm, sig in items:
        img, _ = sem.form_image(sig, app, rng)
        truth = sem.truth_masks(dm)
        t_l, iou_l, _, _ = calibrate_threshold(img, truth["top_layer"])
        t_r, iou_r, _, _ = calibrate_threshold(img, truth["through"])
        m = hypopy_metrics(img, t_l, t_r, C.SEM_PIXEL_NM / 1000.0)
        rows.append({"q": q, "persistence_nm": lp, "seed": seed, "z0_nm": z0,
                     "phi_target": stats["phi target"], "phi_measured": stats["phi measured"],
                     "fibrils": stats["fibrils"], "contact_bridges": stats["contact bridges"],
                     "truth_through": float(truth["through"].mean()),
                     "truth_top_layer": float(truth["top_layer"].mean()),
                     "iou_lose": iou_l, "iou_restriktiv": iou_r,
                     "psf_sigma_px": app.psf_sigma_px, "gain": app.gain, "black": app.black, **m})
    for r in rows:
        r["time_point_s"] = time.perf_counter() - t0
    return rows


def score_table(df, ref):
    stats = []
    for (q, lp), g in df.groupby(["q", "persistence_nm"]):
        row = {"q": q, "persistence_nm": lp, "phi_SEM": g["phi_measured"].mean(), "n_images": len(g)}
        z2 = []
        for t in C.FIT_TARGETS:
            mu, sd = ref[t].mean(), ref[t].std(ddof=1)
            row[t] = g[t].mean()
            row[f"z_{t}"] = (g[t].mean() - mu) / sd
            z2.append(row[f"z_{t}"] ** 2)
        row["score_mean_z2"] = float(np.mean(z2))
        stats.append(row)
    return pd.DataFrame(stats).sort_values("score_mean_z2").reset_index(drop=True)


def main():
    warnings.filterwarnings("ignore")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ref, acfs, excl = load_reference()
    from hydrosim import sem  # noqa: F401  (compiles the numba kernel once before the pool)
    jobs = [(q, lp) for q in C.SWEEP_Q for lp in C.SWEEP_PERSISTENCE_NM]
    rows, t0 = [], time.perf_counter()
    with ProcessPoolExecutor(max_workers=N_WORKERS) as pool:
        futs = {pool.submit(run_point, q, lp, SEEDS): (q, lp) for q, lp in jobs}
        for k, f in enumerate(as_completed(futs), 1):
            res = f.result()
            rows += res
            r = res[0]
            print(f"[{k}/{len(jobs)}] q = {r['q']:>4}, Lp = {r['persistence_nm']:>5.0f} nm: "
                  f"phi = {r['phi_measured']:.3f}, pore fr. l/r = {np.mean([x['Porenanteil_lose'] for x in res]):.3f}/"
                  f"{np.mean([x['Porenanteil_restriktiv'] for x in res]):.3f}, IoU l/r = "
                  f"{np.mean([x['iou_lose'] for x in res]):.2f}/{np.mean([x['iou_restriktiv'] for x in res]):.2f}, "
                  f"{r['time_point_s']:.0f} s  (elapsed {time.perf_counter() - t0:.0f} s)", flush=True)
    df = pd.DataFrame(rows).sort_values(["q", "persistence_nm", "seed", "z0_nm"]).reset_index(drop=True)
    score = score_table(df, ref)
    with open(C.CACHE_DIR / "sem_sweep.pkl", "wb") as fh:
        pickle.dump({"images": df, "score": score, "seeds": SEEDS}, fh)
    df.to_csv(OUT_DIR / "sem_sweep_images.csv", index=False)
    score.to_csv(OUT_DIR / "sem_sweep_score.csv", index=False)
    excl.to_csv(OUT_DIR / "sem_fit_exclusions.csv", index=False)
    pd.set_option("display.width", 250)
    print(score[["q", "persistence_nm", "phi_SEM", "score_mean_z2"] + [f"z_{t}" for t in C.FIT_TARGETS]]
          .head(12).round(2).to_string())


if __name__ == "__main__":
    main()
