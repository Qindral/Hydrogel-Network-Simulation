"""
Segmented crops of image 013 (E:\\Daten Promotion Sicherung\\SEM Hydrogel\\CPT\\Ausschnitte_Segmentiert, crops 1-4): how far does the
present occlusion reconstruction deviate from V1, the stäbchen renderer of iteration 1 (HTML page 01, RECON_OUT, 2026-10-12)?
(user, 2026-12-03: "prüfen, bei dem jetzigen Renderer, inwieweit diese Ausschnitte von der Version in V1 abweichen ... wo weichen sie
ab und wie viel? Sowohl die Z-Koordinate in Nanometer als auch die Lage x,y und die Genauigkeit").

V1: the 21 hand-segmented rods of page 01 (centre lines in px of the crop, depth z per point in nm; law A(z) = A0 (1 - z/D),
D = 33 nm set by the user, z = 0 at the highest centre-line point of crops 1-3), its simulated crop image (PNG of page 01, same grey
scale as the measured PNG). The page is read only; its data block is the V1 result as shown to the user.
Present: final batch fit of 013 (automatic centre lines of the whole image, joined, rigid XY translation, background >= 0;
OCC_OUT/batch/20mg_50nm_500kx_013), depth with the uniform law (occlusion_full.rank_depth, Z = OCC_UNIFORM_DEPTH_NM) and, for
comparison, z = -lam ln s; only the rod parts inside the field (tiefe_gleichverteilt_poren.networks).
x,y: distance of every V1 centre-line point to the nearest present centre line (resampled every 0.25 nm); a V1 point counts as found
when that distance is <= OCC_TUBE_RADIUS_NM. Present centre lines inside a crop farther than that from every V1 rod: found only by
the automatic detection (the hand segmentation is not complete).
z: at the found points, V1 z against the present z: median offset, least-squares slope, Spearman rho (points and rod means).
Accuracy: pixel chi2 = mean((I_SEM - I_render)^2 / var) on the crop pixels, the same var for both (detector noise a + b I of the batch,
smoothed image as in occlusion_batch.fit_image); the V1 counts are read back from its PNG through the grey mapping of the measured
PNG (least squares counts = alpha + beta g on the same pixels).
Output: OUTPUT_ROOT/Methodenteil_Bilder/vergleich_ausschnitte_v1.json and the page OUTPUT_ROOT/HTML_Seiten/30_vergleich_ausschnitte_v1.html
(template: vergleich_ausschnitte_v1_template.html).
"""
from __future__ import annotations

import base64
import io
import json
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
from scipy.stats import kendalltau, spearmanr

from hydrosim import config as C

import glocken_renderer as G
import tiefe_gleichverteilt_poren as T

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
OB = T.OB
PAGE01 = Path(C.OUTPUT_ROOT) / "HTML_Seiten" / "01_staebchen_renderer_iteration1.html"
PAGE30 = Path(C.OUTPUT_ROOT) / "HTML_Seiten" / "30_vergleich_ausschnitte_v1.html"
TEMPLATE = Path(__file__).with_name("vergleich_ausschnitte_v1_template.html")


def png(uri):
    return np.asarray(Image.open(io.BytesIO(base64.b64decode(uri.split(",", 1)[1]))).convert("L"), float)


def to_png(a):
    buf = io.BytesIO()
    Image.fromarray(np.clip(np.round(a), 0, 255).astype(np.uint8)).save(buf, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def resample(q, step=0.25):
    a = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q[:, :2], axis=0), axis=1))]
    t = np.unique(np.r_[np.arange(0, a[-1], step), a[-1]])
    return np.column_stack([np.interp(t, a, q[:, i]) for i in range(q.shape[1])])


