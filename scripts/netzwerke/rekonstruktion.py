"""
Reconstruction with two pipelines (user, 2026-12-10, docs/task_netzwerke_torch_gauss.md: "Die reconstruction soll zwei pipelines haben,
einmal v1 wird nun 'Torch Simmulation' genannt und v3 wird 'Gauss Simmulation' genannt aber V3 soll aber als standard sein").

  gauss  (default, C.RECON_PIPELINE) Gauss Simulation = V3: scripts/reconstruction/occlusion_batch.py with the bell fitted to V1
         (OCC_PROFILE "glocke") on the images C.NET_IMAGES (whole image field, automatic centre lines, GPU) -> C.GAUSS_SIM_OUT/<image>.
         Run as its own process, as from its file; images already fitted are skipped there only if --nur-fehlende is given.
  torch  Torch Simulation = V1: not computed again (user, same day: "Speichere alle V1 Dateien so ab, dass sie nicht nochmal gerechnet
         werden müssen"). Checks the frozen archive C.TORCH_SIM_ARCHIVE against its manifest (scripts/netzwerke/torch_archiv.py) and
         reads every network once (hydrosim.recon.netzwerke.torch_network).
Both: one line per image with rods, fibrils, slab depth and total length (hydrosim.recon.netzwerke.network).
Next steps: netzwerke_vergleich.py (comparison, measures), netzwerke_diffusion.py (states, HyPoPy 3D, BD), netzwerke_diffusion_abb.py.

Run from file: scripts/netzwerke/rekonstruktion.py [--pipeline gauss|torch] [--nur-fehlende]
"""
import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from hydrosim import config as C  # noqa: E402


def report(pipeline):
    from hydrosim.recon import netzwerke as NW
    for im in C.NET_IMAGES:
        try:
            n = NW.network(im, pipeline)
        except FileNotFoundError as e:
            print(f"  {im}: missing ({e})")
            continue
        L = sum(NW.length3d(q) for q in n.rods) * 1e-3
        print(f"  {im}: {len(n.rods)} rods, {len(n.fibrils)} fibrils, field {n.box[0]:.0f} x {n.box[1]:.0f} nm, slab depth {n.box[2]:.1f} nm, "
              f"length {L:.1f} um")


def main():
    ap = argparse.ArgumentParser(description="Reconstruction: Gauss Simulation (V3, standard) or Torch Simulation (V1, archive)")
    ap.add_argument("--pipeline", choices=tuple(C.RECON_PIPELINE_NAMES), default=C.RECON_PIPELINE)
    ap.add_argument("--nur-fehlende", action="store_true", help="gauss: only images without rods_z.json in GAUSS_SIM_OUT")
    args = ap.parse_args()
    print(f"=== {C.RECON_PIPELINE_NAMES[args.pipeline]} ===", flush=True)
    if args.pipeline == "gauss":
        todo = [im for im in C.NET_IMAGES if not (args.nur_fehlende and (Path(C.GAUSS_SIM_OUT) / im / "rods_z.json").exists())]
        if todo:
            cmd = [sys.executable, str(ROOT / "scripts" / "reconstruction" / "occlusion_batch.py")]
            if args.nur_fehlende:
                cmd += ["--only", *todo]
            r = subprocess.run(cmd)
            if r.returncode:
                sys.exit(r.returncode)
    else:
        r = subprocess.run([sys.executable, str(ROOT / "scripts" / "netzwerke" / "torch_archiv.py"), "--pruefen"])
        if r.returncode:
            sys.exit(r.returncode)
    report(args.pipeline)


if __name__ == "__main__":
    main()
