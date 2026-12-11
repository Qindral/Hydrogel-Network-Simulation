"""
Figures and tables of the diffusion and the 3D HyPoPy evaluation in the networks of both pipelines (user, 2026-12-10,
docs/task_netzwerke_torch_gauss.md: "Die Grafik mit Amsden Fit L=1 und L=1.3 soll aufgeführt werden. Zudem eine Grafik mit 35 und 50 in
abhängigkeit mit Lambda mit den eingetragenen gemessenen werten als horizontale Linie"; "Zudem soll es bei 3D den Hypopy die Hypopy
Auswertung geben").

Reads only the caches of scripts/netzwerke/netzwerke_diffusion.py (C.NET_STATE_OUT/<pipeline>/<image>/lam<lambda>/: state.json,
lang_d<d>.json). A state whose size series is not complete yet is left out and listed as missing (run this script again later).
  Series      hydrosim.recon.netzwerke.series_points: sizes C.NET_PARTICLES_NM small to large up to the first stuck particle (D/D0 <=
              C.NET_STUCK_RATIO or no percolating pore cluster); that one and all larger sizes count with D/D0 = C.NET_STUCK_RATIO
              (user's value for "stecken bleiben"), error 0.
  Mean        over the images of a pipeline, error SD / sqrt(n) (netzwerke.mean_over_networks); sizes where all images are stuck are
              not fitted.
  Amsden      the user's _fit_xi, r_f = GD_AMSDEN_RF_NM, over the means (netzwerke.amsden_xi); SPT 20 mg/mL (GD_SPT_SIZE_DATA, rows
              "SPT" in the fit: DLS diameters 34.8 / 50.5 nm) with its own fit, as scripts/grafiken_data/abb_amsden_3d.py.
Figures (PDF + SVG preview), C.NET_OUT / "Diffusion":
  abb_amsden_torch_gauss.pdf  A lambda = 1, B lambda = 1.3: mean D/D0 of Torch and Gauss Simulation with their Amsden fits, SPT points
                              and SPT fit; y linear 0-1.
  abb_35_50_lambda.pdf        A 35 nm, B 50 nm: mean D/D0 against lambda (C.NET_LAMBDAS) of both pipelines (single images thin), the
                              measured SPT value of that particle as a horizontal line with its error band; y logarithmic (stuck = 0.001).
  abb_hypopy_3d.pdf           HyPoPy in the 3D boxes (hypopy_bridge.cross_sections: local thickness LT and EDM of the cuts), 3D cavity
                              (local thickness mean) and throat against lambda, both pipelines.
Tables: diffusion_punkte.csv (every state and size), amsden.csv, hypopy_3d.csv; alles.json. HTML page
HTML_Seiten/38_diffusion_torch_gauss.html with an entry in 00_Inhaltsverzeichnis.html.

Run from file: scripts/netzwerke/netzwerke_diffusion_abb.py   (any time; uses what netzwerke_diffusion.py has finished)
"""
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

from hydrosim import config as C  # noqa: E402
from hydrosim import plotting as PL  # noqa: E402
from hydrosim.recon import netzwerke as NW  # noqa: E402

import netzwerke_vergleich as V  # noqa: E402

OUT = Path(C.NET_OUT) / "Diffusion"
PAGE = V.PAGES / "38_diffusion_torch_gauss.html"
PIPES = ("torch", "gauss")
COL = {"torch": PL.CAT_B, "gauss": PL.CAT_A}
NAME = C.RECON_PIPELINE_NAMES
SPT_COL = PL.REFERENCE
SIZES = tuple(float(d) for d in C.NET_PARTICLES_NM)


def lam_dir(pipe, image, lam):
    return Path(C.NET_STATE_OUT) / pipe / image / f"lam{lam:.6f}"


def read_state(pipe, image, lam):
    d = lam_dir(pipe, image, lam)
    st = json.loads((d / "state.json").read_text(encoding="utf-8")) if (d / "state.json").exists() else None
    rows = {}
    for s in SIZES:
        p = d / f"lang_d{s:g}.json"
        rows[s] = json.loads(p.read_text(encoding="utf-8")) if p.exists() else None
    return st, rows


