"""
Shared rules of the December 2026 dissertation figures (folder scripts/auswertung_dez, user 2026-12-17). No analysis here.

Output folder AUSWERTUNG_DEZ (user, 2026-12-17), one sub-folder per topic.

Figure rules of the dissertation (user, 2026-12-17, "Figure-Regeln Dissertation (alle Angaben in Druckgröße)"):
  size      every figure at its printed size, text width 13.0 cm: full 13.0, 0.85 -> 11.05, half (0.49) -> 6.37, third (0.32) ->
            4.16 cm; height = width / 1.42 (multi-panel figures with shared axes may differ)
  font      Open Sans (also formulas); axis labels 9 pt, tick labels and legend 8 pt, panel letters 10 pt bold, scale-bar text 8 pt;
            axis label "Name Symbol (Unit)", 1.5 pt from the tick labels
  lines     frame 0.8 pt; data line 1.2 pt (1.0 pt with many series); fit 1.5 pt in the dark colour; theory/reference black 1.2 pt
            dashed (4 on, 3 off); marker 4 pt with 0.6 pt edge; error bars 0.8 pt, caps 2 pt; overlapping points alpha 0.5-0.7
  ticks     inside, all four sides; major 3.5 x 0.8 pt, minor 2.0 x 0.6 pt; no grid
  text      no titles, no explanatory text, no fit parameters, no test results (all into the caption: <name>_caption.txt);
            legends without frame, at most two words and a number; long entries in two lines, the second right-aligned;
            the legend must not cover data
  images    the image fills the figure, no margin, no frame; scale bar bottom right (4 % from the right, 5 % from the bottom edge):
            white bar 3 pt, length above it in white 8 pt, both on a black box with 2 pt margin; length 1, 2 or 5 x 10^n closest to
            1/5 of the image width
  export    plots as PDF (vector), microscopy images (and the 3D renders) as PNG at 600 dpi; never bbox_inches="tight"
  colours   SPT measurement (D_eff/D0 points and their Amsden fit) in pink SPT_COLOR = fill #A34059, edge / fit line #7E2945, points
            as stars (user, 2026-12-17: "Sterne in Pink mit pinken Amsdenfit"; tone set by the user); SPT bands of figure 4.28 stay in
            the particle-size colours (user, 2026-12-17: "4.28 Bänder nicht in Pink")

3D view of every 3D model (user, 2026-12-17; render3d): target = centre c of the box, azimuth +20 deg (turned right from the front
view, right side face visible), elevation +12 deg, perspective with vertical field of view 35 deg, distance d = 1.15 R / sin(FOV/2)
(R = half the space diagonal), up (0, 0, 1), eye = c + d (sin az cos el, -cos az cos el, sin el); white floor (z = 0) and back wall
(y = Ly + wall_gap), one directional scene light from the front at elevation 30 deg, shadows; 12 box edges black 0.8 pt.
Implementation of the user's pyvista template with two changes: (1) floor and wall are max(3 max(L), 4 d) wide instead of 3 max(L)
(with a 1.42:1 image of the 829 x 553 nm image networks the ends of the planes were in view), the shadow-map resolution scaled
with the plane size (SHADOW_RES, at most SHADOW_RES_MAX) so that the shadows stay sharp; (2) VTK 9.7 cannot draw line actors with shadows enabled (shader error
"undefined variable vertexVC", the edges came out broken), so the 12 edges are not a pyvista actor; they are projected with the same
camera and drawn as vector lines of 0.8 pt over the rendered image, hidden where the depth buffer shows a surface in front of them
(tolerance EDGE_DEPTH_TOL of the camera distance). Fibrils are closed tubes (hydrosim.tube_render.tube_mesh, user 2026-12-14).
Coordinates: network (x right, y down in the image, depth down) -> plot X = x, Y = Ly - y, Z = Lz - depth (two axes flipped: a
rotation, no mirror image; seen from above the render shows the SEM image the right way round).
"""
from __future__ import annotations

import sys
from contextlib import contextmanager
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts" / "grafiken_data"))
sys.stdout.reconfigure(encoding="utf-8")

import _common as K  # noqa: E402  (scripts/grafiken_data: SEM access, CSV writing)

C, PL = K.C, K.PL
plt = PL.plt

