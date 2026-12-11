"""
Printed cubes of the SEM-calibrated network PRINT_CUBE_STATE (user, 2026-10-16): edge PRINT_CUBE_EDGE_MM, scaled
(PRINT_CUBE_VARIANTS) so that the mean rod diameter is 5 mm, and so that the mean 3D pore (cavity local thickness of the
analysed cube) is 20 mm. The cube is cut out of the periodic network at PRINT_CUBE_ORIGIN_NM; every fibre, end piece
and contact bridge is a rod of its own diameter (scaled). Parts that the cut separates from the network are dropped
(no floating part), enclosed air pockets filled; surface by marching cubes (hydrosim/printing/printmodel.py), watertight STL.

Pore network of the printed piece (hydrosim/geometry.pore_network on the exact distance field of the network, 1 nm grid,
pores cut by the cube faces left out): pore diameters, throats between neighbouring pores (smallest, quantiles),
coordination, scaled to mm.

Runs from the file; output OUTPUT_ROOT/print_cube_<state>.
"""

# Workflow: Printable geometry and STL export.
# Run from file: scripts/printing/cube_print_pores.py (no command-line arguments).
# Model parameters and result/cache locations remain in hydrosim.config.
from __future__ import annotations

import json
import pickle
import sys
import time
import warnings
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from hydrosim import config as C  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
warnings.filterwarnings("ignore")
OUT = C.OUTPUT_ROOT / f"print_cube_{C.PRINT_CUBE_STATE}"


def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def pieces_in_window(net, lo, hi, margin):
    """Network lines wrapped into the periodic box, split at the box faces, with the periodic images that reach the
    window [lo, hi] (nm) +- margin. Returns [(points N x 3 nm, radius nm)]."""
    from hydrosim.network import resample
    L = np.asarray(net.box, float)
    out = []
    for line, rad in zip(net.lines, net.radii):
        p = np.mod(resample(np.asarray(line, float), 1.0) if len(line) > 2 else np.asarray(line, float), L)
        jump = np.nonzero(np.abs(np.diff(p, axis=0)).max(1) > L.min() / 2)[0] + 1
        for seg in np.split(p, jump):
            if len(seg) < 2:
                continue
            for sx in (-1, 0, 1):
                for sy in (-1, 0, 1):
                    for sz in (-1, 0, 1):
                        q = seg + L * [sx, sy, sz]
                        if (q.max(0) >= np.asarray(lo) - margin).all() and (q.min(0) <= np.asarray(hi) + margin).all():
                            out.append((q, float(rad)))
    return out


