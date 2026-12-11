"""
Reconstruction figure 3 (user, 2026-12-07): "Simulierte D_eff/D0 für 35 und 50 nm zusammen mit den SPT-Messwerten. Zeigt: Die
unveränderte CPD-Struktur behindert stärker als gemessen." Extended (user, 2026-12-08): all CPT SEM images of the selection ("nehme alle
CPT SEM Bilder der Auswahl"), "einmal das netzwerk nativ und einmal mit 30% vergrößerung", particle diameters "10 - 50 nm durchmesser
mit jeweils 2 nm abstand", only the simulated D_eff/D0 ("Keine 2D-Trajektorien, EMSD und Fit"), with the FRAP probe (diameter
GD_FRAP_PROBE_D_NM = 17 nm) next to the SPT particles.

Simulation: long-time Brownian dynamics (GD_DIFFUSION_QUANTITY: D_eff/D0 = steric long-time ratio x F_hydro) in the states
GD_RECON_LAMBDAS (lambda = 1: unchanged CPD structure; lambda = 1.3: isotropically expanded by 30 %, fibril diameter kept) of every
reconstructed network of GD_RECON_IMAGES, fibril diameter D13_FIBRIL_D_NM, particles GD_PARTICLES_NM
(scripts/grafiken_data/rechne_rekonstruktionen.py; cache <state>/longtime_d<d>.json or the long_time part of particle_d<d>.json; read,
not recomputed).
  A  lambda = 1, B  lambda = 1.3: per diameter mean over the networks (line) and smallest to largest (band); thin lines = single
     networks, D13_IMAGE darker. A particle without room for the sphere ("no room") counts as D_eff/D0 = 0 in the data table and is
     left out of the log plot and of the mean (counted as n_no_room).
Measured (both panels, the native gel):
  SPT 20 mg/mL (SPT_RESULT_FILE, as stored in D13_OUT/summary.json "measured": K_ratio (D/D0, localisation corrected) of the particles
  with DLS diameter 34.8 / 50.5 nm, drawn at the DLS diameter)
  FRAP (150 kDa FITC-dextran, D_eff/D0 mean and 95 % CI of FRAP_RESULT, Hydrogel-Data-Analysis, gel GD_FRAP_CONC_MG_ML mg/mL), drawn at
  GD_FRAP_PROBE_D_NM.
Factor measured / simulated: at the simulated diameters 17, 35 and 50 nm (mean over the networks), per lambda.
"trapped": no accessible cluster of the particle spans the box (spanning_share = 0); its D_eff/D0 is the motion inside closed pores.
Output GD_OUT/02_Rekonstruktion_3D: abb_rek3_diffusion_nativ.pdf (full width, 2 panels), data tables abb_rek3_diffusion_nativ_daten
(per network, lambda and diameter), abb_rek3_diffusion_nativ_mittel (per lambda and diameter) and abb_rek3_diffusion_nativ_messwerte
(measured values and factors), each .csv + .pdf; sidecar .json.

Run from file: scripts/grafiken_data/abb_rek3_diffusion_nativ.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import _common as K  # noqa: E402

C, PL, plt = K.C, K.PL, K.plt
IMAGES = [C.D13_IMAGE] + [i for i in C.GD_RECON_IMAGES if i != C.D13_IMAGE]
FRAP_RESULT = C.OUTPUT_ROOT.parent / "FRAP" / "frap_deff_d0_vs_depth.json"   # from Hydrogel-Data-Analysis FRAP (read-only)
LAMBDA_COLORS = {1.0: K.DRIED, 1.3: PL.SINGLE}


def short(image):
    return image.replace("20mg_", "")


def state_dir(image, lam):
    return (C.D13_OUT if image == C.D13_IMAGE else C.GD_RECON_CACHE / image) / f"lam{lam:.6f}"


def particle_file(image, lam, d):
    for name in (f"longtime_d{d:g}.json", f"particle_d{d:g}.json"):
        p = state_dir(image, lam) / name
        if p.exists():
            r = json.loads(p.read_text(encoding="utf-8"))
            if "long_time" in r or r.get("status", "simulated") != "simulated":
                return r
    return None


def load():
    rows, missing = [], []
    for lam in C.GD_RECON_LAMBDAS:
        for image in IMAGES:
            for d in C.GD_PARTICLES_NM:
                r = particle_file(image, lam, d)
                if r is None:
                    missing.append((image, lam, d))
                    continue
                lt = r.get("long_time")
                rows.append({"image": image, "lambda": float(lam), "particle_nm": float(d), "status": r.get("status"),
                             "trapped": bool(r.get("trapped")), "accessible_fraction": r["accessible_fraction"],
                             "spanning_share": r["spanning_share"], "F_hydro": r.get("F_hydro"),
                             "steric": lt["steric"] if lt else 0.0, "D_ratio": lt["ratio"] if lt else 0.0,
                             "D_ratio_se": lt["ratio_se"] if lt else 0.0})
    return pd.DataFrame(rows), missing


def measured():
    S = json.loads((C.D13_OUT / "summary.json").read_text(encoding="utf-8"))
    m = S["measured"]
    frap = json.loads(FRAP_RESULT.read_text(encoding="utf-8"))["groups"]["Hydrogel"]
    spt = pd.DataFrame({"method": "SPT", "particle_nm": sorted(C.D13_TARGETS), "diameter_nm": m["sizes_dls_nm"], "D_ratio": m["K_ratio"],
                        "D_ratio_err_low": m["K_ratio_err"], "D_ratio_err_high": m["K_ratio_err"], "n": m["n"], "n_err": m["n_err"]})
    fr = pd.DataFrame({"method": ["FRAP"], "particle_nm": [C.GD_FRAP_PROBE_D_NM], "diameter_nm": [C.GD_FRAP_PROBE_D_NM],
                       "D_ratio": [frap["mean"]], "D_ratio_err_low": [frap["mean"] - frap["CI95"][0]],
                       "D_ratio_err_high": [frap["CI95"][1] - frap["mean"]], "n": [np.nan], "n_err": [np.nan]})
    return pd.concat([fr, spt], ignore_index=True), S


def per_size(df):
    out = []
    for (lam, d), g in df.groupby(["lambda", "particle_nm"]):
        v = g.loc[g["D_ratio"] > 0, "D_ratio"]
        r13 = g.loc[g["image"] == C.D13_IMAGE, "D_ratio"]
        out.append({"lambda": lam, "particle_nm": d, "n_networks": len(g), "n_trapped": int(g["trapped"].sum()),
                    "n_no_room": int((g["D_ratio"] <= 0).sum()), "D_ratio_mean": v.mean(), "D_ratio_sd": v.std(ddof=1),
                    "D_ratio_median": v.median(), "D_ratio_min": v.min(), "D_ratio_max": v.max(),
                    "D_ratio_013": float(r13.iloc[0]) if len(r13) else np.nan})
    return pd.DataFrame(out)


def factors(ms, ps):
    rows = []
    for _, r in ms.iterrows():
        for lam in C.GD_RECON_LAMBDAS:
            row = ps[(ps["lambda"] == lam) & (ps["particle_nm"] == r["particle_nm"])]
            sim = float(row["D_ratio_mean"].iloc[0]) if len(row) else np.nan
            rows.append(r.to_dict() | {"lambda": lam, "sim_D_ratio_mean": sim,
                                       "sim_D_ratio_min": float(row["D_ratio_min"].iloc[0]) if len(row) else np.nan,
                                       "sim_D_ratio_max": float(row["D_ratio_max"].iloc[0]) if len(row) else np.nan,
                                       "factor_measured_over_sim": r["D_ratio"] / sim if sim > 0 else np.nan})
    return pd.DataFrame(rows)


def lam_label(lam):
    return "unchanged CPD structure (λ = 1)" if lam == 1.0 else f"expanded by {100 * (lam - 1):.0f} % (λ = {lam:g})"


def main():
    print("Reconstruction figure 3: long-time D_eff/D0 of all reconstructions, native and expanded, vs SPT and FRAP")
    df, missing = load()
    n_all = len(IMAGES) * len(C.GD_RECON_LAMBDAS) * len(C.GD_PARTICLES_NM)
    if missing:
        print(f"  WARNING: {len(missing)} of {n_all} particle results missing (rechne_rekonstruktionen.py): "
              + ", ".join(f"{short(i)} λ{l:g} {d:g}" for i, l, d in missing[:8]) + (" ..." if len(missing) > 8 else ""))
    ms, S = measured()
    ms = ms.drop(columns=["n", "n_err"])
    ps = per_size(df)
    fm = factors(ms, ps)
    print(ps[["lambda", "particle_nm", "n_networks", "n_trapped", "n_no_room", "D_ratio_mean", "D_ratio_min", "D_ratio_max"]]
          .round(4).to_string())
    print(fm[["method", "particle_nm", "lambda", "D_ratio", "sim_D_ratio_mean", "factor_measured_over_sim"]].to_string())
    f = K.folder("recon")
    from hydro_analysis.core.io import get_dls_labels
    dls = {k: float(v) for k, v in get_dls_labels().items()}
    with PL.style():
        W = PL.WIDTH["full"]
        fig, axs = plt.subplots(1, 2, figsize=(W, W / PL.RATIO * 0.62), sharey=True)
        for ax, lam, lab in zip(axs, C.GD_RECON_LAMBDAS, "AB"):
            base_c, dark_c = LAMBDA_COLORS.get(lam, PL.SINGLE)
            sub = df[(df["lambda"] == lam) & (df["D_ratio"] > 0)]
            pl = ps[ps["lambda"] == lam]
            for image in IMAGES:
                s = sub[sub["image"] == image].sort_values("particle_nm")
                main_ = image == C.D13_IMAGE
                ax.plot(s["particle_nm"], s["D_ratio"], color="0.3" if main_ else "0.72", lw=0.8 if main_ else 0.5,
                        zorder=3 if main_ else 2, label=f"{short(image)} (single network)" if main_ else None)
            ax.fill_between(pl["particle_nm"], pl["D_ratio_min"], pl["D_ratio_max"], color=base_c, alpha=0.3, lw=0, zorder=1,
                            label="range of the networks")
            ax.plot(pl["particle_nm"], pl["D_ratio_mean"], color=dark_c, lw=1.6, zorder=4, label="mean of the networks")
            tr = sub[sub["trapped"]]
            if len(tr):
                ax.plot(tr["particle_nm"], tr["D_ratio"], "x", color="k", ms=4, mew=0.7, zorder=5, label="trapped (no spanning path)")
            for _, r in fm[fm["lambda"] == lam].iterrows():
                if r["method"] == "SPT":
                    base, dark = PL.size_color(r["particle_nm"], dls)
                    mk = "o"
                else:
                    base, dark = K.NATIVE
                    mk = "^"
                ax.errorbar(r["diameter_nm"], r["D_ratio"], yerr=[[r["D_ratio_err_low"]], [r["D_ratio_err_high"]]], fmt=mk, ms=6,
                            color=base, mec=dark, ecolor=dark, capsize=2, lw=1, zorder=6,
                            label=f"{r['method']} {r['particle_nm']:g} nm, native gel")
                fac = r["factor_measured_over_sim"]
                if np.isfinite(fac):
                    ax.text(r["diameter_nm"] + 1.2, np.sqrt(r["D_ratio"] * r["sim_D_ratio_mean"]),
                            f"÷{fac:.0f}" if fac >= 1.5 else f"÷{fac:.1f}", fontsize=7, color="0.3", va="center", ha="left")
            ax.set_yscale("log")
            ax.set_xlim(8, 52)
            ax.set_xlabel("Particle diameter (nm)")
            ax.set_title(lam_label(lam), fontsize=8)
            PL.panel_label(ax, lab, x=-0.2 if lab == "A" else -0.08, y=1.06)
        lo = np.nanmin([ps["D_ratio_min"].min(), fm["D_ratio"].min()])
        axs[0].set_ylim(10 ** np.floor(np.log10(lo) - 0.2), 1.5)
        axs[0].set_ylabel(r"$D_\mathrm{eff}/D_0$")
        PL.add_log_minor_ticks(axs[0], "y")
        hs, ls = axs[0].get_legend_handles_labels()
        h2, l2 = axs[1].get_legend_handles_labels()
        for h, l_ in zip(h2, l2):
            if l_ not in ls:
                hs.append(h)
                ls.append(l_)
        fig.legend(hs, ls, loc="outside right center", fontsize=6.5, handlelength=1.4, frameon=False)
        K.save_plot(fig, f / "abb_rek3_diffusion_nativ")

    notes = [f"Simulation: {len(IMAGES)} reconstructions ({', '.join(short(i) for i in IMAGES)}), states lambda = "
             f"{', '.join(f'{l:g}' for l in C.GD_RECON_LAMBDAS)}; D_ratio = long-time BD D_eff/D0 (steric) x F_hydro (Brinkman), "
             "no SPT-like tracks (user, 2026-12-08). trapped = no spanning accessible cluster; status 'no room' = D_ratio 0.",
             f"Measured: SPT 20 mg/mL ({C.SPT_RESULT_FILE.name}) via D13_OUT/summary.json 'measured'; FRAP {FRAP_RESULT.name} "
             f"(mean, 95 % CI), probe diameter {C.GD_FRAP_PROBE_D_NM:g} nm (user, 2026-12-08)."]
    if missing:
        notes.append(f"{len(missing)} of {n_all} particle results missing at the time of drawing.")
    K.write_data(df, f / "abb_rek3_diffusion_nativ_daten",
                 "Reconstruction figure 3: long-time D_eff/D0 per reconstruction, expansion and particle diameter", notes)
    K.write_data(ps, f / "abb_rek3_diffusion_nativ_mittel",
                 "Reconstruction figure 3: mean and range over the reconstructions per expansion and particle diameter", notes)
    K.write_data(fm, f / "abb_rek3_diffusion_nativ_messwerte",
                 "Reconstruction figure 3: measured D_eff/D0 (SPT, FRAP) and factor measured / simulated per expansion", notes)
    K.sidecar(f / "abb_rek3_diffusion_nativ", {"images": IMAGES, "lambdas": list(C.GD_RECON_LAMBDAS),
                                               "particles_nm": list(C.GD_PARTICLES_NM), "missing": missing,
                                               "quantity": C.GD_DIFFUSION_QUANTITY, "measured": fm.to_dict(orient="records")})


if __name__ == "__main__":
    main()
