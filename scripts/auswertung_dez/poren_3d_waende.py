"""
HyPoPy pore size in 3D with walls (user, 2026-12-17: "Ja, wir machen natürlich mit Wänden. Das ist ja ein Artefakt, wenn man die Wände
nicht berücksichtigt. Außerdem auch Wände zu allen Seiten"; "simuliere mit 42 Milligramm in 3D und bestimme mit HypoPy die Porengröße
... fig 4.22 Auch hier immer mit Wänden").

Networks: the Gauss Simulation (hydrosim.recon.netzwerke.network) of every image of C.NET_IMAGES (20 mg/mL) and C.NET_IMAGES_42
(42 mg/mL; scripts/auswertung_dez/rekonstruktion_42mg.py), native (lambda 1).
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
Known answer (tests/test_validation.py::test_poren_3d_waende_known_answer): an empty walled cube of side a gives d_EDM,3D = a.

Output AUSWERTUNG_DEZ/Netzwerke_3D/Poren_Waende: poren_3d_waende.csv (per network), poren_3d_waende_mittel.csv (per concentration),
liesmich.txt. Figure 4.22 (abb_sem4_abb41_3d.py) reads poren_3d_waende.csv.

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


def analyse(image):
    from hydrosim.recon import netzwerke as NW
    from hydrosim.recon import pores3d as RP
    net = NW.network(image)
    o = np.array([net.origin[0], net.origin[1], 0.0])
    W, H, D = (float(v) for v in net.box)
    h, r = C.RECON_PORES_H_NM, 0.5 * C.D13_FIBRIL_D_NM
    F, zc = RP.slab_field([np.asarray(q, float) - o for q in net.rods], W, H, D, h, r)
    d, solid = window_edm(F, zc, h, (W, H), D, WINDOW_NM, C.HYPOPY_3D_EDM_FACTOR)
    return {"image": image, "conc_mg_ml": int(image.split("mg_")[0]), "field_nm": f"{W:.0f} x {H:.0f}", "depth_nm": D,
            "fibrils": len(net.rods), "d_EDM_3D_nm": d, "solid_fraction": solid,
            "grid_nm": h, "fibril_d_nm": C.D13_FIBRIL_D_NM, "edm_factor": C.HYPOPY_3D_EDM_FACTOR}


def main():
    out = out_folder()
    rows = []
    for im in (*C.NET_IMAGES, *C.NET_IMAGES_42):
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
    (out / "liesmich.txt").write_text(
        "HyPoPy-Porengröße in 3D mit Wänden an allen sechs Seiten des rekonstruierten Bildfelds (Gauss Simulation, lambda 1), gemessen "
        f"in der zentralen {WINDOW_NM:g} x {WINDOW_NM:g} nm-Säule.\nd_EDM_3D = {C.HYPOPY_3D_EDM_FACTOR:g} x mittlerer Abstand zur "
        "nächsten Fibrillenoberfläche oder Wand über alle Porenvoxel, ganze Tiefe.\n"
        f"Fibrillendurchmesser {C.D13_FIBRIL_D_NM:g} nm, Gitter {C.RECON_PORES_H_NM:g} nm. Skript: scripts/auswertung_dez/poren_3d_waende.py\n",
        encoding="utf-8")
    print(M.round(2).to_string(index=False))


if __name__ == "__main__":
    main()
