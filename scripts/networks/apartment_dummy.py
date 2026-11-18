"""
Dummy cube (user, 2026-10-28): an apartment of rooms (3-17 m^2, 2.60 m high) connected by doors instead of fibrils, run through
the same pore and diffusion tools as the hydrogel; particles 1, 50, 80 and 100 cm, free diffusion constants, BD step ~10 cm.
Geometry: hydrosim/apartment.py (periodic floor, lengths in cm), parameters APT_* in hydrosim/config.py.

Pores (geometric):
  rooms           clear floor areas of the plan (the truth), doors per room;
  3D              maximum inscribed sphere (local thickness, grid 2 x APT_GRID_CM), percolation throat (APT_GRID_CM),
                  SNOW pore network, accessible fraction and spanning share per particle;
  HyPoPy          local thickness and EDM on cuts at APT_CUT_Z_CM (horizontal = floor plan) and at the same x, y (vertical).
Mesh size (three readings, none is the fibril L_V^-1/2 of the hydrogel):
  chord           mean free chord 4 V_pore / S_wall (Cauchy; S from the voxel faces, exact for the axis-aligned walls);
  room spacing    sqrt(mean clear room area);
  Amsden xi       the user's _fit_xi (Amsden 2022 eq 3) of the long-time D/D0 of the mobile particles with r_f = half the
                  wall thickness (an analogue only: walls are plates, not fibres).
Diffusion: steric BD (diffusion.simulate, path check h / 2 against tunnelling through the 12 cm walls with 10 cm steps),
APT_BD_PARTICLES particles, APT_BD_STEPS steps at APT_STEP_CM; long-time D/D0 (d_eff_ratio) and D(t)/D0 = MSD / (6 D0 t),
t = steps * step^2 / (2 D0) with the free APT_D0_CM2_S. Step check: 1 and 80 cm again with APT_STEP_CHECK_CM (steps scaled
with (APT_STEP_CM / step)^2, same physical time). No hydrodynamics. Output OUTPUT_ROOT/apartment_dummy (cached per stage).
Figures: scripts/figures/figures_apartment_dummy.py.
"""

# Workflow: Network generation, calibration and multi-stage cube workflows.
# Run from file: scripts/networks/apartment_dummy.py (no command-line arguments).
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
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "diffusion"))  # script dependency
sys.path.insert(0, str(Path(__file__).resolve().parent))
from hydrosim import config as C  # noqa: E402
from hydrosim.hypopy_bridge import cross_sections

sys.stdout.reconfigure(encoding="utf-8")
warnings.filterwarnings("ignore")
OUT = C.OUTPUT_ROOT / "apartment_dummy"
H = C.APT_GRID_CM


def build():
    from hydrosim import apartment as ap
    path = OUT / "plan.pkl"
    if path.exists():
        plan = pickle.load(open(path, "rb"))
    else:
        plan = ap.make_plan(C.APT_W_CM, C.APT_WALL_CM, C.APT_ROOM_AREA_M2[0] * 1e4, C.APT_ROOM_AREA_M2[1] * 1e4, C.APT_SIDE_MIN_CM,
                            C.APT_DOOR_CM[0], C.APT_DOOR_MARGIN_CM, C.APT_P_STOP, C.APT_P_EXTRA_DOOR, H, C.APT_SEED)
        pickle.dump(plan, open(path, "wb"))
    pore = ap.voxels(plan, H, C.APT_ROOM_HEIGHT_CM, C.APT_DOOR_CM[1], C.APT_SLAB_CM)
    F = ap.distance_field(pore, H, int(np.ceil(0.5 * C.APT_ROOM_HEIGHT_CM / H)) + 4)
    return plan, pore, F


def wall_area_cm2(pore):
    """Pore / solid voxel faces (periodic) x h^2."""
    return float(sum(np.count_nonzero(pore != np.roll(pore, 1, axis=ax)) for ax in range(3)) * H ** 2)


