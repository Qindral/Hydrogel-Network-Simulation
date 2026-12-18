"""
Persistence length of the fibrils of the 3D simulation by the mean square end-to-end distance: dissertation figures and data (user,
2026-12-15, docs/task_persistenzlaenge.md: "Gauss gepoolt mit den relevanten Bildern mit Mean Square End-to-End Distance ist das
Relevante für meine Arbeit. Speichere dazu das PDF ab und die Werte des PDF ohne die erklärenden Texte, ohne die Anzahl der
ausgewerteten Fibrillen. Das kommt alles ins beiliegende CSV. Und LP mit Unsicherheit angegeben. Die gleiche Grafik dann nochmal auf
einen Logplot.").

Data: the reconstructions of pipeline C.GD_LP_PIPELINE (Gauss Simulation) of the images C.NET_IMAGES (hydrosim.recon.netzwerke.network),
the same input and selection as scripts/netzwerke/persistenzlaenge.py (pooled): long and top-lying fibrils of every image
(hydrosim.persistenz.select, thresholds LP_*), pooled. Estimator C.GD_LP_METHOD: persistenz.msed, <R^2>(s) of all sub-pieces of contour
length s, worm-like chain + noise constant c fitted on LP_TANGENT_NM-LP_FIT_MAX_NM, 2D = xy projection (lambda = 2 Lp, chains lying
flat), 3D = with depth (lambda = Lp). Uncertainty of Lp: standard deviation of the bootstrap over the fibrils (LP_N_BOOT draws, seed 0),
and its 68 % interval. Same numbers as the pooled Gauss row of persistenzlaenge.py.

Figures (no explanatory text and no fibril count in the figures; all of it in the CSV): data 2D / 3D with 68 % band, worm-like-chain
fits with Lp +- SD in the legend, straight rod s^2 dashed. Separations with fewer than LP_MIN_PAIRS pairs are not shown.

Outputs C.GD_OUT/02_Rekonstruktion_3D:
  abb_rek6_msed.pdf               linear axes
  abb_rek6_msed_log.pdf           the same graph, log-log
  abb_rek6_msed_daten.csv         block 1: results and explanations (Lp, SD, 68 % interval, c, fit range, fibrils, lengths, images,
                                  formula, selection); empty row; block 2: the values of the figures per s (data, band, pairs, fits,
                                  straight rod). Read block 2 with pandas.read_csv(..., skiprows=<row of the header "s_nm">).
  abb_rek6_persistenzlaenge_msed.json   sidecar with the numbers shown.

Run from file: scripts/grafiken_data/abb_rek6_persistenzlaenge_msed.py
"""
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402

import _common as K  # noqa: E402
from hydrosim import persistenz as PZ  # noqa: E402
from hydrosim.recon import netzwerke as NW  # noqa: E402

C, PL, plt = K.C, K.PL, K.plt
NAME = "abb_rek6_msed"
SERIES = {2: ("2D", PL.CAT_A), 3: ("3D", PL.CAT_B)}


def field_of(net):
    W, H, _ = net.box
    x0, y0 = net.origin
    return (x0, x0 + W, y0, y0 + H)


def pooled_lines():
    """Long, top-lying fibrils of every image (as persistenzlaenge.analyse_network) and the selection rows."""
    lines, rows_all = [], []
    for im in C.NET_IMAGES:
        net = NW.network(im, C.GD_LP_PIPELINE)
        rows = PZ.select(net.fibrils, field_of(net))
        lines += [net.fibrils[r["index"]] for r in rows if r["selected"]]
        rows_all += [{"image": im, **r} for r in rows]
        print(f"  {im}: {sum(r['selected'] for r in rows)} of {len(rows)} fibrils long and top-lying", flush=True)
    return lines, rows_all


def shown(res):
    """Mask of the separations shown: enough pairs and a positive value."""
    return (res["count"] >= C.LP_MIN_PAIRS) & (res["corr"] > 0)


def fit_curve(res):
    """Worm-like-chain fit + c on the s grid inside the fit range (NaN outside)."""
    s = res["ds"]
    f0, f1 = res["fit_range_nm"]
    inside = (s >= f0) & (s <= f1)
    return np.where(inside, PZ.msed_wlc(s, res["Lp"], res["dims"]) + res["c"], np.nan)


