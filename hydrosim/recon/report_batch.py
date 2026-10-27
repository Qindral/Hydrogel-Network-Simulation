"""Overview over all CPT images (scripts/1_reconstruction/sem_rod_batch.py): summary.csv, figures, report.md (German)."""
from __future__ import annotations

import re

import matplotlib.pyplot as plt
import numpy as np

from .. import config as C
from .. import plotting as PL


def _conc(name):
    m = re.match(r"(\d+)mg", name)
    return int(m.group(1)) if m else None


def _mag(name):
    m = re.search(r"_(\d+)kx_", name)
    return int(m.group(1)) if m else None


def _f(v, fmt="{:.1f}"):
    return "–" if v is None or (isinstance(v, float) and not np.isfinite(v)) else fmt.format(v)


def write(out, results, log):
    ok = {k: v for k, v in results.items() if "error" not in v}
    bad = {k: v for k, v in results.items() if "error" in v}
    names = sorted(ok, key=lambda n: (_conc(n), -(_mag(n) or 0), n))
    cols = ["image", "conc_mg_ml", "mag_kx", "pixel_nm", "detector", "signal", "n_rods", "length_um", "S", "fwhm_median_nm",
            "thickness_nm", "n_crossings", "visible_depth_nm", "visible_depth_lo", "visible_depth_hi", "fused_fraction",
            "depth_q50_nm", "depth_q90_nm", "n_fibrils", "fibril_length_median_nm", "Lp3d_nm", "Lp2d_nm",
            "visible_depth_apparent_width_nm"]
    rows = []
    for n in names:
        s = ok[n]
        ci = s.get("visible_depth_ci95_nm") or [None, None]
        q = s.get("depth_q10_q50_q90_nm") or [None, None, None]
        rows.append([s["image"], _conc(n), _mag(n), s["pixel_nm"], s["detector"], s["signal"], s["n_rods"], s["length_um"],
                     s["S"], s["fwhm_median_nm"], s["thickness_nm"], s["n_crossings"], s["visible_depth_nm"], ci[0], ci[1],
                     s.get("fused_fraction"), q[1], q[2], s["n_fibrils"], s["fibril_length_median_nm"], s.get("Lp3d_nm"), s.get("Lp2d_nm"),
                     s.get("visible_depth_apparent_width_nm")])
    with open(out / "summary.csv", "w", encoding="utf-8") as fh:
        fh.write(";".join(cols) + "\n")
        for r in rows:
            fh.write(";".join("" if v is None else (f"{v:.4g}" if isinstance(v, float) else str(v)) for v in r) + "\n")

    with PL.style():
        fig, axs = plt.subplots(1, 3, figsize=(PL.WIDTH["full"], PL.WIDTH["full"] / 2.4))
        x = np.arange(len(rows))
        cols_c = [PL.CAT_A[0] if r[1] == 20 else PL.CAT_B[0] for r in rows]
        for i, r in enumerate(rows):
            mk = "o" if r[5] == "BSE" else "s"
            if r[12] is not None and np.isfinite(r[12]):
                lo = r[12] - (r[13] if r[13] is not None else r[12])
                hi = (r[14] if r[14] is not None else r[12]) - r[12]
                axs[0].errorbar(i, r[12], yerr=[[max(lo, 0)], [max(hi, 0)]], fmt=mk, color=cols_c[i], ms=4, lw=0.8)
            axs[1].plot(i, r[10], mk, color=cols_c[i], ms=4)
            if r[20] is not None and np.isfinite(r[20]):
                axs[2].plot(i, r[20], mk, color=cols_c[i], ms=4)
        axs[0].axhline(C.SEM_VISIBLE_DEPTH_NM, color="grey", lw=0.6, ls=PL.DASH_THEORY)
        axs[0].set_ylabel("visible depth D_vis (nm)")
        axs[1].axhline(C.FIBRIL_DIAMETER_MEAN_NM, color="grey", lw=0.6, ls=PL.DASH_THEORY)
        axs[1].set_ylabel("apparent width, FWHM top third (nm)")
        axs[2].set_ylabel("persistence length 3D (nm)")
        for ax in axs:
            ax.set_xticks(x)
            ax.set_xticklabels([f"{r[1]}mg {r[2]}kx {r[0].split('_')[-1][:-4]}" for r in rows], rotation=90, fontsize=5)
        fig.tight_layout()
        PL.save(fig, out / "summary_per_image.pdf")

        # apparent width vs pixel size (FWHM^2 = thickness^2 + blur^2, thickness decided by user)
        fig, ax = plt.subplots(figsize=(PL.WIDTH["half"], PL.WIDTH["half"]))
        for r in rows:
            ax.plot(r[3], r[10], "o" if r[5] == "BSE" else "s", color=PL.CAT_A[0] if r[1] == 20 else PL.CAT_B[0], ms=4)
        ax.axhline(C.RECON_FIBRIL_THICKNESS_NM, color="grey", lw=0.6, ls=PL.DASH_THEORY)
        ax.set_xlabel("pixel size (nm)")
        ax.set_ylabel("apparent width FWHM (nm)")
        ax.set_ylim(0, None)
        fig.tight_layout()
        PL.save(fig, out / "width_vs_pixel.pdf")

    def grp(sel):
        g = [r for r in rows if sel(r)]
        med = lambda i: np.nanmedian([np.nan if r[i] is None else r[i] for r in g]) if g else np.nan
        return len(g), med(12), med(10), med(16), med(20), med(21)
    groups = [("20 mg/mL, BSE (T1)", lambda r: r[1] == 20 and r[5] == "BSE"), ("20 mg/mL, SE (T2)", lambda r: r[1] == 20 and r[5] == "SE"),
              ("42 mg/mL, BSE (T1)", lambda r: r[1] == 42 and r[5] == "BSE"), ("42 mg/mL, SE (T2)", lambda r: r[1] == 42 and r[5] == "SE")]
    L = [f"""# Stäbchen-Rekonstruktion aller CPT-Auswertungsbilder

Auftrag: `docs/task_sem_rod_batch.md`. Erzeugt von `scripts/1_reconstruction/sem_rod_batch.py` (Pipeline `hydrosim/recon/pipeline.py`),
Methode wie beim Gesamtbild 013 (`Rekonstruktion_Gesamtbild/recalibration/report.md`): automatische Mittellinien,
Renderer pro Bild kalibriert (A0, σ0, k, Breite pro Stäbchen), Sichtbarkeitsgrenze, Aussortieren, Tiefenskala
aus den X-Kreuzungen mit der echten Faserdicke 9 nm (Entscheidung des Nutzers, 2026-10-12; die scheinbare Breite
enthält die Unschärfe), Fibrillen nach Richtung und Tiefe.
Tiefe = unter der obersten Faserlage; D_vis = Tiefe, bei der das Signal verschwindet.

Unterschiede zum ausführlichen Lauf an 013: keine Kreuzvalidierung pro Bild, Messfehler an Kreuzungen = systematische
{C.RECON_FULL_SYS_SD_NM} nm je Stäbchen. Das Helligkeitsgesetz „lin“ ist an BSE-Bildern (Detektor T1) kalibriert und geprüft;
für SE-Bilder (T2) ist es ungeprüft.

## Je Bild

| Bild | Pixel (nm) | Signal | Stäbchen | S | scheinbare Breite (nm) | Unschärfe FWHM (nm) | Kreuzungen | D_vis (nm, 95 %) | D_vis mit scheinbarer Breite (nm) | verschmolzen | Tiefe Median / 90 % (nm) | Fibrillen, Länge Median (nm) | Lp 3D / 2D (nm) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"""]
    for r in rows:
        blur = np.sqrt(max(r[10] ** 2 - C.RECON_FIBRIL_THICKNESS_NM ** 2, 0)) if r[10] else None
        L.append(f"| {r[0]} | {r[3]:.3f} | {r[5]} | {r[6]} | {_f(r[8], '{:.1f}')} | {_f(r[10])} | {_f(blur)} | {r[11]} | "
                 f"{_f(r[12], '{:.0f}')} ({_f(r[13], '{:.0f}')}–{_f(r[14], '{:.0f}')}) | {_f(r[22], '{:.0f}')} | {_f(r[15], '{:.0%}')} | "
                 f"{_f(r[16], '{:.0f}')} / {_f(r[17], '{:.0f}')} | {r[18]}, {_f(r[19], '{:.0f}')} | {_f(r[20], '{:.0f}')} / {_f(r[21], '{:.0f}')} |")
    L.append("""
## Gruppen (Median über die Bilder)

| Gruppe | Bilder | D_vis (nm) | scheinbare Breite (nm) | Tiefe Median (nm) | Lp 3D (nm) | Lp 2D (nm) |
|---|---|---|---|---|---|---|""")
    for name, sel in groups:
        n, dv, th, dm, l3, l2 = grp(sel)
        if n:
            L.append(f"| {name} | {n} | {_f(dv, '{:.0f}')} | {_f(th)} | {_f(dm, '{:.0f}')} | {_f(l3, '{:.0f}')} | {_f(l2, '{:.0f}')} |")
    if bad:
        L.append("\n## Nicht ausgewertet\n")
        for k, v in bad.items():
            L.append(f"- {k}: {v['error']}")
    L.append(f"""
## Hinweise

- **Tiefenskala**: D_vis ist die Dicke der sichtbaren Schicht unter der obersten Faserlage. Sie folgt aus den
  Kreuzungen (frei kreuzende Fasern liegen einen echten Faserdurchmesser übereinander) und ist proportional zur
  angenommenen Dicke: hier {C.RECON_FIBRIL_THICKNESS_NM:g} nm (Entscheidung des Nutzers). Relative Tiefen (Reihenfolge, Anteil von D_vis)
  sind davon unabhängig.
- **Scheinbare Breite vs. echte Dicke**: Die gemessene Breite enthält die Unschärfe (Strahl, Wechselwirkungsvolumen,
  Pixel) und wächst mit der Pixelgröße (`width_vs_pixel.pdf`). Mit {C.RECON_FIBRIL_THICKNESS_NM:g} nm echter Dicke folgt die Unschärfe
  aus FWHM² = Dicke² + Unschärfe² (Spalte „Unschärfe“).
- Bei großen Pixeln (80kx–100kx, 2.7–3.4 nm/px) ist eine Fibrille nur 3–5 px breit: Mittellinien, Breiten
  und Kreuzungen sind dort unsicherer.
- Konzentration und Vergrößerung sind in dieser Serie vermischt (42 mg/mL nur mit groben Pixeln); Unterschiede
  zwischen den Gruppen sind deshalb nicht allein der Konzentration zuzuschreiben.
- Dateien je Bild in `<Bild>/`: `depth_map.png`, `measured.jpg`, `simulated.jpg`, `residual.jpg`, `summary.json`, `rods.json`.
- Übersicht: `summary.csv`, `summary_per_image.pdf`, `width_vs_pixel.pdf`.
""")
    (out / "report.md").write_text("\n".join(L), encoding="utf-8")
    log("  report_batch: summary.csv, summary_per_image.pdf, report.md")


