"""
Rendered view of the artificial 500 nm cube (user, 2026-12-14: "köntnest du den künstlichen würfel rendern mit einer scale bar. zeige ihn
mit einem schatten und einem drop shadow. in einem 1 zu 1.42 Format und speichere ihn als pdf"; then: "einen Würfel dort hinausschneiden,
der die Hälfte groß ist ... Fibrillen, die über die Hälfte im Würfel sind, dürfen hinausragen und andere nicht hinein ... Scalebar näher
zum Würfel ... im Querformat"; "der Würfel darf ein Quader sein von der Länge 400 Nanometer und der Tiefe 200 Nanometer und von
der Höhe 300 Nanometer"; "Die Fibrillen sollen aber noch etwas glatter sein und der Würfel soll noch etwas zentrierter in der
Bildmitte liegen. Vielleicht nicht ganz so schräg"). Display only: no quantity is changed.

  selection  default: the centred box SUB_BOX_NM (x length, y depth, z height); fibrils cut into PIECE_NM pieces, a piece drawn whole if more than half
             of it lies inside (lines_in_box); --ganz: the whole periodic box, lines split where they wrap;

  geometry   centre lines of the worm-like cube network (C.WUERFEL_OUT/lam<lambda>/network.pkl, scripts/netzwerke/wuerfel_500nm.py),
             resampled every STEP_NM and smoothed with a Gaussian of SMOOTH_NM (display only); every fibril ONE closed tube mesh of its
             own radius (net.radii, 5 nm) with Phong normals (hydrosim.tube_render; user decision 2026-12-14: closed tubes, never
             chains of spheres or capsules, for final PNG and PDF images);
  camera     orthographic, turned AZIM_DEG about the vertical and looking down ELEV_DEG, the box centre in the image middle;
             image 1 : ASPECT, landscape (default) or portrait;
  shadow     on the fibrils: soft sun (8 jittered directions, shadow maps) and ambient occlusion from render_varianten.AO_DIRS directions;
  drop       an invisible floor FLOOR_GAP_NM below the cube receives the cast shadow of the sun and the ambient occlusion of the cube
             (sky directions steeper than AO_FLOOR_MIN_ELEV only: contact shadow, no haze far from the cube);
  shadow     the darkening is blurred in the image (DROP_BLUR_NM) and multiplied onto the white background, the floor itself stays white;
  scale bar  SCALEBAR_NM under the left cube corner, BAR_GAP_NM below the lowest fibril; valid in the image plane (orthographic camera: no perspective, edges of the cube that are not parallel to the
             image plane appear shortened);
  output     C.WUERFEL_OUT/Render/wuerfel_render_lam<lambda>_<quader_XxYxZ|ganz>_<quer|hoch>.pdf (raster, >= 600 dpi) and a PNG of the same resolution.

Run from file: scripts/netzwerke/wuerfel_render.py [--lam 1.0] [--px 2400] [--format quer|hoch] [--ganz] [--breite-cm W]
"""
import argparse
import pickle
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402
import torch  # noqa: E402
from PIL import Image  # noqa: E402
from scipy.ndimage import gaussian_filter  # noqa: E402

from hydrosim import config as C  # noqa: E402
from hydrosim import plotting as PL  # noqa: E402
from hydrosim import tube_render as TR  # noqa: E402

import render_varianten as RV  # noqa: E402

plt = __import__("matplotlib.pyplot", fromlist=["pyplot"])
OUT = Path(C.WUERFEL_OUT) / "Render"
DEV = RV.DEV
ASPECT = 1.42                     # long / short side (user, 2026-12-14: "1 zu 1.42 Format", landscape: "im Querformat")
STEP_NM = 1.0
SMOOTH_NM = 3.0                   # display smoothing of the centre lines (user, 2026-12-14: "Fibrillen ... noch etwas glatter")
TUBE_SIDES, CAP_RINGS = 32, 8     # closed tube mesh (user decision 2026-12-14: tubes, never chains of spheres)
AZIM_DEG, ELEV_DEG = 20.0, 22.0   # camera (user, 2026-12-14: "nicht ganz so schräg"; before 35 / 28)
MARGIN = 1.04
SUN_ELEV, SUN_AZIM, SUN_SOFT = 55.0, 160.0, 4.0
FLOOR_GAP_NM = 0.0
DROP_BLUR_NM = 10.0
DROP_STRENGTH = 0.55
AO_FLOOR = 0.15
AO_FLOOR_MIN_ELEV = 60.0         # floor occlusion only from sky directions steeper than this (no haze far away)
SCALEBAR_NM = 100.0
BAR_GAP_NM, BAR_TEXT_NM = 30.0, 12.0  # scale bar this far below the lowest fibril; room for the bar below its anchor
SUB_BOX_NM = (400.0, 200.0, 300.0)  # user, 2026-12-14: "ein Quader ... Länge 400 Nanometer und der Tiefe 200 Nanometer und von der
                                     # Höhe 300 Nanometer" (x = length, y = depth, z = height; centred in the periodic box)
