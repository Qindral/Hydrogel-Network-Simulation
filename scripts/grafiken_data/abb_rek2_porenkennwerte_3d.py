"""
Reconstruction figure 2 (user, 2026-12-07): "Verteilungen von Kavität, Hals und Maschenweite in der unveränderten Struktur. Zeigt:
Porenkennwerte des getrockneten Netzwerks in 3D."
Mesh size left out (user, 2026-12-08: "die Mesh Size mit L_V^-1/2 wird nicht benötigt. überall herausnehmen"); the mesh size of the
3D networks is the Amsden xi of the simulated diffusion (tab_3d_kennwerte.py, abb_laengenskalen_streckung.py).

Structures (user, 2026-12-08: "013 und alle anderen Rekonstruktionen"): the native state (lambda = 1, unchanged CPD structure) of every
reconstructed network, i.e. the periodic mirror box of scripts/diffusion/sem013_expanded_diffusion.py (fibril diameter D13_FIBRIL_D_NM).
New version (user, 2026-12-10, docs/task_netzwerke_torch_gauss.md: scripts run only on the new reconstructions, Gauss Simulation the
standard): the networks of C.NET_IMAGES (20 mg/mL, < 2 nm/px) of the pipeline C.RECON_PIPELINE, states built by
scripts/netzwerke/netzwerke_diffusion.py (hydrosim.recon.netzwerke.state_dir: NET_STATE_OUT/<pipeline>/<image>/lam1.000000/; run it
first). The distance field F (distance to the nearest fibril surface) is rebuilt with hydrosim.field.full_field on the FIELD_H_NM grid,
as there.
  cavity      A: local thickness (largest sphere that contains the point, volume weighted; stored histogram lt3d_hist of the state,
                 2 nm grid) and the pore bodies of the pore network (SNOW principle, geometry.pore_network on the GD_PORE_GRID_NM grid:
                 diameter of the largest sphere of each pore, number weighted)
  neck        B: throats of the same pore network (largest sphere passing from one pore into the next, number weighted) and the
                 percolation throat of the box (largest sphere that crosses the box, throat_nm of the state, mean over x, y, z)
The mirror box holds 8 mirror copies of one octant; distributions are unchanged by the copies, pores touching the grid border are left
out (geometry.pore_network exclude_border).
Pooling: every reconstruction has the same weight (mean of the normalised densities); thin lines = single reconstructions, D13_IMAGE
drawn darker. Key values: per reconstruction, mean +- SD and range over the reconstructions (abb_rek2_kennwerte).
Output GD_OUT/02_Rekonstruktion_3D: abb_rek2_porenkennwerte_3d.pdf (full width, 2 panels), data tables abb_rek2_kavitaet,
abb_rek2_poren, abb_rek2_hals (long format, column image), abb_rek2_kennwerte (.csv), cache of the pore networks in _cache/,
sidecar .json.

Run from file: scripts/grafiken_data/abb_rek2_porenkennwerte_3d.py (after scripts/netzwerke/netzwerke_diffusion.py)
"""
import json
import pickle
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import _common as K  # noqa: E402
from hydrosim.recon import netzwerke as NW  # noqa: E402

C, PL, plt = K.C, K.PL, K.plt
IMAGES = [C.D13_IMAGE] + [i for i in C.NET_IMAGES if i != C.D13_IMAGE]


def short(image):
    return image.replace("20mg_", "")


def state_dir(image, lam=1.0):
    """State folder (hydrosim.recon.netzwerke.state_dir: pipeline C.RECON_PIPELINE for C.NET_IMAGES, V1 archive for other images)."""
    return NW.state_dir(image, lam)


def native(image, lam=1.0):
    """State (state.json) and periodic box of an image at lambda (default: native), as built by scripts/netzwerke/netzwerke_diffusion.py."""
    d = state_dir(image, lam)
    st = json.loads((d / "state.json").read_text(encoding="utf-8"))
    if st["params"]["image"] != image or st["params"]["lambda"] != round(float(lam), 6):
        raise ValueError(f"{d}: state of {st['params']['image']}, lambda {st['params']['lambda']}")
    net, copy = pickle.load(open(d / "network.pkl", "rb"))
    return st, net


