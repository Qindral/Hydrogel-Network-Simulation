"""
Dissertation figure 4.22 (file abb_sem4_abb41_randkorrektur.pdf of scripts/grafiken_data/abb_sem4_abb41_randkorrektur.py): pore size
of the SEM image fields (HyPoPy, edge-corrected) beside the 3D simulation. Changes requested by the user (2026-12-17, list number 4.22):
"Local Thickness weg, neue 3D-Simulation direkt neben CPD-Messung".

SEM data exactly as the original (functions imported, nothing recomputed differently): fields with QC "ok" of GD_HYPOPY_RUN, CPD fields
above GD_MAX_PIXEL_NM left out, d_EDM = 6 <E> with HyPoPy's edge correction per image with the run's thresholds (per_image), field
value = mean over its images, d_nm = mean of both thresholds. Local thickness removed from figure and tables.
3D simulation ("neue 3D-Simulation": the Gauss Simulation = C.RECON_PIPELINE, label C.GD_DIFF_SIM_LABEL), lambda 1, of every network
of C.NET_IMAGES_CPD_20 (20 mg/mL) and C.NET_IMAGES_CPD_42 (42 mg/mL; every reconstructed CPD image since 2026-12-22; user, 2026-12-17: "simuliere mit 42 Milligramm in 3D ... fig 4.22 Auch hier
immer mit Wänden"). Quantity (user, 2026-12-17: "An sich soll nur Durchmesser EDM3D angenommen werden"; "natürlich mit Wänden ... zu
allen Seiten"): HyPoPy's EDM pore size in 3D, d_EDM,3D (factor C.HYPOPY_3D_EDM_FACTOR), of the whole reconstructed field with walls on
all six faces, measured in the central 300 nm column over the whole depth - read from poren_3d_waende.csv of
scripts/auswertung_dez/poren_3d_waende.py; figure and tables show the same value (user, 2026-12-17: "Tabellenwert und Grafikwert muss
derselbe sein ... nur mit Wänden ... Kern war nur ein Test"). One open circle per network, no mean marker (as the original).
x order: Lyo 20, CPD 20, 3D simulation 20, CPD 42, 3D simulation 42 (each simulation "direkt neben CPD-Messung").
Figure: re-implementation of HyPoPy's Abb41 layout (as the original, broken y axis with Lyo on top) following the figure rules of
2026-12-17 (_dez.py): 0.85 text width (11.05 cm), no text but the legend, legend without frame.

Output AUSWERTUNG_DEZ/SEM (file names of the original figure for LaTeX, user 2026-12-17): abb_sem4_abb41_randkorrektur.pdf,
abb_sem4_abb41_randkorrektur.csv (every point shown + case mean ± SD; user 2026-12-22), _felder.csv (per field), _netzwerke.csv (per network), _kennwerte.csv (mean +- SD per case), _caption.txt.

Run from file: scripts/auswertung_dez/abb_sem4_abb41_3d.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

import _dez as Z  # noqa: E402
import abb_sem4_abb41_randkorrektur as R4  # noqa: E402  (scripts/grafiken_data)
from hydrosim.recon import netzwerke as NW  # noqa: E402

K, C, PL, plt = Z.K, Z.C, Z.PL, Z.plt
THRESHOLDS = ("lose", "restriktiv")
SIM_CASES = {20: "3D simulation 20 mg", 42: "3D simulation 42 mg"}   # concentration (mg/mL) -> case
SIM_COLOR = K.NATIVE                       # simulation = muted category A (as the original)
SEM_COLOR = "black"                        # HyPoPy colour of the original
ORDER = ["Lyo 20 mg", "CPT 20 mg", SIM_CASES[20], "CPT 42 mg", SIM_CASES[42]]
SIM_QUANTITIES = {"d_EDM_3D_nm": "HyPoPy d_EDM,3D with walls, 300 nm column, whole depth (lambda 1)"}
STEM = "abb_sem4_abb41_randkorrektur"      # file name of the original figure (LaTeX)
SIM_JITTER, SIM_SEED = 0.12, 4             # display only, as the original


def sem_fields():
    fields = K.hypopy_fields()
    fields = K.cpd_fields_within_limit(fields[fields["QC"] == "ok"])
    img = R4.per_image(fields, K.hypopy_summary())
    fm = img.groupby("field")[[f"d_EDM_{t}_nm" for t in THRESHOLDS]].mean()
    for t in THRESHOLDS:
        fields[f"d_{t}_nm_stored"] = fields[f"d_{t}_nm"]
        fields[f"d_{t}_nm"] = fields["Feld"].map(fm[f"d_EDM_{t}_nm"])
    fields["d_nm_stored"] = fields["d_nm"]
    fields["d_nm"] = 0.5 * (fields["d_lose_nm"] + fields["d_restriktiv_nm"])
    return fields, img


def sim_networks():
    """d_EDM,3D with walls of every network (poren_3d_waende.csv of scripts/auswertung_dez/poren_3d_waende.py), 20 and 42 mg/mL."""
    from poren_3d_waende import out_folder
    f = out_folder() / "poren_3d_waende.csv"
    if not f.exists():
        raise FileNotFoundError(f"{f}: run scripts/auswertung_dez/poren_3d_waende.py first")
    sim = pd.read_csv(f, encoding="utf-8-sig")
    want = set(C.NET_IMAGES_CPD_20) | set(C.NET_IMAGES_CPD_42)          # every reconstructed CPD image (user, 2026-12-22)
    if set(sim["image"]) != want:
        raise ValueError(f"{f}: networks {sorted(set(sim['image']) ^ want)} missing or extra; rerun poren_3d_waende.py")
    sim["case"] = sim["conc_mg_ml"].map(SIM_CASES)
    return sim


def figure(fields, sim, path, col="d_EDM_3D_nm"):
    BF = R4.batch_figure()
    LAB = dict(BF.CASE_LABELS_EN) | {v: f"3D simulation\n{c} mg mL$^{{-1}}$" for c, v in SIM_CASES.items()}
    data = fields[fields.QC == "ok"]
    cases = [c for c in ORDER if c in SIM_CASES.values() or c in set(data.Gruppe)]
    upper = [c for c in cases if c.startswith("Lyo")]
    lower = [c for c in cases if not c.startswith("Lyo")]
    rng = np.random.default_rng(3)
    jit = np.random.default_rng(SIM_SEED)
    W = Z.width_in("0.85")
    with Z.style():
        fig = plt.figure(figsize=(W, W / Z.RATIO), layout="constrained")
        ax_top, ax_bot = fig.subplots(2, 1, sharex=True, height_ratios=[1, 1.35], gridspec_kw={"hspace": 0.04})
        axes = (ax_top, ax_bot)
        for i, case in enumerate(cases):
            for ax in axes:
                if case in SIM_CASES.values():
                    v = sim[sim["case"] == case][col].to_numpy()
                    ax.plot(i + jit.uniform(-SIM_JITTER, SIM_JITTER, len(v)), v, "o", mfc="none", mec=SIM_COLOR[1], **Z.MARK, zorder=2)
                    continue
                part = data[data.Gruppe == case]
                x = i - 0.1 + rng.uniform(-0.07, 0.07, len(part))
                for xi, lo, hi in zip(x, part["d_restriktiv_nm"], part["d_lose_nm"]):
                    ax.plot([xi, xi], [lo, hi], color=SEM_COLOR, lw=0.6, zorder=2)
                ax.plot(x, part["d_lose_nm"], "^", mfc="none", mec=SEM_COLOR, **Z.MARK, zorder=2)
                ax.plot(x, part["d_restriktiv_nm"], "v", mfc="none", mec=SEM_COLOR, **Z.MARK, zorder=2)
                v = part["d_nm"].dropna().to_numpy()
                ax.errorbar(i + 0.12, v.mean(), yerr=v.std(ddof=1) if len(v) > 1 else 0.0, fmt="o", color=SEM_COLOR, mfc=SEM_COLOR,
                            mec=SEM_COLOR, **Z.MARK, **Z.ERR, zorder=3)
        ax_bot.set_xticks(range(len(cases)), [LAB.get(c, c) for c in cases])
        ax_bot.set_xlim(-0.6, len(cases) - 0.4)
        ax_bot.tick_params(axis="x", which="both", top=False)
        lo_vals = np.concatenate([data[data.Gruppe.isin(lower)][["d_lose_nm", "d_restriktiv_nm"]].to_numpy(float).ravel(),
                                  sim[col].to_numpy(float)])
        ax_bot.set_ylim(0, 1.12 * np.nanmax(lo_vals))
        up = data[data.Gruppe.isin(upper)][["d_lose_nm", "d_restriktiv_nm"]].to_numpy(float)
        lo_u, hi_u = np.nanmin(up), np.nanmax(up)
        pad = 0.15 * (hi_u - lo_u)
        ax_top.set_ylim(max(0, lo_u - pad), hi_u + pad)
        ax_top.spines["bottom"].set_visible(False)
        ax_bot.spines["top"].set_visible(False)
        ax_top.tick_params(axis="x", which="both", bottom=False, top=False, labelbottom=False)
        d = 0.012
        for ax, y in ((ax_top, 0), (ax_bot, 1)):
            kw = dict(transform=ax.transAxes, color="black", clip_on=False, lw=0.8)
            ax.plot((-d, +d), (y - 2 * d, y + 2 * d), **kw)
            ax.plot((1 - d, 1 + d), (y - 2 * d, y + 2 * d), **kw)
        fig.supylabel("Pore diameter $d_\\mathrm{EDM}$ (nm)", fontsize=9)
        handles = [Line2D([], [], color=SEM_COLOR, marker="o", ls="none", **Z.MARK, label="SEM, mean ± SD"),
                   Line2D([], [], color=SEM_COLOR, marker="^", mfc="none", ls="none", **Z.MARK, label="Loose threshold"),
                   Line2D([], [], color=SEM_COLOR, marker="v", mfc="none", ls="none", **Z.MARK, label="Restrictive threshold"),
                   Line2D([], [], color=SIM_COLOR[1], marker="o", mfc="none", ls="none", **Z.MARK, label="3D simulation")]
        ax_top.legend(handles=handles, loc="upper right", ncol=1, handletextpad=0.3, borderaxespad=0.3)   # free area, no data covered
        Z.save_plot(fig, path)
    return cases


def stats(fields, sim):
    rows = []
    for case, g in fields.groupby("Gruppe", sort=False):
        v, s = g["d_nm"], g["d_nm_stored"]
        rows.append({"case": case, "quantity": "HyPoPy d_EDM (edge-corrected), mean of both thresholds", "n": len(v), "mean_nm": v.mean(),
                     "sd_nm": v.std(ddof=1), "median_nm": v.median(), "min_nm": v.min(), "max_nm": v.max(),
                     "mean_before_edge_correction_nm": s.mean()})
    for (case, g), (col, q) in ((cg, cq) for cg in sim.groupby("case", sort=False) for cq in SIM_QUANTITIES.items()):
        v = g[col]
        rows.append({"case": case, "quantity": q, "n": len(v), "mean_nm": v.mean(), "sd_nm": v.std(ddof=1),
                     "median_nm": v.median(), "min_nm": v.min(), "max_nm": v.max()})
    return pd.DataFrame(rows)


def main():
    print("Figure 4.22: Abb41 without local thickness, 3D simulation (with walls) beside CPD 20 and 42 mg/mL")
    out = Z.folder("SEM")
    fields, img = sem_fields()
    sim = sim_networks()
    figure(fields, sim, out / STEM, "d_EDM_3D_nm")
    st = stats(fields, sim)
    cols = ["Feld", "Gruppe", "Bilder", "pixel_size_nm", "d_lose_nm", "d_restriktiv_nm", "d_nm", "d_lose_nm_stored",
            "d_restriktiv_nm_stored", "d_nm_stored"]
    Z.write_data(fields[cols], out / f"{STEM}_felder")
    Z.write_data(sim, out / f"{STEM}_netzwerke")
    Z.write_data(st, out / f"{STEM}_kennwerte")
    pts = pd.concat([fields[fields.QC == "ok"][["Gruppe", "Feld", "Bilder", "d_lose_nm", "d_restriktiv_nm", "d_nm"]]
                     .rename(columns={"Gruppe": "case"}).assign(source="SEM (HyPoPy 2D, edge-corrected)"),
                     sim[["case", "image", "conc_mg_ml", "d_EDM_3D_nm", "solid_fraction", "depth_nm"]].assign(source="3D simulation")],
                    ignore_index=True)
    st_cols = st.rename(columns=lambda c_: f"case_{c_}" if c_ != "case" else c_)
    Z.write_data(pts.merge(st_cols, on="case", how="left"), out / STEM)      # user, 2026-12-22: CSV of the same name beside every figure
    Z.write_caption(out / STEM, "Pore size of lyophilised and critical point dried gels and of the 3D simulation", [
        "SEM: HyPoPy pore diameter d_EDM = 6 <E> with HyPoPy's edge correction per image field (fields with QC ok, CPD images "
        f"<= {C.GD_MAX_PIXEL_NM:g} nm/px); triangles up / down = loose / restrictive threshold of the field, joined by a line; "
        "filled circle = mean ± SD over the fields of the mean of both thresholds.",
        f"3D simulation ({C.GD_DIFF_SIM_LABEL}, {C.RECON_PIPELINE_NAMES[C.RECON_PIPELINE]}): HyPoPy's EDM pore size in 3D, d_EDM,3D "
        f"(EDM factor {C.HYPOPY_3D_EDM_FACTOR:g}) of each reconstructed network (lambda 1, fibril diameter {C.D13_FIBRIL_D_NM:g} nm): whole "
        "reconstructed image field with walls on all six faces, measured in the central 300 x 300 nm column over the whole depth; one "
        f"open circle per network ({(sim.conc_mg_ml == 20).sum()} networks of 20 mg/mL, {(sim.conc_mg_ml == 42).sum()} of 42 mg/mL, "
        f"images < {C.GD_MAX_PIXEL_NM:g} nm/px).",
        *[f"{r.case}, {r.quantity}: {r.mean_nm:.1f} ± {r.sd_nm:.1f} nm (n = {r.n})" for r in st.itertuples()],
        "Broken y axis: lyophilised fields on top.",
    ])
    print(st[["case", "quantity", "n", "mean_nm", "sd_nm"]].round(1).to_string(index=False))


if __name__ == "__main__":
    main()
