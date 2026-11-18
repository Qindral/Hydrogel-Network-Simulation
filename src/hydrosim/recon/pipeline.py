"""
Reconstruction of one SEM image, the method of the whole image 013 (sem_rod_full_image.py +
sem_rod_full_recalibration.py) as one function for any CPT evaluation image:

  noise model -> centre lines -> start values -> calibration (renderer A0, sigma0, k; per-rod widths;
  z; background; visibility limit) -> prune (below the visible depth / not brighter than the
  background) -> refit -> fibril thickness, depth scale from the X crossings -> fibrils, persistence.

Differences to the detailed run of 013 (time): no cross-validation per image (done on 013), no
block Hessian; the measurement sd at a crossing is the systematic sd per rod (RECON_FULL_SYS_SD_NM,
dominant on 013). All lengths in px are set from nm for the pixel size of the image
(RECON_BATCH_PX_FROM_NM). The brightness law "lin" (iteration 1) is used for all images; for
secondary-electron images (detector T2) it is not tested.
"""
from __future__ import annotations

import json
import pickle
import time
from pathlib import Path

import numpy as np
import tifffile
import torch

from .. import config as C
import hydrosim.recon.backend_full as B
import hydrosim.recon.initial_guess_full as IGF
import hydrosim.recon.z_placement as ZP


# Image I/O and explicit conversion of configured nm parameters to pixels.
def set_pixel_size(px_nm):
    C.RECON_PIXEL_NM = float(px_nm)
    for key, (nm, lo) in C.RECON_BATCH_PX_FROM_NM.items():
        v = max(nm / px_nm, lo)
        setattr(C, key, int(round(v)) if key in C.RECON_BATCH_INT_KEYS else float(v))


def tiff_pixel_nm(t):
    """Pixel size (nm) from the resolution tags of a calibrated non-FEI TIFF (e.g. an ImageJ crop of an SEM image):
    ImageJ unit nm / micron / mm, else ResolutionUnit centimetre. None for inch (screen DPI, not a calibration)."""
    tags = t.pages[0].tags
    xr = tags.get("XResolution")
    if xr is None:
        return None
    num, den = xr.value
    per_unit = num / den if den else 0.0
    if per_unit <= 0:
        return None
    unit = str((t.imagej_metadata or {}).get("unit", "")).strip()
    nm_per_unit = {"nm": 1.0, "nanometer": 1.0, "micron": 1e3, "um": 1e3, "µm": 1e3, "\\u00B5m": 1e3, "mm": 1e6}
    if unit in nm_per_unit:
        return nm_per_unit[unit] / per_unit
    ru = tags.get("ResolutionUnit")
    if ru is not None and int(ru.value) == 3:
        return 1e7 / per_unit
    return None


def load_image(path, pixel_nm=None):
    """Image and metadata of an SEM TIFF. Pixel size: pixel_nm if given, else FEI metadata, else calibrated TIFF
    resolution tags (tiff_pixel_nm); ValueError if none. Colour images are averaged to grey."""
    with tifffile.TiffFile(path) as t:
        im = t.asarray()
        md = t.fei_metadata or {}
        source = "manual" if pixel_nm is not None else ("FEI" if md.get("Scan") else "TIFF resolution")
        if pixel_nm is None:
            pixel_nm = float(md["Scan"]["PixelWidth"]) * 1e9 if md.get("Scan") else tiff_pixel_nm(t)
    if pixel_nm is None:
        raise ValueError(f"{Path(path).name}: no pixel size (no FEI metadata, no calibrated resolution tags)")
    if im.ndim == 3 and im.shape[-1] in (3, 4):
        im = im[..., :3].mean(axis=-1)
    ny = (md.get("Image") or {}).get("ResolutionY")
    if ny and im.ndim == 2 and im.shape[0] > int(ny):
        im = im[:int(ny)]                                   # FEI data bar below the scan (lyophilised images; CPT has none)
    det = md.get("Detectors", {})
    dname = det.get("Name", "")
    dmd = md.get(dname, {}) if dname else {}
    meta = {"file": str(path), "pixel_nm": float(pixel_nm), "pixel_source": source, "HV": md.get("Beam", {}).get("HV"),
            "detector": dname, "mode": det.get("Mode"), "signal": dmd.get("Signal"), "contrast": dmd.get("Contrast"),
            "brightness": dmd.get("Brightness"), "dwell_s": md.get("Scan", {}).get("Dwelltime"),
            "WD_m": md.get("EBeam", {}).get("WD"), "shape": list(im.shape)}
    if im.ndim != 2:
        raise ValueError(f"{path}: expected a single-channel image, got {im.shape}")
    return im.astype(float), meta


