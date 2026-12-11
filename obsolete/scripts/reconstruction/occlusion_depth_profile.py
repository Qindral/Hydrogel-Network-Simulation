"""
Fibre volume fraction over depth of the occlusion reconstructions of all 20 mg/mL CPT images, and an HTML page that shows the
fibres as cylinders in 3D with a movable cutting plane (user, 2026-12-02: "mir scheint, dass die Fasertiefe etwas ungleichmäßig
ist - oben verdichten sich die Fasern, und weiter unten sind sie sehr tief ... render in einer html Seite die Fasern als Zylinder
und gebe bei Z die Menge des volumetrischen Faseranteils, indem immer Scheiben aus den Zylindern geschnitten werden").

Input: OCC_OUT/batch/<image>/rods_z.json of scripts/reconstruction/occlusion_batch.py (read only). Only the rod parts inside the
image field enter (occlusion_batch.in_field), depth z = a - lam ln s (OCC_Z_MAP), as in the batch.
phi(z): cylinders of radius OCC_TUBE_RADIUS_NM around the centre lines, voxelised over the whole field on the grid
RECON_PORES_H_NM (pores3d.slab_field); phi(z) = solid share of the voxel slice at depth z (slices of thickness RECON_PORES_H_NM;
the face voxels of the grid, which slab_field sets as walls, are left out).
Uniformity: z50, z90, z99 = depth above which 50, 90, 99 % of the fibre volume lie; for fibres spread evenly over 0..z99 the
ratio z50 / z99 would be about 0.5.
The page draws the centre lines with a point every 2 nm (display only) and cuts the slice it shows in the browser from these
cylinders; its area share is a check of the voxel curve.

Output: OCC_OUT/batch/tiefenprofil/ (faservolumen_tiefe.html, phi_z.csv, stats.csv) and a copy of the page in
OUTPUT_ROOT/HTML_Seiten (local copy, user 2026-10-13).
Run:  .venv\\Scripts\\python.exe scripts\\reconstruction\\occlusion_depth_profile.py [--only NAME ...] [--html-name NN_name.html]
"""
from __future__ import annotations

import argparse
import base64
import csv
import importlib.util
import json
import shutil
import sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from pathlib import Path

import numpy as np

from hydrosim import config as C
from hydrosim.recon import pores3d as P3

_spec = importlib.util.spec_from_file_location("occlusion_batch", Path(__file__).with_name("occlusion_batch.py"))
OB = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(OB)

OUT = OB.OUT / "tiefenprofil"
DISPLAY_STEP_NM = 2.0          # display only: centre-line points of the page every 2 nm


def rods_in_field(f):
    d = json.loads(f.read_text(encoding="utf-8"))
    px = float(d["meta"]["pixel_nm"])
    obs = np.load(f.parent / "observed.npy", mmap_mode="r")
    W, H = obs.shape[1] * px, obs.shape[0] * px
    parts = OB.in_field([{k: np.asarray(r[k], float) for k in ("x_nm", "y_nm", "s")} for r in d["rods"]], W, H)
    xyz = [np.column_stack([p["x_nm"], p["y_nm"], OB.z_of_s(p["s"])]) for p in parts]
    return xyz, W, H, px


def profile(xyz, W, H):
    h, r = C.RECON_PORES_H_NM, C.OCC_TUBE_RADIUS_NM
    zmax = float(max(q[:, 2].max() for q in xyz))
    F, zc = P3.slab_field(xyz, W, H, zmax + r, h, r, z_top_pad=r)
    solid = F[1:-1, 1:-1, :] <= 0
    phi = solid.mean(axis=(0, 1))
    zc, phi = zc[1:-1], phi[1:-1]
    cum = np.cumsum(phi) / phi.sum()
    zq = {q: float(np.interp(q, cum, zc)) for q in (0.5, 0.9, 0.99)}
    st = {"z50_nm": zq[0.5], "z90_nm": zq[0.9], "z99_nm": zq[0.99], "z50_over_z99": zq[0.5] / zq[0.99],
          "phi_max": float(phi.max()), "z_phi_max_nm": float(zc[np.argmax(phi)]), "phi_mean_0_z99": float(phi[zc <= zq[0.99]].mean()),
          "share_top15_nm": float(phi[zc <= 15].sum() / phi.sum()), "z_max_nm": zmax, "solid_total": float(solid.mean())}
    return zc, phi, st


