"""
Complete run on the calibrated cube (user, 2026-10-13): geometric cross-sections in x, y and z (pore = outside the
fibrils, no SEM grey image, no thresholds) -> HyPoPy local thickness and EDM pore size; comparison with the 3D pore
size of the volume (largest inscribed sphere, throat); SPT-like diffusion of the six DLS particle sizes evaluated with
the measured-data pipeline (hydrosim/spt.py): D and anomalous exponent, with and without the measured localisation error.
Reads the cube caches of cube_measured.py; output OUTPUT_ROOT/<CUBE_STATE>/complete_run.
"""
from __future__ import annotations

import json
import pickle
import sys
import time
import warnings
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from hydrosim import config as C  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
warnings.filterwarnings("ignore")
OUT = C.OUTPUT_ROOT / C.CUBE_STATE / "complete_run"


def cache(stage):
    with open(C.CACHE_DIR / f"cube_{C.CUBE_STATE}_{stage}.pkl", "rb") as fh:
        return pickle.load(fh)


def cross_sections(F, h, positions=C.CUT_POSITIONS_NM, verbose=True):
    from hydrosim import hypopy_bridge as hb
    LT = hb.batch_unthresholded.lt
    px_um = h / 1000.0
    rows, examples = [], {}
    for ax, name in enumerate("xyz"):
        for pos in positions:
            i = int(round(pos / h)) % F.shape[ax]
            pore = np.take(F, i, axis=ax) > 0
            lt_mean, lt_median = LT.summary(LT.local_thickness(pore), pore, px_um)
            stats = hb.Analysis_neu._compute_pore_stats(pore.astype(np.uint8), pore.astype(np.uint8), 1.0 / px_um)
            rows.append({"axis": name, "position_nm": pos, "pore_fraction": float(pore.mean()), "lt_mean_nm": lt_mean,
                         "lt_median_nm": lt_median, "edm_nm": stats["expectation_value_um"] * 1000.0})
            if pos == positions[len(positions) // 2]:
                examples[name] = pore
            if verbose:
                print(f"  cut {name} = {pos:g} nm: pore {pore.mean():.3f}, LT {lt_mean:.1f} nm, EDM {rows[-1]['edm_nm']:.1f} nm", flush=True)
    return rows, examples


def spt_runs(F, h, box, phi):
    from hydrosim import diffusion, spt
    sys.path.insert(0, str(C.HYDRO_ANALYSIS_ROOT))
    from hydro_analysis.core.io import get_dls_labels, get_dls_reference_maps, get_dls_sizes
    maps, sizes, labels = get_dls_reference_maps(), get_dls_sizes(), get_dls_labels()
    meas = pickle.load(open(C.SPT_RESULT_FILE, "rb"))
    rows = []
    for nominal in sorted(sizes):
        d = float(sizes[nominal])
        D0 = maps["dls_D_um2_per_s"][nominal] * 1e6                  # nm^2/s
        f_h = float(np.squeeze(diffusion.brinkman_factor(d, phi, 0.5 * C.CUBE_D_MEAN_NM)[0]))
        acc = float(np.mean(F > 0.5 * d))
        m = (meas.get(nominal) or {}).get("fit_results_MSD") or {}
        row = {"nominal_nm": nominal, "label_nm": labels[nominal], "diameter_nm": d, "D0_um2_s": D0 * 1e-6, "F_hydro": f_h,
               "accessible_fraction": acc,
               "measured": {k: m.get(k) for k in ("D_um2_per_s", "D_error", "exponent", "exponent_error", "sigma_loc_nm")} if m else None}
        if acc == 0.0 or F.max() <= 0.5 * d + 2 * C.BD_SIGMA_NM:
            row["status"] = "no room for the sphere in the network"
            print(f"  {labels[nominal]} nm: no accessible position", flush=True)
            rows.append(row)
            continue
        t0 = time.time()
        try:
            disp, info = spt.simulate_tracks(F, h, box, d, D0, f_h, C.SPT_FPS, C.SPT_SIM_FRAMES, C.SPT_SIM_PARTICLES,
                                             seed=int(nominal))
        except RuntimeError as e:
            row["status"] = f"placement failed: {e}"
            print(f"  {labels[nominal]} nm: {row['status']}", flush=True)
            rows.append(row)
            continue
        row.update(info)
        row["sim"] = spt.analyse(spt.tracks_dataframe(disp, C.SPT_MPP_UM), C.SPT_MPP_UM, C.SPT_FPS)
        if m and m.get("sigma_loc_nm") and np.isfinite(m["sigma_loc_nm"]):
            row["sim_with_loc"] = spt.analyse(spt.tracks_dataframe(disp, C.SPT_MPP_UM, loc_sd_nm=m["sigma_loc_nm"], seed=1),
                                              C.SPT_MPP_UM, C.SPT_FPS)
        row["rms_displacement_last_frame_nm"] = float(np.sqrt(np.mean(np.sum(disp[-1].astype(np.float64) ** 2, axis=1))))
        row["status"] = "simulated"
        row["minutes"] = (time.time() - t0) / 60
        s = row["sim"]
        extra = ""
        if "sim_with_loc" in row:
            extra = f"; with loc. error: D {row['sim_with_loc']['D_um2_per_s']:.4g}, alpha {row['sim_with_loc']['exponent']:.3f}"
        print(f"  {labels[nominal]} nm: D {s['D_um2_per_s']:.4g} um^2/s (D/D0 {s['D_um2_per_s'] / row['D0_um2_s']:.4f}), "
              f"alpha {s['exponent']:.3f}; rms {row['rms_displacement_last_frame_nm']:.0f} nm after {C.SPT_SIM_FRAMES - 1} frames"
              + extra + f" ({row['minutes']:.1f} min)", flush=True)
        rows.append(row)
    return rows


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    net, F, geo = cache("network"), cache("field"), cache("geometry")
    h = C.FIELD_H_NM
    print("cross-sections", flush=True)
    cuts, examples = cross_sections(F, h)
    np.savez_compressed(OUT / "cross_sections_examples.npz", **examples)
    print("SPT-like diffusion", flush=True)
    spt_rows = spt_runs(F, h, net.box, net.stats["phi measured"])
    g = geo["geometry"]
    lt = np.array([r["lt_mean_nm"] for r in cuts])
    edm = np.array([r["edm_nm"] for r in cuts])
    summary = {"cube": {"phi": net.stats["phi measured"], "Lp_nm": C.CUBE_PERSISTENCE_NM, "d_nm": C.CUBE_D_MEAN_NM, "L_nm": C.CUBE_L_NM},
               "cuts": cuts,
               "cuts_summary": {"lt_mean_nm": [float(lt.mean()), float(lt.std(ddof=1))], "edm_nm": [float(edm.mean()), float(edm.std(ddof=1))],
                                "pore_fraction": float(np.mean([r["pore_fraction"] for r in cuts]))},
               "volume": {k: g[k] for k in ("cavity_lt_mean_nm", "cavity_lt_median_nm", "cavity_lt_p90_nm", "throat_diameter_mean_nm",
                                            "largest_sphere_diameter_nm")},
               "lt_hist": [geo["lt_hist"][0].tolist(), geo["lt_hist"][1].tolist()], "spt": spt_rows}
    (OUT / "complete_run.json").write_text(json.dumps(summary, indent=1, default=float), encoding="utf-8")
    print(f"cuts: LT {lt.mean():.1f} +- {lt.std(ddof=1):.1f} nm, EDM {edm.mean():.1f} nm; volume: cavity {g['cavity_lt_mean_nm']:.1f} nm, "
          f"throat {g['throat_diameter_mean_nm']:.1f} nm")
    print("done", OUT, flush=True)


if __name__ == "__main__":
    main()
