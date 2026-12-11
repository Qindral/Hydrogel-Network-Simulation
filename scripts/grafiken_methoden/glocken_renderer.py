"""
Figure for the methods part (user, 2026-12-01): measured cross-section bells and the renderer function.
Since 2026-12-10 the figure shows the renderer of the Gauss Simulation (the bell fitted to V1: OCC_GLOCKE_SIGMA_LAW, OCC_GLOCKE_ONSET,
OCC_GLOCKE_RAMP_NM; scripts/grafiken_methoden/glocke_v1_angleichen.py); before: the alpha law OCC_SIGMA_LAW, OCC_ALPHA_ONSET,
OCC_ALPHA_RAMP_NM (fit_sigma_law below, kept as the derivation; --onset / --ramp still run trials with a refitted law).

Renderer (user, 2026-12-02, parameters OCC_* in config.py, shared with recon/occlusion_full.py):
  - s dimensionless, 0 < s <= 1: brightness of the rod relative to I_MAX (not a depth in nm);
  - the edges get darker AND transparent ("es ist beides"):
        brightness  C(x; s)     = s I_MAX exp(-1/2 (x / sigma(s))^2)
        opacity     alpha(x; s) = 1 for |x| <= x_t, then linearly to 0 within OCC_ALPHA_RAMP_NM = 2 nm, 0 beyond
        x_t(s) = sigma(s) sqrt(2 ln(1 / OCC_ALPHA_ONSET)): where C has fallen to half ("bei der Hälfte Helligkeitsverlust")
        sigma(s) = sigma0 + k s^g  (nm)
  - several rods: "over" compositing from the topmost (largest s) down to the background B:
        I = alpha_1 C_1 + (1 - alpha_1) (alpha_2 C_2 + (1 - alpha_2) (... + (1 - alpha_n) B))
    one rod over a background B:  I(x) = alpha(x) C(x) + (1 - alpha(x)) B. Nothing adds up; no hard edges.
  On the axis alpha = 1, so the measured peak is the rod itself: s = peak / I_MAX.

  A  the 400 measured cross-section profiles (profile_glocken_daten.load), coloured by s = peak / I_MAX.
  B  the renderer of one rod over a black background (B = 0) for N_CURVES values of s, linear between the smallest and the largest
     measured s; the function as title; colour bar of s.
Check figure (glocken_renderer_check.png):
  A  sigma of a free fit per profile (sigma and the background B of the profile free, amplitude fixed to the measured peak) against
     s, with the fitted law sigma(s);  B  RMS per profile (law and free fit);  C  six example profiles (5/25/50/75/95/100 % of s) with
     the renderer over the fitted background of the profile; dashed: where the transparency starts and ends.
fit_sigma_law: sigma0, k, g by least squares of the RELATIVE residual (residual / peak) of all 400 profiles, the background of every
profile free (solved exactly for given sigma). Result -> OCC_SIGMA_LAW in config.py (PROPOSED).

Labels in English (user, 2026-12-01). Colours: COLORS holds 4 colour values, interpolated linearly into the gradient CMAP.

Run:  .venv\\Scripts\\python.exe scripts\\grafiken_methoden\\glocken_renderer.py
Output: OUTPUT_ROOT / "Methodenteil_Bilder" / glocken_renderer.png, glocken_renderer_check.png (600 dpi), glocken_renderer_s.csv,
        glocken_renderer_fit.json.
"""
from __future__ import annotations

import csv
import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import LineCollection
from matplotlib.colors import LinearSegmentedColormap, Normalize
from scipy.optimize import least_squares

from hydrosim import config as C
from hydrosim import plotting as PL

from profile_glocken_daten import WID_NM, load

I_MAX = C.OCC_I_MAX                    # PROPOSED: largest axis peak of the whole-image scan of 013
ONSET = C.OCC_GLOCKE_ONSET             # bell of the Gauss Simulation (user, 2026-12-10)
RAMP_NM = C.OCC_GLOCKE_RAMP_NM
SIGMA_LAW = dict(C.OCC_GLOCKE_SIGMA_LAW)
N_CURVES = 44                          # set by user, 2026-12-01 (first run: 150)
ONSET_K = math.sqrt(2 * math.log(1 / ONSET))   # x_t = ONSET_K sigma