def main(batch_dir=None, write=True, verbose=True):
    """batch_dir: batch fit to compare (default OB.OUT = 4 nm knots); write=False only returns the summary (knot comparison)."""
    B = json.loads(re.search(r"const B = (\{.*?\});\n", PAGE01.read_text(encoding="utf-8"), re.S).group(1))
    px = float(B["pixel_nm"])
    nets, (W, H) = T.networks(batch_dir)
    d013 = Path(batch_dir or OB.OUT) / T.IMAGE
    obs = np.load(d013 / "observed.npy").astype(float)
    sim = np.load(d013 / "rendered.npy").astype(float)
    path = next(p for p in OB.images() if p.stem == T.IMAGE)
    _, (a_n, b_n), _ = OB.centre_lines(path, obs, px, print)
    floor = max(0.1 * (a_n + b_n * float(np.median(obs))), 1.0)
    var = np.maximum(a_n + b_n * np.maximum(ndi.gaussian_filter(obs, 2.0), 0), floor)
    # present centre lines, resampled, with z of both laws and rod id
    pts, rid = [], []
    for k, (qu, ql) in enumerate(zip(nets["batch_uniform"], nets["batch_log"])):
        r = resample(np.column_stack([qu, ql[:, 2]]))
        pts.append(r); rid.append(np.full(len(r), k))
    P, rid = np.vstack(pts), np.concatenate(rid)                    # columns x, y, z_uniform, z_log (nm)
    tree = cKDTree(P[:, :2])
    rmax = C.OCC_TUBE_RADIUS_NM
    crops_out, allp = [], []
    for c in B["crops"]:
        ox, oy, w, h = c["origin"][0], c["origin"][1], c["w"], c["h"]
        o_c, s_c, v_c = obs[oy:oy + h, ox:ox + w], sim[oy:oy + h, ox:ox + w], var[oy:oy + h, ox:ox + w]
        g = png(c["measured"])
        ok = (g > 0) & (g < 255)
        beta, alpha = np.polyfit(g[ok], o_c[ok], 1)
        r2 = 1 - np.var(o_c[ok] - (alpha + beta * g[ok])) / np.var(o_c[ok])
        v1_counts = alpha + beta * png(c["simulated"])
        chi = {"V1": float(np.mean((o_c - v1_counts) ** 2 / v_c)), "now": float(np.mean((o_c - s_c) ** 2 / v_c))}
        # pixels near the V1 rods (within r_f)
        yy, xx = np.mgrid[0:h, 0:w]
        v1pts = np.vstack([np.asarray(r["px"], float) for r in c["rods"]])
        near = cKDTree(v1pts).query(np.column_stack([xx.ravel(), yy.ravel()]))[0].reshape(h, w) * px <= rmax
        chi_near = {"V1": float(np.mean(((o_c - v1_counts) ** 2 / v_c)[near])), "now": float(np.mean(((o_c - s_c) ** 2 / v_c)[near]))}
        rods = []
        for r in c["rods"]:
            q = np.column_stack([(np.asarray(r["px"], float) + [ox, oy]) * px, np.asarray(r["z"], float)])
            q = resample(q, 0.5)
            dist, idx = tree.query(q[:, :2])
            f = dist <= rmax
            row = {"name": r["name"], "len_nm": float(r["len"]), "found": float(f.mean()), "dxy_med_nm": float(np.median(dist)),
                   "dxy_p90_nm": float(np.percentile(dist, 90)), "z_v1_nm": float(np.mean(q[:, 2])), "z_v1_sd_nm": float(r["zsd"]) if
                   not isinstance(r["zsd"], list) else float(np.mean(r["zsd"]))}
            if f.any():
                row.update({"z_uni_nm": float(np.mean(P[idx[f], 2])), "z_log_nm": float(np.mean(P[idx[f], 3])),
                            "z_v1_found_nm": float(np.mean(q[f, 2])), "rods_now": int(len(np.unique(rid[idx[f]])))})
                allp.append(np.column_stack([q[f, 2], P[idx[f], 2], P[idx[f], 3], np.full(f.sum(), len(allp))]))
            rods.append(row)
        # present lines inside the crop and how much of them is not segmented in V1
        inside = (P[:, 0] >= ox * px) & (P[:, 0] <= (ox + w) * px) & (P[:, 1] >= oy * px) & (P[:, 1] <= (oy + h) * px)
        dv1 = cKDTree(v1pts * px + [ox * px, oy * px]).query(P[inside, :2])[0]
        extra = float(np.mean(dv1 > rmax)) if inside.any() else 0.0
        now_rods = []
        for k in np.unique(rid[inside]):
            m = inside & (rid == k)
            q = P[m]
            if len(q) >= 3:
                q = q[:: max(1, len(q) // 60)]
                now_rods.append({"px": np.round(q[:, :2] / px - [ox, oy], 2).tolist(), "z": np.round(q[:, 2], 2).tolist(),
                                 "zl": np.round(q[:, 3], 2).tolist()})
        g_now = (s_c - alpha) / beta
        crops_out.append({"id": c["id"], "role": c["role"], "w": w, "h": h, "origin": c["origin"], "measured": c["measured"],
                          "sim_v1": c["simulated"], "sim_now": to_png(g_now), "v1_rods": c["rods"], "now_rods": now_rods,
                          "chi2": chi, "chi2_near": chi_near, "grey_fit_r2": float(r2), "now_extra_fraction": extra, "table": rods,
                          "S_v1": c["S"]})
        if not verbose:
            continue
        print(c["id"], {k: round(v, 2) for k, v in chi.items()}, {k: round(v, 2) for k, v in chi_near.items()}, f"R2 grey {r2:.4f}",
              f"present lines not segmented in V1 {100 * extra:.0f} %", flush=True)
        for row in rods:
            print("   ", {k: (round(v, 2) if isinstance(v, float) else v) for k, v in row.items()})
    A = np.vstack(allp)
    rodm = np.array([[A[A[:, 3] == i, j].mean() for j in range(3)] for i in np.unique(A[:, 3])])
    st = {}
    for j, law in ((1, "uniform"), (2, "log")):
        dz = A[:, j] - A[:, 0]
        slope, icpt = np.polyfit(A[:, 0], A[:, j], 1)
        # V1 as the reference: best linear map z_now -> z_v1 (offset and scale removed), residual in V1 nm
        sl2, ic2 = np.polyfit(A[:, j], A[:, 0], 1)
        sr2, ir2 = np.polyfit(rodm[:, j], rodm[:, 0], 1)
        tau = kendalltau(rodm[:, 0], rodm[:, j])[0]
        st[law] = {"offset_median_nm": float(np.median(dz)), "abs_dev_after_offset_median_nm": float(np.median(np.abs(dz - np.median(dz)))),
                   "rms_after_offset_nm": float(np.sqrt(np.mean((dz - np.median(dz)) ** 2))), "slope": float(slope), "intercept_nm": float(icpt),
                   "spearman_points": float(spearmanr(A[:, 0], A[:, j])[0]), "spearman_rods": float(spearmanr(rodm[:, 0], rodm[:, j])[0]),
                   "rod_mean_dev_after_offset_nm": float(np.median(np.abs((rodm[:, j] - rodm[:, 0]) - np.median(rodm[:, j] - rodm[:, 0])))),
                   "rms_after_linear_points_nm": float(np.sqrt(np.mean((A[:, 0] - (sl2 * A[:, j] + ic2)) ** 2))),
                   "rms_after_linear_rods_nm": float(np.sqrt(np.mean((rodm[:, 0] - (sr2 * rodm[:, j] + ir2)) ** 2))),
                   "rod_mean_abs_after_linear_nm": float(np.median(np.abs(rodm[:, 0] - (sr2 * rodm[:, j] + ir2)))),
                   "linear_map_rods": [float(sr2), float(ir2)], "kendall_rods": float(tau),
                   "discordant_pairs_rods": float((1 - tau) / 2), "n_rods_z": int(len(rodm))}
    allrows = [r for c in crops_out for r in c["table"]]
    d_all = np.array([r["dxy_med_nm"] for r in allrows])
    summ = {"n_rods_v1": len(allrows), "found_fraction_mean": float(np.mean([r["found"] for r in allrows])),
            "rods_found_80pct": int(sum(r["found"] >= 0.8 for r in allrows)), "dxy_median_of_rod_medians_nm": float(np.median(d_all)),
            "z": st, "chi2": {c["id"]: c["chi2"] for c in crops_out}, "chi2_near": {c["id"]: c["chi2_near"] for c in crops_out},
            "uniform_depth_nm": C.OCC_UNIFORM_DEPTH_NM, "v1_D_nm": B["D"], "v1_radius_nm": B["radius_nm"]}
    if not write:
        return summ, nets
    print(json.dumps(summ, indent=1))
    out = {"summary": summ, "crops": [{k: v for k, v in c.items() if k not in ("measured", "sim_v1", "sim_now", "v1_rods", "now_rods")}
                                      for c in crops_out]}
    (G.OUT_DIR / "vergleich_ausschnitte_v1.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    data = {"px": px, "overview": B["overview"], "overview_scale": B["overview_scale"], "radius_nm": C.OCC_TUBE_RADIUS_NM,
            "v1_radius_nm": B["radius_nm"], "summary": summ, "crops": crops_out}
    html = TEMPLATE.read_text(encoding="utf-8").replace("/*__DATA__*/null", json.dumps(data, separators=(",", ":")))
    PAGE30.write_text(html, encoding="utf-8")
    print(PAGE30, f"{PAGE30.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
