"""
Renderer calibration on the AUTOMATIC centre lines (user, 2026-11-11: "das blaue ist wesentlich besser als das handgezeichnete.
könntest du anhand des Blauen, den rendrer optimieren. d.h. -> rods in z verschieben, dann den renderer bzgl dieser z Höhe
anpassen"). Blue = the cached automatic centre lines of the whole image (batch, recon/centerlines.extract), as they are (the
shifted 'green' lines of position_refinement_test.py are not used), including lines that pass up to RECON_AUTO_MARGIN_NM
outside a crop.

Decided by the user (2026-11-11): the width growth k stays at 0 (RECON_AUTO_FIX_K); the reference z = 0 comes only from rods
whose axis is visible in the crop (RECON_AUTO_GAUGE_MIN_NM); deep, fragmented rods do not calibrate the renderer; no rods are
added from the residual; law exp only.
Loop on the three training crops of image 013 (RECON_TRAIN_CROPS), at most RECON_AUTO_ROUNDS rounds, stop when the objective
of the whole crops changes by less than RECON_AUTO_STOP_REL in a round:
  1. z step      depth knots of every rod + background on the whole crops, renderer fixed (recon/optimize.Fit.z_step; round 1
                 with the per-rod hops RECON_Z_HOPS_NM)
  2. renderer step  A0 and sigma0 with these depths fixed, scored only around the calibration rods (axis >= RECON_AUTO_CAL_MIN_NM
                 inside the crop, brightness >= RECON_AUTO_CAL_MIN_BRIGHT of the brightest): pixels closer than
                 RECON_MASK_OTHER_NM to any other rod are masked (they are still rendered)
  no joint polish (it would let the masked rods act on the renderer again).
Test: crop RECON_TEST_CROP with the renderer fixed (z and background only, without hops), with the automatic lines and the
renderer of this run, and with the hand lines and the renderer of the hand-line run (final_<law>.pkl of RECON_ITER1_OUT).
Compared per crop: score S of recon/score.py (profile bins around the rods of each line set: not the same pixels for the two
sets) and chi2 per pixel over the WHOLE crop ((image - simulated)^2 / var, var from the smoothed image: the same pixels).
CPU (dense renderer of iteration 1). Output RECON_AUTO_OUT: cache/, calibration.json, run_log.txt, crop_<n>.png.
"""

# Workflow: SEM reconstruction and renderer calibration.
# Run from file: scripts/reconstruction/renderer_calibration_auto.py (no command-line arguments).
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
from hydrosim import config as C  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
from hydrosim.recon import data, model as M, optimize as OP  # noqa: E402
from hydrosim.recon.renderer import DEVICE, DT, CropTensors, Noise, render  # noqa: E402
import hydrosim.recon.initial_guess as IG

OUT = C.RECON_AUTO_OUT
CACHE = OUT / "cache"
HAND = C.RECON_ITER1_OUT / "cache"
LAW = "exp"                                   # the law of the hand-line run (final_exp.pkl of RECON_ITER1_OUT)
LINK_TAG = (("_dz" if C.RECON_AUTO_LINK_DEPTH else "") + (f"_b{C.RECON_AUTO_BRIDGE_REL:g}" if C.RECON_AUTO_BRIDGE_BRIGHT else "")
            + f"_g{C.RECON_AUTO_BRIDGE_MAX_NM:g}")
TAG = f"_m{C.RECON_AUTO_MARGIN_NM:g}" + ("_kfix" if C.RECON_AUTO_FIX_K else "") + "_cal" + (("_link" + LINK_TAG) if C.RECON_AUTO_LINK else "") + f"_c{C.RECON_AUTO_CAL_MIN_NM:g}_{C.RECON_AUTO_CAL_MIN_BRIGHT:g}_r{C.RECON_AUTO_ROUNDS}"            # cache names carry the margin
LOG = []


