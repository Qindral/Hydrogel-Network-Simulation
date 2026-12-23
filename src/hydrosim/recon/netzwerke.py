"""
Networks of the two reconstruction pipelines, read in one form, their network measures and their comparison
(user, 2026-12-10, docs/task_netzwerke_torch_gauss.md: "einmal mit V1 und mit V3. Diese Netze sollen abgespeichert und verglichen werden,
nach Lage und Tiefe Anzahl der Fibrillen. Dann soll die Persistence length, die length, die fibrillen dichte und die Junction
functionality bestimmt werden"; "v1 wird nun 'Torch Simmulation' genannt und v3 wird 'Gauss Simmulation' genannt aber V3 soll aber als
standard sein").

Pipelines (C.RECON_PIPELINE_NAMES; default C.RECON_PIPELINE = "gauss"):
  torch  V1, the stäbchen renderer of iteration 1 on the whole image (recon/pipeline.run_image, Rekonstruktion_Batch), read ONLY from the
         frozen archive C.TORCH_SIM_ARCHIVE / "Bilder" / <image> (scripts/netzwerke/torch_archiv.py); nothing is recomputed. Fibrils =
         the rods linked by recon/fibrils.link (cache/fibrils.pkl), depth = report_batch.rod_depth_lines (user's fibril thickness),
         slab depth = visible depth D_vis; as scripts/expansion/expansion_network.image_curves, which reads RECON_BATCH_OUT instead.
  gauss  V3, the occlusion renderer with the bell fitted to V1 (scripts/reconstruction/occlusion_batch.py -> C.GAUSS_SIM_OUT/<image>/
         rods_z.json): rods after joining (OCC_JOIN_*) = fibrils, only their parts inside the image field (outside, s has no data).
         Depth law C.NET_DEPTH_LAW: z = width sqrt(ln(I0 / I)) from the observed brightness I at the centre line (centre_brightness,
         gauss_depth). Standard "gauss_ladder" (user 2026-12-21): width = NET_DEPTH_WIDTH_PER_D x D, D = visible depth of the
         crossing (ladder) fit of the same image in V1 for NET_DEPTH_THICKNESS_NM (ladder_depth), and a bending penalty on z along
         each line (NET_DEPTH_BEND), all lines fitted together so that at every clear X crossing
         the fibril that is on top in the SEM image lies above (depth_network, crossing_order.py, NET_CROSS_ORDER). "gauss" (2026-12-10 to 2026-12-21): one width for all images, no penalty; "log" (before 2026-12-10, still used for comparisons): z = a - lam ln s
         (OCC_Z_MAP, s clipped at 0.02; only for scripts/grafiken_methoden/tiefenmodell_empirisch.py). Slab depth = NET_SLAB_QUANTILE
         of z; since 2026-12-22 (NET_DEPTH_CLIP_TO_D, user) gauss_ladder limits z to 0..D and the slab depth is D, as V1, and D uses
         NET_DEPTH_THICKNESS_NM = 9 nm as the V1 fit. occlusion_batch.py uses the same law (brightness_along, depth_law, gauss_lines) for its 3D network and HyPoPy cuts.
Network: rods and fibrils as N x 3 polylines (x, y in nm in image coordinates, depth in nm, larger = deeper), the slab W x H x D.

Measures (network_measures), the same for both pipelines:
  fibril contour length (3D) median / mean / p90; persistence length 3D and 2D (recon/fibrils.persistence on the fibrils resampled
  every 1 nm, at least 30 samples, as recon/pipeline); length density rho_L = total rod length / (W H D) and volume fraction
  phi = rho_L pi (d/2)^2, also in the core (middle half of D); junction functionality = mean degree of the nodes: rod ends that touch
  another rod (closer than contact_factor x thickness laterally and in depth) form nodes; an end touching a rod body is a T junction
  (degree 3); X crossings with depth difference <= contact count as touching. Re-implemented from report_batch.network_statistics
  (same rules and defaults), which reads the batch folder of the torch pipeline only.
Common field: the Gauss Simulation covers the central C.OCC_BATCH_FIELD_NM of every image, the Torch Simulation the whole image;
  clip_to(net, ref) cuts a network to the field of another, so both are measured and compared on the same area.
Comparison (compare): every centre-line point of network A (every 0.5 nm) gets the nearest point of network B (every 0.25 nm); matched
  within C.NET_MATCH_NM in xy. Reported: matched share of A's length, xy distance, depth of B minus depth of A at the matched points
  (median offset, least-squares slope of z_B over z_A, Spearman rho, RMS after the median offset), counts and total lengths.
Tests: tests/test_validation.py (test_netzwerke_*).
"""
from __future__ import annotations

import json
import pickle
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

from .. import config as C


@dataclass
class Network:
    image: str
    pipeline: str
    rods: list                     # N x 3 (x, y, depth nm)
    fibrils: list                  # N x 3 (x, y, depth nm)
    box: tuple                     # (W, H, D) nm: image field and slab depth
    pixel_nm: float
    origin: tuple = (0.0, 0.0)     # (x, y) nm of the field's corner in image coordinates
    meta: dict = field(default_factory=dict)


