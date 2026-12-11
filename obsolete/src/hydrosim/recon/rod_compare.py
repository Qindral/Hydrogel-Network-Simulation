"""
Comparisons and diagnostic figures of the rod-renderer simplification protocol (Programmierauftrag sections 4 and 5, user plan of
2026-11-24, docs/task_rod_renderer_simplification.md).

All runs are whole-image runs (rod_protocol: automatic fibrils of the whole binned image, GPU; user, 2026-11-25).
compare(run_a, run_b, out): Δz, Δx, Δy per rod (matched by rod_id; XY centre lines are fixed, Δx = Δy = 0), run time, iterations,
  memory; decisions.jsonl/.md of the comparison; figures:
    rods/rod_<id>.png   for the rods chosen by the fixed rules (1 largest |Δz|, 2 largest rho, 3 smallest |z| (closest to the reference
                        z = 0), 4 left the cap z >= 0, 5 new in phase C, 6 control group drawn with the seed), each with the rule(s) in
                        the title: data, render A, render B, residual A, residual B (same colour scales) and the cross profile
    rod_map.png         the whole image with the rods coloured by Δz, selected rods labelled
    z_vs_z.png          z_B against z_A with the diagonal, the band +- dz_limit and error bars from the z sd
    dz_panels.png       Δz against z and against rho
    runtime.png         fit time, iterations, function evaluations, time per render, peak memory
    convergence.png     z and brightness of the selected rods over the function evaluations, both models
profile_compression(ref_run, out): plan step B1 (no fit): cross profiles of the cylinder over the z range of the image, a Gaussian
  fitted to each, P(z) and sigma_eff(z) against the moment formulas (with and without attenuation over the surface depth), largest
  profile error relative to the peak per z.
phase_c_report(runs, names, out): z distribution before / after the loop (new rods highlighted), Δz of the original rods, and for two
  loops (C1 with the simplified model, C3 with Referenz+) the matching of their new rods.
lambda_drift(runs, out_png, lam_start): decay length lambda along the chained runs against the cumulative iterations, and the
  median z of the original rods against lambda (the image fixes z / lambda, not z in nm).
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import torch
import yaml
from scipy.optimize import curve_fit
from scipy.spatial import cKDTree

from .. import config as C
from . import rod_models as RM, rod_protocol as RP
from .renderer import DEVICE, DT

_DATA = {}


def image_data(image=None, bin_=None):
    """ImageData of the runs (loaded once per process: load_image_data sets the pixel size of the binned image in config)."""
    key = (str(C.ROD_IMAGE if image is None else image), int(C.ROD_BIN if bin_ is None else bin_))
    if key not in _DATA:
        if _DATA:
            raise ValueError("runs of different images or binnings cannot be compared in one process")
        _DATA[key] = RP.load_image_data(*key)
    return _DATA[key]

RULES = {1: "größtes |Δz|", 2: "größtes ρ", 3: "kleinstes |z|", 4: "verlässt Cap", 5: "neu in Phase C", 6: "Kontrollgruppe"}


def _plt():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    return plt


def load_run(d):
    d = Path(d)
    run = {"dir": d, "name": d.name, "cfg": yaml.safe_load((d / "config.yaml").read_text(encoding="utf-8")),
           "params": RP.read_csv(d / "params.csv"), "glob": json.loads((d / "global.json").read_text(encoding="utf-8")),
           "met": json.loads((d / "metrics.json").read_text(encoding="utf-8")),
           "dec": [json.loads(x) for x in (d / "decisions.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]}
    run["by_id"] = {r["rod_id"]: r for r in run["params"]}
    h = np.load(d / "history.npz")
    run["hist"] = {k: h[k] for k in h.files}
    return run


def rebuild(run):
    st = RP.load_state(run["dir"] / "state.pkl")
    m = RM.RodModel(**st["model"])
    dat = image_data(run["cfg"]["image"], run["cfg"]["roi"]["bin"])
    return RP.fit_from_state(st, m, dat, st["cyl_rods"])


def _where(fit):
    return {rid: k for k, rid in enumerate(fit.ids)}


def _profile(fit, sim, k):
    """Cross profile of rod k averaged along the rod (pixels between the rod ends, |d| < RECON_PROFILE_HALF_NM, 1 px bins):
    d (nm), data mean, model mean."""
    rod = fit.rods[k]
    px = fit.dat.px
    half = C.RECON_PROFILE_HALF_NM
    sel = (np.abs(rod.d_nm) < half) & (rod.u0_nm >= 0) & (rod.u1_nm >= 0)
    if sel.sum() < 3:
        return None
    jd = np.floor((rod.d_nm[sel] + half) / px).astype(int)
    pix = rod.pix[sel]
    cnt = np.bincount(jd)
    ok = cnt > 0
    u = (np.nonzero(ok)[0] + 0.5) * px - half
    dat = np.bincount(jd, fit.dat.image.ravel()[pix])[ok] / cnt[ok]
    mm = np.bincount(jd, sim.ravel()[pix])[ok] / cnt[ok]
    return u, dat, mm


def select_rods(A, B, ids, dz, k, seed):
    sel = {}

    def add(i, rule):
        sel.setdefault(int(i), []).append(rule)
    order = np.argsort(-np.abs(dz))
    for j in order[:k]:
        add(ids[j], 1)
    rho = np.array([A["by_id"][i]["rho"] if np.isfinite(A["by_id"][i]["rho"]) else B["by_id"][i]["rho"] for i in ids])
    if np.isfinite(rho).any():
        for j in np.argsort(-np.nan_to_num(rho, nan=-np.inf))[:k]:
            add(ids[j], 2)
    z = np.array([A["by_id"][i]["z_nm"] for i in ids])
    for j in np.argsort(np.abs(z))[:k]:
        add(ids[j], 3)
    for i in ids:
        if A["by_id"][i].get("z_abs_min_nm", 0.0) < 0 or B["by_id"][i].get("z_abs_min_nm", 0.0) < 0:
            add(i, 4)
    for i in sorted(set(B["by_id"]) - set(A["by_id"])):
        add(i, 5)
    orig = [i for i in ids if not A["by_id"][i]["new_in_phase_C"]]
    rng = np.random.default_rng(seed)
    for i in rng.choice(orig, size=min(k, len(orig)), replace=False):
        add(i, 6)
    return sel


def _rod_figure(path, rid, rules, fa, fb, sa, sb, wa, wb, ra, rb, rho, zsd, label_a, label_b):
    plt = _plt()
    from .. import plotting as PL
    fit_ref = fb if rid in wb else fa
    k = (wb if rid in wb else wa)[rid]
    px = fit_ref.dat.px
    rod = fit_ref.rods[k]
    h, w = fit_ref.dat.image.shape
    m = 20.0 / px
    x0, y0 = np.floor(rod.line_px.min(0) - m).astype(int)
    x1, y1 = np.ceil(rod.line_px.max(0) + m).astype(int)
    x0, y0 = max(x0, 0), max(y0, 0)
    x1, y1 = min(x1, w), min(y1, h)
    img = fit_ref.dat.image[y0:y1, x0:x1]
    sd = np.sqrt(fit_ref.var)[y0:y1, x0:x1]
    pa = sa[y0:y1, x0:x1]
    pb = sb[y0:y1, x0:x1]
    lo, hi = np.percentile(img, [1, 99.5])
    with PL.style():
        fig = plt.figure(figsize=(PL.WIDTH["full"], 1.75))
        gs = fig.add_gridspec(1, 6, width_ratios=[1, 1, 1, 1, 1, 1.5], wspace=0.08, top=0.70, bottom=0.2)
        panels = [("Daten", img, "gray", lo, hi), ("Render A", pa, "gray", lo, hi), ("Render B", pb, "gray", lo, hi),
                  ("Residuum A", (img - pa) / sd, "RdBu_r", -4, 4), ("Residuum B", (img - pb) / sd, "RdBu_r", -4, 4)]
        for j, (t, a, cm, vmin, vmax) in enumerate(panels):
            ax = fig.add_subplot(gs[0, j])
            ax.imshow(a, cmap=cm, vmin=vmin, vmax=vmax, interpolation="nearest")
            if j == 0:
                ax.plot(rod.line_px[:, 0] - x0, rod.line_px[:, 1] - y0, color=PL.CAT_B[0], lw=0.6, ls=(0, (2, 2)))
            ax.set_title(t, fontsize=6)
            ax.set_xticks([])
            ax.set_yticks([])
        ax = fig.add_subplot(gs[0, 5])
        shown = False
        for fit, sims, wh, col, lab in ((fa, sa, wa, PL.CAT_A[0], label_a), (fb, sb, wb, PL.CAT_B[0], label_b)):
            if rid not in wh:
                continue
            pr = _profile(fit, sims, wh[rid])
            if pr is None:
                continue
            u, dat, mm = pr
            if not shown:
                ax.plot(u, dat / 1000, "o", ms=1.6, color="#555555", label="Daten")
                shown = True
            ax.plot(u, mm / 1000, color=col, lw=0.9, label=lab, ls="-" if col == PL.CAT_A[0] else (0, (3, 2)))
        ax.set_xlabel("d (nm)", fontsize=6)
        ax.set_ylabel("Counts / 1000", fontsize=6)
        ax.yaxis.set_label_position("right")
        ax.yaxis.tick_right()
        ax.tick_params(labelsize=5)
        ax.legend(fontsize=5, frameon=False, loc="upper right")
        za = ra["z_nm"] if ra else np.nan
        zb = rb["z_nm"] if rb else np.nan
        fig.suptitle(f"Rod {rid} — Regel: {', '.join(RULES[r] for r in rules)} — z_A {za:.2f} nm, z_B {zb:.2f} nm, "
                     f"Δz {zb - za:+.3f} nm, ρ {rho:.2f}, σ_z {zsd:.3f} nm"
                     + "\n" + f"A = {label_a}, B = {label_b}", fontsize=6, y=0.99, x=0.40)
        PL.save(fig, path)
    plt.close("all")


def compare(dir_a, dir_b, out, dz_limit, k=5, seed=0):
    plt = _plt()
    from matplotlib.collections import LineCollection
    from .. import plotting as PL
    out = Path(out)
    (out / "rods").mkdir(parents=True, exist_ok=True)
    A, B = load_run(dir_a), load_run(dir_b)
    la, lb = A["name"], B["name"]
    log = RP.DecisionLog(out, echo=None)
    fa, fb = rebuild(A), rebuild(B)
    sa, sb = fa.simulate(), fb.simulate()
    wa, wb = _where(fa), _where(fb)
    ids = sorted(set(A["by_id"]) & set(B["by_id"]))
    za = np.array([A["by_id"][i]["z_nm"] for i in ids])
    zb = np.array([B["by_id"][i]["z_nm"] for i in ids])
    sda = np.array([A["by_id"][i]["z_sd_nm"] for i in ids])
    sdb = np.array([B["by_id"][i]["z_sd_nm"] for i in ids])
    rho = np.array([A["by_id"][i]["rho"] if np.isfinite(A["by_id"][i]["rho"]) else B["by_id"][i]["rho"] for i in ids])
    dz = zb - za
    lim = np.maximum(dz_limit, sda)
    over = [i for i, d, l in zip(ids, dz, lim) if abs(d) > l]
    for i, d, l, r, s in zip(ids, dz, lim, rho, sda):
        if abs(d) > l:
            log.add("B3", "Große Abweichung", f"|Δz| über max(dz_limit, z-Unsicherheit) zwischen {la} und {lb}",
                    {"dz_nm": d, "z_A_nm": A["by_id"][i]["z_nm"], "rho": r, "z_sd_nm": s, "Grenze_nm": l}, rod_id=i)
    lam_a0, lam_b0 = A["glob"]["params"]["lam"]["value"], B["glob"]["params"]["lam"]["value"]
    sel = select_rods(A, B, ids, dz, k, seed)
    figs = {}
    for rid, rules in sel.items():
        ra, rb = A["by_id"].get(rid), B["by_id"].get(rid)
        rr = (ra or rb)["rho"]
        zsd = (ra or rb)["z_sd_nm"]
        p = out / "rods" / f"rod_{rid}.png"
        _rod_figure(p, rid, rules, fa, fb, sa, sb, wa, wb, ra, rb, rr, zsd, la, lb)
        figs[rid] = f"rods/rod_{rid}.png"
        log.add("Auswahl", "Diagnosebild", "Rod nach Auswahlregel gezeigt", {"Regeln": [RULES[r] for r in rules],
                "dz_nm": (rb["z_nm"] - ra["z_nm"]) if ra and rb else None}, rod_id=rid, figure=figs[rid])
    # rod map
    dzmax = max(float(np.percentile(np.abs(dz), 98)) if len(dz) else 0.0, dz_limit)   # colour scale: 98 % of the rods
    with PL.style():
        img = fb.dat.image
        hh, ww = img.shape
        fig, ax = plt.subplots(figsize=(PL.WIDTH["full"], PL.WIDTH["full"] * hh / ww + 0.3))
        dzd = dict(zip(ids, dz))
        lo, hi = np.percentile(img, [1, 99.5])
        ax.imshow(img, cmap="gray", vmin=lo, vmax=hi, interpolation="nearest")
        segs, vals = [], []
        for rid, r in zip(fb.ids, fb.rods):
            p = r.line_px
            if rid in dzd:
                segs += [p[i:i + 2] for i in range(len(p) - 1)]
                vals += [dzd[rid]] * (len(p) - 1)
            else:
                ax.plot(p[:, 0], p[:, 1], color="#ffd700", lw=0.9, ls=(0, (2, 1.5)))
            if rid in sel:
                q = p[len(p) // 2]
                ax.text(q[0], q[1], str(rid), fontsize=3.5, color="#ffd700", ha="center", va="center")
        lc = LineCollection(segs, cmap="RdBu_r", linewidths=0.9)
        lc.set_array(np.asarray(vals))
        lc.set_clim(-dzmax, dzmax)
        ax.add_collection(lc)
        ax.set_xlim(-0.5, ww - 0.5)
        ax.set_ylim(hh - 0.5, -0.5)
        ax.set_xticks([])
        ax.set_yticks([])
        cb = fig.colorbar(lc, ax=ax, fraction=0.02, pad=0.01)
        cb.set_label(f"Δz = z({lb}) − z({la}) (nm)", fontsize=6)
        cb.ax.tick_params(labelsize=5)
        PL.scalebar(ax, 100 / fb.dat.px, "100 nm")
        PL.save(fig, out / "rod_map.png")
        plt.close("all")
        # z vs z
        fig, ax = plt.subplots(figsize=(PL.WIDTH["half"], PL.WIDTH["half"]))
        lo_, hi_ = min(za.min(), zb.min()), max(za.max(), zb.max())
        pad = 0.05 * (hi_ - lo_ + 1e-9)
        t = np.array([lo_ - pad, hi_ + pad])
        ax.fill_between(t, t - dz_limit, t + dz_limit, color="#dddddd", lw=0, label=f"± {dz_limit:g} nm")
        ax.plot(t, t, color="#555555", lw=0.6, ls=PL.DASH_THEORY)
        ax.errorbar(za, zb, xerr=sda, yerr=sdb, fmt="o", ms=2.2, color=PL.SINGLE[0], ecolor=PL.SINGLE[1], elinewidth=0.5, capsize=0,
                    label="z_B")
        if abs(lam_a0 / lam_b0 - 1) > 1e-3:
            ax.plot(za, zb * lam_a0 / lam_b0, "o", ms=2.6, mfc="none", mec=PL.CAT_B[0], mew=0.6,
                    label=f"z_B · λ_A/λ_B ({lam_a0:.2f}/{lam_b0:.2f})")
        ax.set_xlabel(f"z {la} (nm)")
        ax.set_ylabel(f"z {lb} (nm)")
        ax.legend(fontsize=5, frameon=False, loc="upper left")
        PL.save(fig, out / "z_vs_z.png")
        plt.close("all")
        fig, axs = plt.subplots(1, 2, figsize=(PL.WIDTH["full"], PL.WIDTH["full"] / 2.6), sharey=True)
        for ax, x, xl in ((axs[0], za, f"z {la} (nm)"), (axs[1], rho, "ρ = r / σ(z)")):
            ax.axhspan(-dz_limit, dz_limit, color="#dddddd", lw=0)
            ax.axhline(0, color="#555555", lw=0.5)
            ax.errorbar(x, dz, yerr=sda, fmt="o", ms=2.2, color=PL.SINGLE[0], ecolor=PL.SINGLE[1], elinewidth=0.5, capsize=0)
            ax.set_xlabel(xl)
        axs[0].set_ylabel("Δz (nm)")
        PL.panel_label(axs[0], "A", x=-0.15, y=1.08)
        PL.panel_label(axs[1], "B", x=-0.05, y=1.08)
        PL.save(fig, out / "dz_panels.png")
        plt.close("all")
        keys = [("fit_time_s", "Fitzeit (s)"), ("n_iter_total", "Iterationen"), ("n_evals_total", "Auswertungen"),
                ("render_forward_backward_s", "Render + Gradient (ms)"), ("gpu_peak_memory_mb", "GPU-Speicher (MB)")]
        fig, axs = plt.subplots(1, len(keys), figsize=(PL.WIDTH["full"], 1.7))
        for ax, (key, t) in zip(axs, keys):
            v = [A["met"][key], B["met"][key]]
            if key == "render_forward_backward_s":
                v = [1000 * x for x in v]
            ax.bar([0, 1], v, color=[PL.CAT_A[0], PL.CAT_B[0]], width=0.6)
            ax.set_xticks([0, 1])
            ax.set_xticklabels([la.split("_", 1)[-1], lb.split("_", 1)[-1]], rotation=30, ha="right", fontsize=5)
            ax.set_title(t, fontsize=6)
            ax.tick_params(labelsize=5)
        PL.save(fig, out / "runtime.png")
        plt.close("all")
        # convergence of the selected rods
        show = sorted(sel, key=lambda i: min(sel[i]))[:6]
        if show:
            fig, axs = plt.subplots(2, len(show), figsize=(PL.WIDTH["full"], 2.6), squeeze=False)
            for j, rid in enumerate(show):
                for run, col, ls in ((A, PL.CAT_A[0], "-"), (B, PL.CAT_B[0], (0, (3, 2)))):
                    h = run["hist"]
                    if rid not in set(h["ids"].tolist()):
                        continue
                    q = list(h["ids"]).index(rid)
                    axs[0, j].plot(h["z"][:, q], color=col, lw=0.7, ls=ls, label=run["name"])
                    axs[1, j].plot(h["E"][:, q] / 1000, color=col, lw=0.7, ls=ls)
                axs[0, j].set_title(f"Rod {rid}", fontsize=6)
                for a in axs[:, j]:
                    a.tick_params(labelsize=5)
                axs[1, j].set_xlabel("Auswertung", fontsize=5)
            axs[0, 0].set_ylabel("z (nm)", fontsize=6)
            axs[1, 0].set_ylabel("Helligkeit / 1000", fontsize=6)
            axs[0, 0].legend(fontsize=4.5, frameon=False)
            PL.save(fig, out / "convergence.png")
            plt.close("all")
    lam_a, lam_b = A["glob"]["params"]["lam"]["value"], B["glob"]["params"]["lam"]["value"]
    dzs = zb * lam_a / lam_b - za                     # Δz with z_B brought to the depth scale lam of A (k = 0: image ~ (z / lam))
    log.add("B3", "Tiefenskala", "Δz nach Umrechnung von z_B auf die Tiefenskala lam von A (z_B lam_A / lam_B): trennt die "
            "Skalendrift von lam von der Änderung der relativen Tiefen", {"lam_A_nm": lam_a, "lam_B_nm": lam_b,
            "max_abs_dz_skaliert_nm": float(np.abs(dzs).max()) if len(dzs) else 0.0,
            "rms_dz_skaliert_nm": float(np.sqrt(np.mean(dzs ** 2))) if len(dzs) else 0.0})
    summ = {"a": la, "b": lb, "n_common": len(ids), "lam_a_nm": lam_a, "lam_b_nm": lam_b,
            "max_abs_dz_scaled_nm": float(np.abs(dzs).max()) if len(dzs) else 0.0,
            "rms_dz_scaled_nm": float(np.sqrt(np.mean(dzs ** 2))) if len(dzs) else 0.0,
            "n_over_scaled": int(np.sum(np.abs(dzs) > lim)), "only_b": sorted(set(B["by_id"]) - set(A["by_id"])),
            "only_a": sorted(set(A["by_id"]) - set(B["by_id"])), "max_abs_dz_nm": float(np.abs(dz).max()) if len(dz) else 0.0,
            "rms_dz_nm": float(np.sqrt(np.mean(dz ** 2))) if len(dz) else 0.0, "median_z_sd_a_nm": float(np.median(sda)),
            "dz_limit_nm": dz_limit, "n_over": len(over), "over": over, "passed": len(over) == 0, "dx_nm": 0.0, "dy_nm": 0.0,
            "rods": [{"rod_id": i, "z_a": a, "z_b": b, "dz": d, "dz_scaled": e, "z_sd_a": s, "rho": r}
                     for i, a, b, d, e, s, r in zip(ids, za, zb, dz, dzs, sda, rho)],
            "selected": {str(i): [RULES[r] for r in v] for i, v in sel.items()},
            "metrics": {n: {key: R["met"][key] for key in ("F", "chi2_pix", "fit_time_s", "n_iter_total", "n_evals_total",
                                                             "render_forward_s", "render_forward_backward_s", "peak_memory_mb",
                                                             "gpu_peak_memory_mb", "total_time_s")} for n, R in ((la, A), (lb, B))},
            "renderer": {la: A["glob"]["params"], lb: B["glob"]["params"]}}
    log.add("B3", "Vergleich", f"{lb} gegen {la}", {k_: summ[k_] for k_ in ("n_common", "max_abs_dz_nm", "rms_dz_nm", "n_over", "passed")},
            figure="z_vs_z.png")
    for f in ("rod_map.png", "dz_panels.png", "runtime.png", "convergence.png"):
        if (out / f).exists():
            log.add("Übersicht", f.replace(".png", ""), "Übersichtsbild", {}, figure=f)
    (out / "summary.json").write_text(json.dumps(RP.jsonable(summ), indent=1, ensure_ascii=False), encoding="utf-8")
    log.write_md(f"Vergleich {lb} gegen {la}")
    return summ


# ── B1 ──
def profile_compression(ref_dir, out, dlog=None, n_z=25):
    plt = _plt()
    from .. import plotting as PL
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    run = load_run(ref_dir)
    st = RP.load_state(Path(ref_dir) / "state.pkl")
    m = RM.RodModel(**st["model"])
    g = RM.natural(m, torch.as_tensor(st["gu"], dtype=DT, device=DEVICE))
    gf = {k: float(v) for k, v in g.items()}
    zmax = float(np.percentile([r["z_max_nm"] for r in run["params"]], 99))   # z range of 99 % of the rods (outliers excluded)
    zs = np.linspace(0.0, max(zmax, 1e-3) * 1.05, n_z)
    d = torch.linspace(-30, 30, 1201, dtype=DT, device=DEVICE)
    mc = RM.RodModel(**{**m.as_dict(), "model": "cylinder"})
    mm = RM.RodModel(**{**m.as_dict(), "model": "gauss_moment"})
    Fp, m2p = RM.plan_moments(gf["r"], gf["beta"])
    rows = []
    gauss = lambda x, P, s: P * np.exp(-0.5 * (x / s) ** 2)
    prof0 = None
    for z in zs:
        zt = torch.full_like(d, float(z))
        with torch.no_grad():
            Ec = RM.rod_terms_v(mc, g, zt, d)[0].cpu().numpy()
            Em = RM.rod_terms_v(mm, g, zt, d)[0].cpu().numpy()
            sig = float(torch.sqrt(RM.sigma2(m, g, torch.tensor(float(z), dtype=DT))))
            A = float(RM.brightness(g, torch.tensor(float(z), dtype=DT)))
        x = d.cpu().numpy()
        (P, s), _ = curve_fit(gauss, x, Ec, p0=(Ec.max(), sig))
        s_pl = math.sqrt(sig ** 2 + m2p)
        Ep = A * Fp * np.exp(-0.5 * x ** 2 / s_pl ** 2) / (math.sqrt(2 * math.pi) * s_pl)
        pk = Ec.max()
        rows.append({"z_nm": z, "peak_cyl": pk, "P_fit": P, "sigma_fit": abs(s), "P_moment": Em.max(),
                     "sigma_moment": math.sqrt(sig ** 2 + float(RM.surface_moments(mm, g)[1])), "P_plan": Ep.max(), "sigma_plan": s_pl,
                     "err_fit": float(np.abs(Ec - gauss(x, P, s)).max() / pk), "err_moment": float(np.abs(Ec - Em).max() / pk),
                     "err_plan": float(np.abs(Ec - Ep).max() / pk), "rho": gf["r"] / sig})
        if prof0 is None:
            prof0 = (x, Ec, Em, Ep, gauss(x, P, s))
    R = {k: np.array([r[k] for r in rows]) for k in rows[0]}
    with PL.style():
        fig, axs = plt.subplots(2, 2, figsize=(PL.WIDTH["full"], 3.6))
        axs = axs.ravel()
        x, Ec, Em, Ep, Ef = prof0
        axs[0].plot(x, Ec / Ec.max(), color="black", lw=1.0, label="Zylinder")
        axs[0].plot(x, Ef / Ec.max(), color=PL.SINGLE[0], lw=0.8, ls=(0, (1, 1)), label="Gauss-Fit")
        axs[0].plot(x, Em / Ec.max(), color=PL.CAT_A[0], lw=0.8, ls=(0, (3, 2)), label="Momente (mit Dämpfung)")
        axs[0].plot(x, Ep / Ec.max(), color=PL.CAT_B[0], lw=0.8, ls=(0, (5, 1, 1, 1)), label="Formel des Plans")
        axs[0].set_xlabel("d (nm)")
        axs[0].set_ylabel("E / Spitze (z = 0)")
        axs[1].legend(*axs[0].get_legend_handles_labels(), loc="upper right", frameon=False, fontsize=6)
        axs[1].plot(R["z_nm"], R["peak_cyl"] / 1000, color="black", lw=1.0, label="Zylinder")
        axs[1].plot(R["z_nm"], R["P_fit"] / 1000, color=PL.SINGLE[0], lw=0.8, ls=(0, (1, 1)), label="Gauss-Fit")
        axs[1].plot(R["z_nm"], R["P_moment"] / 1000, color=PL.CAT_A[0], lw=0.8, ls=(0, (3, 2)), label="Momente")
        axs[1].plot(R["z_nm"], R["P_plan"] / 1000, color=PL.CAT_B[0], lw=0.8, ls=(0, (5, 1, 1, 1)), label="Plan")
        axs[1].set_xlabel("z (nm)")
        axs[1].set_ylabel("P(z) / 1000")
        axs[2].plot(R["z_nm"], R["sigma_fit"], color=PL.SINGLE[0], lw=0.8, ls=(0, (1, 1)))
        axs[2].plot(R["z_nm"], R["sigma_moment"], color=PL.CAT_A[0], lw=0.8, ls=(0, (3, 2)))
        axs[2].plot(R["z_nm"], R["sigma_plan"], color=PL.CAT_B[0], lw=0.8, ls=(0, (5, 1, 1, 1)))
        axs[2].set_xlabel("z (nm)")
        axs[2].set_ylabel("σ_eff (nm)")
        for key, col, ls in (("err_fit", PL.SINGLE[0], (0, (1, 1))), ("err_moment", PL.CAT_A[0], (0, (3, 2))),
                             ("err_plan", PL.CAT_B[0], (0, (5, 1, 1, 1)))):
            axs[3].plot(R["z_nm"], 100 * R[key], color=col, lw=0.8, ls=ls)
        axs[3].set_xlabel("z (nm)")
        axs[3].set_ylabel("max. Fehler (% Spitze)")
        for a, lab in zip(axs, "ABCD"):
            PL.panel_label(a, lab, x=-0.3, y=1.08)
            a.ticklabel_format(axis="y", useOffset=False)
        PL.save(fig, out / "profile_compression.png")
        plt.close("all")
    res = {"z_nm": R["z_nm"], "table": rows, "rho_range": [float(R["rho"].min()), float(R["rho"].max())],
           "max_err_fit": float(R["err_fit"].max()), "max_err_moment": float(R["err_moment"].max()), "max_err_plan": float(R["err_plan"].max()),
           "renderer": gf, "plan_F_nm": Fp, "plan_m2_nm2": m2p, "moments": [float(v) for v in RM.surface_moments(mm, g)]}
    (out / "profile_compression.json").write_text(json.dumps(RP.jsonable(res), indent=1), encoding="utf-8")
    if dlog is not None:
        dlog.add("B1", "Profilkompression", "Querprofile des Zylinders (Referenz+) über den z-Bereich, Gauss angepasst; Formeln des Plans "
                 "ohne Dämpfung über die Oberflächentiefe, Momente mit Dämpfung",
                 {"rho_min": res["rho_range"][0], "rho_max": res["rho_range"][1], "max_Fehler_Gauss_Fit": res["max_err_fit"],
                  "max_Fehler_Momente": res["max_err_moment"], "max_Fehler_Plan_Formel": res["max_err_plan"], "z_max_nm": float(zs[-1])},
                 figure=str(out / "profile_compression.png"))
    return res


# ── phase C ──
def _new_lines(run):
    st = RP.load_state(run["dir"] / "state.pkl")
    return {int(rid): np.asarray(xy, float) for rid, xy in st["extra"]}


def phase_c_report(runs_dir, names, out, dlog=None):
    plt = _plt()
    from .. import plotting as PL
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    res = {}
    runs = [load_run(Path(runs_dir) / n) for n in names]
    with PL.style():
        fig, axs = plt.subplots(len(runs), 2, figsize=(PL.WIDTH["full"], 1.9 * len(runs)), squeeze=False)
        for j, run in enumerate(runs):
            pc = run["met"]["phase_C"]
            zb = pc["z_before"]
            old = [r for r in run["params"] if not r["new_in_phase_C"]]
            new = [r for r in run["params"] if r["new_in_phase_C"]]
            bins = np.linspace(0, max([r["z_nm"] for r in run["params"]] + list(zb.values()) + [1e-3]) * 1.05, 16)
            ax = axs[j, 0]
            ax.hist(list(zb.values()), bins=bins, color="#bbbbbb", label="vor der Schleife")
            ax.hist([r["z_nm"] for r in old], bins=bins, histtype="step", color=PL.CAT_A[0], lw=1.0, label="nach (ursprüngliche)")
            if new:
                ax.hist([r["z_nm"] for r in new], bins=bins, color=PL.CAT_B[0], alpha=0.85, label="neue Rods")
            ax.set_xlabel("z (nm)")
            ax.set_ylabel("Rods")
            ax.set_title(run["name"], fontsize=6)
            ax.legend(fontsize=5, frameon=False)
            ax = axs[j, 1]
            dzo = pc["dz_old"]
            ids = sorted(int(i) for i in dzo)
            zz = [zb[str(i)] if str(i) in zb else zb[i] for i in ids]
            ax.axhline(0, color="#555555", lw=0.5)
            ax.plot(zz, [dzo[str(i)] if str(i) in dzo else dzo[i] for i in ids], "o", ms=2.5, color=PL.SINGLE[0])
            ax.set_xlabel("z vor der Schleife (nm)")
            ax.set_ylabel("Δz nach − vor (nm)")
            ax.set_title("Stabilität der ursprünglichen Rods", fontsize=6)
            res[run["name"]] = {"n_new": len(new), "z_new_nm": [r["z_nm"] for r in new], "accepted": pc["accepted"],
                                "n_rejected": len(pc["rejected"]), "tested": pc["tested"],
                                "max_abs_dz_old_nm": float(np.max(np.abs(list(dzo.values())))) if dzo else 0.0,
                                "chi2_start": pc["chi2_start"], "chi2_end": pc["chi2_end"], "s2": pc["s2"],
                                "fit_time_s": run["met"]["fit_time_s"], "total_time_s": run["met"]["total_time_s"]}
        PL.save(fig, out / "phase_c_overview.png")
        plt.close("all")
    if len(runs) == 2:
        la, lb = _new_lines(runs[0]), _new_lines(runs[1])
        px = image_data(runs[0]["cfg"]["image"], runs[0]["cfg"]["roi"]["bin"]).px
        pairs, used = [], set()
        for ia, pa in la.items():
            best = None
            for ib, pb in lb.items():
                if ib in used:
                    continue
                dist, _ = cKDTree(pb * px).query(pa * px)
                dd = float(np.median(dist))
                if best is None or dd < best[1]:
                    best = (ib, dd)
            if best is not None and best[1] < 3.0:
                pairs.append((ia, best[0], best[1]))
                used.add(best[0])
        only_a = [i for i in la if i not in {p[0] for p in pairs}]
        only_b = [i for i in lb if i not in used]
        res["matching"] = {"pairs": pairs, f"only_{runs[0]['name']}": only_a, f"only_{runs[1]['name']}": only_b}
        if dlog is not None:
            dlog.add("C3", "Gegenprobe", "neue Rods beider Schleifen einander zugeordnet (mittlerer Abstand der Mittellinien < 3 nm)",
                     {"Paare": len(pairs), f"nur {runs[0]['name']}": only_a, f"nur {runs[1]['name']}": only_b})
    (out / "phase_c.json").write_text(json.dumps(RP.jsonable(res), indent=1, ensure_ascii=False), encoding="utf-8")
    if dlog is not None:
        for n, r in res.items():
            if n == "matching":
                continue
            dlog.add("C2", "Ergebnis Phase C", n, {"neue_Rods": r["n_new"], "getestet": r["tested"], "max_abs_dz_alt_nm": r["max_abs_dz_old_nm"]},
                     figure=str(out / "phase_c_overview.png"))
    return res


# ── per run ──
def run_figures(run_dir):
    """figures/render.png and figures/residual.png of a run (whole image, rods of phase C dashed)."""
    plt = _plt()
    from .. import plotting as PL
    run = load_run(run_dir)
    fit = rebuild(run)
    sim = fit.simulate()
    img = fit.dat.image
    hh, ww = img.shape
    for kind in ("render", "residual"):
        with PL.style():
            fig, ax = plt.subplots(figsize=(PL.WIDTH["full"], PL.WIDTH["full"] * hh / ww + 0.3))
            if kind == "render":
                lo, hi = np.percentile(img, [1, 99.5])
                im = ax.imshow(sim, cmap="gray", vmin=lo, vmax=hi, interpolation="nearest")
            else:
                im = ax.imshow((img - sim) / np.sqrt(fit.var), cmap="RdBu_r", vmin=-4, vmax=4, interpolation="nearest")
            for k in range(fit.n_original, len(fit.rods)):
                r = fit.rods[k]
                ax.plot(r.line_px[:, 0], r.line_px[:, 1], color="#ffd700", lw=0.7, ls=(0, (2, 1.5)))
            ax.set_xlim(-0.5, ww - 0.5)
            ax.set_ylim(hh - 0.5, -0.5)
            ax.set_xticks([])
            ax.set_yticks([])
            PL.scalebar(ax, 100 / fit.dat.px, "100 nm")
            if kind == "residual":
                cb = fig.colorbar(im, ax=ax, fraction=0.02, pad=0.01)
                cb.set_label("(Daten − Modell) / σ", fontsize=6)
                cb.ax.tick_params(labelsize=5)
            fig.suptitle(f"{run['name']}: {'Render' if kind == 'render' else 'Residuum'} (ganzes Bild, {fit.dat.bin} × {fit.dat.bin} "
                         f"gebinnt, {len(fit.rods)} Rods)", fontsize=7)
            PL.save(fig, Path(run_dir) / "figures" / f"{kind}.png")
            plt.close("all")


# ── lambda drift ──
def lambda_drift(runs_dir, out_png, lam_start):
    """Renderer decay length lambda along the chained runs (cylinder chain A1 -> A1_continued -> A4 -> B4 -> C1, gauss_moment
    chain A4 -> B2 -> C3) against the cumulative L-BFGS iterations, and the median z of the original rods against lambda.
    Returns {run: {lam, z_median_nm, iter_cum}} and the fitted ratio z_median / lambda. Missing runs are skipped."""
    plt = _plt()
    from .. import plotting as PL
    runs_dir = Path(runs_dir)
    cyl = [n for n in ("A1_baseline", "A1_continued", "A4_reference_plus", "B4_hybrid", "C1_cylinder") if (runs_dir / n / "params.csv").exists()]
    gm = [n for n in ("B2_gauss_moment", "C3_gauss_moment") if (runs_dir / n / "params.csv").exists()]
    lam = lambda n: json.loads((runs_dir / n / "global.json").read_text(encoding="utf-8"))["params"]["lam"]["value"]
    its = lambda n: json.loads((runs_dir / n / "metrics.json").read_text(encoding="utf-8"))["n_iter_total"]
    zmed = lambda n: float(np.median([r["z_nm"] for r in RP.read_csv(runs_dir / n / "params.csv") if int(r["rod_id"]) < RP.NEW_ID0]))
    cum, x = {}, 0
    for n in cyl:
        x += its(n)
        cum[n] = x
    x = cum.get("A4_reference_plus", 0)
    for n in gm:
        x += its(n)
        cum[n] = x
    rows = {n: {"lam": lam(n), "z_median_nm": zmed(n), "iter_cum": cum[n]} for n in cyl + gm}
    L = np.array([r["lam"] for r in rows.values()])
    Z = np.array([r["z_median_nm"] for r in rows.values()])
    q = float(np.sum(L * Z) / np.sum(L * L))
    label = {"A1_baseline": "A1", "A1_continued": "A1 fortg.", "A4_reference_plus": "A4", "B4_hybrid": "B4 (= Zylinder)",
             "C1_cylinder": "C1", "B2_gauss_moment": "B2 Momente", "C3_gauss_moment": "C3"}
    with PL.style():
        fig, axs = plt.subplots(1, 2, figsize=(PL.WIDTH["full"], 2.6), gridspec_kw={"wspace": 0.28})
        a = axs[0]
        a.axhline(lam_start, color="0.6", lw=0.6, ls=(0, (3, 2)))
        a.text(0.3, lam_start - 0.05, "Startwert λ", fontsize=6, color="0.4", va="top", transform=a.get_yaxis_transform())
        a.plot([0] + [cum[n] for n in cyl], [lam_start] + [lam(n) for n in cyl], "-o", color=PL.SINGLE[0], ms=3, lw=0.9, label="Zylinder")
        if gm:
            a.plot([cum["A4_reference_plus"]] + [cum[n] for n in gm], [lam("A4_reference_plus")] + [lam(n) for n in gm], "-s",
                   color=PL.CAT_B[0], ms=3, lw=0.9, label="gauss_moment")
        off = {"B2_gauss_moment": (-5, -6), "A1_baseline": (-4, -10)}
        for n in cyl + gm:
            a.annotate(label[n], (cum[n], lam(n)), textcoords="offset points", xytext=off.get(n, (5, 3)), fontsize=5.5,
                       ha="right" if n == "B2_gauss_moment" else "left")
        a.set_xlim(-0.03 * max(cum.values()), 1.16 * max(cum.values()))
        a.set_xlabel("L-BFGS-Iterationen (kumuliert)")
        a.set_ylabel("λ (nm)")
        a.legend(frameon=False, fontsize=6, loc="lower left")
        b = axs[1]
        ll = np.linspace(0.95 * L.min(), 1.05 * max(L.max(), lam_start), 10)
        b.plot(ll, q * ll, color="0.6", lw=0.6, ls=(0, (3, 2)))
        b.text(0.05, 0.9, f"z = {q:.2f} λ".replace(".", ","), fontsize=6, color="0.4", transform=b.transAxes)
        for n, r in rows.items():
            g_ = "gauss" in n
            b.plot(r["lam"], r["z_median_nm"], "s" if g_ else "o", color=PL.CAT_B[0] if g_ else PL.SINGLE[0], ms=3)
            b.annotate(label[n], (r["lam"], r["z_median_nm"]), textcoords="offset points",
                       xytext={"B2_gauss_moment": (-22, 4)}.get(n, (5, -7)), fontsize=5.5)
        b.set_xlabel("λ (nm)")
        b.set_ylabel("Median z (nm)")
        for ax_, lab in zip(axs, "AB"):
            PL.panel_label(ax_, lab, x=-0.22, y=1.1)
        PL.save(fig, Path(out_png))
        plt.close("all")
    return {"runs": rows, "z_over_lambda": q}
