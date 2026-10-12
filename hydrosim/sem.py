"""
Simulated SEM image of a cross-section through the network (CPT sample, 350k x class).

Geometry. The block is cut at height z0; everything above z0 is removed. The beam looks
along -z. For every pixel (orthographic ray through the pixel centre) the first solid
surface below the cut is found exactly from the sphere union of the network:
  sphere chord at the ray  [zc - w, zc + w],  w = sqrt(r^2 - rho^2)
  chord entirely below z0  -> surface hit at depth z0 - (zc + w), normal tilt cos = w / r
  chord crossing z0        -> the fibril is cut: flat cut face at depth 0, cos = 1
  chord entirely above z0  -> removed by the cut
Nearer fibrils hide deeper ones (overlap), because only the first hit counts.

Signal (secondary electrons). Brightness falls with depth and is exactly zero below the
visible depth (decided by user, 2026-10-12: 33 nm, three fibril layers; nothing deeper
carries any brightness information):
  S = (1 - depth / D_vis)^gamma * min(1 / cos(tilt), SEC_MAX)       for depth < D_vis
  S = 0                                                              otherwise
The 1 / cos term is the topographic edge contrast of SE imaging (Reimer, Scanning
Electron Microscopy, 1998, ch. 4): flanks seen at glancing angle are brighter, which
produces the bright fibril rims. The image is then blurred with a Gaussian probe
(sigma calibrated against the reference images), mapped to the 16-bit range of the
reference images and given signal-dependent Gaussian noise var = a + b * I with a, b
measured on the reference images.

Ground truth per pixel, from the same ray cast:
  through pore ("Durchstichpore")   no solid within the visible depth
  top-layer pore                    no solid within SEM_TOP_LAYER_DEPTH_NM
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numba import njit
from scipy import ndimage as ndi

from . import config as C
from .network import Network, min_image


@dataclass
class DepthMap:
    depth: np.ndarray        # first-hit depth below the cut (nm), inf if none within D_vis
    cos_tilt: np.ndarray     # cos of the angle between surface normal and beam (1 on cut faces)
    z0: float
    pixel_nm: float


@njit(cache=True)
def _cast_kernel(x, y, r, zr, pixel_nm, h, w, visible_depth, depth, cos_t):
    for s in range(x.size):
        rc = r[s]
        i0 = max(int(np.floor((x[s] - rc) / pixel_nm - 0.5)), 0)
        i1 = min(int(np.ceil((x[s] + rc) / pixel_nm - 0.5)), w - 1)
        j0 = max(int(np.floor((y[s] - rc) / pixel_nm - 0.5)), 0)
        j1 = min(int(np.ceil((y[s] + rc) / pixel_nm - 0.5)), h - 1)
        for j in range(j0, j1 + 1):
            dy = (j + 0.5) * pixel_nm - y[s]
            for i in range(i0, i1 + 1):
                dx = (i + 0.5) * pixel_nm - x[s]
                rho2 = dx * dx + dy * dy
                if rho2 >= rc * rc:
                    continue
                wch = np.sqrt(rc * rc - rho2)
                if zr[s] - wch >= 0.0:
                    continue                      # chord entirely above the cut: removed
                top = zr[s] + wch
                if top <= 0.0:
                    d, c = -top, wch / rc         # surface below the cut
                else:
                    d, c = 0.0, 1.0               # fibril cut: flat cut face
                if d < visible_depth and d < depth[j, i]:
                    depth[j, i] = d
                    cos_t[j, i] = c


def cast_depth(net: Network, z0: float, pixel_nm=C.SEM_PIXEL_NM, shape=C.SEM_SHAPE,
               visible_depth=C.SEM_VISIBLE_DEPTH_NM) -> DepthMap:
    box = net.box
    h, w = shape
    fov = np.array([w * pixel_nm, h * pixel_nm])
    if np.any(fov > box[:2]):
        raise ValueError(f"field of view {fov} nm larger than the periodic block {box[:2]} nm")
    centres, rad = net.spheres()
    zrel = min_image(centres[:, 2] - z0, box[2])
    keep = (zrel - rad < 0) & (zrel + rad > -visible_depth)
    c, r, zr = centres[keep], rad[keep], zrel[keep]
    rmax = float(rad.max())
    xs, ys, rs, zs = [], [], [], []
    for sx in (-box[0], 0.0, box[0]):
        for sy in (-box[1], 0.0, box[1]):
            x, y = c[:, 0] + sx, c[:, 1] + sy
            m = (x + r > 0) & (x - r < fov[0]) & (y + r > 0) & (y - r < fov[1])
            xs.append(x[m]); ys.append(y[m]); rs.append(r[m]); zs.append(zr[m])
    depth = np.full((h, w), np.inf)
    cos_t = np.ones((h, w))
    _cast_kernel(*(np.concatenate(a).astype(np.float64) for a in (xs, ys, rs, zs)),
                 float(pixel_nm), h, w, float(visible_depth), depth, cos_t)
    return DepthMap(depth, cos_t, float(z0), float(pixel_nm))


def signal(dm: DepthMap, visible_depth=C.SEM_VISIBLE_DEPTH_NM, gamma=C.SEM_DEPTH_EXPONENT,
           sec_max=C.SEM_EDGE_SEC_MAX):
    """Noise-free SE signal before the probe blur; exactly 0 below the visible depth."""
    s = np.zeros_like(dm.depth)
    hit = np.isfinite(dm.depth) & (dm.depth < visible_depth)
    sec = np.minimum(1.0 / np.maximum(dm.cos_tilt[hit], 1e-12), sec_max)
    s[hit] = (1.0 - dm.depth[hit] / visible_depth) ** gamma * sec
    return s


def truth_masks(dm: DepthMap, visible_depth=C.SEM_VISIBLE_DEPTH_NM, top_depth=C.SEM_TOP_LAYER_DEPTH_NM):
    """Ground-truth pore masks of the two threshold categories."""
    return {"through": ~(dm.depth < visible_depth), "top_layer": ~(dm.depth <= top_depth)}


@dataclass
class Appearance:
    """Detector model, calibrated against the reference images."""
    psf_sigma_px: float
    black: float              # counts at S = 0 after blur
    gain: float               # counts per unit signal
    noise_a: float            # noise variance offset (counts^2)
    noise_b: float            # noise variance per count above zero (counts)


def _acf_shape(image, max_lag):
    im = image.astype(float) - image.mean()
    f = np.fft.rfft2(im)
    c = np.fft.irfft2(f * np.conj(f), s=im.shape)
    rho = 0.5 * (c[0, :max_lag + 1] + c[:max_lag + 1, 0])
    return rho[1:] / rho[1]


def calibrate_appearance(signals, ref_table, ref_acfs, max_lag=8, sigmas=np.arange(0.5, 10.01, 0.1)):
    """Probe blur from the autocorrelation shape (lags 1..max_lag, unaffected by white noise),
    intensity mapping from the smoothed 1st / 99th percentiles, noise from var = a + b I.
    All reference values are medians over the reference images."""
    ref_shape = np.median(ref_acfs[:, 1:max_lag + 1] / ref_acfs[:, [1]], axis=0)
    cost = []
    for s in sigmas:
        sims = [_acf_shape(ndi.gaussian_filter(sig, s, mode="reflect"), max_lag) for sig in signals]
        cost.append(float(np.sum((np.mean(sims, axis=0) - ref_shape) ** 2)))
    psf = float(sigmas[int(np.argmin(cost))])
    blurred = np.concatenate([ndi.gaussian_filter(sig, psf, mode="reflect").ravel() for sig in signals])
    s1, s99 = np.percentile(ndi.gaussian_filter(blurred, 0), [1, 99])
    p1, p99 = np.median(ref_table["app_p1_smooth"]), np.median(ref_table["app_p99_smooth"])
    gain = (p99 - p1) / (s99 - s1)
    black = p1 - gain * s1
    app = Appearance(psf, float(black), float(gain), float(np.median(ref_table["app_noise_a"])),
                     float(np.median(ref_table["app_noise_b"])))
    return app, {"sigmas": sigmas, "cost": np.asarray(cost), "ref_shape": ref_shape}


def form_image(s, app: Appearance, rng):
    """Probe blur, linear detector, signal-dependent Gaussian noise, 16-bit."""
    blurred = ndi.gaussian_filter(s, app.psf_sigma_px, mode="reflect")
    mean = app.black + app.gain * blurred
    var = app.noise_a + app.noise_b * np.maximum(mean, 0.0)
    img = mean + rng.normal(size=s.shape) * np.sqrt(var)
    return np.clip(np.rint(img), 0, 65535).astype(np.uint16), mean
