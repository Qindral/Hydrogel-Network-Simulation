"""
Frozen archive of the Torch Simulation (V1) results, so that nothing of V1 is computed again (user, 2026-12-10: "Speichere alle V1
Dateien so ab, dass sie nicht nochmal gerechnet werden müssen - also sowohl die Ausschnitte als auch die SEM Bilder mit mpp<2 auf die
sollen dann nur noch zugegriffen werden"; docs/task_netzwerke_torch_gauss.md).

Copied (read-only sources stay untouched) into C.TORCH_SIM_ARCHIVE:
  Ausschnitte/            the whole of C.RECON_OUT (iteration 1 on the hand-segmented crops: crops, model, cache, report)
  Bilder/<image>/         every image folder of C.RECON_BATCH_OUT incl. cache/ (the 9 images C.NET_IMAGES with pixel size < 2 nm, and
                          the others of the V1 batch: 20 mg/mL > 2 nm and 42 mg/mL, which the figures of 42 mg/mL still read), and
                          the own V1 reconstructions of scripts/grafiken_data (C.GD_RECON_CACHE/rekonstruktion/<image>)
  Bilder/_gesamt/         the files at the top of C.RECON_BATCH_OUT (summary, network statistics, connectivity, reports)
  Zustaende/<image>/      every V1 diffusion state already computed (lam*/ with network.pkl, state.json, lang_d*.json, particle_d*.json,
                          expansion/): C.D13_OUT for C.D13_IMAGE, C.GD_RECON_CACHE/<image> for the others
  manifest.json           every file with its source, size and sha256
Every copied file is set read-only. Run again: files already in the archive with the same sha256 are skipped; a file whose source
changed is reported and NOT overwritten (the archive is frozen). From then on hydrosim.recon.netzwerke.torch_network and
scripts/netzwerke/netzwerke_diffusion.py --pipeline torch read V1 only from here.

Run from file: scripts/netzwerke/torch_archiv.py [--pruefen]   (--pruefen: only check the archive against manifest.json)
"""
import argparse
import hashlib
import json
import os
import shutil
import stat
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from hydrosim import config as C  # noqa: E402

ARCH = Path(C.TORCH_SIM_ARCHIVE)


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def jobs():
    """(source folder, archive folder, recursive) of everything to archive."""
    out = [(Path(C.RECON_OUT), ARCH / "Ausschnitte", True), (Path(C.RECON_BATCH_OUT), ARCH / "Bilder" / "_gesamt", False)]
    batch = sorted(p for p in Path(C.RECON_BATCH_OUT).iterdir() if p.is_dir() and (p / "summary.json").exists())
    own = Path(C.GD_RECON_CACHE) / "rekonstruktion"
    own = sorted(p for p in own.iterdir() if p.is_dir() and (p / "summary.json").exists()) if own.exists() else []
    for p in batch + [q for q in own if q.name not in {b.name for b in batch}]:
        out.append((p, ARCH / "Bilder" / p.name, True))
    out.append((Path(C.D13_OUT), ARCH / "Zustaende" / C.D13_IMAGE, True))
    for p in sorted(Path(C.GD_RECON_CACHE).iterdir()):
        if p.is_dir() and p.name != "rekonstruktion" and p.name != C.D13_IMAGE:
            out.append((p, ARCH / "Zustaende" / p.name, True))
    return out


def files(src, recursive):
    it = src.rglob("*") if recursive else src.glob("*")
    return sorted(p for p in it if p.is_file())


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--pruefen", action="store_true", help="only check the archive against manifest.json")
    args = ap.parse_args()
    man_path = ARCH / "manifest.json"
    man = json.loads(man_path.read_text(encoding="utf-8")) if man_path.exists() else {"created": time.strftime("%Y-%m-%d %H:%M"),
                                                                                         "files": {}}
    if args.pruefen:
        bad = [k for k, v in man["files"].items() if not (ARCH / k).exists() or sha256(ARCH / k) != v["sha256"]]
        print(f"{len(man['files'])} files in the manifest, {len(bad)} missing or changed" + ("".join(f"\n  {b}" for b in bad)))
        return
    n_new = n_skip = 0
    changed = []
    t0 = time.time()
    for src, dst, rec in jobs():
        if not src.exists():
            print(f"  missing source {src}")
            continue
        for p in files(src, rec):
            rel = (dst / p.relative_to(src)).relative_to(ARCH).as_posix()
            target = ARCH / rel
            h = sha256(p)
            if rel in man["files"]:
                if man["files"][rel]["sha256"] != h:
                    changed.append(rel)
                n_skip += 1
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, target)
            os.chmod(target, stat.S_IREAD | stat.S_IRGRP | stat.S_IROTH)
            man["files"][rel] = {"source": str(p), "bytes": p.stat().st_size, "sha256": h}
            n_new += 1
        print(f"  {src} -> {dst.relative_to(ARCH)}", flush=True)
    man["updated"] = time.strftime("%Y-%m-%d %H:%M")
    man["images"] = list(C.NET_IMAGES)
    man["note"] = ("Torch Simulation (V1), frozen: read only, never recomputed. Ausschnitte = RECON_OUT, Bilder = RECON_BATCH_OUT, "
                   "Zustaende = V1 diffusion states (D13_OUT / GD_RECON_CACHE)")
    if man_path.exists():
        os.chmod(man_path, stat.S_IWRITE | stat.S_IREAD)
    man_path.write_text(json.dumps(man, indent=1), encoding="utf-8")
    os.chmod(man_path, stat.S_IREAD)
    print(f"{n_new} files archived, {n_skip} already there, {len(changed)} sources changed since archiving (not overwritten)"
          + "".join(f"\n  changed: {c}" for c in changed[:20]) + f" ({(time.time() - t0) / 60:.1f} min) -> {ARCH}")


if __name__ == "__main__":
    main()
