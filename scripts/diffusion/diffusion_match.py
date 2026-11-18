"""
Network matched to the measured particle diffusion (user, 2026-10-13): vary fibre volume fraction and fibril (contour)
length (MATCH_POINTS) of the rigid network until D/D0 and the anomalous exponent n of the six SPT particle sizes agree
with the measurement. Every point: periodic cube MATCH_L_NM -> distance field -> 3D pore size -> SPT-like tracks of every
size that fits (hydrosim/spt.py: BD + Brinkman, 60 fps, SPT_SIM_FRAMES frames, SPT_SIM_PARTICLES tracks in
SPT_SIM_GROUPS 'files') -> D_gel / D_water, n, Amsden and exponent fit exactly as amsden_fit.py (functions imported).

Score: sqrt(mean z^2) over D/D0 (35, 50 nm; z with the measured file-to-file SD), n (35, 50 nm; same) and the 100 nm
particles (measured immobile: z = D/D0 / 0.02, PROPOSED tolerance). Output OUTPUT_ROOT/diffusion_match.
"""

# Workflow: Brownian dynamics, SPT and transport fits.
# Run from file: scripts/diffusion/diffusion_match.py (no command-line arguments).
# Model parameters and result/cache locations remain in hydrosim.config.
from __future__ import annotations

import json
import pickle
import sys
import time
import warnings
from collections import defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from hydrosim import config as C  # noqa: E402
from hydrosim.transport_analysis import fit_amsden, fit_exponent, per_file, series, stats  # noqa: E402
from hydrosim.transport_analysis import fit_amsden
from hydrosim.transport_analysis import fit_exponent
from hydrosim.transport_analysis import per_file
from hydrosim.transport_analysis import series
from hydrosim.transport_analysis import stats

sys.stdout.reconfigure(encoding="utf-8")
warnings.filterwarnings("ignore")
OUT = C.OUTPUT_ROOT / "diffusion_match"
IMMOBILE_TOL = 0.02          # PROPOSED: D/D0 of the 100 nm particles counted as 'immobile' within this


def water_runs(nominal, d, D0):
    """Free diffusion with the same evaluation (cached per size)."""
    from hydrosim import spt
    path = OUT / f"water_{int(nominal)}nm.npz"
    if path.exists():
        return np.load(path)["disp"]
    free = np.full((40, 40, 40), 1e3, dtype=np.float32)
    disp, _ = spt.simulate_tracks(free, 25.0, (1000.0,) * 3, d, D0, 1.0, C.SPT_FPS, C.SPT_SIM_FRAMES, C.SPT_SIM_PARTICLES,
                                  seed=int(nominal) + 7)
    np.savez_compressed(path, disp=disp)
    return disp


def groups(disp, loc=0.0):
    from hydrosim import spt
    D, n = [], []
    for g in np.array_split(np.arange(disp.shape[1]), C.SPT_SIM_GROUPS):
        r = spt.analyse(spt.tracks_dataframe(disp[:, g], C.SPT_MPP_UM, loc_sd_nm=loc, seed=int(g[0]) + 1), C.SPT_MPP_UM, C.SPT_FPS)
        D.append(r["D_um2_per_s"]); n.append(r["exponent"])
    return {"D": D, "n": n}


def run_point(phi, lc, maps, nominal):
    from hydrosim import diffusion, field, geometry, spt
    from hydrosim.network import NetworkParams, build_network
    name = f"phi{phi:.3f}_Lc{lc:g}"
    path = OUT / name / "point.json"
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    (OUT / name).mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    L = C.MATCH_L_NM
    p = NetworkParams(box=(L, L, L), phi_target=phi, persistence_nm=C.CUBE_PERSISTENCE_NM, contour_nm=lc,
                      d_mean_nm=C.CUBE_D_MEAN_NM, d_sd_nm=C.CUBE_D_SD_NM, adhesion_gap_nm=C.CUBE_ADHESION_GAP_NM, seed=C.MATCH_SEED)
    net = build_network(p, verbose=False)
    pickle.dump(net, open(OUT / name / "network.pkl", "wb"))
    lv = sum(np.linalg.norm(np.diff(l_, axis=0), axis=1).sum() for l_, k in zip(net.lines, net.kinds) if k in ("fibril", "end")) / L ** 3
    F = field.full_field(net, C.FIELD_H_NM).astype(np.float32)
    geo, _, _ = geometry.summary(np.ascontiguousarray(F[::2, ::2, ::2]), 2.0, lv, [35.0])
    th = 2 * geometry.throat_radius(F, tol=0.05)
    phi_m = net.stats["phi measured"]
    gel = {}
    info = {}
    for nom in nominal:
        d = float(maps["size_override_nm"][nom])
        D0 = maps["dls_D_um2_per_s"][nom] * 1e6
        f_h = float(np.squeeze(diffusion.brinkman_factor(d, phi_m, 0.5 * C.CUBE_D_MEAN_NM)[0]))
        acc = float(np.mean(F > 0.5 * d))
        info[nom] = {"accessible_fraction": acc, "F_hydro": f_h}
        if acc == 0 or F.max() <= 0.5 * d + 2 * C.BD_SIGMA_NM:
            continue
        try:
            disp, _ = spt.simulate_tracks(F, C.FIELD_H_NM, net.box, d, D0, f_h, C.SPT_FPS, C.SPT_SIM_FRAMES,
                                          C.SPT_SIM_PARTICLES, seed=int(nom) + 3)
        except RuntimeError:
            info[nom]["placement_failed"] = True
            continue
        gel[nom] = groups(disp)
    out = {"name": name, "phi_target": phi, "phi": phi_m, "contour_nm": lc, "fibrils": net.stats["fibrils"],
           "length_density_um_per_um3": lv * 1e6, "mesh_nm": lv ** -0.5, "cavity_lt_mean_nm": geo["cavity_lt_mean_nm"],
           "throat_nm": float(np.nanmean(th)), "largest_sphere_nm": geo["largest_sphere_diameter_nm"],
           "gel": {str(k): v for k, v in gel.items()}, "info": {str(k): v for k, v in info.items()}, "minutes": (time.time() - t0) / 60}
    path.write_text(json.dumps(out, indent=1, default=float), encoding="utf-8")
    return out


