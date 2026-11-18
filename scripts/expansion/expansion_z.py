"""
Expansion of the reconstructed network along z only (user, 2026-11-11: "eine Version, in der nur z aufgebläht wird. Das ist plausibel.
Die Parameter, die man aus dem SEM-Bild herauslesen kann bezüglich der Länge zwischen den Kreuzungen und auch die Kurvigkeit, soll
erhalten bleiben"; "Ich bin eher für Kontakterhalt als Längenerhalt").

Model (hydrosim/expand.expand_z): x and y of every bead stay as reconstructed, so the projected lengths between crossings and the
projected curvature - everything the SEM image shows - are kept exactly; every junction keeps its contact (the z offset of its two
beads); every bond takes the z increment of the affine expansion lambda_z as far as the contacts allow.
lambda_z from the polymer amount: the gel holds a fixed amount of polymer (20 mg/mL), so the volume has to grow by phi0 / 1.48 %
(lambda_z = phi0 / EXPAND_Z_PHI_TARGET, as lambda^3 = phi0 / phi of the isotropic expansion). The tilted fibrils get longer in 3D on
the way; with their radius kept, the tubes then hold more volume than the polymer can fill: phi_tube(lambda_z) is reported, and its
limit for lambda_z -> infinity, phi_inf = sum(pi r^2 |dz0|) / V0 (only the z increments grow), shows whether 1.48 % can be reached
as a tube volume at all (lambda_z_tube, None if phi_inf >= 1.48 %).

Networks: the 7 reconstructed BSE slabs (as expansion_network.py; open, no anchors needed because x, y do not move) and the periodic
SEM cube (EXPAND_CUBE_STATE; Lz -> lambda_z Lz). For the cube the target is set on the Monte Carlo volume fraction of the tube union:
the tube sum is scaled by phi_MC0 / phi_sum0 of the start (overlaps of touching fibrils); cube_particles measures phi again.

Output OUTPUT_ROOT/expansion/z/: expansion_z.json (per network: phi0, lambda_z for 1.48 %, metrics over lambda_z), detail_<image>.npz
(beads before / after for the figure), cube_networks/z_lam<lambda_z>.pkl (one per EXPAND_Z_CUBE_PHI, for expansion_z_diffusion.py).
Figure: scripts/figures/figures_data_chapter.py.
"""

# Workflow: Network expansion and downstream diffusion workflows.
# Run from file: scripts/expansion/expansion_z.py (no command-line arguments).
# Model parameters and result/cache locations remain in hydrosim.config.
from __future__ import annotations

import json
import pickle
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from hydrosim import config as C, expand as E  # noqa: E402
from scripts.expansion import expansion_network as EN  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
OUT = C.OUTPUT_ROOT / "expansion" / "z"


def phi_inf(G):
    """Tube volume fraction for lambda_z -> infinity: only the z increments grow, phi -> sum(pi r^2 |dz0|) / V0."""
    dz = [np.abs(np.diff(c[:, 2])).sum() for c in G.chains()]
    return float(np.sum(np.asarray(dz) * np.pi * G.radius ** 2) / G.volume0)


def series(G, T, lam_star):
    grid = np.unique(np.round(np.concatenate([np.linspace(1.0, lam_star, C.EXPAND_Z_GRID_N), [lam_star]]), 4))
    rows = []
    for lz in grid:
        X = E.expand_z(G, float(lz), T)
        rows.append(E.metrics_z(G, T, X, float(lz)))
    return rows


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "cube_networks").mkdir(exist_ok=True)
    res = {"phi_target": C.EXPAND_Z_PHI_TARGET, "images": {}, "cube": {}}
    for name in C.EXPAND_IMAGES:
        t0 = time.time()
        G, _, _, _ = EN.image_graph(name)
        T = E.topology(G)
        phi0 = E.volume_fraction_z(G, G.X0, 1.0)
        lz = phi0 / C.EXPAND_Z_PHI_TARGET
        pinf = phi_inf(G)
        lz_tube = E.lambda_z_for_phi(G, C.EXPAND_Z_PHI_TARGET, T) if pinf < C.EXPAND_Z_PHI_TARGET else None
        rows = series(G, T, lz)
        m = rows[-1]
        res["images"][name] = {"phi0": phi0, "lambda_z_20mg": lz, "phi_tube_at_lambda_z": m["phi"], "phi_inf": pinf,
                               "lambda_z_tube": lz_tube, "n_junctions": int(len(G.junctions)), "series": rows}
        print(f"{name}: phi0 {phi0:.4f}, lambda_z {lz:.2f}, phi tube there {m['phi']:.4f}, phi_inf {pinf:.4f}, 3D contour +{100 * m['contour_change']:.0f} %, "
              f"strain median {100 * m['length_strain_median']:.0f} %, inclination {m['inclination0_mean_deg']:.0f} -> {m['inclination_mean_deg']:.0f} deg, "
              f"contacts changed rms {m['contact_change_rms_nm']:.1e} nm ({time.time() - t0:.0f} s)", flush=True)
        if name == C.EXPAND_DETAIL_IMAGE:
            X = E.expand_z(G, lz, T)
            np.savez_compressed(OUT / f"detail_{name}.npz", X0=G.X0, X=X, starts=G.starts, junctions=G.junctions, lambda_z=lz)
    # periodic SEM cube
    net = EN.cube_network()
    G = EN.cube_graph(net)
    T = E.topology(G)
    phi_mc0 = float(net.stats["phi measured"])
    phi_sum0 = E.volume_fraction_z(G, G.X0, 1.0)
    cube = {"phi_mc0": phi_mc0, "phi_sum0": phi_sum0, "phi_inf_sum": phi_inf(G), "lambdas": {}}
    for phi in C.EXPAND_Z_CUBE_PHI:
        lz = phi_mc0 / phi
        X = E.expand_z(G, lz, T)
        m = E.metrics_z(G, T, X, lz)
        nz = E.to_network_z(G, X, lz, net.params)
        pickle.dump(nz, open(OUT / "cube_networks" / f"z_lam{lz:.4f}.pkl", "wb"))
        cube["lambdas"][f"{phi:.4f}"] = {"lambda_z": lz, "box_nm": list(map(float, nz.box)), "metrics": m}
        print(f"cube phi {phi:.4f}: lambda_z {lz:.3f}, box {nz.box[2]:.0f} nm, contour +{100 * m['contour_change']:.0f} %, "
              f"inclination {m['inclination0_mean_deg']:.0f} -> {m['inclination_mean_deg']:.0f} deg", flush=True)
    lz20 = cube["lambdas"][f"{C.EXPAND_Z_PHI_TARGET:.4f}"]["lambda_z"]
    cube["series"] = series(G, T, lz20)
    res["cube"] = cube
    (OUT / "expansion_z.json").write_text(json.dumps(res, indent=1, default=float), encoding="utf-8")
    print("done", OUT, flush=True)


if __name__ == "__main__":
    main()
