"""
Calibration of the network generator against the measured 20 mg/mL images (user, 2026-10-12: volume fraction as
the dry measured sample, contact rules may change for more contacts and connected ends; visible depth 85 nm;
HyPoPy thresholds by the rule through pores / first fibril layer).

Every point of CUBE_CAL_POINTS (phi, adhesion gap, Lp, contour length[, seed]): periodic block CUBE_CAL_BOX_NM
(first round: cube CUBE_L_NM, results in CUBE_CAL_OUT, the block in CUBE_CAL_OUT/block) -> synthetic SEM
image with the renderer of image 013 -> the same reconstruction as the measured images -> network statistics
(report_batch.network_statistics), truth check, HyPoPy by the rule with the true axes and with the
reconstructed axes. The measured images get HyPoPy by the rule with their reconstructed axes, so that the
comparison uses the same rule and the same detection on both sides.

Score: sqrt(mean z^2) over CUBE_CAL_TARGETS, z = (sim - mean) / sd of the 7 BSE 20 mg images.
Runs from the file; caches and results in CUBE_CAL_OUT (never in the repository).
"""

# Workflow: Network generation, calibration and multi-stage cube workflows.
# Run from file: scripts/networks/cube_calibration.py (no command-line arguments).
# Model parameters and result/cache locations remain in hydrosim.config.
from __future__ import annotations

import json
import pickle
import sys
import time
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from hydrosim import config as C  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
warnings.filterwarnings("ignore")

REF = "20mg_50nm_500kx_013"
OUT = C.CUBE_CAL_OUT / f"block_D{C.SEM_VISIBLE_DEPTH_NM:g}"
LOG = []


def log(msg):
    line = f"[{time.strftime('%H:%M:%S')}] {msg}"
    print(line, flush=True)
    LOG.append(line)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "run_log.txt").write_text("\n".join(LOG) + "\n", encoding="utf-8")


def measured_images():
    m = json.loads((C.RECON_BATCH_OUT / "network_statistics_20mg.json").read_text(encoding="utf-8"))
    return {k: v for k, v in m.items() if v["signal"] == "BSE" and v["pixel_nm"] < 1}


def hypopy_keys(h, prefix):
    keys = ("low", "high", "iou_lose", "iou_restriktiv", "Porenanteil_lose", "Porenanteil_restriktiv",
            "lt_mean_lose_nm", "lt_mean_restriktiv_nm", "edm_lose_nm", "edm_restriktiv_nm",
            "rule_pore_fraction_lose", "rule_pore_fraction_restriktiv")
    return {f"{prefix}{k}": h.get(k) for k in keys}


def measured_rule():
    """HyPoPy by the rule on the measured images (reconstructed axes), cached."""
    path = OUT / "measured_hypopy_rule.json"
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    from hydrosim.recon import pipeline
    from hydrosim.recon.report_batch import rod_depth_lines
    from hydrosim.segmentation import hypopy_by_rule, reconstructed_rule_depths
    res = {}
    for name in measured_images():
        img, meta = pipeline.load_image(C.RECON_BATCH_IN / f"{name}.tif")
        rl, s = rod_depth_lines(C.RECON_BATCH_OUT / name)
        thr, first = reconstructed_rule_depths(s)
        h = hypopy_by_rule(img, [(v, d) for v, d, _ in rl], s["pixel_nm"], through_nm=thr, first_nm=first, shapes=False)
        res[name] = hypopy_keys(h, "")
        log(f"  gemessen {name}: Schwellen lose {h['low']:.0f} / restriktiv {h['high']:.0f} (IoU {h['iou_lose']:.2f} / "
            f"{h['iou_restriktiv']:.2f}), HyPoPy lt lose {h['lt_mean_lose_nm']:.1f} nm, restriktiv {h['lt_mean_restriktiv_nm']:.1f} nm")
    path.write_text(json.dumps(res, indent=1, default=float), encoding="utf-8")
    return res


def point_name(pt):
    phi, gap, lp, lc = pt[:4]
    return f"phi{phi:.3f}_adh{gap:g}_Lp{lp:g}_Lc{lc:g}" + (f"_s{pt[4]}" if len(pt) > 4 else "")


