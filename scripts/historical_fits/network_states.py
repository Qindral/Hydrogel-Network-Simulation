"""
Full pipeline for two network states (compute stage):
  wet      phi = c / rho = 1.48 % (20 mg/mL, 1.35 g/cm^3), the hydrated gel
  sem_fit  phi = q * 1.48 % with the best-fitting q and Lp of sem_parameter_fit.py,
           the network whose simulated SEM images match the measured HyPoPy results
Both use the fitted persistence length and the same SEM detector model (calibrated on sem_fit).

Per state:
 1. SEM: three network realisations of the periodic SEM block, two cuts each (6 images);
    detector model calibrated against the reference images; thresholds from the geometry
    (max IoU with the top-layer and through-pore truth masks); images written as calibrated
    OME-TIFF and measured by HyPoPy (unchanged legacy batch with figures, plus the same
    HyPoPy functions on the truth masks = pore size from the geometry in 2D).
 2. Geometry: periodic cube, exact distance field (1 nm grid), 3D cavity size (local
    thickness), throat diameter (percolation), accessible and spanning volume per particle
    size, mesh size; STL of the block scaled for 3D printing.
 3. Diffusion: BD of particles (steric) in the cube, D_eff / D0 per diameter, MSD in physical
    time (Stokes-Einstein D0 at 20 degC in water); steric x hydrodynamic (Phillips/Brinkman).

Reads:  cache/reference.pkl, cache/sem_sweep.pkl (from sem_parameter_fit.py)
Writes: cache/state_<name>.pkl, sem_images/<name>/*.tif and a HyPoPy result folder,
        geometry/<name>_block.stl, tables in <state> subfolders, network_states_exclusions.csv
Used by: figures.py
"""

# Workflow: Historical SEM densification experiments (kept reproducible).
# Run from file: scripts/historical_fits/network_states.py (no command-line arguments).
# Model parameters and result/cache locations remain in hydrosim.config.
from __future__ import annotations

import os
import pickle
import sys
import time
import warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from hydrosim import config as C  # noqa: E402

# ── Configuration ──
STATE_CUBE_NM = {"wet": 600.0, "sem_fit": 300.0}     # PROPOSED, >= ~7 mesh sizes per state
SEM_SEEDS = (11, 12, 13)                             # PROPOSED
CUBE_SEED = 21                                       # PROPOSED
BD_STEPS = {"wet": 3_000_000, "sem_fit": 1_500_000}  # PROPOSED, free rms 600 / 420 nm
BD_PARTICLES = 32768                                 # PROPOSED
BD_DIAMETERS_FINE = {                                # PROPOSED, curve D/D0 vs diameter
    "wet": (2, 5, 10, 15, 20, 30, 40, 50, 60, 70, 80, 90, 100, 110, 120, 140, 160),
    "sem_fit": (1, 2, 3, 4, 5, 6, 8, 10, 12, 14, 16, 18, 20, 24, 28, 32, 40),
}
N_WORKERS = 6
PREP = {"rolling_ball_px": 0.0, "blur_sigma_px": 3.1, "sharpen_amount": 1.9, "contrast_clip": 0.04}
# median preprocessing of the 11 reference images (sem_parameter_refine.reference_preprocessing)


def dls_diameters():
    sys.path.insert(0, str(C.HYDRO_ANALYSIS_ROOT))
    from hydro_analysis.core.io import get_dls_labels
    return {float(k): float(v) for k, v in get_dls_labels().items()}     # nominal -> DLS diameter


def best_fit():
    """Chosen fit parameters (config, from sem_parameter_refine.py; open decision)."""
    return C.SEM_FIT_Q, C.SEM_FIT_PERSISTENCE_NM


def sem_job(q, lp, seed):
    warnings.filterwarnings("ignore")
    from hydrosim import sem
    from hydrosim.network import NetworkParams, build_network
    net = build_network(NetworkParams(box=C.SEM_BOX_NM, phi_target=C.PHI_WET * q, persistence_nm=lp,
                                      seed=seed), verbose=False)
    out = []
    for z0 in C.SEM_CUT_PLANES_NM:
        dm = sem.cast_depth(net, z0)
        out.append({"seed": seed, "z0_nm": z0, "stats": net.stats, "depth": dm.depth.astype(np.float32),
                    "cos": dm.cos_tilt.astype(np.float32), "signal": sem.signal(dm).astype(np.float32)})
    return out


