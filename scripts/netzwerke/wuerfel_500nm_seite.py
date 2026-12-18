"""
Results page of the 500 nm cube (scripts/netzwerke/wuerfel_500nm.py; user, 2026-12-13: "Wo sind die Ergebnisse der Würfel Simulationen
köntest du diese in einer html seite aufführen" and "du sollst die Simulierten Netze laden").

Reads the cube results (C.WUERFEL_OUT: summary.json, targets.json, lam*/state.json, lam*/network.pkl) and, for comparison, the
reconstructions (Gauss Simulation, label C.GD_DIFF_SIM_LABEL): D/D0 and Amsden xi of abb_rek3_diffusion_lambda.py
(GD_OUT/02_Rekonstruktion_3D/abb_rek3_amsden_lambda_daten.csv), SPT (C.GD_SPT_SIZE_DATA), fibril density along z of the reconstruction
states (lambda 1). Adds the 3D pore analysis of the simulated cube networks with HyPoPy's algorithm in 3D (hydrosim.pores3d, as
scripts/grafiken_data/abb_rek5_poren_3d_lambda.py: distance field on FIELD_H_NM, every GD_PORE_GRID_NM; EDM pore size with
HYPOPY_3D_EDM_FACTOR, single pores by the EDT watershed), cached as lam*/pores3d_h<grid>.npz.
Figures (PDF + SVG preview) and the page HTML_Seiten/45_wuerfel_500nm.html (entry in 00_Inhaltsverzeichnis.html) in C.WUERFEL_OUT/Seite.

Run from file: scripts/netzwerke/wuerfel_500nm_seite.py (after scripts/netzwerke/wuerfel_500nm.py)
"""
import json
import pickle
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from hydrosim import config as C
from hydrosim import plotting as PL
from hydrosim import pores3d
from hydrosim.recon import netzwerke as NW

plt = PL.plt if hasattr(PL, "plt") else __import__("matplotlib.pyplot", fromlist=["pyplot"])
CUBE = Path(C.WUERFEL_OUT)
OUT = CUBE / "Seite"
PAGE = Path(C.OUTPUT_ROOT) / "HTML_Seiten" / "45_wuerfel_500nm.html"
REC = Path(C.GD_OUT) / "02_Rekonstruktion_3D"
LAMS = C.WUERFEL_LAMBDAS
LAM_COLOR = {1.0: PL.CAT_A, 1.2: ("#E2583A", "#B23E26")}   # as abb_rek3_diffusion_lambda.py
LABEL = C.GD_DIFF_SIM_LABEL


def lam_dir(lam):
    return CUBE / f"lam{lam:.6f}"


def cube_pores(lam):
    """HyPoPy 3D pore analysis of the cube network at lambda (cached)."""
    d = lam_dir(lam)
    cache = d / f"pores3d_h{C.GD_PORE_GRID_NM:g}.npz"
    if not cache.exists():
        from hydrosim import field
        net = pickle.load(open(d / "network.pkl", "rb"))
        F = field.full_field(net, C.FIELD_H_NM).astype(np.float32)
        k = int(round(C.GD_PORE_GRID_NM / C.FIELD_H_NM))
        F2 = np.ascontiguousarray(F[::k, ::k, ::k])
        del F
        edm = pores3d.edm_pore_diameter(F2, C.HYPOPY_3D_EDM_FACTOR)
        ws = pores3d.edt_watershed_pores(F2, C.GD_PORE_GRID_NM)
        np.savez_compressed(cache, pore_d=ws["pore_d"], pore_vol_d=ws["pore_vol_d"], footprint=ws["footprint"],
                            counts=np.asarray(ws["counts"]), edm=np.asarray(edm), porosity=np.mean(F2 > 0))
        print(f"  cube lambda {lam:g}: {ws['n_pores']} pores (footprint {ws['footprint']} vox), d_EDM,3D {edm[0]:.1f} nm", flush=True)
    return dict(np.load(cache))


def rec_z_profile(nb=10):
    """Fibril length along z of the reconstruction states at lambda 1 (mirror box), normalised to the mean, per network."""
    prof = []
    for im in C.NET_IMAGES:
        net, _ = pickle.load(open(NW.state_dir(im, 1.0) / "network.pkl", "rb"))
        Lz, h = net.box[2], np.zeros(nb)
        for l_, k in zip(net.lines, net.kinds):
            if k != "fibril":
                continue
            l_ = np.asarray(l_)
            m = 0.5 * (l_[1:] + l_[:-1])
            h += np.histogram(np.mod(m[:, 2], Lz), bins=nb, range=(0, Lz), weights=np.linalg.norm(np.diff(l_, axis=0), axis=1))[0]
        prof.append(h / h.mean())
    return np.array(prof)


