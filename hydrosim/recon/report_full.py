"""
Outputs for the whole image (scripts/1_reconstruction/sem_rod_full_image.py): figures, rods.json / rods.csv,
comparison with iteration 1, report.md. Figures follow the style guide via hydrosim/plotting.py.
"""
from __future__ import annotations

import json

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import LineCollection
from scipy.spatial import cKDTree

from .. import config as C
from .. import plotting as PL
from . import data
from . import model as M

ZMAX = 36.0


def _gray(ax, image, extent=None):
    lo, hi = np.percentile(image, [0.5, 99.5])
    ax.imshow(image, cmap="gray", vmin=lo, vmax=hi, interpolation="nearest", extent=extent)
    ax.set_xticks([])
    ax.set_yticks([])


def fig_centrelines(out, image, cl):
    rng = np.random.default_rng(1)
    with PL.style():
        fig, ax = plt.subplots(figsize=(PL.WIDTH["full"], PL.WIDTH["full"] * 2 / 3))
        _gray(ax, image)
        for v in cl["lines"]:
            ax.plot(v[:, 0], v[:, 1], "-", lw=0.5, color=plt.cm.tab20(rng.integers(20)))
        for name, xy in cl["manual"]:
            ax.plot(xy[:, 0], xy[:, 1], "--", lw=0.5, color="white")
        PL.scalebar(ax, 100 / C.RECON_PIXEL_NM, "100 nm")
        fig.subplots_adjust(0, 0, 1, 1)
        PL.save(fig, out / "centrelines.png")


def rod_profiles(si, knots, cov, draws, D):
    """z along every rod with sd (block Hessian) and the spread over renderer draws. Below the
    visible depth D the rod has no signal and (k ~ 0) the image does not depend on z any more, so
    z is limited to D (exact for the image); a rod with mean z >= D - 0.5 nm is flagged as
    'beyond': depth not determined (no signal, it only covers the background)."""
    out = []
    for k, r in enumerate(si.rods):
        m = r.n_knots
        kn = knots[k, :m]
        z = np.minimum(r.basis_line @ kn, D)
        cb = cov[k][:m, :m]
        zsd = np.sqrt(np.clip(np.einsum("ij,jk,ik->i", r.basis_line, cb, r.basis_line), 0, None))
        avg = r.basis_line.mean(0)
        mean_sd = float(np.sqrt(max(avg @ cb @ avg, 0)))
        dm = np.array([np.minimum(r.basis_line @ d[k, :m], D).mean() for d in draws]) if draws else np.array([z.mean()])
        out.append({"rod": r, "knots": kn, "z": z, "z_sd": zsd, "mean": float(z.mean()), "mean_sd": mean_sd,
                    "beyond": bool(z.mean() >= D - 0.5),
                    "mean_sd_renderer": float(dm.std(ddof=1)) if len(dm) > 1 else 0.0,
                    "mean_sd_total": float(np.sqrt(mean_sd ** 2 + (dm.std(ddof=1) ** 2 if len(dm) > 1 else 0)))})
    return out


def _z_at(r, knots, s_rel_nm):
    s = r.knots_s_nm[0] + s_rel_nm
    return data.spline_basis(r.knots_s_nm, s) @ knots[:r.n_knots]


def compare_iteration1(si, knots, cl):
    """Mean z of the automatic rods along each manually segmented rod vs the z of iteration 1
    (crops 1-3: final training fit, crop 4: stage 4b), both in the frame of iteration 1."""
    pts, owner, sidx = [], [], []
    for k, r in enumerate(si.rods):
        pts.append(r.line_px)
        owner.append(np.full(len(r.line_px), k))
        sidx.append(np.arange(len(r.line_px)) * C.RECON_RESAMPLE_PX * C.RECON_PIXEL_NM)
    tree = cKDTree(np.vstack(pts))
    owner, sidx = np.concatenate(owner), np.concatenate(sidx)
    rows = []
    for c in (1, 2, 3, 4):
        js = json.loads((C.RECON_OUT / f"crop_{c if c < 4 else '4b'}.json").read_text(encoding="utf-8"))
        x0, y0 = C.RECON_CROP_ORIGIN[c]
        for rj in js["rods"]:
            xy = dict(data.read_polylines(data.crop_files()[c]))[rj["roi_index"]]
            line = data.resample(xy, C.RECON_RESAMPLE_PX)
            s_rel = np.arange(len(line)) * C.RECON_RESAMPLE_PX * C.RECON_PIXEL_NM
            ks = np.asarray(rj["knots_s_nm"])
            z1 = data.spline_basis(ks, np.clip(s_rel, ks[0], ks[-1])) @ np.asarray(rj["knots_z_nm"])
            d, i = tree.query(line + [x0, y0])
            ok = d <= 3.0
            if ok.sum() < 10:
                rows.append({"rod": rj["name"], "length_nm": rj["length_nm"], "covered": float(ok.mean()),
                             "z_iter1": float(z1.mean()), "z_full": np.nan})
                continue
            zf = np.array([_z_at(si.rods[owner[j]], knots[owner[j]], np.array([sidx[j]]))[0] for j in i[ok]])
            rows.append({"rod": rj["name"], "length_nm": rj["length_nm"], "covered": float(ok.mean()),
                         "z_iter1": float(z1[ok].mean()), "z_full": float(zf.mean()),
                         "n_auto_rods": int(len(set(owner[i[ok]])))})
    return rows


