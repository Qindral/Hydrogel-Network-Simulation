"""
Appendix pages of every reconstruction (user, 2026-12-22: "alle Rekonstruktionen hier abspeichern. E:\\...\\PhD Dis Bilder\\Appendix\\
Rekonstruktion"; layout of 2026-12-22, user: "in dem Appendix sollen die Rendere Bilder V3 aufgeführt werden immer 4 pro Bild:
A) zeigt SEM B) zeigt rendert SEM C) zeigt Draufsicht D) zeigt Seitenansicht. Caption zeigt Cavity"; "Alle Cavity werte sollen mit
Hypopy berechnet werden (d_EDM)").
Images: every reconstructed CPD image, C.NET_IMAGES_CPD_20 and C.NET_IMAGES_CPD_42 (Gauss Simulation, hydrosim.recon.netzwerke.network,
current depth model). Field = the whole reconstructed field (OCC_BATCH_FIELD_NM, centre of the image).
Per image, folder APPENDIX/<image>/ (every file with a CSV of the same name, user 2026-12-22), every panel 0.5 linewidth (drawn 7.8 cm):
  <image>_A_sem.png         measured SEM image of the field (observed.npy of the fit = the TIFF crop), contrast 0.5-99.8 %, scale bar
  <image>_B_gerendert.png   rendered SEM image of the reconstruction (rendered.npy of the Gauss Simulation fit) on the grey scale of A
                            (same absolute limits); CSV with the grey limits and the agreement with A (RMS, correlation)
  <image>_C_draufsicht.png  3D reconstruction from above, renderer and camera of figure abb_rek1_netzwerk (_three.py, the user's
                            Data_Chapter_Draufsicht.json moved to the box of this field, _three.transfer)
  <image>_D_seite.png       from the front above (Data_Chapter_seite.json), aspect SIDE_RATIO
  <image>_caption.txt       caption material
Pore size of the caption: HyPoPy d_EDM in 3D with walls in the central column of the field, the value of figure 4.22
(poren_3d_waende.csv; run scripts/auswertung_dez/poren_3d_waende.py first).
Overview: APPENDIX/anhang_rekonstruktionen.csv (per image: field, D, slab depth, rods, d_EDM, solid fraction, agreement of B with A),
APPENDIX/anhang_rekonstruktionen.tex (LaTeX snippet, one figure per image in the order of table tab:app:recon_networks; caption rules of the user 2026-12-22: no file names, no
pixel-level details, units with "/"; paths relative to Pictures).
Images whose folder holds all four PNGs and the summary are skipped (delete the folder to redo).
Run from file: scripts/auswertung_dez/anhang_rekonstruktionen.py [--only NAME ...]
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import _dez as Z  # noqa: E402
import abb_rek1_netzwerk_einzeln as R1  # noqa: E402
import poren_3d_waende as PW  # noqa: E402
from hydrosim.recon import netzwerke as NW  # noqa: E402

C = Z.C
APPENDIX = Path(r"E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Appendix\Rekonstruktion")   # from user, 2026-12-22
HALF = "styleguide_half"         # user 2026-12-22: four panels per image (two by two)
SIDE_RATIO = 1.8                 # set by Claude: width / height of the side view (box of 829 x 553 x ~100 nm seen from the front above)
PANELS = ("A_sem", "B_gerendert", "C_draufsicht", "D_seite")


def lines_of(net):
    o = np.array([net.origin[0], net.origin[1], 0.0])
    r = 0.5 * C.D13_FIBRIL_D_NM
    runs = [np.asarray(q, float) - o for q in net.rods]
    arc = np.array([np.linalg.norm(np.diff(P, axis=0), axis=1).sum() for P in runs])
    lines = [P * np.array([1.0, -1.0, -1.0]) for P, a in zip(runs, arc) if a >= 2 * r]
    zz = np.concatenate([P[:, 2] for P in runs])
    W, H, D = (float(v) for v in net.box)
    return lines, runs, (W, H, max(D, float(zz.max()) + r)), zz


def pores_of(image):
    """d_EDM,3D and solid fraction of the image from poren_3d_waende.csv (figure 4.22)."""
    t = pd.read_csv(PW.out_folder() / "poren_3d_waende.csv", encoding="utf-8-sig").set_index("image")
    return float(t.loc[image, "d_EDM_3D_nm"]), float(t.loc[image, "solid_fraction"])


def one(image):
    out = APPENDIX / image
    summ = out / f"{image}_zusammenfassung.json"
    if all((out / f"{image}_{p}.png").exists() for p in PANELS) and summ.exists():
        return json.loads(summ.read_text(encoding="utf-8"))
    out.mkdir(parents=True, exist_ok=True)
    net = NW.network(image)
    px = net.pixel_nm
    obs = np.load(NW.gauss_dir(image) / "observed.npy").astype(float)
    ren = np.load(NW.gauss_dir(image) / "rendered.npy").astype(float)
    if ren.shape != obs.shape:
        raise ValueError(f"{image}: rendered {ren.shape} and observed {obs.shape} differ")
    W, H, D = (float(v) for v in net.box)
    ratio = obs.shape[1] / obs.shape[0]
    lo, hi = (float(v) for v in np.percentile(obs, (0.5, 99.8)))
    _, _, bar = Z.image_figure(obs, px, None, out / f"{image}_A_sem", HALF, ratio=ratio, limits=(lo, hi))
    bar_nm = bar["scale_bar_nm"]
    Z.write_data(pd.DataFrame([{"image": image, "pixel_nm": px, "field_width_nm": W, "field_height_nm": H,
                                "field_origin_x_nm": net.origin[0], "field_origin_y_nm": net.origin[1], "width_px": obs.shape[1],
                                "height_px": obs.shape[0], "grey_low": lo, "grey_high": hi, "contrast": "0.5-99.8 % of the field",
                                "scale_bar_nm": bar_nm}]), out / f"{image}_A_sem")
    res_ = ren - obs
    agree = {"rendered_rms_residual_rel": float(np.sqrt(np.mean(res_ ** 2)) / (hi - lo)),
             "rendered_corr": float(np.corrcoef(ren.ravel(), obs.ravel())[0, 1])}
    Z.image_figure(ren, px, bar_nm, out / f"{image}_B_gerendert", HALF, ratio=ratio, limits=(lo, hi))
    Z.write_data(pd.DataFrame([{"image": image, "pixel_nm": px, "grey_low": lo, "grey_high": hi,
                                "contrast": "0.5-99.8 % of the measured field (panel A)", "source": str(NW.gauss_dir(image) / "rendered.npy"),
                                "renderer": "Gauss Simulation (V3) occlusion renderer, bell fitted to V1", "scale_bar_nm": bar_nm, **agree}]),
                  out / f"{image}_B_gerendert")
    lines, runs, L, zz = lines_of(net)
    checks = {}
    for key, view, rat in (("C_draufsicht", "draufsicht", ratio), ("D_seite", "seite", SIDE_RATIO)):
        cam, err = R1.panel_3d(lines, L, R1.VIEWS[view], bar_nm, rat, out / f"{image}_{key}", width=HALF)
        checks[key] = err
        Z.write_data(pd.concat([pd.DataFrame({"line": k, "X_nm": P[:, 0], "Y_nm": P[:, 1], "Z_nm": P[:, 2], "depth_nm": -P[:, 2]})
                                for k, P in enumerate(lines)]).assign(
            image=image, view=view, box_x_nm=L[0], box_y_nm=L[1], box_z_nm=L[2], tube_diameter_nm=C.D13_FIBRIL_D_NM,
            pieces_drawn=len(lines), rods=len(runs), D_ladder_nm=net.meta.get("D_nm"), scale_bar_nm=bar_nm, camera=json.dumps(cam),
            projection_check_max_px=err,
            frame="plot frame: x right, y up = -image y, z up = -depth, origin top left corner of the field at the top layer"),
            out / f"{image}_{key}")
    d_edm, solid = pores_of(image)
    row = {"image": image, "conc_mg_ml": int(image.split("mg_")[0]), "pixel_nm": px, "field_nm": f"{W:.0f} x {H:.0f}",
           "D_ladder_nm": net.meta.get("D_nm"), "slab_depth_nm": D, "box_depth_nm": L[2], "rods": len(runs), "pieces_drawn": len(lines),
           "depth_max_nm": float(zz.max()), "scale_bar_nm": bar_nm, "d_edm_3d_nm": d_edm, "solid_fraction": solid, **agree,
           "projection_check_C_px": checks["C_draufsicht"], "projection_check_D_px": checks["D_seite"],
           "chi2_per_pix": net.meta.get("chi2_per_pix")}
    Z.write_caption(out / image, "3D reconstruction", [
        f"{row['conc_mg_ml']} mg/mL; field {W:.0f} x {H:.0f} nm, slab depth {D:.0f} nm.",
        "A: SEM image. B: reconstruction rendered as SEM image (same grey scale). C: top view. D: side view. Colour: depth (bright = top).",
        f"Pore size d_EDM,3D = {d_edm:.0f} nm."])
    summ.write_text(json.dumps(row, indent=1), encoding="utf-8")
    print(f"  {image}: d_EDM {d_edm:.1f} nm, r(B, A) {agree['rendered_corr']:.2f}, checks {checks['C_draufsicht']:.2f}/"
          f"{checks['D_seite']:.2f} px", flush=True)
    return row


def mag_label(image):
    """Magnification for the caption, '500kx' -> '500\\,kx' (no file names in captions, user 2026-12-22)."""
    part = next(p for p in image.split("_") if p.endswith("kx"))
    return f"{part[:-2]}\\,kx"


def table_order(rows):
    """Order of the appendix network table tab:app:recon_networks: concentration, pixel size, image name (numbers 1-12)."""
    return sorted(rows, key=lambda r: (r["conc_mg_ml"], round(r["pixel_nm"], 2), r["image"]))


def tex(rows):
    out = []
    for k, r in enumerate(table_order(rows), start=1):
        im = r["image"]
        p = f"Appendix/Rekonstruktion/{im}/{im}"

        def sub(key, cap):
            return (rf"\begin{{subfigure}}[t]{{0.49\linewidth}}\centering\includegraphics[width=\linewidth]{{{p}_{key}.png}}"
                    rf"\caption{{{cap}}}\end{{subfigure}}")
        field = r["field_nm"].replace(" x ", r" $\times$ ")
        out.append(rf"""\begin{{figure}}[htbp]
    \centering
    {sub("A_sem", "SEM image")}\hfill
    {sub("B_gerendert", "Rendered SEM image")}\\[4pt]
    {sub("C_draufsicht", "Top view")}\hfill
    {sub("D_seite", "Side view")}
    \caption[Reconstruction of network {k}]{{\textbf{{Reconstruction of Network {k}}} ({r['conc_mg_ml']}\,mg/mL, {mag_label(im)}; \cref{{tab:app:recon_networks}}). (A) SEM image, (B) reconstruction rendered as SEM image on the same grey scale, (C) top view and (D) side view of the 3D reconstruction (colour: depth, bright at the top). Field {field}\,nm, slab depth {r['slab_depth_nm']:.0f}\,nm. Pore size $d_\mathrm{{EDM,3D}} = {r['d_edm_3d_nm']:.0f}$\,nm. Scale bars {r['scale_bar_nm']:g}\,nm.}}
    \label{{fig:app:recon_{k}}}
\end{{figure}}
""")
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description="appendix pages of every reconstruction")
    ap.add_argument("--only", nargs="*", default=None)
    args = ap.parse_args()
    images = [im for im in (*C.NET_IMAGES_CPD_20, *C.NET_IMAGES_CPD_42) if args.only is None or im in args.only]
    rows = [one(im) for im in images]
    APPENDIX.mkdir(parents=True, exist_ok=True)
    if args.only is None:
        Z.write_data(pd.DataFrame(rows), APPENDIX / "anhang_rekonstruktionen")
        (APPENDIX / "anhang_rekonstruktionen.tex").write_text(tex(rows), encoding="utf-8")


if __name__ == "__main__":
    main()
