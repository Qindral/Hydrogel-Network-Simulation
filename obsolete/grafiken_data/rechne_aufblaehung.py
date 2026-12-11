"""
Additional swelling states of the reconstructed network of image 013 for the swelling figure (user, 2026-12-07: "Simulierte D_eff/D0
für 35 und 50 nm gegen den Aufblähfaktor der 3D-Struktur (1,0 bis 1,4)").

The bisection of scripts/diffusion/sem013_expanded_diffusion.py simulated lambda = 1, 1.25, 1.3125, 1.34375 (35 nm only), 1.3647 and
1.375 inside GD_SWELL_RANGE. This script adds the states GD_SWELL_EXTRA_LAMBDA with the 35 and 50 nm particles, with exactly the
functions, parameters and cache layout of that script (build_state, run_particle; D13_OUT/lam<lambda>/, a state with other parameters
is refused there). Seeds as in its bisection (particle index 10 + k). Nothing already cached is recomputed.

Run from file: scripts/grafiken_data/rechne_aufblaehung.py (no arguments; GPU as sem013_expanded_diffusion.py).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from hydrosim import config as C  # noqa: E402


def main():
    from scripts.diffusion import sem013_expanded_diffusion as S
    S.log(f"=== grafiken_data/rechne_aufblaehung: lambda {C.GD_SWELL_EXTRA_LAMBDA} ===")
    G, T, s, bounds = S.slab_graph()
    cache = S.task_cache()
    for lam in C.GD_SWELL_EXTRA_LAMBDA:
        net, F, st = S.build_state(G, T, lam, bounds, cache)
        for k, d in enumerate(C.D13_TARGETS):
            S.run_particle(net, F, st, lam, d, 10 + k)
    S.log("=== grafiken_data/rechne_aufblaehung done ===")


if __name__ == "__main__":
    main()
