"""
Reconstruction figure 5 (user, 2026-12-13): "Könntest du nochmal eine 3D Analyse zur Porengröße durchführen - wie groß ist die
Durchschnittliche Porengröße bei Lambda =1 und L = 1.2? wie groß ist die Cavity und wie groß sind die Poren individuell. evtl wäre der
Hypopy Algorythmus gut um in 3D die Porengröße als Häufigkeitsverteilung darzustellen."

Structures: the states of C.NET_IMAGES (pipeline C.RECON_PIPELINE, label C.GD_DIFF_SIM_LABEL) at C.GD_PORE3D_LAMBDAS, built by
scripts/netzwerke/netzwerke_diffusion.py (periodic mirror box, fibril diameter D13_FIBRIL_D_NM). Distance field F (distance to the
nearest fibril surface) rebuilt with hydrosim.field.full_field on the FIELD_H_NM grid and taken every GD_PORE_GRID_NM, as the pore
network of abb_rek2_porenkennwerte_3d.py.
  mean pore size   HyPoPy EDM pore size in 3D (hydrosim.pores3d.edm_pore_diameter, factor C.HYPOPY_3D_EDM_FACTOR) over the whole pore
                   space; for reference the HyPoPy d_EDM of the 2D cuts of the same state (state.json hypopy.edm_nm, as in
                   tab_rek_diffusion_lambda)
  cavity           local thickness, volume weighted (state.json geometry.cavity_lt_mean_nm, histogram lt3d_hist, 2 nm grid)
  single pores     HyPoPy EDT watershed in 3D (hydrosim.pores3d.edt_watershed_pores: knee footprint, largest inscribed sphere per pore,
                   number weighted = frequency distribution); for reference the SNOW pore bodies (geometry.pore_network, cache shared
                   with abb_rek2_porenkennwerte_3d.py)
The mirror box holds 8 mirror copies of one octant; distributions are unchanged by the copies. Pooling: every network the same weight.
Output GD_OUT/02_Rekonstruktion_3D: abb_rek5_poren_3d_lambda.pdf (2 panels), tab_rek_poren_3d_lambda.csv (mean +- SD over the
networks), abb_rek5_poren_3d_einzelporen.csv (every pore), abb_rek5_poren_3d_netze.csv (per network), cache _cache/pores3d_*.npz,
sidecar .json.

Run from file: scripts/grafiken_data/abb_rek5_poren_3d_lambda.py (after scripts/netzwerke/netzwerke_diffusion.py)
"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import _common as K  # noqa: E402
import abb_rek2_porenkennwerte_3d as R2  # noqa: E402
from hydrosim import pores3d  # noqa: E402
from hydrosim.recon import netzwerke as NW  # noqa: E402

C, PL, plt = K.C, K.PL, K.plt
IMAGES = R2.IMAGES
LAMS = C.GD_PORE3D_LAMBDAS
LABEL = C.GD_DIFF_SIM_LABEL
LAM_COLOR = {1.0: K.NATIVE, 1.2: ("#E2583A", "#B23E26")}   # as abb_rek3_diffusion_lambda.py


def analyse(image, lam):
    """HyPoPy 3D quantities of one state (cached); SNOW pore bodies through the cache of abb_rek2_porenkennwerte_3d.py."""
    st, net = R2.native(image, lam)
    cache = K.folder("recon") / "_cache" / f"pores3d_{NW.state_pipeline(image)}_{image}_lam{lam:g}_h{C.GD_PORE_GRID_NM:g}.npz"
    snow_cache = K.folder("recon") / "_cache" / f"pore_network_{NW.state_pipeline(image)}_{image}_lam{lam:g}_h{C.GD_PORE_GRID_NM:g}.npz"
    if not cache.exists() or not snow_cache.exists():
        from hydrosim import field, geometry
        t0 = time.time()
        F = field.full_field(net, C.FIELD_H_NM).astype(np.float32)
        k = int(round(C.GD_PORE_GRID_NM / C.FIELD_H_NM))
        F2 = np.ascontiguousarray(F[::k, ::k, ::k])
        del F
        if not cache.exists():
            edm = pores3d.edm_pore_diameter(F2, C.HYPOPY_3D_EDM_FACTOR)
            ws = pores3d.edt_watershed_pores(F2, C.GD_PORE_GRID_NM)
            cache.parent.mkdir(parents=True, exist_ok=True)
            np.savez_compressed(cache, pore_d=ws["pore_d"], pore_vol_d=ws["pore_vol_d"], footprint=ws["footprint"],
                                counts=np.asarray(ws["counts"]), edm=np.asarray(edm), porosity=np.mean(F2 > 0))
        if not snow_cache.exists():
            res = geometry.pore_network(F2, C.GD_PORE_GRID_NM)
            np.savez_compressed(snow_cache, pore_d=res["pore_d"], throat_d=res["throat_d"], coordination=np.array(res["coordination"]),
                                n_pores=np.array(res["n_pores"]), n_throats=np.array(res["n_throats"]))
        print(f"    {image} lambda {lam:g}: computed in {(time.time() - t0) / 60:.1f} min", flush=True)
    z = dict(np.load(cache))
    pn = R2.pore_net(image, net, lam)
    return {"st": st, "box": net.box, "ws": z, "snow": pn}


def collect():
    data = {}
    for lam in LAMS:
        for image in IMAGES:
            d = data[(image, lam)] = analyse(image, lam)
            print(f"  {R2.short(image)} lambda {lam:g}: box {' x '.join(f'{v:.0f}' for v in d['box'])} nm, phi {d['st']['phi']:.4f}, "
                  f"d_EDM,3D {float(d['ws']['edm'][0]):.1f} nm, LT {d['st']['geometry']['cavity_lt_mean_nm']:.1f} nm, "
                  f"{len(d['ws']['pore_d'])} pores (footprint {int(d['ws']['footprint'])} vox), mean {np.mean(d['ws']['pore_d']):.1f} nm",
                  flush=True)
    return data


def per_network(data):
    rows = []
    for (image, lam), d in data.items():
        st, pd_ = d["st"], d["ws"]["pore_d"]
        rows.append({"image": image, "lambda": lam, "phi": st["phi"], "pore_fraction_grid": float(d["ws"]["porosity"]),
                     "edm_3d_nm": float(d["ws"]["edm"][0]), "edm_3d_sd_nm": float(d["ws"]["edm"][1]),
                     "edm_2d_cuts_nm": float(st["hypopy"]["edm_nm"][0]),
                     "cavity_lt_mean_nm": st["geometry"]["cavity_lt_mean_nm"], "cavity_lt_median_nm": st["geometry"]["cavity_lt_median_nm"],
                     "pores_n": len(pd_), "footprint_vox": int(d["ws"]["footprint"]),
                     "pore_d_mean_nm": float(np.mean(pd_)), "pore_d_median_nm": float(np.median(pd_)), "pore_d_sd_nm": float(np.std(pd_)),
                     "pore_d_p10_nm": float(np.percentile(pd_, 10)), "pore_d_p90_nm": float(np.percentile(pd_, 90)),
                     "pore_vol_d_mean_nm": float(np.mean(d["ws"]["pore_vol_d"])),
                     "snow_pore_d_mean_nm": float(np.mean(d["snow"]["pore_d"])), "snow_pore_d_median_nm": float(np.median(d["snow"]["pore_d"])),
                     "percolation_throat_nm": st["throat_nm"]})
    return pd.DataFrame(rows)


def table(net):
    cols = {"phi": "protein_fraction", "edm_3d_nm": "hypopy_edm_3d_nm", "edm_2d_cuts_nm": "hypopy_edm_2d_cuts_nm",
            "cavity_lt_mean_nm": "cavity_lt_mean_nm", "pore_d_mean_nm": "single_pores_mean_nm", "pore_d_median_nm": "single_pores_median_nm",
            "pore_d_sd_nm": "single_pores_sd_within_nm", "snow_pore_d_mean_nm": "snow_pore_bodies_mean_nm",
            "percolation_throat_nm": "percolation_throat_nm"}
    rows = []
    for lam, g in net.groupby("lambda"):
        r = {"lambda": lam, "networks": len(g), "pores_total": int(g["pores_n"].sum())}
        for c, name in cols.items():
            r[name], r[name + "_sd"] = g[c].mean(), g[c].std(ddof=1)
        rows.append(r)
    return pd.DataFrame(rows)


def density(v, edges):
    h, _ = np.histogram(v, bins=edges)
    return h / (h.sum() * np.diff(edges))


def fig(data, net, path):
    from matplotlib.lines import Line2D
    with PL.style():
        fig_, axs = plt.subplots(1, 2, figsize=(PL.WIDTH["full"], 2.5))
        e = np.arange(0, 160 + 5, 5.0)
        el = np.arange(0, 200 + 8, 8.0)        # 8 nm: multiples of the stored 4 nm bins (finer bins alternate with the 2 nm grid)
        for lam in LAMS:
            col = LAM_COLOR[lam]
            g = net[net["lambda"] == lam]
            pool = np.mean([density(data[(i, lam)]["ws"]["pore_d"], e) for i in IMAGES], axis=0)
            ax = axs[0]
            ax.stairs(pool, e, fill=True, color=col[0], alpha=0.45, edgecolor=col[1], lw=0.8, label=f"λ = {lam:g}")
            m = g["pore_d_mean_nm"].mean()
            ax.axvline(m, color=col[1], lw=1.1, ls=PL.DASH_THEORY)
            ax = axs[1]
            pl = np.mean([R2.lt_density(data[(i, lam)]["st"], el) for i in IMAGES], axis=0)
            ax.stairs(pl, el, fill=True, color=col[0], alpha=0.45, edgecolor=col[1], lw=0.8, label=f"λ = {lam:g}")
            ax.axvline(g["cavity_lt_mean_nm"].mean(), color=col[1], lw=1.1, ls=PL.DASH_THEORY)
        axs[0].set_xlabel("Single pore diameter, HyPoPy 3D (nm)")
        axs[0].set_ylabel("Frequency (nm$^{-1}$)")
        axs[0].set_xlim(0, 160)
        axs[1].set_xlabel("Cavity diameter, local thickness (nm)")
        axs[1].set_ylabel("Volume fraction (nm$^{-1}$)")
        axs[1].set_xlim(0, 200)
        for ax, lab in zip(axs, "AB"):
            ax.set_ylim(0, 1.3 * ax.get_ylim()[1])
            hs, ls = ax.get_legend_handles_labels()
            hs.append(Line2D([], [], color="0.3", lw=1.1, ls=PL.DASH_THEORY))
            ls.append("Mean")
            ax.legend(hs, ls, loc="upper right", handlelength=1.4, fontsize=6.5)
            PL.panel_label(ax, lab, x=-0.2, y=1.08)
        K.save_plot(fig_, path)


def main():
    out = K.folder("recon")
    print(f"3D pore size of the {LABEL} ({C.RECON_PIPELINE_NAMES[C.RECON_PIPELINE]}), lambda {', '.join(f'{v:g}' for v in LAMS)}, "
          f"HyPoPy 3D factor {C.HYPOPY_3D_EDM_FACTOR:g}, grid {C.GD_PORE_GRID_NM:g} nm")
    data = collect()
    net = per_network(data)
    tb = table(net)
    pores = pd.DataFrame([{"image": i, "lambda": lam, "pore_d_nm": a, "pore_vol_d_nm": b}
                          for (i, lam), d in data.items() for a, b in zip(d["ws"]["pore_d"], d["ws"]["pore_vol_d"])])
    K.write_data(net, out / "abb_rek5_poren_3d_netze", "")
    K.write_data(pores, out / "abb_rek5_poren_3d_einzelporen", "")
    K.write_data(tb, out / "tab_rek_poren_3d_lambda", "")
    fig(data, net, out / "abb_rek5_poren_3d_lambda")
    print(tb.T.to_string(float_format=lambda v: f"{v:.2f}"))
    K.sidecar(out / "abb_rek5_poren_3d_lambda", {
        "pipeline": C.RECON_PIPELINE, "label": LABEL, "lambdas": list(LAMS), "factor_3d": C.HYPOPY_3D_EDM_FACTOR,
        "grid_nm": C.GD_PORE_GRID_NM, "networks": IMAGES, "table": tb.to_dict(orient="records")})


if __name__ == "__main__":
    main()