PIECE_NM = 100.0                  # PROPOSED: a fibril counts as "more than half in the cube" per 100 nm piece of its contour (50: 92 %,
                                  # 100: 86 %, 200: 76 % of the exactly cut length inside; sticking out at most 22 / 40 / 74 nm)
MATERIAL = dict(base=(0.78, 0.78, 0.76), rough=0.55, metal=0.0, ambient=0.32, sun=2.6, ao=1.0)


def resample(seg):  # noqa: D103
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(seg, axis=0), axis=1))])
    t = np.unique(np.r_[np.arange(0, s[-1], STEP_NM), s[-1]])
    return np.column_stack([np.interp(t, s, seg[:, i]) for i in range(3)])


def lines_in_box(net, size=None, piece_nm=None):
    """Lines to draw, their radii and the drawn box [lo, hi] (3-vectors). size None: the whole periodic box, lines wrapped into it and
    split where they wrap. size (x, y, z edges): the centred box of that size; every fibril is cut into pieces of piece_nm contour (in its unwrapped form),
    each piece placed at the periodic image of its centroid, and a piece is drawn whole (it may stick out) if more than half of its
    contour lies inside the cube, otherwise not at all; consecutive drawn pieces of a fibril are joined again (no cut at the faces)."""
    L = float(net.box[0])
    out, rad = [], []
    if size is None:
        for k, l_ in enumerate(net.lines):
            l_ = np.mod(np.asarray(l_, float), L)
            jumps = np.flatnonzero(np.linalg.norm(np.diff(l_, axis=0), axis=1) > 0.5 * L)
            for seg in np.split(l_, jumps + 1):
                if len(seg) >= 2:
                    out.append(resample(seg))
                    rad.append(float(net.radii[k]))
        return out, rad, np.zeros(3), np.full(3, L)
    size = np.asarray(size, float)
    a, b = 0.5 * (L - size), 0.5 * (L + size)
    for k, l_ in enumerate(net.lines):
        l_ = np.asarray(l_, float)
        s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(l_, axis=0), axis=1))])
        idx = np.floor(s / piece_nm).astype(int)
        run, run_shift = None, None
        for j in range(idx.max() + 1):
            sel = np.flatnonzero(idx == j)
            sel = np.r_[sel, sel[-1] + 1] if sel[-1] + 1 < len(l_) else sel          # share the end point with the next piece
            p = l_[sel]
            shift = np.floor(p.mean(0) / L) * L
            p = p - shift
            seg = np.linalg.norm(np.diff(p, axis=0), axis=1)
            m = 0.5 * (p[1:] + p[:-1])
            keep = len(p) >= 2 and seg[np.all((m >= a) & (m <= b), 1)].sum() > 0.5 * seg.sum()
            if keep and run is not None and np.array_equal(shift, run_shift):
                run = np.vstack([run, p[1:]])
                continue
            if run is not None:
                out.append(resample(run))
                rad.append(float(net.radii[k]))
            run, run_shift = (p, shift) if keep else (None, None)
        if run is not None:
            out.append(resample(run))
            rad.append(float(net.radii[k]))
    return out, rad, a, b


def camera_rotation():
    """World (z down = gravity, the floor is below the cube at large z) to camera (x right, y down in the image, w along the rays)."""
    return RV.rot_x(-(90.0 - ELEV_DEG)) @ RV.rot_z(AZIM_DEG)