def pores(plan, pore, F):
    from hydrosim import geometry
    from hydrosim.hypopy_bridge import cross_sections
    path = OUT / "pores.json"
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    t0 = time.time()
    areas = plan.areas_m2()
    deg = np.bincount(np.array([[d[0], d[1]] for d in plan.doors]).ravel(), minlength=len(plan.rooms))
    F2 = np.ascontiguousarray(F[::2, ::2, ::2])
    lt = geometry.local_thickness_3d(F2, 2 * H)
    v = lt[F2 > 0]
    lt_hist = np.histogram(v, bins=np.arange(0, v.max() + 8, 8))
    th = 2 * geometry.throat_radius(F, tol=0.5)
    # SNOW leaves out pores touching the grid border: roll half the slab below the floor (the x / y borders are wall lines)
    pn = geometry.pore_network(np.roll(F2, int(C.APT_SLAB_CM / (4 * H)), axis=2), 2 * H)
    vol = pore.size * H ** 3
    S = wall_area_cm2(pore)
    out = {"rooms": len(plan.rooms), "doors": len(plan.doors), "doors_per_room_mean": float(deg.mean()), "doors_per_room": deg.tolist(),
           "room_area_m2": areas.tolist(), "room_area_mean_m2": float(areas.mean()), "room_area_median_m2": float(np.median(areas)),
           "pore_fraction": float(pore.mean()), "lt3d_mean_cm": float(v.mean()), "lt3d_median_cm": float(np.median(v)),
           "lt3d_p90_cm": float(np.percentile(v, 90)), "largest_sphere_cm": float(2 * F.max()),
           "lt_hist": [lt_hist[0].tolist(), lt_hist[1].tolist()], "throat_cm_xyz": th.tolist(), "throat_cm": float(np.nanmean(th)),
           "pore_network": {"n_pores": pn["n_pores"], "n_throats": pn["n_throats"], "coordination": pn["coordination"],
                            "pore_d_mean_cm": float(pn["pore_d"].mean()), "pore_d_median_cm": float(np.median(pn["pore_d"])),
                            "throat_d_mean_cm": float(pn["throat_d"].mean()), "pore_d_cm": pn["pore_d"].tolist(),
                            "throat_d_cm": pn["throat_d"].tolist()},
           "mesh": {"chord_cm": 4 * pore.mean() * vol / S, "room_spacing_cm": float(np.sqrt(areas.mean()) * 100), "wall_area_per_volume_1_cm": S / vol},
           "access": [{"diameter_cm": d, "accessible_fraction": float(np.mean(F > 0.5 * d)),
                       "spanning_share": geometry.spanning_fraction(F2, 0.5 * d)} for d in C.APT_PARTICLES_CM]}
    np.save(OUT / "lt3d.npy", lt.astype(np.float16))
    print(f"pores: {out['rooms']} rooms ({areas.min():.1f}-{areas.max():.1f} m^2, mean {areas.mean():.1f}), {out['doors']} doors | "
          f"3D max. sphere mean {out['lt3d_mean_cm']:.0f} cm (median {out['lt3d_median_cm']:.0f}), throat {out['throat_cm']:.1f} cm, "
          f"SNOW pores {out['pore_network']['pore_d_mean_cm']:.0f} cm ({pn['n_pores']}) | chord {out['mesh']['chord_cm']:.0f} cm "
          f"({(time.time() - t0) / 60:.1f} min)", flush=True)
    cuts, _ = cross_sections(F, H, C.APT_CUT_Z_CM, verbose=False)        # HyPoPy: lengths come out in cm (px size h / 1000 'um')
    np.savez_compressed(OUT / "cuts.npz", **{f"z{z:g}": np.take(F, int(round(z / H)), axis=2) > 0 for z in C.APT_CUT_Z_CM})
    out["hypopy"] = {"cuts": cuts}
    for name, sel in (("floor_plan", ("z",)), ("vertical", ("x", "y"))):
        lt2 = np.array([c["lt_mean_nm"] for c in cuts if c["axis"] in sel]); edm = np.array([c["edm_nm"] for c in cuts if c["axis"] in sel])
        out["hypopy"][name] = {"lt_mean_cm": [float(lt2.mean()), float(lt2.std(ddof=1))], "edm_cm": [float(edm.mean()), float(edm.std(ddof=1))]}
    for c in cuts:
        print(f"  HyPoPy cut {c['axis']} = {c['position_nm']:g} cm: pore {c['pore_fraction']:.3f}, LT {c['lt_mean_nm']:.0f} cm, "
              f"EDM {c['edm_nm']:.0f} cm", flush=True)
    path.write_text(json.dumps(out, indent=1, default=float), encoding="utf-8")
    return out


