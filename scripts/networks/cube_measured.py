"""
3D cube of the measured 20 mg/mL network and the original program on it (docs/task_network_from_sem.md;
user, 2026-10-12: no swelling or shrinking, i.e. the SEM network is the gel network).

Runs from the file, no console arguments. Stages cached in CACHE_DIR/cube_<state>_*.pkl, output to
OUTPUT_ROOT/<CUBE_STATE> (never into the repository).

  1  network: periodic cube CUBE_L_NM, fibre volume fraction CUBE_PHI, thickness 9 nm, persistence length
  2  exact distance field (GPU), 3D geometry: cavity size (local thickness), throats, accessible and
     spanning volume per particle diameter (hydrosim/geometry.py, as network_states.run_cube)
  3  print check: solid connected components of the cube cut out of the periodic network (26-connected);
     STL of the whole cube and of its largest component only, printed at CUBE_PRINT_MM
  4  diffusion: Brownian dynamics per particle diameter (DLS sizes + fine list), steric x Brinkman
  5  SEM: synthetic image of the cube (tiled periodically over the field of view of image 013) with the
     renderer calibrated on 013 (recon/synthetic.scene, visible depth 85 nm); reconstruction with the same
     pipeline as the real images; HyPoPy with the user's threshold rule (segmentation.hypopy_by_rule) from the
     reconstructed axes (as for the measured images) and from the true axes
"""

# Workflow: Network generation, calibration and multi-stage cube workflows.
# Run from file: scripts/networks/cube_measured.py (no command-line arguments).
# Model parameters and result/cache locations remain in hydrosim.config.
from __future__ import annotations

import json
import pickle
import sys
import time
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from hydrosim import config as C  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
warnings.filterwarnings("ignore")

NAME = C.CUBE_STATE
OUT = C.OUTPUT_ROOT / NAME
LOG = []


def log(msg):
    line = f"[{time.strftime('%H:%M:%S')}] {msg}"
    print(line, flush=True)
    LOG.append(line)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "run_log.txt").write_text("\n".join(LOG) + "\n", encoding="utf-8")


def done(msg):
    log(f"✅ {msg}")


def cached(name, fn):
    path = C.CACHE_DIR / f"cube_{NAME}_{name}.pkl"
    if path.exists():
        with open(path, "rb") as fh:
            return pickle.load(fh)
    t0 = time.time()
    res = fn()
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "wb") as fh:
        pickle.dump(res, fh)
    log(f"  stage {name}: {time.time() - t0:.0f} s")
    return res


def write_stl(path, G, h, scale_mm_per_nm, title):
    """Surface G = 0 (solid G < 0) as binary STL; the cube faces are closed (padded with pore space)."""
    from skimage.measure import marching_cubes
    pad = np.pad(G, 1, mode="constant", constant_values=float(h))
    verts, faces, _, _ = marching_cubes(-pad, level=0.0, spacing=(h, h, h))
    verts = (verts - h) * scale_mm_per_nm
    tri = verts[faces].astype(np.float32)
    nrm = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    a2 = np.linalg.norm(nrm, axis=1)
    keep = a2 > 0
    rec = np.zeros(int(keep.sum()), dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("attr", "<u2")])
    rec["n"], rec["v"] = nrm[keep] / a2[keep, None], tri[keep]
    with open(path, "wb") as fh:
        fh.write(title.encode()[:80].ljust(80, b" "))
        fh.write(np.uint32(len(rec)).tobytes())
        fh.write(rec.tobytes())
    return len(rec)


def dls_diameters():
    sys.path.insert(0, str(C.HYDRO_ANALYSIS_ROOT))
    from hydro_analysis.core.io import get_dls_labels
    return sorted(float(v) for v in get_dls_labels().values())


