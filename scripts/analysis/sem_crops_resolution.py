"""
Detail evaluation of SEM images (user, 2026-11-20, docs/task_sem_resolution_diffusion.md), images 1-3 of the task; image 4 (diffusion)
is scripts/diffusion/sem013_expanded_diffusion.py.

1 Example crop (SEM_DETAIL_EXAMPLE, a crop of 20mg_50nm_350kx_011): the reconstructed fibrils inside it as a 3D picture in the views
  SEM_DETAIL_3D_VIEWS (oblique, top, side), coloured by depth, beside the measured crop; one large oblique view on its own.
2 Ladder crop (SEM_DETAIL_LADDER): every X crossing of the reconstruction inside the crop zoomed into a box of 2 SEM_DETAIL_ZOOM_HALF_NM
  around the crossing, seen nearly from the side (elevation SEM_DETAIL_ZOOM_ELEV_DEG, perpendicular to the bisector of the two fibrils),
  so that the two fibrils are seen lying on top of each other; the rung marks the depth difference (value in nm and in fibril diameters).
  1 and 2 read the crops of scripts/analysis/data_chapter_crops.py (OUTPUT_ROOT/data_chapter/crops.npz|json: whole-image reconstruction
  of 011, rods with depth in nm, X crossings); the tubes are also written as JSON for an interactive viewer.
3 Resolution series RES_SERIES (one site, finest image first). Every image is reconstructed with the batch method (RECON_BATCH_OUT/<image>
  where it exists, else recon/pipeline.run_image into RES_RECON_OUT, each image in its own spawn process as in sem_rod_batch.py); every
  image is located in the next coarser one (hydrosim/registration.py: resampled to the coarse pixel, high-passed, normalised
  cross-correlation, relative scale of the magnification calibration searched over RES_SCALE_SEARCH); the chain of maps gives every image
  in the frame of the finest one (a pair below RES_MIN_DISTINCTNESS ends the chain: no overlay beyond it). Inside the field of view of
  the finest image minus RES_MARGIN_NM, per image:
    recall = share of the reference length (finest reconstruction) within each tolerance RES_TOLERANCES_NM of the image's centre lines,
    precision = the same the other way round, median distance;
    depth of the points matched within DETECT_TOL_NM against the reference depth, after removing the median offset (every
    reconstruction has its own top layer): rms difference and Pearson r;
    centre-line length and X crossings per area, whole-field values of the reconstruction (visible depth, apparent width, fibril
    length, Lp, renderer score);
    projected pore of the reconstruction: pixels of the window (grid RES_MASK_H_NM) with no centre line within d_f / 2 in the top view
    of the whole visible layer, measured with HyPoPy (local thickness, EDM) as any binary pore image (no grey-value threshold).
Output SEM_DETAIL_OUT/crops (PNG 600 dpi, sidecar JSON, *_3d.json) and SEM_DETAIL_OUT/resolution (registration.json, comparison.json,
figures). Figures: style guide via hydrosim/plotting.py, English labels, no titles. Runs from the file; reconstructions and the
registration are cached, figures are redrawn from the caches on every run.
"""

# Workflow: Cached reconstruction statistics and parameter comparisons.
# Run from file: scripts/analysis/sem_crops_resolution.py (no command-line arguments).
# Model parameters and result/cache locations remain in hydrosim.config.
from __future__ import annotations

import json
import multiprocessing as mp
import pickle
import sys
import time
import traceback
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from hydrosim import config as C  # noqa: E402
from hydrosim import plotting as PL  # noqa: E402
from hydrosim import registration as RG  # noqa: E402

OUT_CROPS = C.SEM_DETAIL_OUT / "crops"
OUT_RES = C.SEM_DETAIL_OUT / "resolution"
D_F = C.RECON_FIBRIL_THICKNESS_NM
SERIES_COLORS = (PL.REFERENCE[0], PL.SINGLE[0], PL.CAT_A[0], PL.CAT_B[0])


def log(msg):
    print(msg, flush=True)
    C.SEM_DETAIL_OUT.mkdir(parents=True, exist_ok=True)
    with open(C.SEM_DETAIL_OUT / "run_log.txt", "a", encoding="utf-8") as fh:
        fh.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {msg}\n")


def jsonable(o):
    if isinstance(o, dict):
        return {str(k): jsonable(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [jsonable(v) for v in o]
    if isinstance(o, np.ndarray):
        return jsonable(o.tolist())
    if isinstance(o, (np.floating, float)):
        return None if not np.isfinite(o) else float(o)
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, np.bool_):
        return bool(o)
    return o


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(jsonable(data), indent=1), encoding="utf-8")


def tubes_json(path, tubes, radius, box, extra):
    """Tubes for an interactive viewer: plot frame (x right, y up, z up = towards the viewer of the SEM), nm."""
    write_json(path, {"frame": "x right, y up, z up (towards the SEM detector), nm", "radius_nm": radius, "box": list(box),
                      "tubes": [{"xyz": np.round(P, 2), "depth_nm": None if sc is None else np.round(sc, 2)} for P, sc in tubes]} | extra)


