"""
Gauss Simulation of the example crop 20mg_50nm_350kx_011_Excample.tif and five ways to show the 3D network in 2D (user, 2026-12-13:
"könntest du in einem html die ...\\CPT\\20mg_50nm_350kx_011_Excample.tif mit Gauss 3D konstruieren und 5 verschiedene Umsetzungen des
Renders erzeugen, wie man es in 2D darstellen kann").

Reconstruction (exactly the steps of scripts/reconstruction/occlusion_batch.py for one field, Gauss Simulation):
  crop        C.NET_EXAMPLE_FILE is a 425 x 425 px crop of C.NET_EXAMPLE_PARENT; its position is found by template matching
              (skimage match_template, must be an exact copy: correlation > 0.9999); the crop of the parent image (pipeline.load_image,
              FEI pixel size) is the field;
  lines       the automatic centre lines of the parent image (occlusion_batch.centre_lines: batch cache of the V1 run) shifted into the
              crop, kept when a vertex lies within 20 nm of it (as occlusion_batch.crop_field);
  fit         occlusion_batch.fit_image (bell OCC_GLOCKE_*, rods joined, knots, shift, background; I_max of this crop);
  depth       occlusion_batch.depth_lines (brightness along the centre lines, Gaussian depth law C.NET_DEPTH_LAW, 2-6 points per line).
  Cached in C.NET_EXAMPLE_OUT (observed.npy, rendered.npy, rods_z.json, fit.json); delete them to fit again.
Five 2D presentations of the 3D lines (tubes of radius OCC_TUBE_RADIUS_NM; z = depth below the surface, 0 at the top):
  1 abb_1_gauss_render      the Gauss render itself: measured | rendered | residual / sd (the SEM-like 2D image of the model)
  2 abb_2_tiefe_linien      top view, centre lines coloured by depth (colour bar), on the faded SEM image
  3 abb_3_tiefe_roehren     top view, shaded tubes coloured by depth: continuous tube of radius OCC_TUBE_RADIUS_NM around the smoothed
                            centre line (smooth_lines), exact ray casting of the swept tube (render_tubes), Lambert + Blinn-Phong light from
                            the upper left, computed SUPERSAMPLE x finer and box-averaged (anti-aliasing)
  4 abb_4_schraeg           oblique view (tilted TILT_DEG about the x axis), shaded grey tubes with depth fog, outline of the slab
  5 abb_5_anaglyph          red/cyan stereo anaglyph: two views rotated +-STEREO_DEG about the y axis (red = left eye)
Each as PDF (raster embedded at 600 dpi) and PNG preview; HTML page HTML_Seiten/43_beispiel_render_2d.html (previews embedded) with an
entry in 00_Inhaltsverzeichnis.html.

Run from file: scripts/netzwerke/beispiel_render_2d.py
"""
import base64
import json
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "reconstruction"))

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import tifffile  # noqa: E402
from matplotlib.collections import LineCollection  # noqa: E402
from matplotlib.colors import Normalize  # noqa: E402

from hydrosim import config as C  # noqa: E402
from hydrosim import plotting as PL  # noqa: E402

OUT = Path(C.NET_EXAMPLE_OUT)
PAGE = Path(C.OUTPUT_ROOT) / "HTML_Seiten" / "43_beispiel_render_2d.html"
R_T = C.OCC_TUBE_RADIUS_NM
GRID_NM = 0.3            # output pixel of the tube renderings (display only)
SUPERSAMPLE = 3          # tube renderings computed on a grid GRID_NM / SUPERSAMPLE and box-averaged (anti-aliasing, display only)
SMOOTH_NM = 2.0          # centre lines resampled every 0.5 nm and smoothed with a Gaussian of this SD along the arc (display only)
SEG_NM = 1.0             # tube axis = polyline of the smoothed line with this segment length (display only)
TILT_DEG = 55.0          # oblique view: rotation about the x axis (display only)
STEREO_DEG = 3.0         # anaglyph: half the angle between the two eyes (display only)
LIGHT = np.array([-0.45, -0.55, -1.0]) / np.linalg.norm([-0.45, -0.55, -1.0])   # towards the light, viewer looks along +z


def log(*a):
    msg = " ".join(str(x) for x in a)
    print(msg, flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "run_log.txt", "a", encoding="utf-8") as fh:
        fh.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {msg}\n")


