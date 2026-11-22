"""
Artificial expansion of a fibril network (user, 2026-11-10, docs/task_data_chapter_expansion.md). Purely geometric: no interaction
model (no excluded volume, no material constants); the network is scaled by a factor lambda and every fibril is then moved so that
its length, its curvature and the distances between its junctions stay as close as possible to the original, while the junctions
(contacts between fibrils) stay contacts.

Representation (Graph): every fibril is a chain of beads (spacing ~step, the exact contour length is kept); a junction is a pair of
beads on two different chains closer than contact_nm (the contact rule of the reconstruction statistics, 1.5 fibril thicknesses);
along a contact zone only the closest pair is kept (one junction per crossing, one per ~2 contact_nm along a parallel run).

Constraints, each as a dimensionless squared residual averaged over its class:
  length      r = |b| / b0 - 1                         per bond (bead to bead)
  curvature   (u - u0)^2 / <u0^2>,  u = |t(k + s) - t(k)| per bead and per scale s (EXPAND_CURV_SCALES_NM): the chord between
              unit tangents s apart (= 2 sin(theta / 2)); several scales so that a chain cannot keep its local bending angle by
              twisting into a zigzag (torsion) while losing its shape
  junction distance  (|D| - D0) / max(D0, d)           between consecutive junctions along the same chain
  contact     (|c| - c0) / d                           between the two beads of every junction (minimum image)
E = w_len <r_len^2> + w_curv <...> + w_jd <r_jd^2> + w_contact <r_c^2>. The expansion is imposed by the boundary: periodic networks
expand their box (L -> lambda L, contacts across the box faces pull the network along); open networks (reconstructed SEM slab) keep
the beads near the faces of the field of view on the affine map x -> c + lambda (x - c) (anchors: the network continues outside).
lambda is raised in steps (continuation); every step starts from the affine map of the previous solution and is solved as a
minimisation of E (scipy L-BFGS-B with the analytic gradient 2 J^T r).

If all four classes can be kept at a given lambda, the expansion is geometrically consistent; residuals that stay large show which
boundary conditions contradict each other (inventory() gives the counts behind it, e.g. the slack contour / end-to-end of the
segments between junctions and the Maxwell count of rigid fibrils pinned at their junctions).
Volume fraction: phi = sum(contour x pi r^2) / V, V = lambda^3 V0 (overlaps not removed; with kept lengths phi = phi0 / lambda^3).
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
from scipy.spatial import cKDTree

from . import config as C


# ── construction ──

def resample_chain(P, step):
    """Resample a polyline at equal arc length, n = ceil(L / step) segments (exact contour length kept)."""
    P = np.asarray(P, float)
    s = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    n = max(int(np.ceil(s[-1] / step)), 1)
    si = np.linspace(0.0, s[-1], n + 1)
    return np.column_stack([np.interp(si, s, P[:, k]) for k in range(3)])


def _min_image(v, box):
    return v if box is None else v - box * np.round(v / box)


@dataclass
class Graph:
    X0: np.ndarray                      # (N, 3) beads, nm; chains contiguous and unwrapped
    starts: np.ndarray                  # (n_chains + 1,) bead offsets of the chains
    radius: np.ndarray                  # (n_chains,) fibril radius, nm
    junctions: np.ndarray               # (Nj, 2) bead pairs on different chains in contact
    box: np.ndarray | None              # periodic box (3,), None = open
    anchors: np.ndarray                 # (N,) bool: beads held on the affine map (open networks)
    centre: np.ndarray                  # (3,) centre of the affine map
    volume0: float                      # reference volume (box or field of view x depth), nm^3
    contact_nm: float
    scales: tuple                       # curvature scales in bonds
    extra: dict = field(default_factory=dict)

    @property
    def n_chains(self):
        return len(self.starts) - 1

    @property
    def chain(self):
        return np.repeat(np.arange(self.n_chains), np.diff(self.starts))

    def chains(self, X=None):
        X = self.X0 if X is None else X
        return [X[a:b] for a, b in zip(self.starts[:-1], self.starts[1:])]

    @property
    def d_ref(self):
        return 2.0 * float(np.mean(self.radius))


def find_junctions(X, starts, contact_nm, step, box=None):
    """Bead pairs on different chains closer than contact_nm; per pair of chains only the closest pair of each contact zone
    (pairs whose bead indices on both chains lie within 2 contact_nm / step of an accepted pair belong to its zone)."""
    chain = np.repeat(np.arange(len(starts) - 1), np.diff(starts))
    Xw = X if box is None else X - box * np.floor(X / box)
    if box is not None:
        Xw = np.where(Xw >= box, Xw - box, Xw)
    tree = cKDTree(Xw, boxsize=box)
    pairs = tree.query_pairs(contact_nm, output_type="ndarray")
    if len(pairs) == 0:
        return np.zeros((0, 2), int)
    pairs = pairs[chain[pairs[:, 0]] != chain[pairs[:, 1]]]
    d = np.linalg.norm(_min_image(X[pairs[:, 1]] - X[pairs[:, 0]], box), axis=1)
    order = np.argsort(d, kind="stable")
    zone = int(np.ceil(2.0 * contact_nm / step))
    acc, out = {}, []
    for a, b in pairs[order]:
        ca, cb = chain[a], chain[b]
        if ca > cb:
            a, b, ca, cb = b, a, cb, ca
        ia, ib = a - starts[ca], b - starts[cb]
        lst = acc.setdefault((ca, cb), [])
        if any(abs(ia - ja) <= zone and abs(ib - jb) <= zone for ja, jb in lst):
            continue
        lst.append((ia, ib))
        out.append((a, b))
    return np.array(out, int).reshape(-1, 2)


def build(curves, radii, contact_nm, step=None, box=None, bounds=None, anchor_margin=None, scales_nm=None, volume0=None):
    """Graph from centre lines (list of (n, 3) arrays in nm, unwrapped). Periodic: box (3,). Open: bounds ((x0, x1), (y0, y1),
    (z0, z1)) of the field of view; beads closer than anchor_margin to a face (or outside) are anchors."""
    step = C.EXPAND_STEP_NM if step is None else step
    scales_nm = C.EXPAND_CURV_SCALES_NM if scales_nm is None else scales_nm
    P = [resample_chain(c, step) for c in curves]
    keep = [k for k, p in enumerate(P) if np.linalg.norm(np.diff(p, axis=0), axis=1).sum() >= 2 * step]   # shorter pieces (e.g. end
    # bridges of the generator below 2 step) collapse under load; their two ends are within contact distance, so the connection stays
    # as a junction of the neighbouring chains
    P = [P[k] for k in keep]
    radii = np.asarray(radii, float)[keep]
    starts = np.concatenate([[0], np.cumsum([len(p) for p in P])])
    X = np.vstack(P)
    box = None if box is None else np.asarray(box, float)
    J = find_junctions(X, starts, contact_nm, step, box)
    if box is not None:
        anchors = np.zeros(len(X), bool)
        centre = np.zeros(3)
        V0 = float(np.prod(box))
    else:
        b = np.asarray(bounds, float)
        lo, hi = b[:, 0], b[:, 1]
        anchors = np.any((X < lo + anchor_margin) | (X > hi - anchor_margin), axis=1)
        centre = 0.5 * (lo + hi)
        V0 = float(np.prod(hi - lo)) if volume0 is None else float(volume0)
    sc = tuple(sorted({max(int(round(s / step)), 1) for s in scales_nm}))
    extra = {"step_nm": step, "kept_chains": keep}
    if box is None:
        extra["bounds"] = np.asarray(bounds, float)
    return Graph(X, starts, radii, J, box, anchors, centre, V0, float(contact_nm), sc, extra)


# ── topology (index arrays and rest values) ──

def topology(G: Graph):
    """Index arrays of all constraints and their rest values on G.X0."""
    X, st = G.X0, G.starts
    b0i = np.concatenate([np.arange(a, b - 1) for a, b in zip(st[:-1], st[1:])])
    bond_chain = G.chain[b0i]
    bv = X[b0i + 1] - X[b0i]
    b0 = np.sqrt(np.sum(bv * bv, axis=1) + EPS_NM ** 2)           # same smoothing as in _parts
    t = bv / b0[:, None]
    curv = []
    for s in G.scales:
        k = np.arange(len(b0i) - s)
        k = k[bond_chain[k] == bond_chain[k + s]]
        u0 = np.linalg.norm(t[k + s] - t[k], axis=1)
        curv.append((k, s, u0))
    # consecutive junctions along every chain
    jb = np.unique(G.junctions.ravel()) if len(G.junctions) else np.zeros(0, int)
    jc = G.chain[jb]
    jd = []
    for c in np.unique(jc):
        bb = np.sort(jb[jc == c])
        jd += [(bb[i], bb[i + 1]) for i in range(len(bb) - 1)]
    jd = np.array(jd, int).reshape(-1, 2)
    D0 = np.linalg.norm(X[jd[:, 1]] - X[jd[:, 0]], axis=1) if len(jd) else np.zeros(0)
    c0 = np.linalg.norm(_min_image(X[G.junctions[:, 1]] - X[G.junctions[:, 0]], G.box), axis=1) if len(G.junctions) else np.zeros(0)
    return {"b0i": b0i, "b0": b0, "bond_chain": bond_chain, "curv": curv, "jd": jd, "D0": D0, "c0": c0}


# ── inventory of the original geometry ──

def junction_nodes(G: Graph):
    """Junction clusters (pairs sharing a bead or lying within contact_nm along a chain belong to one node) and their degree
    (arms: 2 per chain passing through, 1 per chain ending within contact_nm)."""
    J = G.junctions
    if len(J) == 0:
        return np.zeros(0, int), np.zeros(0, int)
    nb = len(J)
    parent = np.arange(nb)

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    Y = np.vstack([G.X0[J[:, 0]], G.X0[J[:, 1]]])
    if G.box is not None:
        Y = Y - G.box * np.floor(Y / G.box)
        Y = np.where(Y >= G.box, Y - G.box, Y)
    for i, j in cKDTree(Y, boxsize=G.box).query_pairs(G.contact_nm):
        a, b = find(i % nb), find(j % nb)
        if a != b:
            parent[a] = b
    lab = np.array([find(i) for i in range(nb)])
    _, lab = np.unique(lab, return_inverse=True)
    chain = G.chain
    half = int(np.ceil(G.contact_nm / G.extra["step_nm"]))
    deg = np.zeros(lab.max() + 1, int)
    seen = set()
    for k, (a, b) in enumerate(J):
        for bead in (a, b):
            c = chain[bead]
            if (lab[k], c) in seen:
                continue
            seen.add((lab[k], c))
            i, n = bead - G.starts[c], G.starts[c + 1] - G.starts[c]
            deg[lab[k]] += 1 if (i < half or n - 1 - i < half) else 2
    return lab, deg


def inventory(G: Graph, T=None):
    """Original geometry: fibril lengths, segments between junctions (contour, end-to-end, slack), curvature per scale,
    junction topology and the Maxwell counts."""
    T = topology(G) if T is None else T
    X, st, step = G.X0, G.starts, G.extra["step_nm"]
    contour = np.array([np.linalg.norm(np.diff(c, axis=0), axis=1).sum() for c in G.chains()])
    cum = np.concatenate([[0.0], np.cumsum(T["b0"])])                  # arc position of every bead (per bond index)
    arc = np.zeros(len(X))
    for c, (a, b) in enumerate(zip(st[:-1], st[1:])):
        bi0 = a - c                                                     # first bond of chain c in the bond array
        arc[a:b] = cum[bi0:bi0 + (b - a)] - cum[bi0]
    seg_L = arc[T["jd"][:, 1]] - arc[T["jd"][:, 0]] if len(T["jd"]) else np.zeros(0)
    seg_R = T["D0"]
    curv = {}
    for k, s, u0 in T["curv"]:
        th = 2 * np.degrees(np.arcsin(np.clip(u0 / 2, 0, 1)))
        curv[f"{s * step:g}"] = {"theta_deg_mean": float(th.mean()), "theta_deg_rms": float(np.sqrt(np.mean(th ** 2))),
                                 "kappa_mean_per_nm": float(np.mean(np.radians(th)) / (s * step)), "n": int(len(th))}
    lab, deg = junction_nodes(G)
    has_j = np.zeros(G.n_chains, bool)
    if len(G.junctions):
        has_j[np.unique(G.chain[G.junctions.ravel()])] = True
    n_j = len(G.junctions)
    n_nodes = int(lab.max() + 1) if len(lab) else 0
    n_seg = len(T["jd"])
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    if n_j:
        A = coo_matrix((np.ones(n_j), (G.chain[G.junctions[:, 0]], G.chain[G.junctions[:, 1]])), shape=(G.n_chains, G.n_chains))
        ncomp, comp = connected_components(A, directed=False)
        Lc = np.bincount(comp, weights=contour)
        largest = float(Lc.max() / contour.sum())
    else:
        ncomp, largest = G.n_chains, float(contour.max() / contour.sum())
    return {"n_chains": G.n_chains, "contour_nm": contour, "contour_total_nm": float(contour.sum()),
            "chains_with_junction": int(has_j.sum()), "n_junctions": n_j, "n_nodes": n_nodes, "node_degree": deg,
            "junctions_per_um": n_j / contour.sum() * 1000.0,
            "segment_contour_nm": seg_L, "segment_end_to_end_nm": seg_R,
            "segment_slack": np.where(seg_R > 0, seg_L / np.maximum(seg_R, 1e-9), np.inf),
            "curvature": curv, "components": int(ncomp), "largest_component_length_share": largest,
            # rigid fibrils pinned at their junctions (6 dof per chain, 3 constraints per junction, 6 rigid-body modes)
            "maxwell_rigid_fibrils": int(6 * has_j.sum() - 3 * n_j - 6),
            # central-force frame of the junction graph (3 dof per node, 1 constraint per segment between junctions)
            "maxwell_central_force": int(3 * n_nodes - n_seg - 6), "n_segments": n_seg,
            "phi": volume_fraction(G, G.X0, 1.0), "volume0_nm3": G.volume0}


def volume_fraction(G: Graph, X, lam):
    """sum(contour x pi r^2) / (lambda^3 V0): overlaps of tubes are not removed."""
    contour = np.array([np.linalg.norm(np.diff(c, axis=0), axis=1).sum() for c in G.chains(X)])
    return float(np.sum(contour * np.pi * G.radius ** 2) / (lam ** 3 * G.volume0))


# ── expansion (energy = squared norm of the stacked, weighted residual vector; analytic gradient) ──

EPS_NM = 0.1          # smoothing of |c| and |b| at zero (contacts of touching axes, collapsing bonds)


def _parts(X, T, G, lam):
    """Residuals of the four classes and the intermediates of their derivatives."""
    bi = T["b0i"]
    b = X[bi + 1] - X[bi]
    lb = np.sqrt(np.sum(b * b, axis=1) + EPS_NM ** 2)           # smoothed |b|: a collapsing bond keeps a finite tangent
    t = b / lb[:, None]
    out = {"lb": lb, "t": t, "r_len": lb / T["b0"] - 1.0, "curv": []}
    for k, s, u0 in T["curv"]:
        w = t[k + s] - t[k]
        u = np.sqrt(np.sum(w * w, axis=1) + 1e-12)
        norm = float(np.mean(u0 ** 2)) if len(u0) else 1.0
        out["curv"].append((k, s, w, u, (u - u0) / np.sqrt(norm), norm))
    jd = T["jd"]
    v = X[jd[:, 1]] - X[jd[:, 0]]
    D = np.linalg.norm(v, axis=1)
    out["jd"] = (v, D, (D - T["D0"]) / np.maximum(T["D0"], G.d_ref))
    J = G.junctions
    c = _min_image(X[J[:, 1]] - X[J[:, 0]], None if G.box is None else lam * G.box)
    cl = np.sqrt(np.sum(c * c, axis=1) + EPS_NM ** 2)
    c0 = np.sqrt(T["c0"] ** 2 + EPS_NM ** 2)
    out["contact"] = (c, cl, (cl - c0) / G.d_ref)
    return out


def _weights(T, w):
    """Factors that turn the class means into one sum of squares."""
    n = lambda a: max(len(a), 1)
    ncv = max(len(T["curv"]), 1)
    return {"length": np.sqrt(w["length"] / n(T["b0"])),
            "curvature": [np.sqrt(w["curvature"] / ncv / n(u0)) for _, _, u0 in T["curv"]],
            "junction_distance": np.sqrt(w["junction_distance"] / n(T["D0"])),
            "contact": np.sqrt(w["contact"] / n(T["c0"]))}


def _residual_vector(p, wf):
    r = [wf["length"] * p["r_len"]]
    r += [f * q[4] for f, q in zip(wf["curvature"], p["curv"])]
    r += [wf["junction_distance"] * p["jd"][2], wf["contact"] * p["contact"][2]]
    return np.concatenate(r)


def _terms(p, T, G, wf):
    """Derivative terms of the residual vector: list of (row indices, bead indices, d r_row / d x_bead (m, 3)) and the row count."""
    terms = []
    row0 = 0
    bi, t, lb = T["b0i"], p["t"], p["lb"]
    rr = np.arange(len(bi)) + row0
    g = wf["length"] * t / T["b0"][:, None]
    terms += [(rr, bi + 1, g), (rr, bi, -g)]
    row0 += len(bi)
    for f, (k, s, w, u, _, norm) in zip(wf["curvature"], p["curv"]):
        q = k + s
        a = w / u[:, None]
        fac = f / np.sqrt(norm)
        gq = fac * (a - t[q] * np.sum(t[q] * a, axis=1)[:, None]) / lb[q][:, None]
        gp = fac * (a - t[k] * np.sum(t[k] * a, axis=1)[:, None]) / lb[k][:, None]
        rr = np.arange(len(k)) + row0
        terms += [(rr, bi[q] + 1, gq), (rr, bi[q], -gq), (rr, bi[k] + 1, -gp), (rr, bi[k], gp)]
        row0 += len(k)
    v, D, _ = p["jd"]
    rr = np.arange(len(D)) + row0
    e = wf["junction_distance"] * v / np.maximum(D, 1e-12)[:, None] / np.maximum(T["D0"], G.d_ref)[:, None]
    terms += [(rr, T["jd"][:, 1], e), (rr, T["jd"][:, 0], -e)]
    row0 += len(D)
    c, cl, _ = p["contact"]
    rr = np.arange(len(cl)) + row0
    e = wf["contact"] * c / cl[:, None] / G.d_ref
    terms += [(rr, G.junctions[:, 1], e), (rr, G.junctions[:, 0], -e)]
    row0 += len(cl)
    return terms, row0


def _jacobian(p, T, G, wf, nbead):
    """Sparse Jacobian d r / d X (rows = residual vector, columns = 3 x bead)."""
    from scipy.sparse import csr_matrix
    terms, nrow = _terms(p, T, G, wf)
    rows = np.concatenate([np.repeat(rr, 3) for rr, _, _ in terms])
    cols = np.concatenate([(3 * bb[:, None] + np.arange(3)).ravel() for _, bb, _ in terms])
    vals = np.concatenate([g.ravel() for _, _, g in terms])
    return csr_matrix((vals, (rows, cols)), shape=(nrow, 3 * nbead))


def _gradient(p, T, G, wf, r, nbead):
    """d (r . r) / d X = 2 J^T r, accumulated per bead without forming J."""
    terms, _ = _terms(p, T, G, wf)
    idx = np.concatenate([(3 * bb[:, None] + np.arange(3)).ravel() for _, bb, _ in terms])
    val = np.concatenate([(r[rr][:, None] * g).ravel() for rr, _, g in terms])
    return 2.0 * np.bincount(idx, weights=val, minlength=3 * nbead).reshape(-1, 3)


def energy(G: Graph, T, X, lam, w):
    """E = sum of the weighted class means (as in the module docstring)."""
    return float(np.sum(_residual_vector(_parts(X, T, G, lam), _weights(T, w)) ** 2))


def _solve(G, T, X, lam, w, max_iter):
    """L-BFGS-B on E with the analytic gradient (the stiff, near-singular problem converges faster this way than with the
    trust-region least-squares solver: 013, lambda 1.1: E 0.0961 after 2000 and 0.0959 after 8000 iterations)."""
    from scipy.optimize import minimize
    free = ~G.anchors
    if not free.any():
        return X, {"nit": 0, "message": "all anchored"}
    wf = _weights(T, w)
    Xf = X.copy()
    n = len(Xf)

    def fg(x):
        Y = Xf.copy()
        Y[free] = x.reshape(-1, 3)
        p = _parts(Y, T, G, lam)
        r = _residual_vector(p, wf)
        return float(r @ r), _gradient(p, T, G, wf, r, n)[free].ravel()
    res = minimize(fg, X[free].ravel(), jac=True, method="L-BFGS-B",
                   options={"maxiter": max_iter, "maxfun": int(1.3 * max_iter), "maxcor": 30, "ftol": 1e-15, "gtol": 1e-12})
    Y = Xf.copy()
    Y[free] = res.x.reshape(-1, 3)
    return Y, {"nit": int(res.nit), "message": str(res.message)}


def expand(G: Graph, lams, weights, T=None, step=None, max_iter=None, log=None, device=None):
    """Quasi-static expansion: lambda raised from 1 in steps of at most `step`; every step starts from the affine map of the previous
    solution (anchors on the affine map of the original) and is minimised (L-BFGS-B, analytic gradient). Returns {lambda: (X, metrics)}
    for the requested lams. weights: dict length / curvature / junction_distance / contact. (device: not used.)"""
    T = topology(G) if T is None else T
    step = C.EXPAND_LAMBDA_STEP if step is None else step
    max_iter = C.EXPAND_MAX_ITER if max_iter is None else max_iter
    targets = sorted(set(float(l) for l in lams))
    grid = [1.0]
    for lt in targets:
        while grid[-1] < lt - 1e-12:
            grid.append(min(grid[-1] + step, lt))
    out, X, lam_prev = {}, G.X0.copy(), 1.0
    for lam in grid:
        X = G.centre + (lam / lam_prev) * (X - G.centre)
        X[G.anchors] = G.centre + lam * (G.X0[G.anchors] - G.centre)
        lam_prev = lam
        X, info = _solve(G, T, X, lam, weights, max_iter)
        if any(abs(lam - lt) < 1e-9 for lt in targets):
            met = metrics(G, T, X, lam, weights) | {"solver": info}
            out[round(lam, 6)] = (X.copy(), met)
            if log:
                log(f"    lambda {lam:.3f}: E {met['energy']:.3g} | length rms {100 * met['length_strain_rms']:.2f} % | curvature "
                    f"rms {100 * met['curvature_rel_rms']:.1f} % | junction distance rms {100 * met['junction_distance_rel_rms']:.1f} % | "
                    f"contact rms {met['contact_rms_nm']:.2f} nm, broken {100 * met['contacts_broken_fraction']:.1f} % | phi {met['phi']:.4f}"
                    f" | iterations {info['nit']}")
    return out


def metrics(G: Graph, T, X, lam, weights=None):
    """Residual statistics of an expanded configuration. Open networks: only elements with at least one free bead count (an element
    whose beads are all anchors follows the affine map by construction and would only report lambda - 1)."""
    p = _parts(X, T, G, lam)
    A = G.anchors
    bi = T["b0i"]
    fb = ~(A[bi] & A[bi + 1])
    curv, rel = {}, []
    for (k, s, u0), q in zip(T["curv"], p["curv"]):
        f = ~(A[bi[k]] & A[bi[k] + 1] & A[bi[k + s]] & A[bi[k + s] + 1])
        th0 = 2 * np.degrees(np.arcsin(np.clip(u0[f] / 2, 0, 1)))
        th = 2 * np.degrees(np.arcsin(np.clip(np.linalg.norm(q[2][f], axis=1) / 2, 0, 1)))
        r = q[4][f]
        curv[f"{s * G.extra['step_nm']:g}"] = {"dtheta_rms_deg": float(np.sqrt(np.mean((th - th0) ** 2))),
                                               "theta0_rms_deg": float(np.sqrt(np.mean(th0 ** 2))),
                                               "theta_rms_deg": float(np.sqrt(np.mean(th ** 2))), "rel_rms": float(np.sqrt(np.mean(r ** 2)))}
        rel.append(float(np.sqrt(np.mean(r ** 2))))
    r_len = p["r_len"][fb]
    fj = ~(A[T["jd"][:, 0]] & A[T["jd"][:, 1]]) if len(T["jd"]) else np.zeros(0, bool)
    _, D, r_jd = p["jd"]
    D, r_jd = D[fj], r_jd[fj]
    fc = ~(A[G.junctions[:, 0]] & A[G.junctions[:, 1]]) if len(G.junctions) else np.zeros(0, bool)
    c, cl, r_c = p["contact"]
    c, r_c = c[fc], r_c[fc]
    jd_ratio = D / np.maximum(T["D0"][fj], 1e-9)
    m = {"lambda": lam, "energy": energy(G, T, X, lam, weights) if weights else None, "free_bond_fraction": float(fb.mean()),
         "length_strain_rms": float(np.sqrt(np.mean(r_len ** 2))), "length_strain_p95": float(np.percentile(np.abs(r_len), 95)),
         "contour_change": float(np.sum(p["lb"]) / np.sum(T["b0"]) - 1.0),
         "curvature_rel_rms": float(np.sqrt(np.mean(np.square(rel)))) if rel else 0.0, "curvature": curv,
         "junction_distance_rel_rms": float(np.sqrt(np.mean(r_jd ** 2))) if len(r_jd) else 0.0,
         "junction_distance_ratio_median": float(np.median(jd_ratio)) if len(jd_ratio) else None,
         "contact_rms_nm": float(np.sqrt(np.mean((r_c * G.d_ref) ** 2))) if len(r_c) else 0.0,
         "contacts_broken_fraction": float(np.mean(np.linalg.norm(c, axis=1) > G.contact_nm)) if len(r_c) else 0.0,
         "phi": volume_fraction(G, X, lam), "phi0": volume_fraction(G, G.X0, 1.0)}
    if G.box is None:                                                   # effective expansion of the free junction beads
        jb = np.unique(G.junctions.ravel()) if len(G.junctions) else np.zeros(0, int)
        jb = jb[~A[jb]]
        if len(jb):
            a_, x_ = G.X0[jb] - G.centre, X[jb] - G.centre
            m["lambda_eff_free_junctions"] = float(np.sum(a_ * x_) / np.sum(a_ * a_))
    return m


def to_network(G: Graph, X, lam, params, kind="fibril"):
    """hydrosim.network.Network of an expanded periodic graph: the chains plus a straight contact piece at every junction that is
    still a contact (axes closer than contact_nm; released contacts get no piece, it would be material that is not there)."""
    from dataclasses import replace
    from .network import Network
    lines, rads, kinds = [], [], []
    for c, ch in enumerate(G.chains(X)):
        lines.append(ch.copy())
        rads.append(G.radius[c])
        kinds.append(kind)
    chain = G.chain
    for a, b in G.junctions:
        v = _min_image(X[b] - X[a], lam * G.box)
        if np.linalg.norm(v) > G.contact_nm:
            continue
        lines.append(np.vstack([X[a], X[a] + v]))
        rads.append(0.5 * (G.radius[chain[a]] + G.radius[chain[b]]))
        kinds.append("contact")
    p = replace(params, box=tuple(float(v) for v in lam * G.box))
    return Network(p, lines, np.asarray(rads, float), kinds, {"fibrils": int(G.n_chains), "expanded_lambda": float(lam)})


# ── expansion in z only (user, 2026-11-11: "eine Version, in der nur z aufgebläht wird ... Die Parameter, die man aus dem SEM-Bild
#    herauslesen kann bezüglich der Länge zwischen den Kreuzungen und auch die Kurvigkeit, soll erhalten bleiben"; "eher Kontakterhalt
#    als Längenerhalt") ──
#
# x and y of every bead stay as reconstructed (so everything the SEM image shows - the projected lengths between crossings and the
# projected curvature - is kept exactly). Only z changes: every bond wants its z increment scaled by lambda_z (the affine expansion
# along z), every junction keeps the z offset of its two beads (the contact stays the same contact). This is a linear least-squares
# problem in z: bonds with weight 1, junctions as (numerically) hard constraints, a vanishing pull to the affine map fixes the free
# z translation of every connected piece. No model weights: the contact weight and the gauge only have to be large / small enough.
# Periodic boxes expand along z (Lz -> lambda_z Lz); a contact across a z face keeps its offset plus the image shift lambda_z Lz.

Z_CONTACT_WEIGHT = 1e4          # numerical: makes the contact offsets exact to ~1e-4 nm (checked in the test)
Z_GAUGE_WEIGHT = 1e-8           # numerical: fixes the free z translation of each connected piece


def expand_z(G: Graph, lam_z, T=None):
    """Bead positions after the expansion by lam_z along z (x, y unchanged)."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.linalg import spsolve
    T = topology(G) if T is None else T
    X0 = G.X0
    z0 = X0[:, 2]
    N = len(X0)
    bi = T["b0i"]
    rows, cols, vals, rhs, w = [], [], [], [], []
    nb = len(bi)
    r = np.arange(nb)
    rows += [r, r]
    cols += [bi + 1, bi]
    vals += [np.ones(nb), -np.ones(nb)]
    rhs.append(lam_z * (z0[bi + 1] - z0[bi]))
    w.append(np.ones(nb))
    J = G.junctions
    if len(J):
        dz = z0[J[:, 1]] - z0[J[:, 0]]
        if G.box is not None:
            Lz = G.box[2]
            v = dz - Lz * np.round(dz / Lz)
            target = v + np.round((dz - v) / Lz) * lam_z * Lz
        else:
            target = dz
        r = nb + np.arange(len(J))
        rows += [r, r]
        cols += [J[:, 1], J[:, 0]]
        vals += [np.ones(len(J)), -np.ones(len(J))]
        rhs.append(target)
        w.append(np.full(len(J), Z_CONTACT_WEIGHT))
    r = nb + len(J) + np.arange(N)
    rows.append(r)
    cols.append(np.arange(N))
    vals.append(np.ones(N))
    cz = G.centre[2] if G.box is None else 0.0
    rhs.append(cz + lam_z * (z0 - cz))
    w.append(np.full(N, Z_GAUGE_WEIGHT))
    rows, cols, vals = np.concatenate(rows), np.concatenate(cols), np.concatenate(vals)
    rhs, w = np.concatenate(rhs), np.concatenate(w)
    A = coo_matrix((vals, (rows, cols)), shape=(len(rhs), N)).tocsr()
    AtW = A.T.multiply(w).tocsr()
    z = spsolve((AtW @ A).tocsc(), AtW @ rhs)
    X = X0.copy()
    X[:, 2] = z
    return X