AUSWERTUNG_DEZ = Path(r"E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data"
                      r"\Auswertung_Dez")            # decided by user, 2026-12-17
METHODEN = Path(r"E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Materials and Methods")   # methods figures, decided by user, 2026-12-17
CM = 1 / 2.54
TEXTWIDTH_CM = 13.0                                 # user, 2026-12-17 (Overleaf_Clone/Settings.tex)
WIDTH_CM = {"full": 13.0, "0.85": 11.05, "half": 6.37, "third": 4.16}   # user, 2026-12-17
WIDTH_CM["0.75"] = 9.75                             # methods chapter, 0.75\linewidth (user's size table, 2026-12-17)
WIDTH_CM["0.5"] = 6.5                              # user, 2026-12-22: length, Lp and pore-size figures "mit dem Faktor 0,5 Line-Width"
WIDTH_CM["styleguide_0.75"] = 11.7                 # 0.75\linewidth (9.75 cm) drawn at the same 0.83 print scale as styleguide_half (user, 2026-12-22:
                                                    # appendix side view "darunter etwas größer")
WIDTH_CM["styleguide_half"] = 7.8                  # PL.WIDTH["half"] 3.07 in (styleguide half). User, 2026-12-22: the 0.5-linewidth figures drawn at 6.5 cm
                                                    # were "zu klein skaliert ... als ob es für ein 3x3 panel ist": drawn at 7.8 cm and set to
                                                    # 0.5\linewidth (6.5 cm) in LaTeX, i.e. printed at 0.83 x (labels 7.5 pt, ticks 6.6 pt)
RATIO = 1.42                                        # user, 2026-12-17: height = width / 1.42
RC = {"axes.labelpad": 1.5, "axes.linewidth": 0.8, "axes.labelsize": 9, "xtick.labelsize": 8, "ytick.labelsize": 8,
      "legend.fontsize": 8, "legend.frameon": False, "xtick.direction": "in", "ytick.direction": "in", "xtick.top": True,
      "ytick.right": True, "xtick.major.size": 3.5, "ytick.major.size": 3.5, "xtick.major.width": 0.8, "ytick.major.width": 0.8,
      "xtick.minor.size": 2.0, "ytick.minor.size": 2.0, "xtick.minor.width": 0.6, "ytick.minor.width": 0.6, "axes.grid": False,
      "lines.linewidth": 1.2, "lines.markersize": 4.0, "lines.markeredgewidth": 0.6, "errorbar.capsize": 2.0,
      "font.sans-serif": ["Open Sans", "Arial", "DejaVu Sans"], "mathtext.fontset": "custom", "mathtext.rm": "Open Sans",
      "mathtext.it": "Open Sans:italic", "mathtext.bf": "Open Sans:bold", "savefig.dpi": 600}
ERR = dict(elinewidth=0.8, capsize=2.0, capthick=0.8)          # error bars 0.8 pt, caps 2 pt
MARK = dict(ms=4.0, mew=0.6)                                    # marker 4 pt, edge 0.6 pt
FIT_LW, DATA_LW, REF_LW = 1.5, 1.2, 1.2
FIBRIL_COLOR = "#3B8C8C"                 # user's render template: "Fibrillen: (tube, dict(color='#3B8C8C'))"
SPT_COLOR = ("#A34059", "#7E2945")       # decided by user, 2026-12-17: SPT pink (fill, edge / fit line), see module docstring "colours"
EDGE_PT = 0.8                            # user, 2026-12-17: 12 box edges black 0.8 pt
EDGE_DEPTH_TOL = 0.004                   # set by Claude: edge point hidden if a surface is nearer by more than 0.4 % of the camera distance
SHADOW_RES, SHADOW_RES_MAX = 2048, 8192  # set by Claude: shadow-map texels (VTK default 1024) for planes of 3 max(L), scaled with the plane size
SCALEBAR_THICK_PT, SCALEBAR_PAD_PT, SCALEBAR_FONT_PT = 3.0, 2.0, 8   # user, 2026-12-17
SCALEBAR_TARGET_FRACTION = 0.2
SCALEBAR_EDGE_FRACTION = (0.04, 0.05)


def width_in(key):
    return WIDTH_CM[key] * CM


def figsize(key, ratio=RATIO):
    w = width_in(key)
    return (w, w / ratio)


