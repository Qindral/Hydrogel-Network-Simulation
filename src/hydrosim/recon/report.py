"""
Outputs of iteration 1: figures (style guide via hydrosim/plotting.py), one JSON per crop and
report.md. Reads only the results assembled by scripts/reconstruction/sem_rod_calibration_iter1.py.
"""
from __future__ import annotations

import json

import matplotlib.pyplot as plt
import numpy as np
import torch

from .. import config as C
from .. import plotting as PL
from . import model as M
from . import optimize as OP
from . import score as SC
from .renderer import render
import hydrosim.recon.uncertainty as UNC

ROD_COLORS = ["#e6194b", "#3cb44b", "#4363d8", "#f58231", "#911eb4", "#42d4f4", "#f032e6",
              "#bfef45", "#fabed4", "#469990", "#dcbeff", "#9a6324"]


def _img(ax, im, title, cmap="gray", vmin=None, vmax=None):
    h = ax.imshow(im, cmap=cmap, vmin=vmin, vmax=vmax, interpolation="nearest")
    ax.set_title(title, fontsize=8)
    ax.set_xticks([])
    ax.set_yticks([])
    return h


def _lines(ax, crop, labels=True):
    for k, r in enumerate(crop.rods):
        col = ROD_COLORS[k % len(ROD_COLORS)]
        ax.plot(r.line_px[:, 0], r.line_px[:, 1], "-", color=col, lw=0.8)
        if labels:
            m = r.line_px[len(r.line_px) // 2]
            ax.text(m[0], m[1], r.name.split("-")[1], color=col, fontsize=6, ha="center", va="bottom")


def _scalebar(ax, crop, nm=10.0):
    px = nm / C.RECON_PIXEL_NM
    PL.scalebar(ax, px, f"{nm:g} nm")


def fig_segmentation(out, crops):
    with PL.style():
        fig, axs = plt.subplots(1, len(crops), figsize=(PL.WIDTH["full"], 2.6))
        for ax, crop in zip(axs, crops):
            lo, hi = np.percentile(crop.image, [0.5, 99.5])
            _img(ax, crop.image, f"crop {crop.index} ({crop.shape[1]}×{crop.shape[0]} px)", vmin=lo, vmax=hi)
            _lines(ax, crop)
            _scalebar(ax, crop)
        fig.tight_layout()
        PL.save(fig, out / "segmentation_centrelines.png")


def _sim(fit, i):
    with torch.no_grad():
        g = M.natural(fit.spec, fit.gu)
        return render(fit.cts[i], fit.spec, g, fit.scenes[i], fit.z_ref(fit.scenes)).cpu().numpy()


def fig_crop(out, tag, fit, i, zl, test_zl=None, draws=None, title=""):
    """Original | simulation | residual / noise sd | z profile."""
    ct = fit.cts[i]
    crop = ct.crop
    sim = _sim(fit, i)
    obs = crop.image
    res = (obs - sim) / np.sqrt(ct.noise.var(sim))
    res[~crop.valid] = np.nan
    lo, hi = np.percentile(obs, [0.5, 99.5])
    with PL.style():
        fig = plt.figure(figsize=(PL.WIDTH["full"], 2.5))
        gs = fig.add_gridspec(1, 4, width_ratios=[1, 1, 1, 1.35], wspace=0.25)
        ax = [fig.add_subplot(gs[0, j]) for j in range(4)]
        _img(ax[0], obs, "measured")
        ax[0].images[0].set_clim(lo, hi)
        _lines(ax[0], crop)
        _scalebar(ax[0], crop)
        _img(ax[1], sim, "simulated", vmin=lo, vmax=hi)
        h = _img(ax[2], res, "residual / noise sd", cmap="RdBu_r", vmin=-4, vmax=4)
        cb = fig.colorbar(h, ax=ax[2], fraction=0.046, pad=0.02)
        cb.ax.tick_params(labelsize=6)
        a = ax[3]
        for k, e in enumerate(zl["rods"]):
            col = ROD_COLORS[k % len(ROD_COLORS)]
            s = e["s"] - e["s"][0]
            a.plot(s, e["z"], color=col, lw=1.2, label=e["rod"].name)
            if "z_sd" in e:
                a.fill_between(s, e["z"] - e["z_sd"], e["z"] + e["z_sd"], color=col, alpha=0.25, lw=0)
            if draws is not None:
                zd = np.asarray([d[k] for d in draws])
                a.fill_between(s, np.percentile(zd, 16, 0), np.percentile(zd, 84, 0), color=col, alpha=0.12, lw=0,
                               hatch="///")
            if test_zl is not None:
                et = test_zl["rods"][k]
                a.plot(et["s"] - et["s"][0], et["z"], color=col, lw=0.8, ls=PL.DASH_THEORY)
        a.invert_yaxis()
        a.set_xlabel("arc length s (nm)")
        a.set_ylabel(f"depth z (nm, {'λ' if fit.spec.startswith('exp') else 'D'} = {M.scale(fit.spec):.1f} nm)")
        a.legend(fontsize=5, ncol=2, frameon=False, loc="best")
        fig.suptitle(title, fontsize=8)
        fig.subplots_adjust(left=0.02, right=0.98, bottom=0.18, top=0.84)
        PL.save(fig, out / f"crop_{tag}.png")
        fig.savefig(out / f"crop_{tag}.pdf")
        plt.close(fig)
    return sim


def fig_profiles(out, fit, tag):
    """Mean perpendicular profile of every rod (all bins along s averaged): measured vs simulated."""
    rods = [(i, k) for i, ct in enumerate(fit.cts) for k in range(ct.R)]
    n = len(rods)
    cols = min(n, 5)
    rows = int(np.ceil(n / cols))
    with PL.style():
        fig, axs = plt.subplots(rows, cols, figsize=(PL.WIDTH["full"], 1.35 * rows + 0.3), squeeze=False)
        for ax, (i, k) in zip(axs.ravel(), rods):
            ct = fit.cts[i]
            sim = torch.as_tensor(_sim(fit, i))
            m = SC.profile_means(ct, sim).numpy()
            o = ct.prof_obs.numpy()
            sel = ct.bin_rod == k
            d = np.round(ct.bin_d[sel], 3)
            ud = np.unique(d)
            mo = np.array([o[sel][d == x].mean() for x in ud])
            mm = np.array([m[sel][d == x].mean() for x in ud])
            ax.plot(ud, mo, ".", ms=2, color="black", label="measured")
            ax.plot(ud, mm, "-", lw=1, color=ROD_COLORS[k % len(ROD_COLORS)], label="simulated")
            ax.set_title(ct.crop.rods[k].name, fontsize=7)
            ax.tick_params(labelsize=6)
        for ax in axs.ravel()[n:]:
            ax.axis("off")
        axs[0, 0].legend(fontsize=5, frameon=False)
        fig.supxlabel("distance to the centre line d (nm)", fontsize=7)
        fig.supylabel("counts", fontsize=7)
        fig.tight_layout()
        PL.save(fig, out / f"profiles_{tag}.png")


def fig_cv(out, results):
    with PL.style():
        fig, axs = plt.subplots(1, len(results["laws"]), figsize=(PL.WIDTH["full"], 2.2), sharey=True)
        for ax, law in zip(np.atleast_1d(axs), results["laws"]):
            for j, (test, fo) in enumerate(results["cv"][law].items()):
                r = [h["round"] for h in fo["history"]]
                col = ROD_COLORS[j]
                ax.plot(r, [h["S_test"] for h in fo["history"]], "o-", color=col, ms=3, label=f"test crop {test}")
                ax.plot(r, [np.mean(h["S_train"]) for h in fo["history"]], "s--", color=col, ms=2, lw=0.8,
                        label=f"train (without {test})")
            ax.set_title(f"brightness law {law}", fontsize=8)
            ax.set_xlabel("round")
        np.atleast_1d(axs)[0].set_ylabel("score S")
        np.atleast_1d(axs)[0].legend(fontsize=5, frameon=False)
        fig.tight_layout()
        PL.save(fig, out / "cross_validation.pdf")


def _interval(x, dF, thr):
    """Values where the profile stays below thr (linear interpolation, None = open)."""
    x, dF = np.asarray(x), np.asarray(dF)
    i0 = int(np.argmin(dF))
    lo = hi = None
    for i in range(i0, 0, -1):
        if dF[i - 1] > thr:
            lo = x[i - 1] + (thr - dF[i - 1]) * (x[i] - x[i - 1]) / (dF[i] - dF[i - 1])
            break
    for i in range(i0, len(x) - 1):
        if dF[i + 1] > thr:
            hi = x[i] + (thr - dF[i]) * (x[i + 1] - x[i]) / (dF[i + 1] - dF[i])
            break
    return lo, hi


def fig_profile_likelihood(out, unc, law):
    thr = 0.5 * unc["lap"]["s2"]
    names = list(unc["prof_global"])
    rods = list(unc["prof_rods"])
    with PL.style():
        fig, axs = plt.subplots(2, max(len(names) + 1, 4), figsize=(PL.WIDTH["full"], 3.6))
        for ax, name in zip(axs[0], names):
            x, dF = unc["prof_global"][name]
            ax.plot(x, dF, "o-", ms=2, color=PL.SINGLE[0])
            ax.axhline(thr, color="grey", lw=0.6, ls=PL.DASH_THEORY)
            ax.set_xlabel(f"{name} ({M.UNITS[name]})" if M.UNITS[name] else name, fontsize=7)
            ax.tick_params(labelsize=6)
        ax = axs[0, len(names)]
        sc = np.asarray(unc["prof_scale"])
        ax.plot(sc[:, 0], sc[:, 1], "o-", ms=2, color=PL.CAT_B[0])
        ax.axhline(thr, color="grey", lw=0.6, ls=PL.DASH_THEORY)
        ax.set_xlabel("depth scale (nm)", fontsize=7)
        ax.tick_params(labelsize=6)
        for ax in axs[0, len(names) + 1:]:
            ax.axis("off")
        axs[0, 0].set_ylabel("ΔF", fontsize=7)
        gs = axs[1, 0].get_gridspec()
        for ax in axs[1]:
            ax.remove()
        ax = fig.add_subplot(gs[1, :])
        for j, name in enumerate(rods):
            q0, sh, dF = unc["prof_rods"][name]
            ax.plot(q0 + sh, dF, "-", lw=0.9, color=ROD_COLORS[j % len(ROD_COLORS)], label=name)
        ax.axhline(thr, color="grey", lw=0.6, ls=PL.DASH_THEORY)
        ax.set_ylim(0, max(10 * thr, 5))
        ax.set_xlabel("mean depth of the rod below the reference (nm)", fontsize=7)
        ax.set_ylabel("ΔF", fontsize=7)
        ax.legend(fontsize=5, ncol=5, frameon=False)
        ax.tick_params(labelsize=6)
        fig.tight_layout()
        PL.save(fig, out / "profile_likelihood.pdf")


def _rod_json(e, scale):
    r = e["rod"]
    d = {"name": r.name, "roi_index": int(r.roi_index), "length_nm": round(r.length_nm, 2),
         "n_knots": int(r.n_knots), "border_piece": bool(r.n_knots == 2), "leaves_crop": [bool(x) for x in r.leaves],
         "knots_s_nm": np.round(r.knots_s_nm - r.knots_s_nm[0], 2).tolist(),
         "knots_z_nm": np.round(e["knots"], 3).tolist(), "mean_z_nm": round(e["mean"], 3),
         "top_z_nm": round(float(e["z"].min()), 3), "bottom_z_nm": round(float(e["z"].max()), 3),
         "mean_optical_depth_z_over_scale": round(e["mean"] / scale, 4)}
    if "knots_sd" in e:
        d["knots_z_sd_nm"] = np.round(e["knots_sd"], 3).tolist()
        d["mean_z_sd_nm"] = round(e["mean_sd"], 3)
    return d


def write_all(out, results, cts, rebuild, log):
    law = results["law"]
    scale = M.scale(law)
    fit = rebuild(results["final"]["state"], cts["train"])
    unc = results["unc"]
    lap = unc["lap"]
    zl = UNC.z_lines(fit, lap["cov"], offset=fit.n_global())
    F, comps = fit.evaluate()
    glob = unc["glob"]
    thr = 0.5 * lap["s2"]
    prof_ci = {name: _interval(*unc["prof_global"][name], thr) for name in unc["prof_global"]}
    rod_ci = {}
    for name, (q0, sh, dF) in unc["prof_rods"].items():
        lo, hi = _interval(q0 + sh, dF, thr)
        rod_ci[name] = (lo, hi)
    renderer = {name: {**v, "profile_interval": prof_ci.get(name)} for name, v in glob.items()}
    renderer_fixed = {"brightness_law": law,
                      "scale_nm": scale,
                      "scale_origin": ("RECON_LAMBDA_NM = 33 nm / ln 10 (PROPOSED)" if law == "exp"
                                       else "RECON_FIT_DEPTH_NM = 33 nm (internal unit), SEM_DEPTH_EXPONENT"),
                      "noise_var": f"{results['noise'].a:.1f} + {results['noise'].b:.3f} * I",
                      "order_tau_nm": C.RECON_ORDER_TAU_NM}
    common = {"original": str(C.RECON_ORIGINAL), "pixel_nm": C.RECON_PIXEL_NM, "renderer": renderer,
              "renderer_fixed": renderer_fixed, "reduced_chi2_scale": lap["s2"],
              "z_reference": "z = 0 at the highest centre-line point of all rods in crops 1-3 (training); "
                             "positive z = deeper; values in nm are conditional on the depth scale"}
    # training crops
    tops = {c: min(float(e["z"].min()) for e in zl[i]["rods"]) for i, c in enumerate(C.RECON_TRAIN_CROPS)}
    for i, c in enumerate(C.RECON_TRAIN_CROPS):
        ct = fit.cts[i]
        test_state = results["cv"][law][c]["test_state"]
        ft = rebuild(test_state, [cts["cts"][c]])
        tzl = UNC.z_lines(ft)[0]
        # the LOCO test fit lives in the frame of its fold (z = 0 at the top of the other two crops);
        # in the final frame that reference lies at the top of those crops
        frame = min(tops[o] for o in C.RECON_TRAIN_CROPS if o != c)
        for et in tzl["rods"]:
            et["z"] = et["z"] + frame
            et["mean"] += frame
        loco = results["cv"][law][c]["history"][-1]
        title = f"crop {c} (training, final fit; dashed: depths when crop {c} was left out)"
        fig_crop(out, str(c), fit, i, zl[i], test_zl=tzl, title=title)
        crop_top = min(float(e["z"].min()) for e in zl[i]["rods"])
        rods_json = []
        for e in zl[i]["rods"]:
            d = _rod_json(e, scale)
            d["profile_likelihood_mean_z_interval_nm"] = rod_ci.get(e["rod"].name)
            d["mean_z_below_crop_top_nm"] = round(e["mean"] - crop_top, 3)
            et = next(x for x in tzl["rods"] if x["rod"].name == e["rod"].name)
            d["loco_test_mean_z_nm"] = round(et["mean"], 3)
            rods_json.append(d)
        js = {**common, "crop": crops_name(ct), "role": "training", "origin_in_original_px": ct.crop.origin,
              "background_counts": zl[i]["b"], "score": SC.as_floats(comps[i]),
              "crop_top_z_nm": round(crop_top, 3), "rods": rods_json,
              "loco": {"test_score": loco["S_test"], "renderer_without_this_crop": loco["g"]}}
        (out / f"crop_{c}.json").write_text(json.dumps(js, indent=2, default=_jd), encoding="utf-8")
    fig_profiles(out, fit, "training")
    # crop 4
    c4 = {}
    for key in ("4a", "4b"):
        st = results["crop4"][key]
        ft = rebuild(st["state"], [cts[key]])
        lap4 = st["lap"]
        zl4 = UNC.z_lines(ft, lap4["cov"], offset=ft.n_global())[0]
        _, comp4 = ft.evaluate()
        draws = st["draws"]
        title = (f"crop {key} (test, renderer fixed; " +
                 ("2 rods fitted, other rods masked)" if key == "4a" else "all rods fitted)"))
        fig_crop(out, key, ft, 0, zl4, draws=draws, title=title)
        crop_top = min(float(e["z"].min()) for e in zl4["rods"])
        rods_json = []
        for k, e in enumerate(zl4["rods"]):
            d = _rod_json(e, scale)
            zd = np.asarray([dd[k] for dd in draws])
            d["mean_z_sd_with_renderer_uncertainty_nm"] = round(float(np.sqrt(e["mean_sd"] ** 2 + zd.mean(1).var())), 3)
            d["mean_z_below_crop_top_nm"] = round(e["mean"] - crop_top, 3)
            rods_json.append(d)
        js = {**common, "crop": crops_name(ft.cts[0]), "role": f"test stage {key}",
              "origin_in_original_px": ft.cts[0].crop.origin, "background_counts": zl4["b"],
              "score": SC.as_floats(comp4[0]), "crop_top_z_nm": round(crop_top, 3), "rods": rods_json,
              "masked_fraction": float(1 - ft.cts[0].crop.valid.mean()),
              "uncertainty_note": "knots_z_sd: renderer fixed (conditional Laplace); "
                                  "mean_z_sd_with_renderer_uncertainty: + spread over renderer draws"}
        (out / f"crop_{key}.json").write_text(json.dumps(js, indent=2, default=_jd), encoding="utf-8")
        c4[key] = (ft, zl4, comp4[0], crop_top, rods_json)
        if key == "4b":
            fig_profiles(out, ft, "crop4b")
    fig_cv(out, results)
    fig_profile_likelihood(out, unc, law)
    write_report(out, results, fit, zl, comps, renderer, prof_ci, rod_ci, c4, lap, scale)
    write_model3d(out, results, fit, zl, c4)
    log("  figures, JSON and report written")


def crops_name(ct):
    return ct.crop.name


def _jd(o):
    if isinstance(o, (np.floating, np.integer)):
        return o.item()
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, tuple):
        return list(o)
    return str(o)


