"""
Whole-image rod renderer with occlusion (user, 2026-12-02) and the fit of the brightness parameter s along every rod.

Model (user, 2026-12-02):
  - one rod at perpendicular distance d from its centre line:
        v(d; s) = s I_max exp(-1/2 (d / sigma(s))^2)   for d <= cut (9 nm),  nothing beyond
        sigma(s) = sigma0 + k s^g                      (the only length, nm)
    s is dimensionless, 0 < s < 1 (peak brightness relative to I_max); it is not a depth in nm;
  - brightness does not add: at a pixel covered by several rods (d <= cut), only the topmost shows its profile, the others are cut
    off geometrically. Topmost = largest s (brighter = higher). Equal s: the larger value (hard version);
  - no background: a pixel covered by no rod is 0 (dark level of image 013 < 1 % of I_max).
Geometry: every (pixel, rod) pair with the pixel centre within `cut` of the rod's centre line (nearest sample of the resampled line,
so the ends are round caps). One entry per pixel and rod. s varies linearly along every rod between its knots (2-4 by length).
Rendering:
  hard  I(p) = v of the entry with the largest s at p (exactly the model; not differentiable in the order)
  soft  I(p) = sum_e w_e v_e / sum_e w_e,  w_e = exp(beta (s_e - max_p s)): softmax over the entries of a pixel, -> hard for
        beta -> infinity; used for the fit with beta increasing step by step.
Fit: pixel chi2 = sum (observed - rendered)^2 / detector variance over all pixels; free: s of every knot, s = sigmoid(u).
L-BFGS (strong Wolfe), one block per beta. Tests: tests/test_validation.py (test_occlusion_*).
"""
from __future__ import annotations

import math
import time

import numpy as np
import torch
from scipy import ndimage as ndi
from scipy.spatial import cKDTree

from .data import resample

DT = torch.float64


def sigma_law(s, law):
    return law["sigma0"] + law["k"] * s ** law["g"]


def n_knots(L, knots_by_length):
    for lim, k in knots_by_length:
        if L < lim:
            return int(k)
    return int(knots_by_length[-1][1])