def spt_measured():
    """SPT D_eff/D0 of the particles in the fit of the SPT chapter (GD_SPT_SIZE_DATA): DLS diameter, D_eff/D0, error (as
    scripts/grafiken_data/tab_laengenskalen.spt_measured)."""
    t = pd.read_csv(C.GD_SPT_SIZE_DATA, encoding="utf-8-sig")
    t = t[(t["method"] == "SPT") & t["in_fit"].astype(bool)].sort_values("diameter_nm")
    d, y, e = (t[c].to_numpy(float) for c in ("diameter_nm", "deff_over_d0", "deff_over_d0_err"))
    xi, xe = NW.amsden_xi(d, y, e)
    return {"d": d, "y": y, "e": e, "xi": xi, "xi_err": xe}


def collect():
    data = {p: {} for p in PIPES}
    for pipe in PIPES:
        for lam in C.NET_LAMBDAS:
            pts, states, missing = {}, {}, []
            for im in C.NET_IMAGES:
                st, rows = read_state(pipe, im, lam)
                sp = NW.series_points(rows, SIZES) if st is not None else None
                if st is not None:
                    states[im] = st
                if sp is None:
                    missing.append(im)
                    continue
                pts[im] = (sp, rows)
            mean = NW.mean_over_networks([p for p, _ in pts.values()]) if pts else []
            fit = [m for m in mean if m["in_fit"]]
            xi = NW.amsden_xi([m["d_nm"] for m in fit], [m["mean"] for m in fit], [m["err"] for m in fit]) if len(fit) >= 1 else (np.nan, np.nan)
            data[pipe][lam] = {"points": pts, "states": states, "missing": missing, "mean": mean, "xi": xi}
    return data


def fig_amsden(data, spt, path):
    dd = np.linspace(0, 85, 400)
    W = PL.WIDTH["full"]
    with PL.style():
        fig, axs = plt.subplots(1, 2, figsize=(W, W / PL.RATIO * 0.66), sharey=True, constrained_layout=True)
        for ax, lam, lab in zip(axs, (1.0, 1.3), "AB"):
            ax.plot(dd, NW.amsden_curve(dd, spt["xi"]), color=SPT_COL[1], lw=1.0, ls=PL.DASH_THEORY, zorder=2)
            ax.errorbar(spt["d"], spt["y"], yerr=spt["e"], fmt="*", ms=8, color=SPT_COL[0], mec=SPT_COL[1], ecolor=SPT_COL[1], capsize=2, zorder=5)
            txt = [f"SPT: ξ = {spt['xi']:.1f} ± {spt['xi_err']:.1f} nm"]
            for pipe in PIPES:
                r = data[pipe].get(lam)
                if not r or not r["mean"]:
                    txt.append(f"{NAME[pipe]}: noch nicht gerechnet")
                    continue
                base, dark = COL[pipe]
                d = np.array([m["d_nm"] for m in r["mean"]])
                y = np.array([m["mean"] for m in r["mean"]])
                e = np.array([m["err"] for m in r["mean"]])
                ax.plot(d, y, "-", color=base, lw=0.8, zorder=3)
                ax.errorbar(d, y, yerr=e, fmt="o", ms=4, color=base, mec=dark, ecolor=dark, elinewidth=0.8, capsize=1.8, zorder=3)
                if np.isfinite(r["xi"][0]):
                    ax.plot(dd, NW.amsden_curve(dd, r["xi"][0]), color=dark, lw=1.3, zorder=4)
                txt.append(f"{NAME[pipe]} ({len(r['points'])} Netze): ξ = {r['xi'][0]:.1f} ± {r['xi'][1]:.1f} nm")
            ax.text(0.97, 0.97, "\n".join(txt), transform=ax.transAxes, ha="right", va="top", fontsize=6)
            ax.set_ylim(0, 1.0)
            ax.set_xlim(0, 85)
            ax.set_xlabel("Partikeldurchmesser (nm)")
            ax.set_title("nativ (λ = 1)" if lam == 1 else f"gestreckt +{100 * (lam - 1):.0f} % (λ = {lam:g})", fontsize=8)
            PL.panel_label(ax, lab, x=-0.2 if lab == "A" else -0.08, y=1.06)
        axs[0].set_ylabel(r"$D_\mathrm{eff}/D_0$")
        hs = [Line2D([], [], color=COL[p][0], lw=0.8, marker="o", ms=4, mec=COL[p][1], label=f"{NAME[p]}, Mittel ± SEM") for p in PIPES]
        hs += [Line2D([], [], color=COL[p][1], lw=1.3, label=f"Amsden-Fit {NAME[p]}") for p in PIPES]
        hs += [Line2D([], [], ls="", marker="*", ms=8, color=SPT_COL[0], mec=SPT_COL[1], label="SPT (natives Gel)"),
               Line2D([], [], color=SPT_COL[1], lw=1.0, ls=PL.DASH_THEORY, label="Amsden-Fit SPT")]
        fig.legend(handles=hs, loc="outside lower center", ncol=3, fontsize=6, frameon=False)
        fig.savefig(path)
        fig.savefig(path.with_suffix(".svg"))
        plt.close(fig)


