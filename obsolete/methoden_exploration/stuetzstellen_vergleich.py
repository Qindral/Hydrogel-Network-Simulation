"""
Knot spacing of the occlusion fit against V1 on the segmented crops of image 013 (user, 2026-12-03: "es scheint so, als ob die Menge
der Stützstellen entscheidend zur Ungenauigkeit beiträgt ... Kann man das mit der jetzigen Methode vergleichen?" and "Wenn man bei der
Gleichverteilung den Versatz korrigiert, würde es dann besser treffen? Oder ist die Reihenfolge anders?").

Runs: OCC_OUT/batch (knots every OCC_KNOT_SPACING_NM = 4 nm), OCC_OUT/batch_knots10 and batch_knots20 (scripts/reconstruction/
occlusion_batch.py --only 20mg_50nm_500kx_013 --knot-nm 10 / 20; everything else identical). V1 has 2-4 natural-spline knots per
hand-segmented rod (page 01, RECON_OUT/crop_*.json).
Per run: whole-image chi2/px (summary.json), crop chi2 against V1 and the z comparison of vergleich_ausschnitte_v1.main (offset,
slope, RMS after removing offset only and after the best linear map z_now -> z_v1, Spearman / Kendall of the rod means, share of
discordant rod pairs), crossings that interpenetrate (occlusion_full.rod_contacts, 'cross' kind, depth > 3 nm) for both depth laws,
and the 3D pores of the batch (summary.json).
Output: OUTPUT_ROOT/Methodenteil_Bilder/stuetzstellen_vergleich.json/.png/.pdf
"""
from __future__ import annotations

import json
import sys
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

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
T, OB = V.T, V.OB
RUNS = ((C.OCC_KNOT_SPACING_NM, Path(C.OCC_OUT) / "batch"), (10.0, Path(C.OCC_OUT) / "batch_knots10"),
        (20.0, Path(C.OCC_OUT) / "batch_knots20"))
COLORS = ("#293B88", "#183B99", "#D98C3D", "#A6672D")


def main():
    rows = []
    for knot, d in RUNS:
        sf = d / T.IMAGE / "summary.json"
        if not sf.exists():
            print(f"missing {sf}")
            continue
        S = json.loads(sf.read_text(encoding="utf-8"))
        summ, nets = V.main(d, write=False, verbose=False)
        row = {"knot_nm": knot, "n_rods": S["n_rods"], "n_knots": S["n_knots"], "chi2_per_pix": S["chi2_per_pix"],
               "lt3d_all": S["lt3d_all"], "edm3d_all": S["edm3d_all"], "slab_depth_nm": S["slab_depth_nm"],
               "chi2_crops": summ["chi2"], "chi2_near_crops": summ["chi2_near"], "found_80pct": summ["rods_found_80pct"],
               "dxy_med_nm": summ["dxy_median_of_rod_medians_nm"], "z": summ["z"]}
        for law in ("log", "uniform"):
            con = OF.rod_contacts(nets[f"batch_{law}"], C.OCC_TUBE_RADIUS_NM, end_nm=5.0, step_nm=1.0)
            cr = np.array([c["depth_nm"] for c in con if c["kind"] == "cross"])
            row[f"cross_{law}"] = int(len(cr))
            row[f"cross_over3_{law}"] = int((cr > 3).sum())
        rows.append(row)
        print(json.dumps({k: v for k, v in row.items() if k != "z"}, indent=None))
        for law in ("uniform", "log"):
            z = row["z"][law]
            print(f"   {law}: offset {z['offset_median_nm']:+.1f}, slope {z['slope']:.2f}, rms offset {z['rms_after_offset_nm']:.1f}, "
                  f"rms linear pts {z['rms_after_linear_points_nm']:.1f}, rods {z['rms_after_linear_rods_nm']:.1f}, "
                  f"rho rods {z['spearman_rods']:.2f}, tau {z['kendall_rods']:.2f}, discordant {100 * z['discordant_pairs_rods']:.0f} %",
                  flush=True)
    (G.OUT_DIR / "stuetzstellen_vergleich.json").write_text(json.dumps(rows, indent=1), encoding="utf-8")
    k = [r["knot_nm"] for r in rows]
    with PL.style():
        fig, axs = plt.subplots(1, 3, figsize=(PL.WIDTH["full"], 2.4), constrained_layout=True)
        a = axs[0]
        for cid, ls in zip(sorted(rows[0]["chi2_crops"]), ("-", "--", ":", "-.")):
            a.plot(k, [r["chi2_crops"][cid]["now"] for r in rows], ls=ls, marker="o", ms=3, color=COLORS[2], label=f"crop {cid} now")
            a.axhline(rows[0]["chi2_crops"][cid]["V1"], ls=ls, color=COLORS[0], lw=0.8)
        a.plot(k, [r["chi2_per_pix"] for r in rows], marker="s", ms=3, color="k", label="whole image now")
        a.plot([], [], color=COLORS[0], lw=0.8, label="V1 (lines)")
        a.set_xlabel("knot spacing (nm)"); a.set_ylabel(r"$\chi^2$ / px"); a.set_ylim(0, 13); a.legend(fontsize=5, frameon=False, ncol=2, loc="upper left")
        b = axs[1]
        for law, col in (("uniform", COLORS[3]), ("log", COLORS[2])):
            b.plot(k, [r["z"][law]["rms_after_offset_nm"] for r in rows], marker="o", ms=3, color=col, ls="--", label=f"{law}: offset removed")
            b.plot(k, [r["z"][law]["rms_after_linear_points_nm"] for r in rows], marker="o", ms=3, color=col, label=f"{law}: offset + scale")
        b.set_xlabel("knot spacing (nm)"); b.set_ylabel("RMS z vs V1 (nm)"); b.set_ylim(bottom=0); b.legend(fontsize=5, frameon=False)
        c = axs[2]
        c.plot(k, [r["cross_over3_uniform"] for r in rows], marker="o", ms=3, color=COLORS[3], label="uniform")
        c.plot(k, [r["cross_over3_log"] for r in rows], marker="o", ms=3, color=COLORS[2], label=r"$-\lambda\ln s$")
        c.set_xlabel("knot spacing (nm)"); c.set_ylabel("crossings > 3 nm deep"); c.set_ylim(bottom=0)
        c.legend(fontsize=5, frameon=False)
        for ax, l in zip(axs, "ABC"):
            PL.panel_label(ax, l, x=-0.22, y=1.06)
        fig.savefig(G.OUT_DIR / "stuetzstellen_vergleich.pdf")
        print(PL.save(fig, G.OUT_DIR / "stuetzstellen_vergleich.png"))


if __name__ == "__main__":
    main()
