"""
Empirical depth law of the Gauss Simulation (V3) fitted to the Torch Simulation (V1) (user, 2026-12-10: "Das Tiefengesetz bei V1 ist
deutlich komplexer als der einfache Logarithmus, und V3 jetzt als auch V3 neu schauen sehr artifiziell aus. Könntest du die fibrille V1
und V3 vergleichen und ein empirisches Tiefenmodell finden, sodass die fibrillen besser passen?").

Why the log law of V3 looks artificial: z = -lam ln s with the fitted brightness s of V3, and s is capped at 1. A third of the fibril
length sits at s ~ 1 (z ~ 0: a flat "ceiling"); where s drops at the ends of a rod or near a crossing the depth runs down steeply
("pillars"). V1 takes its depth from the brightness of the image itself, linear (A = A0 (1 - z / D_fit)).
Empirical law (netzwerke.empirical_network): z = D (a - b I), I = observed brightness of the image at the V3 centre line relative to
i_max of the V3 fit (netzwerke.centre_brightness with C.NET_EMP_DEPTH), clipped to 0 .. D.
  a, b: least squares of z_V1 / D_V1 on I at all matched points (netzwerke.compare, within NET_MATCH_NM) of the NET_IMAGES, pooled;
        "RMA": reduced major axis instead (keeps the spread of V1; least squares shrinks it by the correlation).
  D:    "D je Bild" = visible depth of the V1 batch of that image (needs V1); "D global" = mean of the V1 depths of the NET_IMAGES
        (works for a new image without V1). A per-image depth scale from the X crossings of V3 (as V1's recon/scale.fit, with
        u = 1 - I) was tried and does not transfer: the brightness step at a crossing is too small against its variation along a
        rod (c -> 0 or D3 = 600-5800 nm); not used.
Validation: leave one image out (a, b and the global D from the other 8 images), RMS of z against V1, Spearman rho, SD(z_V3)/SD(z_V1);
the former log law and the log law with lam fitted (RMA, as obsolete/methoden_exploration/tiefe_3d_013.py) for comparison.
Naturalness per image and network (V1, V3 log (bisher), V3 empirisch): depth median and SD (length weighted), share of the length at the top
(z < 0.5 nm: ceiling) and at the floor (z > D - 0.5 nm), share of the length steeper than 45 deg to the image plane (|dz| > dxy over
1 nm: pillars), persistence length 3D, volume fraction (netzwerke.network_measures).
Figures: tiefenmodell_empirisch.pdf (A fit I vs z_V1/D, B LOO RMS per image, C-F depth along four long fibrils of 013, G steep share,
H top share), tiefenmodell_I_von_z.pdf (I against z / D_V1: pooled median in bins of 0.05 with interquartile band, the median of
every image, and the straight line of the model solved for I: I = (a - z/D) / b), tiefenmodell_013_3d.pdf (013 oblique and side view: V1, V3 log (bisher), V3 Gauß (Standard)).
Standard since 2026-12-10 (user: "dieses Gauß-Tiefenmodell soll nun der neue Standard werden"): the Gaussian law C.NET_DEPTH_LAW,
netzwerke.gauss_network (row "V3 Gauß (Standard)", LOO "Gauß, D global (Standard)": I0 and l refitted without the image).
Output OUTPUT_ROOT/Methodenteil_Bilder/tiefenmodell_empirisch/ (+ .json, .csv); HTML page HTML_Seiten/40_tiefenmodell_empirisch.html
with an entry in 00_Inhaltsverzeichnis.html. The law is a proposal: states, diffusion and pages 37/38 use the present law.

Run from file: scripts/grafiken_methoden/tiefenmodell_empirisch.py
"""
from __future__ import annotations

import base64
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts" / "netzwerke"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from scipy.spatial import cKDTree  # noqa: E402
from scipy.stats import spearmanr  # noqa: E402

from hydrosim import config as C  # noqa: E402
from hydrosim import plotting as PL  # noqa: E402
from hydrosim.recon import netzwerke as NW  # noqa: E402

OUT = Path(C.OUTPUT_ROOT) / "Methodenteil_Bilder" / "tiefenmodell_empirisch"
PAGE = Path(C.OUTPUT_ROOT) / "HTML_Seiten" / "40_tiefenmodell_empirisch.html"
IMAGES = C.NET_IMAGES
LAM0 = C.OCC_Z_MAP["lam_nm"]
S_FLOOR_Z = -LAM0 * np.log(0.02) - 1e-6
COLS = {"V1": PL.CAT_B[0], "V3 log (bisher)": PL.CAT_A[0], "V3 empirisch": PL.SINGLE[0], "V3 Gauß (Standard)": "0.15"}
GAUSS = "V3 Gauß (Standard)"
SHORT = {im: im.replace("20mg_", "") for im in IMAGES}


