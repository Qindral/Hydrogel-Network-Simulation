"""
Simplification of the rod renderer and refit with additional rods on image 013 (user plan of 2026-11-24 with the
"Programmierauftrag", docs/task_rod_renderer_simplification.md; user: "wende nur auf dem sem013 an"). Whole image with the
automatically detected fibrils, on the GPU (user, 2026-11-25; ROD_LINES, ROD_BIN, ROD_DEVICE; recon/rod_protocol.py).

Runs from the file, no console arguments. Output: config.ROD_OUT (never into the repository):
  runs/<name>/          one run per YAML config (config.yaml, params.csv, global.json, metrics.json, decisions.jsonl/.md, state.pkl,
                        history.npz, figures/); each run is executed in its own spawned process, one after the other (run time and
                        peak memory per run, the GPU is not shared)
  compare/<a>__vs__<b>/ comparison of two runs (recon/rod_compare.py, also scripts/reconstruction/rod_renderer_compare.py)
  B1_profile/           profile compression (no fit)
  lambda_drift.png      decay length lambda along the chained runs and median z against lambda
  decisions.jsonl/.md   decisions of the protocol (choice of the depth treatment, of the model, hybrid), summary.json
A run whose params.csv exists is reused (delete its folder to recompute).

Sequence (plan phases):
  A1_baseline         status-quo cylinder fit (recipe of sem_rod_calibration_iter1) on the whole image with the automatic lines
                      (A2 inventory inside: rho, z sd, rods at z = 0, parameters at bounds, correlations)
  A1_continued        control: the status-quo model refitted from A1_baseline with the same recipe (A1 ends at the iteration limit)
  A3a_abs, A3b_free_asym   depth treatment instead of clamp(z, min = 0), started from A1_baseline
  A4_reference_plus   Referenz+: A3 choice + sigma per node + softplus + stable alpha, started from A1_baseline
  B1                  profile compression of Referenz+ (Gaussian fits to the cylinder cross profiles, plan formulas)
  B2_gauss_moment, B2_gauss_empirical   simplified renderers started from Referenz+
  B3/B4               Δz per rod against Referenz+, criterion |Δz| <= max(ROD_DZ_LIMIT_NM, z sd); hybrid run if it fails
  C1_<model>          refit loop with the chosen model (C2 controls inside); C3 the same loop with the other model family
"""

# Workflow: SEM reconstruction, renderer comparison on image 013.
# Run from file: scripts/reconstruction/rod_renderer_simplification.py (no command-line arguments).
from __future__ import annotations

import json
import math
import multiprocessing as mp
import sys
import time
from pathlib import Path

import numpy as np
import yaml

from hydrosim import config as C
from hydrosim.recon import rod_protocol as RP

sys.stdout.reconfigure(encoding="utf-8")
OUT = C.ROD_OUT
RUNS = OUT / "runs"
CMP = OUT / "compare"


def log(msg):
    line = f"[{time.strftime('%H:%M:%S')}] {msg}"
    print(line, flush=True)
    with open(OUT / "run_log.txt", "a", encoding="utf-8") as fh:
        fh.write(line + "\n")


def run_config(name, step, init, model="cylinder", depth="clamp", sigma_per_node=False, positive="exp", stable_alpha=False,
               refit=False):
    return {"run_name": name, "step": step, "image": str(C.ROD_IMAGE),
            "roi": {"region": "whole image", "bin": int(C.ROD_BIN), "lines": C.ROD_LINES, "line_file": str(RP.line_file(C.ROD_IMAGE)),
                    "min_length_nm": C.RECON_FULL_MIN_LENGTH_NM},
            "pixel_size_nm": C.RECON_PIXEL_NM * C.ROD_BIN, "device": C.ROD_DEVICE, "seed": C.ROD_SEED, "threads": C.ROD_THREADS,
            "init": init,
            "optimizer": dict(C.ROD_OPTIMIZER),
            "renderer": {"model": model, "depth": depth, "sigma_per_node": sigma_per_node, "n_nodes": C.RECON_QUAD_NODES,
                         "beta": C.ROD_BETA, "positive": positive, "stable_alpha": stable_alpha,
                         "hybrid_rho_threshold": C.ROD_HYBRID_RHO, "z_att_nm": None},
            "thresholds": {"dz_limit_nm": C.ROD_DZ_LIMIT_NM, "add_rod_min_dbic": C.ROD_REFIT["add_rod_min_dbic"],
                           "add_rod_min_contrast": C.ROD_REFIT["add_rod_min_contrast"]},
            "refit": {"enabled": refit, **C.ROD_REFIT},
            "out_dir": str(RUNS / name)}


