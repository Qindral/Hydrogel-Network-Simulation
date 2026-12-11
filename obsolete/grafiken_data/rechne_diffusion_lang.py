"""
Long BD runs of 0.3 s per tracer in the 20 mg/mL reconstructions (user, 2026-12-09: "Simmuliere für mindestens 2 sec für jeden Track
ansonsten ist nicht auszuschließen, dass sie confined sind. es gibt keine strenge bewertung mehr für mindest MSD"; then "erstmal nur
10 14 für nativ und 35 und 50 für 30 Streckung. und für 0.3 sekunden"; evaluation over "Alle Teilchen"; diffusion 20 mg/mL only).

Why longer: on 013 native the slope of the MSD still falls between 4 ms (the 3e6 steps of rechne_rekonstruktionen.long_time) and
50 ms (30 nm: steric D/D0 0.184 -> 0.151; 44 nm: 0.015 -> 0.005), so the short runs overestimate the long-time D/D0.

Extended the same day ("mache das gleiche nochmal mit den 20mg SEM Bildern und den weiteren Partikeln. Breche das vorgehen ab,
wenn die Partikel stecken bleiben. Partikel Größen von 10, 13, 17, 20, 27, 35, 42, 50, 56, 62, 70 nm"): both lambdas, all these sizes,
from small to large; with GD_LONG_STOP_WHEN_STUCK the series of a network and lambda stops at the first stuck particle (status
"stuck": before the BD, no periodically percolating cluster of F > radius; after it, no tracer started in one). Larger particles
are not run and count as stuck (tab_3d_kennwerte.diffusion_points).

Images GD_LONG_IMAGES (user, 2026-12-09: "rechne nur 5 Netzwerke", the 5 best resolved), states GD_RECON_LAMBDAS (built by rechne_rekonstruktionen.py; cached states reused), particles
GD_LONG_PARTICLES_NM[lambda]. Per state and particle: diffusion.simulate with sigma = GD_LONG_SIGMA_NM, GD_LONG_N_TRACERS tracers and
as many elementary steps (dt = sigma^2 / (2 D0)) as make GD_LONG_T_SIM_S, 40 log-spaced records; D/D0 = slope of the MSD of all
tracers over the last 75 % of the run (diffusion.d_eff_ratio, bootstrap error) x F_hydro (Brinkman, SIM_CUBE_HYDRO, as long_time).
Diagnostics in the same file: the value over the first tenth of the run (convergence), the share of tracers that start in a
periodically percolating cluster (hydrosim.mobility) and the D/D0 of those, and the MSD curve.
Written to lang_d<d>.json in the state folder (GD_RECON_CACHE/<image>/lam<lambda>/, D13_OUT for D13_IMAGE); nothing cached is
recomputed, an interrupted run continues (runs cached before the extension, 10 nm native and 35 / 50 nm at +30 %, are kept; their
seeds used index 50 / 51; the 10-70 nm series of 2026-12-09 used 60 + its index in that list; every file stores its seed). Seeds of
new runs (from 3 / 6 nm on, user 2026-12-09): D13_SEED + 100 round(1e4 lambda) + 10 (200 + round(diameter in nm)), unique per size.

Run from file: scripts/grafiken_data/rechne_diffusion_lang.py (no arguments; after rechne_rekonstruktionen.py)
"""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402

from hydrosim import config as C  # noqa: E402

import rechne_rekonstruktionen as RR  # noqa: E402


def long_run(S, net, F, st, lam, dia, k):
    """0.3 s BD of one particle size in one state; cached as lang_d<d>.json."""
    from hydrosim import diffusion, mobility
    from scripts.diffusion.cube_particles import f_hydro
    path = S.sdir(lam) / f"lang_d{dia:g}.json"
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    t0 = time.time()
    a, sig, n = 0.5 * dia, C.GD_LONG_SIGMA_NM, C.GD_LONG_N_TRACERS
    d0 = C.stokes_einstein_nm2_per_s(dia)                       # nm^2 / s
    dt = sig ** 2 / (2 * d0)
    steps = int(np.ceil(C.GD_LONG_T_SIM_S / dt))
    fh = f_hydro(dia, st["phi"], {"hydro": C.SIM_CUBE_HYDRO, "d_nm": C.D13_FIBRIL_D_NM})
    seed = C.D13_SEED + 100 * int(round(1e4 * lam)) + 10 * k
    row = {"diameter_nm": dia, "D0_um2_s": d0 * 1e-6, "F_hydro": fh, "sigma_nm": sig, "n_tracers": n, "dt_s": dt,
           "steps": steps, "t_sim_s": steps * dt, "seed": seed}
    lab_wraps = mobility.wrapping_components(F > a) if np.any(F > a) else None
    if not np.any(F > a) or F.max() <= a + 2 * sig:
        row["status"] = "no room"
    elif C.GD_LONG_STOP_WHEN_STUCK and not lab_wraps[1].any():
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
            if C.GD_LONG_STOP_WHEN_STUCK and info["fraction_percolating"] == 0:
                row["status"] = "stuck"
                row["reason"] = "no tracer started in a periodically percolating cluster (BD result kept in the file)"
    row["minutes"] = (time.time() - t0) / 60
    S.write_json(path, row)
    S.log(f"  {C.D13_IMAGE}, lambda {lam:.4f}, d {dia:g} nm, {row['t_sim_s']:.2f} s: " + (
        f"D/D0 {row['ratio']:.4f} +- {row['ratio_se']:.4f} (first tenth {row['ratio_first_tenth']:.4f}), percolating "
        f"{row['fraction_percolating']:.3f} (D/D0 {row['ratio_percolating']:.4f})" if row["status"] == "simulated" else row["status"])
        + f" ({row['minutes']:.1f} min)")
    return row


def stuck(row):
    return row["status"] in ("stuck", "no room")


def main():
    from scripts.diffusion import sem013_expanded_diffusion as S
    images = list(C.GD_LONG_IMAGES)
    t0 = time.time()
    for lam in C.GD_RECON_LAMBDAS:
        for image in images:
            RR.use(S, image)
            S.log(f"=== grafiken_data/rechne_diffusion_lang: {image}, lambda {lam:g}, particles {C.GD_LONG_PARTICLES_NM[lam]}, "
                  f"{C.GD_LONG_T_SIM_S:g} s ===")
            G, T, s, bounds = S.slab_graph()
            net, F, st = S.build_state(G, T, lam, bounds, RR.task_cache(S, G))
            for d in C.GD_LONG_PARTICLES_NM[lam]:
                row = long_run(S, net, F, st, lam, float(d), 200 + int(round(d)))
                if C.GD_LONG_STOP_WHEN_STUCK and stuck(row):
                    S.log(f"  stuck at {d:g} nm: larger particles not run")
                    break
            S.log(f"=== {image}, lambda {lam:g} done ({(time.time() - t0) / 3600:.2f} h since start) ===")
            del net, F
    C.D13_IMAGE, C.RECON_BATCH_OUT = RR.D13_IMAGE, RR.BATCH_OUT


if __name__ == "__main__":
    main()
