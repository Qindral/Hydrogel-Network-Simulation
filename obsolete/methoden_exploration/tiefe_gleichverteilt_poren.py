"""
Image 013: interpenetration of the fibre cylinders and pore size with HyPoPy for the log depth law z = -lam ln s and the uniform law
z = Z (1 - F(s)) (user, 2026-12-03: "die Verdeckung gleichverteilt wirkt am besten. Ist dort die Methode, dass sich Fasern nicht
schneiden dürfen, erfüllt? Wie groß ist hier bei diesem Netz die Porengröße im Vergleich zu der nicht gleichverteilten?").

Networks (cylinders r = OCC_TUBE_RADIUS_NM):
  batch  : rods of the final batch fit of 013 (joined, rigid XY translation; OCC_OUT/batch/20mg_50nm_500kx_013/rods_z.json), only
           inside the field, as the batch and the page 29 -> log and uniform law;
  alpha  : the 803 unjoined rods of the occlusion fit (OCC_OUT/alpha), as on page 29 -> log and uniform law; V1 depth on the same rods
           (OCC_OUT/batch/tiefenprofil/extra/013_V1.json, interpenetration only: its tail to 500 nm makes a slab meaningless).
Uniform law: occlusion_full.rank_depth with Z = OCC_UNIFORM_DEPTH_NM.
Interpenetration: occlusion_full.rod_contacts (closest approach of every rod pair below 2 r_f; 'cross' = both points >= 5 nm from the
rod ends, 'end' = an end touches another rod: junction or continuation). Volume overlap = 1 - union volume (voxels, pores3d.slab_field,
grid RECON_PORES_H_NM) / sum of the single cylinder volumes (pi r^2 L + 4/3 pi r^3).
Pores: occlusion_batch.pores_xyz (central 600 nm window, slab depth = 99.5 % of z, HyPoPy cross-sections as in the batch), compared
with the measured 2D HyPoPy values of 013.
Output: OCC_OUT/batch/tiefenvergleich_013/<net>/ (netz_volumen.tif, hypopy_cuts.csv), tiefenvergleich_013.json/.csv and
OUTPUT_ROOT/Methodenteil_Bilder/tiefe_gleichverteilt_poren.png/.pdf
"""
from __future__ import annotations

import csv
import importlib.util
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from hydrosim import config as C
from hydrosim import plotting as PL
from hydrosim.recon import occlusion_full as OF
from hydrosim.recon import pores3d as P3

import glocken_renderer as G

ROOT = Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location("occlusion_batch", ROOT / "scripts" / "reconstruction" / "occlusion_batch.py")
OB = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(OB)
IMAGE = "20mg_50nm_500kx_013"
OUT = OB.OUT / "tiefenvergleich_013"
COLORS = ("#293B88", "#183B99", "#D98C3D", "#A6672D")


def weights(x, y):
    d = np.hypot(np.diff(x), np.diff(y))
    return 0.5 * (np.r_[d, 0] + np.r_[0, d])


def networks(batch_dir=None):
    """batch_dir: folder of the batch fit (default OB.OUT, the 4 nm knot run; OCC_OUT/batch_knots10 etc. for the knot comparison)."""
    nets = {}
    # final batch fit
    f = Path(batch_dir or OB.OUT) / IMAGE / "rods_z.json"
    d = json.loads(f.read_text(encoding="utf-8"))
    px = float(d["meta"]["pixel_nm"])
    obs = np.load(f.parent / "observed.npy", mmap_mode="r")
    W, H = obs.shape[1] * px, obs.shape[0] * px
    parts = OB.in_field([{k: np.asarray(r[k], float) for k in ("x_nm", "y_nm", "s")} for r in d["rods"]], W, H)
    zu = OF.rank_depth([p["s"] for p in parts], [weights(p["x_nm"], p["y_nm"]) for p in parts], C.OCC_UNIFORM_DEPTH_NM)
    nets["batch_log"] = [np.column_stack([p["x_nm"], p["y_nm"], OB.z_of_s(p["s"])]) for p in parts]
    nets["batch_uniform"] = [np.column_stack([p["x_nm"], p["y_nm"], z]) for p, z in zip(parts, zu)]
    # unjoined occlusion fit (page 29) and V1 on the same rods
    rods = json.loads((Path(C.OCC_OUT) / "alpha" / "rods.json").read_text(encoding="utf-8"))
    X = [np.asarray(r["x_nm"], float) for r in rods]
    Y = [np.asarray(r["y_nm"], float) for r in rods]
    S = [np.asarray(r["s"], float) for r in rods]
    zu = OF.rank_depth(S, [weights(x, y) for x, y in zip(X, Y)], C.OCC_UNIFORM_DEPTH_NM)
    nets["alpha_log"] = [np.column_stack([x, y, OB.z_of_s(s)]) for x, y, s in zip(X, Y, S)]
    nets["alpha_uniform"] = [np.column_stack([x, y, z]) for x, y, z in zip(X, Y, zu)]
    v1 = json.loads((OB.OUT / "tiefenprofil" / "extra" / "013_V1.json").read_text(encoding="utf-8"))
    nets["alpha_V1"] = [np.asarray(q, float) for q in v1["xyz"] if len(q) >= 2]
    return nets, (W, H)