# 4 colour values, blue -> orange (user, 2026-12-01; COLORS[0] and COLORS[1] changed by user). The gradient is rebuilt from them.
COLORS = ("#293B88", "#183B99", "#D98C3D", "#A6672D")


def gradient(colors=COLORS, name="blue_orange"):
    """Linear gradient through the given colour values at equal spacing (0, 1/3, 2/3, 1 for four colours)."""
    return LinearSegmentedColormap.from_list(name, list(zip(np.linspace(0.0, 1.0, len(colors)), colors)))


CMAP = gradient()
# only the intensity function in the title of B; the rest is explained in the text (user, 2026-12-02). Since 2026-12-10 without
# alpha and with a constant sigma (user, 2026-12-10: "führt immer noch sigma(s) auf - aber s steckt nur in der Intensität richtig?
# in der gleichen funktion führe alpha nicht auf"); the transparency is shown by the fading lines and explained in the text
TITLE_B = r"$I(x;s) = s\,I_{\max}\,\exp\left(-\frac{1}{2}\,(x/\sigma)^{2}\right)$"
OUT_DIR = Path(C.OUTPUT_ROOT) / "Methodenteil_Bilder"
SUFFIX = ""                            # output suffix of a trial (main)


def set_alpha(onset, ramp_nm):
    """Opacity settings (module-wide): alpha starts to fall where C has fallen to `onset` of its peak, and reaches 0 after ramp_nm."""
    global ONSET, RAMP_NM, ONSET_K
    ONSET, RAMP_NM = float(onset), float(ramp_nm)
    ONSET_K = math.sqrt(2 * math.log(1 / ONSET))


def sigma(s, law=None):
    law = SIGMA_LAW if law is None else law
    return law["sigma0"] + law["k"] * np.asarray(s, float) ** law["g"]


def sigma_label(law):
    """Legend of the width: constant sigma when k = 0 (the bell of the Gauss Simulation), else the law sigma(s)."""
    if law["k"] == 0:
        return rf"$\sigma = {law['sigma0']:.2f}$ nm (independent of s)"
    return rf"$\sigma(s) = {law['sigma0']:.2f} + {law['k']:.2f}\,s^{{{law['g']:.2f}}}$"


def colour(x, s, sg):
    return np.asarray(s, float) * I_MAX * np.exp(-0.5 * (np.asarray(x, float) / sg) ** 2)


def alpha(x, sg):
    return np.clip(1.0 - (np.abs(np.asarray(x, float)) - ONSET_K * sg) / RAMP_NM, 0.0, 1.0)


def renderer(x, s, law=None, background=0.0, sg=None):
    """One rod over a background: alpha C + (1 - alpha) B. sg overrides sigma(s)."""
    sg = sigma(s, law) if sg is None else sg
    a = alpha(x, sg)
    return a * colour(x, s, sg) + (1 - a) * background


def s_of_peak(peak):
    return np.asarray(peak, float) / I_MAX


def best_background(d, y, s, sg):
    """Background B minimising sum (y - alpha C - (1 - alpha) B)^2 (exact); 0 if alpha = 1 over the whole window."""
    a = alpha(d, sg)
    w = 1 - a
    den = np.sum(w * w, axis=-1)
    num = np.sum(w * (y - a * colour(d, s, sg)), axis=-1)
    return np.where(den > 1e-12, num / np.maximum(den, 1e-12), 0.0)


def residuals(d, prof, s, sg):
    """Residuals of profiles (n x len(d)) for s, sigma (n) with the best background of every profile (n)."""
    s, sg = np.asarray(s, float)[:, None], np.asarray(sg, float)[:, None]
    B = best_background(d[None, :], prof, s, sg)
    return prof - renderer(d[None, :], s, sg=sg, background=B[:, None]), B


