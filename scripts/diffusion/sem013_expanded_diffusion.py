"""
Diffusion through the reconstructed network of image 013 (user, 2026-11-20, docs/task_sem_resolution_diffusion.md, image 4 of the task;
images 1-3: scripts/analysis/sem_crops_resolution.py).

Network: the 3D reconstruction of D13_IMAGE (Rekonstruktion_Batch; fibrils and junctions as scripts/expansion/expansion_network.py,
open slab = field of view x visible depth). Expansion: the isotropic expansion of that slab with the weighting D13_VARIANT
(hydrosim/expand.py, quasi-static continuation in steps of at most EXPAND_LAMBDA_STEP). States from the cache of expansion_network.py
(OUTPUT_ROOT/expansion/tasks/<image>__<variant>.pkl) are used where the lambda is there; any other lambda continues from the nearest
smaller lambda already known (cache or this script) with the same step rule and solver as expand.expand (expand._solve), and is cached.
The fibril diameter of every state is D13_FIBRIL_D_NM (not scaled with lambda).
Periodic box: an xy window of side D13_WINDOW_NM in the expanded state (material window D13_WINDOW_NM / lambda around the slab centre)
x the slab depth (x lambda) is cut out of the (expanded) slab, every chain and every junction still in contact (a straight contact
piece) clipped at the window faces, and mirrored at the faces (hydrosim/slab.py): 8 mirror images, box 2 x window, periodic and
continuous; edges rounded to the field grid.
Per state (D13_OUT/lam<lambda>/):
  distance field (hydrosim/field.py), volume fraction (Monte Carlo of the tube union), mesh = (length density)^-1/2, 3D pores (maximum
  inscribed sphere on the 2 nm grid, percolation throat), HyPoPy in 3D = local thickness and EDM of geometric cross-sections (pore =
  outside the fibrils) every D13_CUT_STEP_NM along x, y and z inside the original (unmirrored) octant (hypopy_bridge.cross_sections);
  per particle: accessible and spanning share; long-time BD D_eff / D0 (steric) x Brinkman (fibril radius D13_FIBRIL_D_NM / 2,
  SIM_CUBE_HYDRO); SPT-like tracks at D13_FPS (SPT_SIM_PARTICLES tracks of SPT_SIM_FRAMES frames, no exposure blur), split into
  SPT_SIM_GROUPS 'files', each through the user's perform_msd_analysis (power law MSD = A t^n, D = A / 4; hydrosim/spt.analyse)
  twice: without localisation noise (D13_MATCH_QUANTITY: the D / D0 matched to D13_TARGETS) and with D13_LOC_ERROR_NM Gaussian noise per
  coordinate (anomalous exponent n with the localisation error of the measurement); mean +- SE over the files.
Steps:
  1 native state (lambda 1): D13_NATIVE_PARTICLES_NM; mesh size = the user's Amsden fit of their D / D0 (fit_amsden with the r_f of the
    user's script, and one-parameter fit with r_f = d / 2), beside the HyPoPy pore size of the same box.
  2 bisection (user, 2026-11-20) of lambda in D13_BISECT_RANGE with the particles of D13_TARGETS: g(lambda) = mean over the targets of
    ln(D / D0 / target) (PROPOSED; -inf while a particle is trapped or has no room), g < 0 -> lower end moves up, else the upper end
    moves down, until the bracket is narrower than D13_BISECT_TOL (the upper end of the range itself is not simulated; if no state
    reaches g >= 0 the result is reported as not bracketed). lambda* = zero of g interpolated linearly between the two ends of the last
    bracket. Also reported: rms over the targets of ln(D / D0 / target).
  3 final state lambda*: D13_FINAL_PARTICLES_NM, HyPoPy again, Amsden fit, n without and with the localisation error, measured values of
    the 20 mg SPT data beside them (diffusion_match_chapter.measured).
Output summary.json and the figures (scan.pdf, transport.pdf, network3d.png) in D13_OUT. Runs from the file; every state and particle is
cached (a changed parameter set under the same folder is refused).
"""

# Workflow: Brownian dynamics, SPT and transport fits.
# Run from file: scripts/diffusion/sem013_expanded_diffusion.py (no command-line arguments).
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
sys.path.insert(0, str(Path(__file__).resolve().parent))
from hydrosim import config as C  # noqa: E402
from hydrosim import expand as E  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
warnings.filterwarnings("ignore")
OUT = C.D13_OUT
H = C.FIELD_H_NM
R_F = 0.5 * C.D13_FIBRIL_D_NM


def log(msg):
    print(msg, flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "run_log.txt", "a", encoding="utf-8") as fh:
        fh.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {msg}\n")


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
    if isinstance(o, np.bool_):
        return bool(o)
    return o


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(jsonable(data), indent=1), encoding="utf-8")


# ── network of the slab, its expansion and the periodic mirror box ──

