"""
Iterative fibre reconstruction of one SEM image pair with the joint BSE + SE fit (user, 2026-10-15): FIBRE_ITERATIONS
iterations, as few fibres as possible, fibre length FIBRE_MIN_NM..FIBRE_MAX_NM (hydrosim/printing/fibres_iter.py).
Starts from the joint reconstruction (sem_joint_bse_se.py). Iteration 0 = the joint fit of the segments.
Two readings of the length rule (FIBRE_VARIANTS): 'literal' (pieces < FIBRE_MIN_NM are not drawn, they wait in the
reservoir for a later link) and 'tails' (such a piece is the visible part of a fibre of at least FIBRE_MIN_NM whose
prolongation may lie below the visible limit or outside the image).
Residuals per iteration: objective chi2 per profile bin (its bins depend on the fibres) and the fixed yardstick
(residual_stats on the band around all segments of iteration 0 and on the whole image).
Output FIBRE_OUT/<pair>/<variant>: iterations.json, fibres.pkl (per iteration), maps_<it>.npz (residual maps).
Runs from the file.
"""

# Workflow: SEM reconstruction and renderer calibration.
# Run from file: scripts/printing/sem_fibres_iterative.py (no command-line arguments).
# Model parameters and result/cache locations remain in hydrosim.config.
from __future__ import annotations

import json
import pickle
import sys
import time
import warnings
from pathlib import Path

import numpy as np
import tifffile
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from hydrosim import config as C  # noqa: E402
from scripts.printing.sem_joint_bse_se import find_raw  # noqa: E402
import hydrosim.recon.backend_full as B
import hydrosim.recon.initial_guess_full as IGF

sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
warnings.filterwarnings("ignore")
PAIR = ("20mg_50nm_500kx_013", "20mg_50nm_500kx_014")
RESUME = True       # continue a variant after its last finished iteration (checkpoint.pkl, or rebuilt from fibres.pkl)


def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


class Ctx:
    """Images, noise models and the fixed yardstick of the pair."""


def record(ctx, fit, rods, it, label, out, extra):
    from hydrosim.recon import model as M
    from hydrosim.printing import fibres_iter as FI
    m = FI.metrics(fit, rods, ctx.px)
    _, _, _, sb, ss = fit.evaluate()
    sb, ss = sb.cpu().numpy(), ss.cpu().numpy()
    fb, rb = FI.residual_stats(ctx.img_b, sb, ctx.noise_b, ctx.masks)
    fs, rs = FI.residual_stats(ctx.img_s, ss, ctx.noise_s, ctx.masks)
    np.savez_compressed(out / f"maps_{it}.npz", res_b=rb.astype(np.float16), res_s=rs.astype(np.float16),
                        sim_b=sb.astype(np.float32), sim_s=ss.astype(np.float32))
    kn = fit.knots.cpu().numpy()
    eta = fit.eta.cpu().numpy()
    D_fit = M.scale(C.RECON_FULL_LAW)
    fibres = []
    for i, r in enumerate(rods):
        z = r.basis_line @ kn[i, :r.n_knots]
        fibres.append({"xy_px": r.line_px.tolist(), "z_fit": z.tolist(), "length_nm": r.length_nm, "n_knots": r.n_knots,
                       "eta": float(eta[i]), "visible_nm": float(r.length_nm * np.mean(z < D_fit)),
                       "assumed_nm": float(getattr(r, "assumed_nm", r.length_nm))})
    vis = np.array([f["visible_nm"] for f in fibres])
    h = dict(m, iteration=it, label=label, fixed_bse=fb, fixed_se=fs, visible_total_um=float(vis.sum() / 1000),
             n_fully_hidden=int((vis == 0).sum()), **extra)
    log(f"iteration {it}: {m['n_fibres']} fibres; objective chi2/bin {m['chi2_bin_bse']:.2f}/{m['chi2_bin_se']:.2f}; fixed band "
        f"chi2/px {fb['band']['chi2_px']:.2f}/{fs['band']['chi2_px']:.2f}, NCC {fb['band']['ncc']:.3f}/{fs['band']['ncc']:.3f}; "
        f"whole image chi2/px {fb['image']['chi2_px']:.2f}/{fs['image']['chi2_px']:.2f}")
    return h, fibres