def main():
    from hydrosim import diffusion, field, geometry
    from hydrosim.network import NetworkParams, build_network
    L = C.CUBE_L_NM
    log(f"cube {NAME}: L = {L:g} nm, phi = {C.CUBE_PHI}, d = {C.CUBE_D_MEAN_NM} +- {C.CUBE_D_SD_NM} nm, "
        f"Lp = {C.CUBE_PERSISTENCE_NM} nm, output {OUT}")

    # ── 1 network ──
    def net_stage():
        p = NetworkParams(box=(L, L, L), phi_target=C.CUBE_PHI, persistence_nm=C.CUBE_PERSISTENCE_NM,
                          contour_nm=C.CUBE_CONTOUR_NM, d_mean_nm=C.CUBE_D_MEAN_NM, d_sd_nm=C.CUBE_D_SD_NM,
                          adhesion_gap_nm=C.CUBE_ADHESION_GAP_NM, seed=C.CUBE_SEED)
        return build_network(p)
    net = cached("network", net_stage)
    # fibre length density without the short contact / reinforcement bridges (they lie inside touching fibrils)
    lv = sum(np.linalg.norm(np.diff(l, axis=0), axis=1).sum() for l, k in zip(net.lines, net.kinds)
             if k in ("fibril", "end")) / L ** 3
    done(f"Würfel-Netz: {sum(k == 'fibril' for k in net.kinds)} Fibrillen, Volumenanteil {net.stats['phi measured']:.4f}, "
         f"Faserlänge {lv * 1e6:.0f} µm/µm³, Maschenweite {lv ** -0.5:.0f} nm; {net.stats['contact bridges']} Kontaktbrücken, "
         f"{net.stats['end bridges']} Endverbindungen")

    # ── 2 field and geometry ──
    def field_stage():
        F = field.full_field(net, C.FIELD_H_NM)
        return F.astype(np.float32)
    F = cached("field", field_stage)
    diam = sorted(set(C.CUBE_BD_DIAMETERS_NM) | set(round(d, 1) for d in dls_diameters()))

    def geo_stage():
        Fc = np.ascontiguousarray(F[::2, ::2, ::2])
        geo, lt, access = geometry.summary(Fc, 2.0, lv, diam)
        th = 2 * geometry.throat_radius(F, tol=0.05)
        geo.update({"throat_diameter_x_nm": th[0], "throat_diameter_y_nm": th[1], "throat_diameter_z_nm": th[2],
                    "throat_diameter_mean_nm": float(np.nanmean(th))})
        access = [{**a, "accessible_fraction": float(np.mean(F > 0.5 * a["diameter_nm"])),
                   "spanning_share_of_accessible": geometry.spanning_fraction(F, 0.5 * a["diameter_nm"])} for a in access]
        hist = np.histogram(lt[Fc > 0], bins=np.arange(0, float(lt.max()) + 2.0, 1.0))
        return {"geometry": geo, "access": access, "lt_hist": hist, "lt_slice": lt[:, :, lt.shape[2] // 2].copy()}
    geo = cached("geometry", geo_stage)
    g = geo["geometry"]
    g["mesh_size_nm"] = float(lv ** -0.5)                 # from the fibre length density without bridges
    done(f"3D-Geometrie: Porengröße (größte einbeschriebene Kugel) Mittel {g['cavity_lt_mean_nm']:.1f} nm, Median "
         f"{g['cavity_lt_median_nm']:.1f}, 90 % {g['cavity_lt_p90_nm']:.1f} nm; Engstelle {g['throat_diameter_mean_nm']:.1f} nm; "
         f"größte Kugel {g['largest_sphere_diameter_nm']:.1f} nm")

    # ── 3 print check and STL ──
    def print_stage():
        import cc3d
        solid = F < 0
        lab = cc3d.connected_components(solid, connectivity=26)
        counts = np.bincount(lab.ravel())
        counts[0] = 0
        big = int(np.argmax(counts))
        vol = counts[1:]
        h = C.FIELD_H_NM
        scale = C.CUBE_PRINT_MM / L
        stl_dir = OUT / "stl"
        stl_dir.mkdir(parents=True, exist_ok=True)
        n_all = write_stl(stl_dir / f"{NAME}_cube_{int(L)}nm_{int(C.CUBE_PRINT_MM)}mm_all.stl", F, h, scale, f"hydrogel {NAME}")
        G = F.copy()
        G[(lab != big) & solid] = h                      # drop the loose parts
        n_big = write_stl(stl_dir / f"{NAME}_cube_{int(L)}nm_{int(C.CUBE_PRINT_MM)}mm_connected.stl", G, h, scale,
                          f"hydrogel {NAME} connected")
        loose = np.sort(vol[np.arange(1, len(counts)) != big])[::-1]
        return {"parts": int(len(vol)), "largest_share": float(counts[big] / vol.sum()), "loose_parts": int(len(loose)),
                "loose_volume_share": float(loose.sum() / vol.sum()),
                "loose_largest_voxels": loose[:10].tolist(), "triangles_all": n_all, "triangles_connected": n_big,
                "scale_mm_per_nm": scale, "fibre_diameter_printed_mm": C.CUBE_D_MEAN_NM * scale}
    pr = cached("print", print_stage)
    done(f"Druckprüfung: {pr['parts']} zusammenhängende Festkörper-Teile, größtes {pr['largest_share']:.1%} des Volumens, "
         f"{pr['loose_parts']} lose Teile ({pr['loose_volume_share']:.2%} des Volumens); Faser gedruckt "
         f"{pr['fibre_diameter_printed_mm']:.1f} mm, STL {pr['triangles_connected']} Dreiecke")

    # ── 4 diffusion ──
    def bd_stage():
        r_f = 0.5 * C.CUBE_D_MEAN_NM
        phi = net.stats["phi measured"]
        rows = []
        for d in diam:
            acc = next(a for a in geo["access"] if a["diameter_nm"] == d)
            f_h, kinv = diffusion.brinkman_factor(d, phi, r_f)
            row = {"diameter_nm": d, "D0_nm2_per_s": C.stokes_einstein_nm2_per_s(d),
                   "accessible_fraction": acc["accessible_fraction"],
                   "spanning_share_of_accessible": acc["spanning_share_of_accessible"],
                   "F_hydro": float(np.squeeze(f_h)), "brinkman_screening_length_nm": kinv}
            if acc["accessible_fraction"] == 0.0 or F.max() <= 0.5 * d + 2 * C.BD_SIGMA_NM:
                row.update(D_steric=0.0, D_steric_err=0.0, note="no accessible position")
            else:
                res = diffusion.simulate(F, C.FIELD_H_NM, net.box, d, n_particles=C.CUBE_BD_PARTICLES,
                                         total_steps=C.CUBE_BD_STEPS, n_records=36, seed=int(d * 10) + 1)
                est, err = diffusion.d_eff_ratio(res)
                row.update(D_steric=est, D_steric_err=err, rejection_rate=res["rejection_rate"], note="")
            row["D_total"] = row["D_steric"] * row["F_hydro"]
            rows.append(row)
            log(f"    d = {d:6.1f} nm: D/D0 steric {row['D_steric']:.4f}, hydro {row['F_hydro']:.3f}, total {row['D_total']:.4f}")
        return rows
    bd = cached("diffusion", bd_stage)
    done("Diffusion: " + ", ".join(f"{r['diameter_nm']:g} nm: {r['D_total']:.3f}" for r in bd if r["diameter_nm"] in (2, 5, 10, 20, 40)))

    # ── 5 SEM: synthetic image, HyPoPy, reconstruction ──
    def sem_stage():
        from hydrosim.recon import pipeline, synthetic as SY
        from hydrosim.recon.report_batch import rod_depth_lines
        from hydrosim.segmentation import hypopy_by_rule, reconstructed_rule_depths
        sc = SY.scene(net, "20mg_50nm_500kx_013", seed=C.CUBE_SEED)
        img, truth, px = sc["image"], sc["truth"], sc["pixel_nm"]
        pipeline.set_pixel_size(px)
        np.save(OUT / f"synthetic_sem_D{C.SEM_VISIBLE_DEPTH_NM:g}.npy", img.astype(np.float32))
        rec_dir = OUT / f"reconstruction_D{C.SEM_VISIBLE_DEPTH_NM:g}"
        rec_dir.mkdir(parents=True, exist_ok=True)
        pickle.dump({"truth": truth, "c": sc["c"], "z_top": sc["z_top"], "D_vis": sc["D_vis"],
                     "net": {"Lp_nm": C.CUBE_PERSISTENCE_NM}}, open(rec_dir / "truth.pkl", "wb"))
        summ = pipeline.run_array(img, dict(sc["meta"], file=f"synthetic_{NAME}"), rec_dir, log=lambda m: log("    " + m))
        # HyPoPy with the user's threshold rule: reconstructed axes (as for the measured images) and true axes
        rl, srec = rod_depth_lines(rec_dir)
        thr, first = reconstructed_rule_depths(srec)
        hp = hypopy_by_rule(img, [(v, d) for v, d, _ in rl], px, through_nm=thr, first_nm=first)
        hp_true = hypopy_by_rule(img, [(t["xy_px"], t["depth"]) for t in truth], px)
        return {"hypopy": hp, "hypopy_truth": hp_true, "n_pieces": sc["n_pieces"], "reconstruction": summ}
    sem = cached(f"sem_D{C.SEM_VISIBLE_DEPTH_NM:g}", sem_stage)
    hp = sem["hypopy"]
    done(f"SEM-Simulation: HyPoPy lose {hp['lt_mean_lose_nm']:.1f} nm (Porenanteil {hp['Porenanteil_lose']:.2f}), "
         f"restriktiv {hp['lt_mean_restriktiv_nm']:.1f} nm ({hp['Porenanteil_restriktiv']:.2f}); "
         f"Rekonstruktion: D_vis {sem['reconstruction']['visible_depth_nm']:.0f} nm, Lp 3D {sem['reconstruction']['Lp3d_nm']:.0f} nm")

    # ── outputs ──
    OUT.mkdir(parents=True, exist_ok=True)
    pd.DataFrame([g]).to_csv(OUT / f"{NAME}_geometry_3d.csv", index=False)
    pd.DataFrame(geo["access"]).to_csv(OUT / f"{NAME}_accessible_volume.csv", index=False)
    pd.DataFrame(bd).to_csv(OUT / f"{NAME}_diffusion.csv", index=False)
    summary = {"state": NAME, "L_nm": L, "phi": net.stats["phi measured"], "d_nm": C.CUBE_D_MEAN_NM,
               "Lp_nm": C.CUBE_PERSISTENCE_NM, "length_density_um_per_um3": lv * 1e6, "mesh_nm": lv ** -0.5,
               "net_stats": net.stats, "geometry": g, "print": pr, "sem": {k: v for k, v in sem.items()}}
    (OUT / f"{NAME}_summary.json").write_text(json.dumps(summary, indent=1, default=float), encoding="utf-8")
    done(f"Ausgaben in {OUT}")


if __name__ == "__main__":
    main()
