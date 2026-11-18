"""
Diffusion through the expanded gel (user, 2026-11-10, docs/task_data_chapter_expansion.md: "dem Aufblähen wie die Partikel durch das
Gel diffundieren"). Reads the expanded SEM cubes of expansion_network.py (OUTPUT_ROOT/expansion/cube_networks/<variant>_lam<lambda>.pkl,
variants EXPAND_CUBE_VARIANTS, one per phi of EXPAND_CUBE_PHI; lambda = 1 only once) and runs every one through cube_particles.run: 3D pores, HyPoPy d_EDM
on the cross-sections, long-time BD and SPT-like tracks of SIM_CUBE_PARTICLES (user's pipeline), Amsden fit (r_f = d / 2 = 4.5 nm and
the user's r_f).
The distance field needs a box edge that is a whole number of grid steps: every network is scaled by kappa = round(lambda L) / (lambda L)
(|kappa - 1| <= 0.002, stored as 'grid_kappa'); its volume fraction is measured again (Monte Carlo) by cube_particles.
Output OUTPUT_ROOT/expansion/diffusion/<name>/ (cube_particles layout) and expansion/diffusion/expansion_diffusion.json.
Figure: 2_parameters_visualisation/figures_data_chapter.py (expansion_diffusion.pdf).
"""

# Workflow: Network expansion and downstream diffusion workflows.
# Run from file: scripts/expansion/expansion_diffusion.py (no command-line arguments).
# Model parameters and result/cache locations remain in hydrosim.config.
from __future__ import annotations

import os
import json
import pickle
import re
import sys
import time
from dataclasses import replace
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "diffusion"))  # script dependency
sys.path.insert(0, str(Path(__file__).resolve().parent))
from hydrosim import config as C  # noqa: E402
from hydrosim.network import Network  # noqa: E402
from scripts.diffusion import cube_particles as CP  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
SRC = C.OUTPUT_ROOT / "expansion" / "cube_networks"
OUT = C.OUTPUT_ROOT / "expansion" / "diffusion"


def on_grid(net, h=C.FIELD_H_NM):
    """Scale a periodic network so that every box edge is a whole number of grid steps (one factor per axis; equal for a cube).
    Returns the network and kappa (a number for a cube, else the three factors)."""
    box = np.asarray(net.box, float)
    kv = np.round(box / h) * h / box
    lines = [np.asarray(l_, float) * kv for l_ in net.lines]
    p = replace(net.params, box=tuple(float(round(v / h) * h) for v in box))
    stats = {k: v for k, v in net.stats.items() if k not in ("phi measured", "phi SE (Monte Carlo)")}
    kappa = float(kv[0]) if np.allclose(kv, kv[0]) else [float(k) for k in kv]
    return Network(p, lines, net.radii, net.kinds, stats), kappa


def xi_summary(s, key):
    q = s.get(key)
    return None if not q else {"xi_nm": q["xi_nm"], "xi_err_nm": q["xi_err_nm"], "r_f_nm": q["r_f_nm"], "diameters_nm": q["diameters_nm"]}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    jobs = []
    for v in C.EXPAND_CUBE_VARIANTS:
        tag = v.replace(" ", "_")
        for f in SRC.glob(f"{tag}_lam*.pkl"):
            lam = float(re.search(r"lam([\d.]+)\.pkl", f.name).group(1))
            if lam < 1.0 + 1e-3 and v != C.EXPAND_CUBE_VARIANTS[0]:
                continue                                       # lambda = 1: the same network in every variant
            jobs.append((lam, v, f))
    if not jobs:
        raise FileNotFoundError(f"no expanded networks in {SRC}; run expansion_network.py (or its assemble_cube) first")
    jobs.sort(key=lambda j: (-j[0], C.EXPAND_CUBE_VARIANTS.index(j[1])))   # the 20 mg/mL state first
    path = OUT / "expansion_diffusion.json"
    rows = json.loads(path.read_text(encoding="utf-8"))["rows"] if path.exists() else []
    done = {r["name"] for r in rows}
    for lam, v, f in jobs:
        t0 = time.time()
        tag = v.replace(" ", "_")
        name = f"{C.EXPAND_CUBE_STATE}_{tag}_lam{lam:.4f}"
        net, kappa = on_grid(pickle.load(open(f, "rb")))
        L = float(net.box[0])
        cfg = CP.default_cfg()
        cfg.update({"name": name, "d_nm": C.CUBE_D_MEAN_NM, "d_sd_nm": C.CUBE_D_SD_NM, "phi_target": None,
                    "persistence_nm": C.CUBE_PERSISTENCE_NM, "contour_nm": C.CUBE_CONTOUR_NM, "adhesion_gap_nm": C.CUBE_ADHESION_GAP_NM,
                    "L_nm": L, "seed": C.CUBE_SEED, "source": {"expanded_from": C.EXPAND_CUBE_STATE, "variant": v, "lambda": lam,
                                                                 "grid_kappa": kappa}})
        print(f"=== {name}: box {L:g} nm (kappa {kappa:.5f}) ===", flush=True)
        s = CP.run(cfg, OUT / name, net)

        row = {"name": name, "variant": v, "lambda": lam, "grid_kappa": kappa, "L_nm": L, "phi": s["cube"]["phi"], "mesh_nm": s["cube"]["mesh_nm"],
               "hypopy_edm_nm": s["cube"]["hypopy_edm_nm"], "cavity_lt_mean_nm": s["cube"]["cavity_lt_mean_nm"],
               "xi_spt_rf_d": xi_summary(s, "amsden_spt_rf_d"), "xi_long_time_rf_d": xi_summary(s, "amsden_long_time_rf_d"),
               "xi_spt_rf_user": xi_summary(s, "amsden_spt"), "xi_long_time_rf_user": xi_summary(s, "amsden_long_time"), "particles": s["particles"],
               "minutes": (time.time() - t0) / 60}
        rows = [r for r in rows if r["name"] != name] + [row]
        rows.sort(key=lambda r: (C.EXPAND_CUBE_VARIANTS.index(r["variant"]) if r["variant"] in C.EXPAND_CUBE_VARIANTS else 9, r["lambda"]))
        path.write_text(json.dumps({"variants": list(C.EXPAND_CUBE_VARIANTS), "state": C.EXPAND_CUBE_STATE,
                                    "phi_target_20mg": C.EXPAND_PHI_TARGET, "rows": rows, "measured": s["measured"]},
                                   indent=1, default=float), encoding="utf-8")
    print("done", OUT, flush=True)


