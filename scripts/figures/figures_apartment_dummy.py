"""
Figures of the apartment dummy (consumer of scripts/networks/apartment_dummy.py, reads OUTPUT_ROOT/apartment_dummy;
panel F also reads OUTPUT_ROOT/cube_particles/<SIM_CUBE_NAME> of cube_particles.py when it exists):
  apartment_dummy.pdf  A floor plan at z = 1 m (cut through the doors); B clear room areas; C pore-size distributions
                       (3D maximum inscribed sphere, SNOW pores, HyPoPy LT of the floor plan) with door width and particle sizes;
                       D D(t)/D0 = MSD / (6 D0 t); E long-time D/D0 vs particle diameter, step check;
                       F D/D0 vs particle diameter / throat diameter: apartment and hydrogel cube
  floor_plan.png       the floor plan alone
"""

# Workflow: Figures and tables consuming computed caches.
# Run from file: scripts/figures/figures_apartment_dummy.py (no command-line arguments).
# Model parameters and result/cache locations remain in hydrosim.config.
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from hydrosim import config as C  # noqa: E402
from hydrosim import plotting as P  # noqa: E402
from hydrosim.plotting import plt  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
OUT = C.OUTPUT_ROOT / "apartment_dummy"
CUBE = C.OUTPUT_ROOT / "cube_particles" / C.SIM_CUBE_NAME


def load(name):
    return json.loads((OUT / name).read_text(encoding="utf-8"))


def floor(ax, img):
    ax.imshow(img.T, cmap="gray", origin="lower", interpolation="nearest")
    ax.set_axis_off()
    P.scalebar(ax, 100 / C.APT_GRID_CM, "1 m", color="#d00000")


def main():
    summ, pores = load("summary.json"), load("pores.json")
    cuts = np.load(OUT / "cuts.npz")
    bd = {(r["diameter_cm"], r["step_cm"]): load(f"bd_d{r['diameter_cm']:g}_step{r['step_cm']:g}.json") for r in summ["diffusion"]}
    main_d = [d for d in C.APT_PARTICLES_CM]
    cols = dict(zip(main_d, plt.cm.viridis(np.linspace(0.05, 0.85, len(main_d)))))
    door, throat = C.APT_DOOR_CM[0], pores["throat_cm"]
    with P.style():
        fig, axs = plt.subplots(3, 2, figsize=(P.WIDTH["full"], 1.15 * P.WIDTH["full"]))
        floor(axs[0, 0], cuts["z100"])
        axs[0, 0].set_title(f"{pores['rooms']} rooms, {pores['doors']} doors, cut z = 1 m", fontsize=8)
        ax = axs[0, 1]
        a = np.array(pores["room_area_m2"])
        ax.hist(a, bins=np.arange(2, 18.1, 1), color=P.SINGLE[0], edgecolor=P.SINGLE[1], lw=0.6)
        ax.axvspan(*C.APT_ROOM_AREA_M2, color=P.REFERENCE[0], alpha=0.1, lw=0, label="allowed 3–17 m²")
        ax.set_xlabel("Clear room area (m²)"); ax.set_ylabel("Rooms"); ax.legend(fontsize=6)
        ax = axs[1, 0]
        c, e = np.array(pores["lt_hist"][0], float), np.array(pores["lt_hist"][1], float)
        ax.step(0.5 * (e[1:] + e[:-1]), c / c.sum() / np.diff(e), where="mid", color=P.SINGLE[1], lw=1.1, label="3D max. inscribed sphere")
        pd_ = np.array(pores["pore_network"]["pore_d_cm"])
        ax.hist(pd_, bins=np.arange(0, pd_.max() + 16, 16), density=True, color=P.CAT_B[0], alpha=0.5, label="SNOW pores")
        ax.axvline(door, color="0.3", lw=0.8, ls=":", label=f"door {door:g} cm")
        for d in main_d:
            ax.axvline(d, color=cols[d], lw=0.8, ls=P.DASH_THEORY)
        hp = summ["pores"]["hypopy"]["floor_plan"]["lt_mean_cm"][0]
        ax.axvline(hp, color=P.CAT_A[1], lw=1, label=f"HyPoPy LT floor plan {hp:.0f} cm")
        ax.set_xlabel("Pore diameter (cm)"); ax.set_ylabel("Volume density (1/cm)"); ax.set_xlim(0, None); ax.legend(fontsize=6)
        ax = axs[1, 1]
        for d in main_d:
            r = bd[(d, C.APT_STEP_CM)]
            ax.plot(r["t_s"], r["D_t_ratio"], color=cols[d], lw=1.1, label=f"{d:g} cm")
        ax.set_xscale("log"); P.add_log_minor_ticks(ax, "x")
        ax.set_xlabel("Time (s, free D0)"); ax.set_ylabel(r"$D(t)$ / $D_0$"); ax.set_ylim(0, 1.05); ax.legend(fontsize=6)
        ax = axs[2, 0]
        for (d, s), r in bd.items():
            mk = {C.APT_STEP_CM: "o", C.APT_STEP_CHECK_CM[0]: "s", C.APT_STEP_CHECK_CM[1]: "^"}[s]
            ax.errorbar(d, r["ratio"], yerr=r["ratio_se"], fmt=mk, color=cols[d], mfc=cols[d] if s == C.APT_STEP_CM else "white", ms=4, capsize=2)
        for s, mk in zip((C.APT_STEP_CM,) + tuple(C.APT_STEP_CHECK_CM), "os^"):
            ax.plot([], [], mk, color="0.3", mfc="0.3" if s == C.APT_STEP_CM else "white", ms=4, label=f"step {s:g} cm")
        ax.axvline(door, color="0.3", lw=0.8, ls=":")
        ax.set_xlabel("Particle diameter (cm)"); ax.set_ylabel(r"long-time $D_\mathrm{eff}$ / $D_0$"); ax.set_ylim(-0.02, None)
        ax.legend(fontsize=6)
        ax = axs[2, 1]
        x = [d / throat for d in main_d]
        ax.plot(x, [bd[(d, C.APT_STEP_CM)]["ratio"] for d in main_d], "o-", color=P.CAT_B[1], mfc=P.CAT_B[0], ms=4, lw=1,
                label=f"apartment (throat {throat:.0f} cm)")
        if (CUBE / "summary.json").exists():
            cs = json.loads((CUBE / "summary.json").read_text(encoding="utf-8"))
            th = cs["cube"]["throat_1nm_nm"]
            pts = sorted((p["diameter_nm"] / th, p.get("long_time", 0.0)) for p in cs["particles"])
            ax.plot(*zip(*pts), "s-", color=P.CAT_A[1], mfc=P.CAT_A[0], ms=4, lw=1, label=f"hydrogel cube (throat {th:.0f} nm)")
        ax.axvline(1, color="0.3", lw=0.8, ls=":")
        ax.set_xlabel("Particle diameter / throat diameter"); ax.set_ylabel(r"long-time $D_\mathrm{eff}$ / $D_0$")
        ax.set_ylim(-0.02, 1.02); ax.legend(fontsize=6)
        for ax, l in zip(axs.ravel(), "ABCDEF"):
            P.panel_label(ax, l, x=-0.18, y=1.1)
        fig.subplots_adjust(hspace=0.5, wspace=0.32)
        P.save(fig, OUT / "apartment_dummy.pdf")
    with P.style():
        fig, ax = plt.subplots(figsize=(P.WIDTH["half"], P.WIDTH["half"]))
        floor(ax, cuts["z100"])
        P.save(fig, OUT / "floor_plan.png")
    print("done", OUT)


if __name__ == "__main__":
    main()
