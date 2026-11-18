"""
Renderer of iteration 1 on crops of other images (user, 2026-11-11: "Evtl kannst du damit den Renderer Testen und verbessern").

Renderer: final calibration of iteration 1 (law RECON_FULL_LAW) of the run with the corrected segmentation (RECON_ITER1_OUT) and,
for comparison, of the first run (RECON_OUT). Test crops: every crop of MANUAL_TEST_DIRS[1] ("erster Test", other images than 013) with
the user's polylines as rods (geometry as in iteration 1, pixel parameters from nm via recon/pipeline.set_pixel_size), and crop 4 of
013 (the test crop of iteration 1) as reference. Per crop and renderer:
  fixed   renderer fixed (A0, sigma0, k), only depths and background fitted (as the crop-4 test of iteration 1);
  own     renderer calibrated on this crop alone (lower bound of the score for this model);
  shape   A0 of 'own', sigma0 and k of iteration 1, depths and background refitted (does the shape of the renderer transfer when
          only the brightness scale of the image differs?).
Score S as in iteration 1 (~1 for a perfect model). Output OUTPUT_ROOT/detection_test/renderer_transfer.json.
"""

# Workflow: Reconstruction diagnostics and synthetic validation.
# Run from file: scripts/validation/renderer_transfer_test.py (no command-line arguments).
# Model parameters and result/cache locations remain in hydrosim.config.
from __future__ import annotations

import json
import pickle
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from hydrosim import config as C  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
OUT = C.OUTPUT_ROOT / "detection_test"
ROUNDS_OWN = 3                       # PROPOSED: calibration rounds of the per-crop renderer ('own')


def test_crop(path, k):
    """Crop object of a test crop (pixels from the original at the matched position, the user's polylines as rods)."""
    import tifffile
    from hydrosim.recon import data, pipeline as PP
    from hydrosim.reference import noise_model
    from hydrosim.recon.renderer import Noise
    from scripts.validation.detection_vs_manual import locate
    name = re.sub(r"-\d+$", "", path.stem)
    image, meta = PP.load_image(C.SEM_DATA_ROOT / f"{name}.tif")
    PP.set_pixel_size(meta["pixel_nm"])
    raw = tifffile.imread(path).astype(float)
    x0, y0, ncc, same = locate(raw, image)
    sub = image[y0:y0 + raw.shape[0], x0:x0 + raw.shape[1]]
    rods = [data.build_rod(k, j, xy, raw.shape, meta["pixel_nm"]) for j, xy in data.read_polylines(path)]
    crop = data.Crop(index=k, name=path.stem, image=sub, origin=(x0, y0), rods=rods, valid=np.ones(raw.shape, bool), burned_px=0)
    a, b = noise_model(image)
    return crop, Noise(a, b), meta["pixel_nm"], same


def main():
    import torch
    from hydrosim.recon import data, model as M, optimize as OP
    from hydrosim.recon.renderer import CropTensors, DEVICE, DT, Noise
    law = C.RECON_FULL_LAW
    renderers = {}
    for tag, d in (("segmentation 2026-11-11", C.RECON_ITER1_OUT), ("first run 2026-10-12", C.RECON_OUT)):
        p = d / "cache" / f"final_{law}.pkl"
        if p.exists():
            renderers[tag] = pickle.load(open(p, "rb"))["state"]["gu"]
    if not renderers:
        raise FileNotFoundError("no final renderer of iteration 1")
    items = []
    # reference: crop 4 of 013 with the corrected segmentation
    from hydrosim.recon import pipeline as PP
    PP.set_pixel_size(0.539583)
    n013 = Noise(*pickle.load(open((C.RECON_ITER1_OUT if (C.RECON_ITER1_OUT / "cache" / "noise.pkl").exists() else C.RECON_OUT)
                                   / "cache" / "noise.pkl", "rb")))
    items.append(("013-4 (iteration-1 test crop)", data.load_crop(C.RECON_TEST_CROP, data.original_image()), n013, C.RECON_PIXEL_NM, 1.0))
    for k, path in enumerate(sorted(Path(C.MANUAL_TEST_DIRS[1]).glob("*.tif"))):
        crop, noise, px, same = test_crop(path, 10 + k)
        items.append((path.name, crop, noise, px, same))
    rows = []
    for label, crop, noise, px, same in items:
        PP.set_pixel_size(px)
        ct = CropTensors(crop, noise)
        own, _, _ = OP.calibrate(law, [ct], rounds=ROUNDS_OWN, log=lambda m: None, label=label)
        g_own = OP.natural_numpy(law, own.gu)
        row = {"crop": label, "pixel_nm": px, "identical_pixels": same, "n_rods": len(crop.rods),
               "own": {"S": own.evaluate()[1][0]["S"], "renderer": g_own}}
        for tag, gu in renderers.items():
            gu_t = torch.as_tensor(gu, dtype=DT, device=DEVICE)
            g_it = OP.natural_numpy(law, gu_t)
            fixed = OP.fit_test(law, gu_t, ct)
            shape_g = dict(g_it, A0=g_own["A0"])
            shape = OP.fit_test(law, M.unconstrained(law, shape_g, DEVICE), ct)
            row[tag] = {"renderer": g_it, "S_fixed": fixed.evaluate()[1][0]["S"], "S_shape": shape.evaluate()[1][0]["S"]}
        rows.append(row)
        print(f"{label} ({px:.2f} nm/px, {len(crop.rods)} rods): own S {row['own']['S']:.2f} (A0 {g_own['A0']:.0f}, sigma0 {g_own['sigma0']:.2f} nm, "
              f"k {g_own['k']:.3g}) | " + " | ".join(f"{t}: fixed {row[t]['S_fixed']:.2f}, shape {row[t]['S_shape']:.2f}" for t in renderers), flush=True)
        (OUT / "renderer_transfer.json").write_text(json.dumps({"law": law, "renderers": list(renderers), "rows": rows}, indent=1, default=float),
                                                    encoding="utf-8")
    print("done", OUT, flush=True)


if __name__ == "__main__":
    main()
