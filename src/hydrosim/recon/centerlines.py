"""
Automatic XY centre lines of the fibrils in a whole SEM image (no manual segmentation).

1. Ridge strength: largest negative Hessian eigenvalue of the image at the scale of a fibril
   (Gaussian derivatives, sigma = RIDGE_SCALE_PX), bright ridges only.
2. Threshold relative to noise: r_n = standard deviation of the ridge response of pure detector
   noise (same noise model, simulated at the image median); hysteresis with
   low = RIDGE_LOW x r_n and high = RIDGE_HIGH x r_n.
3. (No aggregate mask: masks of wide bright regions covered half the image, because touching top
   fibrils are common; masks of round bright spots marked mainly the crossings, which carry the
   occlusion information. The score is restricted to the neighbourhood of the rods instead.)
4. Ridge core (non-maximum suppression across the ridge direction), skeleton; junction
   pixels (>= 3 neighbours) split it into branches; spurs (short branches with a free end) are
   removed and junctions joined by very short branches are merged (one crossing), twice.
5. At every junction, branches that continue in a straight line (|cos| of their directions
   >= CROSS_COS) are joined, greedily the straightest pair first: a fibril crossing over or
   under another one stays one rod. All other branches end at the junction. Free ends that point
   at each other across a gap <= GAP_PX are joined as well (fibril passing under a brighter one).
   Chains are split at kinks (> KINK_DEG over +-KINK_HALF_PX): wrong links at junctions.
6. Every rod: ordered pixel chain -> smoothing -> resampling; each vertex is moved across the
   rod to the sub-pixel peak of the smoothed profile (at most MAX_SHIFT_PX), then smoothed again.
Parameters: config RECON_FULL_*.
"""
from __future__ import annotations

import numpy as np
from scipy import ndimage as ndi
from scipy.signal import savgol_filter
from skimage.feature import hessian_matrix, hessian_matrix_eigvals
from skimage.filters import apply_hysteresis_threshold
from skimage.morphology import skeletonize

from .. import config as C

_NB = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]


# 1. Image evidence: Hessian response and noise threshold.
def ridge_strength(image, scale=None, normals=False):
    """Ridge strength max(-lambda_2, 0) s^2; with normals=True also the unit vector across the
    ridge (eigenvector of lambda_2) as (row, col) components."""
    scale = C.RECON_FULL_RIDGE_SCALE_PX if scale is None else scale
    H = hessian_matrix(image.astype(float), sigma=scale, order="rc", mode="reflect", use_gaussian_derivatives=False)
    l1, l2 = hessian_matrix_eigvals(H)
    R = np.maximum(-l2, 0.0) * scale ** 2
    if not normals:
        return R
    hrr, hrc, hcc = H
    # eigenvector of [[hrr, hrc], [hrc, hcc]] for l2: (hrc, l2 - hrr) or (l2 - hcc, hrc)
    a = np.stack([hrc, l2 - hrr])
    b = np.stack([l2 - hcc, hrc])
    v = np.where(np.linalg.norm(a, axis=0) >= np.linalg.norm(b, axis=0), a, b)
    v /= np.maximum(np.linalg.norm(v, axis=0), 1e-12)
    return R, v


def ridge_core(R, v):
    """Non-maximum suppression across the ridge (Steger): R not smaller than at +-1 px along the
    normal. Independent of brighter neighbours, so dim fibrils next to bright ones survive."""
    h, w = R.shape
    rr, cc = np.mgrid[0:h, 0:w].astype(float)
    out = np.ones_like(R, bool)
    for sgn in (1.0, -1.0):
        nb = ndi.map_coordinates(R, [rr + sgn * v[0], cc + sgn * v[1]], order=1, mode="nearest")
        out &= R >= nb
    return out


def noise_ridge_level(noise, level, scale=None, shape=(512, 512), seed=0):
    """Standard deviation of the (unclipped) ridge response of pure detector noise."""
    scale = C.RECON_FULL_RIDGE_SCALE_PX if scale is None else scale
    rng = np.random.default_rng(seed)
    nz = level + rng.normal(size=shape) * np.sqrt(noise.var(np.full(shape, level)))
    H = hessian_matrix(nz, sigma=scale, order="rc", mode="reflect", use_gaussian_derivatives=False)
    l2 = hessian_matrix_eigvals(H)[1][2 * int(scale):-2 * int(scale), 2 * int(scale):-2 * int(scale)]
    return float(np.std(-l2 * scale ** 2))


