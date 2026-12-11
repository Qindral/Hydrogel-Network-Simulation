"""
Whole image 20mg_50nm_500kx_013 simulated with the occlusion renderer (user, 2026-12-02: "dann nehmen wir die Abdeckung, die Okklusion
mit rein und simuliere nun das gesamte Bild. Und zeige den Z-Verlauf.").

Rods: the final rod set of the whole-image fit C1_cylinder (773 automatic centre lines + 30 phase-C rods; ROD_LINES = automatic,
whole image, user 2026-11-25), XY fixed, on the unbinned image (0.5396 nm/px).
Renderer (hydrosim.recon.occlusion_full, user model of 2026-12-02), OCC_MODEL:
  "alpha" (current, user 2026-12-02: "es ist beides"): brightness C = s I_max exp(-1/2 (d / sigma(s))^2), opacity alpha = 1 up to
          half brightness, then linearly to 0 within OCC_ALPHA_RAMP_NM; "over" compositing from the topmost rod (largest s) down to a
          smooth background B (bilinear grid, OCC_BG_SPACING_NM, fitted);
  "cut"   (first version of the same day): profile cut at OCC_CUT_NM, only the topmost rod seen, no background.
s dimensionless in (0, 1), linear along every rod between its knots (RECON_KNOTS_BY_LENGTH_NM).
Fit: pixel chi2 with the detector noise of 013 (batch noise model a + b I, variance of the smoothed image), all pixels; s of every
knot (and B) free; start from the axis brightness (B: 5 % quantile per node); soft order with OCC_BETAS increasing, L-BFGS on
ROD_DEVICE; reported with the hard order.
Known-answer tests: tests/test_validation.py::test_occlusion_* (run before; this script repeats the synthetic recovery).
"Z-Verlauf": s along every rod (map, 3D view with s as the height axis, distribution). s is not a depth in nm: the mapping s -> z is
a separate, open step.

--join-xy (user, 2026-12-02: "XY-Position mit dem Renderer optimieren, aber auch Lücken schließen, da nun Rods zusammengefügt werden,
  wenn eine Lücke von 12 Nanometern überbrückbar ist, wenn die Richtung der Fasern nicht mehr als 15 Grad abweicht"): before the fit
  the rods are joined (occlusion_full.join_rods, OCC_JOIN_*), knots every OCC_KNOT_SPACING_NM along every rod, and the lateral shift
  of every knot is fitted with s and B (OCC_SHIFT_MAX_NM, background OCC_BG_MODE). Output OCC_OUT / alpha_join_xy; rods.json
  then holds the shifted centre lines and the member rods.
--onset / --ramp / --law: a trial of the alpha settings (this process only), output OCC_OUT / alpha_onset<..>_ramp<..>.

Run:  .venv\\Scripts\\python.exe scripts\\reconstruction\\occlusion_reconstruction.py [--join-xy] [--onset .. --ramp .. --law s0,k,g]
Output: OCC_OUT / OCC_MODEL: rendered.npy, background.npy (alpha), observed.npy, sd.npy, rods.json (s along every rod in 1 nm steps), summary.json,
        okklusion_bild.png, okklusion_z_verlauf.png.
"""
from __future__ import annotations

import json
import pickle
import sys
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import torch
from matplotlib.collections import LineCollection
from matplotlib.colors import LinearSegmentedColormap, Normalize
from mpl_toolkits.mplot3d.art3d import Line3DCollection
from scipy import ndimage as ndi

from hydrosim import config as C
from hydrosim import plotting as PL
from hydrosim.recon import occlusion_full as OF
from hydrosim.recon import pipeline as PP

RUN = Path(C.ROD_OUT) / "runs" / "C1_cylinder" / "state.pkl"
V2_SUMMARY = Path(C.ROD_OUT) / "gauss_linear_recon" / "summary.json"
COLORS = ("#293B88", "#183B99", "#D98C3D", "#A6672D")       # the 4 colour values of the methods figures (user, 2026-12-01)
CMAP = LinearSegmentedColormap.from_list("blue_orange", list(zip(np.linspace(0, 1, 4), COLORS)))


