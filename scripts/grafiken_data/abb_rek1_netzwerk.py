"""
Reconstruction figure 1 (user, 2026-12-07): "Ausschnitt des rekonstruierten Netzwerks. Zeigt: Aufbau aus Fibrillen, Fibrillenlänge und
-dicke."

Network (new version, user 2026-12-10, docs/task_netzwerke_torch_gauss.md): the 3D reconstruction of image D13_IMAGE (20 mg/mL CPD) of
the pipeline C.RECON_PIPELINE (Gauss Simulation = standard, Torch Simulation = V1 from the frozen archive), read with
hydrosim.recon.netzwerke.network: the same network whose pores and diffusion scripts/netzwerke/netzwerke_diffusion.py computes.
Fibrils = 3D polylines in nm in image coordinates, depth below the top layer (Gauss: the joined rods; Torch: the linked rods).
  A  3D view of the crop and camera saved in GD_REK1_VIEW_FILE (page of ansicht_rek1_html.py; absent: xy section GD_RECON_CROP_NM
     in the centre of the image, elevation 35, azimuth 20), full visible depth; tubes of diameter D13_FIBRIL_D_NM (the
     diameter of the diffusion simulation), coloured by depth (pyvista off screen, scripts/figures/figures_data_chapter.render3d).
  B  fibril length = 3D arc length of every fibril of the image (fibrils cut by the image border included, as fibril_length_median_nm
     of the batch summary).
  C  fibril thickness = apparent width (FWHM of the fitted brightness profile, incl. the Pt coating) of every rod of the image
     (rods.json of the V1 batch, archive: only the Torch Simulation fits a width; the Gauss Simulation uses a fixed bell); rods within FIT_LIMIT_TOL_NM of the smallest / largest value of the image sit at a limit of the width fit and are
     shown separately (grey); with the fibril diameter decided by the user (FIBRIL_DIAMETER_MEAN_NM +- SD) and the simulation diameter D13_FIBRIL_D_NM.
Output GD_OUT/02_Rekonstruktion_3D: abb_rek1_netzwerk.pdf (full width; the 3D view embedded as raster), abb_rek1_netzwerk_3d.pdf
(3D view alone, raster 600 dpi), data tables abb_rek1_fibrillenlaengen and abb_rek1_fibrillendicken (.csv + .pdf), sidecar .json.

Run from file: scripts/grafiken_data/abb_rek1_netzwerk.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import _common as K  # noqa: E402
from hydrosim.recon import netzwerke as NW  # noqa: E402

C, PL, plt = K.C, K.PL, K.plt


def data():
    net = NW.network(C.D13_IMAGE)
    W, H, D = net.box
    ox, oy = net.origin
    curves = [np.asarray(q, float) for q in net.fibrils]
    bounds = ((ox, ox + W), (oy, oy + H), (0.0, D))
    s = NW.v1_summary(C.D13_IMAGE)
    rods = json.loads((Path(C.TORCH_SIM_ARCHIVE) / "Bilder" / C.D13_IMAGE / "rods.json").read_text(encoding="utf-8"))["rods"]
    lengths = np.array([np.linalg.norm(np.diff(c, axis=0), axis=1).sum() for c in curves])
    fwhm = np.array([float(r["fwhm_nm"]) for r in rods])
    return curves, np.asarray(bounds, float), s, lengths, fwhm, rods


FIT_LIMIT_TOL_NM = 0.05      # PROPOSED: rods within 0.05 nm of the smallest / largest FWHM of the image sit at a limit of the width fit


def view():
    """Perspective saved on the page of ansicht_rek1_html.py (GD_REK1_VIEW_FILE), or None."""
    if not C.GD_REK1_VIEW_FILE.exists():
        return None
    v = json.loads(C.GD_REK1_VIEW_FILE.read_text(encoding="utf-8"))
    if v["image"] != C.D13_IMAGE:
        raise ValueError(f"{C.GD_REK1_VIEW_FILE}: view of {v['image']}, not {C.D13_IMAGE}")
    return v


def render(curves, bounds):
    from scripts.figures import figures_data_chapter as FD
    v = view()
    if v is None:
        W, Hh = C.GD_RECON_CROP_NM
        cx, cy = bounds[0].mean(), bounds[1].mean()
        lo = np.array([cx - W / 2, cy - Hh / 2])
    else:
        x0, y0, W, Hh = v["crop_nm"]
        lo = np.array([x0, y0])
    hi = lo + np.array([W, Hh])
    D = bounds[2, 1]
    tubes = []
    for c in curves:
        for run in FD.clip_runs(c, lo, hi):
            P = run.copy()
            P[:, :2] -= lo
            tubes.append((FD.to_plot(P), P[:, 2]))
    box = (0.0, W, -Hh, 0.0, -D, 0.0)
    if v is None:
        img = trim(FD.render3d(tubes, (0.0, D), 0.5 * C.D13_FIBRIL_D_NM, box=box, size=2400, elev=35.0, azim=20.0))
    else:                                  # the user's framing: no trimming
        img = render_view(tubes, (0.0, D), 0.5 * C.D13_FIBRIL_D_NM, box if v.get("show_box", True) else None, 2400, v)
    return img, D, len(tubes)


def render_view(tubes, clim, radius, box, size, v):
    """Tubes as figures_data_chapter.render3d (smooth_line, tube filter, depth colours, box outline), seen with the camera saved on
    the page of ansicht_rek1_html.py (plot coordinates): position, focal point, up, parallel scale (half the image height) or vertical
    view angle; window size x aspect by size."""
    import pyvista as pv
    from scripts.figures import figures_data_chapter as FD
    k = v["camera"]
    pl = pv.Plotter(off_screen=True, window_size=(int(round(size * v["aspect"])), size))
    pl.set_background("white")
    for P, sc in tubes:
        if len(P) < 2:
            continue
        P, sc = FD.smooth_line(P, sc)
        line = pv.lines_from_points(P)
        line["s"] = sc
        pl.add_mesh(line.tube(radius=radius, n_sides=20), scalars="s", cmap=FD.DEPTH_CMAP, clim=clim, smooth_shading=True,
                    show_scalar_bar=False)
    if box is not None:
        pl.add_mesh(pv.Box(bounds=box).outline(), color="#999999", line_width=1.5)
    if k["projection"] == "parallel":
        pl.enable_parallel_projection()
    pl.camera.position = tuple(k["position"])
    pl.camera.focal_point = tuple(k["focal_point"])
    pl.camera.up = tuple(k["up"])
    if k["projection"] == "parallel":
        pl.camera.parallel_scale = float(k["parallel_scale"])
    else:
        pl.camera.view_angle = float(k["view_angle_deg"])
    pl.reset_camera_clipping_range()
    img = pl.screenshot(return_img=True)
    pl.close()
    return img


def trim(img, pad=12):
    """Remove the white margin of the off-screen render (display only)."""
    ink = np.any(img[..., :3] < 250, axis=2)
    r, c = np.where(ink)
    return img[max(r.min() - pad, 0):r.max() + pad, max(c.min() - pad, 0):c.max() + pad]


def main():
    print("Reconstruction figure 1: network section, fibril length and thickness")
    curves, bounds, s, lengths, fwhm, rods = data()
    img, D, n_tubes = render(curves, bounds)
    at_lim = (fwhm <= fwhm.min() + FIT_LIMIT_TOL_NM) | (fwhm >= fwhm.max() - FIT_LIMIT_TOL_NM)
    f = K.folder("recon")
    with PL.style():
        Wf = PL.WIDTH["half"]
        fig = plt.figure(figsize=(Wf, Wf * img.shape[0] / img.shape[1]))
        fig.set_layout_engine("none")
        ax = fig.add_axes([0, 0, 1, 1])
        ax.imshow(img, interpolation="lanczos")
        ax.set_axis_off()
        K.save_image(fig, f / "abb_rek1_netzwerk_3d")

        W = PL.WIDTH["full"]
        fig = plt.figure(figsize=(W, 3.0))
        gs = fig.add_gridspec(2, 2, width_ratios=[1.35, 1], height_ratios=[1, 1])
        axA = fig.add_subplot(gs[:, 0])
        axA.imshow(img, interpolation="lanczos", rasterized=True)
        axA.set_axis_off()
        PL.panel_label(axA, "A", x=0.0, y=1.0)
        sm = plt.cm.ScalarMappable(norm=plt.Normalize(0.0, D), cmap="viridis")
        cb = fig.colorbar(sm, ax=axA, orientation="horizontal", fraction=0.05, pad=0.02, shrink=0.6)
        cb.set_label("Depth below top layer (nm)", fontsize=8)
        cb.ax.tick_params(labelsize=7)
        axB = fig.add_subplot(gs[0, 1])
        edges = np.arange(0, np.percentile(lengths, 99) + 10, 10)
        axB.hist(lengths, bins=edges, color=PL.SINGLE[0], edgecolor=PL.SINGLE[1], linewidth=0.5)
        med = np.median(lengths)
        axB.axvline(med, color=PL.SINGLE[1], lw=1.2, ls=PL.DASH_THEORY)
        axB.text(0.97, 0.92, f"median {med:.0f} nm\n90 % < {np.percentile(lengths, 90):.0f} nm\nn = {len(lengths)}",
                 transform=axB.transAxes, ha="right", va="top", fontsize=8)
        axB.set_xlabel("Fibril length (nm)")
        axB.set_ylabel("Fibrils")
        axB.set_xlim(0, edges[-1])
        PL.panel_label(axB, "B", x=-0.25, y=1.08)
        axC = fig.add_subplot(gs[1, 1])
        e2 = np.arange(0, 22.5, 1.0)
        axC.hist([fwhm[~at_lim], fwhm[at_lim]], bins=e2, stacked=True, color=[K.DRIED[0], "0.75"], edgecolor=[K.DRIED[1], "0.5"],
                 linewidth=0.5, label=["Fitted", "At fit limit"])
        m, sd = C.FIBRIL_DIAMETER_MEAN_NM, C.FIBRIL_DIAMETER_SD_NM
        axC.axvspan(m - sd, m + sd, color="#dddddd", lw=0, zorder=0)
        axC.axvline(np.median(fwhm[~at_lim]), color=K.DRIED[1], lw=1.2, ls=PL.DASH_THEORY)
        axC.axvline(C.D13_FIBRIL_D_NM, color="k", lw=1.0, ls=":")
        axC.text(0.03, 0.92, f"median {np.median(fwhm[~at_lim]):.1f} nm\n(all rods {np.median(fwhm):.1f} nm)\nn = {len(fwhm)} rods",
                 transform=axC.transAxes, ha="left", va="top", fontsize=7)
        axC.legend(loc="upper right", fontsize=7, handlelength=1.0, labelspacing=0.25)
        top = 1.9 * axC.get_ylim()[1]
        axC.text(C.D13_FIBRIL_D_NM - 0.25, 0.97 * top, f"simulation {C.D13_FIBRIL_D_NM:g} nm", rotation=90, ha="right", va="top",
                 fontsize=6.5)
        axC.text(m + sd + 0.25, 0.97 * top, f"user {m:g} ± {sd:g} nm", rotation=90, ha="left", va="top", fontsize=6.5, color="0.35")
        axC.set_ylim(0, 1.9 * axC.get_ylim()[1])
        axC.set_xlabel("Apparent fibril width, FWHM (nm)")
        axC.set_ylabel("Rods")
        axC.set_xlim(0, e2[-1])
        PL.panel_label(axC, "C", x=-0.25, y=1.08)
        K.save_plot(fig, f / "abb_rek1_netzwerk")

    K.write_data(pd.DataFrame({"fibril": np.arange(len(lengths)), "length_nm": lengths}), f / "abb_rek1_fibrillenlaengen",
                 f"Reconstruction figure 1: fibril lengths of image {C.D13_IMAGE}",
                 [f"3D arc length of the fibrils of {C.D13_IMAGE}, {C.RECON_PIPELINE_NAMES[C.RECON_PIPELINE]}; fibrils cut by the image border included."])
    K.write_data(pd.DataFrame({"rod": [r["id"] for r in rods], "fwhm_nm": fwhm, "length_nm": [float(r["length_nm"]) for r in rods],
                               "mean_depth_nm": [float(r["mean_depth_nm"]) for r in rods], "at_fit_limit": at_lim}),
                 f / "abb_rek1_fibrillendicken",
                 f"Reconstruction figure 1: apparent fibril widths (FWHM) of image {C.D13_IMAGE}",
                 ["FWHM of the fitted brightness profile per rod (rods.json of the batch), includes the Pt coating.",
                  f"User fibril diameter {C.FIBRIL_DIAMETER_MEAN_NM} +- {C.FIBRIL_DIAMETER_SD_NM} nm; simulation diameter "
                  f"{C.D13_FIBRIL_D_NM} nm (D13_FIBRIL_D_NM)."])
    K.sidecar(f / "abb_rek1_netzwerk", {
        "image": C.D13_IMAGE, "slab_nm": (bounds[:, 1] - bounds[:, 0]).tolist(), "crop_nm": (view() or {}).get("crop_nm", C.GD_RECON_CROP_NM), "view_file": str(C.GD_REK1_VIEW_FILE) if view() else None,
        "tube_diameter_nm": C.D13_FIBRIL_D_NM, "tube_pieces_in_crop": n_tubes, "n_fibrils": len(lengths),
        "length_median_nm": float(np.median(lengths)), "length_p90_nm": float(np.percentile(lengths, 90)),
        "fwhm_median_nm": float(np.median(fwhm)),
        "fwhm_median_without_fit_limits_nm": float(np.median(fwhm[~at_lim])), "rods_at_fit_limit": int(at_lim.sum()), "fwhm_p5_p95_nm": np.percentile(fwhm, [5, 95]).tolist(),
        "batch_summary": {k: s.get(k) for k in ("fibril_length_median_nm", "fibril_length_p90_nm", "fwhm_median_nm", "thickness_nm",
                                                "visible_depth_nm", "n_fibrils")}})


if __name__ == "__main__":
    main()
