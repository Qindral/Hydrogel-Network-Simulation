"""
Fibrillar hydrogel network in a periodic block, in nm. Port of the printable network
generator Hydrogel-Data-Analysis/hydro_analysis/3D_Visualisation/3D_Print_Hydrogel
(read, not modified) with these differences, all required by the simulation:

- periodic boundaries in x, y and z instead of walls (no wall steering, no clamping);
  every distance is the minimum-image distance, so the block tiles space;
- fibril diameters drawn per fibril from a Gaussian (mean and SD from config);
- the number of fibrils is iterated until the measured solid volume fraction
  (fibrils + bridges, overlaps counted once) matches the target volume fraction;
- the solid is represented exactly as a union of spheres along every centre line
  (spacing 0.5 nm, deviation from a smooth tube <= s^2 / (8 r) = 0.005 nm); the
  convolution surface of the print version is only needed for the STL and is not used.

Construction order as in the print version: worm-like chain growth with avoidance of
nearly parallel neighbours, one smooth Bezier bridge from every free end to another
fibril, straight junctions wherever two axes come closer than r_a + r_b + MIN_GAP,
then the fibril graph is made connected and 2-edge-connected.
Added here (user, 2026-10-12: contact rules may change): adhesion at crossings before the junctions,
non-parallel fibrils passing closer than ADHESION_GAP_NM are bent into contact (adhere_crossings).
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field
from itertools import chain

import networkx as nx
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

from . import config as C


# ── periodic helpers ──

def wrap(x, box):
    """Map coordinates into [0, box); guards the float edge case x mod L == L."""
    w = x - box * np.floor(x / box)
    return np.where(w >= box, w - box, w)


def min_image(v, box):
    return v - box * np.round(v / box)


def _normalize(v):
    return v / np.linalg.norm(v, axis=-1, keepdims=True)


def bezier(p0, p1, p2, p3, step):
    length = (np.linalg.norm(p1 - p0) + np.linalg.norm(p2 - p1) + np.linalg.norm(p3 - p2))
    n = max(int(np.ceil(length / step)), 2)
    s = np.linspace(0.0, 1.0, n + 1)[:, None]
    return ((1 - s) ** 3 * p0 + 3 * (1 - s) ** 2 * s * p1 + 3 * (1 - s) * s ** 2 * p2 + s ** 3 * p3)


def resample(line, step):
    seg = np.linalg.norm(np.diff(line, axis=0), axis=1)
    s = np.concatenate([[0.0], np.cumsum(seg)])
    n = max(int(np.ceil(s[-1] / step)), 1)
    si = np.linspace(0.0, s[-1], n + 1)
    return np.column_stack([np.interp(si, s, line[:, k]) for k in range(3)])


@dataclass
class NetworkParams:
    box: tuple
    phi_target: float
    persistence_nm: float = C.PERSISTENCE_LENGTH_NM
    contour_nm: float = C.FIBRIL_CONTOUR_LENGTH_NM
    d_mean_nm: float = C.FIBRIL_DIAMETER_MEAN_NM
    d_sd_nm: float = C.FIBRIL_DIAMETER_SD_NM
    step_nm: float = C.STEP_NM
    min_gap_nm: float = C.MIN_GAP_NM
    contact_spacing_nm: float = C.CONTACT_SPACING_NM
    parallel_cos: float = C.PARALLEL_COS
    avoid_extra_nm: float = C.AVOID_EXTRA_NM
    avoid_strength: float = C.AVOID_STRENGTH
    max_end_bridge_nm: float = C.MAX_END_BRIDGE_NM
    adhesion_gap_nm: float = C.ADHESION_GAP_NM
    adhesion_width_nm: float = C.ADHESION_WIDTH_NM
    seed: int = 0


@dataclass
class Network:
    params: NetworkParams
    lines: list                      # unwrapped centre lines (n_i, 3), nm
    radii: np.ndarray                # radius per line, nm
    kinds: list                      # "fibril", "end", "contact", "reinforce"
    stats: dict = field(default_factory=dict)

    @property
    def box(self):
        return np.asarray(self.params.box, dtype=float)

    def spheres(self, spacing=C.SPHERE_SPACING_NM):
        """Sphere centres (wrapped into the box) and radii whose union is the solid."""
        cs, rs = [], []
        for line, r in zip(self.lines, self.radii):
            pts = resample(line, spacing)
            cs.append(pts)
            rs.append(np.full(len(pts), r))
        return wrap(np.vstack(cs), self.box), np.concatenate(rs)

    def segments(self, step=C.STEP_NM):
        """Capsules (A, B unwrapped so that B - A is the true segment, radius)."""
        a, b, r = [], [], []
        for line, rad in zip(self.lines, self.radii):
            pts = resample(line, step)
            a.append(pts[:-1])
            b.append(pts[1:])
            r.append(np.full(len(pts) - 1, rad))
        a, b = np.vstack(a), np.vstack(b)
        shift = a - wrap(a, self.box)
        return a - shift, b - shift, np.concatenate(r)

    def total_length_nm(self):
        return float(sum(np.linalg.norm(np.diff(l, axis=0), axis=1).sum() for l in self.lines))


# ── construction steps ──

def grow_fibrils(rng, p: NetworkParams, n, radii):
    """Grow all worm-like chains in parallel (periodic). Returns unwrapped (N, M, 3)."""
    box = np.asarray(p.box, float)
    n_steps = int(round(p.contour_nm / p.step_nm))
    sigma_t = np.sqrt(2.0 * p.step_nm / p.persistence_nm)
    pts = np.empty((n, n_steps + 1, 3))
    pts[:, 0] = rng.uniform(0.0, box, (n, 3))
    tang = np.empty_like(pts)
    t = _normalize(rng.normal(size=(n, 3)))
    tang[:, 0] = t
    reach = 2.0 * 0.5 * p.d_mean_nm + p.min_gap_nm + p.avoid_extra_nm
    min_sep = int(np.ceil(np.pi * reach / p.step_nm))
    for k in range(1, n_steps + 1):
        pos = pts[:, k - 1]
        avoid = np.zeros_like(t)
        old_p, old_t = pts[:, :k].reshape(-1, 3), tang[:, :k].reshape(-1, 3)
        tree = cKDTree(wrap(old_p, box), boxsize=box)
        # vectorised form of the per-fibril loop of the print version (same arithmetic)
        lists = tree.query_ball_point(wrap(pos, box), reach)
        lens = np.fromiter(map(len, lists), dtype=np.int64, count=n)
        if lens.sum():
            nb = np.fromiter(chain.from_iterable(lists), dtype=np.int64, count=int(lens.sum()))
            c = np.repeat(np.arange(n), lens)
            old_c, old_i = nb // k, nb % k
            ok = (old_c != c) | (old_i < k - 1 - min_sep)
            nb, c = nb[ok], c[ok]
            par = np.abs(np.einsum("ij,ij->i", old_t[nb], t[c])) > p.parallel_cos
            nb, c = nb[par], c[par]
            if nb.size:
                v = min_image(pos[c] - old_p[nb], box)
                v -= np.einsum("ij,ij->i", v, old_t[nb])[:, None] * old_t[nb]
                d = np.maximum(np.linalg.norm(v, axis=1), 1e-6)
                np.add.at(avoid, c, ((reach - d) / reach / d)[:, None] * v)
        t = _normalize(t + sigma_t * rng.normal(size=t.shape) + p.avoid_strength * avoid)
        tang[:, k] = t
        pts[:, k] = pos + p.step_nm * t
    return pts


def closest_segments(a0, a1, b0, b1):
    """Closest points of segment pairs (vectorised, Ericson 5.1.9): parameters s, t in [0, 1] and distance."""
    d1, d2, r = a1 - a0, b1 - b0, a0 - b0
    a = np.einsum("ij,ij->i", d1, d1)
    e = np.einsum("ij,ij->i", d2, d2)
    f = np.einsum("ij,ij->i", d2, r)
    c = np.einsum("ij,ij->i", d1, r)
    b = np.einsum("ij,ij->i", d1, d2)
    den = a * e - b * b
    s = np.where(den > 1e-12, np.clip((b * f - c * e) / np.where(den > 1e-12, den, 1.0), 0.0, 1.0), 0.0)
    t = (b * s + f) / e
    lo, hi = t < 0.0, t > 1.0
    s = np.where(lo, np.clip(-c / a, 0.0, 1.0), np.where(hi, np.clip((b - c) / a, 0.0, 1.0), s))
    t = np.clip(t, 0.0, 1.0)
    pa, pb = a0 + s[:, None] * d1, b0 + t[:, None] * d2
    return s, t, pb - pa


def adhere_crossings(p: NetworkParams, fibrils, radii):
    """Adhesion at crossings: every pair of non-parallel fibrils (|cos| <= PARALLEL_COS) whose surfaces pass
    with a gap 0 < g <= adhesion_gap_nm is bent towards each other along the common normal of the closest
    approach, each fibril by g / 2 with the Gaussian profile exp(-(s - s0)^2 / (2 w^2)) along its arc length
    (w = adhesion_width_nm), so that the two surfaces touch at the crossing. One closest approach per
    crossing (the smallest distance among candidate segment pairs of the same two fibrils within 4 w of
    each other); displacements of all crossings are added. Returns the new fibrils and the crossing count."""
    if p.adhesion_gap_nm <= 0.0:
        return fibrils, 0
    box = np.asarray(p.box, float)
    n, m, _ = fibrils.shape
    flat = fibrils.reshape(-1, 3)
    owner, index = np.repeat(np.arange(n), m), np.tile(np.arange(m), n)
    reach = 2.0 * radii.max() + p.adhesion_gap_nm + 2.0 * p.step_nm
    tree = cKDTree(wrap(flat, box), boxsize=box)
    pairs = tree.query_pairs(reach, output_type="ndarray")
    pairs = pairs[owner[pairs[:, 0]] != owner[pairs[:, 1]]]
    if pairs.size == 0:
        return fibrils, 0
    ia, ib = pairs[:, 0], pairs[:, 1]
    ca, cb = owner[ia], owner[ib]
    sa, sb = np.minimum(index[ia], m - 2), np.minimum(index[ib], m - 2)
    a0, a1 = fibrils[ca, sa], fibrils[ca, sa + 1]
    shift = min_image(fibrils[cb, sb] - a0, box) - (fibrils[cb, sb] - a0)
    b0, b1 = fibrils[cb, sb] + shift, fibrils[cb, sb + 1] + shift
    ta, tb = _normalize(a1 - a0), _normalize(b1 - b0)
    s, t, v = closest_segments(a0, a1, b0, b1)
    d = np.linalg.norm(v, axis=1)
    gap = d - radii[ca] - radii[cb]
    ok = (np.abs(np.einsum("ij,ij->i", ta, tb)) <= p.parallel_cos) & (gap > 0.0) & (gap <= p.adhesion_gap_nm)
    ca, cb, sa, sb, s, t, v, d, gap = ca[ok], cb[ok], sa[ok], sb[ok], s[ok], t[ok], v[ok], d[ok], gap[ok]
    # one closest approach per crossing: greedy by distance, suppress same fibril pair within 4 w on both
    win = 4.0 * p.adhesion_width_nm / p.step_nm
    pos_a, pos_b = sa + s, sb + t
    accepted = {}
    keep = []
    for k in np.argsort(d, kind="stable"):
        key = (min(ca[k], cb[k]), max(ca[k], cb[k]))
        pa_, pb_ = (pos_a[k], pos_b[k]) if ca[k] < cb[k] else (pos_b[k], pos_a[k])
        if any(abs(pa_ - qa) <= win and abs(pb_ - qb) <= win for qa, qb in accepted.get(key, ())):
            continue
        accepted.setdefault(key, []).append((pa_, pb_))
        keep.append(k)
    keep = np.asarray(keep, dtype=int)
    out = fibrils.copy()
    arc = np.arange(m) * p.step_nm
    w2 = 2.0 * p.adhesion_width_nm ** 2
    for k in keep:
        u = v[k] / d[k]
        half = 0.5 * gap[k]
        out[ca[k]] += half * u * np.exp(-(arc - pos_a[k] * p.step_nm) ** 2 / w2)[:, None]
        out[cb[k]] -= half * u * np.exp(-(arc - pos_b[k] * p.step_nm) ** 2 / w2)[:, None]
    return out, int(len(keep))


def _tangent(fibrils, c, i):
    m = fibrils.shape[1]
    a, b = max(i - 1, 0), min(i + 1, m - 1)
    return _normalize(fibrils[c, b] - fibrils[c, a])


def _perp_towards(q, tq, target):
    v = target - q
    v = v - np.dot(v, tq) * tq
    nv = np.linalg.norm(v)
    if nv < 1e-9:
        return _normalize(np.cross(tq, [0.3, 0.5, 0.8]))
    return v / nv


def connect_free_ends(p, fibrils, radii, tree, owner, index, unwrapped):
    box = np.asarray(p.box, float)
    n, m, _ = fibrils.shape
    bridges, edges, brad = [], [], []
    for c in range(n):
        for i_end, i_in in ((0, 1), (m - 1, m - 2)):
            p0 = fibrils[c, i_end]
            t0 = _normalize(p0 - fibrils[c, i_in])
            cand = [j for j in tree.query_ball_point(wrap(p0, box), p.max_end_bridge_nm) if owner[j] != c]
            if not cand:
                raise RuntimeError(f"Fibril {c}: no other fibril within MAX_END_BRIDGE_NM = "
                                   f"{p.max_end_bridge_nm} nm of its end.")
            cand = np.asarray(cand)
            v = min_image(unwrapped[cand] - p0, box)
            d = np.linalg.norm(v, axis=1)
            cos = (v @ t0) / np.maximum(d, 1e-9)
            k = int(np.argmin(d * (2.0 - cos)))
            j = cand[k]
            q = p0 + v[k]
            cq, iq = owner[j], index[j]
            a = max(d[k] / 3.0, 2.0 * radii[c])
            p1 = p0 + a * t0
            p2 = q + a * _perp_towards(q, _tangent(fibrils, cq, iq), p1)
            bridges.append(bezier(p0, p1, p2, q, p.step_nm))
            brad.append(radii[c])
            edges.append((c, int(cq)))
    return bridges, edges, brad


def contact_bridges(p, radii, tree, owner, index, unwrapped):
    box = np.asarray(p.box, float)
    reach_max = 2.0 * radii.max() + p.min_gap_nm
    pairs = tree.query_pairs(reach_max, output_type="ndarray")
    if pairs.size == 0:
        return [], [], []
    a, b = pairs[:, 0], pairs[:, 1]
    v = min_image(unwrapped[b] - unwrapped[a], box)
    d = np.linalg.norm(v, axis=1)
    keep = d < radii[owner[a]] + radii[owner[b]] + p.min_gap_nm
    min_sep = int(np.ceil(np.pi * reach_max / p.step_nm))
    keep &= (owner[a] != owner[b]) | (np.abs(index[a] - index[b]) > min_sep)
    a, b, v, d = a[keep], b[keep], v[keep], d[keep]
    order = np.argsort(d, kind="stable")
    a, b, v = a[order], b[order], v[order]
    start = unwrapped[a]
    mid = wrap(start + 0.5 * v, box)
    # One junction per cell of edge CONTACT_SPACING_NM, the closest pair wins. The print
    # version placed them greedily with a neighbour-cell distance test; this cell rule is
    # its vectorised form (junction spacing between CONTACT_SPACING and 2 x that value).
    ncell = np.maximum(np.floor(box / p.contact_spacing_nm).astype(np.int64), 1)
    cell = np.minimum(np.floor(mid / (box / ncell)).astype(np.int64), ncell - 1)
    key = (cell[:, 0] * ncell[1] + cell[:, 1]) * ncell[2] + cell[:, 2]
    _, first = np.unique(key, return_index=True)
    first = np.sort(first)
    bridges = [np.vstack([s, s + w]) for s, w in zip(start[first], v[first])]
    brad = list(0.5 * (radii[owner[a[first]]] + radii[owner[b[first]]]))
    diff = owner[a[first]] != owner[b[first]]
    edges = list(zip(owner[a[first]][diff].tolist(), owner[b[first]][diff].tolist()))
    return bridges, edges, brad


def _components(n, edges, skip=None):
    keys = [e for e in edges if e != skip]
    if not keys:
        return np.arange(n)
    u, v = np.array(keys).T
    adj = coo_matrix((np.ones(len(keys)), (u, v)), shape=(n, n))
    return connected_components(adj, directed=False)[1]


def _cut_edges(n, edges):
    """Junctions whose removal splits the network: graph bridges of multiplicity 1 (Tarjan)."""
    g = nx.Graph()
    g.add_nodes_from(range(n))
    g.add_edges_from(edges.keys())
    return [e for e in ((min(u, v), max(u, v)) for u, v in nx.bridges(g)) if edges[e] == 1]


def reinforce(p, fibrils, radii, owner, index, unwrapped, edges):
    """Connect all components, then remove every single-junction attachment (periodic)."""
    box = np.asarray(p.box, float)
    wrapped = wrap(unwrapped, box)
    n = fibrils.shape[0]
    extra, brad = [], []

    def closest_between(idx_a, idx_b):
        ta = cKDTree(wrapped[idx_a], boxsize=box)
        d, j = ta.query(wrapped[idx_b])
        k = int(np.argmin(d))
        return idx_a[j[k]], idx_b[k]

    def add_bridge(i, j):
        ci, cj = int(owner[i]), int(owner[j])
        pi = unwrapped[i]
        q = pi + min_image(unwrapped[j] - pi, box)
        a = max(np.linalg.norm(q - pi) / 3.0, radii[ci] + radii[cj])
        p1 = pi + a * _perp_towards(pi, _tangent(fibrils, ci, index[i]), q)
        p2 = q + a * _perp_towards(q, _tangent(fibrils, cj, index[j]), pi)
        extra.append(bezier(pi, p1, p2, q, p.step_nm))
        brad.append(0.5 * (radii[ci] + radii[cj]))
        key = (min(ci, cj), max(ci, cj))
        edges[key] = edges.get(key, 0) + 1

    labels = _components(n, edges)
    n_comp_before = int(labels.max() + 1)
    while labels.max() > 0:
        sizes = np.bincount(labels)
        small = np.isin(owner, np.flatnonzero(labels == np.argmin(sizes)))
        i, j = closest_between(np.flatnonzero(~small), np.flatnonzero(small))
        add_bridge(j, i)
        labels = _components(n, edges)

    n_cut_before = None
    for _ in range(10 * n):
        cut = _cut_edges(n, edges)
        if n_cut_before is None:
            n_cut_before = len(cut)
        if not cut:
            break
        u, v = cut[0]
        labels = _components(n, edges, skip=(u, v))
        in_side = labels[owner] == labels[u]
        a_idx = np.flatnonzero(in_side & (owner != u))
        b_idx = np.flatnonzero(~in_side & (owner != v))
        if a_idx.size == 0 or b_idx.size == 0:
            a_idx, b_idx = np.flatnonzero(in_side), np.flatnonzero(~in_side)
        i, j = closest_between(a_idx, b_idx)
        add_bridge(i, j)
    else:
        raise RuntimeError("2-edge-connectivity not reached; check parameters.")
    return extra, brad, n_comp_before, n_cut_before


def measure_volume_fraction(net: Network, n_points=2_000_000, seed=0):
    """Monte-Carlo solid volume fraction of the sphere union (overlaps counted once)."""
    centres, rad = net.spheres()
    box = net.box
    tree = cKDTree(centres, boxsize=box)
    rng = np.random.default_rng(seed)
    pts = rng.uniform(0.0, box, (n_points, 3))
    d, j = tree.query(pts, k=16, distance_upper_bound=float(rad.max()), workers=-1)
    rj = np.where(np.isfinite(d), rad[np.minimum(j, len(rad) - 1)], 0.0)
    inside = np.any(d < rj, axis=1)
    phi = float(inside.mean())
    return phi, float(np.sqrt(phi * (1 - phi) / n_points))


def _build_once(p: NetworkParams, n: int):
    rng = np.random.default_rng(p.seed)
    radii = 0.5 * rng.normal(p.d_mean_nm, p.d_sd_nm, n)
    if np.any(radii <= 0):
        raise ValueError("non-positive fibril diameter drawn; check FIBRIL_DIAMETER_SD_NM")
    fibrils = grow_fibrils(rng, p, n, radii)
    fibrils, n_adhered = adhere_crossings(p, fibrils, radii)
    _, m, _ = fibrils.shape
    owner = np.repeat(np.arange(n), m)
    index = np.tile(np.arange(m), n)
    unwrapped = fibrils.reshape(-1, 3)
    tree = cKDTree(wrap(unwrapped, np.asarray(p.box, float)), boxsize=np.asarray(p.box, float))
    end_b, end_e, end_r = connect_free_ends(p, fibrils, radii, tree, owner, index, unwrapped)
    con_b, con_e, con_r = contact_bridges(p, radii, tree, owner, index, unwrapped)
    edges = {}
    for a, b in end_e + con_e:
        key = (min(a, b), max(a, b))
        edges[key] = edges.get(key, 0) + 1
    ext_b, ext_r, n_comp, n_cut = reinforce(p, fibrils, radii, owner, index, unwrapped, edges)
    lines = list(fibrils) + end_b + con_b + ext_b
    rads = np.concatenate([radii, end_r, con_r, ext_r]).astype(float)
    kinds = ["fibril"] * n + ["end"] * len(end_b) + ["contact"] * len(con_b) + ["reinforce"] * len(ext_b)
    degree = np.zeros(n, int)
    for (a, b), k in edges.items():
        degree[a] += k
        degree[b] += k
    stats = {"fibrils": n, "adhered crossings": n_adhered, "end bridges": len(end_b), "contact bridges": len(con_b),
             "reinforcement bridges": len(ext_b), "graph components before reinforcement": n_comp,
             "single-junction attachments before reinforcement": n_cut,
             "junctions per fibril (min / median)": f"{degree.min()} / {np.median(degree):.0f}"}
    return Network(p, lines, rads, kinds, stats)


def build_network(p: NetworkParams, max_iter=8, verbose=True) -> Network:
    """Iterate the fibril number until the measured volume fraction matches phi_target."""
    t0 = time.perf_counter()
    box = np.asarray(p.box, float)
    area = np.pi * (0.25 * (p.d_mean_nm ** 2 + p.d_sd_nm ** 2))   # E[pi r^2]
    n = max(2, int(round(p.phi_target * np.prod(box) / (area * p.contour_nm))))
    tried = {}
    for _ in range(max_iter):
        if n in tried:
            break
        net = _build_once(p, n)
        phi, se = measure_volume_fraction(net, seed=p.seed + 1)
        tried[n] = (abs(phi / p.phi_target - 1.0), net, phi, se)
        if verbose:
            print(f"  N = {n:4d} fibrils: phi = {phi:.5f} +- {se:.5f} (target {p.phi_target:.5f})", flush=True)
        if abs(phi / p.phi_target - 1.0) < C.PHI_TOLERANCE:
            break
        n = max(2, int(round(n * p.phi_target / phi)))
    err, net, phi, se = min(tried.values(), key=lambda x: x[0])
    net.stats.update({"phi measured": phi, "phi SE (Monte Carlo)": se, "phi target": p.phi_target,
                      "phi relative deviation": phi / p.phi_target - 1.0,
                      "fibril length density (nm^-2)": net.total_length_nm() / float(np.prod(box)),
                      "build time (s)": time.perf_counter() - t0})
    return net