def slab_graph():
    from scripts.expansion import expansion_network as EN
    G, _, s, bounds = EN.image_graph(C.D13_IMAGE)
    return G, E.topology(G), s, np.asarray(bounds, float)


def task_cache():
    tag = C.D13_VARIANT.replace(" ", "_").replace("+", "and")
    p = C.OUTPUT_ROOT / "expansion" / "tasks" / f"{C.D13_IMAGE}__{tag}.pkl"
    return pickle.load(open(p, "rb")) if p.exists() else None


def sdir(lam):
    return OUT / f"lam{lam:.6f}"


def known_states(cache):
    """{lambda: source} of the expanded configurations available without computing (cache of expansion_network.py, this script)."""
    out = {round(float(l_), 6): "expansion_network cache" for l_ in (cache["X"] if cache else [])}
    for p in (OUT / "expansion").glob("X_lam*.npy"):
        out.setdefault(round(float(p.stem[5:]), 6), "this script")
    return out


def expansion_X(G, T, lam, cache):
    """Bead positions of the slab expanded to lam: from a cache, or continued from the nearest smaller known lambda with the loop of
    expand.expand (affine step of at most EXPAND_LAMBDA_STEP, anchors on the affine map of the original, expand._solve)."""
    key = round(float(lam), 6)
    known = known_states(cache)

    def load(k):
        if known[k] == "expansion_network cache":
            X = cache["X"][k].astype(float)
            if X.shape != G.X0.shape:
                raise ValueError(f"expansion cache holds {X.shape} beads, the graph of {C.D13_IMAGE} {G.X0.shape}: rerun expansion_network.py")
            return X
        return np.load(OUT / "expansion" / f"X_lam{k:.6f}.npy")
    if key in known:
        return load(key), known[key]
    if key < 1.0:
        raise ValueError(f"lambda {lam} < 1")
    start = max([k for k in known if k < key], default=None)
    X, lam_prev = (load(start), start) if start is not None else (G.X0.copy(), 1.0)
    w = C.EXPAND_WEIGHTS[C.D13_VARIANT]
    t0 = time.time()
    grid = []
    while (grid[-1] if grid else lam_prev) < key - 1e-12:
        grid.append(min((grid[-1] if grid else lam_prev) + C.EXPAND_LAMBDA_STEP, key))
    for l_ in grid:
        X = G.centre + (l_ / lam_prev) * (X - G.centre)
        X[G.anchors] = G.centre + l_ * (G.X0[G.anchors] - G.centre)
        lam_prev = l_
        X, info = E._solve(G, T, X, l_, w, C.EXPAND_MAX_ITER)
    met = E.metrics(G, T, X, key, w)
    p = OUT / "expansion" / f"X_lam{key:.6f}.npy"
    p.parent.mkdir(parents=True, exist_ok=True)
    np.save(p, X)
    write_json(p.with_suffix(".json"), met | {"solver": info, "continued_from": start or 1.0, "steps": grid})
    log(f"  expansion {start or 1.0:.4f} -> {key:.4f} ({C.D13_VARIANT}, {len(grid)} steps): length rms {100 * met['length_strain_rms']:.0f} %, "
        f"contacts broken {100 * met['contacts_broken_fraction']:.1f} %, phi (d 9 nm tubes) {met['phi']:.4f} ({(time.time() - t0) / 60:.1f} min)")
    return X, "this script"


def window_network(G, X, lam, bounds):
    """Periodic mirror box of the central window of the (expanded) slab, fibril diameter D13_FIBRIL_D_NM."""
    from hydrosim.network import Network, NetworkParams
    from hydrosim.slab import clip_polyline, mirror_periodic
    c = G.centre
    half = 0.5 * C.D13_WINDOW_NM                           # in the expanded state; material window half / lam
    if half / lam > 0.5 * min(bounds[0, 1] - bounds[0, 0], bounds[1, 1] - bounds[1, 0]):
        raise ValueError(f"material window {C.D13_WINDOW_NM / lam} nm larger than the field of view {bounds[:2, 1] - bounds[:2, 0]}")
    lo = np.array([c[0] - half, c[1] - half, c[2] + lam * (bounds[2, 0] - c[2])])
    hi = np.array([c[0] + half, c[1] + half, c[2] + lam * (bounds[2, 1] - c[2])])
    pieces, kinds = [], []
    for ch in G.chains(X):
        for P in clip_polyline(ch, lo, hi):
            pieces.append(P)
            kinds.append("fibril")
    n_contact = 0
    for a, b in G.junctions:
        if np.linalg.norm(X[b] - X[a]) <= G.contact_nm:
            for P in clip_polyline(np.vstack([X[a], X[b]]), lo, hi):
                pieces.append(P)
                kinds.append("contact")
                n_contact += 1
    lines, copy, box = mirror_periodic(pieces, lo, hi)
    kv = np.round(box / H) * H / box                       # box edges on the field grid
    lines = [P * kv for P in lines]
    box = np.round(box / H) * H
    kinds8 = kinds * 8
    p = NetworkParams(box=tuple(float(v) for v in box), phi_target=float("nan"), d_mean_nm=C.D13_FIBRIL_D_NM, d_sd_nm=0.0)
    stats = {"fibrils": int(sum(k == "fibril" for k in kinds)), "contact_pieces": n_contact, "lambda": float(lam),
             "window_lo_nm": lo.tolist(), "window_hi_nm": hi.tolist(), "grid_kappa": kv.tolist(), "mirror_copies": 8}
    return Network(p, lines, np.full(len(lines), R_F), kinds8, stats), copy


