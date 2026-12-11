"""
Abb41 with HyPoPy's edge correction (user, 2026-12-08: "ja mit Randkorrektur", answer to: should the chapter and Abb41 use the
edge-corrected pore sizes), plus the 3D simulation in its native state (user, 2026-12-08: "dass in dieser Grafik die 3D-Simulation auch
Platz findet. natürlich im nativen Zustand. nur die Porengröße (Cavity per Hypopy 3D)"; later the same day: "die Markierung im nativen
Zustand, also nativ brauchten wir nicht. Dagegen brauchen wir auch die 40 Milligramm pro Milliliter Hydrogel ausgewertet ... die
Mittelwerte, auf die können wir verzichten ... die 20 Milligramm und die 40 Milligramm Auswertungen immer nebeneinander").

The dissertation run GD_HYPOPY_RUN (= Abb41) was computed before HyPoPy's edge correction of 2026-11-20 (wall distance = EDM - 0.5 px,
hypopy_publication.edge_correction.wall_distance). Here d_EDM = 6 <E> of every image of the fields with QC "ok" (CPD 20 and 42 mg/mL,
Lyo 20 mg/mL) is recomputed with the run's own per-image thresholds and preprocessing and HyPoPy's functions (free_distances of
abb_sem2_porengroessen_20_42.py: batch_unthresholded.prepare_processed, pore_mask, wall_distance); the value of a field is the mean
over its images (as abb_sem2), the field value d_nm the mean of both thresholds (as in Porengroesse_pro_Bildfeld.csv). Local thickness
is unchanged in HyPoPy since 2026-10-16 and stays the stored value.

Pixel-size limit (user, 2026-12-10: "Es werden keine SEM-Bilder benutzt, die eine MPP von über 2 Nanometern haben"; "2 nm auch für die
anderen"): CPD fields above GD_MAX_PIXEL_NM are left out (20 mg/mL field 18 = 80kx_016; 42 mg/mL fields 19, 22, 24 = 100kx_001/002/004/007);
Lyo fields are not subject to the limit (_common.cpd_fields_within_limit).

3D simulation, 20 and 42 mg/mL: for every reconstruction of C.NET_IMAGES (20 mg/mL, < 2 nm/px; pipeline C.RECON_PIPELINE, new version
of 2026-12-10, states of scripts/netzwerke/netzwerke_diffusion.py) and GD_RECON_IMAGES_42 with pixel size <= GD_MAX_PIXEL_NM (200kx_003,
200kx_006, 100nm_200kx_006; only V1 = Torch Simulation, archived states)
whose state at lambda = 1 exists (unchanged reconstructed structure; hydrosim.recon.netzwerke.state_dir, the same states as abb_rek2),
the 3D cavity size = volume-weighted mean of the 3D local
thickness (geometry.local_thickness_3d: HyPoPy's local-thickness algorithm in 3D, cavity_lt_mean_nm; the "Cavity, local thickness mean"
of abb_rek2_kennwerte). One value per network (no thresholds: the pore space is the exact complement of the fibrils), one open circle per
network, no mean marker (user). Missing states are listed in the sidecar and printed.

Figure: re-implementation of HyPoPy's Abb41 function (software/batch_figure.plot_comparison_dissertation, read-only; it saves the figure
itself and has no place for a further group). Same code path for the SEM groups (style, size, jitter seed, broken axis, legend) with
HyPoPy's constants imported (STYLE, METHODS_EN, CASE_LABELS_EN, DISSERTATION_SIZE_IN); differences: two more x positions (3D simulation
20 and 42 mg/mL after CPD 20 and 42 mg/mL, so that 20 and 42 stand side by side in both methods), their values in the y range of the
lower axis, one more legend entry. The stored Abb41 (SEM_Pore_Analysis) is not touched.

Output GD_OUT/01_SEM_Praeparation: abb_sem4_abb41_randkorrektur.pdf, data tables abb_sem4_abb41_bildfelder (per field, stored and
corrected), abb_sem4_abb41_kennwerte (mean +- SD per case, stored and corrected; the chapter values; and the 3D row),
abb_sem4_abb41_bilder (per image), abb_sem4_abb41_3d (per network), each .csv + .pdf; sidecar .json.

Run from file: scripts/grafiken_data/abb_sem4_abb41_randkorrektur.py (after scripts/netzwerke/netzwerke_diffusion.py)
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import _common as K  # noqa: E402
import abb_rek2_porenkennwerte_3d as R2  # noqa: E402
import abb_sem2_porengroessen_20_42 as S2  # noqa: E402

C = K.C
THRESHOLDS = ("lose", "restriktiv")
SIM_GROUPS = {20: C.NET_IMAGES, 42: K.cpd_images_within_limit(C.GD_RECON_IMAGES_42)}   # concentration (mg/mL) -> reconstructed
                                                                                       # images (<= GD_MAX_PIXEL_NM), in this x order
SIM_LABEL = "3D simulation\n{c} mg mL$^{{-1}}$"
SIM_CASE = "3D simulation {c} mg/mL"
SIM_COLOR = K.NATIVE            # (fill, edge): simulation = muted category A of the style guide
SIM_SEED = 4                    # display only: jitter of the single networks (HyPoPy's SEM jitter keeps its seed 3)
SIM_JITTER = 0.12               # display only: half width of the x spread of the single networks


def batch_figure():
    if str(C.HYPOPY_SOFTWARE) not in sys.path:
        sys.path.insert(0, str(C.HYPOPY_SOFTWARE))
    import batch_figure as BF
    return BF


def per_image(fields, summ):
    rows = []
    by_name = {Path(b).name: r for b, r in zip(summ["Bild"], summ.to_dict("records"))}
    for _, f in fields.iterrows():
        for name in [s.strip() for s in str(f["Bilder"]).split("+")]:
            r = by_name[name]
            E = S2.free_distances(r)
            row = {"field": int(f["Feld"]), "case": f["Gruppe"], "image": name, "pixel_nm": float(r["pixel_size_nm"])}
            for t in THRESHOLDS:
                row[f"d_EDM_{t}_nm"] = float(6 * E[t].mean())
            rows.append(row)
            print(f"  {f['Gruppe']}, field {int(f['Feld'])}, {name}: 6<E> loose {row['d_EDM_lose_nm']:.1f} nm, "
                  f"restrictive {row['d_EDM_restriktiv_nm']:.1f} nm")
    return pd.DataFrame(rows)


def native_cavity():
    """3D cavity (volume-weighted mean local thickness) of every reconstruction at lambda 1 that exists; list of the missing ones."""
    rows, missing = [], []
    for conc, images in SIM_GROUPS.items():
        for image in images:
            p = R2.state_dir(image) / "state.json"
            if not p.exists():
                missing.append(image)
                continue
            st = json.loads(p.read_text(encoding="utf-8"))
            if st["params"]["image"] != image or st["params"]["lambda"] != 1.0:
                raise ValueError(f"{p}: state of {st['params']['image']}, lambda {st['params']['lambda']}")
            g = st["geometry"]
            rows.append({"conc_mg_ml": conc, "image": image, "cavity_lt_mean_nm": g["cavity_lt_mean_nm"],
                         "cavity_lt_median_nm": g["cavity_lt_median_nm"], "cavity_lt_p90_nm": g["cavity_lt_p90_nm"], "phi": st["phi"],
                         "box_nm": " x ".join(f"{v:.0f}" for v in st["box_nm"])})
            print(f"  3D {image}: cavity LT mean {g['cavity_lt_mean_nm']:.1f} nm")
    cav = pd.DataFrame(rows)
    for conc in SIM_GROUPS:
        if cav.empty or not (cav["conc_mg_ml"] == conc).any():
            raise FileNotFoundError(f"no reconstruction state at lambda 1 for {conc} mg/mL; run scripts/netzwerke/netzwerke_diffusion.py first")
    if missing:
        print(f"  ⚠️ state at lambda 1 missing for {', '.join(missing)} (scripts/netzwerke/netzwerke_diffusion.py not finished)")
    return cav, missing


def stats(fields):
    rows = []
    for case, g in fields.groupby("Gruppe", sort=False):
        for name, col in (("HyPoPy d_EDM", "d_nm"), ("Local thickness", "lt_nm")):
            v = g[col]
            r = {"case": case, "quantity": name, "n_fields": len(v), "mean_nm": v.mean(), "sd_nm": v.std(ddof=1), "median_nm": v.median()}
            if name == "HyPoPy d_EDM":
                s = g["d_nm_stored"]
                r |= {"mean_stored_nm": s.mean(), "sd_stored_nm": s.std(ddof=1), "change_pct": 100 * (v.mean() / s.mean() - 1)}
            rows.append(r)
    return pd.DataFrame(rows)


def plot_abb41(fields, sims, path):
    """HyPoPy's plot_comparison_dissertation (re-implemented, see module docstring) with the 3D simulation groups (label, values)
    as last x positions, single networks only."""
    import matplotlib as mpl
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.figure import Figure
    from matplotlib.lines import Line2D
    BF = batch_figure()
    M, LAB = BF.METHODS_EN, BF.CASE_LABELS_EN
    data = fields[fields.QC == "ok"]
    cases = [c for c in LAB if c in set(data.Gruppe)] + sorted(set(data.Gruppe) - set(LAB))
    columns = [c for spec in M.values() for c in spec[:3]]
    upper = [c for c in cases if c.startswith("Lyo")]
    lower = [c for c in cases if not c.startswith("Lyo")]
    v_all = np.concatenate([v for _, v in sims])

    def span(case_list):
        part = data[data.Gruppe.isin(case_list)]
        values = part[columns].to_numpy(dtype=float)
        means = part.groupby("Gruppe")[[s[2] for s in M.values()]].mean().to_numpy()
        sds = part.groupby("Gruppe")[[s[2] for s in M.values()]].std(ddof=1).fillna(0).to_numpy()
        return min(np.nanmin(values), np.nanmin(means - sds)), max(np.nanmax(values), np.nanmax(means + sds))

    broken = bool(upper and lower)
    rng = np.random.default_rng(3)
    with mpl.rc_context({**BF.STYLE, "axes.linewidth": 0.8, "axes.labelsize": 9, "xtick.labelsize": 8,
                         "ytick.labelsize": 8, "legend.fontsize": 8,
                         "font.sans-serif": ["Open Sans", "Arial", "DejaVu Sans"], "mathtext.fontset": "custom",
                         "mathtext.rm": "Open Sans", "mathtext.it": "Open Sans:italic"}):
        fig = Figure(figsize=BF.DISSERTATION_SIZE_IN, layout="constrained")
        FigureCanvasAgg(fig)
        if broken:
            ax_top, ax_bot = fig.subplots(2, 1, sharex=True, height_ratios=[1, 1.35], gridspec_kw={"hspace": 0.04})
            axes = (ax_top, ax_bot)
        else:
            ax_bot = fig.subplots()
            axes = (ax_bot,)
        for i, case in enumerate(cases):
            part = data[data.Gruppe == case]
            for name, (loose, strict, value, color, marker, offset) in M.items():
                x = i + offset - 0.1 + rng.uniform(-0.07, 0.07, len(part))
                v = part[value].dropna().to_numpy()
                for ax in axes:
                    for xi, lo, hi in zip(x, part[strict], part[loose]):
                        ax.plot([xi, xi], [lo, hi], color=color, lw=0.6, zorder=2)
                    ax.scatter(x, part[loose], s=12, marker="^", facecolors="none", edgecolors=color, linewidths=0.6, zorder=2)
                    ax.scatter(x, part[strict], s=12, marker="v", facecolors="none", edgecolors=color, linewidths=0.6, zorder=2)
                    if len(v):
                        ax.errorbar(i + offset + 0.07, v.mean(), yerr=v.std(ddof=1) if len(v) > 1 else 0.0,
                                    fmt=marker, color=color, mfc=color, mec=color, ms=5, capsize=2.0,
                                    elinewidth=0.8, capthick=0.8, zorder=3)
        jit = np.random.default_rng(SIM_SEED)
        for k, (_, v) in enumerate(sims):
            x3 = len(cases) + k + jit.uniform(-SIM_JITTER, SIM_JITTER, len(v))
            for ax in axes:
                ax.scatter(x3, v, s=14, marker="o", facecolors="none", edgecolors=SIM_COLOR[1], linewidths=0.7, zorder=2)
        n_x = len(cases) + len(sims)
        ax_bot.set_xticks(range(n_x), [LAB.get(c, c) for c in cases] + [lab for lab, _ in sims])
        ax_bot.set_xlim(-0.6, n_x - 0.4)
        for ax in axes:
            ax.minorticks_off()
            ax.tick_params(which="major", width=0.8, length=3.5)
        ax_bot.tick_params(axis="x", which="both", top=False)
        if broken:
            lo, hi = span(lower)
            ax_bot.set_ylim(0, max(hi, np.max(v_all)) * 1.12)
            lo, hi = span(upper)
            pad = 0.12 * (hi - lo)
            ax_top.set_ylim(max(0, lo - pad), hi + pad)
            ax_top.spines["bottom"].set_visible(False)
            ax_bot.spines["top"].set_visible(False)
            ax_top.tick_params(axis="x", which="both", bottom=False, top=False, labelbottom=False)
            d = 0.012
            for ax, y in ((ax_top, 0), (ax_bot, 1)):
                kw = dict(transform=ax.transAxes, color="black", clip_on=False, lw=0.8)
                ax.plot((-d, +d), (y - 2 * d, y + 2 * d), **kw)
                ax.plot((1 - d, 1 + d), (y - 2 * d, y + 2 * d), **kw)
            fig.supylabel("Pore diameter (nm)", fontsize=9)
        else:
            ax_bot.set_ylim(bottom=0)
            ax_bot.set_ylabel("Pore diameter (nm)")
        handles = [Line2D([], [], color=c, mfc=c, mec=c, marker=m, ls="none", ms=5, label=f"{n} (mean ± SD)")
                   for n, (_, _, _, c, m, _) in M.items()]
        handles += [Line2D([], [], color="0.3", marker="^", mfc="none", ls="none", ms=4, label="Loose threshold"),
                    Line2D([], [], color="0.3", marker="v", mfc="none", ls="none", ms=4, label="Restrictive threshold"),
                    Line2D([], [], color=SIM_COLOR[1], marker="o", mfc="none", ls="none", ms=4.5,
                           label="3D local thickness (per network)")]
        axes[0].legend(handles=handles, loc="upper right")
        fig.savefig(path)
    print(f"  figure {path}")


def main():
    print("Abb41 with HyPoPy's edge correction and the 3D simulation (20 and 42 mg/mL)")
    fields = K.hypopy_fields()
    fields = K.cpd_fields_within_limit(fields[fields["QC"] == "ok"])
    img = per_image(fields, K.hypopy_summary())
    fm = img.groupby("field")[[f"d_EDM_{t}_nm" for t in THRESHOLDS]].mean()
    for t in THRESHOLDS:
        fields[f"d_{t}_nm_stored"] = fields[f"d_{t}_nm"]
        fields[f"d_{t}_nm"] = fields["Feld"].map(fm[f"d_EDM_{t}_nm"])
    fields["d_nm_stored"] = fields["d_nm"]
    fields["d_nm"] = 0.5 * (fields["d_lose_nm"] + fields["d_restriktiv_nm"])
    cav, missing = native_cavity()
    v3 = {c: cav.loc[cav["conc_mg_ml"] == c, "cavity_lt_mean_nm"].to_numpy() for c in SIM_GROUPS}
    f = K.folder("sem")
    plot_abb41(fields, [(SIM_LABEL.format(c=c), v3[c]) for c in SIM_GROUPS], f / "abb_sem4_abb41_randkorrektur.pdf")
    st = stats(fields)
    st = pd.concat([st, pd.DataFrame([{"case": SIM_CASE.format(c=c), "quantity": "3D local thickness (cavity, volume-weighted mean)",
                                       "n_fields": len(v), "mean_nm": v.mean(), "sd_nm": v.std(ddof=1) if len(v) > 1 else np.nan,
                                       "median_nm": np.median(v), "min_nm": v.min(), "max_nm": v.max()} for c, v in v3.items()])],
                   ignore_index=True)
    cols = ["Feld", "Gruppe", "Bilder", "pixel_size_nm", "d_lose_nm", "d_restriktiv_nm", "d_nm", "d_lose_nm_stored",
            "d_restriktiv_nm_stored", "d_nm_stored", "lt_lose_nm", "lt_restriktiv_nm", "lt_nm"]
    note = ("d_EDM = 6 <E> with HyPoPy's edge correction (wall distance = EDM - 0.5 px, 2026-11-20); *_stored = GD_HYPOPY_RUN "
            f"({C.GD_HYPOPY_RUN.name}, before the correction); local thickness unchanged.")
    note3 = ("3D rows: reconstructions at lambda 1, n_fields = number of networks ("
             + ", ".join(f"{c} mg/mL {len(v3[c])} of {len(SIM_GROUPS[c])}" for c in SIM_GROUPS)
             + (f"; missing {', '.join(missing)}" if missing else "") + "), volume-weighted mean 3D local thickness per network; "
             "the figure shows the single networks only.")
    K.write_data(fields[cols], f / "abb_sem4_abb41_bildfelder", "Abb41 with edge correction: pore size per image field", [note])
    K.write_data(st, f / "abb_sem4_abb41_kennwerte", "Abb41 with edge correction: mean ± SD over the fields (chapter values)",
                 [note, note3])
    K.write_data(img, f / "abb_sem4_abb41_bilder", "Abb41 with edge correction: d_EDM per image", [note])
    K.write_data(cav, f / "abb_sem4_abb41_3d", "Abb41, 3D simulation: cavity size of the reconstructed networks (20 and 42 mg/mL)",
                 ["3D local thickness (geometry.local_thickness_3d, HyPoPy's algorithm in 3D, 2 nm grid) of the pore space of the "
                  f"unchanged reconstruction (lambda 1, fibril diameter {C.D13_FIBRIL_D_NM:g} nm); 20 mg/mL = abb_rek2_kennwerte."
                  + (f" Missing states: {', '.join(missing)}." if missing else "")])
    K.sidecar(f / "abb_sem4_abb41_randkorrektur", {"stats": st.to_dict(orient="records"), "run": str(C.GD_HYPOPY_RUN),
                                                   "sim_3d": cav.to_dict(orient="records"), "sim_3d_missing": missing})
    print(st.round(1).to_string(index=False))


if __name__ == "__main__":
    main()