@contextmanager
def style():
    import matplotlib as mpl
    with PL.style(), mpl.rc_context(RC):
        yield


def folder(sub):
    p = AUSWERTUNG_DEZ / sub
    p.mkdir(parents=True, exist_ok=True)
    return p


def folder_methods(sub):
    p = METHODEN / sub
    p.mkdir(parents=True, exist_ok=True)
    return p


def save_plot(fig, path):
    """Plot as PDF (vector), printed size, no tight bbox."""
    path = Path(path).with_suffix(".pdf")
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path)
    plt.close(fig)
    print(f"  plot   {path}")
    return path


def save_png(fig, path):
    """Microscopy image / 3D render as PNG at 600 dpi, printed size, no tight bbox."""
    path = Path(path).with_suffix(".png")
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=600)
    plt.close(fig)
    print(f"  image  {path}")
    return path


def write_data(df, path):
    return K.write_data(df, path, "")


def write_caption(stem_path, title, lines):
    """<stem>_caption.txt: caption material; nothing of it is in the figure (user, 2026-12-17)."""
    path = Path(stem_path).with_name(Path(stem_path).name + "_caption.txt")
    path.write_text("\n".join([f"Caption material for {Path(stem_path).name} (not shown in the figure)", "", f"Title: {title}", ""]
                              + [f"- {ln}" for ln in lines]) + "\n", encoding="utf-8")
    print(f"  text   {path}")
    return path


def legend(ax, **kw):
    """Legend without frame; entries with a line break get the second line right-aligned (user rule: long entries in two lines,
    the second right-aligned)."""
    leg = ax.legend(**kw)
    for t in leg.get_texts():
        if "\n" in t.get_text():
            t.set_multialignment("right")
    return leg


# ── scale bar (user, 2026-12-17) ──

def scalebar_label(length_nm):
    return f"{length_nm / 1000:g} µm" if length_nm >= 1000 else f"{length_nm:g} nm"


def nice_length(field_width, fraction=SCALEBAR_TARGET_FRACTION):
    """1, 2 or 5 x 10^k closest (in log) to fraction x field_width."""
    target = fraction * field_width
    k = np.floor(np.log10(target))
    cands = [m * 10.0 ** e for e in (k - 1, k, k + 1) for m in (1.0, 2.0, 5.0)]
    return float(min(cands, key=lambda c: abs(np.log(c / target))))


def scalebar_box(ax, px_nm, shape, length_nm):
    """White bar and white length label above it on one black box, bottom right; thickness, margin, font in points at the printed size."""
    h, w = shape[:2]
    fig = ax.figure
    pt_px = h / (ax.get_position().height * fig.get_size_inches()[1] * 72.0)   # image pixels per printed point
    L = length_nm / px_nm
    bh, pad = SCALEBAR_THICK_PT * pt_px, SCALEBAR_PAD_PT * pt_px
    x1, y1 = w * (1 - SCALEBAR_EDGE_FRACTION[0]), h * (1 - SCALEBAR_EDGE_FRACTION[1])
    ax.add_patch(plt.Rectangle((x1 - L - 0.5, y1 - bh - 0.5), L, bh, color="white", lw=0, zorder=6))
    txt = ax.text(x1 - L / 2 - 0.5, y1 - bh - 0.5 - 0.5 * pad, scalebar_label(length_nm), color="white",
                  fontsize=SCALEBAR_FONT_PT, ha="center", va="bottom", zorder=7)
    bb = txt.get_window_extent(renderer=fig.canvas.get_renderer()).transformed(ax.transData.inverted())
    left, right = min(x1 - L, bb.x0 + 0.5), max(x1, bb.x1 + 0.5)
    top = min(bb.y0, bb.y1) + 0.5
    ax.add_patch(plt.Rectangle((left - pad - 0.5, top - pad - 0.5), right - left + 2 * pad, y1 - top + 2 * pad,
                               color="black", lw=0, zorder=5))
    return {"scale_bar_nm": length_nm, "scale_bar_px": L, "bar_thickness_pt": SCALEBAR_THICK_PT}