def load():
    st = pickle.load(open(RUN, "rb"))
    raw = pickle.load(open(st["line_source"], "rb"))
    a_n, b_n = pickle.load(open(Path(st["line_source"]).parent / "noise.pkl", "rb"))
    ids = list(st["ids"])
    f = st["bin"]
    lines = [np.asarray(raw[i], float) for i in ids[:st["n_original"]]]
    lines += [(np.asarray(xy, float) + 0.5) * f - 0.5 for _, xy in st["extra"]]
    img, meta = PP.load_image(C.ROD_IMAGE)
    return img, float(meta["pixel_nm"]), lines, ids, st["n_original"], (a_n, b_n)


XY = False                   # --join-xy: lateral shifts fitted (set in main)


def make_scene(shape, lines, px, device, knots=None):
    if C.OCC_MODEL == "alpha":
        return OF.AlphaScene(shape, lines, px, C.OCC_SIGMA_LAW, C.OCC_ALPHA_ONSET, C.OCC_ALPHA_RAMP_NM, C.OCC_SAMPLE_NM,
                             C.RECON_KNOTS_BY_LENGTH_NM, C.OCC_BG_SPACING_NM, device,
                             shift_max_nm=C.OCC_SHIFT_MAX_NM if XY else 0.0, knots=knots)
    return OF.Scene(shape, lines, px, C.OCC_CUT_NM, C.OCC_SAMPLE_NM, C.RECON_KNOTS_BY_LENGTH_NM, device)


def render(sc, s_k, G, shift=None):
    s_t = torch.as_tensor(s_k, dtype=OF.DT, device=sc.device)
    sh = None if shift is None else torch.as_tensor(shift, dtype=OF.DT, device=sc.device)
    tr = None
    if sh is not None and sh.ndim == 2:                  # rigid translations (R x 2)
        sh, tr = None, sh
    with torch.no_grad():
        if C.OCC_MODEL == "alpha":
            I = sc.render_alpha(s_t, torch.as_tensor(G, dtype=OF.DT, device=sc.device), C.OCC_I_MAX, None, sh, tr)
        else:
            I = sc.render(s_t, C.OCC_I_MAX, C.OCC_SIGMA_LAW)
    return I.cpu().numpy().reshape(sc.h, sc.w)


def run_fit(sc, obs, var, s0, G0, log=print):
    if C.OCC_MODEL == "alpha":
        if XY:
            return OF.fit_alpha(sc, obs, var, C.OCC_I_MAX, s0, G0, C.OCC_BETAS, C.OCC_MAX_ITER, log=log, fit_shift=True,
                                bg_mode=C.OCC_BG_MODE, shift_mode=C.OCC_SHIFT_MODE)
        return OF.fit_alpha(sc, obs, var, C.OCC_I_MAX, s0, G0, C.OCC_BETAS, C.OCC_MAX_ITER, log=log) + (None,)
    s_k, hist = OF.fit(sc, obs, var, C.OCC_I_MAX, C.OCC_SIGMA_LAW, s0, C.OCC_BETAS, C.OCC_MAX_ITER, log=log)
    return s_k, None, hist, None


def synthetic_check(a_n, b_n, device):
    """The synthetic recovery of the tests with the detector noise of 013, on the fit device (model OCC_MODEL)."""
    px = 0.539583
    lines = [np.array([[5.0, 60.0], [145.0, 60.0]]), np.array([[40.0, 5.0], [100.0, 145.0]]),
             np.array([[5.0, 60.0 + 12.0 / px], [145.0, 60.0 + 12.0 / px]])]
    sc = make_scene((150, 150), lines, px, device)
    truth = np.concatenate([np.linspace(0.3, 0.7, sc.nk[0]), np.full(sc.nk[1], 0.9), np.full(sc.nk[2], 0.5)])
    G_true = None
    if C.OCC_MODEL == "alpha":
        ny, nx = sc.bg_shape
        G_true = 5000.0 + 3000.0 * np.add.outer(np.linspace(0, 1, ny), np.linspace(0, 1, nx))
        if XY and C.OCC_BG_MODE == "zero":
            G_true = np.zeros((ny, nx))
    mean = render(sc, truth, G_true)
    var = np.maximum(a_n + b_n * mean, 1.0)
    obs = mean + np.random.default_rng(1).normal(size=mean.shape) * np.sqrt(var)
    s0 = OF.s_init(sc, ndi.gaussian_filter(obs, 1.0), C.OCC_I_MAX)
    G0 = OF.bg_init(sc, obs) if C.OCC_MODEL == "alpha" else None
    s_fit, _, _, _ = run_fit(sc, obs, var, s0, G0, log=lambda *_: None)
    err = float(np.abs(s_fit - truth).max())
    assert err < 0.02, err
    return err