def volume_fraction_z(G: Graph, X, lam_z):
    """sum(contour x pi r^2) / (lambda_z V0) for an expansion along z only (overlaps not removed)."""
    contour = np.array([np.linalg.norm(np.diff(c, axis=0), axis=1).sum() for c in G.chains(X)])
    return float(np.sum(contour * np.pi * G.radius ** 2) / (lam_z * G.volume0))


def lambda_z_for_phi(G: Graph, phi_target, T=None, lo=1.0, hi=40.0, tol=1e-4):
    """lambda_z with volume_fraction_z = phi_target (bisection; the 3D contour grows with lambda_z, phi falls monotonically)."""
    T = topology(G) if T is None else T
    f = lambda lz: volume_fraction_z(G, expand_z(G, lz, T), lz) - phi_target
    if f(lo) <= 0:
        return lo
    if f(hi) > 0:
        raise ValueError(f"phi {phi_target} not reached below lambda_z {hi}")
    while hi - lo > tol * lo:
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if f(mid) > 0 else (lo, mid)
    return 0.5 * (lo + hi)


def metrics_z(G: Graph, T, X, lam_z):
    """What the z expansion changes: 3D bond length and contour, 3D curvature, 3D distances between consecutive junctions, contact
    distances, fibril inclination to the image plane, volume fraction. Projected (x, y) quantities are unchanged by construction."""
    bi = T["b0i"]
    b = np.linalg.norm(X[bi + 1] - X[bi], axis=1)
    b0 = np.linalg.norm(G.X0[bi + 1] - G.X0[bi], axis=1)
    ok = b0 > 1e-9
    strain = b[ok] / b0[ok] - 1
    t = (X[bi + 1] - X[bi]) / np.maximum(b, 1e-12)[:, None]
    t0 = (G.X0[bi + 1] - G.X0[bi]) / np.maximum(b0, 1e-12)[:, None]
    curv = {}
    for k, s, u0 in T["curv"]:
        u = np.linalg.norm(t[k + s] - t[k], axis=1)
        th0 = 2 * np.degrees(np.arcsin(np.clip(u0 / 2, 0, 1)))
        th = 2 * np.degrees(np.arcsin(np.clip(u / 2, 0, 1)))
        curv[f"{s * G.extra['step_nm']:g}"] = {"theta0_rms_deg": float(np.sqrt(np.mean(th0 ** 2))),
                                               "theta_rms_deg": float(np.sqrt(np.mean(th ** 2))),
                                               "dtheta_rms_deg": float(np.sqrt(np.mean((th - th0) ** 2)))}
    box = None if G.box is None else G.box * np.array([1.0, 1.0, lam_z])
    J = G.junctions
    c0 = np.linalg.norm(_min_image(G.X0[J[:, 1]] - G.X0[J[:, 0]], G.box), axis=1) if len(J) else np.zeros(0)
    c1 = np.linalg.norm(_min_image(X[J[:, 1]] - X[J[:, 0]], box), axis=1) if len(J) else np.zeros(0)
    jd = T["jd"]
    D = np.linalg.norm(X[jd[:, 1]] - X[jd[:, 0]], axis=1) if len(jd) else np.zeros(0)
    incl0 = np.degrees(np.arcsin(np.clip(np.abs(t0[:, 2]), 0, 1)))
    incl = np.degrees(np.arcsin(np.clip(np.abs(t[:, 2]), 0, 1)))
    lb = np.sum(b) / np.sum(b0) - 1.0
    return {"lambda_z": float(lam_z), "length_strain_rms": float(np.sqrt(np.mean(strain ** 2))),
            "length_strain_median": float(np.median(strain)), "length_strain_p95": float(np.percentile(strain, 95)),
            "contour_change": float(lb), "projected_length_change": 0.0, "curvature": curv,
            "junction_distance_ratio_median": float(np.median(D / np.maximum(T["D0"], 1e-9))) if len(D) else None,
            "contact_change_rms_nm": float(np.sqrt(np.mean((c1 - c0) ** 2))) if len(J) else 0.0,
            "contacts_broken_fraction": float(np.mean(c1 > G.contact_nm)) if len(J) else 0.0,
            "inclination0_mean_deg": float(incl0.mean()), "inclination_mean_deg": float(incl.mean()),
            "z_extent0_nm": float(np.ptp(G.X0[:, 2])), "z_extent_nm": float(np.ptp(X[:, 2])),
            "phi": volume_fraction_z(G, X, lam_z), "phi0": volume_fraction_z(G, G.X0, 1.0)}


