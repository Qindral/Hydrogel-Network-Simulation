"""
Printable STL of the reconstructed SEM image (user, 2026-10-16): base plate with the binary SEM image engraved
(PRINT_SEM_ENGRAVE_MM, the user's loose threshold of the image), a margin below it with the raised label PRINT_SEM_LABEL
and a scale bar, and above the plate the reconstructed fibres (iterative fibres PRINT_SEM_SOURCE incl. the invisible
prolongations) as rods of PRINT_SEM_ROD_DIAMETER_MM (scale = rod / fibril thickness; the field is a crop of the image with
longest side PRINT_SEM_LONG_SIDE_MM), depth at PRINT_SEM_Z_FACTOR of the xy scale. The top fibre layer is on top; the
network is sunk into the plate until PRINT_SEM_GROUND_GROUPS groups reach it, and cut flat at the plate underside.
Every connected group of fibres without contact to the plate gets a vertical pillar from its lowest point into the plate
(hydrosim/printing/printmodel.py), so nothing floats.

Output OUTPUT_ROOT/print_sem_<image>: STL, preview figure, summary JSON. Runs from the file; the measured image is only
read.
"""

# Workflow: Printable geometry and STL export.
# Run from file: scripts/printing/sem_print_model.py (no command-line arguments).
# Model parameters and result/cache locations remain in hydrosim.config.
from __future__ import annotations

import json
import pickle
import sys
import time
import warnings
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from hydrosim import config as C  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
warnings.filterwarnings("ignore")
FONT = r"C:\Windows\Fonts\arialbd.ttf"


def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def label_mask(width_mm, height_mm, pix, lines, bar_mm, bar_text):
    """Raster (rows from the top) of the label margin: text lines left, scale bar with its length right."""
    from PIL import Image, ImageDraw, ImageFont
    W, H = int(round(width_mm / pix)), int(round(height_mm / pix))
    im = Image.new("L", (W, H), 0)
    dr = ImageDraw.Draw(im)
    big = ImageFont.truetype(FONT, int(round(6.0 / pix)))           # 6 mm cap-height class
    small = ImageFont.truetype(FONT, int(round(4.0 / pix)))
    y = int(round(2.5 / pix))
    dr.text((int(round(3 / pix)), y), lines[0], font=big, fill=255)
    dr.text((int(round(3 / pix)), y + int(round(8.5 / pix))), lines[1], font=small, fill=255)
    bx1 = W - int(round(4 / pix))
    bx0 = bx1 - int(round(bar_mm / pix))
    by = int(round(4 / pix))
    dr.rectangle([bx0, by, bx1, by + int(round(2.2 / pix))], fill=255)
    tw = dr.textlength(bar_text, font=small)
    dr.text((int((bx0 + bx1) / 2 - tw / 2), by + int(round(4.0 / pix))), bar_text, font=small, fill=255)
    return np.asarray(im) > 127