def rod_tracks(sc, s_k, px, step_nm=1.0, shift_k=None):
    """s along every rod in step_nm steps; with shift_k the centre line is moved along its normal by the fitted lateral shift."""
    out = []
    for r in range(len(sc.samples)):
        p, s = sc.samples[r]
        kn = np.linspace(0, sc.L[r], sc.nk[r])
        kk = s_k[sc.knot0[r]:sc.knot0[r] + sc.nk[r]]
        q = p.copy()
        if shift_k is not None and np.ndim(shift_k) == 2:          # rigid translation of rod r (nm)
            q = p + np.asarray(shift_k[r], float)[None, :] / px
        elif shift_k is not None:
            tg = np.gradient(p, axis=0)
            tg /= np.maximum(np.linalg.norm(tg, axis=1, keepdims=True), 1e-12)
            nrm = np.column_stack([-tg[:, 1], tg[:, 0]])
            q = p + nrm * (np.interp(s, kn, shift_k[sc.knot0[r]:sc.knot0[r] + sc.nk[r]]) / px)[:, None]
        st = max(int(round(step_nm / C.OCC_SAMPLE_NM)), 1)
        sel = np.r_[np.arange(0, len(s), st), len(s) - 1]
        out.append({"x_nm": q[sel, 0] * px, "y_nm": q[sel, 1] * px, "s": np.interp(s[sel], kn, kk), "knots": kk, "L": sc.L[r]})
    return out


def fig_image(img, sim, sd, px, out):
    res = (img - sim) / sd
    h, w = img.shape
    y0, x0, n = 300, 600, 370                      # zoom window (px)
    with PL.style():
        fig, axs = plt.subplots(2, 3, figsize=(PL.WIDTH["full"], 3.9), constrained_layout=True,
                                gridspec_kw={"height_ratios": [h / w, 1.0 * 0.62]})
        vmax = np.percentile(img, 99.8)
        for c, (a, t) in enumerate(((img, "Measured"), (sim, "Simulated (occlusion)"), (res, "Residual / noise sd"))):
            kw = dict(cmap="gray", vmin=0, vmax=vmax) if c < 2 else dict(cmap="RdBu_r", vmin=-6, vmax=6)
            im = axs[0, c].imshow(a, interpolation="nearest", **kw)
            axs[0, c].add_patch(plt.Rectangle((x0, y0), n, n, fill=False, ec=COLORS[2], lw=0.6))
            axs[1, c].imshow(a[y0:y0 + n, x0:x0 + n], interpolation="nearest", **kw)
            axs[0, c].set_title(t, fontsize=8)
            for ax in axs[:, c]:
                ax.set_axis_off()
            if c == 2:
                fig.colorbar(im, ax=axs[:, 2], shrink=0.5, pad=0.01).set_label("(measured - simulated) / sd")
        PL.scalebar(axs[0, 0], 100 / px, "100 nm")
        PL.scalebar(axs[1, 0], 50 / px, "50 nm")
        PL.panel_label(axs[0, 0], "A", x=-0.04, y=1.12)
        PL.panel_label(axs[1, 0], "B", x=-0.04, y=1.05)
        return PL.save(fig, out)


