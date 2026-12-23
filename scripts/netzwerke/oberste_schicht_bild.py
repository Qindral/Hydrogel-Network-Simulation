"""
Centre lines of one SEM image in 2D and 3D, and length and persistence length of its top layer (user, 2026-12-15,
docs/task_persistenzlaenge.md: "stelle die Mittellinien in 2D und in 3D ... dieses Bildes ... 20mg_150nm_80kx_004.tif so gut wie möglich
dar und gebe dann eine Auswertung bezüglich der Länge der Fibrillen als auch der Persistenzlänge auf. Für diese Analyse nehme nur die
oberste vollständige Schicht der Rods und nutze nicht die kurzen, unvollständigen Rods"; "für alle Analysen nur auf die langen
obenliegenden Fibrillen großer Länge berücksichtigen").

Image C.TOPLAYER_IMAGE (read-only; SE, 1.80 nm/px). It has no V1 (Torch) reconstruction, so the Gauss Simulation runs here on the
WHOLE image (user rule: automatic centre lines, whole image, GPU), with the steps of scripts/reconstruction/occlusion_batch.py:
  lines   centerlines.extract with the pixel-size dependent settings (pipeline.set_pixel_size) and the detector noise of the image
          (reference.noise_model), rods >= RECON_FULL_MIN_LENGTH_NM; cached in TOPLAYER_OUT/centrelines.pkl;
  fit     occlusion_batch.fit_image (bell OCC_GLOCKE_*, rods joined OCC_JOIN_*, knots, shift, background; on ROD_DEVICE);
  depth   occlusion_batch.depth_lines (brightness along the centre line, Gaussian depth law C.NET_DEPTH_LAW, 2-6 points per line).
  Cached in TOPLAYER_OUT (observed.npy, rendered.npy, rods_z.json, fit.json); delete them to fit again.
Selection (hydrosim.persistenz.select): long (xy length >= LP_MIN_LENGTH_NM) and top-lying (below another fibril at no more than
LP_TOP_MAX_UNDER of its true crossings); complete = both ends >= LP_EDGE_NM inside the image.
Output (TOPLAYER_OUT): 2D figure (all centre lines on the SEM image, selected ones highlighted), 3D figure (closed tubes per fibril,
hydrosim.tube_render; selected ones coloured), length histogram of the complete selected fibrils, direction correlation 2D/3D with the
Lp fits (persistenz.figure), auswertung.json, fibrillen_oberste_schicht.csv, HTML page HTML_Seiten/46_oberste_schicht_80kx_004.html
(interactive 3D view of the lines, three.js).

Run from file: scripts/netzwerke/oberste_schicht_bild.py [--nur-rekonstruktion]
"""
import argparse
import json
import pickle
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "reconstruction"))

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import numpy as np  # noqa: E402

from hydrosim import config as C  # noqa: E402
from hydrosim.recon import netzwerke as NW  # noqa: E402

OUT = Path(C.TOPLAYER_OUT)
NAME = Path(C.TOPLAYER_IMAGE).stem


def log(*a):
    msg = " ".join(str(x) for x in a)
    print(msg, flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "run_log.txt", "a", encoding="utf-8") as fh:
        fh.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {msg}\n")


# ── reconstruction (Gauss Simulation of the whole image) ──
def centre_lines(img, px):
    from hydrosim.recon import centerlines as CL
    from hydrosim.recon import pipeline as PP
    from hydrosim.recon.renderer import Noise
    from hydrosim.reference import noise_model
    f = OUT / "centrelines.pkl"
    if f.exists():
        raw, (a, b) = pickle.load(open(f, "rb"))
    else:
        PP.set_pixel_size(px)
        a, b = noise_model(img)
        raw, _ = CL.extract(img, Noise(a, b, floor=max(0.1 * (a + b * float(np.median(img))), 1.0)), log=log)
        pickle.dump((raw, (a, b)), open(f, "wb"))
    lines = [np.asarray(v, float) for v in raw
             if np.sum(np.hypot(*np.diff(np.asarray(v, float), axis=0).T)) * px >= C.RECON_FULL_MIN_LENGTH_NM]
    return lines, (float(a), float(b))


def save_fit(img, R, out_meta):
    np.save(OUT / "observed.npy", img.astype(np.float32))
    np.save(OUT / "rendered.npy", R["sim"].astype(np.float32))
    (OUT / "rods_z.json").write_text(json.dumps({"meta": out_meta, "xyz_nm": [np.round(q, 2).tolist() for q in R["xyz"]], "rods_2d": [
        {k: np.round(r[k], 2 if k.endswith("_nm") else 4).tolist() for k in ("x_nm", "y_nm", "s", "s_order")} for r in R["rods"]]}), encoding="utf-8")
    (OUT / "fit.json").write_text(json.dumps({**out_meta, "fit_history": R["hist"]}, indent=1, default=float), encoding="utf-8")
    return img.astype(np.float32), R["sim"].astype(np.float32), R["xyz"], out_meta


def reorder(d):
    """Stored centre lines with another depth law: depth, order and brightness again (occlusion_batch.order_fit); the old files go to
    alt_<date>/ first."""
    import shutil
    import torch
    import occlusion_batch as OB
    old = OUT / f"alt_{time.strftime('%Y-%m-%d')}"
    old.mkdir()                                                   # fails if it exists: nothing is overwritten
    for f in OUT.iterdir():
        if f.is_file() and f.name not in ("centrelines.pkl", "run_log.txt"):
            shutil.copy2(f, old / f.name)
    img, m, t0 = np.load(OUT / "observed.npy").astype(float), d["meta"], time.time()
    _, noise = centre_lines(img, m["pixel_nm"])
    R = {"rods": [{k: np.asarray(v, float) for k, v in r.items()} for r in d["rods_2d"]], "i_max": m["i_max"], "chi2_per_pix": m["chi2_per_pix"],
         "hist": json.loads((OUT / "fit.json").read_text(encoding="utf-8"))["fit_history"]}
    law = NW.depth_law(NAME)
    R = OB.order_fit(img, R, m["pixel_nm"], noise, law, C.ROD_DEVICE if torch.cuda.is_available() else "cpu", log)
    return save_fit(img, R, {**m, "depth": "occlusion_batch.order_fit", "depth_law": law, "chi2_per_pix_brightness_order": m["chi2_per_pix"],
                             "chi2_per_pix": R["chi2_per_pix"], "time_s": time.time() - t0})


