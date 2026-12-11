"""
Convergence check of the iterative fibre reconstruction: the last iteration of the variant FIBRE_READING (user,
2026-10-15) is fitted further in FIBRE_CONV_BLOCKS (blocks x L-BFGS iterations, the same objective and fibres); after
every block F and the fixed residual measure (residual_stats on the whole image) are recorded. Small changes = the
residuals per iteration of sem_fibres_iterative.py are not limited by the iteration budget of the fits.
Start: fibres.pkl and checkpoint.pkl of that iteration (renderers, backgrounds, q). Output FIBRE_OUT/<pair>/<variant>/
convergence.json. Runs from the file.
"""

# Workflow: SEM reconstruction and renderer calibration.
# Run from file: scripts/printing/sem_fibres_convergence.py (no command-line arguments).
# Model parameters and result/cache locations remain in hydrosim.config.
from __future__ import annotations

import json
import pickle
import sys
import time
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from hydrosim import config as C  # noqa: E402
from scripts.printing.sem_fibres_iterative import load_pair, log  # noqa: E402
import hydrosim.recon.backend_full as B


def main():
    from hydrosim.recon import data, renderer_sparse as SP
    from hydrosim.printing import fibres_iter as FI
    ctx = load_pair()
    out = ctx.root / C.FIBRE_READING
    ck = pickle.load(open(out / "checkpoint.pkl", "rb"))
    it = ck["iteration"]
    fib = pickle.load(open(out / "fibres.pkl", "rb"))[it]
    state = {k: (torch.as_tensor(v, dtype=B.DT, device=B.DEVICE) if isinstance(v, np.ndarray) else v) for k, v in ck["state"].items()}
    rods, knots = [], []
    for k, f in enumerate(fib):                     # the fibres exactly as fitted: same centre line and knot count
        r = data.build_rod(0, k, np.asarray(f["xy_px"]), ctx.img_b.shape, ctx.px, window_nm=C.RECON_FULL_ENTRY_NM, n_knots=f["n_knots"])
        z = np.asarray(f["z_fit"])
        z = np.interp(np.linspace(0, 1, len(r.basis_line)), np.linspace(0, 1, len(z)), z)
        kn, *_ = np.linalg.lstsq(r.basis_line, z, rcond=None)
        rods.append(r)
        knots.append(kn)
    fit = FI.make_fit(ctx.img_b, ctx.img_s, ctx.noise_b, ctx.noise_s, rods, knots, state, np.array([f["eta"] for f in fib]))
    n_blocks, n_iter = C.FIBRE_CONV_BLOCKS

    def measure(block, seconds):
        F_, _, _, sb, ss = fit.evaluate()
        fb, _ = FI.residual_stats(ctx.img_b, sb.cpu().numpy(), ctx.noise_b, ctx.masks)
        fs, _ = FI.residual_stats(ctx.img_s, ss.cpu().numpy(), ctx.noise_s, ctx.masks)
        log(f"block {block}: F {F_:.0f}, chi2/px {fb['image']['chi2_px']:.3f}/{fs['image']['chi2_px']:.3f}, "
            f"NCC {fb['image']['ncc']:.4f}/{fs['image']['ncc']:.4f}")
        return {"block": block, "lbfgs_iterations": block * n_iter, "F": F_, "fixed_bse": fb, "fixed_se": fs, "seconds": seconds}

    t0 = time.time()
    rec = [measure(0, 0.0)]
    for blk in range(1, n_blocks + 1):
        fit.optimise(max_iter=n_iter, log=log)
        rec.append(measure(blk, time.time() - t0))
        (out / "convergence.json").write_text(json.dumps({"variant": C.FIBRE_READING, "iteration": it, "n_fibres": len(rods),
                                                          "blocks": rec}, indent=1, default=float), encoding="utf-8")
    log("done " + str(out / "convergence.json"))


if __name__ == "__main__":
    main()