def image_figure(img, px, bar_nm, path, width_key, ratio=None, lo_hi=(0.5, 99.8), draw=None, limits=None):
    """One grey image filling the figure (width WIDTH_CM[width_key], aspect of the image unless ratio), scale bar, PNG 600 dpi.
    bar_nm None: nice_length() of the field width. limits (lo, hi): fixed grey values instead of the percentiles lo_hi (a rendered
    image shown on the grey scale of its measured image). Returns (lo, hi, scale-bar info)."""
    h, w = img.shape[:2]
    W = width_in(width_key)
    ratio = w / h if ratio is None else ratio
    with style():
        fig = plt.figure(figsize=(W, W / ratio))
        fig.set_layout_engine("none")
        ax = fig.add_axes([0, 0, 1, 1])
        if limits is None:
            lo, hi = K.show_gray(ax, img, lo_hi=lo_hi)
        else:
            lo, hi = (float(v) for v in limits)
            ax.imshow(img, cmap="gray", vmin=lo, vmax=hi, interpolation="lanczos")
        if draw is not None:
            draw(ax)
        ax.set_xlim(-0.5, w - 0.5)
        ax.set_ylim(h - 0.5, -0.5)
        ax.set_axis_off()
        bar_nm = nice_length(w * px) if bar_nm is None else bar_nm
        info = scalebar_box(ax, px, img.shape, bar_nm)
        save_png(fig, path)
    return lo, hi, info


# ── 3D view (user, 2026-12-17) ──

def plot_coords(lines, Lx, Ly, Lz):
    """Network coordinates (x right, y down, depth down; window corner at 0) -> plot coordinates (X, Ly - y, Lz - depth)."""
    out = []
    for P in lines:
        P = np.asarray(P, float)
        out.append(np.column_stack([P[:, 0], Ly - P[:, 1], Lz - P[:, 2]]))
    return out


def tubes_polydata(lines, radius, smooth_nm=2.0, step_nm=1.0, sides=16, cap=4):
    """All lines as one closed-tube triangle mesh (hydrosim.tube_render), as pyvista PolyData with the exact tube normals."""
    import pyvista as pv
    from hydrosim import tube_render as TR
    Vs, Ns, Fs, off = [], [], [], 0
    for P in lines:
        if len(P) < 2 or np.linalg.norm(np.diff(P, axis=0), axis=1).sum() < 0.5:
            continue
        q = TR.smooth_line(P, smooth_nm, step_nm)
        if len(q) < 2:
            continue
        V, Nn, Q, Tr = TR.tube_mesh(q, radius, sides, cap)
        F = np.vstack([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]], Tr]) + off
        Vs.append(V)
        Ns.append(Nn)
        Fs.append(F)
        off += len(V)
    V, Nn, F = np.vstack(Vs), np.vstack(Ns), np.vstack(Fs)
    mesh = pv.PolyData(V, np.column_stack([np.full(len(F), 3), F]).ravel())
    mesh.point_data["Normals"] = Nn
    mesh.point_data.active_normals_name = "Normals"
    return mesh


def camera(L, fov=35.0, elev=12.0, az=20.0):
    L = np.asarray(L, float)
    c = 0.5 * L
    R = 0.5 * np.linalg.norm(L)
    d = 1.15 * R / np.sin(np.radians(fov / 2))
    a, e = np.radians(az), np.radians(elev)
    eye = c + d * np.array([np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e)])
    return c, eye, d


def box_edges(L):
    Lx, Ly, Lz = L
    P = np.array([[x, y, z] for z in (0, Lz) for y in (0, Ly) for x in (0, Lx)], float)
    return [(P[i], P[j]) for i in range(8) for j in range(i + 1, 8) if np.sum(P[i] != P[j]) == 1]