def reconstruct():
    """Observed image, rendered image, 3D centre lines (nm, image coordinates, z = depth) and metadata; cached."""
    if (OUT / "rods_z.json").exists():
        d = json.loads((OUT / "rods_z.json").read_text(encoding="utf-8"))
        if d["meta"].get("depth_law") != json.loads(json.dumps(NW.depth_law(NAME))):
            return reorder(d)
        return (np.load(OUT / "observed.npy"), np.load(OUT / "rendered.npy"), [np.asarray(q, float) for q in d["xyz_nm"]], d["meta"])
    import torch
    import occlusion_batch as OB
    from hydrosim.recon import pipeline as PP
    OUT.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    img, meta = PP.load_image(C.TOPLAYER_IMAGE)
    img = img.astype(float)
    px = float(meta["pixel_nm"])
    log(f"{NAME}: {img.shape[1]} x {img.shape[0]} px, {px:.4f} nm/px ({meta['pixel_source']}), {meta['signal']} {meta['detector']}")
    lines, noise = centre_lines(img, px)
    log(f"  {len(lines)} automatic centre lines >= {C.RECON_FULL_MIN_LENGTH_NM:g} nm, noise a {noise[0]:.1f}, b {noise[1]:.3f}")
    dev = C.ROD_DEVICE if torch.cuda.is_available() else "cpu"
    law = NW.depth_law(NAME)                                       # D from the crossing fit in C.NET_LADDER_OUT
    R = OB.order_fit(img, OB.fit_image(img, lines, px, noise, dev, log), px, noise, law, dev, log)
    out_meta = {"image": NAME, "file": str(C.TOPLAYER_IMAGE), "pixel_nm": px, "shape_px": list(img.shape), "field": "whole image",
                "n_lines_extracted": len(lines), "n_rods": R["n_rods"], "n_joins": R["n_joins"], "n_knots": R["K"],
                "chi2_per_pix": R["chi2_per_pix"], "i_max": R["i_max"], "bg_pct": R["bg_pct"], "device": dev,
                "signal": meta["signal"], "detector": meta["detector"], "HV": meta["HV"],
                "depth": "occlusion_batch.order_fit", "depth_law": law, "chi2_per_pix_brightness_order": R["chi2_per_pix_brightness_order"], "time_s": time.time() - t0}
    log(f"  fit: {R['n_rods']} rods ({R['n_joins']} joins), chi2/pixel {R['chi2_per_pix']:.2f}, {len(R['xyz'])} 3D lines")
    return save_fit(img, R, out_meta)


# ── figures ──
def _faded(obs):
    lo, hi = np.percentile(obs, [0.5, 99.5])
    return np.clip((obs - lo) / (hi - lo), 0, 1)


def _image_axes(obs, px, width="full", faded=1.0):
    import matplotlib.pyplot as plt
    from hydrosim import plotting as PL
    H, W = obs.shape
    w_in = PL.WIDTH[width]
    fig = plt.figure(figsize=(w_in, w_in * H / W), layout="none")
    ax = fig.add_axes([0, 0, 1, 1])
    im = _faded(obs)
    ax.imshow(1 - faded * (1 - im) if faded < 1 else im, cmap="gray", vmin=0, vmax=1, extent=(0, W * px, H * px, 0),
              interpolation="none")
    ax.set_axis_off()
    return fig, ax


def _scalebar_nm(ax, W_nm, H_nm, L_nm=200.0, color="white"):
    import matplotlib.pyplot as plt
    x1 = W_nm * 0.97
    y = H_nm * 0.96
    h = H_nm * 0.012
    ax.add_patch(plt.Rectangle((x1 - L_nm, y - h), L_nm, h, color=color, lw=0))
    ax.text(x1 - L_nm / 2, y - h - H_nm * 0.012, f"{L_nm:g} nm", color=color, fontsize=8, ha="center", va="bottom")


def _save_image_fig(fig, stem, preview_px=2800):
    """PDF (raster at 600 dpi) and a PNG preview for the HTML page."""
    from hydrosim import plotting as PL
    w_in = fig.get_size_inches()[0]
    fig.savefig(stem.with_suffix(".png"), dpi=preview_px / w_in)
    PL.save(fig, stem.with_suffix(".pdf"))
    return stem.with_suffix(".pdf")


def fig_fit(obs, sim, px, path):
    import matplotlib.pyplot as plt
    from hydrosim import plotting as PL
    H, W = obs.shape
    lo, hi = np.percentile(obs, [0.5, 99.5])
    with PL.style():
        fig, axes = plt.subplots(1, 2, figsize=(PL.WIDTH["full"], PL.WIDTH["full"] / 2 * H / W + 0.05), layout="none")
        fig.subplots_adjust(left=0, right=1, bottom=0, top=1, wspace=0.02)
        for ax, a, lab in zip(axes, (obs, sim), ("SEM image", "Gauss simulation (rendered)")):
            ax.imshow(a, cmap="gray", vmin=lo, vmax=hi, extent=(0, W * px, H * px, 0), interpolation="none")
            ax.set_axis_off()
            PL.panel_label(ax, lab, color="white")
            _scalebar_nm(ax, W * px, H * px, 500.0)
        return _save_image_fig(fig, path)