def log(msg):
    line = f"[{time.strftime('%H:%M:%S')}] {msg}"
    print(line, flush=True)
    LOG.append(line)
    (OUT / "run_log.txt").write_text("\n".join(LOG) + "\n", encoding="utf-8")


def cached(name, fn):
    path = CACHE / f"{name}.pkl"
    if path.exists():
        return pickle.load(open(path, "rb"))
    t0 = time.time()
    res = fn()
    pickle.dump(res, open(path, "wb"))
    log(f"  stage {name}: {time.time() - t0:.0f} s")
    return res


def state(fit):
    return {"spec": fit.spec, "gu": fit.gu.cpu().numpy(), "gauge": fit.gauge,
            "knots": [s.knots.cpu().numpy() for s in fit.scenes], "b": [float(s.b) for s in fit.scenes]}


def rebuild(st, cts):
    scenes = [M.Scene(torch.as_tensor(k, dtype=DT, device=DEVICE), ct.mask, torch.tensor(b, dtype=DT, device=DEVICE))
              for k, b, ct in zip(st["knots"], st["b"], cts)]
    return OP.Fit(st["spec"], cts, torch.as_tensor(st["gu"], dtype=DT, device=DEVICE), scenes, st["gauge"])


def auto_crop(index, original, lines):
    """data.Crop of training / test crop `index` with the automatic centre lines of the whole image, clipped to the crop
    enlarged by RECON_AUTO_MARGIN_NM on every side (first run without the margin: the brightest fibril of crop 1 has its axis
    6 nm outside the crop, its line was cut away and its flank inside the crop stayed unexplained, chi2/px 13.5)."""
    import tifffile
    x0, y0 = C.RECON_CROP_ORIGIN[index]
    h, w = tifffile.imread(data.crop_files()[index]).shape
    rods = []
    for v in lines:
        q = data.resample(np.asarray(v, float) - np.array([x0, y0]), 0.5)
        m = C.RECON_AUTO_MARGIN_NM / C.RECON_PIXEL_NM           # a line just outside the crop still puts its flank into it
        ins = (q[:, 0] >= -m) & (q[:, 0] <= w - 1 + m) & (q[:, 1] >= -m) & (q[:, 1] <= h - 1 + m)
        edges = np.flatnonzero(np.diff(np.concatenate([[0], ins.astype(int), [0]])))
        for a, b in zip(edges[::2], edges[1::2]):
            if (b - a) * 0.5 * C.RECON_PIXEL_NM >= C.RECON_AUTO_MIN_PIECE_NM:
                rods.append(data.build_rod(index, len(rods), q[a:b], (h, w), C.RECON_PIXEL_NM))
    return data.Crop(index=index, name=f"{data.crop_files()[index].stem}_auto", image=original[y0:y0 + h, x0:x0 + w].astype(float),
                     origin=(x0, y0), rods=rods, valid=np.ones((h, w), bool), burned_px=0)


