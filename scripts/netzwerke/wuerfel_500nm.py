"""
Cube of 500 nm filled with worm-like fibrils like the Gauss Simulation networks, lambda 1 and 1.2, and the particle diffusion through
it (user, 2026-12-13: "Könntest du noch einen Würfel von 500 Nanometer mit einem Netz ausfüllen, gleiche Menge an Fibrillen mit
ähnlicher Fibrillen-Persistenzlänge, das Lambda 1 entspricht und einem Netz, das Lambda 1.2 entspricht, und die Simulation bezüglich der
Partikel nochmal durchführen?"; question answered "λ = 1,2" and "Affin skalieren"). Purpose: a homogeneous, isotropic random fibre
network (Amsden's / Ogston's assumption) with the amount and stiffness of fibrils of the reconstructions, without their layering in depth.

Network (hydrosim.wlc.wlc_network, cached as network.pkl):
  length density  mean fibril length density of the lambda-1 states of the Gauss Simulation (C.NET_STATE_OUT/gauss/<image>/lam1/
                  state.json, C.NET_IMAGES) = "gleiche Menge an Fibrillen";
  persistence     mean Lp3d of the Gauss Simulation networks (C.NET_OUT/Vergleich/kennwerte.csv, netzwerke.network_measures,
                  tangent correlation in 3D) = "ähnliche Persistenzlänge";
  fibril radius   D13_FIBRIL_D_NM / 2 = 5 nm (user, 2026-12-13: "Wir bleiben bei r_f = 5 nm"); contour C.WUERFEL_CONTOUR_NM, step
                  C.WUERFEL_STEP_NM, seed C.WUERFEL_SEED; fibrils may interpenetrate, no bridges;
  lambda          C.WUERFEL_LAMBDAS: network made in a cube of C.WUERFEL_L_NM / lambda, expanded affinely x lambda (wlc.scale: length
                  density / lambda^2, Lp x lambda, radius kept), so every cube has the edge C.WUERFEL_L_NM.
State (state.json, as sem013_expanded_diffusion.build_state): exact distance field on the C.FIELD_H_NM grid (hydrosim.field), phi (Monte
Carlo, measure_volume_fraction), mesh = L_V^-1/2, 3D cavity (local thickness, 2 nm grid) and percolation throat (hydrosim.geometry),
HyPoPy d_EDM and LT of cuts every D13_CUT_STEP_NM in x, y, z (hypopy_bridge.cross_sections), Lp measured on the network, fibril length
density profile along z (check of homogeneity).
Particles: C.NET_PARTICLES_NM, the same 0.3 s BD as the reconstructions (netzwerke_diffusion.long_run: GD_LONG_* settings, steric x
Brinkman with the phi of the cube), small to large, stop at the first stuck size (netzwerke.is_stuck). Cached lang_d<d>.json.
Output C.WUERFEL_OUT/lam<lambda>/; summary.json with the means, the Amsden fit (netzwerke.amsden_xi, r_f GD_AMSDEN_RF_NM) of the total
and of the steric part, and the reconstructions at the same lambda beside it.

Run from file: scripts/netzwerke/wuerfel_500nm.py
"""
import json
import pickle
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "diffusion"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from hydrosim import config as C  # noqa: E402

OUT = Path(C.WUERFEL_OUT)
H = C.FIELD_H_NM
R_F = 0.5 * C.D13_FIBRIL_D_NM


def log(msg):
    print(msg, flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "run_log.txt", "a", encoding="utf-8") as fh:
        fh.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {msg}\n")


def write_json(path, data):
    from sem013_expanded_diffusion import jsonable
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(jsonable(data), indent=1), encoding="utf-8")


class Shim:
    """What netzwerke_diffusion.long_run needs of its state module."""
    H = H
    log = staticmethod(log)
    write_json = staticmethod(write_json)

    @staticmethod
    def sdir(lam):
        return OUT / f"lam{lam:.6f}"