# ── reconstruction ──
def locate():
    from skimage.feature import match_template
    from hydrosim.recon import pipeline as PP
    ex = tifffile.imread(C.NET_EXAMPLE_FILE).astype(float)
    img, meta = PP.load_image(C.NET_EXAMPLE_PARENT)
    img = img.astype(float)
    r = match_template(img, ex)
    y0, x0 = np.unravel_index(int(r.argmax()), r.shape)
    if r.max() < 0.9999:
        raise ValueError(f"{C.NET_EXAMPLE_FILE.name} is no exact crop of {C.NET_EXAMPLE_PARENT.name} (correlation {r.max():.5f})")
    return img, float(meta["pixel_nm"]), (int(x0), int(y0)), ex.shape


def reconstruct():
    import torch
    import occlusion_batch as OB
    from hydrosim.recon import netzwerke as NW
    OUT.mkdir(parents=True, exist_ok=True)
    if (OUT / "rods_z.json").exists():
        d = json.loads((OUT / "rods_z.json").read_text(encoding="utf-8"))
        return (np.load(OUT / "observed.npy"), np.load(OUT / "rendered.npy"), [np.asarray(q, float) for q in d["xyz_nm"]], d["meta"])
    img, px, (x0, y0), (h, w) = locate()
    sub = img[y0:y0 + h, x0:x0 + w]
    lines, noise, src = OB.centre_lines(Path(C.NET_EXAMPLE_PARENT), img, px, log)
    m = 20.0 / px
    keep = [v - np.array([x0, y0], float) for v in lines]
    keep = [q for q in keep if np.any((q[:, 0] > -m) & (q[:, 0] < w + m) & (q[:, 1] > -m) & (q[:, 1] < h + m))]
    log(f"crop at x {x0}, y {y0} px of {C.NET_EXAMPLE_PARENT.name}, {w} x {h} px = {w * px:.0f} x {h * px:.0f} nm, {len(keep)} lines ({src})")
    dev = C.ROD_DEVICE if torch.cuda.is_available() else "cpu"
    R = OB.fit_image(sub, keep, px, noise, dev, log)
    xyz = OB.depth_lines(sub, R["rods"], px, R["i_max"], NW.depth_law(Path(C.NET_EXAMPLE_PARENT).stem))
    meta = {"parent": C.NET_EXAMPLE_PARENT.name, "crop_origin_px": [x0, y0], "crop_px": [w, h], "pixel_nm": px, "n_rods": R["n_rods"],
            "n_joins": R["n_joins"], "chi2_per_pix": R["chi2_per_pix"], "i_max": R["i_max"], "centre_lines": src,
            "depth": "occlusion_batch.depth_lines (netzwerke.depth_law)", "depth_law": NW.depth_law(Path(C.NET_EXAMPLE_PARENT).stem)}
    np.save(OUT / "observed.npy", sub.astype(np.float32))
    np.save(OUT / "rendered.npy", R["sim"].astype(np.float32))
    (OUT / "rods_z.json").write_text(json.dumps({"meta": meta, "xyz_nm": [np.round(q, 2).tolist() for q in xyz]}), encoding="utf-8")
    log(f"fit: {R['n_rods']} rods, chi2/pixel {R['chi2_per_pix']:.2f}, {len(xyz)} 3D lines inside the field")
    return sub.astype(np.float32), R["sim"].astype(np.float32), xyz, meta


# ── tube renderer (z-buffer of sphere-swept tubes) ──
def smooth_lines(xyz, step=0.5, sigma=SMOOTH_NM, seg=SEG_NM):
    """Display axis of every fibril: resampled every `step` nm of 3D arc, smoothed (Gaussian, SD sigma along the arc, ends kept by
    'nearest'), then resampled every `seg` nm."""
    from scipy.ndimage import gaussian_filter1d
    out = []
    for q in xyz:
        q = np.asarray(q, float)
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
        if s[-1] <= step:
            continue
        t = np.arange(0, s[-1] + 1e-9, step)
        p = np.column_stack([np.interp(t, s, q[:, i]) for i in range(3)])
        p = gaussian_filter1d(p, sigma / step, axis=0, mode="nearest")
        s2 = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
        t2 = np.linspace(0, s2[-1], max(2, int(np.ceil(s2[-1] / seg)) + 1))
        out.append(np.column_stack([np.interp(t2, s2, p[:, i]) for i in range(3)]))
    return out