def main():
    import cc3d
    from skimage.morphology import remove_small_objects
    from hydrosim.printing import joint as JT, printmodel as PM
    from hydrosim.recon import pipeline
    t0 = time.time()
    bse, se = C.PRINT_SEM_PAIR
    variant, it = C.PRINT_SEM_SOURCE
    out = C.OUTPUT_ROOT / f"print_sem_{bse}"
    out.mkdir(parents=True, exist_ok=True)
    src = C.FIBRE_OUT / f"{bse}__{se}" / variant
    meta = json.loads((src / "iterations.json").read_text(encoding="utf-8"))
    fib = pickle.load(open(src / "fibres.pkl", "rb"))[it]
    img, im_meta = pipeline.load_image(C.RECON_BATCH_IN / f"{bse}.tif")
    px_nm = meta["pixel_nm"]
    s = C.PRINT_SEM_ROD_DIAMETER_MM / C.RECON_FIBRIL_THICKNESS_NM    # mm per nm (rod diameter decided by the user)
    pix = px_nm * s                                                 # mm per image pixel
    R0, C0 = img.shape
    # crop: longest side PRINT_SEM_LONG_SIDE_MM, same aspect as the image, centred at PRINT_SEM_CROP_CENTRE
    cw = int(round(C.PRINT_SEM_LONG_SIDE_MM / pix)) if C0 >= R0 else int(round(C.PRINT_SEM_LONG_SIDE_MM / pix * C0 / R0))
    ch = int(round(cw * R0 / C0))
    cw, ch = min(cw, C0), min(ch, R0)
    x0 = int(np.clip(round(C.PRINT_SEM_CROP_CENTRE[0] * C0 - cw / 2), 0, C0 - cw))
    y0 = int(np.clip(round(C.PRINT_SEM_CROP_CENTRE[1] * R0 - ch / 2), 0, R0 - ch))
    window = (y0, y0 + ch, x0, x0 + cw)
    img = img[y0:y0 + ch, x0:x0 + cw]
    rows, cols = img.shape
    W, H = cols * pix, rows * pix
    r = C.PRINT_SEM_ROD_DIAMETER_MM / 2
    zf = C.PRINT_SEM_Z_FACTOR
    c, z_top = meta["scale_c"], meta["D_fit"] - meta["D_vis_nm"] / meta["scale_c"]
    log(f"{bse}: {len(fib)} fibres ({variant}, iteration {it}); scale {s:.4f} mm/nm, crop {cw} x {ch} px = {cw * px_nm:.0f} x "
        f"{ch * px_nm:.0f} nm at {window}, printed {W:.1f} x {H:.1f} mm, rod {2 * r:.1f} mm, z factor {zf:g}")
    # fibres: depth along every centre line, cut to the crop
    xys, deps = [], []
    for f in fib:
        z = np.asarray(f["z_fit"])
        n = len(f["xy_px"])
        xys.append(np.asarray(f["xy_px"]))
        deps.append(np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(z)), (z - z_top) * c))
    pieces = JT.clip_lines(xys, deps, window, px_nm, C.PRINT_SEM_MIN_PIECE_NM)
    dmax = max(d.max() for _, _, d in pieces)
    # mm: x right, y up (image rows go down), z up = shallower; z at PRINT_SEM_Z_FACTOR of the xy scale (user)
    lines = [np.column_stack([xy[:, 0] * pix, (rows - 1 - xy[:, 1]) * pix, (dmax - d) * s * zf]) for _, xy, d in pieces]
    log(f"{len(pieces)} fibre pieces in the crop (from {len({k for k, _, _ in pieces})} fibres); depth "
        f"{min(d.min() for _, _, d in pieces):.0f} .. {dmax:.0f} nm")
    # groups; sink until PRINT_SEM_GROUND_GROUPS groups reach the floor of an engraved groove (conservative)
    E, ov = C.PRINT_SEM_ENGRAVE_MM, C.PRINT_SEM_OVERLAP_MM
    lab, _, lowest = PM.fibre_groups(lines, r, -E, ov)
    dz = PM.sink_for_groups(lowest[:, 2], C.PRINT_SEM_GROUND_GROUPS, -E, r, ov)
    lines = [l - [0, 0, dz] for l in lines]
    lab, grounded, lowest = PM.fibre_groups(lines, r, -E, ov)
    zmax = max(l[:, 2].max() for l in lines) + r
    pr = r if C.PRINT_SEM_PILLAR_MM is None else C.PRINT_SEM_PILLAR_MM / 2
    pillars = [lowest[g] for g in range(len(grounded)) if not grounded[g]]
    hs = np.round(sorted(p[2] for p in pillars), 1).tolist()
    log(f"sunk {dz:.1f} mm: {len(grounded)} groups of joined fibres, {int(grounded.sum())} reach the plate, {len(pillars)} pillars "
        f"(heights {hs[:12]}{' ...' if len(hs) > 12 else ''} mm); network {zmax:.1f} mm above the plate")
    # engraving mask: the user's loose threshold of the image, specks dropped
    thr = C.THRESH_USER_THRESHOLDS[bse][0]
    mask = remove_small_objects(img > thr, min_size=int(C.PRINT_SEM_MIN_SPECK_MM2 / pix ** 2))
    log(f"engraving: threshold {thr} counts, {100 * mask.mean():.1f} % of the crop engraved {E} mm deep")
    # grid and fields
    B, M, T, h = C.PRINT_SEM_BORDER_MM, C.PRINT_SEM_LABEL_MARGIN_MM, C.PRINT_SEM_PLATE_MM, C.PRINT_SEM_GRID_MM
    lo, hi = (-B - 1, -M - 1, -T - 1), (W + B + 1, H + B + 1, zmax + 1)
    g = PM.Grid(lo, hi, h)
    log(f"grid {g.shape} = {np.prod(g.shape) / 1e6:.0f} M points, h {h} mm")
    F = PM.box_sdf(g, (-B, -M, -T), (W + B, H + B, 0.0))
    d2 = PM.mask_sdf_2d(g, mask, 0.0, 0.0, pix)
    F = np.maximum(F, -PM.extrude(g, d2, -E, 1.0))
    del d2
    lp = 0.05
    label = (C.PRINT_SEM_LABEL[0], f"{C.PRINT_SEM_LABEL[1]} · {cw * px_nm:.0f} x {ch * px_nm:.0f} nm · z 1:{1 / zf:g}")
    lm = label_mask(W + 2 * B, M, lp, label, C.PRINT_SEM_SCALEBAR_NM * s, f"{C.PRINT_SEM_SCALEBAR_NM:g} nm")
    d2 = PM.mask_sdf_2d(g, lm, -B + lp / 2, -M + lp / 2, lp)
    np.minimum(F, PM.extrude(g, d2, -0.5, C.PRINT_SEM_RAISE_MM), out=F)
    del d2
    log(f"plate, engraving, label ({time.time() - t0:.0f} s)")
    for p in pillars:
        PM.stamp_cylinder(F, g, p[:2], pr, -T / 2, p[2])
    F = PM.tubes_sdf(g, lines, r, F=F)
    np.maximum(F, (-T - g.axes[2]).astype(np.float32)[None, None, :], out=F)   # cut flat at the plate underside
    log(f"fibres ({time.time() - t0:.0f} s)")
    n_cav = PM.fill_cavities(F, g.h)                                # enclosed air pockets -> solid (single shell)
    solid = F < 0
    ncomp = int(cc3d.connected_components(solid, connectivity=6).max())
    log(f"{n_cav} enclosed cavities filled; connected parts of the solid (6-connected voxels): {ncomp}")
    verts, faces = PM.surface(F, g)
    del F, solid
    log(f"marching cubes ({time.time() - t0:.0f} s)")
    import pyvista as pv
    verts, faces = PM.weld(verts, faces)
    mesh = pv.PolyData(verts, np.column_stack([np.full(len(faces), 3), faces]).ravel())
    n_full, open_full = mesh.n_cells, mesh.n_open_edges
    shells = int(mesh.connectivity().point_data["RegionId"].max() + 1)
    log(f"welded: {n_full} triangles, open edges {open_full}, shells {shells} ({time.time() - t0:.0f} s)")
    red = mesh.decimate(0.75)
    if red.n_open_edges <= mesh.n_open_edges:
        mesh = red
    nonman = mesh.extract_feature_edges(boundary_edges=False, feature_edges=False, manifold_edges=False,
                                        non_manifold_edges=True).n_cells
    tri = mesh.faces.reshape(-1, 4)[:, 1:]
    stl = out / f"{bse}_fibres_{variant}_it{it}_rod{C.PRINT_SEM_ROD_DIAMETER_MM:g}mm_z{zf:g}.stl"
    n = PM.write_stl(stl, np.asarray(mesh.points), tri, f"{C.PRINT_SEM_LABEL[0]} {bse}")
    log(f"written {n} triangles, open edges {mesh.n_open_edges}, non-manifold edges {nonman}: {stl}")
    bounds = np.asarray(mesh.bounds).reshape(3, 2)
    summary = {"image": bse, "source": f"{variant} iteration {it}", "crop_px": window, "crop_nm": [cw * px_nm, ch * px_nm],
               "n_pieces": len(pieces), "scale_mm_per_nm": s, "z_factor": zf, "field_mm": [W, H], "rod_diameter_mm": 2 * r,
               "network_height_mm": zmax, "sunk_mm": dz, "groups": int(len(grounded)), "groups_on_plate": int(grounded.sum()),
               "pillars": len(pillars), "pillar_diameter_mm": 2 * pr, "pillars_xyz_mm": [np.round(p, 2).tolist() for p in pillars],
               "engraved_fraction": float(mask.mean()), "threshold_counts": thr, "connected_parts": ncomp,
               "cavities_filled": n_cav, "shells": shells,
               "triangles": n, "open_edges": int(mesh.n_open_edges), "non_manifold_edges": int(nonman),
               "size_mm": (bounds[:, 1] - bounds[:, 0]).round(1).tolist(), "stl": str(stl), "minutes": (time.time() - t0) / 60}
    (out / "summary.json").write_text(json.dumps(summary, indent=1, default=float), encoding="utf-8")
    preview(out, lines, r, pillars, mask, lm, W, H, B, M, pix, lp, bse)
    log(f"done ({(time.time() - t0) / 60:.1f} min): size {summary['size_mm']} mm")