class Scene:
    """Fixed (pixel, rod) entries of an image of shape (h, w) for centre lines in pixel coordinates (x = column, y = row)."""

    def __init__(self, shape, lines_px, px, cut_nm, sample_nm, knots_by_length, device="cpu", knots=None, signed=False):
        """knots: optional number of knots per rod (overrides knots_by_length); signed: also store the perpendicular (dp, signed) and
        axial (dl) components of the offset of every pixel from its nearest centre-line sample (nm), for lateral shifts (XY fit)."""
        h, w = shape
        self.h, self.w, self.px, self.device = h, w, px, torch.device(device)
        R = cut_nm / px
        pix, klo, wt, dd, rod, dps, dls, frm, arcs, lens = [], [], [], [], [], [], [], [], [], []
        self.samples, self.knot0, self.nk, self.L = [], [], [], []
        k0 = 0
        for r, v in enumerate(lines_px):
            p = resample(np.asarray(v, float), sample_nm / px)
            s = np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))]) * px
            L = float(s[-1])
            nk = n_knots(L, knots_by_length) if knots is None else max(int(knots[r]), 2)
            x0, x1 = max(int(np.floor(p[:, 0].min() - R)), 0), min(int(np.ceil(p[:, 0].max() + R)), w - 1)
            y0, y1 = max(int(np.floor(p[:, 1].min() - R)), 0), min(int(np.ceil(p[:, 1].max() + R)), h - 1)
            yy, xx = np.mgrid[y0:max(y1, y0 - 1) + 1, x0:max(x1, x0 - 1) + 1]     # empty when the rod lies outside the image
            q = np.column_stack([xx.ravel(), yy.ravel()]).astype(float).reshape(-1, 2)
            dist, idx = cKDTree(p).query(q, distance_upper_bound=R) if len(q) else (np.zeros(0), np.zeros(0, int))
            ok = np.isfinite(dist) & (dist * px <= cut_nm)
            t = s[idx[ok]] / max(L, 1e-12) * (nk - 1)
            lo = np.minimum(np.floor(t).astype(np.int64), nk - 2)
            pix.append((yy.ravel()[ok] * w + xx.ravel()[ok]).astype(np.int64))
            klo.append(k0 + lo)
            wt.append(t - lo)
            dd.append(dist[ok] * px)
            rod.append(np.full(int(ok.sum()), r, np.int64))
            if signed:
                tg = np.gradient(p, axis=0)
                tg /= np.maximum(np.linalg.norm(tg, axis=1, keepdims=True), 1e-12)
                nrm = np.column_stack([-tg[:, 1], tg[:, 0]])
                off = q[ok] - p[idx[ok]]
                dps.append(np.sum(off * nrm[idx[ok]], axis=1) * px)
                dls.append(np.sum(off * tg[idx[ok]], axis=1) * px)
                frm.append(np.column_stack([nrm[idx[ok]], tg[idx[ok]]]))           # nx, ny, tx, ty of the nearest sample
                arcs.append(s[idx[ok]])                                              # arc length of the nearest sample (nm)
                lens.append(np.full(int(ok.sum()), L))
            self.samples.append((p, s))
            self.knot0.append(k0)
            self.nk.append(nk)
            self.L.append(L)
            k0 += nk
        self.K = k0
        cat = lambda a, dt: torch.as_tensor(np.concatenate(a), dtype=dt, device=self.device)
        self.pix, self.klo, self.wt, self.d = cat(pix, torch.int64), cat(klo, torch.int64), cat(wt, DT), cat(dd, DT)
        self.rod = cat(rod, torch.int64)
        self.dp = cat(dps, DT) if signed else None
        self.dl = cat(dls, DT) if signed else None
        self.frame = cat(frm, DT) if signed else None               # per entry: normal (x, y) and tangent (x, y) in image axes
        self.arc = cat(arcs, DT) if signed else None                # arc length of the nearest sample (nm)
        self.Lr = cat(lens, DT) if signed else None                 # length of the rod of the entry (nm)
        if signed:                                                   # knot index range of the rod of every entry
            k0 = torch.as_tensor(np.asarray(self.knot0), dtype=torch.int64, device=self.device)
            nkr = torch.as_tensor(np.asarray(self.nk), dtype=torch.int64, device=self.device)
            self.k0e, self.nke = k0[self.rod], nkr[self.rod]
        self.R = len(lines_px)
        self.n_pix = h * w

    def s_entries(self, s_k):
        return s_k[self.klo] * (1 - self.wt) + s_k[self.klo + 1] * self.wt

    def values(self, s_k, i_max, law):
        s = self.s_entries(s_k)
        return s, s * i_max * torch.exp(-0.5 * (self.d / sigma_law(s, law)) ** 2)

    def render(self, s_k, i_max, law, beta=None):
        """Image (flat, h * w). beta None: hard occlusion; else soft occlusion with sharpness beta (1/s)."""
        s, v = self.values(s_k, i_max, law)
        neg = torch.full((self.n_pix,), -math.inf, dtype=DT, device=self.device)
        top = neg.scatter_reduce(0, self.pix, s.detach(), "amax")
        if beta is None:
            win = s.detach() == top[self.pix]
            val = neg.scatter_reduce(0, self.pix, torch.where(win, v, torch.full_like(v, -math.inf)), "amax")
            return torch.where(torch.isfinite(val), val, torch.zeros_like(val))
        wgt = torch.exp(beta * (s - top[self.pix]))
        zero = torch.zeros(self.n_pix, dtype=DT, device=self.device)
        Z = zero.index_add(0, self.pix, wgt)
        num = zero.index_add(0, self.pix, wgt * v)
        return torch.where(Z > 0, num / torch.clamp(Z, min=1e-300), zero)

    def covered(self):
        c = torch.zeros(self.n_pix, dtype=torch.bool, device=self.device)
        c[self.pix] = True
        return c


def s_init(scene, smooth, i_max, lo=0.01, hi=0.99):
    """s of every knot from the axis brightness: median of the smoothed image along the knot's share of the line / i_max."""
    out = np.zeros(scene.K)
    for r, (p, s) in enumerate(scene.samples):
        P = ndi.map_coordinates(smooth, [p[:, 1], p[:, 0]], order=1)
        nk = scene.nk[r]
        sk = np.linspace(0, scene.L[r], nk)
        half = scene.L[r] / (nk - 1) / 2
        for j in range(nk):
            sel = np.abs(s - sk[j]) <= half + 1e-9
            out[scene.knot0[r] + j] = float(np.median(P[sel])) / i_max
    return np.clip(out, lo, hi)


def fit(scene, obs, var, i_max, law, s_k0, betas, max_iter, log=print):
    """Minimise the pixel chi2 over the knots (s = sigmoid(u)), one L-BFGS block per beta (soft occlusion)."""
    dev = scene.device
    obs_t = torch.as_tensor(np.asarray(obs, float).ravel(), dtype=DT, device=dev)
    ivar = torch.as_tensor(1.0 / np.asarray(var, float).ravel(), dtype=DT, device=dev)
    s0 = np.clip(np.asarray(s_k0, float), 1e-4, 1 - 1e-4)
    u = torch.as_tensor(np.log(s0 / (1 - s0)), dtype=DT, device=dev).requires_grad_(True)
    hist = []
    t0 = time.time()

    def chi2(beta):
        return torch.sum((obs_t - scene.render(torch.sigmoid(u), i_max, law, beta)) ** 2 * ivar)

    for beta in betas:
        opt = torch.optim.LBFGS([u], lr=1.0, max_iter=max_iter, history_size=50, line_search_fn="strong_wolfe",
                                tolerance_grad=1e-10, tolerance_change=1e-14)

        def closure():
            opt.zero_grad()
            f = chi2(beta)
            f.backward()
            return f
        opt.step(closure)
        with torch.no_grad():
            f_soft = float(chi2(beta))
            f_hard = float(chi2(None))
        n_it = int(opt.state[opt._params[0]].get("n_iter", 0))
        hist.append({"beta": beta, "iterations": n_it, "chi2_soft": f_soft, "chi2_hard": f_hard, "t_s": time.time() - t0})
        log(f"    beta {beta:g}: chi2 soft {f_soft:.6g}, hard {f_hard:.6g} ({n_it} iterations, {time.time() - t0:.0f} s)")
    return torch.sigmoid(u).detach().cpu().numpy(), hist