def floor_image(obs, width=800):
    """Measured field as a JPEG data URI (display only: floor of the 3D view, as HTML page 01)."""
    import io
    from PIL import Image
    a = np.clip(obs / max(np.percentile(obs, 99.8), 1e-9), 0, 1) * 255
    im = Image.fromarray(a.astype(np.uint8))
    if im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, format="JPEG", quality=80)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def display_points(xyz):
    lens, flat = [], []
    for q in xyz:
        a = np.r_[0, np.cumsum(np.hypot(*np.diff(q[:, :2], axis=0).T))]
        t = np.unique(np.r_[np.arange(0, a[-1], DISPLAY_STEP_NM), a[-1]])
        p = np.column_stack([np.interp(t, a, q[:, i]) for i in range(3)])
        if len(p) >= 2:
            lens.append(len(p))
            flat.append(p)
    arr = np.round(np.clip(np.concatenate(flat), -3000, 3000) * 10).astype("<i2")     # int16 in 0.1 nm
    return lens, base64.b64encode(arr.tobytes()).decode("ascii")


def main():
    ap = argparse.ArgumentParser(description="fibre volume fraction over depth + 3D cylinder page")
    ap.add_argument("--only", nargs="*", default=None)
    ap.add_argument("--html-name", default="29_faservolumen_tiefe.html", help="name of the local copy in OUTPUT_ROOT/HTML_Seiten")
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    files = [f for f in sorted(OB.OUT.glob("*/rods_z.json")) if args.only is None or f.parent.name in args.only]
    data, stats, rows = [], [], []
    for f in files:
        name = f.parent.name
        xyz, W, H, px = rods_in_field(f)
        zc, phi, st = profile(xyz, W, H)
        lens, b64 = display_points(xyz)
        summ = json.loads((f.parent / "summary.json").read_text(encoding="utf-8"))
        st = {"image": name, "pixel_nm": px, "chi2_per_pix": summ["chi2_per_pix"], **st}
        stats.append(st)
        rows += [{"image": name, "z_nm": float(z), "phi": float(p)} for z, p in zip(zc, phi)]
        data.append({"name": name, "px": px, "W": W, "H": H, "lens": lens, "xyz": b64, "floor": floor_image(np.load(f.parent / "observed.npy")),
                     "z": np.round(zc, 2).tolist(), "phi": np.round(phi, 5).tolist(), "st": st})
        print(f"{name}: z50 {st['z50_nm']:.1f}, z90 {st['z90_nm']:.1f}, z99 {st['z99_nm']:.1f} nm, z50/z99 {st['z50_over_z99']:.2f}, "
              f"phi max {st['phi_max']:.3f} at {st['z_phi_max_nm']:.0f} nm, top 15 nm {100 * st['share_top15_nm']:.0f} %", flush=True)
    for f in sorted((OUT / "extra").glob("*.json")) if args.only is None else []:
        # comparison networks of image 013 written by examples/Methodenteil_Bilder/tiefenprofil_v1_vergleich.py (V1, other laws)
        e = json.loads(f.read_text(encoding="utf-8"))
        xyz = [np.asarray(q, float) for q in e["xyz"] if len(q) >= 2]
        zc, phi, st = profile(xyz, e["W"], e["H"])
        lens, b64 = display_points(xyz)
        st = {"image": e["name"], "pixel_nm": e["pixel_nm"], "chi2_per_pix": e["chi2_per_pix"], **st}
        stats.append(st)
        rows += [{"image": e["name"], "z_nm": float(z), "phi": float(p)} for z, p in zip(zc, phi)]
        o13 = OB.OUT / "20mg_50nm_500kx_013" / "observed.npy"                # the comparison networks are all of image 013
        data.append({"name": e["name"], "px": e["pixel_nm"], "W": e["W"], "H": e["H"], "lens": lens, "xyz": b64,
                     "floor": floor_image(np.load(o13)) if o13.exists() else None,
                     "z": np.round(zc, 2).tolist(), "phi": np.round(phi, 5).tolist(), "st": st, "extra": True})
        print(f"{e['name']}: z50 {st['z50_nm']:.1f}, z99 {st['z99_nm']:.1f} nm, z50/z99 {st['z50_over_z99']:.2f}", flush=True)
    with open(OUT / "phi_z.csv", "w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(rows[0]))
        wr.writeheader()
        wr.writerows(rows)
    with open(OUT / "stats.csv", "w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(stats[0]))
        wr.writeheader()
        wr.writerows(stats)
    meta = {"r": C.OCC_TUBE_RADIUS_NM, "h": C.RECON_PORES_H_NM, "lam": C.OCC_Z_MAP["lam_nm"], "a": C.OCC_Z_MAP["a_nm"],
            "step": DISPLAY_STEP_NM, "colors": list(OB.COLORS)}
    tpl = Path(__file__).with_name("occlusion_depth_profile_template.html").read_text(encoding="utf-8")
    html = tpl.replace("/*__DATA__*/null", json.dumps(data, separators=(",", ":"))).replace("/*__META__*/null", json.dumps(meta))
    page = OUT / "faservolumen_tiefe.html"
    page.write_text(html, encoding="utf-8")
    copy = Path(C.OUTPUT_ROOT) / "HTML_Seiten" / args.html_name
    if copy.parent.exists():
        shutil.copyfile(page, copy)
    print(f"page {page} ({page.stat().st_size / 1e6:.1f} MB), copy {copy}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