def resample(q, step):
    """Polyline q (N x k) resampled every `step` nm of its xy arc length (all columns interpolated)."""
    q = np.asarray(q, float)
    a = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q[:, :2], axis=0), axis=1))]
    if a[-1] <= 0:
        return q[:1]
    t = np.unique(np.r_[np.arange(0, a[-1], step), a[-1]])
    return np.column_stack([np.interp(t, a, q[:, i]) for i in range(q.shape[1])])


def length3d(q):
    return float(np.sum(np.linalg.norm(np.diff(np.asarray(q, float), axis=0), axis=1)))


# ── readers ──
def torch_dir(image):
    d = Path(C.TORCH_SIM_ARCHIVE) / "Bilder" / image
    if not (d / "summary.json").exists():
        raise FileNotFoundError(f"{d}: V1 (Torch Simulation) is read only from the archive and not recomputed "
                                f"(scripts/netzwerke/torch_archiv.py copies it from RECON_BATCH_OUT)")
    return d


def torch_network(image):
    from . import report_batch as RB
    d = torch_dir(image)
    rl, s = RB.rod_depth_lines(d)
    fibs = pickle.load(open(d / "cache" / "fibrils.pkl", "rb"))["fibrils"]
    px = float(s["pixel_nm"])
    f = C.RECON_FIBRIL_THICKNESS_NM / (s.get("thickness_assumed_nm") or s["thickness_nm"])
    rods = [np.column_stack([np.asarray(v, float) * px, dep]) for v, dep, _ in rl]
    curves = []
    for fib in fibs:
        parts = [rods[k][::-1] if rev else rods[k] for k, rev in fib]
        curves.append(np.vstack(parts))
    W, H = s["shape"][1] * px, s["shape"][0] * px
    return Network(image, "torch", rods, curves, (W, H, float(s["visible_depth_nm"] * f)), px, (0.0, 0.0),
                   {"source": str(d), "n_rods_summary": s["n_rods"], "n_fibrils_summary": s["n_fibrils"]})


def gauss_dir(image):
    d = Path(C.GAUSS_SIM_OUT) / image
    if not (d / "rods_z.json").exists():
        raise FileNotFoundError(f"{d}: run scripts/reconstruction/occlusion_batch.py (Gauss Simulation) first")
    return d


def z_of_s(s):
    return C.OCC_Z_MAP["a_nm"] - C.OCC_Z_MAP["lam_nm"] * np.log(np.clip(np.asarray(s, float), 0.02, 1.0))


def ladder_depth(image, thickness=None):
    """Visible depth D (nm) of an image from its crossing (ladder) fit (recon/scale.py, V1 archive), for this fibril thickness
    (C.NET_DEPTH_THICKNESS_NM). The fit knows only ratios to the thickness, so D is proportional to it. Raises without a V1 fit."""
    own = Path(C.NET_LADDER_OUT) / image / "summary.json"                # images that the V1 archive does not hold
    s = json.loads((own if own.exists() else torch_dir(image) / "summary.json").read_text(encoding="utf-8"))
    return float(s["visible_depth_nm"]) * (thickness or C.NET_DEPTH_THICKNESS_NM) / float(s.get("thickness_assumed_nm") or s["thickness_nm"])


def depth_law_global():
    """Gaussian law with one width for all images and without bending penalty (standard 2026-12-10 to 2026-12-21)."""
    return {"law": "gauss", **{k: C.NET_DEPTH_LAW[k] for k in ("I0", "width_nm", "I_min")}, "bend_nm4": 0.0}


def depth_law(image, name=None):
    """Depth law of one image as gauss_lines needs it: I0, I_min, width_nm and the bending weight bend_nm4 = Lp S (NET_DEPTH_BEND);
    name "gauss_ladder" (D from ladder_depth) or "gauss" (depth_law_global); default C.NET_DEPTH_LAW["law"]."""
    name = name or C.NET_DEPTH_LAW["law"]
    if name == "gauss":
        return depth_law_global()
    if name != "gauss_ladder":
        raise ValueError(name)
    D, b = ladder_depth(image), C.NET_DEPTH_BEND
    S = b["noise_per_D2_nm"] * D ** 2
    return {"law": name, "I0": C.NET_DEPTH_LAW["I0"], "I_min": C.NET_DEPTH_LAW["I_min"], "width_nm": C.NET_DEPTH_WIDTH_PER_D * D,
            "D_nm": D, "thickness_nm": C.NET_DEPTH_THICKNESS_NM, **({"z_max_nm": D} if C.NET_DEPTH_CLIP_TO_D else {}), "noise_nm3": S, "cross_order": dict(C.NET_CROSS_ORDER), "bend_nm4": float(b["Lp_nm"] * S), **{f"bend_{k}": v for k, v in b.items()}}


def gauss_depth(I, law=None):
    """Depth (nm) from the relative centre-line brightness under the Gaussian law: I = I0 exp(-(z / width)^2), solved
    z = width sqrt(ln(I0 / I)), I clipped to I_min .. I0 (law from depth_law; default depth_law_global); with "z_max_nm" in the law
    (NET_DEPTH_CLIP_TO_D, user 2026-12-22) z is limited to z_max."""
    law = depth_law_global() if law is None else law
    I = np.clip(np.asarray(I, float), law["I_min"], law["I0"])
    z = law["width_nm"] * np.sqrt(np.log(law["I0"] / I))
    return np.minimum(z, law["z_max_nm"]) if "z_max_nm" in law else z