# ══ Alpha model (user, 2026-12-02: "Die Ränder werden nicht dunkler, sondern transparenter ... es ist beides ... bei der Hälfte
#    Helligkeitsverlust fällt die Transparenz von 1 auf 0 innerhalb von 2 nm linear ab") ══
#   brightness C(d; s) = s I_max exp(-1/2 (d / sigma(s))^2),  opacity alpha(d; s) = clip(1 - (d - x_t) / ramp, 0, 1),
#   x_t = onset_k sigma(s) (onset_k = sqrt(2 ln 2): C has fallen to half),
#   pixel: "over" compositing from the topmost rod (largest s) down to a smooth background B(x, y):
#       I = sum_e alpha_e C_e prod_{b above e} (1 - alpha_b) + B prod_e (1 - alpha_e)
#   hard: exact order by s (entries of a pixel sorted); soft (fit): "above" weighted with sigmoid(beta (s_b - s_e)), pairs of entries
#   of the same pixel, as renderer_sparse.py. Nothing adds up beyond the brightest contribution; no hard edges.

LOG_FLOOR = 1e-30


def onset_k(onset):
    return math.sqrt(2 * math.log(1 / onset))


class AlphaScene(Scene):
    """Scene with a reach of x_t(s = 1) + ramp, the pairs of entries sharing a pixel and a bilinear background grid."""

    def __init__(self, shape, lines_px, px, law, onset, ramp_nm, sample_nm, knots_by_length, bg_spacing_nm, device="cpu",
                 shift_max_nm=0.0, knots=None, profile="alpha", v1_sigma_nm=None, v1_reach_sigma=None):
        """shift_max_nm > 0: lateral shifts of the centre lines (XY fit) up to this value are possible; the reach grows by it.
        profile "alpha": profile s I_max exp(-d^2 / 2 sigma(s)^2), opacity 1 up to `onset` of the peak, then linear to 0 within ramp_nm.
        profile "v1" (user, 2026-12-03: "die Intensitätsfunktion des Renderers an V1 angleichen"): the Gaussian stroke of the
        stäbchen renderer of iteration 1 (recon/model.py, page 01): g = exp(-d^2 / 2 sigma^2) with constant sigma = v1_sigma_nm,
        colour s I_max, opacity g, i.e. one rod over B gives s I_max g + (1 - g) B; reach v1_reach_sigma sigma (law, onset, ramp unused)."""
        self.law, self.ok, self.ramp, self.shift_max = law, onset_k(onset), ramp_nm, float(shift_max_nm)
        if profile not in ("alpha", "v1"):
            raise ValueError(profile)
        self.profile, self.v1_sigma = profile, v1_sigma_nm
        if profile == "v1":
            reach = v1_reach_sigma * v1_sigma_nm + self.shift_max
        else:
            reach = self.ok * sigma_law(1.0, law) + ramp_nm + self.shift_max
        super().__init__(shape, lines_px, px, reach, sample_nm, knots_by_length, device, knots=knots, signed=self.shift_max > 0)
        self.reach_nm = reach
        pix = self.pix.cpu().numpy()
        order = np.argsort(pix, kind="stable")
        ps = pix[order]
        pa, pb = [], []
        k = 1
        while True:
            same = ps[k:] == ps[:-k]
            if not same.any():
                break
            i = np.flatnonzero(same)
            pa += [order[i], order[i + k]]
            pb += [order[i + k], order[i]]
            k += 1
        cat = lambda a: torch.as_tensor(np.concatenate(a) if a else np.zeros(0, np.int64), dtype=torch.int64, device=self.device)
        self.pair_e, self.pair_b = cat(pa), cat(pb)          # entry e is (softly) occluded by entry b
        h, w = shape
        ny = max(int(round(h * px / bg_spacing_nm)) + 1, 2)
        nx = max(int(round(w * px / bg_spacing_nm)) + 1, 2)
        self.bg_shape = (ny, nx)
        self.Wy = torch.as_tensor(_lin_w(h, ny), dtype=DT, device=self.device)
        self.Wx = torch.as_tensor(_lin_w(w, nx), dtype=DT, device=self.device)

    def background(self, G):
        return (self.Wy @ G @ self.Wx.T).reshape(-1)

    def axial(self, trans):
        """Axial position (nm) of every entry relative to its rod moved by trans (R x 2)."""
        T = trans[self.rod]
        tt = T[:, 0] * self.frame[:, 2] + T[:, 1] * self.frame[:, 3]
        return self.arc + self.dl - tt

    def s_moved(self, s_k, trans):
        """s of every entry at its axial position on the moved rod (linear between the knots, clamped to the rod)."""
        a = torch.clamp(self.axial(trans), min=0.0)
        a = torch.minimum(a, self.Lr)
        tk = (a / torch.clamp(self.Lr, min=1e-12) * (self.nke - 1)).detach()
        lo = torch.minimum(torch.floor(tk).to(torch.int64), self.nke - 2)
        w = a / torch.clamp(self.Lr, min=1e-12) * (self.nke - 1) - lo
        return s_k[self.k0e + lo] * (1 - w) + s_k[self.k0e + lo + 1] * w

    def distance(self, shift_k=None, trans=None):
        """Distance of every entry from its moved centre line, nm.
        shift_k: lateral shift per knot (nm, along the normal of the line), linear between the knots like s;
        trans: rigid translation (dx, dy) per rod (nm, image x = column, y = row; R x 2): the whole rod moves without bending
        (user, 2026-12-02: "keine Knicke ... in X und Y Richtung maximal 3 nm"); beyond the rod ends the axial offset moves with it
        (round caps), along the rod the line only slides into itself."""
        if shift_k is None and trans is None:
            return self.d
        if trans is not None:
            T = trans[self.rod]
            tn = T[:, 0] * self.frame[:, 0] + T[:, 1] * self.frame[:, 1]
            tt = T[:, 0] * self.frame[:, 2] + T[:, 1] * self.frame[:, 3]
            a = self.arc + self.dl - tt                              # axial position of the pixel relative to the moved rod
            dl = torch.where(a < 0, a, torch.where(a > self.Lr, a - self.Lr, torch.zeros_like(a)))
            return torch.sqrt((self.dp - tn) ** 2 + dl ** 2 + 1e-12)
        dsh = shift_k[self.klo] * (1 - self.wt) + shift_k[self.klo + 1] * self.wt
        return torch.sqrt((self.dp - dsh) ** 2 + self.dl ** 2 + 1e-12)

    def terms(self, s_k, i_max, shift_k=None, trans=None):
        s = self.s_entries(s_k) if trans is None else self.s_moved(s_k, trans)
        d = self.distance(shift_k, trans)
        if self.profile == "v1":
            g = torch.exp(-0.5 * (d / self.v1_sigma) ** 2)
            return s, s * i_max, g
        sg = sigma_law(s, self.law)
        c = s * i_max * torch.exp(-0.5 * (d / sg) ** 2)
        a = torch.clamp(1.0 - (d - self.ok * sg) / self.ramp, 0.0, 1.0)
        return s, c, a

    def render_alpha(self, s_k, G, i_max, beta=None, shift_k=None, trans=None):
        s, c, a = self.terms(s_k, i_max, shift_k, trans)
        B = self.background(G)
        lt = torch.log(torch.clamp(1.0 - a, min=LOG_FLOOR))
        zero = torch.zeros(self.n_pix, dtype=DT, device=self.device)
        T_all = torch.exp(zero.index_add(0, self.pix, lt))
        if beta is None:
            key = self.pix.to(DT) + 0.5 * (1.0 - s.detach())           # pixel, then decreasing s
            idx = torch.argsort(key, stable=True)                       # exact ties of s: the rod listed first is on top
            ps, ls = self.pix[idx], lt[idx]
            cs = torch.cumsum(ls, 0) - ls                               # exclusive running sum over the sorted entries
            start = torch.ones_like(ps, dtype=torch.bool)
            start[1:] = ps[1:] != ps[:-1]
            gid = torch.cumsum(start.to(torch.int64), 0) - 1
            base = cs[start][gid]
            T_before = torch.empty_like(lt)
            T_before[idx] = torch.exp(cs - base)
        else:
            w = torch.sigmoid(beta * (s[self.pair_b] - s[self.pair_e]))
            lo = torch.log(torch.clamp(1.0 - a[self.pair_b] * w, min=LOG_FLOOR))
            T_before = torch.exp(torch.zeros_like(lt).index_add(0, self.pair_e, lo))
        return zero.index_add(0, self.pix, a * c * T_before) + B * T_all