def rod_depth_lines(img_dir):
    """Depth along every kept rod of one batch image (vertices of the refined centre line), in the depth
    scale with the user's fibril thickness: depth = (z - z_top) c f, f = thickness / thickness used in
    the scale fit. Returns list of (vertices_px, depth_nm, length_nm) and the summary."""
    import json
    import pickle
    from . import data
    s = json.loads((img_dir / "summary.json").read_text(encoding="utf-8"))
    lines = pickle.load(open(img_dir / "cache" / "centrelines.pkl", "rb"))
    keep = pickle.load(open(img_dir / "cache" / "calibration.pkl", "rb"))["keep"]
    knots = pickle.load(open(img_dir / "cache" / "refit.pkl", "rb"))["knots"]
    D_fit = C.RECON_FIT_DEPTH_NM
    c = s["scale_c"]
    z_top = D_fit - s["visible_depth_nm"] / c
    f = C.RECON_FIBRIL_THICKNESS_NM / (s.get("thickness_assumed_nm") or s["thickness_nm"])
    out = []
    for kk, k in enumerate(np.nonzero(keep)[0]):
        v = np.asarray(lines[k])
        a = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(v, axis=0).T) * s["pixel_nm"])])
        n = data.knot_count(a[-1])
        z = data.spline_basis(np.linspace(0, a[-1], n), a) @ knots[kk, :n]
        out.append((v, (z - z_top) * c * f, float(a[-1])))
    return out, s


