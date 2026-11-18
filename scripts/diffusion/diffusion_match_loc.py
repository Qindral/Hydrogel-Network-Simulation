"""
Does the measured localisation error explain the measured anomalous exponent? For selected networks of the diffusion
match (diffusion_match.py), the tracks of 35 and 50 nm particles are simulated again (same network, same settings) and
evaluated without and with Gaussian localisation noise equal to the measured sigma_loc of each size (from the
intercept of the user's linear MSD fit, msd_20mg_result.pkl). Output OUTPUT_ROOT/diffusion_match/loc_error.json.
"""

# Workflow: Brownian dynamics, SPT and transport fits.
# Run from file: scripts/diffusion/diffusion_match_loc.py (no command-line arguments).
# Model parameters and result/cache locations remain in hydrosim.config.
from __future__ import annotations

import json
import pickle
import sys
import warnings
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from hydrosim import config as C  # noqa: E402
from hydrosim.transport_analysis import stats  # noqa: E402
from scripts.diffusion.diffusion_match import OUT, groups, water_runs  # noqa: E402
from hydrosim.transport_analysis import stats

sys.stdout.reconfigure(encoding="utf-8")
warnings.filterwarnings("ignore")
POINTS = ("phi0.030_Lc200", "phi0.040_Lc600", "phi0.050_Lc600", "phi0.025_Lc200", "phi0.028_Lc200")   # PROPOSED: scan + refinement


def main():
    from hydrosim import diffusion, field, spt
    sys.path.insert(0, str(C.HYDRO_ANALYSIS_ROOT))
    from hydro_analysis.core.io import get_dls_reference_maps
    maps = get_dls_reference_maps()
    meas = pickle.load(open(C.SPT_RESULT_FILE, "rb"))
    res = {}
    for name in POINTS:
        net = pickle.load(open(OUT / name / "network.pkl", "rb"))
        F = field.full_field(net, C.FIELD_H_NM).astype(np.float32)
        phi = net.stats["phi measured"]
        res[name] = {}
        for nom in (20.0, 50.0):
            d = float(maps["size_override_nm"][nom]); D0 = maps["dls_D_um2_per_s"][nom] * 1e6
            f_h = float(np.squeeze(diffusion.brinkman_factor(d, phi, 0.5 * C.CUBE_D_MEAN_NM)[0]))
            path = OUT / name / f"tracks_{int(nom)}nm.npz"
            if path.exists():
                disp = np.load(path)["disp"]
            else:
                disp, _ = spt.simulate_tracks(F, C.FIELD_H_NM, net.box, d, D0, f_h, C.SPT_FPS, C.SPT_SIM_FRAMES,
                                              C.SPT_SIM_PARTICLES, seed=int(nom) + 3)
                np.savez_compressed(path, disp=disp)
            loc = meas[nom]["fit_results_MSD"]["sigma_loc_nm"]
            w = water_runs(nom, d, D0)
            wg, wgl = groups(w), groups(w, loc)
            out = {"loc_nm": loc}
            for lab, sd in (("clean", 0.0), ("loc", loc)):
                g = groups(disp, sd)
                ww = wg if sd == 0 else wgl
                out[lab] = {"D_ratio": stats(g["D"])[0] / stats(ww["D"])[0], "n": stats(g["n"])[0], "n_sd": stats(g["n"])[1],
                            "D_um2_s": stats(g["D"])[0], "water_D_um2_s": stats(ww["D"])[0], "water_n": stats(ww["n"])[0]}
            m = meas[nom]["fit_results_MSD"]
            out["measured"] = {"D_um2_s": m["D_um2_per_s"], "n": m["exponent"]}
            res[name][str(nom)] = out
            print(f"{name} {d:.0f} nm: clean D/D0 {out['clean']['D_ratio']:.3f} n {out['clean']['n']:.2f} | with loc {loc:.0f} nm: "
                  f"D/D0 {out['loc']['D_ratio']:.3f} n {out['loc']['n']:.2f} (water n {out['loc']['water_n']:.2f}) | measured D "
                  f"{m['D_um2_per_s']:.2f} n {m['exponent']:.2f}", flush=True)
    (OUT / "loc_error.json").write_text(json.dumps(res, indent=1, default=float), encoding="utf-8")
    print("done", flush=True)


if __name__ == "__main__":
    main()