# ── one state ──

def state_params(lam):
    return {"image": C.D13_IMAGE, "variant": C.D13_VARIANT, "lambda": round(float(lam), 6), "window_nm": C.D13_WINDOW_NM,
            "fibril_d_nm": C.D13_FIBRIL_D_NM, "field_h_nm": H, "cut_step_nm": C.D13_CUT_STEP_NM, "hydro": C.SIM_CUBE_HYDRO,
            "fps": C.D13_FPS, "loc_error_nm": C.D13_LOC_ERROR_NM, "frames": C.SPT_SIM_FRAMES, "tracks": C.SPT_SIM_PARTICLES,
            "groups": C.SPT_SIM_GROUPS, "seed": C.D13_SEED}


def build_state(G, T, lam, bounds, cache):
    from hydrosim import field, geometry, hypopy_bridge as hb
    from hydrosim.network import measure_volume_fraction
    d = sdir(lam)
    d.mkdir(parents=True, exist_ok=True)
    p = state_params(lam)
    path = d / "state.json"
    st = json.loads(path.read_text(encoding="utf-8")) if path.exists() else None
    if st is not None and st["params"] != jsonable(p):
        raise ValueError(f"{d} holds a state with other parameters {st['params']}; delete it or change D13_OUT")
    t0 = time.time()
    if (d / "network.pkl").exists():
        net, copy = pickle.load(open(d / "network.pkl", "rb"))
        src = "cached"
    else:
        X, src = expansion_X(G, T, lam, cache)
        net, copy = window_network(G, X, lam, bounds)
        pickle.dump((net, copy), open(d / "network.pkl", "wb"))
    F = field.full_field(net, H).astype(np.float32)
    if st is not None:
        return net, F, st
    phi, se = measure_volume_fraction(net, seed=C.D13_SEED + 1)
    lv = sum(np.linalg.norm(np.diff(l_, axis=0), axis=1).sum() for l_, k in zip(net.lines, net.kinds) if k == "fibril") / float(np.prod(net.box))
    F2 = np.ascontiguousarray(F[::2, ::2, ::2])
    geo, lt, _ = geometry.summary(F2, 2.0, lv, [])
    th = 2 * geometry.throat_radius(F, tol=0.05)
    half = 0.5 * net.box
    pos = tuple(np.arange(0.5 * C.D13_CUT_STEP_NM, half[ax], C.D13_CUT_STEP_NM) for ax in range(3))
    cuts, examples = hb.cross_sections(F, H, pos, verbose=False)
    np.savez_compressed(d / "cross_sections_examples.npz", **examples)
    pooled = []
    for ax in range(3):
        for x in pos[ax]:
            pore = np.take(F, int(round(x / H)) % F.shape[ax], axis=ax) > 0
            pooled.append(hb.batch_unthresholded.lt.local_thickness(pore)[pore] * H)
    pooled = np.concatenate(pooled)
    lt2, edm = np.array([c["lt_mean_nm"] for c in cuts]), np.array([c["edm_nm"] for c in cuts])
    h2 = np.histogram(pooled, bins=np.arange(0, pooled.max() + 4, 4))
    lt3 = lt[F2 > 0]
    h3 = np.histogram(lt3, bins=np.arange(0, lt3.max() + 4, 4))
    st = {"params": p, "box_nm": net.box.tolist(), "network": net.stats, "expansion_source": src, "phi": phi, "phi_se": se,
          "length_density_um_per_um3": lv * 1e6, "mesh_nm": lv ** -0.5, "geometry": geo, "throat_nm": float(np.nanmean(th)),
          "throat_xyz_nm": th.tolist(), "lt3d_hist": [h3[0].tolist(), h3[1].tolist()],
          "hypopy": {"cuts": cuts, "lt_mean_nm": [float(lt2.mean()), float(lt2.std(ddof=1)) if len(lt2) > 1 else None],
                     "edm_nm": [float(edm.mean()), float(edm.std(ddof=1)) if len(edm) > 1 else None],
                     "pore_fraction": float(np.mean([c["pore_fraction"] for c in cuts])), "lt_hist": [h2[0].tolist(), h2[1].tolist()]},
          "minutes": (time.time() - t0) / 60}
    write_json(path, st)
    st = json.loads(path.read_text(encoding="utf-8"))
    log(f"lambda {lam:.4f}: box {net.box[0]:.0f} x {net.box[1]:.0f} x {net.box[2]:.0f} nm, phi {phi:.4f}, mesh {st['mesh_nm']:.1f} nm, "
        f"3D cavity {geo['cavity_lt_mean_nm']:.1f} nm, throat {st['throat_nm']:.1f} nm, HyPoPy LT {lt2.mean():.1f} nm, EDM {edm.mean():.1f} nm "
        f"({st['minutes']:.1f} min)")
    return net, F, st


