"""
States of the reconstructed networks of the 42 mg/mL CPT images, native and expanded by 30 %, for the 3D column of Abb41 and the cavity
of the length-scale figures (user, 2026-12-08: "Dagegen brauchen wir auch die 40 Milligramm pro Milliliter Hydrogel ausgewertet").
No diffusion (user, 2026-12-09: "Fokussiere dich für die Diffusionssimmulation nur auf die 20 mg/mL"); long-time particle files of
a run of 2026-12-08 may lie in the state folders and are not used.

Images GD_RECON_IMAGES_42, all reconstructed in Rekonstruktion_Batch (RECON_BATCH_OUT) with the same pipeline as the 20 mg/mL images.
Per image and lambda GD_RECON_LAMBDAS the state of scripts/diffusion/sem013_expanded_diffusion.py (build_state: isotropic expansion
D13_VARIANT, periodic mirror box of the central D13_WINDOW_NM window, fibril diameter D13_FIBRIL_D_NM, distance field, 3D pores incl.
the 3D local thickness cavity_lt_mean_nm, HyPoPy cuts; state.json) into GD_RECON_CACHE/<image>/lam<lambda>/, as rechne_rekonstruktionen.py
does (its function use() points that script at the image). Nothing cached is recomputed. rechne_rekonstruktionen.py builds the same
states at its end; do not run both at once.

Run from file: scripts/grafiken_data/rechne_rekonstruktionen_42mg.py (no arguments)
"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from hydrosim import config as C  # noqa: E402

import rechne_rekonstruktionen as RR  # noqa: E402


def main():
    from scripts.diffusion import sem013_expanded_diffusion as S
    t0 = time.time()
    for lam in C.GD_RECON_LAMBDAS:
        for image in C.GD_RECON_IMAGES_42:
            if RR.recon_root(image) != RR.BATCH_OUT:
                raise FileNotFoundError(f"{image}: no reconstruction in {RR.BATCH_OUT}")
            RR.use(S, image)
            S.log(f"=== grafiken_data/rechne_rekonstruktionen_42mg: {image}, lambda {lam:g} (state only) ===")
            G, T, s, bounds = S.slab_graph()
            net, F, st = S.build_state(G, T, lam, bounds, RR.task_cache(S, G))
            S.log(f"  {image}: phi {st['phi']:.4f}, 3D cavity LT mean {st['geometry']['cavity_lt_mean_nm']:.1f} nm "
                  f"({(time.time() - t0) / 60:.1f} min since start)")
            del net, F
    C.D13_IMAGE, C.RECON_BATCH_OUT = RR.D13_IMAGE, RR.BATCH_OUT


if __name__ == "__main__":
    main()