def fig_course(img, tracks, s_start, px, out):
    norm = Normalize(0, 1)
    segs, cols, segs3 = [], [], []
    for t in tracks:
        xy = np.column_stack([t["x_nm"], t["y_nm"]])
        sm = 0.5 * (t["s"][1:] + t["s"][:-1])
        segs += [xy[i:i + 2] for i in range(len(xy) - 1)]
        segs3 += [np.column_stack([xy[i:i + 2], t["s"][i:i + 2]]) for i in range(len(xy) - 1)]
        cols += list(sm)
    cols = np.array(cols)
    s_len = np.concatenate([t["s"] for t in tracks])
    h, w = img.shape
    with PL.style():
        W = PL.WIDTH["full"]
        fig = plt.figure(figsize=(W, 6.2))                      # manual placement: the 3D axes do not work with constrained_layout
        hf = 0.46
        wf = hf * 6.2 / W * w / h
        a = fig.add_axes([0.5 * (0.86 - wf) + 0.02, 0.49, wf, hf])
        a.imshow(img, cmap="gray", alpha=0.45)                 # pixel coordinates (the scale bar works in pixels)
        a.add_collection(LineCollection([q / px for q in segs], colors=CMAP(norm(cols)), linewidths=0.9))
        a.set_xlim(-0.5, w - 0.5)
        a.set_ylim(h - 0.5, -0.5)
        a.set_axis_off()
        a.set_title("s along every rod (fit with occlusion)", fontsize=8)
        PL.scalebar(a, 100 / px, "100 nm")
        cax = fig.add_axes([0.5 * (0.86 + wf) + 0.04, 0.53, 0.018, 0.38])
        fig.colorbar(matplotlib.cm.ScalarMappable(norm=norm, cmap=CMAP), cax=cax).set_label("s")
        PL.panel_label(a, "A", x=-0.06, y=1.04)
        b = fig.add_axes([0.0, 0.0, 0.58, 0.45], projection="3d")
        b.add_collection3d(Line3DCollection(segs3, colors=CMAP(norm(cols)), linewidths=0.5))
        b.set_xlim(0, w * px)
        b.set_ylim(h * px, 0)
        b.set_zlim(0, 1)
        b.set_box_aspect((w, h, 0.45 * h))
        b.view_init(elev=22, azim=-60)
        b.set_xlabel("x (nm)", fontsize=6, labelpad=-6)
        b.set_ylabel("y (nm)", fontsize=6, labelpad=-6)
        b.set_zlabel("s", fontsize=7, labelpad=-8)
        b.tick_params(labelsize=5, pad=-3)
        b.text2D(0.5, 0.97, "3D view, height = s", transform=b.transAxes, fontsize=8, ha="center", va="top")
        b.text2D(0.0, 1.0, "B", transform=b.transAxes, fontsize=10, fontweight="bold", va="top", ha="left")
        c = fig.add_axes([0.66, 0.08, 0.31, 0.30])
        edges = np.linspace(0, 1, 51)
        mid = 0.5 * (edges[1:] + edges[:-1])
        n_fit, _ = np.histogram(s_len, edges)
        c.bar(mid, n_fit, width=edges[1] - edges[0], color=CMAP(norm(mid)), lw=0, label=f"fit (median {np.median(s_len):.2f})")
        n0, _ = np.histogram(s_start, edges)
        c.step(edges[:-1], n0, where="post", color="k", lw=0.8, label=f"start: axis brightness (median {np.median(s_start):.2f})")
        c.set_xlim(0, 1)
        c.set_ylim(0, 1.3 * max(n_fit.max(), n0.max()))
        c.set_xlabel("s")
        c.set_ylabel("Rod length (nm)")
        c.legend(fontsize=6, frameon=False, loc="upper left")
        PL.panel_label(c, "C", x=-0.2, y=1.05)
        return PL.save(fig, out)