SRC_Z = C.OUTPUT_ROOT / "expansion" / "z" / "cube_networks"
OUT_Z = C.OUTPUT_ROOT / "expansion" / "z" / "diffusion"


def run_z():
    OUT_Z.mkdir(parents=True, exist_ok=True)
    jobs = sorted(((float(re.search(r"lam([\d.]+)\.pkl", f.name).group(1)), f) for f in SRC_Z.glob("z_lam*.pkl")), reverse=True)
    if not jobs:
        raise FileNotFoundError(f"no z-expanded networks in {SRC_Z}; run expansion_z.py first")
    path = OUT_Z / "expansion_z_diffusion.json"
    rows = json.loads(path.read_text(encoding="utf-8"))["rows"] if path.exists() else []
    for lz, f in jobs:
        t0 = time.time()
        name = f"{C.EXPAND_CUBE_STATE}_z_lam{lz:.4f}"
        net, kappa = on_grid(pickle.load(open(f, "rb")))
        Lv = tuple(float(v) for v in net.box)
        cfg = CP.default_cfg()
        cfg.update({"name": name, "d_nm": C.CUBE_D_MEAN_NM, "d_sd_nm": C.CUBE_D_SD_NM, "phi_target": None,
                    "persistence_nm": C.CUBE_PERSISTENCE_NM, "contour_nm": C.CUBE_CONTOUR_NM, "adhesion_gap_nm": C.CUBE_ADHESION_GAP_NM,
                    "L_nm": list(Lv), "seed": C.CUBE_SEED, "source": {"expanded_from": C.EXPAND_CUBE_STATE, "variant": "z only", "lambda_z": lz,
                                                              "grid_kappa": kappa}})
        print(f"=== {name}: box {Lv} nm (kappa {kappa}) ===", flush=True)
        s = CP.run(cfg, OUT_Z / name, net)

        row = {"name": name, "variant": "z only", "lambda_z": lz, "grid_kappa": kappa, "box_nm": Lv, "phi": s["cube"]["phi"],
               "mesh_nm": s["cube"]["mesh_nm"], "hypopy_edm_nm": s["cube"]["hypopy_edm_nm"], "cavity_lt_mean_nm": s["cube"]["cavity_lt_mean_nm"],
               "xi_spt_rf_d": xi_summary(s, "amsden_spt_rf_d"), "xi_long_time_rf_d": xi_summary(s, "amsden_long_time_rf_d"),
               "xi_spt_rf_user": xi_summary(s, "amsden_spt"), "xi_long_time_rf_user": xi_summary(s, "amsden_long_time"), "particles": s["particles"],
               "minutes": (time.time() - t0) / 60}
        rows = sorted([r for r in rows if r["name"] != name] + [row], key=lambda r: r["lambda_z"])
        path.write_text(json.dumps({"state": C.EXPAND_CUBE_STATE, "phi_target_20mg": C.EXPAND_Z_PHI_TARGET, "rows": rows,
                                    "measured": s["measured"]}, indent=1, default=float), encoding="utf-8")
    print("done", OUT_Z, flush=True)

if __name__ == "__main__":
    {"isotropic": main, "z": run_z}[os.environ.get("HYDROSIM_EXPANSION_WORKFLOW", "isotropic")]()