def run(*cfgs):
    """Runs the configs one after the other, each in its own spawned process (run time and peak memory per run, the GPU is not
    shared); returns their metrics (one dict for one config)."""
    ms = []
    for cfg in cfgs:
        d = Path(cfg["out_dir"])
        if not ((d / "params.csv").exists() and (d / "metrics.json").exists()):
            d.mkdir(parents=True, exist_ok=True)
            path = d / "config.yaml"
            path.write_text(yaml.safe_dump(cfg, sort_keys=False, allow_unicode=True), encoding="utf-8")
            log(f"{cfg['run_name']}: Start ({cfg['renderer']['model']}, depth {cfg['renderer']['depth']}, "
                f"init {Path(str(cfg['init'])).name}, {cfg['device']})")
            p = mp.get_context("spawn").Process(target=RP.execute, args=(str(path),))
            p.start()
            p.join()
            if p.exitcode != 0:
                raise RuntimeError(f"run {cfg['run_name']} failed (exit code {p.exitcode})")
        else:
            log(f"{cfg['run_name']}: vorhanden, wird gelesen")
        m = json.loads((d / "metrics.json").read_text(encoding="utf-8"))
        log(f"{cfg['run_name']}: F = {m['F']:.1f}, {m['n_iter_total']} Iterationen, {m['total_time_s']:.0f} s, "
            f"GPU-Speicher {m['gpu_peak_memory_mb']:.0f} MB")
        ms.append(m)
    return ms[0] if len(ms) == 1 else ms


def criterion(a, b, limit):
    """Δz per rod of run b against run a (common rods) and the plan's criterion |Δz| <= max(limit, z sd of a)."""
    pa = {r["rod_id"]: r for r in RP.read_csv(RUNS / a / "params.csv")}
    pb = {r["rod_id"]: r for r in RP.read_csv(RUNS / b / "params.csv")}
    ids = sorted(set(pa) & set(pb))
    dz = np.array([pb[i]["z_nm"] - pa[i]["z_nm"] for i in ids])
    lim = np.array([max(limit, pa[i]["z_sd_nm"]) for i in ids])
    over = [i for i, d, l in zip(ids, dz, lim) if abs(d) > l]
    return {"n": len(ids), "max_abs_dz_nm": float(np.abs(dz).max()), "rms_dz_nm": float(np.sqrt(np.mean(dz ** 2))),
            "n_over": len(over), "over": over, "passed": len(over) == 0}


