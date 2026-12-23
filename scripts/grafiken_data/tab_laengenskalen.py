"""
Length-scale table (user, 2026-12-07): "Tabelle (optional zusätzlich Grafik auf log-Achse): alle Längenskalen nebeneinander – Amsden-ξ aus
SPT, FRAP, ξ_rheo, CPD-Porengröße, 3D-Kennwerte, Lyo-Poren; jeweils nativ oder getrocknet, Konzentration. Zeigt: Die nativen Methoden
liegen bei einigen zehn Nanometern, Lyo um etwa drei Größenordnungen darüber, CPD dazwischen geschrumpft."

Every value is read from an existing result (read-only), nothing is fitted anew except the FRAP single-point xi:
  Amsden xi, SPT     the user's _fit_xi (MSD_Deff_over_D0_vs_Size_20mg_Amsden.py, imported read-only) over the measured D_eff/D0 of
                     the 35 and 50 nm particles (GD_SPT_SIZE_DATA of the SPT chapter, DLS radii; user 2026-12-09), r_f =
                     GD_AMSDEN_RF_NM (5 nm, user 2026-12-09; gives xi = 22.0 nm as in the SPT chapter); range = single-point xi of the two particles (_xi_single_point)
  Amsden xi, FRAP    the user's _xi_single_point with D_eff/D0 of FRAP_RESULT (mean, range = 95 % CI), r_f = GD_AMSDEN_RF_NM,
                     probe diameter GD_FRAP_PROBE_D_NM (user, 2026-12-08), gel concentration GD_FRAP_CONC_MG_ML = 25 mg/mL
                     (user, 2026-12-10, as the Abb27 caption; FRAP measurements.csv lists 20 mg/mL)
  xi_rheo            RHEO_DIR/table4_mesh_size.csv (affine mesh size, pooled < 10 d, range = 95 % CI)
  rheology pores     RHEO_DIR/table3d_pore_size_combined.csv: cavity diameter (throat left out, user 2026-12-22) of the lattice models (value = simple cubic,
                     range = smallest to largest of the three lattices)
  CPD 2D             d_EDM of abb_sem2_verhaeltnis.csv (current HyPoPy, edge-corrected; value = mean of both thresholds, range =
                     restrictive to loose); run abb_sem2_porengroessen_20_42.py first
  3D (CPD structure) pore size = HyPoPy d_EDM in 3D with walls of poren_3d_waende.csv (figure 4.22; user 2026-12-22, before: cavity)
                     and, from tab_3d_kennwerte.csv, the mesh size (throat left out, user 2026-12-22) (Amsden xi of the simulated long-time diffusion, r_f =
                     GD_AMSDEN_RF_NM, as the SPT xi; user 2026-12-08, no longer L_V^-1/2) of the native networks (lambda = 1) of all reconstructions,
                     20 mg/mL (C.NET_IMAGES, pipeline C.RECON_PIPELINE) and 42 mg/mL (GD_RECON_IMAGES_42 <= GD_MAX_PIXEL_NM, V1 archive),
                     BSE and SE images separately (SIGNALS; user, 2026-12-10: "BSE - SE getrennt auswerten"); value = mean over the
                     reconstructions of a group, range = smallest to largest; Amsden xi (20 mg/mL only): one fit to the mean D_eff/D0 of
                     the diffusing tracers of the group, range = ± fit error (range_meaning); run tab_3d_kennwerte.py first. The expanded state (lambda 1.3) is in abb_laengenskalen_streckung.
  Lyo                d_EDM with HyPoPy's edge correction (abb_sem4_abb41_bildfelder.csv, run abb_sem4_abb41_randkorrektur.py
                     first; user 2026-12-08); fields with QC "ok"; value = mean of the thresholds, range = restrictive to loose
User, 2026-12-08: in 3D only cavity and throat ("Neck und Pore Bodies ... benötigt man nicht") and the mesh size; local thickness of the
SEM images left out ("unwichtig, Local Thickness in 2D und 3D mit reinzunehmen"); 42 mg/mL shown as well.
Kinds: "diameter" = pore diameter, "mesh size" = fibril spacing (affine, rheology), "Amsden xi" = mesh parameter of the obstruction
model, a radius-like length (it stands next to the particle radius in the model).
Output GD_OUT/03_Laengenskalen: tab_laengenskalen.csv | .tex, abb_laengenskalen.pdf + abb_laengenskalen.csv (log axis, full width), sidecar .json.

Run from file: scripts/grafiken_data/tab_laengenskalen.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import _common as K  # noqa: E402

C, PL, plt = K.C, K.PL, K.plt
RHEO_DIR = C.OUTPUT_ROOT.parent / "Rheology"                               # from Hydrogel-Data-Analysis Rheology (read-only)
FRAP_RESULT = C.OUTPUT_ROOT.parent / "FRAP" / "frap_deff_d0_vs_depth.json"  # from Hydrogel-Data-Analysis FRAP (read-only)
COLUMNS = ["Group", "Method", "Quantity", "Kind", "State", "Concentration (mg/mL)", "Value (nm)", "Range low (nm)", "Range high (nm)",
           "Range meaning", "Source"]


def amsden():
    from hydrosim import transport_analysis as TA
    return TA.user_amsden()


SPT_FRAP_DEZ = (Path(r"E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Auswertung_Dez")
                / "Amsden_SPT_FRAP" / "abb_amsden_spt_frap_daten.csv")   # current SPT and FRAP points of the Data chapter (2026-12-17)


def spt_measured():
    """SPT D_eff/D0 of the Data chapter (user 2026-12-22: "ja" to taking the values of the SPT chapter): the two points of
    C.GD_SPT_FIGURE_PKL (scripts/auswertung_dez/_spt_pkl.table, as figures 4.7 and amsden_3d): DLS diameter, D_eff/D0, error.
    Before 2026-12-22: GD_SPT_SIZE_DATA (xi 22.0 nm)."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "auswertung_dez"))
    import _spt_pkl as SP
    t = SP.table()
    return tuple(t[c].to_numpy(float) for c in ("dls_diameter_nm", "deff_over_d0", "deff_over_d0_err")), SP.amsden_fit(t)