def short(im):
    return SHORT.get(im, im)


def collect():
    """Per image: V1 network cut to the V3 field, V3 network (present law), centre-line brightness, matched points."""
    data = {}
    for im in IMAGES:
        G = NW.gauss_network(im, "log")
        T = NW.clip_to(NW.torch_network(im), G)
        lines, px, (W, H, org) = NW.centre_brightness(im, C.NET_EMP_DEPTH["smooth_nm"], C.NET_EMP_DEPTH["cross_nm"])
        probe = NW.Network(im, "gauss", [np.column_stack([q, 100.0 * I]) for q, I in lines], [], (W, H, 100.0), px, org, {})
        P = NW.compare(T, probe, points=True)["points"]
        Pl = NW.compare(T, G, points=True)["points"]
        Pl = Pl[Pl[:, 3] < S_FLOOR_Z]
        data[im] = {"T": T, "G": G, "D1": float(T.box[2]), "I": P[:, 3] / 100.0, "z1": P[:, 2], "u": Pl[:, 3] / LAM0, "z1u": Pl[:, 2]}
        print(f"{im}: {len(P)} matched points, D_V1 {T.box[2]:.0f} nm", flush=True)
    return data


def fit_lin(I, zr, rma):
    b, a = np.polyfit(I, zr, 1)
    if rma:
        b = np.sign(b) * zr.std() / I.std()
        a = zr.mean() - b * I.mean()
    return float(a), float(-b)                                   # z / D = a - b I


def fit_gauss(zeta, I):
    """I0, l of I = I0 exp(-(zeta / l)^2), fitted to the medians of I in bins of 0.05 of zeta < 0.9 (weights sqrt(n)), as figure_iz."""
    from scipy.optimize import curve_fit
    e = np.arange(0.0, 0.9001, 0.05)
    k = np.digitize(zeta, e) - 1
    c = 0.5 * (e[1:] + e[:-1])
    ok = [j for j in range(len(c)) if (k == j).sum() >= 50]
    med = np.array([np.median(I[k == j]) for j in ok])
    n = np.array([(k == j).sum() for j in ok])
    p, _ = curve_fit(lambda x, I0, l: I0 * np.exp(-(x / l) ** 2), c[ok], med, p0=(0.9, 0.8), sigma=1 / np.sqrt(n))
    return float(p[0]), float(p[1])


def loo(data):
    rows = []
    for im in IMAGES:
        rest = [k for k in IMAGES if k != im]
        I = np.concatenate([data[k]["I"] for k in rest])
        zr = np.concatenate([data[k]["z1"] / data[k]["D1"] for k in rest])
        Dg = float(np.mean([data[k]["D1"] for k in rest]))
        d = data[im]
        z1 = d["z1"]
        pred = {}
        for rma in (False, True):
            a, b = fit_lin(I, zr, rma)
            tag = "RMA" if rma else "KQ"
            pred[f"emp {tag}, D je Bild"] = np.clip(d["D1"] * (a - b * d["I"]), 0, d["D1"])
            pred[f"emp {tag}, D global"] = np.clip(Dg * (a - b * d["I"]), 0, Dg)
        I0, l = fit_gauss(zr, I)
        pred["Gauß, D global (Standard)"] = NW.gauss_depth(d["I"], {"I0": I0, "width_nm": l * Dg, "I_min": C.NET_DEPTH_LAW["I_min"]})
        u = np.concatenate([data[k]["u"] for k in rest])
        zu = np.concatenate([data[k]["z1u"] for k in rest])
        lam = zu.std() / u.std()
        for name, z3, zr1 in (("log (bisher)", LAM0 * d["u"], d["z1u"]), ("log λ angepasst", lam * d["u"], d["z1u"])):
            rows.append({"image": im, "law": name, "rms_nm": float(np.sqrt(np.mean((z3 - zr1) ** 2))),
                         "spearman": float(spearmanr(z3, zr1)[0]), "sd_ratio": float(z3.std() / zr1.std())})
        for name, z3 in pred.items():
            rows.append({"image": im, "law": name, "rms_nm": float(np.sqrt(np.mean((z3 - z1) ** 2))),
                         "spearman": float(spearmanr(z3, z1)[0]), "sd_ratio": float(z3.std() / z1.std())})
    return rows


