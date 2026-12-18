"""
Renderer study of the Gauss Simulation of the example crop 350kx_011 (user, 2026-12-13: "Ich möchte kein Stereobild haben, sondern eine
Abwechslung von der Farbe der Fibrillen, von dem Material der Fibrillen, von der Durchsichtigkeit, der Oberflächenrauigkeit, einer
Variante mit einer Grundfläche, auf dem Schatten fällt und so weiter. ... es geht mir um den renderer"). Display only: no quantity of the
reconstruction is changed. Mitsuba 3 / Blender could not be installed here (pip install refused by the permission system), so the
renderer is written here in PyTorch on the GPU:

  geometry   3D centre lines of scripts/netzwerke/beispiel_render_2d.py (C.NET_EXAMPLE_OUT/rods_z.json), smoothed for display
             (beispiel_render_2d.smooth_lines); every fibril a continuous tube of radius OCC_TUBE_RADIUS_NM = union of the capsules of
             its 1 nm segments (exact sphere-swept tube, continuous surface and normal);
  camera     orthographic, the slab tilted TILT_DEG about x and turned AZIM_DEG about the depth axis; every variant the same view;
  casting    exact ray-capsule intersection for all pixels of all segments, batched on the GPU, nearest hit by scatter_reduce(amin);
             SUPERSAMPLE x finer than the output, box-averaged (anti-aliasing);
  material   GGX microfacet specular (roughness, Smith G, Schlick F; metal: F0 = base colour) + Lambert diffuse; optional bump
             relief (sum of random plane waves in 3D, wavelength and amplitude per variant) for a rough surface;
  light      one sun with shadow maps (soft: several jittered directions, 3 x 3 PCF), ambient sky with ambient occlusion from
             AO_DIRS shadow maps over the sphere (a ground plane blocks every direction below it), optional rim light;
  ground     optional plane PLANE_GAP_NM below the deepest fibril, receives shadows and ambient occlusion;
  opacity    depth peeling over fibrils (PEEL_LAYERS front surfaces, each fibril once per pixel), front-to-back compositing with
             alpha rising to 1 at grazing angles (Fresnel); shadows of transparent fibrils let (1 - alpha) of the light through;
  output     filmic tone curve, sRGB gamma; PNG and PDF per variant in C.NET_EXAMPLE_OUT/Render_Varianten, page
             HTML_Seiten/44_render_varianten.html with an entry in 00_Inhaltsverzeichnis.html.

Run from file: scripts/netzwerke/render_varianten.py [--px WIDTH] [--nur NAME ...]
"""
import argparse
import base64
import json
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402
import torch  # noqa: E402
from PIL import Image  # noqa: E402

from hydrosim import config as C  # noqa: E402

import beispiel_render_2d as B2  # noqa: E402

OUT = Path(C.NET_EXAMPLE_OUT) / "Render_Varianten"
PAGE = Path(C.OUTPUT_ROOT) / "HTML_Seiten" / "44_render_varianten.html"
DEV = "cuda" if torch.cuda.is_available() else "cpu"
R_T = float(C.OCC_TUBE_RADIUS_NM)
TILT_DEG, AZIM_DEG = 50.0, 20.0          # camera (display only)
SUPERSAMPLE = 2
AO_DIRS = 48
PEEL_LAYERS = 4
PLANE_GAP_NM = 12.0
BG = (1.0, 1.0, 1.0)

