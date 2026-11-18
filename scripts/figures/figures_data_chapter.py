"""
Figures of the data chapter (user, 2026-11-10, docs/task_data_chapter_expansion.md); consumer, only reads:
  OUTPUT_ROOT/data_chapter/crops.npz|json        (scripts/analysis/data_chapter_crops.py)
  OUTPUT_ROOT/expansion/*                         (scripts/expansion/expansion_network.py, expansion_diffusion.py)
  OUTPUT_ROOT/diameter_comparison/*.json          (scripts/analysis/diameter_comparison.py)
Output OUTPUT_ROOT/data_chapter/figures (crops PNG 600 dpi, plots PDF; sidecar JSON with the numbers shown):
  crop_hand_drawn.png            demonstration crop, hand-drawn fibril (013-2 = crop 2 of iteration 1): measured + user's polyline | simulated | 3D model
  crop_ladder.png                ladder system, the user's "Ladder" crop: measured (X crossings with depth step) | simulated | 3D
                                 model with the rungs (depth step at every crossing)
  ladder_depth_scale.pdf         depth differences at all X crossings of 013 with the fitted mixture (fused / free, rung d_f), profile
                                 likelihood of the visible depth, visible depth of the 7 BSE images
  crop_example.png               the user's "Example" crop: measured (X crossings) | simulated | 3D model
  crop_example_expanded.png      the same crop: 3D original | expanded by lambda_20mg (only the junctions held) | bond strain
  expansion_inventory.pdf        segment slack, junction degree, fibril length (7 images + cube)
  expansion_consistency.pdf      residuals of length, curvature, junction distance vs lambda for every weighting (013 slab, cube)
  expansion_phi.pdf              polymer volume fraction vs lambda (slabs, cube) against 20 mg/mL
  expansion_diffusion.pdf        D/D0 vs particle size and xi / HyPoPy d_EDM vs phi of the expanded cube (if expansion_diffusion ran)
  diameter_comparison.pdf        HyPoPy d_EDM and Amsden xi vs fibril diameter 3 / 7 / 10 / 14 nm
"""

# Workflow: Figures and tables consuming computed caches.
# Run from file: scripts/figures/figures_data_chapter.py (no command-line arguments).
# Model parameters and result/cache locations remain in hydrosim.config.
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from hydrosim import config as C  # noqa: E402
from hydrosim import plotting as PL  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import cm, colors  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
SRC = C.OUTPUT_ROOT / "data_chapter"
EXP = C.OUTPUT_ROOT / "expansion"
OUT = SRC / "figures"
DEPTH_CMAP = "viridis"
ACCENT = "#da00bd"
VARIANT_STYLE = {"balanced": ("#3B6E8C", "-"), "length+curvature held": ("#D98C3D", "-"), "junction distances held": ("#237735", "-"),
                 "only junctions held": ("#da00bd", "-"), "contacts released": ("grey", (0, (4, 3)))}
IMG_W = PL.WIDTH["full"]


def sidecar(name, data):
    (OUT / f"{name}.json").write_text(json.dumps(data, indent=1, default=float), encoding="utf-8")


# ── 3D rendering (pyvista, off screen) ──

def render3d(tubes, clim, radius, spheres=(), box=None, size=1400, elev=40.0, azim=20.0, colors_=None, cmap=DEPTH_CMAP, zoom=1.0,
             rungs=(), opacity=1.0):
    """Tubes (list of (n, 3) points in plot coordinates x right, y up, z up = towards the viewer of the SEM) coloured by their
    scalar (list of (n,) arrays, e.g. depth), optional spheres (points, radius, colour), box outline and vertical rungs."""
    import pyvista as pv
    pl = pv.Plotter(off_screen=True, window_size=(size, size))
    pl.set_background("white")
    for k, (P, sc) in enumerate(tubes):
        if len(P) < 2:
            continue
        P, sc = smooth_line(P, sc)
        line = pv.lines_from_points(P)
        if sc is None:                                 # context rod: light grey
            pl.add_mesh(line.tube(radius=radius, n_sides=20), color="#d0d0d0", smooth_shading=True)
        elif colors_ is not None:
            pl.add_mesh(line.tube(radius=radius, n_sides=20), color=colors_[k], smooth_shading=True)
        else:
            line["s"] = sc
            pl.add_mesh(line.tube(radius=radius, n_sides=20), scalars="s", cmap=cmap, clim=clim, smooth_shading=True,
                        show_scalar_bar=False, opacity=opacity)
    for pts, r, col in spheres:
        for p in np.atleast_2d(pts):
            pl.add_mesh(pv.Sphere(radius=r, center=p), color=col, smooth_shading=True)
    for a, b, col in rungs:
        pl.add_mesh(pv.Line(a, b).tube(radius=0.45 * radius), color=col)
        for q in (a, b):
            pl.add_mesh(pv.Sphere(radius=0.6 * radius, center=q), color=col)
    if box is not None:
        pl.add_mesh(pv.Box(bounds=box).outline(), color="#999999", line_width=1.5)
    pl.enable_parallel_projection()
    b = np.asarray(box if box is not None else pl.bounds, float)
    cen = 0.5 * (b[0::2] + b[1::2])
    dist = 3.0 * float(np.linalg.norm(b[1::2] - b[0::2]))
    el, az = np.radians(elev), np.radians(azim)
    d = np.array([np.sin(az) * np.cos(el), -np.cos(az) * np.cos(el), np.sin(el)])     # from the front (image bottom) and above
    # fit the projected box (not its bounding sphere) into the square window: a flat slab fills the panel (user, 2026-11-11:
    # "weiter eingezoomt")
    up = np.array([0.0, 0.0, 1.0]) - d[2] * d
    up /= np.linalg.norm(up)
    right = np.cross(-d, up)
    corners = np.array([[x, y, z] for x in b[0:2] for y in b[2:4] for z in b[4:6]])
    pu, pr = corners @ up, corners @ right
    cen = cen + (0.5 * (pu.max() + pu.min()) - cen @ up) * up + (0.5 * (pr.max() + pr.min()) - cen @ right) * right
    pl.camera.position = tuple(cen + dist * d)
    pl.camera.focal_point = tuple(cen)
    pl.camera.up = tuple(up)
    pl.reset_camera_clipping_range()
    pl.camera.parallel_scale = 0.5 * max(pu.max() - pu.min(), pr.max() - pr.min()) * 1.03 / zoom
    img = pl.screenshot(return_img=True)
    pl.close()
    return img


