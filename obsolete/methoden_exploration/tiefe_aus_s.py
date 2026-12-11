"""
Depth distribution of the fibrils of image 013 before and after the conversion s -> z (user, 2026-12-02: "jetzt genau die Umrechnung
ist besser als Z. Mit dem z = 6,0 - 17,0 ln s. Und zeige mir Tiefenverteilung der Fasern vor und nach dem an").

Input: the occlusion fit of the whole image with transparency from 2/3 (OCC_OUT / alpha / rods.json: s along every rod in 1 nm steps)
and its start values (s from the axis brightness, OCC_OUT / alpha: not stored -> recomputed here with occlusion_full.s_init).
Conversion: z = a - lam ln s (OCC_Z_MAP, decided by user 2026-12-02; nm, larger = deeper, frame of V1: 0 = highest centre-line point).
For s -> 0 the depth diverges; s is clipped at S_MIN (PROPOSED) and the clipped length is counted.
Reference: the V1 depth (C1_cylinder) of the same rods at the same fractions of the length (vergleich_v1_okklusion.v1_depth).

Figure: A distribution of s (before the conversion; fit and start), B distribution of z (after; fit, start and V1), C map of the rods
coloured by z, D 3D view with height = -z (nm). Weights: rod length (1 nm steps).
Also writes OCC_OUT / alpha / rods_z.json (x, y, z in nm per rod) for the 3D network.

Run:  .venv\\Scripts\\python.exe examples\\Methodenteil_Bilder\\tiefe_aus_s.py
Output: OUTPUT_ROOT / "Methodenteil_Bilder" / tiefe_aus_s.png/.pdf, tiefe_aus_s.json; OCC_OUT / alpha / rods_z.json
"""
from __future__ import annotations

import json
import pickle
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import LineCollection
from matplotlib.colors import Normalize
from mpl_toolkits.mplot3d.art3d import Line3DCollection
from scipy import ndimage as ndi

from hydrosim import config as C
from hydrosim import plotting as PL
from hydrosim.recon import occlusion_full as OF
from hydrosim.recon import rod_protocol as RP

import glocken_renderer as G
import vergleich_v1_okklusion as V

OCC_DIR = Path(C.OCC_OUT) / "alpha"
S_MIN = 0.02                 # PROPOSED: lower clip of s for the conversion (z(0.02) = a + 3.91 lam); 0.02 = the bound used in the summaries


def z_of_s(s):
    return C.OCC_Z_MAP["a_nm"] - C.OCC_Z_MAP["lam_nm"] * np.log(np.clip(np.asarray(s, float), S_MIN, 1.0))


def known_answer():
    assert abs(z_of_s(1.0) - C.OCC_Z_MAP["a_nm"]) < 1e-12
    assert abs(z_of_s(np.exp(-1.0)) - (C.OCC_Z_MAP["a_nm"] + C.OCC_Z_MAP["lam_nm"])) < 1e-9
    assert z_of_s(1e-9) == z_of_s(S_MIN)


def start_values(px):
    """s at 1 nm steps along every rod from the start values of the fit (axis brightness), same scene as the fit."""
    st = RP.load_state(V.V1_DIR / "state.pkl")
    raw = pickle.load(open(st["line_source"], "rb"))
    f = st["bin"]
    lines = [np.asarray(raw[i], float) for i in list(st["ids"])[:st["n_original"]]]
    lines += [(np.asarray(xy, float) + 0.5) * f - 0.5 for _, xy in st["extra"]]
    img = np.load(OCC_DIR / "observed.npy").astype(float)
    sc = OF.Scene(img.shape, lines, px, 1.0, C.OCC_SAMPLE_NM, C.RECON_KNOTS_BY_LENGTH_NM)     # geometry only (knots, samples)
    s0 = OF.s_init(sc, ndi.gaussian_filter(img, 1.0), C.OCC_I_MAX)
    out = []
    for r in range(len(lines)):
        p, s = sc.samples[r]
        kk = s0[sc.knot0[r]:sc.knot0[r] + sc.nk[r]]
        stp = max(int(round(1.0 / C.OCC_SAMPLE_NM)), 1)
        sel = np.r_[np.arange(0, len(s), stp), len(s) - 1]
        out.append(np.interp(s[sel], np.linspace(0, sc.L[r], sc.nk[r]), kk))
    return out, st


