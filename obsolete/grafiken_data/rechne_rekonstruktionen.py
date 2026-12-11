"""
Long-time diffusion through the reconstructed networks of all 20 mg/mL CPT images of the selection, native and expanded by 30 %
(user, 2026-12-08: "013 und alle anderen Rekonstruktionen"; "nehme alle CPT SEM Bilder der Auswahl"; "einmal das netzwerk nativ und
einmal mit 30% vergrößerung"; "10 - 50 nm durchmesser mit jeweils 2 nm abstand"; "Keine 2D-Trajektorien, EMSD und Fit").

Images GD_RECON_IMAGES, states GD_RECON_LAMBDAS, particles GD_PARTICLES_NM. Per image and lambda the state of
scripts/diffusion/sem013_expanded_diffusion.py (build_state: isotropic expansion D13_VARIANT, periodic mirror box of the central
D13_WINDOW_NM window, fibril diameter D13_FIBRIL_D_NM, distance field, 3D pores, HyPoPy cuts; state.json) and per particle only the
long-time part of its run_particle (GD_DIFFUSION_QUANTITY): accessible and spanning share, BD D_eff / D0 (steric, diffusion.simulate with
BD_N_PARTICLES and the default 3e6 steps) x F_hydro (Brinkman, SIM_CUBE_HYDRO), written to longtime_d<d>.json in the state folder.
No SPT-like tracks, eMSD or fit. A particle_d<d>.json of run_particle already in the folder is reused (its long_time part is the same
computation). Seeds as run_particle with particle index 30 + k of GD_PARTICLES_NM.

That script is written for one image (C.D13_IMAGE, module folder OUT); here both are set per image inside this process only:
C.D13_IMAGE = image and OUT = D13_OUT for D13_IMAGE (its cached states are reused), GD_RECON_CACHE/<image> for the others.
Network source: Rekonstruktion_Batch (RECON_BATCH_OUT/<image>, expansion_network.image_curves). An image not in that batch
(20mg_100nm_50kx_014) is reconstructed first with the batch pipeline (recon/pipeline.run_image, own process as sem_rod_batch.py) into
GD_RECON_CACHE/rekonstruktion/<image>, and image_curves reads it there (C.RECON_BATCH_OUT set to that folder for this image only).
The expansion to lambda: the expansion_network cache where it holds the lambda, else continued from the nearest known lambda
(expansion_X of that script, steps of EXPAND_LAMBDA_STEP).
42 mg/mL (user, 2026-12-08: mesh size and cavity native and +30 %, "auch für die 42 Milligramm/mL"): the states of
GD_RECON_IMAGES_42 at GD_RECON_LAMBDAS are built the same way (GD_RECON_CACHE/<image>), without particles.
Order: reconstruction, then lambda by lambda, image by image (D13_IMAGE first), then the 42 mg/mL states. Nothing cached is recomputed; an interrupted run
continues where it stopped. GPU, about 0.5-1.5 min per particle and state.

Run from file: scripts/grafiken_data/rechne_rekonstruktionen.py (no arguments)
"""
import json
import multiprocessing as mp
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import numpy as np  # noqa: E402

from hydrosim import config as C  # noqa: E402

D13_IMAGE = C.D13_IMAGE
BATCH_OUT = C.RECON_BATCH_OUT
OWN_RECON = C.GD_RECON_CACHE / "rekonstruktion"


def out_dir(image):
    return C.D13_OUT if image == D13_IMAGE else C.GD_RECON_CACHE / image


def recon_root(image):
    """Folder whose <image> subfolder holds the batch reconstruction of the image."""
    return BATCH_OUT if (BATCH_OUT / image / "summary.json").exists() else OWN_RECON


def use(S, image):
    """Point sem013_expanded_diffusion and expansion_network at one image (this process only)."""
    C.D13_IMAGE = image
    C.RECON_BATCH_OUT = recon_root(image)
    S.OUT = out_dir(image)


def _reconstruct(path, out):
    sys.stdout.reconfigure(encoding="utf-8")
    from hydrosim.recon import pipeline
    s = pipeline.run_image(path, out, log=lambda m: print(f"  [{Path(path).stem}] {m}", flush=True))
    return {k: s[k] for k in ("n_rods", "thickness_nm", "visible_depth_nm", "pixel_nm")}


def reconstruct_missing(S):
    for image in C.GD_RECON_IMAGES:
        if recon_root(image) == BATCH_OUT or (OWN_RECON / image / "summary.json").exists():
            continue
        path = C.OCC_BATCH_DIR / f"{image}.tif"
        S.log(f"=== grafiken_data/rechne_rekonstruktionen: {image} not in {BATCH_OUT.name}, batch pipeline -> {OWN_RECON / image} ===")
        t0 = time.time()
        with ProcessPoolExecutor(max_workers=1, mp_context=mp.get_context("spawn")) as ex:
            s = ex.submit(_reconstruct, str(path), str(OWN_RECON / image)).result()
        S.log(f"  {image}: {s['n_rods']} rods, pixel {s['pixel_nm']:.2f} nm, apparent width {s['thickness_nm']:.1f} nm, "
              f"D_vis {s['visible_depth_nm']:.0f} nm ({(time.time() - t0) / 60:.1f} min)")