def render_tubes(lines, extent, g=GRID_NM / SUPERSAMPLE, r=R_T):
    """Exact ray casting of continuous tubes of radius r around the polylines (view coordinates: x right, y down, z away from the
    viewer; rays along +z): the tube of a polyline is the union of the capsules of its segments, i.e. the sphere-swept tube, so the
    surface and its normal (point minus nearest axis point, / r) are continuous along the fibril, without beads or rings. Per pixel the
    nearest hit over all tubes is kept. Returns depth of the visible surface (inf = background), unit normal and axis depth there."""
    x0, x1, y0, y1 = extent
    nx, ny = int(np.ceil((x1 - x0) / g)), int(np.ceil((y1 - y0) / g))
    depth = np.full((ny, nx), np.inf, np.float32)
    normal = np.zeros((ny, nx, 3), np.float32)
    axis_z = np.full((ny, nx), np.nan, np.float32)
    xs = x0 + (np.arange(nx) + 0.5) * g
    ys = y0 + (np.arange(ny) + 0.5) * g
    with np.errstate(invalid="ignore", divide="ignore"):             # inf of pixels without a hit, masked below
        _cast(lines, r, xs, ys, depth, normal, axis_z)
    return depth, normal, axis_z


def _cast(lines, r, xs, ys, depth, normal, axis_z):
    for q in lines:
        for A, B in zip(q[:-1], q[1:]):
            i0, i1 = np.searchsorted(xs, min(A[0], B[0]) - r), np.searchsorted(xs, max(A[0], B[0]) + r)
            j0, j1 = np.searchsorted(ys, min(A[1], B[1]) - r), np.searchsorted(ys, max(A[1], B[1]) + r)
            if i1 <= i0 or j1 <= j0:
                continue
            X, Y = np.meshgrid(xs[i0:i1], ys[j0:j1])
            ba = B - A
            baba = ba @ ba
            oax, oay = X - A[0], Y - A[1]
            zo = min(A[2], B[2]) - 4 * r
            oaz = zo - A[2]
            bard = ba[2]
            baoa = ba[0] * oax + ba[1] * oay + ba[2] * oaz
            oaoa = oax * oax + oay * oay + oaz * oaz
            k2 = baba - bard * bard
            k1 = baba * oaz - baoa * bard
            k0 = baba * oaoa - baoa * baoa - r * r * baba
            t = np.full(X.shape, np.inf)
            if k2 > 1e-12:                                   # cylinder part
                h = k1 * k1 - k2 * k0
                ok = h >= 0
                tc = np.where(ok, (-k1 - np.sqrt(np.where(ok, h, 0))) / k2, np.inf)
                yv = baoa + tc * bard
                t = np.where(ok & (yv > 0) & (yv < baba), tc, t)
            for P0 in (A, B):                                # spherical caps (also the joints between segments)
                ocx, ocy, ocz = X - P0[0], Y - P0[1], zo - P0[2]
                b_ = ocz
                h = b_ * b_ - (ocx * ocx + ocy * ocy + ocz * ocz - r * r)
                ok = h >= 0
                t = np.minimum(t, np.where(ok, -b_ - np.sqrt(np.where(ok, h, 0)), np.inf))
            hit = np.isfinite(t)
            if not hit.any():
                continue
            z = zo + t
            sub = depth[j0:j1, i0:i1]
            win = hit & (z < sub)
            if not win.any():
                continue
            z = np.where(win, z, A[2])                       # background pixels: finite dummy depth, not used
            u = np.clip(((X - A[0]) * ba[0] + (Y - A[1]) * ba[1] + (z - A[2]) * ba[2]) / max(baba, 1e-12), 0, 1)
            nxv, nyv, nzv = X - (A[0] + u * ba[0]), Y - (A[1] + u * ba[1]), z - (A[2] + u * ba[2])
            nn = np.maximum(np.sqrt(nxv * nxv + nyv * nyv + nzv * nzv), 1e-9)
            sub[win] = z[win]
            normal[j0:j1, i0:i1][win] = np.stack([nxv / nn, nyv / nn, nzv / nn], axis=-1)[win]
            axis_z[j0:j1, i0:i1][win] = (A[2] + u * ba[2])[win]