def run_particle(net, F, st, lam, dia, k):
    """Long-time BD and SPT-like tracks (no blur) of one particle size, evaluated without and with D13_LOC_ERROR_NM; cached."""
    from hydrosim import diffusion, geometry, spt
    from scripts.diffusion.cube_particles import f_hydro
    from scripts.diffusion.diffusion_match_chapter import mean_se
    path = sdir(lam) / f"particle_d{dia:g}.json"
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    t0 = time.time()
    a = 0.5 * dia
    D0 = C.stokes_einstein_nm2_per_s(dia)
    fh = f_hydro(dia, st["phi"], {"hydro": C.SIM_CUBE_HYDRO, "d_nm": C.D13_FIBRIL_D_NM})
    F2 = np.ascontiguousarray(F[::2, ::2, ::2])
    row = {"diameter_nm": dia, "D0_um2_s": D0 * 1e-6, "F_hydro": fh, "accessible_fraction": float(np.mean(F > a)),
           "spanning_share": geometry.spanning_fraction(F2, a)}
    row["trapped"] = row["spanning_share"] == 0.0
    seed = C.D13_SEED + 100 * int(round(1e4 * lam)) + 10 * k
    if row["accessible_fraction"] == 0 or F.max() <= a + 2 * C.BD_SIGMA_NM:
        row["status"] = "no room"
        write_json(path, row)
        log(f"  lambda {lam:.4f}, d {dia:g} nm: no room for the sphere")
        return row
    try:
        bd = diffusion.simulate(F, H, net.box, dia, n_particles=C.BD_N_PARTICLES, seed=seed)
    except RuntimeError as e:
        row.update({"status": f"no room ({e})", "trapped": True})
        write_json(path, row)
        log(f"  lambda {lam:.4f}, d {dia:g} nm: no room ({e})")
        return row
    S, Se = diffusion.d_eff_ratio(bd)
    row["long_time"] = {"steric": S, "steric_se": Se, "ratio": S * fh, "ratio_se": Se * fh}
    disp, info = spt.simulate_tracks(F, H, net.box, dia, D0, fh, C.D13_FPS, C.SPT_SIM_FRAMES, C.SPT_SIM_PARTICLES, seed=seed + 1,
                                     exposure_s=0.0)
    D0u = D0 * 1e-6
    xy = disp[:, :, :2].astype(np.float64) - disp[:1, :, :2]
    row["spt"] = {"steps_per_frame": info["steps_per_frame"], "t_s": (np.arange(C.SPT_SIM_FRAMES) / C.D13_FPS).tolist(),
                  "msd_2d_nm2": np.mean(np.sum(xy ** 2, axis=2), axis=1).tolist()}
    for tag, loc in (("plain", 0.0), ("loc", C.D13_LOC_ERROR_NM)):
        files, failed = [], 0
        for g in np.array_split(np.arange(disp.shape[1]), C.SPT_SIM_GROUPS):
            r = spt.analyse(spt.tracks_dataframe(disp[:, g], C.SPT_MPP_UM, loc_sd_nm=loc, seed=seed + 2 + int(g[0])), C.SPT_MPP_UM,
                            C.D13_FPS)
            if r is None:
                failed += 1
            else:
                files.append(r)
        Dm, De = mean_se([f["D_um2_per_s"] for f in files])
        n, ne = mean_se([f["exponent"] for f in files])
        row["spt"][tag] = {"loc_error_nm": loc, "D_ratio": Dm / D0u, "D_ratio_se": De / D0u, "n": n, "n_se": ne, "failed_files": failed,
                           "emsd_t_s": files[0]["emsd_t_s"] if files else None, "emsd_um2": files[0]["emsd_um2"] if files else None,
                           "files": [{k: f[k] for k in ("D_um2_per_s", "exponent", "sigma_loc_nm", "r_squared")} for f in files]}
    row["status"] = "simulated"
    row["minutes"] = (time.time() - t0) / 60
    write_json(path, row)
    p, q = row["spt"]["plain"], row["spt"]["loc"]
    log(f"  lambda {lam:.4f}, d {dia:g} nm: long-time D/D0 {S * fh:.3f} (steric {S:.3f} x F_hydro {fh:.3f}) | SPT D/D0 {p['D_ratio']:.3f} "
        f"± {p['D_ratio_se']:.3f}, n {p['n']:.2f} | with {C.D13_LOC_ERROR_NM:g} nm: D/D0 {q['D_ratio']:.3f}, n {q['n']:.2f} ± {q['n_se']:.2f} | "
        f"accessible {row['accessible_fraction']:.3f}, spanning {row['spanning_share']:.2f}{' TRAPPED' if row['trapped'] else ''} "
        f"({row['minutes']:.1f} min)")
    return json.loads(path.read_text(encoding="utf-8"))


