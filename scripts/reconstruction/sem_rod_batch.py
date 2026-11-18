"""
Rod reconstruction on all CPT evaluation images (task docs/task_sem_rod_batch.md).

Runs from the file, no console arguments. Input RECON_BATCH_IN (read-only, TIFF files of the top
folder; the PNG and the folder "obsolete" are not used), output RECON_BATCH_OUT/<image>/ plus
summary.csv, summary.json and report.md in RECON_BATCH_OUT. Each image runs in its own process
(recon/pipeline.py, pixel parameters from nm); finished images are cached and skipped.
"""

# Workflow: SEM reconstruction and renderer calibration.
# Run from file: scripts/reconstruction/sem_rod_batch.py (no command-line arguments).
# Model parameters and result/cache locations remain in hydrosim.config.
from __future__ import annotations

import json
import multiprocessing as mp
import sys
import time
import traceback
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from hydrosim import config as C  # noqa: E402

LOG = []


def log(msg):
    line = f"[{time.strftime('%H:%M:%S')}] {msg}"
    print(line, flush=True)
    LOG.append(line)
    C.RECON_BATCH_OUT.mkdir(parents=True, exist_ok=True)
    (C.RECON_BATCH_OUT / "run_log.txt").write_text("\n".join(LOG) + "\n", encoding="utf-8")


def _worker(path):
    sys.stdout.reconfigure(encoding="utf-8")
    from hydrosim.recon import pipeline
    out = C.RECON_BATCH_OUT / Path(path).stem
    lines = []

    def wlog(m):
        lines.append(m)
        print(f"  [{Path(path).stem}] {m}", flush=True)
    try:
        s = pipeline.run_image(path, out, log=wlog)
        return {"ok": True, "summary": s, "log": lines}
    except Exception:
        return {"ok": False, "error": traceback.format_exc(), "log": lines}


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    files = sorted(p for p in C.RECON_BATCH_IN.glob("*.tif"))
    log(f"{len(files)} TIFF images in {C.RECON_BATCH_IN}")
    # 013 first: it is the reference image of the detailed runs
    files.sort(key=lambda p: (p.stem != "20mg_50nm_500kx_013", p.name))
    results = {}
    ctx = mp.get_context("spawn")
    for p in files:
        t0 = time.time()
        with ProcessPoolExecutor(max_workers=1, mp_context=ctx) as ex:
            r = ex.submit(_worker, str(p)).result()
        if r["ok"]:
            s = r["summary"]
            results[p.stem] = s
            log(f"✅ {p.stem}: {s['n_rods']} Stäbchen, S = {s['S']:.2f}, Dicke {s['thickness_nm']:.1f} nm, "
                f"D_vis = {s['visible_depth_nm']:.0f} nm ({s['n_crossings']} Kreuzungen), "
                f"Lp 3D {s['Lp3d_nm'] or float('nan'):.0f} nm ({time.time() - t0:.0f} s)")
        else:
            results[p.stem] = {"image": p.name, "error": r["error"].splitlines()[-1]}
            log(f"❌ {p.stem}: {r['error'].splitlines()[-1]}")
        (C.RECON_BATCH_OUT / "summary.json").write_text(json.dumps(results, indent=1, default=float), encoding="utf-8")
    from hydrosim.recon import report_batch
    report_batch.write(C.RECON_BATCH_OUT, results, log)
    log("✅ Übersicht geschrieben")


if __name__ == "__main__":
    main()