def smooth_line(P, sc, step=1.0, width=3):
    """Display only: resample a centre line at `step` nm and average over `width` points (removes the twisting stripes that the tube
    filter draws on densely sampled, slightly noisy lines); scalars follow by arc length."""
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    if s[-1] < 2 * step:
        return P, sc
    t = np.linspace(0, s[-1], max(int(s[-1] / step), 2) + 1)
    Q = np.column_stack([np.interp(t, s, P[:, k]) for k in range(3)])
    if len(Q) > width + 2:
        ker = np.ones(width) / width
        inner = np.column_stack([np.convolve(Q[:, k], ker, mode="valid") for k in range(3)])
        h = width // 2
        Q = np.vstack([Q[:h], inner, Q[-h:]])         # ends kept, len(inner) = len(Q) - 2 h
    return Q, (None if sc is None else np.interp(np.linspace(0, s[-1], len(Q)), s, sc))


def to_plot(P_nm):
    """Image frame (x right, y down, depth into the sample) -> plot frame (x right, y up, z up)."""
    return np.column_stack([P_nm[:, 0], -P_nm[:, 1], -P_nm[:, 2]])


def clip_runs(P, lo, hi, margin=0.0):
    """Runs of consecutive points of a polyline inside the xy window [lo, hi] (+ margin)."""
    ins = np.all((P[:, :2] >= np.asarray(lo) - margin) & (P[:, :2] <= np.asarray(hi) + margin), axis=1)
    runs, cur = [], []
    for k, i in enumerate(ins):
        if i:
            cur.append(k)
        elif cur:
            runs.append(np.array(cur))
            cur = []
    if cur:
        runs.append(np.array(cur))
    return [P[r] for r in runs if len(r) >= 2]


# ── SEM panels ──

def sem_panel(ax, img, lo, hi, px_nm, bar_nm, label):
    ax.imshow(img, cmap="gray", vmin=lo, vmax=hi, interpolation="nearest")
    ax.set_xlim(-0.5, img.shape[1] - 0.5)
    ax.set_ylim(img.shape[0] - 0.5, -0.5)
    ax.set_autoscale_on(False)
    ax.set_xticks([])
    ax.set_yticks([])
    PL.scalebar(ax, bar_nm / px_nm, f"{bar_nm:g} nm")
    PL.panel_label(ax, label, color="white")


def img_panel(ax, img, label):
    ax.imshow(img, interpolation="lanczos")
    ax.set_axis_off()
    PL.panel_label(ax, label)


def depth_colorbar(fig, ax, clim, text="Depth below top layer (nm)"):
    return colorbar_below(fig, ax, cm.ScalarMappable(norm=colors.Normalize(*clim), cmap=DEPTH_CMAP), text)


def three_panels():
    """Three square panels side by side (full width) and a strip below them for colour bars (explicit axes, no layout engine)."""
    gap, side = 0.06, (IMG_W - 2 * 0.02 - 2 * 0.06) / 3
    H = side + 0.62
    fig = plt.figure(figsize=(IMG_W, H))
    fig.set_layout_engine("none")
    axs = [fig.add_axes([(0.02 + k * (side + gap)) / IMG_W, 0.6 / H, side / IMG_W, side / H]) for k in range(3)]
    return fig, axs


def colorbar_below(fig, ax, sm, label):
    """Horizontal colour bar under a panel of three_panels."""
    x0, y0, w, h = ax.get_position().bounds
    cax = fig.add_axes([x0 + 0.1 * w, 0.30 / fig.get_figheight(), 0.8 * w, 0.07 / fig.get_figheight()])
    cb = fig.colorbar(sm, cax=cax, orientation="horizontal")
    cb.set_label(label, fontsize=8, labelpad=1)
    cb.ax.tick_params(labelsize=7, pad=1)
    return cb


# ── 1 hand-drawn fibril ──

def fig_hand(A, M):
    m = M["hand"]
    px = m["pixel_nm"]
    c013 = M["ladder"]["20mg_50nm_500kx_013"]["c"]           # depth scale of image 013 (the batch image of M is DATA_CHAPTER_IMAGE)
    meas, sim = A["hand_measured"], A["hand_simulated"]
    lo, hi = np.percentile(meas, [0.5, 99.5])
    L, zf = A["hand_rod0_line_px"], A["hand_rod0_z_fit"]
    V = A["hand_rod0_vertices_px"]
    depth = (zf - zf.min()) * c013
    P = np.column_stack([L * px, depth])
    clim = (0.0, max(float(depth.max()), 1.0))
    h, w = meas.shape
    box = (0, w * px, -h * px, 0, -clim[1] - 6, 6)
    img3 = render3d([(to_plot(P), depth)], clim, 0.5 * C.RECON_FIBRIL_THICKNESS_NM, box=box)
    with PL.style():
        fig, axs = three_panels()
        sem_panel(axs[0], meas, lo, hi, px, 10, "A")
        axs[0].plot(V[:, 0], V[:, 1], "-", color=ACCENT, lw=1.0)
        axs[0].plot(V[:, 0], V[:, 1], "o", color=ACCENT, ms=2.5)
        sem_panel(axs[1], sim, lo, hi, px, 10, "B")
        img_panel(axs[2], img3, "C")
        depth_colorbar(fig, axs[2], clim, "Relative depth (nm)")
        for ax in axs[:2]:
            ax.set_anchor("N")
        PL.save(fig, OUT / "crop_hand_drawn.png")
    sidecar("crop_hand_drawn", {"crop": 2, "image": "20mg_50nm_500kx_013", "pixel_nm": px, "size_px": [w, h], "size_nm": [w * px, h * px],
                                "rod": m["names"], "renderer_iteration1": m["renderer"], "contrast_percentiles": [0.5, 99.5],
                                "depth": "z of the iteration-1 fit (internal frame D = 33 nm) relative to its top point x scale c of 013 "
                                         f"({c013:.3f}, crossings, d_f 9 nm)", "depth_range_nm": float(depth.max())})


# ── 2 / 3 crops of the whole-image reconstruction ──

def rods_in_window(A, M, lo_nm, hi_nm, margin_nm):
    out = []
    for k in range(M["batch"]["n_rods"]):
        P = A[f"rod{k}"].astype(float)
        for run in clip_runs(P, lo_nm, hi_nm, margin_nm):
            out.append((k, run))
    return out