def main():
    import argparse
    ap = argparse.ArgumentParser(description="whole image 013 with the occlusion renderer; optional trial of the alpha settings")
    ap.add_argument("--onset", type=float, default=None)
    ap.add_argument("--ramp", type=float, default=None)
    ap.add_argument("--law", type=str, default=None, help="sigma0,k,g")
    ap.add_argument("--join-xy", action="store_true", help="join rods across gaps and fit the lateral positions")
    ap.add_argument("--bg", choices=("free", "nonneg", "zero"), default=None, help="background mode (default OCC_BG_MODE), --join-xy only")
    args = ap.parse_args()
    global XY
    XY = bool(args.join_xy)
    if args.bg is not None:
        C.OCC_BG_MODE = args.bg                      # this process only (comparison)
    folder = (f"alpha_join_xy_bg{C.OCC_BG_MODE}_{C.OCC_SHIFT_MODE}" if XY else C.OCC_MODEL)
    if args.onset is not None or args.ramp is not None or args.law is not None:
        if args.onset is not None:
            C.OCC_ALPHA_ONSET = args.onset           # this process only (trial)
        if args.ramp is not None:
            C.OCC_ALPHA_RAMP_NM = args.ramp
        if args.law is not None:
            C.OCC_SIGMA_LAW = dict(zip(("sigma0", "k", "g"), map(float, args.law.split(","))))
        folder = f"alpha_onset{C.OCC_ALPHA_ONSET:.3g}_ramp{C.OCC_ALPHA_RAMP_NM:g}"
        print("trial:", folder, C.OCC_SIGMA_LAW, flush=True)
    dev = C.ROD_DEVICE if torch.cuda.is_available() else "cpu"
    img, px, lines, ids, n_orig, (a_n, b_n) = load()
    print("device", dev, torch.cuda.get_device_name(0) if dev == "cuda" else "", flush=True)
    t0 = time.time()
    ka = synthetic_check(a_n, b_n, dev)
    print(f"synthetic recovery: max |s error| {ka:.4f} ({time.time() - t0:.0f} s)", flush=True)
    members = [[k] for k in range(len(lines))]
    knots = None
    joins = []
    if XY:
        rule = [OF.n_knots(float(np.sum(np.hypot(*np.diff(np.asarray(v, float), axis=0).T)) * px), C.RECON_KNOTS_BY_LENGTH_NM)
                for v in lines]
        lines, groups, joins = OF.join_rods(lines, px, C.OCC_JOIN_GAP_NM, C.OCC_JOIN_ANGLE_DEG, C.OCC_JOIN_TANGENT_NM)
        members = [[k for k, _ in g] for g in groups]
        lengths = [float(np.sum(np.hypot(*np.diff(np.asarray(v, float), axis=0).T)) * px) for v in lines]
        knots = [max(2, int(round(L / C.OCC_KNOT_SPACING_NM)) + 1) for L in lengths]   # knots every OCC_KNOT_SPACING_NM (user)
        print(f"joined: {len(joins)} joins, {len(members)} rods (before {len(rule)}); gaps median "
              f"{np.median([j[4] for j in joins]) if joins else 0:.1f} nm", flush=True)
    t0 = time.time()
    sc = make_scene(img.shape, lines, px, dev, knots)
    n_pairs = int(sc.pair_e.numel()) if C.OCC_MODEL == "alpha" else 0
    print(f"scene ({C.OCC_MODEL}): {len(lines)} rods, {sc.K} knots, {sc.pix.numel()} pixel-rod entries, {n_pairs} pairs "
          f"({time.time() - t0:.0f} s)", flush=True)
    smooth = ndi.gaussian_filter(img, 1.0)
    floor = max(0.1 * (a_n + b_n * float(np.median(img))), 1.0)
    var = np.maximum(a_n + b_n * np.maximum(ndi.gaussian_filter(img, 2.0), 0), floor)   # as gauss_linear_recon (V2), 2026-11-25
    s0 = OF.s_init(sc, smooth, C.OCC_I_MAX)
    G0 = OF.bg_init(sc, img) if C.OCC_MODEL == "alpha" else None
    if XY and C.OCC_BG_MODE == "zero":
        G0 = np.zeros(sc.bg_shape)
    sim0 = render(sc, s0, G0)
    chi2_0 = float(np.sum((img - sim0) ** 2 / var))
    print(f"start: chi2/pixel {chi2_0 / img.size:.3f}", flush=True)
    t1 = time.time()
    s_k, G, hist, shift = run_fit(sc, img, var, s0, G0)
    sim = render(sc, s_k, G, shift)
    sd = np.sqrt(var)
    res = (img - sim) / sd
    cov = sc.covered().cpu().numpy().reshape(img.shape)
    out = Path(C.OCC_OUT) / folder
    out.mkdir(parents=True, exist_ok=True)
    np.save(out / "rendered.npy", sim.astype(np.float32))
    if G is not None:
        with torch.no_grad():
            np.save(out / "background.npy", sc.background(torch.as_tensor(G, dtype=OF.DT, device=sc.device)).cpu().numpy()
                    .reshape(img.shape).astype(np.float32))
    np.save(out / "observed.npy", img.astype(np.float32))
    np.save(out / "sd.npy", sd.astype(np.float32))
    tracks = rod_tracks(sc, s_k, px, shift_k=shift)
    tracks0 = rod_tracks(sc, s0, px)
    rods = [{"rod_id": int(ids[members[r][0]]), "members": [int(ids[k]) for k in members[r]],
             "phase_c": any(k >= n_orig for k in members[r]), "length_nm": t["L"], "s_knots": np.round(t["knots"], 5).tolist(),
             **({"translation_nm": np.round(shift[r], 4).tolist()} if shift is not None and shift.ndim == 2 else
                {"shift_knots_nm": np.round(shift[sc.knot0[r]:sc.knot0[r] + sc.nk[r]], 4).tolist()} if shift is not None else {}),
             "x_nm": np.round(t["x_nm"], 2).tolist(), "y_nm": np.round(t["y_nm"], 2).tolist(), "s": np.round(t["s"], 4).tolist()}
            for r, t in enumerate(tracks)]
    (out / "rods.json").write_text(json.dumps(rods), encoding="utf-8")
    s_len = np.concatenate([t["s"] for t in tracks])
    dk = np.array([t["knots"].max() - t["knots"].min() for t in tracks])
    v2 = json.loads(V2_SUMMARY.read_text(encoding="utf-8"))["versions"]["manual"] if V2_SUMMARY.exists() else None
    summary = {"model": C.OCC_MODEL, "join_xy": XY, "bg_mode": C.OCC_BG_MODE if XY else "free", "join_gap_nm": C.OCC_JOIN_GAP_NM,
               "n_joins": len(joins), "joins": [[int(ids[j[0]]), int(j[1]), int(ids[j[2]]), int(j[3]), round(j[4], 2), round(j[5], 2)]
                                               for j in joins],
               "join_gaps_nm_pct_50_90": np.percentile([j[4] for j in joins], [50, 90]).tolist() if joins else None,
               "shift_nm_abs_pct_50_90_max": (np.percentile(np.abs(shift), [50, 90]).tolist() + [float(np.abs(shift).max())])
               if shift is not None else None,
               "shift_knots_at_limit": int(np.sum(np.abs(shift) > 0.98 * C.OCC_SHIFT_MAX_NM)) if shift is not None else None,
               "shift_mode": C.OCC_SHIFT_MODE if XY else None, "knot_spacing_nm": C.OCC_KNOT_SPACING_NM if XY else None,
               "pixel_nm": px, "n_rods": len(lines), "n_pairs": n_pairs, "n_knots": sc.K, "n_entries": int(sc.pix.numel()),
               "covered_fraction": float(cov.mean()), "synthetic_max_s_error": ka,
               "I_max": C.OCC_I_MAX, "sigma_law": C.OCC_SIGMA_LAW, "betas": list(C.OCC_BETAS),
               **({"alpha_onset": C.OCC_ALPHA_ONSET, "alpha_ramp_nm": C.OCC_ALPHA_RAMP_NM, "reach_nm": sc.reach_nm,
                   "background_pct_5_50_95": np.percentile(G, [5, 50, 95]).tolist()} if G is not None else {"cut_nm": C.OCC_CUT_NM}),
               "chi2_per_pix_start": chi2_0 / img.size, "chi2_per_pix": float(np.mean(res ** 2)),
               "chi2_per_pix_covered": float(np.mean(res[cov] ** 2)), "chi2_per_pix_uncovered": float(np.mean(res[~cov] ** 2)),
               "rms_counts_covered": float(np.sqrt(np.mean((img - sim)[cov] ** 2))),
               "mean_resid_counts_covered": float(np.mean((img - sim)[cov])),
               "mean_counts_uncovered": float(np.mean(img[~cov])),
               "rms_counts_all": float(np.sqrt(np.mean((img - sim) ** 2))), "mean_resid_counts_all": float(np.mean(img - sim)),
               "V2_manual_chi2_per_pix (V2: with background, brightest wins)": None if v2 is None else v2["chi2_per_pix"],
               "time_s": time.time() - t1, "history": hist,
               "s_per_length_pct_5_25_50_75_95": np.percentile(s_len, [5, 25, 50, 75, 95]).tolist(),
               "s_knots_at_bounds": {"lt_0.02": int((s_k < 0.02).sum()), "gt_0.98": int((s_k > 0.98).sum())},
               "s_range_along_rod_pct_50_90": np.percentile(dk, [50, 90]).tolist()}
    (out / "summary.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in summary.items() if k != "history"}, indent=1), flush=True)
    f1 = fig_image(img, sim, sd, px, out / "okklusion_bild.png")
    f2 = fig_course(img, tracks, np.concatenate([t["s"] for t in tracks0]), px, out / "okklusion_z_verlauf.png")
    print("figures:", f1, f2)
    return 0


if __name__ == "__main__":
    sys.exit(main())