def measure_job(image, truth_top, truth_through, low, high, prep):
    """HyPoPy on the simulated image (as is, and with the reference median preprocessing as a
    sensitivity variant, thresholds again from the geometry) and on the truth masks (2D geometry)."""
    warnings.filterwarnings("ignore")
    from hydrosim import hypopy_bridge as hb
    from hydrosim.segmentation import calibrate_threshold
    import preprocessing
    px_um = C.SEM_PIXEL_NM / 1000.0
    sim = hb.hypopy_metrics(image, low, high, px_um)
    proc = preprocessing.apply(image, **prep)
    pl, il, _, _ = calibrate_threshold(proc, truth_top)
    pr, ir, _, _ = calibrate_threshold(proc, truth_through)
    sim_prep = {**hb.hypopy_metrics(proc, pl, pr, px_um), "iou_lose": il, "iou_restriktiv": ir}
    lt = hb.batch_unthresholded.lt
    geo = {}
    for cat, mask in (("lose", truth_top), ("restriktiv", truth_through)):
        geo[f"Porenanteil_{cat}"] = float(mask.mean())
        geo[f"lt_mean_{cat}_nm"], geo[f"lt_median_{cat}_nm"] = lt.summary(lt.local_thickness(mask), mask, px_um)
        stats = hb.Analysis_neu._compute_pore_stats(mask.astype(np.uint8), mask.astype(np.uint8), 1.0 / px_um)
        geo[f"edm_{cat}_nm"] = stats["expectation_value_um"] * 1000.0
        for k, v in hb.shape_summary(mask, px_um).items():
            geo[f"{k}_{cat}"] = v
    geo["hypopy_pore_diameter_nm"] = 0.5 * (geo["edm_lose_nm"] + geo["edm_restriktiv_nm"])
    return sim, sim_prep, geo


def run_sem(name, q, lp, ref, acfs, pool, excl, app=None):
    from hydrosim import sem
    from hydrosim.hypopy_bridge import run_batch, write_sem_tiff
    from hydrosim.segmentation import calibrate_threshold
    items = [it for f in [pool.submit(sem_job, q, lp, s) for s in SEM_SEEDS] for it in f.result()]
    app_info = None
    if app is None:   # one detector for all states, calibrated on the state that matches the reference
        app, app_info = sem.calibrate_appearance([it["signal"] for it in items], ref, acfs)
    rng = np.random.default_rng([int(q * 1000), int(lp), 99])
    folder = C.OUTPUT_ROOT / "sem_images" / name
    folder.mkdir(parents=True, exist_ok=True)
    names, thresholds, futs = [], {}, []
    for it in items:
        img, mean = sem.form_image(it["signal"].astype(float), app, rng)
        dm = sem.DepthMap(it["depth"].astype(float), it["cos"].astype(float), it["z0_nm"], C.SEM_PIXEL_NM)
        truth = sem.truth_masks(dm)
        t_l, iou_l, lv, li = calibrate_threshold(img, truth["top_layer"])
        t_r, iou_r, rv, ri = calibrate_threshold(img, truth["through"])
        fname = f"sim_{name}_s{it['seed']}_z{int(it['z0_nm'])}.tif"
        write_sem_tiff(folder / fname, img, C.SEM_PIXEL_NM)
        names.append(fname)
        thresholds[fname] = {"low": t_l, "high": t_r}
        it.update(image=img, truth_top=truth["top_layer"], truth_through=truth["through"], low=t_l, high=t_r,
                  iou_lose=iou_l, iou_restriktiv=iou_r, iou_curve_lose=(lv, li), iou_curve_restriktiv=(rv, ri),
                  file=fname)
        futs.append(pool.submit(measure_job, img, truth["top_layer"], truth["through"], t_l, t_r, PREP))
    rows = []
    for it, f in zip(items, futs):
        sim, sim_prep, geo = f.result()
        base = {"state": name, "file": it["file"], "seed": it["seed"], "z0_nm": it["z0_nm"],
                "phi_measured": it["stats"]["phi measured"], "iou_lose": it["iou_lose"],
                "iou_restriktiv": it["iou_restriktiv"]}
        rows.append({**base, "source": "SEM simulation + HyPoPy", **sim})
        rows.append({**base, "source": "SEM simulation, reference preprocessing + HyPoPy", **sim_prep})
        rows.append({**base, "source": "geometry truth mask + HyPoPy", **geo})
    print(f"  {name}: HyPoPy legacy batch on {len(names)} simulated images ...", flush=True)
    hypopy_out = run_batch(folder, names, thresholds, folder, f"HyPoPy_{name}")
    for it in items[1:]:
        for k in ("depth", "cos", "signal", "image", "truth_top", "truth_through"):
            it.pop(k)
    return pd.DataFrame(rows), app, app_info, items, str(hypopy_out)


