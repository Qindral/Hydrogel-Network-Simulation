"""
Thickness and shape of a fibril in the two renderers against the 400 measured cross-section profiles of image 013
(user, 2026-12-03: "mir scheint, dass der Renderer unterschiedliche Dicken benutzt, und die Form der Fibrillen auch unterschiedlich ist").

  V1 (page 01, recon/model.py "lin", Gaussian stroke): emission A g, opacity g, g = exp(-d^2 / 2 sigma^2), sigma^2 = sigma0^2 + (k z)^2
     with sigma0 = 4.2224 nm, k = 2.6e-7 (crop_1.json of RECON_OUT): one rod over the background B is I = A g + (1 - g) B, the width
     does not depend on the depth.
  now (occlusion renderer, OCC_*): I = alpha C + (1 - alpha) B, C = s I_max exp(-d^2 / 2 sigma(s)^2), sigma(s) = sigma0 + k s^g,
     alpha = 1 up to 2/3 of the peak, then linear to 0 within 3 nm (glocken_renderer.renderer).
For every measured profile (profile_glocken_daten via glocken_renderer.load): amplitude = measured peak in both models, background B
of the profile solved exactly. Relative RMS = RMS / peak. Shape alone: the same with sigma free per profile in each model.
Output: OUTPUT_ROOT/Methodenteil_Bilder/profil_v1_vs_jetzt.png/.pdf/.json
"""
from __future__ import annotations

import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import least_squares

from hydrosim import plotting as PL

import glocken_renderer as G

SIGMA_V1 = 4.2224                     # from RECON_OUT/crop_1.json (renderer sigma0, V1 = page 01); k ~ 0
COLORS = ("#293B88", "#183B99", "#D98C3D", "#A6672D")


def v1_model(d, peak, sg, B):
    g = np.exp(-0.5 * (d / sg) ** 2)
    return peak * g + (1 - g) * B


def v1_fit(d, y, peak, sg):
    g = np.exp(-0.5 * (d / sg) ** 2)
    w = 1 - g
    B = np.sum(w * (y - peak * g)) / max(np.sum(w * w), 1e-12)
    return y - v1_model(d, peak, sg, B)