def write_model3d(out, results, fit, zl, c4):
    """Centre lines with depth for the 3D view (nm; x, y in the original image frame)."""
    rods = []
    px = C.RECON_PIXEL_NM
    for i, ct in enumerate(fit.cts):
        x0, y0 = ct.crop.origin
        for e in zl[i]["rods"]:
            r = e["rod"]
            idx = np.linspace(0, len(r.line_px) - 1, len(e["s"])).astype(int)
            xy = (r.line_px[idx] + [x0, y0]) * px
            rods.append({"crop": str(ct.crop.index), "name": r.name, "xy": np.round(xy, 2).tolist(),
                         "z": np.round(e["z"], 3).tolist()})
    ft, zl4 = c4["4b"][0], c4["4b"][1]
    x0, y0 = ft.cts[0].crop.origin
    for e in zl4["rods"]:
        r = e["rod"]
        idx = np.linspace(0, len(r.line_px) - 1, len(e["s"])).astype(int)
        rods.append({"crop": "4", "name": r.name, "xy": np.round((r.line_px[idx] + [x0, y0]) * px, 2).tolist(),
                     "z": np.round(e["z"], 3).tolist()})
    (out / "model3d.json").write_text(json.dumps({"pixel_nm": px, "rods": rods,
                                                  "sigma0_nm": results["unc"]["glob"]["sigma0"]["value"]}),
                                      encoding="utf-8")


