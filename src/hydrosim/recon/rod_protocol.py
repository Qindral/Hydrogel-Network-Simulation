"""
Runs of the rod-renderer simplification protocol (user plan of 2026-11-24, docs/task_rod_renderer_simplification.md) on the WHOLE
image with the AUTOMATICALLY detected fibrils, on the GPU (user, 2026-11-25: "es sollen immer die automatisch detektierten Fibrillen
benutzt werden, nicht mehr die vorsegmentierten ... das gesamte Bild ... auf dem GPU").

One run = one YAML file (written from config.py by scripts/reconstruction/rod_renderer_simplification.py) -> runs/<name>/ with
  config.yaml, params.csv (one row per rod), global.json (renderer parameters with sd and correlations), metrics.json (loss, steps,
  run time, memory), decisions.jsonl + decisions.md (every decision of the fit with reason and numbers), state.pkl (to start later
  runs), history.npz (z and brightness of every rod at every function evaluation), figures/.

Data (load_image_data): image ROD_IMAGE binned ROD_BIN x ROD_BIN (pixel lengths from nm, pipeline.set_pixel_size), detector noise of
the binned image (reference.noise_model), rods = the automatic centre lines of the series (RECON_BATCH_OUT/<image>/cache/centrelines.pkl,
unlinked, RECON_AUTO_LINK False) longer than RECON_FULL_MIN_LENGTH_NM -- the line set of renderer_calibration_image.py. rod_id = index
of the line in centrelines.pkl; rods added in phase C get NEW_ID0 + iteration.
Fit (ImageFit): the whole-image score of renderer_sparse.components (profile chi2, NCC, gradient similarity, worm-like-chain prior,
background-grid prior), rendering rod_models.render_image with the rod model of rod_models.py, parameters = renderer globals, depth
knots of every rod and the background grid. Depth frame: the fit works with the absolute z of the whole-image fit (z_placement.FullFit,
renderer_sparse.render: the blur law and its cap act on this z; the image fixes it only through A0 and the cap). A live gauge z = 0 at the
highest centre-line point, as on the crops, is not smooth with 773 rods (the minimum jumps between rods and the L-BFGS line search stops,
tested 2026-11-25). Reported depths (z_nm, z_min_nm, z_max_nm) are in the frame of the gauge: relative to the highest centre-line point of
the original rods; z_abs_* are the absolute values (z_abs < 0: above the cap of clamp).
XY centre lines are fixed, so dx = dy = 0 by construction. L-BFGS (strong Wolfe) exactly as the status-quo crop fit.

Recipe (the status-quo cylinder fit of sem_rod_calibration_iter1.shape_comparison): `alternations` x (renderer step, z step) and one
joint step, each an L-BFGS run of at most max_iter iterations. Status-quo start (status_quo_start): Gaussian-stroke calibration of the
whole image (2 rounds of z step and renderer step, law exp with lam = RECON_LAMBDA_NM, start sigma0 = RECON_RENDERER_SIGMA0_NM), then the
cylinder globals lam = RECON_LAMBDA_NM, r = RECON_START["r"], beta from the run (as optimize.calibrate + shape_comparison on the crops).

z uncertainty (laplace): Laplace approximation with Hessian-vector products (central differences of the gradient). Blocks: the free
renderer parameters (dense) and the knots of every rod (rods that share a pixel are put in different colour groups, so one product per
group and knot slot gives every rod's own block; couplings between neighbouring rods and to the background are neglected). The rod
that defines z = 0 is held (gauge; it removes the flat direction common shift <-> A0). Marginal over the renderer parameters by block
elimination (Schur complement); scaled with the reduced chi2 of the profile term.

Phase C (refit_loop): residual map -> candidates (multi-scale ridge filter on the noise-normalised residual, also broad weak ridges)
-> candidate inserted as a rod with z estimated from its residual brightness -> z of all rods and the background refitted (renderer
fixed) -> kept if dBIC >= add_rod_min_dbic and contrast >= add_rod_min_contrast, else its footprint is excluded from the search ->
repeated until no candidate is left, max_new_rods are accepted or max_candidates were tested; finally one joint step.
  dBIC = (chi2_pix before - chi2_pix after) / s2 - p ln n_pix, chi2_pix = sum over all pixels of (observed - rendered)^2 / detector
  variance, s2 = reduced chi2_pix before the loop (>= 1; texture and model error), p = knots of the rod.
  contrast = median over the axis pixels of the new rod of (rendered with - rendered without the rod) / detector sd.
New rods do not enter the gauge (z = 0 stays the highest point of the original rods).
"""
from __future__ import annotations

import csv
import json
import math
import os
import pickle
import shutil
import sys
import time
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import torch
import yaml
from scipy import ndimage as ndi
from scipy.spatial import cKDTree

from .. import config as C
from . import data
from . import rod_models as RM
from . import renderer_sparse as SP
from .renderer import Noise
import hydrosim.recon.backend_full as B

DT = B.DT
NEW_ID0 = 100000


# ── bookkeeping ──
def peak_memory_mb():
    """Peak working set of this process (MiB)."""
    if sys.platform == "win32":
        import ctypes
        import ctypes.wintypes as wt

        class PMC(ctypes.Structure):
            _fields_ = [("cb", wt.DWORD), ("PageFaultCount", wt.DWORD), ("PeakWorkingSetSize", ctypes.c_size_t),
                        ("WorkingSetSize", ctypes.c_size_t), ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
                        ("QuotaPagedPoolUsage", ctypes.c_size_t), ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
                        ("QuotaNonPagedPoolUsage", ctypes.c_size_t), ("PagefileUsage", ctypes.c_size_t),
                        ("PeakPagefileUsage", ctypes.c_size_t)]
        pmc = PMC()
        pmc.cb = ctypes.sizeof(PMC)
        k32, psapi = ctypes.windll.kernel32, ctypes.windll.psapi
        k32.GetCurrentProcess.restype = wt.HANDLE
        psapi.GetProcessMemoryInfo.argtypes = [wt.HANDLE, ctypes.POINTER(PMC), wt.DWORD]
        psapi.GetProcessMemoryInfo(k32.GetCurrentProcess(), ctypes.byref(pmc), pmc.cb)
        return pmc.PeakWorkingSetSize / 2 ** 20
    import resource
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024


def gpu_peak_memory_mb():
    return torch.cuda.max_memory_allocated() / 2 ** 20 if torch.cuda.is_available() else 0.0


