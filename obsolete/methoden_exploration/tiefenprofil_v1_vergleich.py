"""
Depth distribution of the fibres of image 013: occlusion renderer with z = -lam ln s, V1 (cylinder renderer, depth fitted directly)
and a depth law that spreads the fibres evenly over z (user, 2026-12-02: "ist s(z) dann exponentiell? ... besser wäre ein Gesetz, das
die Fasern etwas gleicher verteilt ... im Moment ist die Tiefenverteilung sehr asymmetrisch ... mal im Vergleich, wie sieht das bei
V1 aus?").

Same rods for all three: the occlusion fit with transparency from 2/3 (OCC_OUT / alpha / rods.json, 803 rods, whole image).
  log law:   z = a - lam ln s (OCC_Z_MAP), i.e. s(z) = exp(-(z - a)/lam), exponential;
  V1:        depth of V1 along each rod at the same fraction of the length (vergleich_v1_okklusion.v1_depth / z_at, gauge 0 = top);
  uniform:   z = Z (1 - F(s)), F = length-weighted distribution function of s; every depth 0..Z holds the same fibre length.
             Z = OCC_UNIFORM_DEPTH_NM (PROPOSED). Its s(z) = F^-1(1 - z/Z) is compared with the stretched exponential
             s = exp(-(z/L)^p) (p = 1: exponential, p > 1: flat at the top), fitted by least squares in s.
phi(z): cylinders r = OCC_TUBE_RADIUS_NM on the grid RECON_PORES_H_NM over the whole image (pores3d.slab_field), as
scripts/reconstruction/occlusion_depth_profile.py. The three networks are also written for that page
(OCC_OUT / batch / tiefenprofil / extra / *.json).
Output: OUTPUT_ROOT / "Methodenteil_Bilder" / tiefenprofil_v1_vergleich.png/.pdf/.json
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import curve_fit

from hydrosim import config as C
from hydrosim import plotting as PL
from hydrosim.recon import pores3d as P3
from hydrosim.recon import rod_protocol as RP

import glocken_renderer as G
import vergleich_v1_okklusion as V

OCC_DIR = Path(C.OCC_OUT) / "alpha"
EXTRA = Path(C.OCC_OUT) / "batch" / "tiefenprofil" / "extra"
COLORS = ("#293B88", "#183B99", "#D98C3D", "#A6672D")


def phi_of(xyz, W, H):
    h, r = C.RECON_PORES_H_NM, C.OCC_TUBE_RADIUS_NM
    zmax = float(max(q[:, 2].max() for q in xyz))
    zmin = float(min(q[:, 2].min() for q in xyz))
    xyz = [q - np.array([0, 0, zmin]) for q in xyz]                   # top fibre axis at z = 0
    F, zc = P3.slab_field(xyz, W, H, zmax - zmin + r, h, r, z_top_pad=r)
    phi = (F[1:-1, 1:-1, :] <= 0).mean(axis=(0, 1))[1:-1]
    zc = zc[1:-1]
    cum = np.cumsum(phi) / phi.sum()
    q = {k: float(np.interp(k, cum, zc)) for k in (0.5, 0.9, 0.99)}
    return xyz, zc, phi, {"z50_nm": q[0.5], "z90_nm": q[0.9], "z99_nm": q[0.99], "z50_over_z99": q[0.5] / q[0.99],
                          "share_top15_nm": float(phi[zc <= 15].sum() / phi.sum()), "phi_max": float(phi.max()),
                          "z_phi_max_nm": float(zc[np.argmax(phi)]), "phi_mean_0_z99": float(phi[zc <= q[0.99]].mean()),
                          "z_max_nm": float(zc[phi > 0].max())}


def main():
    S = json.loads((OCC_DIR / "summary.json").read_text(encoding="utf-8"))
    px = S["pixel_nm"]
    obs = np.load(OCC_DIR / "observed.npy", mmap_mode="r")
    W, H = obs.shape[1] * px, obs.shape[0] * px
    rods = json.loads((OCC_DIR / "rods.json").read_text(encoding="utf-8"))
    st = RP.load_state(V.V1_DIR / "state.pkl")
    v1 = V.v1_depth(st, px)
    assert [r["rod_id"] for r in rods] == [int(i) for i in st["ids"]], "different rod order"
    X, Y, S_, Z1, T = [], [], [], [], []
    for k, r in enumerate(rods):
        x, y, s = (np.asarray(r[q], float) for q in ("x_nm", "y_nm", "s"))
        a = np.r_[0, np.cumsum(np.hypot(np.diff(x), np.diff(y)))]
        X.append(x); Y.append(y); S_.append(s); Z1.append(V.z_at(v1[k], a / max(a[-1], 1e-9)))
        T.append(np.r_[np.diff(a), 0] * 0.5 + np.r_[0, np.diff(a)] * 0.5)     # length per point (weights)
    s_all, w_all = np.concatenate(S_), np.concatenate(T)
    # uniform law: z = Z (1 - F(s)), F length-weighted
    o = np.argsort(s_all)
    F = np.cumsum(w_all[o]) / w_all.sum()
    s_sorted = s_all[o]
    Zu = C.OCC_UNIFORM_DEPTH_NM
    z_uni = lambda s: Zu * (1.0 - np.interp(s, s_sorted, F))
    z_log = lambda s: C.OCC_Z_MAP["a_nm"] - C.OCC_Z_MAP["lam_nm"] * np.log(np.clip(s, 0.02, 1.0))
    nets = {"log": [np.column_stack([x, y, z_log(s)]) for x, y, s in zip(X, Y, S_)],
            "V1": [np.column_stack([x, y, z]) for x, y, z in zip(X, Y, Z1)],
            "uniform": [np.column_stack([x, y, z_uni(s)]) for x, y, s in zip(X, Y, S_)]}
    res = {}
    for k, xyz in nets.items():
        xyz, zc, phi, stt = phi_of(xyz, W, H)
        res[k] = {"zc": zc, "phi": phi, "st": stt, "xyz": xyz}
        print(k, {a: round(b, 3) for a, b in stt.items()}, flush=True)
    # s(z) of the uniform law and the stretched exponential fit
    zg = np.linspace(0, Zu, 201)
    s_u = np.interp(1.0 - zg / Zu, F, s_sorted)
    sexp = lambda z, L, p: np.exp(-(np.maximum(z, 0) / L) ** p)
    ok = s_u > 0.02
    (L_fit, p_fit), _ = curve_fit(sexp, zg[ok], s_u[ok], p0=(30.0, 1.5))
    rms_fit = float(np.sqrt(np.mean((sexp(zg[ok], L_fit, p_fit) - s_u[ok]) ** 2)))
    # V1: s against V1 depth (binned median)
    zv, sv = np.concatenate([q[:, 2] for q in res["V1"]["xyz"]]), s_all
    bins = np.arange(0, np.percentile(zv, 99) + 2, 2.0)
    idx = np.digitize(zv, bins)
    vb = [(0.5 * (bins[i - 1] + bins[i]), *np.percentile(sv[idx == i], [25, 50, 75])) for i in range(1, len(bins)) if (idx == i).sum() >= 30]
    vb = np.array(vb)
    out = {"image": "20mg_50nm_500kx_013", "rods": len(rods), "uniform_depth_nm": Zu,
           "stretched_exp_fit_to_uniform": {"L_nm": float(L_fit), "p": float(p_fit), "rms_s": rms_fit},
           "s_quantiles_length_weighted_10_25_50_75_90": [float(np.interp(q, F, s_sorted)) for q in (0.1, 0.25, 0.5, 0.75, 0.9)],
           **{k: v["st"] for k, v in res.items()}}
    (G.OUT_DIR / "tiefenprofil_v1_vergleich.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))
    # networks for the HTML page
    EXTRA.mkdir(parents=True, exist_ok=True)
    labels = {"log": "013 Verdeckung, z = −λ ln s (alle 803 Stäbchen)", "V1": "013 V1 (Zylinder-Renderer, Tiefe gefittet)",
              "uniform": f"013 Verdeckung, gleichverteilt (Rang, Z = {Zu:.0f} nm)"}
    for k, v in res.items():
        (EXTRA / f"013_{k}.json").write_text(json.dumps({"name": labels[k], "pixel_nm": px, "W": W, "H": H,
                                                         "chi2_per_pix": None, "xyz": [np.round(q, 2).tolist() for q in v["xyz"]]}),
                                             encoding="utf-8")
    # figure
    col = {"log": COLORS[2], "V1": COLORS[0], "uniform": COLORS[3]}
    lab = {"log": r"occlusion, $z=-\lambda\ln s$", "V1": "V1 (depth fitted)", "uniform": "occlusion, uniform law"}
    with PL.style():
        fig, axs = plt.subplots(1, 3, figsize=(PL.WIDTH["full"], 2.6), constrained_layout=True)
        a = axs[0]
        for k in ("log", "V1", "uniform"):
            a.plot(res[k]["phi"], res[k]["zc"], color=col[k], label=lab[k])
        deep = float(res["V1"]["phi"][res["V1"]["zc"] > 80].sum() / res["V1"]["phi"].sum())
        a.text(0.97, 0.03, f"V1: {100 * deep:.0f} % of the volume\ndeeper than 80 nm (to {res['V1']['st']['z_max_nm']:.0f} nm)",
               transform=a.transAxes, ha="right", va="bottom", fontsize=5, color=col["V1"])
        a.set_ylim(80, -5); a.set_xlabel(r"fibre volume fraction $\phi$"); a.set_ylabel("depth z (nm)"); a.set_xlim(left=0)
        a.legend(fontsize=5, frameon=False, loc="center right")
        b = axs[1]
        zz = np.linspace(0, 70, 300)
        b.plot(zz, np.exp(-(zz - C.OCC_Z_MAP["a_nm"]) / C.OCC_Z_MAP["lam_nm"]), color=col["log"], label=rf"$e^{{-z/\lambda}}$, $\lambda$ = {C.OCC_Z_MAP['lam_nm']:.1f} nm")
        b.errorbar(vb[:, 0], vb[:, 2], yerr=[vb[:, 2] - vb[:, 1], vb[:, 3] - vb[:, 2]], fmt="o", ms=2, lw=0.6, color=col["V1"],
                   label="V1: median s at depth")
        b.plot(zg, s_u, color=col["uniform"], label="uniform law")
        b.plot(zg, sexp(zg, L_fit, p_fit), ls="--", color="0.3", label=rf"$e^{{-(z/L)^p}}$, L = {L_fit:.0f} nm, p = {p_fit:.2f}")
        b.set_xlabel("depth z (nm)"); b.set_ylabel("brightness s"); b.set_ylim(0, 1.05); b.set_xlim(0, 70)
        b.legend(fontsize=5, frameon=False)
        c = axs[2]
        c.hist(s_all, bins=np.linspace(0, 1, 41), weights=w_all / w_all.sum(), color=COLORS[1])
        c.set_xlabel("brightness s"); c.set_ylabel("length fraction")
        for ax, l in zip(axs, "ABC"):
            PL.panel_label(ax, l, x=-0.22, y=1.06)
        fig.savefig(G.OUT_DIR / "tiefenprofil_v1_vergleich.pdf")
        p = PL.save(fig, G.OUT_DIR / "tiefenprofil_v1_vergleich.png")
    print(p)


if __name__ == "__main__":
    main()