def main():
    known_answer()
    S = json.loads((OCC_DIR / "summary.json").read_text(encoding="utf-8"))
    px = S["pixel_nm"]
    rods = json.loads((OCC_DIR / "rods.json").read_text(encoding="utf-8"))
    s_start, st = start_values(px)
    v1 = V.v1_depth(st, px)
    s_fit, z_v1, segs, segs3, cz = [], [], [], [], []
    rods_z = []
    for k, r in enumerate(rods):
        x, y, s = (np.asarray(r[q], float) for q in ("x_nm", "y_nm", "s"))
        a = np.concatenate([[0], np.cumsum(np.hypot(np.diff(x), np.diff(y)))])
        z = z_of_s(s)
        s_fit.append(s)
        z_v1.append(V.z_at(v1[k], a / max(a[-1], 1e-9)))
        xy = np.column_stack([x, y])
        segs += [xy[i:i + 2] / px for i in range(len(xy) - 1)]
        segs3 += [np.column_stack([xy[i:i + 2], -z[i:i + 2]]) for i in range(len(xy) - 1)]
        cz += list(0.5 * (z[1:] + z[:-1]))
        rods_z.append({"rod_id": r["rod_id"], "phase_c": r["phase_c"], "x_nm": r["x_nm"], "y_nm": r["y_nm"],
                       "z_nm": np.round(z, 3).tolist(), "s": r["s"]})
    s_fit, s0 = np.concatenate(s_fit), np.concatenate(s_start)
    z_fit, z0, zv = z_of_s(s_fit), z_of_s(s0), np.concatenate(z_v1)
    cz = np.array(cz)
    (OCC_DIR / "rods_z.json").write_text(json.dumps({"meta": {"depth": "z = a - lam ln s, OCC_Z_MAP", **C.OCC_Z_MAP, "s_min": S_MIN,
                                                              "frame": "0 = highest centre-line point of V1, larger = deeper"},
                                                     "rods": rods_z}), encoding="utf-8")
    q = lambda v: np.percentile(v, [5, 25, 50, 75, 95]).round(2).tolist()
    summ = {"z_map": C.OCC_Z_MAP, "s_min": S_MIN, "n_points_1nm": int(len(s_fit)),
            "s_fit_pct_5_25_50_75_95": q(s_fit), "s_start_pct": q(s0),
            "z_fit_pct_5_25_50_75_95_nm": q(z_fit), "z_start_pct_nm": q(z0), "z_V1_pct_nm": q(zv),
            "z_fit_mean_sd_nm": [float(z_fit.mean()), float(z_fit.std())], "z_V1_mean_sd_nm": [float(zv.mean()), float(zv.std())],
            "frac_clipped_s_lt_smin": float(np.mean(s_fit < S_MIN)),
            "slab_thickness_z95_minus_z5_nm": {"fit": float(np.ptp(np.percentile(z_fit, [5, 95]))),
                                                "V1": float(np.ptp(np.percentile(zv, [5, 95])))}}
    (G.OUT_DIR / "tiefe_aus_s.json").write_text(json.dumps(summ, indent=1), encoding="utf-8")
    img = np.load(OCC_DIR / "observed.npy")
    h, w = img.shape
    zlo, zhi = np.percentile(z_fit, [2, 98])
    norm = Normalize(zlo, zhi)
    cmap = G.CMAP.reversed()                       # orange = high (small z), blue = deep
    with PL.style():
        W = PL.WIDTH["full"]
        fig = plt.figure(figsize=(W, 5.6))
        a = fig.add_axes([0.10, 0.62, 0.37, 0.33])
        e = np.linspace(0, 1, 51)
        a.hist(s0, bins=e, histtype="step", color="k", lw=0.8, label=f"start (median {np.median(s0):.2f})")
        mid = 0.5 * (e[1:] + e[:-1])
        n, _ = np.histogram(s_fit, e)
        a.bar(mid, n, width=e[1] - e[0], color=G.CMAP(mid), lw=0, label=f"fit (median {np.median(s_fit):.2f})")
        a.set_xlim(0, 1)
        a.set_xlabel("s (before the conversion)")
        a.set_ylabel("Rod length (nm)")
        a.legend(fontsize=6, frameon=False, loc="upper left")
        PL.panel_label(a, "A", x=-0.22, y=1.1)
        b = fig.add_axes([0.60, 0.62, 0.37, 0.33])
        ez = np.arange(0, 80.1, 1.5)
        midz = 0.5 * (ez[1:] + ez[:-1])
        nz, _ = np.histogram(z_fit, ez)
        b.bar(midz, nz, width=ez[1] - ez[0], color=cmap(norm(midz)), lw=0, label=f"fit (median {np.median(z_fit):.1f} nm)")
        b.hist(z0, bins=ez, histtype="step", color="k", lw=0.8, label=f"start (median {np.median(z0):.1f} nm)")
        b.hist(np.clip(zv, None, ez[-1] - 0.01), bins=ez, histtype="step", color="0.5", lw=1.0, ls="--",
               label=f"V1 (median {np.median(zv):.1f} nm)")
        b.set_xlim(0, ez[-1])
        b.set_xlabel(rf"depth $z = {C.OCC_Z_MAP['a_nm']:.1f} - {C.OCC_Z_MAP['lam_nm']:.1f}\,\ln s$ (nm)")
        b.set_ylabel("Rod length (nm)")
        b.legend(fontsize=6, frameon=False, loc="upper right")
        PL.panel_label(b, "B", x=-0.22, y=1.1)
        c = fig.add_axes([0.02, 0.05, 0.42, 0.42 * W / 5.6 * h / w])
        c.imshow(img, cmap="gray", alpha=0.4)
        c.add_collection(LineCollection(segs, colors=cmap(norm(cz)), linewidths=0.6))
        c.set_xlim(-0.5, w - 0.5)
        c.set_ylim(h - 0.5, -0.5)
        c.set_axis_off()
        PL.scalebar(c, 100 / px, "100 nm")
        PL.panel_label(c, "C", x=-0.02, y=1.08)
        cax = fig.add_axes([0.45, 0.08, 0.012, 0.3])
        fig.colorbar(matplotlib.cm.ScalarMappable(norm=norm, cmap=cmap), cax=cax, extend="both").set_label("z (nm)")
        d3 = fig.add_axes([0.53, -0.02, 0.45, 0.56], projection="3d")
        d3.add_collection3d(Line3DCollection(segs3, colors=cmap(norm(cz)), linewidths=0.45))
        d3.set_xlim(0, w * px)
        d3.set_ylim(h * px, 0)
        d3.set_zlim(-zhi, 0)
        d3.set_box_aspect((w * px, h * px, 3 * zhi), zoom=0.8)          # z exaggerated 3 x (label)
        d3.view_init(elev=18, azim=-60)
        d3.set_xlabel("x (nm)", fontsize=6, labelpad=-6)
        d3.set_ylabel("y (nm)", fontsize=6, labelpad=-6)
        d3.set_zlabel("-z (nm), 3x", fontsize=6, labelpad=-6)
        d3.tick_params(labelsize=5, pad=-3)
        d3.text2D(0.0, 0.92, "D", transform=d3.transAxes, fontsize=10, fontweight="bold", va="top")
        fig.savefig(G.OUT_DIR / "tiefe_aus_s.pdf")
        out = PL.save(fig, G.OUT_DIR / "tiefe_aus_s.png")
    print(json.dumps(summ, indent=1))
    print("figure:", out)


if __name__ == "__main__":
    main()