def _lin_w(n, m):
    t = np.arange(n) / max(n - 1, 1) * (m - 1)
    lo = np.minimum(np.floor(t).astype(int), m - 2)
    f = t - lo
    W = np.zeros((n, m))
    W[np.arange(n), lo] = 1 - f
    W[np.arange(n), lo + 1] = f
    return W


def bg_init(scene, img, q=5.0):
    """Background nodes: q-th percentile of the image in a window of one node spacing around each node."""
    ny, nx = scene.bg_shape
    G = np.zeros((ny, nx))
    ys, xs = np.linspace(0, scene.h - 1, ny), np.linspace(0, scene.w - 1, nx)
    hy, hx = max(int(scene.h / (ny - 1) / 2), 1), max(int(scene.w / (nx - 1) / 2), 1)
    for i, y in enumerate(ys):
        for j, x in enumerate(xs):
            G[i, j] = np.percentile(img[max(int(y) - hy, 0):int(y) + hy + 1, max(int(x) - hx, 0):int(x) + hx + 1], q)
    return G


def fit_alpha(scene, obs, var, i_max, s_k0, G0, betas, max_iter, log=print, fit_shift=False, shift_k0=None, bg_mode="free",
              shift_mode="normal"):
    """Pixel chi2 over the knots (s = sigmoid(u)), the background nodes and, with fit_shift, the lateral shift of every knot
    (shift = shift_max tanh(v), scene.shift_max > 0); one L-BFGS block per beta (soft order).
    bg_mode: "free" (background nodes free), "nonneg" (nodes = softplus of free values, >= 0), "zero" (no background, G = 0).
    shift_mode: "normal" (lateral shift per knot along the line normal) or "translate" (rigid (dx, dy) per rod, each component
    bounded by shift_max).
    Returns s_k, G, hist (and the shifts with fit_shift: per knot, or R x 2 translations)."""
    dev = scene.device
    obs_t = torch.as_tensor(np.asarray(obs, float).ravel(), dtype=DT, device=dev)
    ivar = torch.as_tensor(1.0 / np.asarray(var, float).ravel(), dtype=DT, device=dev)
    s0 = np.clip(np.asarray(s_k0, float), 1e-4, 1 - 1e-4)
    K = scene.K
    ny, nx = scene.bg_shape
    if bg_mode not in ("free", "nonneg", "zero"):
        raise ValueError(bg_mode)
    g0 = np.zeros(ny * nx) if G0 is None else np.asarray(G0, float).ravel() / 1000.0
    if bg_mode == "nonneg":
        g0 = np.log(np.expm1(np.maximum(g0, 1e-3)))            # softplus^-1
    parts = [torch.as_tensor(np.log(s0 / (1 - s0)), dtype=DT, device=dev)]
    if bg_mode != "zero":
        parts.append(torch.as_tensor(g0, dtype=DT, device=dev))
    if fit_shift:
        if scene.shift_max <= 0:
            raise ValueError("the scene was built without shift_max_nm")
        n_sh = K if shift_mode == "normal" else 2 * scene.R
        v0 = np.zeros(n_sh) if shift_k0 is None else np.arctanh(np.clip(np.asarray(shift_k0, float).ravel() / scene.shift_max,
                                                                         -0.999, 0.999))
        parts.append(torch.as_tensor(v0, dtype=DT, device=dev))
    x = torch.cat(parts).requires_grad_(True)
    nG = 0 if bg_mode == "zero" else ny * nx

    def unpack(x):
        sh = scene.shift_max * torch.tanh(x[K + nG:]) if fit_shift else None
        if sh is not None and shift_mode == "translate":
            sh = sh.reshape(-1, 2)
        if bg_mode == "zero":
            G = torch.zeros((ny, nx), dtype=DT, device=dev)
        else:
            g = x[K:K + nG].reshape(ny, nx)
            G = (torch.nn.functional.softplus(g) if bg_mode == "nonneg" else g) * 1000.0
        return torch.sigmoid(x[:K]), G, sh

    hist = []
    t0 = time.time()

    def chi2(beta):
        s_k, G, sh = unpack(x)
        if shift_mode == "translate":
            return torch.sum((obs_t - scene.render_alpha(s_k, G, i_max, beta, None, sh)) ** 2 * ivar)
        return torch.sum((obs_t - scene.render_alpha(s_k, G, i_max, beta, sh)) ** 2 * ivar)

    for beta in betas:
        opt = torch.optim.LBFGS([x], lr=1.0, max_iter=max_iter, history_size=50, line_search_fn="strong_wolfe",
                                tolerance_grad=1e-10, tolerance_change=1e-14)

        def closure():
            opt.zero_grad()
            f = chi2(beta)
            f.backward()
            return f
        opt.step(closure)
        with torch.no_grad():
            f_soft, f_hard = float(chi2(beta)), float(chi2(None))
        n_it = int(opt.state[opt._params[0]].get("n_iter", 0))
        hist.append({"beta": beta, "iterations": n_it, "chi2_soft": f_soft, "chi2_hard": f_hard, "t_s": time.time() - t0})
        log(f"    beta {beta:g}: chi2 soft {f_soft:.6g}, hard {f_hard:.6g} ({n_it} iterations, {time.time() - t0:.0f} s)")
    s_k, G, sh = unpack(x.detach())
    out = (s_k.cpu().numpy(), G.cpu().numpy(), hist)
    return out + (sh.cpu().numpy(),) if fit_shift else out


