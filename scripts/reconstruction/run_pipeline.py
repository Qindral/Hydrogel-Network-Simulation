"""
Main pipeline, in order: 2D SEM image -> 3D reconstruction -> 3D pore size -> final evaluation (scripts/README.md).
Every step runs as its own process (sem_rod_batch.py uses multiprocessing) and caches its stages, so a rerun skips
finished work and only computes what is missing. Stops at the first failing step. Runs from the file.
"""

# Workflow: SEM reconstruction and renderer calibration.
# Run from file: scripts/reconstruction/run_pipeline.py (no command-line arguments).
# Model parameters and result/cache locations remain in hydrosim.config.
from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
STEPS = [
    ("sem_rod_calibration_iter1.py", "1a renderer calibrated on the segmented crops of image 013"),
    ("sem_rod_full_image.py", "1b centre lines + depth fit of the whole image 013"),
    ("sem_rod_full_recalibration.py", "1c renderer recalibrated on the whole image, depth scale, fibrils"),
    ("sem_rod_batch.py", "2  3D reconstruction (centre lines + depth) of all CPT images, network statistics"),
    ("../pores/sem_rod_pores3d.py", "3  3D pore sizes of the reconstructed visible layers"),
    ("report.py", "4  final evaluation: table, group mean, figure"),
]


STEP_ARGUMENTS = {"report.py": ["--mode", "final"]}


def main():
    for name, what in STEPS:
        t0 = time.time()
        print(f"▶ {what} ({name})", flush=True)
        subprocess.run([sys.executable, str(HERE / name)] + STEP_ARGUMENTS.get(name, []), check=True)
        print(f"✅ {name} ({time.time() - t0:.0f} s)", flush=True)


if __name__ == "__main__":
    main()