def linked_lines(lines, depth=None, image=None, max_nm=None):
    """The automatic lines of the whole image joined into longer fibres (user, 2026-11-11: "die faserenden die verdeckt werden
    länger ziehen und mit einer anderen Faser verbinden"): printing/fibres_iter.chain_units with the four steps of
    FIBRE_LINK_SCHEDULE (distance, direction, lateral offset; gaps filled straight), the result of a step is the input of the
    next. Depth along a line from the batch fit (calibration.pkl, all lines); with RECON_AUTO_LINK_DEPTH False the depth
    step at a link is not limited (an end running under another fibril has no reliable depth)."""
    from hydrosim.printing import fibres_iter as FI
    depth = C.RECON_AUTO_LINK_DEPTH if depth is None else depth
    px = C.RECON_PIXEL_NM
    kn = pickle.load(open(C.RECON_BATCH_OUT / Path(C.RECON_ORIGINAL).stem / "cache" / "calibration.pkl", "rb"))["knots"]

    def resampled(p, z):
        s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])
        keep = np.concatenate([[True], np.diff(s) > 1e-9])
        p, s, z = p[keep], s[keep], z[keep]
        t = np.linspace(0, s[-1], max(int(np.ceil(s[-1] / C.RECON_RESAMPLE_PX)), 1) + 1)
        return {"xy_px": np.column_stack([np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1])]), "z": np.interp(t, s, z)}
    units = []
    for k, v in enumerate(lines):
        q = data.resample(np.asarray(v, float), C.RECON_RESAMPLE_PX)
        s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(q, axis=0).T))]) * px
        nk = data.knot_count(s[-1])
        units.append({"xy_px": q, "z": data.spline_basis(np.linspace(0, s[-1], nk), s) @ kn[k, :nk]})
    L = lambda us: np.array([FI.length_nm(u["xy_px"], px) for u in us])
    log(f"  linking: {len(units)} lines, median {np.median(L(units)):.0f} nm, {(L(units) >= C.FIBRE_MIN_NM).sum()} of at least {C.FIBRE_MIN_NM:g} nm")
    # image given: a gap is bridged only where the image along the bridge is bright (RECON_AUTO_BRIDGE_REL); max_nm: longest gap
    accept = None if image is None else FI.bright_bridge(image, C.RECON_AUTO_BRIDGE_REL)
    cap = np.inf if max_nm is None else max_nm / px / C.RECON_FIB_LINK_PX
    for dist, cos, dz in C.FIBRE_LINK_SCHEDULE:
        dist = min(dist, cap)
        chains, n = FI.chain_units(units, (dist, cos, dz if depth else 1e9), accept=accept)
        units = [resampled(ch["xy_px"], ch["z"]) for ch in chains]
        log(f"    link step (distance <= {dist * C.RECON_FIB_LINK_PX * px:.0f} nm, cos >= {cos:g}{f', depth step <= {dz:g} nm' if depth else ''}): {n} links -> "
            f"{len(units)} fibres, median {np.median(L(units)):.0f} nm, {(L(units) >= C.FIBRE_MIN_NM).sum()} of at least {C.FIBRE_MIN_NM:g} nm, "
            f"longest {L(units).max():.0f} nm")
    return [u["xy_px"] for u in units]


def inside_length(crop):
    """Length (nm) of every rod's axis inside the crop (the margin part of a line does not count)."""
    h, w = crop.shape
    out = []
    for r in crop.rods:
        p = r.line_px
        ins = (p[:, 0] >= 0) & (p[:, 0] <= w - 1) & (p[:, 1] >= 0) & (p[:, 1] <= h - 1)
        out.append(ins.sum() * C.RECON_RESAMPLE_PX * C.RECON_PIXEL_NM)
    return np.asarray(out)