def to_network_z(G: Graph, X, lam_z, params, kind="fibril"):
    """Network of a periodic graph expanded along z: the chains plus a contact piece at every junction (box Lx, Ly, lambda_z Lz)."""
    from dataclasses import replace
    from .network import Network
    box = G.box * np.array([1.0, 1.0, lam_z])
    lines = [ch.copy() for ch in G.chains(X)]
    rads = list(G.radius)
    kinds = [kind] * G.n_chains
    chain = G.chain
    for a, b in G.junctions:
        v = _min_image(X[b] - X[a], box)
        if np.linalg.norm(v) > G.contact_nm:
            continue
        lines.append(np.vstack([X[a], X[a] + v]))
        rads.append(0.5 * (G.radius[chain[a]] + G.radius[chain[b]]))
        kinds.append("contact")
    p = replace(params, box=tuple(float(v) for v in box))
    return Network(p, lines, np.asarray(rads, float), kinds, {"fibrils": int(G.n_chains), "expanded_lambda_z": float(lam_z)})


# ── expansion with a depth-dependent factor lambda(z) (user, 2026-11-22: "Würfel mit 30% Streckung, sodass die Fasern sich verlängern
#    und die Verknüpfungspunkte weniger dicht sind" and "eine zweite Version indem dieser Verknüpfungsfaktor lambda von 20% (oben z=1)
#    auf 45% (unten, z=0) linear anwächst") ──
#
# lambda(zn) = lam_bottom + (lam_top - lam_bottom) zn, zn = (z - z0) / Lz the normalised depth of the original block (0 bottom, 1 top).
# A periodic box cannot carry a z-dependent lateral stretch (its x period would depend on z), so the graded network is an open block:
# the periodic cube is cut at its faces (cut_periodic), every bead near a face is an anchor on the target map, the interior is solved
# with the weights of expand() (same energy, same L-BFGS-B). Target map (locally an isotropic stretch by lambda(zn); the lateral
# scaling about the xy centre c turns the cube into a frustum, wider where lambda is larger):
#   z' = z0 + Lz * integral_0^zn lambda = z0 + Lz (lam_b zn + (lam_t - lam_b) zn^2 / 2)
#   x' = c + lambda(zn) (x - c)          (same for y)
# Continuation: map_t = identity + t (map - identity) (lambda_t = 1 + t (lambda - 1)), t raised in steps that change the largest
# lambda by at most EXPAND_LAMBDA_STEP; every step starts from map_t o map_t_prev^-1 of the previous solution (for a constant lambda
# this is exactly the affine start of expand()).