def _neighbours(sk, y, x):
    h, w = sk.shape
    for dy, dx in _NB:
        yy, xx = y + dy, x + dx
        if 0 <= yy < h and 0 <= xx < w and sk[yy, xx]:
            yield yy, xx


def _order_chain(pixels):
    """Order the pixels of a branch (a simple path) from one end to the other."""
    pset = set(pixels)
    deg = {p: sum((p[0] + dy, p[1] + dx) in pset for dy, dx in _NB) for p in pixels}
    start = next((p for p in pixels if deg[p] <= 1), pixels[0])
    chain, seen = [start], {start}
    while True:
        y, x = chain[-1]
        nxt = [(y + dy, x + dx) for dy, dx in _NB if (y + dy, x + dx) in pset and (y + dy, x + dx) not in seen]
        if not nxt:
            break
        nxt.sort(key=lambda p: abs(p[0] - y) + abs(p[1] - x))       # 4-neighbours first
        chain.append(nxt[0])
        seen.add(nxt[0])
    return chain


# 2. Pixel skeleton -> branches and junctions.
def skeleton_branches(mask):
    """Branches (ordered pixel chains) and junction clusters of the skeleton of `mask`."""
    sk = skeletonize(mask)
    nb = ndi.convolve(sk.astype(int), np.ones((3, 3), int), mode="constant") - 1
    junction = sk & (nb >= 3)
    jlab, nj = ndi.label(ndi.binary_dilation(junction, structure=np.ones((3, 3))) & sk, structure=np.ones((3, 3)))
    body = sk & (jlab == 0)
    blab, nbr = ndi.label(body, structure=np.ones((3, 3)))
    objs = ndi.find_objects(blab)
    branches = []
    for i, sl in enumerate(objs, start=1):
        ys, xs = np.nonzero(blab[sl] == i)
        pix = list(zip((ys + sl[0].start).tolist(), (xs + sl[1].start).tolist()))
        chain = _order_chain(pix)
        ends = []
        for end in (chain[0], chain[-1]):
            js = {int(jlab[yy, xx]) for yy, xx in _neighbours(jlab > 0, *end)}
            ends.append(min(js) if js else 0)
        branches.append({"chain": np.asarray(chain, float), "ends": ends})
    centres = ndi.center_of_mass(np.ones_like(jlab), jlab, range(1, nj + 1)) if nj else []
    return branches, {k + 1: np.asarray(c) for k, c in enumerate(centres)}, sk


def _direction(chain, at_start, n=10):
    seg = chain[:n] if at_start else chain[-n:][::-1]
    if len(seg) < 2:
        return None
    v = seg[0] - seg[-1]                    # pointing out of the branch, into the junction
    nv = np.linalg.norm(v)
    return v / nv if nv > 0 else None


# 3. Graph cleanup, crossing continuation and gap linking.
def prune_spurs(branches, min_len):
    """Drop branches shorter than min_len px with one free end (skeleton spurs)."""
    out = []
    for b in branches:
        free = sum(e == 0 for e in b["ends"])
        if len(b["chain"]) < min_len and free == 1:
            continue
        out.append(b)
    return out


def merge_close_junctions(branches, junctions, max_len):
    """A crossing often gives two junction points joined by a few skeleton pixels: drop branches
    shorter than max_len px between two junctions and merge their junctions (union-find). A merged
    group may not grow wider than 2 max_len: at coarse pixels chains of short branches would
    otherwise merge many junctions into one (star artefacts)."""
    parent = {j: j for j in junctions}
    members = {j: [np.asarray(junctions[j])] for j in junctions}

    def find(j):
        while parent[j] != j:
            parent[j] = parent[parent[j]]
            j = parent[j]
        return j
    keep = []
    for b in branches:
        a, c = b["ends"]
        if a and c and len(b["chain"]) < max_len:
            ra, rc = find(a), find(c)
            if ra == rc:
                continue
            pts = np.vstack(members[ra] + members[rc])
            if np.ptp(pts, axis=0).max() <= 2 * max_len:
                parent[rc] = ra
                members[ra] = members[ra] + members.pop(rc)
                continue
        keep.append(b)
    groups = {}
    for j in junctions:
        groups.setdefault(find(j), []).append(junctions[j])
    merged = {r: np.mean(v, axis=0) for r, v in groups.items()}
    for b in keep:
        b["ends"] = [find(e) if e else 0 for e in b["ends"]]
    return keep, merged