def shade(normal, depth, ambient=0.22, ks=0.25, shininess=40.0):
    """Lambert from LIGHT plus a Blinn-Phong highlight (viewer along -z); NaN in the background."""
    half = LIGHT + np.array([0.0, 0.0, -1.0])
    half /= np.linalg.norm(half)
    lit = ambient + (1 - ambient) * np.clip(normal @ LIGHT, 0, 1) + ks * np.clip(normal @ half, 0, 1) ** shininess
    return np.where(np.isfinite(depth), lit, np.nan)


def downsample(rgb, k=SUPERSAMPLE):
    """Box average of k x k fine pixels (anti-aliasing)."""
    h, w = (rgb.shape[0] // k) * k, (rgb.shape[1] // k) * k
    r = rgb[:h, :w]
    return r.reshape(h // k, k, w // k, k, *r.shape[2:]).mean(axis=(1, 3))


def rot_x(deg):
    a = np.radians(deg)
    return np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]])


def rot_y(deg):
    a = np.radians(deg)
    return np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])


# ── figures ──
def save(fig, name):
    fig.savefig(OUT / f"{name}.pdf", dpi=600)
    fig.savefig(OUT / f"{name}.png", dpi=300)
    plt.close(fig)


def scalebar_nm(ax, W, H, L=100.0, color="white"):
    """Scale bar bottom right; a dark bar gets a white plate behind it so that it stays readable on the tubes."""
    x1, y = 0.96 * W, 0.95 * H
    if color != "white":
        ax.add_patch(plt.Rectangle((x1 - L - 0.02 * W, y - 0.085 * H), L + 0.04 * W, 0.105 * H, color="white", alpha=0.9, lw=0, zorder=5))
    ax.add_patch(plt.Rectangle((x1 - L, y - 0.012 * H), L, 0.012 * H, color=color, lw=0, zorder=6))
    ax.text(x1 - L / 2, y - 0.03 * H, f"{L:g} nm", color=color, ha="center", va="bottom", fontsize=7, zorder=6)


def depth_norm(xyz):
    z = np.concatenate([q[:, 2] for q in xyz])
    return Normalize(0.0, float(np.percentile(z, 99.5)))


def fig_render(obs, sim, px, meta):
    vmax = np.percentile(obs, 99.8)
    var = np.maximum(np.var(obs - sim), 1e-9)
    res = (obs - sim) / np.sqrt(var)
    W, H = obs.shape[1] * px, obs.shape[0] * px
    with PL.style():
        fig, axs = plt.subplots(1, 3, figsize=(PL.WIDTH["full"], PL.WIDTH["full"] / 3 + 0.35), constrained_layout=True)
        for ax, (im, ttl, kw) in zip(axs, ((obs, "measured (SEM)", dict(cmap="gray", vmin=0, vmax=vmax)),
                                           (sim, "Gauss render of the 3D model", dict(cmap="gray", vmin=0, vmax=vmax)),
                                           (res, "difference / SD", dict(cmap="RdBu_r", vmin=-4, vmax=4)))):
            ax.imshow(im, extent=(0, W, H, 0), interpolation="nearest", **kw)
            ax.set_title(ttl, fontsize=7)
            ax.set_axis_off()
        scalebar_nm(axs[0], W, H)
        save(fig, "abb_1_gauss_render")


def fig_lines(obs, xyz, px, cmap):
    W, H = obs.shape[1] * px, obs.shape[0] * px
    norm = depth_norm(xyz)
    segs, cols = [], []
    for q in smooth_lines(xyz):
        segs += [q[i:i + 2, :2] for i in range(len(q) - 1)]
        cols += list(0.5 * (q[1:, 2] + q[:-1, 2]))
    with PL.style():
        fig, ax = plt.subplots(figsize=(PL.WIDTH["narrow"], PL.WIDTH["narrow"] * 0.86), constrained_layout=True)
        ax.imshow(obs, extent=(0, W, H, 0), cmap="gray", vmin=0, vmax=np.percentile(obs, 99.8), alpha=0.35, interpolation="nearest")
        lc = LineCollection(segs, colors=cmap(norm(cols)), linewidths=1.6, capstyle="round", joinstyle="round", antialiased=True)
        ax.add_collection(lc)
        ax.set_xlim(0, W)
        ax.set_ylim(H, 0)
        ax.set_aspect("equal")
        ax.set_axis_off()
        scalebar_nm(ax, W, H, color="black")
        sm = plt.cm.ScalarMappable(norm=norm, cmap=cmap)
        cb = fig.colorbar(sm, ax=ax, shrink=0.8, pad=0.02)
        cb.set_label("Depth below surface (nm)")
        cb.ax.invert_yaxis()
        save(fig, "abb_2_tiefe_linien")


