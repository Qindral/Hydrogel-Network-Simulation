"""
Rendered SEM images of the Torch Simulation (V1) reconstructions (user, 2026-12-22: "Render alle rekonstuktionen mit v1 und lege sie in
den Ordner ...\\Python Scripts and Simm\\V1_renderer"; answer to the follow-up question: "V1-Renderbilder exportieren").
Nothing is recomputed: every image folder of the frozen archive C.TORCH_SIM_ARCHIVE / "Bilder" is read (read-only), i.e. the V1
reconstruction as the V1 stäbchen renderer rendered it in the batch run (simulated.jpg, recon/pipeline._figures: grey scale = 0.5-99.5 %
of the measured image, the same as measured.jpg, so the two are comparable as stored).
Per image, folder OUT/<image>/:
  <image>_V1_gerendert.png   simulated.jpg as PNG 600 dpi, 0.5 linewidth (7.8 cm, as the appendix panels), scale bar
  <image>_V1_gerendert.csv   pixel size, image size, signal, rods, visible depth D, chi2, correlation and RMS difference to measured.jpg
                             (both 8-bit grey of the same scale), source files
  <image>_V1_draufsicht.png  3D model of the V1 reconstruction from above, and
  <image>_V1_seite.png       from the front above (user, 2026-12-22: "für das V1 soll 3D modelle wie bei V3 abgespeichert werden. nicht
                             nur der SEM renderer"): renderer, cameras, sizes and tube diameter of the V3 appendix pages
                             (anhang_rekonstruktionen.py: abb_rek1_netzwerk_einzeln.panel_3d, lines_of, HALF / SIDE, SIDE_RATIO), on the
                             same field as V3 (the V1 network, NW.network(image, "torch"), cut with NW.clip_to to the field of the V3
                             network; images without V3: the central C.OCC_BATCH_FIELD_NM, the rule of occlusion_batch.crop_field).
                             CSV of the same name: every drawn line in plot coordinates and depth, box, camera, projection check.
Overview OUT/v1_renderbilder.csv (one row per image). Images whose PNG exists are skipped (delete it to redo).
Run from file: scripts/auswertung_dez/v1_renderbilder.py [--only NAME ...]
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from PIL import Image  # noqa: E402

import _dez as Z  # noqa: E402
import abb_rek1_netzwerk_einzeln as R1  # noqa: E402
import anhang_rekonstruktionen as AN  # noqa: E402
from hydrosim import config as C  # noqa: E402
from hydrosim.recon import netzwerke as NW  # noqa: E402

OUT = Path(r"E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Python Scripts and Simm\V1_renderer")   # from user, 2026-12-22
WIDTH = "styleguide_half"
AN_BAR_NM = 200.0                # scale bar of the 3D views, as on the V3 appendix pages of the 829 x 553 nm field
SUMMARY_KEYS = ("signal", "pixel_nm", "n_rods", "n_fibrils", "visible_depth_nm", "thickness_assumed_nm", "chi2_per_bin", "ncc")


def grey(path):
    """8-bit grey values of a stored grey image (the three RGB channels of plt.imsave's gray map are equal)."""
    return np.asarray(Image.open(path).convert("L"), float)


def field_of(image, net):
    """Field of the V3 network of the image, else the central C.OCC_BATCH_FIELD_NM (occlusion_batch.crop_field)."""
    try:
        return NW.network(image, "gauss")
    except FileNotFoundError:
        px = net.pixel_nm
        w, h = int(round(net.box[0] / px)), int(round(net.box[1] / px))
        fw, fh = min(int(round(C.OCC_BATCH_FIELD_NM[0] / px)), w), min(int(round(C.OCC_BATCH_FIELD_NM[1] / px)), h)
        return NW.Network(image, "field", [], [], (fw * px, fh * px, net.box[2]), px, (((w - fw) // 2) * px, ((h - fh) // 2) * px))


def models(image, bar_nm):
    """Top and side view of the V1 network on the V3 field (as the appendix pages); returns overview columns."""
    paths = {k: OUT / image / f"{image}_V1_{k}" for k in ("draufsicht", "seite")}
    full = NW.network(image, "torch")
    ref = field_of(image, full)
    net = NW.clip_to(full, ref)
    lines, runs, L, zz = AN.lines_of(net)
    cols = {"model_field_nm": f"{ref.box[0]:.0f} x {ref.box[1]:.0f}", "model_field_from": ref.pipeline, "model_slab_depth_nm": float(net.box[2]),
            "model_box_depth_nm": L[2], "model_pieces_drawn": len(lines), "model_depth_max_nm": float(zz.max())}
    ratio = ref.box[0] / ref.box[1]
    for key, width, rat in (("draufsicht", AN.HALF, ratio), ("seite", AN.SIDE, AN.SIDE_RATIO)):
        if paths[key].with_suffix(".png").exists():
            continue
        cam, err = R1.panel_3d(lines, L, R1.VIEWS[key], bar_nm, rat, paths[key], width=width)
        cols[f"projection_check_{key}_px"] = err
        Z.write_data(pd.concat([pd.DataFrame({"line": k, "X_nm": P[:, 0], "Y_nm": P[:, 1], "Z_nm": P[:, 2], "depth_nm": -P[:, 2]})
                                for k, P in enumerate(lines)]).assign(
            image=image, pipeline="Torch Simulation (V1)", view=key, box_x_nm=L[0], box_y_nm=L[1], box_z_nm=L[2],
            field_origin_x_nm=ref.origin[0], field_origin_y_nm=ref.origin[1], field_from=ref.pipeline,
            tube_diameter_nm=C.D13_FIBRIL_D_NM, pieces_drawn=len(lines), scale_bar_nm=bar_nm, camera=json.dumps(cam),
            projection_check_max_px=err,
            frame="plot frame: x right, y up = -image y, z up = -depth, origin top left corner of the field at the top layer"),
            paths[key])
        print(f"  {image}: V1 {key}, {len(lines)} pieces, check {err:.2f} px", flush=True)
    return cols


def one(folder):
    image = folder.name
    s = json.loads((folder / "summary.json").read_text(encoding="utf-8"))
    sim, meas = grey(folder / "simulated.jpg"), grey(folder / "measured.jpg")
    px = float(s["pixel_nm"])
    row = {"image": image, **{k: s.get(k) for k in SUMMARY_KEYS}, "width_px": sim.shape[1], "height_px": sim.shape[0],
           "corr_with_measured": float(np.corrcoef(sim.ravel(), meas.ravel())[0, 1]),
           "rms_difference_of_grey_range": float(np.sqrt(np.mean((sim - meas) ** 2)) / 255.0),
           "grey_scale": "0.5-99.5 % of the measured image (as stored by recon/pipeline._figures)",
           "renderer": "Torch Simulation (V1) stäbchen renderer, batch run of the archive",
           "source": str(folder / "simulated.jpg")}
    path = OUT / image / f"{image}_V1_gerendert"
    if not path.with_suffix(".png").exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        _, _, bar = Z.image_figure(sim, px, None, path, WIDTH, limits=(0.0, 255.0))
        row["scale_bar_nm"] = bar["scale_bar_nm"]
        Z.write_data(pd.DataFrame([row]), path)
        print(f"  {image}: correlation with the measured image {row['corr_with_measured']:.3f}", flush=True)
    return {**row, **models(image, AN_BAR_NM)}


def main():
    ap = argparse.ArgumentParser(description="export the rendered SEM images of the V1 archive")
    ap.add_argument("--only", nargs="*", default=None)
    args = ap.parse_args()
    folders = sorted(p for p in (Path(C.TORCH_SIM_ARCHIVE) / "Bilder").iterdir()
                     if p.is_dir() and (p / "simulated.jpg").exists() and (args.only is None or p.name in args.only))
    print(f"V1 rendered images: {len(folders)} reconstructions of the archive -> {OUT}")
    rows = [one(f) for f in folders]
    if args.only is None:
        OUT.mkdir(parents=True, exist_ok=True)
        Z.write_data(pd.DataFrame(rows), OUT / "v1_renderbilder")


if __name__ == "__main__":
    main()
