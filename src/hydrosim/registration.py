"""
Registration of SEM images of the same site at different magnifications and comparison of their reconstructed centre lines
in one frame (user, 2026-11-20, docs/task_sem_resolution_diffusion.md).

Frames: an image frame is (x right, y down) in nm, pixel (row i, column j) at (j a, i a) for the pixel size a. The map from the
frame of a finer image F (pixel a) to the frame of a coarser image G (pixel b) is p_G = o + k p_F (no rotation: same scan rotation
and stage rotation in the metadata); k is the relative calibration of the two magnifications (1 = nominal pixel sizes).

locate()   F is resampled onto the pixel grid of G for each scale k of a small search list (Gaussian prefilter against aliasing,
           explicit pixel-centre bookkeeping, no rounding of the scale), both images are high-pass filtered (Gaussian background
           of width highpass_nm removed) and normalised, and the central part of F is found in G by normalised cross-correlation
           (skimage.feature.match_template); the peak is refined to sub-pixel by a parabola through its neighbours.
           Distinctness = peak / best correlation outside a disk of radius max(3, template side / 4) coarse pixels around the
           peak (the best competing position).
compose()  pairwise maps along a chain of images -> map from the frame of the finest image to every other frame.
to_frame() resample an image into the pixel grid of the reference frame (for overlays).
nearest()  distance of densely resampled points of polyline set A to the nearest point of set B (KD tree).
projected_pore_mask()  pixels of a window farther than r from every centre line (top view of all lines), the geometric pore of
           a reconstruction; HyPoPy measures it as any binary pore image.
"""
from __future__ import annotations

import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree


def resample(image, s):
    """Image on a grid with pixel 1 / s times the input pixel: output pixel j samples input coordinate (j + 0.5) / s - 0.5
    (pixel centres), after a Gaussian prefilter of sigma (1 / s - 1) / 2 input pixels for s < 1. Output shape floor(n s)."""
    image = np.asarray(image, float)
    if s <= 0:
        raise ValueError(f"scale must be > 0, got {s}")
    src = ndimage.gaussian_filter(image, 0.5 * (1.0 / s - 1.0)) if s < 1 else image
    ny, nx = (int(np.floor(n * s)) for n in image.shape)
    yy = (np.arange(ny) + 0.5) / s - 0.5
    xx = (np.arange(nx) + 0.5) / s - 0.5
    Y, X = np.meshgrid(yy, xx, indexing="ij")
    return ndimage.map_coordinates(src, [Y, X], order=1, mode="nearest")


def normalised(image, sigma_px):
    """High-pass (Gaussian background of sigma_px removed), zero mean, unit standard deviation."""
    image = np.asarray(image, float)
    out = image - ndimage.gaussian_filter(image, sigma_px)
    return (out - out.mean()) / out.std()


def _parabola(r, i, j):
    """Sub-pixel offset of the maximum at (i, j) of the map r (parabola per axis; 0 at the border)."""
    def one(a, b, c):
        den = a - 2 * b + c
        return 0.0 if den >= 0 else 0.5 * (a - c) / den
    di = one(r[i - 1, j], r[i, j], r[i + 1, j]) if 0 < i < r.shape[0] - 1 else 0.0
    dj = one(r[i, j - 1], r[i, j], r[i, j + 1]) if 0 < j < r.shape[1] - 1 else 0.0
    return di, dj