def match_value(r):
    """D / D0 of D13_MATCH_QUANTITY; 0 for a particle without room or trapped (no long-range diffusion)."""
    if C.D13_MATCH_QUANTITY != "spt_plain":
        raise ValueError(f"D13_MATCH_QUANTITY = {C.D13_MATCH_QUANTITY!r}, implemented: 'spt_plain'")
    if r.get("trapped") or "spt" not in r:
        return 0.0
    return max(float(r["spt"]["plain"]["D_ratio"]), 0.0)


def score(values):
    t = np.array(list(C.D13_TARGETS.values()))
    v = np.asarray(values, float)
    if np.any(v <= 0):
        return float("inf")
    return float(np.sqrt(np.mean(np.log(v / t) ** 2)))


def amsden_fits(rows):
    from scripts.diffusion.cube_particles import amsden
    plain = (lambda r: r["spt"]["plain"]["D_ratio"]), (lambda r: r["spt"]["plain"]["D_ratio_se"])
    longt = (lambda r: r["long_time"]["ratio"]), (lambda r: r["long_time"]["ratio_se"])
    sim = [r for r in rows if "spt" in r]
    return {"spt_plain_rf_user": amsden(sim, *plain), "spt_plain_rf_d": amsden(sim, *plain, R_F),
            "long_time_rf_user": amsden(sim, *longt), "long_time_rf_d": amsden(sim, *longt, R_F)}


def state_summary(st, rows):
    return {"lambda": st["params"]["lambda"], "box_nm": st["box_nm"], "phi": st["phi"], "mesh_nm": st["mesh_nm"],
            "cavity_lt_mean_nm": st["geometry"]["cavity_lt_mean_nm"], "throat_nm": st["throat_nm"],
            "hypopy_lt_nm": st["hypopy"]["lt_mean_nm"], "hypopy_edm_nm": st["hypopy"]["edm_nm"],
            "hypopy_pore_fraction": st["hypopy"]["pore_fraction"],
            "particles": [{k: r.get(k) for k in ("diameter_nm", "F_hydro", "accessible_fraction", "spanning_share", "trapped", "status")}
                          | ({"long_time": r["long_time"]["ratio"]} if "long_time" in r else {})
                          | ({f"{t}_{q}": r["spt"][t][q] for t in ("plain", "loc") for q in ("D_ratio", "D_ratio_se", "n", "n_se")}
                             if "spt" in r else {}) for r in rows]}


def g_value(values):
    """Bisection function: mean over the targets of ln(D / D0 / target); -inf while a particle does not diffuse."""
    t = np.array(list(C.D13_TARGETS.values()))
    v = np.asarray(values, float)
    return float("-inf") if np.any(v <= 0) else float(np.mean(np.log(v / t)))


def lambda_star(lo, hi):
    """Zero of g between the ends of the last bracket (linear in lambda); the midpoint if the lower end has g = -inf."""
    if hi is None:
        return lo["lambda"], "not bracketed: no state up to the upper end of the range reached g >= 0; lambda* = largest simulated lambda"
    if not np.isfinite(lo["g"]):
        return round(0.5 * (lo["lambda"] + hi["lambda"]), 4), "midpoint of the last bracket (lower end: a particle does not diffuse)"
    lam = lo["lambda"] + (hi["lambda"] - lo["lambda"]) * (-lo["g"]) / (hi["g"] - lo["g"])
    return round(float(lam), 4), "zero of g interpolated linearly in the last bracket"


