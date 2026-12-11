"""
Reads the data behind the figure profile_glocken.png (cross-section profiles of isolated rod sections, SEM image
20mg_50nm_500kx_013, user request 2026-11-25; figure made by the scratchpad script profile_sections.py of 2026-11-25).

Data (read-only), folder ROD_OUT / "profile_sections_10x18":
  sections.csv   one row per section (400), in the order of the random selection:
                   strict      True = strictly isolated (14), False = fill-up section (386)
                   rod_id      id of the centre line in the C1_cylinder line set
                   s0_nm       centre of the section along the rod (arc length, nm)
                   x_px, y_px  centre of the section in the unbinned image (px, 0.5396 nm/px)
                   peak        maximum of the profile within |d| <= 1 nm (counts)
                   edge        mean edge level (7.5 <= |d| <= 9 nm, both sides, counts)
                   contrast    peak - edge (counts)
                   sd_profile  detector-noise sd of one averaged profile point (counts)
                   A, mu_nm, sigma_nm, offset   Gaussian fit c + A exp(-(d - mu)^2 / 2 sigma^2) of the profile
                   I_<d>nm     the profile: image averaged over 10 nm along the rod, at d = -9 ... 9 nm across (0.25 nm steps)
  summary.json   counts per selection criterion, thresholds, medians

Figure: panel A all profiles coloured by their maximum (cividis, 2-98 % range), panel B the strictly isolated ones.

Run:  .venv\\Scripts\\python.exe examples\\Methodenteil_Bilder\\profile_glocken_daten.py [--plot]
      --plot redraws the figure as profile_glocken_neu.png next to the data (the original file is not overwritten).
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from hydrosim import config as C

DATA_DIR = Path(C.ROD_OUT) / "profile_sections_10x18"
WID_NM = 18.0                                   # section width of the figure (decided by user, 2026-11-25)


def load(data_dir: Path = DATA_DIR) -> dict:
    """Returns d (nm, 73), profiles (400 x 73, counts), the per-section table (DataFrame) and summary.json."""
    df = pd.read_csv(data_dir / "sections.csv")
    df["strict"] = df["strict"].astype(str).str.lower().eq("true")
    icol = [c for c in df.columns if c.startswith("I_")]
    d = np.array([float(c[2:-2]) for c in icol])
    profiles = df[icol].to_numpy(float)
    table = df.drop(columns=icol)
    summary = json.loads((data_dir / "summary.json").read_text(encoding="utf-8"))
    return {"d_nm": d, "profiles": profiles, "table": table, "summary": summary}


def plot(data: dict, path: Path):
    """Redraws profile_glocken.png (same layout as the original script)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from hydrosim import plotting as PL

    d, prof, tab = data["d_nm"], data["profiles"], data["table"]
    pk = tab["peak"].to_numpy(float)
    strict = tab["strict"].to_numpy(bool)
    order = np.argsort(pk)
    cmap = plt.get_cmap("cividis")
    norm = matplotlib.colors.Normalize(np.percentile(pk, 2), np.percentile(pk, 98))
    with PL.style():
        fig, axs = plt.subplots(1, 2, figsize=(PL.WIDTH["full"], 2.7), sharey=True, constrained_layout=True)
        for i in order:
            axs[0].plot(d, prof[i], color=cmap(norm(pk[i])), lw=0.3, alpha=0.7)
        for i in order:
            axs[1].plot(d, prof[i], color="0.85", lw=0.3)
        for i in order[strict[order]]:
            axs[1].plot(d, prof[i], color=PL.CAT_B[0], lw=0.8)
        axs[0].set_title(f"alle {len(prof)} Abschnitte", fontsize=8)
        axs[1].set_title(f"davon streng isoliert: {int(strict.sum())}", fontsize=8)
        for ax, lab in zip(axs, "AB"):
            ax.set_xlim(-WID_NM / 2, WID_NM / 2)
            ax.set_xlabel("Abstand quer zur Rod-Achse (nm)")
            PL.panel_label(ax, lab, x=-0.16, y=1.1)
        axs[0].set_ylabel("Intensität (counts)")
        cb = fig.colorbar(matplotlib.cm.ScalarMappable(norm=norm, cmap=cmap), ax=axs[0], pad=0.02)
        cb.set_label("Maximum (counts)")
        PL.save(fig, path)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    ap.add_argument("--plot", action="store_true", help="redraw the figure as profile_glocken_neu.png next to the data")
    args = ap.parse_args()
    data = load()
    tab = data["table"]
    print(f"{DATA_DIR}")
    print(f"{len(data['profiles'])} Profile, {int(tab['strict'].sum())} streng isoliert, "
          f"{len(data['d_nm'])} Punkte von {data['d_nm'][0]:.2f} bis {data['d_nm'][-1]:.2f} nm")
    print(f"sigma (Gauß-Fit) Median {tab['sigma_nm'].median():.2f} nm, "
          f"Maximum Median {tab['peak'].median():.0f} counts, Kontrast Median {tab['contrast'].median():.0f} counts")
    if args.plot:
        out = DATA_DIR / "profile_glocken_neu.png"
        plot(data, out)
        print("Abbildung:", out)
    return data


if __name__ == "__main__":
    main()