def build(net, tag, s, edge_nm, origin, F_nm, t0):
    import cc3d
    import pyvista as pv
    from hydrosim import geometry as G
    from hydrosim.printing import printmodel as PM
    h = C.PRINT_CUBE_GRID_MM
    E = C.PRINT_CUBE_EDGE_MM
    lo, hi = np.asarray(origin), np.asarray(origin) + edge_nm
    pcs = pieces_in_window(net, lo, hi, 8.0)
    g = PM.Grid((-1, -1, -1), (E + 1, E + 1, E + 1), h)
    log(f"{tag}: scale {s:.4f} mm/nm, edge {edge_nm:.1f} nm, {len(pcs)} rod pieces, grid {g.shape}")
    F = g.full(np.inf)
    radii = np.array([r for _, r in pcs]) * s
    bins = np.round(radii / 0.1) * 0.1                              # rods grouped by radius (0.1 mm steps)
    for rb in np.unique(bins):
        lines = [(p - lo) * s for (p, _), b in zip(pcs, bins) if b == rb]
        F = PM.tubes_sdf(g, lines, float(rb), F=F)
    F = np.maximum(F, PM.box_sdf(g, (0, 0, 0), (E, E, E)))          # cut out the cube
    log(f"{tag}: rods ({time.time() - t0:.0f} s)")
    solid = F < 0
    lab = cc3d.connected_components(solid, connectivity=6)
    cnt = np.bincount(lab.ravel())
    cnt[0] = 0
    big = int(np.argmax(cnt))
    loose = np.sort(cnt[(np.arange(len(cnt)) != big) & (cnt > 0)])[::-1]
    F[(lab != big) & solid] = h                                     # loose pieces cut off by the faces are dropped
    del lab, solid
    n_cav = PM.fill_cavities(F, h)
    verts, faces = PM.weld(*PM.surface(F, g))
    del F
    mesh = pv.PolyData(verts, np.column_stack([np.full(len(faces), 3), faces]).ravel())
    shells = int(len(np.unique(mesh.connectivity().cell_data["RegionId"])))
    stl = OUT / f"hydrogel_20mg_{C.PRINT_CUBE_STATE}_cube{E:g}mm_{tag}.stl"
    n = PM.write_stl(stl, verts, faces, f"20 mg/ml C16 hydrogel cube {tag}")
    log(f"{tag}: {len(loose)} loose pieces dropped ({100 * loose.sum() / cnt.sum():.2f} % of the volume), {n_cav} cavities filled; "
        f"{n} triangles, open edges {mesh.n_open_edges}, shells {shells} -> {stl.name} ({time.time() - t0:.0f} s)")
    # pore network of the printed piece (nm field of the analysed network, cut to the same window)
    i0 = np.round(lo / C.FIELD_H_NM).astype(int)
    k = int(round(edge_nm / C.FIELD_H_NM))
    sub = np.roll(F_nm, -i0, axis=(0, 1, 2))
    sub = np.tile(sub, (2, 2, 2))[:k, :k, :k] if k > sub.shape[0] else sub[:k, :k, :k]
    pn = G.pore_network(sub, C.FIELD_H_NM)
    td, pd = pn["throat_d"] * s, pn["pore_d"] * s
    q = lambda a, p: float(np.percentile(a, p)) if len(a) else float("nan")
    res = {"tag": tag, "scale_mm_per_nm": s, "edge_nm": edge_nm, "rod_diameter_mean_mm": 2 * float(np.mean(radii)),
           "rod_diameter_range_mm": [2 * float(radii.min()), 2 * float(radii.max())],
           "loose_pieces_dropped": int(len(loose)), "loose_volume_share": float(loose.sum() / cnt.sum()),
           "cavities_filled": n_cav, "triangles": n, "open_edges": int(mesh.n_open_edges), "shells": shells,
           "volume_cm3": float(mesh.volume / 1000), "stl": str(stl),
           "pores_interior": pn["n_pores"], "throats_interior": pn["n_throats"], "coordination": pn["coordination"],
           "pore_d_mean_mm": float(pd.mean()) if len(pd) else None, "pore_d_median_mm": q(pd, 50),
           "throat_d_min_mm": float(td.min()) if len(td) else None, "throat_d_p5_mm": q(td, 5), "throat_d_p25_mm": q(td, 25),
           "throat_d_median_mm": q(td, 50), "throat_d_mean_mm": float(td.mean()) if len(td) else None,
           "throat_d_mm": np.round(np.sort(td), 2).tolist(), "pore_d_mm": np.round(np.sort(pd), 2).tolist()}
    log(f"{tag}: pore network {pn['n_pores']} pores (mean {res['pore_d_mean_mm']:.1f} mm), {pn['n_throats']} throats: smallest "
        f"{res['throat_d_min_mm']:.1f} mm, 5 % {res['throat_d_p5_mm']:.1f}, median {res['throat_d_median_mm']:.1f} mm, "
        f"coordination {pn['coordination']:.1f}")
    try:
        p = pv.Plotter(off_screen=True, window_size=(1400, 1400))
        p.add_mesh(mesh.decimate(0.9), color="#c8b89a", smooth_shading=True)
        p.camera_position = [(-1.1 * E, -1.6 * E, 1.4 * E), (E / 2, E / 2, E / 2), (0, 0, 1)]
        p.enable_eye_dome_lighting()
        p.screenshot(str(OUT / f"cube_{tag}_render.png"))
    except Exception as e:                                          # rendering is only a preview
        log(f"{tag}: no render ({e})")
    return res


def main():
    from hydrosim import field
    OUT.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    net = pickle.load(open(C.CACHE_DIR / f"cube_{C.PRINT_CUBE_STATE}_network.pkl", "rb"))
    s_ = json.loads((C.OUTPUT_ROOT / C.PRINT_CUBE_STATE / f"{C.PRINT_CUBE_STATE}_summary.json").read_text(encoding="utf-8"))
    pore_nm = s_["geometry"]["cavity_lt_mean_nm"]
    d_mean = 2 * float(np.mean([r for r, k in zip(net.radii, net.kinds) if k == "fibril"]))
    F_nm = field.full_field(net, C.FIELD_H_NM).astype(np.float32)
    log(f"{C.PRINT_CUBE_STATE}: mean fibril diameter {d_mean:.2f} nm, mean 3D pore {pore_nm:.1f} nm; field {F_nm.shape} "
        f"({time.time() - t0:.0f} s)")
    results = []
    for tag, kind, value in C.PRINT_CUBE_VARIANTS:
        s = value / d_mean if kind == "rod" else value / pore_nm
        r = build(net, tag, s, C.PRINT_CUBE_EDGE_MM / s, C.PRINT_CUBE_ORIGIN_NM, F_nm, t0)
        r["mean_3d_pore_mm"] = pore_nm * s
        results.append(r)
        (OUT / "summary.json").write_text(json.dumps({"state": C.PRINT_CUBE_STATE, "edge_mm": C.PRINT_CUBE_EDGE_MM,
                                                      "mean_3d_pore_nm": pore_nm, "fibril_diameter_nm": d_mean, "variants": results},
                                                     indent=1, default=float), encoding="utf-8")
    log(f"done ({(time.time() - t0) / 60:.1f} min)")


if __name__ == "__main__":
    main()