def knot_fit(xy, z, n_knots, bend_nm4=0.0):
    """Depth along one centre line fitted with n_knots points (user, 2026-12-10: "pro fibrille 4 Punkte fitten, damit sie runder
    werden"): knots equally spaced along the arc length (both ends included), z between them a natural cubic spline through the knot
    depths, the knot depths fitted to z by least squares; result clipped to z >= 0. Lines with fewer points than knots use one knot
    per point; two knots give a straight line.
    bend_nm4 = mu > 0 adds the bending penalty: int (z - z_law)^2 ds + mu int z''^2 ds is minimised over the knot depths (both
    integrals over the arc length; z'' of the spline is linear between knots, its integral exact). Offset and slope are free, a wave
    of length w is damped by 1 / (1 + mu (2 pi / w)^4)."""
    from scipy.interpolate import CubicSpline
    xy, z = np.asarray(xy, float), np.asarray(z, float)
    s = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(xy[:, :2], axis=0), axis=1))])
    k = int(min(n_knots, len(z)))
    if k < 2 or s[-1] <= 0:
        return np.clip(np.full_like(z, z.mean()), 0.0, None)
    knots = np.linspace(0.0, s[-1], k)
    basis = [CubicSpline(knots, e, bc_type="natural") for e in np.eye(k)]
    B, y = np.column_stack([f(s) for f in basis]), z
    if bend_nm4 > 0 and k > 2:
        w = np.sqrt(np.gradient(s))                                      # arc length per point
        h = knots[1]
        H = h / 6.0 * (np.diag(np.r_[2.0, np.full(k - 2, 4.0), 2.0]) + np.eye(k, k=1) + np.eye(k, k=-1))   # int of products of hat functions
        P = np.linalg.cholesky(H).T @ np.column_stack([f(knots, 2) for f in basis])
        B0, B, y = B, np.vstack([w[:, None] * B, np.sqrt(bend_nm4) * P]), np.r_[w * z, np.zeros(k)]
        return np.clip(B0 @ np.linalg.lstsq(B, y, rcond=None)[0], 0.0, None)
    c = np.linalg.lstsq(B, y, rcond=None)[0]
    return np.clip(B @ c, 0.0, None)


def knots_for_length(length_nm, rule=None):
    """Number of depth points of a centre line of this length (nm): the first (limit, n) of rule (C.NET_DEPTH_KNOTS_BY_LENGTH_NM)
    with length < limit (user, 2026-12-10: "je nach fibrillenlänge 2-6 punkte")."""
    rule = C.NET_DEPTH_KNOTS_BY_LENGTH_NM if rule is None else rule
    return next(int(n) for lim, n in rule if length_nm < lim)


def gauss_lines(lines, law):
    """3D centre lines of the standard depth law: z = gauss_depth(I, law), fitted per line with knots_for_length(L) points and
    the bending penalty of the law (law = depth_law(image); knot_fit, L = arc length of the line); lines = list of (xy, relative brightness) from brightness_along / centre_brightness."""
    out = []
    for q, I in lines:
        L = float(np.sum(np.linalg.norm(np.diff(np.asarray(q, float)[:, :2], axis=0), axis=1)))
        out.append(np.column_stack([q, knot_fit(q, gauss_depth(I, law), knots_for_length(L), law["bend_nm4"])]))
    return out


def depth_network(observed, lines, px, i_max, law):
    """3D centre lines (as gauss_lines) of the law gauss_ladder: all lines of the image fitted together, with the order of the fibrils at
    the clear X crossings of the SEM image as conditions (crossing_order.py). lines = brightness_along in field nm; returns the lines
    and the crossings (list of dicts of image_order with "clear" and the resulting dz_nm = depth of a minus depth of b)."""
    from . import crossing_order as CO
    p = law["cross_order"]
    F = [np.asarray(q, float)[:, :2] for q, _ in lines]
    X = CO.image_order(observed, F, px, i_max, CO.x_crossings(F, p["arm_nm"]), C.OCC_GLOCKE_SIGMA_LAW["sigma0"], p["radius_nm"], p["clear_nm"])
    cond = []
    for r in X:
        r["clear"] = bool(r["ratio"] >= p["ratio_min"])
        if r["clear"]:
            cond.append((r["a"], r["ia"], r["b"], r["ib"]) if r["upper"] == 0 else (r["b"], r["ib"], r["a"], r["ia"]))
    n = [knots_for_length(float(np.sum(np.hypot(*np.diff(q, axis=0).T)))) for q in F]
    z = CO.fit_depths(F, [gauss_depth(I, law) for _, I in lines], n, law["noise_nm3"], law["bend_Lp_nm"], cond, p["gap_nm"])
    for r in X:
        r["dz_nm"] = float(z[r["a"]][r["ia"]] - z[r["b"]][r["ib"]])
    return [np.column_stack([q, v]) for q, v in zip(F, z)], X