# Variants: (file name, title, description, parameters). Colours linear RGB.
VARIANTS = [
    ("v1_gips_matt", "Gips, matt, weiche Schatten", "Weißes, völlig mattes Material (Rauigkeit 0,9), große weiche Sonne, Grundfläche mit "
     "Schatten und Umgebungsverdeckung. Ruhig, zeigt die Form am klarsten.",
     dict(base=(0.80, 0.79, 0.76), rough=0.9, plane=(0.62, 0.64, 0.66), sun_soft=5.0, ao=1.0)),
    ("v2_kunststoff", "Glänzender Kunststoff", "Petrol, glatte Oberfläche (Rauigkeit 0,25) mit scharfen Glanzlichtern; Grundfläche hell.",
     dict(base=(0.03, 0.20, 0.22), rough=0.25, plane=(0.82, 0.82, 0.80), sun_soft=3.0, ao=1.0)),
    ("v3_metall_gold", "Metall (Gold), gebürstet", "Metallisch (F0 = Goldfarbe, Rauigkeit 0,35): Farbe entsteht nur im Glanz; dunkle "
     "Grundfläche, damit die Reflexe tragen.",
     dict(base=(1.0, 0.70, 0.30), metal=1.0, rough=0.35, plane=(0.10, 0.10, 0.11), sun_soft=3.0, ao=1.0, ambient=0.55)),
    ("v4_glas", "Halbtransparent (Glas-artig)", "Fibrillen zu 30 % deckend, an streifenden Winkeln deckender (Fresnel), glatte Oberfläche; "
     "hintere Fibrillen bleiben sichtbar, Schatten heller.",
     dict(base=(0.55, 0.75, 0.90), rough=0.08, alpha=0.30, plane=(0.88, 0.88, 0.88), sun_soft=3.0, ao=0.6)),
    ("v5_rau_protein", "Raue Oberfläche (Relief)", "Beiges Material mit Relief (Wellenlänge 3 nm, Amplitude 0,45) und Rauigkeit 0,7 – "
     "körnige, organische Oberfläche.",
     dict(base=(0.62, 0.45, 0.28), rough=0.7, bump=(3.0, 0.45), plane=(0.84, 0.83, 0.80), sun_soft=4.0, ao=1.0)),
    ("v6_farbe_je_fibrille", "Farbe je Fibrille, satiniert", "Jede Fibrille eigene Farbe aus einer gedeckten Palette, Rauigkeit 0,45; "
     "einzelne Fibrillen lassen sich verfolgen.",
     dict(base="per_fibril", rough=0.45, plane=(0.86, 0.86, 0.86), sun_soft=4.0, ao=1.0)),
    ("v7_dunkel_kantenlicht", "Dunkler Hintergrund, Kantenlicht", "Ohne Grundfläche auf Schwarz, graues Material, zusätzliches Gegenlicht "
     "für helle Kanten – an SEM-Aufnahmen angelehnt.",
     dict(base=(0.45, 0.45, 0.45), rough=0.5, plane=None, bg=(0.0, 0.0, 0.0), sun_soft=3.0, ao=1.0, rim=1.2, ambient=0.25)),
    ("v8_harter_schatten", "Harte Schatten, flaches Seitenlicht", "Punktförmige Sonne (harte Schattenkanten) unter 30° von der Seite, "
     "weißes Material; betont Höhenunterschiede über lange Schatten.",
     dict(base=(0.80, 0.80, 0.80), rough=0.6, plane=(0.86, 0.86, 0.86), sun_soft=0.0, sun_elev=30.0, ao=0.7)),
]
DEFAULTS = dict(metal=0.0, alpha=1.0, bump=None, bg=BG, rim=0.0, ambient=0.30, sun_elev=58.0, sun_azim=-135.0, sun=2.8)
PALETTE = [(0.55, 0.20, 0.15), (0.15, 0.35, 0.55), (0.60, 0.45, 0.10), (0.20, 0.45, 0.30), (0.45, 0.25, 0.50), (0.65, 0.55, 0.45),
           (0.10, 0.45, 0.50), (0.60, 0.30, 0.35)]


def rot_x(deg):
    a = np.radians(deg)
    return np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]])


def rot_z(deg):
    a = np.radians(deg)
    return np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])


def basis_along(f):
    """Rows e1, e2, f: orthonormal frame whose third axis is the ray direction f."""
    f = f / np.linalg.norm(f)
    a = np.array([1.0, 0.0, 0.0]) if abs(f[0]) < 0.9 else np.array([0.0, 1.0, 0.0])
    e1 = np.cross(f, a)
    e1 /= np.linalg.norm(e1)
    return np.vstack([e1, np.cross(f, e1), f])