def scene(net, width_px, ss, size=None, piece_nm=None, aspect=ASPECT):
    lines, rad, a, b = lines_in_box(net, size, piece_nm)
    lines = [TR.smooth_line(q, SMOOTH_NM, STEP_NM) for q in lines]
    L = b - a
    r = max(rad)
    V, Nn, F, fid = TR.mesh_from_lines(lines, rad, TUBE_SIDES, CAP_RINGS)
    centre = 0.5 * (a + b)
    Rm = camera_rotation()
    plane_z = max(b[2], float(V[:, 2].max())) + FLOOR_GAP_NM                 # below every fibril that sticks out
    # bounds: box corners, their shadow on the floor, the fibrils and the scale bar below the box; the box centre in the image middle
    corners = np.array([[x, y, z] for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2])], float)
    d = RV.sun_dir(SUN_ELEV, SUN_AZIM)
    t = (plane_z - corners[:, 2]) / (-d[2])
    shadow = corners - t[:, None] * d
    fib = (V - centre) @ Rm.T
    pts = (np.vstack([corners, shadow]) - centre) @ Rm.T
    bar_x = float(pts[:8, 0].min())                                       # scale bar: under the left box corner,
    bar_y = float(fib[:, 1].max()) + BAR_GAP_NM                           # just below the lowest fibril
    pts = np.vstack([pts[:, :2], fib[:, :2], [[bar_x, bar_y + BAR_TEXT_NM]]])
    half = np.abs(pts).max(0) + 2 * DROP_BLUR_NM                          # symmetric about the box centre (camera origin)
    width_nm = max(2 * half[0] * MARGIN, 2 * half[1] * MARGIN / aspect)
    height_nm = width_nm * aspect
    nx = width_px * ss
    g = width_nm / nx
    ny = int(round(height_nm / g / ss)) * ss
    grid = TR.Grid(-0.5 * width_nm, -0.5 * ny * g, g, nx, ny)
    tt = lambda v: torch.tensor(v, dtype=torch.float32, device=DEV)  # noqa: E731
    Vw, Nw = tt(V), tt(Nn)
    return dict(Vw=Vw, Nw=Nw, F=torch.tensor(F, dtype=torch.long, device=DEV), Vc=(Vw - tt(centre)) @ tt(Rm).T, Nc=Nw @ tt(Rm).T,
                centre=tt(centre), Rm=tt(Rm), grid=grid, plane_z=plane_z, r=r, L=L, n_fib=len(lines), n_tri=len(F), bar=(bar_x, bar_y),
                length_um=float(sum(np.linalg.norm(np.diff(q, axis=0), axis=1).sum() for q in lines)) * 1e-3)