def evaluate(pt, water, nominal, xs, dsz, meas):
    gel = defaultdict(lambda: {"D": [], "n": []})
    for k, v in pt["gel"].items():
        gel[float(k)] = v
    # sizes that do not fit or never move count as D = 0 (as the measured immobile sizes)
    r, e, nm, nsd = series(gel, water, nominal, xs)
    for i, s in enumerate(nominal):
        if s <= C.AMSDEN_IMMOBILE_NOMINAL_NM and not np.isfinite(r[i]):
            r[i], e[i] = 0.0, 0.0
    # 100 nm and above: series() forces 0 like the user's script; check the simulated mobility separately
    mob100 = None
    if "100.0" in pt["gel"]:
        g, w = pt["gel"]["100.0"], water[100.0]
        mob100 = stats(g["D"])[0] / stats(w["D"])[0]
    nfiles = np.array([len(gel[s]["n"]) for s in nominal], float)
    n_se = np.where(nfiles > 1, nsd / np.sqrt(np.maximum(nfiles, 1)), np.nan)
    xi = fit_amsden(xs, r, e)
    ef = fit_exponent(dsz, nm, n_se)
    z = []
    for i, s in enumerate((20.0, 50.0)):
        j = nominal.index(s)
        z.append((r[j] - meas["ratio"][j]) / meas["ratio_sd"][j])
        z.append(((nm[j] if np.isfinite(nm[j]) else 0.0) - meas["n"][j]) / meas["n_sd"][j])
    z.append((mob100 or 0.0) / IMMOBILE_TOL)
    return {"ratio": r.tolist(), "ratio_err": e.tolist(), "n": nm.tolist(), "n_se": n_se.tolist(), "xi_amsden": xi,
            "exponent_fit": ef, "mobility_100nm": mob100, "z": z, "score": float(np.sqrt(np.mean(np.square(z))))}


def main():
    sys.path.insert(0, str(C.HYDRO_ANALYSIS_ROOT))
    from hydro_analysis.core.io import get_dls_reference_maps, get_dls_sizes
    OUT.mkdir(parents=True, exist_ok=True)
    maps, sizes = get_dls_reference_maps(), get_dls_sizes()
    nominal = sorted(maps["size_override_nm"])
    xs = np.array([float(maps["size_override_nm"][s]) for s in nominal])
    dsz = np.array([float(sizes.get(s, maps["size_override_nm"][s])) for s in nominal])
    # measured reference, as in amsden_fit.py
    mg, mw = per_file(C.SPT_FILES_GEL), per_file(C.SPT_FILES_WATER)
    mr, me, mn, mnsd = series(mg, mw, nominal, xs)
    meas = {"ratio": mr.tolist(), "ratio_sd": [max(v, 1e-3) if np.isfinite(v) else np.nan for v in me], "n": mn.tolist(),
            "n_sd": mnsd.tolist(), "xi_amsden": fit_amsden(xs, mr, me)}
    print("measured: D/D0 35/50 nm", [round(v, 3) for v in mr[:2]], "n", [round(v, 2) for v in mn[:2]], "xi", meas["xi_amsden"], flush=True)
    water = {}
    for nom in nominal:
        if nom <= 100.0:
            d = float(maps["size_override_nm"][nom])
            water[nom] = groups(water_runs(nom, d, maps["dls_D_um2_per_s"][nom] * 1e6))
    rows = []
    for phi, lc in C.MATCH_POINTS:
        pt = run_point(phi, lc, maps, nominal)
        ev = evaluate(pt, water, nominal, xs, dsz, meas)
        row = {k: pt[k] for k in ("name", "phi_target", "phi", "contour_nm", "fibrils", "mesh_nm", "cavity_lt_mean_nm", "throat_nm",
                                  "largest_sphere_nm", "minutes")} | ev
        rows.append(row)
        print(f"{pt['name']}: score {ev['score']:.2f} | D/D0 35 {ev['ratio'][0]:.3f}, 50 {ev['ratio'][1]:.3f}, 100 nm mobility "
              f"{(ev['mobility_100nm'] or 0):.3f} | n 35 {ev['n'][0]:.2f}, 50 {ev['n'][1]:.2f} | Amsden xi "
              f"{(ev['xi_amsden'] or [np.nan])[0]:.1f} nm | pores 3D {pt['cavity_lt_mean_nm']:.0f} nm, throat {pt['throat_nm']:.0f} nm, "
              f"largest {pt['largest_sphere_nm']:.0f} nm ({pt['minutes']:.1f} min)", flush=True)
    rows.sort(key=lambda r: r["score"])
    (OUT / "diffusion_match.json").write_text(json.dumps({"measured": meas, "rows": rows}, indent=1, default=float), encoding="utf-8")
    print("best:", rows[0]["name"], f"score {rows[0]['score']:.2f}", flush=True)
    print("done", OUT, flush=True)


if __name__ == "__main__":
    main()