def shape(net):
    """Depth distribution, ceiling / floor share and steep share (length weighted, rods resampled every 1 nm)."""
    D = net.box[2]
    seg_l, seg_z, steep = [], [], []
    for q in net.rods:
        r = NW.resample(np.asarray(q, float), 1.0)
        if len(r) < 2:
            continue
        d = np.diff(r, axis=0)
        L = np.linalg.norm(d, axis=1)
        seg_l.append(L)
        seg_z.append(0.5 * (r[1:, 2] + r[:-1, 2]))
        steep.append(np.abs(d[:, 2]) > np.linalg.norm(d[:, :2], axis=1))
    L, z, st = np.concatenate(seg_l), np.concatenate(seg_z), np.concatenate(steep)
    w = L / L.sum()
    o = np.argsort(z)
    med = float(z[o][np.searchsorted(np.cumsum(w[o]), 0.5)])
    mean = float((w * z).sum())
    return {"D_nm": float(D), "z_median_nm": med, "z_sd_nm": float(np.sqrt((w * (z - mean) ** 2).sum())),
            "top_share": float(w[z < 0.5].sum()), "floor_share": float(w[z > D - 0.5].sum()), "steep_share": float(w[st].sum())}


def profiles(d, E, Gs, n=4):
    """Depth along the arc of the n longest V3 centre lines of an image that are matched to V1 over >= 90 % of their length."""
    T, G = d["T"], d["G"]
    def tree(net):
        P = np.vstack([NW.resample(np.asarray(q, float), 0.25) for q in net.rods])
        return cKDTree(P[:, :2]), P[:, 2]
    tT, zT = tree(T)
    tG, zG = tree(G)
    out = []
    for i in sorted(range(len(E.rods)), key=lambda i: -NW.length3d(E.rods[i][:, :2]) if len(E.rods[i]) > 1 else 0):
        q = E.rods[i]
        dT, iT = tT.query(q[:, :2])
        dG, iG = tG.query(q[:, :2])
        if np.mean(dT < C.NET_MATCH_NM) < 0.9 or len(q) < 2:
            continue
        s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q[:, :2], axis=0), axis=1))])
        z1 = np.where(dT < C.NET_MATCH_NM, zT[iT], np.nan)
        out.append({"s": s, "V1": z1, "V3 log (bisher)": np.where(dG < 1.0, zG[iG], np.nan), "V3 empirisch": q[:, 2], GAUSS: Gs.rods[i][:, 2]})
        if len(out) == n:
            break
    return out


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    OUT.mkdir(parents=True, exist_ok=True)
    data = collect()
    I = np.concatenate([d["I"] for d in data.values()])
    zr = np.concatenate([d["z1"] / d["D1"] for d in data.values()])
    a, b = fit_lin(I, zr, False)
    a_r, b_r = fit_lin(I, zr, True)
    Dg = float(np.mean([d["D1"] for d in data.values()]))
    r_pool = float(np.corrcoef(I, zr)[0, 1])
    print(f"pooled: z/D = {a:.3f} - {b:.3f} I (RMA {a_r:.3f} - {b_r:.3f} I), Pearson {r_pool:.3f}, D global {Dg:.1f} nm", flush=True)
    rows = loo(data)
    laws = list(dict.fromkeys(r["law"] for r in rows))
    summ = {L: {q: float(np.mean([r[q] for r in rows if r["law"] == L])) for q in ("rms_nm", "spearman", "sd_ratio")} for L in laws}
    for L, s in summ.items():
        print(f"  LOO {L:24s} RMS {s['rms_nm']:5.1f} nm  rho {s['spearman']:.3f}  SD ratio {s['sd_ratio']:.2f}", flush=True)
    with open(OUT / "loo.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    nat, meas, E013 = {}, {}, None
    for im, d in data.items():
        E = NW.empirical_network(im, a, b, Dg, C.NET_EMP_DEPTH["smooth_nm"], C.NET_EMP_DEPTH["cross_nm"])
        Ei = NW.empirical_network(im, a, b, d["D1"], C.NET_EMP_DEPTH["smooth_nm"], C.NET_EMP_DEPTH["cross_nm"])
        Gs = NW.gauss_network(im, "gauss")          # the law of 2026-12-10 this report documents
        nets = {"V1": d["T"], "V3 log (bisher)": d["G"], "V3 empirisch": E, "V3 empirisch, D je Bild": Ei, GAUSS: Gs}
        nat[im] = {k: shape(n) for k, n in nets.items()}
        meas[im] = {k: {q: NW.network_measures(n)[q] for q in ("phi", "Lp3d_nm", "junction_functionality")} for k, n in nets.items()}
        for k, n in nets.items():
            if k != "V1":
                c = NW.compare(d["T"], n)
                nat[im][k].update({"slope_vs_v1": c["slope"], "spearman_vs_v1": c["spearman"]})
        if im == C.D13_IMAGE:
            E013, G013 = E, Gs
        print(f"{im}: " + "; ".join(f"{k} top {100 * v['top_share']:.0f} % steep {100 * v['steep_share']:.1f} % Lp3d "
                                    f"{meas[im][k]['Lp3d_nm']:.0f}" for k, v in nat[im].items()), flush=True)
    prof = profiles(data[C.D13_IMAGE], E013, G013)

    res = {"fit": {"a": a, "b": b, "a_rma": a_r, "b_rma": b_r, "pearson": r_pool, "D_global_nm": Dg, "n_points": int(len(I)),
                   **C.NET_EMP_DEPTH},
           "D_v1_nm": {im: d["D1"] for im, d in data.items()}, "loo_mean": summ, "loo": rows, "shape": nat, "measures": meas}
    (OUT / "tiefenmodell_empirisch.json").write_text(json.dumps(res, indent=1, default=float), encoding="utf-8")
    res["I_of_z"] = figure_iz(data, res)
    (OUT / "tiefenmodell_empirisch.json").write_text(json.dumps(res, indent=1, default=float), encoding="utf-8")
    figure_stats(data, res, prof)
    figure_3d(data[C.D13_IMAGE], G013)
    write_html(res)


def figure_stats(data, res, prof):
    fit, nat = res["fit"], res["shape"]
    with PL.style():
        fig = plt.figure(figsize=(PL.WIDTH["full"], 7.4), constrained_layout=True)
        gs = fig.add_gridspec(3, 4)
        ax = fig.add_subplot(gs[0, :2])
        rng = np.random.default_rng(0)
        for im, d in data.items():
            k = rng.choice(len(d["I"]), min(700, len(d["I"])), replace=False)
            ax.plot(d["I"][k], d["z1"][k] / d["D1"], ".", ms=1.2, alpha=0.3, color=PL.SINGLE[0], rasterized=True)
        x = np.linspace(0, 1.15, 50)
        ax.plot(x, fit["a"] - fit["b"] * x, "k", lw=1, label=f"KQ: z/D = {fit['a']:.2f} − {fit['b']:.2f} I")
        ax.plot(x, fit["a_rma"] - fit["b_rma"] * x, "k", lw=0.8, ls=PL.DASH_THEORY, label=f"RMA: {fit['a_rma']:.2f} − {fit['b_rma']:.2f} I")
        ax.set_xlabel("Bildhelligkeit an der V3-Mittellinie I / I$_{max}$")
        ax.set_ylabel("Tiefe V1 / D$_{V1}$")
        ax.set_xlim(0, 1.15)
        ax.set_ylim(-0.05, 1.1)
        ax.legend(fontsize=6, frameon=False, loc="upper right")
        PL.panel_label(ax, "A", x=-0.12, y=1.08)
        ax = fig.add_subplot(gs[0, 2:])
        show = ["log (bisher)", "log λ angepasst", "emp KQ, D global", "emp KQ, D je Bild"]
        cols = [PL.CAT_A[0], PL.CAT_A[1] if len(PL.CAT_A) > 1 else "0.5", PL.SINGLE[0], PL.CAT_B[0]]
        xi = np.arange(len(IMAGES))
        for j, (L, c) in enumerate(zip(show, cols)):
            v = [next(r["rms_nm"] for r in res["loo"] if r["image"] == im and r["law"] == L) for im in IMAGES]
            ax.bar(xi + (j - 1.5) * 0.2, v, 0.2, color=c, label=f"{L} ({res['loo_mean'][L]['rms_nm']:.0f} nm)")
        ax.set_xticks(xi)
        ax.set_xticklabels([short(im) for im in IMAGES], rotation=40, ha="right", fontsize=5.5)
        ax.set_ylabel("RMS z gegen V1 (nm)")
        ax.set_ylim(0, 85)
        ax.legend(fontsize=5.5, frameon=False, ncol=2, loc="upper left", title="ohne das Bild angepasst", title_fontsize=6)
        PL.panel_label(ax, "B", x=-0.12, y=1.08)
        for i, p in enumerate(prof):
            ax = fig.add_subplot(gs[1, i])
            for k in ("V1", "V3 log (bisher)", "V3 empirisch", GAUSS):
                ax.plot(p["s"], p[k], color=COLS[k], lw=1, label=k.replace(" (Standard)", "").replace(" (bisher)", ""))
            ax.invert_yaxis()
            ax.set_xlabel("Bogenlänge (nm)")
            if i == 0:
                ax.set_ylabel("Tiefe (nm)")
                ax.legend(fontsize=5.5, frameon=False)
            PL.panel_label(ax, "CDEF"[i], x=-0.3 if i == 0 else -0.2, y=1.08)
        for j, (q, lab) in enumerate((("steep_share", "Anteil steiler als 45° (%)"), ("top_share", "Anteil an der Decke z < 0,5 nm (%)"))):
            ax = fig.add_subplot(gs[2, 2 * j:2 * j + 2])
            for m, k in enumerate(("V1", "V3 log (bisher)", "V3 empirisch", GAUSS)):
                ax.bar(xi + (m - 1.5) * 0.2, [100 * nat[im][k][q] for im in IMAGES], 0.2, color=COLS[k],
                       label=k.replace(" (Standard)", "").replace(" (bisher)", ""))
            ax.set_xticks(xi)
            ax.set_xticklabels([short(im) for im in IMAGES], rotation=40, ha="right", fontsize=5.5)
            ax.set_ylabel(lab)
            ax.set_ylim(0, 1.3 * ax.get_ylim()[1])
            if j == 0:
                ax.legend(fontsize=6, frameon=False, ncol=4, loc="upper right")
            PL.panel_label(ax, "GH"[j], x=-0.12, y=1.08)
        pdf = OUT / "tiefenmodell_empirisch.pdf"
        fig.savefig(pdf)
        fig.savefig(pdf.with_suffix(".svg"))
        plt.close(fig)


def figure_iz(data, res):
    """Empirical I(z) (binned medians of the observed centre-line brightness against the relative V1 depth) and the linear model."""
    fit = res["fit"]
    zeta = np.concatenate([d["z1"] / d["D1"] for d in data.values()])
    I = np.concatenate([d["I"] for d in data.values()])
    edges = np.arange(0.0, 1.0001, 0.05)
    c = 0.5 * (edges[1:] + edges[:-1])
    k = np.digitize(zeta, edges) - 1
    q = np.array([np.percentile(I[k == j], [25, 50, 75]) if (k == j).sum() >= 50 else [np.nan] * 3 for j in range(len(c))])
    lin = (fit["a"] - c) / fit["b"]
    from scipy.optimize import curve_fit
    n = np.array([(k == j).sum() for j in range(len(c))])
    sel = c < 0.9                                                   # above: background floor
    forms = {"Gauss": (lambda x, I0, l: I0 * np.exp(-(x / l) ** 2), (0.9, 0.8), "I = {0:.3f} exp(−(z/({1:.3f} D))²)"),
             "quadratisch": (lambda x, I0, z0: I0 * (1 - (x / z0) ** 2), (0.9, 1.2), "I = {0:.3f} (1 − (z/({1:.3f} D))²)"),
             "log": (lambda x, a0, b0, z0: a0 + b0 * np.log(np.clip(1 - x / z0, 1e-9, None)), (0.85, 0.5, 1.2),
                     "I = {0:.3f} + {1:.3f} ln(1 − z/({2:.3f} D))")}
    shapes = {}
    for name, (f, p0, txt) in forms.items():
        p, _ = curve_fit(f, c[sel], q[sel, 1], p0=p0, sigma=1 / np.sqrt(n[sel]), maxfev=50000)
        d = q[sel, 1] - f(c[sel], *p)
        shapes[name] = {"params": p.tolist(), "formula": txt.format(*p), "max_dev": float(np.abs(d).max()),
                        "rms_dev": float(np.sqrt(np.mean(d ** 2))), "f": f}
    dl = q[sel, 1] - lin[sel]
    shapes["linear"] = {"params": [1 / fit["b"], fit["a"]], "formula": f"I = ({fit['a']:.3f} − z/D) / {fit['b']:.3f}",
                        "max_dev": float(np.abs(dl).max()), "rms_dev": float(np.sqrt(np.mean(dl ** 2)))}
    with PL.style():
        fig, ax = plt.subplots(figsize=(PL.WIDTH["narrow"], 3.2), constrained_layout=True)
        for im, d in data.items():
            kk = np.digitize(d["z1"] / d["D1"], edges) - 1
            m = [np.median(d["I"][kk == j]) if (kk == j).sum() >= 30 else np.nan for j in range(len(c))]
            ax.plot(c, m, color="0.75", lw=0.6, zorder=1)
        ax.fill_between(c, q[:, 0], q[:, 2], color=PL.SINGLE[0], alpha=0.2, lw=0, zorder=2)
        ax.plot(c, q[:, 1], "o-", color=PL.SINGLE[0], ms=2.5, lw=1.2, zorder=3, label="empirisch (Median, 25–75 %)")
        x = np.linspace(0, 1.0, 50)
        ax.plot(x, (fit["a"] - x) / fit["b"], "k", ls=PL.DASH_THEORY, lw=1, zorder=4, label="linear (Modell)")
        for (name, sty), col in zip((("Gauss", "-"), ("quadratisch", ":"), ("log", "-.")), (PL.CAT_B[0], PL.CAT_A[0], "0.35")):
            ax.plot(x, shapes[name]["f"](x, *shapes[name]["params"]), color=col, ls=sty, lw=1.1, zorder=4, label=name)
        ax.plot([], [], color="0.75", lw=0.6, label="einzelne Bilder")
        ax.set_xlabel("relative Tiefe z / D$_{V1}$")
        ax.set_ylabel("Bildhelligkeit I / I$_{max}$")
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1.15)
        ax.legend(fontsize=6, frameon=False, loc="upper right")
        top = ax.secondary_xaxis("top", functions=(lambda v: v * fit["D_global_nm"], lambda v: v / fit["D_global_nm"]))
        top.set_xlabel(f"Tiefe bei D = {fit['D_global_nm']:.1f} nm (nm)", fontsize=7)
        pdf = OUT / "tiefenmodell_I_von_z.pdf"
        fig.savefig(pdf)
        fig.savefig(pdf.with_suffix(".svg"))
        fig.savefig(pdf.with_suffix(".png"), dpi=200)
        plt.close(fig)
    for v in shapes.values():
        v.pop("f", None)
    return {"shapes": shapes, "zeta": c.tolist(), "I_p25": q[:, 0].tolist(), "I_median": q[:, 1].tolist(), "I_p75": q[:, 2].tolist(), "I_linear": lin.tolist()}