def cut_periodic(lines, radii, box):
    """Open pieces of a periodic network: every unwrapped chain is wrapped into [0, box) and split where it crosses a face."""
    box = np.asarray(box, float)
    out, rad = [], []
    for P, r in zip(lines, radii):
        P = np.asarray(P, float)
        cell = np.floor(P / box)
        W = P - box * cell
        cut = np.flatnonzero(np.any(np.diff(cell, axis=0) != 0, axis=1)) + 1
        for piece in np.split(W, cut):
            if len(piece) >= 2:
                out.append(piece)
                rad.append(r)
    return out, np.asarray(rad, float)


class GradedMap:
    """map_t of the module comment above, on a block with bottom z0, height Lz and lateral centre c (x, y)."""

    def __init__(self, lam_bottom, lam_top, z0, Lz, centre_xy):
        self.lb, self.lt, self.z0, self.Lz = float(lam_bottom), float(lam_top), float(z0), float(Lz)
        self.c = np.asarray(centre_xy, float)

    def lam(self, zn, t=1.0):
        return 1.0 + t * (self.lb + (self.lt - self.lb) * zn - 1.0)

    def forward(self, X, t=1.0):
        zn = (X[:, 2] - self.z0) / self.Lz
        Y = np.empty_like(X)
        Y[:, 2] = self.z0 + self.Lz * (zn + t * ((self.lb - 1.0) * zn + 0.5 * (self.lt - self.lb) * zn ** 2))
        Y[:, :2] = self.c + self.lam(zn, t)[:, None] * (X[:, :2] - self.c)
        return Y

    def inverse(self, Y, t=1.0):
        """Exact inverse: the z map is the quadratic a zn^2 + b zn = s (monotone for lambda_t > 0), then x from the linear map."""
        s = (Y[:, 2] - self.z0) / self.Lz
        a, b = 0.5 * t * (self.lt - self.lb), 1.0 + t * (self.lb - 1.0)
        if abs(a) < 1e-15:
            zn = s / b
        else:
            zn = 2.0 * s / (b + np.sqrt(np.maximum(b * b + 4.0 * a * s, 0.0)))   # stable root of a zn^2 + b zn - s = 0
        X = np.empty_like(Y)
        X[:, 2] = self.z0 + self.Lz * zn
        X[:, :2] = self.c + (Y[:, :2] - self.c) / self.lam(zn, t)[:, None]
        return X

    def volume(self, Lx, Ly, n=4001):
        """Volume of the mapped block Lx x Ly x Lz: integral of lambda^3 over the original volume (det of the map)."""
        zn = np.linspace(0.0, 1.0, n)
        lam = self.lam(zn)
        # det = lambda^2 * dz'/dz = lambda^3 (the shear terms d x' / d z do not change the determinant)
        return float(Lx * Ly * self.Lz * np.trapezoid(lam ** 3, zn))


