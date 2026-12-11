"""
Bell of the current renderer (V3, occlusion renderer, alpha profile) fitted to the bell of V1 (user, 2026-12-10: "Ziel beider ist es,
für eine in x-y liegende Fibrille ... ein Gauss-Profil zu erzeugen ... ich möchte, dass es für V3 nun an V1 angeglichen wird. Die Formel
soll sich nicht verändern, aber die Parameter der Formel. ... eine Fibrille verschiedener z Lagen von min bis max simulieren und mit V1
das resultierende Gausprofil damit dann V3 angleichen (Glockenrenderer). Zeige mir dann das Ergebnis der Funktion und Parameterwerten
des Glockenrenderers (vorher sowie nachher) und grafisch die entstandenen Glocken beider Renderer.").

V1 (stäbchen renderer, iteration 1, HTML page 01; recon/renderer.py rod_terms, PyTorch, parameters of RECON_OUT/crop_1.json):
    one straight rod at depth z over a background B:  I(d; z) = A(z) g(d) + (1 - g(d)) B
    g = exp(-d^2 / 2 sigma^2), sigma^2 = sigma0^2 + (k z)^2, A(z) = A0 (1 - z / D)  ("lin", D = 33 nm)
    The rod is infinitely long (no end taper) and the detector censoring of render() is left out: both are not part of the bell.
V3 (occlusion renderer, OCC_PROFILE = "alpha", occlusion_full.alpha_profile; formula unchanged):
    I(d; s) = alpha C + (1 - alpha) B,  C = s I_max exp(-1/2 (d / sigma(s))^2),  sigma(s) = sigma0 + k s^g,
    alpha = clip(1 - (|d| - x_t) / ramp, 0, 1),  x_t = sqrt(2 ln(1 / onset)) sigma(s)
Coupling: on the axis both show the rod alone (g = alpha = 1), so s = A(z) / I_max (the V3 convention s = peak / I_max).
Depths: GLOCKE_V1_N_Z values evenly from the shallowest to the deepest knot of all V1 rods (RECON_OUT/crop_*.json).
Procedure (user, 2026-12-10, second step: "Das Angleichen soll ohne die Alpha-Rampe gelten und es soll mit einem Background geschehen.
Alpha soll dann aber nachträglich wieder eingesetzt werden, bei plus minus 8 Nanometer und bis 10 Nanometer von 1 auf 0 abfallen"):
  1. fit without the ramp (occlusion_full.fit_gauss_sigma_law): the Gaussian of peak s I_max standing on the background
     B = GLOCKE_V1_FIT_BACKGROUND, B + (s I_max - B) exp(-1/2 (d / sigma(s))^2), against V1 over the same B -> sigma0, k, g;
  2. alpha put back: 1 up to |d| = GLOCKE_V1_ALPHA_FULL_NM, linearly to 0 at GLOCKE_V1_ALPHA_ZERO_NM. In the unchanged formula this is
     ramp = 10 - 8 nm and onset = exp(-1/2 (8 nm / sigma)^2) (occlusion_full.onset_for_distance), exact because sigma comes out constant;
  3. the complete V3 bells compared with V1 over GLOCKE_V1_BACKGROUNDS (0 and the median V3 background of 013).
For reference: "before" = OCC_SIGMA_LAW, OCC_ALPHA_ONSET, OCC_ALPHA_RAMP_NM; "ramp_fit" = the first step of the same day (ramp inside
the fit, sigma0, onset, ramp free with k = 0, over both backgrounds; occlusion_full.fit_alpha_profile).

Run:  .venv\\Scripts\\python.exe examples\\Methodenteil_Bilder\\glocke_v1_angleichen.py
Output: OUTPUT_ROOT/Methodenteil_Bilder/glocke_v1_angleichen/: glocken_v1_v3.pdf (bells), glocken_v1_v3_vergleich.pdf (overlays,
        FWHM, error per depth), *.svg previews, glocke_v1_angleichen.json, glocken_kurven.csv; HTML page HTML_Seiten/35_glocke_v1_v3.html.
"""
from __future__ import annotations

import csv
import glob
import html
import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import torch
from matplotlib.colors import Normalize