def compute(dlog):
    OUT.mkdir(parents=True, exist_ok=True)
    RUNS.mkdir(exist_ok=True)
    done = {}
    # A1: status quo on the whole image
    done["A1_baseline"] = run(run_config("A1_baseline", "A1", "status_quo_start"))
    a1 = str(RUNS / "A1_baseline")
    # A3: depth treatment
    done["A3a_abs"], done["A3b_free_asym"] = run(run_config("A3a_abs", "A3", a1, depth="abs"),
                                                 run_config("A3b_free_asym", "A3", a1, depth="free_asym"))
    # control: the unchanged status-quo model started from A1_baseline with the same recipe (the joint step of A1 stops at the
    # iteration limit, so every run started from A1 keeps lowering F; A3/A4 are compared with this control, not with A1 itself)
    done["A1_continued"] = run(run_config("A1_continued", "A1", a1))
    dlog.add("A1", "Kontrolle", "Status-quo-Modell aus A1_baseline mit demselben Rezept weitergefittet (A1 endet an der "
             "Iterationsgrenze des gemeinsamen Schritts); A3/A4 werden gegen diesen Lauf verglichen",
             {"F_A1": done["A1_baseline"]["F"], "F_A1_continued": done["A1_continued"]["F"]})
    n_bins = done["A3a_abs"]["n_bins"]
    d_bic = 2 * (done["A3a_abs"]["F"] - done["A3b_free_asym"]["F"]) - math.log(n_bins)
    depth = "free_asym" if d_bic > 0 else "abs"
    dlog.add("A3", "Wahl der Tiefenbehandlung", "free_asym nur, wenn das zusätzliche k unterhalb der Referenz den BIC verbessert "
             "(2 ΔF > ln N_bins); sonst Variante a (abs, symmetrischer Defokus)",
             {"F_abs": done["A3a_abs"]["F"], "F_free_asym": done["A3b_free_asym"]["F"], "dBIC": d_bic, "gewählt": depth})
    # A4: Referenz+
    done["A4_reference_plus"] = run(run_config("A4_reference_plus", "A4", a1, depth=depth, sigma_per_node=True, positive="softplus",
                                               stable_alpha=True))
    ref = str(RUNS / "A4_reference_plus")
    kw = dict(depth=depth, sigma_per_node=True, positive="softplus", stable_alpha=True)
    # B2
    done["B2_gauss_moment"] = run(run_config("B2_gauss_moment", "B2", ref, model="gauss_moment", **kw))
    done["B2_gauss_empirical"] = run(run_config("B2_gauss_empirical", "B2", ref, model="gauss_empirical", **kw))
    # B3 / B4
    crit = {k: criterion("A4_reference_plus", k, C.ROD_DZ_LIMIT_NM) for k in ("B2_gauss_moment", "B2_gauss_empirical")}
    for k, c in crit.items():
        dlog.add("B3", "Kriterium", f"{k} gegen Referenz+: |Δz| <= max({C.ROD_DZ_LIMIT_NM} nm, z-Unsicherheit) für alle Rods",
                 {kk: v for kk, v in c.items() if kk != "over"} | {"Rods_über_Grenze": c["over"]})
    if crit["B2_gauss_moment"]["passed"]:
        chosen = "B2_gauss_moment"
        why = "gauss_moment erfüllt das Kriterium (behält r und beta)"
    elif crit["B2_gauss_empirical"]["passed"]:
        chosen = "B2_gauss_empirical"
        why = "nur gauss_empirical erfüllt das Kriterium"
    else:
        done["B4_hybrid"] = run(run_config("B4_hybrid", "B4", ref, model="hybrid", **kw))
        crit["B4_hybrid"] = criterion("A4_reference_plus", "B4_hybrid", C.ROD_DZ_LIMIT_NM)
        chosen = "B4_hybrid" if crit["B4_hybrid"]["passed"] else "A4_reference_plus"
        why = "kein vereinfachtes Modell erfüllt das Kriterium; Hybrid " + ("erfüllt es" if crit["B4_hybrid"]["passed"]
                                                                            else "auch nicht, Referenz+ bleibt")
    dlog.add("B4", "Modellentscheidung", why, {"gewählt": chosen})
    cfg_chosen = yaml.safe_load((RUNS / chosen / "config.yaml").read_text(encoding="utf-8"))["renderer"]
    c1 = f"C1_{cfg_chosen['model']}"
    done[c1] = run(run_config(c1, "C1", str(RUNS / chosen), model=cfg_chosen["model"], refit=True, **kw))
    runs_c, c3_init = [c1], None
    if C.ROD_RUN_C3:
        # cross-check with the other model family: Referenz+ (cylinder) when a simplified model was chosen, otherwise gauss_moment
        if cfg_chosen["model"] in ("gauss_moment", "gauss_empirical"):
            c3, c3_init, c3_model = "C3_cylinder", "A4_reference_plus", "cylinder"
        else:
            c3, c3_init, c3_model = "C3_gauss_moment", "B2_gauss_moment", "gauss_moment"
        done[c3] = run(run_config(c3, "C3", str(RUNS / c3_init), model=c3_model, refit=True, **kw))
        runs_c.append(c3)
        dlog.add("C3", "Gegenprobe", f"dieselbe Schleife mit {c3_model} (Start {c3_init})", {"Lauf": c3})
    return {"done": done, "chosen": chosen, "depth": depth, "criterion": crit, "phase_C_runs": runs_c, "c1_init": chosen,
            "c3_init": c3_init}


