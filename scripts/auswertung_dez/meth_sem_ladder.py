"""
Methods figures: example of the SEM reconstruction (user, 2026-12-17: "Zwei quadratische Abbildungen nebeneinander mit je 0.5
linewidth: SEM-Bild mit Scale Bar und Rekonstruktion mit Scale Bar. Eine 3D Rekonstruktion mit Scale Bar"; user, 2026-12-21: the 3D
model as two square half-width images with the renderer of 34_rek1_perspektive.html, the same for the crop of image 013).

Cases:
  meth_sem_ladder  the user's crop "Ladder" of 20mg_50nm_350kx_011 (window found by template matching in
                   scripts/analysis/data_chapter_crops.py, OUTPUT_ROOT/data_chapter/crops.json; the user's file must be
                   pixel-identical to the window, else the script stops)
  meth_sem_013     the crop of 20mg_50nm_500kx_013 in the user's view files (VIEW_JSON: 250 x 250 nm)
Reconstruction: Gauss Simulation (V3, C.RECON_PIPELINE = standard since 2026-12-10): simulated SEM image = window of the
stored rendered.npy (real occlusion in the order of the 3D depth, recon/order_scene.py; user, 2026-12-21), centre lines with depth of hydrosim.recon.netzwerke.network. Until 2026-12-21 panels B and C of the Ladder case
showed the V1 (Torch) reconstruction of Rekonstruktion_Batch; that B is kept as meth_sem_ladder_B_rekonstruktion_v1.png.
Panels (all square, half width 6.37 cm, PNG 600 dpi):
  <case>_A_sem.png               measured crop, contrast percentiles 0.5-99.5 of the crop
  <case>_B_rekonstruktion.png    simulated SEM image in the same window with the contrast of A
  <case>_C_3d_seitenansicht.png, <case>_C_3d_draufsicht.png   rods inside the window (cut exactly at its border) as closed tubes of
                   C.D13_FIBRIL_D_NM = 10 nm with flat, sharp-edged ends and shadows on each other and on the floor (_three.py, user
                   2026-12-21), viridis reversed (bright at depth 0, dark at the bottom of the box). Cameras VIEWS = the user's JSON
                   files, for Ladder transferred to its box (_three.transfer: same direction, angle and relative place); _three.fit
                   moves and scales the image plane so that box, tubes and scale bar are fully in the image. Pieces that the window cuts
                   to less than one tube diameter are not drawn (they would look like discs or balls). Box = window x slab depth of the
                   network (extended to the deepest rod + radius in the window).
Scale bars: A and B _dez.scalebar_box (white bar 3 pt, length in white 8 pt on a black box), length _dez.nice_length of the window.
C: black bar 3 pt of the same length parallel to the front box edge, BAR_FRONT_GAP of the box width in front of it, in the plane of the
box bottom (side view) or of the top layer (top view), length in black 8 pt below it (set by Claude); in perspective it has its nominal
length only in that plane. Projection checked against the rendered box corners.

Output Materials and Methods/SEM: per case the four PNGs, <case>_daten.csv, <case>_caption.txt.

Run from file: scripts/auswertung_dez/meth_sem_ladder.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import _dez as Z  # noqa: E402
import _three as T3  # noqa: E402

C, plt = Z.C, Z.plt
USER_CROP = Path(r"E:\Daten Promotion Sicherung\SEM Hydrogel\Quantitative Auswertung\CPT\20mg_50nm_350kx_011_Ladder.tif")   # user, 2026-12-17
LO_HI = (0.5, 99.5)                       # contrast of crop_ladder.png
BAR_FRONT_GAP = 0.06                      # bar in front of the front box edge, fraction of the box width Ly; set by Claude
BAR_RIGHT_MARGIN = 0.04                   # right end of the bar from the right box edge, fraction of Lx (as SCALEBAR_EDGE_FRACTION)
# from user, 2026-12-21: seitenansicht.json, draufsicht.json (plot frame of the page); "bar": depth plane of the scale bar
VIEW_JSON = {"image": "20mg_50nm_500kx_013", "crop_nm": (496.99, 37.06, 250.0, 250.0), "depth_nm": 107.465}
VIEWS = {
    "seitenansicht": dict(position=[268.566, -649.411, 326.976], focal_point=[125, -125, -53.733], up=[0, 0, 1], view_angle_deg=30, bar="bottom"),
    "draufsicht": dict(position=[142, -100.001, 708.013], focal_point=[142, -100, -53.733], up=[0, 0, 1], view_angle_deg=30, bar="top"),
}


def view_figure(lines, radius, L, view, bar_nm, path):
    """One square half-width render with scale bar (PNG 600 dpi); returns the camera and the projection check (px)."""
    Wi = Z.width_in("half")
    n = int(round(Wi * 600))
    cam = T3.transfer(view, VIEW_JSON["crop_nm"][2:], VIEW_JSON["depth_nm"], L)
    zb = -L[2] if view["bar"] == "bottom" else 0.0
    xr, yb = L[0] * (1 - BAR_RIGHT_MARGIN), -L[1] * (1 + BAR_FRONT_GAP)
    bar = np.array([[xr - bar_nm, yb, zb], [xr, yb, zb]])
    corners = np.array([[x, y, z] for x in (0, L[0]) for y in (0, -L[1]) for z in (0, -L[2])])
    label_px = (0.5 * Z.SCALEBAR_THICK_PT + 1.5 + 1.4 * Z.SCALEBAR_FONT_PT) * 600 / 72
    cam = T3.fit(cam, np.vstack([corners, T3.flat_tubes(lines, radius)[0]]), bar, n, label_px)
    img, err = T3.render(lines, radius, L, cam, n, Z.EDGE_PT * 600 / 72)
    if err > 3.0:
        raise ValueError(f"{path.name}: box corners projected here are {err:.1f} px off the rendered ones")
    ends = T3.project(bar, cam, n)
    with Z.style():
        fig = plt.figure(figsize=(Wi, Wi))
        fig.set_layout_engine("none")
        ax = fig.add_axes([0, 0, 1, 1])
        ax.imshow(img, interpolation="none", extent=(0, n, n, 0))
        ax.plot(ends[:, 0], ends[:, 1], color="black", lw=Z.SCALEBAR_THICK_PT, solid_capstyle="butt")
        ax.annotate(Z.scalebar_label(bar_nm), (ends[:, 0].mean(), ends[:, 1].max()), xytext=(0, -0.5 * Z.SCALEBAR_THICK_PT - 1.5),
                    textcoords="offset points", ha="center", va="top", fontsize=Z.SCALEBAR_FONT_PT, color="black")
        ax.set_xlim(0, n)
        ax.set_ylim(n, 0)
        ax.set_axis_off()
        Z.save_png(fig, path)
    return cam, err


def ladder_window():
    """(image, x0, y0, w, h in px) of the user's Ladder crop, checked against the user's file."""
    import tifffile
    from hydrosim.recon import pipeline as PP
    b = json.loads((C.OUTPUT_ROOT / "data_chapter" / "crops.json").read_text(encoding="utf-8"))["batch"]
    x0, y0, w, h = b["crops"]["ladder"]["window_px"]
    img, _ = PP.load_image(C.OCC_BATCH_DIR / b["image"])
    if not np.array_equal(tifffile.imread(USER_CROP).astype(float), np.asarray(img, float)[y0:y0 + h, x0:x0 + w]):
        raise ValueError(f"{USER_CROP}: not pixel-identical to the window {x0}, {y0}, {w} x {h} px of {b['image']}")
    return b["name"], x0, y0, w, h


def view_window():
    """(image, x0, y0, w, h in px) of the crop in the user's view files."""
    from hydrosim.recon import pipeline as PP
    _, meta = PP.load_image(C.OCC_BATCH_DIR / f"{VIEW_JSON['image']}.tif")
    return (VIEW_JSON["image"], *(int(round(v / float(meta["pixel_nm"]))) for v in VIEW_JSON["crop_nm"]))


