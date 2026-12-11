"""
XY picture and final rendering of the occlusion fit with joined rods and fitted lateral positions (user, 2026-12-02: "könntest du xy
Bild und das finale Rendern zeigen").

Reads OCC_OUT / <folder> of scripts/reconstruction/occlusion_reconstruction.py --join-xy (default alpha_join_xy_bgzero: gaps <= 15 nm
joined, bridge within 15 deg, background 0, all decided by user 2026-12-02); nothing is fitted.
  A  whole image with the final (shifted, joined) centre lines; bridges of the joins in cyan
  B  zoom: original automatic centre lines (white, dashed) and the final ones (orange)
  C  distribution of the lateral shift |delta| at the knots (limit OCC_SHIFT_MAX_NM dashed)
  D  final rendering, whole image;  E  zoom;  F  residual / noise sd in the zoom

Run:  .venv\\Scripts\\python.exe examples\\Methodenteil_Bilder\\xy_und_rendering.py [--folder alpha_join_xy_bgzero]
Output: OUTPUT_ROOT / "Methodenteil_Bilder" / xy_und_rendering_<folder>.png/.pdf
"""
from __future__ import annotations

import argparse
import json
import pickle
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import LineCollection

from hydrosim import config as C
from hydrosim import plotting as PL

import glocken_renderer as G

ZOOM = (300, 600, 370)          # y0, x0, size (px), as okklusion_bild.png


def original_lines():
    st = pickle.load(open(Path(C.ROD_OUT) / "runs" / "C1_cylinder" / "state.pkl", "rb"))
    raw = pickle.load(open(st["line_source"], "rb"))
    f = st["bin"]
    lines = [np.asarray(raw[i], float) for i in list(st["ids"])[:st["n_original"]]]
    lines += [(np.asarray(xy, float) + 0.5) * f - 0.5 for _, xy in st["extra"]]
    return dict(zip([int(i) for i in st["ids"]], lines))


def main():
    ap = argparse.ArgumentParser(description="XY picture and final rendering")
    ap.add_argument("--folder", default="alpha_join_xy_bgzero")
    args = ap.parse_args()
    d = Path(C.OCC_OUT) / args.folder
    S = json.loads((d / "summary.json").read_text(encoding="utf-8"))
    rods = json.loads((d / "rods.json").read_text(encoding="utf-8"))
    obs = np.load(d / "observed.npy")
    sim = np.load(d / "rendered.npy")
    sd = np.load(d / "sd.npy")
    px = S["pixel_nm"]
    orig = original_lines()
    h, w = obs.shape
    y0, x0, n = ZOOM
    vmax = np.percentile(obs, 99.8)
    final = [np.column_stack([r["x_nm"], r["y_nm"]]) / px for r in rods]
    bridges = []
    for i_id, ei, j_id, ej, gap, ang in S.get("joins", []):
        a, b = orig[i_id], orig[j_id]
        bridges.append(np.array([a[-1] if ei else a[0], b[-1] if ej else b[0]]))
    if "translation_nm" in rods[0]:                         # rigid translations: |dx| and |dy| of every rod
        shifts = np.abs(np.concatenate([r["translation_nm"] for r in rods]))
    else:
        shifts = np.abs(np.concatenate([r.get("shift_knots_nm", []) for r in rods]))
    with PL.style():
        fig = plt.figure(figsize=(PL.WIDTH["full"], 4.6), constrained_layout=True)
        gs = fig.add_gridspec(2, 3, width_ratios=[w / h, 1, 1])
        a = fig.add_subplot(gs[0, 0])
        a.imshow(obs, cmap="gray", vmin=0, vmax=vmax, interpolation="nearest")
        a.add_collection(LineCollection(final, colors=G.COLORS[2], linewidths=0.35))
        if bridges:
            a.add_collection(LineCollection(bridges, colors="#00d0ff", linewidths=1.4))
        a.add_patch(plt.Rectangle((x0, y0), n, n, fill=False, ec="w", lw=0.6))
        a.set_title(f"final centre lines, {S['n_joins']} joins (cyan)", fontsize=7, loc="left")
        PL.scalebar(a, 100 / px, "100 nm")
        b = fig.add_subplot(gs[0, 1])
        b.imshow(obs[y0:y0 + n, x0:x0 + n], cmap="gray", vmin=0, vmax=vmax, interpolation="nearest",
                 extent=[x0 - 0.5, x0 + n - 0.5, y0 + n - 0.5, y0 - 0.5])
        b.add_collection(LineCollection(list(orig.values()), colors="w", linewidths=0.6, linestyles=(0, (2, 1.5))))
        b.add_collection(LineCollection(final, colors=G.COLORS[2], linewidths=0.8))
        if bridges:
            b.add_collection(LineCollection(bridges, colors="#00d0ff", linewidths=1.6))
        b.set_xlim(x0 - 0.5, x0 + n - 0.5)
        b.set_ylim(y0 + n - 0.5, y0 - 0.5)
        b.set_title("white: automatic, orange: fitted", fontsize=7, loc="left")
        c = fig.add_subplot(gs[0, 2])
        c.hist(shifts, bins=np.linspace(0, C.OCC_SHIFT_MAX_NM * 1.02, 31), color=G.COLORS[1])
        c.axvline(C.OCC_SHIFT_MAX_NM, color="0.4", ls="--", lw=0.8)
        c.set_xlabel(r"$|dx|, |dy|$ of the rods (nm)" if "translation_nm" in rods[0] else r"lateral shift $|\delta|$ at the knots (nm)")
        c.set_ylabel("Rods (x and y)" if "translation_nm" in rods[0] else "Knots")
        c.set_title(f"median {np.median(shifts):.2f} nm, at the limit {np.mean(shifts > 0.98 * C.OCC_SHIFT_MAX_NM) * 100:.0f} %",
                    fontsize=7)
        dd = fig.add_subplot(gs[1, 0])
        dd.imshow(sim, cmap="gray", vmin=0, vmax=vmax, interpolation="nearest")
        dd.add_patch(plt.Rectangle((x0, y0), n, n, fill=False, ec="w", lw=0.6))
        dd.set_title(f"final rendering, background {S.get('bg_mode', 'free')}, " + r"$\chi^2$/pixel " + f"{S['chi2_per_pix']:.2f}",
                     fontsize=7, loc="left")
        e = fig.add_subplot(gs[1, 1])
        e.imshow(sim[y0:y0 + n, x0:x0 + n], cmap="gray", vmin=0, vmax=vmax, interpolation="nearest")
        e.set_title("final rendering (zoom)", fontsize=7, loc="left")
        f = fig.add_subplot(gs[1, 2])
        im = f.imshow(((obs - sim) / sd)[y0:y0 + n, x0:x0 + n], cmap="RdBu_r", vmin=-6, vmax=6, interpolation="nearest")
        f.set_title("residual / noise sd (zoom)", fontsize=7, loc="left")
        fig.colorbar(im, ax=f, shrink=0.8, pad=0.02)
        for ax in (a, b, dd, e, f):
            ax.set_xticks([])
            ax.set_yticks([])
        for ax, lab in zip((a, b, c, dd, e, f), "ABCDEF"):
            PL.panel_label(ax, lab, x=-0.08, y=1.12)
        stem = f"xy_und_rendering_{args.folder}"
        fig.savefig(G.OUT_DIR / f"{stem}.pdf")
        out = PL.save(fig, G.OUT_DIR / f"{stem}.png")
    print("figure:", out)


if __name__ == "__main__":
    main()
