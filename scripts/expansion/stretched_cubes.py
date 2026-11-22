"""
Stretched SEM cubes, fibre model only (user, 2026-11-22: "könntest du einen Würfel mit 30% streckung durchführen, sodass die Fasern
sich verlängern und die verknpüfungspunkte weniger dicht sind. und eine zweite Version indem dieser verknüpfungsfaktor lambda von 20%
(oben z=1) auf 45% (unten,z=0) linear anwächst. gebe nur das faser modell aus."; "Keine End zu end simulation von SEM bildern";
"die Begrenzung [soll] einem Würfel mit abgerundeten Ecken folgen - aber Fasern sollen eine Mindestlänge von 200 nm haben und diese
dürfen aus der Begrenzung raus gehen, sodass die Oberfläche etwas diffus und nicht streng ist").

Start: the periodic SEM cube STRETCH_CUBE_STATE (build_network with the CUBE_* parameters, seed CUBE_SEED; the cache of
cube_measured.py when it exists, otherwise rebuilt with the same parameters).
A  uniform:  expand.expand of the periodic box to lambda = STRETCH_LAMBDA, weights EXPAND_WEIGHTS[STRETCH_VARIANT].
B  graded:   the periodic cube tiled and cut to [-m, L + m]^3 (m = STRETCH_GRADED_MARGIN_NM) as an open block, beads within
             STRETCH_GRADED_ANCHOR_MARGIN_NM of its faces on the map, lambda(zn) linear from STRETCH_LAMBDA_BOTTOM (zn = 0) to
             STRETCH_LAMBDA_TOP (zn = 1), expand.expand_map.
Output boundary: a cube with rounded edges and corners (radius STRETCH_ROUND_FRACTION x edge; edge lambda L for A, the stretched
height of the original block for B, L for the original); every chain is cut to the boundary with expand.diffuse_pieces (pieces cut
by the boundary at least STRETCH_MIN_PIECE_NM long, lengthened along the fibre outside the boundary).
Output (STRETCH_OUT): fibre_model_<state>.json (pieces as centre lines in nm, radius, junction points, numbers) and
relaxed_<part>.npz (all beads before / after); no SEM, HyPoPy or diffusion.
"""

# Workflow: stretched cubes (fibre model only).
# Run from file: scripts/expansion/stretched_cubes.py (no command-line arguments); STRETCH_PART=uniform|graded|output|all (default all).
from __future__ import annotations

import json
import os
import pickle
import sys
import time
import warnings
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from hydrosim import config as C  # noqa: E402
from hydrosim import expand as E  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
warnings.filterwarnings("ignore")
OUT = Path(os.environ.get("STRETCH_OUT", str(C.STRETCH_OUT)))
CONTACT = C.EXPAND_CONTACT_FACTOR * C.CUBE_D_MEAN_NM
KINDS = ("fibril", "end", "reinforce")
IMAGES = np.array([[i, j, k] for i in (-1, 0, 1) for j in (-1, 0, 1) for k in (-1, 0, 1)], float)