def fig_tubes_depth(obs, xyz, px, cmap):
    W, H = obs.shape[1] * px, obs.shape[0] * px
    depth, normal, az = render_tubes(smooth_lines(xyz), (0, W, 0, H))
    lit = shade(normal, depth)
    norm = depth_norm(xyz)
    rgb = np.clip(cmap(norm(np.nan_to_num(az, nan=0.0)))[..., :3] * np.nan_to_num(lit, nan=1.0)[..., None], 0, 1)
    rgb[~np.isfinite(depth)] = 1.0
    rgb = downsample(rgb)
    with PL.style():
        fig, ax = plt.subplots(figsize=(PL.WIDTH["narrow"], PL.WIDTH["narrow"] * 0.86), constrained_layout=True)
        ax.imshow(rgb, extent=(0, W, H, 0), interpolation="lanczos")
        ax.set_axis_off()
        scalebar_nm(ax, W, H, color="black")
        sm = plt.cm.ScalarMappable(norm=norm, cmap=cmap)
        cb = fig.colorbar(sm, ax=ax, shrink=0.8, pad=0.02)
        cb.set_label("Depth of the fibril axis (nm)")
        cb.ax.invert_yaxis()
        save(fig, "abb_3_tiefe_roehren")


def view(lines, Rm, centre):
    return [(q - centre) @ Rm.T for q in lines]


def grey_with_fog(depth, normal, fog=0.55):
    lit = shade(normal, depth)
    f = np.isfinite(depth)
    d = np.where(f, depth, np.nan)
    lo, hi = np.nanpercentile(d, [1, 99])
    t = np.clip((d - lo) / max(hi - lo, 1e-9), 0, 1)
    out = lit * (1 - fog * t)
    return np.where(f, out, np.nan)


def fig_oblique(obs, xyz, px):
    W, H = obs.shape[1] * px, obs.shape[0] * px
    S = smooth_lines(xyz)
    D = float(np.percentile(np.concatenate([q[:, 2] for q in S]), 99.5))
    c = np.array([W / 2, H / 2, D / 2])
    Rm = rot_x(TILT_DEG)
    Q = view(S, Rm, c)
    box = np.array([[x, y, z] for x in (0, W) for y in (0, H) for z in (0, D)])
    B = (box - c) @ Rm.T
    pad = 8.0
    ext = (B[:, 0].min() - pad, B[:, 0].max() + pad, B[:, 1].min() - pad, B[:, 1].max() + pad)
    depth, normal, _ = render_tubes(Q, ext)
    img = grey_with_fog(depth, normal)
    rgba = plt.cm.gray(np.clip(np.nan_to_num(0.12 + 0.85 * img, nan=1.0), 0, 1))
    rgba[~np.isfinite(depth)] = (1, 1, 1, 1)
    rgba = downsample(rgba)
    from scipy.spatial import ConvexHull
    hull = B[ConvexHull(B[:, :2]).vertices, :2]
    with PL.style():
        fig, ax = plt.subplots(figsize=(PL.WIDTH["narrow"], PL.WIDTH["narrow"] * (ext[3] - ext[2]) / (ext[1] - ext[0]) + 0.2),
                               constrained_layout=True)
        ax.imshow(rgba, extent=(ext[0], ext[1], ext[3], ext[2]), interpolation="lanczos", zorder=1)
        ax.plot(*np.vstack([hull, hull[:1]]).T, color="0.45", lw=0.6, zorder=2)
        ax.set_xlim(ext[0], ext[1])
        ax.set_ylim(ext[3], ext[2])
        ax.set_aspect("equal")
        ax.set_axis_off()
        ax.text(0.01, 0.01, f"tilted {TILT_DEG:g}° about x; slab {W:.0f} × {H:.0f} × {D:.0f} nm; darker = deeper", transform=ax.transAxes,
                fontsize=6, color="0.3")
        save(fig, "abb_4_schraeg")