def fit_profile(d, y, s):
    """sigma and background of one profile (amplitude fixed to s I_MAX)."""
    def f(q):
        sg = np.array([q[0]])
        r, _ = residuals(d, y[None, :], np.array([s]), sg)
        return r.ravel()
    r = least_squares(f, [4.0], bounds=([0.3], [60.0]))
    sg = float(r.x[0])
    _, B = residuals(d, y[None, :], np.array([s]), np.array([sg]))
    return sg, float(B[0])


def fit_sigma_law(d, prof, s):
    def f(q):
        sg = sigma(s, dict(sigma0=q[0], k=q[1], g=q[2]))
        r, _ = residuals(d, prof, s, sg)
        return (r / (s[:, None] * I_MAX)).ravel()
    r = least_squares(f, [3.0, 2.0, 1.0], bounds=([0.3, 0.0, 0.05], [30.0, 50.0, 10.0]))
    return dict(sigma0=float(r.x[0]), k=float(r.x[1]), g=float(r.x[2]))


def known_answer():
    """alpha = 1 up to half brightness and 0 two nm later; the renderer over B equals alpha C + (1 - alpha) B; the background
    and the sigma law are recovered from synthetic profiles; the gradient hits the 4 colours."""
    sg = 4.0
    xt = sg * ONSET_K
    assert abs(colour(xt, 1.0, sg) / I_MAX - ONSET) < 1e-12
    assert alpha(xt, sg) == 1.0 and abs(alpha(xt + RAMP_NM / 2, sg) - 0.5) < 1e-12 and alpha(xt + RAMP_NM, sg) == 0.0
    d = np.arange(-9, 9.001, 0.25)
    law = dict(sigma0=2.5, k=2.0, g=1.2)
    ss = np.linspace(0.1, 1.0, 25)
    Bt = np.linspace(2000, 15000, 25)
    prof = renderer(d[None, :], ss[:, None], law, background=Bt[:, None])
    fit = fit_sigma_law(d, prof, ss)
    assert all(abs(fit[k] - law[k]) < 1e-3 for k in law), fit
    sgi, Bi = fit_profile(d, prof[5], ss[5])
    assert abs(sgi - float(sigma(ss[5], law))) < 1e-4 and abs(Bi - Bt[5]) < 1e-2
    for t, c in zip(np.linspace(0, 1, len(COLORS)), COLORS):
        assert np.allclose(CMAP(t)[:3], matplotlib.colors.to_rgb(c), atol=2 / 255), c


def figure_main(d, prof, s_meas):
    s_min, s_max = float(s_meas.min()), float(s_meas.max())
    sig = np.linspace(s_min, s_max, N_CURVES)
    xm = float(ONSET_K * sigma(1.0) + RAMP_NM + 1)
    xx = np.linspace(-xm, xm, 1201)
    norm = Normalize(s_min, s_max)
    with PL.style():
        fig, axs = plt.subplots(1, 2, figsize=(PL.WIDTH["full"], 2.8), sharey=True, constrained_layout=True)
        for i in np.argsort(s_meas):
            axs[0].plot(d, prof[i], color=CMAP(norm(s_meas[i])), lw=0.3, alpha=0.8)
        for s in sig:
            # B shows the transparency (user, 2026-12-02): the curve stays the Gaussian brightness C(x; s), drawn with the opacity
            # alpha(x; s) of the renderer (1 in the core, linearly to 0 within RAMP_NM), not the product alpha C over black
            sg = float(sigma(s))
            keep = alpha(xx, sg) > 0
            x_, c_, a_ = xx[keep], colour(xx[keep], s, sg), alpha(xx[keep], sg)
            seg = np.stack([np.column_stack([x_[:-1], c_[:-1]]), np.column_stack([x_[1:], c_[1:]])], axis=1)
            rgba = np.array([CMAP(norm(s))] * len(seg))
            rgba[:, 3] = 0.9 * 0.5 * (a_[:-1] + a_[1:])
            axs[1].add_collection(LineCollection(seg, colors=rgba, linewidths=0.6))
        axs[0].set_title(f"Measured: {len(prof)} sections", fontsize=8)
        axs[1].set_title(TITLE_B, fontsize=8, pad=6)
        axs[0].set_xlim(-WID_NM / 2, WID_NM / 2)
        axs[1].set_xlim(-xm, xm)
        for ax, lab in zip(axs, "AB"):
            ax.set_xlabel("Distance x across the rod axis (nm)")
            PL.panel_label(ax, lab, x=-0.16, y=1.12)
        axs[0].set_ylabel("Intensity (counts)")
        cb = fig.colorbar(matplotlib.cm.ScalarMappable(norm=norm, cmap=CMAP), ax=axs[1], pad=0.02)
        cb.set_label("s")
        fig.savefig(OUT_DIR / f"glocken_renderer{SUFFIX}.pdf")
        out = PL.save(fig, OUT_DIR / f"glocken_renderer{SUFFIX}.png")
    return out, sig