def fig_2d_all(obs, xyz, px, path):
    import matplotlib.pyplot as plt
    from matplotlib.collections import LineCollection
    from hydrosim import plotting as PL
    H, W = obs.shape
    zmax = float(np.quantile(np.concatenate([q[:, 2] for q in xyz]), C.NET_SLAB_QUANTILE))
    segs, cols = [], []
    for q in xyz:
        segs += list(np.stack([q[:-1, :2], q[1:, :2]], axis=1))
        cols += list(0.5 * (q[:-1, 2] + q[1:, 2]))
    with PL.style():
        fig, ax = _image_axes(obs, px, faded=0.45)
        lc = LineCollection(segs, array=np.asarray(cols), cmap="viridis_r", norm=plt.Normalize(0, zmax), linewidths=0.45)
        ax.add_collection(lc)
        _scalebar_nm(ax, W * px, H * px, 500.0, color="black")
        cax = fig.add_axes([0.03, 0.05, 0.22, 0.018])
        cb = fig.colorbar(lc, cax=cax, orientation="horizontal")
        cb.set_label("Depth z (nm)", fontsize=8)
        cb.ax.tick_params(labelsize=7)
        return _save_image_fig(fig, path)


def fig_2d_top(obs, xyz, rows, px, path):
    from hydrosim import plotting as PL
    H, W = obs.shape
    with PL.style():
        fig, ax = _image_axes(obs, px, faded=0.8)
        for r in rows:
            if not r["selected"]:
                continue
            q = xyz[r["index"]]
            base, dark = PL.CAT_B if r["complete"] else PL.CAT_A
            ax.plot(q[:, 0], q[:, 1], color=dark, lw=1.1, solid_capstyle="round")
            ax.plot(q[:, 0], q[:, 1], color=base, lw=0.6, solid_capstyle="round")
        ax.plot([], [], color=PL.CAT_B[0], lw=1.6, label="top-lying, complete")
        ax.plot([], [], color=PL.CAT_A[0], lw=1.6, label="top-lying, cut by the image border")
        ax.legend(loc="lower left", frameon=True, framealpha=0.85, fontsize=8)
        _scalebar_nm(ax, W * px, H * px, 500.0, color="black")
        return _save_image_fig(fig, path)


def fig_lengths(rows, path):
    import matplotlib.pyplot as plt
    from hydrosim import plotting as PL
    Lc = np.array([r["length_xy_nm"] for r in rows if r["selected"] and r["complete"]])
    Lb = np.array([r["length_xy_nm"] for r in rows if r["selected"] and not r["complete"]])
    bins = np.linspace(C.LP_MIN_LENGTH_NM, max(np.r_[Lc, Lb].max(), C.LP_MIN_LENGTH_NM + 50) * 1.02, 26)
    with PL.style():
        fig, ax = plt.subplots(figsize=(PL.WIDTH["narrow"], PL.WIDTH["narrow"] / PL.RATIO), layout="constrained")
        ax.hist([Lc, Lb], bins=bins, stacked=True, color=[PL.CAT_B[0], PL.CAT_A[0]], edgecolor=[PL.CAT_B[1], PL.CAT_A[1]], lw=0.5,
                label=[f"complete, n = {len(Lc)}", f"cut by the image border, n = {len(Lb)} (lower bound)"])
        if len(Lc):
            ax.axvline(np.median(Lc), color=PL.CAT_B[1], lw=1.5, label=f"median complete {np.median(Lc):.0f} nm")
        ax.set_xlabel("Contour length in the image plane (nm)")
        ax.set_ylabel("Fibrils")
        ax.legend(loc="upper right", frameon=False)
        fig.savefig(path.with_suffix(".svg"))
        return PL.save(fig, path)


# ── 3D rendering: closed tubes (hydrosim.tube_render; user 2026-12-14) ──
RENDER_SMOOTH_NM = 2.0     # display only: centre lines smoothed along the arc (tube_render.smooth_line)
RENDER_STEP_NM = 1.5       # display only: ring spacing of the tube meshes
RENDER_SIDES = 12          # display only
GREY = (0.80, 0.80, 0.78)
SEL = (0xD9 / 255, 0x8C / 255, 0x3D / 255)       # plotting.CAT_B base #D98C3D: long, top-lying, complete
SEL_CUT = (0x3B / 255, 0x8C / 255, 0x8C / 255)   # plotting.CAT_A base #3B8C8C: long, top-lying, cut by the image border


def _rot_x(deg):
    a = np.radians(deg)
    return np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]])


def _rot_z(deg):
    a = np.radians(deg)
    return np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])