def fig_depth_statistics(out, names):
    """Occupancy along z (fibril length per nm of depth) and tilt of the rods, all images."""
    res = {}
    for n in names:
        rl, s = rod_depth_lines(out / n)
        z = np.concatenate([d for _, d, _ in rl])
        w = np.concatenate([np.full(len(d), L / len(d)) for _, d, L in rl])
        tilt = np.array([np.degrees(np.arctan(abs(d[-1] - d[0]) / L)) for _, d, L in rl if L >= 20])
        f = C.RECON_FIBRIL_THICKNESS_NM / (s.get("thickness_assumed_nm") or s["thickness_nm"])
        res[n] = {"z": z, "w": w, "tilt": tilt, "D": s["visible_depth_nm"] * f, "signal": s["signal"],
                  "area_um2": s["shape"][0] * s["shape"][1] * (s["pixel_nm"] / 1000) ** 2}
    with PL.style():
        fig, axs = plt.subplots(1, 3, figsize=(PL.WIDTH["full"], PL.WIDTH["full"] / 2.8))
        for n, r in res.items():
            good = n.startswith("20mg") and r["signal"] == "BSE"
            col = PL.CAT_A[0] if good else (PL.CAT_B[0] if n.startswith("42mg") else "grey")
            lw, a = (1.0, 0.9) if good else (0.7, 0.5)
            bins = np.arange(-10, 260, 3.0)
            h, e = np.histogram(r["z"], bins=bins, weights=r["w"] / 1000 / r["area_um2"])
            axs[0].plot(0.5 * (e[1:] + e[:-1]), h / 3.0, color=col, lw=lw, alpha=a)
            rb = np.linspace(-0.1, 1.1, 37)
            h, e = np.histogram(r["z"] / r["D"], bins=rb, weights=r["w"])
            axs[1].plot(0.5 * (e[1:] + e[:-1]), h / h.sum() / (rb[1] - rb[0]), color=col, lw=lw, alpha=a)
            h, e = np.histogram(r["tilt"], bins=np.arange(0, 91, 5), density=True)
            axs[2].plot(0.5 * (e[1:] + e[:-1]), h, color=col, lw=lw, alpha=a)
        axs[0].set_xlabel("depth below the top fibril layer (nm)")
        axs[0].set_ylabel("length / area / depth (µm µm⁻² nm⁻¹)")
        axs[0].set_xlim(-10, 200)
        axs[1].set_xlabel("depth / visible depth D_vis")
        axs[1].set_ylabel("length fraction density")
        axs[1].axhline(1.0, color="grey", lw=0.6, ls=PL.DASH_THEORY)
        axs[2].set_xlabel("tilt against image plane (deg)")
        axs[2].set_ylabel("density")
        fig.tight_layout()
        PL.save(fig, out / "depth_occupancy_and_tilt.png")
    return res


