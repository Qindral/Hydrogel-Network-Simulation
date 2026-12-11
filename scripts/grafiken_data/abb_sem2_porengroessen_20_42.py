"""
SEM figure 2 (user, 2026-12-07): "Porengrößenverteilungen (Ogston, HyPoPy, beide Schwellen) für CPD 20 und 42 mg/mL, dazu Verhältnis
42/20 gemessen gegen erwartet (Faktor 0,58–0,69). Zeigt: Das höher konzentrierte Gel hat größere Poren, entgegen der Erwartung, also ein
Präparationsartefakt."

Reading of the request (Methods.tex, sec. HyPoPy): "Ogston" = the free-distance distribution of Ogston (1958) measured in the image, i.e.
the distance E of every pore pixel to the nearest wall (Euclidean distance map, HyPoPy's edge-corrected wall distance); "HyPoPy" = the
pore diameter d_EDM = 6 <E> of each image field. Both at the loose and the restrictive threshold.

Data (read-only): the dissertation HyPoPy run GD_HYPOPY_RUN (= Abb41; per-image thresholds and preprocessing in
Zusammenfassung_unthresholded.csv, per-field values in Porengroesse_pro_Bildfeld.csv). Images: every CPD image with QC "ok" of 20 and
42 mg/mL with pixel size <= GD_MAX_PIXEL_NM (user, 2026-12-10: "keine SEM-Bilder ... MPP von über 2 Nanometern"; left out: 20 mg/mL
80kx_016, 42 mg/mL 100kx_001/002/004/007, i.e. fields 18, 19, 22, 24). For each image and threshold the cleaned pore mask is
recomputed with HyPoPy's own functions (batch_unthresholded.prepare_processed, pore_mask; hypopy_publication.edge_correction.wall_distance on the EDM) -- no re-implementation; 6 <E> of every image is checked
against the stored HyPoPy value (column d_lose_nm / d_restriktiv_nm of its field).
Pooling: every image field (duplicate scans merged by HyPoPy) has the same total weight; the images of one field share it.
Model curve: Ogston's result for random straight lines in 2D, P(E > r) = exp(-2 L_A r), with L_A = 1 / (2 <E>) of the pooled data
(Methods.tex, fig. theo:ogston_edm) -- shown only for orientation, not fitted to the shape.
Shown as Ogston's survival function P(E > r) (log scale), pooled with equal weight per field; histograms in the data tables.
Ratio 42/20: mean over fields of each concentration, error = standard errors of both means propagated; quantities d_EDM (HyPoPy) and
local thickness (HyPoPy comparison method) per threshold and for the reported mean of both thresholds; expected band GD_EXPECTED_RATIO_42_20.
Note: the stored values of GD_HYPOPY_RUN (Abb41, discussion: 38.8 / 59.8 nm) were computed before HyPoPy's edge correction
(2026-11-20, wall distance = EDM - 0.5 px); this script uses current HyPoPy (6 <E> is smaller by 3 px) and lists the stored values
beside it. Local thickness is unchanged in HyPoPy since 2026-10-16 and is taken from the stored run.

Output GD_OUT/01_SEM_Praeparation: abb_sem2_porengroessen_20_42.pdf (full width, 3 panels) and the data tables
abb_sem2_bilder (per image), abb_sem2_bildfelder (per field), abb_sem2_verteilungen (P(E > r)), abb_sem2_histogramme,
abb_sem2_verhaeltnis (ratios), each .csv + .pdf; sidecar .json.

Run from file: scripts/grafiken_data/abb_sem2_porengroessen_20_42.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy import ndimage as ndi  # noqa: E402

import _common as K  # noqa: E402

C, PL, plt = K.C, K.PL, K.plt
THRESHOLDS = ("lose", "restriktiv")
CONCS = (20, 42)


def field_of(fields, image):
    for _, f in fields.iterrows():
        if Path(image).name in [s.strip() for s in str(f["Bilder"]).split("+")]:
            return f
    raise KeyError(image)


def free_distances(row):
    """Edge-corrected wall distance E (nm) of every pore pixel of one image at both thresholds (HyPoPy functions)."""
    from hydrosim import hypopy_bridge as hb
    from hypopy_publication.edge_correction import wall_distance
    path = K.sem_path(row["Bild"])
    image = hb.batch_unthresholded.prepare_processed(path, row)
    px_nm = float(row["pixel_size_nm"])
    out = {}
    for cat, thr in zip(THRESHOLDS, (row["low"], row["high"])):
        mask = hb.batch_unthresholded.pore_mask(image, thr, bool(row["pores_bright"]))
        E = wall_distance(ndi.distance_transform_edt(mask))[mask]
        out[cat] = E[E > 0] * px_nm
    return out


def collect():
    summ = K.hypopy_summary()
    fields = K.cpd_fields_within_limit(K.hypopy_fields())
    rows, samples = [], {(c, t): [] for c in CONCS for t in THRESHOLDS}
    sel = summ[(summ["Gruppe"] == "CPT") & (summ["QC"] == "ok") & K.cpd_pixel_ok(summ["pixel_size_nm"])]
    for _, r in sel.iterrows():
        conc = int(Path(r["Bild"]).name.split("mg")[0])
        if conc not in CONCS:
            continue
        f = field_of(fields, r["Bild"])
        n_in_field = len(str(f["Bilder"]).split("+"))
        E = free_distances(r)
        for t in THRESHOLDS:
            e = E[t]
            samples[(conc, t)].append((int(f["Feld"]), e, 1.0 / n_in_field))
            rows.append({"image": Path(r["Bild"]).name, "concentration_mg_mL": conc, "field": int(f["Feld"]), "threshold": t,
                         "threshold_counts": r["low"] if t == "lose" else r["high"], "pixel_nm": r["pixel_size_nm"],
                         "pore_pixels": int(e.size), "mean_E_nm": float(e.mean()), "d_EDM_6E_nm": float(6 * e.mean()),
                         "field_d_EDM_stored_nm": float(f[f"d_{t}_nm"]),
                         "field_LT_stored_nm": float(f[f"lt_{t}_nm"])})
        print(f"  {Path(r['Bild']).name}: 6<E> loose {6 * E['lose'].mean():.1f} nm, restrictive {6 * E['restriktiv'].mean():.1f} nm")
    return pd.DataFrame(rows), samples, fields


def pooled(samples, grid):
    """Field-weighted survival function P(E > r) on grid and mean <E> (every field the same weight, its images share it)."""
    surv = np.zeros(len(grid))
    mean_num, wsum, fields = 0.0, 0.0, set()
    for fid, e, w in samples:
        es = np.sort(e)
        surv += w * (1.0 - np.searchsorted(es, grid, side="right") / es.size)
        mean_num += w * e.mean()
        wsum += w
        fields.add(fid)
    return surv / wsum, mean_num / wsum, len(fields)


def pooled_hist(samples, edges):
    h = np.zeros(len(edges) - 1)
    wsum = 0.0
    for _, e, w in samples:
        c, _ = np.histogram(e, bins=edges)
        h += w * c / e.size
        wsum += w
    return h / (wsum * np.diff(edges))


def field_table(img_df, fields):
    """Per CPD field: current HyPoPy d_EDM = 6 <E> (mean over the images of the field), stored d_EDM of GD_HYPOPY_RUN (computed before
    HyPoPy's edge correction of 2026-11-20) and stored local thickness (local_thickness.py unchanged since 2026-10-16)."""
    rows = []
    for (fid, conc), g in img_df.groupby(["field", "concentration_mg_mL"]):
        f = fields[fields["Feld"] == fid].iloc[0]
        r = {"field": fid, "concentration_mg_mL": conc, "images": str(f["Bilder"])}
        for t in THRESHOLDS:
            r[f"d_EDM_{t}_nm"] = g.loc[g["threshold"] == t, "d_EDM_6E_nm"].mean()
            r[f"d_EDM_{t}_stored_nm"] = float(f[f"d_{t}_nm"])
            r[f"LT_{t}_nm"] = float(f[f"lt_{t}_nm"])
        r["d_EDM_nm"] = 0.5 * (r["d_EDM_lose_nm"] + r["d_EDM_restriktiv_nm"])
        r["d_EDM_stored_nm"] = float(f["d_nm"])
        r["LT_nm"] = float(f["lt_nm"])
        rows.append(r)
    return pd.DataFrame(rows)


QUANTITIES = [("HyPoPy d_EDM, loose", "d_EDM_lose_nm"), ("HyPoPy d_EDM, restrictive", "d_EDM_restriktiv_nm"),
              ("HyPoPy d_EDM, mean of thresholds", "d_EDM_nm"), ("Local thickness, loose", "LT_lose_nm"),
              ("Local thickness, restrictive", "LT_restriktiv_nm"), ("Local thickness, mean of thresholds", "LT_nm"),
              ("HyPoPy d_EDM, mean, stored run (no edge correction)", "d_EDM_stored_nm")]


def ratio_rows(ft):
    out = []
    g = {c: ft[ft["concentration_mg_mL"] == c] for c in CONCS}
    for label, col in QUANTITIES:
        m = {c: g[c][col].mean() for c in CONCS}
        sd = {c: g[c][col].std(ddof=1) for c in CONCS}
        se = {c: sd[c] / np.sqrt(len(g[c])) for c in CONCS}
        r = m[42] / m[20]
        out.append({"quantity": label, "mean_20_nm": m[20], "sd_20_nm": sd[20], "n_fields_20": len(g[20]), "mean_42_nm": m[42],
                    "sd_42_nm": sd[42], "n_fields_42": len(g[42]), "ratio_42_20": r,
                    "ratio_err": r * np.hypot(se[42] / m[42], se[20] / m[20]),
                    "expected_low": C.GD_EXPECTED_RATIO_42_20[0], "expected_high": C.GD_EXPECTED_RATIO_42_20[1]})
    return pd.DataFrame(out)


def main():
    print("SEM figure 2: pore-size distributions CPD 20 / 42 mg/mL")
    img_df, samples, fields = collect()
    img_df["stored_minus_3px_nm"] = img_df["field_d_EDM_stored_nm"] - 3 * img_df["pixel_nm"]
    ft = field_table(img_df, fields)
    chk = img_df.groupby(["field", "threshold"]).agg(cur=("d_EDM_6E_nm", "mean"), sto=("field_d_EDM_stored_nm", "first"),
                                                       off=("pixel_nm", lambda v: 3 * v.mean()))
    edge_check = float(np.max(np.abs((chk["cur"] + chk["off"]) / chk["sto"] - 1)) * 100)
    emax = max(np.percentile(np.concatenate([e for _, e, _ in s]), 99.9) for s in samples.values())
    grid = np.arange(0.0, np.ceil(emax) + 0.5, 0.5)
    edges = np.arange(0.0, np.ceil(emax) + 2.5, 2.5)
    surv_df = pd.DataFrame({"r_nm": grid})
    hist_df = pd.DataFrame({"E_bin_low_nm": edges[:-1], "E_bin_high_nm": edges[1:]})
    means = {}
    for c in CONCS:
        for t in THRESHOLDS:
            sv, m, nf = pooled(samples[(c, t)], grid)
            surv_df[f"P_E_gt_r_{c}mg_{t}"] = sv
            hist_df[f"p_{c}mg_{t}_per_nm"] = pooled_hist(samples[(c, t)], edges)
            means[(c, t)] = (m, nf)
    rat = ratio_rows(ft)

    with PL.style():
        W = PL.WIDTH["full"]
        fig, axs = plt.subplots(1, 3, figsize=(W, 2.6), gridspec_kw={"width_ratios": [1, 1, 1.25]})
        for ax, t, lab in zip(axs[:2], THRESHOLDS, "AB"):
            for c in CONCS:
                base, dark = K.CONC_COLORS[c]
                sv = surv_df[f"P_E_gt_r_{c}mg_{t}"].to_numpy()
                ok = sv > 0
                ax.plot(grid[ok], sv[ok], color=dark, lw=1.2, drawstyle="steps-post", label=f"{c} mg mL$^{{-1}}$")
                m, _ = means[(c, t)]
                ax.plot(grid, np.exp(-grid / m), color=dark, lw=1.5, ls=PL.DASH_THEORY)
                d = ft.loc[ft["concentration_mg_mL"] == c, f"d_EDM_{t}_nm"].mean()
                xy = (0.05, 0.17 - 0.10 * CONCS.index(c), "left") if t == "lose" else (0.96, 0.56 - 0.10 * CONCS.index(c), "right")
                ax.text(xy[0], xy[1], f"$d_\\mathrm{{EDM}}$ = {d:.0f} nm", transform=ax.transAxes, ha=xy[2],
                        fontsize=8, color=dark)
            ax.set_yscale("log")
            ax.set_ylim(1e-3, 1.3)
            ax.set_xlim(0, 60 if t == "lose" else 40)
            PL.add_log_minor_ticks(ax, "y")
            ax.set_xlabel("Free distance $r$ (nm)")
            ax.set_title(K.THRESHOLD_LABEL[t], fontsize=9, fontweight="semibold")
            PL.panel_label(ax, lab, x=-0.30, y=1.12)
        axs[0].set_ylabel("$P(E > r)$")
        axs[0].legend(loc="upper right", handlelength=1.4)
        from matplotlib.lines import Line2D
        axs[1].legend(handles=[Line2D([], [], color="0.3", lw=1.2, label="Measured"),
                               Line2D([], [], color="0.3", lw=1.5, ls=PL.DASH_THEORY, label="Ogston, random lines")],
                      loc="lower left", handlelength=1.6)
        ax = axs[2]
        show = rat[~rat["quantity"].str.contains("stored")].reset_index(drop=True)
        lo, hi = C.GD_EXPECTED_RATIO_42_20
        y = np.arange(len(show))[::-1]
        ax.axvspan(lo, hi, color="0.85", lw=0, zorder=0)
        ax.axvline(1.0, color="k", lw=0.8, ls=PL.DASH_THEORY, zorder=1)
        ax.text(0.5 * (lo + hi), 0.5 * y.max(), "expected", ha="center", va="center", rotation=90, fontsize=8, color="0.3")
        for yi, (_, r) in zip(y, show.iterrows()):
            col = PL.SINGLE if r["quantity"].startswith("HyPoPy") else K.DRIED
            mk = "s" if "mean" in r["quantity"] else "o"
            ax.errorbar(r["ratio_42_20"], yi, xerr=r["ratio_err"], fmt=mk, color=col[1], mfc=col[0], mec=col[1], ms=4.5,
                        elinewidth=0.8, capsize=2, zorder=3)
        ax.set_yticks(y)
        ax.set_yticklabels([q.replace("HyPoPy d_EDM", "$d_\\mathrm{EDM}$").replace("Local thickness", "LT")
                            .replace(", mean of thresholds", ", mean") for q in show["quantity"]], fontsize=8)
        ax.tick_params(axis="y", which="both", right=False, left=False)
        ax.set_xlim(0.4, 2.0)
        ax.set_ylim(-0.8, y.max() + 0.6)
        ax.set_xlabel("Pore size ratio 42 / 20 mg mL$^{-1}$")
        PL.panel_label(ax, "C", x=-0.62, y=1.12)
        fig.get_layout_engine().set(w_pad=0.06)
        K.save_plot(fig, K.folder("sem") / "abb_sem2_porengroessen_20_42")

    f = K.folder("sem")
    K.write_data(img_df, f / "abb_sem2_bilder", "SEM figure 2: free distance E per CPD image (HyPoPy masks recomputed)",
                 [f"Source: {C.GD_HYPOPY_RUN} (Zusammenfassung_unthresholded.csv: thresholds, preprocessing; Porengroesse_pro_Bildfeld.csv).",
                  "E = edge-corrected wall distance (HyPoPy edge_correction.wall_distance = EDM - 0.5 px); d_EDM = 6 <E>.",
                  "field_d_EDM_stored_nm: value of the stored run (computed before HyPoPy's edge correction of 2026-11-20); "
                  f"current + 3 px reproduces it within {edge_check:.2f} %."])
    K.write_data(ft, f / "abb_sem2_bildfelder", "SEM figure 2: pore sizes per CPD image field (current HyPoPy and stored run)",
                 ["d_EDM: mean of 6<E> over the images of the field (duplicate scans merged by HyPoPy); *_stored: GD_HYPOPY_RUN "
                  "(no edge correction, values of Abb41 and of the discussion chapter); LT: stored local thickness (unchanged method)."])
    K.write_data(surv_df, f / "abb_sem2_verteilungen", "SEM figure 2: pooled free-distance distributions P(E > r) (Ogston)",
                 ["Equal weight per image field; lose = loose, restriktiv = restrictive threshold. Ogston curve in the figure: "
                  "exp(-r / <E>) = exp(-2 L_A r) of random lines in 2D."])
    K.write_data(hist_df, f / "abb_sem2_histogramme", "SEM figure 2: pooled free-distance histograms p(E)",
                 ["Equal weight per image field; bin width 2.5 nm; densities in 1/nm."])
    K.write_data(rat, f / "abb_sem2_verhaeltnis", "SEM figure 2: pore-size ratio 42 / 20 mg/mL (CPD)",
                 ["Mean over image fields; error of the ratio = standard errors of both means propagated; sd = SD over fields.",
                  f"Expected band {C.GD_EXPECTED_RATIO_42_20} decided by user 2026-12-07 (= (42/20)^-0.73 ... (42/20)^-0.5)."])
    K.sidecar(f / "abb_sem2_porengroessen_20_42", {
        "pooled_mean_E_nm": {f"{c}_{t}": means[(c, t)][0] for c in CONCS for t in THRESHOLDS},
        "n_fields": {f"{c}_{t}": means[(c, t)][1] for c in CONCS for t in THRESHOLDS},
        "ratios": rat.to_dict(orient="records"),
        "stored_run_check_max_deviation_pct_after_adding_3px": edge_check})
    print(rat[["quantity", "mean_20_nm", "mean_42_nm", "ratio_42_20", "ratio_err"]].to_string())
    print(f"  stored HyPoPy values = current + 3 px within {edge_check:.3f} %")


if __name__ == "__main__":
    main()