# ── 1 / 2: crops of the whole-image reconstruction of 011 ──

def load_crops():
    src = C.OUTPUT_ROOT / "data_chapter"
    if not (src / "crops.npz").exists():
        raise FileNotFoundError(f"{src / 'crops.npz'} missing: run scripts/analysis/data_chapter_crops.py first")
    A = dict(np.load(src / "crops.npz"))
    M = json.loads((src / "crops.json").read_text(encoding="utf-8"))
    for key, path in (("example", C.SEM_DETAIL_EXAMPLE), ("ladder", C.SEM_DETAIL_LADDER)):
        if Path(M["batch"]["crops"][key]["file"]) != Path(path):
            raise ValueError(f"crops.json holds {M['batch']['crops'][key]['file']} as '{key}', config asks for {path}; rerun "
                             f"data_chapter_crops.py")
    return A, M


def fig_example(A, M):
    from scripts.figures import figures_data_chapter as FD
    b = M["batch"]
    px = b["pixel_nm"]
    x0, y0, w, h = b["crops"]["example"]["window_px"]
    lo_nm, hi_nm = (x0 * px, y0 * px), ((x0 + w) * px, (y0 + h) * px)
    runs = FD.rods_in_window(A, M, lo_nm, hi_nm, 0.0)
    zz = np.concatenate([P[:, 2] for _, P in runs])
    ztop, zbot = float(zz.min()) - 0.5 * D_F, float(zz.max()) + 0.5 * D_F
    clim = (5 * np.floor(zz.min() / 5), 5 * np.ceil(zz.max() / 5))
    tubes = [(FD.to_plot(P), P[:, 2]) for _, P in runs]
    box = (lo_nm[0], hi_nm[0], -hi_nm[1], -lo_nm[1], -zbot, -ztop)
    views = [FD.render3d(tubes, clim, 0.5 * D_F, box=box, elev=el, azim=az, size=1600) for el, az in C.SEM_DETAIL_3D_VIEWS]
    big = FD.render3d(tubes, clim, 0.5 * D_F, box=box, elev=C.SEM_DETAIL_3D_VIEWS[0][0], azim=C.SEM_DETAIL_3D_VIEWS[0][1], size=2400)
    meas = A["image"][y0:y0 + h, x0:x0 + w]
    lo, hi = np.percentile(meas, [0.5, 99.5])
    plt = PL.plt
    with PL.style():
        W = PL.WIDTH["full"]
        fig = plt.figure(figsize=(W, W + 0.45))
        fig.set_layout_engine("none")
        side, gap = (W - 0.06 - 0.08) / 2, 0.08
        axs = [fig.add_axes([(0.03 + c * (side + gap)) / W, (0.5 + (1 - r) * (side + 0.04)) / (W + 0.45), side / W, side / (W + 0.45)])
               for r in range(2) for c in range(2)]
        FD.sem_panel(axs[0], meas, lo, hi, px, 50, "A")
        for k, (img, lab) in enumerate(zip(views, "BCD")):
            FD.img_panel(axs[k + 1], img, lab)
        FD.colorbar_below(fig, axs[3], PL.plt.cm.ScalarMappable(norm=PL.plt.Normalize(*clim), cmap=FD.DEPTH_CMAP),
                          "Depth below top layer (nm)")
        PL.save(fig, OUT_CROPS / "example_3d_views.png")
        fig = plt.figure(figsize=(W, W))
        ax = fig.add_axes([0, 0.08, 1, 0.92])
        ax.imshow(big, interpolation="lanczos")
        ax.set_axis_off()
        cax = fig.add_axes([0.3, 0.045, 0.4, 0.018])
        cb = fig.colorbar(PL.plt.cm.ScalarMappable(norm=PL.plt.Normalize(*clim), cmap=FD.DEPTH_CMAP), cax=cax, orientation="horizontal")
        cb.set_label("Depth below top layer (nm)", fontsize=8)
        cb.ax.tick_params(labelsize=7)
        PL.save(fig, OUT_CROPS / "example_3d.png")
    info = {"image": b["image"], "crop": str(C.SEM_DETAIL_EXAMPLE), "window_px": [x0, y0, w, h], "window_nm": [w * px, h * px],
            "pixel_nm": px, "visible_depth_nm": b["visible_depth_nm"], "depth_range_nm": [float(zz.min()), float(zz.max())],
            "n_rod_pieces": len(runs), "n_crossings": b["crops"]["example"]["n_crossings"], "views_elev_azim_deg": C.SEM_DETAIL_3D_VIEWS,
            "fibril_diameter_drawn_nm": D_F, "depth": "reconstruction depth below the top layer (d_f 9 nm scale)"}
    write_json(OUT_CROPS / "example_3d.json", info)
    tubes_json(OUT_CROPS / "example_3d_tubes.json", tubes, 0.5 * D_F, box, {"clim_nm": clim})
    log(f"example: {len(runs)} rod pieces, depth {zz.min():.1f}-{zz.max():.1f} nm -> example_3d.png, example_3d_views.png")
    return info


