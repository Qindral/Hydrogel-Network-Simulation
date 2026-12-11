"""
Image 013 in 3D: V1 (Torch Simulation), V3 with the present depth law (Gauss Simulation) and V3 with a depth law fitted to V1 (user,
2026-12-10: "zum Tiefen gesetz. könntest du 013 mit dem V1 und dem V3 jetzt und V3 dem neuen rendern in 3D").

Networks (hydrosim.recon.netzwerke):
  V1        torch_network (frozen archive), depth of the V1 batch on the whole image (report_batch.rod_depth_lines), cut to the field
            of V3 (for 013 the whole image).
  V3 jetzt  gauss_network: z = a - lam ln s with OCC_Z_MAP (a = 0, lam = 15.355 nm: brightness step at X crossings = 2 r_f).
  V3 neu    the same rods and s, z = a' - lam' ln s with the formula unchanged and lam' fitted to the V1 depth of 013 (PROPOSED rule,
            open with the user): at the points of V1 that have a V3 centre line within NET_MATCH_NM (netzwerke.compare), lam' makes the
            spread of the V3 depth equal to that of V1 (reduced major axis: lam' = SD(z_V1) / SD(-ln s); a least-squares line of z_V1 on
            -ln s would shrink lam' by the correlation, as the points scatter in both); a' = 0 (s = 1 on top, as now: the V1 zero point
            is that of its own slab). Points at the floor s = 0.02 are left out of the fit. Also given: the least-squares slope and the
            intercept of the reduced major axis.
Slab depth D: V1 the visible depth of the batch; V3 the NET_SLAB_QUANTILE of z.
Figure (PDF, 3D as raster 600 dpi): rows = V1, V3 jetzt, V3 neu; columns = oblique view (elevation 35, azimuth 20, crop
GD_RECON_CROP_NM in the centre, as abb_rek1) and side view (elevation 0, the depth axis upright, same crop); tubes of diameter
D13_FIBRIL_D_NM coloured by depth on one common scale 0 .. largest D; box outline = the slab of each network. Below: depth
distributions (length weighted) of the three networks and V3 depth against V1 depth at the matched points with both laws.
Output OUTPUT_ROOT/Methodenteil_Bilder/tiefe_3d_013/: tiefe_3d_013.pdf (+ .png preview), tiefe_3d_013.json; HTML page
HTML_Seiten/39_tiefe_3d_013.html with an entry in 00_Inhaltsverzeichnis.html.

Run from file: examples/Methodenteil_Bilder/tiefe_3d_013.py
"""
from __future__ import annotations

import base64
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts" / "netzwerke"))

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from hydrosim import config as C  # noqa: E402
from hydrosim import plotting as PL  # noqa: E402
from hydrosim.recon import netzwerke as NW  # noqa: E402

IMAGE = C.D13_IMAGE
OUT = Path(C.OUTPUT_ROOT) / "Methodenteil_Bilder" / "tiefe_3d_013"
PAGE = Path(C.OUTPUT_ROOT) / "HTML_Seiten" / "39_tiefe_3d_013.html"
S_FLOOR_Z = -C.OCC_Z_MAP["lam_nm"] * np.log(0.02) - 1e-6      # z of the floor s = 0.02 under the present law
COLS = {"V1": PL.CAT_B[0], "V3 jetzt": PL.CAT_A[0], "V3 neu": PL.SINGLE[0]}


def fit_law(T, G):
    c = NW.compare(T, G, points=True)
    P = c["points"]
    ok = P[:, 3] < S_FLOOR_Z
    u = P[ok, 3] / C.OCC_Z_MAP["lam_nm"]                        # -ln s of V3 at the matched points
    z1 = P[ok, 2]
    lam = float(z1.std() / u.std())
    ols, ic = np.polyfit(u, z1, 1)
    return {"lam_nm": lam, "a_nm": 0.0, "rma_intercept_nm": float(z1.mean() - lam * u.mean()), "ols_lam_nm": float(ols),
            "ols_intercept_nm": float(ic), "pearson_z1_vs_minus_ln_s": float(np.corrcoef(u, z1)[0, 1]), "n_points": int(ok.sum())}, c


