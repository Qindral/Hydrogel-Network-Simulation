"""
Bell renderer of the Gauss Simulation (V3) with real occlusion: the order of the rods comes from the 3D depth of the network (user,
2026-12-21: "es muss ein echt ueberlappung geben auch seitlich von der fibrillenmitte", for all reconstructions).

Why: occlusion_full.AlphaScene orders the rods in every pixel by the locally fitted brightness s. Where two rods are about equally
bright the order flips from pixel to pixel, and because a rod is opaque up to 8 nm but dark there, every flip is a jump.
Model: bell and opacity a of AlphaScene with real occlusion (user, 2026-12-21: "es muss ein echt ueberlappung geben auch seitlich von
der fibrillenmitte"; before the same day: soft blend over 3 nm, through which lower rods shone). For every pair of rods each connected
region where they overlap gets ONE order: the rod whose depth in the 3D network (netzwerke.gauss_lines) is smaller on the mean over the
region is on top and covers the other over its whole opaque width (8 nm from the centre line, 0 at 10 nm), never per pixel. In a pixel
with several rods the regions are fixed from the largest to the smallest depth difference; a region that would close a cycle (a over b over c
over a) is turned as a whole, so that every pixel has a consistent order, and
image = sum_e a_e c_e prod_{b above e} (1 - a_b) + background prod (1 - a).
Fit (render_ordered): brightness s per knot (OCC_KNOT_SPACING_NM) and background (>= 0) with occlusion_full.fit_alpha; the centre lines
stay those of the first fit (occlusion_batch.fit_image, which moves them), so the image shows exactly the 3D network.
Test: test_depth_order_scene_known_answer.
"""
from __future__ import annotations

import numpy as np
import torch
from scipy import ndimage as ndi

from .. import config as C
from . import occlusion_full as OF

MAX_ITER = 600            # set by Claude: L-BFGS iterations (one block, the order does not depend on s)


class DepthOrderScene(OF.AlphaScene):
    """AlphaScene with a fixed, hard order per overlap region from the depth z_k (nm, one value per knot, larger = deeper)."""

    def set_order(self, z_k):
        z = self.s_entries(torch.as_tensor(np.asarray(z_k, float), dtype=OF.DT, device=self.device)).cpu().numpy()
        _, _, a = self.terms(torch.ones(len(z_k), dtype=OF.DT, device=self.device), 1.0)       # opacity does not depend on s (k = 0)
        a, e, b = a.cpu().numpy(), self.pair_e.cpu().numpy(), self.pair_b.cpu().numpy()
        rod, pix = self.rod.cpu().numpy(), self.pix.cpu().numpy()
        keep = (rod[e] < rod[b]) & (a[e] > 0) & (a[b] > 0)
        e, b = e[keep], b[keep]
        idx = np.lexsort((rod[b], rod[e]))
        e, b = e[idx], b[idx]
        regions = []                                                # (mean depth of e minus depth of b, entries e, entries b)
        for part in np.split(np.arange(len(e)), np.flatnonzero(np.diff(rod[e]) | np.diff(rod[b])) + 1):
            if not len(part):
                continue
            y, x = np.divmod(pix[e[part]], self.Wx.shape[0])          # image width
            mask = np.zeros((np.ptp(y) + 1, np.ptp(x) + 1), bool)
            mask[y - y.min(), x - x.min()] = True
            lab = ndi.label(mask, np.ones((3, 3)))[0][y - y.min(), x - x.min()]
            for k in range(1, lab.max() + 1):
                i = part[lab == k]
                regions.append((np.average(z[e[i]] - z[b[i]], weights=a[e[i]] * a[b[i]]), e[i], b[i]))
        # over[p, i, j]: in pixel p rod slot i lies above slot j (transitive, i above i); regions fixed from the clearest to the least clear
        by_pix = np.argsort(pix, kind="stable")
        start = np.r_[True, np.diff(pix[by_pix]) != 0]
        slot = np.empty(len(pix), int)
        slot[by_pix] = np.arange(len(pix)) - np.flatnonzero(start)[np.cumsum(start) - 1]
        n = slot.max() + 1
        over = np.broadcast_to(np.eye(n, dtype=bool), (self.n_pix, n, n)).copy()
        self.n_regions, self.n_turned = len(regions), 0
        for dz, i, j in sorted(regions, key=lambda r: -abs(r[0])):
            up, low = (j, i) if dz > 0 else (i, j)
            p = pix[i]
            against, along = over[p, slot[low], slot[up]].sum(), over[p, slot[up], slot[low]].sum()
            if against > along:                                       # closes a cycle: this least clear region gives way as a whole
                up, low = low, up
                self.n_turned += 1
            free = ~over[p, slot[low], slot[up]]
            p, up, low = p[free], slot[up][free], slot[low][free]
            over[p] |= over[p, :, up][:, :, None] & over[p, low, :][:, None, :]
        above = over.sum(axis=1)[pix, slot]
        order = np.lexsort((above, pix))
        first = np.r_[True, np.diff(pix[order]) != 0]
        t = lambda v: torch.as_tensor(v, dtype=torch.int64, device=self.device)  # noqa: E731
        self.sorted, self.group_start = t(order), t(np.flatnonzero(first)[np.cumsum(first) - 1])

    def render_alpha(self, s_k, G, i_max, beta=None, shift_k=None, trans=None):
        if shift_k is not None or trans is not None:
            raise ValueError("the order is fixed for unmoved centre lines")
        _, c, a = self.terms(s_k, i_max)
        a, v, pix = a[self.sorted], (a * c)[self.sorted], self.pix[self.sorted]
        lt = torch.log(torch.clamp(1.0 - a, min=OF.LOG_FLOOR))
        run = torch.cumsum(lt, 0) - lt
        T = torch.exp(run - run[self.group_start])
        zero = torch.zeros(self.n_pix, dtype=OF.DT, device=self.device)
        return zero.index_add(0, pix, v * T) + self.background(G) * torch.exp(zero.index_add(0, pix, lt))


