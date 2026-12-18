"""
Current SPT values of the Data chapter for the Dez figures (user, 2026-12-17: "Zum Amsdenfit: Die Daten sind nicht die aktuellen. xi ist
jetzt bei 20 nm, die daten dafür sind im ... spt_figure_data.pkl gespeichert"; "stelle die beiden SPT Messdaten als Sterne in Pink mit
pinken Amsdenfit dar").

table()       table "amsden_ratios" of C.GD_SPT_FIGURE_PKL (read-only): per nominal size the DLS diameter, D_eff/D0 and its error, plus
              the DLS label (dls/labels) and the creation time of the pkl.
amsden_fit()  the SPT Amsden fit exactly as Hydrogel-Data-Analysis fig_deff_d0_size.check_and_fit (figure 4.7): its own function
              MSD_Deff_over_D0_vs_Size_20mg_Amsden.fit_amsden (imported, not copied), r_s = DLS diameter / 2, weighted with the errors,
              r_f fixed at FIBRIL_DIAMETER_NM / 2 = 5 nm (mode "fixed"); 2026-12-17: xi = 20.1 +- 0.9 nm.
SPT_COLOR, SPT_MARKER, SPT_MS: pink stars and pink fit line (pink = _dez.SPT_COLOR, set by the user; star size set by Claude).
"""
import pickle

import numpy as np

import _dez as Z
from hydrosim import config as C
from hydrosim import transport_analysis as TA

SPT_COLOR = Z.SPT_COLOR               # pink of the figure rules (_dez.py, tone set by the user 2026-12-17)
SPT_MARKER = "*"
SPT_MS = 8.0                         # set by Claude: a star looks smaller than a circle of the same size (circles 4 pt)


def table():
    d = pickle.load(open(C.GD_SPT_FIGURE_PKL, "rb"))
    t = d["amsden_ratios"].copy().sort_values("dls_diameter_nm").reset_index(drop=True)
    t["label_dls_nm"] = [d["dls"]["labels"][float(s)] for s in t["nominal_size_nm"]]
    t["pkl_created"] = str(d["created"])
    return t


def amsden_fit(t=None):
    t = table() if t is None else t
    A = TA.user_amsden()
    if A.R_F_MODE != "fixed" or A.FIBRIL_DIAMETER_NM != 10:
        raise ValueError("MSD_Deff_over_D0_vs_Size_20mg_Amsden: r_f must be fixed at 5 nm (as fig_deff_d0_size.check_and_fit)")
    res = A.fit_amsden(t["dls_diameter_nm"].to_numpy() / 2, t["deff_over_d0"].to_numpy(), t["deff_over_d0_err"].to_numpy(),
                       mode="fixed")
    if not np.isfinite(res["xi_nm"]):
        raise ValueError("SPT Amsden fit failed")
    return {"xi_nm": float(res["xi_nm"]), "xi_err_nm": float(res["xi_err_nm"]), "r_f_nm": float(res["r_f_nm"]),
            "chi2_red": float(res["chi2_red"])}
