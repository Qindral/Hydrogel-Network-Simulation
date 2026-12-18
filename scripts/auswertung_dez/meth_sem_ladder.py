"""
New methods figure (user, 2026-12-17): example of the SEM reconstruction at the user's crop "Ladder"
(E:/Daten Promotion Sicherung/SEM Hydrogel/Quantitative Auswertung/CPT/20mg_50nm_350kx_011_Ladder.tif). Requested: "Zwei quadratische
Abbildungen nebeneinander mit je 0.5 linewidth: SEM-Bild mit Scale Bar und Rekonstruktion mit Scale Bar. Eine 3D Rekonstruktion mit
Scale Bar in linewidth".

Data (read only): the data-chapter crop cache OUTPUT_ROOT/data_chapter/crops.npz + crops.json of scripts/analysis/data_chapter_crops.py
(measured image and simulated SEM image of the whole-image reconstruction of 20mg_50nm_350kx_011, rods as x, y, depth in nm, the
Ladder window found there by template matching). The user's file is checked to be pixel-identical to the window of the cached image
(else the script stops); it may lie in "Quantitative Auswertung/CPT" or in "CPT" (the cache names the second; both are read).
Panels, as crop_ladder.png of scripts/figures/figures_data_chapter.py (A measured, B simulated, C 3D), without the crossing marks, the
depth-step labels, the rungs and the depth colour bar (rule: no text in the figure; the user asked for the images with scale bars):
  A  meth_sem_ladder_A_sem.png             measured crop, square, half width (0.49\\linewidth = 6.37 cm), contrast percentiles 0.5-99.5 of
                                           the crop (as crop_ladder)
  B  meth_sem_ladder_B_rekonstruktion.png  simulated SEM image of the reconstruction in the same window and with the contrast of A
  C  meth_sem_ladder_C_3d.png              rods of the reconstruction inside the window (figures_data_chapter.rods_in_window) as closed
                                           tubes of the reconstruction's fibril thickness C.RECON_FIBRIL_THICKNESS_NM, box = window x
                                           depth (visible depth of the image, extended to the deepest rod + radius so that no tube
                                           lies below the floor; Claude), in the 3D view of all December figures (_dez.render3d: az 20,
                                           el 12, FOV 35, floor, wall, shadows, box edges 0.8 pt), full width, height = width / 1.42
Scale bars: A and B _dez.scalebar_box (white bar 3 pt, length in white 8 pt on a black box), length _dez.nice_length of the window.
C: black bar 3 pt of the same length on the floor, parallel to the front lower box edge and 6 % of the box depth in front of it, length in
black 8 pt below it (set by Claude); in the perspective view the bar has its nominal length only at that distance. Its end points are
projected with the camera of _dez.render3d (pinhole model, vertical field of view); the projection is checked against the visible box
edges that render3d projects with VTK (largest distance printed and written to the data table).

Output Materials and Methods/SEM: the three PNGs (600 dpi), meth_sem_ladder_daten.csv, meth_sem_ladder_caption.txt.

Run from file: scripts/auswertung_dez/meth_sem_ladder.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import _dez as Z  # noqa: E402

sys.path.insert(0, str(Z.ROOT / "scripts" / "figures"))
import figures_data_chapter as FD  # noqa: E402  (rods_in_window, clip_runs)

C, plt = Z.C, Z.plt
SRC = C.OUTPUT_ROOT / "data_chapter"
USER_CROP = Path(r"E:\Daten Promotion Sicherung\SEM Hydrogel\Quantitative Auswertung\CPT\20mg_50nm_350kx_011_Ladder.tif")   # user, 2026-12-17
STEM = "meth_sem_ladder"
LO_HI = (0.5, 99.5)                       # contrast of crop_ladder.png
BAR_FRONT_GAP = 0.06                      # bar in front of the front lower edge, fraction of the box depth Ly; set by Claude
BAR_RIGHT_MARGIN = 0.04                   # right end of the bar from the right box edge, fraction of Lx (as SCALEBAR_EDGE_FRACTION)
SUPERSAMPLE = 2


def project(P, L, size_px, fov=35.0, elev=12.0, az=20.0):
    """Pixel coordinates (column, row from the top) of 3D points in the camera of _dez.render3d (VTK: vertical view angle)."""
    c, eye, _ = Z.camera(L, fov, elev, az)
    W, H = size_px
    f = (c - eye) / np.linalg.norm(c - eye)
    r = np.cross(f, [0.0, 0.0, 1.0])
    r /= np.linalg.norm(r)
    u = np.cross(r, f)
    Q = np.atleast_2d(P) - eye
    z = Q @ f
    s = 0.5 * H / np.tan(np.radians(fov / 2))
    return np.column_stack([0.5 * W + s * (Q @ r) / z, 0.5 * H - s * (Q @ u) / z])


def projection_check(L, segs, size_px):
    """Largest distance (px) of the VTK-projected visible box-edge points from the edges projected here."""
    lines = [project(np.linspace(a, b, 2000), L, size_px) for a, b in Z.box_edges(L)]
    pts = np.vstack(lines)
    worst = 0.0
    for s in segs:
        d = np.min(np.hypot(s[:, None, 0] - pts[None, :, 0], s[:, None, 1] - pts[None, :, 1]), axis=1)
        worst = max(worst, float(d.max()))
    return worst


def main():
    import tifffile
    print("Methods figure: SEM reconstruction, crop Ladder")
    A = np.load(SRC / "crops.npz")
    M = json.loads((SRC / "crops.json").read_text(encoding="utf-8"))
    b = M["batch"]
    px, D = b["pixel_nm"], b["visible_depth_nm"]
    x0, y0, w, h = b["crops"]["ladder"]["window_px"]
    sl = (slice(y0, y0 + h), slice(x0, x0 + w))
    meas, sim = A["image"][sl].astype(float), A["sim"][sl].astype(float)
    user = tifffile.imread(USER_CROP).astype(float)
    cached = tifffile.imread(b["crops"]["ladder"]["file"]).astype(float)
    for name, arr in ((USER_CROP, user), (b["crops"]["ladder"]["file"], cached)):
        if arr.shape != meas.shape or not np.array_equal(arr, meas):
            raise ValueError(f"{name}: not pixel-identical to the Ladder window {x0}, {y0}, {w} x {h} px of {b['image']}")
    if w != h:
        raise ValueError(f"Ladder window {w} x {h} px is not square")
    out = Z.folder_methods("SEM")
    lo, hi = np.percentile(meas, LO_HI)

    _, _, bar_a = Z.image_figure(meas, px, None, out / f"{STEM}_A_sem", "half", ratio=1.0, lo_hi=LO_HI)

    def draw_b(ax):
        ax.images[0].remove()
        ax.imshow(sim, cmap="gray", vmin=lo, vmax=hi, interpolation="lanczos")

    _, _, bar_b = Z.image_figure(sim, px, bar_a["scale_bar_nm"], out / f"{STEM}_B_rekonstruktion", "half", ratio=1.0, draw=draw_b)

    # 3D
    lo_nm, hi_nm = (x0 * px, y0 * px), ((x0 + w) * px, (y0 + h) * px)
    runs = FD.rods_in_window(A, M, lo_nm, hi_nm, 0.0)
    net = [np.column_stack([P[:, 0] - lo_nm[0], P[:, 1] - lo_nm[1], P[:, 2]]) for _, P in runs]
    zz = np.concatenate([P[:, 2] for P in net])
    radius = 0.5 * C.RECON_FIBRIL_THICKNESS_NM
    Lz = max(D, float(zz.max()) + radius)          # no rod below the floor (set by Claude)
    L = (w * px, h * px, Lz)
    lines = Z.plot_coords(net, *L)
    Wi = Z.width_in("full")
    Hi = Wi / Z.RATIO
    Wp, Hp = int(round(Wi * 600)), int(round(Hi * 600))
    size = (SUPERSAMPLE * Wp, SUPERSAMPLE * Hp)
    mesh = Z.tubes_polydata(lines, radius)
    img, segs, cam = Z.render3d(L, [(mesh, dict(color=Z.FIBRIL_COLOR, smooth_shading=True, ambient=0.25, diffuse=0.8, specular=0.15))], size)
    err_px = projection_check(L, segs, size)
    if err_px > 2.0:
        raise ValueError(f"projection of the scale bar deviates from the VTK box edges by {err_px:.2f} px")
    bar_nm = bar_a["scale_bar_nm"]
    xr = L[0] * (1 - BAR_RIGHT_MARGIN)
    yb = -BAR_FRONT_GAP * L[1]
    ends = project(np.array([[xr - bar_nm, yb, 0.0], [xr, yb, 0.0]]), L, size)
    with Z.style():
        fig = plt.figure(figsize=(Wi, Hi))
        fig.set_layout_engine("none")
        ax = fig.add_axes([0, 0, 1, 1])
        ax.imshow(img, interpolation="lanczos", extent=(-0.5, img.shape[1] - 0.5, img.shape[0] - 0.5, -0.5))
        for s in segs:
            ax.plot(s[:, 0], s[:, 1], color="black", lw=Z.EDGE_PT, solid_capstyle="round")
        ax.plot(ends[:, 0], ends[:, 1], color="black", lw=Z.SCALEBAR_THICK_PT, solid_capstyle="butt")
        ax.annotate(Z.scalebar_label(bar_nm), ends.mean(axis=0), xytext=(0, -0.5 * Z.SCALEBAR_THICK_PT - 1.5), textcoords="offset points",
                    ha="center", va="top", fontsize=Z.SCALEBAR_FONT_PT, color="black")
        ax.set_xlim(-0.5, img.shape[1] - 0.5)
        ax.set_ylim(img.shape[0] - 0.5, -0.5)
        ax.set_axis_off()
        Z.save_png(fig, out / f"{STEM}_C_3d")

    rows = [{"panel": "A", "png": f"{STEM}_A_sem.png", "content": "measured SEM crop", "scale_bar_nm": bar_a["scale_bar_nm"]},
            {"panel": "B", "png": f"{STEM}_B_rekonstruktion.png", "content": "simulated SEM image of the reconstruction",
             "scale_bar_nm": bar_b["scale_bar_nm"]},
            {"panel": "C", "png": f"{STEM}_C_3d.png", "content": "3D reconstruction", "scale_bar_nm": bar_nm,
             "projection_check_max_px": err_px}]
    common = {"image": b["image"], "user_crop": str(USER_CROP), "window_px": f"{x0}, {y0}, {w} x {h}", "pixel_nm": px,
              "window_nm": w * px, "visible_depth_nm": D, "box_depth_nm": Lz, "scale_c": b["scale_c"], "rod_pieces": len(runs),
              "depth_min_nm": float(zz.min()), "depth_max_nm": float(zz.max()), "tube_radius_nm": radius,
              "contrast_percentiles": f"{LO_HI[0]:g}-{LO_HI[1]:g}", "camera": json.dumps({k: cam[k] for k in ("fov_deg", "elev_deg", "az_deg")}),
              "n_crossings_in_window": b["crops"]["ladder"]["n_crossings"]}
    Z.write_data(pd.DataFrame([r | common for r in rows]), out / f"{STEM}_daten")
    Z.write_caption(out / STEM, "Reconstruction of an SEM crop (Ladder)", [
        f"Crop {USER_CROP.name}: {w} x {h} px = {w * px:.0f} x {h * px:.0f} nm of {b['image']} (pixel {px:.3f} nm).",
        f"A: measured SEM image; B: simulated SEM image of the whole-image reconstruction in the same window, same contrast; scale bars "
        f"{bar_a['scale_bar_nm']:g} nm.",
        f"C: the {len(runs)} rod pieces of the reconstruction in the window as tubes of {2 * radius:g} nm diameter, box {w * px:.0f} x "
        f"{h * px:.0f} x {Lz:.0f} nm (rod depths {zz.min():.0f}-{zz.max():.0f} nm; visible depth of the image {D:.0f} nm, depth scale "
        f"c = {b['scale_c']:.2f}); perspective view (azimuth 20 deg, "
        f"elevation 12 deg, field of view 35 deg); scale bar {bar_nm:g} nm, true length at its position on the floor in front of the box.",
        f"{b['crops']['ladder']['n_crossings']} X crossings of the reconstruction lie in the window (not marked here; crop_ladder.png of the "
        "data chapter marks them with their depth step).",
    ])
    print(f"  {len(runs)} rod pieces, depth {zz.min():.1f}-{zz.max():.1f} nm of {D:.1f} nm; projection check {err_px:.2f} px")


if __name__ == "__main__":
    main()