def crop_figure(A, M, x0, y0, side_px, name, label_extra=None, crossings=None, rungs=False, local_depth=False, focus=None, label_dz=False):
    """focus: rod indices drawn in colour (the others light grey) and setting the depth range of the 3D box."""
    b = M["batch"]
    px = b["pixel_nm"]
    D = b["visible_depth_nm"]
    sl = (slice(int(round(y0)), int(round(y0 + side_px))), slice(int(round(x0)), int(round(x0 + side_px))))
    meas, sim = A["image"][sl], A["sim"][sl]
    lo, hi = np.percentile(meas, [0.5, 99.5])
    lo_nm, hi_nm = (x0 * px, y0 * px), ((x0 + side_px) * px, (y0 + side_px) * px)
    runs = rods_in_window(A, M, lo_nm, hi_nm, 0.0)
    clim = (0.0, D)
    ztop, zbot = 0.0, D
    if local_depth:                                   # depth range of the (focus) rods in the crop (+ one radius)
        zz = np.concatenate([P[:, 2] for k, P in runs if focus is None or k in focus])
        ztop, zbot = float(zz.min()) - 0.5 * C.RECON_FIBRIL_THICKNESS_NM, float(zz.max()) + 0.5 * C.RECON_FIBRIL_THICKNESS_NM
        clim = (5 * np.floor(zz.min() / 5), 5 * np.ceil(zz.max() / 5))
    tubes = [(to_plot(P), P[:, 2] if focus is None or k in focus else None) for k, P in runs]
    if focus is not None:                             # context rods only within the depth range of the box
        tubes = [(P, sc) for P, sc in tubes if sc is not None or (-P[:, 2].max() <= zbot + 9 and -P[:, 2].min() >= ztop - 9)]
    box = (lo_nm[0], hi_nm[0], -hi_nm[1], -lo_nm[1], -zbot, -ztop)
    xs_in = [x for x in (crossings or []) if x0 <= x["point_px"][0] < x0 + side_px and y0 <= x["point_px"][1] < y0 + side_px]
    if focus is not None:
        xs_in = [x for x in xs_in if sorted(int(k) for k in x["rods"]) == sorted(focus)]
    # depth of both rods at each crossing (nearest vertex of each rod) for the rungs
    rung_list = []
    for x in xs_in:
        q = np.array([x["point_px"][0] * px, x["point_px"][1] * px])
        zz = []
        for k in x["rods"]:
            P = A[f"rod{int(k)}"].astype(float)
            j = int(np.argmin(np.hypot(*(P[:, :2] - q).T)))
            zz.append(P[j, 2])
        if rungs:
            rung_list.append((to_plot(np.array([[q[0], q[1], zz[0]]]))[0], to_plot(np.array([[q[0], q[1], zz[1]]]))[0], ACCENT))
        x["depths_nm"] = zz
    img3 = render3d(tubes, clim, 0.5 * C.RECON_FIBRIL_THICKNESS_NM, box=box, rungs=rung_list, opacity=0.45 if label_dz else 1.0,
                    elev=15.0 if label_dz else 40.0)
    bar = 10 if side_px * px < 80 else 50
    with PL.style():
        fig, axs = three_panels()
        sem_panel(axs[0], meas, lo, hi, px, bar, "A")
        for x in xs_in:
            axs[0].plot(x["point_px"][0] - x0, x["point_px"][1] - y0, "o", mfc="none", mec=ACCENT, ms=7 if rungs else 5, mew=1.0)
            if label_dz:
                axs[0].annotate(f"{x['delta_nm']:.0f}", (x["point_px"][0] - x0, x["point_px"][1] - y0), textcoords="offset points",
                                xytext=(5, 4), fontsize=7, color=ACCENT)
        sem_panel(axs[1], sim, lo, hi, px, bar, "B")
        img_panel(axs[2], img3, "C")
        if focus is not None and len(xs_in) == 1:
            dz = xs_in[0]["delta_nm"]
            axs[2].text(0.98, 0.02, f"Δz = {dz:.1f} nm = {dz / C.RECON_FIBRIL_THICKNESS_NM:.1f} $d_f$", transform=axs[2].transAxes,
                        ha="right", va="bottom", fontsize=8, color=ACCENT)
        depth_colorbar(fig, axs[2], clim)
        PL.save(fig, OUT / f"{name}.png")
    info = {"image": b["image"], "pixel_nm": px, "window_px": [x0, y0, side_px], "window_nm": side_px * px, "visible_depth_nm": D,
            "scale_c": b["scale_c"], "crossings": [{"point_px": x["point_px"], "delta_nm": x["delta_nm"], "depths_nm": x.get("depths_nm")}
                                                    for x in xs_in], "n_rod_pieces": len(runs), "contrast_percentiles": [0.5, 99.5]}
    if label_extra:
        info.update(label_extra)
    sidecar(name, info)
    return info


# ── ladder statistics ──