def main():
    from scripts.diffusion.diffusion_match_chapter import measured
    OUT.mkdir(parents=True, exist_ok=True)
    log(f"=== sem013_expanded_diffusion {time.strftime('%Y-%m-%d %H:%M')} ===")
    G, T, s, bounds = slab_graph()
    cache = task_cache()
    log(f"{C.D13_IMAGE}: {G.n_chains} fibrils, {len(G.junctions)} junctions, slab {np.round(bounds[:, 1] - bounds[:, 0], 1)} nm; expansion "
        f"cache {'with lambda ' + str(sorted(cache['X'])) if cache else 'missing'}")
    # 1 native state
    net, F, st = build_state(G, T, 1.0, bounds, cache)
    native_rows = [run_particle(net, F, st, 1.0, d, k) for k, d in enumerate(C.D13_NATIVE_PARTICLES_NM)]
    native = state_summary(st, native_rows) | {"amsden": amsden_fits(native_rows)}
    for key, f in native["amsden"].items():
        if f:
            log(f"native Amsden {key}: xi {f['xi_nm']:.1f} ± {f['xi_err_nm']:.1f} nm (r_f {f['r_f_nm']:g} nm) | HyPoPy EDM "
                f"{st['hypopy']['edm_nm'][0]:.1f} nm, LT {st['hypopy']['lt_mean_nm'][0]:.1f} nm, mesh {st['mesh_nm']:.1f} nm")
    # 2 bisection of lambda
    targets = list(C.D13_TARGETS)
    scan = []

    def evaluate(lam):
        net, F, st = build_state(G, T, lam, bounds, cache)
        rows = [run_particle(net, F, st, lam, d, 10 + k) for k, d in enumerate(targets)]
        vals = [match_value(r) for r in rows]
        rec = {"lambda": float(lam), "values": vals, "g": g_value(vals), "score": score(vals), "state": state_summary(st, rows)}
        scan.append(rec)
        log(f"bisection lambda {lam:.6f}: D/D0 " + ", ".join(f"{d:g} nm {v:.3f} (target {C.D13_TARGETS[d]:g})" for d, v in zip(targets, vals))
            + f", g {rec['g']:.3f}, rms {rec['score']:.3f}")
        return rec
    lo_l, hi_l = C.D13_BISECT_RANGE
    lo, hi = evaluate(lo_l), None
    if lo["g"] >= 0:
        lam_s, how = lo_l, "targets already reached at the lower end of the range"
    else:
        while hi_l - lo_l > C.D13_BISECT_TOL:
            mid = round(0.5 * (lo_l + hi_l), 6)
            rec = evaluate(mid)
            if rec["g"] >= 0:
                hi_l, hi = mid, rec
            else:
                lo_l, lo = mid, rec
        lam_s, how = lambda_star(lo, hi)
    log(f"lambda*= {lam_s:.4f} ({how}); bracket [{lo_l:.6f}, {hi_l:.6f}]")
    # 3 final state
    net, F, st = build_state(G, T, lam_s, bounds, cache)
    final_rows = [run_particle(net, F, st, lam_s, d, 20 + k) for k, d in enumerate(C.D13_FINAL_PARTICLES_NM)]
    final = state_summary(st, final_rows) | {"amsden": amsden_fits(final_rows), "score": score([match_value(r) for r in final_rows
                                                                                               if r["diameter_nm"] in C.D13_TARGETS])}
    for key, f in final["amsden"].items():
        if f:
            log(f"final Amsden {key}: xi {f['xi_nm']:.1f} ± {f['xi_err_nm']:.1f} nm (r_f {f['r_f_nm']:g} nm)")
    summary = {"image": C.D13_IMAGE, "variant": C.D13_VARIANT, "fibril_d_nm": C.D13_FIBRIL_D_NM, "window_nm": C.D13_WINDOW_NM,
               "targets": C.D13_TARGETS, "match_quantity": C.D13_MATCH_QUANTITY, "loc_error_nm": C.D13_LOC_ERROR_NM, "fps": C.D13_FPS,
               "slab_nm": (bounds[:, 1] - bounds[:, 0]).tolist(), "native": native,
               "bisection_range": C.D13_BISECT_RANGE, "bisection_tol": C.D13_BISECT_TOL, "bracket": [lo_l, hi_l],
               "scan": scan, "lambda_star": lam_s, "lambda_star_how": how, "final": final, "measured": measured()}
    write_json(OUT / "summary.json", summary)
    figures(summary)
    log(f"done {OUT}")


# ── figures (from summary.json and the state caches) ──

