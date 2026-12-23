"""
Gauss Simulation (V3) of the CPD images that were not reconstructed yet (user, 2026-12-22: "nun möchte ich, dass alle Bilder CPD (20 und
42) rekonstruiert werden"): C.NET_IMAGES_CPD_NEU = the CPD images of the HyPoPy fields of figure 4.19 (QC "ok", <= GD_MAX_PIXEL_NM)
outside NET_IMAGES / NET_IMAGES_42. They are not in OCC_BATCH_DIR and not in the frozen V1 archive, so per image:
  1 crossing (ladder) fit: recon/pipeline.run_image on the read-only TIFF (SEM_DATA_ROOT / GD_SEM_SOURCE, grafiken_data/_common.sem_path)
    into C.NET_LADDER_OUT/<image> (as for 20mg_150nm_80kx_004 on 2026-12-21): automatic centre lines of the whole image (GPU), visible
    depth D of the crossing fit (netzwerke.ladder_depth reads it there); skipped when its summary.json exists;
  2 Gauss Simulation: scripts/reconstruction/occlusion_batch.py unchanged in its settings (central OCC_BATCH_FIELD_NM field, bell
    OCC_GLOCKE_*, I_max rule, depth law gauss_ladder with bending penalty and crossing order from the image, real occlusion), centre
    lines and detector noise from step 1 (occlusion_batch.centre_lines), output C.GAUSS_SIM_OUT/<image>; skipped when its summary.json
    exists (delete the folder to refit).
The images are fitted one after the other (one GPU); an interrupted run continues with the next missing step.
Run from file: scripts/auswertung_dez/rekonstruktion_alle_cpd.py [--only NAME ...]
"""
import argparse
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "reconstruction"))
sys.path.insert(0, str(ROOT / "scripts" / "grafiken_data"))

from hydrosim import config as C  # noqa: E402
import _common as K  # noqa: E402
import occlusion_batch as OB  # noqa: E402


def tif(image):
    p = Path(K.sem_path(rf"CPT\{image}.tif"))
    if not p.exists():
        raise FileNotFoundError(p)
    return p


def ladder(image):
    from hydrosim.recon import pipeline as PP
    out = Path(C.NET_LADDER_OUT) / image
    if (out / "summary.json").exists():
        return False
    t0 = time.time()
    print(f"[{time.strftime('%H:%M')}] {image}: crossing fit (recon/pipeline.run_image) -> {out}", flush=True)
    s = PP.run_image(tif(image), out, log=lambda m: print(m, flush=True))
    print(f"  {image}: D {s.get('visible_depth_nm'):.1f} nm (thickness {s.get('thickness_assumed_nm')}), {s.get('n_crossings')} crossings, "
          f"{(time.time() - t0) / 60:.1f} min", flush=True)
    return True


def main():
    ap = argparse.ArgumentParser(description="crossing fit and Gauss Simulation of the CPD images not reconstructed yet")
    ap.add_argument("--only", nargs="*", default=None)
    args = ap.parse_args()
    images = [im for im in C.NET_IMAGES_CPD_NEU if args.only is None or im in args.only]
    paths = {im: tif(im) for im in images}
    for im in images:
        ladder(im)
    todo = [im for im in images if not (Path(C.GAUSS_SIM_OUT) / im / "summary.json").exists()]
    print(f"Gauss Simulation: {len(todo)} of {len(images)} images to fit: {todo}", flush=True)
    if not todo:
        return 0
    OB.images = lambda all_images=False: [paths[im] for im in todo]
    sys.argv = [sys.argv[0], "--only", *todo]
    return OB.main()


if __name__ == "__main__":
    sys.exit(main())