from hydrosim import config as C
from hydrosim import plotting as PL
from hydrosim.recon import model as M
from hydrosim.recon import occlusion_full as OF
from hydrosim.recon import renderer as R

import glocken_renderer as G

V1_CROPS = Path(C.TORCH_SIM_ARCHIVE) / "Ausschnitte"     # V1 crops, frozen archive (user, 2026-12-10: V1 only read from there)

OUT = Path(C.OUTPUT_ROOT) / "Methodenteil_Bilder" / "glocke_v1_angleichen"
HTML_DIR = Path(C.OUTPUT_ROOT) / "HTML_Seiten"
HTML_NAME = "35_glocke_v1_v3.html"
I_MAX = C.OCC_I_MAX
BEFORE = dict(C.OCC_SIGMA_LAW, onset=C.OCC_ALPHA_ONSET, ramp_nm=C.OCC_ALPHA_RAMP_NM)
KEYS = ("before", "ramp_fit", "after")
LABEL = {"before": "V3 before", "ramp_fit": "V3, ramp inside the fit (first step)", "after": "V3 after (fit without ramp, alpha 8-10 nm)"}
STYLE = {"before": dict(color="0.55", ls="--", lw=1.0), "ramp_fit": dict(color=G.COLORS[1], ls=":", lw=1.2),
         "after": dict(color=G.COLORS[2], ls="-", lw=1.4)}


def v1_renderer():
    """V1 parameters (torch dict for rod_terms) and the depth range of all V1 knots."""
    j = json.loads((V1_CROPS / C.GLOCKE_V1_CROP).read_text(encoding="utf-8"))
    fixed = j["renderer_fixed"]
    if fixed["brightness_law"] != "lin" or abs(fixed["scale_nm"] - C.RECON_FIT_DEPTH_NM) > 1e-9:
        raise ValueError(f"V1 renderer law {fixed} differs from model.brightness('lin')")
    g = {n: torch.tensor(float(j["renderer"][n]["value"]), dtype=R.DT) for n in ("A0", "sigma0", "k")}
    zs = np.concatenate([np.ravel(r["knots_z_nm"]) for f in sorted(glob.glob(str(V1_CROPS / "crop_*.json")))
                         for r in json.loads(Path(f).read_text(encoding="utf-8"))["rods"]])
    return g, float(zs.min()), float(zs.max()), len(zs)


def v1_bells(g, z, d, B):
    """V1 bells (len(B), len(z), len(d)) with V1's own torch code: E = A(z) g, alpha = g; one rod: E + (1 - alpha) B."""
    zt = torch.as_tensor(np.repeat(np.asarray(z, float)[:, None], len(d), 1), dtype=R.DT, device=R.DEVICE)
    dt = torch.as_tensor(np.repeat(np.asarray(d, float)[None], len(z), 0), dtype=R.DT, device=R.DEVICE)
    E, a, _ = R.rod_terms("lin", g, zt, dt)
    E, a = E.cpu().numpy(), a.cpu().numpy()
    return E[None] + (1.0 - a[None]) * np.asarray(B, float)[:, None, None]


def s_of_z(g, z):
    return M.brightness("lin", g, torch.as_tensor(np.asarray(z, float), dtype=R.DT)).numpy() / I_MAX


def v3_bells(p, s, d, B):
    return OF.alpha_profile(np.asarray(d)[None, None], np.asarray(s)[None, :, None], I_MAX, p, np.asarray(B, float)[:, None, None])


def errors(p, s, d, B, v1):
    m = v3_bells(p, s, d, B)
    r = (m - v1) / np.abs(v1).max(-1, keepdims=True)
    return {"rms_rel_all": float(np.sqrt(np.mean(r ** 2))),
            "rms_rel_per_background": [float(v) for v in np.sqrt(np.mean(r ** 2, axis=(1, 2)))],
            "max_abs_counts": float(np.abs(m - v1).max()),
            "rms_rel_per_depth": np.sqrt(np.mean(r ** 2, axis=(0, 2)))}