def figures(S=None):
    from hydrosim import plotting as PL
    from hydrosim.transport_analysis import amsden
    plt = PL.plt
    S = json.loads((OUT / "summary.json").read_text(encoding="utf-8")) if S is None else jsonable(S)
    tg = {float(k): v for k, v in S["targets"].items()}
    cols = {35.0: PL.CAT_A[0], 50.0: PL.CAT_B[0], 5.0: PL.SINGLE[0], 10.0: PL.SINGLE[1]}
    with PL.style():
        W = PL.WIDTH["full"]
        fig, axs = plt.subplots(1, 2, figsize=(W, W / 2.3))
        scan = sorted(S["scan"], key=lambda r: r["lambda"])
        lam = [r["lambda"] for r in scan]
        for i, d in enumerate(tg):
            v = np.array([r["values"][i] for r in scan])
            ok = v > 0                                                  # zero = no diffusion (trapped / no room), marked at the axis
            axs[0].plot(np.array(lam)[ok], v[ok], "o-", color=cols[d], ms=3.5, lw=1.0, label=f"{d:g} nm")
            for x0 in np.array(lam)[~ok]:
                axs[0].plot(x0, 1.2e-3, "v", color=cols[d], ms=4, clip_on=False)
            for k, r in enumerate(S["scan"]):                          # order of the bisection
                if r["values"][i] > 0:
                    axs[0].annotate(str(k), (r["lambda"], r["values"][i]), textcoords="offset points", xytext=(2, 2), fontsize=5,
                                    color=cols[d])
            axs[0].axhline(tg[d], color=cols[d], lw=0.8, ls=PL.DASH_THEORY)
        axs[0].axvline(S["lambda_star"], color="black", lw=0.8, ls=":")
        axs[0].set_yscale("log")
        axs[0].set_ylim(1e-3, 1.0)
        axs[0].set_xlabel("Expansion factor λ")
        axs[0].set_ylabel("$D/D_0$ (SPT-like, no blur, no noise)")
        axs[0].legend(fontsize=7, frameon=False, loc="lower right", title="triangle at the axis: no diffusion\nnumbers: order of the bisection", title_fontsize=5.5)
        ph = [r["state"]["phi"] for r in scan]
        edm = [r["state"]["hypopy_edm_nm"][0] for r in scan]
        a2 = axs[1]
        a2.plot(lam, edm, "s-", color=PL.SINGLE[0], ms=3.5, lw=1.0, label="HyPoPy EDM (3D cuts)")
        a2.plot(lam, [r["state"]["mesh_nm"] for r in scan], "^-", color=PL.CAT_A[0], ms=3.5, lw=1.0, label="Mesh (length density)")
        a2.set_xlabel("Expansion factor λ")
        a2.set_ylabel("Pore size (nm)")
        b2 = a2.twinx()
        b2.plot(lam, np.array(ph) * 100, "o--", color="grey", ms=3, lw=0.8, label="φ")
        b2.set_ylabel("Volume fraction φ (%)")
        a2.legend(fontsize=7, frameon=False, loc="upper left")
        for ax, lab in zip(axs, "AB"):
            PL.panel_label(ax, lab, x=-0.2, y=1.06)
        fig.tight_layout(pad=0.4)
        PL.save(fig, OUT / "scan.pdf")
        # transport of the native and the matched state
        fig, axs = plt.subplots(2, 2, figsize=(W, W * 0.8))
        a = axs[0, 0]
        x = np.linspace(1, 60, 300)
        for st, mk, lab in ((S["native"], "o", "native (λ = 1)"), (S["final"], "s", f"expanded (λ = {S['lambda_star']:.3f})")):
            ps = [p for p in st["particles"] if "plain_D_ratio" in p]
            a.errorbar([p["diameter_nm"] for p in ps], [p["plain_D_ratio"] for p in ps], yerr=[p["plain_D_ratio_se"] for p in ps],
                       fmt=mk, ms=4, capsize=2, label=lab, color=PL.SINGLE[0] if mk == "o" else PL.CAT_B[0])
            f = st["amsden"].get("spt_plain_rf_d")
            if f:
                a.plot(x, amsden(x / 2, f["xi_nm"], f["r_f_nm"]), color=PL.SINGLE[0] if mk == "o" else PL.CAT_B[0], lw=0.9,
                       ls=PL.DASH_THEORY)
        for d, v in tg.items():
            a.plot(d, v, "*", color=PL.REFERENCE[0], ms=8, label="target" if d == min(tg) else None)
        a.set_xlabel("Particle diameter (nm)")
        a.set_ylabel("$D/D_0$")
        a.set_yscale("log")
        a.set_ylim(1e-3, 1.5)
        a.legend(fontsize=6.5, frameon=False, loc="lower left")
        a = axs[0, 1]
        names = ("ξ Amsden", "EDM", "LT")
        for j, (tag, st, col) in enumerate((("native", S["native"], PL.SINGLE[0]), (f"λ = {S['lambda_star']:.3f}", S["final"], PL.CAT_B[0]))):
            f = st["amsden"].get("spt_plain_rf_d") or {}
            vals = [f.get("xi_nm"), st["hypopy_edm_nm"][0], st["hypopy_lt_nm"][0]]
            errs = [f.get("xi_err_nm") or 0, st["hypopy_edm_nm"][1] or 0, st["hypopy_lt_nm"][1] or 0]
            a.bar(np.arange(3) + (j - 0.5) * 0.38, [np.nan if v is None else v for v in vals], width=0.36, yerr=errs, color=col, capsize=2,
                  label=tag)
        a.axhline(S["measured"]["xi_nm"], color=PL.REFERENCE[0], lw=0.9, ls=PL.DASH_THEORY, label="ξ measured (SPT)")
        a.set_xticks(range(3))
        a.set_xticklabels(["ξ (Amsden)", "HyPoPy EDM\n(3D cuts)", "HyPoPy LT\n(3D cuts)"], fontsize=7)
        a.set_ylabel("Size (nm)")
        a.legend(fontsize=6.5, frameon=False, loc="upper left")
        a = axs[1, 0]
        ps = [p for p in S["final"]["particles"] if "plain_n" in p]
        dd = np.array([p["diameter_nm"] for p in ps])
        a.errorbar(dd - 0.6, [p["plain_n"] for p in ps], yerr=[p["plain_n_se"] for p in ps], fmt="o", ms=4, capsize=2,
                   color=PL.SINGLE[0], label="no localisation error")
        a.errorbar(dd + 0.6, [p["loc_n"] for p in ps], yerr=[p["loc_n_se"] for p in ps], fmt="s", ms=4, capsize=2, color=PL.CAT_B[0],
                   label=f"{S['loc_error_nm']:g} nm localisation error")
        m = S["measured"]
        a.errorbar(m["sizes_dls_nm"], m["n"], yerr=m["n_err"], fmt="*", ms=7, color=PL.REFERENCE[0], label="measured, corrected model")
        a.plot(m["sizes_dls_nm"], m["n_uncorr"], "*", ms=7, mfc="none", mec=PL.REFERENCE[0], label="measured, plain power law")
        a.set_xlabel("Particle diameter (nm)")
        a.set_ylabel("Anomalous exponent $n$")
        a.legend(fontsize=6, frameon=False, loc="lower left")
        a = axs[1, 1]
        for d in C.D13_FINAL_PARTICLES_NM:
            p = sdir(S["lambda_star"]) / f"particle_d{d:g}.json"
            if not p.exists():
                continue
            r = json.loads(p.read_text(encoding="utf-8"))
            if "spt" not in r:
                continue
            t, msd = np.array(r["spt"]["t_s"][1:]), np.array(r["spt"]["msd_2d_nm2"][1:]) * 1e-6
            a.loglog(t, msd, "-", color=cols.get(d, "grey"), lw=1.0, label=f"{d:g} nm")
            if r["spt"]["loc"]["emsd_t_s"]:
                a.loglog(r["spt"]["loc"]["emsd_t_s"], r["spt"]["loc"]["emsd_um2"], ":", color=cols.get(d, "grey"), lw=1.0)
        a.set_xlabel("Lag time (s)")
        a.set_ylabel("2D MSD (µm²)")
        PL.add_log_minor_ticks(a)
        a.legend(fontsize=6.5, frameon=False, title=f"dotted: {S['loc_error_nm']:g} nm noise", title_fontsize=6)
        for ax, lab in zip(axs.ravel(), "ABCD"):
            PL.panel_label(ax, lab, x=-0.2, y=1.06)
        fig.tight_layout(pad=0.4)
        PL.save(fig, OUT / "transport.pdf")
    fig_network3d(S)


