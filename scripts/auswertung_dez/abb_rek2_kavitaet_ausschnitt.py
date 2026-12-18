"""
Dissertation figure 4.25 (file abb_rek2_porenkennwerte_3d.pdf of scripts/grafiken_data/abb_rek2_porenkennwerte_3d.py): cavity size in
3D. Change requested by the user (2026-12-17, list number 4.25): "Nur A: Cavity Distribution des Ausschnitts aus 4.24 mit Mittelwert".

Data: the native state (lambda 1) of D13_IMAGE (pipeline C.RECON_PIPELINE) whose network.pkl is the crop of figure 4.24
(abb_rek1_netzwerk_einzeln.py: the 300 x 300 nm simulation window x slab depth, mirrored to a periodic box). Cavity = 3D local thickness
(largest sphere inside the pore space that contains the point; geometry.local_thickness_3d = HyPoPy's algorithm in 3D, 2 nm grid),
volume weighted: the histogram lt3d_hist stored in state.json (4 nm bins) and the mean geometry.cavity_lt_mean_nm, both computed on the
mirror box; the 8 mirror copies of the window do not change the distribution. Panel A of the original without the pore bodies and
without the other networks. Probability density = voxel count / (all voxels x bin width), 8 nm bins (BIN_NM). Figure rules of 2026-12-17 (_dez.py): half
width, no text but the legend.

Output AUSWERTUNG_DEZ/Rekonstruktion_3D (file names of the original figure for LaTeX, user 2026-12-17): abb_rek2_porenkennwerte_3d.pdf,
abb_rek2_porenkennwerte_3d_daten.csv, abb_rek2_porenkennwerte_3d_caption.txt.

Run from file: scripts/auswertung_dez/abb_rek2_kavitaet_ausschnitt.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import _dez as Z  # noqa: E402
from hydrosim.recon import netzwerke as NW  # noqa: E402

C, PL, plt = Z.C, Z.PL, Z.plt
BIN_NM = 8.0    # as abb_rek5_poren_3d_lambda.py: 4 nm bins alternate with the 2 nm grid of the local thickness


def main():
    print("Figure 4.25: cavity distribution of the crop of 4.24")
    d = NW.state_dir(C.D13_IMAGE, 1.0)
    st = json.loads((d / "state.json").read_text(encoding="utf-8"))
    if st["params"]["image"] != C.D13_IMAGE or st["params"]["lambda"] != 1.0:
        raise ValueError(f"{d}: state of {st['params']['image']}, lambda {st['params']['lambda']}")
    h4, e4 = (np.asarray(v, float) for v in st["lt3d_hist"])
    e = np.arange(0, e4[-1] + BIN_NM, BIN_NM)                  # stored 4 nm bins merged into BIN_NM bins
    h = np.histogram(0.5 * (e4[1:] + e4[:-1]), bins=e, weights=h4)[0]
    dens = h / (h.sum() * np.diff(e))
    g = st["geometry"]
    mean, med, p90 = g["cavity_lt_mean_nm"], g["cavity_lt_median_nm"], g["cavity_lt_p90_nm"]
    mid = 0.5 * (e[1:] + e[:-1])
    check = float(np.sum(mid * h) / h.sum())          # mean of the binned histogram (bin centres), for the caption
    out = Z.folder("Rekonstruktion_3D")
    with Z.style():
        fig, ax = plt.subplots(figsize=Z.figsize("half"), layout="constrained")
        ax.stairs(dens, e, fill=True, color=PL.SINGLE[0], alpha=0.6, lw=0)
        ax.stairs(dens, e, color=PL.SINGLE[1], lw=Z.DATA_LW)
        ax.axvline(mean, ymax=0.8, color="black", lw=Z.REF_LW, ls=PL.DASH_THEORY, label=f"Mean ({mean:.0f} nm)")   # ends below the legend
        ax.set_xlim(0, e[-1])
        ax.set_ylim(0, 1.45 * dens.max())
        ax.set_xlabel("Cavity diameter $d$ (nm)")
        ax.set_ylabel("Density $p$ (nm$^{-1}$)")
        ax.legend(loc="upper left")
        Z.save_plot(fig, out / "abb_rek2_porenkennwerte_3d")
    Z.write_data(pd.DataFrame({"bin_low_nm": e[:-1], "bin_high_nm": e[1:], "voxels": h, "probability_density_per_nm": dens}),
                 out / "abb_rek2_porenkennwerte_3d_daten")
    Z.write_caption(out / "abb_rek2_porenkennwerte_3d", "Cavity size distribution of the 3D network crop", [
        f"Crop of figure 4.24: {C.D13_IMAGE}, 3D simulation ({C.RECON_PIPELINE_NAMES[C.RECON_PIPELINE]}), lambda 1, window "
        f"{st['params']['window_nm']:g} x {st['params']['window_nm']:g} nm x slab depth, fibril diameter {C.D13_FIBRIL_D_NM:g} nm.",
        f"Cavity diameter = 3D local thickness (largest inscribed sphere containing the point), volume weighted, 2 nm grid, {BIN_NM:g} nm "
        "bins; p = probability density of the pore volume.",
        f"Mean {mean:.1f} nm (dashed), median {med:.1f} nm, 90th percentile {p90:.1f} nm; largest sphere "
        f"{g['largest_sphere_diameter_nm']:.0f} nm; fibril volume fraction {st['phi']:.4f} (mean of the binned histogram {check:.1f} nm).",
    ])
    print(f"  mean {mean:.1f} nm, median {med:.1f} nm")


if __name__ == "__main__":
    main()
