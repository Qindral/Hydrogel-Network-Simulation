"""
3D states, HyPoPy evaluation in 3D and long BD of both reconstruction pipelines (user, 2026-12-10, docs/task_netzwerke_torch_gauss.md:
"Zudem soll es bei 3D den Hypopy die Hypopy Auswertung geben. Desweiteren, soll es dann zu der Diffusionssimmulation kommen einmal für
nativen zustand, dann für L = 1.1 1.2 und 1.3 es sollen die Partikelgrößen (3, 6, 12, 24, 35, 50, 70, 80 ) genutzt werden - natürlich
abbrechen, wenn ein partikel stecken bleibt (deff/D0 = 0.001)").

Pipelines (C.RECON_PIPELINE_NAMES): gauss = Gauss Simulation (V3, standard; depth from the Gaussian brightness law C.NET_DEPTH_LAW since
2026-12-10, fitted with 2-6 points per fibril by length (NET_DEPTH_KNOTS_BY_LENGTH_NM); the states of the log law before are in NET_OUT/Alt_Log_Tiefengesetz_2026-12-10,
the partial states of the Gaussian law without the point fit in NET_OUT/Alt_Gauss_ohne_Knotenfit_2026-12-10), torch = Torch Simulation (V1, read from the frozen
archive C.TORCH_SIM_ARCHIVE only). Images C.NET_IMAGES, lambdas C.NET_LAMBDAS, particles C.NET_PARTICLES_NM
(user, 2026-12-11: only "12 24 35 50 und 70 nm"; runs of 3, 6 and 80 nm already on disk stay there and are not read).
Per pipeline, image and lambda (the chain of scripts/diffusion/sem013_expanded_diffusion.py, unchanged, pointed at another graph and
folder in this process):
  graph    hydrosim.recon.netzwerke.graph(network(image, pipeline)) (for torch identical to expansion_network.image_graph, checked
           bead for bead); expansion from the reconstructed configuration (lambda 1), continued in EXPAND_LAMBDA_STEP steps (S.expansion_X);
           torch also uses the V1 expansion cache of the image (OUTPUT_ROOT/expansion/tasks), gauss never (other beads);
  state    S.build_state: central window D13_WINDOW_NM x full slab depth, periodic mirror box, distance field, phi, length density, 3D
           cavity (geometry.summary), throat, HyPoPy cross-sections of the box (hypopy_bridge.cross_sections: LT and EDM) -> state.json;
  BD       0.3 s per tracer, GD_LONG_SIGMA_NM, GD_LONG_N_TRACERS, D/D0 = MSD slope of the last 75 % x F_hydro (Brinkman), as
           scripts/grafiken_data/rechne_diffusion_lang.long_run (re-implemented here: that script belongs to the V1-only workflow);
           seed D13_SEED + 100 round(1e4 lambda) + 10 (200 + round(d)) (the rule of the V1 runs, so archived V1 runs stay valid).
  Stop     the size series (small to large) of a pipeline, image and lambda stops at the first particle that is stuck: D/D0 <=
           C.NET_STUCK_RATIO, or status "stuck" / "no room" of the V1 rule (no periodically percolating pore cluster open to the particle
           centre). Larger particles are not run and count as stuck.
Torch: the V1 states already computed (archive Zustaende/<image>/lam*) are copied once into the state folder and reused with their
lang_d*.json runs; only what is missing is computed.
Output: C.NET_STATE_OUT/<pipeline>/<image>/lam<lambda>/ (state.json, network.pkl, lang_d<d>.json), expansion/, run_log.txt.
Order: lambda 1.0 and 1.3 first (Amsden figure), then 1.1 and 1.2; within a lambda gauss before torch. Nothing cached is recomputed;
an interrupted run continues.

Run from file: scripts/netzwerke/netzwerke_diffusion.py [--pipeline gauss|torch|beide] [--bilder NAME ...] [--lambdas 1.0 1.3]
"""
import argparse
import json
import shutil
import stat
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "diffusion"))

import numpy as np  # noqa: E402

from hydrosim import config as C  # noqa: E402