def render(sc, ss):
    grid, Rm, c, m = sc["grid"], sc["Rm"], sc["centre"], MATERIAL
    V = -(torch.tensor([0.0, 0.0, 1.0], device=DEV) @ Rm)
    L0 = RV.sun_dir(SUN_ELEV, SUN_AZIM)
    rng = np.random.default_rng(1)
    suns = []
    for _ in range(8):
        d = L0 + np.radians(SUN_SOFT) * rng.normal(size=3)
        d /= np.linalg.norm(d)
        suns.append((torch.tensor(d, dtype=torch.float32, device=DEV), TR.ShadowMap(-d, sc["Vw"], sc["Nw"], sc["F"], c, 0.3)))
    aos = [(torch.tensor(d, dtype=torch.float32, device=DEV), TR.ShadowMap(-d, sc["Vw"], sc["Nw"], sc["F"], c, 0.8))
           for d in RV.fib_dirs(RV.AO_DIRS)]

    def sun_vis(Pw):
        return sum(sm.lit(Pw, pcf=2) for _, sm in suns) / len(suns)

    def ao_term(Pw, n, floor):
        occ = torch.zeros(Pw.shape[:-1], device=DEV)
        wsum = torch.zeros_like(occ)
        for d, sm in aos:
            wgt = (n * d).sum(-1).clamp(min=0)
            if floor and -d[2] < np.sin(np.radians(AO_FLOOR_MIN_ELEV)):
                continue                                                         # floor: only steep sky (contact shadow)
            vis = torch.zeros_like(occ) if d[2] > 0 else sm.lit(Pw, bias=1.0)   # below the floor: blocked
            occ += wgt * vis
            wsum += wgt
        return occ / wsum.clamp(min=1e-6)

    # fibrils: closed tubes (hydrosim.tube_render), Phong normals
    depth, owner = TR.rasterize(sc["Vc"], sc["Nc"], sc["F"], grid)
    P, n = TR.surface(depth, owner, grid, sc["Vc"], sc["Nc"], sc["F"])
    hit = owner >= 0
    Pw, nw = P @ Rm + c, n @ Rm
    base = torch.tensor(m["base"], device=DEV).expand_as(Pw)
    col = torch.zeros_like(Pw)
    for d, sm in suns:
        col += RV.ggx(nw, V.expand_as(nw), d.expand_as(nw), base, m["rough"], m["metal"]) * sm.lit(Pw, pcf=2)[..., None]
    col = col / len(suns) * m["sun"]
    col += m["ambient"] * (ao_term(Pw, nw, False) ** m["ao"])[..., None] * base
    fib = RV.tone(col)
    # floor: shadow only (drop shadow), blurred in the image
    Pp, _ = RV.plane_hit(sc)
    up = torch.tensor([0.0, 0.0, -1.0], device=DEV).expand_as(Pp)
    dark = DROP_STRENGTH * (1 - sun_vis(Pp)) + AO_FLOOR * (1 - ao_term(Pp, up, True))
    dark = gaussian_filter(dark.clamp(0, 1).cpu().numpy(), DROP_BLUR_NM / grid.g)
    bgc = torch.tensor(1 - np.clip(dark, 0, 0.9), dtype=torch.float32, device=DEV)[..., None].expand(grid.ny, grid.nx, 3)
    img = torch.where(hit[..., None], fib, bgc)
    img = img.view(grid.ny // ss, ss, grid.nx // ss, ss, 3).mean((1, 3))
    return (img.cpu().numpy() * 255 + 0.5).astype(np.uint8), grid.g * ss


def save(img, g_out, lam, breite_cm, sc, ss, tag=""):
    OUT.mkdir(parents=True, exist_ok=True)
    stem = OUT / f"wuerfel_render_lam{lam:g}{tag}"
    h, w = img.shape[:2]
    w_in = breite_cm / 2.54
    with PL.style():
        fig = plt.figure(figsize=(w_in, w_in * h / w), layout="none")
        ax = fig.add_axes([0, 0, 1, 1])
        ax.imshow(img, interpolation="none")
        ax.set_axis_off()
        n_px = SCALEBAR_NM / g_out
        gr = sc["grid"]
        x0 = (sc["bar"][0] - gr.x0) / (gr.g * ss)
        y0 = (sc["bar"][1] - gr.y0) / (gr.g * ss)
        bh = 0.006 * max(h, w)
        ax.add_patch(plt.Rectangle((x0, y0), n_px, bh, color="black", lw=0))
        ax.text(x0 + n_px / 2, y0 + bh + 0.006 * max(h, w), f"{SCALEBAR_NM:g} nm", ha="center", va="top", fontsize=8, color="black")
        dpi = max(600, int(round(w / w_in)))                           # the full rendered resolution, at least 600 dpi
        fig.savefig(stem.with_suffix(".pdf"), dpi=dpi)
        fig.savefig(stem.with_suffix(".png"), dpi=dpi)
        plt.close(fig)
    return stem.with_suffix(".pdf")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lam", type=float, default=1.0)
    ap.add_argument("--px", type=int, default=3400, help="image width in pixels (3400 = 608 dpi at 14.2 cm)")
    ap.add_argument("--ss", type=int, default=2, help="supersampling per axis")
    ap.add_argument("--breite-cm", type=float, default=None, help="figure width (default 14.2 cm landscape, 10 cm portrait)")
    ap.add_argument("--format", choices=("quer", "hoch"), default="quer")
    ap.add_argument("--ganz", action="store_true", help="the whole 500 nm box instead of the centred box SUB_BOX_NM")
    ap.add_argument("--zusatz", default="", help="suffix of the file name (e.g. for a preview while the PDF is open elsewhere)")
    a = ap.parse_args()
    aspect = 1 / ASPECT if a.format == "quer" else ASPECT
    breite = a.breite_cm or (14.2 if a.format == "quer" else 10.0)
    size = None if a.ganz else SUB_BOX_NM
    torch.backends.cuda.matmul.allow_tf32 = False
    net = pickle.load(open(Path(C.WUERFEL_OUT) / f"lam{a.lam:.6f}" / "network.pkl", "rb"))
    sc = scene(net, a.px, a.ss, size, PIECE_NM, aspect)
    print(f"cube lambda {a.lam:g}: box {' x '.join(f'{v:.0f}' for v in sc['L'])} nm, {sc['n_fib']} pieces, {sc['n_tri']} triangles, "
          f"{sc['length_um']:.1f} um fibril, image {sc['grid'].nx // a.ss} x {sc['grid'].ny // a.ss} px, {sc['grid'].g * a.ss:.3f} nm/px, device {DEV}", flush=True)
    img, g_out = render(sc, a.ss)
    tag = ("_ganz" if a.ganz else "_quader_" + "x".join(f"{v:g}" for v in SUB_BOX_NM)) + f"_{a.format}{a.zusatz}"
    print(save(img, g_out, a.lam, breite, sc, a.ss, tag))


if __name__ == "__main__":
    main()