def resume(out, FI, img_b, img_s, noise_b, noise_s, px, state0):
    """State after the last finished iteration of a variant, or None (start from iteration 0). From checkpoint.pkl if
    present; otherwise (runs before checkpoints existed) rebuilt from fibres.pkl: units from the saved fibres, renderers
    and backgrounds re-fitted with the depths fixed (the reservoir of that iteration is not saved there and is empty)."""
    from hydrosim.recon import renderer_sparse as SP
    p = out / "iterations.json"
    if not p.exists():
        return None
    hist = json.loads(p.read_text(encoding="utf-8"))["history"]
    fibres_per_it = {int(k): v for k, v in pickle.load(open(out / "fibres.pkl", "rb")).items()}
    done = len(hist) - 1
    if done < 1:
        return None
    if done >= C.FIBRE_ITERATIONS:
        return hist, fibres_per_it, None, [], []
    cp = out / "checkpoint.pkl"
    if cp.exists():
        ck = pickle.load(open(cp, "rb"))
        if ck["iteration"] == done:
            st = {k: (torch.as_tensor(v, dtype=B.DT, device=B.DEVICE) if isinstance(v, np.ndarray) else v) for k, v in ck["state"].items()}
            return hist, fibres_per_it, st, ck["units"], ck["reservoir"]
    units = []
    for f in fibres_per_it[done]:
        xy, z = np.asarray(f["xy_px"]), np.asarray(f["z_fit"])
        units.append({"xy_px": xy[np.linspace(0, len(xy) - 1, len(z)).astype(int)], "z": z})
    rods, k0 = FI.build_fibre_rods(units, img_b.shape, px)
    fit = FI.make_fit(img_b, img_s, noise_b, noise_s, rods, k0, state0, np.array([f["eta"] for f in fibres_per_it[done]]))
    fit.opt_mask = torch.zeros_like(fit.opt_mask)
    fit.fit_eta = False
    log(f"no checkpoint after iteration {done}: renderers and backgrounds re-fitted with the saved depths")
    fit.optimise(max_iter=C.FIBRE_FIT_ITER // 2, log=log)
    st = {"gu_b": fit.gu_b, "gu_s": fit.gu_s, "bg_b": fit.bg_b, "bg_s": fit.bg_s, "q": fit.q}
    del fit
    torch.cuda.empty_cache()
    return hist, fibres_per_it, st, units, []


def load_pair():
    """Images, noise models, segments of the batch, fixed yardstick and start state of the pair (used by main and by
    sem_fibres_convergence.py)."""
    from hydrosim.reference import noise_model
    from hydrosim.recon import data, model as M, pipeline, renderer_sparse as SP
    from hydrosim.printing import fibres_iter as FI
    from hydrosim.recon.renderer import Noise
    bse, se = PAIR
    root = C.FIBRE_OUT / f"{bse}__{se}"
    root.mkdir(parents=True, exist_ok=True)
    jdir = C.RECON_JOINT_OUT / f"{bse}__{se}"
    jsum = json.loads((jdir / "joint_summary.json").read_text(encoding="utf-8"))
    jres = pickle.load(open(jdir / "joint_result.pkl", "rb"))
    ctx = Ctx()
    ctx.img_b, meta = pipeline.load_image(C.RECON_BATCH_IN / f"{bse}.tif")
    ctx.img_s = tifffile.imread(find_raw(se)).astype(float)[:ctx.img_b.shape[0], :ctx.img_b.shape[1]]
    img_b, img_s = ctx.img_b, ctx.img_s
    ctx.px = px = meta["pixel_nm"]
    pipeline.set_pixel_size(px)
    law = C.RECON_FULL_LAW
    D_fit = M.scale(law)
    bdir = C.RECON_BATCH_OUT / bse / "cache"
    a, b = pickle.load(open(bdir / "noise.pkl", "rb"))
    ctx.noise_b = noise_b = Noise(a, b, floor=max(0.1 * (a + b * float(np.median(img_b))), 1.0))
    a2, b2 = noise_model(img_s)
    ctx.noise_s = noise_s = Noise(a2, b2, floor=max(0.1 * (a2 + b2 * float(np.median(img_s))), 1.0))
    cl = pickle.load(open(bdir / "centrelines.pkl", "rb"))
    keep = pickle.load(open(bdir / "calibration.pkl", "rb"))["keep"]
    rods = [data.build_rod(0, k, v, img_b.shape, C.RECON_PIXEL_NM, window_nm=C.RECON_FULL_ENTRY_NM) for k, v in enumerate(cl)]
    seg = [r for r, k in zip(rods, keep) if k]
    band = FI.fixed_mask(seg, img_b.shape)
    whole = np.zeros(img_b.shape, bool)
    bm = int(np.ceil(3 * C.RECON_SMOOTH_PX))
    whole[bm:-bm, bm:-bm] = True
    ctx.masks = {"band": band, "image": whole}
    log(f"fixed yardstick: band {band.sum()} px ({100 * band.mean():.1f} % of the image), whole image {whole.sum()} px")
    gu_b = M.unconstrained(law, jsum["renderer_bse"], B.DEVICE)
    gu_s = M.unconstrained(law, jsum["renderer_se"], B.DEVICE)
    si_b0, si_s0 = SP.SparseImage(img_b, seg, noise_b), SP.SparseImage(img_s, seg, noise_s)
    _, bg_b = IGF.start_values(si_b0, law, jsum["renderer_bse"])
    _, bg_s = IGF.start_values(si_s0, law, jsum["renderer_se"])
    del si_b0, si_s0
    state0 = {"gu_b": gu_b, "gu_s": gu_s, "bg_b": bg_b, "bg_s": bg_s, "q": jsum["q_se_over_bse"]}
    meta_out = {"pair": PAIR, "pixel_nm": px, "scale_c": jsum["scale_joint"]["c"], "D_vis_nm": jsum["scale_joint"]["D_vis_nm"],
                "D_fit": D_fit, "mask_px": {k: int(v.sum()) for k, v in ctx.masks.items()}}
    for k, v in dict(root=root, jsum=jsum, jres=jres, seg=seg, state0=state0, meta_out=meta_out, D_fit=D_fit).items():
        setattr(ctx, k, v)
    return ctx


def main():
    from hydrosim.printing import fibres_iter as FI
    ctx = load_pair()
    img_b, img_s, noise_b, noise_s, px = ctx.img_b, ctx.img_s, ctx.noise_b, ctx.noise_s, ctx.px
    root, jres, seg, state0, meta_out, D_fit = ctx.root, ctx.jres, ctx.seg, ctx.state0, ctx.meta_out, ctx.D_fit
    kj = jres["knots_joint"]
    seg_start = None

    def segments_start():
        """Iteration 0: the joint segments (renderers and backgrounds re-fitted with depths fixed), shared by both variants."""
        f0 = FI.make_fit(img_b, img_s, noise_b, noise_s, seg, [kj[k, :r.n_knots] for k, r in enumerate(seg)], state0, jres["eta_joint"])
        f0.opt_mask = torch.zeros_like(f0.opt_mask)
        f0.fit_eta = False
        f0.optimise(max_iter=C.FIBRE_FIT_ITER // 2, log=log)
        h0, fib0 = record(ctx, f0, seg, 0, "Segmente (gemeinsame Anpassung)", root, {"reservoir": 0})
        st = {"gu_b": f0.gu_b, "gu_s": f0.gu_s, "bg_b": f0.bg_b, "bg_s": f0.bg_s, "q": f0.q}
        del f0
        torch.cuda.empty_cache()
        return h0, fib0, st, FI.fibre_units(seg, kj)

    for variant in C.FIBRE_VARIANTS:
        out = root / variant
        out.mkdir(exist_ok=True)
        log(f"=== variant {variant} ===")
        resumed = resume(out, FI, img_b, img_s, noise_b, noise_s, px, state0) if RESUME else None
        if resumed is not None:
            hist, fibres_per_it, state, units, reservoir = resumed
            log(f"resumed after iteration {len(hist) - 1}: {len(units)} units, {len(reservoir)} in the reservoir")
        else:
            if seg_start is None:
                seg_start = segments_start()
            h0, fib0, state, units = seg_start
            hist, fibres_per_it, reservoir = [h0], {0: fib0}, []
        for it in range(len(hist), C.FIBRE_ITERATIONS + 1):
            t0 = time.time()
            n_in = len(units) + len(reservoir)
            chains, n_links = FI.chain_units(units + reservoir, C.FIBRE_LINK_SCHEDULE[it - 1])
            pieces = [p for ch in chains for p in FI.split_long(ch, px, C.FIBRE_MAX_NM)]
            short = [p for p in pieces if FI.length_nm(p["xy_px"], px) < C.FIBRE_MIN_NM]
            long_ = [dict(p, assumed_nm=FI.length_nm(p["xy_px"], px)) for p in pieces if FI.length_nm(p["xy_px"], px) >= C.FIBRE_MIN_NM]
            if variant == "tails":
                long_ += [FI.extend_to_min(p, px, C.FIBRE_MIN_NM, img_b.shape, C.FIBRE_TAIL_DEEP * D_fit) for p in short]
                reservoir = []
            else:
                reservoir = [{"xy_px": p["xy_px"], "z": p["z"]} for p in short]
            log(f"iteration {it} ({variant}): {n_in} units -> {len(chains)} chains ({n_links} links) -> {len(pieces)} pieces, "
                f"{len(short)} shorter than {C.FIBRE_MIN_NM:g} nm ({'prolonged' if variant == 'tails' else 'reservoir'}) -> {len(long_)} fibres")
            frods, k0 = FI.build_fibre_rods(long_, img_b.shape, px)
            for r, p in zip(frods, long_):
                r.assumed_nm = p["assumed_nm"]
            fit = FI.make_fit(img_b, img_s, noise_b, noise_s, frods, k0, state)
            fit.optimise(max_iter=C.FIBRE_FIT_ITER, log=log)
            m_fit = FI.metrics(fit, frods, px)
            keep_f, dF, pen = FI.prune(fit, frods, m_fit["n_bins"], log=log)
            kn = fit.knots.cpu().numpy()
            if keep_f.all():
                fit2, kept = fit, frods
            else:
                removed = [u for u, k in zip(FI.fibre_units(frods, kn), keep_f) if not k]
                reservoir += removed
                kept = [r for r, k in zip(frods, keep_f) if k]
                k_kept = [kn[i, :r.n_knots] for i, (r, k) in enumerate(zip(frods, keep_f)) if k]
                st = {"gu_b": fit.gu_b, "gu_s": fit.gu_s, "bg_b": fit.bg_b, "bg_s": fit.bg_s, "q": fit.q}
                fit2 = FI.make_fit(img_b, img_s, noise_b, noise_s, kept, k_kept, st, fit.eta.cpu().numpy()[keep_f])
                fit2.optimise(max_iter=C.FIBRE_FIT_ITER // 2, log=log)
            extra = {"reservoir": len(reservoir), "n_pruned": int((~keep_f).sum()), "n_links": int(n_links), "n_short": len(short),
                     "dF_median": float(np.median(dF)), "dF_min": float(dF.min()), "penalty_median": float(np.median(pen)),
                     "before_prune": {k: m_fit[k] for k in ("n_fibres", "chi2_bin_bse", "chi2_bin_se", "ncc_bse", "ncc_se")}}
            h, fibres = record(ctx, fit2, kept, it, f"Iteration {it}", out, extra)
            h["seconds"] = time.time() - t0
            hist.append(h)
            fibres_per_it[it] = fibres
            state = {"gu_b": fit2.gu_b, "gu_s": fit2.gu_s, "bg_b": fit2.bg_b, "bg_s": fit2.bg_s, "q": fit2.q}
            units = FI.fibre_units(kept, fit2.knots.cpu().numpy())
            (out / "iterations.json").write_text(json.dumps(dict(meta_out, variant=variant, history=hist), indent=1, default=float),
                                                 encoding="utf-8")
            pickle.dump(fibres_per_it, open(out / "fibres.pkl", "wb"))
            pickle.dump({"iteration": it, "state": {k: (v.cpu().numpy() if torch.is_tensor(v) else v) for k, v in state.items()},
                         "units": units, "reservoir": reservoir}, open(out / "checkpoint.pkl", "wb"))
            log(f"iteration {it} ({variant}) done in {(time.time() - t0) / 60:.1f} min")
            del fit, fit2
            torch.cuda.empty_cache()
    log("done " + str(root))


if __name__ == "__main__":
    main()