ORDER = (1.0, 1.3, 1.1, 1.2)


def state_dir(pipeline, image):
    return Path(C.NET_STATE_OUT) / pipeline / image


def seed_torch_states(image, out):
    """Copy the archived V1 states of the image (lam<lambda>/ of C.NET_LAMBDAS and expansion/) into the torch state folder, once, as writable files."""
    src = Path(C.TORCH_SIM_ARCHIVE) / "Zustaende" / image
    if not src.exists():
        return 0
    n = 0
    for sub in sorted(src.iterdir()):
        want = sub.name == "expansion" or (sub.name.startswith("lam") and any(sub.name == f"lam{l_:.6f}" for l_ in C.NET_LAMBDAS))
        if not sub.is_dir() or not want:
            continue
        for p in sub.rglob("*"):
            if p.is_file():
                t = out / p.relative_to(src)
                if not t.exists():
                    t.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(p, t)
                    t.chmod(stat.S_IWRITE | stat.S_IREAD)
                    n += 1
    return n


def long_run(S, net, F, st, lam, dia, tag):
    """0.3 s BD of one particle size in one state; cached as lang_d<d>.json (rule of rechne_diffusion_lang.long_run)."""
    from hydrosim import diffusion, mobility
    from cube_particles import f_hydro
    path = S.sdir(lam) / f"lang_d{dia:g}.json"
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    t0 = time.time()
    a, sig, n = 0.5 * dia, C.GD_LONG_SIGMA_NM, C.GD_LONG_N_TRACERS
    d0 = C.stokes_einstein_nm2_per_s(dia)
    dt = sig ** 2 / (2 * d0)
    steps = int(np.ceil(C.GD_LONG_T_SIM_S / dt))
    fh = f_hydro(dia, st["phi"], {"hydro": C.SIM_CUBE_HYDRO, "d_nm": C.D13_FIBRIL_D_NM})
    seed = C.D13_SEED + 100 * int(round(1e4 * lam)) + 10 * (200 + int(round(dia)))
    row = {"diameter_nm": dia, "D0_um2_s": d0 * 1e-6, "F_hydro": fh, "sigma_nm": sig, "n_tracers": n, "dt_s": dt,
           "steps": steps, "t_sim_s": steps * dt, "seed": seed, "pipeline": tag}
    lab_wraps = mobility.wrapping_components(F > a) if np.any(F > a) else None
    if not np.any(F > a) or F.max() <= a + 2 * sig:
        row["status"] = "no room"
    elif not lab_wraps[1].any():
        row["status"] = "stuck"
        row["reason"] = "no periodically percolating cluster of the pore space open to the particle centre"
    else:
        try:
            res = diffusion.simulate(F, S.H, net.box, dia, n_particles=n, total_steps=steps, n_records=40, sigma=sig, seed=seed)
        except RuntimeError as e:
            res = None
            row["status"] = f"no room ({e})"
        if res is not None:
            s_all, se_all = diffusion.d_eff_ratio(res)
            k10 = int(np.searchsorted(res["records"], 0.1 * res["records"][-1], side="right"))
            s10, se10 = diffusion.d_eff_ratio(dict(res, records=res["records"][:k10], disp=res["disp"][:k10]))
            start = mobility.start_positions(F, S.H, net.box, dia, n, seed)
            perc, info = mobility.mobile_tracers(res, start, F, S.H, a, np.inf, lab_wraps=lab_wraps)
            sp, sep = mobility.d_eff_ratio_subset(res, perc) if perc.any() else (np.nan, np.nan)
            row.update({"status": "simulated", "steric": s_all, "steric_se": se_all, "ratio": s_all * fh, "ratio_se": se_all * fh,
                        "ratio_first_tenth": s10 * fh, "ratio_first_tenth_se": se10 * fh, "t_first_tenth_s": float(res["records"][k10 - 1] * dt),
                        "fraction_percolating": info["fraction_percolating"], "ratio_percolating": sp * fh,
                        "ratio_percolating_se": sep * fh, "rejection_rate": res["rejection_rate"],
                        "msd_t_s": (res["records"] * dt).tolist(), "msd_nm2": res["msd"].tolist()})
            if info["fraction_percolating"] == 0:
                row["status"] = "stuck"
                row["reason"] = "no tracer started in a periodically percolating cluster (BD result kept in the file)"
    row["minutes"] = (time.time() - t0) / 60
    S.write_json(path, row)
    S.log(f"  [{tag}] {C.D13_IMAGE}, lambda {lam:.4f}, d {dia:g} nm: " + (
        f"D/D0 {row['ratio']:.4f} +- {row['ratio_se']:.4f} (first tenth {row['ratio_first_tenth']:.4f}), percolating "
        f"{row['fraction_percolating']:.3f}" if row["status"] == "simulated" else row["status"]) + f" ({row['minutes']:.1f} min)")
    return row