def frap_measured():
    """FRAP D_eff/D0 of the Data chapter (150 kDa dextran, 25 mg/mL, Kang 2012 analysis, 11 QC-passed measurements; SPT_FRAP_DEZ row
    "FRAP"): mean and the 95 % CI of the mean (t distribution, n - 1 degrees of freedom). Before 2026-12-22: frap_deff_d0_vs_depth.json
    (0.902)."""
    from scipy import stats
    t = pd.read_csv(SPT_FRAP_DEZ, encoding="utf-8-sig")
    r = t[t["method"].astype(str).str.startswith("FRAP")].iloc[0]
    m, sd, n = float(r["deff_over_d0"]), float(r["deff_over_d0_err"]), int(r["n_files"])
    h = stats.t.ppf(0.975, n - 1) * sd / np.sqrt(n)
    return np.array([m, m - h, min(m + h, 1.0 - 1e-9)]), n


def native_rows():
    (d, y, e), fit = spt_measured()
    rf = C.GD_AMSDEN_RF_NM
    A = amsden()
    r_s = d / 2
    xi, xi_err = fit["xi_nm"], fit["xi_err_nm"]
    xi1 = np.asarray(A._xi_single_point(r_s, y, rf), float)
    rows = [("Native", "SPT (35 + 50 nm), Amsden fit", "Amsden ξ", "Amsden xi", "native", 20, xi, xi1.min(), xi1.max(),
             "single-point ξ of the two particles", f"spt_figure_data.pkl (SPT chapter, figure 4.7 fit), r_f = {fit['r_f_nm']:g} nm "
             f"(ξ ± {xi_err:.1f} nm)")]
    y, n_frap = frap_measured()
    d_probe = C.GD_FRAP_PROBE_D_NM
    xf = np.asarray(A._xi_single_point(np.full(3, d_probe / 2), y, rf), float)
    rows.append(("Native", f"FRAP (150 kDa dextran, d = {d_probe:g} nm), Amsden single point", "Amsden ξ", "Amsden xi", "native",
                 C.GD_FRAP_CONC_MG_ML, xf[0], min(xf[1:]), max(xf[1:]), f"95 % CI of the mean D_eff/D0 ({n_frap} measurements)",
                 f"Auswertung_Dez/Amsden_SPT_FRAP (D_eff/D0 {y[0]:.3f}), r_f = {rf:g} nm"))
    rh = pd.read_csv(RHEO_DIR / "table4_mesh_size.csv", encoding="utf-8-sig")
    p = rh[rh["level"].astype(str).str.startswith("pooled")].iloc[0]
    rows.append(("Native", "Rheology, affine network", "ξ_rheo", "mesh size", "native", 20, p["xi_affine_nm"], p["95 % CI low (nm)"],
                 p["95 % CI high (nm)"], "95 % CI (pooled < 10 d)", "Rheology/table4_mesh_size.csv"))
    pc = pd.read_csv(RHEO_DIR / "table3d_pore_size_combined.csv", encoding="utf-8-sig").set_index("lattice")
    for col, q in (("cavity diameter (nm)", "Cavity"),):       # throat left out (user, 2026-12-22: "für die Längenskalen ist Throat nicht mehr wichtig")
        rows.append(("Native", "Rheology, lattice models", f"{q} (from G')", "diameter", "native", 20, pc.loc["simple cubic", col],
                     pc[col].min(), pc[col].max(), "diamond / simple cubic / bcc lattice", "Rheology/table3d_pore_size_combined.csv"))
    return rows


