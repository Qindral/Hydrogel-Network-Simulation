"""
Outputs of the whole-image recalibration (scripts/1_reconstruction/sem_rod_full_recalibration.py): figures, JSON,
report.md (German). Depth convention (user, 2026-10-12: "max Tiefe, Faserdicke darf verbessert
werden"): depth below the top fibril layer, depth = (z - z_top) c, z_top = length-weighted 1 %
quantile of z, c = scale from the X crossings (scale.py); the visible depth is the depth at which
the signal vanishes, D_vis = (D_fit - z_top) c.
"""
from __future__ import annotations

import json

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import LineCollection
from scipy import stats

from .. import config as C
from .. import plotting as PL
from . import fibrils as FB
from . import model as M


def _gray(ax, image):
    lo, hi = np.percentile(image, [0.5, 99.5])
    ax.imshow(image, cmap="gray", vmin=lo, vmax=hi, interpolation="nearest")
    ax.set_xticks([])
    ax.set_yticks([])


def _wq(x, w, q):
    o = np.argsort(x)
    return float(np.interp(q, np.cumsum(w[o]) / w.sum(), x[o]))


def write_all(out, image, rods_all, keep, rods, k2, rods2, cv, fin, ref, unc, sc, fb, g1, g, law, noise,
              z_rod, sd_stat, sd_rend, sd_tot, widths, d_data, log):
    D_fit = M.scale(law)
    c = sc["user"]["c"]
    z_lines = [r.basis_line @ ref["knots"][k, :r.n_knots] for k, r in enumerate(rods2)]
    zc = np.concatenate(z_lines)
    wc = np.concatenate([np.full(len(z), r.length_nm / len(z)) for z, r in zip(z_lines, rods2)])
    z_top = _wq(zc, wc, 0.01)
    depth = lambda z: (np.asarray(z) - z_top) * c
    D_vis = (D_fit - z_top) * c
    ci = sc["user"]["ci95"]
    D_vis_ci = ((D_fit - z_top) * ci[0], (D_fit - z_top) * ci[1])
    dep_all = depth(zc)
    q = {p: _wq(dep_all, wc, p) for p in (0.1, 0.25, 0.5, 0.75, 0.9)}

    # ── figures ──
    sim = unc["sim"]
    res = (image - sim) / np.sqrt(noise.var(sim))
    lo, hi = np.percentile(image, [0.5, 99.5])
    plt.imsave(out / "simulated_fullres.png", sim, cmap="gray", vmin=lo, vmax=hi)
    plt.imsave(out / "residual_fullres.png", res, cmap="RdBu_r", vmin=-4, vmax=4)
    with PL.style():
        fig, ax = plt.subplots(figsize=(PL.WIDTH["full"], PL.WIDTH["full"] * 2 / 3 + 0.3))
        _gray(ax, image)
        segs, vals = [], []
        for z, r in zip(z_lines, rods2):
            idx = np.linspace(0, len(r.line_px) - 1, len(z)).astype(int)
            p = r.line_px[idx]
            segs += [p[i:i + 2] for i in range(len(p) - 1)]
            vals += list(depth(0.5 * (z[1:] + z[:-1])))
        lc = LineCollection(segs, cmap="viridis_r", linewidths=1.2)
        lc.set_array(np.asarray(vals))
        lc.set_clim(0, D_vis)
        ax.add_collection(lc)
        cb = fig.colorbar(lc, ax=ax, fraction=0.025, pad=0.01)
        cb.set_label("depth below the top fibril layer (nm, scale from crossings)", fontsize=7)
        cb.ax.tick_params(labelsize=6)
        PL.scalebar(ax, 100 / C.RECON_PIXEL_NM, "100 nm")
        PL.save(fig, out / "depth_map.png")

        rng = np.random.default_rng(3)
        fig, ax = plt.subplots(figsize=(PL.WIDTH["full"], PL.WIDTH["full"] * 2 / 3))
        _gray(ax, image)
        for f in fb["fibrils"]:
            col = plt.cm.tab20(rng.integers(20)) if len(f) > 1 else (1, 1, 1, 0.35)
            for k, rev in f:
                L = rods2[k].line_px
                ax.plot(L[:, 0], L[:, 1], "-", lw=0.9 if len(f) > 1 else 0.5, color=col)
        PL.scalebar(ax, 100 / C.RECON_PIXEL_NM, "100 nm")
        fig.subplots_adjust(0, 0, 1, 1)
        PL.save(fig, out / "fibrils.png")

        fig, axs = plt.subplots(1, 3, figsize=(PL.WIDTH["full"], PL.WIDTH["full"] / 3.2))
        axs[0].hist(widths, bins=40, color=PL.SINGLE[0])
        axs[0].axvline(d_data, color=PL.CAT_B[1], lw=0.9)
        axs[0].axvline(C.FIBRIL_DIAMETER_MEAN_NM, color="grey", ls=PL.DASH_THEORY, lw=0.8)
        axs[0].set_xlabel("apparent fibril width, FWHM (nm)")
        axs[0].set_ylabel("rods")
        axs[1].plot(depth(z_rod), widths, ".", ms=2, color=PL.SINGLE[0])
        axs[1].set_xlabel("depth (nm)")
        axs[1].set_ylabel("FWHM (nm)")
        delta_c = sc["delta"] * c
        axs[2].hist(delta_c, bins=np.arange(0, delta_c.max() + 3, 2.0), density=True, color=PL.CAT_A[0])
        xx = np.linspace(0.01, delta_c.max() + 2, 300)
        s_med = float(np.median(sc["s"])) * c
        lam = 1 / sc["user"]["g"]
        d_u = sc["user"]["d"]
        free = stats.exponnorm.pdf(xx, 1 / (s_med * lam), loc=d_u, scale=s_med) + \
            stats.exponnorm.pdf(-xx, 1 / (s_med * lam), loc=d_u, scale=s_med)
        pdf = sc["user"]["f"] * 2 * stats.norm.pdf(xx, 0, s_med) + (1 - sc["user"]["f"]) * free
        axs[2].plot(xx, pdf, color=PL.CAT_B[1], lw=1)
        axs[2].set_xlabel("depth difference at X crossings (nm)")
        axs[2].set_ylabel("density")
        fig.tight_layout()
        PL.save(fig, out / "width_and_crossings.pdf")

        fig, axs = plt.subplots(1, 2, figsize=(PL.WIDTH["full"], PL.WIDTH["full"] / 2.6))
        grid, dl = sc["user"]["profile"]
        axs[0].plot((D_fit - z_top) * grid, dl, color=PL.SINGLE[0])
        axs[0].axhline(1.92, color="grey", ls=PL.DASH_THEORY, lw=0.8)
        axs[0].set_ylim(0, 10)
        axs[0].set_xlabel("visible depth D_vis (nm)")
        axs[0].set_ylabel("Δ log-likelihood")
        for key, lab, col in (("lp3d_data", "3D, scale from crossings", PL.CAT_A[0]), ("lp2d_flat", "2D, lying flat", PL.CAT_B[0])):
            r = fb[key]
            axs[1].plot(r["ds"], r["corr"], color=col, lw=1, label=f"{lab}: Lp = {r['Lp']:.0f} nm")
            a = 1.0 if r["dims"] == 3 else 2.0
            axs[1].plot(r["ds"], np.exp(-r["ds"] / (a * r["Lp"])), color=col, lw=0.7, ls=PL.DASH_THEORY)
        axs[1].set_xlabel("contour separation (nm)")
        axs[1].set_ylabel("tangent correlation")
        axs[1].legend(fontsize=6, frameon=False)
        fig.tight_layout()
        PL.save(fig, out / "scale_and_persistence.pdf")

    # ── JSON ──
    rods_json = []
    for k, r in enumerate(rods2):
        rods_json.append({"id": int(r.roi_index), "length_nm": round(r.length_nm, 2),
                          "polyline_px": np.round(r.vertices_px, 2).tolist(),
                          "knots_s_nm": np.round(r.knots_s_nm - r.knots_s_nm[0], 2).tolist(),
                          "knots_depth_nm": np.round(depth(ref["knots"][k, :r.n_knots]), 3).tolist(),
                          "mean_depth_nm": round(float(depth(z_rod[k])), 3), "sd_nm": round(float(sd_tot[k] * c), 3),
                          "fwhm_nm": round(float(widths[k]), 2)})
    fibs = []
    for i, f in enumerate(fb["fibrils"]):
        xy, z = FB.fibril_geometry(f, rods2, z_lines, C.RECON_PIXEL_NM)
        step = max(len(z) // 60, 1)
        fibs.append({"id": i, "rods": [int(rods2[k].roi_index) for k, _ in f],
                     "xy_nm": np.round(xy[::step], 2).tolist(), "depth_nm": np.round(depth(z[::step]), 2).tolist()})
    meta = {"law": law, "renderer": g, "renderer_iteration1": g1, "D_fit_nm": D_fit, "scale_c": c,
            "scale_ci95": sc["user"]["ci95"], "z_top_fit_nm": z_top, "visible_depth_nm": D_vis,
            "visible_depth_ci95_nm": D_vis_ci, "fibril_thickness_assumed_nm": sc["user"]["d"],
            "apparent_width_top_third_nm": d_data,
            "depth": "depth below the top fibril layer = (z_fit - z_top) * c"}
    (out / "rods.json").write_text(json.dumps({"meta": meta, "rods": rods_json}), encoding="utf-8")
    (out / "fibrils.json").write_text(json.dumps({"meta": meta, "fibrils": fibs}), encoding="utf-8")

    # ── report ──
    nf = np.array([len(f) for f in fb["fibrils"]])
    fl = fb["lengths_fitframe"]
    cmp = ref["comp"]
    L = [f"""# Gesamtbild: Renderer nachkalibriert, Tiefenskala und Faserdicke aus den Daten, Fibrillen

Auftrag und Antworten: `docs/task_sem_rod_full_image.md` (2026-10-12). Erzeugt von
`scripts/1_reconstruction/sem_rod_full_recalibration.py`, aufbauend auf `scripts/1_reconstruction/sem_rod_full_image.py`.

## Modellkorrekturen (Punkt 1)

- **Sichtbarkeitsgrenze**: Ab D − {C.RECON_FULL_VIS_MARGIN_NM:g} nm blendet die Deckkraft eines Stäbchens weich aus, und z ist bei
  D weich gekappt. Ein Stäbchen unterhalb der sichtbaren Tiefe leuchtet nicht und verdeckt nichts.
- **Aussortieren**: Stäbchen unter der sichtbaren Tiefe oder mit Spitze weniger als {C.RECON_FULL_PRUNE_SD:g} Rausch-SD
  über dem lokalen Hintergrund werden verworfen. Vor der Kalibrierung: {int((~keep).sum())} von {len(rods_all)};
  nach der Kalibrierung weitere {int((~k2).sum())}; übrig {len(rods2)}.
- **Breite pro Stäbchen**: σ_k = σ0·e^η_k mit Prior SD {C.RECON_FULL_WIDTH_PRIOR} auf η (statt einer globalen Breite).

## Renderer am Gesamtbild nachkalibriert (Punkt 2)

Kreuzvalidierung im Schachbrett über die 24 Kacheln. Kalibriert werden Renderer, Breiten und z auf den
Stäbchen einer Farbe; auf der anderen Farbe werden nur Breiten und z gefittet (Renderer fest). Test-Score
neu vs. Renderer aus Iteration 1:

| Training | A0 | σ0 (nm) | k | Test-S neu | Test-S Iteration 1 |
|---|---|---|---|---|---|"""]
    for t in (0, 1):
        r = cv[t]
        L.append(f"| Farbe {t} | {r['g_train']['A0']:.0f} | {r['g_train']['sigma0']:.3f} | {r['g_train']['k']:.3g} | "
                 f"{r['S_test_recal']:.3f} | {r['S_test_iter1']:.3f} |")
    L.append(f"""
Finale Kalibrierung auf dem ganzen Bild: A0 = {g['A0']:.0f} counts, σ0 = {g['sigma0']:.3f} nm, k = {g['k']:.3g}
(Iteration 1: A0 = {g1['A0']:.0f}, σ0 = {g1['sigma0']:.3f}, k = {g1['k']:.2g}). S = {cmp['S']:.3f},
χ²/N = {cmp['chi2_per_bin']:.2f}, NCC = {cmp['ncc']:.3f}, G = {cmp['grad']:.3f} (vorher mit dem Renderer aus Iteration 1: S = 26.1).
Unterschied der zwei Trainingshälften als Maß der Renderer-Unsicherheit; deren Wirkung auf die Tiefe
je Stäbchen (Median): {np.median(sd_rend) * c:.2f} nm, statistisch {np.median(sd_stat) * c:.2f} nm (in der Skala aus den Kreuzungen).

## Faserdicke und maximale Tiefe (Punkt 3)

**Faserdicke.** Scheinbare FWHM je Stäbchen = 2.355·σ0·e^η: Median {np.median(widths):.1f} nm (10–90 %:
{np.percentile(widths, 10):.1f}–{np.percentile(widths, 90):.1f} nm), im oberen Drittel der Tiefe {d_data:.1f} nm. Das ist die scheinbare
Breite inklusive Unschärfe (Strahl, Wechselwirkungsvolumen). Für die Kreuzungen zählt die echte Dicke: {sc['user']['d']:g} nm
(Entscheidung des Nutzers, 2026-10-12); daraus folgt eine Unschärfe von {np.sqrt(max(d_data ** 2 - sc['user']['d'] ** 2, 0)):.1f} nm FWHM
(FWHM² = Dicke² + Unschärfe²).

**Tiefenskala aus den Kreuzungen.** {len(sc['delta'])} X-Kreuzungen (beide Fasern laufen ≥ 5 nm weiter).
Mischmodell (`hydrosim/recon/scale.py`, Test mit bekannter Antwort bestanden): Ein Anteil f ist verschmolzen
(Δz = 0); sonst liegen die Achsen d plus einen exponentialverteilten Abstand übereinander; dazu kommt der
Messfehler je Kreuzung (Unsicherheit der Tiefen + {C.RECON_FULL_SYS_SD_NM} nm systematisch je Stäbchen).

| Faserdicke d | Skalenfaktor c | 95 % | verschmolzen f | mittlerer Abstand frei |
|---|---|---|---|---|
| {sc['user']['d']:.1f} nm (Nutzer, verwendet) | {sc['user']['c']:.2f} | {sc['user']['ci95'][0]:.2f}–{sc['user']['ci95'][1]:.2f} | {sc['user']['f']:.0%} | {sc['user']['g']:.1f} nm |
| {sc['data']['d']:.1f} nm (scheinbare Breite) | {sc['data']['c']:.2f} | {sc['data']['ci95'][0]:.2f}–{sc['data']['ci95'][1]:.2f} | {sc['data']['f']:.0%} | {sc['data']['g']:.1f} nm |
| {sc['wet']['d']:.1f} nm (nass) | {sc['wet']['c']:.2f} | {sc['wet']['ci95'][0]:.2f}–{sc['wet']['ci95'][1]:.2f} | {sc['wet']['f']:.0%} | {sc['wet']['g']:.1f} nm |

**Tiefe unter der obersten Faserlage** = (z − z_top)·c, mit z_top = 1-%-Quantil der Faserlänge. Damit ist die
**maximale (sichtbare) Tiefe**, bei der das Signal verschwindet, D_vis = {D_vis:.0f} nm (95 %: {D_vis_ci[0]:.0f}–{D_vis_ci[1]:.0f} nm),
statt der bisher gesetzten 33 nm. Längengewichtet liegen 10 / 25 / 50 / 75 / 90 % der Faserlänge tiefer als
{q[0.1]:.0f} / {q[0.25]:.0f} / {q[0.5]:.0f} / {q[0.75]:.0f} / {q[0.9]:.0f} nm. Abbildungen: `depth_map.png`, `width_and_crossings.pdf`,
`scale_and_persistence.pdf`.

Annahmen, an denen die Skala hängt: (a) frei kreuzende Fasern liegen mindestens eine Faserdicke übereinander,
(b) die echte Faserdicke ist {sc['user']['d']:g} nm. D_vis ist proportional zur Dicke: mit der scheinbaren Breite
({d_data:.1f} nm) wäre D_vis {sc['data']['c'] / sc['user']['c']:.2f}-mal so groß, mit 12.5 nm {sc['wet']['c'] / sc['user']['c']:.2f}-mal. Die Helligkeit fällt linear mit der Tiefe (Gesetz aus Iteration 1).

## Fibrillen und Persistenzlänge (Punkt 4)

Abschnitte werden über Kreuzungen und Lücken verbunden, wenn Richtung und Tiefe zusammenpassen
(`hydrosim/recon/fibrils.py`, Tests mit bekannter Antwort bestanden): {fb['n_links']} Verbindungen, {len(rods2)} Abschnitte →
{len(fb['fibrils'])} Fibrillen, davon {(nf > 1).sum()} aus mehreren Abschnitten (bis {nf.max()}). Länge (Bildebene + Tiefe):
Median {np.median(fl):.0f} nm, 90 % {np.percentile(fl, 90):.0f} nm, längste {fl.max():.0f} nm. Abbildung: `fibrils.png`
(farbig: verbundene Fibrillen, weiß: Einzelabschnitte).

Persistenzlänge aus der Tangentenkorrelation (Abstände ≤ {C.RECON_FIB_FIT_NM:g} nm, Bootstrap über Fibrillen):

| Annahme | Lp (nm) | 68 % |
|---|---|---|
| 3D, Tiefe in der Skala aus den Kreuzungen | {fb['lp3d_data']['Lp']:.0f} | {fb['lp3d_data']['ci68'][0]:.0f}–{fb['lp3d_data']['ci68'][1]:.0f} |
| 3D, Faserdicke 12.5 nm | {fb['lp3d_wet']['Lp']:.0f} | {fb['lp3d_wet']['ci68'][0]:.0f}–{fb['lp3d_wet']['ci68'][1]:.0f} |
| 2D, flach liegend (Tiefe ignoriert) | {fb['lp2d_flat']['Lp']:.0f} | {fb['lp2d_flat']['ci68'][0]:.0f}–{fb['lp2d_flat']['ci68'][1]:.0f} |

Vorsicht: Die Fibrillen sind kurz gegenüber der Persistenzlänge, Fehlverbindungen an Kreuzungen erzeugen
Knicke (verkleinern Lp), und die Linien sind geglättet (vergrößern Lp). Die Werte sind eine erste Schätzung.

## Offene Entscheidungen für den Nutzer

1. Faserdicke für die Skala: {sc['user']['d']:g} nm (entschieden); eine unabhängige Messung (TEM/AFM) würde die Skala absichern.
2. Visible depth jetzt D_vis = {D_vis:.0f} nm aus den Kreuzungen: als neuen Wert für die Netzwerksimulation übernehmen
   (bisher 33 nm, `SEM_VISIBLE_DEPTH_NM`)?
3. Persistenzlänge: 3D oder 2D-flach als Messgröße; Vergleich mit dem Wert der Netzwerksimulation (PROPOSED 500 nm)?
4. Nächster Schritt: Anbindung an die Netzwerksimulation (Tiefenverteilung, Fibrillenlängen, Persistenzlänge).

## Dateien

`depth_map.png`, `fibrils.png`, `width_and_crossings.pdf`, `scale_and_persistence.pdf`, `simulated_fullres.png`,
`residual_fullres.png`, `rods.json` (Abschnitte mit Tiefe, Unsicherheit, Breite), `fibrils.json`, `run_log.txt`, `cache/`.
""")
    (out / "report.md").write_text("\n".join(L), encoding="utf-8")
    log("  report written")
    return {"z_top": z_top, "c": c, "D_vis": D_vis, "D_vis_ci": D_vis_ci, "q": q}