def spt():
    t = pd.read_csv(C.GD_SPT_SIZE_DATA, encoding="utf-8-sig")
    t = t[(t["method"] == "SPT") & t["in_fit"].astype(bool)].sort_values("diameter_nm")
    d, y, e = (t[c].to_numpy(float) for c in ("diameter_nm", "deff_over_d0", "deff_over_d0_err"))
    xi, xe = NW.amsden_xi(d, y, e)
    return {"d": d, "y": y, "e": e, "xi": xi, "xi_err": xe}


def save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    PL.save(fig, OUT / f"{name}.pdf")
    fig.savefig(OUT / f"{name}.svg")
    plt.close(fig)
    return OUT / f"{name}.svg"


def fig_diffusion(summ, rec, sp):
    from matplotlib.lines import Line2D
    dd = np.linspace(0, 80, 400)
    hs = []
    with PL.style():
        W = PL.WIDTH["full"]
        fig, axs = plt.subplots(1, 2, figsize=(W, 2.6), constrained_layout=True)
        for ax, logy in zip(axs, (False, True)):
            for lam in LAMS:
                base, dark = LAM_COLOR[lam]
                p = summ[f"{lam:g}" if f"{lam:g}" in summ else str(lam)]["points"]
                ok = [(float(s), v["ratio"], v["se"]) for s, v in p.items() if not v["stuck"]]
                d, y, e = map(np.array, zip(*ok))
                xi = summ[str(lam)]["xi_amsden_nm"][0]
                ax.errorbar(d, y, yerr=e, fmt="o", ms=5, color=base, mec=dark, ecolor=dark, capsize=2, zorder=4)
                ax.plot(dd, NW.amsden_curve(dd, xi), color=dark, lw=1.2, zorder=3)
                r = rec[rec["lambda"] == lam]
                ax.errorbar(r["diameter_nm"], r["D_eff_over_D0"], yerr=r["sem"], fmt="s", ms=4.5, mfc="white", color=dark, mec=dark,
                            capsize=2, zorder=4)
                ax.plot(dd, NW.amsden_curve(dd, r["xi_mob_nm"].iloc[0]), color=dark, lw=0.9, ls=":", zorder=3)
                if not logy:
                    hs += [Line2D([], [], color=dark, lw=1.2, marker="o", ms=5, mfc=base, mec=dark,
                                  label=f"Cube, λ = {lam:g}: ξ = {xi:.1f} nm"),
                           Line2D([], [], color=dark, lw=0.9, ls=":", marker="s", ms=4.5, mfc="white", mec=dark,
                                  label=f"{LABEL}, λ = {lam:g}: ξ = {r['xi_mob_nm'].iloc[0]:.1f} nm")]
            ax.errorbar(sp["d"], sp["y"], yerr=sp["e"], fmt="*", ms=9, color=PL.REFERENCE[0], mec=PL.REFERENCE[1],
                        ecolor=PL.REFERENCE[1], capsize=2, zorder=5)
            ax.plot(dd, NW.amsden_curve(dd, sp["xi"]), color=PL.REFERENCE[1], lw=1.0, ls=PL.DASH_THEORY, zorder=2)
            ax.set_xlim(0, 80)
            ax.set_xlabel("Particle diameter (nm)")
            if logy:
                ax.set_yscale("log")
                ax.set_ylim(1e-3, 1)
            else:
                ax.set_ylim(0, 1)
                ax.set_ylabel(r"$D_\mathrm{eff}/D_0$")
        hs.append(Line2D([], [], color=PL.REFERENCE[1], lw=1.0, ls=PL.DASH_THEORY, marker="*", ms=9, mfc=PL.REFERENCE[0],
                         mec=PL.REFERENCE[1], label=f"SPT, native gel: ξ = {sp['xi']:.1f} nm"))
        axs[0].legend(handles=hs, loc="upper right", fontsize=6, handlelength=2.4)
        PL.panel_label(axs[0], "A", x=-0.18, y=1.06)
        PL.panel_label(axs[1], "B", x=-0.18, y=1.06)
        return save(fig, "wuerfel_diffusion_amsden")