def cpd_rows():
    r = pd.read_csv(K.folder("sem") / "abb_sem2_verhaeltnis.csv", encoding="utf-8-sig").set_index("quantity")
    rows = []
    for c in (20, 42):
        for name, lab in (("HyPoPy d_EDM", "d_EDM"),):           # local thickness left out (user, 2026-12-08)
            mean = r.loc[f"{name}, mean of thresholds", f"mean_{c}_nm"]
            lo, hi = r.loc[f"{name}, restrictive", f"mean_{c}_nm"], r.loc[f"{name}, loose", f"mean_{c}_nm"]
            rows.append(("CPD 2D", "SEM (CPD), HyPoPy", lab, "diameter", "dried (CPD)", c, mean, lo, hi,
                         "restrictive to loose threshold", "01_SEM_Praeparation/abb_sem2_verhaeltnis.csv"))
    return rows


RECON_QUANTITIES = (("amsden_xi_nm", "Amsden ξ (simulated diffusion)", "Amsden xi"),)   # throat left out (user, 2026-12-22: "Der Wert
                    # kommt raus"); the 3D pore size is the HyPoPy d_EDM of the reconstruction (pore_rows), not the cavity (user 2026-12-22)
PORES_3D = (Path(r"E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data\Auswertung_Dez")
            / "Netzwerke_3D" / "Poren_Waende" / "poren_3d_waende.csv")   # scripts/auswertung_dez/poren_3d_waende.py (figure 4.22)
D_EDM_3D_LABEL = "d_EDM (3D)"


def pore_rows():
    """3D pore size of the reconstructions (user, 2026-12-22: "Alle Cavity werte sollen mit Hypopy berechnet werden (d_EDM)"):
    HyPoPy d_EDM in 3D with walls, central column (poren_3d_waende.csv, the values of figure 4.22), mean over the networks per
    concentration and image signal, range = smallest to largest."""
    from hydrosim.recon import netzwerke as NW
    t = pd.read_csv(PORES_3D, encoding="utf-8-sig")
    t["signal"] = [NW.v1_summary(i).get("signal") for i in t["image"]]
    rows = []
    for c in (20, 42):
        for sig in SIGNALS:
            v = t[(t["conc_mg_ml"] == c) & (t["signal"] == sig)]["d_EDM_3D_nm"]
            if v.empty:
                continue
            rows.append(("3D", recon_method(sig, len(v)), D_EDM_3D_LABEL, "diameter", "dried (CPD)", c, float(v.mean()), float(v.min()),
                         float(v.max()), f"smallest to largest of {len(v)} reconstructions", "Auswertung_Dez/Netzwerke_3D/Poren_Waende/poren_3d_waende"))
    return rows


