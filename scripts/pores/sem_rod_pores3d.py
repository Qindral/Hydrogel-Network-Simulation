"""
3D pore sizes (largest inscribed sphere / local thickness) of the reconstructed 20 mg/mL CPT images,
compared with HyPoPy's 2D local thickness of the same images (reference run). Runs from the file;
reads RECON_BATCH_OUT, writes RECON_BATCH_OUT/pores3d.json. Method: hydrosim/recon/pores3d.py.
"""

# Workflow: 3D pore geometry and HyPoPy threshold analysis.
# Run from file: scripts/pores/sem_rod_pores3d.py (no command-line arguments).
# Model parameters and result/cache locations remain in hydrosim.config.
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from hydrosim import config as C  # noqa: E402
from hydrosim.recon import pores3d as P3  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")


def hypopy_values():
    t = pd.read_csv(C.REFERENCE_RUN / "Zusammenfassung_unthresholded.csv")
    t["file"] = t["Bild"].astype(str).str.replace("\\", "/", regex=False).str.split("/").str[-1]
    return {r["file"][:-4]: {"lt_mean_lose_nm": r["lt_mean_lose_nm"], "lt_mean_restriktiv_nm": r["lt_mean_restriktiv_nm"],
                             "pore_fraction_lose": r["Porenanteil_lose"], "pore_fraction_restriktiv": r["Porenanteil_restriktiv"]}
            for _, r in t.iterrows()}


def main():
    hp = hypopy_values()
    out_path = C.RECON_BATCH_OUT / "pores3d.json"
    res = json.loads(out_path.read_text(encoding="utf-8")) if out_path.exists() else {}
    names = sorted(p.name for p in C.RECON_BATCH_OUT.iterdir()
                   if p.name.startswith("20mg") and (p / "cache" / "refit.pkl").exists())
    for n in names:
        if n in res:
            continue
        t0 = time.time()
        rods, W, H, D, s = P3.rods_3d(C.RECON_BATCH_OUT / n)
        r = P3.analyse(rods, W, H, D)
        r.update({"signal": s["signal"], "pixel_nm": s["pixel_nm"], "D_vis_nm": D, "hypopy": hp.get(n)})
        res[n] = r
        out_path.write_text(json.dumps(res, indent=1, default=float), encoding="utf-8")
        print(f"✅ {n}: 3D mean {r['lt_mean_nm']:.1f} nm, median {r['lt_median_nm']:.1f}, p90 {r['lt_p90_nm']:.1f}, "
              f"porosity core {r['porosity_core']:.3f}; HyPoPy 2D lose {hp.get(n, {}).get('lt_mean_lose_nm', float('nan')):.1f}, "
              f"restriktiv {hp.get(n, {}).get('lt_mean_restriktiv_nm', float('nan')):.1f} ({time.time() - t0:.0f} s)", flush=True)


if __name__ == "__main__":
    main()