def jsonable(x):
    if isinstance(x, dict):
        return {str(k): jsonable(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [jsonable(v) for v in x]
    if isinstance(x, np.ndarray):
        return jsonable(x.tolist())
    if isinstance(x, (np.floating, float)):
        return None if not np.isfinite(x) else float(x)
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (np.bool_,)):
        return bool(x)
    if torch.is_tensor(x):
        return jsonable(x.detach().cpu().numpy())
    return x


class DecisionLog:
    """decisions.jsonl (one entry per line) and decisions.md (by step, figures embedded, one section per rod)."""

    STEP_TITLES = {"A1": "A1 Baseline", "A2": "A2 Bestandsaufnahme", "A3": "A3 Tiefe freigeben", "A4": "A4 Korrekturen",
                   "B1": "B1 Profilkompression", "B2": "B2 vereinfachte Renderer", "B3": "B3 Vergleich", "B4": "B4 Entscheidung / Hybrid",
                   "C1": "C1 Schleife", "C2": "C2 Kontrolle", "C3": "C3 Gegenprobe", "fit": "Fit", "numerics": "Numerik"}

    def __init__(self, out_dir, echo=print):
        self.out = Path(out_dir)
        self.entries = []
        self.echo = echo
        (self.out / "decisions.jsonl").write_text("", encoding="utf-8")

    def add(self, step, event, reason, values=None, rod_id=None, iter=None, figure=None):
        e = {"step": step, "iter": iter, "rod_id": rod_id, "event": event, "reason": reason, "values": jsonable(values or {}),
             "figure": figure}
        self.entries.append(e)
        with open(self.out / "decisions.jsonl", "a", encoding="utf-8") as fh:
            fh.write(json.dumps(e, ensure_ascii=False) + "\n")
        if self.echo:
            self.echo(f"  [{step}] {event}" + (f" rod {rod_id}" if rod_id is not None else "") + f": {reason}")
        return e

    @staticmethod
    def _line(e):
        vals = ", ".join(f"{k} = {_fmt(v)}" for k, v in e["values"].items())
        head = f"**{e['event']}**" + (f" (Iteration {e['iter']})" if e["iter"] is not None else "") + \
               (f", Rod {e['rod_id']}" if e["rod_id"] is not None else "")
        s = f"- {head}: {e['reason']}" + (f" — {vals}" if vals else "")
        if e["figure"]:
            s += f"\n\n  ![{e['event']}]({e['figure']})\n"
        return s

    def write_md(self, title, max_rods=400):
        lines = [f"# {title}", "", "Entscheidungsprotokoll: jede Entscheidung des Fits mit Grund und Zahlen "
                                   "(maschinenlesbar in decisions.jsonl).", ""]
        steps = []
        for e in self.entries:
            if e["step"] not in steps:
                steps.append(e["step"])
        for s in steps:
            lines += [f"## {self.STEP_TITLES.get(s, s)}", ""]
            lines += [self._line(e) for e in self.entries if e["step"] == s]
            lines.append("")
        rods = sorted({e["rod_id"] for e in self.entries if e["rod_id"] is not None})
        if rods:
            lines += ["## Pro Rod", ""]
            if len(rods) > max_rods:
                lines += [f"({len(rods)} Rods; vollständig in decisions.jsonl, hier die ersten {max_rods})", ""]
            for r in rods[:max_rods]:
                lines += [f"### Rod {r}", ""]
                lines += [self._line(e) for e in self.entries if e["rod_id"] == r]
                lines.append("")
        (self.out / "decisions.md").write_text("\n".join(lines), encoding="utf-8")


def _fmt(v):
    if isinstance(v, float):
        return f"{v:.4g}"
    if isinstance(v, list) and len(v) > 8:
        return f"[{len(v)} Werte]"
    return str(v)


# ── data ──
@dataclass
class ImageData:
    image: np.ndarray          # binned image (counts)
    noise: Noise               # detector noise of the binned image
    lines: list                # automatic centre lines (binned px), only the kept ones
    line_ids: list             # their index in the automatic line set
    px: float                  # pixel size of the binned image (nm)
    bin: int
    name: str
    line_source: str


def bin_image(img, f):
    h, w = (img.shape[0] // f) * f, (img.shape[1] // f) * f
    return img[:h, :w].reshape(h // f, f, w // f, f).mean((1, 3))


def line_file(image_path):
    return C.RECON_BATCH_OUT / Path(image_path).stem / "cache" / "centrelines.pkl"


def load_image_data(image_path=None, bin_=None):
    """Binned image, its noise and the automatic centre lines (module docstring). Sets the pixel size of the binned image in config
    (pipeline.set_pixel_size) -- call once per process."""
    from ..reference import noise_model
    from . import pipeline as PP
    image_path = C.ROD_IMAGE if image_path is None else image_path
    f = int(C.ROD_BIN if bin_ is None else bin_)
    full, meta = PP.load_image(image_path)
    src = line_file(image_path)
    with open(src, "rb") as fh:
        raw = [np.asarray(v, float) for v in pickle.load(fh)]
    image = bin_image(full.astype(float), f)
    PP.set_pixel_size(meta["pixel_nm"] * f)
    a, b = noise_model(image)
    noise = Noise(a, b, floor=max(0.1 * (a + b * float(np.median(image))), 1.0))
    px = C.RECON_PIXEL_NM
    lines, ids = [], []
    for i, v in enumerate(raw):
        vb = (v + 0.5) / f - 0.5
        if np.sum(np.hypot(*np.diff(vb, axis=0).T)) * px >= C.RECON_FULL_MIN_LENGTH_NM:
            lines.append(vb)
            ids.append(i)
    return ImageData(image=image, noise=noise, lines=lines, line_ids=ids, px=px, bin=f, name=Path(image_path).stem,
                     line_source=str(src))


def make_rods(dat: ImageData, extra=()):
    """Rods of the automatic lines, then the rods of phase C (extra = [(rod_id, line_px), ...])."""
    rods = [data.build_rod(0, i, v, dat.image.shape, dat.px, window_nm=C.RECON_FULL_ENTRY_NM) for i, v in zip(dat.line_ids, dat.lines)]
    ids = list(dat.line_ids)
    for rid, xy in extra:
        rods.append(data.build_rod(0, int(rid), np.asarray(xy, float), dat.image.shape, dat.px, window_nm=C.RECON_FULL_ENTRY_NM))
        ids.append(int(rid))
    return rods, ids


# ── the fit ──
def _np(a):
    return a.detach().cpu().numpy().astype(float) if torch.is_tensor(a) else np.asarray(a, float)


class ImageFit:
    """Whole-image fit with a rod model of rod_models.py; records z and brightness of every rod at every function evaluation."""

    def __init__(self, m: RM.RodModel, dat: ImageData, rods, ids, n_original, gu, knots, bg, cyl_rods=None):
        self.m, self.dat = m, dat
        self.rods, self.ids, self.n_original = list(rods), [int(i) for i in ids], int(n_original)
        self.si = SP.SparseImage(dat.image, self.rods, dat.noise)
        dev = B.DEVICE
        self.gu = torch.as_tensor(_np(gu), dtype=DT, device=dev).clone()
        kn = _np(knots)
        full = np.zeros((self.si.R, self.si.K))
        r, c = min(kn.shape[0], self.si.R), min(kn.shape[1], self.si.K)
        full[:r, :c] = kn[:r, :c]
        mask = self.si.mask.cpu().numpy()
        self.knots = torch.as_tensor(np.where(mask, full, 0.0), dtype=DT, device=dev)
        self.bg = torch.as_tensor(_np(bg), dtype=DT, device=dev).clone()
        self.cyl_rods = sorted(int(k) for k in (cyl_rods or []))
        self.cyl_entries = None
        if m.model == "hybrid" and self.cyl_rods:
            self.cyl_entries = np.nonzero(np.isin(self.si.e_rod.cpu().numpy(), self.cyl_rods))[0]
        self.gauge_line = self.si.line_rod < self.n_original
        self.obs_smooth = SP.smooth(self.si.obs.reshape(self.si.h, self.si.w))
        self.var = self.si.var.cpu().numpy().reshape(self.si.h, self.si.w)
        self._count = torch.bincount(self.si.line_rod, minlength=self.si.R).to(DT)
        self.records, self.n_eval = [], 0

    # parameters
    def n_global(self):
        return len(self.m.names)

    def rod_ids(self):
        return list(self.ids)

    def g(self, gu=None):
        return RM.natural(self.m, self.gu if gu is None else gu)

    def _free(self, free):
        return torch.as_tensor(np.asarray(free, bool), dtype=torch.bool, device=B.DEVICE)

    def pack(self, free, fit_scene):
        parts = [self.gu[free]]
        if fit_scene:
            parts += [self.knots[self.si.mask], self.bg.reshape(-1) / 1000.0]
        return torch.cat(parts).detach().clone()

    def unpack(self, x, free, fit_scene):
        nf = int(free.sum())
        gu = self.gu.detach().masked_scatter(free, x[:nf]) if nf else self.gu
        if not fit_scene:
            return gu, self.knots, self.bg
        n = int(self.si.mask.sum())
        knots = self.knots.detach().masked_scatter(self.si.mask, x[nf:nf + n])
        bg = x[nf + n:].reshape(self.si.bg_shape) * 1000.0
        return gu, knots, bg

    # model
    def z_ref(self, knots):
        return self.si.z_line(knots)[self.gauge_line].min()

    def render(self, gu, knots, bg):
        z = (self.si.e_basis * knots[self.si.e_rod]).sum(-1)          # absolute frame (module docstring)
        return RM.render_image(self.si, self.m, RM.natural(self.m, gu), z, bg, cyl_entries=self.cyl_entries)

    def objective(self, gu, knots, bg, detail=False):
        sim = self.render(gu, knots, bg)
        c = SP.components(self.si, sim, knots, bg, self.obs_smooth)
        return (c["F"], c, sim) if detail else c["F"]

    def evaluate(self):
        with torch.no_grad():
            F_, c, sim = self.objective(self.gu, self.knots, self.bg, detail=True)
        return float(F_), {k: (float(v) if torch.is_tensor(v) and v.numel() == 1 else v) for k, v in c.items()}

    def simulate(self, gu=None, knots=None, bg=None):
        with torch.no_grad():
            return self.render(self.gu if gu is None else gu, self.knots if knots is None else knots,
                               self.bg if bg is None else bg).cpu().numpy()

    def rod_z(self, knots=None, absolute=False):
        """Mean, min and max z of every rod over its centre line (frame of the gauge, or absolute)."""
        knots = self.knots if knots is None else knots
        with torch.no_grad():
            zl = self.si.z_line(knots) - (0.0 if absolute else self.z_ref(knots))
            lr = self.si.line_rod
            R = self.si.R
            mean = torch.zeros(R, dtype=DT, device=zl.device).index_add_(0, lr, zl) / self._count
            lo = torch.full((R,), float("inf"), dtype=DT, device=zl.device).scatter_reduce(0, lr, zl, "amin")
            hi = torch.full((R,), -float("inf"), dtype=DT, device=zl.device).scatter_reduce(0, lr, zl, "amax")
        return mean.cpu().numpy(), lo.cpu().numpy(), hi.cpu().numpy()

    def peak(self, z, g=None):
        """Emission on the axis (d = 0) of each rod at the absolute depth z (no occlusion, no end taper); hybrid: the model of each rod."""
        g = self.g() if g is None else g
        with torch.no_grad():
            zt = torch.as_tensor(np.atleast_1d(z), dtype=DT, device=B.DEVICE)
            d0 = torch.zeros_like(zt)
            if self.m.model == "hybrid":
                E, alpha, sig = RM.rod_terms_v(RM.RodModel(**{**self.m.as_dict(), "model": "gauss_moment"}), g, zt, d0)
                if self.cyl_rods and len(zt) == self.si.R:
                    idx = torch.as_tensor(self.cyl_rods, dtype=torch.long, device=B.DEVICE)
                    Ec, _, _ = RM.rod_terms_v(RM.RodModel(**{**self.m.as_dict(), "model": "cylinder"}), g, zt[idx], d0[idx])
                    E = E.index_put((idx,), Ec)
            else:
                E, alpha, sig = RM.rod_terms_v(self.m, g, zt, d0)
        return E.cpu().numpy(), alpha.cpu().numpy(), sig.cpu().numpy()

    def _record(self, step, f, x, free, fit_scene):
        self.n_eval += 1
        with torch.no_grad():
            gu, knots, _ = self.unpack(x, free, fit_scene)
            z_abs, _, _ = self.rod_z(knots, absolute=True)
            z = z_abs - float(self.z_ref(knots))
            g = RM.natural(self.m, gu)
            E, _, _ = self.peak(z_abs, g)
        self.records.append({"eval": self.n_eval, "step": step, "F": f, "ids": list(self.ids), "z": z, "E": E,
                             "g": {k: float(v) for k, v in g.items()}})

    def run_step(self, step, free_global, fit_scene, max_iter):
        free = self._free(free_global)
        t0 = time.time()
        F0 = self.evaluate()[0]
        x0 = self.pack(free, fit_scene)
        info = {"step": step, "F_start": F0, "n_params": int(x0.numel())}
        if x0.numel() == 0:
            info.update(F_end=F0, n_iter=0, n_evals=0, limit_hit=False, max_dx=0.0, n_nonfinite=0, time_s=0.0)
            return info
        x = x0.clone().requires_grad_(True)
        opt = torch.optim.LBFGS([x], lr=1.0, max_iter=max_iter, history_size=50, line_search_fn="strong_wolfe",
                                tolerance_grad=1e-9, tolerance_change=1e-12)
        best = {"f": np.inf, "x": x0.clone()}
        bad = [0]

        def closure():
            opt.zero_grad()
            f = self.objective(*self.unpack(x, free, fit_scene))
            if not torch.isfinite(f):
                bad[0] += 1
                return torch.tensor(1e30, dtype=DT, device=B.DEVICE) + 0 * x.sum()
            f.backward()
            if not torch.isfinite(x.grad).all():
                bad[0] += 1
                x.grad = torch.nan_to_num(x.grad, nan=0.0, posinf=0.0, neginf=0.0)
            if f.item() < best["f"]:
                best["f"], best["x"] = f.item(), x.detach().clone()
            self._record(step, f.item(), x.detach(), free, fit_scene)
            return f

        opt.step(closure)
        st = opt.state[opt._params[0]]
        n_iter = int(st.get("n_iter", 0))
        dx = st.get("d")
        t = st.get("t", 0.0)
        max_dx = float((dx * t).abs().max()) if dx is not None else 0.0
        gu, knots, bg = self.unpack(best["x"], free, fit_scene)
        self.gu, self.knots, self.bg = gu.detach().clone(), knots.detach().clone(), bg.detach().clone()
        F1 = self.evaluate()[0]
        info.update(F_end=F1, n_iter=n_iter, n_evals=int(st.get("func_evals", 0)), limit_hit=n_iter >= max_iter,
                    max_dx=max_dx, n_nonfinite=bad[0], time_s=time.time() - t0)
        return info

    def with_rod(self, rod, rid, z_est):
        """A new fit with one more rod (not in the gauge) at the absolute depth z_est."""
        kn = self.knots.cpu().numpy()
        K = max(kn.shape[1], rod.n_knots)
        new = np.zeros((kn.shape[0] + 1, K))
        new[:-1, :kn.shape[1]] = kn
        new[-1, :rod.n_knots] = z_est
        f = ImageFit(self.m, self.dat, self.rods + [rod], self.ids + [int(rid)], self.n_original, self.gu, new, self.bg, self.cyl_rods)
        f.records, f.n_eval = self.records, self.n_eval
        return f

    def extra(self):
        return [(rid, r.vertices_px.tolist()) for rid, r in zip(self.ids[self.n_original:], self.rods[self.n_original:])]


def fit_recipe(fit: ImageFit, opt, log: DecisionLog, step="fit", prefix=""):
    free = fit.m.free_mask()
    none = np.zeros(len(free), bool)
    infos = []
    plan = []
    for i in range(opt["alternations"]):
        plan += [(f"{prefix}renderer {i + 1}", free, False), (f"{prefix}z {i + 1}", none, True)]
    plan.append((f"{prefix}joint", free, True))
    for name, fg, fs in plan:
        info = fit.run_step(name, fg, fs, opt["max_iter"])
        infos.append(info)
        vals = {k: info[k] for k in ("F_start", "F_end", "n_iter", "n_evals", "max_dx", "time_s")}
        log.add(step, "Konvergenz", f"Schritt '{name}' beendet", vals)
        if info["limit_hit"]:
            log.add("numerics", "Iterationsgrenze", f"Schritt '{name}' wegen der Iterationsgrenze abgebrochen",
                    {"max_iter": opt["max_iter"], "F": info["F_end"], "max_dx": info["max_dx"]})
        if info["n_nonfinite"]:
            log.add("numerics", "NaN/Inf", f"Schritt '{name}': {info['n_nonfinite']} Auswertungen nicht endlich", {})
    return infos


def status_quo_start(dat: ImageData, m: RM.RodModel, beta, opt, log: DecisionLog):
    """Start of the status-quo cylinder fit (module docstring): Gaussian-stroke calibration of the whole image, then the cylinder
    globals."""
    from . import initial_guess_full as IGF
    lines = []
    mg = RM.RodModel("gauss_empirical", depth="clamp", positive="exp", n_nodes=m.n_nodes, lam_free=False)
    rods, ids = make_rods(dat)
    g0 = {"A0": float(np.percentile(dat.image, 99)), "lam": float(C.RECON_LAMBDA_NM), "sigma0": C.RECON_RENDERER_SIGMA0_NM,
          "k": C.RECON_START["k"]}
    probe = SP.SparseImage(dat.image, rods, dat.noise)
    knots, bg = IGF.start_values(probe, "exp", g0)
    fg = ImageFit(mg, dat, rods, ids, len(rods), RM.unconstrained(mg, g0, device=B.DEVICE), knots, bg)
    free = mg.free_mask()
    none = np.zeros(len(free), bool)
    for rnd in range(2):
        for name, fr, fs in ((f"gauss start z {rnd + 1}", none, True), (f"gauss start renderer {rnd + 1}", free, False)):
            info = fg.run_step(name, fr, fs, opt["max_iter"])
            lines.append(f"{name}: F {info['F_start']:.1f} -> {info['F_end']:.1f}, {info['n_iter']} Iterationen, {info['time_s']:.0f} s")
    g = {k: float(v) for k, v in fg.g().items()}
    log.add("A1", "Startwerte", "Gauss-Strich-Kalibrierung des ganzen Bildes (2 Runden z-Schritt + Renderer-Schritt, Gesetz exp, "
            "lam fest) als Start des Zylinder-Fits (wie optimize.calibrate + shape_comparison auf den Ausschnitten)",
            {**g, "F_gauss": fg.evaluate()[0], "A0_Start": g0["A0"], "sigma0_Start": g0["sigma0"]})
    g.update({"lam": float(C.RECON_LAMBDA_NM), "r": C.RECON_START["r"], "beta": beta})
    gu = RM.unconstrained(m, {n: g[n] for n in m.names}, device=B.DEVICE)
    return ImageFit(m, dat, rods, ids, len(rods), gu, fg.knots, fg.bg), lines


def save_state(fit: ImageFit, path):
    st = {"model": fit.m.as_dict(), "names": list(fit.m.names), "gu": fit.gu.cpu().numpy(), "knots": fit.knots.cpu().numpy(),
          "bg": fit.bg.cpu().numpy(), "ids": list(fit.ids), "n_original": fit.n_original, "extra": fit.extra(),
          "cyl_rods": list(fit.cyl_rods), "image": fit.dat.name, "bin": fit.dat.bin, "line_source": fit.dat.line_source}
    with open(path, "wb") as fh:
        pickle.dump(st, fh)


def load_state(path):
    with open(path, "rb") as fh:
        return pickle.load(fh)


def map_globals(st, m: RM.RodModel, z_att=None):
    """Globals of a saved state for the model m (same names copied; gauss_empirical: P0 = peak emission at z = 0 of the source,
    s0 = moment width sqrt(sigma0^2 + m2), z_att = the source lam; k_neg = k)."""
    src_m = RM.RodModel(**st["model"])
    g_src = RM.natural(src_m, torch.as_tensor(st["gu"], dtype=DT))
    g = {k: float(v) for k, v in g_src.items()}
    if m.model == "gauss_empirical" and src_m.model != "gauss_empirical":
        Fa, m2, _, _ = RM.surface_moments(src_m, g_src)
        z0 = torch.zeros((1, 1), dtype=DT)
        E0, _, _ = RM.rod_terms_v(src_m if src_m.model != "hybrid" else RM.RodModel(**{**src_m.as_dict(), "model": "cylinder"}),
                                  g_src, z0, z0)
        g = {"A0": float(E0), "lam": g["lam"] if z_att is None else z_att, "sigma0": float(torch.sqrt(g_src["sigma0"] ** 2 + m2)),
             "k": max(g["k"], 1e-9)}
    if "k_neg" in m.names and "k_neg" not in g:
        g["k_neg"] = g["k"]
    if m.model != "gauss_empirical" and "r" not in g:
        raise ValueError("a cylinder-type model cannot start from a gauss_empirical state")
    return {n: g[n] for n in m.names}


def fit_from_state(st, m: RM.RodModel, dat: ImageData, cyl_rods=None, z_att=None):
    rods, ids = make_rods(dat, st["extra"])
    if ids != list(st["ids"]):
        raise ValueError("the rods of the state differ from the automatic line set (line file changed?)")
    gu = RM.unconstrained(m, map_globals(st, m, z_att), device=B.DEVICE)
    return ImageFit(m, dat, rods, ids, st["n_original"], gu, st["knots"], st["bg"], cyl_rods)


# ── uncertainty and tables ──
def laplace(fit: ImageFit, eps=1e-4):
    """Block Laplace approximation (module docstring). Returns z sd per rod (marginal over the renderer parameters, relative to the
    gauge rod), z sd conditional on the renderer parameters, sd and correlations of the renderer parameters (marginal over the rod
    depths), s2, number of negative eigenvalues."""
    from .z_placement import colour_groups
    si = fit.si
    freem = fit.m.free_mask()
    free = fit._free(freem)
    nf = int(free.sum())
    x0 = fit.pack(free, True)
    n = x0.numel()
    with torch.no_grad():
        zl = si.z_line(fit.knots)
        ref_rod = int(si.line_rod[torch.nonzero(fit.gauge_line).flatten()[int(torch.argmin(zl[fit.gauge_line]))]])

    def grad(x):
        x = x.detach().clone().requires_grad_(True)
        f = fit.objective(*fit.unpack(x, free, True))
        (gr,) = torch.autograd.grad(f, x)
        return gr.detach()

    def hvp(v):
        return ((grad(x0 + eps * v) - grad(x0 - eps * v)) / (2 * eps)).cpu().numpy()

    mask = si.mask.cpu().numpy()
    flat = -np.ones(mask.shape, int)
    flat[mask] = nf + np.arange(int(mask.sum()))
    # renderer block and its coupling to all knots
    Hg = np.zeros((n, nf))
    for i in range(nf):
        v = torch.zeros(n, dtype=DT, device=B.DEVICE)
        v[i] = 1.0
        Hg[:, i] = hvp(v)
    Hgg = 0.5 * (Hg[:nf] + Hg[:nf].T)
    # per-rod blocks
    groups = colour_groups(fit.rods, si.image.shape, reach_nm=C.RECON_FULL_ENTRY_NM)
    D = np.zeros((si.R, si.K, si.K))
    for grp in groups:
        for j in range(si.K):
            idx = [flat[k, j] for k in grp if mask[k, j] and k != ref_rod]
            if not idx:
                continue
            v = torch.zeros(n, dtype=DT, device=B.DEVICE)
            v[idx] = 1.0
            hv = hvp(v)
            for k in grp:
                if mask[k, j] and k != ref_rod:
                    for i in range(si.K):
                        if mask[k, i]:
                            D[k, i, j] = hv[flat[k, i]]
    _, comps = fit.evaluate()
    s2 = max(comps["chi2"] / max(comps["n_bins"] - n, 1), 1.0)
    n_neg = 0
    Dinv, Hkg = {}, {}
    S = Hgg.copy()
    for k in range(si.R):
        if k == ref_rod:
            continue
        mk = mask[k]
        Dk = 0.5 * (D[k][np.ix_(mk, mk)] + D[k][np.ix_(mk, mk)].T)
        w, V = np.linalg.eigh(Dk)
        tol = max(abs(w).max() * 1e-12, 1e-12)
        n_neg += int((w < -tol).sum())
        Dinv[k] = (V * np.where(w > tol, 1.0 / np.where(w > tol, w, 1.0), 0.0)) @ V.T
        Hkg[k] = Hg[flat[k][mk]]
        S -= Hkg[k].T @ Dinv[k] @ Hkg[k]
    S = 0.5 * (S + S.T)
    if nf:
        w, V = np.linalg.eigh(S)
        tol = max(abs(w).max() * 1e-12, 1e-12)
        n_neg += int((w < -tol).sum())
        Sinv = (V * np.where(w > tol, 1.0 / np.where(w > tol, w, 1.0), 0.0)) @ V.T
    else:
        Sinv = np.zeros((0, 0))
    z_sd, z_sd_cond = np.zeros(si.R), np.zeros(si.R)
    for k in range(si.R):
        if k == ref_rod:
            continue
        mk = mask[k]
        b = fit.rods[k].basis_line[:, :int(mk.sum())].mean(0)
        cond = Dinv[k]
        T = Dinv[k] @ Hkg[k]
        cov = cond + T @ Sinv @ T.T
        z_sd[k] = math.sqrt(max(s2 * b @ cov @ b, 0.0))
        z_sd_cond[k] = math.sqrt(max(s2 * b @ cond @ b, 0.0))
    names = [nm for nm, f in zip(fit.m.names, freem) if f]
    jac = RM.jacobian(fit.m, fit.gu).cpu().numpy()[freem]
    cov_nat = s2 * Sinv * np.outer(jac, jac)
    sd = np.sqrt(np.clip(np.diag(cov_nat), 0, None))
    corr = cov_nat / np.outer(np.where(sd > 0, sd, 1), np.where(sd > 0, sd, 1))
    return {"z_sd": z_sd, "z_sd_cond": z_sd_cond, "global_sd": dict(zip(names, sd)), "corr_names": names, "corr": corr, "s2": s2,
            "n_neg_eig": n_neg, "n_params": int(n), "ref_rod": fit.ids[ref_rod], "n_groups": len(groups), "n_hvp": nf + len(groups) * si.K}


def pixel_chi2(fit: ImageFit, sim=None):
    sim = fit.simulate() if sim is None else sim
    r2 = (fit.dat.image - sim) ** 2 / fit.var
    return float(r2.sum()), int(r2.size)


def rod_geometry(fit: ImageFit, k):
    r = fit.rods[k]
    p = r.line_px.mean(0) * fit.dat.px
    q = r.line_px - r.line_px.mean(0)
    _, _, vt = np.linalg.svd(q, full_matrices=False)
    ang = math.degrees(math.atan2(vt[0, 1], vt[0, 0])) % 180.0
    return p, ang, r.length_nm


def rod_table(fit: ImageFit, lap, z_init=None):
    z, lo, hi = fit.rod_z()
    za, za_lo, _ = fit.rod_z(absolute=True)
    g = fit.g()
    E, _, sig = fit.peak(za, g)
    r = float(g["r"]) if "r" in g else np.nan
    beta = float(g["beta"]) if "beta" in g else np.nan
    cyl = set(fit.cyl_rods)
    rows = []
    for k, rod in enumerate(fit.rods):
        p, ang, L = rod_geometry(fit, k)
        model_used = fit.m.model if fit.m.model != "hybrid" else ("cylinder" if k in cyl else "gauss_moment")
        rid = fit.ids[k]
        rows.append({"rod_id": rid, "new_in_phase_C": k >= fit.n_original, "x_nm": p[0], "y_nm": p[1], "z_nm": z[k], "z_min_nm": lo[k],
                     "z_max_nm": hi[k], "z_abs_nm": za[k], "z_abs_min_nm": za_lo[k],
                     "z_sd_nm": lap["z_sd"][k] if lap is not None else np.nan,
                     "z_sd_cond_nm": lap["z_sd_cond"][k] if lap is not None else np.nan, "orientation_deg": ang,
                     "length_nm": L, "n_knots": rod.n_knots, "brightness": E[k], "r_nm": r, "beta": beta,
                     "sigma_z_nm": sig[k], "rho": r / sig[k] if np.isfinite(r) else np.nan, "model_used": model_used,
                     "z_start_nm": (z_init or {}).get(rid, np.nan)})
    return rows


def write_csv(rows, path):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        for r in rows:
            w.writerow({k: (f"{v:.6g}" if isinstance(v, (float, np.floating)) else v) for k, v in r.items()})


def read_csv(path):
    out = []
    with open(path, encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            d = {}
            for k, v in r.items():
                if v in ("True", "False"):
                    d[k] = v == "True"
                else:
                    try:
                        d[k] = float(v) if k not in ("rod_name", "model_used") else v
                    except ValueError:
                        d[k] = v
            d["rod_id"] = int(d["rod_id"])
            out.append(d)
    return out


def render_timing(fit: ImageFit, n=5):
    """Time per objective evaluation (forward) and per evaluation with gradient of all parameters (s)."""
    sync = torch.cuda.synchronize if torch.cuda.is_available() and B.DEVICE == "cuda" else (lambda: None)
    with torch.no_grad():
        fit.objective(fit.gu, fit.knots, fit.bg)
        sync()
        t0 = time.perf_counter()
        for _ in range(n):
            fit.objective(fit.gu, fit.knots, fit.bg)
        sync()
        fwd = (time.perf_counter() - t0) / n
    free = fit._free(fit.m.free_mask())
    x = fit.pack(free, True).requires_grad_(True)
    sync()
    t0 = time.perf_counter()
    for _ in range(n):
        f = fit.objective(*fit.unpack(x, free, True))
        f.backward()
    sync()
    fb = (time.perf_counter() - t0) / n
    return fwd, fb


def save_history(fit: ImageFit, path):
    ids = sorted({i for r in fit.records for i in r["ids"]})
    col = {i: j for j, i in enumerate(ids)}
    Z = np.full((len(fit.records), len(ids)), np.nan, dtype=np.float32)
    E = np.full_like(Z, np.nan)
    for t, r in enumerate(fit.records):
        j = [col[i] for i in r["ids"]]
        Z[t, j] = r["z"]
        E[t, j] = r["E"]
    np.savez_compressed(path, ids=np.array(ids), z=Z, E=E, F=np.array([r["F"] for r in fit.records]),
                        step=np.array([r["step"] for r in fit.records]))


# ── inventory (A2 and the per-run checks of section 4) ──
def inventory(fit: ImageFit, rows, lap, log: DecisionLog, step, z_init=None):
    g = {k: float(v) for k, v in fit.g().items()}
    free = fit.m.free_mask()
    for n, f in zip(fit.m.names, free):
        if not f:
            log.add(step, "Parameter fest", f"{n} ist in diesem Lauf fest (Konfiguration)", {n: g[n]})
    if g.get("k", 1.0) < 1e-4:
        log.add(step, "Parameter an Grenze", "Breitenzunahme k liegt an der Grenze 0: sigma hängt nicht von z ab, die Tiefe wirkt "
                "nur über die Helligkeit; jede Behandlung von z < 0 (clamp/abs) und sigma pro Stützstelle ändert dann nichts",
                {"k": g["k"], "Grenze": 0.0})
    if "beta" in g and free[fit.m.names.index("beta")] and g["beta"] < C.RECON_BETA_MIN + 0.05:
        log.add(step, "Parameter an Grenze", "beta an der unteren Grenze", {"beta": g["beta"], "Grenze": C.RECON_BETA_MIN})
    at_zero = [r for r in rows if r["z_min_nm"] <= 1e-9 and not r["new_in_phase_C"]]
    for r in at_zero:
        log.add(step, "z = 0", "Rod definiert die Referenz z = 0 (höchster Punkt der Mittellinien; Eichung)",
                {"z_min_nm": r["z_min_nm"], "z_nm": r["z_nm"]}, rod_id=r["rod_id"])
    below = [r for r in rows if r["z_min_nm"] < -1e-9]
    log.add(step, "Tiefe", f"{len(below)} Rods mit Teilen oberhalb der Referenz z = 0 (nur neue Rods aus Phase C möglich: z = 0 ist der "
            f"höchste Punkt der ursprünglichen Rods)", {"n_below_zero": len(below)})
    cap = [r for r in rows if r["z_abs_min_nm"] < 0]
    log.add(step, "Cap", f"{len(cap)} Rods mit Teilen bei absolutem z < 0 (die Unschärfe ist dort bei clamp auf sigma0 gekappt, bei abs "
            f"wächst sie wieder)", {"n": len(cap), "rods": [r["rod_id"] for r in cap][:50],
                                    "z_abs_min_nm": float(min(r["z_abs_min_nm"] for r in rows))})
    zall = np.array([r["z_nm"] for r in rows])
    log.add(step, "z-Verteilung", "mittleres z der Rods (Rahmen der Eichung)",
            {"q10_nm": float(np.percentile(zall, 10)), "median_nm": float(np.median(zall)), "q90_nm": float(np.percentile(zall, 90)),
             "max_nm": float(zall.max()), "n": len(zall)})
    if z_init is not None:
        same = [r for r in rows if np.isfinite(r["z_start_nm"]) and abs(r["z_nm"] - r["z_start_nm"]) < 1e-6]
        log.add(step, "Parameter am Startwert", f"{len(same)} Rods mit mittlerem z unverändert gegenüber dem Start",
                {"n": len(same), "rods": [r["rod_id"] for r in same][:50]})
    if lap is not None:
        if lap["n_neg_eig"]:
            log.add("numerics", "Hesse-Matrix", f"{lap['n_neg_eig']} negative Eigenwerte in den Blöcken (kein striktes Minimum in "
                    "diesen Richtungen)", {})
        names = lap["corr_names"]
        for i in range(len(names)):
            for j in range(i + 1, len(names)):
                v = lap["corr"][i, j]
                if abs(v) > 0.9:
                    log.add(step, "Korrelation", f"{names[i]} und {names[j]} stark korreliert", {"corr": float(v)})
        zs = np.array([r["z_sd_nm"] for r in rows if r["rod_id"] != lap["ref_rod"]])
        log.add(step, "z-Unsicherheit", "z-Unsicherheit pro Rod aus der Hesse-Matrix (Laplace in Blöcken, marginal über die "
                "Renderer-Parameter, relativ zum Referenz-Rod, mit reduziertem chi2 skaliert)",
                {"median_nm": float(np.median(zs)), "q10_nm": float(np.percentile(zs, 10)), "q90_nm": float(np.percentile(zs, 90)),
                 "max_nm": float(zs.max()), "s2": lap["s2"], "Referenz_Rod": lap["ref_rod"], "Farbgruppen": lap["n_groups"]})
    if "r" in g:
        rho = np.array([r["rho"] for r in rows])
        log.add(step, "rho", "rho = r / sigma(z) pro Rod (unter 0,7 ist die Vereinfachung praktisch sicher)",
                {"min": float(rho.min()), "max": float(rho.max()), "n_above_0.7": int((rho > 0.7).sum()), "n": len(rho)})


def numerics_check(fit: ImageFit, log: DecisionLog):
    g = {k: float(v) for k, v in fit.g().items()}
    if "r" not in g:
        return
    dphi = RM.node_spacing(fit.m.n_nodes)
    vals = {"r_dphi_nm": g["r"] * dphi, "sigma0_nm": g["sigma0"], "n_nodes": fit.m.n_nodes}
    if g["r"] * dphi > g["sigma0"]:
        log.add("numerics", "Stützstellen zu grob", "r * dphi > sigma: die Quadratur löst das Profil nicht auf", vals)
    else:
        log.add("numerics", "Stützstellen", "r * dphi < sigma: Quadratur ausreichend", vals)


# ── phase C: candidates ──
_NOISE_SD = {}


def _ridge(img, s):
    hxx = ndi.gaussian_filter(img, s, order=(0, 2))
    hyy = ndi.gaussian_filter(img, s, order=(2, 0))
    hxy = ndi.gaussian_filter(img, s, order=(1, 1))
    root = np.sqrt((hxx - hyy) ** 2 + 4 * hxy ** 2)
    l1 = 0.5 * (hxx + hyy - root)                       # most negative curvature (across a bright ridge)
    l2 = 0.5 * (hxx + hyy + root)
    # direction along the ridge = eigenvector of l2
    tx, ty = hxy, l2 - hxx
    nrm = np.hypot(tx, ty)
    alt = nrm < 1e-12
    tx = np.where(alt, l2 - hyy, tx)
    ty = np.where(alt, hxy, ty)
    nrm = np.hypot(tx, ty) + 1e-30
    return -s * s * l1, tx / nrm, ty / nrm


def _noise_stats(s):
    """Mean and sd of the ridge response to unit white noise at scale s (empirical, fixed seed)."""
    if s not in _NOISE_SD:
        w = np.random.default_rng(12345).standard_normal((384, 384))
        resp, _, _ = _ridge(w, s)
        core = resp[48:-48, 48:-48]
        _NOISE_SD[s] = (float(core.mean()), float(core.std()))
    return _NOISE_SD[s]


def ridge_snr(res, scales_px):
    best = np.full(res.shape, -np.inf)
    tx = np.zeros(res.shape)
    ty = np.zeros(res.shape)
    sc = np.zeros(res.shape)
    for s in scales_px:
        resp, ux, uy = _ridge(res, s)
        mu, sd = _noise_stats(s)
        snr = (resp - mu) / sd
        b = snr > best
        best[b], tx[b], ty[b], sc[b] = snr[b], ux[b], uy[b], s
    return best, tx, ty, sc


def _bilinear(a, x, y):
    h, w = a.shape
    x = min(max(x, 0.0), w - 1.001)
    y = min(max(y, 0.0), h - 1.001)
    i, j = int(x), int(y)
    fx, fy = x - i, y - j
    return (a[j, i] * (1 - fx) * (1 - fy) + a[j, i + 1] * fx * (1 - fy) + a[j + 1, i] * (1 - fx) * fy + a[j + 1, i + 1] * fx * fy)


def trace(snr, tx, ty, allowed, p0, stop, max_turn_deg=30.0, max_steps=2000):
    """Follow a ridge from p0 in both directions, 1 px steps, re-centred across the ridge (+-2 px)."""
    h, w = snr.shape
    out = []
    for sgn in (1.0, -1.0):
        p = np.array(p0, float)
        t = sgn * np.array([tx[int(p[1]), int(p[0])], ty[int(p[1]), int(p[0])]])
        pts = []
        for _ in range(max_steps):
            q = p + t
            nvec = np.array([-t[1], t[0]])
            offs = np.linspace(-2, 2, 9)
            vals = [_bilinear(snr, *(q + o * nvec)) for o in offs]
            q = q + offs[int(np.argmax(vals))] * nvec
            if not (1 <= q[0] < w - 2 and 1 <= q[1] < h - 2):
                break
            ii, jj = int(round(q[0])), int(round(q[1]))
            if not allowed[jj, ii] or _bilinear(snr, *q) < stop:
                break
            tn = np.array([tx[jj, ii], ty[jj, ii]])
            if tn @ t < 0:
                tn = -tn
            if math.degrees(math.acos(min(max(float(tn @ t), -1.0), 1.0))) > max_turn_deg:
                break
            pts.append(q.copy())
            p, t = q, tn
        out.append(pts)
    line = out[1][::-1] + [np.array(p0, float)] + out[0]
    return np.array(line)


def find_candidates(res, allowed, scales_px, snr_min, stop_frac, min_len_px, n_max):
    """Ridge candidates of a noise-normalised residual map (bright structures not explained by the model), strongest first."""
    snr, tx, ty, sc = ridge_snr(np.where(allowed, res, 0.0), scales_px)
    snr = np.where(allowed, snr, -np.inf)
    work = snr.copy()
    cands = []
    yy, xx = np.mgrid[0:res.shape[0], 0:res.shape[1]]
    for _ in range(4 * n_max):
        j, i = np.unravel_index(np.argmax(work), work.shape)
        peak = work[j, i]
        if not np.isfinite(peak) or peak < snr_min:
            break
        line = trace(snr, tx, ty, allowed, (float(i), float(j)), max(stop_frac * peak, 0.5 * snr_min))
        L = float(np.sum(np.hypot(*np.diff(line, axis=0).T))) if len(line) > 1 else 0.0
        rad = max(2.0 * sc[j, i], 3.0)
        foot = np.zeros(res.shape, bool)
        y0, y1 = int(max(line[:, 1].min() - rad - 1, 0)), int(min(line[:, 1].max() + rad + 2, res.shape[0]))
        x0, x1 = int(max(line[:, 0].min() - rad - 1, 0)), int(min(line[:, 0].max() + rad + 2, res.shape[1]))
        sub = foot[y0:y1, x0:x1]
        for q in line[::2] if len(line) > 2 else line:
            sub |= (xx[y0:y1, x0:x1] - q[0]) ** 2 + (yy[y0:y1, x0:x1] - q[1]) ** 2 <= rad * rad
        work[foot] = -np.inf
        if L >= min_len_px:
            cands.append({"line_px": line, "snr": float(peak), "scale_px": float(sc[j, i]), "length_px": L, "footprint": foot})
            if len(cands) >= n_max:
                break
    return cands


def _neighbour(fit: ImageFit, k_new, reach_nm=30.0):
    """Closest existing rod: median distance of the new centre line to it and the angle between them (None if none within reach)."""
    px = fit.dat.px
    pn = fit.rods[k_new].line_px * px
    best = None
    for k, r in enumerate(fit.rods):
        if k == k_new:
            continue
        lp = r.line_px * px
        if np.min(np.hypot(*(lp.mean(0) - pn.mean(0)))) > reach_nm + 0.5 * (r.length_nm + fit.rods[k_new].length_nm):
            continue
        dist, _ = cKDTree(lp).query(pn)
        d = float(np.median(dist))
        dn, do = pn[-1] - pn[0], lp[-1] - lp[0]
        ang = math.degrees(math.acos(min(abs(float(dn @ do)) / (np.linalg.norm(dn) * np.linalg.norm(do) + 1e-12), 1.0)))
        if best is None or d < best[1]:
            best = (k, d, ang)
    return best


def refit_loop(fit: ImageFit, cfg, log: DecisionLog, out_dir, figures=True):
    """Phase C (module docstring). Returns the fit with the accepted rods and the summary."""
    rc, opt = cfg["refit"], cfg["optimizer"]
    px = fit.dat.px
    g = fit.g()
    sig0 = float(g["sigma0"])
    scales = [f * sig0 / px for f in rc["scales_sigma0"]]
    none = np.zeros(fit.n_global(), bool)
    image = fit.dat.image
    sd = np.sqrt(fit.var)
    chi2_0, n_pix = pixel_chi2(fit)
    s2 = max(chi2_0 / n_pix, 1.0)
    log.add("C1", "Start", "Residuen-Skala der Pixel vor der Schleife (s2 = reduziertes chi2 der Pixel, Textur und Modellfehler)",
            {"chi2_pix": chi2_0, "n_pix": n_pix, "s2": s2, "scales_px": scales})
    z_before = dict(zip(fit.rod_ids(), fit.rod_z()[0]))
    border = np.zeros(image.shape, bool)
    border[3:-3, 3:-3] = True
    suppressed = np.zeros(image.shape, bool)
    accepted, rejected, tested, it = [], [], 0, 0
    figdir = Path(out_dir) / "figures" / "C1"
    figdir.mkdir(parents=True, exist_ok=True)
    chi2_cur = chi2_0
    times = []
    while len(accepted) < rc["max_new_rods"] and tested < rc["max_candidates"]:
        t_it = time.time()
        sim = fit.simulate()
        res = (image - sim) / sd
        cands = find_candidates(res, border & ~suppressed, scales, rc["snr_min"], rc["stop_frac"], rc["min_length_nm"] / px, 1)
        if not cands:
            log.add("C1", "Ende", "kein Kandidat mehr über der Suchschwelle", {"snr_min": rc["snr_min"], "getestet": tested,
                                                                              "angenommen": len(accepted)})
            break
        cand = cands[0]
        tested += 1
        it += 1
        rid = NEW_ID0 + it
        line = cand["line_px"]
        try:
            rod = data.build_rod(0, rid, line, image.shape, px, window_nm=C.RECON_FULL_ENTRY_NM)
        except Exception as exc:                       # degenerate trace
            suppressed |= cand["footprint"]
            log.add("C1", "Kandidat verworfen", f"Geometrie nicht baubar ({exc})", {}, rod_id=rid, iter=it)
            continue
        # z from the residual brightness on the axis: net = E(z) - b alpha(0)
        ax = (np.abs(rod.d_nm) < 0.75 * px) & (rod.u0_nm >= 0) & (rod.u1_nm >= 0)
        if not ax.any():
            ax = np.abs(rod.d_nm) <= np.sort(np.abs(rod.d_nm))[min(5, len(rod.d_nm) - 1)]
        apix = rod.pix[ax]
        amp = float(np.median((image - sim).ravel()[apix]))
        E0, a0, _ = fit.peak(np.zeros(fit.si.R))                 # at the absolute z = 0
        with torch.no_grad():
            bfield = fit.si.bg_field(fit.bg).cpu().numpy().ravel()
        Ez = amp + float(np.median(bfield[apix])) * float(a0[0])
        lam = float(g["lam"])
        zr = float(fit.z_ref(fit.knots))
        z_est = float(np.clip(lam * math.log(float(E0[0]) / Ez), zr, zr + rc["z_max_nm"])) if Ez > 0 else zr + rc["z_max_nm"]
        pos = line.mean(0) * px
        log.add("C1", "Kandidat gefunden", "Grat im Residuum", {"x_nm": pos[0], "y_nm": pos[1], "snr": cand["snr"],
                "Breite_px": cand["scale_px"], "Länge_nm": cand["length_px"] * px, "z_geschätzt_nm": z_est - zr, "Residuum_counts": amp},
                rod_id=rid, iter=it)
        trial = fit.with_rod(rod, rid, z_est)
        info = trial.run_step(f"C{it} z", none, True, opt["max_iter"])
        sim_t = trial.simulate()
        chi2_t, _ = pixel_chi2(trial, sim_t)
        p = rod.n_knots
        dbic = (chi2_cur - chi2_t) / s2 - p * math.log(n_pix)
        # rendering without the new rod, same z of the other rods
        sim_wo = fit.simulate(trial.gu, trial.knots[:-1, :fit.si.K], trial.bg)
        contrast = float(np.median(((sim_t - sim_wo) / sd).ravel()[apix]))
        z_new = float(trial.rod_z()[0][-1])
        ok = dbic >= rc["add_rod_min_dbic"] and contrast >= rc["add_rod_min_contrast"]
        reasons = []
        if dbic < rc["add_rod_min_dbic"]:
            reasons.append("dBIC unter der Schwelle")
        if contrast < rc["add_rod_min_contrast"]:
            reasons.append("Kontrast unter der Schwelle")
        vals = {"dBIC": dbic, "Schwelle_dBIC": rc["add_rod_min_dbic"], "Kontrast": contrast, "Schwelle_Kontrast": rc["add_rod_min_contrast"],
                "z_nm": z_new, "z_geschätzt_nm": z_est - zr, "chi2_pix_vorher": chi2_cur, "chi2_pix_nachher": chi2_t, "Knoten": p,
                "Iterationen": info["n_iter"], "Zeit_s": info["time_s"]}
        fig_rel = None
        if figures:
            fig_rel = f"figures/C1/iter{it:02d}_cand{rid}.png"
            _fig_iteration(Path(out_dir) / fig_rel, res, (image - sim_t) / sd, line, ok, dbic, contrast, z_new, rid, it, px)
        if ok:
            fit = trial
            chi2_cur = chi2_t
            accepted.append({"rod_id": rid, "dBIC": dbic, "contrast": contrast, "z_nm": z_new, "iter": it, "line_px": line.tolist()})
            log.add("C1", "Kandidat angenommen", "dBIC und Kontrast über den Schwellen", vals, rod_id=rid, iter=it, figure=fig_rel)
            nb = _neighbour(fit, fit.si.R - 1)
            if nb is not None and nb[1] < rc["parallel_dist_nm"] and nb[2] < rc["parallel_deg"]:
                log.add("C2", "Verdacht auf Modellfehler", "neuer Rod nahezu parallel und dicht neben einem bestehenden",
                        {"Nachbar": fit.ids[nb[0]], "Abstand_nm": nb[1], "Winkel_deg": nb[2]}, rod_id=rid, iter=it)
                accepted[-1]["parallel_to"] = fit.ids[nb[0]]
        else:
            suppressed |= cand["footprint"]
            fit.records, fit.n_eval = trial.records, trial.n_eval
            rejected.append({"rod_id": rid, "dBIC": dbic, "contrast": contrast, "z_nm": z_new, "iter": it, "line_px": line.tolist(),
                             "figure": fig_rel})
            log.add("C1", "Kandidat verworfen", "; ".join(reasons), vals, rod_id=rid, iter=it, figure=fig_rel)
        times.append({"iter": it, "time_s": time.time() - t_it, "accepted": ok})
    else:
        log.add("C1", "Ende", "Grenze erreicht", {"angenommen": len(accepted), "getestet": tested,
                                                 "max_new_rods": rc["max_new_rods"], "max_candidates": rc["max_candidates"]})
    infos = fit_recipe(fit, {**opt, "alternations": 0}, log, step="C1", prefix="C final ")
    z_after = dict(zip(fit.rod_ids(), fit.rod_z()[0]))
    dz_old = {i: z_after[i] - z_before[i] for i in z_before}
    v = np.array(list(dz_old.values()))
    log.add("C2", "Stabilität", "Δz der ursprünglichen Rods vor und nach der Schleife",
            {"max_abs_dz_nm": float(np.abs(v).max()), "rms_dz_nm": float(np.sqrt(np.mean(v ** 2))), "n": len(v)})
    return fit, {"accepted": accepted, "rejected": rejected, "tested": tested, "s2": s2, "n_pix": n_pix, "chi2_start": chi2_0,
                 "chi2_end": pixel_chi2(fit)[0], "dz_old": dz_old, "z_before": z_before, "final_steps": infos, "iteration_times": times}


def _fig_iteration(path, res_before, res_after, line, ok, dbic, contrast, z_new, rid, it, px, margin_nm=40.0):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from .. import plotting as PL
    m = margin_nm / px
    h, w = res_before.shape
    x0, y0 = int(max(line[:, 0].min() - m, 0)), int(max(line[:, 1].min() - m, 0))
    x1, y1 = int(min(line[:, 0].max() + m + 1, w)), int(min(line[:, 1].max() + m + 1, h))
    with PL.style():
        fig, axs = plt.subplots(1, 2, figsize=(PL.WIDTH["full"], PL.WIDTH["full"] * 0.42 * (y1 - y0) / max(x1 - x0, 1) + 0.6))
        for ax, r, t in ((axs[0], res_before, "Residuum vorher, Kandidat"), (axs[1], res_after, "Residuum nachher")):
            im = ax.imshow(r[y0:y1, x0:x1], cmap="RdBu_r", vmin=-4, vmax=4, interpolation="nearest")
            if t.startswith("Residuum vorher"):
                ax.plot(line[:, 0] - x0, line[:, 1] - y0, color="#1a1a1a", lw=0.8, ls="--")
            ax.set_title(t, fontsize=7)
            ax.set_xticks([])
            ax.set_yticks([])
        cb = fig.colorbar(im, ax=axs, fraction=0.025, pad=0.01)
        cb.set_label("(Daten − Modell) / σ", fontsize=6)
        cb.ax.tick_params(labelsize=6)
        fig.suptitle(f"Iteration {it}, Kandidat {rid} bei ({line[:, 0].mean() * px:.0f}, {line[:, 1].mean() * px:.0f}) nm: "
                     f"{'angenommen' if ok else 'verworfen'} — ΔBIC {dbic:.1f}, Kontrast {contrast:.2f}, z {z_new:.2f} nm", fontsize=7)
        PL.save(fig, path)
    plt.close("all")


# ── one run ──
def _deterministic():
    """Same numbers on every run (plan: same seed, same optimiser): deterministic CUDA kernels."""
    os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")
    torch.use_deterministic_algorithms(True, warn_only=True)
    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.benchmark = False


def execute(config_path, echo=print):
    """Run one YAML config (called in its own spawned process by the script; metrics include the peak memory of that process)."""
    t_start = time.time()
    for stream in (sys.stdout, sys.stderr):  # a spawned child inherits the console code page (cp1252 has no Δ)
        if stream is not None and hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    _deterministic()
    config_path = Path(config_path)
    cfg = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    out = Path(cfg["out_dir"])
    (out / "figures").mkdir(parents=True, exist_ok=True)
    if config_path.resolve() != (out / "config.yaml").resolve():
        shutil.copy2(config_path, out / "config.yaml")
    if cfg["device"] != B.DEVICE:
        raise RuntimeError(f"run asks for device {cfg['device']}, this process has {B.DEVICE}")
    torch.manual_seed(cfg["seed"])
    torch.set_num_threads(cfg.get("threads", torch.get_num_threads()))
    if torch.cuda.is_available():
        torch.cuda.reset_peak_memory_stats()
    (out / "run_log.txt").write_text("", encoding="utf-8")

    def say(msg):
        line = f"[{time.strftime('%H:%M:%S')}] {cfg['run_name']}: {msg}"
        if echo:
            echo(line)
        with open(out / "run_log.txt", "a", encoding="utf-8") as fh:
            fh.write(line + "\n")

    log = DecisionLog(out, echo=say)
    rend = cfg["renderer"]
    m = RM.RodModel(model=rend["model"], depth=rend["depth"], sigma_per_node=rend["sigma_per_node"], n_nodes=rend["n_nodes"],
                    positive=rend["positive"], stable_alpha=rend["stable_alpha"], beta_free=rend["beta"] == "free",
                    lam_free=rend["model"] != "gauss_empirical")
    t_setup = time.time()
    dat = load_image_data(cfg["image"], cfg["roi"]["bin"])
    say(f"Bild {dat.name}, {dat.bin} x {dat.bin} gebinnt ({dat.image.shape[1]} x {dat.image.shape[0]} px, {dat.px:.3f} nm), "
        f"{len(dat.lines)} automatische Linien, Gerät {B.DEVICE}")
    start_lines = []
    if cfg["init"] == "status_quo_start":
        fit, start_lines = status_quo_start(dat, m, float(rend["beta"]), cfg["optimizer"], log)
        for line in start_lines:
            say(line)
    else:
        st = load_state(Path(cfg["init"]) / "state.pkl")
        cyl_rods = None
        if m.model == "hybrid":
            src = {r["rod_id"]: r for r in read_csv(Path(cfg["init"]) / "params.csv")}
            cyl_rods = [k for k, rid in enumerate(st["ids"]) if src[rid]["rho"] > rend["hybrid_rho_threshold"]]
            log.add("B4", "Modellwahl", f"Zylinder für {len(cyl_rods)} von {len(st['ids'])} Rods (rho über der Schwelle), "
                    "gauss_moment für die übrigen", {"Schwelle": rend["hybrid_rho_threshold"], "n_Zylinder": len(cyl_rods)})
        fit = fit_from_state(st, m, dat, cyl_rods, rend.get("z_att_nm"))
        log.add(cfg["step"], "Startwerte", f"Start aus {Path(cfg['init']).name}", {k: float(v) for k, v in fit.g().items()})
    t_setup = time.time() - t_setup
    numerics_check(fit, log)
    z_init = dict(zip(fit.rod_ids(), fit.rod_z()[0]))
    steps = fit_recipe(fit, cfg["optimizer"], log, step=cfg["step"])
    cinfo = None
    if cfg["refit"]["enabled"]:
        fit, cinfo = refit_loop(fit, cfg, log, out, figures=True)
    save_state(fit, out / "state.pkl")
    t_unc = time.time()
    lap = laplace(fit)
    t_unc = time.time() - t_unc
    rows = rod_table(fit, lap, z_init)
    write_csv(rows, out / "params.csv")
    inventory(fit, rows, lap, log, "A2" if cfg["step"] == "A1" else cfg["step"], z_init)
    if m.depth != "clamp":
        n_left = 0
        for r in rows:
            if r["z_abs_min_nm"] < 0:
                n_left += 1
                log.add("A3", "Rod verlässt den Cap", "Teile der Mittellinie bei absolutem z < 0",
                        {"z_vorher_nm": r["z_start_nm"], "z_nachher_nm": r["z_nm"], "z_abs_min_nm": r["z_abs_min_nm"]}, rod_id=r["rod_id"])
        log.add("A3", "Tiefe", f"{n_left} Rods verlassen den Cap (absolutes z >= 0)", {"n": n_left})
    g = {k: float(v) for k, v in fit.g().items()}
    F, comps = fit.evaluate()
    chi2p, npix = pixel_chi2(fit)
    fwd, fb = render_timing(fit)
    glob = {"model": m.as_dict(), "params": {n: {"value": g[n], "sd": lap["global_sd"].get(n), "free": bool(f)}
                                             for n, f in zip(m.names, m.free_mask())},
            "corr_names": lap["corr_names"], "corr": lap["corr"], "s2_profile": lap["s2"], "n_params": lap["n_params"],
            "note": "lam = Dämpfungslänge der Helligkeit (nm, Tiefenskala des Fits); sigma0, k: Unschärfe sigma(z)^2 = sigma0^2 + (k z)^2; "
                    "sd und Korrelationen marginal über die Rod-Tiefen, bedingt auf den Untergrund"}
    if "r" in g:
        Fa, m2, hbar, var_h = RM.surface_moments(m, fit.g())
        glob["surface_moments"] = {"F_nm": float(Fa), "m2_nm2": float(m2), "h_mean_nm": float(hbar), "h_var_nm2": float(var_h),
                                   "plan_F_nm": RM.plan_moments(g["r"], g["beta"])[0], "plan_m2_nm2": RM.plan_moments(g["r"], g["beta"])[1]}
    (out / "global.json").write_text(json.dumps(jsonable(glob), indent=1), encoding="utf-8")
    metrics = {"run_name": cfg["run_name"], "F": F, "S": comps["S"], "chi2_per_bin": comps["chi2_per_bin"], "ncc": comps["ncc"],
               "grad": comps["grad"], "n_bins": comps["n_bins"], "chi2_pix": chi2p, "n_pix": npix, "steps": steps,
               "n_iter_total": int(sum(s["n_iter"] for s in steps)), "n_evals_total": int(sum(s["n_evals"] for s in steps)),
               "fit_time_s": float(sum(s["time_s"] for s in steps)), "uncertainty_time_s": t_unc, "setup_time_s": t_setup,
               "render_forward_s": fwd, "render_forward_backward_s": fb, "total_time_s": time.time() - t_start,
               "peak_memory_mb": peak_memory_mb(), "gpu_peak_memory_mb": gpu_peak_memory_mb(), "device": B.DEVICE,
               "gpu": torch.cuda.get_device_name(0) if torch.cuda.is_available() else None, "threads": torch.get_num_threads(),
               "n_rods": len(rows), "n_entries": fit.si.n_entries, "n_pairs": int(fit.si.pair_a.numel()),
               "image_shape": list(dat.image.shape), "pixel_nm": dat.px, "bin": dat.bin, "n_hvp": lap["n_hvp"],
               "phase_C": cinfo and {k: v for k, v in cinfo.items() if k not in ("final_steps",)}, "status_quo_start_log": start_lines}
    if cinfo:
        metrics["fit_time_s"] += float(sum(t["time_s"] for t in cinfo["iteration_times"])) + float(sum(s["time_s"] for s in cinfo["final_steps"]))
    (out / "metrics.json").write_text(json.dumps(jsonable(metrics), indent=1), encoding="utf-8")
    save_history(fit, out / "history.npz")
    log.write_md(f"Entscheidungsprotokoll {cfg['run_name']}")
    say(f"fertig: F = {F:.1f}, {len(rows)} Rods, {metrics['total_time_s']:.0f} s, GPU-Speicher {metrics['gpu_peak_memory_mb']:.0f} MB")
    return metrics