def link_through_junctions(branches, junctions, cos_min):
    """Join branch pairs that run straight through a junction (crossings stay one rod)."""
    inc = {}
    for i, b in enumerate(branches):
        for side, j in enumerate(b["ends"]):
            if j:
                inc.setdefault(j, []).append((i, side))
    partner = {}
    for j, ends in inc.items():
        cand = []
        for a in range(len(ends)):
            for c in range(a + 1, len(ends)):
                (ia, sa), (ic, sc) = ends[a], ends[c]
                if ia == ic:
                    continue
                da = _direction(branches[ia]["chain"], sa == 0)
                dc = _direction(branches[ic]["chain"], sc == 0)
                if da is None or dc is None:
                    continue
                cos = -float(da @ dc)          # straight continuation: directions opposite
                if cos >= cos_min:
                    cand.append((cos, ends[a], ends[c]))
        used = set()
        for cos, ea, ec in sorted(cand, reverse=True):
            if ea in used or ec in used:
                continue
            used |= {ea, ec}
            partner[ea], partner[ec] = (ec, j), (ea, j)
    rods, done = [], set()
    for i, b in enumerate(branches):
        if i in done:
            continue
        # walk to one end of the chain of linked branches
        cur, side = i, 0
        visited = {i}
        while (cur, side) in partner:
            (nxt, nside), _ = partner[(cur, side)]
            if nxt in visited:
                break
            visited.add(nxt)
            cur, side = nxt, 1 - nside
        # now walk forward from (cur, side) collecting chains
        pts, seq, cur_side = [], [], side
        visited = set()
        while True:
            visited.add(cur)
            ch = branches[cur]["chain"]
            ch = ch if cur_side == 0 else ch[::-1]
            if pts:
                j = partner[(prev, prev_exit)][1]
                if np.linalg.norm(junctions[j] - pts[-1][-1]) <= 2 * max(C.RECON_FULL_JUNCTION_MERGE_PX, 3):
                    pts.append(junctions[j][None, :])
            pts.append(ch)
            seq.append(cur)
            exit_side = 1 - cur_side
            if (cur, exit_side) not in partner:
                break
            (nxt, nside), _ = partner[(cur, exit_side)]
            if nxt in visited:
                break
            prev, prev_exit = cur, exit_side
            cur, cur_side = nxt, nside
        done |= set(seq)
        rods.append(np.vstack(pts))
    return rods


def split_at_kinks(chains, half_window_px, max_angle_deg):
    """Split chains where the direction turns by more than max_angle over +-half_window_px: a fibril
    with a persistence length of hundreds of nm does not kink like that within a few nm, such a
    kink is a wrong link at a junction."""
    out = []
    cmax = np.cos(np.deg2rad(max_angle_deg))
    for ch in chains:
        n = len(ch)
        w = int(half_window_px)
        if n < 2 * w + 3:
            out.append(ch)
            continue
        a = ch[w:n - w] - ch[:n - 2 * w]
        b = ch[2 * w:] - ch[w:n - w]
        cos = np.sum(a * b, 1) / np.maximum(np.linalg.norm(a, axis=1) * np.linalg.norm(b, axis=1), 1e-9)
        cuts = []
        i = 0
        while i < len(cos):
            if cos[i] < cmax:
                j = i
                while j + 1 < len(cos) and cos[j + 1] < cmax:
                    j += 1
                cuts.append(w + i + int(np.argmin(cos[i:j + 1])))
                i = j + 1
            else:
                i += 1
        prev = 0
        for c in cuts:
            out.append(ch[prev:c + 1])
            prev = c + 1
        out.append(ch[prev:])
    return [c for c in out if len(c) >= 2]