def _tangent(P, j, half_nm=5.0):
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P[:, :2], axis=0), axis=1))])
    a, b = np.searchsorted(s, s[j] - half_nm), np.searchsorted(s, s[j] + half_nm) - 1
    a, b = max(a, 0), min(max(b, a + 1), len(P) - 1)
    v = P[b, :2] - P[a, :2]
    return v / np.linalg.norm(v)


def fig_ladder(A, M):
    from scripts.figures import figures_data_chapter as FD
    b = M["batch"]
    px = b["pixel_nm"]
    x0, y0, w, h = b["crops"]["ladder"]["window_px"]
    xs = [x for x in b["crossings"] if x0 <= x["point_px"][0] < x0 + w and y0 <= x["point_px"][1] < y0 + h]
    xs.sort(key=lambda x: (x["point_px"][1], x["point_px"][0]))
    half = C.SEM_DETAIL_ZOOM_HALF_NM
    cols = (PL.SINGLE[0], PL.CAT_B[0])
    zooms, rows = [], []
    for n, x in enumerate(xs, 1):
        q = np.array(x["point_px"]) * px
        lo_nm, hi_nm = q - half, q + half
        k1, k2 = (int(k) for k in x["rods"])
        depth, tang = [], []
        for k in (k1, k2):
            P = A[f"rod{k}"].astype(float)
            j = int(np.argmin(np.hypot(*(P[:, :2] - q).T)))
            depth.append(float(P[j, 2]))
            tang.append(_tangent(P, j))
        u1, u2 = tang
        bis = u1 + np.sign(np.dot(u1, u2)) * u2
        bis /= np.linalg.norm(bis)
        view = np.array([-bis[1], bis[0]])                       # horizontal view direction, image frame (y down)
        vp = np.array([view[0], -view[1]])                       # plot frame (y up)
        azim = float(np.degrees(np.arctan2(vp[0], -vp[1])))
        angle = float(np.degrees(np.arccos(abs(np.clip(np.dot(u1, u2), -1, 1)))))
        tubes, colors_ = [], []
        for k, P in FD.rods_in_window(A, M, lo_nm, hi_nm, 0.0):
            if k in (k1, k2):
                tubes.append((FD.to_plot(P), P[:, 2]))
                colors_.append(cols[0] if k == k1 else cols[1])
            elif P[:, 2].min() < max(depth) + 2 * D_F and P[:, 2].max() > min(depth) - 2 * D_F:
                tubes.append((FD.to_plot(P), None))
                colors_.append(None)
        ztop, zbot = min(depth) - D_F, max(depth) + D_F
        box = (lo_nm[0], hi_nm[0], -hi_nm[1], -lo_nm[1], -zbot, -ztop)
        rung = [(FD.to_plot(np.array([[q[0], q[1], depth[0]]]))[0], FD.to_plot(np.array([[q[0], q[1], depth[1]]]))[0], FD.ACCENT)]
        img = FD.render3d(tubes, (0.0, 1.0), 0.5 * D_F, box=box, elev=C.SEM_DETAIL_ZOOM_ELEV_DEG, azim=azim, size=1400,
                          colors_=colors_, rungs=rung)
        dz = abs(depth[0] - depth[1])
        zooms.append(img)
        rows.append({"n": n, "rods": [k1, k2], "point_px": x["point_px"], "delta_nm": x["delta_nm"], "depths_nm": depth,
                     "delta_at_vertices_nm": dz, "crossing_angle_deg": angle, "view_azimuth_deg": azim,
                     "upper_rod": k1 if depth[0] < depth[1] else k2})
        tubes_json(OUT_CROPS / f"ladder_zoom_{n}_tubes.json", tubes, 0.5 * D_F, box, {"rung_plot_nm": [rung[0][0], rung[0][1]]})
    meas = A["image"][y0:y0 + h, x0:x0 + w]
    lo, hi = np.percentile(meas, [0.5, 99.5])
    plt = PL.plt
    ncol = 4
    nrow = int(np.ceil((len(zooms) + 1) / ncol))
    with PL.style():
        W = PL.WIDTH["full"]
        fig, axs = plt.subplots(nrow, ncol, figsize=(W, W / ncol * nrow * 1.15))
        axs = np.atleast_2d(axs).ravel()
        FD.sem_panel(axs[0], meas, lo, hi, px, 20, "A")
        for r in rows:
            cx, cy = r["point_px"][0] - x0, r["point_px"][1] - y0
            axs[0].plot(cx, cy, "o", mfc="none", mec=FD.ACCENT, ms=6, mew=0.9)
            axs[0].annotate(str(r["n"]), (cx, cy), textcoords="offset points", xytext=(4, 3), fontsize=7, color=FD.ACCENT)
        for k, (img, r) in enumerate(zip(zooms, rows), 1):
            FD.img_panel(axs[k], img, str(r["n"]))
            axs[k].text(0.5, -0.01, f"Δz = {r['delta_nm']:.1f} nm = {r['delta_nm'] / D_F:.1f} $d_f$", transform=axs[k].transAxes,
                        ha="center", va="top", fontsize=7, color=FD.ACCENT)
        for ax in axs[len(zooms) + 1:]:
            ax.set_axis_off()
        fig.tight_layout(pad=0.3)
        PL.save(fig, OUT_CROPS / "ladder_zoom.png")
    info = {"image": b["image"], "crop": str(C.SEM_DETAIL_LADDER), "window_px": [x0, y0, w, h], "pixel_nm": px,
            "zoom_box_nm": 2 * half, "view_elevation_deg": C.SEM_DETAIL_ZOOM_ELEV_DEG, "scale_c": b["scale_c"], "crossings": rows,
            "note": "delta_nm = depth difference of the reconstruction at the crossing (data_chapter_crops); depths_nm at the nearest "
                    "vertex of each rod (drawn rung)"}
    write_json(OUT_CROPS / "ladder_zoom.json", info)
    log(f"ladder: {len(rows)} crossings, depth differences " + ", ".join(f"{r['delta_nm']:.1f}" for r in rows) + " nm -> ladder_zoom.png")
    return info