def targets():
    from hydrosim.recon import netzwerke as NW
    lv = [json.loads((NW.state_dir(im, 1.0, "gauss") / "state.json").read_text(encoding="utf-8"))["length_density_um_per_um3"] * 1e-6
          for im in C.NET_IMAGES]
    k = pd.read_csv(Path(C.NET_OUT) / "Vergleich" / "kennwerte.csv")
    k = k[(k["pipeline"] == C.RECON_PIPELINE_NAMES["gauss"]) & k["image"].isin(C.NET_IMAGES)]
    if len(k) != len(C.NET_IMAGES):
        raise ValueError(f"kennwerte.csv: {len(k)} Gauss rows for {len(C.NET_IMAGES)} images")
    return float(np.mean(lv)), float(k["Lp3d_nm"].mean()), {"length_density_per_image_nm2": lv, "Lp3d_per_image_nm": k["Lp3d_nm"].tolist()}


def measured_lp(net):
    from hydrosim.recon import fibrils as FB
    cs = [FB.resample_3d(np.asarray(l_)[:, :2], np.asarray(l_)[:, 2], 1.0) for l_ in net.lines]
    r = FB.persistence([c for c in cs if c is not None and len(c) >= 30], dims=3)
    return r["Lp"], list(r["ci68"])


def z_profile(net, nb=10):
    Lz = net.box[2]
    h = np.zeros(nb)
    for l_ in net.lines:
        l_ = np.asarray(l_)
        m = 0.5 * (l_[1:] + l_[:-1])
        h += np.histogram(np.mod(m[:, 2], Lz), bins=nb, range=(0, Lz), weights=np.linalg.norm(np.diff(l_, axis=0), axis=1))[0]
    return (h / h.mean()).tolist()


def build_state(lam, lv, lp):
    from hydrosim import field, geometry, hypopy_bridge as hb, wlc
    from hydrosim.network import measure_volume_fraction
    d = Shim.sdir(lam)
    d.mkdir(parents=True, exist_ok=True)
    params = {"L_nm": C.WUERFEL_L_NM, "lambda": lam, "length_density_lam1_nm2": lv, "persistence_lam1_nm": lp, "contour_nm": C.WUERFEL_CONTOUR_NM,
              "step_nm": C.WUERFEL_STEP_NM, "seed": C.WUERFEL_SEED, "fibril_d_nm": C.D13_FIBRIL_D_NM, "field_h_nm": H,
              "cut_step_nm": C.D13_CUT_STEP_NM, "hydro": C.SIM_CUBE_HYDRO}
    path = d / "state.json"
    st = json.loads(path.read_text(encoding="utf-8")) if path.exists() else None
    if st is not None and st["params"] != json.loads(json.dumps(params)):
        raise ValueError(f"{d} holds a state with other parameters {st['params']}; delete it or change WUERFEL_OUT")
    t0 = time.time()
    if (d / "network.pkl").exists():
        net = pickle.load(open(d / "network.pkl", "rb"))
    else:
        base = wlc.wlc_network(C.WUERFEL_L_NM / lam, lv, lp, C.WUERFEL_CONTOUR_NM, R_F, step_nm=C.WUERFEL_STEP_NM, seed=C.WUERFEL_SEED)
        net = wlc.scale(base, lam) if lam != 1.0 else base
        pickle.dump(net, open(d / "network.pkl", "wb"))
    F = field.full_field(net, H).astype(np.float32)
    if st is not None:
        return net, F, st
    phi, se = measure_volume_fraction(net, seed=C.WUERFEL_SEED + 1)
    lvm = wlc.total_length(net) / float(np.prod(net.box))
    F2 = np.ascontiguousarray(F[::2, ::2, ::2])
    geo, _, _ = geometry.summary(F2, 2.0, lvm, [])
    th = 2 * geometry.throat_radius(F, tol=0.05)
    pos = tuple(np.arange(0.5 * C.D13_CUT_STEP_NM, net.box[ax], C.D13_CUT_STEP_NM) for ax in range(3))
    cuts, _ = hb.cross_sections(F, H, pos, verbose=False)
    lt2, edm = np.array([c["lt_mean_nm"] for c in cuts]), np.array([c["edm_nm"] for c in cuts])
    lpm, lpci = measured_lp(net)
    st = {"params": params, "box_nm": net.box.tolist(), "network": net.stats, "phi": phi, "phi_se": se, "length_density_um_per_um3": lvm * 1e6,
          "mesh_nm": lvm ** -0.5, "Lp_measured_nm": lpm, "Lp_measured_ci68": lpci, "z_profile": z_profile(net), "geometry": geo,
          "throat_nm": float(np.nanmean(th)), "throat_xyz_nm": th.tolist(),
          "hypopy": {"cuts": cuts, "lt_mean_nm": [float(lt2.mean()), float(lt2.std(ddof=1))], "edm_nm": [float(edm.mean()), float(edm.std(ddof=1))],
                     "pore_fraction": float(np.mean([c["pore_fraction"] for c in cuts]))},
          "minutes": (time.time() - t0) / 60}
    write_json(path, st)
    log(f"lambda {lam:g}: box {net.box[0]:.0f} nm, {net.stats['fibrils']} fibrils, phi {phi:.4f}, mesh {st['mesh_nm']:.1f} nm, Lp {lpm:.1f} nm, "
        f"cavity {geo['cavity_lt_mean_nm']:.1f} nm, throat {st['throat_nm']:.1f} nm, HyPoPy EDM {edm.mean():.1f} nm, z profile "
        + " ".join(f"{v:.2f}" for v in st["z_profile"]) + f" ({st['minutes']:.1f} min)")
    return net, F, json.loads(path.read_text(encoding="utf-8"))