def expand_map(G: Graph, gmap: GradedMap, weights, T=None, step=None, max_iter=None, log=None):
    """Open graph G expanded on gmap: anchors on map_t(X0), interior minimised as in expand(). Returns (X, metrics) at t = 1;
    metrics as metrics() (lambda = None), phi with the mapped block volume, plus per-depth-band statistics."""
    if G.box is not None:
        raise ValueError("expand_map needs an open graph (cut_periodic + build with bounds)")
    T = topology(G) if T is None else T
    step = C.EXPAND_LAMBDA_STEP if step is None else step
    max_iter = C.EXPAND_MAX_ITER if max_iter is None else max_iter
    dl = max(abs(gmap.lb - 1.0), abs(gmap.lt - 1.0))
    n = max(int(np.ceil(dl / step - 1e-9)), 1)
    X, t_prev = G.X0.copy(), 0.0
    for i in range(1, n + 1):
        t = i / n
        X = gmap.forward(gmap.inverse(X, t_prev), t)
        X[G.anchors] = gmap.forward(G.X0[G.anchors], t)
        X, info = _solve(G, T, X, 1.0, weights, max_iter)
        t_prev = t
        if log:
            log(f"    t {t:.3f} (lambda bottom {gmap.lam(0.0, t):.3f}, top {gmap.lam(1.0, t):.3f}): E {energy(G, T, X, 1.0, weights):.3g}"
                f" | iterations {info['nit']}")
    m = metrics(G, T, X, 1.0, weights) | {"solver": info}
    m.pop("lambda_eff_free_junctions", None)
    contour = np.array([np.linalg.norm(np.diff(c, axis=0), axis=1).sum() for c in G.chains(X)])
    m["phi"] = float(np.sum(contour * np.pi * G.radius ** 2) / gmap.volume(*_block_xy(G)))
    m["lambda"] = None
    return X, m