def render(net, Dmax, elev, azim, size=1600):
    """3D view of the central GD_RECON_CROP_NM of a network: tubes of diameter D13_FIBRIL_D_NM coloured by depth 0 .. Dmax, box = slab
    (figures_data_chapter.render3d; as in obsolete/methoden_exploration/tiefe_3d_013.py)."""
    from scripts.figures import figures_data_chapter as FD
    W, Hh = C.GD_RECON_CROP_NM
    ox, oy = net.origin
    cx, cy = ox + net.box[0] / 2, oy + net.box[1] / 2
    lo = np.array([cx - W / 2, cy - Hh / 2])
    hi = lo + np.array([W, Hh])
    tubes = []
    for q in net.rods:
        for run in FD.clip_runs(np.asarray(q, float), lo, hi):
            P = run.copy()
            P[:, :2] -= lo
            tubes.append((FD.to_plot(P), P[:, 2]))
    D = net.box[2]
    img = FD.render3d(tubes, (0.0, Dmax), 0.5 * C.D13_FIBRIL_D_NM, box=(0.0, W, -Hh, 0.0, -D, 0.0), size=size, elev=elev, azim=azim)
    ink = np.any(img[..., :3] < 250, axis=2)
    r, c = np.nonzero(ink)
    return img[max(r.min() - 10, 0):r.max() + 10, max(c.min() - 10, 0):c.max() + 10]