def lp_text(res):
    return f"$L_p$ = {res['Lp']:.0f} ± {res['sd']:.0f} nm"


def figure(res, path, log):
    W = PL.WIDTH["narrow"]
    with PL.style():
        fig, ax = plt.subplots(figsize=(W, W / PL.RATIO), constrained_layout=True)
        smax = 0.0
        for d, (lab, (base, dark)) in SERIES.items():
            r = res[d]
            ok = shown(r)
            s = r["ds"][ok]
            smax = max(smax, s[-1])
            ax.fill_between(s, r["band"][0][ok], r["band"][1][ok], color=base, alpha=0.25, lw=0)
            ax.plot(s, r["corr"][ok], color=base, lw=1.2, label=lab)
            fc = fit_curve(r)
            m = np.isfinite(fc)
            ax.plot(r["ds"][m], fc[m], color=dark, lw=1.5, label=f"fit {lab}: {lp_text(r)}")
        s0 = 1.0 if log else 0.0
        sr = np.linspace(s0, smax, 400)
        ax.plot(sr, sr ** 2, color="black", lw=1.2, ls=PL.DASH_THEORY, label="straight rod, $s^2$")
        ax.set_xlabel("Separation along the contour s (nm)")
        ax.set_ylabel(r"$\langle R^2(s)\rangle$ (nm$^2$)")
        if log:
            ax.set_xscale("log")
            ax.set_yscale("log")
            PL.add_log_minor_ticks(ax)
            ax.set_xlim(s0, smax)
        else:
            top = max(np.nanmax(np.where(shown(res[d]), res[d]["corr"], np.nan)) for d in SERIES)
            ax.set_xlim(0, smax)
            ax.set_ylim(0, 1.15 * top)
        ax.legend(loc="upper left", frameon=False)
        return K.save_plot(fig, path)


def length_stats(rows, key):
    L = np.array([r[key] for r in rows if r["selected"] and r["complete"]])
    return {"n": int(len(L)), "median": float(np.median(L)), "mean": float(L.mean()), "sd": float(L.std(ddof=1))}


