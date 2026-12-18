"""
Fibril radius r_f = 4 nm against r_f = 5 nm in the networks of the Gauss Simulation (user, 2026-12-12: "eine Diffusionssimmulatin
ansetzen - mit den 20 mg Gel nativ und 1.3 für r_f =4 nm"; "ja erstelle 4 vs 5 gibt es einen unterschied? dann folgt der amsden fit").

Reads only the caches of scripts/netzwerke/netzwerke_diffusion.py:
  r_f 5 nm   C.NET_STATE_OUT/gauss/<image>/lam<lambda>/ (standard run, fibril diameter C.D13_FIBRIL_D_NM)
  r_f 4 nm   C.NET_RF_VARIANT_OUT/gauss/<image>/lam<lambda>/ (--rf-variante, fibril radius C.NET_RF_VARIANT_NM)
Both see the same centre lines, depth and expanded bead positions; only the fibril radius differs (distance field, phi, Brinkman).
An image enters a lambda only when its size series is complete in both (hydrosim.recon.netzwerke.series_points), so both variants are
averaged over the same networks.
Per lambda of C.NET_RF_VARIANT_LAMBDAS:
  pairs      per image and particle size: q = D/D0(r_f 4) / D/D0(r_f 5), where neither is stuck; per size the geometric mean of q over
             the images, and the two-sided Wilcoxon signed-rank test of ln q over the images (scipy.stats.wilcoxon, n >= 6). Pairs where
             only r_f 5 is stuck are counted separately (q undefined: stuck counts as D/D0 = C.NET_STUCK_RATIO).
  Amsden     mean over the networks (netzwerke.mean_over_networks, error SD / sqrt(n)); the user's one-parameter fit _fit_xi
             (netzwerke.amsden_xi) with r_f = the fibril radius of the variant (4 or 5 nm); in addition the r_f 4 data fitted with
             r_f = 5 nm (effect of the fit parameter alone). SPT 20 mg/mL (C.GD_SPT_SIZE_DATA, as netzwerke_diffusion_abb.spt_measured)
             fitted with r_f 4 and 5 nm.
  structure  phi, 3D cavity (local thickness mean), percolation throat, HyPoPy LT and EDM of the 3D cuts (state.json).
Output C.NET_OUT / "Diffusion_rf": abb_rf_amsden.pdf (A lambda 1, B lambda 1.3), abb_rf_verhaeltnis.pdf (q per size, A lambda 1,
B lambda 1.3), each with an SVG preview; tables rf_paare.csv, rf_verhaeltnis.csv, rf_amsden.csv, rf_struktur.csv; alles.json.
HTML page HTML_Seiten/42_rf_4_gegen_5.html with an entry in 00_Inhaltsverzeichnis.html.

Run from file: scripts/netzwerke/netzwerke_rf_vergleich.py   (any time; uses what netzwerke_diffusion.py has finished)
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import matplotlib  # noqa: E402
import matplotlib.ticker  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from scipy import stats  # noqa: E402

from hydrosim import config as C  # noqa: E402
from hydrosim import plotting as PL  # noqa: E402
from hydrosim.recon import netzwerke as NW  # noqa: E402

import netzwerke_diffusion_abb as DA  # noqa: E402
import netzwerke_vergleich as V  # noqa: E402

OUT = Path(C.NET_OUT) / "Diffusion_rf"
PAGE = V.PAGES / "42_rf_4_gegen_5.html"
RF5, RF4 = 0.5 * C.D13_FIBRIL_D_NM, float(C.NET_RF_VARIANT_NM)
ROOTS = {RF5: Path(C.NET_STATE_OUT) / "gauss", RF4: Path(C.NET_RF_VARIANT_OUT) / "gauss"}
VARIANTS = (RF5, RF4)
COL = {RF5: PL.CAT_A, RF4: PL.CAT_B}
MARK = {RF5: "o", RF4: "s"}
SIZES = tuple(float(d) for d in C.NET_PARTICLES_NM)
LAMS = tuple(float(l_) for l_ in C.NET_RF_VARIANT_LAMBDAS)
MIN_WILCOXON = 6


def label(rf):
    return f"r_f = {rf:g} nm"


def tex(rf):
    return rf"$r_\mathrm{{f}}$ = {rf:g} nm"


def read_state(rf, image, lam):
    d = ROOTS[rf] / image / f"lam{lam:.6f}"
    st = json.loads((d / "state.json").read_text(encoding="utf-8")) if (d / "state.json").exists() else None
    rows = {s: (json.loads((d / f"lang_d{s:g}.json").read_text(encoding="utf-8")) if (d / f"lang_d{s:g}.json").exists() else None)
            for s in SIZES}
    if st is not None and abs(0.5 * st["params"]["fibril_d_nm"] - rf) > 1e-9:
        raise ValueError(f"{d}: state with fibril diameter {st['params']['fibril_d_nm']} nm, expected r_f {rf:g} nm")
    return st, rows


def collect():
    data = {}
    for lam in LAMS:
        series, states, missing = {rf: {} for rf in VARIANTS}, {rf: {} for rf in VARIANTS}, []
        for im in C.NET_IMAGES:
            got = {}
            for rf in VARIANTS:
                st, rows = read_state(rf, im, lam)
                sp = NW.series_points(rows, SIZES) if st is not None else None
                got[rf] = (st, rows, sp)
            if any(g[2] is None for g in got.values()):
                missing.append(im)
                continue
            for rf, (st, rows, sp) in got.items():
                series[rf][im] = (sp, rows)
                states[rf][im] = st
        data[lam] = {"series": series, "states": states, "missing": missing, "images": [im for im in C.NET_IMAGES if im not in missing]}
    return data


def pairs_table(data):
    rows = []
    for lam, r in data.items():
        for im in r["images"]:
            s5, s4 = r["series"][RF5][im][0], r["series"][RF4][im][0]
            for d in SIZES:
                (y5, e5, k5), (y4, e4, k4) = s5[d], s4[d]
                rows.append({"lambda": lam, "image": im, "d_nm": d, "D_ratio_rf5": y5, "err_rf5": e5, "stuck_rf5": k5, "D_ratio_rf4": y4,
                             "err_rf4": e4, "stuck_rf4": k4, "q_rf4_over_rf5": (y4 / y5) if not (k4 or k5) else np.nan})
    return pd.DataFrame(rows)


def ratio_summary(pt):
    out = []
    for (lam, d), t in pt.groupby(["lambda", "d_nm"]):
        q = t["q_rf4_over_rf5"].dropna().to_numpy(float)
        lq = np.log(q)
        p = float(stats.wilcoxon(lq).pvalue) if len(q) >= MIN_WILCOXON and np.any(lq != 0) else np.nan
        out.append({"lambda": lam, "d_nm": d, "n_pairs": len(q), "q_geo_mean": float(np.exp(lq.mean())) if len(q) else np.nan,
                    "q_min": float(q.min()) if len(q) else np.nan, "q_max": float(q.max()) if len(q) else np.nan,
                    "n_higher_rf4": int(np.sum(q > 1)), "wilcoxon_p": p,
                    "only_rf5_stuck": int(np.sum(t["stuck_rf5"] & ~t["stuck_rf4"])), "only_rf4_stuck": int(np.sum(t["stuck_rf4"] & ~t["stuck_rf5"])),
                    "both_stuck": int(np.sum(t["stuck_rf4"] & t["stuck_rf5"]))})
    return pd.DataFrame(out)


def spt_fits():
    s = DA.spt_measured()
    return {"d": s["d"], "y": s["y"], "e": s["e"], "xi": {rf: NW.amsden_xi(s["d"], s["y"], s["e"], rf) for rf in VARIANTS}}


def amsden(data):
    """Mean D/D0 per variant and lambda and its Amsden fits: own r_f, and r_f 4 data with r_f 5 nm."""
    res = {}
    for lam, r in data.items():
        for rf in VARIANTS:
            pts = [r["series"][rf][im][0] for im in r["images"]]
            mean = NW.mean_over_networks(pts) if pts else []
            fit = [m for m in mean if m["in_fit"]]
            xi = {}
            for rf_fit in ({rf, RF5} if rf == RF4 else {rf}):
                xi[rf_fit] = (NW.amsden_xi([m["d_nm"] for m in fit], [m["mean"] for m in fit], [m["err"] for m in fit], rf_fit)
                              if fit else (np.nan, np.nan))
            res[(lam, rf)] = {"mean": mean, "xi": xi, "n": len(pts)}
    return res


def structure(data):
    rows = []
    for lam, r in data.items():
        for rf in VARIANTS:
            for im, st in r["states"][rf].items():
                h = st["hypopy"]
                rows.append({"lambda": lam, "r_f_nm": rf, "image": im, "phi": st["phi"], "cavity_nm": st["geometry"]["cavity_lt_mean_nm"],
                             "throat_nm": st["throat_nm"], "hypopy_lt_nm": h["lt_mean_nm"][0], "hypopy_edm_nm": h["edm_nm"][0],
                             "mesh_nm": st["mesh_nm"]})
    return pd.DataFrame(rows)


def lam_title(lam):
    return "nativ (λ = 1)" if lam == 1 else f"gestreckt +{100 * (lam - 1):.0f} % (λ = {lam:g})"


def fig_amsden(am, spt, data, path):
    dd = np.linspace(0, 85, 400)
    W = PL.WIDTH["full"]
    with PL.style():
        fig, axs = plt.subplots(1, len(LAMS), figsize=(W, W / PL.RATIO * 0.66), sharey=True, constrained_layout=True, squeeze=False)
        for ax, lam, lab in zip(axs[0], LAMS, "AB"):
            ax.plot(dd, NW.amsden_curve(dd, spt["xi"][RF5][0], RF5), color=PL.REFERENCE[1], lw=1.0, ls=PL.DASH_THEORY, zorder=2)
            ax.errorbar(spt["d"], spt["y"], yerr=spt["e"], fmt="*", ms=8, color=PL.REFERENCE[0], mec=PL.REFERENCE[1],
                        ecolor=PL.REFERENCE[1], capsize=2, zorder=5)
            txt = [f"SPT: ξ = {spt['xi'][RF5][0]:.1f} / {spt['xi'][RF4][0]:.1f} nm (Fit mit 5 / 4 nm)"]
            for rf in VARIANTS:
                a = am[(lam, rf)]
                base, dark = COL[rf]
                if not a["mean"]:
                    txt.append(f"{tex(rf)}: noch keine vollständigen Netze")
                    continue
                d = np.array([m["d_nm"] for m in a["mean"]])
                y = np.array([m["mean"] for m in a["mean"]])
                e = np.array([m["err"] for m in a["mean"]])
                ax.errorbar(d, y, yerr=e, fmt=MARK[rf], ms=4, color=base, mec=dark, ecolor=dark, elinewidth=0.8, capsize=1.8, zorder=3)
                xi = a["xi"][rf][0]
                if np.isfinite(xi):
                    ax.plot(dd, NW.amsden_curve(dd, xi, rf), color=dark, lw=1.3, zorder=4)
                txt.append(f"{tex(rf)}: ξ = {xi:.1f} ± {a['xi'][rf][1]:.1f} nm")
            txt.append(f"{len(data[lam]['images'])} Netze in beiden")
            ax.text(0.97, 0.97, "\n".join(txt), transform=ax.transAxes, ha="right", va="top", fontsize=6)
            ax.set_ylim(0, 1.0)
            ax.set_xlim(0, 85)
            ax.set_xlabel("Partikeldurchmesser (nm)")
            ax.set_title(lam_title(lam), fontsize=8)
            PL.panel_label(ax, lab, x=-0.2 if lab == "A" else -0.08, y=1.06)
        axs[0][0].set_ylabel(r"$D_\mathrm{eff}/D_0$")
        hs = [Line2D([], [], ls="", marker=MARK[rf], ms=4, color=COL[rf][0], mec=COL[rf][1], label=f"Gauss Simulation, {tex(rf)}: Mittel ± SEM")
              for rf in VARIANTS]
        hs += [Line2D([], [], color=COL[rf][1], lw=1.3, label=f"Amsden-Fit mit {tex(rf)}") for rf in VARIANTS]
        hs += [Line2D([], [], ls="", marker="*", ms=8, color=PL.REFERENCE[0], mec=PL.REFERENCE[1], label="SPT (natives Gel)"),
               Line2D([], [], color=PL.REFERENCE[1], lw=1.0, ls=PL.DASH_THEORY, label=f"Amsden-Fit SPT ({tex(RF5)})")]
        fig.legend(handles=hs, loc="outside lower center", ncol=3, fontsize=6, frameon=False)
        fig.savefig(path)
        fig.savefig(path.with_suffix(".svg"))
        plt.close(fig)


def fig_ratio(pt, rs, path):
    W = PL.WIDTH["full"]
    with PL.style():
        fig, axs = plt.subplots(1, len(LAMS), figsize=(W, W / PL.RATIO * 0.6), sharey=True, constrained_layout=True, squeeze=False)
        for ax, lam, lab in zip(axs[0], LAMS, "AB"):
            t = pt[pt["lambda"] == lam]
            rng = np.random.default_rng(0)
            for k, d in enumerate(SIZES):
                q = t[t["d_nm"] == d]["q_rf4_over_rf5"].dropna().to_numpy(float)
                if len(q):
                    ax.plot(k + rng.uniform(-0.12, 0.12, len(q)), q, "o", ms=3, color=COL[RF4][0], mec=COL[RF4][1], mew=0.4, alpha=0.8, zorder=3)
                s = rs[(rs["lambda"] == lam) & (rs["d_nm"] == d)]
                if len(s) and np.isfinite(s["q_geo_mean"].iloc[0]):
                    g = s["q_geo_mean"].iloc[0]
                    ax.plot([k - 0.28, k + 0.28], [g, g], color="0.15", lw=1.4, zorder=4)
                    p = s["wilcoxon_p"].iloc[0]
                    ax.text(k, 0.97, f"×{g:.2f}" + (f"\np = {p:.3f}" if np.isfinite(p) else "\nn < 6"), transform=ax.get_xaxis_transform(),
                            ha="center", va="top", fontsize=5.5, color="0.2")
                n5 = int(s["only_rf5_stuck"].iloc[0]) if len(s) else 0
                if n5:
                    ax.text(k, 0.02, f"{n5}× nur bei 5 nm stecken", transform=ax.get_xaxis_transform(), ha="center", va="bottom", fontsize=5, color="0.35")
            ax.axhline(1.0, color="0.5", lw=0.7, ls=PL.DASH_THEORY, zorder=1)
            ax.set_yscale("log")
            ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:g}"))
            ax.yaxis.set_minor_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:g}" if v in (0.8, 1.5, 3, 4) else ""))
            ax.set_xticks(range(len(SIZES)))
            ax.set_xticklabels([f"{d:g}" for d in SIZES])
            ax.set_xlim(-0.6, len(SIZES) - 0.4)
            ax.set_xlabel("Partikeldurchmesser (nm)")
            ax.set_title(lam_title(lam), fontsize=8)
            PL.panel_label(ax, lab, x=-0.24 if lab == "A" else -0.08, y=1.06)
        axs[0][0].set_ylabel(r"Faktor $D/D_0$ (4 nm) / $D/D_0$ (5 nm)")
        lo = np.nanmin(pt["q_rf4_over_rf5"]) if pt["q_rf4_over_rf5"].notna().any() else 0.8
        hi = np.nanmax(pt["q_rf4_over_rf5"]) if pt["q_rf4_over_rf5"].notna().any() else 1.5
        axs[0][0].set_ylim(min(0.7, lo / 1.3), max(1.5, hi * 2.2))
        hs = [Line2D([], [], ls="", marker="o", ms=3, color=COL[RF4][0], mec=COL[RF4][1], label="ein Netz"),
              Line2D([], [], color="0.15", lw=1.4, label="geometrisches Mittel (Text: Faktor, Wilcoxon-p)"),
              Line2D([], [], color="0.5", lw=0.7, ls=PL.DASH_THEORY, label="kein Unterschied")]
        fig.legend(handles=hs, loc="outside lower center", ncol=3, fontsize=6, frameon=False)
        fig.savefig(path)
        fig.savefig(path.with_suffix(".svg"))
        plt.close(fig)


def index_entry(page, title, text):
    idx = V.PAGES / "00_Inhaltsverzeichnis.html"
    s = idx.read_text(encoding="utf-8")
    row = f'<tr><td>2026-12-12</td><td><a href="{page.name}">{title}</a></td><td>{text}</td><td>nur lokal</td></tr>'
    pat = re.compile(r'<tr><td>[^<]*</td><td><a href="' + re.escape(page.name) + r'">.*?</tr>', re.S)
    s = pat.sub(lambda m: row, s) if pat.search(s) else s.replace("</tbody></table>", row + "\n</tbody></table>", 1)
    idx.write_text(s, encoding="utf-8")


def fmt(v, d=3):
    return "–" if v is None or (isinstance(v, float) and not np.isfinite(v)) else f"{v:.{d}f}"


def write_html(data, am, rs, sdf, spt, am_rows):
    svg = lambda n: (lambda s: s[s.index("<svg"):])((OUT / n).read_text(encoding="utf-8")) if (OUT / n).exists() else "<p>noch keine Daten</p>"
    rows_am = "".join(f"<tr><td>{a['lambda']:g}</td><td>{a['daten']}</td><td>{a['r_f_fit_nm']:g}</td><td>{a['netze']}</td>"
                      f"<td>{fmt(a['xi_nm'], 1)} ± {fmt(a['xi_err_nm'], 1)}</td>"
                      + "".join(f"<td>{fmt(a.get(f'D_ratio_{s:g}'))}</td>" for s in SIZES) + "</tr>" for a in am_rows)
    rows_q = "".join(f"<tr><td>{r.lambda_:g}</td><td>{r.d_nm:g}</td><td>{r.n_pairs}</td><td>{fmt(r.q_geo_mean)}</td><td>{fmt(r.q_min)} – {fmt(r.q_max)}</td>"
                     f"<td>{r.n_higher_rf4}/{r.n_pairs}</td><td>{fmt(r.wilcoxon_p)}</td><td>{r.only_rf5_stuck}</td><td>{r.both_stuck}</td></tr>"
                     for r in rs.rename(columns={"lambda": "lambda_"}).itertuples())
    rows_s = ""
    if not sdf.empty:
        for (lam, rf), t in sdf.groupby(["lambda", "r_f_nm"]):
            rows_s += (f"<tr><td>{lam:g}</td><td>{rf:g}</td><td>{len(t)}</td><td>{100 * t['phi'].mean():.2f}</td><td>{t['cavity_nm'].mean():.1f}</td>"
                       f"<td>{t['throat_nm'].mean():.1f}</td><td>{t['hypopy_lt_nm'].mean():.1f}</td><td>{t['hypopy_edm_nm'].mean():.1f}</td></tr>")
    miss = "; ".join(f"λ {lam:g}: {', '.join(r['missing'])}" for lam, r in data.items() if r["missing"]) or "keine"
    page = f"""<!DOCTYPE html><html lang="de"><head><meta charset="utf-8"><title>42 Fibrillenradius 4 nm gegen 5 nm</title>
