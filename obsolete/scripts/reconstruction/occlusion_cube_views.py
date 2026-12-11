"""
Fibril cube seen from its six faces with the occlusion renderer, reconstructed like a measured image, and the depth law s -> z fitted
per face against the true depths (user, 2026-12-03: "Erst wird ein Stäbchenwürfel erzeugt. Dann werden von allen Seiten mit dem
Renderer Bilder gemacht. Und dann wieder rekonstruiert. Und jetzt wird sechsmal der Tiefenrenderer angepasst bis der Würfel optimal
passt. Wichtig, der Würfel wird tiefer sein als der Renderer rekonstruieren kann. Deswegen berücksichtige die nicht erkannten Stäbchen
nicht." and "Aufgabe 2: was lässt sich dadurch ableiten bzgl. Lückenfüllung").

1 cube: the calibrated 20 mg/mL cube of scripts/networks/cube_measured.py (CACHE_DIR/cube_<CUBE_STATE>_network.pkl, read only;
  periodic CUBE_L_NM = 300 nm, phi CUBE_PHI, d CUBE_D_MEAN_NM), line kinds CUBEVIEW_KINDS.
2 six views (recon/cube_views): the cube cut at each face, tiled in the image plane, fibres down to CUBEVIEW_DEPTH_MAX_NM; true
  brightness s = forward law of the depth d (CUBEVIEW_FORWARD_LAWS), knots every CUBEVIEW_TRUTH_KNOT_NM; image with the occlusion
  renderer (occlusion_full.AlphaScene, profile --profile, hard order, I_max OCC_I_MAX, background CUBEVIEW_BACKGROUND) at the pixel
  size of image 013, plus detector noise of 013 (variance a + b I, RECON_BATCH_OUT/013/cache/noise.pkl).
3 reconstruction exactly as a measured image: automatic centre lines (centerlines.extract, rods >= RECON_FULL_MIN_LENGTH_NM),
  occlusion_batch.fit_image (joins, knots, XY translation, background >= 0; same profile), rod parts inside the field.
4 truth matching: every reconstructed point (every ~1 nm) to the true fibre within CUBEVIEW_MATCH_NM and CUBEVIEW_MATCH_ANGLE_DEG;
  unmatched points and true fibres that were not detected are left out of the depth fit (user). Detection probability p(d) of the
  true fibre length per depth.
5 depth law per face (six fits) on the matched points: log law z = a - lam ln s, rank law z = a + Z (1 - F(s)) (F of the s of that
  face), best monotone law (isotonic, lower bound) and the exact inverse of the forward law; leave-one-face-out: the law fitted on 5
  faces applied to the 6th. Compared with the measured 013 the distribution F(s) (Kolmogorov distance).
6 gap filling (Aufgabe 2): (a) points under a brighter reconstructed rod (hidden spans): z error, and s interpolated across the span
  extended by CUBEVIEW_HIDDEN_EXT_NM; (b) gaps between rod ends: pairs of ends up to CUBEVIEW_JOIN_MAX_GAP_NM, same true fibre or not,
  precision / recall of gap / angle rules, cause of the true gaps (under a crossing or dark); (c) missing fibre length per depth.
Output: CUBEVIEW_OUT/<profile>_<law>/<face>/ (view.npz, fit.npz, bild.png), CUBEVIEW_OUT/<profile>_<law>/ergebnis.json, figures,
and the page OUTPUT_ROOT/HTML_Seiten/32_wuerfel_sechs_seiten.html (local copy, user 2026-10-13).
Run:  .venv\\Scripts\\python.exe scripts\\reconstruction\\occlusion_cube_views.py [--profile alpha|v1] [--law exp stretched]
      [--faces +z -z ...] [--analyse-only]
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import math
import pickle
import sys
import time
from pathlib import Path

import numpy as np
import torch
from scipy import ndimage as ndi
from scipy.spatial import cKDTree

from hydrosim import config as C
from hydrosim.recon import cube_views as CV
from hydrosim.recon import occlusion_full as OF
from hydrosim.recon import pipeline as PP

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
_spec = importlib.util.spec_from_file_location("occlusion_batch", Path(__file__).with_name("occlusion_batch.py"))
OB = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(OB)

REF = "20mg_50nm_500kx_013"
PX = 0.539583                                     # pixel size of image 013 (nm), as the batch reads it from the TIFF


def forward_s(d, law):
    d = np.asarray(d, float)
    if law["kind"] == "exp":
        return np.clip(np.exp(-(d - law["a_nm"]) / law["lam_nm"]), 0.0, 1.0)
    return np.exp(-(np.maximum(d, 0.0) / law["z0_nm"]) ** law["beta"])


def inverse_z(s, law):
    s = np.clip(np.asarray(s, float), 1e-12, 1.0)
    if law["kind"] == "exp":
        return law["a_nm"] - law["lam_nm"] * np.log(s)
    return law["z0_nm"] * (-np.log(s)) ** (1.0 / law["beta"])


def cube_pieces():
    net = pickle.load(open(Path(C.CACHE_DIR) / f"cube_{C.CUBE_STATE}_network.pkl", "rb"))
    L = float(net.box[0])
    lines = [l for l, k in zip(net.lines, net.kinds) if k in C.CUBEVIEW_KINDS]
    return CV.split_periodic(lines, L, 0.5), L, net


def noise_013():
    a, b = pickle.load(open(Path(C.RECON_BATCH_OUT) / REF / "cache" / "noise.pkl", "rb"))
    return float(a), float(b)


def render_view(vp, W, law, profile, dev):
    """Forward image of one view (mean counts) and the map of the piece on top at every pixel (-1: none): the entry with the largest
    visible weight alpha T_before of the hard over-composition, if >= 0.5."""
    n = int(round(W / PX))
    lines_px, s_k = [], []
    for q, _ in vp:
        a = CV.arc_xy(q)
        nk = max(2, int(round(a[-1] / C.CUBEVIEW_TRUTH_KNOT_NM)) + 1)
        lines_px.append(q[:, :2] / PX)
        s_k.append(forward_s(np.interp(np.linspace(0, a[-1], nk), a, q[:, 2]), law))
    knots = [len(s) for s in s_k]
    sc = OF.AlphaScene((n, n), lines_px, PX, C.OCC_SIGMA_LAW, C.OCC_ALPHA_ONSET, C.OCC_ALPHA_RAMP_NM, C.OCC_SAMPLE_NM,
                       C.RECON_KNOTS_BY_LENGTH_NM, C.OCC_BG_SPACING_NM, dev, knots=knots, profile=profile,
                       v1_sigma_nm=C.OCC_V1_SIGMA_NM, v1_reach_sigma=C.OCC_V1_REACH_SIGMA)
    t = lambda x: torch.as_tensor(x, dtype=OF.DT, device=sc.device)
    with torch.no_grad():
        sk = t(np.concatenate(s_k))
        img = sc.render_alpha(sk, t(np.full(sc.bg_shape, C.CUBEVIEW_BACKGROUND)), C.OCC_I_MAX)
        s, c, a = sc.terms(sk, C.OCC_I_MAX)
        lt = torch.log(torch.clamp(1.0 - a, min=OF.LOG_FLOOR))
        idx = torch.argsort(sc.pix.to(OF.DT) + 0.5 * (1.0 - s), stable=True)
        ps, ls = sc.pix[idx], lt[idx]
        cs = torch.cumsum(ls, 0) - ls
        start = torch.ones_like(ps, dtype=torch.bool)
        start[1:] = ps[1:] != ps[:-1]
        gid = torch.cumsum(start.to(torch.int64), 0) - 1
        vis = torch.empty_like(lt)
        vis[idx] = torch.exp(cs - cs[start][gid])
        vis = (a * vis).cpu().numpy()
    pix, rod = sc.pix.cpu().numpy(), sc.rod.cpu().numpy()
    o = np.lexsort((-vis, pix))
    first = np.r_[True, pix[o][1:] != pix[o][:-1]]
    top = np.full(n * n, -1, np.int32)
    win = o[first]
    top[pix[win]] = np.where(vis[win] >= 0.5, rod[win], -1)
    return img.cpu().numpy().reshape(n, n), top.reshape(n, n)


def reconstruct(obs, noise, profile, dev, log):
    from hydrosim.recon import centerlines as CL
    from hydrosim.recon.renderer import Noise
    a, b = noise
    PP.set_pixel_size(PX)
    raw, _ = CL.extract(obs, Noise(a, b, floor=max(0.1 * (a + b * float(np.median(obs))), 1.0)), log=lambda *_: None)
    lines = [np.asarray(v, float) for v in raw
             if np.sum(np.hypot(*np.diff(np.asarray(v, float), axis=0).T)) * PX >= C.RECON_FULL_MIN_LENGTH_NM]
    R = OB.fit_image(obs, lines, PX, noise, dev, log, profile=profile)
    return lines, R


def rec_points(rods, W):
    """Reconstructed points inside the field: x, y, s, rod, tangent, arc (nm)."""
    X, Y, S, ROD, TG, ARC = [], [], [], [], [], []
    for k, r in enumerate(OB.in_field(rods, W, W)):
        q = np.column_stack([r["x_nm"], r["y_nm"], r["s"]])
        X.append(q[:, 0]); Y.append(q[:, 1]); S.append(q[:, 2]); ROD.append(np.full(len(q), k))
        TG.append(CV.tangents_xy(q)); ARC.append(CV.arc_xy(q))
    return {"x": np.concatenate(X), "y": np.concatenate(Y), "s": np.concatenate(S), "rod": np.concatenate(ROD),
            "t": np.vstack(TG), "arc": np.concatenate(ARC)}


def run_view(face, pieces, L, law, profile, out, noise, dev, log):
    W = C.CUBEVIEW_FIELD_NM
    vp = CV.view(pieces, face, L, W, W, C.CUBEVIEW_DEPTH_MAX_NM, 20.0)
    mean, top = render_view(vp, W, law, profile, dev)
    rng = np.random.default_rng(C.CUBEVIEW_NOISE_SEED + CV.FACES.index(face))
    a, b = noise
    obs = mean + rng.normal(size=mean.shape) * np.sqrt(np.maximum(a + b * np.maximum(mean, 0), 1.0))
    t0 = time.time()
    raw, R = reconstruct(obs, noise, profile, dev, log)
    log(f"  {face}: {len(vp)} true pieces, {len(raw)} automatic lines, chi2/px {R['chi2_per_pix']:.2f} ({time.time() - t0:.0f} s)")
    P = rec_points(R["rods"], W)
    np.savez_compressed(out / "view.npz", mean=mean.astype(np.float32), obs=obs.astype(np.float32), sim=R["sim"].astype(np.float32), top=top,
                        **{f"rec_{k}": v for k, v in P.items()})
    pickle.dump({"vp": vp, "raw_lines_px": raw, "chi2_per_pix": R["chi2_per_pix"], "i_max": R["i_max"], "n_joins": R["n_joins"]},
                open(out / "view.pkl", "wb"))


# ── analysis ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────
def load_view(out):
    z = np.load(out / "view.npz")
    P = {k[4:]: z[k] for k in z.files if k.startswith("rec_")}
    meta = pickle.load(open(out / "view.pkl", "rb"))
    return P, meta, z


def hidden_rec(P, cover_nm, angle_deg):
    """Reconstructed points under a brighter reconstructed rod that crosses: another rod with larger s within cover_nm in the image
    plane whose direction differs by at least angle_deg (a crossing, not a parallel neighbour)."""
    xy = np.column_stack([P["x"], P["y"]])
    cmax = math.cos(math.radians(angle_deg))
    hid = np.zeros(len(xy), bool)
    for i, nb in enumerate(cKDTree(xy).query_ball_point(xy, cover_nm)):
        nb = np.asarray(nb, int)
        nb = nb[(P["rod"][nb] != P["rod"][i]) & (P["s"][nb] > P["s"][i])]
        hid[i] = bool(np.any(np.abs(P["t"][nb] @ P["t"][i]) <= cmax))
    return hid


def interp_hidden(P, hid, ext_nm):
    """s along every rod with the hidden spans (extended by ext_nm on both sides) replaced by linear interpolation between the
    visible neighbours (one side only: the nearest visible value; no visible point: unchanged)."""
    s = P["s"].copy()
    for r in np.unique(P["rod"]):
        m = np.flatnonzero(P["rod"] == r)
        a, h = P["arc"][m], hid[m]
        if not h.any() or h.all():
            continue
        ha = a[h]
        mark = np.zeros(len(m), bool)
        for x in ha:
            mark |= np.abs(a - x) <= ext_nm if ext_nm > 0 else (a == x)
        vis = ~mark
        if vis.sum() == 0:
            continue
        s[m[mark]] = np.interp(a[mark], a[vis], P["s"][m][vis])
    return s


def gap_pairs(raw, T, top_at, G, px):
    """All pairs of ends of the automatic lines (before joining) up to CUBEVIEW_JOIN_MAX_GAP_NM: gap, deviation from anti-parallel,
    bridge angle. Same fibre: the true points under the two ends (match_top within 5 nm of each end, axis within
    CUBEVIEW_END_NEAR_NM: ends sit at the rim of the bright profiles) are connected along the true
    fibres (graph G: pieces, periodic cuts, end-bridge attachments) by a path <= CUBEVIEW_SAME_PATH[0] gap + [1]. For these the cause
    of the gap from the true path: share of hidden points (under a shallower fibre) and the largest depth on it."""
    from scipy.sparse.csgraph import dijkstra
    ends, dirs, own, tidx = [], [], [], []
    for i, p in enumerate(raw):
        p = np.asarray(p, float)
        d0, d1 = OF._end_dirs(p, px, C.OCC_JOIN_TANGENT_NM)
        q = OF.resample(p, 1.0 / px) * px
        a = CV.arc_xy(q)
        mm = T.match_top(q, np.zeros(len(q), int), a, top_at, C.CUBEVIEW_MATCH_WINDOW_NM, C.CUBEVIEW_END_NEAR_NM)
        st = mm[(a <= 5.0) & (mm >= 0)]
        en = mm[(a >= a[-1] - 5.0) & (mm >= 0)]
        ends += [p[0], p[-1]]
        dirs += [d0, d1]
        own += [i, i]
        tidx += [int(st[0]) if len(st) else -1, int(en[-1]) if len(en) else -1]
    ends, dirs, tidx = np.array(ends) * px, np.array(dirs), np.array(tidx)
    pairs = [(a, b) for a, b in cKDTree(ends).query_pairs(C.CUBEVIEW_JOIN_MAX_GAP_NM, output_type="ndarray") if own[a] != own[b]]
    src = np.unique([tidx[a] for a, b in pairs if tidx[a] >= 0 and tidx[b] >= 0])
    f, c = C.CUBEVIEW_SAME_PATH
    lim = f * C.CUBEVIEW_JOIN_MAX_GAP_NM + c
    D, pred = (dijkstra(G, indices=src, limit=lim, return_predecessors=True) if len(src) else (None, None))
    row_of = {int(v): k for k, v in enumerate(src)}
    rows = []
    for a, b in pairs:
        br = ends[b] - ends[a]
        g = float(np.linalg.norm(br))
        ang = math.degrees(math.acos(np.clip(-float(dirs[a] @ dirs[b]), -1, 1)))
        if g > 0.5:
            u = br / g
            bang = max(math.degrees(math.acos(np.clip(float(u @ dirs[a]), -1, 1))), math.degrees(math.acos(np.clip(float(-u @ dirs[b]), -1, 1))))
        else:
            bang = 0.0
        row = {"gap_nm": g, "angle_deg": ang, "bridge_deg": bang, "same": None}
        if tidx[a] >= 0 and tidx[b] >= 0:
            r = row_of[int(tidx[a])]
            L = float(D[r, tidx[b]])
            row["same"] = bool(L <= f * g + c)
            row["path_nm"] = L if np.isfinite(L) else None
            if row["same"]:
                path, k = [], int(tidx[b])
                while k >= 0 and k != tidx[a] and len(path) < 10000:
                    path.append(k)
                    k = int(pred[r, k])
                path = np.asarray(path + [int(tidx[a])])
                row.update({"hidden_share": float(T.hidden[path].mean()), "depth_max_nm": float(T.p[path, 2].max()),
                            "depth_ends_nm": [float(T.p[tidx[a], 2]), float(T.p[tidx[b], 2])]})
        rows.append(row)
    return rows


def analyse(base, faces, law, profile, log):
    W = C.CUBEVIEW_FIELD_NM
    per, pooled = {}, {"s": [], "z": [], "face": [], "hid_true": [], "hid_rec": [], "Fs": []}
    det_rows, gaps_all = [], []
    hidden_fix = {kind: {e: {"before": [], "after": []} for e in C.CUBEVIEW_HIDDEN_EXT_NM} for kind in ("rec", "oracle")}
    bins = np.arange(0, C.CUBEVIEW_DEPTH_MAX_NM + 1e-9, 5.0)
    for face in faces:
        out = base / face.replace("+", "p").replace("-", "m")
        P, meta, Z = load_view(out)
        T = CV.Truth(meta["vp"], 1.0, C.OCC_TUBE_RADIUS_NM)
        inf = (T.p[:, 0] >= 0) & (T.p[:, 0] <= W) & (T.p[:, 1] >= 0) & (T.p[:, 1] <= W)
        xy = np.column_stack([P["x"], P["y"]])
        top = Z["top"] if "top" in Z.files else render_view(meta["vp"], W, law, profile, "cpu")[1]
        top_at = lambda q: top[np.clip((q[:, 1] / PX).round().astype(int), 0, top.shape[0] - 1),
                               np.clip((q[:, 0] / PX).round().astype(int), 0, top.shape[1] - 1)]
        m = T.match_top(xy, P["rod"], P["arc"], top_at, C.CUBEVIEW_MATCH_WINDOW_NM, C.CUBEVIEW_MATCH_NM)
        ok = m >= 0
        z_true = np.where(ok, T.p[np.maximum(m, 0), 2], np.nan)
        F = CV.cdf_weighted(P["s"], np.ones(len(P["s"])))
        hid_r = hidden_rec(P, C.OCC_TUBE_RADIUS_NM, C.CUBEVIEW_CROSS_ANGLE_DEG)
        # detection of the true length per depth (truth -> reconstruction)
        rt = cKDTree(xy)
        det = np.zeros(len(T.p), bool)
        cmin = math.cos(math.radians(C.CUBEVIEW_MATCH_ANGLE_DEG))
        for i, nb in enumerate(rt.query_ball_point(T.p[:, :2], C.CUBEVIEW_MATCH_NM)):
            if nb and inf[i]:
                det[i] = bool(np.any(np.abs(P["t"][nb] @ T.t[i]) >= cmin))
        h_t, _ = np.histogram(T.p[inf, 2], bins)
        h_d, _ = np.histogram(T.p[inf & det, 2], bins)
        h_v, _ = np.histogram(T.p[inf & ~T.hidden, 2], bins)
        h_vd, _ = np.histogram(T.p[inf & ~T.hidden & det, 2], bins)
        det_rows.append({"face": face, "true": h_t, "det": h_d, "vis": h_v, "vis_det": h_vd})
        # depth laws on this face
        s, z = P["s"][ok], z_true[ok]
        a_l, lam = CV.fit_log(s, z, C.CUBEVIEW_S_MIN)
        a_r, Zr = CV.fit_rank(F(s), z)
        ss, zi = CV.fit_isotonic(s, z)
        per[face] = {"n_rec_points": int(len(P["s"])), "matched_fraction": float(ok.mean()), "chi2_per_pix": meta["chi2_per_pix"],
                     "i_max_fit": meta["i_max"], "log": {"a_nm": a_l, "lam_nm": lam,
                                                          "rms_nm": CV.rms(z - CV.law_log(s, a_l, lam, C.CUBEVIEW_S_MIN))},
                     "rank": {"a_nm": a_r, "Z_nm": Zr, "rms_nm": CV.rms(z - (a_r + Zr * (1 - F(s))))},
                     "isotonic_rms_nm": CV.rms(np.interp(s, ss, zi) - z), "true_inverse_rms_nm": CV.rms(inverse_z(s, law) - z),
                     "z_true_p50_p99": np.percentile(z, [50, 99]).tolist(),
                     "detected_length_fraction_0_20nm": float(h_d[:4].sum() / max(h_t[:4].sum(), 1)),
                     "hidden_true_fraction": float(T.hidden[np.maximum(m, 0)][ok].mean()), "hidden_rec_fraction": float(hid_r.mean())}
        pooled["s"].append(s); pooled["z"].append(z); pooled["face"].append(np.full(len(s), face)); pooled["Fs"].append(F(s))
        pooled["hid_true"].append(T.hidden[m[ok]]); pooled["hid_rec"].append(hid_r[ok])
        # hidden spans: s interpolated, error against the truth with the law fitted on this face
        hid_o = np.zeros(len(P["s"]), bool)
        hid_o[ok] = T.hidden[m[ok]]                                  # oracle: the true fibre of the point is under a shallower one
        for kind, hh in (("rec", hid_r), ("oracle", hid_o)):
            for e in C.CUBEVIEW_HIDDEN_EXT_NM:
                s2 = interp_hidden(P, hh, e)[ok]
                sel = hh[ok]
                hidden_fix[kind][e]["before"].append(CV.law_log(s[sel], a_l, lam, C.CUBEVIEW_S_MIN) - z[sel])
                hidden_fix[kind][e]["after"].append(CV.law_log(s2[sel], a_l, lam, C.CUBEVIEW_S_MIN) - z[sel])
        # gaps between rod ends (raw automatic lines, before joining)
        gaps_all += [{**g, "face": face} for g in gap_pairs(meta["raw_lines_px"], T, top_at, T.graph(C.CUBEVIEW_LINK_NM), PX)]
        log(f"  {face}: matched {100 * ok.mean():.0f} %, log a {a_l:.1f} lam {lam:.2f} rms {per[face]['log']['rms_nm']:.2f}; "
            f"rank a {a_r:.1f} Z {Zr:.1f} rms {per[face]['rank']['rms_nm']:.2f}; isotonic {per[face]['isotonic_rms_nm']:.2f}; "
            f"true inverse {per[face]['true_inverse_rms_nm']:.2f} nm")
    s_all, z_all, f_all = (np.concatenate(pooled[k]) for k in ("s", "z", "face"))
    Fs_all = np.concatenate(pooled["Fs"])
    # leave one face out
    loo = {}
    for face in faces if len(faces) > 1 else []:
        tr, te = f_all != face, f_all == face
        a_l, lam = CV.fit_log(s_all[tr], z_all[tr], C.CUBEVIEW_S_MIN)
        a_r, Zr = CV.fit_rank(Fs_all[tr], z_all[tr])
        loo[face] = {"log_rms_nm": CV.rms(CV.law_log(s_all[te], a_l, lam, C.CUBEVIEW_S_MIN) - z_all[te]),
                     "rank_rms_nm": CV.rms(a_r + Zr * (1 - Fs_all[te]) - z_all[te])}
    a_l, lam = CV.fit_log(s_all, z_all, C.CUBEVIEW_S_MIN)
    a_r, Zr = CV.fit_rank(Fs_all, z_all)
    ss, zi = CV.fit_isotonic(s_all, z_all)
    zb = np.arange(0, 80, 5.0)
    res_log = CV.law_log(s_all, a_l, lam, C.CUBEVIEW_S_MIN) - z_all
    res_rank = a_r + Zr * (1 - Fs_all) - z_all
    by_depth = {"z_lo_nm": zb.tolist(),
                "log_median_nm": [float(np.median(res_log[(z_all >= b) & (z_all < b + 5)])) if np.any((z_all >= b) & (z_all < b + 5)) else None for b in zb],
                "rank_median_nm": [float(np.median(res_rank[(z_all >= b) & (z_all < b + 5)])) if np.any((z_all >= b) & (z_all < b + 5)) else None for b in zb],
                "n": [int(np.sum((z_all >= b) & (z_all < b + 5))) for b in zb]}
    hid_t, hid_r = np.concatenate(pooled["hid_true"]), np.concatenate(pooled["hid_rec"])
    params = {k: [per[f][k][p] for f in faces] for k, p in (("log", "lam_nm"),)}
    summ = {"profile": profile, "law": law, "faces": per, "leave_one_face_out": loo,
            "six_fits": {"log_a_nm": [per[f]["log"]["a_nm"] for f in faces], "log_lam_nm": params["log"],
                         "rank_a_nm": [per[f]["rank"]["a_nm"] for f in faces], "rank_Z_nm": [per[f]["rank"]["Z_nm"] for f in faces]},
            "pooled": {"n_points": int(len(s_all)), "log": {"a_nm": a_l, "lam_nm": lam, "rms_nm": CV.rms(res_log)},
                       "rank": {"a_nm": a_r, "Z_nm": Zr, "rms_nm": CV.rms(res_rank)},
                       "isotonic_rms_nm": CV.rms(np.interp(s_all, ss, zi) - z_all), "true_inverse_rms_nm": CV.rms(inverse_z(s_all, law) - z_all),
                       "rms_by_hidden": {"true_visible": CV.rms(res_log[~hid_t]), "true_hidden": CV.rms(res_log[hid_t]),
                                         "rec_visible": CV.rms(res_log[~hid_r]), "rec_hidden": CV.rms(res_log[hid_r])},
                       "hidden_true_fraction": float(hid_t.mean()), "hidden_rec_fraction": float(hid_r.mean()),
                       "rec_hidden_is_true_hidden": float(np.mean(hid_t[hid_r])) if hid_r.any() else None},
            "residual_by_depth": by_depth}
    D = {k: np.sum([r[k] for r in det_rows], axis=0) for k in ("true", "det", "vis", "vis_det")}
    summ["detection"] = {"bins_nm": bins.tolist(), "true_len": D["true"].tolist(), "det_len": D["det"].tolist(),
                         "p_detect": (D["det"] / np.maximum(D["true"], 1)).tolist(), "p_detect_visible": (D["vis_det"] / np.maximum(D["vis"], 1)).tolist(),
                         "visible_share": (D["vis"] / np.maximum(D["true"], 1)).tolist()}
    summ["hidden_fix"] = {kind: {f"{e:g}": {"n": int(len(np.concatenate(v["before"]))), "rms_before_nm": CV.rms(np.concatenate(v["before"])),
                                            "rms_after_nm": CV.rms(np.concatenate(v["after"])),
                                            "median_abs_before_nm": float(np.median(np.abs(np.concatenate(v["before"])))),
                                            "median_abs_after_nm": float(np.median(np.abs(np.concatenate(v["after"])))),
                                            "median_before_nm": float(np.median(np.concatenate(v["before"]))),
                                            "median_after_nm": float(np.median(np.concatenate(v["after"])))} for e, v in hf.items()}
                          for kind, hf in hidden_fix.items()}
    G = [g for g in gaps_all if g["same"] is not None]
    def pr(gmax, amax):
        acc = [g for g in G if g["gap_nm"] <= gmax and g["angle_deg"] <= amax and g["bridge_deg"] <= amax]
        tp = sum(g["same"] for g in acc)
        n_true = sum(g["same"] for g in G)
        return {"gap_max_nm": gmax, "angle_max_deg": amax, "accepted": len(acc), "precision": tp / max(len(acc), 1), "recall": tp / max(n_true, 1)}
    grid = [pr(g, a) for g in (5, 10, 15, 20, 30, 40) for a in (15, 30, 45, 60)]
    tg = [g for g in G if g["same"]]
    summ["gaps"] = {"n_pairs": len(G), "n_same_fibre": len(tg), "rule_now": pr(C.OCC_JOIN_GAP_NM, C.OCC_JOIN_ANGLE_DEG), "grid": grid,
                    "same_gap_nm_p50_p90": np.percentile([g["gap_nm"] for g in tg], [50, 90]).tolist() if tg else None,
                    "same_angle_deg_p50_p90": np.percentile([g["angle_deg"] for g in tg], [50, 90]).tolist() if tg else None,
                    "same_cause": {"hidden": int(sum(g["hidden_share"] >= 0.5 for g in tg)),
                                   "deep": int(sum(g["hidden_share"] < 0.5 and g["depth_max_nm"] > C.CUBEVIEW_DARK_DEPTH_NM for g in tg)),
                                   "other": int(sum(g["hidden_share"] < 0.5 and g["depth_max_nm"] <= C.CUBEVIEW_DARK_DEPTH_NM for g in tg))},
                    "n_unlabelled": int(sum(g["same"] is None for g in gaps_all)), "rows": G}
    return summ, (s_all, z_all, f_all, Fs_all, hid_r)


def measured_F():
    """s of the in-field rod points of the measured 013 batch fit (alpha and, if present, v1 profile)."""
    out = {}
    for prof, d in (("alpha", Path(C.OCC_OUT) / "batch"), ("v1", Path(C.OCC_OUT) / "batch_v1")):
        f = d / REF / "rods_z.json"
        if f.exists():
            j = json.loads(f.read_text(encoding="utf-8"))
            px = float(j["meta"]["pixel_nm"])
            obs = np.load(f.parent / "observed.npy", mmap_mode="r")
            parts = OB.in_field([{k: np.asarray(r[k], float) for k in ("x_nm", "y_nm", "s")} for r in j["rods"]],
                                obs.shape[1] * px, obs.shape[0] * px)
            out[prof] = np.concatenate([p["s"] for p in parts])
    return out


def ks(a, b):
    x = np.sort(np.r_[a, b])
    return float(np.max(np.abs(np.searchsorted(np.sort(a), x, side="right") / len(a) - np.searchsorted(np.sort(b), x, side="right") / len(b))))


RUNS = ("alpha_exp", "v1_exp", "alpha_stretched", "v1_stretched")
COLORS = ("#293B88", "#183B99", "#D98C3D", "#A6672D")
RUN_STYLE = {"alpha_exp": (COLORS[2], "-"), "v1_exp": (COLORS[0], "-"), "alpha_stretched": (COLORS[3], "--"), "v1_stretched": (COLORS[1], "--")}


def robust(run_dir, summ):
    """Median |dz| and share |dz| > 10 nm of the pooled log law, rank law and the exact inverse of the forward law."""
    z = np.load(run_dir / "pooled.npz")
    p = summ["pooled"]
    res = {"log": CV.law_log(z["s"], p["log"]["a_nm"], p["log"]["lam_nm"], C.CUBEVIEW_S_MIN) - z["z"],
           "rank": p["rank"]["a_nm"] + p["rank"]["Z_nm"] * (1 - z["F"]) - z["z"], "true": inverse_z(z["s"], summ["law"]) - z["z"]}
    return {k: {"median_abs_nm": float(np.median(np.abs(v))), "share_over_10nm": float(np.mean(np.abs(v) > 10))} for k, v in res.items()}


def report(root, log):
    """Figures and the HTML page of all runs present in CUBEVIEW_OUT."""
    import base64
    import shutil
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import LogNorm
    from hydrosim import plotting as PL
    R = {r: json.loads((root / r / "ergebnis.json").read_text(encoding="utf-8")) for r in RUNS if (root / r / "ergebnis.json").exists()}
    for r in R:
        R[r]["robust"] = robust(root / r, R[r])
    main_run = "v1_exp" if "v1_exp" in R else next(iter(R))
    with PL.style():
        fig, axs = plt.subplots(2, 3, figsize=(PL.WIDTH["full"], 4.4), constrained_layout=True)
        a = axs[0, 0]
        z = np.load(root / main_run / "pooled.npz")
        p = R[main_run]["pooled"]["log"]
        zf = CV.law_log(z["s"], p["a_nm"], p["lam_nm"], C.CUBEVIEW_S_MIN)
        a.hist2d(z["z"], zf, bins=[np.arange(0, 121, 2), np.arange(0, 81, 2)], cmap="Blues", norm=LogNorm())
        a.plot([0, 80], [0, 80], color="k", lw=0.6)
        a.set_xlabel("true depth (nm)"); a.set_ylabel(r"$z = a - \lambda \ln s$ (nm)"); a.set_title(main_run, fontsize=6)
        b = axs[0, 1]
        for i, (r, d) in enumerate(R.items()):
            col, _ = RUN_STYLE[r]
            b.plot(np.full(len(d["six_fits"]["log_lam_nm"]), i) + np.linspace(-0.15, 0.15, len(d["six_fits"]["log_lam_nm"])),
                   d["six_fits"]["log_lam_nm"], "o", ms=3, color=col)
        lam_true = C.CUBEVIEW_FORWARD_LAWS["exp"]["lam_nm"]
        b.axhline(lam_true, color="k", lw=0.6, ls=":")
        b.set_xticks(range(len(R))); b.set_xticklabels([r.replace("_", "\n") for r in R], fontsize=5)
        b.set_ylabel(r"$\lambda$ of the six faces (nm)")
        c = axs[0, 2]
        for r, d in R.items():
            col, ls = RUN_STYLE[r]
            bd = d["residual_by_depth"]
            ok = [i for i, n in enumerate(bd["n"]) if n >= 30]
            c.plot([bd["z_lo_nm"][i] + 2.5 for i in ok], [bd["log_median_nm"][i] for i in ok], ls=ls, color=col, marker="o", ms=2, label=r)
        c.axhline(0, color="k", lw=0.6)
        c.set_xlabel("true depth (nm)"); c.set_ylabel("median z error, log law (nm)"); c.legend(fontsize=5, frameon=False)
        d_ = axs[1, 0]
        for r, d in R.items():
            col, ls = RUN_STYLE[r]
            D = d["detection"]
            x = np.array(D["bins_nm"][:-1]) + 2.5
            d_.plot(x, D["p_detect"], ls=ls, color=col, label=r)
        d_.plot(x, R[main_run]["detection"]["visible_share"], color="0.5", lw=0.8, label="visible share (truth)")
        d_.set_xlim(0, 100); d_.set_ylim(0, 1); d_.set_xlabel("true depth (nm)"); d_.set_ylabel("detected length share")
        d_.legend(fontsize=5, frameon=False)
        e = axs[1, 1]
        for r, d in R.items():
            col, ls = RUN_STYLE[r]
            for kind, mk in (("rec", "o"), ("oracle", "s")):
                hf = d["hidden_fix"][kind]
                E = sorted(hf, key=float)
                e.plot([float(k) for k in E], [hf[k]["median_abs_after_nm"] for k in E], ls=ls, color=col, marker=mk, ms=2,
                       mfc="white" if kind == "oracle" else col, label=f"{r}, {kind}" if r == main_run else None)
        e.set_xlabel("extension of hidden spans (nm)"); e.set_ylabel("median |dz|, hidden points (nm)"); e.set_ylim(bottom=0)
        e.legend(fontsize=5, frameon=False)
        f = axs[1, 2]
        G = [g for g in R[main_run]["gaps"]["rows"]]
        bins = np.arange(0, C.CUBEVIEW_JOIN_MAX_GAP_NM + 1e-9, 2.5)
        rule = lambda g: g["angle_deg"] <= C.OCC_JOIN_ANGLE_DEG and g["bridge_deg"] <= C.OCC_JOIN_ANGLE_DEG
        f.hist([g["gap_nm"] for g in G if g["same"] and rule(g)], bins, histtype="step", color=COLORS[0], label="same true fibre")
        f.hist([g["gap_nm"] for g in G if not g["same"] and rule(g)], bins, histtype="step", color=COLORS[2], label="different fibres")
        f.set_title(f"end pairs within {C.OCC_JOIN_ANGLE_DEG:g} deg ({main_run})", fontsize=6)
        f.axvline(C.OCC_JOIN_GAP_NM, color="k", lw=0.6, ls=":")
        f.set_xlabel("gap between rod ends (nm)"); f.set_ylabel("end pairs"); f.legend(fontsize=5, frameon=False)
        for ax, l in zip(axs.ravel(), "ABCDEF"):
            PL.panel_label(ax, l, x=-0.2, y=1.08)
        fig.savefig(root / "wuerfel_sechs_seiten.pdf")
        PL.save(fig, root / "wuerfel_sechs_seiten.png")
        plt.close(fig)
        # example face
        fig, axs = plt.subplots(1, 3, figsize=(PL.WIDTH["full"], 2.3), constrained_layout=True)
        out = root / main_run / "pz"
        P, meta, Z = load_view(out)
        n = Z["obs"].shape[0]
        ext = (0, n * PX, n * PX, 0)
        for ax, img, t in ((axs[0], Z["obs"], "synthetic image (+z)"), (axs[1], Z["sim"], "reconstruction rendered")):
            ax.imshow(img, cmap="gray", extent=ext, vmin=0, vmax=np.percentile(Z["obs"], 99.5)); ax.set_title(t, fontsize=6)
        ax = axs[2]
        ax.imshow(Z["obs"], cmap="gray", extent=ext, vmin=0, vmax=np.percentile(Z["obs"], 99.5), alpha=0.5)
        from matplotlib.collections import LineCollection
        segs, dep = [], []
        for q, _ in meta["vp"]:
            if q[:, 2].min() < 60:
                segs += [q[i:i + 2, :2] for i in range(len(q) - 1)]
                dep += list(0.5 * (q[1:, 2] + q[:-1, 2]))
        lc = LineCollection(segs, array=np.array(dep), cmap="viridis_r", norm=plt.Normalize(0, 60), lw=0.5)
        ax.add_collection(lc)
        for r in np.unique(P["rod"]):
            m = P["rod"] == r
            ax.plot(P["x"][m], P["y"][m], color="#D98C3D", lw=0.5)
        ax.set_title("truth (colour = depth 0-60 nm) and reconstruction (orange)", fontsize=5)
        fig.colorbar(lc, ax=ax, shrink=0.8, label="true depth (nm)")
        for ax in axs:
            ax.set_xlim(0, n * PX); ax.set_ylim(n * PX, 0); ax.set_xticks([]); ax.set_yticks([])
        fig.savefig(root / "wuerfel_beispiel_pz.pdf")
        PL.save(fig, root / "wuerfel_beispiel_pz.png")
        plt.close(fig)
    (root / "uebersicht.json").write_text(json.dumps({r: {k: v for k, v in d.items() if k != "gaps"} | {"gaps": {k: v for k, v in d["gaps"].items() if k != "rows"}}
                                                      for r, d in R.items()}, indent=1, default=float), encoding="utf-8")
    log("report:", root / "wuerfel_sechs_seiten.png")
    return R


def main():
    ap = argparse.ArgumentParser(description="six face views of the fibril cube, reconstruction and depth-law calibration")
    ap.add_argument("--profile", choices=("alpha", "v1"), default=C.OCC_PROFILE)
    ap.add_argument("--law", nargs="*", default=list(C.CUBEVIEW_FORWARD_LAWS))
    ap.add_argument("--faces", nargs="*", default=list(CV.FACES))
    ap.add_argument("--analyse-only", action="store_true", help="keep the reconstructions on disk, redo the analysis")
    ap.add_argument("--report", action="store_true", help="only the figures of all runs present (reads ergebnis.json, pooled.npz)")
    args = ap.parse_args()
    dev = C.ROD_DEVICE if torch.cuda.is_available() else "cpu"
    root = Path(C.CUBEVIEW_OUT)
    root.mkdir(parents=True, exist_ok=True)
    logf = open(root / "run_log.txt", "a", encoding="utf-8")

    def log(*a):
        msg = " ".join(str(x) for x in a)
        print(msg, flush=True)
        logf.write(msg + "\n")
        logf.flush()
    if args.report:
        report(root, log)
        return 0
    pieces, L, net = cube_pieces()
    noise = noise_013()
    log(f"{time.strftime('%Y-%m-%d %H:%M')} cube {C.CUBE_STATE}: L {L:g} nm, {len(pieces)} pieces; profile {args.profile}; noise a {noise[0]:.0f}, b {noise[1]:.1f}")
    meas = measured_F()
    for lname in args.law:
        law = C.CUBEVIEW_FORWARD_LAWS[lname]
        base = root / f"{args.profile}_{lname}"
        for face in args.faces:
            out = base / face.replace("+", "p").replace("-", "m")
            out.mkdir(parents=True, exist_ok=True)
            if not args.analyse_only or not (out / "view.npz").exists():
                run_view(face, pieces, L, law, args.profile, out, noise, dev, log)
        summ, pooled = analyse(base, args.faces, law, args.profile, log)
        s_all = pooled[0]
        summ["ks_to_measured_013"] = {k: ks(s_all, v) for k, v in meas.items()}
        (base / "ergebnis.json").write_text(json.dumps(summ, indent=1, default=float), encoding="utf-8")
        np.savez_compressed(base / "pooled.npz", s=pooled[0], z=pooled[1], face=pooled[2], F=pooled[3], hid=pooled[4])
        p = summ["pooled"]
        log(f"{lname}: pooled log a {p['log']['a_nm']:.2f} lam {p['log']['lam_nm']:.2f} rms {p['log']['rms_nm']:.2f}; rank a {p['rank']['a_nm']:.2f} "
            f"Z {p['rank']['Z_nm']:.1f} rms {p['rank']['rms_nm']:.2f}; isotonic {p['isotonic_rms_nm']:.2f}; true inverse {p['true_inverse_rms_nm']:.2f}; "
            f"KS to 013 {summ['ks_to_measured_013']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