def stuck(row):
    """Stop rule (user, 2026-12-10: "abbrechen, wenn ein partikel stecken bleibt (deff/D0 = 0.001)"): hydrosim.recon.netzwerke.is_stuck."""
    from hydrosim.recon import netzwerke as NW
    return NW.is_stuck(row)


def prepare(S, pipeline, image):
    """Point sem013_expanded_diffusion at the pipeline and image; returns graph, topology, bounds and expansion cache."""
    from hydrosim import expand as E
    from hydrosim.recon import netzwerke as NW
    C.D13_IMAGE = image
    S.OUT = state_dir(pipeline, image)
    S.OUT.mkdir(parents=True, exist_ok=True)
    net = NW.network(image, pipeline)
    G, bounds = NW.graph(net)
    if pipeline == "torch":
        n = seed_torch_states(image, S.OUT)
        if n:
            S.log(f"  [torch] {image}: {n} archived V1 state files copied into {S.OUT}")
        cache = S.task_cache() or {"X": {1.0: G.X0.copy()}}
    else:
        cache = {"X": {1.0: G.X0.copy()}}
    return G, E.topology(G), bounds, cache


def main():
    ap = argparse.ArgumentParser(description="3D states, HyPoPy 3D and long BD of the Torch and Gauss Simulation networks")
    ap.add_argument("--pipeline", choices=("gauss", "torch", "beide"), default="beide")
    ap.add_argument("--bilder", nargs="*", default=list(C.NET_IMAGES))
    ap.add_argument("--lambdas", nargs="*", type=float, default=[l_ for l_ in ORDER if l_ in C.NET_LAMBDAS])
    args = ap.parse_args()
    import sem013_expanded_diffusion as S
    image0, out0, batch0 = C.D13_IMAGE, S.OUT, C.RECON_BATCH_OUT
    C.RECON_BATCH_OUT = Path(C.TORCH_SIM_ARCHIVE) / "Bilder"           # any V1 read goes to the archive
    pipes = ("gauss", "torch") if args.pipeline == "beide" else (args.pipeline,)
    t0 = time.time()
    try:
        for lam in args.lambdas:
            for pipe in pipes:
                for image in args.bilder:
                    G, T, bounds, cache = prepare(S, pipe, image)
                    S.log(f"=== netzwerke_diffusion [{C.RECON_PIPELINE_NAMES[pipe]}] {image}, lambda {lam:g}, particles "
                          f"{list(C.NET_PARTICLES_NM)} ===")
                    net, F, st = S.build_state(G, T, lam, bounds, cache)
                    for d in C.NET_PARTICLES_NM:
                        row = long_run(S, net, F, st, lam, float(d), pipe)
                        if stuck(row):
                            S.log(f"  [{pipe}] stuck at {d:g} nm ({row['status']}"
                                  + (f", D/D0 {row['ratio']:.4f}" if row.get("ratio") is not None else "") + "): larger particles not run")
                            break
                    S.log(f"=== [{pipe}] {image}, lambda {lam:g} done ({(time.time() - t0) / 3600:.2f} h since start) ===")
                    del net, F
    finally:
        C.D13_IMAGE, S.OUT, C.RECON_BATCH_OUT = image0, out0, batch0


if __name__ == "__main__":
    main()
