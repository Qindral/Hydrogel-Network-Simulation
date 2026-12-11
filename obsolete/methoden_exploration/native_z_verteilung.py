"""
Native depth distribution of image 20mg_50nm_500kx_013 (user, 2026-12-02: "Berechne nun die native z verteilung aus dem 13 Bild",
"stelle diese grafisch dar"), with the renderer of glocken_renderer.py as corrected on 2026-12-02 (occlusion instead of addition,
profile cut at 9 nm, s dimensionless in (0, 1]).

"Native" here: the dimensionless parameter s = peak / I_MAX read directly from the image on the rod axes, with no reconstruction fit
and no mapping s -> z in nm (the renderer only gives brightness; s -> z is a separate, open step). Under occlusion the brightness on
the axis of the topmost rod is that rod's own peak, so the measured peak is used as it is (no edge level subtracted, no addition).

Positions: the scan of profile_sections.py (2026-11-25), i.e. every automatic centre line of the whole-image fit C1_cylinder
(773 lines + 30 phase-C rods, unbinned image, 0.5396 nm/px), every 1 nm along the rod, at least 8 nm from the rod ends and with the
10 x 18 nm section completely inside the image. peak = maximum of the section profile (averaged over 10 nm along the rod) within
|d| <= 1 nm. Two sets: all positions, and "free" positions (no other centre line within FREE_NM). Where two rods cross, the brightness
belongs to the upper one only, so the lower rod gets the upper rod's s there: the free set avoids this.

The scan cache (1 GB with all profiles) is read once and reduced to native_z_scan.npz next to the figure.

Run:  .venv\\Scripts\\python.exe examples\\Methodenteil_Bilder\\native_z_verteilung.py
Output: OUTPUT_ROOT / "Methodenteil_Bilder" / native_z_verteilung.png (600 dpi), native_z_verteilung.csv (histogram),
        native_z_verteilung.json (quantiles).
"""
from __future__ import annotations

import csv
import json
import pickle
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import Normalize

from hydrosim import config as C
from hydrosim import plotting as PL
from hydrosim.recon import pipeline as PP

import glocken_renderer as G

SCAN = Path(C.ROD_OUT) / "profile_sections_10x18" / "scan_cache.pkl"
OUT_DIR = G.OUT_DIR
COMPACT = OUT_DIR / "native_z_scan.npz"
FREE_NM = 4.5               # PROPOSED, not approved (= FILL_NEAR_NM of profile_sections.py)
BIN = 0.02                  # histogram bin width of s (display only)
KEYS = ("k", "rod_id", "s0_nm", "x_px", "y_px", "peak", "edge", "contrast", "dmin_nm")


def scan():
    if COMPACT.exists():
        z = np.load(COMPACT)
        return {k: z[k] for k in KEYS}
    rows = pickle.load(open(SCAN, "rb"))
    d = {k: np.array([r[k] for r in rows], float) for k in KEYS}
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(COMPACT, **d)
    return d


def quantiles(v):
    q = np.percentile(v, [5, 25, 50, 75, 95])
    return {"n": int(len(v)), "mean": float(v.mean()), "sd": float(v.std()), "p5": q[0], "p25": q[1], "median": q[2], "p75": q[3],
            "p95": q[4], "min": float(v.min()), "max": float(v.max())}


def main():
    G.known_answer()
    S = scan()
    free = S["dmin_nm"] >= FREE_NM
    s = G.s_of_peak(S["peak"])
    assert s.max() <= 1.0 + 1e-9, "I_MAX must be the largest axis peak"
    stats = {"all": quantiles(s), "free": quantiles(s[free]), "n_rods": int(len(np.unique(S["k"]))), "I_MAX": G.I_MAX,
             "free_nm": FREE_NM}
    img, meta = PP.load_image(C.ROD_IMAGE)
    px = float(meta["pixel_nm"])
    edges = np.arange(0.0, 1.0 + BIN / 2, BIN)
    n_all, _ = np.histogram(s, edges)
    n_free, _ = np.histogram(s[free], edges)
    norm = Normalize(0, 1)
    with PL.style():
        fig = plt.figure(figsize=(PL.WIDTH["full"], 2.9), constrained_layout=True)
        gs = fig.add_gridspec(1, 2, width_ratios=[1.45, 1])
        ax = fig.add_subplot(gs[0])
        ax.imshow(img, cmap="gray", interpolation="nearest")
        o = np.argsort(s)
        ax.scatter(S["x_px"][o], S["y_px"][o], c=s[o], cmap=G.CMAP, norm=norm, s=0.15, lw=0, rasterized=True)
        ax.set_axis_off()
        PL.scalebar(ax, 100 / px, "100 nm")
        PL.panel_label(ax, "A", x=-0.03, y=1.06)
        cb = fig.colorbar(matplotlib.cm.ScalarMappable(norm=norm, cmap=G.CMAP), ax=ax, pad=0.01, shrink=0.85)
        cb.set_label("s")
        hb = fig.add_subplot(gs[1])
        mid = 0.5 * (edges[1:] + edges[:-1])
        hb.bar(mid, n_all, width=BIN, color=G.CMAP(norm(mid)), lw=0, label=f"all positions ({len(s)})")
        hb.step(edges[:-1], n_free, where="post", color="k", lw=0.8, label=f"free, no line within {FREE_NM:g} nm ({int(free.sum())})")
        hb.axvline(stats["all"]["median"], color="0.3", lw=0.7)
        hb.axvline(stats["free"]["median"], color="0.3", ls="--", lw=0.7)
        hb.set_xlim(0, 1)
        hb.set_ylim(0, 1.3 * n_all.max())
        hb.set_xlabel("s = peak / $I_{\\max}$")
        hb.set_ylabel("Positions (1 nm steps)")
        hb.set_title(f"median {stats['all']['median']:.2f} (all), {stats['free']['median']:.2f} (free)", fontsize=7)
        hb.legend(fontsize=6, frameon=False, loc="upper left")
        PL.panel_label(hb, "B", x=-0.2, y=1.06)
        out = PL.save(fig, OUT_DIR / "native_z_verteilung.png")
    with open(OUT_DIR / "native_z_verteilung.csv", "w", newline="", encoding="utf-8") as fh:
        wr = csv.writer(fh)
        wr.writerow(["s_lo", "s_hi", "n_all", "n_free"])
        for i in range(len(edges) - 1):
            wr.writerow([f"{edges[i]:.2f}", f"{edges[i + 1]:.2f}", int(n_all[i]), int(n_free[i])])
    (OUT_DIR / "native_z_verteilung.json").write_text(json.dumps(stats, indent=1), encoding="utf-8")
    print(f"{len(s)} positions on {stats['n_rods']} centre lines, I_MAX {G.I_MAX:.0f} counts")
    for k in ("all", "free"):
        q = stats[k]
        print(f"{k:4s}: n {q['n']:6d}  median {q['median']:.3f}  p5-p95 {q['p5']:.3f}-{q['p95']:.3f}  mean {q['mean']:.3f} ± {q['sd']:.3f}"
              f"  min {q['min']:.3f}")
    print("figure:", out)


if __name__ == "__main__":
    main()