def fig_ladder(M):
    from hydrosim.recon import scale as SC
    lad = M["ladder"]
    d_f = C.RECON_FIBRIL_THICKNESS_NM
    name = C.EXPAND_DETAIL_IMAGE
    L = lad[name]
    s_fit = np.sqrt(2) * L["sys_sd_nm"]
    with PL.style():
        fig, axs = plt.subplots(1, 3, figsize=(IMG_W, IMG_W / 3.0))
        a = axs[0]
        dn = np.asarray(L["delta_fit"]) * L["c"]
        bins = np.arange(0, 42, 1.5)
        a.hist(dn, bins=bins, color=PL.SINGLE[0], alpha=0.6, edgecolor=PL.SINGLE[1], lw=0.5, label=f"{len(dn)} X crossings")
        x = np.linspace(0.01, 41, 400)
        xf = x / L["c"]
        bw = bins[1] - bins[0]
        tot = SC._pdf(xf, L["c"], L["f"], L["g"], d_f, np.full_like(xf, s_fit)) / L["c"] * len(dn) * bw
        fused = L["f"] * 2 * np.exp(-0.5 * (xf / s_fit) ** 2) / (np.sqrt(2 * np.pi) * s_fit) / L["c"] * len(dn) * bw
        a.plot(x, tot, color=PL.SINGLE[1], lw=1.5, label="mixture fit")
        a.plot(x, fused, color=PL.CAT_B[1], lw=1.2, ls=PL.DASH_THEORY, label=f"fused ({100 * L['f']:.0f} %)")
        a.axvline(d_f, color="black", lw=1.0, ls=PL.DASH_THEORY)
        a.text(d_f - 0.6, a.get_ylim()[1] * 0.5, f"$d_f$ = {d_f:g} nm", fontsize=7, rotation=90, ha="right", va="center")
        a.set_xlabel("Depth difference at crossing Δz (nm)")
        a.set_ylabel("Crossings")
        a.legend(fontsize=6.5, frameon=False, loc="upper right")
        PL.panel_label(a, "A", x=-0.25, y=1.05)
        b = axs[1]
        cols = plt.get_cmap("tab10")
        rows = []
        for k, (n, Li) in enumerate(lad.items()):
            pc, pn = np.asarray(Li["profile_c"]), np.asarray(Li["profile_nll"])
            ratio = Li["visible_depth_nm"] / Li["c"]
            b.plot(pc * ratio, pn - pn.min(), color=cols(k), lw=1.0, label=n.replace("20mg_", ""))
            rows.append((n, Li["visible_depth_nm"], Li["visible_depth_ci95_nm"], Li["n"], Li["f"]))
        b.axhline(1.92, color="black", lw=0.8, ls=PL.DASH_THEORY)
        b.set_ylim(0, 6)
        b.set_xlim(0, 300)
        b.set_xlabel("Visible depth $D_{vis}$ (nm)")
        b.set_ylabel("Δ negative log-likelihood")
        b.legend(fontsize=5.5, frameon=False, loc="upper right")
        PL.panel_label(b, "B", x=-0.25, y=1.05)
        c = axs[2]
        for k, (n, D, ci, nn, f) in enumerate(rows):
            c.errorbar(k, D, yerr=[[D - ci[0]], [ci[1] - D]], fmt="o", color=cols(k), ms=4, capsize=2, elinewidth=0.8)
        Ds = np.array([r[1] for r in rows])
        c.axhline(Ds.mean(), color=PL.SINGLE[1], lw=1.2, label=f"mean {Ds.mean():.0f} ± {Ds.std(ddof=1):.0f} nm")
        c.axhline(C.SEM_VISIBLE_DEPTH_NM, color="black", lw=1.0, ls=PL.DASH_THEORY, label=f"joint BSE + SE: {C.SEM_VISIBLE_DEPTH_NM:g} nm")
        c.set_xticks(range(len(rows)))
        c.set_xticklabels([r[0].replace("20mg_", "").replace("_", " ") for r in rows], rotation=60, ha="right", fontsize=6)
        c.set_ylabel("Visible depth $D_{vis}$ (nm)")
        c.legend(fontsize=6, frameon=False, loc="upper left")
        PL.panel_label(c, "C", x=-0.25, y=1.05)
        fig.tight_layout()
        PL.save(fig, OUT / "ladder_depth_scale.pdf")
    sidecar("ladder_depth_scale", {"d_f_nm": d_f, "measurement_sd_fit_frame": s_fit, "images": {
        n: {k: lad[n][k] for k in ("c", "f", "g", "ci95", "visible_depth_nm", "visible_depth_ci95_nm", "n")} for n in lad},
        "mean_visible_depth_nm": float(Ds.mean()), "sd_visible_depth_nm": float(Ds.std(ddof=1))})


# ── expanded crop ──

def fig_expanded_crop(M, info):
    E = json.loads((EXP / "expansion_images.json").read_text(encoding="utf-8"))[C.EXPAND_DETAIL_IMAGE]
    Z = np.load(EXP / f"detail_{C.EXPAND_DETAIL_IMAGE}.npz")
    lam = E["lambda_20mg"]["cube"]
    key = f"X|{C.EXPAND_FIGURE_VARIANT}|{round(lam, 4):g}"
    if key not in Z.files:
        key = min((k for k in Z.files if k.startswith(f"X|{C.EXPAND_FIGURE_VARIANT}|")), key=lambda k: abs(float(k.split("|")[2]) - lam))
    lam = float(key.split("|")[2])
    X0, X1, st, J = Z["X0"], Z[key].astype(float), Z["starts"], Z["junctions"]
    px = M["batch"]["pixel_nm"]
    x0, y0, side = info["window_px"][:3]
    lo, hi = np.array([x0, y0]) * px, np.array([x0 + side, y0 + side]) * px
    inside = np.all((X0[:, :2] >= lo) & (X0[:, :2] <= hi), axis=1)
    D = M["batch"]["visible_depth_nm"]
    tubes0, tubes1, strain = [], [], []
    for a, b in zip(st[:-1], st[1:]):
        idx = np.arange(a, b)
        sel = inside[idx]
        runs, cur = [], []
        for k, s in zip(idx, sel):
            if s:
                cur.append(k)
            elif cur:
                runs.append(cur)
                cur = []
        if cur:
            runs.append(cur)
        for r in runs:
            if len(r) < 2:
                continue
            r = np.array(r)
            tubes0.append((to_plot(X0[r]), X0[r, 2]))
            tubes1.append((to_plot(X1[r]), X0[r, 2]))
            b0 = np.linalg.norm(np.diff(X0[r], axis=0), axis=1)
            b1 = np.linalg.norm(np.diff(X1[r], axis=0), axis=1)
            e = np.concatenate([[0], b1 / b0 - 1])
            e[0] = e[1]
            strain.append(e)
    jin = J[inside[J[:, 0]] & inside[J[:, 1]]]
    sp0 = to_plot(0.5 * (X0[jin[:, 0]] + X0[jin[:, 1]]))
    sp1 = to_plot(0.5 * (X1[jin[:, 0]] + X1[jin[:, 1]]))
    r = 0.5 * C.RECON_FIBRIL_THICKNESS_NM
    clim = (0.0, D)
    # same scale in both views: the original is drawn inside a box of the size of the expanded crop
    all1 = np.vstack([t[0] for t in tubes1])
    all0 = np.vstack([t[0] for t in tubes0])
    mn, mx = all1.min(0), all1.max(0)
    b1 = (mn[0], mx[0], mn[1], mx[1], mn[2], mx[2])
    span1 = mx - mn
    b0 = tuple(np.ravel([[m - 0.5 * s, m + 0.5 * s] for m, s in zip(0.5 * (all0.min(0) + all0.max(0)), span1)]))
    img0 = render3d(tubes0, clim, r, spheres=[(sp0, 1.25 * r, ACCENT)], box=b0)
    img1 = render3d(tubes1, clim, r, spheres=[(sp1, 1.25 * r, ACCENT)], box=b1)
    smax = 1.5                                         # crop median strain ~0.86 at lambda 2: a narrower range saturates
    img2 = render3d([(t[0], np.clip(e, -smax, smax)) for t, e in zip(tubes1, strain)], (-smax, smax), r, box=b1, cmap="RdBu_r")
    with PL.style():
        fig, axs = three_panels()
        img_panel(axs[0], img0, "A")
        img_panel(axs[1], img1, "B")
        img_panel(axs[2], img2, "C")
        depth_colorbar(fig, axs[0], clim, "Original depth (nm)")
        depth_colorbar(fig, axs[1], clim, "Original depth (nm)")
        colorbar_below(fig, axs[2], cm.ScalarMappable(norm=colors.Normalize(-100 * smax, 100 * smax), cmap="RdBu_r"), "Bond strain (%)")
        PL.save(fig, OUT / "crop_example_expanded.png")
    met = next(m for m in E["variants"][C.EXPAND_FIGURE_VARIANT] if abs(m["lambda"] - lam) < 1e-3)
    es = np.concatenate(strain)
    sidecar("crop_example_expanded", {"lambda": lam, "variant": C.EXPAND_FIGURE_VARIANT, "weights": C.EXPAND_WEIGHTS[C.EXPAND_FIGURE_VARIANT],
                                            "junctions_in_crop": int(len(jin)), "crop_bond_strain_median": float(np.median(es)),
                                            "crop_bond_strain_p90": float(np.percentile(es, 90)), "whole_slab_metrics": met,
                                            "note": "A drawn in a box of the size of B (same scale)"})