def pore_net(image, net, lam=1.0):
    """SNOW pore network of the box and its HyPoPy EDM pore size in 3D ("d_edm": HYPOPY_3D_EDM_FACTOR x mean distance to the fibril
    surface over the pore voxels of the periodic box, hydrosim.pores3d.edm_pore_diameter; user 2026-12-22: "Alle Cavity werte sollen
    mit Hypopy berechnet werden (d_EDM)"), cached. The cache name holds a fingerprint of the state (state.json), so a state rebuilt with
    another depth law is not read from an old cache (before 2026-12-22 the name held only image and lambda)."""
    import hashlib
    from hydrosim import field, geometry, pores3d
    tag = hashlib.md5((state_dir(image, lam) / "state.json").read_bytes()).hexdigest()[:10]
    cache = (K.folder("recon") / "_cache" /
             f"pore_network_{NW.state_pipeline(image)}_{image}_lam{lam:g}_h{C.GD_PORE_GRID_NM:g}_{tag}.npz")
    if cache.exists():
        z = np.load(cache)
        out = {k: z[k] for k in z.files}
        if "d_edm" in out:
            return out
    F = field.full_field(net, C.FIELD_H_NM).astype(np.float32)
    d_edm, d_edm_sd = pores3d.edm_pore_diameter(F, C.HYPOPY_3D_EDM_FACTOR)
    k = int(round(C.GD_PORE_GRID_NM / C.FIELD_H_NM))
    F2 = np.ascontiguousarray(F[::k, ::k, ::k])
    res = geometry.pore_network(F2, C.GD_PORE_GRID_NM)
    out = {"pore_d": res["pore_d"], "throat_d": res["throat_d"], "coordination": np.array(res["coordination"]),
           "n_pores": np.array(res["n_pores"]), "n_throats": np.array(res["n_throats"]),
           "d_edm": np.array(d_edm), "d_edm_sd": np.array(d_edm_sd)}
    cache.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(cache, **out)
    return out


def density(v, edges, w=None):
    h, _ = np.histogram(v, bins=edges, weights=w)
    return h / (h.sum() * np.diff(edges))


def lt_density(st, edges):
    """Stored local-thickness histogram (4 nm bins) of a state on common edges (bins are integer multiples)."""
    h, e = map(np.asarray, st["lt3d_hist"])
    out = np.zeros(len(edges) - 1)
    idx = np.searchsorted(edges, 0.5 * (e[1:] + e[:-1])) - 1
    ok = (idx >= 0) & (idx < len(out))
    np.add.at(out, idx[ok], h[ok])
    return out / (out.sum() * np.diff(edges))


def collect():
    data = {}
    for image in IMAGES:
        st, net = native(image)
        pn = pore_net(image, net)
        data[image] = {"st": st, "box": net.box, "pn": pn}
        print(f"  {image}: box {' x '.join(f'{v:.0f}' for v in net.box)} nm, phi {st['phi']:.4f}, LT mean "
              f"{st['geometry']['cavity_lt_mean_nm']:.1f} nm, pores {int(pn['n_pores'])}, throats {int(pn['n_throats'])}, "
              f"percolation {st['throat_nm']:.1f} nm")
    return data


def key_values(d):
    st, pn = d["st"], d["pn"]
    return {
        "Cavity, local thickness mean (volume weighted)": st["geometry"]["cavity_lt_mean_nm"],
        "Cavity, local thickness median": st["geometry"]["cavity_lt_median_nm"],
        "Cavity, pore bodies median (number weighted)": float(np.median(pn["pore_d"])),
        "Cavity, pore bodies mean": float(np.mean(pn["pore_d"])),
        "Neck, throats median": float(np.median(pn["throat_d"])),
        "Neck, throats mean": float(np.mean(pn["throat_d"])),
        "Neck, percolation throat (mean x, y, z)": st["throat_nm"],
        "Pores": int(pn["n_pores"]), "Throats": int(pn["n_throats"]), "Coordination": float(pn["coordination"]),
        "Fibril volume fraction": st["phi"], "Box height (nm)": float(d["box"][2]),
    }


def panel(ax, data, get, edges, fill, label, mean_key, kv, mean_label, ymax_line):
    dens = []
    for image in IMAGES:
        y = get(data[image], edges)
        dens.append(y)
        main = image == C.D13_IMAGE
        ax.stairs(y, edges, color="0.35" if main else "0.7", lw=0.8 if main else 0.5, zorder=3 if main else 2)
    pool = np.mean(dens, axis=0)
    ax.stairs(pool, edges, fill=True, color=fill[0], alpha=0.55, edgecolor=fill[1], lw=0.6, label=label, zorder=1)
    m, sd = kv.loc[mean_key, "mean"], kv.loc[mean_key, "sd"]
    ax.axvline(m, ymax=ymax_line, color="k", lw=1.2, ls=PL.DASH_THEORY, label=f"{mean_label} {m:.0f} ± {sd:.0f} nm")
    return pool