def classify(crops, noise):
    """Per crop: gauge rods (visible axis >= RECON_AUTO_GAUGE_MIN_NM) and calibration rods (axis >= RECON_AUTO_CAL_MIN_NM inside
    and brightness above the background >= RECON_AUTO_CAL_MIN_BRIGHT x the brightest gauge rod of all given crops).
    Returns {crop: (tensors of the whole crop, tensors with the surroundings of the other rods masked, gauge, cal)}."""
    import dataclasses
    info = {}
    for c, cr in crops.items():
        ct = CropTensors(cr, noise)
        L = inside_length(cr)
        bright = IG.rod_brightness(ct) - IG.background_start(ct)
        info[c] = (ct, L, np.where(L >= C.RECON_AUTO_GAUGE_MIN_NM, bright, np.nan))
    ref = max(float(np.nanmax(b)) for _, _, b in info.values())
    out = {}
    for c, (ct, L, bright) in info.items():
        cr = crops[c]
        gauge = np.flatnonzero(L >= C.RECON_AUTO_GAUGE_MIN_NM)
        cal = np.flatnonzero((L >= C.RECON_AUTO_CAL_MIN_NM) & (np.nan_to_num(bright, nan=-np.inf) >= C.RECON_AUTO_CAL_MIN_BRIGHT * ref))
        valid = np.ones(cr.shape, bool)
        m = C.RECON_MASK_OTHER_NM
        for k, r in enumerate(cr.rods):
            if k not in cal:
                valid &= ~((np.abs(r.d_nm) < m) & (r.u0_nm > -m) & (r.u1_nm > -m)).reshape(cr.shape)
        ct.set_gauge_rods(gauge)
        ctm = None
        if len(cal):
            ctm = CropTensors(dataclasses.replace(cr, valid=valid), noise)
            ctm.set_gauge_rods(gauge)
        out[c] = (ct, ctm, gauge, cal)
        log(f"  crop {c}: {len(cr.rods)} rods, {len(gauge)} with a visible axis (gauge), {len(cal)} calibration rods "
            f"({', '.join(f'{L[k]:.0f} nm' for k in cal)}), {100 * valid.mean():.0f} % of the pixels count in the renderer step")
    return out, ref


def alternate(full, masked, rounds):
    """z step on the whole crops (all rods, renderer fixed), renderer step (A0, sigma0; k fixed) on the crops with the
    surroundings of the non-calibration rods masked (depths fixed). No joint polish."""
    names = list(M.SPECS[LAW])
    free = np.array([not (C.RECON_AUTO_FIX_K and n == "k") for n in names])
    f = OP.start_fit(LAW, full, C.RECON_AUTO_K_FIXED)
    hist = []
    for rnd in range(1, rounds + 1):
        t0 = time.time()
        Fz = f.z_step(hops=(rnd == 1))
        fm = OP.Fit(LAW, masked, f.gu, f.scenes, gauge=True)
        Fm0 = fm.evaluate()[0]
        Fm = fm.optimise(free, False)
        f.gu, f.scenes = fm.gu, fm.scenes
        Ff, comps = f.evaluate()
        g = OP.natural_numpy(LAW, f.gu)
        hist.append({"round": rnd, "F_z": Fz, "F_cal_before": Fm0, "F_cal_after": Fm, "F_full": Ff, "g": g, "S": [c["S"] for c in comps]})
        log(f"    round {rnd}: z step F = {Fz:.1f}; renderer step on the calibration rods {Fm0:.1f} -> {Fm:.1f}; whole crops F = {Ff:.1f}; "
            f"A0 {g['A0']:.0f}, sigma0 {g['sigma0']:.2f} nm; S = {np.round(hist[-1]['S'], 2).tolist()} ({time.time() - t0:.0f} s)")
        if rnd >= 3 and abs(hist[-2]["F_full"] - Ff) < C.RECON_AUTO_STOP_REL * abs(Ff):
            break
    return f, hist


def pixel_chi2(fit, noise):
    """chi2 per pixel over the whole crop and the simulated image, per crop of a fit."""
    from scipy import ndimage as ndi
    g = M.natural(fit.spec, fit.gu)
    out = []
    with torch.no_grad():
        zr = fit.z_ref(fit.scenes)
        for ct, sc in zip(fit.cts, fit.scenes):
            sim = render(ct, fit.spec, g, sc, zr).cpu().numpy()
            var = noise.var(ndi.gaussian_filter(ct.crop.image, 2.0))
            out.append((float(np.mean((ct.crop.image - sim) ** 2 / var)), sim))
    return out