# ── expansion plots ──

def fig_expansion():
    E = json.loads((EXP / "expansion_images.json").read_text(encoding="utf-8"))
    Cb = json.loads((EXP / "expansion_cube.json").read_text(encoding="utf-8"))
    det = E[C.EXPAND_DETAIL_IMAGE]
    keys = [("length_strain_rms", "Length strain (%)", 100), ("curvature_rel_rms", "Curvature change (%)", 100),
            ("junction_distance_rel_rms", "Junction distance change (%)", 100)]
    with PL.style():
        fig, axs = plt.subplots(2, 3, figsize=(IMG_W, IMG_W / 1.55), sharex=True)
        for row, (src, title) in enumerate(((det, f"Reconstructed slab ({C.EXPAND_DETAIL_IMAGE.replace('20mg_', '')})"), (Cb, "Periodic SEM cube"))):
            for col, (k, lab, f) in enumerate(keys):
                a = axs[row, col]
                for v, rows in src["variants"].items():
                    col_, ls = VARIANT_STYLE[v]
                    lam = [m["lambda"] for m in rows]
                    a.plot(lam, [f * m[k] for m in rows], color=col_, ls=ls, lw=1.2, label=v)
                a.plot([1, 2.1], [0, 110], color="black", lw=0.8, ls=PL.DASH_THEORY) if k == "length_strain_rms" else None
                if row == 1:
                    a.set_xlabel("Expansion factor λ")
                a.set_ylabel(lab)
                a.set_ylim(bottom=0)
                lam20 = src["lambda_20mg"]["cube"] if "lambda_20mg" in src else src["lambdas_phi"][f"{C.EXPAND_PHI_TARGET:.4f}"]
                a.axvline(lam20, color="grey", lw=0.8, ls=":")
                PL.panel_label(a, "ABCDEF"[3 * row + col], x=-0.3, y=1.06)
                if col == 0:
                    a.set_title(title, fontsize=8, loc="left", x=0.1)
        axs[0, 0].legend(fontsize=6, frameon=False, loc="upper left")
        fig.tight_layout()
        PL.save(fig, OUT / "expansion_consistency.pdf")
        # phi vs lambda
        fig, ax = plt.subplots(figsize=(PL.WIDTH["half"], PL.WIDTH["half"] / PL.RATIO))
        cols = plt.get_cmap("tab10")
        for k, (n, e) in enumerate(E.items()):
            rows = e["variants"]["balanced"]
            ax.plot([m["lambda"] for m in rows], [100 * m["phi"] for m in rows], color="0.6", lw=0.8,
                    label=f"{len(E)} reconstructed slabs, balanced" if k == 0 else None)
        for v, ls in zip(C.EXPAND_CUBE_VARIANTS, ("-", (0, (4, 3)))):
            rows = Cb["variants"][v]
            pm = [(m["lambda"], m["phi_mc"]) for m in rows if m.get("phi_mc") is not None]
            ax.plot([m["lambda"] for m in rows], [100 * m["phi"] * Cb["phi_mc0"] / rows[0]["phi"] for m in rows], color="black", lw=1.5,
                    ls=ls, label=f"SEM cube, {v}")
            if pm:
                ax.plot(*zip(*[(l_, 100 * p) for l_, p in pm]), "s", color="black", ms=4, mfc="black" if ls == "-" else "white")
        ax.axhline(100 * C.EXPAND_PHI_TARGET, color=ACCENT, lw=1.2, ls=PL.DASH_THEORY, label="20 mg/mL (1.48 %)")
        ax.set_yscale("log")
        ax.set_xlabel("Expansion factor λ")
        ax.set_ylabel("Polymer volume fraction φ (%)")
        ax.legend(fontsize=6, frameon=False, loc="lower left")
        PL.add_log_minor_ticks(ax, "y")
        fig.tight_layout()
        PL.save(fig, OUT / "expansion_phi.pdf")
        # inventory
        fig, axs = plt.subplots(1, 3, figsize=(IMG_W, IMG_W / 3.0))
        bins = np.linspace(1.0, 1.5, 41)
        for k, (n, e) in enumerate(E.items()):
            inv = e["inventory"]
            sl = np.asarray(inv["segment_contour_nm"]) / np.maximum(np.asarray(inv["segment_end_to_end_nm"]), 1e-9)
            axs[0].hist(np.clip(sl, 1, 1.5), bins=bins, histtype="step", density=True, color=cols(k), lw=0.9)
            dh = np.asarray(inv["node_degree_hist"], float)
            axs[1].plot(np.arange(len(dh)), dh / dh.sum(), "o-", color=cols(k), ms=2.5, lw=0.8, label=n.replace("20mg_", ""))
            fl = np.asarray(inv["fibril_length_nm"])
            axs[2].hist(fl, bins=np.logspace(0.7, 3, 40), histtype="step", density=True, color=cols(k), lw=0.9)
        inv = Cb["inventory"]
        sl = np.asarray(inv["segment_contour_nm"]) / np.maximum(np.asarray(inv["segment_end_to_end_nm"]), 1e-9)
        axs[0].hist(np.clip(sl, 1, 1.5), bins=bins, histtype="step", density=True, color="black", lw=1.4)
        dh = np.asarray(inv["node_degree_hist"], float)
        axs[1].plot(np.arange(len(dh)), dh / dh.sum(), "s-", color="black", ms=3, lw=1.2, label="SEM cube")
        axs[0].set_yscale("log")
        axs[0].set_xlabel("Segment slack, contour / end-to-end")
        axs[0].set_ylabel("Density")
        axs[1].set_xlabel("Junction degree (arms)")
        axs[1].set_ylabel("Fraction")
        axs[1].set_xlim(0.5, 10.5)
        axs[1].legend(fontsize=5.5, frameon=False, loc="upper right")
        axs[2].set_xscale("log")
        axs[2].set_xlabel("Fibril length (nm)")
        axs[2].set_ylabel("Density")
        for a, l_ in zip(axs, "ABC"):
            PL.panel_label(a, l_, x=-0.28, y=1.05)
        fig.tight_layout()
        PL.save(fig, OUT / "expansion_inventory.pdf")
    tab = {n: {"lambda_20mg": e["lambda_20mg"], "phi_slab": e["inventory"]["phi"], "phi_core": e["phi_core_recon"],
               "junctions_per_um": e["inventory"]["junctions_per_um"], "slack_median": e["inventory"]["segment_slack_median"],
               "slack_contour_weighted": e["inventory"]["segment_slack_contour_weighted"],
               "maxwell_rigid_fibrils": e["inventory"]["maxwell_rigid_fibrils"], "node_degree_mean": e["inventory"]["node_degree_mean"],
               "at_lambda_20mg": {v: next((m for m in rows if abs(m["lambda"] - e["lambda_20mg"]["cube"]) < 1e-3), None)
                                  for v, rows in e["variants"].items()}} for n, e in E.items()}
    lc = Cb["lambdas_phi"][f"{C.EXPAND_PHI_TARGET:.4f}"]
    tab["cube"] = {"phi_mc0": Cb["phi_mc0"], "lambdas_phi": Cb["lambdas_phi"], "inventory": {k: v for k, v in Cb["inventory"].items()
                                                                                          if not isinstance(v, list)},
                   "at_lambda_20mg": {v: next((m for m in rows if abs(m["lambda"] - lc) < 1e-3), None) for v, rows in Cb["variants"].items()}}
    sidecar("expansion_summary", tab)