def bridge_gaps(chains, max_gap, cos_min, lateral_px=None):
    """Join free chain ends that point at each other across a short gap: a fibril passing under a
    brighter one loses its ridge next to the bright one (the convex flank of the bright fibril
    cancels its curvature). Greedy, shortest gap first; the gap is filled with a straight line."""
    lateral_px = C.RECON_FULL_LATERAL_PX if lateral_px is None else lateral_px
    ends = []
    for i, ch in enumerate(chains):
        if len(ch) < 6:
            continue
        for side in (0, 1):
            p = ch[0] if side == 0 else ch[-1]
            d = _direction(ch, side == 0)
            if d is not None:
                ends.append((i, side, p, d))
    cand = []
    if not ends:
        return chains
    from scipy.spatial import cKDTree
    for a, b in cKDTree(np.array([e[2] for e in ends])).query_pairs(max_gap):
        if a > b:
            a, b = b, a
        ia, sa, pa, da = ends[a]
        ib, sb, pb, db = ends[b]
        if ia == ib:
            continue
        gap = pb - pa
        dist = np.linalg.norm(gap)
        if dist > max_gap:
            continue
        # anti-parallel ends, each in front of the other, small lateral offset
        if -(da @ db) < cos_min or da @ gap < -1.0 or db @ (-gap) < -1.0:
            continue
        if abs(da[0] * gap[1] - da[1] * gap[0]) > lateral_px + 0.15 * dist:
            continue
        cand.append((dist, a, b))
    parent = list(range(len(chains)))
    joined = {}
    used = set()
    for dist, a, b in sorted(cand):
        ia, sa = ends[a][:2]
        ib, sb = ends[b][:2]
        if (ia, sa) in used or (ib, sb) in used:
            continue
        used |= {(ia, sa), (ib, sb)}
        joined[(ia, sa)] = (ib, sb)
        joined[(ib, sb)] = (ia, sa)
    out, done = [], set()
    for i in range(len(chains)):
        if i in done:
            continue
        cur, side = i, 0
        seen = {i}
        while (cur, side) in joined:              # walk to the start of the joined chain
            nxt, nside = joined[(cur, side)]
            if nxt in seen:
                break
            seen.add(nxt)
            cur, side = nxt, 1 - nside
        pts, cur_side, visit = [], side, set()
        while True:
            visit.add(cur)
            ch = chains[cur] if cur_side == 0 else chains[cur][::-1]
            if pts:
                a, b = pts[-1][-1], ch[0]
                n = int(np.ceil(np.linalg.norm(b - a)))
                if n > 1:
                    pts.append(a + np.outer(np.arange(1, n) / n, b - a))
            pts.append(ch)
            exit_side = 1 - cur_side
            if (cur, exit_side) not in joined:
                break
            nxt, nside = joined[(cur, exit_side)]
            if nxt in visit:
                break
            cur, cur_side = nxt, nside
        done |= visit
        out.append(np.vstack(pts))
    return out