def fig_images(out, image, sim, si):
    noise_sd = np.sqrt(si.noise.var(sim))
    res = (image - sim) / noise_sd
    lo, hi = np.percentile(image, [0.5, 99.5])
    plt.imsave(out / "simulated_fullres.png", sim, cmap="gray", vmin=lo, vmax=hi)
    plt.imsave(out / "residual_fullres.png", res, cmap="RdBu_r", vmin=-4, vmax=4)
    with PL.style():
        fig, axs = plt.subplots(3, 1, figsize=(PL.WIDTH["narrow"], PL.WIDTH["narrow"] * 2.1))
        for ax, im, t, kw in [(axs[0], image, "measured", dict(cmap="gray", vmin=lo, vmax=hi)),
                              (axs[1], sim, "simulated (renderer of iteration 1, z fitted)", dict(cmap="gray", vmin=lo, vmax=hi)),
                              (axs[2], res, "residual / noise sd", dict(cmap="RdBu_r", vmin=-4, vmax=4))]:
            h = ax.imshow(im, interpolation="nearest", **kw)
            ax.set_title(t, fontsize=8)
            ax.set_xticks([])
            ax.set_yticks([])
        cb = fig.colorbar(h, ax=axs[2], fraction=0.03, pad=0.01)
        cb.ax.tick_params(labelsize=6)
        PL.scalebar(axs[0], 100 / C.RECON_PIXEL_NM, "100 nm")
        PL.save(fig, out / "measured_simulated_residual.png")
    return res


def image_frame(prof, D, q=0.01):
    """Depth below the top fibril layer of this image. Top = length-weighted q-quantile of z (robust
    against single over-bright rods); the brightness law A0 (1 - z/D) re-expressed with its zero at
    that top and the visible depth D counted from there: z_img = (z - z_top) D / (D - z_top).
    Exact for the fitted image, because brightness and width only fix z up to offset and scale
    (k ~ 0)."""
    vis = [e for e in prof if not e["beyond"]]
    z = np.concatenate([e["z"] for e in vis])
    w = np.concatenate([np.full(len(e["z"]), e["rod"].length_nm / len(e["z"])) for e in vis])
    o = np.argsort(z)
    z_top = float(np.interp(q, np.cumsum(w[o]) / w.sum(), z[o]))
    return z_top, D / (D - z_top)


def fig_depth_map(out, image, prof, D):
    with PL.style():
        fig, ax = plt.subplots(figsize=(PL.WIDTH["full"], PL.WIDTH["full"] * 2 / 3 + 0.3))
        _gray(ax, image)
        segs, vals = [], []
        for e in prof:
            r = e["rod"]
            idx = np.linspace(0, len(r.line_px) - 1, len(e["z"])).astype(int)
            p = r.line_px[idx]
            segs += [p[i:i + 2] for i in range(len(p) - 1)]
            vals += list(0.5 * (e["z_img"][1:] + e["z_img"][:-1]))
        lc = LineCollection(segs, cmap="viridis_r", linewidths=1.2)
        lc.set_array(np.asarray(vals))
        lc.set_clim(0, ZMAX)
        ax.add_collection(lc)
        cb = fig.colorbar(lc, ax=ax, fraction=0.025, pad=0.01)
        cb.set_label(f"depth below the top fibril layer (nm, D = {D:g} nm)", fontsize=7)
        cb.ax.tick_params(labelsize=6)
        PL.scalebar(ax, 100 / C.RECON_PIXEL_NM, "100 nm")
        fig.subplots_adjust(0.005, 0.005, 0.93, 0.995)
        PL.save(fig, out / "depth_map.png")


def fig_depth_distribution(out, prof, D):
    prof = [e for e in prof if not e["beyond"]]
    z_all = np.concatenate([e["z_img"] for e in prof])
    w_all = np.concatenate([np.full(len(e["z"]), e["rod"].length_nm / len(e["z"])) for e in prof])
    sd = np.array([e["mean_sd_total"] * e["scale_img"] for e in prof])
    with PL.style():
        fig, axs = plt.subplots(1, 2, figsize=(PL.WIDTH["full"], PL.WIDTH["full"] / PL.RATIO / 1.6))
        bins = np.arange(np.floor(z_all.min()) - 1, np.ceil(z_all.max()) + 2, 1.0)
        axs[0].hist(z_all, bins=bins, weights=w_all / 1000, color=PL.SINGLE[0])
        axs[0].axvline(D, color="grey", ls=PL.DASH_THEORY, lw=0.8)
        axs[0].set_xlabel(f"depth below the top fibril layer (nm, D = {D:g} nm)")
        axs[0].set_ylabel("fibril length (µm per nm of depth)")
        axs[1].hist(sd, bins=np.linspace(0, np.percentile(sd, 99), 30), color=PL.CAT_B[0])
        axs[1].set_xlabel("sd of the mean depth of a rod (nm, image frame)")
        axs[1].set_ylabel("rods")
        fig.tight_layout()
        PL.save(fig, out / "depth_distribution.pdf")