# ── diffusion through the expanded cube ──

def fig_expansion_diffusion():
    p = EXP / "diffusion" / "expansion_diffusion.json"
    if not p.exists():
        print("expansion_diffusion.json missing: run expansion_diffusion.py first", flush=True)
        return
    R = json.loads(p.read_text(encoding="utf-8"))
    rows = R["rows"]
    meas = R["measured"]
    styles = {v: (mk, ls) for v, mk, ls in zip(R["variants"], ("o", "s"), ("-", (0, (4, 3))))}
    phis = sorted({round(r["phi"], 4) for r in rows}, reverse=True)
    cmap = plt.get_cmap("viridis")
    col_of = lambda phi: cmap(np.interp(np.log(phi), np.log([min(phis), max(phis)]), [0.9, 0.0])) if len(phis) > 1 else cmap(0.4)
    with PL.style():
        fig, axs = plt.subplots(1, 3, figsize=(IMG_W, IMG_W / 3.0))
        a = axs[0]
        for r in rows:
            mk, ls = styles.get(r["variant"], ("^", ":"))
            col = col_of(r["phi"])
            lt = [(q["diameter_nm"], q["long_time"]) for q in r["particles"] if q.get("long_time")]
            pts = [(q["diameter_nm"], q["K_ratio"], q.get("K_ratio_se") or 0) for q in r["particles"]
                   if q.get("K_ratio") is not None and q.get("spanning_share", 1.0) >= 0.5]   # trapped (no spanning space): SPT K is noise
            if lt:
                a.plot(*zip(*lt), color=col, ls=ls, lw=1.0)
            if pts:
                d, y, e = zip(*pts)
                a.errorbar(d, y, yerr=e, fmt=mk, color=col, ms=3.5, capsize=2, elinewidth=0.8, mfc=col if mk == "o" else "white")
        a.errorbar(meas["sizes_dls_nm"], meas["K_ratio"], yerr=meas["K_ratio_err"], fmt="D", color=ACCENT, ms=4, capsize=2,
                   label="measured SPT")
        a.set_yscale("log")
        a.set_ylim(1e-3, 1.2)
        a.set_xlabel("Particle diameter (nm)")
        a.set_ylabel("$D_{eff}/D_0$")
        # no legend in A (it would cover the curves): markers as in B, magenta diamonds = measured SPT (caption)
        if len(phis) > 1:                                  # colour = phi (same mapping as col_of)
            cax = a.inset_axes([0.52, 0.9, 0.44, 0.045])
            cm_ = colors.ListedColormap(cmap(np.linspace(0.9, 0.0, 256)))
            cb = fig.colorbar(cm.ScalarMappable(norm=colors.LogNorm(100 * min(phis), 100 * max(phis)), cmap=cm_), cax=cax,
                              orientation="horizontal")
            cb.set_ticks([1.5, 3, 6, 12])
            cb.set_ticklabels(["1.5", "3", "6", "12"])
            cb.ax.minorticks_off()
            cb.ax.tick_params(labelsize=5.5, pad=1, length=2)
            cb.set_label("φ (%)", fontsize=6, labelpad=1)
        PL.add_log_minor_ticks(a, "y")
        b = axs[1]
        for v in R["variants"]:
            mk, ls = styles[v]
            rr = sorted([r for r in rows if r["variant"] == v or r["lambda"] < 1.001], key=lambda r: r["phi"])
            pts = [(100 * r["phi"], r["xi_spt_rf_d"]["xi_nm"], r["xi_spt_rf_d"]["xi_err_nm"]) for r in rr if r.get("xi_spt_rf_d")]
            if pts:
                x, y, e = zip(*pts)
                b.errorbar(x, y, yerr=e, fmt=mk, ls=ls, color=PL.SINGLE[1], ms=4, capsize=2, lw=1.0, elinewidth=0.8,
                           mfc=PL.SINGLE[1] if mk == "o" else "white", label=v)
        pz = EXP / "z" / "diffusion" / "expansion_z_diffusion.json"
        Rz = json.loads(pz.read_text(encoding="utf-8"))["rows"] if pz.exists() else []
        Rz = sorted([r for r in rows if r["lambda"] < 1.001] + Rz, key=lambda r: r["phi"]) if Rz else []
        ZCOL = PL.CAT_B[1]
        pts = [(100 * r["phi"], r["xi_spt_rf_d"]["xi_nm"], r["xi_spt_rf_d"]["xi_err_nm"]) for r in Rz if r.get("xi_spt_rf_d")]
        if pts:
            x, y, e = zip(*pts)
            b.errorbar(x, y, yerr=e, fmt="^", ls="-", color=ZCOL, ms=4, capsize=2, lw=1.0, elinewidth=0.8, label="z only")
        b.axhline(meas["xi_nm"], color=ACCENT, lw=1.2, ls=PL.DASH_THEORY, label=f"measured ξ {meas['xi_nm']:.1f} nm")
        b.axvline(100 * C.EXPAND_PHI_TARGET, color="grey", lw=0.8, ls=":")
        b.set_xlim(left=0)
        b.set_xlabel("Volume fraction φ (%)")
        b.set_ylabel("Amsden ξ (nm)")
        b.legend(fontsize=5.5, frameon=False)
        c = axs[2]
        for v in R["variants"]:
            mk, ls = styles[v]
            rr = sorted([r for r in rows if r["variant"] == v or r["lambda"] < 1.001], key=lambda r: r["phi"])
            e = np.array([r["hypopy_edm_nm"] for r in rr])
            c.errorbar([100 * r["phi"] for r in rr], e[:, 0], yerr=e[:, 1], fmt=mk, ls=ls, color=PL.SINGLE[1], ms=4, capsize=2, lw=1.0,
                       elinewidth=0.8, mfc=PL.SINGLE[1] if mk == "o" else "white", label=v)
        if Rz:
            e = np.array([r["hypopy_edm_nm"] for r in Rz])
            c.errorbar([100 * r["phi"] for r in Rz], e[:, 0], yerr=e[:, 1], fmt="^", ls="-", color=ZCOL, ms=4, capsize=2, lw=1.0,
                       elinewidth=0.8, label="z only")
        c.axvline(100 * C.EXPAND_PHI_TARGET, color="grey", lw=0.8, ls=":")
        c.set_xlim(left=0)
        c.set_ylim(bottom=0)
        c.set_xlabel("Volume fraction φ (%)")
        c.set_ylabel("HyPoPy $d_{EDM}$ (nm)")
        c.legend(fontsize=5.5, frameon=False)
        for a_, l_ in zip(axs, "ABC"):
            PL.panel_label(a_, l_, x=-0.28, y=1.05)
        fig.tight_layout()
        PL.save(fig, OUT / "expansion_diffusion.pdf")
    sidecar("expansion_diffusion", R)


