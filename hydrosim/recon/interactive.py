"""
Post-processing of one reconstructed SEM image (result folder of pipeline.run_image) for the interactive tool
scripts/1_reconstruction/sem_interactive.py: fibril thickness, fibril length, depth scale and the 3D pore size,
all without refitting the image.

Depth: the reconstruction gives depth = (z - z_top) c, c from the X crossings at the fibril thickness d_ref
(report_batch.rod_depth_lines). c, every depth and D_vis are proportional to the assumed thickness d; z_factor is a
free factor on top (user setting): depth(d, z_factor) = depth_ref d / d_ref z_factor.
Fibril length: rods are joined end to end with fibrils.link (the rule of the pipeline, link distance free, 0 = no
joining; the depth test runs in fit units as in the pipeline); a joined fibril is one polyline through its rods and
the gap between two rods is bridged by a straight piece, which counts as fibre in the 3D model and the pore
analysis. A chain longer than the maximum length is split between rods (a single rod is never cut); fibrils shorter
than the minimum length are left out.
Pores: pores3d.analyse on the central window (as pores3d.rods_3d), tube radius d / 2. With link 0, minimum
length 0, d = d_ref and z_factor 1 the result equals sem_rod_pores3d.py.

Resolution profiles: unit_scale k = 1 for CPT images. For lyophilised images (strands of LYO_STRAND_THICKNESS_NM) the
image is reconstructed in model units with pixel size / k, k = LYO_STRAND_THICKNESS_NM / RECON_FIBRIL_THICKNESS_NM, so
that a strand plays the role of the 9 nm fibril and every length parameter of the CPT method scales with it
(reconstruct(); k stored in profile.json of the result folder). Recon holds real units (pixel size, depths x k); the
pore analysis runs in model units and its lengths are scaled back by k.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from types import SimpleNamespace

import numpy as np

from .. import config as C

PORE_LENGTH_KEYS = ("lt_mean_nm", "lt_median_nm", "lt_p10_nm", "lt_p90_nm", "largest_sphere_nm", "free_distance_mean_nm", "h_nm")


@dataclass
class Recon:
    lines_px: list                  # vertices (x, y) of every kept rod, array coordinates in px
    depth_nm: list                  # depth below the top layer at the vertices, at d = d_ref_nm
    shape: tuple                    # image (rows, columns)
    pixel_nm: float                 # real pixel size
    D_vis_nm: float                 # visible depth at d = d_ref_nm
    nm_per_fit_unit: float = 1.0    # depth_nm / fit-unit depth (c f k), for the depth test of the joining rule
    summary: dict = field(default_factory=dict)
    unit_scale: float = 1.0         # k: real length / model length (1 = CPT)

    @classmethod
    def load(cls, img_dir):
        from .report_batch import rod_depth_lines
        img_dir = Path(img_dir)
        rl, s = rod_depth_lines(img_dir)
        prof = img_dir / "profile.json"
        k = float(json.loads(prof.read_text(encoding="utf-8"))["unit_scale"]) if prof.exists() else 1.0
        f = C.RECON_FIBRIL_THICKNESS_NM / (s.get("thickness_assumed_nm") or s["thickness_nm"])
        return cls([np.asarray(v, float) for v, _, _ in rl], [np.asarray(d, float) * k for _, d, _ in rl],
                   tuple(s["shape"]), float(s["pixel_nm"]) * k, float(s["visible_depth_nm"]) * f * k,
                   float(s["scale_c"]) * f * k, s, k)

    @property
    def size_nm(self):
        return self.shape[1] * self.pixel_nm, self.shape[0] * self.pixel_nm

    @property
    def d_ref_nm(self):
        return C.RECON_FIBRIL_THICKNESS_NM * self.unit_scale


def reconstruct(path, out_dir, unit_scale=1.0, log=print, pixel_nm=None):
    """pipeline.run_array of one image file in model units (pixel size / unit_scale); writes profile.json.
    pixel_nm: real pixel size for images without calibration (pipeline.load_image)."""
    from . import pipeline
    image, meta = pipeline.load_image(path, pixel_nm=pixel_nm)
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "profile.json").write_text(json.dumps({"unit_scale": unit_scale, "pixel_nm_real": meta["pixel_nm"],
                                                      "file": str(path)}, indent=1), encoding="utf-8")
    return pipeline.run_array(image, {**meta, "pixel_nm": meta["pixel_nm"] / unit_scale}, out_dir, log=log, path=path)


def depth_factor(d_nm, z_factor, d_ref_nm=None):
    return d_nm / (C.RECON_FIBRIL_THICKNESS_NM if d_ref_nm is None else d_ref_nm) * z_factor


def fibrils(rec, link_nm):
    """Chains of rods [(rod index, reversed), ...]; link_nm <= 0: every rod alone."""
    if link_nm <= 0:
        return [[(k, False)] for k in range(len(rec.lines_px))]
    from . import fibrils as FB, pipeline
    from .data import resample
    pipeline.set_pixel_size(rec.pixel_nm / rec.unit_scale)
    rods = [SimpleNamespace(line_px=resample(v, C.RECON_RESAMPLE_PX)) for v in rec.lines_px]
    z = [d[[0, -1]] / rec.nm_per_fit_unit for d in rec.depth_nm]
    sd = np.full(len(rods), C.RECON_FULL_SYS_SD_NM)
    fib, _, _ = FB.link(rods, z, sd, link_px=link_nm / rec.pixel_nm)
    return fib


def _length(p):
    return float(np.sum(np.linalg.norm(np.diff(p, axis=0), axis=1)))


def polylines(rec, fibs, factor, max_len_nm=None):
    """One (N x 3) polyline in nm (x, y, depth x factor) per fibril and its 3D length; chains longer than
    max_len_nm are split between rods."""
    out, lengths = [], []

    def close(parts):
        p = np.vstack(parts)
        out.append(p)
        lengths.append(_length(p))
    for fib in fibs:
        parts, L = [], 0.0
        for k, rev in fib:
            p = np.column_stack([rec.lines_px[k] * rec.pixel_nm, rec.depth_nm[k] * factor])
            p = p[::-1] if rev else p
            step = _length(np.vstack([parts[-1][-1:], p])) if parts else _length(p)
            if parts and max_len_nm is not None and L + step > max_len_nm:
                close(parts)
                parts, L = [p], _length(p)
            else:
                parts.append(p)
                L += step
        close(parts)
    return out, np.array(lengths)


def pores(rec, lines, factor, d_nm, window_nm=None, h=None):
    """3D pore size of the fibrils `lines` (from polylines, real nm) in the central window; pores3d.analyse in model
    units (window_nm and h in model units, defaults RECON_PORES_WINDOW_NM, RECON_PORES_H_NM), lengths returned in nm."""
    from . import pores3d as P3
    k = rec.unit_scale
    window_nm = C.RECON_PORES_WINDOW_NM if window_nm is None else window_nm
    W, H = (v / k for v in rec.size_nm)
    Lx, Ly = min(W, window_nm), min(H, window_nm)
    x0, y0 = 0.5 * (W - Lx), 0.5 * (H - Ly)
    reach = C.RECON_FIBRIL_THICKNESS_NM
    rods = []
    for p in lines:
        q = p / k - [x0, y0, 0.0]
        inside = (q[:, 0] > -reach) & (q[:, 0] < Lx + reach) & (q[:, 1] > -reach) & (q[:, 1] < Ly + reach)
        if inside.sum() >= 2:
            rods.append(q)
    r = P3.analyse(rods, Lx, Ly, rec.D_vis_nm * factor / k, h=h, radius=0.5 * d_nm / k)
    for key in PORE_LENGTH_KEYS:
        r[key] *= k
    r["hist_edges"] = [e * k for e in r["hist_edges"]]
    r.update({"window_nm": [Lx * k, Ly * k], "D_vis_nm": rec.D_vis_nm * factor, "fibril_thickness_nm": d_nm,
              "n_lines": len(rods), "unit_scale": k})
    return r