def gauss_network(image, law_name=None):
    """Network of the Gauss Simulation; law_name "gauss_ladder" (C.NET_DEPTH_LAW["law"], default), "gauss" (one width, no
    penalty) or "log" (OCC_Z_MAP, before 2026-12-10)."""
    law_name = law_name or C.NET_DEPTH_LAW["law"]
    if law_name != "log":
        law = depth_law(image, law_name)
        lines, px, (W, H, origin) = centre_brightness(image, C.NET_EMP_DEPTH["smooth_nm"], C.NET_EMP_DEPTH["cross_nm"])
        if law["law"] == "gauss":
            rods, X = gauss_lines(lines, law), []
        else:
            o = np.array([*origin, 0.0])
            i_max = json.loads((gauss_dir(image) / "summary.json").read_text(encoding="utf-8"))["i_max"]
            rods, X = depth_network(np.load(gauss_dir(image) / "observed.npy"), [(q - o[:2], I) for q, I in lines], px, i_max, law)
            rods = [q + o for q in rods]
        if "z_max_nm" in law:                       # user 2026-12-22: depth 0..D, slab depth = D (as V1)
            rods = [np.column_stack([q[:, :2], np.clip(q[:, 2], 0.0, law["z_max_nm"])]) for q in rods]
            D = float(law["z_max_nm"])
        else:
            D = float(np.quantile(np.concatenate([q[:, 2] for q in rods]), C.NET_SLAB_QUANTILE))
        summ = json.loads((gauss_dir(image) / "summary.json").read_text(encoding="utf-8"))
        return Network(image, "gauss", rods, rods, (W, H, D), px, origin,
                       {"source": str(gauss_dir(image)), "chi2_per_pix": summ.get("chi2_per_pix"), "i_max": summ.get("i_max"),
                        "depth_law": law["law"], **law, "crossings": X, **C.NET_EMP_DEPTH,
                        "knots_by_length_nm": [[float(a), int(b)] for a, b in C.NET_DEPTH_KNOTS_BY_LENGTH_NM]})
    d = gauss_dir(image)
    rz = json.loads((d / "rods_z.json").read_text(encoding="utf-8"))
    meta = rz["meta"]
    px = float(meta["pixel_nm"])
    W, H = (float(v) for v in meta["field_nm"])
    ox, oy = (float(v) * px for v in meta["field_origin_px"])
    rods = []
    for r in rz["rods"]:
        x, y, s = (np.asarray(r[k], float) for k in ("x_nm", "y_nm", "s"))
        ok = (x >= 0) & (x <= W) & (y >= 0) & (y <= H)
        edges = np.flatnonzero(np.diff(np.r_[0, ok.astype(int), 0]))
        for a, b in zip(edges[::2], edges[1::2]):
            if b - a >= 2:
                rods.append(np.column_stack([x[a:b] + ox, y[a:b] + oy, z_of_s(s[a:b])]))
    D = float(np.quantile(np.concatenate([q[:, 2] for q in rods]), C.NET_SLAB_QUANTILE))
    summ = json.loads((d / "summary.json").read_text(encoding="utf-8"))
    return Network(image, "gauss", rods, rods, (W, H, D), px, (ox, oy),
                   {"source": str(d), "chi2_per_pix": summ.get("chi2_per_pix"), "i_max": summ.get("i_max"), "depth_law": "log"})


def network(image, pipeline=None):
    pipeline = pipeline or C.RECON_PIPELINE
    if pipeline == "gauss":
        return gauss_network(image)
    if pipeline == "torch":
        return torch_network(image)
    raise ValueError(pipeline)


def _clip_lines(lines, x0, x1, y0, y1, min_pts=2, step=0.5):
    """Parts of the polylines inside the rectangle; lines are resampled every `step` nm first, so a segment crossing the field
    between two far vertices is cut at the border (to within `step`)."""
    out = []
    for q in lines:
        q = resample(q, step)
        ok = (q[:, 0] >= x0) & (q[:, 0] <= x1) & (q[:, 1] >= y0) & (q[:, 1] <= y1)
        edges = np.flatnonzero(np.diff(np.r_[0, ok.astype(int), 0]))
        for a, b in zip(edges[::2], edges[1::2]):
            if b - a >= min_pts:
                out.append(q[a:b])
    return out


def clip_to(net, ref):
    """Network `net` cut to the field (origin, W, H) of `ref`; its slab depth is kept. Rods and fibrils are split where they leave."""
    W, H, _ = ref.box
    x0, y0 = ref.origin
    rods = _clip_lines(net.rods, x0, x0 + W, y0, y0 + H)
    fibs = rods if net.fibrils is net.rods else _clip_lines(net.fibrils, x0, x0 + W, y0, y0 + H)
    return Network(net.image, net.pipeline, rods, fibs, (W, H, net.box[2]), net.pixel_nm, (x0, y0),
                   {**net.meta, "clipped_to": ref.pipeline})