def relaw(G, lam):
    """V3 network with z = -lam ln s (same rods and s); slab depth the NET_SLAB_QUANTILE of z."""
    f = lam / C.OCC_Z_MAP["lam_nm"]
    rods = [np.column_stack([q[:, :2], q[:, 2] * f]) for q in G.rods]
    D = float(np.quantile(np.concatenate([q[:, 2] for q in rods]), C.NET_SLAB_QUANTILE))
    return NW.Network(G.image, "gauss", rods, rods, (G.box[0], G.box[1], D), G.pixel_nm, G.origin, {**G.meta, "lam_nm": lam})


def render(net, Dmax, elev, azim, size=1600):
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


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    G = NW.gauss_network(IMAGE, "log")
    T = NW.clip_to(NW.torch_network(IMAGE), G)
    law, comp = fit_law(T, G)
    Gn = relaw(G, law["lam_nm"])
    nets = {"V1": T, "V3 jetzt": G, "V3 neu": Gn}
    Dmax = max(n.box[2] for n in nets.values())
    print(f"V3 neu: lam {law['lam_nm']:.1f} nm (least squares {law['ols_lam_nm']:.1f} nm, r {law['pearson_z1_vs_minus_ln_s']:.2f}); "
          + ", ".join(f"{k} D {n.box[2]:.1f} nm" for k, n in nets.items()), flush=True)
    imgs = {k: (render(n, Dmax, 35.0, 20.0), render(n, Dmax, 0.0, 0.0)) for k, n in nets.items()}
    P = comp["points"]
    with PL.style():
        fig = plt.figure(figsize=(PL.WIDTH["full"], 8.6), constrained_layout=True)
        gs = fig.add_gridspec(4, 2, height_ratios=[1, 1, 1, 0.95], width_ratios=[1.25, 1])
        for i, (k, n) in enumerate(nets.items()):
            for j, (img, lab) in enumerate(zip(imgs[k], ("schräg", "seitlich"))):
                ax = fig.add_subplot(gs[i, j])
                ax.imshow(img)
                ax.axis("off")
                ax.set_title(f"{k}: D = {n.box[2]:.0f} nm ({lab})" if j == 0 else f"{k} ({lab})", fontsize=7)
                if j == 0:
                    PL.panel_label(ax, "ABC"[i], x=-0.02, y=1.05)
        sm = plt.cm.ScalarMappable(cmap="viridis", norm=plt.Normalize(0, Dmax))
        cb = fig.colorbar(sm, ax=fig.axes[:6], orientation="vertical", shrink=0.5, pad=0.01)
        cb.set_label("Tiefe (nm)")
        ax = fig.add_subplot(gs[3, 0])
        bins = np.arange(0, Dmax * 1.3 + 2, 2.0)
        for k, n in nets.items():
            z = np.concatenate([NW.resample(q, 0.5)[:, 2] for q in n.rods])
            ax.hist(z, bins=bins, histtype="step", density=True, color=COLS[k], lw=1.1, label=f"{k} (Median {np.median(z):.0f} nm)")
        ax.set_xlabel("Tiefe (nm)")
        ax.set_ylabel("Längenanteil (nm$^{-1}$)")
        ax.set_xlim(0, Dmax * 1.3)
        ax.legend(fontsize=6, frameon=False)
        PL.panel_label(ax, "D", x=-0.15, y=1.08)
        ax = fig.add_subplot(gs[3, 1])
        ok = P[:, 3] < S_FLOOR_Z
        idx = np.random.default_rng(0).choice(np.flatnonzero(ok), min(4000, ok.sum()), replace=False)
        ax.plot(P[idx, 2], P[idx, 3], ".", ms=1, color=COLS["V3 jetzt"], alpha=0.4, label=f"jetzt (λ {C.OCC_Z_MAP['lam_nm']:.1f} nm)")
        ax.plot(P[idx, 2], P[idx, 3] * law["lam_nm"] / C.OCC_Z_MAP["lam_nm"], ".", ms=1, color=COLS["V3 neu"], alpha=0.4,
                label=f"neu (λ {law['lam_nm']:.1f} nm)")
        lim = Dmax * 1.3
        ax.plot([0, lim], [0, lim], "k", lw=0.6, ls=PL.DASH_THEORY)
        ax.set_xlim(0, lim)
        ax.set_ylim(0, lim)
        ax.set_xlabel("Tiefe V1 (nm)")
        ax.set_ylabel("Tiefe V3 (nm)")
        ax.legend(fontsize=6, frameon=False, markerscale=6, loc="upper left")
        PL.panel_label(ax, "E", x=-0.2, y=1.08)
        pdf = OUT / "tiefe_3d_013.pdf"
        fig.savefig(pdf, dpi=600)
        fig.savefig(pdf.with_suffix(".png"), dpi=200)
        plt.close(fig)
    meas = {k: NW.network_measures(n) for k, n in nets.items()}
    res = {"image": IMAGE, "law_now": C.OCC_Z_MAP, "law_new": law, "D_nm": {k: n.box[2] for k, n in nets.items()},
           "measures": {k: {q: m[q] for q in ("rho_L_um_per_um3", "phi", "mesh_nm", "Lp3d_nm", "Lp2d_nm", "junction_functionality",
                                               "x_touching_fraction", "ends_connected_fraction")} for k, m in meas.items()},
           "compare_v1": {k: {q: v for q, v in NW.compare(T, n).items() if q in ("slope", "dz_median_nm", "spearman", "rms_after_offset_nm")}
                          for k, n in nets.items() if k != "V1"}}
    (OUT / "tiefe_3d_013.json").write_text(json.dumps(res, indent=1, default=float), encoding="utf-8")
    write_html(res)
    print(json.dumps(res, indent=1, default=float))