def figure(index, image, hand, auto, noise, path):
    import matplotlib.pyplot as plt
    from hydrosim import plotting as PL
    lo, hi = np.percentile(image, [0.5, 99.5])
    with PL.style():
        fig, axs = plt.subplots(2, 3, figsize=(PL.WIDTH["full"], PL.WIDTH["full"] * 2 / 3 * image.shape[0] / image.shape[1] + 0.6))
        for row, (label, (crop, chi2, sim)) in enumerate((("hand lines", hand), ("automatic lines", auto))):
            axs[row, 0].imshow(image, cmap="gray", vmin=lo, vmax=hi)
            for r in crop.rods:
                axs[row, 0].plot(r.line_px[:, 0], r.line_px[:, 1], lw=0.6, color="#da00bd" if row == 0 else "#00c8ff")
            axs[row, 0].set_title(f"measured, {label} ({len(crop.rods)})", fontsize=7)
            axs[row, 1].imshow(sim, cmap="gray", vmin=lo, vmax=hi)
            axs[row, 1].set_title(f"simulated, chi2/px {chi2:.2f}", fontsize=7)
            axs[row, 2].imshow((image - sim) / np.sqrt(noise.var(sim)), cmap="RdBu_r", vmin=-4, vmax=4)
            axs[row, 2].set_title("residual / noise sd", fontsize=7)
        for ax in axs.ravel():
            ax.set_xticks([])
            ax.set_yticks([])
            ax.set_xlim(-0.5, image.shape[1] - 0.5)
            ax.set_ylim(image.shape[0] - 0.5, -0.5)
        fig.suptitle(f"crop {index}", fontsize=8)
        fig.tight_layout()
        try:
            fig.savefig(path, dpi=300)
        except OSError:                                         # the file is open in a viewer (Windows lock)
            fig.savefig(path.with_name(path.stem + "_new.png"), dpi=300)
        plt.close(fig)


