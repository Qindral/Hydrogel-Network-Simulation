"""
End-to-end check with known truth (task docs/task_network_from_sem.md): generate a 3D network with the
measured 20 mg/mL statistics, render a synthetic SEM image with the renderer calibrated on image 013,
run the same reconstruction pipeline and compare (a) with the truth of the network, (b) with the
measured images. Runs from the file; output RECON_BATCH_OUT/../Synthetisch/<name>.
"""

# Workflow: Reconstruction diagnostics and synthetic validation.
# Run from file: scripts/validation/sem_synthetic_check.py (no command-line arguments).
# Model parameters and result/cache locations remain in hydrosim.config.
from __future__ import annotations

import json
import pickle
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from hydrosim import config as C  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")

from hydrosim.network import NetworkParams, build_network  # noqa: E402
from hydrosim.recon import pipeline, synthetic as SY  # noqa: E402
from hydrosim.recon.renderer import Noise  # noqa: E402

OUT = C.RECON_BATCH_OUT.parent / "Synthetisch"
REF = "20mg_50nm_500kx_013"                     # reference image: renderer, noise, pixel size, field of view
NET = {"phi": 0.08, "d_nm": C.RECON_FIBRIL_THICKNESS_NM, "d_sd_nm": 0.75, "Lp_nm": 54.0,
       "box_nm": (900.0, 600.0, 300.0), "seed": 1}   # PROPOSED, measured 20 mg/mL statistics (no swelling)


def main():
    name = f"phi{NET['phi']:.3f}_Lp{NET['Lp_nm']:.0f}_seed{NET['seed']}"
    out = OUT / name
    (out / "cache").mkdir(parents=True, exist_ok=True)
    ref_dir = C.RECON_BATCH_OUT / REF
    s = json.loads((ref_dir / "summary.json").read_text(encoding="utf-8"))
    refit = pickle.load(open(ref_dir / "cache" / "refit.pkl", "rb"))
    a, b = pickle.load(open(ref_dir / "cache" / "noise.pkl", "rb"))
    noise = Noise(a, b, floor=max(0.1 * (a + b * 10000.0), 1.0))
    px, shape = s["pixel_nm"], tuple(s["shape"])
    D_fit = C.RECON_FIT_DEPTH_NM
    c = s["scale_c"]
    D_vis = s["visible_depth_nm"]
    z_top = D_fit - D_vis / c
    pipeline.set_pixel_size(px)

    t0 = time.time()
    net_path = out / "cache" / "network.pkl"
    if net_path.exists():
        net = pickle.load(open(net_path, "rb"))
    else:
        p = NetworkParams(box=NET["box_nm"], phi_target=NET["phi"], persistence_nm=NET["Lp_nm"],
                          d_mean_nm=NET["d_nm"], d_sd_nm=NET["d_sd_nm"], seed=NET["seed"])
        net = build_network(p)
        pickle.dump(net, open(net_path, "wb"))
    print(f"network: {len(net.lines)} lines, {net.stats} ({time.time() - t0:.0f} s)", flush=True)

    fov = (shape[1] * px, shape[0] * px)
    pieces = SY.network_pieces(net, z0=NET["box_nm"][2] - 20.0, D_vis=D_vis, fov_nm=fov)
    rods, truth = SY.rods_from_pieces(pieces, shape, px)
    rng = np.random.default_rng(NET["seed"])
    eta = rng.choice(refit["eta"], size=len(rods))                # measured width variation of 013
    bg = float(np.median(refit["bg"]))
    img, mu = SY.render_image(rods, truth, shape, noise, refit["g"], c, z_top, bg, eta=eta, seed=NET["seed"])
    np.save(out / "synthetic.npy", img.astype(np.float32))
    pickle.dump({"truth": truth, "rods_vertices": [r.vertices_px for r in rods], "c": c, "z_top": z_top,
                 "D_vis": D_vis, "net": NET}, open(out / "truth.pkl", "wb"))
    print(f"synthetic image: {len(rods)} visible rod pieces, counts p1/p50/p99 {np.percentile(img, [1, 50, 99]).round(0)} "
          f"(reference {np.percentile(pipeline.load_image(C.RECON_BATCH_IN / (REF + '.tif'))[0], [1, 50, 99]).round(0)})", flush=True)
    meta = {"file": f"synthetic_{name}", "pixel_nm": px, "HV": 2000, "detector": "synthetic", "mode": "", "signal": "BSE",
            "contrast": None, "brightness": None, "dwell_s": None, "WD_m": None, "shape": list(shape)}
    summ = pipeline.run_array(img, meta, out, log=lambda m: print("  " + m, flush=True))
    print(json.dumps({k: summ[k] for k in ("n_rods", "S", "thickness_nm", "visible_depth_nm", "n_crossings",
                                            "Lp3d_nm", "Lp2d_nm", "depth_q10_q50_q90_nm")}, default=float, indent=1))


if __name__ == "__main__":
    main()
