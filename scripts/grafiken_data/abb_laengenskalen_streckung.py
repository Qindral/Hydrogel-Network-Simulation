"""
Length scales of the 3D simulation with the expansion factor, as a figure of its own (user, 2026-12-08: "würde ich die 3D-Simulation mit
dem Streckungsfaktor nochmal als eigene Grafik machen - nur mit der meshsize vom SPT experiment auf dem gleichen Range mit der Lyo
messung"; "die Mesh Size im nativen Zustand und die Mesh Size im 30%igen ... und hier nochmal dann die entsprechende Cavity Size beim
Strecken. Dies soll aber auch für die 42 Milligramm/mL gemacht werden"; markers: "Mesh Size als Quadrat ..., Cavity als Kreis").

Rows: SPT (Amsden xi of the 35 and 50 nm particles, the native reference; row of tab_laengenskalen.csv, also drawn as a dotted line)
and the 3D networks of 20 and 42 mg/mL, native (lambda 1) and expanded (lambda GD_RECON_LAMBDAS[-1] = 1.3): mesh size = Amsden xi
of the simulated long-time diffusion, fitted as the SPT xi to the mean D_eff/D0 of all tracers over the 20 mg/mL reconstructions
(square, range = fit error; user, 2026-12-08: "das mit der Umrechnung nicht ... Mesh-Size aus den SPT-Daten am Amsden-Fit"; expected
below 20 nm native and above 20 nm at +30 %) and cavity = local thickness mean (circle, value = mean over the reconstructions, range =
smallest to largest); tab_3d_kennwerte.csv. BSE and SE images in rows of their own (TL.SIGNALS; user, 2026-12-10: "BSE - SE getrennt
auswerten"): cavity over all networks of the group, Amsden xi (20 mg/mL only) over the networks of the group with complete diffusion. Axis and style as abb_laengenskalen (tab_laengenskalen.scale_plot: same log
range 1 nm - 30 µm as the figure with the Lyo pores).
Output GD_OUT/03_Laengenskalen: abb_laengenskalen_streckung.pdf (full width), data table abb_laengenskalen_streckung_daten (.csv + .pdf),
sidecar .json (ratios expanded / native).

Run from file: scripts/grafiken_data/abb_laengenskalen_streckung.py (after tab_3d_kennwerte.py and tab_laengenskalen.py)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pandas as pd  # noqa: E402

import _common as K  # noqa: E402
import tab_laengenskalen as TL  # noqa: E402

C = K.C
QUANTITIES = (("amsden_xi_nm", "Amsden ξ (simulated diffusion)", "Amsden xi"), ("cavity_nm", "Cavity", "diameter"))
HEIGHT_IN = 3.6                    # PROPOSED: 9 rows (SPT + 2 concentrations x BSE / SE x native / +30 %); 2.4 in with 5 rows


def main():
    print("Length scales of the 3D simulation, native and expanded, with the SPT mesh size")
    f = K.folder("scales")
    ls = pd.read_csv(f / "tab_laengenskalen.csv", encoding="utf-8-sig")
    spt = ls[ls["Method"].str.startswith("SPT")].iloc[0]
    k = TL.recon_summary()
    rows = [dict(spt) | {"Row": r"SPT (Amsden $\xi$)", "kind": "mesh", "signal": None}]
    ratios = {}
    for c in (20, 42):
        for sig in TL.SIGNALS:
            for lam in C.GD_RECON_LAMBDAS:
                state = "native" if lam == 1 else f"+{100 * (lam - 1):.0f} %"
                for q, label, kind in QUANTITIES:
                    r = k[(k["images"] == sig) & (k["concentration_mg_ml"] == c) & ((k["lambda"] - lam).abs() < 1e-9) & (k["quantity"] == q)]
                    if r.empty:
                        continue
                    r = r.iloc[0]
                    rows.append({"Group": "3D", "Method": TL.recon_method(sig, int(r["n"])), "Quantity": label,
                                 "Kind": kind, "State": "dried (CPD)" if lam == 1 else f"dried (CPD), expanded x{lam:g}",
                                 "Concentration (mg/mL)": c, "Value (nm)": r["mean"], "Range low (nm)": r["min"], "Range high (nm)": r["max"],
                                 "Range meaning": TL.range_meaning(q, int(r["n"])),
                                 "Source": "03_Laengenskalen/tab_3d_kennwerte", "Row": f"3D, {c} mg/mL, {sig}, {state}",
                                 "kind": "mesh" if q == "amsden_xi_nm" else "cavity", "lambda": lam, "signal": sig})
    df = pd.DataFrame(rows)
    for c in (20, 42):
        for sig in TL.SIGNALS:
            for q, label, kind in QUANTITIES:
                v = df[(df["Concentration (mg/mL)"] == c) & (df["signal"] == sig) & (df["Quantity"] == label)].set_index("lambda")["Value (nm)"]
                if len(v) == 2:
                    ratios[f"{label}, {c} mg/mL, {sig}"] = float(v.iloc[1] / v.iloc[0])
    TL.scale_plot(df[TL.COLUMNS + ["Row", "kind"]], f / "abb_laengenskalen_streckung", HEIGHT_IN,
                  ref=(float(spt["Value (nm)"]), r"SPT Amsden $\xi$"), legend_x=0.70)
    K.write_data(df[TL.COLUMNS], f / "abb_laengenskalen_streckung_daten",
                 "Length scales of the 3D networks, native and expanded by 30 %, with the SPT mesh size",
                 ["BSE and SE images separately (user, 2026-12-10). 3D cavity: mean over the reconstructions of the group "
                  "(tab_3d_kennwerte), range = smallest to largest; 3D "
                  "Amsden ξ (20 mg/mL): one fit to the mean D_eff/D0 of all tracers after 0.3 s (networks of the group with complete "
                  "diffusion), range = ± fit error. Cavity = local "
                  "thickness mean (volume weighted), Amsden ξ = the user's _fit_xi (r_f = 5 nm, GD_AMSDEN_RF_NM, user 2026-12-09) of the "
                  "simulated long-time D/D0 of the particles 3-70 nm (tab_3d_kennwerte). SPT: Amsden xi of the measured particles "
                  "(radius-like model parameter), see tab_laengenskalen."])
    K.sidecar(f / "abb_laengenskalen_streckung", {"ratio_expanded_over_native": ratios, "spt_xi_nm": float(spt["Value (nm)"])})
    print(df[["Row", "Quantity", "Value (nm)", "Range low (nm)", "Range high (nm)"]].round(1).to_string(index=False))
    print("  expanded / native: " + ", ".join(f"{k_} {v:.2f}" for k_, v in ratios.items()))


if __name__ == "__main__":
    main()