def figure_3d(d, E):
    nets = {"V1": d["T"], "V3 log (bisher)": d["G"], GAUSS: E}
    Dmax = max(n.box[2] for n in nets.values())
    imgs = {k: (render(n, Dmax, 35.0, 20.0), render(n, Dmax, 0.0, 0.0)) for k, n in nets.items()}
    with PL.style():
        fig = plt.figure(figsize=(PL.WIDTH["full"], 6.6), constrained_layout=True)
        gs = fig.add_gridspec(3, 2, width_ratios=[1.25, 1])
        for i, (k, n) in enumerate(nets.items()):
            for j, (img, lab) in enumerate(zip(imgs[k], ("schräg", "seitlich"))):
                ax = fig.add_subplot(gs[i, j])
                ax.imshow(img)
                ax.axis("off")
                ax.set_title(f"{k}: D = {n.box[2]:.0f} nm ({lab})" if j == 0 else f"{k} ({lab})", fontsize=7)
                if j == 0:
                    PL.panel_label(ax, "ABC"[i], x=-0.02, y=1.05)
        sm = plt.cm.ScalarMappable(cmap="viridis", norm=plt.Normalize(0, Dmax))
        cb = fig.colorbar(sm, ax=fig.axes, orientation="vertical", shrink=0.5, pad=0.01)
        cb.set_label("Tiefe (nm)")
        pdf = OUT / "tiefenmodell_013_3d.pdf"
        fig.savefig(pdf, dpi=600)
        fig.savefig(pdf.with_suffix(".png"), dpi=200)
        plt.close(fig)