def slab_curves(net):
    """Fibrils in field coordinates and the bounds of the slab, as scripts/expansion/expansion_network.image_curves returns them
    (input of expand.build)."""
    W, H, D = net.box
    o = np.array([*net.origin, 0.0])
    return [np.asarray(q, float) - o for q in net.fibrils], ((0.0, W), (0.0, H), (0.0, D))


# ── measures ──
def junctions(rods, field, thickness, contact_factor=1.5, arm_nm=5.0, edge_nm=20.0, step=0.5):
    """Node degrees and crossings of a set of rods (x, y, depth nm), the rules of report_batch.network_statistics:
    an end (not within edge_nm of the field border) is connected if a point of another rod lies within rc = contact_factor x thickness
    laterally and |depth difference| <= rc; connected ends closer than rc form one node, degree = number of its ends, a single end
    touching a body counts 3 (T junction); field = (x0, x1, y0, y1) nm. X crossings: two rods closer than 0.4 nm in xy with both arms >= arm_nm; touching if their
    depth difference <= rc. Returns dict with node degrees, counts and fractions."""
    rc = contact_factor * thickness
    P, Z, ID, A, Ls = [], [], [], [], []
    for k, q in enumerate(rods):
        q = np.asarray(q, float)
        a = np.r_[0, np.cumsum(np.hypot(*np.diff(q[:, :2], axis=0).T))]
        t = np.arange(0, a[-1] + 1e-9, step)
        P.append(np.column_stack([np.interp(t, a, q[:, 0]), np.interp(t, a, q[:, 1])]))
        Z.append(np.interp(t, a, q[:, 2])); ID.append(np.full(len(t), k)); A.append(t); Ls.append(a[-1])
    P, Z, ID, A, Ls = np.vstack(P), np.concatenate(Z), np.concatenate(ID), np.concatenate(A), np.array(Ls)
    tree = cKDTree(P)
    n_free = n_conn = 0
    ends = []
    for k in range(len(rods)):
        sel = np.nonzero(ID == k)[0]
        for e in (sel[0], sel[-1]):
            x, y = P[e]
            if min(x - field[0], y - field[2], field[1] - x, field[3] - y) < edge_nm:
                continue
            cand = [j for j in tree.query_ball_point(P[e], rc) if ID[j] != k and abs(Z[j] - Z[e]) <= rc]
            if cand:
                n_conn += 1
                ends.append(P[e])
            else:
                n_free += 1
    deg = []
    if ends:
        ce = np.array(ends)
        parent = list(range(len(ce)))

        def find(i):
            while parent[i] != i:
                parent[i] = parent[parent[i]]
                i = parent[i]
            return i
        for i, j in cKDTree(ce).query_pairs(rc):
            parent[find(j)] = find(i)
        groups = {}
        for i in range(len(ce)):
            groups.setdefault(find(i), []).append(i)
        deg = [len(g) if len(g) > 1 else 3 for g in groups.values()]
    pairs = tree.query_pairs(0.4, output_type="ndarray")
    pairs = pairs[ID[pairs[:, 0]] != ID[pairs[:, 1]]] if len(pairs) else pairs
    seen, dz = set(), []
    for a_, b_ in pairs:
        key = (min(ID[a_], ID[b_]), max(ID[a_], ID[b_]))
        if key in seen:
            continue
        if min(A[a_], Ls[ID[a_]] - A[a_]) < arm_nm or min(A[b_], Ls[ID[b_]] - A[b_]) < arm_nm:
            continue
        seen.add(key)
        dz.append(abs(Z[a_] - Z[b_]))
    deg, dz = np.asarray(deg), np.asarray(dz)
    return {"node_degrees": deg, "n_nodes": int(len(deg)), "node_degree_mean": float(deg.mean()) if len(deg) else float("nan"),
            "ends_connected": n_conn, "ends_free": n_free, "ends_connected_fraction": n_conn / max(n_conn + n_free, 1),
            "x_crossings": int(len(dz)), "x_touching": int(np.sum(dz <= rc)), "x_touching_fraction": float(np.mean(dz <= rc)) if len(dz) else float("nan")}