def fwhm(d, y):
    """Full width at half maximum of a bell over B = 0 (linear interpolation; nan if it does not fall to half in the window)."""
    i0 = int(np.argmax(y))
    half = y[i0] / 2
    r = np.flatnonzero(y[i0:] < half)
    l_ = np.flatnonzero(y[:i0 + 1][::-1] < half)
    if not len(r) or not len(l_):
        return np.nan
    ir, il = i0 + r[0], i0 - l_[0]
    xr = d[ir - 1] + (half - y[ir - 1]) * (d[ir] - d[ir - 1]) / (y[ir] - y[ir - 1])
    xl = d[il] + (half - y[il]) * (d[il + 1] - d[il]) / (y[il + 1] - y[il])
    return float(xr - xl)


def known_answer():
    """V1 bells from rod_terms equal the closed form A0 (1 - z/D) g + (1 - g) B; s = 1 gives the peak I_max in V3; the FWHM of a
    Gaussian is 2 sqrt(2 ln 2) sigma."""
    g = {"A0": torch.tensor(5e4, dtype=R.DT), "sigma0": torch.tensor(4.0, dtype=R.DT), "k": torch.tensor(0.0, dtype=R.DT)}
    d, z, B = np.linspace(-10, 10, 201), np.array([0.0, 10.0]), np.array([0.0, 3000.0])
    gg = np.exp(-0.5 * (d / 4.0) ** 2)
    ref = (5e4 * (1 - z / C.RECON_FIT_DEPTH_NM))[None, :, None] * gg + (1 - gg) * B[:, None, None]
    assert np.allclose(v1_bells(g, z, d, B), ref, atol=1e-8)
    assert abs(v3_bells(BEFORE, [1.0], [0.0], [0.0])[0, 0, 0] - I_MAX) < 1e-6
    dd = np.linspace(-15, 15, 30001)
    assert abs(fwhm(dd, np.exp(-0.5 * (dd / 4.0) ** 2)) - 2 * math.sqrt(2 * math.log(2)) * 4.0) < 1e-4


def fmt_params(p):
    return (f"sigma0 = {p['sigma0']:.3f} nm, k = {p['k']:.3f} nm, g = {p['g']:.3f}, onset = {p['onset']:.4f}, "
            f"ramp = {p['ramp_nm']:.3f} nm")


def title(p):
    sg = (rf"$\sigma = {p['sigma0']:.2f}$ nm (k = 0)" if p["k"] < 1e-6 else
          rf"$\sigma(s) = {p['sigma0']:.2f} + {p['k']:.2f}\,s^{{{p['g']:.2f}}}$ nm")
    xt = OF.onset_k(p["onset"]) * (p["sigma0"] + p["k"])
    return sg + "\n" + rf"$\alpha$ = 1 to {xt:.1f} nm, 0 from {xt + p['ramp_nm']:.1f} nm" + (" (at s = 1)" if p["k"] >= 1e-6 else "")


def save_pdf(fig, p):
    """PDF; if the file is locked (open in a viewer), the figure goes to <name>_neu.pdf instead."""
    try:
        fig.savefig(p)
    except PermissionError:
        p = p.with_name(p.stem + "_neu.pdf")
        print("locked, written to", p)
        fig.savefig(p)
    return p


def figure_bells(d, z_c, s_c, B, v1_c, bells_c, g, params):
    """Rows: background; columns: V1, V3 before, V3 after; 44 bells coloured by s."""
    norm = Normalize(float(s_c.min()), float(s_c.max()))
    cols = [("V1", v1_c, rf"V1: $\sigma$ = {float(g['sigma0']):.2f} nm, $A(z) = {float(g['A0']):.0f}\,(1 - z/{C.RECON_FIT_DEPTH_NM:.0f})$"
             "\n" rf"z = {z_c.min():.1f} to {z_c.max():.1f} nm"),
            ("V3 before", bells_c["before"], "V3 before: " + title(params["before"])),
            ("V3 after", bells_c["after"], "V3 after: " + title(params["after"]))]
    with PL.style():
        fig, axs = plt.subplots(len(B), 3, figsize=(PL.WIDTH["full"], 2.35 * len(B) + 0.4), sharex=True, sharey="row",
                                constrained_layout=True)
        for i, b in enumerate(B):
            for j, (name, arr, ttl) in enumerate(cols):
                ax = axs[i, j]
                for k in np.argsort(s_c):
                    ax.plot(d, arr[i, k], color=G.CMAP(norm(s_c[k])), lw=0.5, alpha=0.9)
                if j == 2:
                    for v in (C.GLOCKE_V1_ALPHA_FULL_NM, C.GLOCKE_V1_ALPHA_ZERO_NM):
                        for sgn in (-1, 1):
                            ax.axvline(sgn * v, color="0.5", lw=0.5, ls="--" if v == C.GLOCKE_V1_ALPHA_FULL_NM else ":")
                if i == 0:
                    ax.set_title(ttl, fontsize=5.6)
                if j == 0:
                    ax.set_ylabel(f"Intensity (counts)\nbackground B = {b:.0f}")
                ax.set_xlim(d.min(), d.max())
                PL.panel_label(ax, "ABCDEF"[i * 3 + j], x=-0.08 if j else -0.3, y=1.04)
        fig.supxlabel("Distance d across the fibril (nm)", fontsize=8)
        cb = fig.colorbar(matplotlib.cm.ScalarMappable(norm=norm, cmap=G.CMAP), ax=axs, pad=0.01, shrink=0.8)
        cb.set_label("s = A(z) / I_max")
        p = save_pdf(fig, OUT / "glocken_v1_v3.pdf")
        fig.savefig(p.with_suffix(".svg"))
        plt.close(fig)
    return p