def range_meaning(quantity, n):
    """Meaning of the range of a 3D row of tab_3d_kennwerte (Amsden xi: one fit over the mean D_eff/D0 of n networks)."""
    if quantity == "amsden_xi_nm":
        return f"± fit error (fit of the mean D_eff/D0 of {n} reconstructions)"
    return f"smallest to largest of {n} reconstructions"


def recon_summary():
    return pd.read_csv(K.folder("scales") / "tab_3d_kennwerte.csv", encoding="utf-8-sig")


SIGNALS = ("BSE", "SE")   # decided by user, 2026-12-10 ("BSE - SE GEtrennt auswerten"): 3D rows per detector signal of the SEM image


def recon_method(signal, n):
    return f"3D reconstructions (CPD structure, {signal} images, n = {n})"


def signal_of(method):
    """Detector signal of a 3D row from its Method text (recon_method); None for other rows."""
    for s in SIGNALS:
        if f"{s} images" in method:
            return s
    return None


def recon_rows(lam=1.0):
    """3D key values of the networks at lambda per concentration and image signal (mean over the networks of the group, range =
    smallest to largest; Amsden xi: fit over the networks of the group with complete diffusion)."""
    k = recon_summary()
    k = k[((k["lambda"] - lam).abs() < 1e-9)]
    src = "03_Laengenskalen/tab_3d_kennwerte"
    rows = []
    for c in (20, 42):
        for sig in SIGNALS:
            for q, label, kind in RECON_QUANTITIES:
                r = k[(k["images"] == sig) & (k["quantity"] == q) & (k["concentration_mg_ml"] == c)]
                if r.empty:
                    continue
                r = r.iloc[0]
                rows.append(("3D", recon_method(sig, int(r["n"])), label, kind,
                             "dried (CPD)" if lam == 1 else f"dried (CPD), expanded x{lam:g}", c, float(r["mean"]), float(r["min"]),
                             float(r["max"]), range_meaning(q, int(r["n"])), src))
    return rows


def lyo_rows():
    fl = pd.read_csv(K.folder("sem") / "abb_sem4_abb41_bildfelder.csv", encoding="utf-8-sig")
    lyo = fl[fl["Gruppe"].str.startswith("Lyo")]
    conc = int(str(lyo["Gruppe"].iloc[0]).split()[1])
    src = f"01_SEM_Praeparation/abb_sem4_abb41_bildfelder.csv (edge-corrected d_EDM), {len(lyo)} fields QC ok"
    return [("Lyo", "SEM (Lyo), HyPoPy", "d_EDM", "diameter", "dried (Lyo)", conc, lyo["d_nm"].mean(), lyo["d_restriktiv_nm"].mean(),
             lyo["d_lose_nm"].mean(), "restrictive to loose threshold", src)]


HEIGHT_IN = 4.2                    # PROPOSED: 10 rows (3D per concentration and BSE / SE); 3.6 in with 8 rows
GROUP_COLOR = {"Native": K.NATIVE, "CPD 2D": K.DRIED, "3D": K.DRIED, "Lyo": K.DRIED}
GROUP_TEXT = {"Native": "native", "CPD 2D": "CPD, 2D", "3D": "CPD, 3D", "Lyo": "Lyo"}
# marker = kind of length (user, 2026-12-08: "Mesh Size als Quadrat ..., Cavity als Kreis und Throat als Dreieck"), drawn slightly
# offset inside the row of a method so that every range stays visible
KIND_MARKER = {"mesh": "s", "cavity": "o", "throat": "^"}
KIND_OFFSET = {"mesh": 0.22, "cavity": 0.0, "throat": -0.22}
KIND_LABEL = {"mesh": r"Mesh size ($\xi$)", "cavity": r"Cavity / pore diameter ($d_\mathrm{EDM}$)", "throat": "Throat"}