# ── ray casting of capsules (rays along +w in the frame of R) ──
class Grid:
    def __init__(self, x0, y0, g, nx, ny):
        self.x0, self.y0, self.g, self.nx, self.ny = x0, y0, g, nx, ny


def cast(A, Bv, fid, grid, r=R_T, prev=None, used=None, batch=None):
    """Nearest entry depth of the capsules (A, B: S x 3 tensors in the frame, rays along +w) per pixel of grid. prev (ny x nx): only hits
    deeper than prev + 1e-3; used (L x ny x nx fibril ids, -1 empty): only fibrils not yet used at that pixel (depth peeling).
    Returns depth (inf = none) and segment index (-1)."""
    g = grid.g
    S = A.shape[0]
    lo = torch.minimum(A[:, :2], Bv[:, :2]) - r
    i0 = torch.floor((lo[:, 0] - grid.x0) / g).long()
    j0 = torch.floor((lo[:, 1] - grid.y0) / g).long()
    span = (torch.maximum(A[:, :2], Bv[:, :2]) - lo + r).max().item()
    wb = int(np.ceil(span / g)) + 2
    if batch is None:
        batch = max(1, int(6e6 // (wb * wb)))
    oy, ox = torch.meshgrid(torch.arange(wb, device=DEV), torch.arange(wb, device=DEV), indexing="ij")
    depth = torch.full((grid.ny * grid.nx,), float("inf"), device=DEV)
    keep = []
    for s0 in range(0, S, batch):
        a, b = A[s0:s0 + batch], Bv[s0:s0 + batch]
        ii = i0[s0:s0 + batch, None, None] + ox[None]
        jj = j0[s0:s0 + batch, None, None] + oy[None]
        X = grid.x0 + (ii.float() + 0.5) * g
        Y = grid.y0 + (jj.float() + 0.5) * g
        ba = b - a
        baba = (ba * ba).sum(1)[:, None, None]
        zo = (torch.minimum(a[:, 2], b[:, 2]) - 4 * r)[:, None, None]
        oax, oay, oaz = X - a[:, 0, None, None], Y - a[:, 1, None, None], zo - a[:, 2, None, None]
        bard = ba[:, 2, None, None]
        baoa = ba[:, 0, None, None] * oax + ba[:, 1, None, None] * oay + bard * oaz
        oaoa = oax * oax + oay * oay + oaz * oaz
        k2 = baba - bard * bard
        k1 = baba * oaz - baoa * bard
        k0 = baba * oaoa - baoa * baoa - r * r * baba
        h = k1 * k1 - k2 * k0
        okc = (h >= 0) & (k2 > 1e-9)
        tc = (-k1 - torch.sqrt(torch.clamp(h, min=0))) / torch.clamp(k2, min=1e-9)
        yv = baoa + tc * bard
        t = torch.where(okc & (yv > 0) & (yv < baba), tc, torch.full_like(tc, float("inf")))
        for P0 in (a, b):
            ocx, ocy, ocz = X - P0[:, 0, None, None], Y - P0[:, 1, None, None], zo - P0[:, 2, None, None]
            hh = ocz * ocz - (ocx * ocx + ocy * ocy + ocz * ocz - r * r)
            ts = -ocz - torch.sqrt(torch.clamp(hh, min=0))
            t = torch.minimum(t, torch.where(hh >= 0, ts, torch.full_like(ts, float("inf"))))
        z = zo + t
        ok = torch.isfinite(z) & (ii >= 0) & (ii < grid.nx) & (jj >= 0) & (jj < grid.ny)
        idx = jj * grid.nx + ii
        sid = torch.arange(s0, s0 + a.shape[0], device=DEV)[:, None, None].expand_as(idx)
        if prev is not None:
            ok &= z > prev.view(-1)[torch.where(ok, idx, 0)] + 1e-3
        if used is not None:
            f = fid[sid]
            for L in range(used.shape[0]):
                ok &= used[L].view(-1)[torch.where(ok, idx, 0)] != f
        idx, z, sid = idx[ok], z[ok], sid[ok]
        depth.scatter_reduce_(0, idx, z, reduce="amin", include_self=True)
        keep.append((idx, z, sid))
    seg = torch.full((grid.ny * grid.nx,), -1, dtype=torch.long, device=DEV)
    for idx, z, sid in keep:
        w = z == depth[idx]
        seg[idx[w]] = sid[w]
    return depth.view(grid.ny, grid.nx), seg.view(grid.ny, grid.nx)


def hit_geometry(depth, seg, grid, A, Bv):
    """Hit point and unit normal (frame coordinates) of every pixel with a hit."""
    ys = grid.y0 + (torch.arange(grid.ny, device=DEV).float() + 0.5) * grid.g
    xs = grid.x0 + (torch.arange(grid.nx, device=DEV).float() + 0.5) * grid.g
    Y, X = torch.meshgrid(ys, xs, indexing="ij")
    P = torch.stack([X, Y, torch.where(torch.isfinite(depth), depth, torch.zeros_like(depth))], -1)
    s = seg.clamp(min=0)
    a, b = A[s], Bv[s]
    ba = b - a
    u = (((P - a) * ba).sum(-1) / (ba * ba).sum(-1).clamp(min=1e-9)).clamp(0, 1)
    n = P - (a + u[..., None] * ba)
    n = n / n.norm(dim=-1, keepdim=True).clamp(min=1e-9)
    return P, n


class ShadowMap:
    """Depth of the nearest tube surface seen from a direction (rays along f) on its own grid."""
    def __init__(self, f, Aw, Bw, fid, centre, g, alpha=1.0):
        self.R = torch.tensor(basis_along(np.asarray(f, float)), dtype=torch.float32, device=DEV)
        self.c = centre
        A = (Aw - centre) @ self.R.T
        Bv = (Bw - centre) @ self.R.T
        lo = torch.minimum(A, Bv).min(0).values - R_T - 1
        hi = torch.maximum(A, Bv).max(0).values + R_T + 1
        nx, ny = int(np.ceil((hi[0] - lo[0]).item() / g)), int(np.ceil((hi[1] - lo[1]).item() / g))
        self.grid = Grid(lo[0].item(), lo[1].item(), g, nx, ny)
        self.depth, _ = cast(A, Bv, fid, self.grid)
        self.alpha = alpha

    def lit(self, Pw, bias=0.4, pcf=1):
        """Fraction of light reaching the world points Pw (... x 3)."""
        q = (Pw - self.c) @ self.R.T
        gi = (q[..., 0] - self.grid.x0) / self.grid.g
        gj = (q[..., 1] - self.grid.y0) / self.grid.g
        acc = torch.zeros(q.shape[:-1], device=DEV)
        n = 0
        for dj in range(-pcf + 1, pcf):
            for di in range(-pcf + 1, pcf):
                i = (gi + di).floor().long()
                j = (gj + dj).floor().long()
                inside = (i >= 0) & (i < self.grid.nx) & (j >= 0) & (j < self.grid.ny)
                d = self.depth[j.clamp(0, self.grid.ny - 1), i.clamp(0, self.grid.nx - 1)]
                occ = inside & (d < q[..., 2] - bias)
                acc += torch.where(occ, 1.0 - self.alpha, 1.0)
                n += 1
        return acc / n


# ── shading ──
def ggx(n, v, l, base, rough, metal):
    h = l + v
    h = h / h.norm(dim=-1, keepdim=True).clamp(min=1e-9)
    nl = (n * l).sum(-1).clamp(min=0)
    nv = (n * v).sum(-1).clamp(min=1e-4)
    nh = (n * h).sum(-1).clamp(min=0)
    vh = (v * h).sum(-1).clamp(min=0)
    a2 = (rough * rough) ** 2
    D = a2 / (np.pi * (nh * nh * (a2 - 1) + 1) ** 2)
    k = (rough + 1) ** 2 / 8
    G = (nl / (nl * (1 - k) + k)) * (nv / (nv * (1 - k) + k))
    F0 = 0.04 * (1 - metal) + base * metal
    F = F0 + (1 - F0) * (1 - vh)[..., None] ** 5
    spec = (D * G / (4 * nl.clamp(min=1e-4) * nv))[..., None] * F
    diff = (1 - F) * (1 - metal) * base / np.pi
    return (diff + spec) * nl[..., None]


def bump(n, Pw, wavelength, amp, seed=5):
    """Normal perturbed by the gradient of a sum of 24 random plane waves (wavelength in nm), projected onto the tangent plane."""
    g = torch.Generator(device="cpu").manual_seed(seed)
    k = torch.randn(24, 3, generator=g)
    k = (k / k.norm(dim=1, keepdim=True) * (2 * np.pi / wavelength) * (0.7 + 0.6 * torch.rand(24, 1, generator=g))).to(DEV)
    ph = (torch.rand(24, generator=g) * 2 * np.pi).to(DEV)
    arg = Pw @ k.T + ph
    grad = (torch.cos(arg)[..., None] * k).sum(-2) / (24 ** 0.5) / (2 * np.pi / wavelength)
    t = grad - (grad * n).sum(-1, keepdim=True) * n
    m = n - amp * t
    return m / m.norm(dim=-1, keepdim=True).clamp(min=1e-9)


def tone(c):
    c = c * 1.0
    c = (c * (2.51 * c + 0.03)) / (c * (2.43 * c + 0.59) + 0.14)            # ACES filmic approximation
    return c.clamp(0, 1) ** (1 / 2.2)


def fib_dirs(n):
    i = np.arange(n) + 0.5
    phi = np.arccos(1 - 2 * i / n)
    th = np.pi * (1 + 5 ** 0.5) * i
    return np.column_stack([np.cos(th) * np.sin(phi), np.sin(th) * np.sin(phi), np.cos(phi)])


def sun_dir(elev, azim):
    """Direction towards the sun in world coordinates (z = depth, so 'up' is -z)."""
    e, a = np.radians(elev), np.radians(azim)
    return np.array([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), -np.sin(e)])


# ── scene ──
def scene(width_px):
    obs, sim, xyz, meta = B2.reconstruct()
    px = meta["pixel_nm"]
    W, H = obs.shape[1] * px, obs.shape[0] * px
    lines = B2.smooth_lines(xyz)
    A = np.vstack([q[:-1] for q in lines])
    Bv = np.vstack([q[1:] for q in lines])
    fid = np.concatenate([np.full(len(q) - 1, k) for k, q in enumerate(lines)])
    zmax = float(max(A[:, 2].max(), Bv[:, 2].max()))
    centre = np.array([W / 2, H / 2, zmax / 2])
    Rm = rot_x(TILT_DEG) @ rot_z(AZIM_DEG)
    t = lambda a: torch.tensor(a, dtype=torch.float32, device=DEV)  # noqa: E731
    Aw, Bw = t(A), t(Bv)
    Ac, Bc = (Aw - t(centre)) @ t(Rm).T, (Bw - t(centre)) @ t(Rm).T
    lo = torch.minimum(Ac, Bc).min(0).values - R_T - 4
    hi = torch.maximum(Ac, Bc).max(0).values + R_T + 4
    g = (hi[0] - lo[0]).item() / (width_px * SUPERSAMPLE)
    ny = int(np.ceil((hi[1] - lo[1]).item() / g))
    grid = Grid(lo[0].item(), lo[1].item(), g, width_px * SUPERSAMPLE, ny - ny % SUPERSAMPLE)
    return dict(Aw=Aw, Bw=Bw, Ac=Ac, Bc=Bc, fid=t(fid).long(), n_fib=len(lines), centre=t(centre), Rm=t(Rm), grid=grid,
                plane_z=zmax + R_T + PLANE_GAP_NM, meta=meta, W=W, H=H, zmax=zmax)


def camera_layers(sc, n_layers):
    grid = sc["grid"]
    layers = []
    used = torch.full((max(n_layers - 1, 1), grid.ny, grid.nx), -1, dtype=torch.long, device=DEV)
    prev = None
    for L in range(n_layers):
        d, s = cast(sc["Ac"], sc["Bc"], sc["fid"], grid, prev=prev, used=used[:L] if L else None)
        if not torch.isfinite(d).any():
            break
        P, n = hit_geometry(d, s, grid, sc["Ac"], sc["Bc"])
        layers.append((d, s, P, n))
        if L < n_layers - 1:
            used[L] = torch.where(s >= 0, sc["fid"][s.clamp(min=0)], torch.full_like(s, -1))
        prev = torch.where(torch.isfinite(d), d, prev if prev is not None else torch.full_like(d, -1e9)) if L == 0 else torch.where(
            torch.isfinite(d), d, prev)
    return layers


def plane_hit(sc):
    """World points of the camera rays on the ground plane (and its camera depth)."""
    grid, Rm, c = sc["grid"], sc["Rm"], sc["centre"]
    p0 = torch.tensor([0.0, 0.0, sc["plane_z"]], device=DEV)
    nw = torch.tensor([0.0, 0.0, -1.0], device=DEV)
    p0c, nc = (p0 - c) @ Rm.T, nw @ Rm.T
    ys = grid.y0 + (torch.arange(grid.ny, device=DEV).float() + 0.5) * grid.g
    xs = grid.x0 + (torch.arange(grid.nx, device=DEV).float() + 0.5) * grid.g
    Y, X = torch.meshgrid(ys, xs, indexing="ij")
    w = ((nc * p0c).sum() - nc[0] * X - nc[1] * Y) / nc[2]
    Pc = torch.stack([X, Y, w], -1)
    return Pc @ Rm + c, w


def render(sc, prm, maps_cache):
    p = {**DEFAULTS, **prm}
    grid, Rm, c = sc["grid"], sc["Rm"], sc["centre"]
    V = -(torch.tensor([0.0, 0.0, 1.0], device=DEV) @ Rm)                       # towards the viewer, world
    alpha = float(p["alpha"])
    has_plane = p["plane"] is not None
    # sun shadow maps (jittered for soft shadows)
    L0 = sun_dir(p["sun_elev"], p["sun_azim"])
    n_s = 1 if p["sun_soft"] <= 0 else 8
    rng = np.random.default_rng(1)
    suns = []
    for k in range(n_s):
        d = L0 if n_s == 1 else L0 + np.radians(p["sun_soft"]) * rng.normal(size=3)
        d = d / np.linalg.norm(d)
        key = ("sun", tuple(np.round(d, 6)), alpha)
        if key not in maps_cache:
            maps_cache[key] = ShadowMap(-d, sc["Aw"], sc["Bw"], sc["fid"], c, 0.25, alpha=alpha)
        suns.append((torch.tensor(d, dtype=torch.float32, device=DEV), maps_cache[key]))
    key = ("ao", alpha)
    if key not in maps_cache:
        maps_cache[key] = [(torch.tensor(d, dtype=torch.float32, device=DEV), ShadowMap(-d, sc["Aw"], sc["Bw"], sc["fid"], c, 0.7, alpha=alpha))
                           for d in fib_dirs(AO_DIRS)]
    ao_maps = maps_cache[key]

    def light(Pw, n, base, rough, metal):
        Ls = torch.zeros(Pw.shape, device=DEV)
        for d, sm in suns:
            vis = sm.lit(Pw, pcf=1 if p["sun_soft"] <= 0 else 2)
            Ls += ggx(n, V.expand_as(n), d.expand_as(n), base, rough, metal) * vis[..., None] * p["sun"]
        Ls /= len(suns)
        occ, wsum = torch.zeros(Pw.shape[:-1], device=DEV), torch.zeros(Pw.shape[:-1], device=DEV)
        for d, sm in ao_maps:
            wgt = (n * d).sum(-1).clamp(min=0)
            vis = sm.lit(Pw, bias=0.8)
            if has_plane and d[2] > 0:                                            # below the plane: blocked
                vis = torch.zeros_like(vis)
            occ += wgt * vis
            wsum += wgt
        ao = (occ / wsum.clamp(min=1e-6)) ** float(p["ao"])
        amb = p["ambient"] * ao[..., None] * (base * (1 - metal) + metal * 0.5 * base)
        out = Ls + amb
        if p["rim"]:
            back = torch.tensor(sun_dir(15.0, p["sun_azim"] + 180.0), dtype=torch.float32, device=DEV)
            out = out + p["rim"] * ggx(n, V.expand_as(n), back.expand_as(n), base, max(rough, 0.3), metal) * 0.5
        return out

    bg = torch.tensor(p["bg"], device=DEV).expand(grid.ny, grid.nx, 3)
    if has_plane:
        Pp, _ = plane_hit(sc)
        npl = torch.tensor([0.0, 0.0, -1.0], device=DEV).expand_as(Pp)
        bgc = light(Pp, npl, torch.tensor(p["plane"], device=DEV).expand_as(Pp), 0.9, 0.0)
    else:
        bgc = bg.clone()
    layers = camera_layers(sc, PEEL_LAYERS if alpha < 1 else 1)
    col = torch.zeros(grid.ny, grid.nx, 3, device=DEV)
    T = torch.ones(grid.ny, grid.nx, device=DEV)
    pal = torch.tensor(PALETTE, device=DEV)
    for d, s, Pc, nc in layers:
        hit = torch.isfinite(d)
        Pw = Pc @ Rm + c
        n = nc @ Rm
        if p["bump"]:
            n = bump(n, Pw, *p["bump"])
        if p["base"] == "per_fibril":
            base = pal[sc["fid"][s.clamp(min=0)] % len(PALETTE)]
        else:
            base = torch.tensor(p["base"], device=DEV).expand_as(Pw)
        cl = light(Pw, n, base, p["rough"], p["metal"])
        if alpha < 1:
            nv = (n * V).sum(-1).clamp(0, 1)
            a = alpha + (1 - alpha) * (0.04 + 0.96 * (1 - nv) ** 5)
        else:
            a = torch.ones_like(T)
        a = torch.where(hit, a, torch.zeros_like(a))
        col += (T * a)[..., None] * cl
        T = T * (1 - a)
    img = col + T[..., None] * bgc
    img = tone(img) if has_plane or p["bg"] != BG else torch.where((T[..., None] > 0.999) & ~has_plane, bg, tone(img))
    k = SUPERSAMPLE
    img = img.view(grid.ny // k, k, grid.nx // k, k, 3).mean((1, 3))
    return (img.cpu().numpy() * 255 + 0.5).astype(np.uint8)


# ── page ──
def write_html(done, sc, secs):
    rows = []
    for name, title, desc, prm in VARIANTS:
        if name not in done:
            continue
        uri = "data:image/png;base64," + base64.b64encode((OUT / f"{name}.png").read_bytes()).decode()
        p = {**DEFAULTS, **prm}
        info = (f"Rauigkeit {p['rough']:g}, Metall {p['metal']:g}, Deckkraft {p['alpha']:g}"
                + (f", Relief λ {p['bump'][0]:g} nm / Amplitude {p['bump'][1]:g}" if p["bump"] else "")
                + (", Grundfläche" if p["plane"] is not None else ", ohne Grundfläche")
                + (f", Sonne {p['sun_elev']:g}° hoch, Weichheit {p['sun_soft']:g}°" if p["sun_soft"] > 0 else f", Sonne {p['sun_elev']:g}° hoch, hart")
                + (", Gegenlicht" if p["rim"] else ""))
        rows.append(f'<figure class="card"><a href="../Netzwerke_Torch_Gauss/{OUT.parent.name}/{OUT.name}/{name}.png"><img src="{uri}" alt="{title}" '
                    f'loading="lazy"></a><figcaption><b>{title}</b><br>{desc}<br><span class="p">{info} · {secs.get(name, 0):.0f} s</span>'
                    "</figcaption></figure>")
    page = f"""<!DOCTYPE html><html lang="de"><head><meta charset="utf-8"><title>44 Renderer-Varianten: Material, Licht, Schatten</title>
<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@500;600&family=Source+Sans+3:wght@400;600&display=swap" rel="stylesheet">
<style>body{{font-family:'Source Sans 3',sans-serif;max-width:1500px;margin:2em auto;padding:0 1.2em;color:#1d2626;background:#f6f8f8;line-height:1.45}}
h1{{font-family:'Barlow Condensed',sans-serif;font-weight:600;font-size:2em;margin-bottom:.2em}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(440px,1fr));gap:1.2em}}
.card{{margin:0;background:#fff;border:1px solid #d5dddd;padding:.5em}}.card img{{width:100%;height:auto;display:block}}
figcaption{{font-size:.92em;margin-top:.4em}}.p{{color:#5b6868;font-size:.9em}}.note{{color:#4b5858}}</style></head><body>
<h1>Renderer-Varianten der Gauss-Rekonstruktion (Beispielbild 350kx_011)</h1>
<p class="note">2026-12-13. Gleiche Szene und Perspektive (orthografisch, {TILT_DEG:g}° gekippt, {AZIM_DEG:g}° gedreht), {sc['n_fib']} Fibrillen als
durchgehende Rohre (r = {R_T:g} nm), nur das Rendering ändert sich: Material (GGX-Mikrofacetten, Kunststoff/Metall), Farbe, Deckkraft
(Depth-Peeling, {PEEL_LAYERS} Schichten), Rauigkeit und Relief, Grundfläche mit Schatten (Shadow-Maps, weiche Sonne aus 8 Richtungen),
Umgebungsverdeckung aus {AO_DIRS} Richtungen, {SUPERSAMPLE}×{SUPERSAMPLE}-Überabtastung. Eigener GPU-Renderer (PyTorch), Skript
<code>scripts/netzwerke/render_varianten.py</code>; Klick auf ein Bild öffnet die volle Auflösung.</p>
<div class="grid">{''.join(rows)}</div></body></html>"""
    PAGE.write_text(page, encoding="utf-8")
    idx = PAGE.parent / "00_Inhaltsverzeichnis.html"
    s = idx.read_text(encoding="utf-8")
    row = (f'<tr><td>2026-12-13</td><td><a href="{PAGE.name}">Renderer-Varianten: Material, Licht, Schatten</a></td><td>Beispielbild '
           f'350kx_011 in {len(rows)} Render-Varianten (Material, Farbe, Transparenz, Rauigkeit, Grundfläche mit Schatten).</td><td>nur lokal</td></tr>')
    pat = re.compile(r'<tr><td>[^<]*</td><td><a href="' + re.escape(PAGE.name) + r'">.*?</tr>', re.S)
    s = pat.sub(lambda m: row, s) if pat.search(s) else s.replace("</tbody></table>", row + "\n</tbody></table>", 1)
    idx.write_text(s, encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--px", type=int, default=1600, help="output width in pixels")
    ap.add_argument("--nur", nargs="*", default=None, help="only these variants (file names)")
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    torch.backends.cuda.matmul.allow_tf32 = False
    sc = scene(args.px)
    print(f"scene: {sc['n_fib']} fibrils, {sc['Aw'].shape[0]} segments, image {sc['grid'].nx // SUPERSAMPLE} x {sc['grid'].ny // SUPERSAMPLE} px, "
          f"device {DEV}", flush=True)
    cache, secs, done = {}, {}, []
    for name, title, desc, prm in VARIANTS:
        if args.nur and name not in args.nur:
            if (OUT / f"{name}.png").exists():
                done.append(name)
            continue
        t0 = time.time()
        img = render(sc, prm, cache)
        im = Image.fromarray(img)
        im.save(OUT / f"{name}.png", optimize=True)
        im.convert("RGB").save(OUT / f"{name}.pdf", "PDF", resolution=300.0)
        secs[name] = time.time() - t0
        done.append(name)
        print(f"  {name}: {secs[name]:.0f} s", flush=True)
        torch.cuda.empty_cache()
    (OUT / "varianten.json").write_text(json.dumps({n: {**DEFAULTS, **p} for n, _, _, p in VARIANTS}, indent=1, default=str), encoding="utf-8")
    write_html(done, sc, secs)
    print(PAGE)


if __name__ == "__main__":
    main()