def fig_anaglyph(obs, xyz, px):
    W, H = obs.shape[1] * px, obs.shape[0] * px
    S = smooth_lines(xyz)
    D = float(np.percentile(np.concatenate([q[:, 2] for q in S]), 99.5))
    c = np.array([W / 2, H / 2, D / 2])
    pad = 12.0
    ext = (-W / 2 - pad, W / 2 + pad, -H / 2 - pad, H / 2 + pad)
    eyes = []
    for sgn in (-1, 1):
        depth, normal, _ = render_tubes(view(S, rot_y(sgn * STEREO_DEG), c), ext)
        eyes.append(np.where(np.isfinite(depth), np.clip(1.0 - 0.9 * shade(normal, depth), 0, 1), 1.0))
    rgb = downsample(np.stack([eyes[0], eyes[1], eyes[1]], axis=-1))
    with PL.style():
        fig, ax = plt.subplots(figsize=(PL.WIDTH["narrow"], PL.WIDTH["narrow"]), constrained_layout=True)
        ax.imshow(np.clip(rgb, 0, 1), extent=(ext[0], ext[1], ext[3], ext[2]), interpolation="lanczos")
        ax.set_axis_off()
        ax.text(0.01, 0.01, f"red/cyan glasses (red = left eye), ±{STEREO_DEG:g}° about y", transform=ax.transAxes, fontsize=6, color="0.3")
        save(fig, "abb_5_anaglyph")


# ── page ──
VARIANTS = (("abb_1_gauss_render", "1 · Gauss-Render (SEM-ähnliches Bild des Modells)",
             "Das 3D-Modell wird mit der angepassten Glocke wieder zu einem SEM-Bild gerendert und neben die Messung gestellt; die Differenz "
             "zeigt, wo das Modell das Bild nicht erklärt. Zeigt die Güte der Rekonstruktion, aber nicht die Tiefe."),
            ("abb_2_tiefe_linien", "2 · Mittellinien nach Tiefe gefärbt",
             "Draufsicht, jede Fibrille als Mittellinie, Farbe = Tiefe unter der Oberfläche, über dem blassen SEM-Bild. Einfach, "
             "quantitativ ablesbar (Farbbalken), lässt sich direkt mit dem SEM-Bild vergleichen; Überkreuzungen sind nur über die Farbe lesbar."),
            ("abb_3_tiefe_roehren", "3 · Schattierte Röhren, Farbe = Tiefe",
             "Draufsicht mit Volumen: jede Fibrille als durchgehendes, glattes Rohr (r = 5 nm) um die geglättete Mittellinie, exakt per "
             "Strahlverfolgung, Licht von links oben, 3-fach überabgetastet (Kantenglättung); die vordere Fibrille verdeckt die hintere. Wirkt räumlich und zeigt Verdeckung und Dicke; die Tiefe bleibt über die Farbe ablesbar."),
            ("abb_4_schraeg", "4 · Schrägansicht mit Tiefennebel",
             "Die Schicht um die x-Achse gekippt (oben im Bild die Oberfläche), graue Röhren, tiefer liegende dunkler (Tiefennebel), Umriss "
             "der Schicht. Zeigt die "
             "Schichtdicke und die Verteilung in z direkt, ohne Farbcode; Lage in x/y ist verzerrt."),
            ("abb_5_anaglyph", "5 · Stereo-Anaglyph (Rot/Cyan)",
             "Zwei um ±3° gedrehte Ansichten als Rot/Cyan-Bild; mit Rot-Cyan-Brille (rot links) sieht man echte Tiefe. Nur am Bildschirm "
             "oder im Farbdruck, ohne Brille eher ein Hingucker."))


def png_uri(name):
    return "data:image/png;base64," + base64.b64encode((OUT / f"{name}.png").read_bytes()).decode()


