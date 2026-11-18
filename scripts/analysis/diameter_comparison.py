"""
Fibril diameter comparison (user, 2026-11-10): the running fibril diameter 10 nm against 3, 7 and 14 nm, only for the mean pore size
(HyPoPy d_EDM on the geometric cross-sections, not local thickness) and xi of the Amsden fit of the simulation.

Every diameter is one cube of cube_particles.run. DIAM_CMP_MODE "same skeleton" (user, 2026-11-11): the network of chapter_d10
(SIM_CUBE_* parameters, d 10 nm, phi 4.29 %) is kept line by line and only every radius is scaled by d / 10 nm, so phi ~ d^2
(the volume fraction is measured again by Monte Carlo). Mode "same phi" (first run, 2026-11-10): a new network per d at phi
DIAM_CMP_PHI. Diameter sd DIAM_CMP_SD_REL x d, same particle list. d = 10 nm is the cube chapter_d10 in both modes (cached).
Output: OUTPUT_ROOT/cube_particles/chapter_skel_d<d> or chapter_d<d> (cube + particles, see cube_particles.py) and
OUTPUT_ROOT/diameter_comparison/diameter_comparison.json: per diameter phi, fibril length density, HyPoPy d_EDM (mean +- SD over the
cross-sections), xi of the Amsden fit of the long-time D/D0 and of the SPT-like K/D0, each with r_f = d / 2 (the user's _fit_xi) and
with the r_f of the user's script (fit_amsden). Figure: scripts/2_parameters_visualisation/figures_diameter_comparison.py.
"""

# Workflow: Cached reconstruction statistics and parameter comparisons.
# Run from file: scripts/analysis/diameter_comparison.py (no command-line arguments).
# Model parameters and result/cache locations remain in hydrosim.config.
from __future__ import annotations

import json
import pickle
import sys
from dataclasses import replace
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "diffusion"))  # script dependency
sys.path.insert(0, str(Path(__file__).resolve().parent))
from hydrosim import config as C  # noqa: E402
from scripts.diffusion import cube_particles as CP  # noqa: E402
import numpy as np  # noqa: E402
from hydrosim.network import Network  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
OUT = C.OUTPUT_ROOT / "diameter_comparison"


D_REF = 10.0                                   # diameter of the skeleton network chapter_d10


def cfg_for(d):
    cfg = CP.default_cfg()
    skel = C.DIAM_CMP_MODE == "same skeleton" and d != D_REF
    cfg.update({"name": f"chapter_skel_d{d:g}" if skel else f"chapter_d{d:g}", "d_nm": float(d), "d_sd_nm": round(C.DIAM_CMP_SD_REL * d, 6),
                "phi_target": None if skel else C.DIAM_CMP_PHI})
    if skel:
        cfg["source"] = {"skeleton_of": f"chapter_d{D_REF:g}", "radius_scale": d / D_REF}
    return cfg


def skeleton_network(d):
    """The network of chapter_d10 with every radius scaled by d / 10 nm (centre lines unchanged)."""
    ref = cfg_for(D_REF)
    path = C.OUTPUT_ROOT / "cube_particles" / ref["name"] / "network.pkl"
    if not path.exists():
        CP.run(ref, path.parent)
    net = pickle.load(open(path, "rb"))
    k = d / D_REF
    p = replace(net.params, d_mean_nm=d, d_sd_nm=round(C.DIAM_CMP_SD_REL * d, 6), phi_target=None)
    stats = {kk: v for kk, v in net.stats.items() if kk not in ("phi measured", "phi SE (Monte Carlo)")}
    stats["skeleton"] = {"of": ref["name"], "radius_scale": k}
    return Network(p, [np.array(l_, float) for l_ in net.lines], np.asarray(net.radii, float) * k, list(net.kinds), stats)


def row_of(d, s):
    def xi(key):
        f = s.get(key)
        return None if not f else {"xi_nm": f["xi_nm"], "xi_err_nm": f["xi_err_nm"], "r_f_nm": f["r_f_nm"], "diameters_nm": f["diameters_nm"]}
    return {"d_nm": d, "phi": s["cube"]["phi"], "mesh_nm": s["cube"]["mesh_nm"], "fibrils": s["cube"]["fibrils"],
            "hypopy_edm_nm": s["cube"]["hypopy_edm_nm"], "hypopy_lt_nm_not_used": s["cube"]["hypopy_lt_nm"],
            "xi_spt_rf_d": xi("amsden_spt_rf_d"), "xi_long_time_rf_d": xi("amsden_long_time_rf_d"),
            "xi_spt_rf_user": xi("amsden_spt"), "xi_long_time_rf_user": xi("amsden_long_time"),
            "particles": s["particles"]}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    for d in C.DIAM_CMP_D_NM:
        t0 = time.time()
        cfg = cfg_for(d)
        print(f"=== d = {d:g} nm ({cfg['name']}) ===", flush=True)
        net = skeleton_network(d) if cfg.get("source") else None
        s = CP.run(cfg, C.OUTPUT_ROOT / "cube_particles" / cfg["name"], net)
        rows.append(row_of(d, s))
        print(f"  d {d:g} nm: HyPoPy d_EDM {rows[-1]['hypopy_edm_nm'][0]:.1f} ± {rows[-1]['hypopy_edm_nm'][1]:.1f} nm, "
              f"xi (SPT, r_f d/2) {rows[-1]['xi_spt_rf_d']['xi_nm'] if rows[-1]['xi_spt_rf_d'] else float('nan'):.1f} nm "
              f"({(time.time() - t0) / 60:.1f} min)", flush=True)
        rows.sort(key=lambda r: r["d_nm"])
        (OUT / "diameter_comparison.json").write_text(json.dumps({"mode": C.DIAM_CMP_MODE, "phi_target": C.DIAM_CMP_PHI, "pore": C.DIAM_CMP_PORE, "rows": rows,
                                                                  "measured": s["measured"]}, indent=1, default=float), encoding="utf-8")
    print("done", OUT, flush=True)


if __name__ == "__main__":
    main()
