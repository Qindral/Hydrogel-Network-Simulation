"""
Comparison of two runs of the rod-renderer protocol (Programmierauftrag: "compare.py <lauf_a> <lauf_b>", user plan of 2026-11-24,
docs/task_rod_renderer_simplification.md).

Run from the file without arguments: recomputes every comparison of the protocol listed in ROD_OUT/summary.json.
Optional: two run names (folders in ROD_OUT/runs), e.g. `rod_renderer_compare.py A4_reference_plus B2_gauss_moment`.
Output: ROD_OUT/compare/<a>__vs__<b>/ (recon/rod_compare.compare).
"""

# Workflow: SEM reconstruction, comparison of two renderer runs (image 013).
# Run from file: scripts/reconstruction/rod_renderer_compare.py (optional: two run names).
from __future__ import annotations

import json
import sys

from hydrosim import config as C
from hydrosim.recon import rod_compare as RC

sys.stdout.reconfigure(encoding="utf-8")


def main(argv):
    runs = C.ROD_OUT / "runs"
    if len(argv) == 2:
        pairs = [tuple(argv)]
    elif not argv:
        summ = json.loads((C.ROD_OUT / "summary.json").read_text(encoding="utf-8"))
        pairs = [tuple(k.split("__vs__")) for k in summ["comparisons"]]
    else:
        raise SystemExit("usage: rod_renderer_compare.py [<run_a> <run_b>]")
    for a, b in pairs:
        s = RC.compare(runs / a, runs / b, C.ROD_OUT / "compare" / f"{a}__vs__{b}", C.ROD_DZ_LIMIT_NM, C.ROD_K_SELECT, C.ROD_SEED)
        print(f"{b} gegen {a}: {s['n_common']} Rods, max |Δz| = {s['max_abs_dz_nm']:.3f} nm, rms {s['rms_dz_nm']:.3f} nm, "
              f"über der Grenze: {s['n_over']}")


if __name__ == "__main__":
    main(sys.argv[1:])