def fig_z(summ, zr):
    with PL.style():
        W = PL.WIDTH["narrow"]
        fig, ax = plt.subplots(figsize=(W, W / PL.RATIO), constrained_layout=True)
        x = (np.arange(10) + 0.5) / 10
        for z in zr:
            ax.plot(x, z, color="0.75", lw=0.5, zorder=1)
        ax.plot(x, zr.mean(0), "s-", color=PL.CAT_B[1], ms=4, lw=1.2, label=f"{LABEL} (mirror box), mean of {len(zr)}", zorder=3)
        for lam in LAMS:
            ax.plot(x, summ[str(lam)]["z_profile"], "o-", color=LAM_COLOR[lam][1], mfc=LAM_COLOR[lam][0], ms=4, lw=1.0,
                    label=f"Cube, λ = {lam:g}", zorder=4)
        ax.axhline(1, color="k", lw=0.6, ls=PL.DASH_THEORY)
        ax.set_xlabel("Height in the box, z / L$_z$")
        ax.set_ylabel("Fibril length / mean")
        ax.set_ylim(0, 2.0)
        ax.legend(loc="upper center", fontsize=6, ncol=1)
        return save(fig, "wuerfel_z_profil")


def fig_pores(pr):
    with PL.style():
        W = PL.WIDTH["narrow"]
        fig, ax = plt.subplots(figsize=(W, W / PL.RATIO), constrained_layout=True)
        e = np.arange(0, 150 + 5, 5.0)
        for lam in LAMS:
            v = pr[lam]["pore_d"]
            h, _ = np.histogram(v, bins=e)
            ax.stairs(h / (h.sum() * 5.0), e, fill=True, color=LAM_COLOR[lam][0], alpha=0.45, edgecolor=LAM_COLOR[lam][1], lw=0.8,
                      label=f"Cube, λ = {lam:g}: {len(v)} pores, mean {v.mean():.0f} nm")
            ax.axvline(v.mean(), color=LAM_COLOR[lam][1], lw=1.1, ls=PL.DASH_THEORY)
        ax.set_xlim(0, 150)
        ax.set_xlabel("Single pore diameter, HyPoPy 3D (nm)")
        ax.set_ylabel("Frequency (nm$^{-1}$)")
        ax.set_ylim(0, 1.3 * ax.get_ylim()[1])
        ax.legend(loc="upper right", fontsize=6)
        return save(fig, "wuerfel_poren_3d")


def fig_network(lam=1.0):
    """3D view of the centre lines of the cube network (preview only, PNG)."""
    net = pickle.load(open(lam_dir(lam) / "network.pkl", "rb"))
    L = net.box[0]
    with PL.style():
        fig = plt.figure(figsize=(4.2, 4.2))
        ax = fig.add_subplot(projection="3d")
        cmap = plt.get_cmap("viridis")
        for l_ in net.lines:
            l_ = np.mod(np.asarray(l_), L)                                                      # periodic: back into the box
            jumps = np.flatnonzero(np.linalg.norm(np.diff(l_, axis=0), axis=1) > 0.5 * L)   # and split where a line wraps
            for seg in np.split(l_, jumps + 1):
                if len(seg) > 1:
                    ax.plot(seg[:, 0], seg[:, 1], seg[:, 2], color=cmap(float(np.mean(seg[:, 2]) / L)), lw=0.6)
        ax.set_xlim(0, L), ax.set_ylim(0, L), ax.set_zlim(0, L)
        ax.set_box_aspect((1, 1, 1))
        ax.set_xlabel("x (nm)", labelpad=-6), ax.set_ylabel("y (nm)", labelpad=-6), ax.set_zlabel("z (nm)", labelpad=-6)
        ax.tick_params(labelsize=5, pad=-2)
        OUT.mkdir(parents=True, exist_ok=True)
        fig.savefig(OUT / "wuerfel_netz_lam1.png", dpi=220, bbox_inches="tight")
        plt.close(fig)
    return OUT / "wuerfel_netz_lam1.png"


def svg_inline(p):
    s = Path(p).read_text(encoding="utf-8")
    s = re.sub(r"<\?xml.*?\?>|<!DOCTYPE.*?>", "", s, flags=re.S)
    return re.sub(r'<svg ([^>]*?)width="[^"]*" height="[^"]*"', r'<svg \1style="width:100%;height:auto"', s, count=1)