<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@500;600&family=Source+Sans+3:wght@400;600&family=JetBrains+Mono&display=swap" rel="stylesheet">
<style>body{{font-family:'Source Sans 3',sans-serif;max-width:1200px;margin:2em auto;padding:0 1.2em;color:#1d2626;background:#f6f8f8;line-height:1.5}}
h1,h2{{font-family:'Barlow Condensed',sans-serif;font-weight:600}}h1{{font-size:2em;margin-bottom:.2em}}
.fig{{background:#fff;border:1px solid #d5dddd;padding:.4em}}.fig svg{{width:100%;height:auto}}
table{{border-collapse:collapse;font-size:.86em;margin:.6em 0;background:#fff}}
td,th{{border:1px solid #d5dddd;padding:.25em .5em;text-align:right}}th{{background:#e6ecec}}td:first-child{{text-align:left}}
.note{{color:#4b5858;font-size:.92em}}code{{font-family:'JetBrains Mono',monospace;font-size:.88em}}</style></head><body>
<h1>Fibrillenradius r<sub>f</sub> = 4 nm gegen 5 nm (Gauss Simulation)</h1>
<p class="note">2026-12-12. Dieselben {len(C.NET_IMAGES)} Netze (Mittellinien, Tiefe, gestreckte Konfiguration) mit Fibrillendurchmesser 10 nm (Standard) und 8 nm;
geändert sind nur Abstandsfeld, φ und Brinkman-Faktor. BD {C.GD_LONG_T_SIM_S:g} s, {C.GD_LONG_N_TRACERS} Tracer, Partikel {", ".join(f"{s:g}" for s in SIZES)} nm,
Abbruch beim ersten stecken gebliebenen Partikel (D/D0 ≤ {C.NET_STUCK_RATIO:g}). Verglichen werden nur Netze, deren Reihe in beiden Varianten vollständig ist
(fehlend: {miss}). Skripte <code>scripts/netzwerke/netzwerke_diffusion.py --rf-variante</code> (Rechnung), <code>netzwerke_rf_vergleich.py</code> (diese Seite).</p>
<h2>Gibt es einen Unterschied? D/D0 (r<sub>f</sub> 4) / D/D0 (r<sub>f</sub> 5) je Netz</h2>
<div class="fig">{svg("abb_rf_verhaeltnis.svg")}</div>
<p class="note">Punkte: ein Netz (nur Paare, in denen keine der beiden Varianten stecken bleibt); Strich: geometrisches Mittel; p: zweiseitiger
Wilcoxon-Vorzeichen-Rang-Test von ln q über die Netze (ab 6 Paaren). <a href="../Netzwerke_Torch_Gauss/Diffusion_rf/abb_rf_verhaeltnis.pdf">PDF</a></p>
<table><tr><th>λ</th><th>d (nm)</th><th>Paare</th><th>Faktor (geom. Mittel)</th><th>Bereich</th><th>r_f 4 höher</th><th>Wilcoxon p</th><th>nur r_f 5 stecken</th><th>beide stecken</th></tr>{rows_q}</table>
<h2>Amsden-Fit</h2>
<div class="fig">{svg("abb_rf_amsden.svg")}</div>
<p class="note">Mittel über die Netze ± SEM; Amsden D/D0 = exp(−π ((r_s + r_f)/(ξ + 2 r_f))²), _fit_xi des Nutzers, r_f = Fibrillenradius der Variante.
Zusätzlich die r_f-4-Daten mit r_f = 5 nm gefittet (Wirkung des Fit-Parameters allein). <a href="../Netzwerke_Torch_Gauss/Diffusion_rf/abb_rf_amsden.pdf">PDF</a></p>
<table><tr><th>λ</th><th>Daten</th><th>r_f im Fit (nm)</th><th>Netze</th><th>ξ (nm)</th>{"".join(f"<th>{s:g} nm</th>" for s in SIZES)}</tr>{rows_am}</table>
<h2>Struktur der Zustände</h2>
<table><tr><th>λ</th><th>r_f (nm)</th><th>Netze</th><th>φ (%)</th><th>Kavität (nm)</th><th>Hals (nm)</th><th>HyPoPy LT (nm)</th><th>HyPoPy EDM (nm)</th></tr>{rows_s}</table>
<p class="note">Tabellen: <code>Netzwerke_Torch_Gauss/Diffusion_rf/rf_paare.csv</code>, <code>rf_verhaeltnis.csv</code>, <code>rf_amsden.csv</code>, <code>rf_struktur.csv</code>, <code>alles.json</code>.</p>
</body></html>"""
    PAGE.write_text(page, encoding="utf-8")
    g = {(a["lambda"], a["daten"], a["r_f_fit_nm"]): a for a in am_rows}
    xi = lambda lam, rf: fmt(g.get((lam, label(rf), rf), {}).get("xi_nm"), 1)
    index_entry(PAGE, "Fibrillenradius 4 nm gegen 5 nm",
                "Gauss Simulation, gleiche Netze mit 8 statt 10 nm Fibrillendurchmesser, λ 1 und 1,3, Partikel 12–70 nm. Amsden ξ λ 1: "
                f"r_f 5 {xi(1.0, RF5)} nm, r_f 4 {xi(1.0, RF4)} nm; λ 1,3: r_f 5 {xi(1.3, RF5)} nm, r_f 4 {xi(1.3, RF4)} nm; "
                f"SPT {spt['xi'][RF5][0]:.1f} / {spt['xi'][RF4][0]:.1f} nm (r_f 5 / 4).")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    data, spt = collect(), spt_fits()
    pt = pairs_table(data)
    rs = ratio_summary(pt) if not pt.empty else pd.DataFrame(columns=["lambda", "d_nm"])
    am = amsden(data)
    sdf = structure(data)
    fig_amsden(am, spt, data, OUT / "abb_rf_amsden.pdf")
    if not pt.empty:
        fig_ratio(pt, rs, OUT / "abb_rf_verhaeltnis.pdf")
    am_rows = []
    for lam in LAMS:
        for rf in VARIANTS:
            a = am[(lam, rf)]
            for rf_fit, (xi, xe) in sorted(a["xi"].items(), key=lambda kv: kv[0] != rf):
                am_rows.append({"lambda": lam, "daten": label(rf), "r_f_fit_nm": rf_fit, "netze": a["n"], "xi_nm": xi, "xi_err_nm": xe,
                                **{f"D_ratio_{m['d_nm']:g}": m["mean"] for m in a["mean"]}})
    for rf in VARIANTS:
        am_rows.append({"lambda": 1.0, "daten": "SPT gemessen", "r_f_fit_nm": rf, "netze": None, "xi_nm": spt["xi"][rf][0],
                        "xi_err_nm": spt["xi"][rf][1], **{f"D_ratio_{d:g}": y for d, y in zip(spt["d"], spt["y"])}})
    pt.to_csv(OUT / "rf_paare.csv", index=False, encoding="utf-8-sig")
    rs.to_csv(OUT / "rf_verhaeltnis.csv", index=False, encoding="utf-8-sig")
    pd.DataFrame(am_rows).to_csv(OUT / "rf_amsden.csv", index=False, encoding="utf-8-sig")
    sdf.to_csv(OUT / "rf_struktur.csv", index=False, encoding="utf-8-sig")
    (OUT / "alles.json").write_text(json.dumps({"amsden": am_rows, "ratio": rs.to_dict("records"),
                                                "missing": {str(l_): data[l_]["missing"] for l_ in LAMS}, "r_f_nm": list(VARIANTS),
                                                "particles_nm": list(SIZES), "lambdas": list(LAMS)}, indent=1, default=float), encoding="utf-8")
    write_html(data, am, rs, sdf, spt, am_rows)
    for a in am_rows:
        print(f"  lambda {a['lambda']:g}, {a['daten']}, fit r_f {a['r_f_fit_nm']:g}: {a['netze']} networks, xi {a['xi_nm']:.1f} +- {a['xi_err_nm']:.1f} nm")
    if not rs.empty:
        print(rs.to_string(index=False))
    print("missing:", {l_: data[l_]["missing"] for l_ in LAMS})
    print(OUT, PAGE)


if __name__ == "__main__":
    main()
