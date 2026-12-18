"""
Gauss Simulation (V3) of the 42 mg/mL CPT images (user, 2026-12-17: "simuliere mit 42 Milligramm in 3D und bestimme mit HypoPy die
Porengröße und zeige sie dann auch im entsprechenden Grafik an. fig 4.22 Auch hier immer mit Wänden").

Images C.NET_IMAGES_42 (42 mg/mL, <= GD_MAX_PIXEL_NM). The fit is scripts/reconstruction/occlusion_batch.py unchanged (same settings as
the 20 mg/mL images: automatic centre lines of the Torch archive, central OCC_BATCH_FIELD_NM field, bell OCC_GLOCKE_*, I_max rule,
GPU); only its image list is replaced here, because occlusion_batch.images() takes the 20 mg/mL prefix OCC_BATCH_PREFIX and NET_IMAGES.
Output as for 20 mg/mL: C.GAUSS_SIM_OUT/<image>/ (rods_z.json, observed.npy, rendered.npy, summary.json, bild.png), read by
hydrosim.recon.netzwerke.network(image); GAUSS_SIM_OUT/summary.csv and uebersicht then list the 42 mg/mL images as well.
Images already fitted are skipped (delete the folder to refit).

Run from file: scripts/auswertung_dez/rekonstruktion_42mg.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "reconstruction"))

from hydrosim import config as C  # noqa: E402
import occlusion_batch as OB  # noqa: E402


def main():
    todo = [im for im in C.NET_IMAGES_42 if not (Path(C.GAUSS_SIM_OUT) / im / "summary.json").exists()]
    print(f"42 mg/mL Gauss Simulation: {len(todo)} of {len(C.NET_IMAGES_42)} images to fit: {todo}", flush=True)
    if not todo:
        return 0
    OB.images = lambda all_images=False: [Path(C.OCC_BATCH_DIR) / f"{im}.tif" for im in C.NET_IMAGES_42]
    sys.argv = [sys.argv[0], "--only", *todo]
    return OB.main()


if __name__ == "__main__":
    sys.exit(main())
