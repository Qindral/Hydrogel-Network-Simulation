"""
HyPoPy pore size in 3D with walls (user, 2026-12-17: "Ja, wir machen natürlich mit Wänden. Das ist ja ein Artefakt, wenn man die Wände
nicht berücksichtigt. Außerdem auch Wände zu allen Seiten"; "simuliere mit 42 Milligramm in 3D und bestimme mit HypoPy die Porengröße
... fig 4.22 Auch hier immer mit Wänden").

Networks: the Gauss Simulation (hydrosim.recon.netzwerke.network) of every reconstructed CPD image, C.NET_IMAGES_CPD_20 (20 mg/mL) and
C.NET_IMAGES_CPD_42 (42 mg/mL; user 2026-12-22 "alle Bilder CPD (20 und 42)"; scripts/auswertung_dez/rekonstruktion_42mg.py and
rekonstruktion_alle_cpd.py), native (lambda 1). Until 2026-12-22 only NET_IMAGES and NET_IMAGES_42.
Field: the whole reconstructed image field (W x H = OCC_BATCH_FIELD_NM) x slab depth D (99.5 % quantile of z, as the states), fibrils
as tubes of diameter D13_FIBRIL_D_NM (as the states of the diffusion), grid RECON_PORES_H_NM; walls on all six faces of the field
(hydrosim.recon.pores3d.slab_field: distance = min(distance to the fibril surface, distance to the faces); top face one fibril radius
above z = 0, as slab_field).
Measured in the central WINDOW_NM x WINDOW_NM column of the field (the 300 nm simulation window of the 20 mg/mL states; the lateral walls
of the field are >= 126 nm away from it, so the window sees its neighbour fibrils):
  d_EDM_3D_nm        HyPoPy EDM pore size in 3D, factor HYPOPY_3D_EDM_FACTOR x mean distance over the pore voxels (hydrosim.pores3d.
                     edm_pore_diameter), whole depth 0..D - the value of figure 4.22 and its tables (user, 2026-12-17: "Tabellenwert
                     und Grafikwert muss derselbe sein ... nur mit Wänden ... Kern war nur ein Test und wird nicht gemacht")
  solid fraction of the column.
Expanded networks (user, 2026-12-22: "Alle Cavity werte sollen mit Hypopy berechnet werden (d_EDM)"; "es sollen einfach über die
rekonstruierten Netzwerke die Cavity ausgewertet werden"): the same measurement on every 20 mg/mL network stretched isotropically by
lambda = C.NET_LAMBDAS_PAAR[1] (affine: fibril axes, field, depth and window x lambda; tube diameter D13_FIBRIL_D_NM unchanged, as the
expanded diffusion states). 42 mg/mL only at lambda 1 (C.NET_LAMBDAS_42_SHOWN).
Known answer (tests/test_validation.py::test_poren_3d_waende_known_answer): an empty walled cube of side a gives d_EDM,3D = a; stretched
by lambda it gives lambda a.

Output AUSWERTUNG_DEZ/Netzwerke_3D/Poren_Waende: poren_3d_waende.csv (per network, lambda 1), poren_3d_waende_mittel.csv (per
concentration, lambda 1), poren_3d_waende_lambda.csv and poren_3d_waende_lambda_mittel.csv (per network / concentration and lambda,
lambda 1 and the expanded lambda), liesmich.txt. Figure 4.22 (abb_sem4_abb41_3d.py) reads poren_3d_waende.csv.

Run from file: scripts/auswertung_dez/poren_3d_waende.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import _dez as Z  # noqa: E402
from hydrosim import pores3d as P3  # noqa: E402

C = Z.C
WINDOW_NM = C.D13_WINDOW_NM
OUT_SUB = ("Netzwerke_3D", "Poren_Waende")


def out_folder():
    p = Z.folder(OUT_SUB[0]) / OUT_SUB[1]
    p.mkdir(parents=True, exist_ok=True)
    return p


def window_edm(F, zc, h, field_wh, depth, window_nm, factor):
    """d_EDM,3D (factor x mean distance over F > 0) and solid fraction in the central window_nm column of a walled field F (axes x, y,
    z; node spacing h; z coordinates zc) over the depth range 0..depth."""
    xs, ys = np.arange(F.shape[0]) * h, np.arange(F.shape[1]) * h
    x0, y0 = 0.5 * (field_wh[0] - window_nm), 0.5 * (field_wh[1] - window_nm)
    cx, cy = (xs >= x0) & (xs <= x0 + window_nm), (ys >= y0) & (ys <= y0 + window_nm)
    cz = (zc >= 0.0) & (zc <= depth)
    Fc = F[np.ix_(cx, cy, cz)]
    return P3.edm_pore_diameter(Fc, factor)[0], float((Fc <= 0).mean())


def stretch(rods, box, window_nm, lam):
    """Isotropic affine expansion by lam of fibril axes (origin at the field corner), field box (W, H, D) and measuring window."""
    return [np.asarray(q, float) * lam for q in rods], tuple(float(v) * lam for v in box), window_nm * lam


def analyse(image, lam=1.0):
    from hydrosim.recon import netzwerke as NW
    from hydrosim.recon import pores3d as RP
    net = NW.network(image)
    o = np.array([net.origin[0], net.origin[1], 0.0])
    rods, (W, H, D), win = stretch([np.asarray(q, float) - o for q in net.rods], net.box, WINDOW_NM, lam)
    h, r = C.RECON_PORES_H_NM, 0.5 * C.D13_FIBRIL_D_NM
    F, zc = RP.slab_field(rods, W, H, D, h, r)
    d, solid = window_edm(F, zc, h, (W, H), D, win, C.HYPOPY_3D_EDM_FACTOR)
    return {"image": image, "conc_mg_ml": int(image.split("mg_")[0]), "lambda": lam, "field_nm": f"{W:.0f} x {H:.0f}", "depth_nm": D,
            "fibrils": len(net.rods), "d_EDM_3D_nm": d, "solid_fraction": solid,
            "grid_nm": h, "fibril_d_nm": C.D13_FIBRIL_D_NM, "edm_factor": C.HYPOPY_3D_EDM_FACTOR}


def main():
    out = out_folder()
    rows = []
    for im in (*C.NET_IMAGES_CPD_20, *C.NET_IMAGES_CPD_42):
        rows.append(analyse(im))
        r = rows[-1]
        print(f"  {im}: d_EDM,3D {r['d_EDM_3D_nm']:.1f} nm, solid {r['solid_fraction']:.3f}, "
              f"depth {r['depth_nm']:.0f} nm", flush=True)
    T = pd.DataFrame(rows)
    M = (T.groupby("conc_mg_ml").agg(networks=("image", "size"), d_EDM_3D_mean_nm=("d_EDM_3D_nm", "mean"),
                                    d_EDM_3D_sd_nm=("d_EDM_3D_nm", "std"), solid_fraction_mean=("solid_fraction", "mean"),
                                    depth_mean_nm=("depth_nm", "mean")).reset_index())
    Z.write_data(T, out / "poren_3d_waende")
    Z.write_data(M, out / "poren_3d_waende_mittel")
    lam = C.NET_LAMBDAS_PAAR[1]
    rows_l = []
    for im in C.NET_IMAGES_CPD_20:
        rows_l.append(analyse(im, lam))
        print(f"  {im}, lambda {lam:g}: d_EDM,3D {rows_l[-1]['d_EDM_3D_nm']:.1f} nm", flush=True)
    TL = pd.concat([T, pd.DataFrame(rows_l)], ignore_index=True)
    ML = (TL.groupby(["conc_mg_ml", "lambda"]).agg(networks=("image", "size"), d_EDM_3D_mean_nm=("d_EDM_3D_nm", "mean"),
                                                  d_EDM_3D_sd_nm=("d_EDM_3D_nm", "std"),
                                                  solid_fraction_mean=("solid_fraction", "mean")).reset_index())
    Z.write_data(TL, out / "poren_3d_waende_lambda")
    Z.write_data(ML, out / "poren_3d_waende_lambda_mittel")
    (out / "liesmich.txt").write_text(
        "HyPoPy-Porengröße in 3D mit Wänden an allen sechs Seiten des rekonstruierten Bildfelds (Gauss Simulation, lambda 1), gemessen "
        f"in der zentralen {WINDOW_NM:g} x {WINDOW_NM:g} nm-Säule.\nd_EDM_3D = {C.HYPOPY_3D_EDM_FACTOR:g} x mittlerer Abstand zur "
        "nächsten Fibrillenoberfläche oder Wand über alle Porenvoxel, ganze Tiefe.\n"
        f"Fibrillendurchmesser {C.D13_FIBRIL_D_NM:g} nm, Gitter {C.RECON_PORES_H_NM:g} nm. Skript: scripts/auswertung_dez/poren_3d_waende.py\n",
        encoding="utf-8")
    print(ML.round(2).to_string(index=False))


if __name__ == "__main__":
    main()
