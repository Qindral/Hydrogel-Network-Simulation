"""
Comparison of the occlusion renderer with transparency from 2/3 (OCC_OUT / alpha, config.py of 2026-12-02) with V1, the result of the
complex renderer (run C1_cylinder of 2026-11-25: cylinder renderer, depth z in nm per rod knot, brightness exp(-z / lam), "over"
compositing with a background, fitted on the 4 x 4 binned image) (user, 2026-12-02: "könntest du die Variante mit Transparenz bei 2/3
Helligkeit mit der V1, also dem Ergebnis des komplexen Renderers vergleichen").

Nothing is fitted. V1 is rebuilt from its saved state (rod_compare.rebuild, as run_figures) and rendered; the occlusion result
(rendered.npy, full resolution) is binned 4 x 4 the same way (rod_protocol.bin_image), so that both are compared with the same
binned image and the same detector variance of V1 (pixel chi2).
Both use the same 803 centre lines (773 automatic + 30 phase C of C1_cylinder, same order), so the depth course is compared rod by rod
at the same fraction t of the length: V1 depth z(t) (natural cubic spline through its knots, gauge frame: 0 = highest centre-line
point, positive = deeper; v1_compare.v1_depth_lines of the scratchpad, re-implemented here) against s(t) of the occlusion fit.

Run:  .venv\\Scripts\\python.exe examples\\Methodenteil_Bilder\\vergleich_v1_okklusion.py
Output: OUTPUT_ROOT / "Methodenteil_Bilder" / vergleich_v1_bild.png/.pdf, vergleich_v1_tiefe.png/.pdf, vergleich_v1.json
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
from matplotlib.collections import LineCollection
from matplotlib.colors import Normalize
from scipy.interpolate import CubicSpline
from scipy.stats import spearmanr

from hydrosim import config as C
from hydrosim import plotting as PL
from hydrosim.recon import data as DA
from hydrosim.recon import rod_compare as RC
from hydrosim.recon import rod_protocol as RP

import glocken_renderer as G

V1_DIR = Path(C.ROD_OUT) / "runs" / "C1_cylinder"
OCC_DIR = Path(C.OCC_OUT) / "alpha"
OUT_DIR = G.OUT_DIR
ZOOM_FULL = (300, 600, 368)          # y0, x0, size in full-resolution px (as okklusion_bild.png; size divisible by 4)


def v1_depth(st, px_full):
    """V1 depth knots per rod in the gauge frame (offset from params.csv) and the rod length (nm)."""
    rows = list(csv.DictReader(open(V1_DIR / "params.csv", encoding="utf-8")))
    off = float(rows[0]["z_nm"]) - float(rows[0]["z_abs_nm"])
    kn = np.asarray(st["knots"])
    raw = pickle.load(open(st["line_source"], "rb"))
    f = st["bin"]
    out = []
    for k, rid in enumerate(st["ids"]):
        vb = (np.asarray(raw[rid], float) + 0.5) / f - 0.5 if k < st["n_original"] else np.asarray(st["extra"][k - st["n_original"]][1], float)
        L = float(np.sum(np.hypot(*np.diff(DA.resample(vb, C.RECON_RESAMPLE_PX), axis=0).T)) * px_full * f)
        out.append(kn[k, :DA.knot_count(L)] + off)
    return out


def z_at(knots, t):
    ks = np.linspace(0, 1, len(knots))
    return np.interp(t, ks, knots) if len(ks) == 2 else CubicSpline(ks, knots, bc_type="natural")(np.clip(t, 0, 1))


def main():
    run = RC.load_run(V1_DIR)
    fit = RC.rebuild(run)
    f = fit.dat.bin
    sim_v1 = fit.simulate()
    obs_b = fit.dat.image
    var_b = fit.var
    occ_full = np.load(OCC_DIR / "rendered.npy").astype(float)
    occ_b = RP.bin_image(occ_full, f)
    S = json.loads((OCC_DIR / "summary.json").read_text(encoding="utf-8"))
    px_full = S["pixel_nm"]
    assert occ_b.shape == obs_b.shape, (occ_b.shape, obs_b.shape)
    obs_full_b = RP.bin_image(np.load(OCC_DIR / "observed.npy").astype(float), f)
    assert np.allclose(obs_full_b, obs_b, rtol=1e-5, atol=1.0), "the two runs do not use the same image"
    chi = {name: float(np.mean((obs_b - sim) ** 2 / var_b)) for name, sim in (("V1", sim_v1), ("occlusion_2/3", occ_b))}
    rms = {name: float(np.sqrt(np.mean((obs_b - sim) ** 2))) for name, sim in (("V1", sim_v1), ("occlusion_2/3", occ_b))}
    # ── depth course rod by rod ──
    st = RP.load_state(V1_DIR / "state.pkl")
    v1 = v1_depth(st, px_full)
    rods = json.loads((OCC_DIR / "rods.json").read_text(encoding="utf-8"))
    assert [r["rod_id"] for r in rods] == [int(i) for i in st["ids"]], "different rod order"
    zz, ss, rid, rho_rod, mz, ms, segs, cz, cs = [], [], [], [], [], [], [], [], []
    for k, r in enumerate(rods):
        x, y, s = (np.asarray(r[q], float) for q in ("x_nm", "y_nm", "s"))
        a = np.concatenate([[0], np.cumsum(np.hypot(np.diff(x), np.diff(y)))])
        t = a / max(a[-1], 1e-9)
        z = z_at(v1[k], t)
        zz.append(z)
        ss.append(s)
        rid += [k] * len(s)
        mz.append(float(np.mean(z)))
        ms.append(float(np.mean(s)))
        if len(s) >= 8 and np.ptp(s) > 1e-3 and np.ptp(z) > 1e-3:
            rho_rod.append(spearmanr(s, z)[0])
        xy = np.column_stack([x, y]) / px_full
        segs += [xy[i:i + 2] for i in range(len(xy) - 1)]
        cz += list(0.5 * (z[1:] + z[:-1]))
        cs += list(0.5 * (s[1:] + s[:-1]))
    zz, ss = np.concatenate(zz), np.concatenate(ss)
    mz, ms = np.array(mz), np.array(ms)
    rho_all = float(spearmanr(ss, zz)[0])
    rho_mean = float(spearmanr(ms, mz)[0])
    rho_rod = np.array(rho_rod)
    # V1 brightness falls as exp(-z / lam): test z = a - lam_fit ln s (least squares in z, points with s > 0.02)
    ok = ss > 0.02
    A = np.column_stack([np.ones(ok.sum()), -np.log(ss[ok])])
    (a_ln, lam_ln), *_ = np.linalg.lstsq(A, zz[ok], rcond=None)
    rms_ln = float(np.sqrt(np.mean((zz[ok] - A @ np.array([a_ln, lam_ln])) ** 2)))
    med_abs_ln = float(np.median(np.abs(zz[ok] - A @ np.array([a_ln, lam_ln]))))
    # ── figure 1: images ──
    y0, x0, n = (v // f for v in ZOOM_FULL)
    vmax = np.percentile(obs_b, 99.8)
    rows_ = (("Measured (4 x 4 binned)", obs_b, None),
             (f"V1 cylinder renderer, " + r"$\chi^2$/pixel " + f"{chi['V1']:.2f}", sim_v1, (obs_b - sim_v1) / np.sqrt(var_b)),
             (f"occlusion, transparent from 2/3, " + r"$\chi^2$/pixel " + f"{chi['occlusion_2/3']:.2f}", occ_b,
              (obs_b - occ_b) / np.sqrt(var_b)))
    hh, ww = obs_b.shape
    with PL.style():
        fig, axs = plt.subplots(3, 3, figsize=(PL.WIDTH["full"], 5.3), constrained_layout=True,
                                gridspec_kw={"width_ratios": [ww / hh, 1, 1]})
        for r, (title, img, res) in enumerate(rows_):
            axs[r, 0].imshow(img, cmap="gray", vmin=0, vmax=vmax, interpolation="nearest")
            axs[r, 0].add_patch(plt.Rectangle((x0 - 0.5, y0 - 0.5), n, n, fill=False, ec="#D98C3D", lw=0.6))
            axs[r, 1].imshow(img[y0:y0 + n, x0:x0 + n], cmap="gray", vmin=0, vmax=vmax, interpolation="nearest")
            if res is None:
                axs[r, 2].set_axis_off()
            else:
                im = axs[r, 2].imshow(res[y0:y0 + n, x0:x0 + n], cmap="RdBu_r", vmin=-6, vmax=6, interpolation="nearest")
            axs[r, 0].set_title(title, fontsize=7, loc="left")
            for ax in axs[r]:
                ax.set_xticks([])
                ax.set_yticks([])
            PL.panel_label(axs[r, 0], "ABC"[r], x=-0.07, y=1.2)
        PL.scalebar(axs[0, 0], 100 / (px_full * f), "100 nm")
        PL.scalebar(axs[0, 1], 50 / (px_full * f), "50 nm")
        fig.colorbar(im, ax=axs[1:, 2], shrink=0.6, pad=0.02).set_label("(measured - simulated) / sd")
        fig.savefig(OUT_DIR / "vergleich_v1_bild.pdf")
        f1 = PL.save(fig, OUT_DIR / "vergleich_v1_bild.png")
    # ── figure 2: depth course ──
    img_full = np.load(OCC_DIR / "observed.npy")
    zlo, zhi = np.percentile(zz, [1, 99])
    clo, chi_ = np.percentile(zz, [5, 95])                  # colour range of the V1 map
    with PL.style():
        fig = plt.figure(figsize=(PL.WIDTH["full"], 5.6), constrained_layout=True)
        gs = fig.add_gridspec(2, 3)
        bottom = gs[1, :].subgridspec(1, 2)
        a = fig.add_subplot(gs[0, 0])
        hb = a.hexbin(ss, zz, gridsize=45, extent=(0, 1, zlo, zhi), cmap="Greys", mincnt=1, bins="log", linewidths=0)
        a.set_xlabel("s (occlusion, 2/3)")
        a.set_ylabel("V1 depth z (nm, deeper = larger)")
        sx = np.linspace(0.02, 1, 200)
        a.plot(sx, a_ln - lam_ln * np.log(sx), color=G.COLORS[2], lw=1.2,
               label=rf"$z = {a_ln:.1f} - {lam_ln:.1f}\,\ln s$")
        a.legend(fontsize=6, frameon=False)
        a.set_title(f"every 1 nm, Spearman {rho_all:.2f}", fontsize=7)
        PL.panel_label(a, "A", x=-0.3, y=1.1)
        b = fig.add_subplot(gs[0, 1])
        b.scatter(ms, mz, s=3, color=G.COLORS[1], alpha=0.6, lw=0)
        b.set_xlabel("mean s of a rod")
        b.set_ylabel("mean V1 depth of a rod (nm)")
        b.set_title(f"{len(ms)} rods, Spearman {rho_mean:.2f}", fontsize=7)
        PL.panel_label(b, "B", x=-0.3, y=1.1)
        c = fig.add_subplot(gs[0, 2])
        c.hist(rho_rod, bins=np.linspace(-1, 1, 41), color=G.COLORS[2])
        c.axvline(np.median(rho_rod), color="k", lw=0.8)
        c.set_xlabel("Spearman along one rod")
        c.set_ylabel("Rods")
        c.set_title(f"median {np.median(rho_rod):.2f} ({len(rho_rod)} rods)", fontsize=7)
        PL.panel_label(c, "C", x=-0.3, y=1.1)
        for j, (vals, norm, cmap, lab, ttl) in enumerate(((np.array(cz), Normalize(clo, chi_), G.CMAP.reversed(), "V1 depth z (nm)",
                                                          "V1: depth (orange = high)"),
                                                         (np.array(cs), Normalize(0, 1), G.CMAP, "s", "occlusion 2/3: s"))):
            ax = fig.add_subplot(bottom[0, j])
            ax.imshow(img_full, cmap="gray", alpha=0.4)
            ax.add_collection(LineCollection(segs, colors=cmap(norm(vals)), linewidths=0.6))
            ax.set_xlim(-0.5, img_full.shape[1] - 0.5)
            ax.set_ylim(img_full.shape[0] - 0.5, -0.5)
            ax.set_axis_off()
            ax.set_title(ttl, fontsize=7)
            fig.colorbar(matplotlib.cm.ScalarMappable(norm=norm, cmap=cmap), ax=ax, pad=0.01, shrink=0.8,
                         extend="both" if j == 0 else "neither").set_label(lab)
            PL.panel_label(ax, "DE"[j], x=-0.03, y=1.08)
        fig.savefig(OUT_DIR / "vergleich_v1_tiefe.pdf")
        f2 = PL.save(fig, OUT_DIR / "vergleich_v1_tiefe.png")
    summary = {"binned": f, "chi2_per_pix_binned": chi, "rms_counts_binned": rms,
               "V1_params": {k: v["value"] for k, v in run["glob"]["params"].items()},
               "spearman_s_z_all_points": rho_all, "spearman_rod_means": rho_mean,
               "spearman_along_rod_median": float(np.median(rho_rod)), "n_rods_along": int(len(rho_rod)),
               "frac_rods_along_negative": float(np.mean(rho_rod < 0)),
               "V1_depth_pct_5_50_95_nm": np.percentile(zz, [5, 50, 95]).tolist(),
               "fit_z_eq_a_minus_lam_ln_s": {"a_nm": float(a_ln), "lam_nm": float(lam_ln), "rms_nm": rms_ln, "median_abs_nm": med_abs_ln,
                                             "V1_lam_nm": run["glob"]["params"]["lam"]["value"]}}
    (OUT_DIR / "vergleich_v1.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
    print(json.dumps(summary, indent=1))
    print("figures:", f1, f2)


if __name__ == "__main__":
    main()