def kind_of(r):
    """Marker kind of a table row: mesh size (Amsden xi of SPT, FRAP and the simulated diffusion, xi_rheo), throat, or cavity / pore diameter (cavity, d_EDM)."""
    if r["Kind"] in ("mesh size", "Amsden xi"):
        return "mesh"
    return "throat" if r["Quantity"].startswith("Throat") else "cavity"


def row_label(r):
    m = r["Method"]
    if m.startswith("SPT"):
        return r"SPT (Amsden $\xi$)"
    if m.startswith("FRAP"):
        return rf"FRAP, {int(r['Concentration (mg/mL)'])} mg/mL (Amsden $\xi$)"
    if m.startswith("Rheology"):
        return "Rheology"
    if r["Group"] == "3D":
        return f"3D, {int(r['Concentration (mg/mL)'])} mg/mL, {signal_of(m)}"
    return f"SEM, {int(r['Concentration (mg/mL)'])} mg/mL"


def scale_plot(df, path, height, ref=None, note=None, legend_x=0.62):
    """Rows = (group, method row label); per row one marker per kind (KIND_MARKER, KIND_OFFSET) with its range.
    df needs Group, Row, kind, Value (nm), Range low (nm), Range high (nm). ref: (value, label) of a vertical reference line."""
    from matplotlib.lines import Line2D
    keys = list(dict.fromkeys(zip(df["Group"], df["Row"])))
    y, pos, gap, prev = [], {}, 0.0, None
    for i, (g, lab) in enumerate(keys):
        if prev is not None and g != prev:
            gap += 0.6
        pos[(g, lab)] = -(i + gap)
        prev = g
    with PL.style():
        fig, ax = plt.subplots(figsize=(PL.WIDTH["full"], height))
        if ref is not None:
            ax.axvline(ref[0], color=K.NATIVE[1], lw=0.8, ls=":", zorder=0)
        for r in df.itertuples(index=False):
            col = GROUP_COLOR[r.Group]
            yi = pos[(r.Group, r.Row)] + KIND_OFFSET[r.kind]
            v, lo, hi = getattr(r, "_6"), getattr(r, "_7"), getattr(r, "_8")
            if np.isfinite(lo):
                ax.plot([lo, hi], [yi, yi], color=col[1], lw=1.1, solid_capstyle="butt", zorder=2)
            ax.plot(v, yi, KIND_MARKER[r.kind], ms=5, color=col[0], mec=col[1], mew=0.8, zorder=3)
        ys = np.array(list(pos.values()))
        ax.set_yticks(ys, [lab for _, lab in keys], fontsize=7)
        ax.tick_params(axis="y", length=0)
        ax.set_xscale("log")
        ax.set_xlim(1, 3e4)                     # log axis from 1 nm (user, 2026-12-08)
        ax.set_xlabel("Length (nm)")
        ax.set_ylim(ys.min() - 0.7, ys.max() + 0.7)
        for g in dict.fromkeys(df["Group"]):
            yy = np.array([pos[k] for k in keys if k[0] == g])
            ax.axhspan(yy.min() - 0.5, yy.max() + 0.5, color=GROUP_COLOR[g][0], alpha=0.07, lw=0)
            ax.text(2.6e4, yy.mean(), GROUP_TEXT[g], ha="right", va="center", fontsize=8, color=GROUP_COLOR[g][1], fontweight="bold")
        if note is not None:
            ax.text(note[0], pos[note[1]], note[2], ha="right", va="center", fontsize=7, color="0.35")
        hs = [Line2D([], [], ls="", marker=KIND_MARKER[k], color="0.55", mec="0.3", ms=5, label=KIND_LABEL[k])
              for k in KIND_MARKER if k in set(df["kind"])]
        hs.append(Line2D([], [], color="0.4", lw=1.1, label="range (see table)"))
        if ref is not None:
            hs.append(Line2D([], [], color=K.NATIVE[1], lw=0.8, ls=":", label=ref[1]))
        ax.legend(handles=hs, loc="center", bbox_to_anchor=(legend_x, 0.5), ncol=1, fontsize=7, handlelength=1.4)
        K.save_plot(fig, path)