def network_measures(net, thickness=None, contact_factor=1.5):
    """Persistence length, fibril length, density and junction functionality of a Network (see the module docstring)."""
    from . import fibrils as FB
    d = C.RECON_FIBRIL_THICKNESS_NM if thickness is None else thickness
    W, H, D = net.box
    V = W * H * D * 1e-9                                           # um^3
    L_rods = np.array([length3d(q) for q in net.rods])
    L_fib = np.array([length3d(q) for q in net.fibrils])
    rho = L_rods.sum() * 1e-3 / V                                   # um / um^3
    core = 0.0
    for q in net.rods:
        r = resample(q, 0.5)
        core += np.sum((r[:, 2] >= 0.25 * D) & (r[:, 2] < 0.75 * D)) * 0.5
    rho_core = core * 1e-3 / (0.5 * V)
    c3 = [FB.resample_3d(q[:, :2], q[:, 2], 1.0) for q in net.fibrils]
    c2 = [FB.resample_3d(q[:, :2], q[:, 2] * 0, 1.0) for q in net.fibrils]
    sel = lambda cs: [q for q in cs if q is not None and len(q) >= 30]
    lp3 = FB.persistence(sel(c3), dims=3) if len(sel(c3)) >= 5 else None
    lp2 = FB.persistence(sel(c2), dims=2) if len(sel(c2)) >= 5 else None
    ox, oy = net.origin
    j = junctions(net.rods, (ox, ox + W, oy, oy + H), d, contact_factor)
    area = W * H * 1e-6
    return {"pipeline": net.pipeline, "image": net.image, "box_nm": [W, H, D], "n_rods": len(net.rods), "n_fibrils": len(net.fibrils),
            "length_total_um": float(L_rods.sum() * 1e-3), "fibrils_per_um2": len(net.fibrils) / area,
            "fibril_length_median_nm": float(np.median(L_fib)), "fibril_length_mean_nm": float(L_fib.mean()),
            "fibril_length_p90_nm": float(np.percentile(L_fib, 90)),
            "Lp3d_nm": lp3["Lp"] if lp3 else None, "Lp3d_ci68": list(lp3["ci68"]) if lp3 else None,
            "Lp2d_nm": lp2["Lp"] if lp2 else None, "Lp2d_ci68": list(lp2["ci68"]) if lp2 else None,
            "rho_L_um_per_um3": rho, "phi": rho * 1e-6 * np.pi * (d / 2) ** 2, "rho_L_core": rho_core,
            "phi_core": rho_core * 1e-6 * np.pi * (d / 2) ** 2, "mesh_nm": (rho * 1e-6) ** -0.5,
            "junction_functionality": j["node_degree_mean"], "nodes_per_um3": j["n_nodes"] / V,
            "ends_connected_fraction": j["ends_connected_fraction"], "x_crossings_per_um3": j["x_crossings"] / V,
            "x_touching_fraction": j["x_touching_fraction"],
            "node_degree_counts": {int(k): int(v) for k, v in zip(*np.unique(j["node_degrees"], return_counts=True))}}


# ── comparison ──
def compare(A, B, match_nm=None, points=False):
    """Network B against network A (both Network): lateral position and depth of the matched centre-line points, counts, lengths.
    points=True adds "points": (x, y, z_A, z_B, dxy) of the matched points of A."""
    from scipy.stats import spearmanr
    match_nm = C.NET_MATCH_NM if match_nm is None else match_nm
    PB = np.vstack([resample(q, 0.25) for q in B.rods])
    tree = cKDTree(PB[:, :2])
    PA = np.vstack([resample(q, 0.5) for q in A.rods])
    dist, idx = tree.query(PA[:, :2])
    f = dist <= match_nm
    za, zb = PA[f, 2], PB[idx[f], 2]
    dz = zb - za
    out = {"matched_share_of_A": float(f.mean()), "dxy_median_nm": float(np.median(dist[f])) if f.any() else None,
           "dxy_p90_nm": float(np.percentile(dist[f], 90)) if f.any() else None, "n_points": int(f.sum())}
    if f.sum() >= 3:
        sl, ic = np.polyfit(za, zb, 1)
        off = float(np.median(dz))
        out.update({"dz_median_nm": off, "dz_abs_median_nm": float(np.median(np.abs(dz))),
                    "rms_after_offset_nm": float(np.sqrt(np.mean((dz - off) ** 2))), "slope": float(sl), "intercept_nm": float(ic),
                    "spearman": float(spearmanr(za, zb)[0])})
    back = cKDTree(PA[:, :2]).query(np.vstack([resample(q, 0.5) for q in B.rods])[:, :2])[0]
    out["matched_share_of_B"] = float(np.mean(back <= match_nm))
    out.update({"n_rods": [len(A.rods), len(B.rods)], "n_fibrils": [len(A.fibrils), len(B.fibrils)],
                "length_um": [sum(length3d(q) for q in A.rods) * 1e-3, sum(length3d(q) for q in B.rods) * 1e-3],
                "depth_median_nm": [float(np.median(PA[:, 2])), float(np.median(PB[:, 2]))], "box_nm": [list(A.box), list(B.box)]})
    if points:
        out["points"] = np.column_stack([PA[f, 0], PA[f, 1], za, zb, dist[f]])
    return out


def graph(net):
    """Bead-spring graph of the slab for the expansion and the diffusion states, built as scripts/expansion/expansion_network.image_graph
    builds it for V1 (expand.build: fibrils in field coordinates, radius RECON_FIBRIL_THICKNESS_NM / 2, contact EXPAND_CONTACT_FACTOR x
    thickness, open slab with anchors closer than EXPAND_ANCHOR_MARGIN_NM to a face). Returns (graph, bounds)."""
    from .. import expand as E
    curves, bounds = slab_curves(net)
    d = C.RECON_FIBRIL_THICKNESS_NM
    G = E.build(curves, np.full(len(curves), 0.5 * d), C.EXPAND_CONTACT_FACTOR * d, bounds=bounds,
                anchor_margin=C.EXPAND_ANCHOR_MARGIN_NM)
    return G, np.asarray(bounds, float)