def run_bd(F, d, step, steps, seed):
    from hydrosim import diffusion
    path = OUT / f"bd_d{d:g}_step{step:g}.json"
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    t0 = time.time()
    box = tuple(float(s * H) for s in F.shape)
    D0 = C.APT_D0_CM2_S[d]
    res = diffusion.simulate(F, H, box, d, n_particles=C.APT_BD_PARTICLES, total_steps=steps, n_records=60, sigma=step, seed=seed,
                             path_check=0.5 * H)
    r, e = diffusion.d_eff_ratio(res)
    t = res["records"] * step ** 2 / (2 * D0)
    out = {"diameter_cm": d, "step_cm": step, "steps": steps, "D0_cm2_s": D0, "ratio": r, "ratio_se": e,
           "rejection_rate": res["rejection_rate"], "t_s": t.tolist(), "msd_cm2": res["msd"].tolist(),
           "D_t_ratio": (res["msd"] / (6 * D0 * t)).tolist(), "rms_end_cm": float(np.sqrt(res["msd"][-1])),
           "minutes": (time.time() - t0) / 60}
    path.write_text(json.dumps(out, indent=1, default=float), encoding="utf-8")
    print(f"  d {d:g} cm, step {step:g} cm: long-time D/D0 {r:.4f} ± {e:.4f}, rms {out['rms_end_cm'] / 100:.1f} m, "
          f"rejected {res['rejection_rate']:.3f} ({out['minutes']:.1f} min)", flush=True)
    return out


def amsden_xi(rows, pore_out):
    """The user's one-parameter Amsden fit (_fit_xi) with r_f = half the wall thickness, mobile particles."""
    from scripts.diffusion.diffusion_match_chapter import user_amsden
    A = user_amsden()
    pts = [(r["diameter_cm"], r["ratio"], r["ratio_se"]) for r in rows
           if 0 < r["ratio"] < 1 and next(a for a in pore_out["access"] if a["diameter_cm"] == r["diameter_cm"])["spanning_share"] > 0]
    if not pts:
        return None
    d, y, e = map(np.array, zip(*pts))
    xi, xe = A._fit_xi(d / 2, y, e, 0.5 * C.APT_WALL_CM)
    return {"xi_cm": xi, "xi_err_cm": xe, "r_f_cm": 0.5 * C.APT_WALL_CM, "diameters_cm": d.tolist()}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    plan, pore, F = build()
    print(f"apartment: {len(plan.rooms)} rooms, {len(plan.doors)} doors, grid {F.shape}, field max {F.max():.0f} cm "
          f"({(time.time() - t0) / 60:.1f} min)", flush=True)
    p = pores(plan, pore, F)
    print("BD", flush=True)
    main_rows = [run_bd(F, d, C.APT_STEP_CM, C.APT_BD_STEPS, seed=10 + k) for k, d in enumerate(C.APT_PARTICLES_CM)]
    check = [run_bd(F, d, s, int(round(C.APT_BD_STEPS * (C.APT_STEP_CM / s) ** 2)), seed=50 + k)
             for k, (d, s) in enumerate((d, s) for d in (1.0, 80.0) for s in C.APT_STEP_CHECK_CM)]
    xi = amsden_xi(main_rows, p)
    summary = {"pores": {k: v for k, v in p.items() if k not in ("lt_hist", "pore_network", "hypopy", "room_area_m2", "doors_per_room")}
               | {"snow_pore_mean_cm": p["pore_network"]["pore_d_mean_cm"], "snow_throat_mean_cm": p["pore_network"]["throat_d_mean_cm"],
                  "hypopy": {k: p["hypopy"][k] for k in ("floor_plan", "vertical")}},
               "mesh": p["mesh"] | {"amsden": xi},
               "diffusion": [{k: r[k] for k in ("diameter_cm", "step_cm", "steps", "D0_cm2_s", "ratio", "ratio_se", "rejection_rate", "rms_end_cm")}
                             for r in main_rows + check],
               "params": {k: getattr(C, k) for k in dir(C) if k.startswith("APT_")}}
    (OUT / "summary.json").write_text(json.dumps(summary, indent=1, default=float), encoding="utf-8")
    if xi:
        print(f"Amsden xi {xi['xi_cm']:.0f} ± {xi['xi_err_cm']:.0f} cm (r_f {xi['r_f_cm']:g} cm, d {xi['diameters_cm']})", flush=True)
    print("done", OUT, f"({(time.time() - t0) / 60:.1f} min)", flush=True)


if __name__ == "__main__":
    main()