def case(stem, window, crop_text):
    from hydrosim.recon import netzwerke as NW, pipeline as PP
    image, x0, y0, w, h = window
    if w != h:
        raise ValueError(f"{stem}: window {w} x {h} px is not square")
    img, meta = PP.load_image(C.OCC_BATCH_DIR / f"{image}.tif")
    px = float(meta["pixel_nm"])
    meas = np.asarray(img, float)[y0:y0 + h, x0:x0 + w]
    d = NW.gauss_dir(image)
    ox, oy = (int(round(v)) for v in json.loads((d / "rods_z.json").read_text(encoding="utf-8"))["meta"]["field_origin_px"])
    obs = np.load(d / "observed.npy")
    if min(x0 - ox, y0 - oy) < 0 or x0 + w - ox > obs.shape[1] or y0 + h - oy > obs.shape[0]:
        raise ValueError(f"{stem}: window outside the reconstructed field")
    sl = (slice(y0 - oy, y0 - oy + h), slice(x0 - ox, x0 - ox + w))
    if not np.allclose(obs[sl], meas, atol=1.0):
        raise ValueError(f"{stem}: field of the reconstruction does not match the SEM image")
    if "s_order" not in json.loads((d / "rods_z.json").read_text(encoding="utf-8"))["rods"][0]:
        raise ValueError(f"{d}: run scripts/reconstruction/occlusion_batch.py --nur-verdeckung first")
    sim = np.load(d / "rendered.npy").astype(float)[sl]
    out = Z.folder_methods("SEM")
    lo, hi = np.percentile(meas, LO_HI)
    r_ab = float(np.corrcoef(meas.ravel(), sim.ravel())[0, 1])
    _, _, bar_a = Z.image_figure(meas, px, None, out / f"{stem}_A_sem", "half", ratio=1.0, lo_hi=LO_HI)
    bar_nm = bar_a["scale_bar_nm"]

    def draw_b(ax):
        ax.images[0].remove()
        ax.imshow(sim, cmap="gray", vmin=lo, vmax=hi, interpolation="lanczos")

    Z.image_figure(sim, px, bar_nm, out / f"{stem}_B_rekonstruktion", "half", ratio=1.0, draw=draw_b)

    net = NW.network(image, "gauss")
    lo_nm = np.array([x0 * px, y0 * px, 0.0])
    runs = [P - lo_nm for P in NW._clip_lines(net.rods, x0 * px, (x0 + w) * px, y0 * px, (y0 + h) * px)]
    radius = 0.5 * C.D13_FIBRIL_D_NM
    arc = np.array([np.linalg.norm(np.diff(P, axis=0), axis=1).sum() for P in runs])
    lines = [P * np.array([1.0, -1.0, -1.0]) for P, a in zip(runs, arc) if a >= 2 * radius]        # plot frame of the page
    zz = np.concatenate([P[:, 2] for P in runs])
    L = (w * px, h * px, max(net.box[2], float(zz.max()) + radius))
    views = {name: view_figure(lines, radius, L, v, bar_nm, out / f"{stem}_C_3d_{name}") for name, v in VIEWS.items()}

    rows = [{"panel": "A", "png": f"{stem}_A_sem.png", "content": "measured SEM crop"},
            {"panel": "B", "png": f"{stem}_B_rekonstruktion.png", "content": "simulated SEM image of the reconstruction"},
            *({"panel": "C", "png": f"{stem}_C_3d_{name}.png", "content": f"3D reconstruction, {name}",
               "camera": json.dumps(cam), "projection_check_max_px": err} for name, (cam, err) in views.items())]
    common = {"scale_bar_nm": bar_nm, "image": image, "reconstruction": C.RECON_PIPELINE_NAMES["gauss"], "source": str(d),
              "window_px": f"{x0}, {y0}, {w} x {h}", "pixel_nm": px, "window_nm": w * px, "slab_depth_nm": net.box[2], "box_depth_nm": L[2],
              "rod_pieces": len(runs), "rod_pieces_drawn_3d": len(lines), "depth_min_nm": float(zz.min()), "depth_max_nm": float(zz.max()),
              "tube_radius_nm": radius, "contrast_percentiles": f"{LO_HI[0]:g}-{LO_HI[1]:g}", "correlation_A_B": r_ab}
    Z.write_data(pd.DataFrame([r | common for r in rows]), out / f"{stem}_daten")
    Z.write_caption(out / stem, f"Reconstruction of an SEM crop ({crop_text})", [
        f"Crop {crop_text}: {w} x {h} px = {w * px:.0f} x {h * px:.0f} nm of {image} (pixel {px:.3f} nm).",
        f"A: measured SEM image; B: simulated SEM image of the reconstruction (Gauss Simulation, order of the fibrils at crossings from the SEM image and their 3D depth, "
        f"the upper one covers the lower one over its whole width) in the same window, same contrast "
        f"(correlation with A {r_ab:.3f}); scale bars {bar_nm:g} nm.",
        f"C: {len(lines)} of the {len(runs)} fibril pieces in the window ({len(runs) - len(lines)} cut by the window to less than one tube "
        f"diameter left out) as tubes of {2 * radius:g} nm diameter, box {w * px:.0f} x {h * px:.0f} x {L[2]:.0f} nm (fibril depths "
        f"{zz.min():.0f}-{zz.max():.0f} nm); colour = depth, viridis reversed: bright at the top layer (0 nm), dark at {L[2]:.0f} nm; "
        f"perspective views from the front above (seitenansicht) and from above (draufsicht, same orientation as A and B), field of "
        f"view 30 deg; depth from the brightness along each fibril with the visible depth of this image from its crossing fit "
        f"({net.meta['D_nm']:.1f} nm for fibrils of {net.meta['thickness_nm']:g} nm) and a bending penalty; shadows of one directional light on the fibrils and the box floor; scale bar {bar_nm:g} nm, true length in the "
        f"plane of the box bottom (seitenansicht) or of the top layer (draufsicht)."])
    print(f"  {stem}: {len(lines)}/{len(runs)} pieces, depth {zz.min():.1f}-{zz.max():.1f} of {L[2]:.1f} nm, corr(A, B) {r_ab:.3f}, "
          f"projection check {', '.join(f'{e:.2f} px' for _, e in views.values())}")


def main():
    print("Methods figures: SEM reconstruction, crops Ladder and 013")
    case("meth_sem_ladder", ladder_window(), "Ladder")
    case("meth_sem_013", view_window(), "013")


if __name__ == "__main__":
    main()