def run_point(pt):
    from hydrosim.network import NetworkParams, build_network
    from hydrosim.recon import pipeline, synthetic as SY, truthcheck
    from hydrosim.recon.report_batch import network_statistics, rod_depth_lines
    from hydrosim.segmentation import hypopy_by_rule, reconstructed_rule_depths
    name = point_name(pt)
    d = OUT / name
    res_path = d / "result.json"
    if res_path.exists():
        return json.loads(res_path.read_text(encoding="utf-8"))
    d.mkdir(parents=True, exist_ok=True)
    phi, gap, lp, lc = pt[:4]
    seed = pt[4] if len(pt) > 4 else C.CUBE_SEED
    t0 = time.time()
    net_path = d / "network.pkl"
    if net_path.exists():
        net = pickle.load(open(net_path, "rb"))
    else:
        p = NetworkParams(box=C.CUBE_CAL_BOX_NM, phi_target=phi, persistence_nm=lp, contour_nm=lc, d_mean_nm=C.CUBE_D_MEAN_NM,
                          d_sd_nm=C.CUBE_D_SD_NM, adhesion_gap_nm=gap, seed=seed)
        net = build_network(p, verbose=False)
        pickle.dump(net, open(net_path, "wb"))
    log(f"{name}: Netz {net.stats['fibrils']} Fibrillen, phi {net.stats['phi measured']:.4f}, "
        f"{net.stats['adhered crossings']} haftende Kreuzungen ({time.time() - t0:.0f} s)")
    sc = SY.scene(net, REF, seed=seed)
    pipeline.set_pixel_size(sc["pixel_nm"])
    rec = d / "reconstruction"
    rec.mkdir(exist_ok=True)
    np.save(d / "synthetic_sem.npy", sc["image"].astype(np.float32))
    pickle.dump({"truth": sc["truth"], "c": sc["c"], "z_top": sc["z_top"], "D_vis": sc["D_vis"], "net": {"Lp_nm": lp}},
                open(rec / "truth.pkl", "wb"))
    meta = dict(sc["meta"], file=f"synthetic_{name}")
    pipeline.run_array(sc["image"], meta, rec, log=lambda m: None)
    ns = network_statistics(d, ["reconstruction"])["reconstruction"]
    tc = truthcheck.compare(rec)
    h_true = hypopy_by_rule(sc["image"], [(t["xy_px"], t["depth"]) for t in sc["truth"]], sc["pixel_nm"], shapes=False)
    rl, srec = rod_depth_lines(rec)
    thr, first = reconstructed_rule_depths(srec)
    h_rec = hypopy_by_rule(sc["image"], [(v, dd) for v, dd, _ in rl], sc["pixel_nm"], through_nm=thr, first_nm=first, shapes=False)
    out = {"name": name, "seed": seed, "phi_target": phi, "adhesion_gap_nm": gap, "Lp_nm": lp, "contour_nm": lc,
           **{k: ns[k] for k in ns if k != "signal"}, "phi_network": net.stats["phi measured"],
           "adhered_crossings": net.stats["adhered crossings"], "recall": tc["recall"], "D_vis_rec_nm": tc["D_vis_rec_nm"],
           **hypopy_keys(h_true, "hyp_truth_"), **hypopy_keys(h_rec, "hyp_rec_"), "minutes": (time.time() - t0) / 60}
    res_path.write_text(json.dumps(out, indent=1, default=float), encoding="utf-8")
    return out


def main():
    meas = measured_images()
    ref = {k: (float(np.mean([v[k] for v in meas.values()])), float(np.std([v[k] for v in meas.values()], ddof=1)))
           for k in C.CUBE_CAL_TARGETS}
    mh = measured_rule()
    hk = ["lt_mean_lose_nm", "lt_mean_restriktiv_nm", "Porenanteil_lose", "Porenanteil_restriktiv", "low", "high"]
    href = {k: (float(np.mean([v[k] for v in mh.values()])), float(np.std([v[k] for v in mh.values()], ddof=1))) for k in hk}
    log("gemessen (Mittel ± sd): " + ", ".join(f"{k} {m:.3g} ± {s:.2g}" for k, (m, s) in {**ref, **href}.items()))
    rows = []
    for pt in C.CUBE_CAL_POINTS:
        r = run_point(pt)
        z = {k: (r[k] - ref[k][0]) / ref[k][1] for k in C.CUBE_CAL_TARGETS}
        r["score"] = float(np.sqrt(np.mean([v ** 2 for v in z.values()])))
        r.update({f"z_{k}": v for k, v in z.items()})
        rows.append(r)
        log(f"{r['name']}: Score {r['score']:.2f} | " + ", ".join(f"{k} {r[k]:.3g} (z {z[k]:+.1f})" for k in C.CUBE_CAL_TARGETS)
            + f" | HyPoPy (rekonstruierte Achsen) lose {r['hyp_rec_lt_mean_lose_nm']:.1f}, restriktiv "
              f"{r['hyp_rec_lt_mean_restriktiv_nm']:.1f} nm; (wahre Achsen) {r['hyp_truth_lt_mean_lose_nm']:.1f} / "
              f"{r['hyp_truth_lt_mean_restriktiv_nm']:.1f} nm; {r['minutes']:.0f} min")
    df = pd.DataFrame(rows).sort_values("score")
    grp = pd.DataFrame(rows).groupby(["phi_target", "adhesion_gap_nm", "Lp_nm", "contour_nm"])
    mean = grp[list(C.CUBE_CAL_TARGETS)].mean()
    mean["n_seeds"] = grp.size()
    mean["score_of_mean"] = np.sqrt(sum(((mean[k] - ref[k][0]) / ref[k][1]) ** 2 for k in C.CUBE_CAL_TARGETS) / len(C.CUBE_CAL_TARGETS))
    mean = mean.sort_values("score_of_mean")
    mean.to_csv(OUT / "calibration_by_parameters.csv")
    log("Mittel über Seeds:\n" + mean.round(3).to_string())
    df.to_csv(OUT / "calibration_points.csv", index=False)
    (OUT / "measured_reference.json").write_text(json.dumps({"targets": ref, "hypopy_rule": href}, indent=1), encoding="utf-8")
    log(f"✅ bester Punkt {df.iloc[0]['name']} (Score {df.iloc[0]['score']:.2f}); Tabelle {OUT / 'calibration_points.csv'}")


if __name__ == "__main__":
    main()