# ── diameter comparison ──

def fig_diameter():
    p = C.OUTPUT_ROOT / "diameter_comparison" / "diameter_comparison.json"
    if not p.exists():
        print("diameter_comparison.json missing", flush=True)
        return
    R = json.loads(p.read_text(encoding="utf-8"))
    rows = R["rows"]
    d = np.array([r["d_nm"] for r in rows])
    with PL.style():
        fig, axs = plt.subplots(1, 2, figsize=(PL.WIDTH["full"], PL.WIDTH["full"] / 2.6))
        e = np.array([r["hypopy_edm_nm"] for r in rows])
        a = axs[0]
        a.errorbar(d, e[:, 0], yerr=e[:, 1], fmt="o-", color=PL.SINGLE[1], ms=4.5, capsize=2, lw=1.2, elinewidth=0.8)
        for x, y in zip(d, e[:, 0]):
            a.annotate(f"{y:.0f}", (x, y), textcoords="offset points", xytext=(5, -10), fontsize=7)
        a.set_xlabel("Fibril diameter d (nm)")
        a.set_ylabel("HyPoPy pore diameter $d_{EDM}$ (nm)")
        a.set_xticks(d)
        a.set_ylim(bottom=0)
        b = axs[1]
        for key, mk, lab, col in (("xi_spt_rf_d", "o", "SPT-like tracks", PL.SINGLE[1]), ("xi_long_time_rf_d", "^", "long-time BD", PL.CAT_B[1])):
            v = [(r["d_nm"], r[key]["xi_nm"], r[key]["xi_err_nm"]) for r in rows if r.get(key)]
            if v:
                x, y, er = zip(*v)
                b.errorbar(x, y, yerr=er, fmt=mk + "-", color=col, ms=4.5, capsize=2, lw=1.2, elinewidth=0.8, label=lab)
        m = R["measured"]
        b.axhline(m["xi_nm"], color=ACCENT, lw=1.2, ls=PL.DASH_THEORY, label=f"measured ({m['xi_nm']:.1f} nm, $r_f$ {m['r_f_nm']:g} nm)")
        b.set_xlabel("Fibril diameter d (nm)")
        b.set_ylabel("Amsden ξ (nm), $r_f$ = d/2")
        b.set_xticks(d)
        b.set_ylim(bottom=0)
        b.legend(fontsize=6.5, frameon=False)
        for a_, l_ in zip(axs, "AB"):
            PL.panel_label(a_, l_, x=-0.15, y=1.05)
        fig.tight_layout()
        PL.save(fig, OUT / "diameter_comparison.pdf")
    sidecar("diameter_comparison", {"phi": R["phi_target"], "pore": "HyPoPy d_EDM (expectation of the EDM, mean +- SD over the cross-sections)",
                                    "rows": [{k: r[k] for k in ("d_nm", "phi", "mesh_nm", "hypopy_edm_nm", "xi_spt_rf_d", "xi_long_time_rf_d",
                                                                 "xi_spt_rf_user", "xi_long_time_rf_user")} for r in rows],
                                    "measured": {k: m[k] for k in ("xi_nm", "xi_err_nm", "r_f_nm")}})


# ── expansion along z only (user, 2026-11-11) ──

def crop_runs(X, st, inside):
    """Index runs of consecutive beads inside the crop, per chain."""
    out = []
    for a, b in zip(st[:-1], st[1:]):
        cur = []
        for k in range(a, b):
            if inside[k]:
                cur.append(k)
            elif cur:
                out.append(np.array(cur))
                cur = []
        if cur:
            out.append(np.array(cur))
    return [r for r in out if len(r) >= 2]


