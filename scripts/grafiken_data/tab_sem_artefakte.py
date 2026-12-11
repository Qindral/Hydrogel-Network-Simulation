"""
SEM table (user, 2026-12-07): "Artefakte von Lyo und CPD, je mit Richtung (Pore größer/kleiner) und geschätzter Größenordnung."

Magnitudes are computed from this work's data where possible (read-only):
  Lyo pore size           local thickness of the Lyo fields with QC "ok" (GD_HYPOPY_RUN/Porengroesse_pro_Bildfeld.csv)
  native length scale     Amsden xi of the SPT data (summary.json "measured" of the V1 swelling match, frozen archive
                          TORCH_SIM_ARCHIVE/Zustaende/D13_IMAGE, user's fit_amsden) and xi_rheo
                          (Rheology/table4_mesh_size.csv, pooled < 10 d)
  42 / 20 ratio           output of abb_sem2_porengroessen_20_42.py (abb_sem2_verhaeltnis.csv; run that first)
  CPD shrinkage           lambda* of the swelling match (same V1 summary.json; model assumption, isotropic; not recomputed for the
                          Gauss Simulation, user 2026-12-10: V1 is not computed again)
  projection              loose vs restrictive d_EDM (abb_sem2_verhaeltnis.csv) and 3D vs 2D pore size of image 013 (native state of
                          the pipeline C.RECON_PIPELINE, hydrosim.recon.netzwerke.state_dir; new version 2026-12-10)
  coating                 Pt layer GD_PT_COATING_NM = 1.3 nm (user, 2026-12-10)
Literature keys are the ones of the discussion chapter (Discussion.tex, sec. disc:sem); the directions are physical, the magnitudes
of the literature rows are not estimated here ("not quantified").
Output GD_OUT/01_SEM_Praeparation: tab_sem_artefakte.csv | .pdf | .tex (booktabs, for the thesis), sidecar .json.

Run from file: scripts/grafiken_data/tab_sem_artefakte.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import _common as K  # noqa: E402
from hydrosim.recon import netzwerke as NW  # noqa: E402

C = K.C
RHEO_TABLE = C.OUTPUT_ROOT.parent / "Rheology" / "table4_mesh_size.csv"   # from Hydrogel-Data-Analysis Rheology (read-only)


def inputs():
    fields = K.hypopy_fields()
    lyo = fields[(fields["Batch"] == "Lyo") & (fields["QC"] == "ok")]
    S = json.loads((Path(C.TORCH_SIM_ARCHIVE) / "Zustaende" / C.D13_IMAGE / "summary.json").read_text(encoding="utf-8"))
    st = json.loads((NW.state_dir(C.D13_IMAGE, 1.0) / "state.json").read_text(encoding="utf-8"))
    rheo = pd.read_csv(RHEO_TABLE, encoding="utf-8-sig")
    xi_rheo = float(rheo.loc[rheo["level"].astype(str).str.startswith("pooled"), "xi_affine_nm"].iloc[0])
    rat = pd.read_csv(K.folder("sem") / "abb_sem2_verhaeltnis.csv", encoding="utf-8-sig").set_index("quantity")
    return {"lyo_lt_um": float(lyo["lt_nm"].mean() / 1000), "lyo_lt_sd_um": float(lyo["lt_nm"].std(ddof=1) / 1000),
            "lyo_n": len(lyo), "xi_amsden_nm": S["measured"]["xi_nm"], "xi_rheo_nm": xi_rheo,
            "ratio": float(rat.loc["HyPoPy d_EDM, mean of thresholds", "ratio_42_20"]),
            "ratio_err": float(rat.loc["HyPoPy d_EDM, mean of thresholds", "ratio_err"]),
            "d_loose_20": float(rat.loc["HyPoPy d_EDM, loose", "mean_20_nm"]),
            "d_strict_20": float(rat.loc["HyPoPy d_EDM, restrictive", "mean_20_nm"]),
            "lambda_star": S["lambda_star"], "cavity3d_nm": st["geometry"]["cavity_lt_mean_nm"],
            "lt2d_cuts_nm": st["hypopy"]["lt_mean_nm"][0], "pipeline_3d": C.RECON_PIPELINE, "lt_cpd20_nm": float(rat.loc["Local thickness, mean of thresholds",
                                                                                          "mean_20_nm"])}


def rows(v):
    lo, hi = C.GD_EXPECTED_RATIO_42_20
    f_lyo = v["lyo_lt_um"] * 1000 / np.array([v["xi_amsden_nm"], v["xi_rheo_nm"]])
    shrink = 1 - 1 / v["lambda_star"]
    return [
        ("Lyophilisation", "Ice crystals grow during freezing; the pores are their imprints", "larger",
         f"~{f_lyo.min():.0f}-{f_lyo.max():.0f}x (~2.5 orders of magnitude): {v['lyo_lt_um']:.1f} ± {v['lyo_lt_sd_um']:.1f} µm "
         f"(LT, {v['lyo_n']} fields) vs. native {v['xi_rheo_nm']:.1f}-{v['xi_amsden_nm']:.1f} nm",
         "this work; OBrien2005, MartinezGarcia2022, Deville2008, Aston2016, Kaberova2020"),
        ("Lyophilisation", "Fibrils pushed together into walls/lamellae between the crystals", "larger (walls instead of a fibril mesh)",
         "included in the factor above; fibrils not resolved", "this work (fig. SEM 1)"),
        ("Lyophilisation", "Collapse of walls and lamellae on drying", "smaller (locally)",
         "not quantified; collapsed fields excluded by QC", "HyPoPy QC of GD_HYPOPY_RUN"),
        ("CPD", "Shrinkage during the ethanol series and critical point drying", "smaller",
         f"~{100 * shrink:.0f} % linear (model: swelling factor λ* = {v['lambda_star']:.2f} matches SPT)",
         "this work (swelling figure, model assumption); Jayawardena2023, Leonidakis2017, Kaberova2020"),
        ("CPD", "Fibril bundling and collapse of the fragile network (gravity, drying)", "larger",
         f"42/20 mg/mL ratio {v['ratio']:.2f} ± {v['ratio_err']:.2f} instead of {lo:.2f}-{hi:.2f}: factor "
         f"{v['ratio'] / hi:.1f}-{v['ratio'] / lo:.1f} concentration-dependent distortion",
         "this work (fig. SEM 2)"),
        ("CPD", "2D projection of a 3D layer (fibrils of different depth close pores in the image)", "smaller",
         f"restrictive vs loose threshold {v['d_strict_20'] / v['d_loose_20']:.2f}x; 3D cavity of image 013 "
         f"{v['cavity3d_nm']:.0f} nm vs 2D LT {v['lt_cpd20_nm']:.0f} nm",
         "this work (HyPoPy thresholds, 3D reconstruction)"),
        ("CPD", "Pt coating thickens every fibril", "smaller",
         f"~{2 * C.GD_PT_COATING_NM:.1f} nm on the diameter (2 x {C.GD_PT_COATING_NM:g} nm Pt)",
         "Methods (sputter coating)"),
    ]


def main():
    print("SEM table: preparation artefacts")
    v = inputs()
    df = pd.DataFrame(rows(v), columns=["Preparation", "Artefact", "Effect on pore size", "Estimated magnitude", "Basis"])
    f = K.folder("sem")
    K.write_data(df, f / "tab_sem_artefakte", "Preparation artefacts of lyophilisation and CPD",
                 ["Magnitudes from this work's data (sources in the script docstring); literature keys as in Discussion.tex.",
                  "CPD shrinkage from the swelling model is a model assumption, not a measurement."])
    tex = ["\\begin{tabular}{@{}p{2.0cm}p{4.4cm}p{2.2cm}p{5.0cm}@{}}", "\\toprule",
           "Preparation & Artefact & Pore size & Estimated magnitude \\\\", "\\midrule"]
    for r in df.itertuples(index=False):
        tex.append(" & ".join(str(x).replace("%", "\\%").replace("±", "$\\pm$").replace("λ*", "$\\lambda^*$")
                              .replace("µm", "\\textmu m") for x in r[:4]) + " \\\\")
    tex += ["\\bottomrule", "\\end{tabular}"]
    (f / "tab_sem_artefakte.tex").write_text("\n".join(tex), encoding="utf-8")
    K.sidecar(f / "tab_sem_artefakte", {"inputs": v, "rows": df.to_dict(orient="records")})
    print(df.to_string())


if __name__ == "__main__":
    main()