# ── 3: resolution series ──

def recon_dir(name):
    d = C.RECON_BATCH_OUT / name
    return d if (d / "summary.json").exists() else C.RES_RECON_OUT / name


def _reconstruct_worker(path, out):
    sys.stdout.reconfigure(encoding="utf-8")
    from hydrosim.recon import pipeline
    try:
        s = pipeline.run_image(path, out, log=lambda m: print(f"  [{Path(path).stem}] {m}", flush=True))
        return {"ok": True, "summary": s}
    except Exception:
        return {"ok": False, "error": traceback.format_exc()}


def reconstruct_series():
    ctx = mp.get_context("spawn")
    status = {}
    for name in C.RES_SERIES:
        d = recon_dir(name)
        if (d / "summary.json").exists():
            status[name] = {"dir": str(d), "ok": True, "source": "batch" if d.parent == C.RECON_BATCH_OUT else "this script"}
            continue
        err = d / "error.txt"
        if err.exists():
            status[name] = {"dir": str(d), "ok": False, "error": err.read_text(encoding="utf-8").strip().splitlines()[-1]}
            log(f"{name}: earlier reconstruction failed ({status[name]['error']}); delete {err} to retry")
            continue
        t0 = time.time()
        log(f"{name}: reconstruction (batch method) -> {d}")
        d.mkdir(parents=True, exist_ok=True)
        with ProcessPoolExecutor(max_workers=1, mp_context=ctx) as ex:
            r = ex.submit(_reconstruct_worker, str(C.SEM_DATA_ROOT / f"{name}.tif"), str(d)).result()
        if r["ok"]:
            s = r["summary"]
            status[name] = {"dir": str(d), "ok": True, "source": "this script"}
            log(f"  {name}: {s['n_rods']} rods, D_vis {s['visible_depth_nm']:.0f} nm, {s['n_crossings']} crossings ({time.time() - t0:.0f} s)")
        else:
            err.write_text(r["error"], encoding="utf-8")
            status[name] = {"dir": str(d), "ok": False, "error": r["error"].strip().splitlines()[-1]}
            log(f"  {name}: reconstruction failed: {status[name]['error']}")
    return status


def image_of(name):
    from hydrosim.recon import pipeline as PP
    return PP.load_image(C.SEM_DATA_ROOT / f"{name}.tif")


def register_series():
    path = OUT_RES / "registration.json"
    key = {"series": list(C.RES_SERIES), "highpass_nm": C.RES_HIGHPASS_NM, "template_fraction": C.RES_TEMPLATE_FRACTION,
           "scales": list(C.RES_SCALE_SEARCH)}
    if path.exists():
        reg = json.loads(path.read_text(encoding="utf-8"))
        if reg["key"] == jsonable(key):
            return reg
    import tifffile
    pairs, maps = [], []
    for fine, coarse in zip(C.RES_SERIES[:-1], C.RES_SERIES[1:]):
        F, mf = image_of(fine)
        G, mg = image_of(coarse)
        r = RG.locate(F, mf["pixel_nm"], G, mg["pixel_nm"], C.RES_HIGHPASS_NM, C.RES_TEMPLATE_FRACTION, C.RES_SCALE_SEARCH)
        stage = []
        for n in (fine, coarse):
            with tifffile.TiffFile(C.SEM_DATA_ROOT / f"{n}.tif") as t:
                st = t.fei_metadata["Stage"]
                stage.append(np.array([st["StageX"], st["StageY"]]) * 1e9)
        cf = np.array(r["o_nm"]) + r["k"] * 0.5 * np.array([F.shape[1], F.shape[0]]) * mf["pixel_nm"]
        cg = 0.5 * np.array([G.shape[1], G.shape[0]]) * mg["pixel_nm"]
        ok = r["distinctness"] >= C.RES_MIN_DISTINCTNESS
        pairs.append({"fine": fine, "coarse": coarse, "pixel_nm": [mf["pixel_nm"], mg["pixel_nm"]], "registered": ok,
                      "centre_offset_nm": float(np.linalg.norm(cf - cg)), "stage_offset_nm": float(np.linalg.norm(stage[0] - stage[1])),
                      "shape_fine": list(F.shape), "shape_coarse": list(G.shape)} | r)
        log(f"registration {fine} in {coarse}: o = ({r['o_nm'][0]:.1f}, {r['o_nm'][1]:.1f}) nm, k = {r['k']:.3f}, NCC {r['ncc']:.3f}, "
            f"distinctness {r['distinctness']:.2f} -> {'registered' if ok else 'NOT registered'}; centre offset "
            f"{pairs[-1]['centre_offset_nm']:.0f} nm, stage offset {pairs[-1]['stage_offset_nm']:.0f} nm")
        maps.append((r["o_nm"], r["k"]))
    chain = RG.compose(maps)
    n_ok = 1
    for p in pairs:
        if not p["registered"]:
            break
        n_ok += 1
    reg = {"key": key, "pairs": pairs, "frames": [{"name": n, "O_nm": O, "K": K, "in_chain": i < n_ok}
                                                  for i, (n, (O, K)) in enumerate(zip(C.RES_SERIES, chain))]}
    write_json(path, reg)
    return json.loads(path.read_text(encoding="utf-8"))