def main():
    summ = json.loads((CUBE / "summary.json").read_text(encoding="utf-8"))
    tg = json.loads((CUBE / "targets.json").read_text(encoding="utf-8"))
    st = {lam: json.loads((lam_dir(lam) / "state.json").read_text(encoding="utf-8")) for lam in LAMS}
    rec = pd.read_csv(REC / "abb_rek3_amsden_lambda_daten.csv", encoding="utf-8-sig")
    rec = rec[rec["source"] != "SPT"]
    rec_tab = pd.read_csv(REC / "tab_rek_diffusion_lambda.csv", encoding="utf-8-sig")
    rec_tab["lambda"] = pd.to_numeric(rec_tab["lambda"], errors="coerce")
    rec_por = REC / "tab_rek_poren_3d_lambda.csv"
    rec_por = pd.read_csv(rec_por, encoding="utf-8-sig") if rec_por.exists() else None
    sp = spt()
    pr = {lam: cube_pores(lam) for lam in LAMS}
    zr = rec_z_profile()
    f1, f2, f3, f4 = fig_diffusion(summ, rec, sp), fig_z(summ, zr), fig_pores(pr), fig_network()
    import base64
    net_uri = "data:image/png;base64," + base64.b64encode(f4.read_bytes()).decode()

    def recrow(lam, col):
        r = rec_tab[np.isclose(rec_tab["lambda"], lam)]
        return float(r[col].iloc[0]) if len(r) else np.nan

    def recpor(lam, col):
        if rec_por is None:
            return np.nan
        r = rec_por[np.isclose(rec_por["lambda"], lam)]
        return float(r[col].iloc[0]) if len(r) else np.nan

    rows = []
    for lam in LAMS:
        s, g, p = st[lam], st[lam]["geometry"], pr[lam]
        rows.append({"Netz": f"Würfel λ {lam:g}", "Fibrillen": s["network"].get("fibrils", ""), "φ (%)": f"{100 * s['phi']:.2f}",
                     "Maschenweite L_V^-1/2 (nm)": f"{s['mesh_nm']:.1f}", "Lp gemessen 3D (nm)": f"{s['Lp_measured_nm']:.1f}",
                     "Kavität LT (nm)": f"{g['cavity_lt_mean_nm']:.1f}", "Einzelporen HyPoPy 3D (nm)": f"{p['pore_d'].mean():.1f} ± {p['pore_d'].std():.1f}",
                     "d_EDM 3D (nm)": f"{float(p['edm'][0]):.0f}", "d_EDM 2D-Schnitte (nm)": f"{s['hypopy']['edm_nm'][0]:.0f}",
                     "Perkolationshals (nm)": f"{s['throat_nm']:.1f}", "ξ Amsden (nm)": f"{summ[str(lam)]['xi_amsden_nm'][0]:.1f}"})
        rows.append({"Netz": f"{LABEL} λ {lam:g} (9 Netze)", "Fibrillen": "", "φ (%)": f"{recrow(lam, 'protein_fraction_pct'):.2f}",
                     "Maschenweite L_V^-1/2 (nm)": f"{tg['length_density_nm2'] ** -0.5 * lam:.1f}" if lam == 1.0 else "",
                     "Lp gemessen 3D (nm)": f"{tg['Lp_nm']:.1f}" if lam == 1.0 else "",
                     "Kavität LT (nm)": f"{recpor(lam, 'cavity_lt_mean_nm'):.1f}" if rec_por is not None else "",
                     "Einzelporen HyPoPy 3D (nm)": f"{recpor(lam, 'single_pores_mean_nm'):.1f}" if rec_por is not None else "",
                     "d_EDM 3D (nm)": f"{recpor(lam, 'hypopy_edm_3d_nm'):.0f}" if rec_por is not None else "",
                     "d_EDM 2D-Schnitte (nm)": f"{recrow(lam, 'hypopy_pore_size_edm_nm'):.0f}",
                     "Perkolationshals (nm)": f"{recpor(lam, 'percolation_throat_nm'):.1f}" if rec_por is not None else "",
                     "ξ Amsden (nm)": f"{recrow(lam, 'xi_mob_sim_nm'):.1f}"})
    tab_net = pd.DataFrame(rows)
    drows = []
    for s_ in ("12", "24", "35", "50", "70"):
        r = {"Partikel (nm)": s_}
        for lam in LAMS:
            v = summ[str(lam)]["points"][s_]
            r[f"Würfel λ {lam:g}"] = "steckt" if v["stuck"] else f"{v['ratio']:.3f}"
            q = rec[(rec["lambda"] == lam) & (rec["diameter_nm"] == float(s_))]
            r[f"{LABEL} λ {lam:g}"] = f"{q['D_eff_over_D0'].iloc[0]:.3f}" if len(q) else "–"
        k = np.flatnonzero(np.abs(sp["d"] - float(s_)) < 6)
        r["SPT"] = f"{sp['y'][k[0]]:.3f} (d {sp['d'][k[0]]:.0f})" if len(k) else "–"
        drows.append(r)
    tab_d = pd.DataFrame(drows)
    OUT.mkdir(parents=True, exist_ok=True)
    tab_net.to_csv(OUT / "wuerfel_kennwerte.csv", index=False, encoding="utf-8-sig")
    tab_d.to_csv(OUT / "wuerfel_diffusion.csv", index=False, encoding="utf-8-sig")
    p1 = st[1.0]["params"]
    html_t = lambda t: t.to_html(index=False, border=0, classes="t", na_rep="–")  # noqa: E731
    page = f"""<!DOCTYPE html><html lang="de"><head><meta charset="utf-8"><title>45 Würfel 500 nm: Netz, Poren, Diffusion</title>
<style>body{{font-family:'Source Sans 3',Segoe UI,sans-serif;max-width:1150px;margin:2em auto;padding:0 1.2em;color:#1d2626;background:#f6f8f8;line-height:1.45}}
h1{{font-size:1.9em;margin-bottom:.2em}}h2{{margin-top:1.6em;border-bottom:1px solid #cdd6d6}}.note{{color:#4b5858}}
table.t{{border-collapse:collapse;font-size:.9em;background:#fff;margin:.6em 0}}table.t th,table.t td{{padding:.3em .6em;border-bottom:1px solid #e1e7e7;text-align:right}}
table.t th{{background:#eef2f2}}table.t td:first-child,table.t th:first-child{{text-align:left}}.fig{{background:#fff;border:1px solid #d5dddd;padding:.6em;margin:.8em 0}}
.two{{display:grid;grid-template-columns:1fr 1fr;gap:1em}}ol li{{margin:.3em 0}}code{{background:#eef2f2;padding:0 .2em}}</style></head><body>
<h1>Würfel 500 nm: simuliertes Netz, Poren und Diffusion</h1>
<p class="note">2026-12-13 · Skripte <code>scripts/netzwerke/wuerfel_500nm.py</code> (Netz + Diffusion) und <code>wuerfel_500nm_seite.py</code> (diese Seite,
3D-Poren). Daten: <code>{CUBE}</code>.</p>
<h2>1 Aufbau</h2>
<ol>
<li>Würfel {p1['L_nm']:g} nm, periodisch, wurmartige Fibrillen (<code>hydrosim.wlc</code>, von-Mises-Fisher-Schritte von {p1['step_nm']:g} nm),
Fibrillen durchdringen sich, keine Brücken. Fibrillendurchmesser {p1['fibril_d_nm']:g} nm, Konturlänge {p1['contour_nm']:g} nm (PROPOSED).</li>
<li>Gleiche Fibrillenmenge wie die {LABEL}-Netze bei λ 1: Längendichte {tg['length_density_nm2'] * 1e6:.0f} µm/µm³
(Mittel der 9 Rekonstruktionen), Persistenzlänge {tg['Lp_nm']:.1f} nm (Mittel der gemessenen Lp3d der Rekonstruktionen).</li>
<li>λ 1,2 affin: Netz mit denselben Vorgaben in einem Würfel von {p1['L_nm'] / 1.2:.0f} nm erzeugt, alle Koordinaten × 1,2
(Längendichte / 1,44, Lp × 1,2, Durchmesser bleibt).</li>
<li>Diffusion wie bei den Rekonstruktionen: Brown'sche Dynamik 0,3 s, 2048 Teilchen, D/D0 = sterisch × Brinkman,
Teilchen 12–70 nm, Abbruch beim ersten steckenden Teilchen.</li>
</ol>
<div class="two"><div class="fig"><img src="{net_uri}" style="width:100%"><br><span class="note">Mittellinien des Würfels λ 1, Farbe = Höhe z.</span></div>
<div class="fig">{svg_inline(f2)}<span class="note">Fibrillenlänge entlang z, normiert. Würfel gleichmäßig; die Rekonstruktionen
(gespiegelte Schicht) haben in der Mitte der Box, am Schichtboden, nur etwa ein Viertel der mittleren Dichte.</span></div></div>
<h2>2 Netz- und Porenkennwerte</h2>
{html_t(tab_net)}
<p class="note">Kavität LT = 3D Local Thickness, volumengewichtet. Einzelporen = HyPoPys EDT-Wasserscheide in 3D (größte einbeschriebene Kugel je Pore,
Mittel ± SD über alle Poren). d_EDM 3D = {C.HYPOPY_3D_EDM_FACTOR:g} × mittlerer Abstand zur Fibrillenoberfläche (Faktor PROPOSED; 2D-HyPoPy nutzt 6).
d_EDM 2D-Schnitte = HyPoPy auf Schnitten durch das 3D-Netz.</p>
<div class="fig">{svg_inline(f3)}</div>
<h2>3 Diffusion</h2>
{html_t(tab_d)}
<div class="fig">{svg_inline(f1)}<span class="note">A linear, B logarithmisch. Gefüllte Kreise und durchgezogene Linie: Würfel; offene Quadrate und
gepunktete Linie: {LABEL} (Mittel der 9 Netze); Sterne: SPT. Linien = Amsden-Fit, r_f = {C.GD_AMSDEN_RF_NM:g} nm.</span></div>
<h2>4 Befund</h2>
<ol>
<li>Bei gleicher Fibrillenmenge und gleicher Persistenzlänge kommen kleine Teilchen im Würfel etwas besser durch als in den Rekonstruktionen
(12 nm: {summ['1.0']['points']['12']['ratio']:.2f} gegen {rec[(rec['lambda'] == 1.0) & (rec['diameter_nm'] == 12)]['D_eff_over_D0'].iloc[0]:.2f}),
große deutlich schlechter (50 nm: {summ['1.0']['points']['50']['ratio']:.3f} gegen {rec[(rec['lambda'] == 1.0) & (rec['diameter_nm'] == 50)]['D_eff_over_D0'].iloc[0]:.3f};
70 nm steckt im Würfel fest).</li>
<li>Ursache: Das gleichmäßige Netz hat keine leere Lage. In den Rekonstruktionen ist der Schichtboden fast faserfrei und wirkt für große Teilchen als
seitliche Schnellbahn.</li>
<li>Amsden-ξ: Würfel {summ['1.0']['xi_amsden_nm'][0]:.1f} / {summ['1.2']['xi_amsden_nm'][0]:.1f} nm (λ 1 / 1,2),
Rekonstruktionen {recrow(1.0, 'xi_mob_sim_nm'):.1f} / {recrow(1.2, 'xi_mob_sim_nm'):.1f} nm, SPT {sp['xi']:.1f} nm.</li>
<li>Die Persistenzlänge {tg['Lp_nm']:.0f} nm ist der aus der Rekonstruktion gemessene, stark gestauchte Wert. Die frühere Kalibrierung ergab dafür
eine wahre Persistenzlänge von etwa 450 nm. Der Würfel ist also welliger als echte Fibrillen.</li>
</ol>
<p class="note">Abbildungen als PDF und SVG, Tabellen als CSV in <code>{OUT}</code>.</p></body></html>"""
    PAGE.write_text(page, encoding="utf-8")
    idx = PAGE.parent / "00_Inhaltsverzeichnis.html"
    s = idx.read_text(encoding="utf-8")
    row = (f'<tr><td>2026-12-13</td><td><a href="{PAGE.name}">Würfel 500 nm: Netz, Poren, Diffusion</a></td><td>Simuliertes Netz '
           f'(gleiche Fibrillenmenge und Lp wie die Rekonstruktionen), λ 1 und 1,2; 3D-Poren mit HyPoPy in 3D; D/D0 und Amsden gegen '
           f'Rekonstruktionen und SPT.</td><td>nur lokal</td></tr>')
    pat = re.compile(r'<tr><td>[^<]*</td><td><a href="' + re.escape(PAGE.name) + r'">.*?</tr>', re.S)
    s = pat.sub(lambda m: row, s) if pat.search(s) else s.replace("</tbody></table>", row + "\n</tbody></table>", 1)
    idx.write_text(s, encoding="utf-8")
    print(tab_net.to_string(index=False))
    print(tab_d.to_string(index=False))
    print(f"page {PAGE}")


if __name__ == "__main__":
    sys.exit(main())