def with_rows(df):
    df = df.copy()
    df["Row"] = [row_label(r) for _, r in df.iterrows()]
    df["kind"] = [kind_of(r) for _, r in df.iterrows()]
    return df


def plot(df, f):
    d = with_rows(df)
    nat = df.loc[df["Group"] == "Native", "Value (nm)"]
    lyo = d[d["Group"] == "Lyo"]
    fac = lyo["Value (nm)"].mean() / nat.median()
    scale_plot(d, f / "abb_laengenskalen", HEIGHT_IN,
               note=(lyo["Value (nm)"].mean() / 1.6, ("Lyo", lyo["Row"].iloc[0]), f"×{fac:.0f} vs. native median"))
    d.to_csv(f / "abb_laengenskalen.csv", index=False, encoding="utf-8-sig")   # same stem as the figure (user rule 2026-12-22)
    print(f"  data   {f / 'abb_laengenskalen.csv'}")
    return fac


def main():
    print("Length-scale table: native and dried length scales")
    nat = native_rows()
    df = pd.DataFrame(nat + cpd_rows() + pore_rows() + recon_rows() + lyo_rows(), columns=COLUMNS)
    df["Concentration (mg/mL)"] = df["Concentration (mg/mL)"].astype(int)
    f = K.folder("scales")
    fac = plot(df, f)
    K.write_data(df, f / "tab_laengenskalen", "Length scales of the gel (20 and 42 mg/mL): native methods and dried preparations",
                 ["Amsden xi is a radius-like model parameter (next to the particle radius in exp(-pi ((r_s + r_f) / (xi + 2 r_f))^2)); "
                  "diameters and mesh sizes are not directly comparable with it.",
                  "CPD 2D and Lyo d_EDM: HyPoPy with edge correction (user, 2026-12-08). 3D: pore size = HyPoPy d_EDM in 3D with walls "
                  "(poren_3d_waende, figure 4.22), Amsden ξ = fit of the simulated long-time D/D0 "
                  f"of the particles 12-70 nm, {C.GD_LONG_T_SIM_S:g} s, all tracers, 9 networks (tab_3d_kennwerte).",
                  f"Amsden r_f = {C.GD_AMSDEN_RF_NM:g} nm (user, 2026-12-09); FRAP probe d = {C.GD_FRAP_PROBE_D_NM:g} nm, gel "
                  f"{C.GD_FRAP_CONC_MG_ML} mg/mL (user, 2026-12-10). 3D rows per image signal (BSE / SE, user 2026-12-10). "
                  "Sources in tab_laengenskalen.py."])
    tex = ["\\begin{tabular}{@{}llllrr@{}}", "\\toprule",
           "Method & Quantity & State & $c$ (mg/mL) & Value (nm) & Range (nm) \\\\", "\\midrule"]
    for r in df.itertuples(index=False):
        rng = f"{r[7]:.0f}--{r[8]:.0f}" if np.isfinite(r[7]) else ""
        tex.append(" & ".join([r.Method.replace("ξ", "$\\xi$"), r.Quantity.replace("ξ", "$\\xi$").replace("_rheo", "$_\\mathrm{rheo}$"),
                               r.State, str(r[5]), f"{r[6]:.0f}", rng]) + " \\\\")
    tex += ["\\bottomrule", "\\end{tabular}"]
    (f / "tab_laengenskalen.tex").write_text("\n".join(tex), encoding="utf-8")
    K.sidecar(f / "tab_laengenskalen", {"rows": df.to_dict(orient="records"), "lyo_over_native_median": fac})
    print(df[["Method", "Quantity", "Concentration (mg/mL)", "Value (nm)", "Range low (nm)", "Range high (nm)"]].to_string())
    print(f"  Lyo / native median: {fac:.0f}x ({np.log10(fac):.1f} orders of magnitude)")


if __name__ == "__main__":
    main()