def recon_lines(d):
    """Rods of one reconstruction: (vertices nm (x, y) in the image frame, depth nm per vertex), the summary, the X crossings (nm)."""
    from hydrosim.recon import data, report_batch as RB, scale as SC, pipeline as PP
    rl, s = RB.rod_depth_lines(d)
    px = s["pixel_nm"]
    PP.set_pixel_size(px)
    cl = pickle.load(open(d / "cache" / "centrelines.pkl", "rb"))
    keep = pickle.load(open(d / "cache" / "calibration.pkl", "rb"))["keep"]
    ref = pickle.load(open(d / "cache" / "refit.pkl", "rb"))
    rods = [data.build_rod(0, k, np.asarray(v), tuple(s["shape"]), px, window_nm=C.RECON_FULL_ENTRY_NM)
            for k, v in enumerate(cl) if keep[k]]
    xs = SC.x_crossings(rods, ref["knots"])
    lines = [(np.asarray(v, float) * px, np.asarray(dep, float)) for v, dep, _ in rl]
    return lines, s, [np.asarray(x["point_px"], float) * px for x in xs]


def hypopy_mask(pore, h):
    """HyPoPy local thickness and EDM of a binary pore image (pore = True), as hypopy_bridge.cross_sections."""
    from hydrosim import hypopy_bridge as hb
    LT = hb.batch_unthresholded.lt
    px_um = h / 1000.0
    lt_mean, lt_median = LT.summary(LT.local_thickness(pore), pore, px_um)
    st = hb.Analysis_neu._compute_pore_stats(pore.astype(np.uint8), pore.astype(np.uint8), 1.0 / px_um)
    return {"pore_fraction": float(pore.mean()), "lt_mean_nm": lt_mean, "lt_median_nm": lt_median,
            "edm_nm": st["expectation_value_um"] * 1000.0}