def preview(out, lines, r, pillars, mask, lm, W, H, B, M, pix, lp, name):
    """Top and side view of the model (fibres by height, pillars red, engraving and label in the plate)."""
    import matplotlib.pyplot as plt
    from hydrosim import plotting as P
    with P.style():
        fig, ax = plt.subplots(1, 2, figsize=(P.WIDTH["full"], P.WIDTH["full"] * 0.42), gridspec_kw={"width_ratios": [1.45, 1]})
        ax[0].imshow(~mask, cmap="gray", extent=(0, W, 0, H), alpha=0.35, interpolation="nearest")
        ax[0].imshow(~lm, cmap="gray", extent=(-B, W + B, -M, 0), alpha=0.6, interpolation="nearest")
        zmax = max(l[:, 2].max() for l in lines)
        cm = plt.get_cmap("viridis")
        for l in sorted(lines, key=lambda q: q[:, 2].mean()):
            ax[0].plot(l[:, 0], l[:, 1], color=cm(l[:, 2].mean() / zmax), lw=0.9)
            ax[1].plot(l[:, 0], l[:, 2], color=cm(l[:, 2].mean() / zmax), lw=0.6)
        for p in pillars:
            ax[0].plot(p[0], p[1], "o", ms=3, color="#c0392b")
            ax[1].plot([p[0], p[0]], [-2, p[2]], color="#c0392b", lw=1.2)
        ax[0].set_xlim(-B, W + B); ax[0].set_ylim(-M, H + B); ax[0].set_aspect("equal")
        ax[0].set_xlabel("x (mm)"); ax[0].set_ylabel("y (mm)")
        ax[1].axhspan(-C.PRINT_SEM_PLATE_MM, 0, color="0.8")
        ax[1].set_xlim(-B, W + B); ax[1].set_aspect("equal")
        ax[1].set_xlabel("x (mm)"); ax[1].set_ylabel("z (mm)")
        P.save(fig, out / f"{name}_print_preview.png")


if __name__ == "__main__":
    main()