def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def jsonable(o):
    if isinstance(o, dict):
        return {str(k): jsonable(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [jsonable(v) for v in o]
    if isinstance(o, np.ndarray):
        return jsonable(o.tolist())
    if isinstance(o, (np.floating, np.integer, np.bool_)):
        return o.item()
    return o


def cube_network():
    path = C.CACHE_DIR / f"cube_{C.STRETCH_CUBE_STATE}_network.pkl"
    if path.exists():
        return pickle.load(open(path, "rb"))
    from hydrosim.network import NetworkParams, build_network
    L = C.CUBE_L_NM
    log(f"cache {path} missing: rebuilding the cube with the CUBE_* parameters")
    return build_network(NetworkParams(box=(L, L, L), phi_target=C.CUBE_PHI, persistence_nm=C.CUBE_PERSISTENCE_NM,
                                       contour_nm=C.CUBE_CONTOUR_NM, d_mean_nm=C.CUBE_D_MEAN_NM, d_sd_nm=C.CUBE_D_SD_NM,
                                       adhesion_gap_nm=C.CUBE_ADHESION_GAP_NM, seed=C.CUBE_SEED))


def selected(net):
    sel = [k for k, kd in enumerate(net.kinds) if kd in KINDS]
    return [net.lines[k] for k in sel], net.radii[sel]


def save_relaxed(name, G, X, m):
    OUT.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(OUT / f"relaxed_{name}.npz", X0=G.X0, X=X, starts=G.starts, radius=G.radius, junctions=G.junctions,
                        anchors=G.anchors, box=np.zeros(0) if G.box is None else G.box)
    (OUT / f"relaxed_{name}_metrics.json").write_text(json.dumps(jsonable(m), indent=1), encoding="utf-8")


def run_uniform(net):
    lines, radii = selected(net)
    G = E.build(lines, radii, CONTACT, box=net.box)
    lam = C.STRETCH_LAMBDA
    log(f"A uniform lambda {lam}: {G.n_chains} chains, {len(G.X0)} beads, {len(G.junctions)} junctions")
    X, m = E.expand(G, [lam], C.EXPAND_WEIGHTS[C.STRETCH_VARIANT], log=log)[round(lam, 6)]
    save_relaxed("uniform", G, X, m)


def graded_graph(net):
    lines, radii = selected(net)
    L = np.asarray(net.box, float)
    mg = C.STRETCH_GRADED_MARGIN_NM
    tiled = [np.asarray(P) + n * L for n in IMAGES for P in lines]
    pieces, rad = E.clip_to_box(tiled, np.tile(radii, len(IMAGES)), -mg * np.ones(3), L + mg)
    bounds = np.column_stack([-mg * np.ones(3), L + mg])
    return E.build(pieces, rad, CONTACT, bounds=bounds, anchor_margin=C.STRETCH_GRADED_ANCHOR_MARGIN_NM), L


def graded_map(L):
    return E.GradedMap(C.STRETCH_LAMBDA_BOTTOM, C.STRETCH_LAMBDA_TOP, 0.0, L[2], 0.5 * L[:2])


def run_graded(net):
    G, L = graded_graph(net)
    log(f"B graded lambda {C.STRETCH_LAMBDA_BOTTOM} (z = 0) -> {C.STRETCH_LAMBDA_TOP} (z = 1), block [-{C.STRETCH_GRADED_MARGIN_NM:g}, "
        f"{L[0] + C.STRETCH_GRADED_MARGIN_NM:g}] nm: {G.n_chains} pieces, {len(G.X0)} beads ({G.anchors.sum()} anchors), "
        f"{len(G.junctions)} junctions")
    X, m = E.expand_map(G, graded_map(L), C.EXPAND_WEIGHTS[C.STRETCH_VARIANT], max_iter=C.STRETCH_GRADED_MAX_ITER, log=log)
    save_relaxed("graded", G, X, m)


# ── output: rounded cube with a diffuse surface ──

def rounded_cube_volume(a, r):
    """Cube of edge a with edges and corners rounded by r: core + 6 face slabs + 12 quarter cylinders + 8 eighth spheres."""
    b = a - 2 * r
    return b ** 3 + 6 * b ** 2 * r + 3 * np.pi * r ** 2 * b + 4.0 / 3.0 * np.pi * r ** 3


def boundary_model(name, chains, radius, junction_pts, centre, edge, extra):
    r_round = C.STRETCH_ROUND_FRACTION * edge
    sdf = lambda X: E.rounded_box_sdf(X, centre, np.full(3, edge), r_round)
    pieces = E.diffuse_pieces(chains, sdf, C.STRETCH_MIN_PIECE_NM)
    V = rounded_cube_volume(edge, r_round)
    lines, rads, inside_len, out_len, n_cut = [], [], 0.0, 0.0, 0
    for c, a, b in pieces:
        P = chains[c][a:b]
        lines.append(P)
        rads.append(radius[c])
        mid = 0.5 * (P[1:] + P[:-1])
        seg = np.linalg.norm(np.diff(P, axis=0), axis=1)
        ins = sdf(mid) <= 0
        inside_len += float(np.sum(seg[ins] * np.pi * radius[c] ** 2))
        out_len += float(np.sum(seg[~ins]))
        n_cut += int(not ins.all())
    J = junction_pts[sdf(junction_pts) <= 0]
    total = sum(float(np.linalg.norm(np.diff(P, axis=0), axis=1).sum()) for P in lines)
    plen = np.array([np.linalg.norm(np.diff(P, axis=0), axis=1).sum() for P in lines])
    res = {"state": name, "edge_nm": edge, "round_radius_nm": r_round, "centre_nm": centre, "volume_nm3": V,
           "min_piece_nm": C.STRETCH_MIN_PIECE_NM, "n_pieces": len(lines), "n_pieces_crossing_boundary": n_cut,
           "contour_total_nm": total, "contour_outside_nm": out_len, "piece_length_median_nm": float(np.median(plen)),
           "phi_inside": inside_len / V, "junctions_inside": int(len(J)), "junction_density_per_um3": len(J) / V * 1e9, **extra}
    log(f"{name}: edge {edge:.0f} nm (r {r_round:.0f}), {len(lines)} pieces ({n_cut} cut by the boundary), contour {total / 1000:.1f} um "
        f"({100 * out_len / total:.1f} % outside), phi inside {100 * res['phi_inside']:.2f} %, junctions {len(J)} "
        f"({res['junction_density_per_um3']:.0f} / um^3)")
    view = {"summary": res, "radius": [float(x) for x in rads],
            "lines": [np.round(P[np.r_[0:len(P) - 1:2, len(P) - 1]] - centre, 1).tolist() for P in lines],   # every 2nd bead (4 nm)
            "junctions": np.round(J - centre, 1).ravel().tolist()}
    (OUT / f"fibre_model_{name}.json").write_text(json.dumps(jsonable(view)), encoding="utf-8")
    return res


def depth_bands(Xj_orig, L, gm):
    """Junction density per band of original depth, counted inside the original block [0, L]^3 (one periodic copy), before and
    after (band volume after = Lx Ly Lz * integral of lambda^3 over the band)."""
    rows = []
    inside = np.all((Xj_orig >= 0) & (Xj_orig < L), axis=1)
    for a, b in zip(np.linspace(0, 1, 6)[:-1], np.linspace(0, 1, 6)[1:]):
        sel = inside & (Xj_orig[:, 2] >= a * L[2]) & (Xj_orig[:, 2] < b * L[2])
        z = np.linspace(a, b, 401)
        v0 = L[0] * L[1] * L[2] * (b - a)
        v1 = L[0] * L[1] * L[2] * np.trapezoid(gm.lam(z) ** 3, z)
        rows.append({"zn": [float(a), float(b)], "lambda_mid": float(gm.lam(0.5 * (a + b))), "junctions": int(sel.sum()),
                     "density_before_per_um3": sel.sum() / v0 * 1e9, "density_after_per_um3": sel.sum() / v1 * 1e9})
    return rows


def output(net):
    L = np.asarray(net.box, float)
    res = {}
    # original: periodic network, all 27 images
    lines, radii = selected(net)
    G0 = E.build(lines, radii, CONTACT, box=net.box)
    chains0 = [ch + n * L for n in IMAGES for ch in G0.chains()]
    rad0 = np.tile(G0.radius, len(IMAGES))
    J0 = np.vstack([G0.X0[G0.junctions[:, 0]] + n * L for n in IMAGES])
    res["original"] = boundary_model("original", chains0, rad0, J0, 0.5 * L, L[0], {"lambda": 1.0})
    # A uniform
    if not (OUT / "relaxed_uniform.npz").exists():
        log("relaxed_uniform.npz missing: V1 not computed yet (STRETCH_PART=uniform)")
        return finish(res)
    d = np.load(OUT / "relaxed_uniform.npz")
    mA = json.loads((OUT / "relaxed_uniform_metrics.json").read_text(encoding="utf-8"))
    lam = C.STRETCH_LAMBDA
    X, st = d["X"], d["starts"]
    chainsA = [X[a:b] + n * lam * L for n in IMAGES for a, b in zip(st[:-1], st[1:])]
    radA = np.tile(d["radius"], len(IMAGES))
    JA = np.vstack([X[d["junctions"][:, 0]] + n * lam * L for n in IMAGES])
    res["uniform"] = boundary_model("uniform", chainsA, radA, JA, 0.5 * lam * L, lam * L[0],
                                    {"lambda": lam, "relaxation": {k: mA[k] for k in ("length_strain_rms", "curvature_rel_rms",
                                     "junction_distance_ratio_median", "contacts_broken_fraction", "contour_change")}})
    # B graded
    if not (OUT / "relaxed_graded.npz").exists():
        log("relaxed_graded.npz missing: V2 not computed yet (STRETCH_PART=graded)")
        return finish(res)
    d = np.load(OUT / "relaxed_graded.npz")
    mB = json.loads((OUT / "relaxed_graded_metrics.json").read_text(encoding="utf-8"))
    gm = graded_map(L)
    X, X0, st, Jb = d["X"], d["X0"], d["starts"], d["junctions"]
    chainsB = [X[a:b] for a, b in zip(st[:-1], st[1:])]
    zt = gm.forward(np.array([[L[0] / 2, L[1] / 2, L[2]]]))[0, 2]
    edgeB = float(zt)
    centreB = np.array([L[0] / 2, L[1] / 2, 0.5 * zt])
    res["graded"] = boundary_model("graded", chainsB, d["radius"], X[Jb[:, 0]], centreB, edgeB,
                                   {"lambda_bottom": C.STRETCH_LAMBDA_BOTTOM, "lambda_top": C.STRETCH_LAMBDA_TOP,
                                    "material_margin_nm": C.STRETCH_GRADED_MARGIN_NM,
                                    "depth_bands": depth_bands(X0[Jb[:, 0]], L, gm),
                                    "relaxation": {k: mB[k] for k in ("length_strain_rms", "curvature_rel_rms",
                                     "junction_distance_ratio_median", "contacts_broken_fraction", "contour_change")}})
    return finish(res)


def finish(res):
    (OUT / "stretched_cubes_summary.json").write_text(json.dumps(jsonable(res), indent=1), encoding="utf-8")
    return res


def main():
    part = os.environ.get("STRETCH_PART", "all")
    net = cube_network()
    log(f"cube {C.STRETCH_CUBE_STATE}: phi {net.stats['phi measured']:.4f}, {net.stats['fibrils']} fibrils; output {OUT}")
    if part in ("uniform", "all"):
        run_uniform(net)
    if part in ("graded", "all"):
        run_graded(net)
    if part in ("output", "all"):
        output(net)


if __name__ == "__main__":
    main()
