"""
Occlusion instead of addition (user, 2026-12-02): "Die Helligkeit der Fasern kann sich über z nicht addieren ... immer nur die
oberste Faser darf ihr komplettes Profil zeigen"; "Die Ränder werden nicht dunkler, sondern transparenter ... es ist beides ... bei
der Hälfte Helligkeitsverlust fällt die Transparenz von 1 auf 0 innerhalb von 2 nm linear ab".

Renderer: hydrosim.recon.occlusion_full.AlphaScene (hard order) with the bell of the Gauss Simulation (OCC_GLOCKE_*, since 2026-12-10;
before OCC_SIGMA_LAW / OCC_ALPHA_*): brightness C = s I_max exp(-1/2 (d / sigma(s))^2), opacity alpha = 1 up to OCC_GLOCKE_ONSET of the
peak (8 nm), then linearly to 0 within OCC_GLOCKE_RAMP_NM (2 nm); "over" compositing from the topmost rod (largest s) down to the
background B. Comparison: the old addition (sum of the full Gaussian profiles C over B).

Three scenes on a constant background B = BG (to show the transparency), each addition vs occlusion and a line profile across:
  A crossing, s = 0.9 over s = 0.5;  B two parallel rods 10 nm apart, s = 0.8 and 0.5;  C two parallel rods 10 nm apart, both 0.6.

Run:  .venv\\Scripts\\python.exe scripts\\grafiken_methoden\\verdeckung_demo.py
Output: OUTPUT_ROOT / "Methodenteil_Bilder" / verdeckung_demo.png
"""
from __future__ import annotations

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import torch

from hydrosim import config as C
from hydrosim import plotting as PL
from hydrosim.recon import occlusion_full as OF

import glocken_renderer as G

PX = 0.25             # pixel of the demonstration (nm)
N = 241               # 60 nm field
BG = 8000.0           # background of the demonstration (counts), of the order of the image between the rods


def scene(lines_nm):
    lines = [np.asarray(l, float) / PX + (N - 1) / 2 for l in lines_nm]
    return OF.AlphaScene((N, N), lines, PX, C.OCC_GLOCKE_SIGMA_LAW, C.OCC_GLOCKE_ONSET, C.OCC_GLOCKE_RAMP_NM, 0.1, ((np.inf, 2),), 1e3)


def images(lines_nm, s_rods):
    sc = scene(lines_nm)
    s_k = torch.as_tensor(np.repeat(s_rods, 2), dtype=OF.DT)
    occ = sc.render_alpha(s_k, torch.full(sc.bg_shape, BG, dtype=OF.DT), C.OCC_I_MAX).numpy().reshape(N, N)
    s_e, c_e, _ = sc.terms(s_k, C.OCC_I_MAX)
    add = np.full(N * N, BG)
    np.add.at(add, sc.pix.numpy(), c_e.numpy())
    return add.reshape(N, N), occ, sc


def known_answer():
    """Single rod: the centre column equals alpha C + (1 - alpha) B of glocken_renderer; the occlusion image is never brighter
    than the brightest rod or the background."""
    add, occ, sc = images([[(-30, 0), (30, 0)]], [0.6])
    y = (np.arange(N) - (N - 1) / 2) * PX
    ref = G.renderer(y, 0.6, background=BG)
    assert np.abs(occ[:, (N - 1) // 2] - ref).max() < 5e-4 * C.OCC_I_MAX
    add, occ, sc = images([[(-30, 0), (30, 0)], [(-12, -30), (12, 30)]], [0.5, 0.9])
    assert occ.max() <= max(0.9 * C.OCC_I_MAX, BG) + 1e-6


def main():
    known_answer()
    scenes = [("crossing, s = 0.9 over 0.5", [[(-30, 0), (30, 0)], [(-12, -30), (12, 30)]], [0.5, 0.9], -15.0),
              ("parallel, 10 nm apart, s = 0.8 and 0.5", [[(-30, -5), (30, -5)], [(-30, 5), (30, 5)]], [0.8, 0.5], 0.0),
              ("parallel, 10 nm apart, both s = 0.6", [[(-30, -5), (30, -5)], [(-30, 5), (30, 5)]], [0.6, 0.6], 0.0)]
    ext = (N - 1) / 2 * PX
    vmax = C.OCC_I_MAX * 1.25
    with PL.style():
        fig, axs = plt.subplots(3, 3, figsize=(PL.WIDTH["full"], 6.3), constrained_layout=True)
        for r, (title, lines, s, xcut) in enumerate(scenes):
            add, occ, _ = images(lines, s)
            j = int(round(xcut / PX + (N - 1) / 2))
            for c, (img, lab) in enumerate(((add, "addition (old)"), (occ, "transparent edges, occlusion (new)"))):
                ax = axs[r, c]
                im = ax.imshow(img, cmap="gray", vmin=0, vmax=vmax, origin="lower", extent=[-ext, ext, -ext, ext])
                ax.axvline(xcut, color=G.COLORS[2], lw=0.6, ls="--")
                ax.set_title(lab, fontsize=7)
                ax.set_xticks([])
                ax.set_yticks([])
                if c == 0:
                    ax.set_ylabel(title, fontsize=7)
            y = (np.arange(N) - (N - 1) / 2) * PX
            ax = axs[r, 2]
            ax.plot(y, add[:, j], color="0.45", ls="--", lw=1.0, label="addition")
            ax.plot(y, occ[:, j], color=G.COLORS[2], lw=1.5, label="occlusion")
            ax.axhline(BG, color="0.7", lw=0.5, ls=":")
            ax.set_xlim(-ext, ext)
            ax.set_ylim(0, vmax)
            ax.set_xlabel("y along the dashed line (nm)", fontsize=7)
            ax.set_ylabel("Intensity (counts)", fontsize=7)
            ax.tick_params(labelsize=6)
            if r == 0:
                ax.legend(fontsize=6, frameon=False)
            PL.panel_label(axs[r, 0], "ABC"[r], x=-0.25, y=1.08)
        fig.colorbar(im, ax=axs[:, :2], shrink=0.6, pad=0.02).set_label("Intensity (counts)")
        out = PL.save(fig, G.OUT_DIR / "verdeckung_demo.png")
    print("known-answer checks passed; figure:", out)


if __name__ == "__main__":
    main()