def fig_lambda(data, spt, path):
    lams = np.array(sorted(C.NET_LAMBDAS))
    with PL.style():
        fig, axs = plt.subplots(1, 2, figsize=(PL.WIDTH["full"], PL.WIDTH["full"] / PL.RATIO * 0.62), sharey=True, constrained_layout=True)
        for ax, size, lab in zip(axs, (35.0, 50.0), "AB"):
            k = int(np.argmin(np.abs(spt["d"] - size)))
            if abs(spt["d"][k] - size) < 3:
                y, e = spt["y"][k], spt["e"][k]
                ax.axhspan(max(y - e, 1e-4), y + e, color=SPT_COL[0], alpha=0.15, lw=0)
                ax.axhline(y, color=SPT_COL[1], lw=1.0, label=f"SPT gemessen ({spt['d'][k]:.1f} nm): {y:.3f}")
            for pipe in PIPES:
                base, dark = COL[pipe]
                for im in C.NET_IMAGES:
                    ys = [data[pipe][l_]["points"][im][0].get(size, (np.nan,))[0] if im in data[pipe][l_]["points"] else np.nan for l_ in lams]
                    ax.plot(lams, ys, "-", color=base, lw=0.4, alpha=0.45)
                m = [next((x for x in data[pipe][l_]["mean"] if x["d_nm"] == size), None) for l_ in lams]
                y = np.array([x["mean"] if x else np.nan for x in m])
                e = np.array([x["err"] if x else np.nan for x in m])
                ax.errorbar(lams, y, yerr=e, fmt="o-", ms=4, color=base, mec=dark, ecolor=dark, lw=1.0, capsize=2, label=f"{NAME[pipe]}, Mittel ± SEM")
            ax.axhline(C.NET_STUCK_RATIO, color="0.5", lw=0.6, ls=":", label=f"stecken geblieben (D/D0 = {C.NET_STUCK_RATIO:g})")
            ax.set_yscale("log")
            ax.set_ylim(5e-4, 1)
            ax.set_xticks(lams)
            ax.set_xlabel("Streckung λ")
            ax.set_title(f"Partikel {size:g} nm", fontsize=8)
            PL.panel_label(ax, lab, x=-0.2 if lab == "A" else -0.08, y=1.06)
            ax.legend(fontsize=5.5, frameon=False, loc="lower right")
        axs[0].set_ylabel(r"$D_\mathrm{eff}/D_0$")
        fig.savefig(path)
        fig.savefig(path.with_suffix(".svg"))
        plt.close(fig)


HYPO = (("hypopy_lt", "HyPoPy LT (nm)"), ("hypopy_edm", "HyPoPy EDM (nm)"), ("cavity", "3D-Kavität LT (nm)"), ("throat", "Hals (nm)"))


def hypopy_rows(data):
    rows = []
    for pipe in PIPES:
        for lam in sorted(C.NET_LAMBDAS):
            for im, st in data[pipe][lam]["states"].items():
                h = st["hypopy"]
                rows.append({"pipeline": NAME[pipe], "pipe": pipe, "lambda": lam, "image": im, "phi": st["phi"], "mesh_nm": st["mesh_nm"],
                             "length_density_um_per_um3": st["length_density_um_per_um3"], "hypopy_lt": h["lt_mean_nm"][0],
                             "hypopy_lt_sd": h["lt_mean_nm"][1], "hypopy_edm": h["edm_nm"][0], "hypopy_edm_sd": h["edm_nm"][1],
                             "hypopy_pore_fraction": h["pore_fraction"], "cavity": st["geometry"]["cavity_lt_mean_nm"],
                             "throat": st["throat_nm"], "box_nm": "x".join(f"{v:.0f}" for v in st["box_nm"])})
    return pd.DataFrame(rows)


