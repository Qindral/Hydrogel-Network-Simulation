"""
Characteristic brightness steps at fibril crossings and the depth function derived from them (user, 2026-12-02: "Ich würde gerne die
charakteristischen Stufen gefunden werden, wo Fasern überschneiden. Hier kann man die Helligkeitsfunktion mappen. Da der Unterschied
der Tiefe zweimal der Durchmesser der Faser ist, der bei uns auf 5 Nanometer eingestellt wird. Könntest du damit alle Tiefen festlegen,
finde erst die Verteilung, dann die Funktion.").

Reading: at a crossing where the upper fibril lies on the lower one, their axes are 2 x 5 nm = DZ_NM = 10 nm apart in depth (5 nm =
the fibril radius used for the 3D tubes, decided by user 2026-11-25; the same rule as the ladder of 2026-11-25). Crossings with a gap
give larger steps, so touching crossings form a characteristic step (a peak) in the distribution.
Data: s along every rod of the occlusion fit with transparency from 2/3 (OCC_OUT / alpha / rods.json). Crossings: X intersections of
the centre lines (ladder.seg_intersections of the scratchpad, re-implemented here), at least END_NM from all four rod ends and at an
angle >= MIN_ANGLE_DEG (PROPOSED, as the ladder). Upper rod = larger s (occlusion model). Step variables per crossing:
  q = ln(s_up / s_low)  (a depth law z = -lam ln s gives the same q for the same depth step at every brightness)  and  ds = s_up - s_low.
Distribution: histogram and Gaussian kernel density (bandwidth BW, PROPOSED); peaks = local maxima. Bootstrap of the peak positions.
Function: z = A_NM - lam ln s with lam = DZ_NM / q*, q* = the peak taken as the touching step (CHOSEN_PEAK, see the report);
A_NM = 0 (s = 1 at z = 0: the brightest rod on top; the ladder fixes only depth differences) (PROPOSED).

Run:  .venv\\Scripts\\python.exe examples\\Methodenteil_Bilder\\stufen_kreuzungen.py
Output: OUTPUT_ROOT / "Methodenteil_Bilder" / stufen_kreuzungen.png/.pdf, stufen_kreuzungen.json, stufen_kreuzungen.csv
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.signal import argrelmax
from scipy.spatial import cKDTree
from scipy.stats import gaussian_kde, spearmanr

from hydrosim import config as C
from hydrosim import plotting as PL

import glocken_renderer as G

R_F_NM = 5.0                 # decided by user, 2026-11-25 ("r_f = 5nm"), restated 2026-12-02
DZ_NM = 2 * R_F_NM           # decided by user, 2026-12-02: depth step of two touching fibrils
END_NM = 5.0                 # PROPOSED (as the ladder of 2026-11-25): X crossing, not T or touching ends
MIN_ANGLE_DEG = 30.0         # PROPOSED (as the ladder)
BW = 0.2                     # PROPOSED: kernel bandwidth (scipy factor)
CHOSEN_PEAK = 1              # PROPOSED: index of the q peak taken as the touching step (0 = smallest q); see the report
A_NM = 0.0                   # PROPOSED: zero point, z(s = 1) = 0
N_BOOT = 2000
OCC_DIR = Path(C.OCC_OUT) / "alpha"


def intersections(rods):
    """X intersections of the polylines (x_nm, y_nm) of different rods: rod indices, arc lengths at the crossing, position, |cos|."""
    segs = []
    for i, r in enumerate(rods):
        x, y = np.asarray(r["x_nm"]), np.asarray(r["y_nm"])
        s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(x), np.diff(y)))])
        for j in range(len(x) - 1):
            segs.append((i, x[j], y[j], x[j + 1], y[j + 1], s[j], s[j + 1]))
    S = np.array(segs)
    mid = np.column_stack([(S[:, 1] + S[:, 3]) / 2, (S[:, 2] + S[:, 4]) / 2])
    half = np.hypot(S[:, 3] - S[:, 1], S[:, 4] - S[:, 2]).max()
    pairs = cKDTree(mid).query_pairs(half * 1.01, output_type="ndarray")
    pairs = pairs[S[pairs[:, 0], 0] != S[pairs[:, 1], 0]]
    a, b = S[pairs[:, 0]], S[pairs[:, 1]]
    p, r = a[:, 1:3], a[:, 3:5] - a[:, 1:3]
    q, s = b[:, 1:3], b[:, 3:5] - b[:, 1:3]
    den = r[:, 0] * s[:, 1] - r[:, 1] * s[:, 0]
    with np.errstate(divide="ignore", invalid="ignore"):
        t = ((q - p)[:, 0] * s[:, 1] - (q - p)[:, 1] * s[:, 0]) / den
        u = ((q - p)[:, 0] * r[:, 1] - (q - p)[:, 1] * r[:, 0]) / den
    ok = (np.abs(den) > 1e-12) & (t >= 0) & (t < 1) & (u >= 0) & (u < 1)
    out = []
    for k in np.flatnonzero(ok):
        out.append({"i": int(a[k, 0]), "j": int(b[k, 0]), "sa": a[k, 5] + t[k] * (a[k, 6] - a[k, 5]),
                    "sb": b[k, 5] + u[k] * (b[k, 6] - b[k, 5]), "x": float(p[k, 0] + t[k] * r[k, 0]),
                    "y": float(p[k, 1] + t[k] * r[k, 1]),
                    "cos": abs(float(r[k] @ s[k] / np.linalg.norm(r[k]) / np.linalg.norm(s[k])))})
    return out


def peaks(v, gmax, bw=BW):
    g = np.linspace(0, gmax, 1601)
    d = gaussian_kde(v, bw_method=bw)(g)
    i = argrelmax(d)[0]
    i = i[d[i] > 0.05 * d.max()]
    return g, d, g[i]


def known_answer():
    """Two crossing lines are found once at the right place; the peaks of a two-component sample are recovered."""
    rods = [{"x_nm": [0, 20], "y_nm": [10, 10]}, {"x_nm": [10, 10], "y_nm": [0, 20]}]
    X = intersections(rods)
    assert len(X) == 1 and abs(X[0]["x"] - 10) < 1e-9 and abs(X[0]["y"] - 10) < 1e-9 and X[0]["cos"] < 1e-9
    rng = np.random.default_rng(0)
    v = np.concatenate([rng.normal(0.2, 0.05, 300), rng.normal(0.7, 0.08, 300)])
    _, _, pk = peaks(v, 1.5)
    assert len(pk) == 2 and abs(pk[0] - 0.2) < 0.03 and abs(pk[1] - 0.7) < 0.04, pk


def main():
    """--folder: another fit in OCC_OUT (e.g. alpha_join_xy, the joined rods with XY fit); outputs then get the suffix _<folder>."""
    global OCC_DIR
    import argparse
    ap = argparse.ArgumentParser(description="characteristic brightness steps at crossings")
    ap.add_argument("--folder", default="alpha")
    ap.add_argument("--side", type=float, default=0.0,
                    help="s of the lower rod taken SIDE nm before and after the crossing along it (mean), where it is visible "
                         "(PROPOSED 12 nm for fits with dense knots; 0 = at the crossing, as the first analysis)")
    args = ap.parse_args()
    OCC_DIR = Path(C.OCC_OUT) / args.folder
    sfx = ("" if args.folder == "alpha" else f"_{args.folder}") + (f"_side{args.side:g}" if args.side > 0 else "")
    known_answer()
    rods = json.loads((OCC_DIR / "rods.json").read_text(encoding="utf-8"))
    arc = [np.concatenate([[0], np.cumsum(np.hypot(np.diff(r["x_nm"]), np.diff(r["y_nm"])))]) for r in rods]
    X = intersections(rods)
    rows = []
    for c in X:
        i, j = c["i"], c["j"]
        if min(c["sa"], arc[i][-1] - c["sa"], c["sb"], arc[j][-1] - c["sb"]) < END_NM:
            continue
        ang = float(np.degrees(np.arccos(min(c["cos"], 1.0))))
        if ang < MIN_ANGLE_DEG:
            continue
        s1, s2 = np.interp(c["sa"], arc[i], rods[i]["s"]), np.interp(c["sb"], arc[j], rods[j]["s"])
        if args.side > 0:                        # the lower rod is hidden at the crossing: take it beside the crossing
            lo_i, lo_c = (j, c["sb"]) if s1 >= s2 else (i, c["sa"])
            pts = [lo_c - args.side, lo_c + args.side]
            pts = [v for v in pts if 0 <= v <= arc[lo_i][-1]]
            if not pts:
                continue
            s_side = float(np.mean(np.interp(pts, arc[lo_i], rods[lo_i]["s"])))
            if s1 >= s2:
                s2 = s_side
            else:
                s1 = s_side
            if min(s1, s2) <= 0 or s_side > max(s1, s2):
                continue
        rows.append({"x_nm": c["x"], "y_nm": c["y"], "angle_deg": ang, "rod_up": rods[i if s1 >= s2 else j]["rod_id"],
                     "rod_low": rods[j if s1 >= s2 else i]["rod_id"], "s_up": max(s1, s2), "s_low": min(s1, s2)})
    up = np.array([r["s_up"] for r in rows])
    lo = np.array([r["s_low"] for r in rows])
    q, ds = np.log(up / lo), up - lo
    gq, dq, pq = peaks(q, 2.0)
    gs, dsd, ps = peaks(ds, 0.8)
    rng = np.random.default_rng(1)
    boot = []
    for _ in range(N_BOOT):
        _, _, pb = peaks(rng.choice(q, len(q)), 2.0)
        ref = pq[CHOSEN_PEAK] if len(pq) > CHOSEN_PEAK else pq[np.argmin(np.abs(pq - 0.65))]
        near = pb[np.argmin(np.abs(pb - ref))] if len(pb) else np.nan
        boot.append(near)
    boot = np.array(boot)
    q_star = float(pq[CHOSEN_PEAK]) if len(pq) > CHOSEN_PEAK else float(pq[np.argmin(np.abs(pq - 0.65))])
    lam = DZ_NM / q_star
    lam_ci = sorted(DZ_NM / np.percentile(boot[np.isfinite(boot)], [97.5, 2.5]))
    in_peak = np.abs(q - q_star) < 0.25
    rho_level = spearmanr(0.5 * (up + lo)[in_peak], q[in_peak])[0] if in_peak.sum() > 5 else np.nan
    z_of = lambda s: A_NM - lam * np.log(np.clip(s, 0.02, 1.0))
    s_all = np.concatenate([np.asarray(r["s"], float) for r in rods])
    z_all = z_of(s_all)
    with open(G.OUT_DIR / f"stufen_kreuzungen{sfx}.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()) + ["q", "dz_nm_with_lam"])
        w.writeheader()
        for r, qq in zip(rows, q):
            w.writerow({**r, "q": qq, "dz_nm_with_lam": lam * qq})
    summ = {"n_intersections": len(X), "n_crossings_used": len(rows), "END_NM": END_NM, "MIN_ANGLE_DEG": MIN_ANGLE_DEG, "BW": BW,
            "q_peaks": pq.round(4).tolist(), "ds_peaks": ps.round(4).tolist(), "q_pct_5_25_50_75_95": np.percentile(q, [5, 25, 50, 75, 95]).round(3).tolist(),
            "chosen_peak": CHOSEN_PEAK, "q_star": q_star, "q_star_boot_ci95": np.percentile(boot[np.isfinite(boot)], [2.5, 97.5]).tolist(),
            "lam_nm": lam, "lam_ci95_nm": lam_ci, "A_nm": A_NM, "DZ_NM": DZ_NM,
            "spearman_level_vs_q_in_peak": float(rho_level), "n_in_peak": int(in_peak.sum()),
            "steps_of_low_peak_nm": float(lam * pq[0]) if len(pq) > 1 else None,
            "z_pct_5_25_50_75_95_nm": np.percentile(z_all, [5, 25, 50, 75, 95]).round(2).tolist(),
            "lam_from_V1_fit_nm": 17.0}
    (G.OUT_DIR / f"stufen_kreuzungen{sfx}.json").write_text(json.dumps(summ, indent=1), encoding="utf-8")
    # ── figure ──
    img = np.load(OCC_DIR / "observed.npy")
    px = json.loads((OCC_DIR / "summary.json").read_text(encoding="utf-8"))["pixel_nm"]
    h, w = img.shape
    with PL.style():
        fig = plt.figure(figsize=(PL.WIDTH["full"], 6.0), constrained_layout=True)
        gsp = fig.add_gridspec(2, 3)
        a = fig.add_subplot(gsp[0, 0])
        a.imshow(img, cmap="gray", alpha=0.5)
        sc = a.scatter([r["x_nm"] / px for r in rows], [r["y_nm"] / px for r in rows], c=q, cmap=G.CMAP, vmin=0, vmax=1.2, s=6, lw=0)
        a.set_xlim(-0.5, w - 0.5)
        a.set_ylim(h - 0.5, -0.5)
        a.set_axis_off()
        a.set_title(f"{len(rows)} X crossings", fontsize=7)
        fig.colorbar(sc, ax=a, shrink=0.7, pad=0.01).set_label(r"$q = \ln(s_{up}/s_{low})$", fontsize=6)
        PL.panel_label(a, "A", x=-0.05, y=1.15)
        b = fig.add_subplot(gsp[0, 1])
        b.hist(q, bins=np.arange(0, 2.01, 0.08), color="0.8", density=True)
        b.plot(gq, dq, color="k", lw=1.0)
        for k, p_ in enumerate(pq):
            b.axvline(p_, color=G.COLORS[2] if abs(p_ - q_star) < 1e-12 else "0.4", lw=1.2 if abs(p_ - q_star) < 1e-12 else 0.8, ls="-" if abs(p_ - q_star) < 1e-12 else "--")
        b.axvspan(*np.percentile(boot[np.isfinite(boot)], [2.5, 97.5]), color=G.COLORS[2], alpha=0.15, lw=0)
        b.set_xlabel(r"step $q = \ln(s_{up}/s_{low})$")
        b.set_ylabel("Density")
        b.set_title("peaks " + ", ".join(f"{v:.2f}" for v in pq) + f"; 10 nm step: {q_star:.2f}", fontsize=7)
        PL.panel_label(b, "B", x=-0.25, y=1.1)
        c = fig.add_subplot(gsp[0, 2])
        c.scatter(up, lo, s=5, color=G.COLORS[1], lw=0, alpha=0.7)
        sx = np.linspace(0.02, 1, 100)
        c.plot(sx, sx, color="0.6", lw=0.6, ls=":")
        for k, p_ in enumerate(pq):
            c.plot(sx, sx * np.exp(-p_), color=G.COLORS[2] if abs(p_ - q_star) < 1e-12 else "0.4", lw=1.0 if abs(p_ - q_star) < 1e-12 else 0.7,
                   ls="-" if abs(p_ - q_star) < 1e-12 else "--")
        c.set_xlim(0, 1)
        c.set_ylim(0, 1)
        c.set_xlabel(r"$s_{up}$")
        c.set_ylabel(r"$s_{low}$")
        c.set_title(f"lines: the q peaks", fontsize=7)
        PL.panel_label(c, "C", x=-0.25, y=1.1)
        d = fig.add_subplot(gsp[1, 0])
        d.hist(ds, bins=np.arange(0, 0.81, 0.04), color="0.8", density=True)
        d.plot(gs, dsd, color="k", lw=1.0)
        for p_ in ps:
            d.axvline(p_, color="0.4", lw=0.8, ls="--")
        d.set_xlabel(r"step $\Delta s = s_{up} - s_{low}$")
        d.set_ylabel("Density")
        d.set_title("peaks " + ", ".join(f"{v:.2f}" for v in ps), fontsize=7)
        PL.panel_label(d, "D", x=-0.25, y=1.1)
        e = fig.add_subplot(gsp[1, 1])
        e.plot(sx, z_of(sx), color=G.COLORS[2], lw=1.6, label=rf"$z = -{lam:.1f}\,\ln s$ (crossings)")
        e.fill_between(sx, A_NM - lam_ci[0] * np.log(sx), A_NM - lam_ci[1] * np.log(sx), color=G.COLORS[2], alpha=0.15, lw=0)
        e.plot(sx, 6.0 - 17.0 * np.log(sx), color="0.4", lw=1.0, ls="--", label=r"$z = 6.0 - 17.0\,\ln s$ (V1 fit)")
        e.set_xlim(0, 1)
        e.set_ylim(0, 70)
        e.set_xlabel("s")
        e.set_ylabel("depth z (nm)")
        e.legend(fontsize=6, frameon=False)
        PL.panel_label(e, "E", x=-0.25, y=1.1)
        f = fig.add_subplot(gsp[1, 2])
        ez = np.arange(0, 70.1, 1.5)
        midz = 0.5 * (ez[1:] + ez[:-1])
        nz, _ = np.histogram(z_all, ez)
        zn = matplotlib.colors.Normalize(*np.percentile(z_all, [2, 98]))
        f.bar(midz, nz, width=ez[1] - ez[0], color=G.CMAP.reversed()(zn(midz)), lw=0, label=f"crossings (median {np.median(z_all):.1f} nm)")
        f.hist(6.0 - 17.0 * np.log(np.clip(s_all, 0.02, 1)), bins=ez, histtype="step", color="0.4", ls="--", lw=0.9,
               label=f"V1 fit (median {np.median(6.0 - 17.0 * np.log(np.clip(s_all, 0.02, 1))):.1f} nm)")
        f.set_xlim(0, ez[-1])
        f.set_xlabel("depth z (nm)")
        f.set_ylabel("Rod length (nm)")
        f.legend(fontsize=6, frameon=False)
        PL.panel_label(f, "F", x=-0.25, y=1.1)
        fig.savefig(G.OUT_DIR / f"stufen_kreuzungen{sfx}.pdf")
        out = PL.save(fig, G.OUT_DIR / f"stufen_kreuzungen{sfx}.png")
    print(json.dumps(summ, indent=1))
    print("figure:", out)


if __name__ == "__main__":
    main()