def write_html(res):
    import netzwerke_vergleich as V
    png = base64.b64encode((OUT / "tiefe_3d_013.png").read_bytes()).decode()
    law, m, cv = res["law_new"], res["measures"], res["compare_v1"]
    f = lambda v, d=1: "–" if v is None else f"{v:.{d}f}"
    rows = "".join(f"<tr><td>{k}</td><td>{res['D_nm'][k]:.0f}</td><td>{f(x['rho_L_um_per_um3'], 0)}</td><td>{100 * x['phi']:.1f}</td>"
                   f"<td>{f(x['mesh_nm'])}</td><td>{f(x['Lp3d_nm'])}</td><td>{f(x['junction_functionality'], 2)}</td>"
                   f"<td>{100 * x['x_touching_fraction']:.0f}</td><td>{f(cv.get(k, {}).get('slope'), 2)}</td>"
                   f"<td>{f(cv.get(k, {}).get('dz_median_nm'))}</td><td>{f(cv.get(k, {}).get('rms_after_offset_nm'))}</td></tr>"
                   for k, x in m.items())
    page = f"""<!DOCTYPE html><html lang="de"><head><meta charset="utf-8"><title>39 Tiefe 3D 013: V1, V3 jetzt, V3 neu</title>
<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@500;600&family=Source+Sans+3:wght@400;600&family=JetBrains+Mono&display=swap" rel="stylesheet">
<style>body{{font-family:'Source Sans 3',sans-serif;max-width:1100px;margin:2em auto;padding:0 1.2em;color:#1d2626;background:#f6f8f8;line-height:1.5}}
h1,h2{{font-family:'Barlow Condensed',sans-serif;font-weight:600}}h1{{font-size:2em;margin-bottom:.2em}}img{{width:100%;background:#fff;border:1px solid #d5dddd}}
table{{border-collapse:collapse;font-size:.9em;margin:.6em 0;background:#fff}}td,th{{border:1px solid #d5dddd;padding:.3em .6em;text-align:right}}
th{{background:#e6ecec}}td:first-child{{text-align:left}}.note{{color:#4b5858;font-size:.92em}}code{{font-family:'JetBrains Mono',monospace;font-size:.88em}}</style></head><body>
<h1>Bild 013 in 3D: V1, V3 jetzt und V3 mit neuem Tiefengesetz</h1>
<p class="note">2026-12-10. Gleiche Fibrillen in xy (Δxy Median 0,5 nm), nur die Tiefe unterscheidet sich. Skript <code>examples/Methodenteil_Bilder/tiefe_3d_013.py</code>.</p>
<h2>Die drei Tiefengesetze</h2>
<ul><li><b>V1</b> (Torch Simulation): Tiefe aus dem V1-Batch des ganzen Bildes (Helligkeit A(z) = A0 (1 − z/D), Tiefenskala mit der Fibrillendicke).</li>
<li><b>V3 jetzt</b>: z = −λ ln s, λ = {res['law_now']['lam_nm']:.3f} nm. Herkunft: die Helligkeitsstufe an X-Kreuzungen (2. Gipfel von ln(s<sub>oben</sub>/s<sub>unten</sub>) = 0,651)
entspricht einem Tiefensprung von 2 r<sub>f</sub> = 10 nm. Exponentielle Abschwächung, keine Gleichverteilung.</li>
<li><b>V3 neu</b> (Vorschlag): dieselbe Formel, λ = {law['lam_nm']:.1f} nm so gewählt, dass die Streuung der V3-Tiefe an {law['n_points']} zugeordneten Punkten gleich der von V1 ist
(reduzierte Hauptachse; Kleinste-Quadrate-Gerade gäbe {law['ols_lam_nm']:.1f} nm, weil Pearson r nur {law['pearson_z1_vs_minus_ln_s']:.2f}). a = 0 wie jetzt
(der Achsenabschnitt gegen V1 wäre {law['rma_intercept_nm']:.0f} nm: der V1-Nullpunkt liegt über der hellsten Fibrille).</li></ul>
<img src="data:image/png;base64,{png}" alt="Drei 3D-Ansichten von 013 und Tiefenverteilungen">
<p class="note">A–C schräg (Höhe 35°, Azimut 20°) und seitlich, Ausschnitt {C.GD_RECON_CROP_NM[0]:.0f} × {C.GD_RECON_CROP_NM[1]:.0f} nm in der Mitte, Röhren 10 nm,
Farbe = Tiefe auf gemeinsamer Skala, Kasten = Schicht D jedes Netzes. D Tiefenverteilung (längengewichtet), E V3- gegen V1-Tiefe an den zugeordneten Punkten.
<a href="../Methodenteil_Bilder/tiefe_3d_013/tiefe_3d_013.pdf">PDF</a></p>
<h2>Kennwerte im Feld von V3</h2>
<table><tr><th>Netz</th><th>D (nm)</th><th>ρ<sub>L</sub> (µm/µm³)</th><th>φ (%)</th><th>Masche (nm)</th><th>L<sub>p</sub> 3D (nm)</th><th>Knotengrad</th>
<th>X berührend (%)</th><th>Steigung gegen V1</th><th>Δz Median (nm)</th><th>RMS nach Versatz (nm)</th></tr>{rows}</table>
<p class="note">φ mit 12,5 nm Fibrillendicke in der rekonstruierten Schicht (nicht die Diffusionsbox). Das neue Gesetz ist ein Vorschlag; Diffusion und Seiten 37/38 nutzen weiter das jetzige.</p>
</body></html>"""
    PAGE.write_text(page, encoding="utf-8")
    V.index_entry(PAGE, "Bild 013 in 3D: V1, V3 jetzt, V3 mit neuem Tiefengesetz",
                  f"Gleiche Fibrillen, drei Tiefen: V1 D = {res['D_nm']['V1']:.0f} nm, V3 jetzt (λ 15,4 nm) D = {res['D_nm']['V3 jetzt']:.0f} nm, "
                  f"V3 neu (λ {law['lam_nm']:.1f} nm, Streuung wie V1) D = {res['D_nm']['V3 neu']:.0f} nm. Schräg- und Seitenansicht, Tiefenverteilungen, Kennwerte.")


if __name__ == "__main__":
    main()
