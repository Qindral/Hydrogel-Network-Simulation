"""
Networks of every SEM image below 2 nm/px, saved and rendered in the 3D perspective (user, 2026-12-17: "Außerdem speichere zu jedem Bild
unter mpp < 2 nm das Netzwerk ab und erstelle ein Bild mit der Perspektive").

Images: C.NET_IMAGES (the 20 mg/mL CPD images with pixel size < GD_MAX_PIXEL_NM = 2 nm, user 2026-12-10). Pipeline C.RECON_PIPELINE
(Gauss Simulation). Per image two networks:
  fenster    the simulated network = dataset network.pkl of the native state (hydrosim.recon.netzwerke.state_dir(image, 1); the user:
             "Starte immer die Daten aus dem Datensatz der pkl datei"): lines of mirror copy 0 = the D13_WINDOW_NM x D13_WINDOW_NM
             window x slab depth on which pores and diffusion were computed (fibril pieces and junction contact pieces), window
             position in the image in the metadata
  bild       the whole reconstruction of the image (hydrosim.recon.netzwerke.network: fibrils of the Gauss Simulation, image field x
             slab depth D), for an overview
Saved per network: <image>_<fenster|bild>_mittellinien.csv (line, kind, point; x, y, depth in nm in the coordinates of the source: window
corner at 0 / image coordinates; and the plot coordinates X, Y, Z of the render), and one JSON with box, origin, counts, camera.
Rendered (_dez.render_figure: azimuth 20, elevation 12, FOV 35, d = 1.15 R / sin(FOV/2), floor + wall, scene light at 30 deg,
shadows, closed tubes of diameter D13_FIBRIL_D_NM, colour of the user's template, box edges black 0.8 pt): <image>_fenster_3d.png
(square, half width) and <image>_bild_3d.png (1.42:1, full width). PNG at 600 dpi.

Output AUSWERTUNG_DEZ/Netzwerke_3D/<image>/, overview netzwerke_uebersicht.csv.

Run from file: scripts/auswertung_dez/netzwerke_bilder_3d.py [--bilder NAME ...]
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import _dez as Z  # noqa: E402
from abb_rek1_netzwerk_einzeln import window  # noqa: E402
from hydrosim.recon import netzwerke as NW  # noqa: E402

K, C = Z.K, Z.C


def save_lines(lines, kinds, plot_lines, path):
    rows = [pd.DataFrame({"line": k, "kind": kinds[k], "point": np.arange(len(P)), "x_nm": P[:, 0], "y_nm": P[:, 1], "depth_nm": P[:, 2],
                          "X_plot_nm": Q[:, 0], "Y_plot_nm": Q[:, 1], "Z_plot_nm": Q[:, 2]})
            for k, (P, Q) in enumerate(zip(lines, plot_lines))]
    Z.write_data(pd.concat(rows, ignore_index=True), path)


def one(image, out):
    d = out / image
    d.mkdir(parents=True, exist_ok=True)
    w = window(image, 1.0)
    L = w["L"]
    pl = Z.plot_coords(w["lines"], *L)
    save_lines(w["lines"], w["kinds"], pl, d / f"{image}_fenster_mittellinien")
    cam_w = Z.render_figure(L, pl, d / f"{image}_fenster_3d", "half", 1.0)
    net = NW.network(image)
    W, H, D = net.box
    ox, oy = net.origin
    lines = [np.asarray(q, float) for q in net.fibrils]
    rel = [np.column_stack([q[:, 0] - ox, q[:, 1] - oy, q[:, 2]]) for q in lines]
    plb = Z.plot_coords(rel, W, H, D)
    save_lines(lines, ["fibril"] * len(lines), plb, d / f"{image}_bild_mittellinien")
    cam_b = Z.render_figure((W, H, D), plb, d / f"{image}_bild_3d", "full", Z.RATIO, supersample=1)
    lengths = np.array([NW.length3d(q) for q in lines])
    meta = {"image": image, "pipeline": C.RECON_PIPELINE, "pixel_nm": net.pixel_nm,
            "fenster": {"source": str(w["state_dir"] / "network.pkl"), "box_nm": L.tolist(), "window_lo_nm": w["lo"].tolist(),
                        "window_hi_nm": w["hi"].tolist(), "fibril_pieces": sum(k == "fibril" for k in w["kinds"]),
                        "contact_pieces": sum(k == "contact" for k in w["kinds"]), "camera": cam_w},
            "bild": {"source": "hydrosim.recon.netzwerke.network (Gauss Simulation, rods_z.json)", "box_nm": [W, H, D],
                     "origin_nm": [ox, oy], "fibrils": len(lines), "length_median_nm": float(np.median(lengths)),
                     "points_deeper_than_slab": int(sum((q[:, 2] > D).sum() for q in lines)), "camera": cam_b}}
    K.sidecar(d / f"{image}_netzwerk", meta)
    print(f"  {image}: window {L[0]:.0f} x {L[1]:.0f} x {L[2]:.0f} nm ({len(w['lines'])} lines), image {W:.0f} x {H:.0f} x {D:.0f} nm "
          f"({len(lines)} fibrils)", flush=True)
    return {"image": image, "pixel_nm": net.pixel_nm, "window_box_nm": " x ".join(f"{v:.1f}" for v in L),
            "window_lines": len(w["lines"]), "image_box_nm": f"{W:.1f} x {H:.1f} x {D:.1f}", "image_fibrils": len(lines),
            "fibril_length_median_nm": float(np.median(lengths)), "folder": str(d)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bilder", nargs="*", default=list(C.NET_IMAGES))
    a = ap.parse_args()
    out = Z.folder("Netzwerke_3D")
    for im in a.bilder:
        if im not in C.NET_IMAGES:
            raise ValueError(f"{im} is not in C.NET_IMAGES (< 2 nm/px)")
    rows = [one(im, out) for im in a.bilder]
    if set(a.bilder) == set(C.NET_IMAGES):
        Z.write_data(pd.DataFrame(rows), out / "netzwerke_uebersicht")


if __name__ == "__main__":
    main()