def task_cache(S, G):
    """expansion_network cache of the image; without one, the reconstructed configuration as lambda 1 (S.expansion_X cannot start
    from lambda 1 without a known state: it then writes a result of zero steps; with lambda 1 known, lambda 1 is that configuration
    and any larger lambda continues from it, as in S.expansion_X)."""
    return S.task_cache() or {"X": {1.0: G.X0.copy()}}


def long_time(S, net, F, st, lam, dia, k):
    """Long-time part of S.run_particle (identical computation and seed); cached as longtime_d<d>.json."""
    from hydrosim import diffusion, geometry
    from scripts.diffusion.cube_particles import f_hydro
    d = S.sdir(lam)
    full = d / f"particle_d{dia:g}.json"
    if full.exists():
        r = json.loads(full.read_text(encoding="utf-8"))
        if "long_time" in r or r.get("status", "simulated") != "simulated":
            return r
    path = d / f"longtime_d{dia:g}.json"
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    t0 = time.time()
    a = 0.5 * dia
    fh = f_hydro(dia, st["phi"], {"hydro": C.SIM_CUBE_HYDRO, "d_nm": C.D13_FIBRIL_D_NM})
    F2 = np.ascontiguousarray(F[::2, ::2, ::2])
    row = {"diameter_nm": dia, "D0_um2_s": C.stokes_einstein_nm2_per_s(dia) * 1e-6, "F_hydro": fh,
           "accessible_fraction": float(np.mean(F > a)), "spanning_share": geometry.spanning_fraction(F2, a)}
    row["trapped"] = row["spanning_share"] == 0.0
    seed = C.D13_SEED + 100 * int(round(1e4 * lam)) + 10 * k
    if row["accessible_fraction"] == 0 or F.max() <= a + 2 * C.BD_SIGMA_NM:
        row["status"] = "no room"
    else:
        try:
            bd = diffusion.simulate(F, S.H, net.box, dia, n_particles=C.BD_N_PARTICLES, seed=seed)
            s, se = diffusion.d_eff_ratio(bd)
            row["long_time"] = {"steric": s, "steric_se": se, "ratio": s * fh, "ratio_se": se * fh}
            row["status"] = "simulated"
        except RuntimeError as e:
            row.update({"status": f"no room ({e})", "trapped": True})
    row["minutes"] = (time.time() - t0) / 60
    S.write_json(path, row)
    lt = row.get("long_time")
    S.log(f"  {C.D13_IMAGE}, lambda {lam:.4f}, d {dia:g} nm: " + (f"long-time D/D0 {lt['ratio']:.4f} (steric {lt['steric']:.4f} x F_hydro "
          f"{fh:.3f})" if lt else row["status"]) + f" | accessible {row['accessible_fraction']:.3f}, spanning {row['spanning_share']:.2f}"
          f"{' TRAPPED' if row['trapped'] else ''} ({row['minutes']:.1f} min)")
    return row


def main():
    from scripts.diffusion import sem013_expanded_diffusion as S
    images = [D13_IMAGE] + [i for i in C.GD_RECON_IMAGES if i != D13_IMAGE]
    t0 = time.time()
    reconstruct_missing(S)
    for lam in C.GD_RECON_LAMBDAS:
        for image in images:
            use(S, image)
            S.log(f"=== grafiken_data/rechne_rekonstruktionen: {image}, lambda {lam:g}, particles {C.GD_PARTICLES_NM} ===")
            G, T, s, bounds = S.slab_graph()
            net, F, st = S.build_state(G, T, lam, bounds, task_cache(S, G))
            for k, d in enumerate(C.GD_PARTICLES_NM):
                long_time(S, net, F, st, lam, float(d), 30 + k)
            S.log(f"=== {image}, lambda {lam:g} done ({(time.time() - t0) / 3600:.2f} h since start) ===")
            del net, F
    for lam in C.GD_RECON_LAMBDAS:                         # 42 mg/mL: states only (mesh size, cavity), no particles
        for image in C.GD_RECON_IMAGES_42:
            use(S, image)
            S.log(f"=== grafiken_data/rechne_rekonstruktionen: {image}, lambda {lam:g}, state only ===")
            G, T, s, bounds = S.slab_graph()
            S.build_state(G, T, lam, bounds, task_cache(S, G))
    C.D13_IMAGE, C.RECON_BATCH_OUT = D13_IMAGE, BATCH_OUT


if __name__ == "__main__":
    main()