def fig_expanded_crop_z(M, info):
    """Example crop before / after the expansion along z (x, y unchanged, contacts kept): original depth colour, 3D bond strain."""
    p = EXP / "z" / f"detail_{C.EXPAND_DETAIL_IMAGE}.npz"
    if not p.exists():
        print("expansion/z detail missing: run expansion_z.py", flush=True)
        return
    Z = np.load(p)
    X0, X1, st, J, lz = Z["X0"], Z["X"], Z["starts"], Z["junctions"], float(Z["lambda_z"])
    px = M["batch"]["pixel_nm"]
    x0, y0, side = info["window_px"][:3]
    lo, hi = np.array([x0, y0]) * px, np.array([x0 + side, y0 + side]) * px
    inside = np.all((X0[:, :2] >= lo) & (X0[:, :2] <= hi), axis=1)
    runs = crop_runs(X0, st, inside)
    tubes0 = [(to_plot(X0[r]), X0[r, 2]) for r in runs]
    tubes1 = [(to_plot(X1[r]), X0[r, 2]) for r in runs]
    strain = []
    for r in runs:
        e = np.linalg.norm(np.diff(X1[r], axis=0), axis=1) / np.maximum(np.linalg.norm(np.diff(X0[r], axis=0), axis=1), 1e-9) - 1
        strain.append(np.concatenate([[e[0]], e]))
    jin = J[inside[J[:, 0]] & inside[J[:, 1]]]
    sp0 = to_plot(0.5 * (X0[jin[:, 0]] + X0[jin[:, 1]]))
    sp1 = to_plot(0.5 * (X1[jin[:, 0]] + X1[jin[:, 1]]))
    r = 0.5 * C.RECON_FIBRIL_THICKNESS_NM
    D = M["batch"]["visible_depth_nm"]
    clim = (0.0, D)
    all1 = np.vstack([t[0] for t in tubes1])
    all0 = np.vstack([t[0] for t in tubes0])
    b1 = (lo[0], hi[0], -hi[1], -lo[1], all1[:, 2].min(), all1[:, 2].max())
    zc = 0.5 * (all0[:, 2].min() + all0[:, 2].max())
    b0 = (lo[0], hi[0], -hi[1], -lo[1], zc - 0.5 * (b1[5] - b1[4]), zc + 0.5 * (b1[5] - b1[4]))
    img0 = render3d(tubes0, clim, r, spheres=[(sp0, 1.25 * r, ACCENT)], box=b0, elev=20.0)
    img1 = render3d(tubes1, clim, r, spheres=[(sp1, 1.25 * r, ACCENT)], box=b1, elev=20.0)
    smax = 3.0
    img2 = render3d([(t[0], np.clip(e, 0, smax)) for t, e in zip(tubes1, strain)], (0, smax), r, box=b1, cmap="magma_r", elev=20.0)
    with PL.style():
        fig, axs = three_panels()
        img_panel(axs[0], img0, "A")
        img_panel(axs[1], img1, "B")
        img_panel(axs[2], img2, "C")
        depth_colorbar(fig, axs[0], clim, "Original depth (nm)")
        depth_colorbar(fig, axs[1], clim, "Original depth (nm)")
        colorbar_below(fig, axs[2], cm.ScalarMappable(norm=colors.Normalize(0, 100 * smax), cmap="magma_r"), "3D length change (%)")
        PL.save(fig, OUT / "crop_example_expanded_z.png")
    es = np.concatenate(strain)
    cz = [float(np.linalg.norm(X1[b] - X1[a]) - np.linalg.norm(X0[b] - X0[a])) for a, b in jin]
    sidecar("crop_example_expanded_z", {"lambda_z": lz, "model": "x, y kept, contacts kept, bonds follow the affine z map (expand_z)",
                                        "junctions_in_crop": int(len(jin)), "contact_change_max_nm": float(np.max(np.abs(cz))) if cz else 0.0,
                                        "crop_3d_length_change_median": float(np.median(es)), "crop_3d_length_change_p90": float(np.percentile(es, 90)),
                                        "z_extent_nm": [float(np.ptp(all0[:, 2])), float(np.ptp(all1[:, 2]))],
                                        "note": "A drawn in a box of the height of B (same scale)"})


def fig_expansion_z():
    p = EXP / "z" / "expansion_z.json"
    if not p.exists():
        return
    R = json.loads(p.read_text(encoding="utf-8"))
    tgt = 100 * R["phi_target"]
    with PL.style():
        fig, axs = plt.subplots(1, 3, figsize=(IMG_W, IMG_W / 3.0))
        series = [(n.replace("20mg_", ""), e["series"], "0.6", 0.8) for n, e in R["images"].items()]
        series.append(("SEM cube", R["cube"]["series"], "black", 1.5))
        for k, (n, rows, col, lw) in enumerate(series):
            lz = np.array([m["lambda_z"] for m in rows])
            lab = (f"{len(R['images'])} reconstructed slabs" if k == 0 else None) if col != "black" else n
            axs[0].plot(lz, [100 * m["phi"] for m in rows], color=col, lw=lw, label=lab)
            axs[0].plot(lz, 100 * rows[0]["phi0"] / lz, color=col, lw=0.6, ls=":")
            axs[1].plot(lz, [100 * m["contour_change"] for m in rows], color=col, lw=lw)
            axs[2].plot(lz, [m["inclination_mean_deg"] for m in rows], color=col, lw=lw)
        axs[0].axhline(tgt, color=ACCENT, lw=1.2, ls=PL.DASH_THEORY, label=f"20 mg/mL ({tgt:.2f} %)")
        axs[0].set_yscale("log")
        axs[0].set_ylabel("Tube φ (%)")
        axs[0].set_yticks([1.5, 3, 6, 12])
        axs[0].set_yticklabels(["1.5", "3", "6", "12"])
        axs[1].legend(*axs[0].get_legend_handles_labels(), fontsize=5.5, frameon=False, loc="upper left")
        PL.add_log_minor_ticks(axs[0], "y")
        axs[1].set_ylabel("3D contour (+%)")
        axs[2].set_ylabel("Inclination (°)")
        for a_, l_ in zip(axs, "ABC"):
            a_.set_xlabel("Expansion factor $\\lambda_z$")
            PL.panel_label(a_, l_, x=-0.34, y=1.06)
        fig.tight_layout()
        PL.save(fig, OUT / "expansion_z.pdf")
    sidecar("expansion_z_summary", {"phi_target": R["phi_target"],
                                    "images": {n: {k: e[k] for k in ("phi0", "lambda_z_20mg", "phi_tube_at_lambda_z", "phi_inf", "lambda_z_tube",
                                                                    "n_junctions")} | {"at_lambda_z": e["series"][-1]} for n, e in R["images"].items()},
                                    "cube": {k: v for k, v in R["cube"].items() if k != "series"}})


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    A = np.load(SRC / "crops.npz")
    M = json.loads((SRC / "crops.json").read_text(encoding="utf-8"))
    fig_hand(A, M)
    b = M["batch"]
    x0, y0, w, h = b["crops"]["ladder"]["window_px"]
    crop_figure(A, M, x0, y0, w, "crop_ladder", crossings=b["crossings"], rungs=True, label_dz=True,
                label_extra={"file": b["crops"]["ladder"]["file"]})
    fig_ladder(M)
    x0, y0, w, h = b["crops"]["example"]["window_px"]
    info = crop_figure(A, M, x0, y0, w, "crop_example", crossings=b["crossings"], rungs=True, label_extra={"file": b["crops"]["example"]["file"]})
    if (EXP / "expansion_images.json").exists():
        fig_expanded_crop(M, info)
        fig_expansion()
    fig_expanded_crop_z(M, info)
    fig_expansion_z()
    fig_expansion_diffusion()
    fig_diameter()
    print("done", OUT, flush=True)


if __name__ == "__main__":
    main()