def write_html(meta, xyz):
    from hydrosim.recon import netzwerke as NW
    law = meta.get("depth_law") or NW.depth_law_global()      # reconstructions cached before 2026-12-21 hold no law: the global one
    z = np.concatenate([q[:, 2] for q in xyz])
    secs = "".join(f'<h2>{t}</h2><div class="fig"><img src="{png_uri(n)}" alt="{t}"></div><p class="note">{d} '
                   f'<a href="../Netzwerke_Torch_Gauss/{OUT.name}/{n}.pdf">PDF</a></p>' for n, t, d in VARIANTS)
    page = f"""<!DOCTYPE html><html lang="de"><head><meta charset="utf-8"><title>43 Beispielbild 350kx_011: Gauss 3D und fünf 2D-Darstellungen</title>
<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@500;600&family=Source+Sans+3:wght@400;600&family=JetBrains+Mono&display=swap" rel="stylesheet">
<style>body{{font-family:'Source Sans 3',sans-serif;max-width:1100px;margin:2em auto;padding:0 1.2em;color:#1d2626;background:#f6f8f8;line-height:1.5}}
h1,h2{{font-family:'Barlow Condensed',sans-serif;font-weight:600}}h1{{font-size:2em;margin-bottom:.2em}}
.fig{{background:#fff;border:1px solid #d5dddd;padding:.4em}}.fig img{{width:100%;height:auto;display:block}}
.note{{color:#4b5858;font-size:.95em}}code{{font-family:'JetBrains Mono',monospace;font-size:.88em}}</style></head><body>
<h1>Beispielbild 350kx_011: Gauss-3D-Rekonstruktion und fünf 2D-Darstellungen</h1>
<p class="note">2026-12-13. Bild <code>{C.NET_EXAMPLE_FILE.name}</code> = Ausschnitt {meta['crop_px'][0]} × {meta['crop_px'][1]} px
({meta['crop_px'][0] * meta['pixel_nm']:.0f} × {meta['crop_px'][1] * meta['pixel_nm']:.0f} nm, {meta['pixel_nm']:.3f} nm/px) aus
<code>{meta['parent']}</code> bei x {meta['crop_origin_px'][0]}, y {meta['crop_origin_px'][1]} px (Vorlagenvergleich, exakte Kopie).
Gauss Simulation wie <code>occlusion_batch.py</code>: automatische Mittellinien des Originalbilds, Glocken-Fit ({meta['n_rods']} Fibrillenstücke,
χ²/Pixel {meta['chi2_per_pix']:.2f}), Tiefe aus der Helligkeit mit dem Gauß-Tiefengesetz (I/I<sub>max</sub> = {law['I0']} exp(−(z/{law['width_nm']} nm)²),
I<sub>min</sub> {law['I_min']}), 2–6 Stützpunkte je Linie. {len(xyz)} 3D-Linien im Feld, Tiefe 0–{np.max(z):.0f} nm (Median {np.median(z):.0f} nm).
Röhren mit r = {R_T:g} nm. Skript <code>scripts/netzwerke/beispiel_render_2d.py</code>.</p>
{secs}
</body></html>"""
    PAGE.write_text(page, encoding="utf-8")
    idx = PAGE.parent / "00_Inhaltsverzeichnis.html"
    s = idx.read_text(encoding="utf-8")
    row = (f'<tr><td>2026-12-13</td><td><a href="{PAGE.name}">Beispielbild 350kx_011: Gauss 3D und fünf 2D-Darstellungen</a></td>'
           f'<td>Gauss-Rekonstruktion des Ausschnitts _Excample; Gauss-Render, Linien nach Tiefe, schattierte Röhren, Schrägansicht, '
           f'Anaglyph.</td><td>nur lokal</td></tr>')
    pat = re.compile(r'<tr><td>[^<]*</td><td><a href="' + re.escape(PAGE.name) + r'">.*?</tr>', re.S)
    s = pat.sub(lambda m: row, s) if pat.search(s) else s.replace("</tbody></table>", row + "\n</tbody></table>", 1)
    idx.write_text(s, encoding="utf-8")


def main():
    import occlusion_batch as OB
    obs, sim, xyz, meta = reconstruct()
    px = meta["pixel_nm"]
    cmap = OB.CMAP.reversed()
    fig_render(obs, sim, px, meta)
    fig_lines(obs, xyz, px, cmap)
    fig_tubes_depth(obs, xyz, px, cmap)
    fig_oblique(obs, xyz, px)
    fig_anaglyph(obs, xyz, px)
    write_html(meta, xyz)
    log(f"figures {OUT}, page {PAGE}")


if __name__ == "__main__":
    main()
