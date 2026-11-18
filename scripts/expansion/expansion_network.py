"""
Artificial expansion of the network (user, 2026-11-10, docs/task_data_chapter_expansion.md), geometry part (hydrosim/expand.py).

A  Experimental network geometry: the 3D reconstructions of the 7 BSE 20 mg/mL images (Rekonstruktion_Batch, read-only):
   fibrils = chains of rods joined by recon/fibrils.link (cache fibrils.pkl), x, y in nm, depth below the top layer in nm
   (report_batch.rod_depth_lines, fibril thickness 9 nm); junctions = axes closer than EXPAND_CONTACT_FACTOR x 9 nm (the contact rule
   of the reconstruction statistics). Inventory: fibril lengths, segments between junctions (contour, end-to-end, slack), curvature on
   EXPAND_CURV_SCALES_NM, junction degree, components, Maxwell counts, phi of the slab (field of view x visible depth).
   Expansion of the open slab (beads within EXPAND_ANCHOR_MARGIN_NM of a face follow the affine map) over a lambda grid up to beyond the
   factor of the cube: all EXPAND_WEIGHTS variants for EXPAND_DETAIL_IMAGE, "balanced", EXPAND_FIGURE_VARIANT and "contacts released"
   for the others. Residuals of the open slab count only elements with at least one free (non-anchor) bead.
B  The periodic SEM cube EXPAND_CUBE_STATE (phi 0.12, d 9 nm; the 3D stand-in of the experimental network, calibrated against the
   reconstruction statistics incl. its detection losses): chains = fibrils and end bridges, junctions by the same contact rule;
   expansion of the box for all variants to the lambdas of EXPAND_CUBE_PHI, lambda = (phi_MC(1) / phi)^(1/3) with phi_MC the Monte-Carlo
   volume fraction of the tube union; the expanded networks of EXPAND_CUBE_VARIANTS are written for expansion_diffusion.py.
Factor of the expansion: lambda_20mg = (phi0 / EXPAND_PHI_TARGET)^(1/3), given for the reconstructed slab, its core (middle half of
D_vis, network_statistics_20mg.json) and the cube.

Every (network, variant) pair is one task in its own process (numpy is single-threaded here); results cached in OUTPUT_ROOT/expansion/
tasks/<network>__<variant>.pkl, assembled into expansion_images.json, expansion_cube.json, detail_<image>.npz (beads before / after of
the detail image for the crops) and cube_networks/<variant>_lam<lambda>.pkl (EXPAND_CUBE_VARIANTS; assemble_cube() can run as soon as the cube tasks are done). Figures: 2_parameters_visualisation/figures_data_chapter.py.
"""

# Workflow: Network expansion and downstream diffusion workflows.
# Run from file: scripts/expansion/expansion_network.py (no command-line arguments).
# Model parameters and result/cache locations remain in hydrosim.config.
from __future__ import annotations

import json
import os
import pickle
import sys
import time
import warnings
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from hydrosim import config as C  # noqa: E402
from hydrosim import expand as E  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
warnings.filterwarnings("ignore")
OUT = C.OUTPUT_ROOT / "expansion"
TASKS = OUT / "tasks"
D_F = C.RECON_FIBRIL_THICKNESS_NM
CONTACT = C.EXPAND_CONTACT_FACTOR * D_F
CUBE = "cube"


def log(msg):
    print(msg, flush=True)
    with open(OUT / "run_log.txt", "a", encoding="utf-8") as fh:
        fh.write(f"[{time.strftime('%H:%M:%S')}] {msg}\n")