def comparisons(res):
    pairs = [("A1_baseline", "A1_continued"), ("A1_continued", "A3a_abs"), ("A1_continued", "A3b_free_asym"),
             ("A1_continued", "A4_reference_plus"),
             ("A4_reference_plus", "B2_gauss_moment"), ("A4_reference_plus", "B2_gauss_empirical")]
    if (RUNS / "B4_hybrid" / "params.csv").exists():
        pairs.append(("A4_reference_plus", "B4_hybrid"))
        pairs.append(("B4_hybrid", "B2_gauss_moment"))   # equal fit effort from A4 (B4 = cylinder where rho > ROD_HYBRID_RHO)
    c1 = res["phase_C_runs"][0]
    pairs.append((res["c1_init"], c1))
    if len(res["phase_C_runs"]) > 1:
        c3 = res["phase_C_runs"][1]
        pairs += [(res["c3_init"], c3), (c1, c3)]
    return pairs


def main():
    from hydrosim.recon import rod_compare as RC
    OUT.mkdir(parents=True, exist_ok=True)
    dlog = RP.DecisionLog(OUT, echo=log)
    log(f"Rod-Renderer-Vereinfachung auf Bild 013 (ganzes Bild, automatische Fibrillen, {C.ROD_DEVICE}), Ausgabe {OUT}")
    res = compute(dlog)
    for d in sorted(RUNS.iterdir()):
        if (d / "state.pkl").exists() and not (d / "figures" / "residual.png").exists():
            RC.run_figures(d)
    RC.profile_compression(RUNS / "A4_reference_plus", OUT / "B1_profile", dlog)
    summaries = {}
    for a, b in comparisons(res):
        summaries[f"{a}__vs__{b}"] = RC.compare(RUNS / a, RUNS / b, CMP / f"{a}__vs__{b}", C.ROD_DZ_LIMIT_NM, C.ROD_K_SELECT, C.ROD_SEED)
        log(f"Vergleich {a} / {b}: max |Δz| = {summaries[f'{a}__vs__{b}']['max_abs_dz_nm']:.3f} nm")
    RC.phase_c_report(RUNS, res["phase_C_runs"], OUT / "C_overview", dlog)
    drift = RC.lambda_drift(RUNS, OUT / "lambda_drift.png", C.RECON_LAMBDA_NM)
    dlog.add("Übersicht", "lambda-Drift", "Abklinglänge lambda entlang der verketteten Läufe; Median z / lambda", 
             {"z_over_lambda": drift["z_over_lambda"], **{k: v["lam"] for k, v in drift["runs"].items()}}, figure="lambda_drift.png")
    dlog.write_md("Entscheidungsprotokoll des Gesamtablaufs (Bild 013, ganzes Bild)")
    (OUT / "summary.json").write_text(json.dumps(RP.jsonable({**res, "comparisons": summaries}), indent=1, ensure_ascii=False),
                                      encoding="utf-8")
    log("fertig")


if __name__ == "__main__":
    main()