def figure_check(d, prof, s_meas, law):
    free = np.array([fit_profile(d, y, s) for y, s in zip(prof, s_meas)])
    sg_law = sigma(s_meas, law)
    r_law, B_law = residuals(d, prof, s_meas, sg_law)
    r_free, _ = residuals(d, prof, s_meas, free[:, 0])
    rms_law, rms_free = np.sqrt(np.mean(r_law ** 2, 1)), np.sqrt(np.mean(r_free ** 2, 1))
    norm = Normalize(s_meas.min(), s_meas.max())
    ss = np.linspace(0.02, 1.0, 300)
    with PL.style():
        fig = plt.figure(figsize=(PL.WIDTH["full"], 4.6), constrained_layout=True)
        gs = fig.add_gridspec(2, 6, height_ratios=[1.25, 1])
        a = fig.add_subplot(gs[0, :3])
        a.scatter(s_meas, free[:, 0], s=3, color="0.35", alpha=0.6, lw=0, label="free fit per profile")
        a.plot(ss, sigma(ss, law), color=COLORS[2], lw=1.6, label=sigma_label(law))
        a.plot(ss, ONSET_K * sigma(ss, law), color=COLORS[1], lw=1.0, ls="--", label="transparency starts")
        a.plot(ss, ONSET_K * sigma(ss, law) + RAMP_NM, color=COLORS[1], lw=1.0, ls=":", label="fully transparent")
        a.set_xlabel("s")
        a.set_ylabel("nm")
        a.set_xlim(0, 1)
        a.set_ylim(0, 16)
        a.legend(fontsize=6, frameon=False, loc="upper left")
        PL.panel_label(a, "A", x=-0.16, y=1.08)
        b = fig.add_subplot(gs[0, 3:])
        bins = np.linspace(0, max(rms_law.max(), rms_free.max()), 40)
        b.hist(rms_free, bins=bins, histtype="stepfilled", color="0.85", label=f"free fit: median {np.median(rms_free):.0f}")
        b.hist(rms_law, bins=bins, histtype="step", color=COLORS[2], lw=1.6,
               label=f"renderer: median {np.median(rms_law):.0f}, mean {rms_law.mean():.0f}")
        b.set_xlabel("RMS profile - renderer (counts)")
        b.set_ylabel("Sections")
        b.legend(fontsize=6, frameon=False)
        PL.panel_label(b, "B", x=-0.14, y=1.08)
        order = np.argsort(s_meas)
        picks = [order[max(0, math.ceil(f * len(s_meas)) - 1)] for f in (0.05, 0.25, 0.5, 0.75, 0.95, 1.0)]
        xx = np.linspace(-9, 9, 361)
        for j, i in enumerate(picks):
            ax = fig.add_subplot(gs[1, j])
            ax.plot(d, prof[i], ".", ms=1.8, color="0.3")
            ax.plot(xx, renderer(xx, s_meas[i], sg=sg_law[i], background=B_law[i]), color=CMAP(norm(s_meas[i])), lw=1.5)
            xt = ONSET_K * sg_law[i]
            for v in (-xt, xt):
                ax.axvline(v, color="0.6", lw=0.5, ls="--")
            for v in (-xt - RAMP_NM, xt + RAMP_NM):
                ax.axvline(v, color="0.6", lw=0.5, ls=":")
            ax.set_title(f"s = {s_meas[i]:.2f}, B = {B_law[i]:.0f}\nRMS {rms_law[i]:.0f}", fontsize=6)
            ax.set_xlim(-9, 9)
            ax.set_ylim(0, None)
            ax.tick_params(labelsize=6)
            if j == 0:
                ax.set_ylabel("Intensity (counts)")
                PL.panel_label(ax, "C", x=-0.5, y=1.2)
            if j == 2:
                ax.set_xlabel("x (nm)", fontsize=7)
        out = PL.save(fig, OUT_DIR / f"glocken_renderer_check{SUFFIX}.png")
    return out, rms_law, rms_free, free, B_law


