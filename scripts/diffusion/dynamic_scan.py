"""
Dynamic network scan (docs/task_dynamic_network.md, user 2026-10-13): Monte-Carlo jitter of the fibrils of the calibrated
cube (DYN_JITTER_NM) with dynamic bonds (open with DYN_P_OPEN per breaking move, every new contact binds), and the rigid
scaffold (jitter 0) as reference. Spheres of the SPT sizes (DYN_SPHERES) move by MC steps of DYN_SPHERE_STEP_NM;
D/D0 and the anomalous exponent from the time-averaged MSD pooled over DYN_SEEDS runs (hydrosim/dynamic.py).
Runs in parallel processes; each run cached as npz. Output OUTPUT_ROOT/<CUBE_STATE>/dynamic.
"""

# Workflow: Brownian dynamics, SPT and transport fits.
# Run from file: scripts/diffusion/dynamic_scan.py (no command-line arguments).
# Model parameters and result/cache locations remain in hydrosim.config.
from __future__ import annotations

import json
import pickle
import sys
import time
import warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from hydrosim import config as C  # noqa: E402

warnings.filterwarnings("ignore")
OUT = C.OUTPUT_ROOT / C.CUBE_STATE / "dynamic"
SEEDS = (1, 2, 3)          # PROPOSED, sphere placements / random streams per parameter set


def configs():
    cfg = [(0.0, 1.0)]                                   # rigid scaffold (p irrelevant)
    cfg += [(j, p) for j in C.DYN_JITTER_NM for p in C.DYN_P_OPEN]
    return cfg


def one(args):
    jitter, p_open, seed = args
    from hydrosim import dynamic as DY
    path = OUT / f"run_j{jitter:g}_p{p_open:g}_s{seed}.npz"
    if path.exists():
        return str(path)
    net = pickle.load(open(C.CACHE_DIR / f"cube_{C.CUBE_STATE}_network.pkl", "rb"))
    t0 = time.time()
    res = DY.run(net, jitter, p_open, C.DYN_SPHERES, C.DYN_SWEEPS, C.DYN_RECORD_EVERY, C.DYN_SEED + 100 * seed)
    np.savez_compressed(path, sphere_traj=res["sphere_traj"], sphere_R=res["sphere_R"], bonds=res["bonds"],
                        bead_msd=res["bead_msd"], stats=res["stats"], sweeps=res["sweeps"], sphere_step=res["sphere_step"],
                        n_beads=res["n_beads"], minutes=(time.time() - t0) / 60)
    return str(path)


def load(path):
    z = np.load(path)
    return {k: z[k] for k in z.files} | {"sphere_step": float(z["sphere_step"])}


def main():
    from hydrosim import dynamic as DY
    sys.stdout.reconfigure(encoding="utf-8")
    OUT.mkdir(parents=True, exist_ok=True)
    jobs = [(j, p, s) for j, p in configs() for s in SEEDS]
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=min(15, len(jobs))) as ex:
        for k, path in enumerate(ex.map(one, jobs), 1):
            print(f"  {k}/{len(jobs)} {Path(path).name} ({(time.time() - t0) / 60:.1f} min)", flush=True)
    rows = []
    for j, p in configs():
        runs = [load(OUT / f"run_j{j:g}_p{p:g}_s{s}.npz") for s in SEEDS]
        row = {"jitter_nm": j, "p_open": p, "bonds_start": float(np.mean([r["bonds"][0] for r in runs])),
               "bonds_end": float(np.mean([r["bonds"][-1] for r in runs])),
               "bead_msd_end_nm2": float(np.mean([r["bead_msd"][-1] for r in runs])),
               "bead_acceptance": float(np.mean([r["stats"][1] / max(r["stats"][0], 1) for r in runs])),
               "opened": float(np.mean([r["stats"][4] for r in runs])), "formed": float(np.mean([r["stats"][5] for r in runs]))}
        for d in C.DYN_SPHERES:
            a = DY.tamsd_analysis(runs, d)
            row[f"{d:g}"] = a
        rows.append(row)
        print(f"jitter {j:g} nm, p_open {p:g}: " + ", ".join(f"{d:g} nm D/D0 {row[f'{d:g}']['D_over_D0']:.3f} "
              f"(sd {row[f'{d:g}']['D_over_D0_sd_runs']:.3f}), n {row[f'{d:g}']['exponent']:.2f}" for d in C.DYN_SPHERES)
              + f"; bonds {row['bonds_start']:.0f} -> {row['bonds_end']:.0f}, bead MSD {row['bead_msd_end_nm2']:.1f} nm^2", flush=True)
    (OUT / "dynamic_scan.json").write_text(json.dumps({"rows": rows, "sweeps": C.DYN_SWEEPS, "seeds": SEEDS,
                                                       "spheres": {f"{k:g}": v for k, v in C.DYN_SPHERES.items()},
                                                       "sphere_step_nm": C.DYN_SPHERE_STEP_NM}, indent=1, default=float),
                                           encoding="utf-8")
    print("done", OUT, flush=True)


if __name__ == "__main__":
    main()