def write_html(res):
    import netzwerke_vergleich as V
    svg = (OUT / "tiefenmodell_empirisch.svg").read_text(encoding="utf-8")
    svg = svg[svg.find("<svg"):]
    png = base64.b64encode((OUT / "tiefenmodell_013_3d.png").read_bytes()).decode()
    svg_iz = (OUT / "tiefenmodell_I_von_z.svg").read_text(encoding="utf-8")
    svg_iz = '<div style="max-width:560px">' + svg_iz[svg_iz.find("<svg"):] + "</div>"
    iz = res["I_of_z"]
    shape_table = ("<table><tr><th>Form</th><th>angepasst (an die Mediane z/D &lt; 0,9)</th><th>max. Abweichung</th><th>RMS Abweichung</th></tr>"
                   + "".join(f"<tr><td>{k}</td><td style='text-align:left'>{v['formula']}</td><td>{v['max_dev']:.3f}</td><td>{v['rms_dev']:.3f}</td></tr>"
                             for k, v in iz["shapes"].items()) + "</table>")
    iz_table = ("<table><tr><th>z / D</th>" + "".join(f"<td>{v:.2f}</td>" for v in iz["zeta"][::2]) + "</tr><tr><th>I empirisch</th>"
                + "".join(f"<td>{v:.2f}</td>" for v in iz["I_median"][::2]) + "</tr><tr><th>I linear</th>"
                + "".join(f"<td>{v:.2f}</td>" for v in iz["I_linear"][::2]) + "</tr></table>")
    fit, lm, nat, me = res["fit"], res["loo_mean"], res["shape"], res["measures"]
    loo_rows = "".join(f"<tr><td>{L}</td><td>{s['rms_nm']:.1f}</td><td>{s['spearman']:.3f}</td><td>{s['sd_ratio']:.2f}</td></tr>"
                       for L, s in lm.items())
    keys = ("V1", "V3 log (bisher)", "V3 empirisch", "V3 empirisch, D je Bild", GAUSS)
    def mean(k, q, src=nat):
        return float(np.mean([src[im][k][q] for im in IMAGES]))

    def slope(k):
        return "–" if k == "V1" else f"{mean(k, 'slope_vs_v1'):.2f}"
    nat_rows = "".join(f"<tr><td>{k}</td><td>{mean(k, 'D_nm'):.0f}</td><td>{mean(k, 'z_median_nm'):.0f}</td><td>{mean(k, 'z_sd_nm'):.0f}</td>"
                       f"<td>{100 * mean(k, 'top_share'):.1f}</td><td>{100 * mean(k, 'floor_share'):.1f}</td>"
                       f"<td>{100 * mean(k, 'steep_share'):.1f}</td><td>{mean(k, 'Lp3d_nm', me):.0f}</td><td>{100 * mean(k, 'phi', me):.1f}</td>"
                       f"<td>{slope(k)}</td></tr>" for k in keys)
    page = f"""<!DOCTYPE html><html lang="de"><head><meta charset="utf-8"><title>40 Empirisches Tiefenmodell V3 nach V1</title>
<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@500;600&family=Source+Sans+3:wght@400;600&family=JetBrains+Mono&display=swap" rel="stylesheet">
<style>body{{font-family:'Source Sans 3',sans-serif;max-width:1100px;margin:2em auto;padding:0 1.2em;color:#1d2626;background:#f6f8f8;line-height:1.5}}
h1,h2{{font-family:'Barlow Condensed',sans-serif;font-weight:600}}h1{{font-size:2em;margin-bottom:.2em}}img,svg{{width:100%;height:auto;background:#fff;border:1px solid #d5dddd}}
table{{border-collapse:collapse;font-size:.9em;margin:.6em 0;background:#fff}}td,th{{border:1px solid #d5dddd;padding:.3em .6em;text-align:right}}
th{{background:#e6ecec}}td:first-child{{text-align:left}}.note{{color:#4b5858;font-size:.92em}}code{{font-family:'JetBrains Mono',monospace;font-size:.88em}}</style></head><body>
<h1>Empirisches Tiefenmodell: V3 an V1 angeglichen</h1>
<p class="note">2026-12-10. Skript <code>scripts/grafiken_methoden/tiefenmodell_empirisch.py</code>, Funktionen <code>netzwerke.centre_brightness</code>,
<code>netzwerke.empirical_network</code>, <code>netzwerke.gauss_network</code>. <b>Standard seit 2026-12-10 (Entscheidung Nutzer): das Gauß-Gesetz
z = {C.NET_DEPTH_LAW['width_nm']:.2f} nm · √ln({C.NET_DEPTH_LAW['I0']:.4f} / I)</b> (<code>NET_DEPTH_LAW</code>); Zustände, HyPoPy 3D und Diffusion der Gauss Simulation
werden damit neu gerechnet. Das lineare Modell unten war der erste Schritt dorthin.</p>
<h2>Warum V3 künstlich aussieht</h2>
<p>V3 rechnet die Tiefe aus der angepassten Helligkeit s, und s ist bei 1 gedeckelt. Rund ein Drittel der Fibrillenlänge liegt bei s ≈ 1, also z ≈ 0:
eine flache „Decke“. Wo s an Stabenden oder Kreuzungen abfällt, läuft die Tiefe steil nach unten: „Säulen“. V1 nimmt die Tiefe linear aus der Helligkeit des Bildes.</p>
<h2>Modell</h2>
<p><b>z = D · (a − b · I)</b>, begrenzt auf 0 … D. I ist die beobachtete Bildhelligkeit an der V3-Mittellinie relativ zu I<sub>max</sub> der V3-Anpassung
(1 px geglättet, entlang der Linie σ = {fit['smooth_nm']:.0f} nm; an X-Kreuzungen auf der unteren Fibrille ±{fit['cross_nm']:.0f} nm überbrückt).
Angepasst an {fit['n_points']} zugeordnete Punkte der 9 Bilder: <b>a = {fit['a']:.3f}, b = {fit['b']:.3f}</b> (kleinste Quadrate, Pearson {fit['pearson']:.2f});
reduzierte Hauptachse a = {fit['a_rma']:.3f}, b = {fit['b_rma']:.3f}. D global = Mittel der V1-Tiefen = {fit['D_global_nm']:.1f} nm.</p>
<p class="note">Geprüft und verworfen: Spline/isotone Kurve statt Gerade, Helligkeit plus s, Abstand zum Stabende, Stablänge (kein Gewinn); eine Tiefenskala je Bild aus den X-Kreuzungen von V3
wie bei V1 (die Helligkeitsstufe an der Kreuzung ist zu klein gegen die Schwankung entlang des Stabs; D3 käme bei 600–5800 nm heraus).</p>
<h2>Prüfung ohne das jeweilige Bild (leave one out, Mittel über 9 Bilder)</h2>
<table><tr><th>Gesetz</th><th>RMS z gegen V1 (nm)</th><th>Spearman</th><th>SD(z<sub>V3</sub>)/SD(z<sub>V1</sub>)</th></tr>{loo_rows}</table>
{svg}
<p class="note">A Helligkeit gegen relative V1-Tiefe (Stichprobe). B RMS je Bild. C–F Tiefe entlang der vier längsten zugeordneten Fibrillen von 013 (oben = 0).
G Längenanteil steiler als 45° zur Bildebene (Säulen), H Längenanteil an der Decke. <a href="../Methodenteil_Bilder/tiefenmodell_empirisch/tiefenmodell_empirisch.pdf">PDF</a></p>
<h2>Helligkeit gegen Tiefe: empirisch und linear</h2>
{svg_iz}
<p class="note">Beobachtete Helligkeit an der V3-Mittellinie gegen die relative V1-Tiefe, alle 9 Bilder zusammen (Median je 0,05 D, Band 25–75 %),
graue Linien = Median jedes Bildes. Gestrichelt das Modell nach I aufgelöst; dazu drei abflachende Formen, angepasst an die Mediane bis 0,9 D. Oben (z &lt; 0,2 D) ist die Helligkeit gesättigt (≈ 0,85), unten bleibt ein Boden
(≈ 0,23); dazwischen folgt sie der Geraden. <a href="../Methodenteil_Bilder/tiefenmodell_empirisch/tiefenmodell_I_von_z.pdf">PDF</a></p>
{iz_table}
{shape_table}
<h2>Gestalt der Netze (Mittel über 9 Bilder, im Feld von V3)</h2>
<table><tr><th>Netz</th><th>D (nm)</th><th>Tiefe Median (nm)</th><th>Tiefe SD (nm)</th><th>Decke (%)</th><th>Boden (%)</th><th>steiler 45° (%)</th>
<th>L<sub>p</sub> 3D (nm)</th><th>φ (%)</th><th>Steigung gegen V1</th></tr>{nat_rows}</table>
<h2>Bild 013 in 3D</h2>
<img src="data:image/png;base64,{png}" alt="013 in 3D: V1, V3 log (bisher), V3 Gauß (Standard)">
<p class="note">Schräg (Höhe 35°, Azimut 20°) und seitlich, Ausschnitt {C.GD_RECON_CROP_NM[0]:.0f} × {C.GD_RECON_CROP_NM[1]:.0f} nm, Röhren 10 nm, Farbe = Tiefe.
V3 Gauß = neuer Standard (NET_DEPTH_LAW), Schichttiefe = 99,5-%-Quantil der Tiefe. <a href="../Methodenteil_Bilder/tiefenmodell_empirisch/tiefenmodell_013_3d.pdf">PDF</a></p>
</body></html>"""
    PAGE.write_text(page, encoding="utf-8")
    V.index_entry(PAGE, "Empirisches Tiefenmodell: V3 an V1 angeglichen (Gauß-Gesetz = Standard)",
                  f"Neuer Standard: I = {C.NET_DEPTH_LAW['I0']:.3f} exp(−(z/{C.NET_DEPTH_LAW['width_nm']:.1f} nm)²), leave-one-out RMS "
                  f"{lm['Gauß, D global (Standard)']['rms_nm']:.0f} nm. Linear z = D (a − b I): a = {fit['a']:.2f}, b = {fit['b']:.2f}; leave-one-out RMS gegen V1 "
                  f"{lm['emp KQ, D global']['rms_nm']:.0f} nm (D global) bzw. {lm['emp KQ, D je Bild']['rms_nm']:.0f} nm (D je Bild) statt "
                  f"{lm['log (bisher)']['rms_nm']:.0f} nm. Keine Decke, keine Säulen; 013 in 3D.")


if __name__ == "__main__":
    main()
