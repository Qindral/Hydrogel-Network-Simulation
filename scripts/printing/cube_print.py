"""
Printable cube of the calibrated 20 mg/mL network (user, 2026-10-13: rod diameter 4 mm, cube 20 x 20 x 20 cm,
scaled / cut out, saved as STL).

Scale: PRINT_ROD_DIAMETER_MM per CUBE_D_MEAN_NM (4 mm per 9 nm = 0.444 mm/nm); edge of network cut out:
PRINT_EDGE_MM / scale = 450 nm. The network is generated periodic with that edge (same parameters as the
analysed cube, seed PRINT_SEED) and cut at the periodic faces, so the cube faces cut through fibrils as a
block cut out of a larger gel would. Surface: exact distance field (grid FIELD_H_NM), marching cubes, faces
closed. Two STL files: the whole cube and its largest connected part only (loose pieces dropped).

Runs from the file; output OUTPUT_ROOT/print_<edge>mm (never into the repository).
"""

# Workflow: Printable geometry and STL export.
# Run from file: scripts/printing/cube_print.py (no command-line arguments).
# Model parameters and result/cache locations remain in hydrosim.config.
from __future__ import annotations

import json
import pickle
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "networks"))  # script dependency
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "networks"))   # cube_measured.write_stl

from hydrosim import config as C  # noqa: E402
from scripts.networks.cube_measured import write_stl  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")

SCALE = C.PRINT_ROD_DIAMETER_MM / C.CUBE_D_MEAN_NM            # mm per nm
L = C.PRINT_EDGE_MM / SCALE                                    # nm
OUT = C.OUTPUT_ROOT / f"print_{C.PRINT_EDGE_MM:g}mm"


def main():
    import cc3d
    from hydrosim import field
    from hydrosim.network import NetworkParams, build_network
    OUT.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    print(f"print cube: network edge {L:.1f} nm, scale {SCALE:.4f} mm/nm -> {C.PRINT_EDGE_MM:g} mm, "
          f"rod {C.CUBE_D_MEAN_NM} +- {C.CUBE_D_SD_NM} nm -> {C.PRINT_ROD_DIAMETER_MM} +- {C.CUBE_D_SD_NM * SCALE:.2f} mm", flush=True)
    net_path = C.CACHE_DIR / f"print_{C.PRINT_EDGE_MM:g}mm_phi{C.CUBE_PHI:g}_Lp{C.CUBE_PERSISTENCE_NM:g}_network.pkl"
    if net_path.exists():
        net = pickle.load(open(net_path, "rb"))
    else:
        p = NetworkParams(box=(L, L, L), phi_target=C.CUBE_PHI, persistence_nm=C.CUBE_PERSISTENCE_NM,
                          contour_nm=C.CUBE_CONTOUR_NM, d_mean_nm=C.CUBE_D_MEAN_NM, d_sd_nm=C.CUBE_D_SD_NM,
                          adhesion_gap_nm=C.CUBE_ADHESION_GAP_NM, seed=C.PRINT_SEED)
        net = build_network(p)
        pickle.dump(net, open(net_path, "wb"))
    print(f"network: {net.stats['fibrils']} fibrils, phi {net.stats['phi measured']:.4f} ({time.time() - t0:.0f} s)", flush=True)
    h = C.FIELD_H_NM
    F = field.full_field(net, h).astype(np.float32)
    print(f"field {F.shape} ({time.time() - t0:.0f} s)", flush=True)
    solid = F < 0
    lab = cc3d.connected_components(solid, connectivity=26)
    counts = np.bincount(lab.ravel())
    counts[0] = 0
    big = int(np.argmax(counts))
    vol = counts[1:]
    loose = np.sort(vol[np.arange(1, len(counts)) != big])[::-1]
    tag = f"hydrogel_20mg_cube_{C.PRINT_EDGE_MM:g}mm_rod{C.PRINT_ROD_DIAMETER_MM:g}mm_phi{C.CUBE_PHI:g}"
    n_all = write_stl(OUT / f"{tag}_all.stl", F, h, SCALE, f"{tag} all")
    print(f"STL all: {n_all} triangles ({time.time() - t0:.0f} s)", flush=True)
    G = F.copy()
    G[(lab != big) & solid] = h
    del F, solid, lab
    n_big = write_stl(OUT / f"{tag}_connected.stl", G, h, SCALE, f"{tag} connected")
    summary = {"edge_mm": C.PRINT_EDGE_MM, "edge_nm": L, "scale_mm_per_nm": SCALE, "grid_mm": h * SCALE,
               "rod_diameter_mm": C.PRINT_ROD_DIAMETER_MM, "rod_diameter_sd_mm": C.CUBE_D_SD_NM * SCALE,
               "phi": net.stats["phi measured"], "persistence_nm": C.CUBE_PERSISTENCE_NM, "fibrils": net.stats["fibrils"],
               "parts": int(len(vol)), "largest_share": float(counts[big] / vol.sum()), "loose_parts": int(len(loose)),
               "loose_volume_share": float(loose.sum() / vol.sum()),
               "loose_largest_mm3": (loose[:10] * (h * SCALE) ** 3).tolist(),
               "triangles_all": n_all, "triangles_connected": n_big,
               "stl_all": str(OUT / f"{tag}_all.stl"), "stl_connected": str(OUT / f"{tag}_connected.stl")}
    (OUT / f"{tag}_summary.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
    print(json.dumps(summary, indent=1), flush=True)
    print(f"✅ fertig ({time.time() - t0:.0f} s)", flush=True)


if __name__ == "__main__":
    main()