def render_tubes(lines, colours, Rm, width_px, ss=2, light=(-0.45, -0.55, -1.0), pad_nm=15.0):
    """Orthographic render of closed tubes (radius OCC_TUBE_RADIUS_NM) seen along +w of Rm (rows = camera axes in world coordinates;
    world: x right, y down, z = depth): Lambert + Blinn-Phong with a shadow map from `light`, ambient, white background.
    Returns the RGB image (uint8) and the output pixel size (nm)."""
    import torch
    from hydrosim import tube_render as TR
    dev = TR.DEV
    sm_lines = [TR.smooth_line(q, RENDER_SMOOTH_NM, RENDER_STEP_NM) for q in lines]
    V, Nn, F, fid = TR.mesh_from_lines(sm_lines, [C.OCC_TUBE_RADIUS_NM] * len(sm_lines), RENDER_SIDES, 4)
    tt = lambda v: torch.tensor(np.asarray(v), dtype=torch.float32, device=dev)  # noqa: E731
    centre = 0.5 * (V.min(0) + V.max(0))
    Vw, Nw = tt(V), tt(Nn)
    Ft = torch.tensor(F, dtype=torch.long, device=dev)
    Vc = (Vw - tt(centre)) @ tt(Rm).T
    Nc = Nw @ tt(Rm).T
    lo, hi = Vc.min(0).values.cpu().numpy() - pad_nm, Vc.max(0).values.cpu().numpy() + pad_nm
    nx = int(width_px * ss)
    g = (hi[0] - lo[0]) / nx
    ny = int(np.ceil((hi[1] - lo[1]) / g / ss)) * ss
    grid = TR.Grid(float(lo[0]), float(lo[1]), float(g), nx, ny)
    depth, owner = TR.rasterize(Vc, Nc, Ft, grid)
    P, n = TR.surface(depth, owner, grid, Vc, Nc, Ft)
    hit = owner >= 0
    Pw = P @ tt(Rm) + tt(centre)
    nw = n @ tt(Rm)
    Ld = np.asarray(light, float)
    Ld /= np.linalg.norm(Ld)                                    # direction towards the light
    sm = TR.ShadowMap(-Ld, Vw, Nw, Ft, tt(centre), max(0.5, 0.6 * g * ss))
    shadow = sm.lit(Pw, bias=0.6, pcf=2)
    view = -(tt([0.0, 0.0, 1.0]) @ tt(Rm))                      # towards the viewer in world coordinates
    l_ = tt(Ld)
    lam = (nw * l_).sum(-1).clamp(min=0)
    h = (l_ + view)
    h = h / h.norm()
    spec = (nw * h).sum(-1).clamp(min=0) ** 40
    col_f = tt(np.asarray(colours, float)[fid])                 # colour per triangle
    base = col_f[owner.clamp(min=0)]
    rgb = base * (0.38 + 0.72 * (lam * shadow)[..., None]) + 0.22 * (spec * shadow)[..., None]
    rgb = torch.where(hit[..., None], rgb.clamp(0, 1), torch.ones_like(rgb))
    rgb = rgb.view(ny // ss, ss, nx // ss, ss, 3).mean((1, 3))
    return (rgb.cpu().numpy() * 255 + 0.5).astype(np.uint8), g * ss


def fig_render(img, g_out, path, bar_nm=200.0, width="full", bar_box=False):
    import matplotlib.pyplot as plt
    from hydrosim import plotting as PL
    h, w = img.shape[:2]
    w_in = PL.WIDTH[width]
    with PL.style():
        fig = plt.figure(figsize=(w_in, w_in * h / w), layout="none")
        ax = fig.add_axes([0, 0, 1, 1])
        ax.imshow(img, interpolation="none")
        ax.set_axis_off()
        n_px = bar_nm / g_out
        x1, y = w * 0.97, h * 0.965
        bh = 0.008 * h
        if bar_box:                                                  # white field behind the bar on a full image
            ax.add_patch(plt.Rectangle((x1 - n_px - 0.012 * w, y - bh - 0.06 * h), n_px + 0.024 * w, bh + 0.075 * h, color="white",
                                       alpha=0.85, lw=0))
        ax.add_patch(plt.Rectangle((x1 - n_px, y - bh), n_px, bh, color="black", lw=0))
        ax.text(x1 - n_px / 2, y - bh - 0.01 * h, f"{bar_nm:g} nm", ha="center", va="bottom", fontsize=8,
                color="black")
        fig.savefig(path.with_suffix(".png"), dpi=max(300, w / w_in))
        fig.savefig(path.with_suffix(".pdf"), dpi=max(600, int(round(w / w_in))))
        plt.close(fig)
    return path.with_suffix(".pdf")


def colours_for(rows):
    """Selected: CAT_B (complete) / CAT_A (cut by the border); the others grey, lighter near the top and darker deeper (median depth of
    the line relative to the slab depth NET_SLAB_QUANTILE of all lines; display only)."""
    zmax = float(np.quantile([r["z_median_nm"] for r in rows], C.NET_SLAB_QUANTILE))
    out = []
    for r in rows:
        if r["selected"]:
            out.append(SEL if r["complete"] else SEL_CUT)
        else:
            f = float(np.clip(r["z_median_nm"] / zmax, 0, 1))
            out.append(tuple(c * (1.0 - 0.45 * f) for c in GREY))
    return out


OBLIQUE_FIELD_NM = (900.0, 600.0)   # display only: centre crop shown in the oblique view (the whole image is a thin sheet)
OBLIQUE_ELEV_DEG = 35.0             # display only: elevation of the oblique camera above the image plane
OBLIQUE_AZIM_DEG = 20.0             # display only


def crop_lines(xyz, rows, x0, x1, y0, y1):
    out, idx = [], []
    for r, q in zip(rows, xyz):
        p = np.asarray(q, float)
        ok = (p[:, 0] >= x0) & (p[:, 0] <= x1) & (p[:, 1] >= y0) & (p[:, 1] <= y1)
        edges = np.flatnonzero(np.diff(np.r_[0, ok.astype(int), 0]))
        for a, b in zip(edges[::2], edges[1::2]):
            if b - a >= 3:
                out.append(p[a:b])
                idx.append(r["index"])
    return out, idx


# ── HTML ──
def _png_b64(p):
    import base64
    return base64.b64encode(Path(p).read_bytes()).decode()


def _svg_inline(p):
    import re
    s = Path(p).read_text(encoding="utf-8")
    s = re.sub(r"<\?xml.*?\?>|<!DOCTYPE.*?>", "", s, flags=re.S)
    return re.sub(r'<svg ([^>]*?)width="[^"]*" height="[^"]*"', r'<svg \1style="width:100%;height:auto"', s, count=1)


def page(res, files, xyz, rows, meta):
    import re
    PAGE = Path(C.OUTPUT_ROOT) / "HTML_Seiten" / "46_oberste_schicht_80kx_004.html"
    px = meta["pixel_nm"]
    W, H = meta["shape_px"][1] * px, meta["shape_px"][0] * px
    lines3d = []
    for r, q in zip(rows, xyz):
        p = np.asarray(q, float)[:: max(1, int(round(3.0 / 0.5)))] if len(q) > 12 else np.asarray(q, float)
        lines3d.append({"p": np.round(np.c_[p[:, 0] - W / 2, -(p[:, 1] - H / 2), -p[:, 2]], 1).ravel().tolist(),
                        "k": 2 if (r["selected"] and r["complete"]) else (1 if r["selected"] else 0)})
    data = json.dumps({"lines": lines3d, "W": W, "H": H, "R": C.OCC_TUBE_RADIUS_NM})
    L, l2, l3 = res["lengths"], res["2d"], res["3d"]
    css = ("body{font-family:'Open Sans',Arial,sans-serif;max-width:1150px;margin:2em auto;color:#222;line-height:1.45}"
           "img{width:100%}.fig{border:1px solid #ddd;padding:6px;margin:10px 0}.fig a{font-size:12px}.note{color:#666;font-size:13px}"
           "table{border-collapse:collapse;font-size:13px}td,th{border:1px solid #ccc;padding:3px 8px;text-align:right}th{background:#f2f2f2}"
           "td:first-child{text-align:left}.grid{display:grid;grid-template-columns:1fr 1fr;gap:14px}"
           "#c{width:100%;height:620px;display:block;background:#fff;border:1px solid #ddd}#msg{color:#a00}")
    fig = lambda key, kind="png": (f'<div class="fig"><img src="data:image/png;base64,{_png_b64(files[key].with_suffix(".png"))}">'  # noqa: E731
                                   f'<a href="{files[key].as_uri()}">PDF</a></div>') if kind == "png" else \
        f'<div class="fig">{_svg_inline(files[key].with_suffix(".svg"))}<a href="{files[key].as_uri()}">PDF</a></div>'
    f2 = lambda v: "–" if v is None or not np.isfinite(v) else f"{v:.0f}"  # noqa: E731
    lp_rows = "\n".join(
        f"<tr><td>Persistenzlänge {d}D, {name} (nm, 68 %)</td><td><b>{f2(v['Lp_nm'])}</b> ({f2(v['Lp_ci68_nm'][0])}–{f2(v['Lp_ci68_nm'][1])})</td></tr>"
        for name, m in (("Richtungskorrelation", "cos"), ("MSED", "msed"), ("MSMD", "msmd")) for d in (2, 3) for v in [res["methods"][f"{m}_{d}d"]])
    html = f"""<!DOCTYPE html><html lang="de"><head><meta charset="utf-8"><title>Oberste Schicht 150nm_80kx_004</title><style>{css}</style></head><body>
<h1>20mg_150nm_80kx_004: Mittellinien in 2D und 3D, oberste Schicht</h1>
<p class="note">Erstellt {time.strftime('%Y-%m-%d %H:%M')} mit <code>scripts/netzwerke/oberste_schicht_bild.py</code>. Auftrag: <code>docs/task_persistenzlaenge.md</code>.
Bild: {meta['signal']} ({meta['detector']}), {px:.2f} nm/px, {W:.0f} × {H:.0f} nm, ganzes Bild.</p>
<h2>1 Ergebnis (nur lange, obenliegende Fibrillen)</h2>
<table><tr><th>Größe</th><th>Wert</th></tr>
<tr><td>Mittellinien gesamt (nach Verbinden)</td><td>{len(rows)}</td></tr>
<tr><td>lang (≥ {C.LP_MIN_LENGTH_NM:g} nm)</td><td>{sum(r['long'] for r in rows)}</td></tr>
<tr><td>lang und obenliegend</td><td>{sum(r['selected'] for r in rows)}</td></tr>
<tr><td>davon vollständig (beide Enden im Bild)</td><td>{L['n']}</td></tr>
<tr><td>Länge vollständige: Median / Mittel ± SD (nm)</td><td>{f2(L['median'])} / {f2(L['mean'])} ± {f2(L['sd'])}</td></tr>
<tr><td>Länge vollständige: 90-%-Quantil / Maximum (nm)</td><td>{f2(L['p90'])} / {f2(L['max'])}</td></tr>
{lp_rows}
<tr><td>2D-Äquilibrierungstest: Kurtosis des Winkelwechsels bei s = {', '.join(f'{k:g}' for k in res['kurtosis_2d'])} nm</td><td>{' / '.join(f'{v:.2f}' for v in res['kurtosis_2d'].values())}</td></tr>
<tr><td>zum Vergleich: alle Mittellinien, Lp 2D / 3D (nm)</td><td>{f2(res['all_lines']['2d']['Lp_nm'])} / {f2(res['all_lines']['3d']['Lp_nm'])}</td></tr>
<tr><td>Fit: χ²/Pixel</td><td>{meta['chi2_per_pix']:.2f}</td></tr>
</table>
<p class="note">Lang = xy-Konturlänge ≥ {C.LP_MIN_LENGTH_NM:g} nm. Obenliegend = an keiner echten Kreuzung unter einer anderen Fibrille
(Tiefe = Median ± {C.LP_CROSS_WINDOW_NM:g} nm um die Kreuzung). Vollständig = beide Enden ≥ {C.LP_EDGE_NM:g} nm vom Bildrand; nur diese gehen in die Länge ein.
L<sub>p</sub> mit λ = a L<sub>p</sub>, a = 2 (2D) bzw. 1 (3D), Fit {C.LP_TANGENT_NM:g}–{C.LP_FIT_MAX_NM:g} nm, alle langen obenliegenden Fibrillen (auch am Rand abgeschnittene), 68-%-Intervall aus {C.LP_N_BOOT} Bootstrap-Ziehungen über Fibrillen.
Richtungskorrelation: ⟨cos θ(s)⟩ = A exp(−s/λ). MSED: ⟨R²(s)⟩ = 2λ[s − λ(1 − e<sup>−s/λ</sup>)] + c.
MSMD: ⟨δ²(s)⟩ = ⟨R²(s/2)⟩ − ⟨R²(s)⟩/4 + c (Abstand des Konturmittelpunkts zur Sekantenmitte; Grenzfall s³/(48 L<sub>p</sub>) in 2D). c ≥ 0 fängt das Rauschen der Mittellinie auf.
Kurtosis ≈ 3: Fibrillen liegen flach (2D-Formel gilt); ≫ 3 bei kleinem s: projizierte 3D-Ketten (Lamour et al. 2014, Easyworm2).
Easyworm-Datei (Format „_ew1.mat“ von Easyworm1): <code>{res['easyworm_file']}</code>.</p>
<h2>2 Persistenzlänge und Länge</h2>
<ol>
<li>2D: ⟨cos θ(s)⟩ fällt bis s = {C.LP_FIT_MAX_NM:g} nm gut exponentiell (A = {l2['A']:.2f}); L<sub>p</sub> 2D ist der belastbare Wert.</li>
<li>3D: Die Kurve fällt bis etwa 50 nm schnell und flacht dann ab. Sie folgt keiner einzelnen Exponentialfunktion (A = {l3['A']:.2f}).
Der schnelle Abfall kommt aus den Wellen der Tiefe z (aus der Helligkeit, 2–6 Stützstellen je Linie), nicht aus der Lage in der Bildebene.
L<sub>p</sub> 3D ist deshalb nur ein Fitwert über 2–{C.LP_FIT_MAX_NM:g} nm.</li>
<li>Drei Verfahren: Richtungskorrelation, MSED und MSMD nutzen dieselben Fibrillen. MSED und MSMD werten Abstände statt Tangenten aus und
reagieren weniger auf die Glättung der Tangente; in Simulationen mit den gemessenen Längen trafen sie L<sub>p</sub> auf etwa ±5 %, die Richtungskorrelation auf ±10–15 %.</li>
<li>Kurtosis {' / '.join(f'{v:.2f}' for v in res['kurtosis_2d'].values())}: nahe 3, also eher flach liegende Fibrillen; projizierte 3D-Ketten mit L<sub>p</sub> ≈ 100 nm hätten bei 10 nm etwa 9.</li>
<li>Länge: Die Verteilung beginnt bei der Auswahlschwelle {C.LP_MIN_LENGTH_NM:g} nm. Median und Mittel gelten nur für Fibrillen ab dieser Länge,
nicht für alle Fibrillen der obersten Schicht. Fast alle ausgewählten Fibrillen liegen ganz im Bild ({L['n']} von {sum(r['selected'] for r in rows)}).</li>
</ol>
<div class="grid">{fig('lp', 'svg')}{fig('laenge', 'svg')}{fig('msed', 'svg')}{fig('msmd', 'svg')}</div>
<h2>3 Mittellinien in 2D</h2>
<p>Lange, obenliegende Fibrillen auf dem SEM-Bild (orange: vollständig, türkis: am Rand abgeschnitten):</p>{fig('top2d')}
<p>Alle Mittellinien, Farbe = Tiefe:</p>{fig('all2d')}
<p>Messung und Gauss-Render:</p>{fig('fit')}
<h2>4 Mittellinien in 3D</h2>
<p>Geschlossene Röhren (r = {C.OCC_TUBE_RADIUS_NM:g} nm), Aufsicht; orange/türkis = lange obenliegende Fibrillen, grau = übrige (heller = weiter oben):</p>{fig('r_top')}
<p>Schrägansicht des mittleren Ausschnitts {OBLIQUE_FIELD_NM[0]:.0f} × {OBLIQUE_FIELD_NM[1]:.0f} nm (Tiefe nicht überhöht):</p>{fig('r_obl')}
<h3>Drehbar</h3>
<p><label><input type="checkbox" id="onlytop"> nur lange, obenliegende Fibrillen</label> ·
Tiefe überhöht <select id="ex"><option>1</option><option selected>2</option><option>4</option></select>× ·
<button id="v0">schräg</button> <button id="v1">oben</button> <button id="v2">seitlich</button> <span id="msg"></span></p>
<canvas id="c"></canvas>
<p class="note">Maus: drehen (links), verschieben (rechts), zoomen (Rad). three.js r128 aus dem Netz.</p>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js"></script>
<script>
const DATA = {data};
const $ = id => document.getElementById(id);
const COL = [0xc9c9c5, 0x3B8C8C, 0xD98C3D];
let renderer, cam, controls, scene;
function build(){{
  if(scene) scene.traverse(o => {{if(o.geometry) o.geometry.dispose(); if(o.material) o.material.dispose();}});
  scene = new THREE.Scene(); scene.background = new THREE.Color(0xffffff);
  scene.add(new THREE.AmbientLight(0xffffff, 0.55));
  const dl = new THREE.DirectionalLight(0xffffff, 0.8); dl.position.set(-0.4, 0.6, 1); scene.add(dl);
  const mats = COL.map(c => new THREE.MeshStandardMaterial({{color: c, roughness: 0.55, metalness: 0}}));
  const e = parseFloat($("ex").value), only = $("onlytop").checked;
  for(const fl of DATA.lines){{
    if(only && fl.k === 0) continue;
    const pts = []; for(let k = 0; k < fl.p.length; k += 3) pts.push(new THREE.Vector3(fl.p[k], fl.p[k + 1], fl.p[k + 2] * e));
    if(pts.length < 2) continue;
    const curve = new THREE.CatmullRomCurve3(pts, false, "centripetal");
    scene.add(new THREE.Mesh(new THREE.TubeGeometry(curve, Math.max(2, pts.length * 2), DATA.R, 8, false), mats[fl.k]));
  }}
}}
function view(k){{
  const W = DATA.W * 1.1 / Math.min(1, cam.aspect / 1.5);
  controls.target.set(0, 0, -40);
  if(k === 0) cam.position.set(-0.2 * W, -0.9 * W, 0.55 * W);
  if(k === 1) cam.position.set(0, -0.001, 1.0 * W);
  if(k === 2) cam.position.set(0, -1.2 * W, -40);
  cam.lookAt(controls.target); controls.update();
}}
function resize(){{const c = renderer.domElement; renderer.setSize(c.clientWidth, c.clientHeight, false); cam.aspect = c.clientWidth / c.clientHeight; cam.updateProjectionMatrix();}}
function draw(){{requestAnimationFrame(draw); renderer.render(scene, cam);}}
if(!window.THREE || !THREE.OrbitControls){{ $("msg").textContent = "3D-Ansicht nicht verfügbar: three.js konnte nicht geladen werden (Internet nötig). Die Bilder oben zeigen dasselbe Netz."; }}
else {{
  renderer = new THREE.WebGLRenderer({{canvas: $("c"), antialias: true}}); renderer.setPixelRatio(devicePixelRatio);
  cam = new THREE.PerspectiveCamera(30, 1.5, 1, 50000); cam.up.set(0, 0, 1);
  controls = new THREE.OrbitControls(cam, renderer.domElement);
  resize(); build(); view(0); draw();
  window.addEventListener("resize", resize);
  $("onlytop").onchange = build; $("ex").onchange = build;
  $("v0").onclick = () => view(0); $("v1").onclick = () => view(1); $("v2").onclick = () => view(2);
}}
</script>
<p class="note">Dateien (PDF, PNG-Vorschau, CSV, JSON) in <code>{OUT}</code>.</p></body></html>"""
    PAGE.write_text(html, encoding="utf-8")
    idx = PAGE.parent / "00_Inhaltsverzeichnis.html"
    s = idx.read_text(encoding="utf-8")
    row = (f'<tr><td>2026-12-15</td><td><a href="{PAGE.name}">Bild 150nm_80kx_004: Mittellinien 2D/3D, oberste Schicht</a></td>'
           f'<td>Gauss Simulation des ganzen Bildes; lange obenliegende Fibrillen: n = {sum(r["selected"] for r in rows)}, vollständig {L["n"]}, '
           f'Länge Median {f2(L["median"])} nm; L<sub>p</sub> 2D {f2(l2["Lp_nm"])} nm, 3D {f2(l3["Lp_nm"])} nm. Drehbare 3D-Ansicht.</td><td>nur lokal</td></tr>')
    pat = re.compile(r'<tr><td>[^<]*</td><td><a href="' + re.escape(PAGE.name) + r'">.*?</tr>', re.S)
    s = pat.sub(lambda m: row, s) if pat.search(s) else s.replace("</tbody></table>", row + "\n</tbody></table>", 1)
    idx.write_text(s, encoding="utf-8")
    return PAGE


# ── analysis ──
def _locked(path):
    """True if the PDF exists and another program (a PDF viewer) holds it open, so it cannot be rewritten."""
    pdf = Path(path).with_suffix(".pdf")
    try:
        with open(pdf, "ab"):
            return False
    except FileNotFoundError:
        return False
    except PermissionError:
        return True


def _make(path, build):
    """Run build() unless the PDF is open elsewhere; then keep the existing figure (same data and seed give the same figure) and say so."""
    if _locked(path):
        log(f"  kept {Path(path).with_suffix('.pdf').name}: file is open in another program")
        return Path(path).with_suffix(".pdf")
    return build()
def analyse(obs, sim, xyz, meta):
    import csv
    from hydrosim import persistenz as PZ
    obs = np.asarray(obs, float)
    px = float(meta["pixel_nm"])
    H, W = obs.shape
    rows = PZ.select(xyz, (0.0, W * px, 0.0, H * px))
    sel = [xyz[r["index"]] for r in rows if r["selected"]]
    allm = PZ.all_methods(sel)
    r2, r3 = allm[("cos", 2)], allm[("cos", 3)]
    kurt = PZ.angle_kurtosis(sel)
    PZ.write_easyworm(Path(C.LP_EASYWORM_OUT) / f"gauss_{NAME}_oberste_schicht_ew1.mat", sel)
    a2, a3 = PZ.persistence(xyz, 2, n_boot=50), PZ.persistence(xyz, 3, n_boot=50)
    Lc = np.array([r["length_xy_nm"] for r in rows if r["selected"] and r["complete"]])
    lengths = {"n": int(len(Lc)), "median": float(np.median(Lc)) if len(Lc) else np.nan, "mean": float(Lc.mean()) if len(Lc) else np.nan,
               "sd": float(Lc.std(ddof=1)) if len(Lc) > 1 else np.nan, "p90": float(np.percentile(Lc, 90)) if len(Lc) else np.nan,
               "max": float(Lc.max()) if len(Lc) else np.nan,
               "length_3d_median": float(np.median([r["length_3d_nm"] for r in rows if r["selected"] and r["complete"]])) if len(Lc) else np.nan}
    files = {}
    note = f"{NAME.replace('20mg_', '')}, Gauss simulation\n{len(sel)} of {len(rows)} fibrils: long, top-lying"
    for m, prefix in (("cos", "lp"), ("msed", "msed"), ("msmd", "msmd")):
        f = PZ.figure if m == "cos" else PZ.figure_model
        files[prefix] = _make(OUT / f"{prefix}_oberste_schicht.pdf", lambda: f(allm[(m, 2)], allm[(m, 3)], OUT / f"{prefix}_oberste_schicht.pdf", note=note))
        with open(OUT / f"{prefix}_oberste_schicht_kurve.csv", "w", newline="", encoding="utf-8-sig") as fh:
            tab = [{"dims": res["dims"], **t} for res in (allm[(m, 2)], allm[(m, 3)]) for t in PZ.table(res)]
            wr = csv.DictWriter(fh, fieldnames=list(tab[0].keys()))
            wr.writeheader()
            wr.writerows(tab)
    files["laenge"] = _make(OUT / "laenge_oberste_schicht.pdf", lambda: fig_lengths(rows, OUT / "laenge_oberste_schicht.pdf"))
    files["fit"] = _make(OUT / "abb_messung_render", lambda: fig_fit(obs, np.asarray(sim, float), px, OUT / "abb_messung_render"))
    files["all2d"] = _make(OUT / "abb_2d_alle_mittellinien", lambda: fig_2d_all(obs, xyz, px, OUT / "abb_2d_alle_mittellinien"))
    files["top2d"] = _make(OUT / "abb_2d_oberste_schicht", lambda: fig_2d_top(obs, xyz, rows, px, OUT / "abb_2d_oberste_schicht"))
    def top_view():
        log("  rendering 3D (top view)")
        img, g = render_tubes(xyz, colours_for(rows), np.eye(3), 2400)
        return fig_render(img, g, OUT / "abb_3d_aufsicht", bar_nm=500.0, bar_box=True)
    files["r_top"] = _make(OUT / "abb_3d_aufsicht", top_view)
    cx, cy = W * px / 2, H * px / 2
    fw, fh = OBLIQUE_FIELD_NM
    cl, ci = crop_lines(xyz, rows, cx - fw / 2, cx + fw / 2, cy - fh / 2, cy + fh / 2)
    cols = colours_for(rows)
    Rm = _rot_x(-(90.0 - OBLIQUE_ELEV_DEG)) @ _rot_z(OBLIQUE_AZIM_DEG)
    def oblique():
        log("  rendering 3D (oblique)")
        img, g = render_tubes(cl, [cols[i] for i in ci], Rm, 2400)
        return fig_render(img, g, OUT / "abb_3d_schraeg", bar_nm=100.0)
    files["r_obl"] = _make(OUT / "abb_3d_schraeg", oblique)
    keys = ["index", "length_xy_nm", "length_3d_nm", "n_crossings", "n_under", "z_median_nm", "end_margin_nm", "long", "top", "complete",
            "selected"]
    with open(OUT / "fibrillen_oberste_schicht.csv", "w", newline="", encoding="utf-8-sig") as fh:
        wr = csv.DictWriter(fh, fieldnames=keys)
        wr.writeheader()
        wr.writerows([{k: r[k] for k in keys} for r in rows if r["long"]])
    res = {"image": NAME, "meta": meta, "settings": {k: getattr(C, k) for k in (
        "LP_MIN_LENGTH_NM", "LP_TOP_MAX_UNDER", "LP_CROSS_WINDOW_NM", "LP_EDGE_NM", "LP_TANGENT_NM", "LP_FIT_MAX_NM", "LP_MIN_PAIRS", "LP_N_BOOT")},
        "n_lines": len(rows), "n_long": int(sum(r["long"] for r in rows)), "n_selected": int(sum(r["selected"] for r in rows)),
        "lengths": lengths, "2d": PZ.summary(r2), "3d": PZ.summary(r3), "all_lines": {"2d": PZ.summary(a2), "3d": PZ.summary(a3)},
        "methods": {f"{m}_{d}d": PZ.summary(v) for (m, d), v in allm.items()}, "kurtosis_2d": kurt,
        "easyworm_file": str(Path(C.LP_EASYWORM_OUT) / f"gauss_{NAME}_oberste_schicht_ew1.mat")}
    (OUT / "auswertung.json").write_text(json.dumps(res, indent=1, default=float), encoding="utf-8")
    p = page(res, files, xyz, rows, meta)
    log(f"  {len(rows)} lines, {res['n_long']} long, {res['n_selected']} long + top, {lengths['n']} complete: length median "
        f"{lengths['median']:.0f} nm, mean {lengths['mean']:.0f} +- {lengths['sd']:.0f} nm; Lp 2D {r2['Lp']:.0f} "
        f"({r2['ci68'][0]:.0f}-{r2['ci68'][1]:.0f}), 3D {r3['Lp']:.0f} ({r3['ci68'][0]:.0f}-{r3['ci68'][1]:.0f}) nm; "
        f"all lines 2D {a2['Lp']:.0f}, 3D {a3['Lp']:.0f} nm; MSED 2D/3D {allm[('msed', 2)]['Lp']:.0f}/{allm[('msed', 3)]['Lp']:.0f}, "
        f"MSMD 2D/3D {allm[('msmd', 2)]['Lp']:.0f}/{allm[('msmd', 3)]['Lp']:.0f} nm; kurtosis "
        + ", ".join(f"{k:g}:{v:.2f}" for k, v in kurt.items()) + f"; page {p}")


def main():
    ap = argparse.ArgumentParser(description="centre lines of TOPLAYER_IMAGE in 2D/3D, length and Lp of its top layer")
    ap.add_argument("--nur-rekonstruktion", action="store_true", help="only the Gauss Simulation of the image (cached)")
    args = ap.parse_args()
    obs, sim, xyz, meta = reconstruct()
    if args.nur_rekonstruktion:
        return 0
    analyse(obs, sim, xyz, meta)
    return 0


if __name__ == "__main__":
    sys.exit(main())
