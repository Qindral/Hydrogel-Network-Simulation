"""
Segmented SEM crops: pixels, centre lines and the fixed pixel geometry of every rod.

Input (read-only): the four crops in RECON_CROP_DIR carry the segmentation as ImageJ overlay
polylines; the pixel values are read from the original RECON_ORIGINAL at the crop position,
because the crops are exact copies of it except for 189 pixels of a burned-in ROI line in
crop 1 (value 63406), which the original does not have.

Coordinates. ImageJ polylines use pixel-corner coordinates, the centre of pixel i lies at
i + 0.5, so array coordinate = ROI coordinate - 0.5. Lengths of the model are in nm.

Geometry per rod and pixel (fixed in iteration 1, the XY centre line is not fitted):
  s   arc length of the closest centre-line point (nm), clamped to the rod
  d   signed perpendicular distance to the centre line (nm)
  u0, u1  axial distance to the start / end of the rod (nm, negative beyond the end)
An end closer than RECON_BORDER_PX to the crop border leaves the crop; the polyline is
extended outwards there by RECON_EXTEND_PX so that no end taper appears inside the crop.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import roifile
import tifffile
from scipy.interpolate import CubicSpline
from scipy.spatial import cKDTree

from .. import config as C


@dataclass
class Rod:
    name: str                     # "<crop>-R<roi index>"
    roi_index: int
    vertices_px: np.ndarray       # polyline vertices (x, y), array coordinates
    line_px: np.ndarray           # resampled centre line inside the crop (x, y)
    length_nm: float              # length inside the crop
    leaves: tuple                 # (start, end) leaves the crop
    n_knots: int
    knots_s_nm: np.ndarray
    # pixel geometry over the whole crop, flattened (h * w)
    s_nm: np.ndarray = field(repr=False, default=None)
    d_nm: np.ndarray = field(repr=False, default=None)
    u0_nm: np.ndarray = field(repr=False, default=None)
    u1_nm: np.ndarray = field(repr=False, default=None)
    basis: np.ndarray = field(repr=False, default=None)        # z(pixel) = basis @ knots
    basis_line: np.ndarray = field(repr=False, default=None)   # z on s_line_nm
    s_line_nm: np.ndarray = field(repr=False, default=None)
    curv_basis: np.ndarray = field(repr=False, default=None)   # z'' on a fine grid
    curv_ds_nm: float = 0.0
    pix: np.ndarray = field(repr=False, default=None)          # flat pixel index of the entries (None: all pixels)


@dataclass
class Crop:
    index: int
    name: str
    image: np.ndarray             # float counts, from the original
    origin: tuple                 # (x, y) in the original
    rods: list
    valid: np.ndarray             # pixels used by the score (bool, h x w)
    burned_px: int                # pixels of the burned-in line in the crop file (not used)

    @property
    def shape(self):
        return self.image.shape


def crop_files():
    return {int(p.stem.split("-")[-1]): p for p in sorted(C.RECON_CROP_DIR.glob("*.tif"))}


def read_polylines(path):
    """Unique overlay polylines (ImageJ stores the active ROI a second time)."""
    out, seen = [], set()
    for k, r in enumerate(roifile.roiread(path)):
        xy = np.asarray(r.coordinates(), float) - 0.5
        key = tuple(np.round(xy, 3).ravel())
        if key in seen:
            continue
        seen.add(key)
        out.append((k, xy))
    return out


def resample(xy, step):
    seg = np.hypot(*np.diff(xy, axis=0).T)
    keep = np.concatenate([[True], seg > 1e-9])
    xy = xy[keep]
    s = np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(xy, axis=0).T))])
    n = max(int(np.ceil(s[-1] / step)), 1)
    t = np.linspace(0.0, s[-1], n + 1)
    return np.column_stack([np.interp(t, s, xy[:, 0]), np.interp(t, s, xy[:, 1])])


def _leaves(p, shape, tol):
    h, w = shape
    return p[0] < tol - 0.5 or p[1] < tol - 0.5 or p[0] > w - 0.5 - tol or p[1] > h - 0.5 - tol


def knot_count(length_nm):
    for limit, k in C.RECON_KNOTS_BY_LENGTH_NM:
        if length_nm < limit:
            return k
    raise ValueError(length_nm)


def spline_basis(knots, s, deriv=0):
    """Basis of z(s): natural cubic spline through the knot values (linear for 2 knots).
    s outside the knot range is clamped (z constant beyond the crop)."""
    s = np.clip(s, knots[0], knots[-1])
    K = len(knots)
    if K == 2:
        t = (s - knots[0]) / (knots[1] - knots[0])
        return np.column_stack([1 - t, t]) if deriv == 0 else np.zeros((s.size, 2))
    eye = np.eye(K)
    cs = CubicSpline(knots, eye, bc_type="natural", axis=0)
    return cs(s, deriv)


def pixel_geometry(line_nm, s_line, shape, pixel_nm):
    """s, d, u0, u1 (nm) of every pixel centre relative to a dense polyline."""
    h, w = shape
    jj, ii = np.mgrid[0:h, 0:w]
    p = np.column_stack([ii.ravel(), jj.ravel()]).astype(float) * pixel_nm
    tan = np.gradient(line_nm, axis=0)
    tan /= np.linalg.norm(tan, axis=1, keepdims=True)
    _, k = cKDTree(line_nm).query(p)
    rel = p - line_nm[k]
    d = tan[k, 0] * rel[:, 1] - tan[k, 1] * rel[:, 0]
    a = tan[k, 0] * rel[:, 0] + tan[k, 1] * rel[:, 1]       # axial residual at the closest vertex
    s = s_line[k] + a
    L = s_line[-1]
    return np.clip(s, 0, L), d, s, L - s


def pixel_geometry_window(line_nm, s_line, shape, pixel_nm, window_nm):
    """As pixel_geometry, but only for pixels within window_nm of the line (bounding box first):
    returns s, d, u0, u1 and the flat pixel index of each entry."""
    h, w = shape
    lo = np.floor((line_nm.min(0) - window_nm) / pixel_nm).astype(int)
    hi = np.ceil((line_nm.max(0) + window_nm) / pixel_nm).astype(int)
    i0, j0 = max(lo[0], 0), max(lo[1], 0)
    i1, j1 = min(hi[0], w - 1), min(hi[1], h - 1)
    jj, ii = np.mgrid[j0:j1 + 1, i0:i1 + 1]
    p = np.column_stack([ii.ravel(), jj.ravel()]).astype(float) * pixel_nm
    tan = np.gradient(line_nm, axis=0)
    tan /= np.linalg.norm(tan, axis=1, keepdims=True)
    dist, k = cKDTree(line_nm).query(p)
    keep = dist < window_nm
    p, k = p[keep], k[keep]
    rel = p - line_nm[k]
    d = tan[k, 0] * rel[:, 1] - tan[k, 1] * rel[:, 0]
    a = tan[k, 0] * rel[:, 0] + tan[k, 1] * rel[:, 1]
    s = s_line[k] + a
    L = s_line[-1]
    pix = (jj.ravel()[keep] * w + ii.ravel()[keep]).astype(np.int64)
    return np.clip(s, 0, L), d, s, L - s, pix


def build_rod(crop_index, roi_index, xy, shape, pixel_nm, window_nm=None, n_knots=None):
    """n_knots: override of knot_count (long fibres, recon/fibres_iter.py)."""
    tol = C.RECON_BORDER_PX
    leaves = (_leaves(xy[0], shape, tol), _leaves(xy[-1], shape, tol))
    inside = resample(xy, C.RECON_RESAMPLE_PX)
    length_px = float(np.sum(np.hypot(*np.diff(inside, axis=0).T)))
    full = inside
    if leaves[0]:
        t = inside[0] - inside[min(8, len(inside) - 1)]
        t /= np.linalg.norm(t)
        full = np.vstack([inside[0] + np.outer(np.linspace(C.RECON_EXTEND_PX, 0, 65)[:-1], t), full])
    if leaves[1]:
        t = inside[-1] - inside[max(-9, -len(inside))]
        t /= np.linalg.norm(t)
        full = np.vstack([full, inside[-1] + np.outer(np.linspace(0, C.RECON_EXTEND_PX, 65)[1:], t)])
    full_nm = full * pixel_nm
    s_full = np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(full_nm, axis=0).T))])
    s_in0 = C.RECON_EXTEND_PX * pixel_nm if leaves[0] else 0.0
    length_nm = length_px * pixel_nm
    n_knots = knot_count(length_nm) if n_knots is None else int(n_knots)
    knots = np.linspace(s_in0, s_in0 + length_nm, n_knots)
    if window_nm is None:
        s, d, u0, u1 = pixel_geometry(full_nm, s_full, shape, pixel_nm)
        pix = None
    else:
        s, d, u0, u1, pix = pixel_geometry_window(full_nm, s_full, shape, pixel_nm, window_nm)
    s_line = np.linspace(knots[0], knots[-1], max(int(length_px * 2), 2))
    fine = np.linspace(knots[0], knots[-1], 401)
    return Rod(name=f"{crop_index}-R{roi_index}", roi_index=roi_index, vertices_px=xy, line_px=inside,
               length_nm=length_nm, leaves=leaves, n_knots=n_knots, knots_s_nm=knots,
               s_nm=s, d_nm=d, u0_nm=u0, u1_nm=u1, basis=spline_basis(knots, s),
               basis_line=spline_basis(knots, s_line), s_line_nm=s_line,
               curv_basis=spline_basis(knots, fine, deriv=2), curv_ds_nm=float(fine[1] - fine[0]), pix=pix)


def original_image():
    with tifffile.TiffFile(C.RECON_ORIGINAL) as t:
        im = t.asarray()
        px = float(t.fei_metadata["Scan"]["PixelWidth"]) * 1e9
    if not np.isclose(px, C.RECON_PIXEL_NM, rtol=1e-5):
        raise ValueError(f"pixel size of the original {px} nm differs from config {C.RECON_PIXEL_NM}")
    return im


def load_crop(index, original=None, rois=None):
    """Crop `index` with all its rods, or only the ROI indices in `rois`. Pixels within
    the window of a rod that is not fitted are excluded from the score (stage 4a)."""
    path = crop_files()[index]
    raw = tifffile.imread(path)
    original = original_image() if original is None else original
    x0, y0 = C.RECON_CROP_ORIGIN[index]
    h, w = raw.shape
    image = original[y0:y0 + h, x0:x0 + w]
    differ = raw != image
    if np.any(raw[differ] != original.max()):
        raise ValueError(f"crop {index} differs from the original outside the burned-in line")
    px = C.RECON_PIXEL_NM
    rods, skipped = [], []
    for k, xy in read_polylines(path):
        rod = build_rod(index, k, xy, raw.shape, px)
        (rods if rois is None or k in rois else skipped).append(rod)
    valid = np.ones(raw.shape, bool)
    m = C.RECON_MASK_OTHER_NM
    for rod in skipped:
        near = (np.abs(rod.d_nm) < m) & (rod.u0_nm > -m) & (rod.u1_nm > -m)
        valid &= ~near.reshape(raw.shape)
    return Crop(index=index, name=path.stem, image=image.astype(float), origin=(x0, y0), rods=rods,
                valid=valid, burned_px=int(differ.sum()))


def select_isolated_rods(crop, n=2):
    """The n rods (with >= RECON_SELECT_MIN_KNOTS knots) of a crop with the largest isolated
    length: length times the fraction of their profile region not within one fibril diameter
    + 2 nm of another rod (used for stage 4a)."""
    r0 = 0.5 * C.FIBRIL_DIAMETER_MEAN_NM
    regions = [(np.abs(r.d_nm) < C.RECON_PROFILE_HALF_NM) & (r.u0_nm >= 0) & (r.u1_nm >= 0) for r in crop.rods]
    near = [(np.abs(r.d_nm) < 2 * r0 + 2.0) & (r.u0_nm > -2 * r0) & (r.u1_nm > -2 * r0) for r in crop.rods]
    score = []
    for k, rod in enumerate(crop.rods):
        if rod.n_knots < C.RECON_SELECT_MIN_KNOTS:
            score.append(0.0)
            continue
        others = np.zeros_like(regions[k])
        for j in range(len(crop.rods)):
            if j != k:
                others |= near[j]
        free = 1.0 - (regions[k] & others).sum() / max(regions[k].sum(), 1)
        score.append(rod.length_nm * free)
    order = np.argsort(score)[::-1]
    return [crop.rods[k].roi_index for k in order[:n]], dict(zip([r.roi_index for r in crop.rods], score))