def _wq(x, w, q):
    o = np.argsort(x)
    return float(np.interp(q, np.cumsum(w[o]) / w.sum(), x[o]))


# Whole-image orchestration: initialization -> fit/refit -> structure -> outputs.
def run_image(path, out_dir, log=print):
    """Full reconstruction of one image file; results cached in out_dir/cache; returns the summary dict."""
    image, meta = load_image(path)
    return run_array(image, meta, out_dir, log=log, path=path)


def run_array(image, meta, out_dir, log=print, path=None):
    """Full reconstruction of an image array with metadata (pixel_nm, detector, signal, ...)."""
    from ..reference import noise_model
    from hydrosim.recon import centerlines as CL, data, fibrils as FB, model as M, scale as SC, renderer_sparse as SP
    from .renderer import Noise

    out_dir = Path(out_dir)
    cache = out_dir / "cache"
    cache.mkdir(parents=True, exist_ok=True)

    def cached(name, fn):
        p = cache / f"{name}.pkl"
        if p.exists():
            return pickle.load(open(p, "rb"))
        t0 = time.time()
        r = fn()
        pickle.dump(r, open(p, "wb"))
        log(f"    {name}: {time.time() - t0:.0f} s")
        return r

    path = meta.get("file", "synthetic") if path is None else path
    set_pixel_size(meta["pixel_nm"])
    law = C.RECON_FULL_LAW
    D_fit = M.scale(law)
    # Stage 1a: calibrated image/noise evidence for initialization.
    a, b = cached("noise", lambda: noise_model(image))
    noise = Noise(a, b, floor=max(0.1 * (a + b * float(np.median(image))), 1.0))
    # Stage 1b: XY initial guess and rod geometry (no depth optimization here).
    cl = cached("centrelines", lambda: CL.extract(image, noise, log=log)[0])
    rods = [data.build_rod(0, k, v, image.shape, C.RECON_PIXEL_NM, window_nm=C.RECON_FULL_ENTRY_NM)
            for k, v in enumerate(cl)]
    log(f"    {len(rods)} rods, pixel {meta['pixel_nm']:.3f} nm, detector {meta['detector']} ({meta['signal']})")

    # Stage 1c: initial renderer parameters, followed by depth/background starts.
    def start_gu(si):
        axis = []
        for r in si.rods:
            sel = np.abs(r.d_nm) < 1.5
            if sel.any():
                axis.append(np.median(image.ravel()[r.pix[sel]]))
        A0 = float(np.percentile(axis, 99)) if axis else float(np.percentile(image, 99))
        g = {"A0": A0, "sigma0": C.RECON_BATCH_START_SIGMA0_NM, "k": 1e-3}
        return g, M.unconstrained(law, g, B.DEVICE)

    # Stages 2/3: FullFit evaluates the sparse renderer while placing z and
    # fitting the currently configured global/width parameters. Flags are unchanged.
    def calibrate():
        si = SP.SparseImage(image, rods, noise)
        g0, gu0 = start_gu(si)
        knots0, bg0 = IGF.start_values(si, law, g0)
        if not (torch.isfinite(knots0).all() and torch.isfinite(bg0).all()):
            raise ValueError("non-finite start values")
        f = ZP.FullFit(si, law, None, knots0, bg0, fit_eta=True, gu=gu0, fit_globals=True, vis=True)
        f.optimise(max_iter=C.RECON_FULL_RECAL_ITER, log=log)
        g = {k: float(v) for k, v in M.natural(law, f.gu).items()}
        field = si.bg_field(f.bg).cpu().numpy()
        z = np.array([(r.basis_line @ f.knots[k, :r.n_knots].cpu().numpy()).mean() for k, r in enumerate(rods)])
        keep = np.ones(len(rods), bool)
        for k, r in enumerate(rods):
            m = r.line_px[len(r.line_px) // 2]
            b = float(field[min(max(int(round(m[1])), 0), field.shape[0] - 1), min(max(int(round(m[0])), 0), field.shape[1] - 1)])
            A = g["A0"] * max(1 - z[k] / D_fit, 0.0)
            keep[k] = (z[k] < D_fit - C.RECON_FULL_VIS_MARGIN_NM) and (A - b >= C.RECON_FULL_PRUNE_SD * np.sqrt(noise.var(np.array(b))))
        res = {"knots": f.knots.cpu().numpy(), "eta": f.eta.cpu().numpy(), "gu": f.gu.cpu().numpy(),
               "bg": f.bg.cpu().numpy(), "g": g, "keep": keep}
        del f, si
        torch.cuda.empty_cache() if torch.cuda.is_available() else None
        return res
    cal = cached("calibration", calibrate)
    keep = cal["keep"]
    rods2 = [r for r, k in zip(rods, keep) if k]

    # Refit after the existing visibility pruning; reuse the original fit state.
    def refit():
        si = SP.SparseImage(image, rods2, noise)
        f = ZP.FullFit(si, law, None, torch.as_tensor(cal["knots"][keep], device=B.DEVICE),
                       torch.as_tensor(cal["bg"], device=B.DEVICE), eta=torch.as_tensor(cal["eta"][keep], device=B.DEVICE),
                       fit_eta=True, gu=torch.as_tensor(cal["gu"], device=B.DEVICE), fit_globals=True, vis=True)
        f.optimise(max_iter=C.RECON_FULL_TEST_ITER, log=log)
        F_, c, sim = f.evaluate()
        res = {"knots": f.knots.cpu().numpy(), "eta": f.eta.cpu().numpy(), "bg": f.bg.cpu().numpy(),
               "g": {k: float(v) for k, v in M.natural(law, f.gu).items()},
               "comp": {k: v for k, v in c.items() if k != "chi2_bins"}, "sim": sim.cpu().numpy().astype(np.float32)}
        del f, si
        torch.cuda.empty_cache() if torch.cuda.is_available() else None
        return res
    ref = cached("refit", refit)
    g = ref["g"]

    # Evaluation 1: apparent width, crossing-based depth scale and top reference.
    z_lines = [r.basis_line @ ref["knots"][k, :r.n_knots] for k, r in enumerate(rods2)]
    z_rod = np.array([z.mean() for z in z_lines])
    widths = 2.3548 * g["sigma0"] * SP.width_factor(ref["eta"])
    d_data = float(np.median(widths[z_rod <= np.percentile(z_rod, 33)]))
    xs = SC.x_crossings(rods2, ref["knots"])
    delta = np.array([abs(x["z"][0] - x["z"][1]) for x in xs])
    s_i = np.full(len(delta), np.sqrt(2) * C.RECON_FULL_SYS_SD_NM)
    # depth scale from the X crossings with the true fibril thickness (decided by user: 9 nm); variants with
    # the apparent width of this image and with the wet diameter for comparison. D_vis is proportional to d.
    sc = cached("scale", lambda: {"user": SC.fit(delta, s_i, C.RECON_FIBRIL_THICKNESS_NM) if len(delta) >= 20 else None,
                                  "data": SC.fit(delta, s_i, d_data) if len(delta) >= 20 else None,
                                  "wet": SC.fit(delta, s_i, C.FIBRIL_DIAMETER_MEAN_NM) if len(delta) >= 20 else None})
    c = sc["user"]["c"] if sc["user"] else np.nan
    zc = np.concatenate(z_lines)
    wc = np.concatenate([np.full(len(z), r.length_nm / len(z)) for z, r in zip(z_lines, rods2)])
    z_top = _wq(zc, wc, 0.01)
    depth = (zc - z_top) * c
    D_vis = (D_fit - z_top) * c

    # Evaluation 2: link rods, contour lengths and 2D/3D persistence.
    def fib():
        sd = np.full(len(rods2), C.RECON_FULL_SYS_SD_NM)
        fibs, n_cand, n_links = FB.link(rods2, z_lines, sd)
        geo = [FB.fibril_geometry(f, rods2, z_lines, C.RECON_PIXEL_NM) for f in fibs]
        lengths = np.array([np.sum(np.linalg.norm(np.diff(np.column_stack([xy, z * (c if np.isfinite(c) else 1)]), axis=0), axis=1))
                            for xy, z in geo])
        curves3 = [FB.resample_3d(xy, z * (c if np.isfinite(c) else 1), 1.0) for xy, z in geo]
        curves2 = [FB.resample_3d(xy, z * 0, 1.0) for xy, z in geo]
        sel = lambda cs: [q for q in cs if q is not None and len(q) >= 30]
        return {"fibrils": fibs, "n_links": n_links, "lengths": lengths,
                "lp3d": FB.persistence(sel(curves3), dims=3) if len(sel(curves3)) >= 5 else None,
                "lp2d": FB.persistence(sel(curves2), dims=2) if len(sel(curves2)) >= 5 else None}
    fb = cached("fibrils", fib)

    # outputs of this image
    _figures(out_dir, image, rods2, z_lines, z_top, c, D_vis, fb, ref["sim"], noise)
    rods_json = [{"id": int(r.roi_index), "length_nm": round(r.length_nm, 2), "polyline_px": np.round(r.vertices_px, 2).tolist(),
                  "mean_depth_nm": round(float((z_rod[k] - z_top) * c), 3), "fwhm_nm": round(float(widths[k]), 2)}
                 for k, r in enumerate(rods2)]
    q = {p: _wq(depth, wc, p) for p in (0.1, 0.5, 0.9)} if np.isfinite(c) else {}
    summary = {"image": Path(path).name, **meta, "renderer": g, "n_rods_found": len(rods), "n_rods": len(rods2),
               "length_um": float(sum(r.length_nm for r in rods2) / 1000), "S": ref["comp"]["S"],
               "chi2_per_bin": ref["comp"]["chi2_per_bin"], "ncc": ref["comp"]["ncc"],
               "fwhm_median_nm": float(np.median(widths)), "thickness_nm": d_data, "n_crossings": int(len(delta)),
               "thickness_assumed_nm": C.RECON_FIBRIL_THICKNESS_NM,
               "scale_c": c, "scale_ci95": sc["user"]["ci95"] if sc["user"] else None,
               "fused_fraction": sc["user"]["f"] if sc["user"] else None, "visible_depth_nm": D_vis,
               "visible_depth_ci95_nm": [(D_fit - z_top) * v for v in sc["user"]["ci95"]] if sc["user"] else None,
               "visible_depth_apparent_width_nm": (D_fit - z_top) * sc["data"]["c"] if sc["data"] else None,
               "visible_depth_wet_nm": (D_fit - z_top) * sc["wet"]["c"] if sc["wet"] else None,
               "depth_q10_q50_q90_nm": [q.get(0.1), q.get(0.5), q.get(0.9)],
               "n_fibrils": len(fb["fibrils"]), "n_links": fb["n_links"],
               "fibril_length_median_nm": float(np.median(fb["lengths"])), "fibril_length_p90_nm": float(np.percentile(fb["lengths"], 90)),
               "Lp3d_nm": fb["lp3d"]["Lp"] if fb["lp3d"] else None, "Lp3d_ci68": fb["lp3d"]["ci68"] if fb["lp3d"] else None,
               "Lp2d_nm": fb["lp2d"]["Lp"] if fb["lp2d"] else None, "Lp2d_ci68": fb["lp2d"]["ci68"] if fb["lp2d"] else None,
               "law_tested": meta["signal"] == "BSE"}
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=1, default=float), encoding="utf-8")
    (out_dir / "rods.json").write_text(json.dumps({"summary": summary, "rods": rods_json}, default=float), encoding="utf-8")
    return summary