def compare_series(reg, status):
    frames = {f["name"]: f for f in reg["frames"]}
    ref_name = C.RES_SERIES[0]
    _, m0 = image_of(ref_name)
    H0, W0 = m0["shape"]
    a0 = m0["pixel_nm"]
    m = C.RES_MARGIN_NM
    win = ((m, m), (W0 * a0 - m, H0 * a0 - m))
    area_um2 = (win[1][0] - win[0][0]) * (win[1][1] - win[0][1]) * 1e-6
    inside = lambda p: (p[:, 0] >= win[0][0]) & (p[:, 0] <= win[1][0]) & (p[:, 1] >= win[0][1]) & (p[:, 1] <= win[1][1])
    data = {}
    for name in C.RES_SERIES:
        f = frames[name]
        row = {"name": name, "in_chain": f["in_chain"], "reconstruction": status[name]}
        if not (f["in_chain"] and status[name]["ok"]):
            data[name] = row
            continue
        lines, s, xs = recon_lines(Path(status[name]["dir"]))
        O, K = np.asarray(f["O_nm"]), f["K"]
        l3 = [np.column_stack([(xy - O) / K, dep]) for xy, dep in lines]      # frame of the finest image, depth of this reconstruction
        pts, wts = RG.dense_points(l3, C.RES_LINE_STEP_NM)
        xs0 = np.array([(p - O) / K for p in xs]).reshape(-1, 2)
        pore = RG.projected_pore_mask([P[:, :2] for P in l3], win, C.RES_MASK_H_NM, 0.5 * D_F)
        row.update({"pixel_nm": s["pixel_nm"], "signal": s.get("signal"), "lines_3d": l3, "pts": pts, "wts": wts,
                    "summary": {k: s.get(k) for k in ("pixel_nm", "n_rods", "length_um", "S", "ncc", "fwhm_median_nm", "thickness_nm",
                                                      "n_crossings", "scale_c", "visible_depth_nm", "visible_depth_ci95_nm",
                                                      "fibril_length_median_nm", "Lp3d_nm", "Lp2d_nm", "signal", "detector")},
                    "length_density_um_per_um2": float(wts[inside(pts)].sum() * 1e-3 / area_um2),
                    "crossings_per_um2": float(inside(xs0).sum() / area_um2) if len(xs0) else 0.0,
                    "projected_pore": hypopy_mask(pore, C.RES_MASK_H_NM), "pore_mask": pore})
        data[name] = row
    ref = data[ref_name]
    rin = inside(ref["pts"])
    for name, row in data.items():
        if "pts" not in row:
            continue
        tin = inside(row["pts"])
        d_rec, j_rec = RG.nearest(ref["pts"][rin][:, :2], row["pts"][:, :2])
        d_pre, _ = RG.nearest(row["pts"][tin][:, :2], ref["pts"][:, :2])
        row["recall"] = RG.covered_fraction(d_rec, ref["wts"][rin], C.RES_TOLERANCES_NM)
        row["precision"] = RG.covered_fraction(d_pre, row["wts"][tin], C.RES_TOLERANCES_NM)
        row["median_distance_nm"] = float(np.median(d_rec))
        mt = d_rec <= C.DETECT_TOL_NM
        zr, zt = ref["pts"][rin][mt, 2], row["pts"][j_rec[mt], 2]
        ok = np.isfinite(zr) & np.isfinite(zt)
        if ok.sum() >= 10 and name != ref_name:
            dz = zt[ok] - zr[ok]
            off = float(np.median(dz))
            row["depth"] = {"n_points": int(ok.sum()), "median_offset_nm": off, "rms_nm": float(np.sqrt(np.mean((dz - off) ** 2))),
                            "pearson_r": float(np.corrcoef(zr[ok], zt[ok])[0, 1]), "z_ref": zr[ok], "z_img": zt[ok] - off}
        elif name != ref_name:
            row["depth"] = {"n_points": int(ok.sum()), "note": "no depth scale or too few matched points"}
    res = {"reference": ref_name, "window_nm": win, "area_um2": area_um2, "tolerances_nm": list(C.RES_TOLERANCES_NM),
           "depth_match_tol_nm": C.DETECT_TOL_NM, "registration": reg["pairs"],
           "images": {n: {k: v for k, v in r.items() if k not in ("lines_3d", "pts", "wts", "pore_mask")} | (
               {"depth": {k: v for k, v in r["depth"].items() if k not in ("z_ref", "z_img")}} if "depth" in r else {})
                      for n, r in data.items()}}
    write_json(OUT_RES / "comparison.json", res)
    for n, r in data.items():
        if "recall" in r:
            k45 = list(C.RES_TOLERANCES_NM).index(C.DETECT_TOL_NM)
            dep = r.get("depth", {})
            log(f"{n} ({r['pixel_nm']:.2f} nm/px): recall {r['recall'][k45]:.2f}, precision {r['precision'][k45]:.2f} at "
                f"{C.DETECT_TOL_NM} nm, median distance {r['median_distance_nm']:.1f} nm, length {r['length_density_um_per_um2']:.1f} um/um2, "
                f"depth rms {dep.get('rms_nm', float('nan')):.1f} nm (r {dep.get('pearson_r', float('nan')):.2f}), projected pore EDM "
                f"{r['projected_pore']['edm_nm']:.1f} nm")
    return data, res


def fig_registration(reg, status):
    plt = PL.plt
    names = list(C.RES_SERIES)[::-1]                     # coarse -> fine
    pairs = {p["fine"]: p for p in reg["pairs"]}
    with PL.style():
        W = PL.WIDTH["full"]
        fig, axs = plt.subplots(2, 2, figsize=(W, W * 0.69))
        for ax, name, lab in zip(axs.ravel(), names, "ABCD"):
            img, meta = image_of(name)
            lo, hi = np.percentile(img, [0.5, 99.5])
            ax.imshow(img, cmap="gray", vmin=lo, vmax=hi, interpolation="nearest")
            ax.set_xticks([])
            ax.set_yticks([])
            px = meta["pixel_nm"]
            bar = {True: 1000.0, False: 100.0}[px > 2]
            PL.scalebar(ax, bar / px, f"{bar:g} nm" if bar < 1000 else "1 µm")
            PL.panel_label(ax, lab, color="white")
            ax.text(0.97, 0.97, f"{name.split('_')[2]}  {px:.2f} nm/px", transform=ax.transAxes, ha="right", va="top", fontsize=7,
                    color="white")
            fine = C.RES_SERIES[C.RES_SERIES.index(name) - 1] if C.RES_SERIES.index(name) > 0 else None
            if fine and fine in pairs:
                p = pairs[fine]
                o, k = np.asarray(p["o_nm"]) / px, p["k"]
                hf, wf = p["shape_fine"]
                pf = p["pixel_nm"][0]
                col = PL.REFERENCE[0] if p["registered"] else "#ff3030"
                ax.add_patch(plt.Rectangle((o[0], o[1]), wf * pf * k / px, hf * pf * k / px, fill=False, ec=col, lw=1.0,
                                           ls="-" if p["registered"] else "--"))
                ax.text(o[0], o[1] - 8, f"NCC {p['ncc']:.2f}", color=col, fontsize=6, va="bottom")
        fig.tight_layout(pad=0.3)
        PL.save(fig, OUT_RES / "registration.png")