def _block_xy(G: Graph):
    """Lateral size of an open block built with bounds (from its centre and volume0 / Lz is not stored: use the bead extent of X0
    clipped to the anchors' faces)."""
    lo, hi = G.extra["bounds"][:, 0], G.extra["bounds"][:, 1]
    return float(hi[0] - lo[0]), float(hi[1] - lo[1])


# ── rounded-cube boundary with a diffuse surface (user, 2026-11-22: "die Begrenzung [soll] einem Würfel mit abgerundeten Ecken folgen -
#    aber Fasern sollen eine Mindestlänge von 200 nm haben und diese dürfen aus der Begrenzung raus gehen, sodass die Oberfläche etwas
#    diffus und nicht streng ist") ──
#
# Every chain is cut to the runs of beads inside the rounded cube; a run shorter than min_len is lengthened along its own chain, one
# bead at a time on alternating ends (outside the boundary), until it reaches min_len or the chain ends on both sides; overlapping
# pieces of one chain are merged; pieces that stay shorter than min_len are dropped. Runs of min_len or more end at the boundary.
# A chain that lies completely inside is kept whole whatever its length (the minimum applies to pieces cut by the boundary; short
# chains of the generator such as the end bridges belong to the network inside).

def clip_to_box(lines, radii, lo, hi):
    """Pieces of open polylines inside the axis-aligned box [lo, hi] (bead-wise; a chain is split where it leaves the box)."""
    lo, hi = np.asarray(lo, float), np.asarray(hi, float)
    out, rad = [], []
    for P, r in zip(lines, radii):
        P = np.asarray(P, float)
        inside = np.all((P >= lo) & (P <= hi), axis=1)
        for a, b in _runs(inside):
            if b - a >= 2:
                out.append(P[a:b])
                rad.append(r)
    return out, np.asarray(rad, float)