def render3d(L, meshes, size_px, fov=35.0, elev=12.0, az=20.0, wall_gap=0.05, light_elev=30.0):
    """The user's template (see module docstring) off screen: returns RGB image, the visible parts of the 12 box edges in pixel
    coordinates (list of N x 2 arrays, image rows from the top) and the camera."""
    import pyvista as pv
    Lx, Ly, Lz = L
    c, eye, d = camera(L, fov, elev, az)
    W, H = size_px
    p = pv.Plotter(off_screen=True, window_size=(int(W), int(H)), lighting="none")
    p.set_background("white")
    ext = max(3 * max(L), 4 * d)            # template: 3 max(L); at 1.42:1 and long boxes the plane ends were in view
    floor = pv.Plane(center=(Lx / 2, Ly / 2, 0), direction=(0, 0, 1), i_size=ext, j_size=ext)
    wall = pv.Plane(center=(Lx / 2, Ly + wall_gap, Lz / 2), direction=(0, -1, 0), i_size=ext, j_size=ext)
    p.add_mesh(floor, color="white", ambient=0.3, diffuse=0.8)
    p.add_mesh(wall, color="white", ambient=0.3, diffuse=0.8)
    for m, kw in meshes:
        p.add_mesh(m, **kw)
    le = np.radians(light_elev)
    p.add_light(pv.Light(position=tuple(c + 10 * d * np.array([0, -np.cos(le), np.sin(le)])), focal_point=tuple(c),
                         light_type="scene light", positional=False, intensity=1.0))
    p.enable_shadows()
    res = int(min(SHADOW_RES_MAX, SHADOW_RES * ext / (3 * max(L))))   # the larger planes spread the shadow map: keep texels per nm
    p.renderer._render_passes._shadow_map_pass.GetShadowMapBakerPass().SetResolution(res)
    p.camera_position = [tuple(eye), tuple(c), (0, 0, 1)]
    p.camera.view_angle = fov
    img = p.screenshot(return_img=True, transparent_background=False)
    depth = p.get_image_depth(fill_value=np.inf)          # negative distance along the view axis
    ren = p.renderer
    view = (c - eye) / np.linalg.norm(c - eye)
    segs = []
    for a, b in box_edges(L):
        t = np.linspace(0, 1, 600)
        P = a[None] + t[:, None] * (b - a)[None]
        xy, vis = [], []
        for q in P:
            ren.SetWorldPoint(q[0], q[1], q[2], 1.0)
            ren.WorldToDisplay()
            x, y, _ = ren.GetDisplayPoint()
            col, row = x, H - y                                # image rows from the top
            ci, ri = int(np.clip(round(col), 0, W - 1)), int(np.clip(round(row - 0.5), 0, H - 1))
            dist = float((q - eye) @ view)
            surf = -float(depth[ri, ci])
            xy.append((col, row))
            vis.append(not np.isfinite(surf) or dist <= surf + EDGE_DEPTH_TOL * d)
        xy, vis = np.array(xy), np.array(vis)
        start = None
        for i, v in enumerate(np.r_[vis, False]):
            if v and start is None:
                start = i
            elif not v and start is not None:
                if i - start > 1:
                    segs.append(xy[start:i])
                start = None
    p.close()
    return img, segs, {"centre": c.tolist(), "eye": eye.tolist(), "distance": d, "fov_deg": fov, "elev_deg": elev, "az_deg": az}


def render_figure(L, lines, path, width_key="half", ratio=1.0, radius=None, color=FIBRIL_COLOR, supersample=2):
    """3D network in the user's perspective as PNG (600 dpi at the printed width): fibril tubes (radius D13_FIBRIL_D_NM / 2 unless
    given), box edges 0.8 pt. lines in plot coordinates (plot_coords). Returns camera info."""
    radius = 0.5 * C.D13_FIBRIL_D_NM if radius is None else radius
    Wi = width_in(width_key)
    Hi = Wi / ratio
    Wp, Hp = int(round(Wi * 600)), int(round(Hi * 600))
    mesh = tubes_polydata(lines, radius)
    img, segs, cam = render3d(L, [(mesh, dict(color=color, smooth_shading=True, ambient=0.25, diffuse=0.8, specular=0.15))],
                              (supersample * Wp, supersample * Hp))
    with style():
        fig = plt.figure(figsize=(Wi, Hi))
        fig.set_layout_engine("none")
        ax = fig.add_axes([0, 0, 1, 1])
        ax.imshow(img, interpolation="lanczos", extent=(-0.5, img.shape[1] - 0.5, img.shape[0] - 0.5, -0.5))
        for s in segs:
            ax.plot(s[:, 0], s[:, 1], color="black", lw=EDGE_PT, solid_capstyle="round")
        ax.set_xlim(-0.5, img.shape[1] - 0.5)
        ax.set_ylim(img.shape[0] - 0.5, -0.5)
        ax.set_axis_off()
        save_png(fig, path)
    return cam | {"box_nm": [float(v) for v in L], "tube_radius_nm": radius, "pixels": [Wp, Hp], "visible_edge_pieces": len(segs)}