def network_statistics(out, names, contact_factor=1.5, arm_nm=5.0, edge_nm=20.0):
    """Network measures per image from the reconstructed rods (depth scale with the user's thickness d):
    density (slab and core = middle half of D_vis), segment length, connectivity in 3D.
    An end of a rod is 'connected' if another rod passes within contact_factor * d in 3D (lateral and
    depth); ends within edge_nm of the image border are not counted. Connected ends that touch each
    other form one node; a rod body touched by an end adds 2 to the degree of that node (T-junction).
    X crossings (both rods continue >= arm_nm) are 'touching' if their depth difference <= contact_factor * d."""
    from scipy.spatial import cKDTree
    d = C.RECON_FIBRIL_THICKNESS_NM
    rc = contact_factor * d
    res = {}
    for n in names:
        rl, s = rod_depth_lines(out / n)
        px = s["pixel_nm"]
        H, W = s["shape"][0] * px, s["shape"][1] * px
        f = d / (s.get("thickness_assumed_nm") or s["thickness_nm"])
        Dv = s["visible_depth_nm"] * f
        # resample every rod at 0.5 nm: x, y (nm), depth, rod id, arc position
        P, Z, ID, A, Ls = [], [], [], [], []
        for k, (v, dep, L) in enumerate(rl):
            xy = v * px
            a = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(xy, axis=0).T))])
            t = np.arange(0, a[-1] + 1e-9, 0.5)
            P.append(np.column_stack([np.interp(t, a, xy[:, 0]), np.interp(t, a, xy[:, 1])]))
            Z.append(np.interp(t, a, dep)); ID.append(np.full(len(t), k)); A.append(t); Ls.append(a[-1])
        P, Z, ID, A, Ls = np.vstack(P), np.concatenate(Z), np.concatenate(ID), np.concatenate(A), np.array(Ls)
        tree = cKDTree(P)
        area = H * W / 1e6                                   # um^2
        V = area * Dv / 1000                                 # um^3
        L_tot = Ls.sum() / 1000
        core = (Z >= 0.25 * Dv) & (Z < 0.75 * Dv)
        L_core = core.sum() * 0.5 / 1000
        rho = L_tot / V
        rho_core = L_core / (area * 0.5 * Dv / 1000)
        # ends
        ends, n_free, n_conn, deg_extra = [], 0, 0, {}
        conn_end_pts = []
        for k in range(len(rl)):
            sel = np.nonzero(ID == k)[0]
            for e in (sel[0], sel[-1]):
                x, y = P[e]
                if min(x, y, W - x, H - y) < edge_nm:
                    continue
                cand = [j for j in tree.query_ball_point(P[e], rc) if ID[j] != k and abs(Z[j] - Z[e]) <= rc]
                if cand:
                    n_conn += 1
                    conn_end_pts.append(P[e])
                    j = min(cand, key=lambda j: np.hypot(*(P[j] - P[e])))
                    other = ID[j]
                    at_end = min(A[j], Ls[other] - A[j]) <= rc
                    if not at_end:
                        deg_extra[(other, round(A[j] / rc))] = 1
                else:
                    n_free += 1
        # nodes: cluster connected end points within rc; degree = ends in cluster (+2 if it touches a body)
        nodes_deg = []
        if conn_end_pts:
            ce = np.array(conn_end_pts)
            parent = list(range(len(ce)))

            def find(i):
                while parent[i] != i:
                    parent[i] = parent[parent[i]]
                    i = parent[i]
                return i
            for i, j in cKDTree(ce).query_pairs(rc):
                parent[find(j)] = find(i)
            groups = {}
            for i in range(len(ce)):
                groups.setdefault(find(i), []).append(i)
            for g in groups.values():
                deg = len(g)
                if deg == 1:
                    deg += 2                                  # an end touching a rod body: T junction
                nodes_deg.append(deg)
        nodes_deg = np.array(nodes_deg)
        # X crossings with depth difference
        pairs = tree.query_pairs(0.4, output_type="ndarray")
        pairs = pairs[ID[pairs[:, 0]] != ID[pairs[:, 1]]]
        seen, dz = set(), []
        for a_, b_ in pairs:
            key = (min(ID[a_], ID[b_]), max(ID[a_], ID[b_]))
            if key in seen:
                continue
            if min(A[a_], Ls[ID[a_]] - A[a_]) < arm_nm or min(A[b_], Ls[ID[b_]] - A[b_]) < arm_nm:
                continue
            seen.add(key)
            dz.append(abs(Z[a_] - Z[b_]))
        dz = np.array(dz)
        res[n] = {"signal": s["signal"], "pixel_nm": px, "D_vis_nm": Dv, "rho_L": rho, "phi": rho * 1e-6 * np.pi * (d / 2) ** 2,
                  "rho_L_core": rho_core, "phi_core": rho_core * 1e-6 * np.pi * (d / 2) ** 2, "mesh_nm": (rho * 1e-6) ** -0.5,
                  "mesh_core_nm": (rho_core * 1e-6) ** -0.5, "segment_length_median_nm": float(np.median(Ls)),
                  "segment_length_mean_nm": float(Ls.mean()), "fibril_length_median_nm": s["fibril_length_median_nm"],
                  "fibril_length_p90_nm": s["fibril_length_p90_nm"], "Lp3d_nm": s.get("Lp3d_nm"), "Lp2d_nm": s.get("Lp2d_nm"),
                  "ends_connected_fraction": n_conn / max(n_conn + n_free, 1), "nodes_per_um3": len(nodes_deg) / V,
                  "node_degree_mean": float(nodes_deg.mean()) if len(nodes_deg) else np.nan,
                  "x_crossings_per_um3": len(dz) / V, "x_touching_fraction": float(np.mean(dz <= rc)) if len(dz) else np.nan,
                  "contacts_per_um_fibre": (len(nodes_deg) + np.sum(dz <= rc)) / max(L_tot, 1e-9)}
    return res