def main():
    print(f"Reconstruction figure 2: cavity and neck of the native structures ({C.RECON_PIPELINE_NAMES[C.RECON_PIPELINE]})")
    data = collect()
    kv = pd.DataFrame({short(i): key_values(data[i]) for i in IMAGES})
    num = kv.apply(pd.to_numeric, errors="coerce")
    kv["mean"], kv["sd"], kv["min"], kv["max"] = num.mean(axis=1), num.std(axis=1, ddof=1), num.min(axis=1), num.max(axis=1)
    n = len(IMAGES)
    f = K.folder("recon")
    from matplotlib.lines import Line2D
    with PL.style():
        W = PL.WIDTH["full"]
        fig, axs = plt.subplots(1, 2, figsize=(W, 2.5))
        ax = axs[0]
        e = np.arange(0, 140 + 4, 4.0)
        panel(ax, data, lambda d, ed: lt_density(d["st"], ed), e, PL.SINGLE, "Local thickness",
              "Cavity, local thickness mean (volume weighted)", kv, "Mean LT", 0.62)
        pb = np.mean([density(data[i]["pn"]["pore_d"], e) for i in IMAGES], axis=0)
        ax.stairs(pb, e, color=K.DRIED[1], lw=1.2, label="Pore bodies", zorder=4)
        ax.set_xlabel("Cavity diameter (nm)")
        ax.set_ylabel("Probability density (nm$^{-1}$)")
        ax.set_xlim(0, 130)
        ax.set_ylim(0, 1.45 * ax.get_ylim()[1])
        PL.panel_label(ax, "A", x=-0.3, y=1.08)
        ax = axs[1]
        et = np.arange(0, 100 + 4, 4.0)
        panel(ax, data, lambda d, ed: density(d["pn"]["throat_d"], ed), et, K.DRIED, "Throats", "Neck, percolation throat (mean x, y, z)", kv,
              "Percolation", 0.62)
        ax.set_xlabel("Neck diameter (nm)")
        ax.set_xlim(0, 100)
        ax.set_ylim(0, 1.4 * ax.get_ylim()[1])
        PL.panel_label(ax, "B", x=-0.15, y=1.08)
        for ax in axs:
            hs, ls = ax.get_legend_handles_labels()
            hs += [Line2D([], [], color="0.35", lw=0.8), Line2D([], [], color="0.7", lw=0.5)]
            ls += [short(C.D13_IMAGE), f"other {n - 1} networks"]
            ax.legend(hs, ls, loc="upper right", handlelength=1.2, fontsize=6.5)
        K.save_plot(fig, f / "abb_rek2_porenkennwerte_3d")

    src = (f"native boxes of {n} reconstructions, {C.RECON_PIPELINE_NAMES[C.RECON_PIPELINE]} ({', '.join(short(i) for i in IMAGES)})")
    rows = []
    for i in IMAGES:
        h, ed = map(np.asarray, data[i]["st"]["lt3d_hist"])
        rows += [{"image": i, "bin_low_nm": a, "bin_high_nm": b, "local_thickness_voxels": c} for a, b, c in zip(ed[:-1], ed[1:], h)]
    K.write_data(pd.DataFrame(rows), f / "abb_rek2_kavitaet",
                 "Reconstruction figure 2: cavity (local thickness, volume weighted) of the native structures",
                 [f"Stored histograms lt3d_hist of the states (2 nm grid), {src}; pore bodies in abb_rek2_poren."])
    K.write_data(pd.concat([pd.DataFrame({"image": i, "pore_body_d_nm": np.sort(data[i]["pn"]["pore_d"])}) for i in IMAGES]),
                 f / "abb_rek2_poren", "Reconstruction figure 2: pore bodies of the pore networks (SNOW, geometry.pore_network)",
                 [f"Grid {C.GD_PORE_GRID_NM:g} nm, pores touching the grid border excluded; {src}."])
    K.write_data(pd.concat([pd.DataFrame({"image": i, "throat_d_nm": np.sort(data[i]["pn"]["throat_d"])}) for i in IMAGES]),
                 f / "abb_rek2_hals", "Reconstruction figure 2: necks (throats of the pore networks)",
                 ["Percolation throats (mean of x, y, z) in abb_rek2_kennwerte; " + src + "."])
    out = kv.reset_index().rename(columns={"index": "quantity"})
    K.write_data(out, f / "abb_rek2_kennwerte", "Reconstruction figure 2: pore measures of the native structures (lambda = 1)",
                 [f"Values in nm unless named otherwise; {src}; fibril diameter {C.D13_FIBRIL_D_NM:g} nm; mean, SD (n = {n}), min, max over "
                  "the reconstructions."])
    K.sidecar(f / "abb_rek2_porenkennwerte_3d", {"images": IMAGES, "pipeline": C.RECON_PIPELINE, "key_values": out.to_dict(orient="records")})
    print(out[["quantity", "mean", "sd", "min", "max"]].round(2).to_string(index=False))


if __name__ == "__main__":
    main()