# ── diffusion series of the states (scripts/netzwerke/netzwerke_diffusion.py) ──
def is_stuck(row, stuck_ratio=None):
    """Stop rule of the size series (user, 2026-12-10: "abbrechen, wenn ein partikel stecken bleibt (deff/D0 = 0.001)"): status stuck
    / no room (no periodically percolating pore cluster open to the particle centre, rule of rechne_diffusion_lang) or D/D0 <= stuck_ratio."""
    stuck_ratio = C.NET_STUCK_RATIO if stuck_ratio is None else stuck_ratio
    st = str(row["status"])
    return st == "stuck" or st.startswith("no room") or (st == "simulated" and row["ratio"] <= stuck_ratio)


def series_points(rows, sizes, stuck_ratio=None):
    """{diameter: (D/D0, error, stuck)} of one state from its lang_d<d>.json rows (dict diameter -> row or None), small to large up to
    the first stuck particle; that one and all larger sizes get D/D0 = stuck_ratio, error 0. None if the series is not complete."""
    stuck_ratio = C.NET_STUCK_RATIO if stuck_ratio is None else stuck_ratio
    out = {}
    for i, d in enumerate(sizes):
        r = rows.get(float(d))
        if r is None:
            return None
        if is_stuck(r, stuck_ratio):
            for dd in sizes[i:]:
                out[float(dd)] = (float(stuck_ratio), 0.0, True)
            return out
        out[float(d)] = (float(r["ratio"]), float(r["ratio_se"]), False)
    return out


def mean_over_networks(points):
    """Mean D/D0 per size over the networks (list of series_points dicts) with error SD / sqrt(n) (the bootstrap error for one network),
    number stuck; in_fit = at least one network not stuck (as tab_3d_kennwerte.amsden_fit)."""
    sizes = sorted({d for p in points for d in p})
    out = []
    for d in sizes:
        v = np.array([p[d][:2] for p in points if d in p], float)
        ns = sum(bool(p[d][2]) for p in points if d in p)
        n = len(v)
        out.append({"d_nm": d, "mean": float(v[:, 0].mean()), "err": float(v[0, 1] if n == 1 else v[:, 0].std(ddof=1) / np.sqrt(n)),
                    "n": n, "n_stuck": ns, "in_fit": ns < n})
    return out


def amsden_xi(d_nm, ratio, err, r_f_nm=None):
    """Amsden mesh size xi (nm) with the user's one-parameter fit (_fit_xi of Hydrogel-Data-Analysis, via transport_analysis.user_amsden):
    D/D0 = exp(-pi ((r_s + r_f) / (xi + 2 r_f))^2), r_s = d / 2, r_f = GD_AMSDEN_RF_NM. Returns (xi, error)."""
    from .. import transport_analysis as TA
    r_f_nm = C.GD_AMSDEN_RF_NM if r_f_nm is None else r_f_nm
    xi, xe = TA.user_amsden()._fit_xi(np.asarray(d_nm, float) / 2, np.asarray(ratio, float), np.maximum(np.asarray(err, float), 1e-9),
                                     r_f_nm)
    return float(xi), float(xe)


def amsden_curve(d_nm, xi, r_f_nm=None):
    from .. import transport_analysis as TA
    r_f_nm = C.GD_AMSDEN_RF_NM if r_f_nm is None else r_f_nm
    return TA.user_amsden().amsden_ratio(np.asarray(d_nm, float) / 2, xi, r_f_nm)


# ── where the figure scripts find networks and states ──
def has_v3_states(image):
    """True for the networks whose states scripts/netzwerke/netzwerke_diffusion.py builds: C.NET_IMAGES (20 mg/mL, < 2 nm/px) and, since
    2026-12-22 (states of the 42 mg/mL networks at the two chosen lambdas, user: "bei geeigneten 2 Lambdas"), C.NET_IMAGES_42."""
    return image in C.NET_IMAGES or image in C.NET_IMAGES_42


def state_pipeline(image, pipeline=None):
    """Pipeline whose states an image has: has_v3_states images the requested one (default C.RECON_PIPELINE); every other image
    (42 mg/mL outside NET_IMAGES_42, 20 mg/mL coarser than 2 nm/px) was reconstructed only with V1, so "torch" (archive)."""
    return (pipeline or C.RECON_PIPELINE) if has_v3_states(image) else "torch"


def state_dir(image, lam=1.0, pipeline=None):
    """Folder of the diffusion state of an image at lambda: C.NET_STATE_OUT/<pipeline>/<image>/lam<lambda> for has_v3_states images
    (scripts/netzwerke/netzwerke_diffusion.py); the frozen V1 state TORCH_SIM_ARCHIVE/Zustaende/<image>/lam<lambda> for the others."""
    pipe = state_pipeline(image, pipeline)
    if has_v3_states(image):
        return Path(C.NET_STATE_OUT) / pipe / image / f"lam{lam:.6f}"
    return Path(C.TORCH_SIM_ARCHIVE) / "Zustaende" / image / f"lam{lam:.6f}"


def v1_summary(image):
    """summary.json of the V1 batch reconstruction of an image (signal, pixel size, ...), from the archive."""
    return json.loads((Path(C.TORCH_SIM_ARCHIVE) / "Bilder" / image / "summary.json").read_text(encoding="utf-8"))