def jsonable(o):
    if isinstance(o, dict):
        return {str(k): jsonable(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [jsonable(v) for v in o]
    if isinstance(o, np.ndarray):
        return jsonable(o.tolist())
    if isinstance(o, (np.floating, float)):
        return None if not np.isfinite(o) else float(o)
    if isinstance(o, np.integer):
        return int(o)
    return o


def summarise_inventory(inv):
    sl = inv["segment_slack"][np.isfinite(inv["segment_slack"])]
    return {k: inv[k] for k in ("n_chains", "contour_total_nm", "chains_with_junction", "n_junctions", "n_nodes", "junctions_per_um",
                                "components", "largest_component_length_share", "maxwell_rigid_fibrils", "maxwell_central_force",
                                "n_segments", "phi", "volume0_nm3", "curvature")} | {
        "fibril_length_median_nm": float(np.median(inv["contour_nm"])), "fibril_length_mean_nm": float(np.mean(inv["contour_nm"])),
        "fibril_length_p90_nm": float(np.percentile(inv["contour_nm"], 90)),
        "segment_contour_median_nm": float(np.median(inv["segment_contour_nm"])) if len(inv["segment_contour_nm"]) else None,
        "segment_end_to_end_median_nm": float(np.median(inv["segment_end_to_end_nm"])) if len(inv["segment_end_to_end_nm"]) else None,
        "segment_slack_median": float(np.median(sl)) if len(sl) else None, "segment_slack_p90": float(np.percentile(sl, 90)) if len(sl) else None,
        "segment_slack_contour_weighted": float(inv["segment_contour_nm"].sum() / inv["segment_end_to_end_nm"].sum()) if len(sl) else None,
        "node_degree_mean": float(inv["node_degree"].mean()) if len(inv["node_degree"]) else None,
        "node_degree_hist": np.bincount(inv["node_degree"]).tolist() if len(inv["node_degree"]) else [],
        "fibril_length_nm": inv["contour_nm"], "segment_contour_nm": inv["segment_contour_nm"],
        "segment_end_to_end_nm": inv["segment_end_to_end_nm"]}


# ── networks ──

def image_curves(name):
    """Fibrils of one batch image as 3D polylines (nm), the rods of every fibril, the summary and the bounds of the slab."""
    from hydrosim.recon import report_batch as RB
    d = C.RECON_BATCH_OUT / name
    rl, s = RB.rod_depth_lines(d)
    fb = pickle.load(open(d / "cache" / "fibrils.pkl", "rb"))["fibrils"]
    px = s["pixel_nm"]
    f = D_F / (s.get("thickness_assumed_nm") or s["thickness_nm"])
    curves, rod_of = [], []
    for fib in fb:
        parts = []
        for k, rev in fib:
            v, dep, _ = rl[k]
            P = np.column_stack([v * px, dep])
            parts.append(P[::-1] if rev else P)
        curves.append(np.vstack(parts))
        rod_of.append([int(k) for k, _ in fib])
    W, H = s["shape"][1] * px, s["shape"][0] * px
    D = s["visible_depth_nm"] * f
    return curves, rod_of, s, ((0.0, W), (0.0, H), (0.0, D))


def image_graph(name):
    curves, rod_of, s, bounds = image_curves(name)
    G = E.build(curves, np.full(len(curves), 0.5 * D_F), CONTACT, bounds=bounds, anchor_margin=C.EXPAND_ANCHOR_MARGIN_NM)
    return G, rod_of, s, bounds


def cube_network():
    return pickle.load(open(C.CACHE_DIR / f"cube_{C.EXPAND_CUBE_STATE}_network.pkl", "rb"))


def cube_graph(net):
    sel = [k for k, kind in enumerate(net.kinds) if kind in ("fibril", "end", "reinforce")]
    return E.build([net.lines[k] for k in sel], net.radii[sel], CONTACT, box=net.box)


def lambda_grid(extra):
    g = {round(float(x), 4) for x in np.arange(1.0, 2.1001, C.EXPAND_LAMBDA_STEP)}
    g |= {round(float(x), 4) for x in extra if np.isfinite(x) and 1.0 <= x <= 2.5}
    return sorted(g)


def cube_lambdas(net):
    phi_mc = net.stats["phi measured"]
    return {f"{p:.4f}": (phi_mc / p) ** (1 / 3) for p in C.EXPAND_CUBE_PHI}


# ── one task = one network and one weighting variant ──

def run_task(task):
    network, variant, grid = task
    path = TASKS / f"{network}__{variant.replace(' ', '_').replace('+', 'and')}.pkl"
    if path.exists():
        return path
    t0 = time.time()
    G = cube_graph(cube_network()) if network == CUBE else image_graph(network)[0]
    T = E.topology(G)
    lines = []
    res = E.expand(G, grid, C.EXPAND_WEIGHTS[variant], T=T, log=lines.append)
    keepX = True                                                         # metrics can be recomputed from the coordinates
    out = {"network": network, "variant": variant, "metrics": [m for _, (_, m) in sorted(res.items())],
           "X": {l_: X.astype(np.float32) for l_, (X, _) in res.items()} if keepX else None, "log": lines,
           "minutes": (time.time() - t0) / 60}
    pickle.dump(out, open(path, "wb"))
    return path


def assemble_cube(net=None, Gc=None, inv_c=None, lams=None):
    """expansion_cube.json from the cube task caches; Monte-Carlo phi of the tube union at the target lambdas; networks of the
    EXPAND_CUBE_VARIANTS at these lambdas for expansion_diffusion.py. Callable on its own once the cube tasks are done."""
    from hydrosim.network import measure_volume_fraction
    net = cube_network() if net is None else net
    Gc = cube_graph(net) if Gc is None else Gc
    inv_c = E.inventory(Gc) if inv_c is None else inv_c
    lams = cube_lambdas(net) if lams is None else lams
    cube = {"state": C.EXPAND_CUBE_STATE, "phi_mc0": net.stats["phi measured"], "inventory": summarise_inventory(inv_c),
            "lambdas_phi": lams, "variants": {}}
    (OUT / "cube_networks").mkdir(exist_ok=True)
    for v in C.EXPAND_WEIGHTS:
        r = pickle.load(open(TASKS / f"{CUBE}__{v.replace(' ', '_').replace('+', 'and')}.pkl", "rb"))
        rows = []
        for m in r["metrics"]:
            l_ = m["lambda"]
            if any(abs(l_ - x) < 1e-3 for x in lams.values()):
                enet = E.to_network(Gc, r["X"][round(l_, 6)].astype(float), l_, net.params)
                phi, se = measure_volume_fraction(enet, seed=C.CUBE_SEED + 1)
                enet.stats.update({"phi measured": phi, "phi SE (Monte Carlo)": se})
                m = m | {"phi_mc": phi}
                if v in C.EXPAND_CUBE_VARIANTS:
                    pickle.dump(enet, open(OUT / "cube_networks" / f"{v.replace(' ', '_')}_lam{l_:.4f}.pkl", "wb"))
                log(f"  cube {v}, lambda {l_:.4f}: phi MC {phi:.4f}")
            rows.append(m)
        cube["variants"][v] = rows
    (OUT / "expansion_cube.json").write_text(json.dumps(jsonable(cube), indent=1), encoding="utf-8")
    return cube


def main():
    from multiprocessing import Pool
    OUT.mkdir(parents=True, exist_ok=True)
    TASKS.mkdir(exist_ok=True)
    log(f"=== expansion_network {time.strftime('%Y-%m-%d %H:%M')} ===")
    net = cube_network()
    lams = cube_lambdas(net)
    lam_cube = lams[f"{C.EXPAND_PHI_TARGET:.4f}"]
    stats = json.loads((C.RECON_BATCH_OUT / "network_statistics_20mg.json").read_text(encoding="utf-8"))
    # inventories (main process) and task list
    inv_img, tasks = {}, []
    for name in C.EXPAND_IMAGES:
        G, rod_of, s, bounds = image_graph(name)
        inv = E.inventory(G)
        lam = {"slab": (inv["phi"] / C.EXPAND_PHI_TARGET) ** (1 / 3),
               "core": (stats[name]["phi_core"] / C.EXPAND_PHI_TARGET) ** (1 / 3), "cube": lam_cube}
        inv_img[name] = (G, rod_of, s, bounds, inv, lam)
        log(f"{name}: {G.n_chains} fibrils, {len(G.X0)} beads, {inv['n_junctions']} junctions ({inv['junctions_per_um']:.1f} per µm), "
            f"{inv['components']} components (largest {100 * inv['largest_component_length_share']:.0f} % of the length), anchors "
            f"{100 * G.anchors.mean():.0f} % | phi slab {inv['phi']:.4f}, core {stats[name]['phi_core']:.4f} -> lambda_20mg slab "
            f"{lam['slab']:.3f}, core {lam['core']:.3f}, cube {lam_cube:.3f} | slack median {np.median(inv['segment_slack']):.3f} | "
            f"Maxwell rigid fibrils {inv['maxwell_rigid_fibrils']}, central force {inv['maxwell_central_force']}")
        variants = list(C.EXPAND_WEIGHTS) if name == C.EXPAND_DETAIL_IMAGE else ["balanced", C.EXPAND_FIGURE_VARIANT, "contacts released"]
        tasks += [(name, v, lambda_grid(lam.values())) for v in variants]
    Gc = cube_graph(net)
    inv_c = E.inventory(Gc)
    log(f"cube {C.EXPAND_CUBE_STATE}: {Gc.n_chains} chains, {len(Gc.X0)} beads, {inv_c['n_junctions']} junctions "
        f"({inv_c['junctions_per_um']:.1f} per µm), phi MC {net.stats['phi measured']:.4f} (tubes {inv_c['phi']:.4f}) | slack median "
        f"{np.median(inv_c['segment_slack']):.3f} | Maxwell rigid fibrils {inv_c['maxwell_rigid_fibrils']}, central force "
        f"{inv_c['maxwell_central_force']} | lambdas {lams}")
    tasks += [(CUBE, v, lambda_grid(lams.values())) for v in C.EXPAND_WEIGHTS]
    todo = [t for t in tasks if not (TASKS / f"{t[0]}__{t[1].replace(' ', '_').replace('+', 'and')}.pkl").exists()]
    log(f"{len(tasks)} tasks, {len(todo)} to compute on {min(len(todo), C.EXPAND_PROCESSES)} processes")
    if todo:
        with Pool(min(len(todo), C.EXPAND_PROCESSES)) as pool:
            for p in pool.imap_unordered(run_task, sorted(todo, key=lambda t: t[0] != CUBE)):
                r = pickle.load(open(p, "rb"))
                log(f"  task {r['network']} / {r['variant']} done ({r['minutes']:.1f} min)")
                for line in r["log"][-2:]:
                    log("  " + line.strip())
    # assemble: images
    res = {}
    for name, (G, rod_of, s, bounds, inv, lam) in inv_img.items():
        out = {"summary": {k: s[k] for k in ("pixel_nm", "visible_depth_nm", "shape", "signal")}, "bounds": bounds,
               "inventory": summarise_inventory(inv), "phi_core_recon": stats[name]["phi_core"], "lambda_20mg": lam, "variants": {}}
        keepX = {}
        for (nw, v, _) in tasks:
            if nw != name:
                continue
            r = pickle.load(open(TASKS / f"{nw}__{v.replace(' ', '_').replace('+', 'and')}.pkl", "rb"))
            if r["X"] is not None:                                        # metrics with the current definition (expand.metrics)
                T = E.topology(G)
                r["metrics"] = [E.metrics(G, T, r["X"][round(m["lambda"], 6)].astype(float), m["lambda"], C.EXPAND_WEIGHTS[v])
                                | {"solver": m.get("solver")} for m in r["metrics"]]
            out["variants"][v] = r["metrics"]
            if r["X"] is not None:
                keepX.update({f"X|{v}|{l_:g}": X for l_, X in r["X"].items()})
        if name == C.EXPAND_DETAIL_IMAGE:
            keepX = {k: X for k, X in keepX.items() if k.split("|")[1] in (C.EXPAND_FIGURE_VARIANT, "balanced", "contacts released")}
            np.savez_compressed(OUT / f"detail_{name}.npz", X0=G.X0, starts=G.starts, junctions=G.junctions, anchors=G.anchors,
                                centre=G.centre, chain_rods=np.array(json.dumps(rod_of)), kept_chains=np.array(G.extra["kept_chains"]),
                                bounds=np.array(bounds), **keepX)
        res[name] = jsonable(out)
    (OUT / "expansion_images.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    assemble_cube(net, Gc, inv_c, lams)
    log("done")


if __name__ == "__main__":
    main()