def write_stl(path, F, h, scale_mm_per_nm, name):
    from skimage.measure import marching_cubes
    pad = np.pad(F, 1, mode="wrap")      # closes the periodic surface at the block faces
    verts, faces, _, _ = marching_cubes(-pad, level=0.0, spacing=(h, h, h))
    verts = (verts - h) * scale_mm_per_nm
    tri = verts[faces].astype(np.float32)
    nrm = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    a2 = np.linalg.norm(nrm, axis=1)
    keep = a2 > 0
    rec = np.zeros(int(keep.sum()), dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("attr", "<u2")])
    rec["n"], rec["v"] = nrm[keep] / a2[keep, None], tri[keep]
    with open(path, "wb") as fh:
        fh.write(name.encode()[:80].ljust(80, b" "))
        fh.write(np.uint32(len(rec)).tobytes())
        fh.write(rec.tobytes())
    return len(rec)


def run_cube(name, q, lp, diameters, excl):
    from hydrosim import diffusion, field, geometry
    from hydrosim.network import NetworkParams, build_network
    L = STATE_CUBE_NM[name]
    t0 = time.perf_counter()
    net = build_network(NetworkParams(box=(L, L, L), phi_target=C.PHI_WET * q, persistence_nm=lp,
                                      seed=CUBE_SEED), verbose=True)
    F = field.full_field(net, C.FIELD_H_NM)
    lv = net.total_length_nm() / L ** 3
    print(f"  {name}: field {F.shape}, F max {F.max():.1f} nm ({time.perf_counter() - t0:.0f} s)", flush=True)
    all_d = sorted(set(diameters["fine"]) | set(diameters["dls"]))
    Fc = np.ascontiguousarray(F[::2, ::2, ::2])          # exact F on the 2 nm sub-grid
    geo, lt, access = geometry.summary(Fc, 2.0, lv, all_d)
    geo["throat_diameter_x_nm"], geo["throat_diameter_y_nm"], geo["throat_diameter_z_nm"] = \
        2 * geometry.throat_radius(F, tol=0.05)
    geo["throat_diameter_mean_nm"] = float(np.nanmean([geo[f"throat_diameter_{a}_nm"] for a in "xyz"]))
    access = [{**a, "accessible_fraction": float(np.mean(F > 0.5 * a["diameter_nm"])),
               "spanning_share_of_accessible": geometry.spanning_fraction(F, 0.5 * a["diameter_nm"])}
              for a in access]
    lt_hist = np.histogram(lt[Fc > 0], bins=np.arange(0, float(lt.max()) + 2.0, 1.0))
    print(f"  {name}: geometry {geo} ({time.perf_counter() - t0:.0f} s)", flush=True)
    stl_dir = C.OUTPUT_ROOT / "geometry"
    stl_dir.mkdir(parents=True, exist_ok=True)
    scale = 120.0 / L                                     # block printed at 120 mm, as BOX_MM of the print script
    n_tri = write_stl(stl_dir / f"{name}_block_{int(L)}nm_120mm.stl", Fc, 2.0, scale, f"hydrogel {name}")
    # diffusion
    r_f = 0.5 * C.FIBRIL_DIAMETER_MEAN_NM
    phi_cube = net.stats["phi measured"]
    bd = []
    for d in all_d:
        acc = next(a for a in access if a["diameter_nm"] == d)
        hydro_ok = phi_cube < np.exp(-0.931)
        f_h, kinv = diffusion.brinkman_factor(d, phi_cube, r_f) if hydro_ok else (np.nan, np.nan)
        row = {"state": name, "diameter_nm": d, "is_dls_size": d in diameters["dls"],
               "D0_nm2_per_s": C.stokes_einstein_nm2_per_s(d), **{k: acc[k] for k in acc if k != "diameter_nm"},
               "F_hydro": float(np.squeeze(f_h)), "brinkman_screening_length_nm": kinv}
        if acc["accessible_fraction"] == 0.0 or F.max() <= 0.5 * d + 2 * C.BD_SIGMA_NM:
            row.update(D_steric=0.0, D_steric_err=0.0, note="no accessible position in the block")
            excl.append({"file": f"cube {name}", "step": "BD", "parameter": f"d = {d} nm", "n_before": 1,
                         "n_after": 0, "reason": "sphere does not fit anywhere in the network; D set to 0"})
            bd.append({**row, "records": None, "msd": None})
            continue
        res = diffusion.simulate(F, C.FIELD_H_NM, net.box, d, n_particles=BD_PARTICLES,
                                 total_steps=BD_STEPS[name], n_records=36, seed=int(d * 10) + 1)
        est, err = diffusion.d_eff_ratio(res)
        dt = C.BD_SIGMA_NM ** 2 / (2.0 * row["D0_nm2_per_s"])
        row.update(D_steric=est, D_steric_err=err, rejection_rate=res["rejection_rate"], dt_s=dt,
                   t_max_s=float(res["records"][-1] * dt), note="")
        bd.append({**row, "records": res["records"], "msd": res["msd"]})
        print(f"    d = {d:6.1f} nm: D/D0 steric = {est:.4f} +- {err:.4f}, F_hydro = {row['F_hydro']:.3f}, "
              f"accessible {acc['accessible_fraction']:.3f}, spanning share {acc['spanning_share_of_accessible']:.3f}",
              flush=True)
    for r in bd:
        r["D_total"] = r["D_steric"] * r["F_hydro"] if np.isfinite(r["F_hydro"]) else np.nan
    slice_mid = {"F_xy": F[:, :, F.shape[2] // 2].copy(), "lt_xy": lt[:, :, lt.shape[2] // 2].copy()}
    lines = [(l, r) for l, r in zip(net.lines, net.radii)]
    return {"net_stats": net.stats, "geometry": geo, "access": access, "lt_hist": lt_hist, "bd": bd,
            "stl_triangles": n_tri, "slice": slice_mid, "lines": lines, "box": net.box,
            "phi_cube": phi_cube, "time_s": time.perf_counter() - t0}


def main():
    warnings.filterwarnings("ignore")
    q_best, lp_best = best_fit()
    with open(C.CACHE_DIR / "reference.pkl", "rb") as fh:
        ref, acfs, ref_excl = pickle.load(fh)
    dls = dls_diameters()
    excl = []
    states = {"sem_fit": q_best, "wet": 1.0}      # sem_fit first: its detector calibration is reused
    app = None
    print(f"best fit: q = {q_best}, Lp = {lp_best} nm", flush=True)
    for name, q in states.items():
        t0 = time.perf_counter()
        print(f"=== state {name}: q = {q}, phi = {C.PHI_WET * q:.4f}, Lp = {lp_best} nm", flush=True)
        with ProcessPoolExecutor(max_workers=N_WORKERS) as pool:
            sem_table, app, app_info, items, hypopy_out = run_sem(name, q, lp_best, ref, acfs, pool, excl, app)
        cube = run_cube(name, q, lp_best, {"fine": BD_DIAMETERS_FINE[name], "dls": tuple(dls.values())}, excl)
        out = {"name": name, "q": q, "persistence_nm": lp_best, "phi_target": C.PHI_WET * q,
               "sem_table": sem_table, "appearance": app, "appearance_info": app_info, "sem_items": items,
               "hypopy_batch_folder": hypopy_out, "cube": cube, "dls": dls}
        with open(C.CACHE_DIR / f"state_{name}.pkl", "wb") as fh:
            pickle.dump(out, fh)
        d = C.OUTPUT_ROOT / name
        d.mkdir(parents=True, exist_ok=True)
        sem_table.to_csv(d / f"{name}_sem_hypopy_and_geometry.csv", index=False)
        pd.DataFrame([cube["geometry"]]).to_csv(d / f"{name}_geometry_3d.csv", index=False)
        pd.DataFrame(cube["access"]).to_csv(d / f"{name}_accessible_volume.csv", index=False)
        pd.DataFrame([{k: v for k, v in r.items() if k not in ("records", "msd")} for r in cube["bd"]]) \
            .to_csv(d / f"{name}_diffusion.csv", index=False)
        print(f"=== state {name} done in {time.perf_counter() - t0:.0f} s", flush=True)
    pd.DataFrame(excl, columns=["file", "step", "parameter", "n_before", "n_after", "reason"]) \
        .to_csv(C.OUTPUT_ROOT / "network_states_exclusions.csv", index=False)


if __name__ == "__main__":
    main()