def render_ordered(sub, rods, z_rods, px, noise, i_max, dev, log=print):
    """Fit of brightness and background to the field image `sub` with the order of the depths z_rods (nm, per point of rods[i]["x_nm"]);
    returns the rendered image, s at the points of every rod, chi2 per pixel, the fit history and the scene."""
    lines = [np.column_stack([r["x_nm"], r["y_nm"]]) / px for r in rods]
    arcs = [np.r_[0, np.cumsum(np.hypot(*np.diff(v, axis=0).T))] * px for v in lines]
    knots = [max(2, int(round(a[-1] / C.OCC_KNOT_SPACING_NM)) + 1) for a in arcs]
    sc = DepthOrderScene(sub.shape, lines, px, C.OCC_GLOCKE_SIGMA_LAW, C.OCC_GLOCKE_ONSET, C.OCC_GLOCKE_RAMP_NM, C.OCC_SAMPLE_NM,
                         C.RECON_KNOTS_BY_LENGTH_NM, C.OCC_BG_SPACING_NM, dev, knots=knots)
    at = [np.linspace(0, sc.L[i], sc.nk[i]) for i in range(len(lines))]
    sc.set_order(np.concatenate([np.interp(t, a, z) for t, a, z in zip(at, arcs, z_rods)]))
    a_n, b_n = noise
    var = np.maximum(a_n + b_n * np.maximum(ndi.gaussian_filter(sub, 2.0), 0), max(0.1 * (a_n + b_n * float(np.median(sub))), 1.0))
    s_k, G, hist = OF.fit_alpha(sc, sub, var, i_max, OF.s_init(sc, ndi.gaussian_filter(sub, 1.0), i_max), OF.bg_init(sc, sub), (1.0,), MAX_ITER,
                                log=log, bg_mode=C.OCC_BG_MODE)
    t = lambda x: torch.as_tensor(x, dtype=OF.DT, device=sc.device)  # noqa: E731
    with torch.no_grad():
        sim = sc.render_alpha(t(s_k), t(G), i_max).cpu().numpy().reshape(sub.shape)
    res = (sub - sim) / np.sqrt(var)
    s = [np.interp(a, t_, s_k[sc.knot0[i]:sc.knot0[i] + sc.nk[i]]) for i, (a, t_) in enumerate(zip(arcs, at))]
    return {"sim": sim, "res": res, "s": s, "chi2_per_pix": float(np.mean(res ** 2)), "hist": hist, "regions": sc.n_regions, "turned": sc.n_turned}