# ══ Joining rods across gaps (user, 2026-12-02: "Lücken schließen, da nun Rods zusammengefügt werden, wenn eine Lücke von 12 Nanometern
#    überbrückbar ist, wenn die Richtung der Fasern nicht mehr als 15 Grad abweicht") ══

def _end_dirs(p, px, tangent_nm):
    """Outward unit directions at the start and the end of a polyline (px), from the chord over the first / last tangent_nm."""
    seg = np.hypot(*np.diff(p, axis=0).T) * px
    s = np.concatenate([[0.0], np.cumsum(seg)])
    L = s[-1]
    n = min(tangent_nm, L)
    a = np.array([np.interp(n, s, p[:, 0]), np.interp(n, s, p[:, 1])])
    b = np.array([np.interp(L - n, s, p[:, 0]), np.interp(L - n, s, p[:, 1])])
    d0, d1 = p[0] - a, p[-1] - b
    return d0 / max(np.linalg.norm(d0), 1e-12), d1 / max(np.linalg.norm(d1), 1e-12)


def join_rods(lines_px, px, gap_nm, angle_deg, tangent_nm=5.0):
    """Joins rods whose ends face each other: end distance <= gap_nm, the two outward directions anti-parallel within angle_deg, and
    (for gaps > 0.5 nm) the bridge within angle_deg of both directions. Greedy by gap, every end used once, no cycles.
    Returns the joined polylines (the gap bridged by a straight segment), for each the list of (original index, reversed), and the
    accepted joins [(i, end_i, j, end_j, gap_nm, angle_deg)] (end 0 = start, 1 = end of the polyline)."""
    n = len(lines_px)
    P = [np.asarray(v, float) for v in lines_px]
    ends, dirs = [], []
    for p in P:
        d0, d1 = _end_dirs(p, px, tangent_nm)
        ends += [p[0], p[-1]]
        dirs += [d0, d1]
    ends, dirs = np.array(ends), np.array(dirs)
    cos_lim = math.cos(math.radians(angle_deg))
    cand = []
    for a, b in cKDTree(ends).query_pairs(gap_nm / px, output_type="ndarray"):
        if a // 2 == b // 2:
            continue
        if float(dirs[a] @ dirs[b]) > -cos_lim:
            continue
        br = ends[b] - ends[a]
        g = float(np.linalg.norm(br)) * px
        if g > 0.5:
            u = br / np.linalg.norm(br)
            if float(u @ dirs[a]) < cos_lim or float(-u @ dirs[b]) < cos_lim:
                continue
        ang = math.degrees(math.acos(min(1.0, -float(dirs[a] @ dirs[b]))))
        cand.append((g, ang, int(a), int(b)))
    cand.sort()
    parent = list(range(n))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    used, link, joins = set(), {}, []
    for g, ang, a, b in cand:
        if a in used or b in used or find(a // 2) == find(b // 2):
            continue
        used |= {a, b}
        parent[find(a // 2)] = find(b // 2)
        link[a], link[b] = b, a
        joins.append((a // 2, a % 2, b // 2, b % 2, g, ang))
    out, groups, seen = [], [], set()
    for i in range(n):
        if i in seen:
            continue
        r, e = i, 0                              # walk to the free end of the chain that contains rod i
        while 2 * r + e in link:
            o = link[2 * r + e]
            r, e = o // 2, 1 - o % 2
        chain, pts = [], []
        cur, entry = r, e                        # enter rod cur at its end `entry` (a free end)
        while True:
            seen.add(cur)
            rev = entry == 1
            pts.append(P[cur][::-1] if rev else P[cur])
            chain.append((cur, rev))
            exit_end = 2 * cur + (0 if rev else 1)
            if exit_end not in link:
                break
            nxt = link[exit_end]
            cur, entry = nxt // 2, nxt % 2
        out.append(np.vstack(pts))
        groups.append(chain)
    return out, groups, joins


# ── depth laws and interpenetration of the 3D network (user, 2026-12-02/03) ────────────────────────────────────────────────────────
def rank_depth(s_list, w_list, depth_nm):
    """Depth z = Z (1 - F(s)) with F the weighted distribution function of all s (weights: fibre length per point). Every depth
    interval of 0..Z then holds the same fibre length (user, 2026-12-02: fibres "etwas gleicher verteilt"); the order in s is kept."""
    s_all, w_all = np.concatenate([np.asarray(s, float) for s in s_list]), np.concatenate([np.asarray(w, float) for w in w_list])
    o = np.argsort(s_all, kind="stable")
    F = np.cumsum(w_all[o]) / w_all.sum()
    s_sorted = s_all[o]
    return [depth_nm * (1.0 - np.interp(np.asarray(s, float), s_sorted, F)) for s in s_list]


def _seg_seg(p0, p1, q0, q1):
    """Smallest distance between the segments p0-p1 and q0-q1 (3D, arrays of shape (n, 3)); returns d, t (on p), u (on q)."""
    d1, d2, r = p1 - p0, q1 - q0, p0 - q0
    a, e, f = (d1 * d1).sum(1), (d2 * d2).sum(1), (d2 * r).sum(1)
    c, b = (d1 * r).sum(1), (d1 * d2).sum(1)
    den = a * e - b * b
    t = np.where(den > 1e-12, np.clip((b * f - c * e) / np.where(den > 1e-12, den, 1), 0, 1), 0.0)
    u = (b * t + f) / np.where(e > 1e-12, e, 1)
    u_c = np.clip(u, 0, 1)
    t = np.where(u != u_c, np.clip((b * u_c - c) / np.where(a > 1e-12, a, 1), 0, 1), t)
    u = u_c
    v = (p0 + d1 * t[:, None]) - (q0 + d2 * u[:, None])
    return np.sqrt((v * v).sum(1)), t, u


def rod_contacts(xyz_list, radius, end_nm=5.0, step_nm=1.0):
    """Closest approach of every pair of distinct rods (centre lines xyz in nm) closer than 2 radius: cylinders of that radius
    interpenetrate there by depth = 2 radius - d. kind 'cross': the closest points lie >= end_nm from the ends of both rods
    (one fibre passes another); 'end': an end of one rod touches the other (junction or continuation).
    Candidates from points every step_nm, the distance then exact between the segments next to the closest points."""
    P, rid, arc, L, seg_of = [], [], [], [], []
    for k, q in enumerate(xyz_list):
        q = np.asarray(q, float)
        a = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
        t = np.unique(np.r_[np.arange(0, a[-1], step_nm), a[-1]])
        P.append(np.column_stack([np.interp(t, a, q[:, i]) for i in range(3)]))
        rid.append(np.full(len(t), k)); arc.append(t); L.append(a[-1])
    starts = np.cumsum([0] + [len(p) for p in P])
    P, rid, arc = np.vstack(P), np.concatenate(rid), np.concatenate(arc)
    pairs = cKDTree(P).query_pairs(2 * radius + step_nm, output_type="ndarray")
    pairs = pairs[rid[pairs[:, 0]] != rid[pairs[:, 1]]]
    if not len(pairs):
        return []
    i, j = pairs[:, 0], pairs[:, 1]
    swap = rid[i] > rid[j]
    i, j = np.where(swap, j, i), np.where(swap, i, j)
    d0 = np.linalg.norm(P[i] - P[j], axis=1)
    key = rid[i].astype(np.int64) * len(xyz_list) + rid[j]
    o = np.lexsort((d0, key))
    first = o[np.r_[True, key[o][1:] != key[o][:-1]]]          # closest sample pair of every rod pair
    out = []
    for m in first:
        a_, b_ = int(rid[i[m]]), int(rid[j[m]])
        best = (np.inf, 0.0, 0.0)
        for ia in (i[m] - 1, i[m]):                              # the two segments at each closest sample
            if ia < starts[a_] or ia + 1 >= starts[a_ + 1]:
                continue
            for jb in (j[m] - 1, j[m]):
                if jb < starts[b_] or jb + 1 >= starts[b_ + 1]:
                    continue
                d, t, u = _seg_seg(P[ia][None], P[ia + 1][None], P[jb][None], P[jb + 1][None])
                if d[0] < best[0]:
                    best = (float(d[0]), arc[ia] + t[0] * (arc[ia + 1] - arc[ia]), arc[jb] + u[0] * (arc[jb + 1] - arc[jb]))
        d, sa, sb = best
        if d >= 2 * radius:
            continue
        ea, eb = min(sa, L[a_] - sa), min(sb, L[b_] - sb)
        out.append({"rod_a": a_, "rod_b": b_, "d_nm": d, "depth_nm": 2 * radius - d, "end_a_nm": float(ea), "end_b_nm": float(eb),
                    "arc_a_nm": float(sa), "arc_b_nm": float(sb),
                    "kind": "cross" if min(ea, eb) >= end_nm else "end"})
    return out


# ══ Bell of one rod over a constant background and its parameters fitted to a target bell (user, 2026-12-10: "dass es für V3 nun an
#    V1 angeglichen wird. Die Formel soll sich nicht verändern, aber die Parameter der Formel"; examples/Methodenteil_Bilder/
#    glocke_v1_angleichen.py) ══
ALPHA_PROFILE_PARAMS = ("sigma0", "k", "g", "onset", "ramp_nm")


def alpha_profile(d, s, i_max, p, background=0.0):
    """One straight rod over a constant background B in the alpha model (numpy, the formula of AlphaScene.terms / render_alpha):
        I(d; s) = alpha C + (1 - alpha) B,  C = s I_max exp(-1/2 (d / sigma(s))^2),  sigma(s) = sigma0 + k s^g,
        alpha = clip(1 - (|d| - onset_k(onset) sigma(s)) / ramp_nm, 0, 1).
    p: dict with ALPHA_PROFILE_PARAMS. d, s, background broadcast."""
    d = np.abs(np.asarray(d, float))
    s = np.asarray(s, float)
    sg = p["sigma0"] + p["k"] * s ** p["g"]
    c = s * i_max * np.exp(-0.5 * (d / sg) ** 2)
    a = np.clip(1.0 - (d - onset_k(p["onset"]) * sg) / p["ramp_nm"], 0.0, 1.0)
    return a * c + (1.0 - a) * background


ALPHA_PROFILE_BOUNDS = {"sigma0": (0.3, 30.0), "k": (0.0, 50.0), "g": (0.05, 10.0), "onset": (1e-4, 0.999), "ramp_nm": (0.05, 40.0)}


def fit_alpha_profile(d, s, backgrounds, target, i_max, start, free, n_starts=8, seed=0):
    """Parameters `free` (subset of ALPHA_PROFILE_PARAMS) of the alpha bell that best reproduce target bells.
    target: array (len(backgrounds), len(s), len(d)), the bell of the rod with peak s I_max over each background.
    Loss: sum over all bells of ((alpha_profile - target) / max(target of that bell))^2, i.e. every depth and background counts
    with the same relative weight. Bounded least squares (TRF), the start dict and n_starts - 1 random starts inside the bounds;
    the best is returned as (params dict, rms of the relative residual)."""
    from scipy.optimize import least_squares
    d, s, B = np.asarray(d, float), np.asarray(s, float), np.asarray(backgrounds, float)
    target = np.asarray(target, float)
    scale = np.max(np.abs(target), axis=-1, keepdims=True)
    lo = np.array([ALPHA_PROFILE_BOUNDS[n][0] for n in free])
    hi = np.array([ALPHA_PROFILE_BOUNDS[n][1] for n in free])

    def full(q):
        p = dict(start)
        p.update(zip(free, q))
        return p

    def res(q):
        model = alpha_profile(d[None, None, :], s[None, :, None], i_max, full(q), B[:, None, None])
        return ((model - target) / scale).ravel()

    rng = np.random.default_rng(seed)
    starts = [np.clip([start[n] for n in free], lo, hi)] + [lo + (hi - lo) * rng.random(len(free)) for _ in range(n_starts - 1)]
    best = None
    for x0 in starts:
        r = least_squares(res, x0, bounds=(lo, hi), x_scale="jac", diff_step=1e-6, max_nfev=4000)
        if best is None or r.cost < best.cost:
            best = r
    return full(best.x), float(np.sqrt(np.mean(best.fun ** 2)))


def fit_gauss_sigma_law(d, s, i_max, background, target, start, n_starts=8, seed=0):
    """sigma0, k, g of the Gaussian of the alpha profile WITHOUT its opacity ramp, fitted to target bells over a constant background B
    (user, 2026-12-10: "Das Angleichen soll ohne die Alpha-Rampe gelten und es soll mit einem Background geschehen"):
        model(d; s) = B + (s I_max - B) exp(-1/2 (d / sigma(s))^2),  sigma(s) = sigma0 + k s^g
    i.e. the Gaussian of peak s I_max standing on the background (flanks -> B). target: (len(s), len(d)).
    Loss: residual relative to the maximum of each target bell; bounded least squares from `start` and n_starts - 1 random starts.
    Returns (law dict, rms of the relative residual)."""
    from scipy.optimize import least_squares
    names = ("sigma0", "k", "g")
    d, s, target = np.asarray(d, float), np.asarray(s, float), np.asarray(target, float)
    scale = np.max(np.abs(target), axis=-1, keepdims=True)
    lo = np.array([ALPHA_PROFILE_BOUNDS[n][0] for n in names])
    hi = np.array([ALPHA_PROFILE_BOUNDS[n][1] for n in names])

    def res(q):
        sg = q[0] + q[1] * s[:, None] ** q[2]
        model = background + (s[:, None] * i_max - background) * np.exp(-0.5 * (d[None, :] / sg) ** 2)
        return ((model - target) / scale).ravel()

    rng = np.random.default_rng(seed)
    starts = [np.clip([start[n] for n in names], lo, hi)] + [lo + (hi - lo) * rng.random(3) for _ in range(n_starts - 1)]
    best = None
    for x0 in starts:
        r = least_squares(res, x0, bounds=(lo, hi), x_scale="jac", diff_step=1e-6, max_nfev=4000)
        if best is None or r.cost < best.cost:
            best = r
    return dict(zip(names, (float(v) for v in best.x))), float(np.sqrt(np.mean(best.fun ** 2)))


def onset_for_distance(x_full_nm, sigma_nm):
    """onset of the alpha profile whose opacity stays 1 up to |d| = x_full_nm for a constant sigma: x_t = onset_k(onset) sigma."""
    return math.exp(-0.5 * (x_full_nm / sigma_nm) ** 2)