def overlap(xyz, W, H):
    h, r = C.RECON_PORES_H_NM, C.OCC_TUBE_RADIUS_NM
    zmin = min(q[:, 2].min() for q in xyz)
    zmax = max(q[:, 2].max() for q in xyz)
    sh = [q - np.array([0, 0, zmin]) for q in xyz]
    F, _ = P3.slab_field(sh, W, H, zmax - zmin + r, h, r, z_top_pad=r)
    union = float((F[1:-1, 1:-1, 1:-1] <= 0).sum()) * h ** 3
    single = sum(np.pi * r * r * np.sum(np.linalg.norm(np.diff(q, axis=0), axis=1)) + 4 / 3 * np.pi * r ** 3 for q in xyz)
    return 1.0 - union / single


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    nets, (W, H) = networks()
    r = C.OCC_TUBE_RADIUS_NM
    res, depths = {}, {}
    for name, xyz in nets.items():
        con = OF.rod_contacts(xyz, r, end_nm=5.0, step_nm=1.0)
        cr = np.array([c["depth_nm"] for c in con if c["kind"] == "cross"])
        en = np.array([c["depth_nm"] for c in con if c["kind"] == "end"])
        depths[name] = cr
        row = {"net": name, "rods": len(xyz), "cross_contacts": int(len(cr)), "cross_over_1nm": int((cr > 1).sum()),
               "cross_over_3nm": int((cr > 3).sum()), "cross_median_depth_nm": float(np.median(cr)) if len(cr) else 0.0,
               "end_contacts": int(len(en)), "end_over_3nm": int((en > 3).sum()), "volume_overlap": overlap(xyz, W, H)}
        if not name.endswith("V1"):
            od = OUT / name
            od.mkdir(exist_ok=True)
            P, _, _ = OB.pores_xyz(xyz, (W, H), od, print)
            row.update({"slab_depth_nm": P["window_nm"][2], "solid_fraction": P["solid_fraction"],
                        **{f"{k}_{ax}": P["cuts"][ax][k2] for ax in ("all", "x", "z") for k, k2 in (("lt_nm", "lt_mean_nm"), ("edm_nm", "edm_nm"),
                                                                                              ("pore_fraction", "pore_fraction"))}})
        res[name] = row
        print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in row.items()}, flush=True)
    meas = OB.measured_hypopy().get(IMAGE, {})
    out = {"image": IMAGE, "uniform_depth_nm": C.OCC_UNIFORM_DEPTH_NM, "tube_radius_nm": r,
           "measured_2d": {k: float(meas[k]) for k in ("lt_mean_lose_nm", "lt_mean_restriktiv_nm", "pore_diameter_value") if meas.get(k)},
           "nets": res}
    (OUT / "tiefenvergleich_013.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    keys = sorted({k for v in res.values() for k in v}, key=lambda k: list(res["batch_log"]).index(k) if k in res["batch_log"] else 99)
    with open(OUT / "tiefenvergleich_013.csv", "w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=keys)
        wr.writeheader()
        wr.writerows(res.values())
    # figure
    with PL.style():
        fig, axs = plt.subplots(1, 2, figsize=(PL.WIDTH["full"] * 0.75, 2.4), constrained_layout=True)
        a = axs[0]
        bins = np.linspace(0, 10, 21)
        for name, colr, lab in (("batch_log", COLORS[2], r"$z=-\lambda\ln s$"), ("batch_uniform", COLORS[3], "uniform"),
                                ("alpha_V1", COLORS[0], "V1 (unjoined rods)")):
            a.hist(depths[name], bins=bins, histtype="step", color=colr, lw=1.2, label=f"{lab}: {len(depths[name])}")
        a.set_xlabel("interpenetration depth at crossings (nm)"); a.set_ylabel("crossings"); a.legend(fontsize=5, frameon=False)
        b = axs[1]
        labs = ["LT 3D", "EDM 3D"]
        x = np.arange(2)
        for k, (name, colr, lab) in enumerate((("batch_log", COLORS[2], r"$-\lambda\ln s$"), ("batch_uniform", COLORS[3], "uniform"))):
            b.bar(x + (k - 0.5) * 0.35, [res[name]["lt_nm_all"], res[name]["edm_nm_all"]], 0.35, color=colr, label=lab)
        m2 = out["measured_2d"]
        b.plot([-0.3, 0.3], [m2.get("lt_mean_lose_nm", np.nan)] * 2, color="k", lw=1, label="measured 2D (lose / restr.)")
        b.plot([-0.3, 0.3], [m2.get("lt_mean_restriktiv_nm", np.nan)] * 2, color="k", lw=1, ls="--")
        b.plot([0.7, 1.3], [m2.get("pore_diameter_value", np.nan)] * 2, color="k", lw=1)
        b.set_xticks(x); b.set_xticklabels(labs); b.set_ylabel("pore size (nm)"); b.legend(fontsize=5, frameon=False)
        for ax, l in zip(axs, "AB"):
            PL.panel_label(ax, l, x=-0.2, y=1.06)
        fig.savefig(G.OUT_DIR / "tiefe_gleichverteilt_poren.pdf")
        print(PL.save(fig, G.OUT_DIR / "tiefe_gleichverteilt_poren.png"))


if __name__ == "__main__":
    main()