# ── empirical depth model of the Gauss Simulation from the observed brightness (user, 2026-12-10: "ein empirisches Tiefenmodell
#    finden, sodass die fibrillen besser passen") ──
def centre_brightness(image, smooth_nm, cross_nm, step=0.5):
    """Observed brightness along the V3 centre lines of an image (only the parts inside the image field), relative to the I_max of the
    V3 fit: the image (observed.npy of GAUSS_SIM_OUT, the field that was fitted) smoothed by 1 px, sampled at the centre line every
    `step` nm, smoothed along the line with a Gaussian of SD smooth_nm. At an X crossing (two lines closer than 0.4 nm, both
    continuing >= 15 nm) the pixel shows the fibril on top only: on the darker of the two (lower mean brightness 6-12 nm on either
    side) the values within cross_nm of the crossing are replaced by the straight line between its values just outside (cross_nm = 0:
    no replacement). Returns list of (xy in image nm (n x 2), relative brightness (n,)), pixel size, field (W, H, origin)."""
    d = gauss_dir(image)
    rz = json.loads((d / "rods_z.json").read_text(encoding="utf-8"))
    i_max = json.loads((d / "summary.json").read_text(encoding="utf-8"))["i_max"]
    px = float(rz["meta"]["pixel_nm"])
    W, H = (float(v) for v in rz["meta"]["field_nm"])
    ox, oy = (float(v) * px for v in rz["meta"]["field_origin_px"])
    out = brightness_along(np.load(d / "observed.npy"), [np.column_stack([r["x_nm"], r["y_nm"]]) for r in rz["rods"]], px, i_max,
                           smooth_nm, cross_nm, step)
    return [(q + [ox, oy], I) for q, I in out], px, (W, H, (ox, oy))


def brightness_along(observed, rods_xy, px, i_max, smooth_nm, cross_nm, step=0.5):
    """Core of centre_brightness for arrays: observed field image, rods as N x 2 centre lines in field nm; returns list of
    (xy in field nm, relative brightness), only the parts inside the field (also used by occlusion_batch.py)."""
    from scipy.ndimage import gaussian_filter, gaussian_filter1d, map_coordinates
    img = gaussian_filter(np.asarray(observed, float), 1.0)
    H, W = img.shape[0] * px, img.shape[1] * px
    lines = []
    for r in rods_xy:
        for q in _clip_lines([np.asarray(r, float)[:, :2]], 0.0, W - px, 0.0, H - px, min_pts=4, step=step):
            raw = map_coordinates(img, [q[:, 1] / px, q[:, 0] / px], order=1, mode="nearest") / i_max
            lines.append([q, raw])
    if cross_nm > 0 and len(lines) > 1:
        P = np.vstack([q for q, _ in lines])
        O = np.concatenate([np.full(len(q), k) for k, (q, _) in enumerate(lines)])
        A = np.concatenate([np.arange(len(q)) * step for q, _ in lines])
        pairs = cKDTree(P).query_pairs(0.4, output_type="ndarray")
        pairs = pairs[O[pairs[:, 0]] != O[pairs[:, 1]]] if len(pairs) else pairs
        seen, masks = set(), [np.zeros(len(q), bool) for q, _ in lines]

        def side(k, a0):
            a = np.arange(len(lines[k][0])) * step
            m = (np.abs(a - a0) >= 6) & (np.abs(a - a0) <= 12)
            return np.median(lines[k][1][m]) if m.any() else np.nan
        for a, b in pairs:
            ka, kb = int(O[a]), int(O[b])
            key = (min(ka, kb), max(ka, kb))
            La, Lb = (len(lines[ka][0]) - 1) * step, (len(lines[kb][0]) - 1) * step
            if key in seen or min(A[a], La - A[a]) < 15 or min(A[b], Lb - A[b]) < 15:
                continue
            seen.add(key)
            low, a0 = (ka, A[a]) if side(ka, A[a]) < side(kb, A[b]) else (kb, A[b])
            masks[low] |= np.abs(np.arange(len(lines[low][0])) * step - a0) < cross_nm
        for (q, raw), m in zip(lines, masks):
            if m.any() and (~m).sum() >= 2:
                t = np.arange(len(raw))
                raw[m] = np.interp(t[m], t[~m], raw[~m])
    out = []
    for q, raw in lines:
        I = gaussian_filter1d(raw, smooth_nm / step, mode="nearest") if smooth_nm > 0 else raw
        out.append((q, I))
    return out


def empirical_network(image, a, b, D, smooth_nm, cross_nm):
    """Gauss Simulation network with the empirical depth law z = D (a - b I), I = centre_brightness (relative to I_max), clipped to
    0 .. D; rods = the V3 centre lines inside the field, slab depth D."""
    lines, px, (W, H, origin) = centre_brightness(image, smooth_nm, cross_nm)
    rods = [np.column_stack([q, np.clip(D * (a - b * I), 0.0, D)]) for q, I in lines]
    return Network(image, "gauss", rods, rods, (W, H, float(D)), px, origin,
                   {"depth_law": "empirical", "a": a, "b": b, "D_nm": D, "smooth_nm": smooth_nm, "cross_nm": cross_nm})
