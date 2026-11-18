"""
Refinement of the SEM fit (compute stage), after sem_parameter_fit.py showed that
(a) the loose category matches at q ~ 20 and the restrictive one at q ~ 30, and
(b) the shape targets (circularity, solidity of the restrictive pores) dominate the
    equal-weight score and push the optimum to the grid edge (q = 40).

Varied here, on the same simulated images per sweep point:
  q x Lp                  finer grid around the restrictive match
  top-layer depth         5.5 / 8 / 11 nm (truth mask of the loose category; PROPOSED value 11 nm)
  preprocessing           "none" (user, 2026-10-12) and, as a sensitivity check only,
                          "reference median": HyPoPy preprocessing with the median settings of
                          the 11 reference images, before thresholding (the measured thresholds
                          were set on preprocessed images)
Two scores: all 12 targets ("all"), and pore fraction + pore size only ("size").

Reads:  cache/reference.pkl; reference run summary (preprocessing settings)
Writes: cache/sem_refine.pkl, sem_fit/sem_refine_images.csv, sem_fit/sem_refine_score.csv
Used by: network_states.py (state "sem_fit"), figures.py
"""

# Workflow: Historical SEM densification experiments (kept reproducible).
# Run from file: scripts/historical_fits/sem_parameter_refine.py (no command-line arguments).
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
sys.path.insert(0, str(Path(__file__).resolve().parent))
from hydrosim import config as C  # noqa: E402
from scripts.historical_fits.sem_parameter_fit import load_reference  # noqa: E402

# ── Configuration ──
REFINE_Q = (24, 26, 28, 30, 32, 34, 36, 40)       # PROPOSED
REFINE_LP = (150.0, 500.0)                         # PROPOSED
TOP_DEPTHS_NM = (5.5, 8.0, 11.0)                   # PROPOSED (11 nm = SEM_VISIBLE_DEPTH / 3)
SEEDS = (11, 12)
N_WORKERS = 14
SIZE_TARGETS = C.FIT_TARGETS[:6]
OUT_DIR = C.OUTPUT_ROOT / "sem_fit"


def reference_preprocessing():
    t = pd.read_csv(C.REFERENCE_RUN / "Zusammenfassung_unthresholded.csv")
    ref, _, _ = load_reference()
    sel = t[t["Bild"].astype(str).str.replace("\\", "/", regex=False).str.split("/").str[-1].isin(ref["file"])]
    keys = ["rolling_ball_px", "blur_sigma_px", "sharpen_amount", "contrast_clip"]
    return {k: float(np.median(sel[k])) for k in keys}


def run_point(q, lp, prep):
    warnings.filterwarnings("ignore")
    os.environ["OMP_NUM_THREADS"] = "1"
    from hydrosim import sem
    from hydrosim.hypopy_bridge import batch_unthresholded, hypopy_metrics
    from hydrosim.network import NetworkParams, build_network
    from hydrosim.segmentation import calibrate_threshold
    import preprocessing   # HyPoPy module, on sys.path through hypopy_bridge
    ref, acfs, _ = load_reference()
    t0 = time.perf_counter()
    items = []
    for seed in SEEDS:
        net = build_network(NetworkParams(box=C.SEM_BOX_NM, phi_target=C.PHI_WET * q, persistence_nm=lp,
                                          seed=seed), verbose=False)
        for z0 in C.SEM_CUT_PLANES_NM:
            dm = sem.cast_depth(net, z0)
            items.append((seed, z0, net.stats, dm, sem.signal(dm)))
    app, _ = sem.calibrate_appearance([it[4] for it in items], ref, acfs)
    rng = np.random.default_rng([int(q * 1000), int(lp), 7])
    rows = []
    for seed, z0, stats, dm, sig in items:
        img, _ = sem.form_image(sig, app, rng)
        variants = {"none": img, "reference median": preprocessing.apply(img, **prep)}
        through = sem.truth_masks(dm)["through"]
        for pname, im in variants.items():
            t_r, iou_r, _, _ = calibrate_threshold(im, through)
            for td in TOP_DEPTHS_NM:
                top = sem.truth_masks(dm, top_depth=td)["top_layer"]
                t_l, iou_l, _, _ = calibrate_threshold(im, top)
                m = hypopy_metrics(im, t_l, t_r, C.SEM_PIXEL_NM / 1000.0)
                rows.append({"q": q, "persistence_nm": lp, "seed": seed, "z0_nm": z0, "preprocessing": pname,
                             "top_depth_nm": td, "phi_measured": stats["phi measured"],
                             "psf_sigma_px": app.psf_sigma_px, "truth_through": float(through.mean()),
                             "truth_top_layer": float(top.mean()), "iou_lose": iou_l, "iou_restriktiv": iou_r, **m})
    for r in rows:
        r["time_point_s"] = time.perf_counter() - t0
    return rows


def scores(df, ref):
    out = []
    for key, g in df.groupby(["q", "persistence_nm", "preprocessing", "top_depth_nm"]):
        row = dict(zip(["q", "persistence_nm", "preprocessing", "top_depth_nm"], key))
        row["phi_SEM"] = g["phi_measured"].mean()
        for t in C.FIT_TARGETS:
            row[t] = g[t].mean()
            row[f"z_{t}"] = (g[t].mean() - ref[t].mean()) / ref[t].std(ddof=1)
        row["score_all"] = float(np.mean([row[f"z_{t}"] ** 2 for t in C.FIT_TARGETS]))
        row["score_size"] = float(np.mean([row[f"z_{t}"] ** 2 for t in SIZE_TARGETS]))
        out.append(row)
    return pd.DataFrame(out)


def main():
    warnings.filterwarnings("ignore")
    ref, _, _ = load_reference()
    prep = reference_preprocessing()
    print("reference median preprocessing:", prep, flush=True)
    from hydrosim import sem  # noqa: F401
    jobs = [(q, lp) for q in REFINE_Q for lp in REFINE_LP]
    rows, t0 = [], time.perf_counter()
    with ProcessPoolExecutor(max_workers=N_WORKERS) as pool:
        futs = [pool.submit(run_point, q, lp, prep) for q, lp in jobs]
        for k, f in enumerate(as_completed(futs), 1):
            res = f.result()
            rows += res
            print(f"[{k}/{len(jobs)}] q = {res[0]['q']}, Lp = {res[0]['persistence_nm']:.0f}: "
                  f"{res[0]['time_point_s']:.0f} s (elapsed {time.perf_counter() - t0:.0f} s)", flush=True)
    df = pd.DataFrame(rows)
    sc = scores(df, ref)
    with open(C.CACHE_DIR / "sem_refine.pkl", "wb") as fh:
        pickle.dump({"images": df, "score": sc, "preprocessing": prep, "seeds": SEEDS}, fh)
    df.to_csv(OUT_DIR / "sem_refine_images.csv", index=False)
    sc.to_csv(OUT_DIR / "sem_refine_score.csv", index=False)
    pd.set_option("display.width", 250)
    for s in ("score_all", "score_size"):
        for pname in ("none", "reference median"):
            print(f"\n== best by {s}, preprocessing {pname}")
            print(sc[sc["preprocessing"] == pname].sort_values(s).head(5)
                  [["q", "persistence_nm", "top_depth_nm", "phi_SEM", "score_all", "score_size"]
                   + [f"z_{t}" for t in C.FIT_TARGETS]].round(2).to_string())


if __name__ == "__main__":
    main()