def fig_hypopy(df, path):
    with PL.style():
        fig, axs = plt.subplots(1, 4, figsize=(PL.WIDTH["full"], PL.WIDTH["full"] / 3.6), constrained_layout=True)
        for ax, (key, lab), L in zip(axs, HYPO, "ABCD"):
            for pipe in PIPES:
                t = df[df["pipe"] == pipe]
                if t.empty:
                    continue
                g = t.groupby("lambda")[key]
                m, s, n = g.mean(), g.std(ddof=1), g.count()
                ax.errorbar(m.index, m.values, yerr=(s / np.sqrt(n)).fillna(0).values, fmt="o-", ms=3.5, color=COL[pipe][0], mec=COL[pipe][1],
                            ecolor=COL[pipe][1], lw=1.0, capsize=2, label=NAME[pipe])
            ax.set_xticks(sorted(C.NET_LAMBDAS))
            ax.set_xlabel("λ")
            ax.set_ylabel(lab, fontsize=6.5)
            PL.panel_label(ax, L, x=-0.3, y=1.08)
        axs[0].legend(fontsize=5.5, frameon=False)
        fig.savefig(path)
        fig.savefig(path.with_suffix(".svg"))
        plt.close(fig)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    data, spt = collect(), spt_measured()
    fig_amsden(data, spt, OUT / "abb_amsden_torch_gauss.pdf")
    fig_lambda(data, spt, OUT / "abb_35_50_lambda.pdf")
    hdf = hypopy_rows(data)
    if not hdf.empty:
        fig_hypopy(hdf, OUT / "abb_hypopy_3d.pdf")
    hdf.to_csv(OUT / "hypopy_3d.csv", index=False, encoding="utf-8")
    with open(OUT / "diffusion_punkte.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["pipeline", "lambda", "image", "diameter_nm", "status", "D_ratio", "error", "counted_D_ratio", "stuck", "fraction_percolating",
                    "ratio_first_tenth", "seed", "minutes"])
        for pipe in PIPES:
            for lam in sorted(C.NET_LAMBDAS):
                for im in C.NET_IMAGES:
                    _, rows = read_state(pipe, im, lam)
                    sp = data[pipe][lam]["points"].get(im, ({}, None))[0]
                    for s in SIZES:
                        r = rows.get(s)
                        if r is None and s not in sp:
                            continue
                        r = r or {}
                        w.writerow([NAME[pipe], lam, im, s, r.get("status", "not run (stuck before)"), r.get("ratio"), r.get("ratio_se"),
                                    sp.get(s, (None,))[0], sp.get(s, (None, None, None))[2], r.get("fraction_percolating"),
                                    r.get("ratio_first_tenth"), r.get("seed"), r.get("minutes")])
    am = [{"pipeline": NAME[p], "lambda": lam, "networks": len(data[p][lam]["points"]), "missing": " ".join(data[p][lam]["missing"]),
           "xi_nm": data[p][lam]["xi"][0], "xi_err_nm": data[p][lam]["xi"][1],
           **{f"D_ratio_{m['d_nm']:g}": m["mean"] for m in data[p][lam]["mean"]}} for p in PIPES for lam in sorted(C.NET_LAMBDAS)]
    am.append({"pipeline": "SPT gemessen", "lambda": 1.0, "networks": None, "missing": "", "xi_nm": spt["xi"], "xi_err_nm": spt["xi_err"],
               **{f"D_ratio_{d:g}": y for d, y in zip(spt["d"], spt["y"])}})
    pd.DataFrame(am).to_csv(OUT / "amsden.csv", index=False, encoding="utf-8")
    res = {"amsden": am, "spt": {k: (v.tolist() if isinstance(v, np.ndarray) else v) for k, v in spt.items()},
           "means": {p: {str(l_): data[p][l_]["mean"] for l_ in C.NET_LAMBDAS} for p in PIPES},
           "missing": {p: {str(l_): data[p][l_]["missing"] for l_ in C.NET_LAMBDAS} for p in PIPES},
           "stuck_ratio": C.NET_STUCK_RATIO, "particles_nm": list(SIZES), "lambdas": list(C.NET_LAMBDAS)}
    (OUT / "alles.json").write_text(json.dumps(res, indent=1, default=float), encoding="utf-8")
    write_html(data, spt, am, hdf)
    for a in am:
        print(f"  {a['pipeline']}, lambda {a['lambda']}: {a['networks']} networks, xi {a['xi_nm']:.1f} +- {a['xi_err_nm']:.1f} nm"
              + (f" (missing: {a['missing']})" if a["missing"] else ""))
    print(OUT, PAGE)