def main():
    global SIGMA_LAW, SUFFIX
    import argparse
    ap = argparse.ArgumentParser(description="bells and renderer figure; optional trial of the opacity settings")
    ap.add_argument("--onset", type=float, default=None, help="alpha starts to fall at this fraction of the peak brightness")
    ap.add_argument("--ramp", type=float, default=None, help="alpha falls from 1 to 0 within this distance (nm)")
    args = ap.parse_args()
    known_answer()
    trial = args.onset is not None or args.ramp is not None
    set_alpha(C.OCC_GLOCKE_ONSET if args.onset is None else args.onset, C.OCC_GLOCKE_RAMP_NM if args.ramp is None else args.ramp)
    data = load()
    d, prof, tab = data["d_nm"], data["profiles"], data["table"]
    s_meas = s_of_peak(tab["peak"].to_numpy(float))
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    fit = fit_sigma_law(d, prof, s_meas)
    if trial:
        SIGMA_LAW = {k: round(v, 4) for k, v in fit.items()}
        SUFFIX = f"_onset{ONSET:.3g}_ramp{RAMP_NM:g}"
    out1, sig = figure_main(d, prof, s_meas)
    out2, rms_law, rms_free, free, B_law = figure_check(d, prof, s_meas, SIGMA_LAW)
    with open(OUT_DIR / f"glocken_renderer_s{SUFFIX}.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["s", "sigma_nm", "transparency_start_nm", "transparent_nm", "peak_counts"])
        for s in sig:
            sg = float(sigma(s))
            w.writerow([f"{s:.4f}", f"{sg:.4f}", f"{ONSET_K * sg:.4f}", f"{ONSET_K * sg + RAMP_NM:.4f}", f"{s * I_MAX:.1f}"])
    summary = {"I_MAX": I_MAX, "ONSET": ONSET, "RAMP_NM": RAMP_NM, "SIGMA_LAW_used": SIGMA_LAW, "sigma_law_refit": fit,
               "rms_law": {"median": float(np.median(rms_law)), "mean": float(rms_law.mean())},
               "rms_free_fit": {"median": float(np.median(rms_free)), "mean": float(rms_free.mean())},
               "sigma_free_nm": {"median": float(np.median(free[:, 0])), "p10": float(np.percentile(free[:, 0], 10)),
                                 "p90": float(np.percentile(free[:, 0], 90))},
               "background_law": {"median": float(np.median(B_law)), "p10": float(np.percentile(B_law, 10)),
                                  "p90": float(np.percentile(B_law, 90))},
               "transparent_from_to_nm_at_s_min_max": [[float(ONSET_K * sigma(v)), float(ONSET_K * sigma(v) + RAMP_NM)]
                                                       for v in (s_meas.min(), s_meas.max())],
               "s_range": [float(s_meas.min()), float(s_meas.max())]}
    (OUT_DIR / f"glocken_renderer_fit{SUFFIX}.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
    print(json.dumps(summary, indent=1))
    print("figures:", out1, out2)


if __name__ == "__main__":
    main()