def locate(fine, a_nm, coarse, b_nm, highpass_nm, template_fraction, scales=(0.0,)):
    """Map p_coarse = o + k p_fine of a finer image inside a coarser one. scales: relative corrections k - 1 searched.
    Returns dict o_nm (x, y), k, ncc, distinctness, the table of all scales and the template size in coarse pixels."""
    from skimage.feature import match_template
    G = normalised(coarse, highpass_nm / b_nm)
    rows = []
    for dk in scales:
        k = 1.0 + float(dk)
        s = k * a_nm / b_nm
        T = normalised(resample(fine, s), highpass_nm / b_nm)
        h, w = T.shape
        ch, cw = int(round(h * template_fraction)), int(round(w * template_fraction))
        cy, cx = (h - ch) // 2, (w - cw) // 2
        t = T[cy:cy + ch, cx:cx + cw]
        if t.shape[0] >= G.shape[0] or t.shape[1] >= G.shape[1]:
            raise ValueError(f"template {t.shape} not smaller than the coarse image {G.shape}")
        r = match_template(G, t)
        i, j = np.unravel_index(int(np.argmax(r)), r.shape)
        di, dj = _parabola(r, i, j)
        # template pixel jj <-> fine nm ((jj + 0.5) / s - 0.5) a; coarse pixel x <-> coarse nm x b; p_c = o + k p_f
        ox = (j + dj - cx - 0.5) * b_nm + 0.5 * k * a_nm
        oy = (i + di - cy - 0.5) * b_nm + 0.5 * k * a_nm
        ex = max(3.0, 0.25 * min(ch, cw))                               # exclusion radius around the peak (coarse px)
        ii, jj = np.ogrid[0:r.shape[0], 0:r.shape[1]]
        rival = float(np.max(np.where((ii - i) ** 2 + (jj - j) ** 2 > ex ** 2, r, -np.inf)))
        rows.append({"k": k, "o_nm": [float(ox), float(oy)], "ncc": float(r[i, j]), "rival_ncc": rival,
                     "distinctness": float(r[i, j] / rival) if rival > 0 else float("inf"), "template_px": [int(ch), int(cw)]})
    best = max(rows, key=lambda q: q["ncc"])
    return best | {"scales": rows}


def compose(maps):
    """maps[i] = (o_i, k_i) from frame i to frame i + 1 (finest = frame 0). Returns [(O, K)] from frame 0 to every frame
    (frame 0 itself: (0, 1))."""
    out = [(np.zeros(2), 1.0)]
    for o, k in maps:
        O, K = out[-1]
        out.append((np.asarray(o, float) + k * O, k * K))
    return out


def to_frame(image, px_nm, O, K, shape, ref_px_nm):
    """Image (pixel px_nm, frame X) resampled onto the pixel grid (shape, ref_px_nm) of the reference frame, p_X = O + K p_ref."""
    i, j = np.mgrid[0:shape[0], 0:shape[1]].astype(float)
    x = (O[0] + K * j * ref_px_nm) / px_nm
    y = (O[1] + K * i * ref_px_nm) / px_nm
    return ndimage.map_coordinates(np.asarray(image, float), [y, x], order=1, mode="constant", cval=np.nan)


def dense_points(lines, step):
    """Points every <= step along a list of polylines (n, d) and the length each point stands for."""
    pts, wts = [], []
    dim = np.asarray(lines[0]).shape[1] if len(lines) else 2
    for P in lines:
        P = np.asarray(P, float)
        if len(P) < 2:
            continue
        seg = np.diff(P, axis=0)
        L = np.linalg.norm(seg, axis=1)
        for p0, v, l in zip(P[:-1], seg, L):
            n = max(int(np.ceil(l / step)), 1)
            t = (np.arange(n) + 0.5) / n
            pts.append(p0 + t[:, None] * v)
            wts.append(np.full(n, l / n))
    if not pts:
        return np.zeros((0, dim)), np.zeros(0)
    return np.vstack(pts), np.concatenate(wts)


def nearest(A_pts, B_pts):
    """Distance of every point of A to the nearest point of B and its index (inf / -1 if B is empty)."""
    if len(B_pts) == 0:
        return np.full(len(A_pts), np.inf), np.full(len(A_pts), -1)
    d, j = cKDTree(B_pts).query(A_pts, workers=-1)
    return d, j


def covered_fraction(dist, weights, tolerances):
    """Length fraction of A within each tolerance of B."""
    w = weights.sum()
    return [float(weights[dist <= t].sum() / w) if w > 0 else float("nan") for t in tolerances]


def projected_pore_mask(lines_xy, window, h, radius):
    """Pore = pixels of the window ((x0, y0), (x1, y1), nm) on grid h farther than radius from every centre line (x, y in nm)."""
    (x0, y0), (x1, y1) = window
    nx, ny = int(round((x1 - x0) / h)), int(round((y1 - y0) / h))
    solid = np.zeros((ny, nx), bool)
    pts, _ = dense_points([np.asarray(P, float)[:, :2] for P in lines_xy], 0.25 * h)
    if len(pts):
        j = np.floor((pts[:, 0] - x0) / h).astype(int)
        i = np.floor((pts[:, 1] - y0) / h).astype(int)
        ok = (i >= 0) & (i < ny) & (j >= 0) & (j < nx)
        solid[i[ok], j[ok]] = True
    if not solid.any():
        return np.ones((ny, nx), bool)
    return ndimage.distance_transform_edt(~solid) * h > radius