def fig_compare(out, rows):
    r = [x for x in rows if np.isfinite(x["z_full"])]
    with PL.style():
        fig, ax = plt.subplots(figsize=(PL.WIDTH["half"], PL.WIDTH["half"]))
        for c, col in zip("1234", ["#e6194b", "#3cb44b", "#4363d8", "#f58231"]):
            sel = [x for x in r if x["rod"].startswith(c + "-")]
            ax.plot([x["z_iter1"] for x in sel], [x["z_full"] for x in sel], "o", ms=3, color=col, label=f"crop {c}")
        lim = [min(min(x["z_iter1"] for x in r), min(x["z_full"] for x in r)) - 2,
               max(max(x["z_iter1"] for x in r), max(x["z_full"] for x in r)) + 2]
        ax.plot(lim, lim, color="grey", lw=0.6, ls=PL.DASH_THEORY)
        ax.set_xlim(lim)
        ax.set_ylim(lim)
        ax.set_xlabel("z iteration 1 (nm)")
        ax.set_ylabel("z whole image (nm)")
        ax.legend(fontsize=6, frameon=False)
        fig.tight_layout()
        PL.save(fig, out / "compare_iteration1.pdf")


def write_all(out, image, si, fit, sim, comp, cl, unc, law, g_nat, log, tiled=None):
    from . import report_full_text as T
    knots = fit.knots.cpu().numpy()
    sim = sim.cpu().numpy() if hasattr(sim, "cpu") else sim
    prof = rod_profiles(si, knots, unc["cov"], unc["draws"], M.scale(law))
    D = M.scale(law)
    z_top, fac = image_frame(prof, D)
    for e in prof:
        e["z_img"] = (e["z"] - z_top) * fac
        e["mean_img"] = (e["mean"] - z_top) * fac
        e["scale_img"] = fac
    res = fig_images(out, image, sim, si)
    fig_depth_map(out, image, prof, D)
    fig_depth_distribution(out, prof, D)
    rows = compare_iteration1(si, knots, cl)
    fig_compare(out, rows)
    top = z_top
    rods_json = []
    for e in prof:
        r = e["rod"]
        rods_json.append({"id": int(r.roi_index), "length_nm": round(r.length_nm, 2), "n_knots": int(r.n_knots),
                          "beyond_visible_depth": e["beyond"],
                          "polyline_px": np.round(r.vertices_px, 2).tolist(),
                          "knots_s_nm": np.round(r.knots_s_nm - r.knots_s_nm[0], 2).tolist(),
                          "knots_z_nm": np.round(e["knots"], 3).tolist(),
                          "mean_z_nm": round(e["mean"], 3), "mean_depth_below_top_layer_nm": round(e["mean_img"], 3),
                          "knots_depth_below_top_layer_nm": np.round((e["knots"] - z_top) * fac, 3).tolist(),
                          "mean_z_sd_nm": round(e["mean_sd"], 3), "mean_z_sd_renderer_nm": round(e["mean_sd_renderer"], 3),
                          "mean_z_sd_total_nm": round(e["mean_sd_total"], 3),
                          "top_z_nm": round(float(e["z"].min()), 3), "bottom_z_nm": round(float(e["z"].max()), 3)})
    meta = {"image": str(C.RECON_ORIGINAL), "pixel_nm": C.RECON_PIXEL_NM, "law": law, "renderer": g_nat,
            "scale_D_nm": D, "z_nm": "frame of iteration 1 (z = 0: highest rod of crops 1-3, D = 33 nm below it)",
            "depth_below_top_layer_nm": f"(z - z_top) * {fac:.4f}, z_top = {z_top:.2f} nm = 1 % length quantile of z; "
                                        "visible depth D = 33 nm counted from the top layer",
            "score": {k: v for k, v in comp.items() if k != "chi2_bins"},
            "reduced_chi2": unc["s2"]}
    (out / "rods.json").write_text(json.dumps({"meta": meta, "rods": rods_json}), encoding="utf-8")
    with open(out / "rods.csv", "w", encoding="utf-8") as fh:
        fh.write("id;length_nm;n_knots;mean_z_nm;mean_depth_below_top_layer_nm;sd_nm;sd_renderer_nm;sd_total_nm;top_z_nm;bottom_z_nm\n")
        for d in rods_json:
            fh.write(f"{d['id']};{d['length_nm']};{d['n_knots']};{d['mean_z_nm']};{d['mean_depth_below_top_layer_nm']};"
                     f"{d['mean_z_sd_nm']};{d['mean_z_sd_renderer_nm']};{d['mean_z_sd_total_nm']};{d['top_z_nm']};{d['bottom_z_nm']}\n")
    (out / "compare_iteration1.json").write_text(json.dumps(rows, indent=1), encoding="utf-8")
    T.write_report(out, cl, si, comp, unc, prof, rows, law, g_nat, D, z_top, fac, res, tiled)
    log("  figures, rods.json/csv, compare_iteration1, report written")
    return prof, rows
