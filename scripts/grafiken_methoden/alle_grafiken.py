"""
Runs every figure script of the Methods chapter (scripts/grafiken_methoden) in the order of their dependencies (user, 2026-12-10:
"die Skripte für die Bilderstellung auch aufgeräumt für das Methoden-Chapter und das Data-Chapter"). Each script runs in its own
Python process, as when started from its file. Renderer and depth law are those of the Gauss Simulation (OCC_GLOCKE_*, NET_DEPTH_LAW);
the Torch Simulation (V1) enters only as the frozen archive. The Data chapter: scripts/grafiken_data/alle_grafiken.py.

Run from file: scripts/grafiken_methoden/alle_grafiken.py
"""
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORDER = [
    "glocken_renderer.py",          # measured cross-section bells and the renderer function (fig:meth:renderer)
    "glocke_v1_angleichen.py",      # the bell of the Gauss Simulation fitted to V1: parameters OCC_GLOCKE_*, before / after (HTML)
    "verdeckung_demo.py",           # occlusion instead of addition, with the bell of the Gauss Simulation
    "tiefenmodell_empirisch.py",    # depth law of the Gauss Simulation (NET_DEPTH_LAW) against V1, 013 in 3D (HTML page 40)
]


def main():
    failed = []
    for name in ORDER:
        t0 = time.time()
        print(f"=== {name}", flush=True)
        r = subprocess.run([sys.executable, str(HERE / name)], cwd=HERE)
        print(f"    exit {r.returncode}, {time.time() - t0:.0f} s", flush=True)
        if r.returncode:
            failed.append(name)
    print("all done" if not failed else f"failed: {', '.join(failed)}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
