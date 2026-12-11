"""
Rendered image 013 for all variants of the start of the transparency (user, 2026-12-02: "könntest du mir das gerenderte Bild aller
Varianten zeigen - also Varianten von dem Beginn der Transparenz").

Reads the results of scripts/reconstruction/occlusion_reconstruction.py (OCC_OUT / <variant>: rendered.npy, observed.npy, sd.npy,
summary.json); nothing is fitted here. Variants (all with s fitted along every rod on the whole image):
  cut                       no transparency: profile cut at 9 nm, topmost rod only, no background (first version, 2026-12-02)
  alpha_onset0.333_ramp3    transparent from 1/3 of the rod's peak brightness, linearly to 0 within 3 nm (trial)
  alpha_onset0.5_ramp2      from 1/2, within 2 nm
  alpha                     from 2/3, within 3 nm (config.py, decided by user 2026-12-02)
Rows: measured, then the variants; columns: whole image, zoom (same window as okklusion_bild.png), residual / noise sd in the zoom.

Run:  .venv\\Scripts\\python.exe examples\\Methodenteil_Bilder\\transparenz_varianten.py
Output: OUTPUT_ROOT / "Methodenteil_Bilder" / transparenz_varianten.png and .pdf
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from hydrosim import config as C
from hydrosim import plotting as PL

OUT_DIR = Path(C.OUTPUT_ROOT) / "Methodenteil_Bilder"
VARIANTS = (("cut", "no transparency (cut at 9 nm)"),
            ("alpha_onset0.333_ramp3", "transparent from 1/3, 3 nm"),
            ("alpha_onset0.5_ramp2", "transparent from 1/2, 2 nm"),
            ("alpha", "transparent from 2/3, 3 nm (current)"))
ZOOM = (300, 600, 370)          # y0, x0, size (px), as fig_image of occlusion_reconstruction.py


def main():
    root = Path(C.OCC_OUT)
    obs = np.load(root / "alpha" / "observed.npy")
    sd = np.load(root / "alpha" / "sd.npy")
    px = json.loads((root / "alpha" / "summary.json").read_text(encoding="utf-8"))["pixel_nm"]
    rows = [("measured", None, obs)]
    for folder, label in VARIANTS:
        f = root / folder
        if not (f / "rendered.npy").exists():
            print("missing:", f)
            continue
        S = json.loads((f / "summary.json").read_text(encoding="utf-8"))
        rows.append((label, S["chi2_per_pix"], np.load(f / "rendered.npy")))
    y0, x0, n = ZOOM
    vmax = np.percentile(obs, 99.8)
    h, w = obs.shape
    with PL.style():
        fig, axs = plt.subplots(len(rows), 3, figsize=(PL.WIDTH["full"], 1.72 * len(rows)), constrained_layout=True,
                                gridspec_kw={"width_ratios": [w / h, 1, 1]})
        for r, (label, chi2, img) in enumerate(rows):
            axs[r, 0].imshow(img, cmap="gray", vmin=0, vmax=vmax, interpolation="nearest")
            axs[r, 0].add_patch(plt.Rectangle((x0, y0), n, n, fill=False, ec="#D98C3D", lw=0.6))
            axs[r, 1].imshow(img[y0:y0 + n, x0:x0 + n], cmap="gray", vmin=0, vmax=vmax, interpolation="nearest")
            if chi2 is None:
                axs[r, 2].set_axis_off()
                axs[r, 2].text(0.5, 0.5, "residual / noise sd\n(rows below)", ha="center", va="center", fontsize=7,
                               transform=axs[r, 2].transAxes)
            else:
                res = ((obs - img) / sd)[y0:y0 + n, x0:x0 + n]
                im = axs[r, 2].imshow(res, cmap="RdBu_r", vmin=-6, vmax=6, interpolation="nearest")
            title = label if chi2 is None else f"{label},  " + r"$\chi^2$/pixel " + f"{chi2:.2f}"
            axs[r, 0].set_title(title, fontsize=7, loc="left")
            for ax in axs[r]:
                ax.set_xticks([])
                ax.set_yticks([])
            PL.panel_label(axs[r, 0], "ABCDEFG"[r], x=-0.07, y=1.18)
        PL.scalebar(axs[0, 0], 100 / px, "100 nm")
        PL.scalebar(axs[0, 1], 50 / px, "50 nm")
        fig.colorbar(im, ax=axs[1:, 2], shrink=0.5, pad=0.02).set_label("(measured - simulated) / sd")
        fig.savefig(OUT_DIR / "transparenz_varianten.pdf")
        out = PL.save(fig, OUT_DIR / "transparenz_varianten.png")
    print("figure:", out)


if __name__ == "__main__":
    main()