def fig_network3d(S):
    """Original octant (mirror copy 0) of the native and of the matched box, coloured by depth."""
    from hydrosim import plotting as PL
    from scripts.figures import figures_data_chapter as FD
    plt = PL.plt
    imgs = []
    zmax = 0.0
    for lam in (1.0, S["lambda_star"]):
        net, copy = pickle.load(open(sdir(lam) / "network.pkl", "rb"))
        zmax = max(zmax, 0.5 * float(net.box[2]))
    for lam in (1.0, S["lambda_star"]):
        net, copy = pickle.load(open(sdir(lam) / "network.pkl", "rb"))
        half = 0.5 * net.box
        tubes = [(FD.to_plot(P), P[:, 2]) for P, c in zip(net.lines, copy) if c == 0]
        box = (0, half[0], -half[1], 0, -half[2], 0)
        imgs.append(FD.render3d(tubes, (0.0, zmax), R_F, box=box, size=1600))
    with PL.style():
        W = PL.WIDTH["full"]
        fig, axs = plt.subplots(1, 2, figsize=(W, W / 2 + 0.6))
        for ax, img, lab, lam in zip(axs, imgs, "AB", (1.0, S["lambda_star"])):
            FD.img_panel(ax, img, lab)
            ax.text(0.5, -0.02, f"λ = {lam:.3f}  (window {C.D13_WINDOW_NM:g} nm, one mirror octant)", transform=ax.transAxes, ha="center",
                    va="top", fontsize=7)
        fig.tight_layout(pad=0.3, rect=(0, 0.12, 1, 1))
        cax = fig.add_axes([0.3, 0.07, 0.4, 0.025])
        cb = fig.colorbar(plt.cm.ScalarMappable(norm=plt.Normalize(0.0, zmax), cmap=FD.DEPTH_CMAP), cax=cax, orientation="horizontal")
        cb.set_label("Depth (nm)", fontsize=8)
        cb.ax.tick_params(labelsize=7)
        PL.save(fig, OUT / "network3d.png")


if __name__ == "__main__":
    main()
