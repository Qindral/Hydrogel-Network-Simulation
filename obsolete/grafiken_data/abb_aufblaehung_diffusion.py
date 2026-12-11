"""
Swelling figure (user, 2026-12-07): "Simulierte D_eff/D0 für 35 und 50 nm gegen den Aufblähfaktor der 3D-Struktur (1,0 bis 1,4),
SPT-Werte als Bänder. Zeigt: Bei etwa 30 % linearer Aufblähung stimmen Simulation und Messung überein; als Modellannahme gekennzeichnet,
gegebenenfalls mit Quellungsmessung verglichen."

Model (assumption, not a measurement): the reconstructed CPD network of D13_IMAGE is expanded isotropically by the linear factor lambda
(fibril diameter kept at D13_FIBRIL_D_NM, variant D13_VARIANT), scripts/diffusion/sem013_expanded_diffusion.py. Every state with
GD_SWELL_RANGE[0] <= lambda <= GD_SWELL_RANGE[1] found in D13_OUT/lam<lambda>/ is used: the bisection points of that script and the
states GD_SWELL_EXTRA_LAMBDA added by rechne_aufblaehung.py (run that first; nothing is computed here).
  D_eff/D0  = spt.plain.D_ratio (D13_MATCH_QUANTITY: SPT-like tracks without blur and localisation noise), error = standard error
  measured  = SPT 20 mg/mL K_ratio +- error (D13_OUT/summary.json "measured"), drawn as bands over the whole lambda range
  lambda*   = the user's bisection result (summary.json lambda_star), plus for each particle the lambda at which the simulated curve
              crosses the measured value (linear interpolation of log D/D0 between neighbouring states; display only)
No swelling measurement of the gel is available (checked 2026-12-07); the figure is labelled as a model assumption.
Colours: fixed particle-size colours of the style guide (SIZE_COLORS via plotting.size_color, DLS labels).
Output GD_OUT/04_Aufblaehung: abb_aufblaehung_diffusion.pdf (narrow), data table abb_aufblaehung_diffusion_daten (.csv + .pdf),
sidecar .json.

Run from file: scripts/grafiken_data/abb_aufblaehung_diffusion.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import _common as K  # noqa: E402

C, PL, plt = K.C, K.PL, K.plt
SIZES = sorted(C.D13_TARGETS)


def states():
    lo, hi = C.GD_SWELL_RANGE
    rows = []
    for d in sorted(C.D13_OUT.glob("lam*")):
        lam = float(d.name[3:])
        if not (lo - 1e-9 <= lam <= hi + 1e-9) or not (d / "state.json").exists():
            continue
        st = json.loads((d / "state.json").read_text(encoding="utf-8"))
        for s in SIZES:
            p = d / f"particle_d{s:g}.json"
            if not p.exists():
                continue
            r = json.loads(p.read_text(encoding="utf-8"))
            rows.append({"lambda": lam, "linear_swelling_pct": 100 * (lam - 1), "particle_nm": s,
                         "D_ratio": r["spt"]["plain"]["D_ratio"], "D_ratio_se": r["spt"]["plain"]["D_ratio_se"],
                         "n_loc": r["spt"]["loc"]["n"], "long_time_ratio": r["long_time"]["ratio"],
                         "accessible_fraction": r["accessible_fraction"], "spanning_share": r["spanning_share"],
                         "trapped": r["trapped"], "phi": st["phi"],
                         "cavity_lt_mean_nm": st["geometry"]["cavity_lt_mean_nm"], "throat_nm": st["throat_nm"]})
    return pd.DataFrame(rows).sort_values(["particle_nm", "lambda"]).reset_index(drop=True)


def crossing(lam, y, target):
    """lambda where log y crosses log target (first crossing, linear interpolation); nan if none in the range."""
    ly, lt = np.log(np.maximum(y, 1e-12)), np.log(target)
    for i in range(len(lam) - 1):
        if (ly[i] - lt) * (ly[i + 1] - lt) <= 0 and ly[i] != ly[i + 1]:
            return float(lam[i] + (lt - ly[i]) * (lam[i + 1] - lam[i]) / (ly[i + 1] - ly[i]))
    return float("nan")


def main():
    print("Swelling figure: D_eff/D0 vs isotropic expansion of the 3D structure")
    df = states()
    S = json.loads((C.D13_OUT / "summary.json").read_text(encoding="utf-8"))
    m = S["measured"]
    lam_star = float(S["lambda_star"])
    from hydro_analysis.core.io import get_dls_labels
    dls = {k: float(v) for k, v in get_dls_labels().items()}
    cross = {}
    f = K.folder("swell")
    with PL.style():
        W = PL.WIDTH["narrow"]
        fig, ax = plt.subplots(figsize=(W, W / PL.RATIO))
        for i, s in enumerate(SIZES):
            base, dark = PL.size_color(s, dls)
            sub = df[df["particle_nm"] == s]
            y0, e0 = m["K_ratio"][i], m["K_ratio_err"][i]
            ax.axhspan(y0 - e0, y0 + e0, color=base, alpha=0.25, lw=0)
            ax.axhline(y0, color=dark, lw=0.8, ls=PL.DASH_THEORY)
            ax.errorbar(sub["lambda"], sub["D_ratio"], yerr=sub["D_ratio_se"], fmt="o-", ms=4, color=dark, mfc=base, mec=dark,
                        lw=1.0, capsize=2, label=f"{s:g} nm")
            tr = sub[sub["trapped"]]
            if len(tr):
                ax.plot(tr["lambda"], tr["D_ratio"], "x", color="k", ms=5, mew=0.8)
            cross[s] = crossing(sub["lambda"].to_numpy(), sub["D_ratio"].to_numpy(), y0)
            if np.isfinite(cross[s]):
                ax.plot([cross[s]] * 2, [1e-5, y0], color=dark, lw=0.8, ls=":")
                ax.text(cross[s] + 0.004, 8e-4, f"{s:g} nm: λ = {cross[s]:.2f}", rotation=90, ha="left", va="bottom", fontsize=6.5,
                        color=dark)
            print(f"  {s:g} nm: SPT {y0:.3f} ± {e0:.3f}; simulation crosses at lambda {cross[s]:.3f}")
        ax.axvline(lam_star, color="0.3", lw=1.0)
        ax.text(lam_star - 0.006, 2.5e-3, f"λ* = {lam_star:.2f}\n(fit, {100 * (lam_star - 1):.0f} %)", rotation=90, ha="right",
                va="bottom", fontsize=7, color="0.3")
        ax.set_yscale("log")
        ax.set_ylim(5e-5, 0.6)
        ax.set_xlim(C.GD_SWELL_RANGE[0] - 0.02, C.GD_SWELL_RANGE[1] + 0.02)
        ax.set_xlabel(r"Linear expansion factor $\lambda$ of the 3D structure")
        ax.set_ylabel(r"$D_\mathrm{eff}/D_0$")
        PL.add_log_minor_ticks(ax, "y")
        sec = ax.secondary_xaxis("top", functions=(lambda l: 100 * (l - 1), lambda p: 1 + p / 100))
        sec.set_xlabel("Linear swelling (%)")
        from matplotlib.lines import Line2D
        from matplotlib.patches import Patch
        hs, ls = ax.get_legend_handles_labels()
        hs = [h for h in hs] + [Patch(color="0.75", alpha=0.6, lw=0), Line2D([], [], ls="", marker="x", color="k", ms=5)]
        ls = [f"Simulation {x}" for x in ls] + ["SPT (mean ± error)", "trapped"]
        ax.legend(hs, ls, loc="lower right", fontsize=7, handlelength=1.4)
        ax.text(0.09, 0.03, "Model assumption: isotropic expansion\nof the dried network; no swelling\nmeasurement available",
                transform=ax.transAxes, ha="left", va="bottom", fontsize=6.5, color="0.35", style="italic")
        K.save_plot(fig, f / "abb_aufblaehung_diffusion")

    K.write_data(df, f / "abb_aufblaehung_diffusion_daten",
                 "Swelling figure: simulated D_eff/D0 vs isotropic expansion factor lambda (model assumption)",
                 [f"States from {C.D13_OUT}/lam<lambda>/ (sem013_expanded_diffusion.py, rechne_aufblaehung.py); D_ratio = spt.plain.D_ratio.",
                  f"SPT 20 mg/mL: {SIZES[0]:g} nm {m['K_ratio'][0]:.3f} ± {m['K_ratio_err'][0]:.3f}, {SIZES[1]:g} nm {m['K_ratio'][1]:.3f} ± "
                  f"{m['K_ratio_err'][1]:.3f}; lambda* = {lam_star} ({S['lambda_star_how']}).",
                  "Crossings: " + ", ".join(f"{s:g} nm at lambda {v:.3f}" for s, v in cross.items()) + ". No swelling measurement available."])
    K.sidecar(f / "abb_aufblaehung_diffusion", {"lambda_star": lam_star, "crossing_lambda": {f"{s:g}": v for s, v in cross.items()},
                                                "lambdas": sorted(df["lambda"].unique().tolist()), "measured": m,
                                                "model_assumption": "isotropic expansion, fibril diameter kept, no swelling measurement"})


if __name__ == "__main__":
    main()