def write_html(data, spt, am, hdf):
    svg = lambda n: (lambda s: s[s.index("<svg"):])((OUT / n).read_text(encoding="utf-8")) if (OUT / n).exists() else "<p>noch keine Daten</p>"
    f = lambda v, d=3: "–" if v is None or (isinstance(v, float) and not np.isfinite(v)) else f"{v:.{d}f}"
    rows_am = "".join(f"<tr><td>{a['pipeline']}</td><td>{a['lambda']:g}</td><td>{f(a['networks'], 0) if a['networks'] is not None else '–'}</td>"
                      f"<td>{f(a['xi_nm'], 1)} ± {f(a['xi_err_nm'], 1)}</td>"
                      + "".join(f"<td>{f(a.get(f'D_ratio_{s:g}'))}</td>" for s in SIZES) + f"<td>{a['missing'] or ''}</td></tr>" for a in am)
    rows_h = ""
    if not hdf.empty:
        g = hdf.groupby(["pipeline", "lambda"])
        for (pipe, lam), t in g:
            rows_h += (f"<tr><td>{pipe}</td><td>{lam:g}</td><td>{len(t)}</td><td>{100 * t['phi'].mean():.2f}</td><td>{t['mesh_nm'].mean():.1f}</td>"
                       f"<td>{t['hypopy_lt'].mean():.1f}</td><td>{t['hypopy_edm'].mean():.1f}</td><td>{100 * t['hypopy_pore_fraction'].mean():.1f}</td>"
                       f"<td>{t['cavity'].mean():.1f}</td><td>{t['throat'].mean():.1f}</td></tr>")
    page = f"""<!DOCTYPE html><html lang="de"><head><meta charset="utf-8"><title>38 Diffusion und HyPoPy 3D: Torch gegen Gauss Simulation</title>
<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@500;600&family=Source+Sans+3:wght@400;600&family=JetBrains+Mono&display=swap" rel="stylesheet">
<style>body{{font-family:'Source Sans 3',sans-serif;max-width:1200px;margin:2em auto;padding:0 1.2em;color:#1d2626;background:#f6f8f8;line-height:1.5}}
h1,h2{{font-family:'Barlow Condensed',sans-serif;font-weight:600}}h1{{font-size:2em;margin-bottom:.2em}}
.fig{{background:#fff;border:1px solid #d5dddd;padding:.4em}}.fig svg{{width:100%;height:auto}}
table{{border-collapse:collapse;font-size:.86em;margin:.6em 0;background:#fff}}
td,th{{border:1px solid #d5dddd;padding:.25em .5em;text-align:right}}th{{background:#e6ecec}}td:first-child{{text-align:left}}td:last-child{{text-align:left}}
.note{{color:#4b5858;font-size:.92em}}code{{font-family:'JetBrains Mono',monospace;font-size:.88em}}</style></head><body>
<h1>Diffusion und HyPoPy 3D: Torch Simulation (V1) gegen Gauss Simulation (V3)</h1>
<p class="note">2026-12-10. Netze der {len(C.NET_IMAGES)} Bilder &lt; 2 nm/px (Seite 37), Zustände λ = {", ".join(f"{l_:g}" for l_ in sorted(C.NET_LAMBDAS))} (isotrop gestreckt, „balanced“,
Fibrillendurchmesser {C.D13_FIBRIL_D_NM:g} nm), Fenster {C.D13_WINDOW_NM:g} nm × volle Schichttiefe, periodisch gespiegelt. BD {C.GD_LONG_T_SIM_S:g} s je Tracer,
{C.GD_LONG_N_TRACERS} Tracer, σ {C.GD_LONG_SIGMA_NM:g} nm, D/D0 = MSD-Steigung × F_hydro (Brinkman). Partikel {", ".join(f"{s:g}" for s in SIZES)} nm; Reihe bricht beim ersten
stecken gebliebenen Partikel ab (D/D0 ≤ {C.NET_STUCK_RATIO:g} oder kein perkolierender Porencluster), dieses und alle größeren zählen mit D/D0 = {C.NET_STUCK_RATIO:g}.
Torch: vorhandene V1-Zustände und -Läufe aus dem Archiv übernommen. Skripte <code>scripts/netzwerke/netzwerke_diffusion.py</code> (Rechnung),
<code>netzwerke_diffusion_abb.py</code> (diese Seite). Noch fehlende Zustände stehen in der letzten Spalte der Tabelle.</p>
<h2>Amsden-Fit, λ = 1 und λ = 1,3</h2>
<div class="fig">{svg("abb_amsden_torch_gauss.svg")}</div>
<p class="note">Mittel über die Netze ± SEM, Amsden D/D0 = exp(−π ((r_s + r_f)/(ξ + 2 r_f))²), r_f = {C.GD_AMSDEN_RF_NM:g} nm (_fit_xi des Nutzers). Größen, bei denen alle Netze
stecken bleiben, gehen nicht in den Fit ein. <a href="../Netzwerke_Torch_Gauss/Diffusion/abb_amsden_torch_gauss.pdf">PDF</a></p>
<table><tr><th>Quelle</th><th>λ</th><th>Netze</th><th>ξ (nm)</th>{"".join(f"<th>{s:g} nm</th>" for s in SIZES)}<th>fehlt noch</th></tr>{rows_am}</table>
<h2>35 und 50 nm gegen λ</h2>
<div class="fig">{svg("abb_35_50_lambda.svg")}</div>
<p class="note">Dünne Linien: einzelne Netze; Punkte: Mittel ± SEM; horizontale Linie mit Band: SPT-Messwert ± Fehler (DLS-Durchmesser 34,8 / 50,5 nm).
<a href="../Netzwerke_Torch_Gauss/Diffusion/abb_35_50_lambda.pdf">PDF</a></p>
<h2>HyPoPy in 3D</h2>
<div class="fig">{svg("abb_hypopy_3d.svg")}</div>
<p class="note">HyPoPy (hypopy_bridge.cross_sections) auf den Schnitten der 3D-Box alle {C.D13_CUT_STEP_NM:g} nm in x, y, z: lokale Dicke (LT) und EDM; 3D-Kavität = mittlere lokale Dicke
des Porenraums; Hals = Engstelle der Perkolation. Mittel über die Netze ± SEM. <a href="../Netzwerke_Torch_Gauss/Diffusion/abb_hypopy_3d.pdf">PDF</a></p>
<table><tr><th>Pipeline</th><th>λ</th><th>Netze</th><th>φ (%)</th><th>Masche (nm)</th><th>HyPoPy LT (nm)</th><th>HyPoPy EDM (nm)</th><th>Porenanteil (%)</th><th>Kavität (nm)</th><th>Hals (nm)</th></tr>{rows_h}</table>
<p class="note">Tabellen: <code>Netzwerke_Torch_Gauss/Diffusion/diffusion_punkte.csv</code>, <code>amsden.csv</code>, <code>hypopy_3d.csv</code>, <code>alles.json</code>.</p>
</body></html>"""
    PAGE.write_text(page, encoding="utf-8")
    a = {(x["pipeline"], x["lambda"]): x for x in am}
    g = lambda p, l_: a.get((NAME[p], l_), {})
    V.index_entry(PAGE, "Diffusion und HyPoPy 3D: Torch gegen Gauss Simulation",
                  f"BD 0,3 s, Partikel 3–80 nm, λ 1 / 1,1 / 1,2 / 1,3, Abbruch bei D/D0 ≤ 0,001. Amsden ξ (λ 1): Torch {f(g('torch', 1.0).get('xi_nm'), 1)} nm, "
                  f"Gauss {f(g('gauss', 1.0).get('xi_nm'), 1)} nm, SPT {spt['xi']:.1f} nm; λ 1,3: Torch {f(g('torch', 1.3).get('xi_nm'), 1)} nm, "
                  f"Gauss {f(g('gauss', 1.3).get('xi_nm'), 1)} nm. 35/50 nm gegen λ mit SPT-Linie; HyPoPy LT/EDM, Kavität und Hals in 3D.")


if __name__ == "__main__":
    main()