def summary():
    from hydrosim.recon import netzwerke as NW
    sizes = tuple(float(s) for s in C.NET_PARTICLES_NM)
    out = {}
    for lam in C.WUERFEL_LAMBDAS:
        d = Shim.sdir(lam)
        st = json.loads((d / "state.json").read_text(encoding="utf-8"))
        rows = {s: (json.loads((d / f"lang_d{s:g}.json").read_text(encoding="utf-8")) if (d / f"lang_d{s:g}.json").exists() else None) for s in sizes}
        sp = NW.series_points(rows, sizes)
        if sp is None:
            continue
        free = [s for s in sizes if not sp[s][2]]
        xi = NW.amsden_xi(free, [sp[s][0] for s in free], [max(sp[s][1], 1e-4) for s in free])
        ster = [rows[s]["steric"] for s in free]
        xis = NW.amsden_xi(free, ster, [max(rows[s]["steric_se"], 1e-4) for s in free])
        out[str(lam)] = {"phi": st["phi"], "mesh_nm": st["mesh_nm"], "Lp_measured_nm": st["Lp_measured_nm"], "cavity_nm": st["geometry"]["cavity_lt_mean_nm"],
                         "throat_nm": st["throat_nm"], "hypopy_edm_nm": st["hypopy"]["edm_nm"][0], "z_profile": st["z_profile"],
                         "points": {f"{s:g}": {"ratio": sp[s][0], "se": sp[s][1], "stuck": sp[s][2],
                                               "steric": rows[s].get("steric") if rows[s] else None, "F_hydro": rows[s].get("F_hydro") if rows[s] else None}
                                    for s in sizes},
                         "xi_amsden_nm": list(xi), "xi_amsden_steric_nm": list(xis)}
        log(f"lambda {lam:g}: Amsden xi total {xi[0]:.1f} +- {xi[1]:.1f} nm, steric only {xis[0]:.1f} +- {xis[1]:.1f} nm; "
            + ", ".join(f"{s:g} nm {sp[s][0]:.3f}" for s in sizes))
    write_json(OUT / "summary.json", out)


def main():
    import netzwerke_diffusion as ND
    from hydrosim.recon import netzwerke as NW
    C.D13_IMAGE = "wuerfel_500nm"          # only the log line of long_run names it
    lv, lp, src = targets()
    log(f"=== cube {C.WUERFEL_L_NM:g} nm, worm-like fibrils: length density {lv:.3e} nm^-2 (mesh {lv ** -0.5:.1f} nm), Lp {lp:.1f} nm, "
        f"r_f {R_F:g} nm, lambdas {C.WUERFEL_LAMBDAS}")
    write_json(OUT / "targets.json", {"length_density_nm2": lv, "Lp_nm": lp, **src})
    t0 = time.time()
    for lam in C.WUERFEL_LAMBDAS:
        net, F, st = build_state(lam, lv, lp)
        for dia in C.NET_PARTICLES_NM:
            row = ND.long_run(Shim, net, F, st, lam, float(dia), "wuerfel")
            if NW.is_stuck(row):
                log(f"  lambda {lam:g}: stuck at {dia:g} nm, larger particles not run")
                break
        log(f"=== lambda {lam:g} done ({(time.time() - t0) / 3600:.2f} h)")
    summary()


if __name__ == "__main__":
    main()
