"""
Image 013 fitted with the two intensity functions of the occlusion renderer (user, 2026-12-03: "Könnte man die Intensitätsfunktion des
Renderers an V1 angleichen - also wie V1 die Fibrillen rechnet erscheint es mir schmaler und dadurch werden die Fibrillen schärfer
unterschieden"): "alpha" (OCC_BATCH: sigma(s), cut opacity; OCC_OUT/batch) and "v1" (Gaussian stroke sigma = OCC_V1_SIGMA_NM, opacity g;
occlusion_batch.py --only 20mg_50nm_500kx_013 --profile v1 -> OCC_OUT/batch_v1). Everything else identical.
Per profile: chi2/px of the image and of the four segmented crops, agreement with V1 on the crops (vergleich_ausschnitte_v1.main),
crossings interpenetrating > 3 nm, 3D pores; and a crop of the image with both renderings (figure).
Output: OUTPUT_ROOT/Methodenteil_Bilder/profil_v1_013_vergleich.json/.png/.pdf
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from hydrosim import config as C
from hydrosim import plotting as PL
from hydrosim.recon import occlusion_full as OF

import glocken_renderer as G
import vergleich_ausschnitte_v1 as V

RUNS = (("alpha", Path(C.OCC_OUT) / "batch"), ("v1", Path(C.OCC_OUT) / "batch_v1"))
CROP = (slice(300, 560), slice(700, 960))          # display only: 140 x 140 nm of 013


def main():
    out, img = {}, {}
    for prof, d in RUNS:
        S = json.loads((d / V.T.IMAGE / "summary.json").read_text(encoding="utf-8"))
        summ, nets = V.main(d, write=False, verbose=False)
        row = {"chi2_per_pix": S["chi2_per_pix"], "lt3d_all": S["lt3d_all"], "edm3d_all": S["edm3d_all"], "slab_depth_nm": S["slab_depth_nm"],
               "chi2_crops": {k: v["now"] for k, v in summ["chi2"].items()}, "chi2_crops_V1": {k: v["V1"] for k, v in summ["chi2"].items()},
               "rods_found_80pct": summ["rods_found_80pct"], "dxy_median_nm": summ["dxy_median_of_rod_medians_nm"], "z": summ["z"]}
        for law in ("log", "uniform"):
            con = OF.rod_contacts(nets[f"batch_{law}"], C.OCC_TUBE_RADIUS_NM, end_nm=5.0, step_nm=1.0)
            cr = np.array([c["depth_nm"] for c in con if c["kind"] == "cross"])
            row[f"cross_over3_{law}"] = int((cr > 3).sum())
        out[prof] = row
        img[prof] = np.load(d / V.T.IMAGE / "rendered.npy")
        img["obs"] = np.load(d / V.T.IMAGE / "observed.npy")
        print(prof, json.dumps({k: v for k, v in row.items() if k != "z"}))
    (G.OUT_DIR / "profil_v1_013_vergleich.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    with PL.style():
        fig, axs = plt.subplots(1, 3, figsize=(PL.WIDTH["full"], 2.2), constrained_layout=True)
        vmax = np.percentile(img["obs"][CROP], 99.7)
        for ax, (k, t) in zip(axs, (("obs", "SEM 013"), ("alpha", f"now: sigma(s), chi2/px {out['alpha']['chi2_per_pix']:.2f}"),
                                    ("v1", f"V1 stroke: sigma 4.22 nm, chi2/px {out['v1']['chi2_per_pix']:.2f}"))):
            ax.imshow(img[k][CROP], cmap="gray", vmin=0, vmax=vmax)
            ax.set_title(t, fontsize=6); ax.set_xticks([]); ax.set_yticks([])
        fig.savefig(G.OUT_DIR / "profil_v1_013_vergleich.pdf")
        print(PL.save(fig, G.OUT_DIR / "profil_v1_013_vergleich.png"))


if __name__ == "__main__":
    main()