def fig_overlay(data, res):
    from scripts.figures import figures_data_chapter as FD
    plt = PL.plt
    ref_name = C.RES_SERIES[0]
    img0, m0 = image_of(ref_name)
    a0 = m0["pixel_nm"]
    reg_frames = {f["name"]: f for f in json.loads((OUT_RES / "registration.json").read_text(encoding="utf-8"))["frames"]}
    shown = [n for n in C.RES_SERIES if "pts" in data[n]]
    with PL.style():
        W = PL.WIDTH["full"]
        fig, axs = plt.subplots(2, 2, figsize=(W, W * 0.69))
        for ax, name, lab in zip(axs.ravel(), C.RES_SERIES, "ABCD"):
            ax.set_xticks([])
            ax.set_yticks([])
            PL.panel_label(ax, lab, color="white")
            f = reg_frames[name]
            img, meta = image_of(name)
            if not f["in_chain"]:
                ax.text(0.5, 0.5, "not registered", transform=ax.transAxes, ha="center", va="center", fontsize=8)
                continue
            R = RG.to_frame(img, meta["pixel_nm"], np.asarray(f["O_nm"]), f["K"], img0.shape, a0)
            lo, hi = np.nanpercentile(R, [0.5, 99.5])
            ax.imshow(R, cmap="gray", vmin=lo, vmax=hi, interpolation="nearest")
            PL.scalebar(ax, 100.0 / a0, "100 nm")
            col = SERIES_COLORS[C.RES_SERIES.index(name)]
            if name != ref_name:
                for P in data[ref_name]["lines_3d"]:
                    ax.plot(P[:, 0] / a0, P[:, 1] / a0, "-", color="white", lw=0.25, alpha=0.7)
            if "lines_3d" in data[name]:
                for P in data[name]["lines_3d"]:
                    ax.plot(P[:, 0] / a0, P[:, 1] / a0, "-", color=col, lw=0.5)
            else:
                ax.text(0.5, 0.08, "reconstruction failed", transform=ax.transAxes, ha="center", fontsize=7, color="white")
            ax.set_xlim(-0.5, img0.shape[1] - 0.5)
            ax.set_ylim(img0.shape[0] - 0.5, -0.5)
            ax.text(0.97, 0.97, f"{meta['pixel_nm']:.2f} nm/px", transform=ax.transAxes, ha="right", va="top", fontsize=7, color="white")
        fig.tight_layout(pad=0.3)
        PL.save(fig, OUT_RES / "overlay.png")
    # 3D of every reconstruction in the comparison window, all on the depth range of the finest reconstruction (1-99 %); pieces of a
    # coarser reconstruction outside that range are not drawn and their length share is written in the panel
    win = res["window_nm"]
    renders = []
    zr = data[ref_name]["pts"][:, 2]
    zr = zr[np.isfinite(zr)]
    clim = (float(np.percentile(zr, 1)), float(np.percentile(zr, 99)))
    for name in shown:
        tubes, inside_len, total_len = [], 0.0, 0.0
        for P in data[name]["lines_3d"]:
            for run in FD.clip_runs(P, win[0], win[1]):
                seg = np.linalg.norm(np.diff(run[:, :2], axis=0), axis=1)
                ok = np.isfinite(run[:, 2]) & (run[:, 2] >= clim[0] - D_F) & (run[:, 2] <= clim[1] + D_F)
                total_len += seg.sum()
                inside_len += seg[ok[:-1] & ok[1:]].sum()
                k0 = 0
                for k in range(len(run) + 1):                       # split into runs of points inside the depth range
                    if k == len(run) or not ok[k]:
                        if k - k0 >= 2:
                            tubes.append((FD.to_plot(run[k0:k]), run[k0:k, 2]))
                        k0 = k + 1
        box = (win[0][0], win[1][0], -win[1][1], -win[0][1], -clim[1] - D_F, -clim[0] + D_F)
        share = inside_len / total_len if total_len else float("nan")
        renders.append((name, FD.render3d(tubes, clim, 0.5 * D_F, box=box, size=1600) if tubes else None, share))
        tubes_json(OUT_RES / f"recon3d_{name}_tubes.json", tubes, 0.5 * D_F, box, {"clim_nm": clim, "pixel_nm": data[name]["pixel_nm"],
                                                                                    "length_share_in_depth_range": share})
    with PL.style():
        W = PL.WIDTH["full"]
        fig = plt.figure(figsize=(W, W * 0.86))
        fig.set_layout_engine("none")
        for k, (name, img, share) in enumerate(renders):
            ax = fig.add_axes([0.01 + 0.5 * (k % 2), 0.17 + 0.41 * (1 - k // 2), 0.48, 0.40])
            if img is None:
                ax.text(0.5, 0.5, "no centre line inside the depth range\nof the finest reconstruction", ha="center", va="center",
                        fontsize=8)
                ax.set_axis_off()
            else:
                FD.img_panel(ax, img, "ABCD"[k])
            note = "" if share > 0.995 else f", {100 * share:.0f} % of the length in this depth range"
            ax.text(0.98, 0.02, f"{data[name]['pixel_nm']:.2f} nm/px{note}", transform=ax.transAxes, ha="right", va="bottom", fontsize=7)
        cax = fig.add_axes([0.3, 0.09, 0.4, 0.02])
        cb = fig.colorbar(plt.cm.ScalarMappable(norm=plt.Normalize(*clim), cmap=FD.DEPTH_CMAP), cax=cax, orientation="horizontal")
        cb.set_label("Depth below top layer (nm)", fontsize=8)
        cb.ax.tick_params(labelsize=7)
        PL.save(fig, OUT_RES / "recon3d.png")


def fig_metrics(data, res):
    plt = PL.plt
    tol = np.asarray(C.RES_TOLERANCES_NM)
    rows = [(n, data[n]) for n in C.RES_SERIES if "recall" in data[n]]
    with PL.style():
        W = PL.WIDTH["full"]
        fig, axs = plt.subplots(2, 2, figsize=(W, W * 0.78))
        for name, r in rows:
            col = SERIES_COLORS[C.RES_SERIES.index(name)]
            lab = f"{r['pixel_nm']:.2f} nm/px"
            axs[0, 0].plot(tol, r["recall"], "o-", color=col, ms=3, lw=1.0, label=lab)
            axs[0, 1].plot(tol, r["precision"], "o-", color=col, ms=3, lw=1.0, label=lab)
            if "z_ref" in r.get("depth", {}):
                zr0 = data[C.RES_SERIES[0]]["pts"][:, 2]
                lim = np.nanpercentile(zr0, [1, 99]) + np.array([-30.0, 30.0])
                zi = np.asarray(r["depth"]["z_img"])
                out = float(np.mean((zi < lim[0]) | (zi > lim[1])))
                axs[1, 0].plot(r["depth"]["z_ref"][::20], np.clip(zi[::20], *lim), ".", color=col, ms=1.5, alpha=0.5,
                               label=f"{lab}: rms {r['depth']['rms_nm']:.1f} nm, r = {r['depth']['pearson_r']:.2f}"
                                     + (f", {100 * out:.0f} % beyond axis" if out > 0.005 else ""))
                axs[1, 0].set_ylim(*lim)
        for ax, yl in ((axs[0, 0], "Recall"), (axs[0, 1], "Precision")):
            ax.axvline(C.DETECT_TOL_NM, color="black", lw=0.8, ls=PL.DASH_THEORY)
            ax.set_xscale("log")
            ax.set_xlabel("Distance tolerance (nm)")
            ax.set_ylabel(yl)
            ax.set_ylim(0, 1.02)
        axs[0, 0].legend(fontsize=6.5, frameon=False, loc="lower right")
        lim = axs[1, 0].get_xlim()
        axs[1, 0].plot(lim, lim, color="black", lw=0.8, ls=PL.DASH_THEORY)
        axs[1, 0].set_xlabel("Depth, finest image (nm)")
        axs[1, 0].set_ylabel("Depth, coarser image (nm)")
        axs[1, 0].legend(fontsize=6, frameon=False, loc="upper left")
        px = np.array([r["pixel_nm"] for _, r in rows])
        a = axs[1, 1]
        a.plot(px, [r["length_density_um_per_um2"] for _, r in rows], "o-", color=PL.SINGLE[0], ms=4, label="Centre-line length (µm/µm²)")
        a.plot(px, [r["projected_pore"]["edm_nm"] for _, r in rows], "s-", color=PL.CAT_B[0], ms=4, label="Projected pore EDM (nm)")
        a.plot(px, [r["summary"]["visible_depth_nm"] if r["summary"]["visible_depth_nm"] is not None else np.nan for _, r in rows], "^-",
               color=PL.CAT_A[0], ms=4, label="Visible depth (nm)")
        a.set_xscale("log")
        a.set_yscale("log")
        a.set_xlabel("Pixel size (nm)")
        a.set_ylabel("Value")
        a.legend(fontsize=6.5, frameon=False)
        for ax, lab in zip(axs.ravel(), "ABCD"):
            PL.panel_label(ax, lab, x=-0.16, y=1.08)
        fig.tight_layout(pad=0.4, w_pad=1.5, h_pad=1.2)
        PL.save(fig, OUT_RES / "metrics.pdf")


def main():
    OUT_CROPS.mkdir(parents=True, exist_ok=True)
    OUT_RES.mkdir(parents=True, exist_ok=True)
    log(f"=== sem_crops_resolution {time.strftime('%Y-%m-%d %H:%M')} ===")
    A, M = load_crops()
    fig_example(A, M)
    fig_ladder(A, M)
    status = reconstruct_series()
    reg = register_series()
    data, res = compare_series(reg, status)
    fig_registration(reg, status)
    fig_overlay(data, res)
    fig_metrics(data, res)
    log(f"done {C.SEM_DETAIL_OUT}")


if __name__ == "__main__":
    main()