def main():
    data = G.load()
    d, prof, tab = data["d_nm"], data["profiles"], data["table"]
    peak = tab["peak"].to_numpy(float)
    s = G.s_of_peak(peak)
    rel = {"V1": [], "now": [], "V1_free": [], "now_free": []}
    sig_free = {"V1": [], "now": []}
    for y, p, si in zip(prof, peak, s):
        rel["V1"].append(np.sqrt(np.mean(v1_fit(d, y, p, SIGMA_V1) ** 2)) / p)
        r, _ = G.residuals(d, y[None, :], np.array([si]), np.array([G.sigma(si)]))
        rel["now"].append(np.sqrt(np.mean(r ** 2)) / p)
        f1 = least_squares(lambda q: v1_fit(d, y, p, q[0]), [4.0], bounds=([0.3], [60.0]))
        sig_free["V1"].append(float(f1.x[0])); rel["V1_free"].append(np.sqrt(np.mean(f1.fun ** 2)) / p)
        sg, _ = G.fit_profile(d, y, si)
        r, _ = G.residuals(d, y[None, :], np.array([si]), np.array([sg]))
        sig_free["now"].append(sg); rel["now_free"].append(np.sqrt(np.mean(r ** 2)) / p)
    rel = {k: np.array(v) for k, v in rel.items()}
    sig_free = {k: np.array(v) for k, v in sig_free.items()}
    edges = np.quantile(s, np.linspace(0, 1, 6))
    bins = np.clip(np.digitize(s, edges[1:-1]), 0, 4)
    out = {"n_profiles": int(len(s)), "sigma_V1_nm": SIGMA_V1, "sigma_law_now": G.SIGMA_LAW,
           "rel_rms_median": {k: float(np.median(v)) for k, v in rel.items()},
           "rel_rms_median_by_s_quintile": {k: [float(np.median(v[bins == b])) for b in range(5)] for k, v in rel.items()},
           "s_quintile_edges": edges.tolist(),
           "sigma_free_median_by_s_quintile": {k: [float(np.median(v[bins == b])) for b in range(5)] for k, v in sig_free.items()},
           "fwhm_now_at_s": {f"{q:g}": float(2 * np.sqrt(2 * np.log(2)) * G.sigma(q)) for q in (0.2, 0.5, 0.8, 1.0)},
           "fwhm_V1_nm": float(2 * np.sqrt(2 * np.log(2)) * SIGMA_V1)}
    (G.OUT_DIR / "profil_v1_vs_jetzt.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))
    with PL.style():
        fig, axs = plt.subplots(1, 3, figsize=(PL.WIDTH["full"], 2.5), constrained_layout=True)
        a = axs[0]
        x = np.linspace(d.min(), d.max(), 300)
        for q, ls in ((0.1, ":"), (0.5, "--"), (0.9, "-")):
            i = int(np.argmin(np.abs(s - np.quantile(s, q))))
            y, p, si = prof[i], peak[i], s[i]
            a.plot(d, y / G.I_MAX, "o", ms=1.6, color="0.45")
            r, B = G.residuals(d, y[None, :], np.array([si]), np.array([G.sigma(si)]))
            a.plot(x, G.renderer(x, si, background=float(B[0])) / G.I_MAX, ls=ls, color=COLORS[2])
            g = np.exp(-0.5 * (d / SIGMA_V1) ** 2); w = 1 - g
            Bv = np.sum(w * (y - p * g)) / np.sum(w * w)
            a.plot(x, v1_model(x, p, SIGMA_V1, Bv) / G.I_MAX, ls=ls, color=COLORS[0])
        a.set_xlabel("distance from the axis (nm)"); a.set_ylabel(r"$I / I_\mathrm{max}$")
        a.plot([], [], "o", ms=2, color="0.45", label="measured"); a.plot([], [], color=COLORS[2], label="now")
        a.plot([], [], color=COLORS[0], label="V1"); a.legend(fontsize=5, frameon=False)
        b = axs[1]
        mid = 0.5 * (edges[1:] + edges[:-1])
        for k, col, ls, lab in (("V1", COLORS[0], "-", r"V1, $\sigma$ = 4.22 nm"), ("now", COLORS[2], "-", r"now, $\sigma(s)$"),
                                ("V1_free", COLORS[0], "--", r"V1 shape, $\sigma$ free"), ("now_free", COLORS[2], "--", r"now shape, $\sigma$ free")):
            b.plot(mid, [100 * np.median(rel[k][bins == j]) for j in range(5)], ls=ls, marker="o", ms=2.5, color=col, label=lab)
        b.set_xlabel("brightness s (quintiles)"); b.set_ylabel("RMS / peak (%)"); b.set_ylim(bottom=0); b.legend(fontsize=5, frameon=False)
        c = axs[2]
        c.scatter(s, sig_free["V1"], s=2, color=COLORS[0], alpha=0.5, lw=0, label=r"free $\sigma$, V1 shape")
        c.scatter(s, sig_free["now"], s=2, color=COLORS[2], alpha=0.5, lw=0, label=r"free $\sigma$, now shape")
        ss = np.linspace(s.min(), s.max(), 100)
        c.plot(ss, G.sigma(ss), color=COLORS[3], label=r"law now $\sigma(s)$")
        c.axhline(SIGMA_V1, color=COLORS[1], ls="--", label="V1: 4.22 nm")
        c.set_xlabel("brightness s"); c.set_ylabel(r"$\sigma$ (nm)"); c.set_ylim(0, 14); c.legend(fontsize=5, frameon=False)
        for ax, l in zip(axs, "ABC"):
            PL.panel_label(ax, l, x=-0.22, y=1.06)
        fig.savefig(G.OUT_DIR / "profil_v1_vs_jetzt.pdf")
        print(PL.save(fig, G.OUT_DIR / "profil_v1_vs_jetzt.png"))


if __name__ == "__main__":
    main()
