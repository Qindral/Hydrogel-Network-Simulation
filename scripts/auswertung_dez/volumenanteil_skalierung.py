"""
Shrinkage of the CPD network from the protein volume fraction (user, 2026-12-22: "ich weiß, dass man den erwarteten protein volume
fraction mit der simulierten vergleichen kann und dann zahlen bei rauskommen - vollziehe das rechnerisch nach und mache einen Eintrag";
the 23 % / 4 % in Data.tex were guessed).

Expected (native) volume fraction: phi_nat = c / rho (config.polymer_volume_fraction, rho = C.POLYMER_DENSITY_G_PER_CM3 = 1.35 g/cm^3):
1.48 % at 20 mg/mL, 3.11 % at 42 mg/mL.
Reconstructed volume fraction phi_rek: solid fraction of each 3D reconstruction (tubes of D13_FIBRIL_D_NM = 10 nm around the centre
lines, whole depth, central 300 nm column; solid_fraction of poren_3d_waende.csv, the networks of figure 4.19).
Model (the same as the expansion of the reconstructions, hydrosim.expand: isotropic linear scaling by lambda with the fibril contour
length and diameter kept, phi = phi_0 / lambda^3): if all protein is in the fibrils and CPD shrinks the gel isotropically by the linear
factor 1/lambda, then
    lambda = (phi_rek / phi_nat)^(1/3),   linear shrinkage s = 1 - 1/lambda,   volume shrinkage 1 - 1/lambda^3.
lambda is the expansion that brings the reconstruction back to the native volume fraction. Caveats (in the caption material):
fibrils hidden below the visible depth are missing in the reconstruction (phi_rek and lambda too low); the 10 nm tube is the dried,
platinum-corrected fibril, the native fibril is 12.5 nm (phi_rek with 12.5 nm tubes would be (12.5/10)^2 = 1.56 x larger, lambda 1.16 x).
Per network and per concentration (mean +- SD over the networks; lambda also from the mean phi).
Known answer: tests/test_validation.py::test_volumenanteil_skalierung_known_answer.
Output AUSWERTUNG_DEZ/Netzwerke_3D/Poren_Waende: volumenanteil_skalierung.csv (per network), volumenanteil_skalierung_mittel.csv.
Run from file: scripts/auswertung_dez/volumenanteil_skalierung.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import _dez as Z  # noqa: E402

C = Z.C


def scale(phi_rek, phi_nat):
    """lambda = (phi_rek / phi_nat)^(1/3), linear and volume shrinkage of the dried network relative to the native gel."""
    lam = np.cbrt(np.asarray(phi_rek, float) / phi_nat)
    return lam, 1.0 - 1.0 / lam, 1.0 - 1.0 / lam ** 3


def main():
    from poren_3d_waende import out_folder
    out = out_folder()
    T = pd.read_csv(out / "poren_3d_waende.csv", encoding="utf-8-sig")
    T["phi_native"] = [C.polymer_volume_fraction(float(c)) for c in T.conc_mg_ml]
    T["phi_reconstruction"] = T.solid_fraction
    T["lambda"], T["linear_shrinkage"], T["volume_shrinkage"] = scale(T.phi_reconstruction, T.phi_native)
    rows = []
    for c, g in T.groupby("conc_mg_ml"):
        pn = float(g.phi_native.iloc[0])
        lam_m, s_m, v_m = scale(g.phi_reconstruction.mean(), pn)
        rows.append({"conc_mg_ml": c, "networks": len(g), "phi_native": pn, "phi_reconstruction_mean": g.phi_reconstruction.mean(),
                     "phi_reconstruction_sd": g.phi_reconstruction.std(), "lambda_from_mean_phi": float(lam_m),
                     "linear_shrinkage_from_mean_phi": float(s_m), "volume_shrinkage_from_mean_phi": float(v_m),
                     "lambda_mean": g["lambda"].mean(), "lambda_sd": g["lambda"].std(), "lambda_min": g["lambda"].min(),
                     "lambda_max": g["lambda"].max(), "density_g_cm3": C.POLYMER_DENSITY_G_PER_CM3,
                     "fibril_d_reconstruction_nm": C.D13_FIBRIL_D_NM})
    M = pd.DataFrame(rows)
    Z.write_data(T[["image", "conc_mg_ml", "depth_nm", "phi_native", "phi_reconstruction", "lambda", "linear_shrinkage",
                    "volume_shrinkage"]], out / "volumenanteil_skalierung")
    Z.write_data(M, out / "volumenanteil_skalierung_mittel")
    for r in M.itertuples():
        print(f"  {r.conc_mg_ml} mg/mL ({r.networks} networks): phi native {r.phi_native:.4f}, reconstruction "
              f"{r.phi_reconstruction_mean:.4f} ± {r.phi_reconstruction_sd:.4f} -> lambda {r.lambda_from_mean_phi:.3f} "
              f"(networks {r.lambda_mean:.3f} ± {r.lambda_sd:.3f}, {r.lambda_min:.2f}-{r.lambda_max:.2f}), linear shrinkage "
              f"{100 * r.linear_shrinkage_from_mean_phi:.0f} %, volume shrinkage {100 * r.volume_shrinkage_from_mean_phi:.0f} %")


if __name__ == "__main__":
    main()