def _runs(mask):
    """[start, stop) of the runs of True in a 1D boolean array."""
    m = np.concatenate([[False], np.asarray(mask, bool), [False]])
    d = np.diff(m.astype(int))
    return list(zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1)))


def rounded_box_sdf(X, centre, edge, radius):
    """Signed distance to a cube of edge `edge` (3,) whose edges and corners are rounded with `radius` (< 0 inside)."""
    q = np.abs(np.asarray(X, float) - np.asarray(centre, float)) - (0.5 * np.asarray(edge, float) - radius)
    return np.linalg.norm(np.maximum(q, 0.0), axis=1) + np.minimum(q.max(axis=1), 0.0) - radius


def diffuse_pieces(chains, sdf, min_len):
    """Pieces of every chain (list of (n, 3)) under the rule above; sdf(X) < = 0 inside. Returns [(chain index, start, stop)]
    (bead slices) of the kept pieces."""
    out = []
    for c, P in enumerate(chains):
        n = len(P)
        if n < 2:
            continue
        seg = np.linalg.norm(np.diff(P, axis=0), axis=1)
        s = np.concatenate([[0.0], np.cumsum(seg)])
        iv = []
        runs = _runs(sdf(P) <= 0.0)
        if len(runs) == 1 and runs[0][0] == 0 and runs[0][1] == n:
            out.append((c, 0, n))
            continue
        for a, b in runs:
            a, b = int(a), int(b) - 1                                   # inclusive bead indices
            side = 0
            while s[b] - s[a] < min_len and (a > 0 or b < n - 1):
                if (side == 0 and a > 0) or b == n - 1:
                    a -= 1
                else:
                    b += 1
                side ^= 1
            iv.append([a, b])
        iv.sort()
        merged = []
        for a, b in iv:
            if merged and a <= merged[-1][1]:
                merged[-1][1] = max(merged[-1][1], b)
            else:
                merged.append([a, b])
        out += [(c, a, b + 1) for a, b in merged if s[b] - s[a] >= min_len - 1e-9]
    return out