def write_csv(path, res, rows, n_lines):
    r2, r3 = res[2], res[3]
    lx, l3 = length_stats(rows, "length_xy_nm"), length_stats(rows, "length_3d_nm")
    images = ", ".join(C.NET_IMAGES)
    results = [
        ("Lp", r2["Lp"], r3["Lp"], "nm", "Persistenzlänge, Fit Wurmkette an <R^2>(s)"),
        ("Lp Unsicherheit (SD)", r2["sd"], r3["sd"], "nm", f"Standardabweichung des Bootstraps über die Fibrillen ({C.LP_N_BOOT} Ziehungen)"),
        ("Lp 68 % untere Grenze", r2["ci68"][0], r3["ci68"][0], "nm", "16. Perzentil des Bootstraps"),
        ("Lp 68 % obere Grenze", r2["ci68"][1], r3["ci68"][1], "nm", "84. Perzentil des Bootstraps"),
        ("Rauschkonstante c", round(r2["c"], 3), round(r3["c"], 3), "nm^2", "additiver Anteil im Fit (Rauschen der Mittellinie), c >= 0"),
        ("Fitbereich von", r2["fit_range_nm"][0], r3["fit_range_nm"][0], "nm", "Konturabstand s"),
        ("Fitbereich bis", r2["fit_range_nm"][1], r3["fit_range_nm"][1], "nm", "Konturabstand s"),
        ("Anzahl ausgewerteter Fibrillen", n_lines, n_lines, "", f"lang (xy-Länge >= {C.LP_MIN_LENGTH_NM:g} nm) und obenliegend "
         f"(an <= {C.LP_TOP_MAX_UNDER} echten Kreuzungen unter einer anderen Fibrille), alle Bilder gepoolt"),
        ("davon vollständig im Bild", lx["n"], l3["n"], "", f"beide Enden >= {C.LP_EDGE_NM:g} nm vom Feldrand; nur diese für die Länge"),
        ("Konturlänge Median", lx["median"], l3["median"], "nm", "vollständige Fibrillen; 2D = xy-Projektion, 3D = mit Tiefe"),
        ("Konturlänge Mittel", lx["mean"], l3["mean"], "nm", "vollständige Fibrillen"),
        ("Konturlänge SD", lx["sd"], l3["sd"], "nm", "vollständige Fibrillen"),
        ("Anzahl Bilder", len(C.NET_IMAGES), len(C.NET_IMAGES), "", images),
        ("Mindestzahl Paare je s", C.LP_MIN_PAIRS, C.LP_MIN_PAIRS, "", "Abstände mit weniger Paaren weder gefittet noch gezeigt"),
    ]
    notes = [
        ("Modell", "<R^2>(s) = 2 lam [s - lam (1 - exp(-s/lam))] + c; 2D: lam = 2 Lp (Kette liegt flach), 3D: lam = Lp"),
        ("Daten", f"{C.RECON_PIPELINE_NAMES[C.GD_LP_PIPELINE]} ({C.GD_DIFF_SIM_LABEL}), 20 mg/mL, Bilder < 2 nm/px; Mittellinien je 1 nm "
                  "Bogenlänge neu abgetastet, alle Teilstücke der Konturlänge s jeder Fibrille"),
        ("Band", "68 % der Bootstrap-Kurven (16. bis 84. Perzentil) über die Fibrillen"),
        ("Gerader Stab", "<R^2> = s^2 (Grenzfall Lp -> unendlich), gestrichelt"),
        ("Skript", "scripts/grafiken_data/abb_rek6_persistenzlaenge_msed.py; Abbildungen abb_rek6_msed.pdf (linear), "
                   "abb_rek6_msed_log.pdf (log-log)"),
    ]
    s = r2["ds"]
    show2, show3 = shown(r2), shown(r3)
    f2, f3 = fit_curve(r2), fit_curve(r3)
    num = lambda v, ok=True: "" if (not ok) or not np.isfinite(v) else f"{v:.6g}"  # noqa: E731
    path = Path(path).with_suffix(".csv")
    with open(path, "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh)
        w.writerow(["Kennwert", "2D", "3D", "Einheit", "Erläuterung"])
        for k, a, b, u, e in results:
            w.writerow([k, num(float(a)), num(float(b)), u, e])
        for k, e in notes:
            w.writerow([k, "", "", "", e])
        w.writerow([])
        w.writerow(["s_nm", "R2_2D_mean_nm2", "R2_2D_p16_nm2", "R2_2D_p84_nm2", "pairs_2D", "fit_2D_nm2",
                    "R2_3D_mean_nm2", "R2_3D_p16_nm2", "R2_3D_p84_nm2", "pairs_3D", "fit_3D_nm2", "straight_rod_nm2"])
        for i in np.flatnonzero(show2 | show3):
            w.writerow([f"{s[i]:g}",
                        num(r2["corr"][i], show2[i]), num(r2["band"][0][i], show2[i]), num(r2["band"][1][i], show2[i]),
                        int(r2["count"][i]) if show2[i] else "", num(f2[i]),
                        num(r3["corr"][i], show3[i]), num(r3["band"][0][i], show3[i]), num(r3["band"][1][i], show3[i]),
                        int(r3["count"][i]) if show3[i] else "", num(f3[i]), num(s[i] ** 2)])
    print(f"  data   {path}")
    return {"lengths_xy": lx, "lengths_3d": l3}


def main():
    out = K.folder("recon")
    lines, rows = pooled_lines()
    dist = {d: PZ.distances(lines, d) for d in (2, 3)}
    res = {d: PZ.msed(lines, d, dist=dist[d]) for d in (2, 3)}
    for d in (2, 3):
        r = res[d]
        print(f"  MSED {d}D: Lp {r['Lp']:.1f} +- {r['sd']:.1f} nm (68 %: {r['ci68'][0]:.1f}-{r['ci68'][1]:.1f}), c {r['c']:.3g} nm2")
    figure(res, out / NAME, log=False)
    figure(res, out / f"{NAME}_log", log=True)
    extra = write_csv(out / f"{NAME}_daten", res, rows, len(lines))
    K.sidecar(out / "abb_rek6_persistenzlaenge_msed", {
        "pipeline": C.GD_LP_PIPELINE, "method": C.GD_LP_METHOD, "images": list(C.NET_IMAGES), "n_fibrils": len(lines),
        **{f"{d}d": PZ.summary(res[d]) for d in (2, 3)}, **extra})
    return 0


if __name__ == "__main__":
    sys.exit(main())