# Output consumer for the fitted image; no model selection.
def _figures(out_dir, image, rods2, z_lines, z_top, c, D_vis, fb, sim, noise):
    import matplotlib.pyplot as plt
    from matplotlib.collections import LineCollection
    from .. import plotting as PL
    lo, hi = np.percentile(image, [0.5, 99.5])
    plt.imsave(out_dir / "measured.jpg", image, cmap="gray", vmin=lo, vmax=hi)
    plt.imsave(out_dir / "simulated.jpg", sim, cmap="gray", vmin=lo, vmax=hi)
    res = (image - sim) / np.sqrt(noise.var(sim))
    plt.imsave(out_dir / "residual.jpg", res, cmap="RdBu_r", vmin=-4, vmax=4)
    cc = c if np.isfinite(c) else 1.0
    with PL.style():
        fig, ax = plt.subplots(figsize=(PL.WIDTH["full"], PL.WIDTH["full"] * 2 / 3 + 0.3))
        ax.imshow(image, cmap="gray", vmin=lo, vmax=hi, interpolation="nearest")
        ax.set_xticks([])
        ax.set_yticks([])
        segs, vals = [], []
        for z, r in zip(z_lines, rods2):
            idx = np.linspace(0, len(r.line_px) - 1, len(z)).astype(int)
            p = r.line_px[idx]
            segs += [p[i:i + 2] for i in range(len(p) - 1)]
            vals += list((0.5 * (z[1:] + z[:-1]) - z_top) * cc)
        lc = LineCollection(segs, cmap="viridis_r", linewidths=1.0)
        lc.set_array(np.asarray(vals))
        lc.set_clim(0, D_vis if np.isfinite(D_vis) else None)
        ax.add_collection(lc)
        cb = fig.colorbar(lc, ax=ax, fraction=0.025, pad=0.01)
        cb.set_label("depth below the top fibril layer (nm)", fontsize=7)
        cb.ax.tick_params(labelsize=6)
        PL.scalebar(ax, 100 / C.RECON_PIXEL_NM, "100 nm")
        PL.save(fig, out_dir / "depth_map.png")