def figure_compare(d, z, s, B, v1, bells, errs, gauss_fit, b_fit, v1_fit, picks):
    with PL.style():
        fig = plt.figure(figsize=(PL.WIDTH["full"], 5.0), constrained_layout=True)
        gs = fig.add_gridspec(2, 2)
        ax = fig.add_subplot(gs[0, 0])
        for k in picks:
            ax.plot(d, v1_fit[k], color="k", lw=1.6, alpha=0.85)
            ax.plot(d, gauss_fit[k], color=G.COLORS[2], lw=1.0, ls="--")
            ax.annotate(f"z = {z[k]:.0f} nm", (5.5, v1_fit[k][len(d) // 2]), fontsize=5.5, va="center")
        ax.plot([], [], color="k", lw=1.6, label="V1")
        ax.plot([], [], color=G.COLORS[2], lw=1.0, ls="--", label=r"V3 Gaussian without $\alpha$ (fit)")
        ax.set_title(f"Step 1: fit without ramp, B = {b_fit:.0f} counts", fontsize=7)
        ax.legend(fontsize=5.5, frameon=False, loc="upper left")
        PL.panel_label(ax, "A", x=-0.16, y=1.06)
        for i, b in enumerate(B):
            ax_ = fig.add_subplot(gs[0, 1]) if i == 1 else fig.add_subplot(gs[1, 0])
            for k in picks:
                ax_.plot(d, v1[i, k], color="k", lw=1.6, alpha=0.85)
                for v in KEYS:
                    ax_.plot(d, bells[v][i, k], **STYLE[v])
            ax_.plot([], [], color="k", lw=1.6, label="V1")
            for v in KEYS:
                ax_.plot([], [], label=LABEL[v], **STYLE[v])
            ax_.set_title(rf"Step 2: $\alpha$ put back, B = {b:.0f} counts", fontsize=7)
            if i == 0:
                ax_.legend(fontsize=5.0, frameon=False, loc="upper left")
            PL.panel_label(ax_, "C" if i == 0 else "B", x=-0.16, y=1.06)
        for a in fig.axes:
            a.set_xlim(d.min(), d.max())
            a.set_xlabel("Distance d across the fibril (nm)")
            a.set_ylabel("Intensity (counts)")
        ax = fig.add_subplot(gs[1, 1])
        for v in KEYS:
            for i, b in enumerate(B):
                st = dict(STYLE[v])
                st["alpha"] = 1.0 if i else 0.45
                ax.plot(z, 100 * errs[v]["rms_rel_per_depth_bg"][i],
                        label=f"{LABEL[v].split(' (')[0]}, B = {b:.0f}: {100 * errs[v]['rms_rel_per_background'][i]:.1f} %", **st)
        ax.set_xlabel("Depth z of the fibril in V1 (nm)")
        ax.set_ylabel("RMS (V3 - V1) / max V1 (%)")
        ax.set_ylim(0, None)
        ax.legend(fontsize=5.0, frameon=False)
        PL.panel_label(ax, "D", x=-0.16, y=1.06)
        p = save_pdf(fig, OUT / "glocken_v1_v3_vergleich.pdf")
        fig.savefig(p.with_suffix(".svg"))
        plt.close(fig)
    return p


def write_html(summary, svg_bells, svg_cmp):
    pr, er = summary["params"], summary["errors"]
    rows = []
    for v in KEYS:
        p, e = pr[v], er[v]
        sg1 = p["sigma0"] + p["k"]
        xt = OF.onset_k(p["onset"]) * sg1
        g_txt = "–" if p["k"] < 1e-6 else f"{p['g']:.3f}"
        rows.append(f"<tr class='{v}'><td>{html.escape(LABEL[v])}</td><td>{p['sigma0']:.4f}</td><td>{p['k']:.4f}</td><td>{g_txt}</td>"
                    f"<td>{p['onset']:.4f}</td><td>{p['ramp_nm']:.3f}</td><td>{xt:.2f}</td><td>{xt + p['ramp_nm']:.2f}</td>"
                    f"<td>{100 * e['rms_rel_per_background'][0]:.1f}</td><td>{100 * e['rms_rel_per_background'][1]:.1f}</td>"
                    f"<td>{e['max_abs_counts']:.0f}</td></tr>")
    v1, a, B1 = summary["v1"], pr["after"], summary["backgrounds"][1]
    page = f"""<!DOCTYPE html><html lang="de"><head><meta charset="utf-8"><title>35 Glocke V3 an V1 angeglichen</title>
<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@500;600&family=Source+Sans+3:wght@400;600&family=JetBrains+Mono&display=swap" rel="stylesheet">
<style>body{{font-family:'Source Sans 3',sans-serif;max-width:1150px;margin:2em auto;padding:0 1.2em;color:#1d2626;background:#f6f8f8;line-height:1.5}}
h1,h2{{font-family:'Barlow Condensed',sans-serif;font-weight:600}}h1{{font-size:2em;margin-bottom:.2em}}
.fig{{background:#fff;border:1px solid #d5dddd;padding:.4em}}.fig svg{{width:100%;height:auto}}
table{{border-collapse:collapse;font-size:.92em;margin:.6em 0;background:#fff}}
td,th{{border:1px solid #d5dddd;padding:.3em .6em;text-align:right}}th{{background:#e6ecec}}td:first-child{{text-align:left}}
tr.after{{font-weight:600;color:#A6672D}}tr.before{{color:#4b5858}}.note{{color:#4b5858;font-size:.92em}}
code,.f{{font-family:'JetBrains Mono',monospace;font-size:.88em}}.f{{background:#fff;border:1px solid #d5dddd;padding:.5em .8em;display:block;white-space:pre}}</style></head><body>
<h1>Glockenrenderer V3 an V1 angeglichen</h1>
<p class="note">2026-12-10 (zweiter Schritt: Fit ohne α-Rampe über einem Hintergrund, α danach 8 → 10 nm). Eine gerade Fibrille in der x-y-Ebene,
{summary['n_z']} Tiefen z von {v1['z_min_nm']:.2f} bis {v1['z_max_nm']:.2f} nm (flachster bis tiefster Stützpunkt aller V1-Stäbchen), mit V1 gerendert;
V3-Formel unverändert. Skript <code>scripts/grafiken_methoden/glocke_v1_angleichen.py</code>, Ausgabe <code>{html.escape(str(OUT))}</code>.</p>
<h2>Die beiden Funktionen</h2>
<span class="f">V1 (Iteration 1, Seite 01, recon/renderer.py):
  I(d; z) = A(z) g(d) + (1 − g(d)) B,   g = exp(−d²/2σ²),   σ² = σ0² + (k z)²,   A(z) = A0 (1 − z/D)
  A0 = {v1['A0']:.0f} counts,  σ0 = {v1['sigma0']:.4f} nm,  k = {v1['k']:.1e} (≈ 0),  D = {C.RECON_FIT_DEPTH_NM:.0f} nm

V3 (Verdeckungs-Renderer, OCC_PROFILE = "alpha", Formel unverändert):
  I(d; s) = α C + (1 − α) B,   C = s I_max exp(−½ (d/σ(s))²),   σ(s) = σ0 + k s^g
  α = clip(1 − (|d| − x_t)/ramp, 0, 1),   x_t = √(2 ln(1/onset)) σ(s),   I_max = {I_MAX:.0f},   s = A(z)/I_max = {summary['s_range'][0]:.3f} … {summary['s_range'][1]:.3f}</span>
<h2>Ablauf</h2>
<ol>
<li><b>Fit ohne α-Rampe über B = {summary['fit_background']:.0f}</b> (V3-Median-Hintergrund von 013): die V3-Gaußglocke der Höhe s·I_max steht auf dem Hintergrund,
B + (s·I_max − B)·exp(−½(d/σ(s))²), gegen V1 über demselben B. Ergebnis σ(s) = {a['sigma0']:.4f} nm, k = {a['k']:.1e}: die Breite ist konstant
und gleich der V1-Breite; Rest-RMS {100 * summary['gauss_fit_rms_rel']:.1e} % (exakt).</li>
<li><b>α wieder eingesetzt</b>: α = 1 bis |d| = {C.GLOCKE_V1_ALPHA_FULL_NM:g} nm, linear auf 0 bei {C.GLOCKE_V1_ALPHA_ZERO_NM:g} nm. In der unveränderten Formel:
ramp = {a['ramp_nm']:.1f} nm, onset = exp(−½(8/σ)²) = {a['onset']:.4f} (x_t = √(2 ln(1/onset))·σ = 8,00 nm).</li>
<li>Vollständige V3-Glocken gegen V1 über B = 0 und B = {B1:.0f}.</li>
</ol>
<h2>Parameter vorher und nachher</h2>
<table><tr><th>V3</th><th>σ0 (nm)</th><th>k (nm)</th><th>g</th><th>onset</th><th>ramp (nm)</th><th>α = 1 bis (nm)</th><th>α = 0 ab (nm)</th>
<th>Fehler B = 0 (%)</th><th>Fehler B = {B1:.0f} (%)</th><th>max |Δ| (counts)</th></tr>
{''.join(rows)}</table>
<p class="note">Fehler = RMS von (V3 − V1) relativ zum Maximum jeder V1-Glocke, |d| ≤ {C.GLOCKE_V1_D_MAX_NM:g} nm, über alle Tiefen. „α = 1 bis“ bei s = 1, wenn σ von s abhängt.</p>
<p><b>Nachher:</b> <span class="f">σ(s) = {a['sigma0']:.4f} nm (k = 0, g ohne Bedeutung),  onset = {a['onset']:.4f},  ramp = {a['ramp_nm']:.2f} nm   (α: 1 bis 8 nm, 0 ab 10 nm)</span></p>
<h2>Glocken beider Renderer</h2>
<div class="fig">{svg_bells}</div>
<p class="note">A–C über schwarzem Hintergrund, D–F über B = {B1:.0f}; Farbe = s; in C/F gestrichelt 8 nm, gepunktet 10 nm. <a href="../Methodenteil_Bilder/glocke_v1_angleichen/glocken_v1_v3.pdf">PDF</a></p>
<h2>Vergleich je Tiefe</h2>
<div class="fig">{svg_cmp}</div>
<p class="note">A: Schritt 1 (ohne α) bei {len(summary['picks_z_nm'])} Tiefen ({', '.join(f'{v:.0f}' for v in summary['picks_z_nm'])} nm); B/C: Schritt 2 über
B = {B1:.0f} bzw. 0; D: Fehler je Tiefe (blass: B = 0). <a href="../Methodenteil_Bilder/glocke_v1_angleichen/glocken_v1_v3_vergleich.pdf">PDF</a></p>
<h2>Befund</h2>
<ol>
{summary['befund_html']}
</ol>
</body></html>"""
    HTML_DIR.mkdir(parents=True, exist_ok=True)
    (HTML_DIR / HTML_NAME).write_text(page, encoding="utf-8")
    return HTML_DIR / HTML_NAME


def svg_inline(p):
    t = p.read_text(encoding="utf-8")
    return t[t.index("<svg"):]


def main():
    known_answer()
    OUT.mkdir(parents=True, exist_ok=True)
    g, z_min, z_max, n_knots = v1_renderer()
    z = np.linspace(z_min, z_max, C.GLOCKE_V1_N_Z)
    d = np.arange(-C.GLOCKE_V1_D_MAX_NM, C.GLOCKE_V1_D_MAX_NM + 1e-9, C.GLOCKE_V1_D_STEP_NM)
    B = np.asarray(C.GLOCKE_V1_BACKGROUNDS, float)
    b_fit = float(C.GLOCKE_V1_FIT_BACKGROUND)
    s = s_of_z(g, z)
    if s.max() > 1.0 or s.min() <= 0.0:
        raise ValueError(f"s outside (0, 1]: {s.min()} {s.max()}")
    v1 = v1_bells(g, z, d, B)

    # step 1: Gaussian without the ramp, over one background
    v1_fit = v1_bells(g, z, d, [b_fit])[0]
    law, gauss_rms = OF.fit_gauss_sigma_law(d, s, I_MAX, b_fit, v1_fit, C.OCC_SIGMA_LAW, n_starts=16)
    sg = law["sigma0"] + law["k"] * s ** law["g"]
    if np.ptp(sg) > 1e-3:
        raise ValueError(f"sigma(s) not constant ({sg.min():.4f}-{sg.max():.4f} nm): alpha at a fixed distance needs a formula change")
    sigma_c = float(np.mean(sg))
    law = {"sigma0": sigma_c, "k": 0.0, "g": law["g"]}
    gauss_fit = b_fit + (s[:, None] * I_MAX - b_fit) * np.exp(-0.5 * (d[None, :] / sigma_c) ** 2)
    # step 2: alpha put back at 8 -> 10 nm
    after = dict(law, onset=OF.onset_for_distance(C.GLOCKE_V1_ALPHA_FULL_NM, sigma_c),
                 ramp_nm=C.GLOCKE_V1_ALPHA_ZERO_NM - C.GLOCKE_V1_ALPHA_FULL_NM)
    ramp_fit, _ = OF.fit_alpha_profile(d, s, B, v1, I_MAX, dict(BEFORE, k=0.0), ("sigma0", "onset", "ramp_nm"), n_starts=16)
    params = {"before": dict(BEFORE), "ramp_fit": ramp_fit, "after": after}
    params = {k: {n: float(v) for n, v in p.items()} for k, p in params.items()}
    errs = {}
    bells = {}
    for k, p in params.items():
        e = errors(p, s, d, B, v1)
        m = v3_bells(p, s, d, B)
        r = (m - v1) / np.abs(v1).max(-1, keepdims=True)
        e["rms_rel_per_depth_bg"] = np.sqrt(np.mean(r ** 2, axis=2))
        errs[k], bells[k] = e, m

    # where the opaque core hides the background: V3 after over B below V1 (dark rim) between 8 and 10 nm
    i1 = 1
    rim = (bells["after"][i1] - v1[i1]).min(axis=1)
    c8 = s * I_MAX * math.exp(-0.5 * (C.GLOCKE_V1_ALPHA_FULL_NM / sigma_c) ** 2)
    dark = c8 < B[i1]
    fw_v1 = fwhm(d, v1_bells(g, z[:1], d, [0.0])[0, 0])

    idx_c = np.round(np.linspace(0, len(z) - 1, C.GLOCKE_V1_N_CURVES)).astype(int)
    out1 = figure_bells(d, z[idx_c], s[idx_c], B, v1[:, idx_c], {k: b[:, idx_c] for k, b in bells.items()}, g, params)
    picks = np.round(np.linspace(0, len(z) - 1, 5)).astype(int)[:-1]
    out2 = figure_compare(d, z, s, B, v1, bells, errs, gauss_fit, b_fit, v1_fit, picks)

    with open(OUT / "glocken_kurven.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["background", "z_nm", "s", "d_nm", "V1", "V3_before", "V3_ramp_fit", "V3_after"])
        for i, b in enumerate(B):
            for k in idx_c:
                for m in range(0, len(d), 4):
                    w.writerow([f"{b:.0f}", f"{z[k]:.3f}", f"{s[k]:.5f}", f"{d[m]:.2f}", f"{v1[i, k, m]:.1f}"]
                               + [f"{bells[v][i, k, m]:.1f}" for v in KEYS])
    ea, eb = errs["after"], errs["before"]
    befund = [
        f"<li>Ohne Rampe ist die Angleichung exakt: σ = {sigma_c:.4f} nm, konstant in s (k = 0) und gleich der V1-Breite; die Glocke ist ein reiner Gauß "
        f"(Halbwertsbreite {fw_v1:.2f} nm in allen Tiefen; vorher wuchs sie mit s). Ein Hintergrund im Fit ändert σ nicht, weil V1 über jedem B "
        f"denselben Gauß zeigt: B + (A − B)·g.</li>",
        f"<li>Mit α (1 bis 8 nm, 0 ab 10 nm) über schwarzem Grund: bis 8 nm identisch mit V1, bei 8 nm ist die Glocke auf "
        f"{100 * math.exp(-0.5 * (8 / sigma_c) ** 2):.1f} % gefallen und die Rampe nimmt diesen Rest bis 10 nm linear weg. Fehler "
        f"{100 * ea['rms_rel_per_background'][0]:.2f} % (vorher {100 * eb['rms_rel_per_background'][0]:.1f} %).</li>",
        f"<li>Über B = {B[1]:.0f}: bis 8 nm deckt die V3-Fibrille den Hintergrund voll ab, V1 lässt ihn dort schon mit (1 − g) durchscheinen. "
        f"Fehler {100 * ea['rms_rel_per_background'][1]:.1f} % (vorher {100 * eb['rms_rel_per_background'][1]:.1f} %). Wo die Glocke bei 8 nm "
        f"unter B liegt (s·I_max·{math.exp(-0.5 * (8 / sigma_c) ** 2):.3f} &lt; B, also s &lt; {B[1] / (I_MAX * math.exp(-0.5 * (8 / sigma_c) ** 2)):.2f}, "
        f"{100 * dark.mean():.0f} % der Tiefen) entsteht zwischen 4 und 10 nm ein dunkler Saum unter dem Hintergrund, "
        f"bis {-rim.min():.0f} counts tiefer als V1.</li>",
    ]
    summary = {
        "v1": {"A0": float(g["A0"]), "sigma0": float(g["sigma0"]), "k": float(g["k"]), "law": "lin", "D_nm": C.RECON_FIT_DEPTH_NM,
               "z_min_nm": z_min, "z_max_nm": z_max, "n_knots": n_knots, "source": str(V1_CROPS / C.GLOCKE_V1_CROP)},
        "I_max": I_MAX, "n_z": len(z), "s_range": [float(s.min()), float(s.max())], "backgrounds": [float(b) for b in B],
        "fit_background": b_fit, "gauss_fit_rms_rel": gauss_rms, "alpha_full_nm": C.GLOCKE_V1_ALPHA_FULL_NM,
        "alpha_zero_nm": C.GLOCKE_V1_ALPHA_ZERO_NM, "d_max_nm": C.GLOCKE_V1_D_MAX_NM, "params": params,
        "errors": {k: {kk: vv for kk, vv in e.items() if not kk.startswith("rms_rel_per_depth")} for k, e in errs.items()},
        "fwhm_v1_nm": fw_v1, "dark_rim": {"fraction_of_depths": float(dark.mean()), "s_below": float(B[1] / (I_MAX * math.exp(-0.5 * (8 / sigma_c) ** 2))),
                                           "largest_counts_below_v1": float(-rim.min())},
        "picks_z_nm": [float(z[k]) for k in picks], "figures": [str(out1), str(out2)]}
    (OUT / "glocke_v1_angleichen.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
    summary["befund_html"] = "\n".join(befund)
    page = write_html(summary, svg_inline(out1.with_suffix(".svg")), svg_inline(out2.with_suffix(".svg")))
    print(f"step 1 (no ramp, B = {b_fit:.0f}): sigma = {sigma_c:.4f} nm, rms rel {gauss_rms:.2e}")
    for k in KEYS:
        e = errs[k]
        print(f"{LABEL[k]:44s} {fmt_params(params[k])}  B=0 {100 * e['rms_rel_per_background'][0]:.2f} %, "
              f"B={B[1]:.0f} {100 * e['rms_rel_per_background'][1]:.2f} %, max |d| {e['max_abs_counts']:.0f}")
    print("dark rim:", summary["dark_rim"])
    print("figures:", out1, out2, "\nhtml:", page)


if __name__ == "__main__":
    main()