def _fmt_ci(ci):
    if ci is None:
        return "–"
    lo, hi = ci
    return f"[{'offen' if lo is None else f'{lo:.3g}'}, {'offen' if hi is None else f'{hi:.3g}'}]"


def write_report(out, results, fit, zl, comps, renderer, prof_ci, rod_ci, c4, lap, scale):
    from . import report_text as T
    law = results["law"]
    L = []
    L.append(T.HEADER)
    L.append(T.DATA)
    L.append(T.MODEL)
    L.append("### Querschnitt: Zylinder vs. Gauß-Strich (Training, Ausschnitte 1–3)\n")
    L.append("| Modell | F | S je Ausschnitt | Parameter |\n|---|---|---|---|")
    for r in results["shapes"]:
        L.append(f"| {r['model']} | {r['F']:.0f} | {', '.join(f'{s:.2f}' for s in r['S'])} | "
                 + ", ".join(f"{k} = {v:.3g}" for k, v in r["params"].items()) + " |")
    L.append("")
    L.append(T.SHAPE_DISCUSSION)
    L.append(T.SCORE)
    L.append(T.OPTIMISATION)
    L.append("## Ergebnisse\n")
    L.append("### Wahl des Helligkeitsgesetzes (Kreuzvalidierung, leave-one-crop-out)\n")
    L.append("| Gesetz | Test-S Ausschnitt 1 | Test-S 2 | Test-S 3 | Mittel | Runden je Fold |\n|---|---|---|---|---|---|")
    for lw in results["laws"]:
        cvl = results["cv"][lw]
        st = [cvl[t]["history"][-1]["S_test"] for t in C.RECON_TRAIN_CROPS]
        L.append(f"| {lw} | " + " | ".join(f"{s:.3f}" for s in st) + f" | {np.mean(st):.3f} | "
                 + ", ".join(str(len(cvl[t]['history'])) for t in C.RECON_TRAIN_CROPS) + " |")
    L.append(f"\nGewählt: **{law}** (kleinerer mittlerer Test-Score), finale Kalibrierung mit "
             f"{results['n_rounds']} Runden (Median der Folds). Verlauf: `cross_validation.pdf`.\n")
    L.append("### Globale Renderer-Parameter (finale Kalibrierung, Ausschnitte 1–3)\n")
    L.append("| Parameter | Wert | SD (Laplace) | Profil-Likelihood-Intervall (ΔF ≤ s²/2) |\n|---|---|---|---|")
    for name, v in renderer.items():
        unit = f" {v['unit']}" if v["unit"] else ""
        sd = "am Rand (→ 0), Laplace nicht anwendbar" if v["value"] < 1e-4 else f"{v['sd']:.2g}"
        L.append(f"| {name} | {v['value']:.4g}{unit} | {sd} | {_fmt_ci(prof_ci.get(name))} |")
    L.append(f"| Tiefenskala ({'λ' if law == 'exp' else 'D'}) | {scale:.2f} nm | fest | siehe Abschnitt Bestimmbarkeit |")
    L.append(f"\nKorrelationsmatrix der globalen Parameter: "
             + "; ".join(f"{a}–{b}: {results['unc']['corr'][i, j]:+.2f}"
                         for i, a in enumerate(renderer) for j, b in enumerate(renderer) if j > i)
             + f". Reduziertes χ² (Skalierung der Kovarianz) s² = {lap['s2']:.2f}.\n")
    L.append("### Scores Training vs. Test\n")
    L.append("S = (χ²_Profil + 2·Prior)/N + 10·(1 − NCC) + 5·(1 − G); bei perfektem Modell und reinem "
             "Detektorrauschen S ≈ 1.\n")
    L.append("| Ausschnitt | Rolle | S | χ²/N | NCC | G | N Bins |\n|---|---|---|---|---|---|---|")
    for i, c in enumerate(C.RECON_TRAIN_CROPS):
        cm = comps[i]
        L.append(f"| {c} | Training (final) | {cm['S']:.3f} | {cm['chi2_per_bin']:.2f} | {cm['ncc']:.3f} | "
                 f"{cm['grad']:.3f} | {cm['n_bins']} |")
    for c in C.RECON_TRAIN_CROPS:
        h = results["cv"][law][c]["history"][-1]
        L.append(f"| {c} | Test (LOCO, Renderer ohne {c}) | {h['S_test']:.3f} | | | | |")
    for key in ("4a", "4b"):
        cm = c4[key][2]
        L.append(f"| {key} | Test (Renderer fest) | {cm['S']:.3f} | {cm['chi2_per_bin']:.2f} | {cm['ncc']:.3f} | "
                 f"{cm['grad']:.3f} | {cm['n_bins']} |")
    L.append("")
    L.append("### Tiefen der Stäbchen\n")
    L.append(f"z in nm unter der Referenz (höchster Punkt aller Stäbchen der Ausschnitte 1–3), "
             f"bedingt auf die Skala {'λ' if law == 'exp' else 'D'} = {scale:.2f} nm; τ = z/{'λ' if law == 'exp' else 'D'} "
             "ist die eigentlich gemessene Größe.\n")
    L.append("| Stäbchen | Länge (nm) | Knoten | mittleres z (nm) | SD | Profil-Intervall (nm) | τ | z unter Ausschnitt-Oberkante | Δz bei Auslassen (LOCO) |\n|---|---|---|---|---|---|---|---|---|")
    for i, c in enumerate(C.RECON_TRAIN_CROPS):
        js = json.loads((out / f"crop_{c}.json").read_text(encoding="utf-8"))
        for d in js["rods"]:
            loco = d["loco_test_mean_z_nm"]
            L.append(f"| {d['name']} | {d['length_nm']:.1f} | {d['n_knots']} | {d['mean_z_nm']:.2f} | "
                     f"{d.get('mean_z_sd_nm', float('nan')):.2f} | {_fmt_ci(d.get('profile_likelihood_mean_z_interval_nm'))} | "
                     f"{d['mean_optical_depth_z_over_scale']:.3f} | {d['mean_z_below_crop_top_nm']:.2f} | "
                     f"{loco - d['mean_z_nm']:+.2f} |")
    for key in ("4a", "4b"):
        for d in c4[key][4]:
            L.append(f"| {d['name']} ({key}) | {d['length_nm']:.1f} | {d['n_knots']} | {d['mean_z_nm']:.2f} | "
                     f"{d['mean_z_sd_with_renderer_uncertainty_nm']:.2f} | – | {d['mean_optical_depth_z_over_scale']:.3f} | "
                     f"{d['mean_z_below_crop_top_nm']:.2f} | – |")
    L.append("\nOberkanten der Ausschnitte relativ zur gemeinsamen Referenz (welcher Ausschnitt liegt weiter vorne): "
             + ", ".join(f"Ausschnitt {c}: {min(float(e['z'].min()) for e in zl[i]['rods']):.2f} nm"
                         for i, c in enumerate(C.RECON_TRAIN_CROPS))
             + f", Ausschnitt 4b: {c4['4b'][3]:.2f} nm.\n")
    sh = results["shift"]
    L.append("### Sensitivität: Lage der Mittellinien\n")
    L.append("Die segmentierten Mittellinien liegen teils 1–2 nm neben dem gemessenen Profilmaximum. Prüfung: "
             "derselbe Fit mit einer seitlichen Verschiebung je Stäbchen (Störparameter, Prior SD "
             f"{C.RECON_SHIFT_PRIOR_NM:g} nm; im Hauptfit ist XY wie beauftragt fest). S je Ausschnitt mit "
             "Verschiebung: " + ", ".join(f"{s:.3f}" for s in sh["S"]) + " (ohne: "
             + ", ".join(f"{c['S']:.3f}" for c in comps) + "); Renderer mit Verschiebung: "
             + ", ".join(f"{k} = {v:.4g}" for k, v in sh["g"].items()) + ".\n")
    L.append("| Stäbchen | Verschiebung (nm) | mittleres z, XY fest (nm) | mit Verschiebung (nm) | Δz (nm) |\n|---|---|---|---|---|")
    for r in sh["rows"]:
        L.append(f"| {r['rod']} | {r['shift_nm']:+.2f} | {r['z_fixed_xy']:.2f} | {r['z_shifted']:.2f} | "
                 f"{r['z_shifted'] - r['z_fixed_xy']:+.2f} |")
    L.append("")
    cr = results["crossings"]["train"] + results["crossings"]["4b"]
    L.append("### Sterische Prüfung der Tiefenskala an Kreuzungen\n")
    if cr:
        L.append("| Ausschnitt | Stäbchen | z an der Kreuzung (nm) | Δz (nm) | Skala ≥ (nm) |\n|---|---|---|---|---|")
        for x in cr:
            L.append(f"| {x['crop']} | {x['rods'][0]} / {x['rods'][1]} | {x['z'][0]:.2f} / {x['z'][1]:.2f} | "
                     f"{x['dz']:.2f} | {x['scale_min_nm']:.1f} |")
        L.append("")
    L.append(T.CROSSINGS)
    L.append(T.determinability(results, scale, law))
    L.append(T.DISCUSSION)
    L.append(T.IMPROVEMENTS)
    L.append(T.OPEN)
    L.append(T.FILES)
    (out / "report.md").write_text("\n".join(L), encoding="utf-8")