def connectivity(out, names, factors=(1.0, 1.5, 2.0)):
    """Connected parts of the reconstructed network: rods are joined when any of their points come closer
    than factor x thickness in 3D (lateral and depth). Returns per image and factor: number of parts,
    length share of the largest part, number of isolated rods."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    from scipy.spatial import cKDTree
    d = C.RECON_FIBRIL_THICKNESS_NM
    res = {}
    for n in names:
        rl, s = rod_depth_lines(out / n)
        px = s["pixel_nm"]
        pts, ids, Ls = [], [], []
        for k, (v, dep, L) in enumerate(rl):
            xy = v * px
            a = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(xy, axis=0).T))])
            t = np.arange(0, a[-1] + 1e-9, 1.0)
            pts.append(np.column_stack([np.interp(t, a, xy[:, 0]), np.interp(t, a, xy[:, 1]), np.interp(t, a, dep)]))
            ids.append(np.full(len(t), k))
            Ls.append(L)
        P, I, Ls = np.vstack(pts), np.concatenate(ids), np.array(Ls)
        tree = cKDTree(P)
        res[n] = {}
        for fac in factors:
            pr = tree.query_pairs(fac * d, output_type="ndarray")
            pr = pr[I[pr[:, 0]] != I[pr[:, 1]]]
            A = coo_matrix((np.ones(len(pr)), (I[pr[:, 0]], I[pr[:, 1]])), shape=(len(rl), len(rl)))
            nc, lab = connected_components(A, directed=False)
            Lc = np.bincount(lab, weights=Ls)
            res[n][str(fac)] = {"parts": int(nc), "largest_share": float(Lc.max() / Ls.sum()),
                                "isolated_rods": int(np.sum(np.bincount(lab) == 1)), "n_rods": len(rl)}
    return res