def export_3d(path, variants, extra):
    """Rods of one crop as 3D polylines (x, y in nm of the crop, z = depth in the fit frame, nm) for the HTML view."""
    out = {"pixel_nm": C.RECON_PIXEL_NM, "lambda_nm": float(C.RECON_LAMBDA_NM), "variants": {}, "chi2_px": extra}
    for name, (crop, fit) in variants.items():
        kn = fit.scenes[0].knots.cpu().numpy()
        h, w = crop.shape
        out["size_nm"] = [w * C.RECON_PIXEL_NM, h * C.RECON_PIXEL_NM]
        rods = []
        for k, r in enumerate(crop.rods):
            z = r.basis_line @ kn[k, :r.n_knots]
            idx = np.linspace(0, len(r.line_px) - 1, len(z)).astype(int)
            p = r.line_px[idx] * C.RECON_PIXEL_NM
            step = max(len(z) // 60, 1)
            rods.append({"x": np.round(p[::step, 0], 2).tolist(), "y": np.round(p[::step, 1], 2).tolist(),
                         "z": np.round(z[::step], 2).tolist(), "length_nm": round(float(r.length_nm), 1)})
        out["variants"][name] = rods
    path.write_text(json.dumps(out), encoding="utf-8")


def figure_links(index, original, raw, linked, path):
    """The bridges of the linking in one crop: automatic lines (cyan) and the straight gap fillings (red, length in nm)."""
    import matplotlib.pyplot as plt
    import tifffile
    from scipy.spatial import cKDTree
    from hydrosim import plotting as PL
    x0, y0 = C.RECON_CROP_ORIGIN[index]
    h, w = tifffile.imread(data.crop_files()[index]).shape
    sub = original[y0:y0 + h, x0:x0 + w].astype(float)
    lo, hi = np.percentile(sub, [0.5, 99.5])
    tree = cKDTree(np.vstack([data.resample(np.asarray(v, float), 0.25) for v in raw]))
    with PL.style():
        fig, axs = plt.subplots(1, len(linked), figsize=(PL.WIDTH["full"], PL.WIDTH["full"] / len(linked) * h / w + 0.4), squeeze=False)
        for ax, (label, lines) in zip(axs[0], linked.items()):
            ax.imshow(sub, cmap="gray", vmin=lo, vmax=hi)
            n = 0
            for v in lines:
                q = np.asarray(v, float) - np.array([x0, y0])
                ax.plot(q[:, 0], q[:, 1], "-", color="#00c8ff", lw=0.6)
                gap = tree.query(np.asarray(v, float))[0] > 0.75
                edges = np.flatnonzero(np.diff(np.concatenate([[0], gap.astype(int), [0]])))
                for a, b in zip(edges[::2], edges[1::2]):
                    g = q[max(a - 1, 0):b + 1]
                    m = g.mean(0)
                    if not (0 <= m[0] <= w - 1 and 0 <= m[1] <= h - 1):
                        continue
                    L = np.sum(np.hypot(*np.diff(g, axis=0).T)) * C.RECON_PIXEL_NM
                    ax.plot(g[:, 0], g[:, 1], "-", color="#ff2a2a", lw=1.4)
                    ax.text(m[0] + 2, m[1] - 2, f"{L:.0f}", color="#ffd400", fontsize=6)
                    n += 1
            ax.set_xlim(-0.5, w - 0.5)
            ax.set_ylim(h - 0.5, -0.5)
            ax.set_xticks([])
            ax.set_yticks([])
            ax.set_title(f"{label}: {n} bridges (red, nm)", fontsize=7)
        fig.suptitle(f"crop {index}: gaps bridged by the linking", fontsize=8)
        fig.tight_layout()
        try:
            fig.savefig(path, dpi=300)
        except OSError:
            fig.savefig(path.with_name(path.stem + "_new.png"), dpi=300)
        plt.close(fig)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    CACHE.mkdir(exist_ok=True)
    original = data.original_image()
    noise = Noise(*pickle.load(open(HAND / "noise.pkl", "rb")))
    lines = pickle.load(open(C.RECON_BATCH_OUT / Path(C.RECON_ORIGINAL).stem / "cache" / "centrelines.pkl", "rb"))
    hand_fin = pickle.load(open(HAND / f"final_{LAW}.pkl", "rb"))
    raw_lines = lines
    if C.RECON_AUTO_LINK:
        lines = cached("linked_lines" + LINK_TAG, lambda: linked_lines(
            raw_lines, image=original.astype(float) if C.RECON_AUTO_BRIDGE_BRIGHT else None, max_nm=C.RECON_AUTO_BRIDGE_MAX_NM))
    train = C.RECON_TRAIN_CROPS
    crops_a = {c: auto_crop(c, original, lines) for c in train + (C.RECON_TEST_CROP,)}
    crops_h = {c: data.load_crop(c, original) for c in train + (C.RECON_TEST_CROP,)}
    cts_h = {c: CropTensors(v, noise) for c, v in crops_h.items()}
    rounds = C.RECON_AUTO_ROUNDS
    log(f"renderer calibration on the automatic centre lines, law {LAW}, {rounds} rounds, k fixed, device {DEVICE}, output {OUT}")
    cls, ref = classify({c: crops_a[c] for c in train}, noise)
    log(f"  brightest rod with a visible axis: {ref:.0f} counts above the background")
    cts_a = {c: cls[c][0] for c in train}
    cts_a[C.RECON_TEST_CROP] = CropTensors(crops_a[C.RECON_TEST_CROP], noise)
    use = [c for c in train if cls[c][1] is not None]

    def run():
        f, hist = alternate([cts_a[c] for c in train], [cls[c][1] for c in train], rounds)
        return {"state": state(f), "history": hist}
    if len(use) < len(train):
        raise ValueError(f"crops without a calibration rod: {sorted(set(train) - set(use))}")
    fin = cached(f"final_{LAW}{TAG}", run)
    fit_a = rebuild(fin["state"], [cts_a[c] for c in train])
    fit_h = rebuild(hand_fin["state"], [cts_h[c] for c in train])
    g_a, g_h = OP.natural_numpy(LAW, fit_a.gu), OP.natural_numpy(LAW, fit_h.gu)

    def test(fit, ct):
        ft = OP.fit_test(LAW, fit.gu, ct, hops=False)
        return state(ft)
    t_a = rebuild(cached(f"test_auto{TAG}", lambda: test(fit_a, cts_a[C.RECON_TEST_CROP])), [cts_a[C.RECON_TEST_CROP]])
    t_h = rebuild(cached("test_hand", lambda: test(fit_h, cts_h[C.RECON_TEST_CROP])), [cts_h[C.RECON_TEST_CROP]])

    # crop of the test with the UNLINKED lines, depths with the same renderer (difference made by the linking alone)
    crop_u = auto_crop(C.RECON_TEST_CROP, original, raw_lines)
    ct_u = CropTensors(crop_u, noise)
    t_u = rebuild(cached(f"test_unlinked{TAG}", lambda: test(fit_a, ct_u)), [ct_u])
    chi_u = pixel_chi2(t_u, noise)[0][0]
    log(f"  crop {C.RECON_TEST_CROP} (test), same renderer: unlinked {len(crop_u.rods)} rods chi2/px {chi_u:.2f}, S {t_u.evaluate()[1][0]['S']:.2f}")
    export_3d(OUT / "model3d.json", {"unlinked": (crop_u, t_u), "linked": (crops_a[C.RECON_TEST_CROP], t_a), "hand": (crops_h[C.RECON_TEST_CROP], t_h)},
              {"unlinked": chi_u})
    if C.RECON_AUTO_LINK:
        both = {"with the depth rule only": cached("linked_lines_dz", lambda: linked_lines(raw_lines, depth=True)),
                f"depth rule, bright bridge, <= {C.RECON_AUTO_BRIDGE_MAX_NM:g} nm": lines}
        figure_links(C.RECON_TEST_CROP, original, raw_lines, both, OUT / f"links_crop_{C.RECON_TEST_CROP}.png")

    rows = []
    sets = (("train", fit_h, fit_a, train), ("test", t_h, t_a, (C.RECON_TEST_CROP,)))
    for role, fh, fa, idx in sets:
        ph, pa = pixel_chi2(fh, noise), pixel_chi2(fa, noise)
        Sh, Sa = [c["S"] for c in fh.evaluate()[1]], [c["S"] for c in fa.evaluate()[1]]
        for i, c in enumerate(idx):
            rows.append({"crop": c, "role": role, "hand": {"n_rods": len(crops_h[c].rods), "S": Sh[i], "chi2_px": ph[i][0],
                                                            "background": float(fh.scenes[i].b)},
                         "automatic": {"n_rods": len(crops_a[c].rods), "S": Sa[i], "chi2_px": pa[i][0],
                                       "background": float(fa.scenes[i].b)}})
            log(f"  crop {c} ({role}): chi2/px hand {ph[i][0]:.2f} -> automatic {pa[i][0]:.2f}; S hand {Sh[i]:.2f}, automatic {Sa[i]:.2f}; "
                f"background {float(fh.scenes[i].b):.0f} / {float(fa.scenes[i].b):.0f} counts")
            figure(c, crops_h[c].image, (crops_h[c], ph[i][0], ph[i][1]), (crops_a[c], pa[i][0], pa[i][1]), noise, OUT / f"crop_{c}.png")
    log("  renderer hand lines:      " + ", ".join(f"{k} = {v:.4g}" for k, v in g_h.items()))
    log("  renderer automatic lines: " + ", ".join(f"{k} = {v:.4g}" for k, v in g_a.items()))
    (OUT / "calibration.json").write_text(json.dumps({"law": LAW, "rounds": rounds, "renderer_hand": g_h, "renderer_automatic": g_a,
                                                      "history_automatic": fin["history"], "crops": rows},
                                                     indent=1, default=float), encoding="utf-8")
    log(f"done -> {OUT}")


if __name__ == "__main__":
    main()