# 4. Subpixel refinement of an existing XY chain.
def refine(chain_rc, image, step_px=None, smooth_px=None, max_shift=None):
    """Resample a pixel chain (row, col), move every vertex to the sub-pixel peak of the smoothed
    profile across the rod, smooth. Returns (x, y) vertices in array coordinates."""
    max_shift = C.RECON_FULL_MAX_SHIFT_PX if max_shift is None else max_shift
    step_px = C.RECON_FULL_REFINE_STEP_PX if step_px is None else step_px
    smooth_px = C.RECON_FULL_REFINE_SMOOTH_PX if smooth_px is None else smooth_px
    xy = chain_rc[:, ::-1].astype(float)
    seg = np.hypot(*np.diff(xy, axis=0).T)
    s = np.concatenate([[0], np.cumsum(seg)])
    if s[-1] < 2 * step_px:
        return None
    n = int(s[-1] / step_px) + 1
    t = np.linspace(0, s[-1], n)
    p = np.column_stack([np.interp(t, s, xy[:, 0]), np.interp(t, s, xy[:, 1])])
    win = min(int(smooth_px / step_px) * 2 + 1, (len(p) // 2) * 2 - 1)
    if win >= 5:
        p = savgol_filter(p, win, 2, axis=0)
    tan = np.gradient(p, axis=0)
    tan /= np.maximum(np.linalg.norm(tan, axis=1, keepdims=True), 1e-9)
    nrm = np.column_stack([-tan[:, 1], tan[:, 0]])
    offs = np.arange(-max_shift - 1, max_shift + 1.01, 0.5)
    sm = ndi.gaussian_filter(image.astype(float), 2.0)
    q = p[:, None, :] + offs[None, :, None] * nrm[:, None, :]
    prof = ndi.map_coordinates(sm, [q[..., 1].ravel(), q[..., 0].ravel()], order=1, mode="nearest").reshape(q.shape[:2])
    k = np.clip(np.argmax(prof, axis=1), 1, len(offs) - 2)
    y0, y1, y2 = prof[np.arange(len(k)), k - 1], prof[np.arange(len(k)), k], prof[np.arange(len(k)), k + 1]
    den = y0 - 2 * y1 + y2
    frac = np.where(np.abs(den) > 1e-9, 0.5 * (y0 - y2) / den, 0.0)
    shift = np.clip(offs[k] + 0.5 * np.clip(frac, -1, 1), -max_shift, max_shift)
    if win >= 5:
        shift = savgol_filter(shift, win, 1)
    return p + shift[:, None] * nrm


# 5. Public initial-guess orchestration; no depth fit.
def extract(image, noise, log=print):
    """All rods of an image: list of (x, y) vertex arrays (array coordinates), plus masks."""
    R, v = ridge_strength(image, normals=True)
    rn = noise_ridge_level(noise, float(np.median(image)))
    mask = apply_hysteresis_threshold(R, C.RECON_FULL_RIDGE_LOW * rn, C.RECON_FULL_RIDGE_HIGH * rn)
    mask &= ridge_core(R, v)
    mask = ndi.binary_dilation(mask, iterations=1)
    branches, junctions, sk = skeleton_branches(mask)
    n0 = len(branches)
    for _ in range(2):
        branches = prune_spurs(branches, C.RECON_FULL_SPUR_PX)
        branches, junctions = merge_close_junctions(branches, junctions, C.RECON_FULL_JUNCTION_MERGE_PX)
    chains = link_through_junctions(branches, junctions, C.RECON_FULL_CROSS_COS)
    chains = split_at_kinks(chains, C.RECON_FULL_KINK_HALF_PX, C.RECON_FULL_KINK_DEG)
    chains = bridge_gaps(chains, C.RECON_FULL_GAP_PX, C.RECON_FULL_GAP_COS)
    rods = []
    for ch in chains:
        v = refine(ch, image)
        if v is None:
            continue
        L = np.sum(np.hypot(*np.diff(v, axis=0).T)) * C.RECON_PIXEL_NM
        if L < C.RECON_FULL_MIN_LENGTH_NM:
            continue
        rods.append(v)
    log(f"  centre lines: ridge noise level {rn:.0f}, {n0} skeleton branches, {len(branches)} after spur pruning, "
        f"{len(chains)} chains, {len(rods)} rods >= {C.RECON_FULL_MIN_LENGTH_NM:g} nm")
    return rods, {"ridge": R, "mask": mask, "skeleton": sk, "noise_level": rn}


def compare_to_manual(rods, manual, tol_px=3.0):
    """Recall of manual polylines: fraction of their length within tol_px of an automatic rod, and
    the mean distance of the covered part (px)."""
    from scipy.spatial import cKDTree
    from .data import resample
    pts = np.vstack([resample(r, 0.5) for r in rods]) if rods else np.zeros((0, 2))
    tree = cKDTree(pts)
    out = []
    for name, xy in manual:
        q = resample(xy, 0.5)
        d, _ = tree.query(q)
        cov = d <= tol_px
        out.append({"rod": name, "length_px": float(len(q) * 0.5), "recall": float(cov.mean()),
                    "mean_dist_px": float(d[cov].mean()) if cov.any() else np.nan})
    return out
