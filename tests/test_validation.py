"""
Validation of every numerical building block against known answers (synthetic data only,
nothing is written to the results folder). Run: .venv\\Scripts\\python.exe -m pytest tests -s
Each test prints the recovered versus the true value.
"""
from __future__ import annotations

import sys
import warnings
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
warnings.filterwarnings("ignore")

from hydrosim import diffusion, field, geometry, sem  # noqa: E402
from hydrosim.network import Network, NetworkParams  # noqa: E402
import hydrosim.recon.backend_full as B
import hydrosim.recon.initial_guess as IG
import hydrosim.recon.initial_guess_full as IGF
import hydrosim.recon.z_placement as ZP


def make_net(box, lines, radius):
    p = NetworkParams(box=tuple(box), phi_target=0.0)
    return Network(p, [np.asarray(l, float) for l in lines], np.full(len(lines), radius, float), ["fibril"] * len(lines))


def per_axis_ratio(res, fit_from=0.25, n_boot=100):
    """D_axis / D0 and its bootstrap SE over particles."""
    t = res["records"].astype(float)
    sel = t >= fit_from * t[-1]
    rng = np.random.default_rng(0)
    out, err = [], []
    for ax in range(3):
        d2 = res["disp"][sel][:, :, ax].astype(np.float64) ** 2
        f = lambda m: np.polyfit(t[sel], m, 1)[0] / res["sigma"] ** 2
        out.append(f(d2.mean(axis=1)))
        n = d2.shape[1]
        err.append(np.std([f(d2[:, rng.integers(0, n, n)].mean(axis=1)) for _ in range(n_boot)], ddof=1))
    return np.asarray(out), np.asarray(err)


def test_distance_field_line():
    """Single straight fibre along z: F = rho - r exactly."""
    L, r = 64.0, 5.0
    net = make_net((L, L, L), [[[32.0, 32.0, 0.0], [32.0, 32.0, L]]], r)
    F = field.distance_field(net, 1.0, 20.0)
    i, j = np.meshgrid(np.arange(64), np.arange(64), indexing="ij")
    rho = np.hypot(i - 32.0, j - 32.0)
    true = np.minimum(rho - r, 20.0)
    err = np.abs(F[:, :, 10] - true).max()
    print(f"\nfield line: max |F - (rho - r)| = {err:.2e} nm")
    assert err < 1e-4


def test_full_field_matches_exact():
    """Hybrid field (GPU near field + exact kNN far field) equals the exact capsule field."""
    from hydrosim.network import build_network
    net = build_network(NetworkParams(box=(200, 200, 200), phi_target=0.0148, seed=3, persistence_nm=150),
                        verbose=False)
    hybrid = field.full_field(net, 1.0, 16.0)
    exact, _ = field.field_with_full_range(net, 1.0, 64.0, 256.0)
    err = np.abs(hybrid - exact).max()
    print(f"\nhybrid field: max |F_hybrid - F_exact| = {err:.4f} nm")
    assert err < 0.02


def test_free_diffusion():
    """No obstacles: D_eff / D0 = 1."""
    L = 100.0
    F = np.full((100, 100, 100), 1000.0, dtype=np.float32)
    res = diffusion.simulate(F, 1.0, (L, L, L), 10.0, n_particles=8192, total_steps=200_000, n_records=20)
    est, err = diffusion.d_eff_ratio(res)
    print(f"\nfree diffusion: D/D0 = {est:.4f} +- {err:.4f} (true 1)")
    assert abs(est - 1) < 4 * err + 0.01


@pytest.mark.parametrize("sigma", [0.4, 0.2, 0.1])
def test_cylinder_array_rayleigh(sigma):
    """Square array of parallel impenetrable cylinders (point tracer, phi = 0.1): Rayleigh 1892,
    sigma_eff = 1 - 2 phi / (1 + phi - 0.305827 phi^4), D_perp / D0 = sigma_eff / (1 - phi); D_par = D0."""
    cell, phi = 40.0, 0.1
    r = cell * np.sqrt(phi / np.pi)
    lines = [[[cell / 2, cell / 2, 0.0], [cell / 2, cell / 2, cell]]]
    net = make_net((cell, cell, cell), lines, r)
    F = field.distance_field(net, 0.25, 30.0)
    res = diffusion.simulate(F, 0.25, (cell, cell, cell), 1e-6, n_particles=16384,
                             total_steps=int(4e5 * (0.2 / sigma) ** 2), n_records=24, sigma=sigma)
    (dx, dy, dz), (ex, ey, ez) = per_axis_ratio(res)
    se = 1 - 2 * phi / (1 + phi - 0.305827 * phi ** 4)
    true = se / (1 - phi)
    print(f"\ncylinder array sigma = {sigma}: D_x/D0 = {dx:.4f}+-{ex:.4f}, D_y/D0 = {dy:.4f}+-{ey:.4f} "
          f"(true {true:.4f}), D_z/D0 = {dz:.4f}+-{ez:.4f} (true 1), rejection rate {res['rejection_rate']:.4f}")
    assert abs(0.5 * (dx + dy) - true) < 4 * 0.5 * np.hypot(ex, ey) + 0.01
    assert abs(dz - 1) < 4 * ez + 0.01


def test_cubic_lattice_geometry():
    """Simple-cubic rod lattice, cell a, rod diameter d: largest sphere sqrt(2) a - d, throat a - d."""
    a, d = 60.0, 10.0
    lines = [[[0, 0, 0], [a, 0, 0]], [[0, 0, 0], [0, a, 0]], [[0, 0, 0], [0, 0, a]]]
    # 3 x 3 x 3 cells so that the open-box spanning test sees a periodic lattice
    box = 3 * a
    full = []
    for i in range(3):
        for j in range(3):
            for k in range(3):
                o = np.array([i, j, k]) * a
                full += [np.asarray(l, float) + o for l in lines]
    net = make_net((box, box, box), full, d / 2)
    F, _ = field.field_with_full_range(net, 1.0, 40.0, 80.0)
    throat = geometry.throat_radius(F, tol=0.02)
    largest = 2 * F.max()
    print(f"\ncubic lattice: largest sphere {largest:.2f} nm (true {np.sqrt(2) * a - d:.2f}), "
          f"throat {2 * throat} nm (true {a - d:.2f})")
    assert abs(largest - (np.sqrt(2) * a - d)) < 1.0
    assert np.all(np.abs(2 * throat - (a - d)) < 1.0)


def test_ogston_accessible_fraction():
    """Poisson lines (axis-parallel, random positions): P(no axis within R) = exp(-L_V pi R^2)."""
    rng = np.random.default_rng(5)
    L, r, n = 200.0, 2.0, 60
    lines = []
    for ax in range(3):
        for _ in range(n):
            p = rng.uniform(0, L, 3)
            q = p.copy()
            p[ax], q[ax] = 0.0, L
            lines.append([p, q])
    net = make_net((L, L, L), lines, r)
    F = field.distance_field(net, 1.0, 30.0)
    lv = 3 * n * L / L ** 3
    for a in (0.0, 3.0, 8.0):
        est = float(np.mean(F > a))
        true = np.exp(-lv * np.pi * (r + a) ** 2)
        print(f"\nOgston a = {a}: accessible {est:.4f} (true {true:.4f})")
        assert abs(est - true) < 0.03


def test_sem_depth_single_fibril():
    """Horizontal fibril (radius 6) with axis 10 nm below the cut: depth 4 nm, cos 1 at the crest;
    a fibril crossing the cut plane gives a cut face (depth 0)."""
    box = (200.0, 200.0, 100.0)
    net = make_net(box, [[[0, 50, 40.0], [200, 50, 40.0]], [[150, 150, 0.0], [150, 150, 100.0]]], 6.0)
    dm = sem.cast_depth(net, 50.0, pixel_nm=1.0, shape=(190, 190))
    d_crest = dm.depth[49:51, 100].min()
    print(f"\nSEM cast: crest depth {d_crest:.4f} nm (true 4.0), cut face depth {dm.depth[150, 150]} (true 0)")
    assert abs(d_crest - (50 - 40 - 6) - 0.5 ** 2 / (2 * 6)) < 0.05
    assert dm.depth[150, 150] == 0.0
    assert np.isinf(dm.depth[10, 10])


def test_hypopy_local_thickness_disk():
    """HyPoPy local thickness of a disk of diameter 80 px: area-weighted mean 80 px."""
    from hydrosim.hypopy_bridge import batch_unthresholded
    lt = batch_unthresholded.lt
    yy, xx = np.mgrid[:200, :200]
    disk = (yy - 100) ** 2 + (xx - 100) ** 2 <= 40 ** 2
    mean_nm, _ = lt.summary(lt.local_thickness(disk), disk, 0.001)
    print(f"\nHyPoPy LT disk: {mean_nm:.2f} px (true 80)")
    assert abs(mean_nm - 80) < 2


def test_brinkman_limits():
    f, _ = diffusion.brinkman_factor(np.array([1e-6]), 0.01, 5.0)
    assert abs(f[0] - 1) < 1e-6


# ── SEM rod renderer, iteration 1 (hydrosim/recon) ──

def _rod_crop(index, shape, lines, image=None):
    from hydrosim import config as C
    from hydrosim.recon import data
    rods = [data.build_rod(index, k, np.asarray(l, float), shape, C.RECON_PIXEL_NM) for k, l in enumerate(lines)]
    img = np.zeros(shape) if image is None else image
    return data.Crop(index=index, name=f"synthetic{index}", image=img, origin=(0, 0), rods=rods,
                     valid=np.ones(shape, bool), burned_px=0)


def _render_np(spec, g_nat, crop, knots_list, b, noise, z_ref=0.0):
    import torch
    from hydrosim.recon import model as M, renderer as RD
    ct = RD.CropTensors(crop, noise)
    kn = torch.zeros((ct.R, 4), dtype=RD.DT)
    for k, v in enumerate(knots_list):
        kn[k, :len(v)] = torch.as_tensor(v, dtype=RD.DT)
    sc = M.Scene(kn, ct.mask, torch.tensor(float(b), dtype=RD.DT))
    gu = M.unconstrained(spec, g_nat)
    with torch.no_grad():
        return RD.render(ct, spec, M.natural(spec, gu), sc, torch.tensor(z_ref, dtype=RD.DT)).numpy()


def test_rod_renderer_gaussian_profile():
    """Straight rod at constant depth: rendered counts equal the closed form
    b (1 - g) + A0 exp(-z/lam) g, g = exp(-d^2 / 2 sigma^2), sigma^2 = sigma0^2 + (k z)^2,
    lam = RECON_LAMBDA_NM, up to the censored mean (negligible far above zero)."""
    from hydrosim.recon import renderer as RD
    from hydrosim import config as C
    noise = RD.Noise(1.0, 0.0)
    shape = (60, 120)
    crop = _rod_crop(1, shape, [[[-0.5, 30.0], [119.5, 30.0]]])
    g = {"A0": 30000.0, "sigma0": 3.5, "k": 0.1}
    z, b = 6.0, 2000.0
    img = _render_np("exp", g, crop, [[z] * crop.rods[0].n_knots], b, noise)
    d = (np.arange(60) - 30.0) * C.RECON_PIXEL_NM
    sig = np.sqrt(g["sigma0"] ** 2 + (g["k"] * z) ** 2)
    gg = np.exp(-0.5 * (d / sig) ** 2)
    true = b * (1 - gg) + g["A0"] * np.exp(-z / C.RECON_LAMBDA_NM) * gg
    err = np.abs(img[:, 60] - true).max()
    print(f"\nrod profile: max |render - closed form| = {err:.2e} counts (peak {true.max():.0f})")
    assert err < 1e-6 * true.max()


def test_rod_renderer_censored_mean():
    """Expected count of a Gaussian clipped at 0 vs Monte Carlo."""
    import torch
    from hydrosim.recon import renderer as RD
    rng = np.random.default_rng(1)
    for mu in (-1500.0, 0.0, 800.0):
        s = np.sqrt(9e5 + 142 * max(mu, 0))
        mc = np.maximum(rng.normal(mu, s, 2_000_000), 0).mean()
        x = torch.tensor(mu / s)
        ana = float(mu * RD._phi_cdf(x) + s * torch.exp(-0.5 * x * x) / np.sqrt(2 * np.pi))
        print(f"\ncensored mean mu={mu:.0f}: analytic {ana:.2f}, Monte Carlo {mc:.2f}")
        assert abs(ana - mc) < 4 * s / np.sqrt(2_000_000)


def test_rod_renderer_cylinder_quadrature():
    """Cylinder comparison model, flat profile (beta = 0) and no depth attenuation
    (lam -> inf): E = A0 (Phi((r - d)/sigma) - Phi((-r - d)/sigma)) exactly."""
    import torch
    from scipy.stats import norm
    from hydrosim.recon import renderer as RD
    g = {"A0": torch.tensor(1.0, dtype=RD.DT), "lam": torch.tensor(1e12, dtype=RD.DT),
         "sigma0": torch.tensor(1.2, dtype=RD.DT), "k": torch.tensor(0.0, dtype=RD.DT),
         "r": torch.tensor(6.0, dtype=RD.DT), "beta": torch.tensor(0.0, dtype=RD.DT)}
    d = torch.linspace(-12, 12, 241, dtype=RD.DT)
    E, alpha, _ = RD.rod_terms("exp-cyl-free", g, torch.zeros_like(d), d, n_nodes=64)
    true = norm.cdf((6 - d.numpy()) / 1.2) - norm.cdf((-6 - d.numpy()) / 1.2)
    err = np.abs(E.numpy() - true).max()
    print(f"\ncylinder quadrature (64 nodes): max error {err:.2e}")
    assert err < 2e-3
    assert np.abs(alpha.numpy() - true).max() < 1e-12


def test_rod_renderer_occlusion():
    """Two crossing rods: at the crossing the upper (less deep) rod is seen."""
    from hydrosim import config as C
    from hydrosim.recon import renderer as RD
    noise = RD.Noise(1.0, 0.0)
    shape = (80, 80)
    crop = _rod_crop(1, shape, [[[-0.5, 40.0], [79.5, 40.0]], [[40.0, -0.5], [40.0, 79.5]]])
    g = {"A0": 30000.0, "sigma0": 3.0, "k": 0.0}
    n = [r.n_knots for r in crop.rods]
    img_a = _render_np("exp", g, crop, [[2.0] * n[0], [12.0] * n[1]], 1000.0, noise)
    img_b = _render_np("exp", g, crop, [[12.0] * n[0], [2.0] * n[1]], 1000.0, noise)
    top = 30000.0 * np.exp(-2.0 / C.RECON_LAMBDA_NM)
    print(f"\nocclusion: crossing {img_a[40, 40]:.0f} / {img_b[40, 40]:.0f}, upper rod alone {top:.0f}")
    assert abs(img_a[40, 40] - top) < 0.01 * top and abs(img_b[40, 40] - top) < 0.01 * top
    # the rod on top stays continuous through the crossing (row 40 = horizontal rod)
    assert img_a[40, 40] > img_a[40 - 12, 40] and img_b[40, 40] > img_b[40, 40 - 12]


def _synthetic_scene(seed=0, spec="exp", g=None):
    """Two synthetic crops with known depths: crop 1 a sloped rod over a deeper crossing rod,
    crop 2 a single deep rod. Renderer and noise of the measured order of magnitude."""
    from hydrosim.recon import renderer as RD
    noise = RD.Noise(9e5, 142.0)
    g = {"A0": 30000.0, "sigma0": 3.5, "k": 0.1} if g is None else g
    rng = np.random.default_rng(seed)
    crops, truth = [], []
    specs = [((90, 110), [[[-0.5, 20.0], [109.5, 70.0]], [[30.0, 89.5], [80.0, -0.5]]], 2500.0),
             ((80, 80), [[[-0.5, 60.0], [79.5, 15.0]]], 1500.0)]
    zs = [lambda c: [list(np.linspace(0.0, 4.0, c.rods[0].n_knots)), [12.0] * c.rods[1].n_knots],
          lambda c: [[18.0] * c.rods[0].n_knots]]
    for i, ((shape, lines, b), zf) in enumerate(zip(specs, zs)):
        crop = _rod_crop(i + 1, shape, lines)
        kn = zf(crop)
        mu = _render_np(spec, g, crop, kn, b, RD.Noise(1e-9, 0.0))
        img = np.maximum(mu + rng.normal(size=shape) * np.sqrt(noise.var(mu)), 0)
        crops.append(_rod_crop(i + 1, shape, lines, img))
        truth.append((kn, b))
    return crops, truth, g, noise


def test_rod_depth_scale_symmetry():
    """Known answer of the identifiability claim: (z, lam, k) -> (c z, c lam, k / c) gives the
    identical image (cylinder-free Gaussian stroke, any c)."""
    import torch
    from hydrosim.recon import model as M, renderer as RD
    crop = _rod_crop(1, (90, 110), [[[-0.5, 20.0], [109.5, 70.0]], [[30.0, 89.5], [80.0, -0.5]]])
    ct = RD.CropTensors(crop, RD.Noise(9e5, 142.0))
    worst = 0.0
    for c in (0.5, 2.0):
        imgs = []
        for cc in (1.0, c):
            g = {"A0": torch.tensor(30000.0, dtype=RD.DT), "lam": torch.tensor(12.0 * cc, dtype=RD.DT),
                 "sigma0": torch.tensor(3.5, dtype=RD.DT), "k": torch.tensor(0.1 / cc, dtype=RD.DT)}
            kn = torch.zeros((2, 4), dtype=RD.DT)
            kn[0, :crop.rods[0].n_knots] = torch.linspace(0, 4, crop.rods[0].n_knots, dtype=RD.DT) * cc
            kn[1, :crop.rods[1].n_knots] = 12.0 * cc
            sc = M.Scene(kn, ct.mask, torch.tensor(2000.0, dtype=RD.DT))
            with torch.no_grad():
                imgs.append(RD.render(ct, "exp", g, sc, torch.tensor(0.0, dtype=RD.DT),
                                      tau=1.0 * cc).numpy())
        worst = max(worst, np.abs(imgs[0] - imgs[1]).max())
    print(f"\nscale symmetry: max |image(z, lam, k) - image(c z, c lam, k / c)| = {worst:.2e} counts")
    assert worst < 1e-6


def test_rod_depth_recovery_fixed_renderer():
    """Known renderer: the z step recovers the depths of noisy synthetic rods (frame of the
    renderer, no gauge)."""
    from hydrosim.recon import model as M, optimize as OP, renderer as RD
    crops, truth, g, noise = _synthetic_scene()
    cts = [RD.CropTensors(c, noise) for c in crops]
    gu = M.unconstrained("exp", g)
    scenes = [IG.start_scene(ct, "exp", g) for ct in cts]
    f = OP.Fit("exp", cts, gu, scenes, gauge=False)
    f.z_step(hops=True)
    errs = []
    for ct, sc, (kn, b) in zip(cts, f.scenes, truth):
        for k, r in enumerate(ct.crop.rods):
            z_fit = r.basis_line @ sc.knots[k, :r.n_knots].numpy()
            z_true = r.basis_line @ np.asarray(kn[k])
            errs.append(np.abs(z_fit - z_true).max())
            print(f"\n  {r.name}: mean z fit {z_fit.mean():.2f} nm, true {z_true.mean():.2f} nm, max err {errs[-1]:.2f} nm")
    assert max(errs) < 0.6


def _relative_depths(cts, scenes, truth):
    out = []
    for ct, sc, (kn, b) in zip(cts, scenes, truth):
        for k, r in enumerate(ct.crop.rods):
            out.append(((r.basis_line @ sc.knots[k, :r.n_knots].numpy()).mean(),
                        (r.basis_line @ np.asarray(kn[k])).mean(), r.name))
    return out


@pytest.mark.parametrize("spec", ["exp", "lin"])
def test_rod_calibration_recovers_renderer(spec):
    """Depth scale fixed (lam resp. D): the alternating calibration from unknown A0, sigma0, k
    and start depths from the brightness recovers the renderer and the depths below the highest
    point (true highest point z = 0)."""
    from hydrosim.recon import optimize as OP, renderer as RD
    crops, truth, g, noise = _synthetic_scene(seed=1, spec=spec)
    cts = [RD.CropTensors(c, noise) for c in crops]
    f, hist, _ = OP.calibrate(spec, cts, rounds=2, log=lambda *a: None)
    nat = OP.natural_numpy(spec, f.gu)
    print(f"\n{spec} calibration: sigma0 {nat['sigma0']:.2f} (true {g['sigma0']}), A0 {nat['A0']:.0f} "
          f"(true {g['A0']:.0f}), k {nat['k']:.3f} (true {g['k']})")
    errs = []
    for z_fit, z_true, name in _relative_depths(cts, f.scenes, truth):
        errs.append(abs(z_fit - z_true))
        print(f"  {name}: mean z fit {z_fit:.2f} nm, true {z_true:.2f} nm")
    assert abs(nat["sigma0"] / g["sigma0"] - 1) < 0.05
    assert abs(nat["A0"] / g["A0"] - 1) < 0.03
    assert max(errs) < 1.0


# ── whole image: sparse renderer, centre lines, fit (hydrosim/recon/renderer_sparse.py, centerlines.py) ──

_G_FULL = {"A0": 48800.0, "sigma0": 4.2, "k": 0.0}


def _sparse_image(shape, lines, image=None, noise=None):
    from hydrosim import config as C
    from hydrosim.recon import data, renderer_sparse as SP, renderer as RD
    noise = RD.Noise(9e5, 142.0) if noise is None else noise
    rods = [data.build_rod(0, k, np.asarray(l, float), shape, C.RECON_PIXEL_NM, window_nm=C.RECON_FULL_ENTRY_NM)
            for k, l in enumerate(lines)]
    img = np.zeros(shape) if image is None else image
    return SP.SparseImage(img, rods, noise)


def _render_sparse(si, knots_list, b, spec="lin", g=None):
    import torch
    from hydrosim.recon import model as M, renderer_sparse as SP
    g = _G_FULL if g is None else g
    kn = torch.zeros((si.R, 4), dtype=B.DT, device=B.DEVICE)
    for k, v in enumerate(knots_list):
        kn[k, :len(v)] = torch.as_tensor(v, dtype=B.DT)
    bg = torch.full(si.bg_shape, float(b), dtype=B.DT, device=B.DEVICE)
    gt = {k: torch.tensor(v, dtype=B.DT, device=B.DEVICE) for k, v in g.items()}
    with torch.no_grad():
        return SP.render(si, spec, gt, kn, bg).cpu().numpy()


def test_sparse_renderer_matches_dense():
    """Two crossing rods and an ending rod: the sparse renderer equals the dense renderer of
    iteration 1 up to the cut-offs (entries at RECON_FULL_ENTRY_NM, occlusion pairs at
    RECON_FULL_PAIR_NM: bound exp(-15^2 / 2 sigma0^2) A0 = 83 counts)."""
    from hydrosim.recon import renderer as RD
    shape = (90, 110)
    lines = [[[-0.5, 20.0], [109.5, 70.0]], [[30.0, 89.5], [80.0, -0.5]], [[10.0, 80.0], [50.0, 60.0]]]
    noise = RD.Noise(9e5, 142.0)
    crop = _rod_crop(1, shape, lines)
    kn = [list(np.linspace(0.0, 4.0, crop.rods[0].n_knots)), [12.0] * crop.rods[1].n_knots, [20.0] * crop.rods[2].n_knots]
    dense = _render_np("lin", _G_FULL, crop, kn, 2500.0, noise)
    si = _sparse_image(shape, lines, noise=noise)
    sparse = _render_sparse(si, kn, 2500.0)
    err = np.abs(dense - sparse).max()
    print(f"\nsparse vs dense renderer: max difference {err:.3f} counts (peak {dense.max():.0f})")
    assert err < 83.0


def test_centerlines_synthetic():
    """Synthetic image (renderer + detector noise) with crossing, curved and deep rods: the
    automatic centre lines cover >= 90 % of every rod with z <= 20 nm at <= 1.2 px mean distance,
    and each of the two straight crossing rods is found as one piece over >= 80 % of its length."""
    from hydrosim import config as C
    from hydrosim.recon import centerlines as CL, renderer as RD
    rng = np.random.default_rng(3)
    shape = (300, 300)
    t = np.linspace(0, 1, 60)
    curved = np.column_stack([40 + 220 * t, 240 - 120 * np.sin(np.pi * t)])
    lines = [[[-0.5, 150.0], [299.5, 160.0]], [[150.0, -0.5], [140.0, 299.5]], curved.tolist(),
             [[20.0, 30.0], [120.0, 90.0]]]
    zs = [2.0, 10.0, 6.0, 20.0]
    noise = RD.Noise(9e5, 142.0)
    si = _sparse_image(shape, lines, noise=noise)
    mu = _render_sparse(si, [[z] * r.n_knots for z, r in zip(zs, si.rods)], 3000.0)
    img = np.maximum(mu + rng.normal(size=shape) * np.sqrt(noise.var(mu)), 0)
    rods, info = CL.extract(img, noise, log=lambda *a: None)
    res = CL.compare_to_manual(rods, [(f"R{k}", np.asarray(l, float)) for k, l in enumerate(lines)], tol_px=3.0)
    for r, z in zip(res, zs):
        print(f"\n  {r['rod']} (z = {z} nm): recall {r['recall']:.2f}, mean distance {r['mean_dist_px']:.2f} px")
    assert all(r["recall"] >= 0.9 and r["mean_dist_px"] <= 1.2 for r in res)
    from hydrosim.recon.data import resample
    from scipy.spatial import cKDTree
    for k in (0, 1):
        q = resample(np.asarray(lines[k], float), 0.5)
        best = max(np.mean(cKDTree(resample(v, 0.5)).query(q)[0] <= 3.0) for v in rods)
        print(f"  straight rod R{k}: largest single automatic rod covers {best:.2f}")
        assert best >= 0.8


def test_sparse_fit_recovers_depths():
    """Known renderer, true centre lines, unknown z and background: the sparse fit recovers the
    depths of noisy synthetic rods."""
    import torch
    from hydrosim.recon import renderer_sparse as SP, renderer as RD
    rng = np.random.default_rng(4)
    shape = (220, 220)
    lines = [[[-0.5, 60.0], [219.5, 90.0]], [[100.0, -0.5], [120.0, 219.5]], [[20.0, 200.0], [200.0, 150.0]],
             [[10.0, 10.0], [80.0, 130.0]]]
    zs = [[0.0, 2.0, 4.0, 6.0], [9.0], [14.0], [22.0]]
    noise = RD.Noise(9e5, 142.0)
    si = _sparse_image(shape, lines, noise=noise)
    kn = [list(np.linspace(z[0], z[-1], r.n_knots)) for z, r in zip(zs, si.rods)]
    mu = _render_sparse(si, kn, 3000.0)
    img = np.maximum(mu + rng.normal(size=shape) * np.sqrt(noise.var(mu)), 0)
    si = _sparse_image(shape, lines, image=img, noise=noise)
    g = {k: torch.tensor(v, dtype=B.DT, device=B.DEVICE) for k, v in _G_FULL.items()}
    knots, bg = IGF.start_values(si, "lin", _G_FULL)
    fit = ZP.FullFit(si, "lin", g, knots, bg)
    fit.optimise(log=lambda *a: None)
    errs = []
    for k, r in enumerate(si.rods):
        z_fit = r.basis_line @ fit.knots[k, :r.n_knots].cpu().numpy()
        z_true = r.basis_line @ np.asarray(kn[k])
        errs.append(np.abs(z_fit - z_true).max())
        print(f"\n  rod {k}: mean z fit {z_fit.mean():.2f} nm, true {z_true.mean():.2f} nm, max err {errs[-1]:.2f} nm")
    print(f"  background {fit.bg.mean():.0f} counts (true 3000)")
    assert max(errs) < 0.8


def test_scale_from_crossings():
    """Synthetic crossings (15 % fused, free ones one thickness + exponential gap apart), observed in a
    frame compressed by c = 2 with 1.5 nm noise: the mixture model recovers c (true value inside
    the 95 % interval, estimate within 20 %) and the fused fraction."""
    from hydrosim.recon import scale
    rng = np.random.default_rng(7)
    n, c, f, g, d, s = 300, 2.0, 0.15, 8.0, 10.0, 1.5
    fused = rng.random(n) < f
    T = np.where(fused, 0.0, d + rng.exponential(g, n))
    delta = np.abs(T / c + rng.normal(0, s, n))
    r = scale.fit(delta, s, d)
    print(f"\nscale from crossings: c = {r['c']:.2f} (true {c}), 95 % [{r['ci95'][0]:.2f}, {r['ci95'][1]:.2f}], "
          f"fused {r['f']:.2f} (true {f}), gap {r['g']:.1f} nm (true {g})")
    assert r["ci95"][0] <= c <= r["ci95"][1]
    assert abs(r["c"] / c - 1) < 0.2
    assert abs(r["f"] - f) < 0.1


def _wlc(n, lp, step, dims, rng):
    """Discrete worm-like chain: tangent random walk with <cos> = exp(-step / (a lp)) per step."""
    t = np.zeros(dims)
    t[0] = 1.0
    P = [np.zeros(dims)]
    for _ in range(n):
        if dims == 3:
            sig = np.sqrt(step / lp)                       # small angle: <theta^2> = 2 step / lp in 3D,
            v = rng.normal(size=3) * sig                   # i.e. step / lp per transverse component
            v -= (v @ t) * t
            t = t + v
        else:
            ang = rng.normal() * np.sqrt(step / lp)        # 2D: <theta^2> = step / lp
            c, s = np.cos(ang), np.sin(ang)
            t = np.array([c * t[0] - s * t[1], s * t[0] + c * t[1]])
        t /= np.linalg.norm(t)
        P.append(P[-1] + step * t)
    P = np.asarray(P)
    return P if dims == 3 else np.column_stack([P, np.zeros(len(P))])


@pytest.mark.parametrize("dims", [3, 2])
def test_persistence_wlc(dims):
    """Worm-like chains with Lp = 80 nm (3D, or lying flat in 2D): the tangent-correlation fit
    recovers Lp within 15 %."""
    from hydrosim.recon import fibrils as FB
    rng = np.random.default_rng(11)
    curves = [_wlc(150, 80.0, 1.0, dims, rng) for _ in range(150)]
    r = FB.persistence(curves, dims=dims, n_boot=50)
    print(f"\npersistence {dims}D: Lp = {r['Lp']:.1f} nm (true 80), 68 % [{r['ci68'][0]:.1f}, {r['ci68'][1]:.1f}]")
    assert abs(r["Lp"] / 80.0 - 1) < 0.15


def test_fibril_linking_uses_depth():
    """Two collinear segments with a 15 px gap are joined when their depths agree and kept apart
    when the depth jumps by 10 nm; a perpendicular segment is never joined."""
    from types import SimpleNamespace
    from hydrosim.recon import fibrils as FB
    from hydrosim.recon.data import resample
    seg = lambda a, b: SimpleNamespace(line_px=resample(np.array([a, b], float), 0.25))
    rods = [seg([0, 50], [100, 50]), seg([115, 50], [215, 50]), seg([107, 60], [107, 150])]
    zl = lambda zs: [np.full(50, z) for z in zs]
    sd = np.full(3, 0.3)
    fib, _, n = FB.link(rods, zl([5.0, 5.5, 5.0]), sd)
    joined = any(len(f) == 2 and {f[0][0], f[1][0]} == {0, 1} for f in fib)
    fib2, _, n2 = FB.link(rods, zl([5.0, 15.0, 5.0]), sd)
    apart = all(len(f) == 1 for f in fib2)
    print(f"\nlinking: same depth -> {n} link(s), joined {joined}; depth jump 10 nm -> {n2} link(s)")
    assert joined and n == 1 and apart


def test_persistence_with_centreline_noise():
    """Worm-like chains (Lp = 80 nm, 3D) with 0.3 nm positional noise on every point, as from a
    detected centre line: the fit with intercept still recovers Lp within 20 %."""
    from hydrosim.recon import fibrils as FB
    rng = np.random.default_rng(12)
    curves = [_wlc(150, 80.0, 1.0, 3, rng) for _ in range(150)]
    curves = [c + rng.normal(0, 0.3, c.shape) for c in curves]
    r = FB.persistence(curves, dims=3, n_boot=50)
    print(f"\npersistence with noise: Lp = {r['Lp']:.1f} nm (true 80), correlation at 3 nm {r['corr'][3]:.3f}")
    assert abs(r["Lp"] / 80.0 - 1) < 0.2


def test_pores3d_known_answers():
    """3D local thickness of the slab: (1) empty slab between the walls: every pore voxel in the core has
    the slab thickness as cavity diameter; (2) parallel rods on a square lattice (spacing a, radius r)
    filling the slab: the largest empty sphere between four rods has diameter sqrt(2) a - 2 r."""
    from hydrosim.recon import pores3d as P3
    h = 0.5
    F, zc = P3.slab_field([], 200.0, 200.0, 40.0, h, 4.5, z_top_pad=0.0)
    lt = P3.local_thickness(F, h)
    mid = lt[200, 200, int(20 / h)]
    print(f"\nempty slab of 40 nm: cavity diameter in the middle {mid:.2f} nm")
    assert abs(mid - 40.0) <= 2 * h
    a, r = 30.0, 4.5
    rods = [np.array([[x, -1.0, z], [x, 201.0, z]]) for x in np.arange(0, 201, a) for z in np.arange(0, 121, a)]
    F, zc = P3.slab_field(rods, 200.0, 200.0, 120.0, h, r, z_top_pad=0.0)
    i, k = int(round(75 / h)), int(round(45 / h))          # centre between rods at x = 60, 90 and z = 30, 60
    exact = np.sqrt(2) * a - 2 * r
    print(f"square rod lattice: largest sphere {2 * F[i, 200, k]:.2f} nm (exact {exact:.2f})")
    assert abs(2 * F[i, 200, k] - exact) <= 2 * h


def test_adhesion_brings_crossing_into_contact():
    """Two straight perpendicular fibrils crossing with surface gap 3 nm: with ADHESION_GAP 5 nm both bend
    by 1.5 nm along the common normal and touch (gap 0 within the Gaussian sampling error); far from the
    crossing (> 6 w) they are unchanged; with ADHESION_GAP 2 nm (< gap) nothing moves; parallel pairs are
    left alone."""
    from hydrosim.network import adhere_crossings, closest_segments
    r = np.array([4.5, 4.5])
    s = np.arange(0, 301) * 2.0
    a = np.column_stack([s, np.full_like(s, 300.0), np.full_like(s, 300.0)])
    b = np.column_stack([np.full_like(s, 300.0), s, np.full_like(s, 300.0 + 9.0 + 3.0)])
    fib = np.stack([a, b])

    def min_gap(f):
        A0, A1 = np.repeat(f[0, :-1], 300, 0), np.repeat(f[0, 1:], 300, 0)
        B0, B1 = np.tile(f[1, :-1], (300, 1)), np.tile(f[1, 1:], (300, 1))
        return np.linalg.norm(closest_segments(A0, A1, B0, B1)[2], axis=1).min() - 9.0
    p = NetworkParams(box=(1000.0, 1000.0, 1000.0), phi_target=0.01, d_mean_nm=9.0, d_sd_nm=0.0,
                      adhesion_gap_nm=5.0, adhesion_width_nm=9.0)
    out, n = adhere_crossings(p, fib, r)
    print(f"\nadhesion: {n} crossing, gap before {min_gap(fib):.3f} nm, after {min_gap(out):.4f} nm, "
          f"z shift of fibril a at the crossing {out[0, 150, 2] - 300:.3f} nm")
    assert n == 1 and abs(min_gap(fib) - 3.0) < 1e-9
    assert abs(min_gap(out)) < 0.02
    assert abs(out[0, 150, 2] - 301.5) < 1e-6 and abs(out[1, 150, 2] - (312.0 - 1.5)) < 1e-6
    far = np.abs(s - 300.0) > 6 * 9.0
    assert np.abs(out[:, far] - fib[:, far]).max() < 1e-6
    p.adhesion_gap_nm = 2.0
    assert adhere_crossings(p, fib, r)[1] == 0
    par = np.stack([a, a + [0.0, 0.0, 12.0]])
    p.adhesion_gap_nm = 5.0
    assert adhere_crossings(p, par, r)[1] == 0


def test_threshold_rule_masks():
    """Rule masks of the HyPoPy thresholds: rod A in the first layer (depth 2 nm, row 20), rod B deeper
    (depth 40 nm, column 30). Through pores exclude both footprints (radius 4.5 px), the first-layer mask
    only A. On a noise-free image (A 1000, B 500, pore 100 counts) the IoU-best thresholds separate the
    levels: restrictive in [100, 500), loose in [500, 1000)."""
    from hydrosim.segmentation import calibrate_threshold, rule_mask
    shape = (64, 64)
    A = (np.column_stack([np.linspace(-5, 70, 50), np.full(50, 20.0)]), np.full(50, 2.0))
    B = (np.column_stack([np.full(50, 30.0), np.linspace(-5, 70, 50)]), np.full(50, 40.0))
    through = rule_mask([A, B], shape, 1.0, 4.5, 85.0)
    first = rule_mask([A, B], shape, 1.0, 4.5, 9.0)
    assert not through[20, 5] and not first[20, 5]
    assert not through[50, 30] and first[50, 30]
    assert through[50, 5] and first[50, 5]
    assert not through[24, 5] and through[25, 5]              # distance 4 px inside, 5 px outside
    img = np.full(shape, 100.0)
    img[~through] = 500.0
    img[~first] = 1000.0
    t_high, iou_h, _, _ = calibrate_threshold(img, through)
    t_low, iou_l, _, _ = calibrate_threshold(img, first)
    print(f"\nrule thresholds: restrictive {t_high:.0f} (IoU {iou_h:.3f}), loose {t_low:.0f} (IoU {iou_l:.3f})")
    assert 100 <= t_high < 500 and 500 <= t_low < 1000
    assert iou_h > 0.95 and iou_l > 0.95


def test_spt_pipeline_free_diffusion():
    """Simulated SPT without obstacles through the measured-data pipeline (perform_msd_analysis): the 2D projection of
    3D Brownian motion gives D = D0 * F_hydro and exponent 1; added localisation noise of 50 nm per coordinate is
    recovered from the intercept, and D stays D0 within the fit error."""
    from hydrosim import spt
    box = (1000.0, 1000.0, 1000.0)
    F = np.full((50, 50, 50), 400.0, dtype=np.float32)            # no fibril anywhere near
    D0, fh, fps = 2.0e4, 0.5, 60.0                                # nm^2/s (slow, so the test is short)
    disp, info = spt.simulate_tracks(F, 20.0, box, 35.0, D0, fh, fps, n_frames=15, n_particles=16384, seed=3)
    r = spt.analyse(spt.tracks_dataframe(disp, 0.3), 0.3, fps)
    D_true = D0 * fh * 1e-6                                       # um^2/s
    print(f"\nfree SPT: steps/frame {info['steps_per_frame']}, D {r['D_um2_per_s']:.5f} um^2/s (true {D_true:.5f}), "
          f"exponent {r['exponent']:.3f}")
    assert abs(r["D_um2_per_s"] / D_true - 1) < 0.05
    assert abs(r["exponent"] - 1) < 0.05
    r2 = spt.analyse(spt.tracks_dataframe(disp, 0.3, loc_sd_nm=50.0, seed=1), 0.3, fps)
    print(f"with 50 nm localisation noise: sigma_loc {r2['sigma_loc_nm']:.1f} nm, exponent {r2['exponent']:.3f}")
    assert abs(r2["sigma_loc_nm"] / 50.0 - 1) < 0.1


def test_spt_motion_blur_and_user_pipeline():
    """Free 3D Brownian motion with continuous exposure (t_E = 1 / fps) and 100 nm localisation noise: the blurred 2D MSD
    is 4 D (tau - t_E / 3) + 4 sigma^2 (Savin & Doyle 2005); the user's general blur + sigma model (analyse_blur) recovers
    K = D and n = 1, while the uncorrected power law is biased low in n."""
    from hydrosim import spt
    box = (2000.0, 2000.0, 2000.0)
    F = np.full((50, 50, 50), 800.0, dtype=np.float32)
    D0, fh, fps, sig = 1.0e6, 0.5, 60.0, 100.0                   # nm^2/s; D = 0.5 um^2/s
    disp, info = spt.simulate_tracks(F, 40.0, box, 35.0, D0, fh, fps, n_frames=15, n_particles=8192, seed=5,
                                     exposure_s=1.0 / fps, n_sub=32)
    D = D0 * fh                                                   # nm^2/s
    lag = 1.0 / fps
    m1 = np.mean(np.sum((disp[1, :, :2].astype(np.float64) - disp[0, :, :2]) ** 2, axis=1))
    print(f"\nblurred MSD at lag 1: {m1:.1f} nm^2 (expected {4 * D * (lag - lag / 3):.1f}, instantaneous {4 * D * lag:.1f})")
    assert abs(m1 / (4 * D * (lag - lag / 3)) - 1) < 0.03
    r = spt.analyse_blur(spt.tracks_dataframe(disp, 0.3, loc_sd_nm=sig, seed=2), 0.3, fps, sig, 1000.0 / fps)
    print(f"user pipeline: K {r['K_um2_per_s']:.4f} um^2/s (true {D * 1e-6:.4f}), n {r['exponent']:.3f}; uncorrected "
          f"D {r['D_uncorrected_um2_per_s']:.4f}, n {r['exponent_uncorrected']:.3f}")
    assert abs(r["K_um2_per_s"] / (D * 1e-6) - 1) < 0.05
    assert abs(r["exponent"] - 1) < 0.05
    assert r["exponent_uncorrected"] < 0.95


def _dyn_chains(n_chains, n_beads, spacing, box, b=3.0, r=4.5, offset=(0.0, 0.0, 0.0)):
    pos, chain, idx = [], [], []
    for c in range(n_chains):
        x0 = np.array([50.0 + offset[0], 50.0 + spacing * c + offset[1], 50.0 + offset[2]])
        pos.append(x0 + np.arange(n_beads)[:, None] * np.array([b, 0.0, 0.0]))
        chain.append(np.full(n_beads, c)); idx.append(np.arange(n_beads))
    pos, chain, idx = np.vstack(pos) % box, np.concatenate(chain), np.concatenate(idx)
    rad = np.full(len(pos), r)
    prev = np.where(np.r_[False, chain[1:] == chain[:-1]], np.arange(len(pos)) - 1, -1)
    nxt = np.where(np.r_[chain[:-1] == chain[1:], False], np.arange(len(pos)) + 1, -1)
    return pos, rad, chain, idx, prev, nxt


def test_dynamic_free_sphere_and_bending():
    """Dynamic network MC: (1) dilute spheres far from any bead diffuse freely, D/D0 = 1 (free MSD = s^2 per sweep);
    (2) free chains with bending stiffness kappa reach <cos theta> = coth(kappa) - 1/kappa between consecutive bonds."""
    from hydrosim import dynamic as DY
    box = np.array([2000.0, 2000.0, 2000.0])
    pos, rad, chain, idx, prev, nxt = _dyn_chains(1, 2, 0.0, box)
    bonds = -np.ones((len(pos), 8), np.int64)
    rng = np.random.default_rng(0)
    sph = rng.uniform(300, 1900, (512, 3)); sR = np.full(512, 1.0)
    res = DY.run_arrays(pos, rad, chain, idx, prev, nxt, bonds, 4, sph, sR, box, 0.0, 1.0, 3000, 50, 3, 1.0, 10.0)
    m = DY.msd_analysis(res, 2.0)
    print(f"\nfree spheres: D/D0 {m['D_over_D0']:.3f}, exponent {m['exponent']:.3f}")
    assert abs(m["D_over_D0"] - 1) < 0.06 and abs(m["exponent"] - 1) < 0.06
    kappa = 20.0
    pos, rad, chain, idx, prev, nxt = _dyn_chains(12, 80, 120.0, box)
    bonds = -np.ones((len(pos), 8), np.int64)
    res = DY.run_arrays(pos, rad, chain, idx, prev, nxt, bonds, 4, np.zeros((0, 3)), np.zeros(0), box, 0.6, 1.0, 6000, 100, 5,
                        1.0, kappa)
    p = res["pos_final"]
    cos = []
    for c in range(12):
        q = p[chain == c]
        t = np.diff(q, axis=0); t = (t + box / 2) % box - box / 2
        t /= np.linalg.norm(t, axis=1)[:, None]
        cos.append(np.sum(t[1:] * t[:-1], axis=1))
    got, want = float(np.mean(np.concatenate(cos))), 1 / np.tanh(kappa) - 1 / kappa
    print(f"bending: <cos theta> {got:.4f} (theory {want:.4f}); acceptance {res['stats'][1] / res['stats'][0]:.2f}")
    assert abs(got - want) < 0.01


def test_dynamic_bonds_open_only_with_probability():
    """Two parallel chains in contact (surface gap 1 nm < bond gap): with p_open = 0 no bond ever opens and every bonded
    pair stays within the bond distance; with p_open = 1 bonds open (and re-form, new partners allowed)."""
    from hydrosim import dynamic as DY
    box = np.array([600.0, 600.0, 600.0])
    pos, rad, chain, idx, prev, nxt = _dyn_chains(2, 60, 10.0, box)
    bonds, excl = DY.initial_bonds(pos, rad, chain, idx, box)
    n0 = int((bonds >= 0).sum() // 2)
    res = DY.run_arrays(pos, rad, chain, idx, prev, nxt, bonds.copy(), excl, np.zeros((0, 3)), np.zeros(0), box, 0.5, 0.0,
                        800, 100, 9, 1.0, 100.0)
    p = res["pos_final"]
    worst = 0.0
    b = bonds.copy()
    print(f"\nbonds: initial {n0}, p_open 0: opened {res['stats'][4]}, formed {res['stats'][5]}")
    assert res["stats"][4] == 0
    res1 = DY.run_arrays(pos, rad, chain, idx, prev, nxt, bonds.copy(), excl, np.zeros((0, 3)), np.zeros(0), box, 0.5, 1.0,
                         800, 100, 9, 1.0, 100.0)
    print(f"p_open 1: opened {res1['stats'][4]}, formed {res1['stats'][5]}")
    assert res1["stats"][4] > 0


def test_joint_bse_se_fit_recovers_depths_and_q():
    """Two detector images of the same rods: BSE with the lin law, SE with the depth axis stretched by q = 1.5
    (and its own A0, background). The joint fit (renderers known) recovers the depths of all rods and q."""
    import torch
    from hydrosim.printing import joint as JT
    from hydrosim.recon import renderer as RD, renderer_sparse as SP
    rng = np.random.default_rng(7)
    shape = (220, 220)
    lines = [[[-0.5, 60.0], [219.5, 90.0]], [[100.0, -0.5], [120.0, 219.5]], [[20.0, 200.0], [200.0, 150.0]],
             [[10.0, 10.0], [80.0, 130.0]]]
    zs = [[0.0, 2.0, 4.0, 6.0], [9.0], [14.0], [22.0]]
    q_true, g_s = 1.5, {"A0": 30000.0, "sigma0": 4.2, "k": 0.0}
    noise = RD.Noise(9e5, 142.0)
    si = _sparse_image(shape, lines, noise=noise)
    kn = [list(np.linspace(z[0], z[-1], r.n_knots)) for z, r in zip(zs, si.rods)]
    mu_b = _render_sparse(si, kn, 3000.0)
    mu_s = _render_sparse(si, [list(np.asarray(v) / q_true) for v in kn], 6000.0, g=g_s)
    img_b = np.maximum(mu_b + rng.normal(size=shape) * np.sqrt(noise.var(mu_b)), 0)
    img_s = np.maximum(mu_s + rng.normal(size=shape) * np.sqrt(noise.var(mu_s)), 0)
    si_b = _sparse_image(shape, lines, image=img_b, noise=noise)
    si_s = _sparse_image(shape, lines, image=img_s, noise=noise)
    gb = {k: torch.tensor(v, dtype=B.DT, device=B.DEVICE) for k, v in _G_FULL.items()}
    gs = {k: torch.tensor(v, dtype=B.DT, device=B.DEVICE) for k, v in g_s.items()}
    knots, bg_b = IGF.start_values(si_b, "lin", _G_FULL)
    _, bg_s = IGF.start_values(si_s, "lin", g_s)
    fit = JT.JointFit(si_b, si_s, "lin", knots, bg_b, bg_s, None, g_b=gb, g_s=gs, q=1.0, fit_globals=False, fit_eta=False,
                      vis=False)
    fit.optimise(log=lambda *a: None)
    errs = []
    for k, r in enumerate(si.rods):
        z_fit = r.basis_line @ fit.knots[k, :r.n_knots].cpu().numpy()
        errs.append(np.abs(z_fit - r.basis_line @ np.asarray(kn[k])).max())
    print(f"\njoint fit: q {fit.q:.3f} (true {q_true}), max depth error {max(errs):.2f} nm")
    assert abs(fit.q / q_true - 1) < 0.05
    assert max(errs) < 0.8


def test_iterative_fibres_link_prune_and_length():
    """One true fibre (z = 6 in the fit frame) given as three collinear segments with gaps, a decoy line where the
    images are empty, and a short piece: linking joins the three segments into one fibre, the short piece goes to the
    reservoir (< FIBRE_MIN_NM), the joint fit recovers the depth and pruning removes the decoy (BIC penalty)."""
    import torch
    from hydrosim import config as C
    from hydrosim.printing import fibres_iter as FI
    from hydrosim.recon import model as M, renderer as RD, renderer_sparse as SP
    rng = np.random.default_rng(11)
    shape = (240, 240)
    px = C.RECON_PIXEL_NM
    noise = RD.Noise(9e5, 142.0)
    true_line = [[-0.5, 100.0], [239.5, 120.0]]
    si = _sparse_image(shape, [true_line], noise=noise)
    g_s = {"A0": 30000.0, "sigma0": 4.2, "k": 0.0}
    mu_b = _render_sparse(si, [[6.0] * si.rods[0].n_knots], 3000.0)
    mu_s = _render_sparse(si, [[6.0 / 1.5] * si.rods[0].n_knots], 6000.0, g=g_s)
    img_b = np.maximum(mu_b + rng.normal(size=shape) * np.sqrt(noise.var(mu_b)), 0)
    img_s = np.maximum(mu_s + rng.normal(size=shape) * np.sqrt(noise.var(mu_s)), 0)
    xs = np.linspace(-0.5, 239.5, 400)
    ys = 100.0 + (xs + 0.5) / 240.0 * 20.0
    seg = lambda a, b: {"xy_px": np.column_stack([xs[a:b], ys[a:b]]), "z": np.full(b - a, 6.0)}
    units = [seg(0, 120), seg(135, 260), seg(275, 400),
             {"xy_px": np.column_stack([np.full(200, 60.0), np.linspace(20, 220, 200)]), "z": np.full(200, 6.0)},   # decoy
             {"xy_px": np.column_stack([np.full(40, 200.0), np.linspace(180, 220, 40)]), "z": np.full(40, 6.0)}]   # short
    chains, _ = FI.chain_units(units, (2.0, 0.7, 5.0))
    lengths = sorted(FI.length_nm(c["xy_px"], px) for c in chains)
    long_ = [c for c in chains if FI.length_nm(c["xy_px"], px) >= C.FIBRE_MIN_NM]
    print(f"\nchains {len(chains)} with lengths {[round(v) for v in lengths]} nm; {len(long_)} >= {C.FIBRE_MIN_NM:g} nm")
    assert len(chains) == 3 and len(long_) == 2
    rods, k0 = FI.build_fibre_rods(long_, shape, px)
    si_b = SP.SparseImage(img_b, rods, noise)
    state = {"gu_b": M.unconstrained("lin", _G_FULL, B.DEVICE), "gu_s": M.unconstrained("lin", g_s, B.DEVICE),
             "bg_b": torch.full(si_b.bg_shape, 3000.0, dtype=B.DT, device=B.DEVICE),
             "bg_s": torch.full(si_b.bg_shape, 6000.0, dtype=B.DT, device=B.DEVICE), "q": 1.5}
    fit = FI.make_fit(img_b, img_s, noise, noise, rods, k0, state)
    fit.fit_globals = False
    fit.g_b = {k: torch.tensor(v, dtype=B.DT, device=B.DEVICE) for k, v in _G_FULL.items()}
    fit.g_s = {k: torch.tensor(v, dtype=B.DT, device=B.DEVICE) for k, v in g_s.items()}
    fit.vis = True                # real setting: hiding a fibre (depth below the visible limit) removes it completely
    fit.optimise(max_iter=300, log=lambda *a: None)
    m = FI.metrics(fit, rods, px)
    keep, dF, pen = FI.prune(fit, rods, m["n_bins"], log=lambda *a: None)
    true_k = int(np.argmax([r.length_nm for r in rods]))
    z = rods[true_k].basis_line @ fit.knots[true_k, :rods[true_k].n_knots].cpu().numpy()
    print(f"fibre depth {np.median(z):.2f} (true 6); dF {np.round(dF).tolist()} vs penalty {np.round(pen).tolist()}; keep {keep.tolist()}")
    assert keep[true_k] and keep.sum() == 1
    assert abs(np.median(z) - 6.0) < 0.8


def test_fibre_tails_and_fixed_residual_measure():
    """extend_to_min: a 30 nm piece in the middle becomes a straight 70 nm fibre, symmetric, the prolongations reach
    z_deep at their ends; a piece at the left border is prolonged only to the right and the missing part counts as
    outside the image. fixed_mask: band of 2 x RECON_PROFILE_HALF_NM around a line. residual_stats: pure Poisson-like
    noise with the noise model gives chi2 per pixel 1, the noise-free image NCC 1."""
    from hydrosim import config as C
    from hydrosim.printing import fibres_iter as FI
    from hydrosim.recon import data, renderer as RD
    px = C.RECON_PIXEL_NM
    shape = (400, 400)
    n = int(round(30 / px / 0.5)) + 1
    mid = {"xy_px": np.column_stack([np.linspace(200 - 15 / px, 200 + 15 / px, n), np.full(n, 200.0)]), "z": np.full(n, 10.0)}
    e = FI.extend_to_min(mid, px, 70.0, shape, z_deep=40.0)
    L = FI.length_nm(e["xy_px"], px)
    print(f"\nmiddle: drawn {L:.2f} nm, assumed {e['assumed_nm']:.2f} nm, end depths {e['z'][0]:.2f} / {e['z'][-1]:.2f}, "
          f"x range {e['xy_px'][:, 0].min():.1f}-{e['xy_px'][:, 0].max():.1f}, y spread {np.ptp(e['xy_px'][:, 1]):.2e}")
    assert abs(L - 70.0) < 0.6 and abs(e["assumed_nm"] - 70.0) < 0.6
    assert abs(e["z"][0] - 40.0) < 1e-6 and abs(e["z"][-1] - 40.0) < 1e-6 and np.ptp(e["xy_px"][:, 1]) < 1e-9
    assert abs((200 - e["xy_px"][:, 0].min()) - (e["xy_px"][:, 0].max() - 200)) < 1.0
    x0 = C.RECON_BORDER_PX
    edge = {"xy_px": np.column_stack([np.linspace(x0, x0 + 30 / px, n), np.full(n, 200.0)]), "z": np.full(n, 10.0)}
    e2 = FI.extend_to_min(edge, px, 70.0, shape, z_deep=40.0)
    L2 = FI.length_nm(e2["xy_px"], px)
    print(f"border: drawn {L2:.2f} nm (expected 50), assumed {e2['assumed_nm']:.2f} nm, x min {e2['xy_px'][:, 0].min():.2f}")
    assert abs(L2 - 50.0) < 0.6 and abs(e2["assumed_nm"] - 70.0) < 0.6 and e2["xy_px"][:, 0].min() >= x0 - 1e-6
    long_ = {"xy_px": np.column_stack([np.linspace(50, 350, 600), np.full(600, 200.0)]), "z": np.full(600, 10.0)}
    assert FI.extend_to_min(long_, px, 70.0, shape, 40.0)["xy_px"].shape == (600, 2)
    r = data.build_rod(0, 0, np.array([[100.0, 200.0], [300.0, 200.0]]), shape, px, window_nm=C.RECON_FULL_ENTRY_NM)
    m = FI.fixed_mask([r], shape)
    expect = 200 * (2 * C.RECON_PROFILE_HALF_NM / px)
    print(f"fixed mask {m.sum()} px, band estimate {expect:.0f} px")
    assert expect * 0.97 < m.sum() < expect * 1.03
    rng = np.random.default_rng(5)
    noise = RD.Noise(9e5, 142.0)
    mu = np.full(shape, 20000.0) + 5000.0 * np.sin(np.arange(400) / 30.0)[None, :]
    img = mu + rng.normal(size=shape) * np.sqrt(noise.var(mu))
    st, res = FI.residual_stats(img, mu, noise, {"all": np.ones(shape, bool)})
    st0, _ = FI.residual_stats(mu, mu, noise, {"all": np.ones(shape, bool)})
    print(f"noise only: chi2/px {st['all']['chi2_px']:.4f}, NCC {st['all']['ncc']:.4f}; noise-free NCC {st0['all']['ncc']:.6f}")
    assert abs(st["all"]["chi2_px"] - 1.0) < 0.02 and abs(st0["all"]["ncc"] - 1.0) < 1e-9 and st0["all"]["chi2_px"] == 0.0


def test_clip_lines_to_window():
    """clip_lines: a straight line through the window is cut at the window edges (coordinates shifted, depth kept);
    a polyline that leaves and re-enters gives two pieces; a piece shorter than min_nm is dropped."""
    from hydrosim.printing.joint import clip_lines
    x = np.linspace(-10, 110, 241)
    straight = np.column_stack([x, np.full_like(x, 50.0)])
    zs = np.linspace(0, 12, 241)
    t = np.linspace(0, 1, 401)
    u = np.column_stack([20 + 60 * t, 50 - 80 * np.sin(np.pi * t)])          # leaves the window at the top, comes back
    zu = np.full(len(t), 7.0)
    short = np.column_stack([np.linspace(98, 101, 7), np.full(7, 20.0)])     # 1 px inside
    win = (10, 110, 0, 100)                                                  # y0, y1, x0, x1
    out = clip_lines([straight, u, short], [zs, zu, np.zeros(7)], win, px_nm=1.0, min_nm=5.0)
    print(f"\npieces: {[(k, len(p), round(float(p[0, 0]), 2), round(float(p[-1, 0]), 2)) for k, p, _ in out]}")
    assert [k for k, _, _ in out] == [0, 1, 1]
    k, p, z = out[0]
    assert abs(p[0, 0] - 0.0) < 1e-9 and abs(p[-1, 0] - 99.0) < 1e-9 and np.allclose(p[:, 1], 40.0)
    assert np.allclose(z, np.interp(p[:, 0], x, zs))
    for _, p, z in out[1:]:
        assert (p[:, 1] >= 0).all() and (p[:, 1] <= 99).all() and np.allclose(z, 7.0)


def test_printmodel_tube_volume_groups_pillars_and_closed_mesh():
    """printmodel: (1) a straight tube r = 1 mm, length 20 mm, has volume pi r^2 L (+ two half-sphere caps) within 3 %,
    its axis lies at F = -r; (2) a fibre lying on the plate and one crossing it above form one grounded group, a third
    fibre floats and is the only group that needs a pillar, placed at its lowest point; (3) plate + fibres + pillar give
    one connected solid and a closed marching-cubes surface (no open edges)."""
    import cc3d
    import pyvista as pv
    from hydrosim.printing import printmodel as PM
    g = PM.Grid((-3, -3, -3), (23, 3, 3), 0.1)
    F = PM.tubes_sdf(g, [np.array([[0, 0, 0], [20, 0, 0.0]])], 1.0)
    vol = float((F < 0).sum()) * g.h ** 3
    expect = np.pi * 20 + 4 / 3 * np.pi
    i0 = [int(np.argmin(np.abs(a))) for a in g.axes]
    print(f"\ntube volume {vol:.2f} mm^3 (expected {expect:.2f}), F on axis {F[100 + 30, i0[1], i0[2]]:.3f}")
    assert abs(vol / expect - 1) < 0.03 and abs(F[130, i0[1], i0[2]] + 1.0) < 0.02
    r = 0.8
    lines = [np.array([[2, 5, 0.4], [18, 5, 0.4]]),                 # on the plate (sunk 0.4 mm > overlap)
             np.array([[10, 1, 1.5], [10, 9, 1.5]]),                # crosses the first one above it
             np.array([[3, 9, 6.0], [8, 9, 4.0]])]                  # floats, lowest point at x = 8
    lab, grounded, lowest = PM.fibre_groups(lines, r, 0.0, 0.3)
    print(f"groups {lab.tolist()}, grounded {grounded.tolist()}, lowest of the floating one {lowest[lab[2]].round(2).tolist()}")
    assert lab[0] == lab[1] != lab[2] and grounded[lab[0]] and not grounded[lab[2]]
    assert np.allclose(lowest[lab[2]], [8, 9, 4.0], atol=0.1)
    dz = PM.sink_for_groups([5.0, 1.0, 3.0, 2.0], 2, -1.0, 0.8, 0.3)   # the two lowest groups (1, 2) must stand
    stand = np.array([5.0, 1.0, 3.0, 2.0]) - dz <= -1.0 + 0.8 - 0.3
    print(f"sink {dz:.2f} mm -> standing {stand.tolist()}")
    assert stand.sum() == 2 and stand[1] and stand[3] and PM.sink_for_groups([-5.0], 1, -1.0, 0.8, 0.3) == 0.0
    g = PM.Grid((-1, -1, -2.5), (21, 11, 7), 0.15)
    F = PM.box_sdf(g, (0, 0, -2), (20, 10, 0))
    F = np.minimum(F, PM.tubes_sdf(g, lines, r))
    lx, ly, lz = lowest[lab[2]]
    Fs = PM.stamp_cylinder(F.copy(), g, (lx, ly), r, -1.0, lz)     # local version must give the same solid
    F = np.minimum(F, PM.cylinder_sdf(g, (lx, ly), r, -1.0, lz))
    assert np.array_equal(Fs < 0, F < 0)
    solid = F < 0
    ncomp = int(cc3d.connected_components(solid, connectivity=26).max())
    v, f = PM.surface(F, g)
    mesh = pv.PolyData(v, np.column_stack([np.full(len(f), 3), f]).ravel())
    print(f"components {ncomp}, triangles {len(f)}, open edges {mesh.n_open_edges}")
    assert ncomp == 1 and mesh.n_open_edges == 0
    g2 = PM.Grid((-1, -1, -3), (21, 11, 2), 0.2)                     # box faces exactly on grid points (F = 0 there)
    F2 = np.minimum(PM.box_sdf(g2, (0, 0, -2), (20, 10, 0)), PM.tubes_sdf(g2, lines[:2], r))
    v2, f2 = PM.weld(*PM.surface(F2, g2))
    m2 = pv.PolyData(v2, np.column_stack([np.full(len(f2), 3), f2]).ravel())
    assert m2.decimate(0.5).n_open_edges == 0                          # welded mesh is all triangles, decimation keeps it closed
    g3 = PM.Grid((-6, -6, -6), (6, 6, 6), 0.2)                        # hollow ball: shell 3..4 mm -> one cavity, filled
    X, Y, Z = np.meshgrid(*g3.axes, indexing="ij")
    F3 = (np.abs(np.sqrt(X ** 2 + Y ** 2 + Z ** 2) - 3.5) - 0.5).astype(np.float32)
    n_cav = PM.fill_cavities(F3, g3.h)
    v3, f3 = PM.weld(*PM.surface(F3, g3))
    shells = pv.PolyData(v3, np.column_stack([np.full(len(f3), 3), f3]).ravel()).connectivity().point_data["RegionId"].max() + 1
    print(f"hollow ball: {n_cav} cavity filled, {shells} shell(s)")
    assert n_cav == 1 and shells == 1
    print(f"grid on the faces: open edges {m2.n_open_edges}")
    assert m2.n_open_edges == 0


def test_pore_network_two_spheres_and_neck():
    """geometry.pore_network: two overlapping spherical pores (diameter 16 at x = -7, diameter 12 at x = 6) inside a solid
    block give 2 pores of 16 and 12 and 1 throat equal to the neck circle, 2 sqrt(64 - (7 + 15/26)^2) = 5.13 (within two
    grid steps); when the box is cut through the second sphere, that pore touches the border and is left out with its
    throat."""
    from scipy import ndimage as ndi
    from hydrosim import geometry as G
    h = 0.25
    ax = np.arange(-20, 20 + h / 2, h)
    X, Y, Z = np.meshgrid(ax, ax, ax, indexing="ij")
    pore = (((X + 7) ** 2 + Y ** 2 + Z ** 2) <= 8 ** 2) | (((X - 6) ** 2 + Y ** 2 + Z ** 2) <= 6 ** 2)
    neck = 2 * np.sqrt(64 - (7 + 15 / 26) ** 2)
    res = G.pore_network(ndi.distance_transform_edt(pore) * h, h)
    print(f"\npores {np.round(np.sort(res['pore_d']), 2).tolist()}, throats {np.round(res['throat_d'], 2).tolist()} (neck {neck:.2f})")
    assert res["n_pores"] == 2 and res["n_throats"] == 1
    assert np.allclose(np.sort(res["pore_d"]), [12, 16], atol=2 * h) and abs(res["throat_d"][0] - neck) < 2 * h
    cut = ax <= 8.0                                                    # box ends inside the second sphere
    res2 = G.pore_network(ndi.distance_transform_edt(pore[cut]) * h, h)
    print(f"cut box: pores {np.round(np.sort(res2['pore_d']), 2).tolist()}, throats {res2['n_throats']}")
    assert res2["n_pores"] == 1 and res2["n_throats"] == 0 and abs(res2["pore_d"][0] - 16) < 2 * h


def test_interactive_fibril_length_depth_scale_and_pores():
    """Post-processing of a reconstruction (recon/interactive.py), 1 nm pixels: two collinear rods (100 px each, gap
    15 px, same depth) and a perpendicular one. Link 0 -> 3 fibrils; link 20 nm -> the collinear pair is one fibril of
    exactly 100 + 15 + 100 nm (gap bridged); with a maximum length of 150 nm it is split again into 100 + 100 nm. Depth
    and D_vis scale with d / 9 nm x z_factor. Pores of a window without fibrils: an empty slab from -r to D_vis x
    factor, so the largest sphere is D_vis x factor + d / 2; with unit scale k (Lyo profile, everything k times larger)
    every pore length is exactly k times the model-unit result."""
    from hydrosim.recon import interactive as IA
    lines = [np.array([[0, 50], [100, 50]], float), np.array([[115, 50], [215, 50]], float),
             np.array([[107, 60], [107, 150]], float)]
    rec = IA.Recon(lines, [np.full(2, 30.0), np.full(2, 30.0), np.full(2, 30.0)], (600, 600), 1.0, 60.0)
    n0 = len(IA.fibrils(rec, 0.0))
    fib = IA.fibrils(rec, 20.0)
    f = IA.depth_factor(18.0, 1.5)
    pl, L = IA.polylines(rec, fib, f)
    joined = [l for l, fb in zip(L, fib) if len(fb) == 2]
    print(f"\ninteractive: link 0 -> {n0} fibrils, link 20 nm -> {len(fib)}, joined length {joined} (exact 215), "
          f"depth factor {f:.2f} (exact 3), depths {sorted({float(p[0, 2]) for p in pl})} (exact 90)")
    assert n0 == 3 and len(fib) == 2 and len(joined) == 1 and abs(joined[0] - 215.0) < 1e-9
    assert abs(f - 3.0) < 1e-12 and all(np.allclose(p[:, 2], 90.0) for p in pl)
    far = IA.Recon([np.array([[0, 5], [40, 5]], float)], [np.full(2, 10.0)], (600, 600), 1.0, 20.0)
    r = IA.pores(far, IA.polylines(far, IA.fibrils(far, 0.0), 1.5)[0], 1.5, 6.0, window_nm=120.0)
    exact = 20.0 * 1.5 + 3.0
    print(f"empty window: largest sphere {r['largest_sphere_nm']:.2f} nm (exact {exact:.2f}), lines {r['n_lines']}")
    assert r["n_lines"] == 0 and abs(r["largest_sphere_nm"] - exact) <= 2.0
    _, Ls = IA.polylines(rec, fib, f, max_len_nm=150.0)
    print(f"maximum 150 nm: lengths {sorted(np.round(Ls, 6).tolist())} (exact 90, 100, 100)")
    assert np.allclose(sorted(Ls), [90.0, 100.0, 100.0])
    k = 100.0
    big = IA.Recon([np.array([[0, 5], [40, 5]], float)], [np.full(2, 10.0 * k)], (600, 600), k, 20.0 * k, unit_scale=k)
    rk = IA.pores(big, IA.polylines(big, IA.fibrils(big, 0.0), 1.5)[0], 1.5, 6.0 * k, window_nm=120.0)
    print(f"unit scale {k:g}: largest sphere {rk['largest_sphere_nm']:.1f} nm (exact {k * r['largest_sphere_nm']:.1f})")
    assert abs(rk["largest_sphere_nm"] - k * r["largest_sphere_nm"]) < 1e-6 and abs(rk["lt_mean_nm"] - k * r["lt_mean_nm"]) < 1e-3


def test_tiff_pixel_size_without_fei(tmp_path):
    """Pixel size of non-FEI TIFFs (recon/pipeline.load_image): resolution tags in px/cm (as the ImageJ cutouts) ->
    1e7 / res nm; ImageJ unit micron -> 1000 / res nm; inch (screen DPI) is no calibration -> ValueError unless the
    pixel size is given."""
    import tifffile
    from hydrosim.recon import pipeline
    a = np.zeros((20, 30), np.uint16)
    tifffile.imwrite(tmp_path / "cm.tif", a, resolution=(55598.489, 55598.489), resolutionunit="CENTIMETER")
    tifffile.imwrite(tmp_path / "um.tif", a, imagej=True, resolution=(1 / 0.18, 1 / 0.18), metadata={"unit": "micron"})
    tifffile.imwrite(tmp_path / "dpi.tif", a, resolution=(192.0, 192.0), resolutionunit="INCH")
    p_cm = pipeline.load_image(tmp_path / "cm.tif")[1]["pixel_nm"]
    p_um = pipeline.load_image(tmp_path / "um.tif")[1]["pixel_nm"]
    print(f"\nTIFF pixel size: cm tags {p_cm:.3f} nm (exact {1e7 / 55598.489:.3f}), ImageJ micron {p_um:.3f} nm (exact 180)")
    assert abs(p_cm - 1e7 / 55598.489) < 1e-3 and abs(p_um - 180.0) < 1e-3
    with pytest.raises(ValueError):
        pipeline.load_image(tmp_path / "dpi.tif")
    assert pipeline.load_image(tmp_path / "dpi.tif", pixel_nm=2.5)[1]["pixel_nm"] == 2.5


def test_apartment_field_doors_and_winding():
    """Dummy apartment (hydrosim/apartment.py), lengths in cm: two rooms side by side on a 400 x 400 torus, one door in the
    middle wall and one across the periodic border (both normal to x). Known answers: F at a voxel centre = distance to the
    nearest wall / floor / ceiling surface; throat in x = door width (86 cm, within one grid step); y and z never span (no
    door normal to y, closed slab); the door graph winds only in x (not a 2D percolating floor); a generated plan has all
    clear room areas inside the bounds and winds in x and y."""
    from hydrosim import apartment as ap
    h = 2.0
    plan = ap.Plan(400.0, 12.0, [(0.0, 200.0, 0.0, 400.0), (200.0, 400.0, 0.0, 400.0)])
    plan.doors = [(0, 1, 0, 200.0, 100.0, 186.0, (0, 0)), (1, 0, 0, 400.0, 200.0, 286.0, (1, 0))]
    pore = ap.voxels(plan, h, 260.0, 200.0, 20.0)
    F = ap.distance_field(pore, h, 140)
    # voxel (50, 100, 65): centre (101, 201, 131); room 0 clear x 6..194, y 6..394, z 0..260
    exact = min(101 - 6, 194 - 101, 201 - 6, 394 - 201, 131, 260 - 131)
    th = 2 * geometry.throat_radius(F, tol=0.05)
    w = ap._windings(2, plan.doors)
    print(f"\napartment: F at room centre {F[50, 100, 65]:.2f} cm (exact {exact}), throat x {th[0]:.1f} cm (door 86), "
          f"y {th[1]}, z {th[2]}; windings {w}")
    assert abs(F[50, 100, 65] - exact) < 1e-4
    assert 86.0 - h - 0.1 <= th[0] <= 86.0 + 0.1
    assert np.isnan(th[1]) and np.isnan(th[2])
    assert w and all(v[1] == 0 for v in w) and not ap._percolates(2, plan.doors)
    p = ap.make_plan(1200.0, 12.0, 3e4, 17e4, 150.0, 86.0, 16.0, 0.75, 0.3, h, 5)
    a = p.areas_m2()
    print(f"  generated plan: {len(p.rooms)} rooms, clear area {a.min():.2f}-{a.max():.2f} m^2, {len(p.doors)} doors")
    assert a.min() >= 3.0 - 1e-9 and a.max() <= 17.0 + 1e-9
    assert abs(sum((r[1] - r[0]) * (r[3] - r[2]) for r in p.rooms) - 1200.0 ** 2) < 1e-6
    assert ap._percolates(len(p.rooms), p.doors)


def test_apartment_bd_slit_two_thirds():
    """BD (diffusion.simulate, unit-free) with the apartment step of 10 cm between floor and ceiling (260 cm room, 20 cm slab,
    z periodic through the slab, no walls): with the path check the long-time D_eff / D0 of the 3D MSD is 2/3 (x, y free,
    z bounded: per-axis slope 0); without it the 10 cm steps tunnel through the slab (z slope > 0), which is why the
    apartment runs with path_check."""
    from hydrosim import apartment as ap
    h = 2.0
    pore = np.zeros((200, 200, 140), bool)
    pore[:, :, :130] = True
    F = ap.distance_field(pore, h, 80)
    out = {}
    for pc in (0.0, 0.5 * h):
        res = diffusion.simulate(F, h, (400.0, 400.0, 280.0), 1.0, n_particles=4096, total_steps=200_000, sigma=10.0, seed=3,
                                 path_check=pc)
        out[pc] = diffusion.d_eff_ratio(res), per_axis_ratio(res)[0]
        print(f"\napartment slit, path check {pc} cm: D/D0 {out[pc][0][0]:.4f} ± {out[pc][0][1]:.4f} (exact 0.6667), "
              f"per axis {np.round(out[pc][1], 3)}")
    (r, e), ax = out[0.5 * h]
    assert abs(r - 2 / 3) < max(0.02, 3 * e) and abs(ax[2]) < 0.01
    assert out[0.0][1][2] > 0.1


def test_expand_junctions_crossing_and_parallel_run():
    """expand.find_junctions: two straight chains crossing at right angles with axes 9 nm apart give exactly one junction of
    degree 4 (both pass through); two parallel chains 9 nm apart over 100 nm give one junction per contact zone (2 x 13.5 nm along
    both chains, zone 14 beads = 28 nm): 3-4 junctions."""
    from hydrosim import expand as E
    x = np.linspace(-50, 50, 51)
    a = np.column_stack([x, 0 * x, 0 * x])
    b = np.column_stack([0 * x, x, 0 * x + 9.0])
    G = E.build([a, b], [4.5, 4.5], 13.5, step=2.0, bounds=((-60, 60), (-60, 60), (-20, 20)), anchor_margin=1.0)
    lab, deg = E.junction_nodes(G)
    print(f"\ncrossing: {len(G.junctions)} junction(s), degree {deg.tolist()} (exact 1, [4])")
    assert len(G.junctions) == 1 and deg.tolist() == [4]
    c = np.column_stack([x, 0 * x + 9.0, 0 * x])
    G2 = E.build([a, c], [4.5, 4.5], 13.5, step=2.0, bounds=((-60, 60), (-60, 60), (-20, 20)), anchor_margin=1.0)
    print(f"parallel run 100 nm: {len(G2.junctions)} junctions (expected 3-4)")
    assert 3 <= len(G2.junctions) <= 4


def test_expand_chain_slack_then_uniform_stretch():
    """expand.expand with only the length term on a planar zigzag chain (contour L, end-to-end R0 = 100 nm) whose two end beads are
    anchors: up to lambda = L / R0 the chain unfolds without strain; beyond it the minimum is the straight chain with the uniform
    strain lambda R0 / L - 1 (exact)."""
    from hydrosim import expand as E
    xs = np.arange(0, 101, 10.0)
    zig = np.column_stack([xs, np.where(np.arange(len(xs)) % 2 == 0, 0.0, 8.0), 0 * xs])
    zig[-1, 1] = 0.0
    G = E.build([zig], [4.5], 13.5, step=2.0, bounds=((-1e3, 1e3),) * 3, anchor_margin=0.0)
    G.anchors[:] = False
    G.anchors[[0, -1]] = True
    G.centre = np.array([50.0, 0.0, 0.0])
    L = np.linalg.norm(np.diff(G.X0, axis=0), axis=1).sum()
    R0 = np.linalg.norm(G.X0[-1] - G.X0[0])
    w = {"length": 1.0, "curvature": 0.0, "junction_distance": 0.0, "contact": 0.0}
    lam1, lam2 = 0.5 * (1 + L / R0), 1.2 * L / R0
    res = E.expand(G, [lam1, lam2], w, device="cpu", step=0.02)
    s1 = res[round(lam1, 6)][1]["length_strain_rms"]
    s2 = res[round(lam2, 6)][1]["length_strain_rms"]
    print(f"\nzigzag L/R0 = {L / R0:.3f}: strain rms at lambda {lam1:.3f} = {s1:.2e} (exact 0), at {lam2:.3f} = {s2:.4f} "
          f"(exact {lam2 * R0 / L - 1:.4f})")
    assert s1 < 2e-3 and abs(s2 - (lam2 * R0 / L - 1)) < 2e-3


def test_expand_free_chains_periodic_volume_fraction():
    """Periodic box without junctions: every chain can keep its shape, so all residuals go to zero and the volume fraction falls
    exactly as phi0 / lambda^3."""
    from hydrosim import expand as E
    rng = np.random.default_rng(4)
    curves = []
    for k in range(4):
        s = np.linspace(0, 1, 40)[:, None]
        p0 = np.array([10.0 + 25 * k, 10.0, 10.0])
        curves.append(p0 + s * np.array([0, 60.0, 40.0]) + 3 * np.sin(6 * s) * np.array([1.0, 0, 0]) + rng.normal(0, 0.2, (40, 3)))
    G = E.build(curves, [2.0] * 4, 6.0, step=2.0, box=(100.0, 100.0, 100.0))
    assert len(G.junctions) == 0
    lam = 1.5
    _, m = E.expand(G, [lam], {"length": 1.0, "curvature": 1.0, "junction_distance": 1.0, "contact": 100.0}, device="cpu")[lam]
    print(f"\nfree chains, lambda {lam}: strain rms {m['length_strain_rms']:.1e}, curvature rel rms {m['curvature_rel_rms']:.1e}, "
          f"phi / phi0 {m['phi'] / m['phi0']:.5f} (exact {lam ** -3:.5f})")
    assert m["length_strain_rms"] < 1e-4 and m["curvature_rel_rms"] < 1e-3
    assert abs(m["phi"] / m["phi0"] - lam ** -3) < 1e-4 * lam ** -3


def test_expand_z_tilted_chain_contact_kept_and_lambda_for_phi():
    """Expansion along z only. (1) A tilted chain A (x 0..100, z 0..50) crossed by a flat chain B lying 9 nm above it at x = 50
    (one contact): with lambda_z = 2 every bond of A can take its doubled z increment while B moves up as a whole, so A ends at
    z extent 100 nm (3D length sqrt(100^2 + 100^2)), B stays flat and the contact keeps its offset of 9 nm; x and y are untouched.
    (2) Flat chains in a periodic box (no z increments): the contour does not change, so phi = phi0 / lambda_z and
    lambda_z_for_phi(phi0 / 3) = 3."""
    from hydrosim import expand as E
    s = np.linspace(0, 1, 51)[:, None]
    A = s * np.array([100.0, 0.0, 50.0])
    B = np.array([50.0, -40.0, 34.0]) + s * np.array([0.0, 80.0, 0.0])
    G = E.build([A, B], [2.0, 2.0], 13.5, step=2.0, bounds=((-10, 110), (-50, 50), (-10, 60)), anchor_margin=0.0)
    assert len(G.junctions) == 1
    T = E.topology(G)
    X = E.expand_z(G, 2.0, T)
    a, b = G.junctions[0]
    zA = X[G.starts[0]:G.starts[1], 2]
    zB = X[G.starts[1]:G.starts[2], 2]
    L_A = np.linalg.norm(np.diff(X[G.starts[0]:G.starts[1]], axis=0), axis=1).sum()
    print(f"\nz expansion 2x: A z extent {np.ptp(zA):.4f} (exact 100), A length {L_A:.4f} (exact {np.hypot(100, 100):.4f}), "
          f"B z spread {np.ptp(zB):.2e}, contact dz {X[b, 2] - X[a, 2]:.4f} (was {G.X0[b, 2] - G.X0[a, 2]:.4f})")
    assert np.allclose(X[:, :2], G.X0[:, :2])
    assert abs(np.ptp(zA) - 100.0) < 1e-3 and abs(L_A - np.hypot(100, 100)) < 1e-3 and np.ptp(zB) < 1e-3
    assert abs((X[b, 2] - X[a, 2]) - (G.X0[b, 2] - G.X0[a, 2])) < 1e-3
    flat = [np.array([5.0, 10.0 + 20 * k, 20.0 + 15 * k]) + s * np.array([80.0, 0, 0]) for k in range(4)]
    Gp = E.build(flat, [2.0] * 4, 6.0, step=2.0, box=(100.0, 100.0, 100.0))
    phi0 = E.volume_fraction_z(Gp, Gp.X0, 1.0)
    m = E.metrics_z(Gp, E.topology(Gp), E.expand_z(Gp, 3.0), 3.0)
    lz = E.lambda_z_for_phi(Gp, phi0 / 3)
    print(f"flat chains: phi / phi0 at 3x {m['phi'] / phi0:.6f} (exact 1/3), lambda_z for phi0/3 {lz:.4f} (exact 3)")
    assert abs(m["phi"] / phi0 - 1 / 3) < 1e-6 and abs(lz - 3.0) < 1e-3 and abs(m["contour_change"]) < 1e-9


def test_expand_jacobian_against_finite_differences():
    """The analytic sparse Jacobian of expand (length, three curvature scales, junction distances, contacts across the periodic box)
    equals central finite differences of the residual vector."""
    from hydrosim import expand as E
    rng = np.random.default_rng(7)
    curves = [np.cumsum(rng.normal(0, 1.5, (25, 3)), axis=0) + rng.uniform(0, 30, 3) for _ in range(5)]
    G = E.build(curves, [2.0] * 5, 8.0, step=2.0, box=(40.0, 40.0, 40.0), scales_nm=(2.0, 4.0, 8.0))
    T = E.topology(G)
    assert len(G.junctions) > 0 and len(T["jd"]) > 0
    w = {"length": 1.0, "curvature": 1.0, "junction_distance": 1.0, "contact": 10.0}
    lam = 1.3
    X = G.X0 * lam + rng.normal(0, 0.3, G.X0.shape)
    wf = E._weights(T, w)
    Jn = E._jacobian(E._parts(X, T, G, lam), T, G, wf, len(X)).toarray()
    f = lambda Y: E._residual_vector(E._parts(Y, T, G, lam), wf)
    Jfd = np.zeros_like(Jn)
    h = 1e-6
    for j in range(X.size):
        Xp, Xm = X.copy().ravel(), X.copy().ravel()
        Xp[j] += h
        Xm[j] -= h
        Jfd[:, j] = (f(Xp.reshape(-1, 3)) - f(Xm.reshape(-1, 3))) / (2 * h)
    err = np.abs(Jn - Jfd).max() / np.abs(Jfd).max()
    p = E._parts(X, T, G, lam)
    r = E._residual_vector(p, wf)
    gerr = np.abs(E._gradient(p, T, G, wf, r, len(X)).ravel() - 2 * Jn.T @ r).max() / np.abs(2 * Jn.T @ r).max()
    print(f"\nexpand Jacobian: {Jn.shape}, max relative deviation from finite differences {err:.1e}; gradient vs 2 J^T r {gerr:.1e}")
    assert err < 1e-5 and gerr < 1e-10


def _stroke_image(lines, amps, shape, px, sigma_nm, bg, noise_ab, seed):
    """Additive Gaussian strokes (sd sigma_nm) around dense polylines (x, y px) + background + detector noise var = a + b I."""
    from scipy.spatial import cKDTree
    jj, ii = np.mgrid[0:shape[0], 0:shape[1]]
    P = np.column_stack([ii.ravel(), jj.ravel()]).astype(float)
    img = np.full(P.shape[0], float(bg))
    for ln, A in zip(lines, amps):
        d = cKDTree(ln).query(P)[0] * px
        img += A * np.exp(-0.5 * (d / sigma_nm) ** 2)
    rng = np.random.default_rng(seed)
    img += rng.normal(size=img.shape) * np.sqrt(noise_ab[0] + noise_ab[1] * img)
    return np.clip(img, 0, None).reshape(shape)


def test_fit_position_two_crossing_rods_displaced():
    """position.fit_position on two crossing synthetic fibrils (additive Gaussian strokes sd 4.9 nm, pixel 0.54 nm, noise of
    image 013; bright curved one, dim straight one): start lines displaced by +3.0 and -2.5 nm along their normals come back
    to the true axes, the width is recovered and chi2 per pixel falls to ~1."""
    from scipy.spatial import cKDTree
    from hydrosim.recon import position as PS
    from hydrosim.recon.data import resample
    px, sig, ab = 0.54, 4.9, (9.1e5, 142.0)
    s = np.linspace(-30, 230, 2601)
    t1 = np.column_stack([s, 95 + 18 * np.sin(s / 80.0)])
    t2 = np.column_stack([60 + 0.45 * s, 200 - s])
    img = _stroke_image([t1, t2], [12000.0, 5000.0], (200, 200), px, sig, 800.0, ab, 3)
    var = ab[0] + ab[1] * np.clip(img, 0, None)
    start, rms0 = [], []
    for tr, off in ((t1, 3.0), (t2, -2.5)):
        ins = (tr[:, 0] > 6) & (tr[:, 0] < 193) & (tr[:, 1] > 6) & (tr[:, 1] < 193)
        start.append(PS.shift_line(tr[ins][::30], off / px))
    res = PS.fit_position(img, start, var, px)
    rms = lambda ln, tr: float(np.sqrt(np.mean((cKDTree(tr).query(resample(ln, 1.0)[6:-6])[0] * px) ** 2)))
    r0 = [rms(a, b) for a, b in zip(start, (t1, t2))]
    r1 = [rms(a, b) for a, b in zip(res["lines"], (t1, t2))]
    print(f"\nfit_position: shifts {res['shift_nm'][0]:+.2f} / {res['shift_nm'][1]:+.2f} nm (true -3.00 / +2.50); rms distance to the "
          f"true axes {r0[0]:.2f} / {r0[1]:.2f} -> {r1[0]:.2f} / {r1[1]:.2f} nm; sigma {res['sigma_nm']:.2f} nm (true 4.90, with the "
          f"displaced lines {res['sigma0_nm']:.2f}); chi2/px {res['chi2_before']:.2f} -> {res['chi2_after']:.2f}")
    assert abs(res["shift_nm"][0] + 3.0) < 0.3 and abs(res["shift_nm"][1] - 2.5) < 0.4
    assert max(r1) < 0.4 and abs(res["sigma_nm"] - sig) < 0.2
    assert res["chi2_after"] < 1.1 < res["chi2_before"]


def test_bright_bridge_links_only_under_a_brighter_fibril():
    """fibres_iter.bright_bridge with chain_units: two collinear dim fibrils (thin lines blurred with sd 4.9 nm) with a 12 nm gap are joined when a bright stroke
    crosses the gap (the fibril runs under it) and stay apart when the gap is dark; the acceptance alone is True / False."""
    from hydrosim import config as C
    from scipy import ndimage as ndi
    from hydrosim.printing import fibres_iter as FI
    px, sig, ab = C.RECON_PIXEL_NM, 4.9, (9.1e5, 142.0)
    g = 12.0 / px
    xa, xb = np.arange(20.0, 100.0, 0.25), np.arange(100.0 + g, 180.0 + g, 0.25)
    left, right = np.column_stack([xa, np.full_like(xa, 80.0)]), np.column_stack([xb, np.full_like(xb, 80.0)])
    xc = 100.0 + g / 2
    cross = np.column_stack([np.full(600, xc), np.linspace(5.0, 155.0, 600)])
    units = [{"xy_px": left, "z": np.full(len(left), 10.0)}, {"xy_px": right, "z": np.full(len(right), 10.0)}]
    link = (1.0, 0.8, 3.0)
    out = {}
    for name, lines, amps in (("covered", [left, right, cross], [5000.0, 5000.0, 15000.0]), ("dark", [left, right], [5000.0, 5000.0])):
        img = np.zeros((160, 220))                               # thin lines blurred with the apparent width: ends fade as in an image
        for ln, A in zip(lines, amps):
            m = np.zeros_like(img)
            m[np.round(ln[:, 1]).astype(int), np.round(ln[:, 0]).astype(int)] = 1.0
            b = ndi.gaussian_filter(m, sig / px)
            img += A * b / b.max()
        img = np.clip(800.0 + img + np.random.default_rng(5).normal(size=img.shape) * np.sqrt(ab[0] + ab[1] * (800.0 + img)), 0, None)
        acc = FI.bright_bridge(img, 0.9)
        chains, n = FI.chain_units(units, link, accept=acc)
        out[name] = (acc(left[-1], right[0]), n, len(chains))
    print(f"\nbright bridge, 12 nm gap: covered by a bright fibril -> accepted {out['covered'][0]}, {out['covered'][1]} link, "
          f"{out['covered'][2]} fibre; dark gap -> accepted {out['dark'][0]}, {out['dark'][1]} links, {out['dark'][2]} fibres")
    assert out["covered"] == (True, 1, 1) and out["dark"] == (False, 0, 2)


def test_sparse_renderer_step_recovers_width_and_brightness():
    """z_placement.FullFit with fit_knots=False and k_fixed (renderer step of the alternating calibration): with the true depths
    given and wrong start values of A0 and sigma0, the fit recovers both on noisy synthetic rods (law exp), leaves the
    depth knots untouched and keeps k at the fixed value."""
    import torch
    from hydrosim.recon import model as M, renderer_sparse as SP, renderer as RD
    rng = np.random.default_rng(8)
    shape = (220, 220)
    lines = [[[-0.5, 60.0], [219.5, 90.0]], [[100.0, -0.5], [120.0, 219.5]], [[20.0, 200.0], [200.0, 150.0]],
             [[10.0, 10.0], [80.0, 130.0]]]
    zs = [[0.0, 3.0], [6.0], [12.0], [20.0]]
    g_true = {"A0": 40000.0, "sigma0": 5.2, "k": 1e-6}
    noise = RD.Noise(9e5, 142.0)
    si = _sparse_image(shape, lines, noise=noise)
    kn = [list(np.linspace(z[0], z[-1], r.n_knots)) for z, r in zip(zs, si.rods)]
    mu = _render_sparse(si, kn, 3000.0, spec="exp", g=g_true)
    img = np.maximum(mu + rng.normal(size=shape) * np.sqrt(noise.var(mu)), 0)
    si = _sparse_image(shape, lines, image=img, noise=noise)
    knots = torch.zeros((si.R, 4), dtype=B.DT, device=B.DEVICE)
    for k, v in enumerate(kn):
        knots[k, :len(v)] = torch.as_tensor(v, dtype=B.DT)
    bg = torch.full(si.bg_shape, 3000.0, dtype=B.DT, device=B.DEVICE)
    gu = M.unconstrained("exp", {"A0": 25000.0, "sigma0": 3.0, "k": 0.3}, B.DEVICE)
    fit = ZP.FullFit(si, "exp", None, knots.clone(), bg, gu=gu, fit_globals=True, fit_knots=False, k_fixed=1e-6)
    fit.optimise(max_iter=300, log=lambda *a: None)
    g = {k: float(v) for k, v in fit.renderer(fit.gu).items()}
    print(f"\nsparse renderer step: A0 {g['A0']:.0f} (true 40000), sigma0 {g['sigma0']:.3f} nm (true 5.2), k {g['k']:.1e}; "
          f"knots changed by {float((fit.knots - knots).abs().max()):.1e}")
    assert abs(g["A0"] / 40000.0 - 1) < 0.02 and abs(g["sigma0"] - 5.2) < 0.08 and g["k"] == 1e-6
    assert float((fit.knots - knots).abs().max()) == 0.0


def test_transport_report_histogram_helpers():
    """Original report helpers: exact bin merging, density units and tail truncation."""
    from hydrosim.transport_analysis import density, rebin, kr
    hist = ([2., 6., 4., 4., 99.], [0., 1., 2., 3., 4., 5.])
    counts, edges = rebin(hist, 2)
    np.testing.assert_array_equal(counts, [8., 8.])
    np.testing.assert_array_equal(edges, [0., 2., 4.])
    x, y = density(hist, 2)
    np.testing.assert_array_equal(x, [1., 3.])
    np.testing.assert_array_equal(y, [0.25, 0.25])
    assert kr({"spt": {"35": {"K_ratio": 0.4}}}, "35") == 0.4
    assert kr({"spt": {"35": {}}}, "35") == 0.0


# ── SEM resolution series and periodic slab window (user, 2026-11-20, docs/task_sem_resolution_diffusion.md) ──

def _texture(shape, seed):
    """Synthetic SEM-like texture: smoothed noise plus bright random lines (fibril stand-ins)."""
    from scipy import ndimage
    rng = np.random.default_rng(seed)
    img = ndimage.gaussian_filter(rng.normal(size=shape), 6.0) * 30.0
    yy, xx = np.mgrid[0:shape[0], 0:shape[1]]
    for _ in range(120):
        x0, y0, ang = rng.uniform(0, shape[1]), rng.uniform(0, shape[0]), rng.uniform(0, np.pi)
        d = np.abs((xx - x0) * np.sin(ang) - (yy - y0) * np.cos(ang))
        img += 100.0 * np.exp(-0.5 * (d / 2.0) ** 2) * (np.hypot(xx - x0, yy - y0) < 80)
    return img


def test_registration_offset_and_pixel_centres():
    """A 1 nm/px crop of a world image found in the 3 nm/px resampled world: the coarse frame is shifted by 1 nm against the
    world (coarse pixel x samples world (x + 0.5) 3 - 0.5 = 3 x + 1), so the true map is o = (x0 - 1, y0 - 1), k = 1."""
    from hydrosim import registration as RG
    W = _texture((900, 900), 4)
    x0, y0 = 311, 187
    fine = W[y0:y0 + 240, x0:x0 + 360]
    coarse = RG.resample(W, 1 / 3)
    r = RG.locate(fine, 1.0, coarse, 3.0, highpass_nm=60.0, template_fraction=0.8)
    err = np.subtract(r["o_nm"], [x0 - 1, y0 - 1])
    print(f"\nregistration: o = {np.round(r['o_nm'], 3)} nm (true {x0 - 1}, {y0 - 1}), NCC {r['ncc']:.3f}, distinctness "
          f"{r['distinctness']:.1f}")
    assert np.abs(err).max() < 0.4 and r["distinctness"] > 2


def test_registration_recovers_calibration_scale():
    """Coarse image made with 2 % more magnification than its nominal pixel says: k = 1.02 is found among the searched scales."""
    from hydrosim import registration as RG
    W = _texture((900, 900), 5)
    fine = W[300:540, 250:610]
    coarse = RG.resample(W, 1.02 / 3)
    r = RG.locate(fine, 1.0, coarse, 3.0, highpass_nm=60.0, template_fraction=0.8,
                  scales=tuple(np.round(np.arange(-0.03, 0.0301, 0.005), 4)))
    print(f"\nregistration scale: k = {r['k']:.3f} (true 1.020), NCC {r['ncc']:.3f}")
    assert abs(r["k"] - 1.02) < 1e-9


def test_registration_compose_and_frame():
    """Two maps chained: p2 = o2 + k2 (o1 + k1 p0); to_frame of a linear ramp returns the ramp at the mapped coordinates."""
    from hydrosim import registration as RG
    (O1, K1), (O2, K2) = RG.compose([((10.0, 5.0), 1.01), ((-3.0, 40.0), 0.99)])[1:]
    assert np.allclose(O2, np.array([-3.0, 40.0]) + 0.99 * np.array([10.0, 5.0])) and abs(K2 - 0.99 * 1.01) < 1e-12
    img = np.add.outer(np.zeros(200), np.arange(300) * 2.0)          # value = 2 * column = x_nm (pixel 2 nm... x = 2 j)
    out = RG.to_frame(img, 2.0, np.array([20.0, 10.0]), 1.0, (50, 60), 1.0)
    # reference pixel (i, j) -> x = 20 + j nm -> column (20 + j) / 2 -> value 20 + j
    assert np.allclose(out[5, :], 20.0 + np.arange(60))


def test_line_coverage_known_shift():
    """Set B = set A shifted by 2 nm perpendicular: nothing of A within 1.9 nm, all of A within 2.1 nm."""
    from hydrosim import registration as RG
    A = [np.array([[0.0, 0.0], [100.0, 0.0]])]
    B = [np.array([[-10.0, 2.0], [110.0, 2.0]])]
    pa, wa = RG.dense_points(A, 0.5)
    pb, _ = RG.dense_points(B, 0.05)
    d, _ = RG.nearest(pa, pb)
    f = RG.covered_fraction(d, wa, (1.9, 2.1))
    print(f"\nline coverage: within 1.9 nm {f[0]:.3f}, within 2.1 nm {f[1]:.3f}; total length {wa.sum():.2f} nm")
    assert f == [0.0, 1.0] and abs(wa.sum() - 100.0) < 1e-9


def test_projected_pore_mask_single_line():
    """One straight line across a 100 x 100 nm window, radius 4.5 nm: solid band of width 9 nm (+- one pixel)."""
    from hydrosim import registration as RG
    pore = RG.projected_pore_mask([np.array([[-5.0, 50.2], [105.0, 50.2]])], ((0.0, 0.0), (100.0, 100.0)), 1.0, 4.5)
    solid_rows = int((~pore[:, 50]).sum())
    print(f"\nprojected pore mask: solid rows {solid_rows} (band 9 nm), pore fraction {pore.mean():.3f}")
    assert 9 <= solid_rows <= 10 and np.all(~pore[50, :]) and np.all(pore[0, :])


def test_slab_clip_polyline():
    """Line from outside through the window and back out, and a line leaving and re-entering: pieces end on the faces."""
    from hydrosim.slab import clip_polyline
    lo, hi = (0.0, 0.0, 0.0), (10.0, 10.0, 10.0)
    p = clip_polyline([[-5, 5, 5], [15, 5, 5]], lo, hi)
    assert len(p) == 1 and np.allclose(p[0], [[0, 5, 5], [10, 5, 5]])
    p = clip_polyline([[2, 2, 2], [8, 2, 2], [12, 6, 2], [8, 9, 2], [3, 9, 2]], lo, hi)
    assert len(p) == 2
    assert np.allclose(p[0][-1][0], 10.0) and np.allclose(p[1][0][0], 10.0)
    assert np.allclose(p[0][0], [2, 2, 2]) and np.allclose(p[1][-1], [3, 9, 2])
    p = clip_polyline([[-1, -1, -1], [-2, -3, -1]], lo, hi)
    assert p == []


def test_slab_mirror_periodic_field_symmetric():
    """Tilted fibril in a 20 x 24 x 16 nm window, mirrored: 8 copies, every face end meets a mirror end, and the distance field of
    the periodic box is symmetric under x -> 2 S_x - x (grid index i -> n - i)."""
    from hydrosim.slab import clip_polyline, mirror_periodic
    lo, hi = np.zeros(3), np.array([20.0, 24.0, 16.0])
    pieces = clip_polyline([[-4.0, 3.0, 2.0], [30.0, 20.0, 13.0]], lo, hi)
    lines, copy, box = mirror_periodic(pieces, lo, hi)
    assert len(lines) == 8 * len(pieces) and np.allclose(box, [40.0, 48.0, 32.0])
    ends = np.array([P[k] for P in lines for k in (0, -1)])
    for e in ends:
        on_face = np.any(np.isclose(e, 0.0) | np.isclose(e, hi - lo) | np.isclose(e, box))
        if on_face:
            w = np.mod(ends - e + 0.5 * box, box) - 0.5 * box
            assert np.sum(np.all(np.abs(w) < 1e-9, axis=1)) >= 2
    net = make_net(box, lines, 3.0)
    F = field.distance_field(net, 1.0, 12.0)
    n = F.shape[0]
    Fm = F[(n - np.arange(n)) % n]
    err = np.abs(F - Fm).max()
    print(f"\nmirror box: max |F(x) - F(2 S - x)| = {err:.2e} nm")
    assert err < 1e-3


# ══ Additions 2026-12-02: whole-image renderer with occlusion (hydrosim.recon.occlusion_full) ══


def _occ_alpha_scene():
    from hydrosim.recon import occlusion_full as OF
    px = 0.539583
    law = {"sigma0": 3.9785, "k": 4.7410, "g": 1.6748}
    lines = [np.array([[5.0, 60.0], [145.0, 60.0]]), np.array([[40.0, 5.0], [100.0, 145.0]]),
             np.array([[5.0, 60.0 + 12.0 / px], [145.0, 60.0 + 12.0 / px]])]
    sc = OF.AlphaScene((150, 150), lines, px, law, 0.5, 2.0, 0.25, ((25.0, 2), (50.0, 3), (np.inf, 4)), 30.0)
    truth = np.concatenate([np.linspace(0.3, 0.7, sc.nk[0]), np.full(sc.nk[1], 0.9), np.full(sc.nk[2], 0.5)])
    return OF, sc, truth, px, law


def test_occlusion_alpha_render_over_compositing():
    """Alpha model: one rod over a constant background gives alpha C + (1 - alpha) B with alpha = 1 up to half brightness and 0
    two nm later; at every pixel the hard render equals the "over" composition of its entries sorted by s (brute force); never
    brighter than the brightest contribution; soft -> hard for large beta."""
    import torch
    OF, sc, truth, px, law = _occ_alpha_scene()
    i_max, Bc = 56841.0, 7000.0
    G = torch.full(sc.bg_shape, Bc, dtype=OF.DT)
    s_k = torch.as_tensor(truth, dtype=OF.DT)
    img = sc.render_alpha(s_k, G, i_max).numpy()
    s_e, c_e, a_e = (t.numpy() for t in sc.terms(s_k, i_max))
    pix = sc.pix.numpy()
    ref = np.full(150 * 150, Bc)
    for p in np.unique(pix):
        e = np.flatnonzero(pix == p)
        e = e[np.argsort(-s_e[e])]
        val, T = 0.0, 1.0
        for k in e:
            val += T * a_e[k] * c_e[k]
            T *= 1 - a_e[k]
        ref[p] = val + T * Bc
    assert np.abs(img - ref).max() < 1e-6 * i_max
    assert img.max() <= max(c_e.max(), Bc) + 1e-9
    soft = sc.render_alpha(s_k, G, i_max, beta=5000.0).numpy()
    assert np.abs(soft - img).max() < 2e-3 * i_max
    sc1 = OF.AlphaScene((150, 150), [np.array([[5.0, 75.0], [145.0, 75.0]])], px, law, 0.5, 2.0, 0.25, ((np.inf, 2),), 30.0)
    one = sc1.render_alpha(torch.tensor([0.6, 0.6], dtype=OF.DT), torch.full(sc1.bg_shape, Bc, dtype=OF.DT), i_max).numpy()
    d = np.abs(np.arange(150) - 75.0) * px
    sg = OF.sigma_law(0.6, law)
    a = np.clip(1 - (d - np.sqrt(2 * np.log(2)) * sg) / 2.0, 0, 1)
    prof = a * 0.6 * i_max * np.exp(-0.5 * (d / sg) ** 2) + (1 - a) * Bc
    err = np.abs(one.reshape(150, 150)[:, 75] - prof).max()
    print(f"\nalpha model: over-composition error {np.abs(img - ref).max():.2e}, single rod {err:.1f} counts, soft-hard "
          f"{np.abs(soft - img).max():.1f} counts")
    assert err < 5e-4 * i_max      # distance to the nearest 0.25 nm sample


def test_occlusion_alpha_fit_recovers_s_and_background():
    """The alpha-model fit (annealed beta) recovers known knots and a smooth background from a noisy synthetic image."""
    import torch
    from scipy import ndimage as ndi
    OF, sc, truth, px, law = _occ_alpha_scene()
    i_max = 56841.0
    ny, nx = sc.bg_shape
    G_true = 5000.0 + 3000.0 * np.add.outer(np.linspace(0, 1, ny), np.linspace(0, 1, nx))
    mean = sc.render_alpha(torch.as_tensor(truth, dtype=OF.DT), torch.as_tensor(G_true, dtype=OF.DT), i_max).numpy().reshape(150, 150)
    var = 9e5 + 142.0 * mean
    obs = mean + np.random.default_rng(4).normal(size=mean.shape) * np.sqrt(var)
    s0 = OF.s_init(sc, ndi.gaussian_filter(obs, 1.0), i_max)
    s_fit, G_fit, hist = OF.fit_alpha(sc, obs, var, i_max, s0, OF.bg_init(sc, obs), (30.0, 100.0, 300.0, 1000.0), 200,
                                      log=lambda *_: None)
    err = np.abs(s_fit - truth)
    bg = sc.background(torch.as_tensor(G_fit, dtype=OF.DT)).numpy() - sc.background(torch.as_tensor(G_true, dtype=OF.DT)).numpy()
    vis = sc.render_alpha(torch.as_tensor(truth, dtype=OF.DT), torch.zeros(sc.bg_shape, dtype=OF.DT), i_max).numpy() == 0
    print(f"\nalpha fit: s error start {np.abs(s0 - truth).max():.3f}, final {err.max():.4f}; background error where visible "
          f"{np.abs(bg[vis]).max():.0f} counts; chi2/pixel {hist[-1]['chi2_hard'] / obs.size:.3f}")
    assert err.max() < 0.02
    assert np.abs(bg[vis]).max() < 300.0


def test_occlusion_join_rods_gap_and_angle():
    """Joining across gaps (12 nm, 15 deg): collinear rods with a 10 nm gap are joined (also when one runs backwards), a 14 nm gap is
    not, a 20 deg kink is not, laterally offset parallel rods are not (bridge direction), three collinear pieces become one rod."""
    from hydrosim.recon import occlusion_full as OF
    px = 1.0
    seg = lambda x0, y0, x1, y1: np.array([[x0, y0], [x1, y1]], float)
    a = np.radians(20)
    lines = [seg(0, 0, 40, 0), seg(90, 0, 50, 0),                         # gap 10, second reversed -> joined
             seg(0, 50, 40, 50), seg(54, 50, 94, 50),                     # gap 14 -> not
             seg(0, 100, 40, 100), seg(48, 100, 48 + 40 * np.cos(a), 100 + 40 * np.sin(a)),   # 20 deg -> not
             seg(0, 150, 40, 150), seg(44, 157, 84, 157),                 # lateral offset 7 -> not
             seg(0, 200, 30, 200), seg(36, 200, 66, 200), seg(72, 200, 102, 200)]          # chain of three
    out, groups, joins = OF.join_rods(lines, px, 12.0, 15.0, tangent_nm=5.0)
    members = sorted(sorted(i for i, _ in g) for g in groups)
    assert [0, 1] in members and [8, 9, 10] in members
    for single in (2, 3, 4, 5, 6, 7):
        assert [single] in members
    g01 = groups[[sorted(i for i, _ in g) for g in groups].index([0, 1])]
    line = out[[sorted(i for i, _ in g) for g in groups].index([0, 1])]
    assert np.allclose(sorted([line[0, 0], line[-1, 0]]), [0, 90]) and np.ptp(line[:, 1]) < 1e-9
    print(f"\njoin: {len(joins)} joins, groups {members}")


def test_occlusion_xy_shift_recovered():
    """A rod rendered 1.5 nm beside its centre line (lateral shift) is found again by the fit with free shifts (within 0.2 nm),
    together with its s."""
    import torch
    from scipy import ndimage as ndi
    from hydrosim.recon import occlusion_full as OF
    px = 0.539583
    law = {"sigma0": 3.9567, "k": 4.4313, "g": 1.3944}
    lines = [np.array([[10.0, 60.0], [110.0, 75.0]]), np.array([[30.0, 10.0], [70.0, 110.0]])]
    sc = OF.AlphaScene((120, 120), lines, px, law, 2 / 3, 3.0, 0.25, ((np.inf, 2),), 30.0, shift_max_nm=3.0)
    s_true = np.array([0.7, 0.6, 0.4, 0.45])
    sh_true = np.array([1.5, 1.5, -1.0, 0.5])
    G = torch.full(sc.bg_shape, 6000.0, dtype=OF.DT)
    mean = sc.render_alpha(torch.as_tensor(s_true, dtype=OF.DT), G, 56841.0, None, torch.as_tensor(sh_true, dtype=OF.DT)).numpy()
    mean = mean.reshape(120, 120)
    var = 9e5 + 142.0 * mean
    obs = mean + np.random.default_rng(7).normal(size=mean.shape) * np.sqrt(var)
    s0 = OF.s_init(sc, ndi.gaussian_filter(obs, 1.0), 56841.0)
    s_fit, G_fit, hist, sh_fit = OF.fit_alpha(sc, obs, var, 56841.0, s0, OF.bg_init(sc, obs), (30.0, 100.0, 300.0, 1000.0), 200,
                                              log=lambda *_: None, fit_shift=True)
    print(f"\nxy shift: true {sh_true}, fit {np.round(sh_fit, 2)}; s true {s_true}, fit {np.round(s_fit, 3)}")
    assert np.abs(sh_fit - sh_true).max() < 0.2
    assert np.abs(s_fit - s_true).max() < 0.02


def test_occlusion_background_modes():
    """Background modes of fit_alpha: "zero" recovers s from an image without background; "nonneg" recovers s and a constant
    background (and keeps every node >= 0)."""
    import torch
    from scipy import ndimage as ndi
    from hydrosim.recon import occlusion_full as OF
    px = 0.539583
    law = {"sigma0": 3.9567, "k": 4.4313, "g": 1.3944}
    lines = [np.array([[10.0, 60.0], [110.0, 75.0]]), np.array([[30.0, 10.0], [70.0, 110.0]])]
    sc = OF.AlphaScene((120, 120), lines, px, law, 2 / 3, 3.0, 0.25, ((np.inf, 2),), 30.0)
    s_true = np.array([0.7, 0.6, 0.4, 0.45])
    rng = np.random.default_rng(11)
    for mode, B in (("zero", 0.0), ("nonneg", 4000.0)):
        G = torch.full(sc.bg_shape, B, dtype=OF.DT)
        mean = sc.render_alpha(torch.as_tensor(s_true, dtype=OF.DT), G, 56841.0).numpy().reshape(120, 120)
        var = 9e5 + 142.0 * mean
        obs = mean + rng.normal(size=mean.shape) * np.sqrt(var)
        s0 = OF.s_init(sc, ndi.gaussian_filter(obs, 1.0), 56841.0)
        s_fit, G_fit, _ = OF.fit_alpha(sc, obs, var, 56841.0, s0, OF.bg_init(sc, obs), (30.0, 100.0, 300.0, 1000.0), 200,
                                       log=lambda *_: None, bg_mode=mode)
        print(f"\nbackground {mode}: s {np.round(s_fit, 3)}, nodes {G_fit.min():.0f}..{G_fit.max():.0f}")
        assert np.abs(s_fit - s_true).max() < 0.02
        if mode == "zero":
            assert np.all(G_fit == 0)
        else:
            assert G_fit.min() >= 0 and abs(np.median(G_fit) - B) < 300


def test_occlusion_xy_translation_recovered():
    """Rigid XY translation per rod (no bending): for straight rods the translated rendering equals the rendering of explicitly moved
    lines (ends included); two rods rendered moved by known (dx, dy) are found again within 0.2 nm, with s. (At a sharp kink of a
    centre line the nearest-sample frame is approximate; the fitted centre lines are smooth.)"""
    import torch
    from scipy import ndimage as ndi
    from hydrosim.recon import occlusion_full as OF
    px = 0.539583
    law = {"sigma0": 3.9567, "k": 4.4313, "g": 1.3944}
    lines = [np.array([[15.0, 55.0], [105.0, 75.0]]), np.array([[30.0, 12.0], [70.0, 108.0]])]
    sc = OF.AlphaScene((120, 120), lines, px, law, 2 / 3, 3.0, 0.25, ((np.inf, 2),), 30.0, shift_max_nm=3.0)
    s_true = np.array([0.7, 0.6, 0.4, 0.45])
    T_true = np.array([[1.5, -1.0], [-0.8, 2.0]])
    G = torch.full(sc.bg_shape, 5000.0, dtype=OF.DT)
    mean = sc.render_alpha(torch.as_tensor(s_true, dtype=OF.DT), G, 56841.0, None, None,
                           torch.as_tensor(T_true, dtype=OF.DT)).numpy().reshape(120, 120)
    # the same image from lines moved explicitly (no translation parameters): the translation model is exact for these lines
    moved = [l + T_true[k] / px for k, l in enumerate(lines)]
    sc2 = OF.AlphaScene((120, 120), moved, px, law, 2 / 3, 3.0, 0.25, ((np.inf, 2),), 30.0)
    ref = sc2.render_alpha(torch.as_tensor(s_true, dtype=OF.DT), G, 56841.0).numpy().reshape(120, 120)
    assert np.abs(mean - ref).max() < 0.01 * 56841.0
    var = 9e5 + 142.0 * mean
    obs = mean + np.random.default_rng(5).normal(size=mean.shape) * np.sqrt(var)
    s0 = OF.s_init(sc, ndi.gaussian_filter(obs, 1.0), 56841.0)
    s_fit, G_fit, _, T_fit = OF.fit_alpha(sc, obs, var, 56841.0, s0, OF.bg_init(sc, obs), (30.0, 100.0, 300.0, 1000.0), 200,
                                          log=lambda *_: None, fit_shift=True, bg_mode="nonneg", shift_mode="translate")
    print(f"\nxy translation: true {T_true.tolist()}, fit {np.round(T_fit, 2).tolist()}; render vs moved lines "
          f"{np.abs(mean - ref).max():.0f} counts")
    assert np.abs(T_fit - T_true).max() < 0.2 and np.abs(s_fit - s_true).max() < 0.02


def _channel_and_pockets(n=40):
    """Periodic 40 nm box (1 nm grid): an open cylinder along x (radius 6 nm, axis y = z = 10) and two closed spherical pockets
    (radius 6 nm at (30, 30, 30), radius 5 nm at (0, 30, 10), the second straddling the x faces). F = distance to the solid
    inside the voids (minimum-image distances), negative in the solid."""
    g = np.arange(n, dtype=np.float64)
    X, Y, Z = np.meshgrid(g, g, g, indexing="ij")

    def mi(d):
        return d - n * np.round(d / n)
    cyl = 6.0 - np.hypot(mi(Y - 10), mi(Z - 10))
    s1 = 6.0 - np.sqrt(mi(X - 30) ** 2 + mi(Y - 30) ** 2 + mi(Z - 30) ** 2)
    s2 = 5.0 - np.sqrt(mi(X - 0) ** 2 + mi(Y - 30) ** 2 + mi(Z - 10) ** 2)
    return np.maximum(np.maximum(cyl, s1), s2).astype(np.float32)


def test_wrapping_components_channel_and_pockets():
    """Periodic percolation: the cylinder wraps, both pockets do not (the face-straddling pocket touches both x faces, so the open
    spanning test counts it, the periodic test must not)."""
    from hydrosim import mobility
    F = _channel_and_pockets()
    lab, wraps = mobility.wrapping_components(F > 1.0)
    l_cyl, l_s1 = lab[20, 10, 10], lab[30, 30, 30]
    l_s2a, l_s2b = lab[0, 30, 10], lab[39, 30, 10]
    assert wraps[l_cyl] and not wraps[l_s1] and not wraps[l_s2a] and not wraps[l_s2b]
    assert l_s2a != l_s2b                              # two open labels, one periodic pocket
    span, slab = geometry.spanning(F > 1.0)
    a0, a1 = np.unique(slab[0]), np.unique(slab[-1])
    assert l_s2a in a0 and l_s2b in a1                 # what the open test sees: both x faces touched


def test_mobile_tracers_channel_and_pockets():
    """BD of 2 nm particles (a = 1 nm) in the channel-and-pockets box: the mobile share equals the accessible volume share of the
    channel, pi (6 - a)^2 L / (pi (6 - a)^2 L + 4/3 pi ((6 - a)^3 + (5 - a)^3)) = 0.7987, and D_eff / D0 of the mobile tracers is
    1/3 (free along x, bounded across); all tracers together give 0.7987 / 3."""
    from hydrosim import mobility
    F = _channel_and_pockets()
    a, L = 1.0, 40.0
    vc, vp = np.pi * (6 - a) ** 2 * L, 4 / 3 * np.pi * ((6 - a) ** 3 + (5 - a) ** 3)
    share = vc / (vc + vp)
    res = diffusion.simulate(F, 1.0, (L, L, L), 2 * a, n_particles=8192, total_steps=60_000, n_records=24, seed=4)
    start = mobility.start_positions(F, 1.0, (L, L, L), 2 * a, 8192, 4)
    mob, info = mobility.mobile_tracers(res, start, F, 1.0, a, 30.0)
    d_mob, e_mob = mobility.d_eff_ratio_subset(res, mob)
    d_all, e_all = diffusion.d_eff_ratio(res)
    print(f"\nchannel and pockets: mobile {info['fraction_mobile']:.4f} (true {share:.4f}), far {info['fraction_far']:.4f}, "
          f"unlabelled {info['unlabelled']}; D/D0 mobile {d_mob:.4f} +- {e_mob:.4f} (true 0.3333), all {d_all:.4f} "
          f"(true {share / 3:.4f})")
    assert info["unlabelled"] == 0
    assert abs(info["fraction_mobile"] - share) < 0.03
    assert abs(d_mob - 1 / 3) < 4 * e_mob + 0.02
    assert abs(d_all - share / 3) < 4 * e_all + 0.02


def test_alpha_profile_matches_scene_and_fit_recovers_params():
    """alpha_profile (one rod over a constant background, numpy) equals the column of AlphaScene.render_alpha across a straight rod;
    fit_alpha_profile recovers known sigma law, onset and ramp from bells of that formula over two backgrounds."""
    import torch
    from hydrosim.recon import occlusion_full as OF
    px, i_max, Bc = 0.539583, 56841.0, 7000.0
    p = {"sigma0": 3.5, "k": 2.0, "g": 1.3, "onset": 0.5, "ramp_nm": 2.5}
    law = {n: p[n] for n in ("sigma0", "k", "g")}
    sc = OF.AlphaScene((150, 150), [np.array([[5.0, 75.0], [145.0, 75.0]])], px, law, p["onset"], p["ramp_nm"], 0.25,
                       ((25.0, 2), (50.0, 3), (np.inf, 4)), 30.0)
    img = sc.render_alpha(torch.tensor([0.6] * sc.K, dtype=OF.DT), torch.full(sc.bg_shape, Bc, dtype=OF.DT), i_max).numpy()
    d = (np.arange(150) - 75.0) * px
    assert np.abs(img.reshape(150, 150)[:, 75] - OF.alpha_profile(d, 0.6, i_max, p, Bc)).max() < 5e-4 * i_max   # nearest 0.25 nm sample
    dd = np.arange(-15.0, 15.0001, 0.05)
    s = np.linspace(0.02, 1.0, 40)
    B = np.array([0.0, Bc])
    target = OF.alpha_profile(dd[None, None, :], s[None, :, None], i_max, p, B[:, None, None])
    start = {"sigma0": 4.0, "k": 4.4, "g": 1.4, "onset": 2 / 3, "ramp_nm": 3.0}
    fit, rms = OF.fit_alpha_profile(dd, s, B, target, i_max, start, OF.ALPHA_PROFILE_PARAMS)
    assert rms < 1e-6
    for n in OF.ALPHA_PROFILE_PARAMS:
        assert fit[n] == pytest.approx(p[n], rel=1e-3), (n, fit)


def test_gauss_sigma_law_fit_and_alpha_distance():
    """fit_gauss_sigma_law recovers a known sigma law from Gaussians of peak s I_max standing on a background (bright and dark bells);
    onset_for_distance puts the start of the opacity ramp at the requested distance."""
    from hydrosim.recon import occlusion_full as OF
    i_max, B = 56841.0, 7421.0
    law = {"sigma0": 3.0, "k": 2.5, "g": 1.4}
    d = np.arange(-15.0, 15.0001, 0.05)
    s = np.linspace(0.02, 1.0, 50)
    sg = law["sigma0"] + law["k"] * s[:, None] ** law["g"]
    target = B + (s[:, None] * i_max - B) * np.exp(-0.5 * (d[None, :] / sg) ** 2)
    fit, rms = OF.fit_gauss_sigma_law(d, s, i_max, B, target, {"sigma0": 4.0, "k": 4.4, "g": 1.0})
    assert rms < 1e-8
    for n in law:
        assert fit[n] == pytest.approx(law[n], rel=1e-4), (n, fit)
    on = OF.onset_for_distance(8.0, 4.2224)
    assert OF.onset_k(on) * 4.2224 == pytest.approx(8.0, rel=1e-12)
    p = {"sigma0": 4.2224, "k": 0.0, "g": 1.0, "onset": on, "ramp_nm": 2.0}
    a = OF.alpha_profile(np.array([7.99, 9.0, 10.0]), 1.0, i_max, p, 1.0) - OF.alpha_profile(np.array([7.99, 9.0, 10.0]), 1.0, i_max, p, 0.0)
    assert np.allclose(a, [0.0, 0.5, 1.0])          # (1 - alpha) = weight of the background


def test_netzwerke_density_junctions_and_clip():
    """network_measures: one straight rod of known length gives rho_L = L / V; junctions: a rod end resting on the body of another is
    one T node of degree 3, two collinear rods meeting end to end one node of degree 2, free ends are counted as free; clip_to splits a
    rod at the field border and keeps only the part inside."""
    from hydrosim.recon import netzwerke as NW
    def _net(rods, box, origin=(0.0, 0.0)):
        rods = [np.asarray(q, float) for q in rods]
        return NW.Network("synthetic", "test", rods, rods, box, 1.0, origin)
    W, H, D = 200.0, 100.0, 40.0
    m = NW.network_measures(_net([[[10.0, 50.0, 20.0], [110.0, 50.0, 20.0]]], (W, H, D)), thickness=12.5)
    assert m["rho_L_um_per_um3"] == pytest.approx(0.1 / (W * H * D * 1e-9), rel=1e-12)
    assert m["rho_L_core"] == pytest.approx(m["rho_L_um_per_um3"] * 2, rel=0.01)     # all length in the core (half the volume)
    assert m["fibril_length_median_nm"] == pytest.approx(100.0)
    t = NW.junctions([np.array([[50.0, 100, 10], [150, 100, 10]]), np.array([[100.0, 101, 10], [100, 180, 10]])],
                     (0.0, 200.0, 0.0, 200.0), 12.5)
    assert list(t["node_degrees"]) == [3] and t["ends_connected"] == 1 and t["ends_free"] == 3
    i = NW.junctions([np.array([[30.0, 100, 10], [99.5, 100, 10]]), np.array([[100.5, 100, 10], [170, 100, 10]])],
                     (0.0, 200.0, 0.0, 200.0), 12.5)
    assert list(i["node_degrees"]) == [2] and i["ends_connected"] == 2 and i["ends_free"] == 2
    far = NW.junctions([np.array([[30.0, 100, 10], [99.5, 100, 10]]), np.array([[100.5, 100, 40], [170, 100, 40]])],
                       (0.0, 200.0, 0.0, 200.0), 12.5)                                # 30 nm apart in depth: no contact
    assert far["n_nodes"] == 0 and far["ends_free"] == 4
    ref = _net([[[60.0, 20, 5], [80, 20, 5]]], (50.0, 50.0, 30.0), origin=(50.0, 0.0))
    big = _net([[[0.0, 20, 5], [200, 20, 5]]], (W, H, D))
    c = NW.clip_to(big, ref)
    assert len(c.rods) == 1 and c.rods[0][:, 0].min() >= 50 and c.rods[0][:, 0].max() <= 100 and c.box == (50.0, 50.0, D)


def test_netzwerke_compare_known_shift():
    """compare: a network against itself matches all of its length at zero lateral distance and zero depth offset with slope 1;
    the same network 3 nm deeper gives a depth offset of 3 nm, slope 1 and Spearman 1; a copy moved 20 nm sideways is not matched."""
    from hydrosim.recon import netzwerke as NW
    def _net(rods, box, origin=(0.0, 0.0)):
        rods = [np.asarray(q, float) for q in rods]
        return NW.Network("synthetic", "test", rods, rods, box, 1.0, origin)
    rods = [np.array([[10.0, 10 + 15 * k, 5 + 3 * k], [190, 10 + 15 * k, 8 + 3 * k]]) for k in range(6)]
    A = _net(rods, (200.0, 100.0, 40.0))
    same = NW.compare(A, A, match_nm=5.0)
    assert same["matched_share_of_A"] == 1.0 and same["dxy_median_nm"] == pytest.approx(0.0, abs=1e-9)
    assert same["dz_median_nm"] == pytest.approx(0.0, abs=1e-9) and same["slope"] == pytest.approx(1.0, rel=1e-9)
    B = _net([q + np.array([0, 0, 3.0]) for q in rods], (200.0, 100.0, 40.0))
    sh = NW.compare(A, B, match_nm=5.0)
    assert sh["dz_median_nm"] == pytest.approx(3.0, abs=1e-9) and sh["slope"] == pytest.approx(1.0, rel=1e-9)
    assert sh["spearman"] == pytest.approx(1.0, abs=1e-9) and sh["rms_after_offset_nm"] == pytest.approx(0.0, abs=1e-9)
    off = NW.compare(A, _net([np.array([[10.0, 200, 5], [190, 200, 5]])], (200.0, 300.0, 40.0)), match_nm=5.0)
    assert off["matched_share_of_A"] == 0.0 and off["matched_share_of_B"] == 0.0


def test_netzwerke_series_stop_mean_and_amsden():
    """series_points stops at the first stuck size (D/D0 <= 0.001 or status stuck) and sets it and all larger sizes to the stuck value;
    an incomplete series is None; mean_over_networks averages with SD / sqrt(n); amsden_xi recovers xi = 22 nm from exact Amsden values
    (r_f = 5 nm)."""
    from hydrosim.recon import netzwerke as NW
    sizes = (3.0, 6.0, 12.0, 24.0)
    sim = lambda r: {"status": "simulated", "ratio": r, "ratio_se": 0.01}
    p = NW.series_points({3.0: sim(0.8), 6.0: sim(0.5), 12.0: sim(0.0005), 24.0: None}, sizes, 0.001)
    assert p == {3.0: (0.8, 0.01, False), 6.0: (0.5, 0.01, False), 12.0: (0.001, 0.0, True), 24.0: (0.001, 0.0, True)}
    q = NW.series_points({3.0: sim(0.7), 6.0: {"status": "stuck"}}, sizes, 0.001)
    assert q[6.0][2] and q[24.0] == (0.001, 0.0, True)
    assert NW.series_points({3.0: sim(0.7), 6.0: None}, sizes, 0.001) is None
    m = NW.mean_over_networks([p, q])
    assert m[0]["mean"] == pytest.approx(0.75) and m[0]["err"] == pytest.approx(np.std([0.8, 0.7], ddof=1) / np.sqrt(2))
    assert m[1]["in_fit"] and not m[2]["in_fit"]
    d = np.array([3.0, 6.0, 12.0, 24.0, 35.0])
    y = NW.amsden_curve(d, 22.0, 5.0)
    assert np.allclose(y, np.exp(-np.pi * ((d / 2 + 5) / (22 + 10)) ** 2))
    xi, _ = NW.amsden_xi(d, y, np.full(len(d), 0.01), 5.0)
    assert xi == pytest.approx(22.0, rel=1e-4)


def test_netzwerke_empirical_depth_brightness(tmp_path, monkeypatch):
    """centre_brightness on a synthetic V3 folder: a bright horizontal fibril (0.8 i_max) lies over a dark vertical one (0.4 i_max);
    along each centre line the brightness is its own value; at the X crossing the dark line sees the bright one unless cross_nm
    bridges it (then 0.4 throughout; 1e-3 = Gaussian tail of the 1 px smoothing). empirical_network gives z = D (a - b I), clipped to 0 .. D;
    gauss_depth z = width sqrt(ln(I0 / I)) (0 at I >= I0, I_min floor) and gauss_network uses it as the standard law (constant
    depth along each line, unchanged by the knot fit)."""
    import json as _json
    from hydrosim.recon import netzwerke as NW
    i_max = 1000.0
    img = np.zeros((100, 100))
    img[:, 46:55] = 0.4 * i_max                        # vertical fibril x = 50 (rows = y), across the field
    img[46:55, :] = 0.8 * i_max                        # horizontal fibril y = 50, on top
    np.save(tmp_path / "observed.npy", img)
    t = list(np.arange(0.0, 99.5, 1.0))
    rods = [{"x_nm": t, "y_nm": [50.0] * len(t)}, {"x_nm": [50.0] * len(t), "y_nm": t}]
    (tmp_path / "rods_z.json").write_text(_json.dumps({"meta": {"pixel_nm": 1.0, "field_nm": [100.0, 100.0], "field_origin_px": [0, 0]},
                                                       "rods": rods}), encoding="utf-8")
    (tmp_path / "summary.json").write_text(_json.dumps({"i_max": i_max}), encoding="utf-8")
    monkeypatch.setattr(NW, "gauss_dir", lambda image: tmp_path)

    def vertical(lines):
        return next((q, I) for q, I in lines if np.ptp(q[:, 1]) > 50)

    def horizontal(lines):
        return next((q, I) for q, I in lines if np.ptp(q[:, 0]) > 50)
    plain, _, _ = NW.centre_brightness("x", 0.0, 0.0)
    bridged, _, _ = NW.centre_brightness("x", 0.0, 8.0)
    assert len(plain) == 2
    q, I = horizontal(bridged)
    inner = (q[:, 0] > 10) & (q[:, 0] < 90)
    assert np.allclose(I[inner], 0.8, atol=1e-3)
    q, I = vertical(plain)
    assert I[np.argmin(np.abs(q[:, 1] - 50))] == pytest.approx(0.8, abs=1e-3)          # crossing not bridged: sees the top fibril
    q, I = vertical(bridged)
    inner = (q[:, 1] > 10) & (q[:, 1] < 90)
    assert np.allclose(I[inner], 0.4, atol=1e-3)
    E = NW.empirical_network("x", 1.0, 1.0, 50.0, 0.0, 8.0)
    assert E.box[2] == 50.0 and len(E.rods) == 2
    zh = horizontal([(r[:, :2], r[:, 2]) for r in E.rods])[1]
    zv = vertical([(r[:, :2], r[:, 2]) for r in E.rods])[1]
    assert np.median(zh) == pytest.approx(10.0, abs=0.05) and np.median(zv) == pytest.approx(30.0, abs=0.05)
    E = NW.empirical_network("x", 0.5, 1.0, 50.0, 0.0, 8.0)
    assert np.median(horizontal([(r[:, :2], r[:, 2]) for r in E.rods])[1]) == 0.0      # 50 (0.5 - 0.8) < 0: clipped to the top
    law = {"I0": 0.9, "width_nm": 60.0, "I_min": 0.02}
    assert NW.gauss_depth([0.9, 1.0, 0.9 / np.e, 0.0], law) == pytest.approx([0.0, 0.0, 60.0, 60.0 * np.sqrt(np.log(45.0))])
    monkeypatch.setattr(NW.C, "NET_DEPTH_LAW", {"law": "gauss", **law})
    monkeypatch.setattr(NW.C, "NET_EMP_DEPTH", {"smooth_nm": 0.0, "cross_nm": 8.0})
    G = NW.gauss_network("x")                                                           # standard law: Gaussian
    zh = horizontal([(r[:, :2], r[:, 2]) for r in G.rods])[1]
    zv = vertical([(r[:, :2], r[:, 2]) for r in G.rods])[1]
    assert G.meta["depth_law"] == "gauss"
    assert zh == pytest.approx(60.0 * np.sqrt(np.log(0.9 / 0.8)), abs=0.05)
    assert zv == pytest.approx(60.0 * np.sqrt(np.log(0.9 / 0.4)), abs=0.05)


def test_netzwerke_knot_fit_known_answer():
    """knot_fit (4 knots per centre line): a depth profile that is itself a natural cubic spline through 4 knots equally spaced
    along the arc length (here on a quarter circle, so arc length != x) is reproduced exactly, also with zero-mean noise added
    to within the noise / sqrt(n); a straight line stays straight, negative values are clipped to 0; 3 points with 4 knots are
    interpolated. knots_for_length: 2-6 points by length (rule (25, 2), (50, 3), (75, 4), (100, 5), (inf, 6)), limits exclusive."""
    from scipy.interpolate import CubicSpline
    from hydrosim.recon import netzwerke as NW
    rule = ((25.0, 2), (50.0, 3), (75.0, 4), (100.0, 5), (np.inf, 6))
    assert [NW.knots_for_length(L, rule) for L in (0.0, 24.9, 25.0, 49.9, 50.0, 99.9, 100.0, 1e4)] == [2, 2, 3, 3, 4, 5, 6, 6]
    phi = np.linspace(0.0, 0.5 * np.pi, 401)
    xy = 100.0 * np.column_stack([np.cos(phi), np.sin(phi)])
    s = 100.0 * phi
    knots = np.linspace(0.0, s[-1], 4)
    z_true = CubicSpline(knots, [10.0, 60.0, 20.0, 45.0], bc_type="natural")(s)
    assert NW.knot_fit(xy, z_true, 4) == pytest.approx(z_true, abs=1e-9)
    rng = np.random.default_rng(3)
    noise = rng.normal(0.0, 5.0, len(s))
    assert np.max(np.abs(NW.knot_fit(xy, z_true + noise, 4) - z_true)) < 3.0
    assert NW.knot_fit(xy, 2.0 + 0.3 * s, 4) == pytest.approx(2.0 + 0.3 * s, abs=1e-9)
    assert NW.knot_fit(xy, 20.0 - 0.3 * s, 4) == pytest.approx(np.clip(20.0 - 0.3 * s, 0.0, None), abs=1e-9)
    assert NW.knot_fit(xy[[0, 200, 400]], np.array([5.0, 9.0, 1.0]), 4) == pytest.approx([5.0, 9.0, 1.0], abs=1e-9)
    knots6 = np.linspace(0.0, s[-1], 6)
    z6 = CubicSpline(knots6, [10.0, 60.0, 20.0, 45.0, 5.0, 30.0], bc_type="natural")(s)
    assert NW.knot_fit(xy, z6, 6) == pytest.approx(np.clip(z6, 0.0, None), abs=1e-9)
    assert NW.knot_fit(xy, 3.0 + 0.1 * s, 2) == pytest.approx(3.0 + 0.1 * s, abs=1e-9)                # 2 points: straight line


def test_wlc_network_known_answer():
    """hydrosim.wlc: the von Mises-Fisher kernel has mean cosine exp(-step / Lp); a network of worm-like fibrils has exactly the
    requested length density, its tangent correlation gives back the input persistence length (fibrils.persistence, 3D) within 8 %;
    the affine expansion by lambda divides the length density by lambda^2, multiplies Lp by lambda and keeps the radius."""
    from hydrosim import wlc
    from hydrosim.recon import fibrils as FB
    for step, lp in ((1.0, 56.0), (0.5, 10.0)):
        k = wlc.vmf_kappa(step, lp)
        assert 1.0 / np.tanh(k) - 1.0 / k == pytest.approx(np.exp(-step / lp), rel=1e-10)
    rng = np.random.default_rng(1)
    t = np.tile([0.0, 0.0, 1.0], (200000, 1))
    k = wlc.vmf_kappa(1.0, 56.0)
    assert wlc._vmf_step(t, k, rng)[:, 2].mean() == pytest.approx(np.exp(-1.0 / 56.0), abs=2e-4)
    net = wlc.wlc_network(300.0, 9e-4, 56.0, 300.0, 5.0, step_nm=1.0, seed=4)
    assert wlc.total_length(net) / 300.0 ** 3 == pytest.approx(9e-4, rel=1e-9)
    assert set(net.kinds) == {"fibril"} and np.all(net.radii == 5.0)
    curves = [FB.resample_3d(l_[:, :2], l_[:, 2], 1.0) for l_ in net.lines]
    lp = FB.persistence([c for c in curves if c is not None and len(c) >= 30], dims=3)["Lp"]
    assert lp == pytest.approx(56.0, rel=0.08)
    big = wlc.scale(net, 1.2)
    assert wlc.total_length(big) / float(np.prod(big.box)) == pytest.approx(9e-4 / 1.44, rel=1e-9)
    assert np.all(big.radii == 5.0) and big.box == pytest.approx([360.0] * 3)
    curves = [FB.resample_3d(l_[:, :2], l_[:, 2], 1.0) for l_ in big.lines]
    lp2 = FB.persistence([c for c in curves if c is not None and len(c) >= 30], dims=3)["Lp"]
    assert lp2 / lp == pytest.approx(1.2, rel=0.08)


def test_pores3d_hypopy_known_answer():
    """HyPoPy EDM pore size in 3D (hydrosim.pores3d): a ball of radius R gives factor 8 x mean F = 2R (factor 6 for a disc, as HyPoPy);
    two overlapping balls give two watershed pores with the diameters of the balls."""
    from scipy import ndimage as ndi
    from hydrosim import pores3d
    h, R = 0.5, 20.0
    g = (np.arange(int(2 * R / h) + 9) - (int(2 * R / h) + 8) / 2) * h
    z, y, x = np.meshgrid(g, g, g, indexing="ij")
    F = np.clip(R - np.sqrt(x ** 2 + y ** 2 + z ** 2), 0, None)
    d, _ = pores3d.edm_pore_diameter(F, 8.0)
    assert abs(d - 2 * R) / (2 * R) < 0.02, d
    F2 = np.clip(R - np.sqrt(x[0] ** 2 + y[0] ** 2), 0, None)
    d2, _ = pores3d.edm_pore_diameter(F2, 6.0)
    assert abs(d2 - 2 * R) / (2 * R) < 0.02, d2
    h = 1.0
    gx, gy, gz = np.arange(70) * h, np.arange(40) * h, np.arange(40) * h
    Z, Y, X = np.meshgrid(gz, gy, gx, indexing="ij")
    r1 = np.sqrt((X - 22) ** 2 + (Y - 20) ** 2 + (Z - 20) ** 2)
    r2 = np.sqrt((X - 42) ** 2 + (Y - 20) ** 2 + (Z - 20) ** 2)
    mask = (r1 < 12) | (r2 < 9)
    F = ndi.distance_transform_edt(mask) * h
    res = pores3d.edt_watershed_pores(F, h, footprint=5)
    assert res["n_pores"] == 2, res["n_pores"]
    d = np.sort(res["pore_d"])
    assert abs(d[0] - 18) <= 2 * h and abs(d[1] - 24) <= 2 * h, d
    fp, counts = pores3d.knee_footprint(F)
    assert fp in pores3d.CANDIDATES and len(counts) == len(pores3d.CANDIDATES)
    print(f"pores3d: ball d_EDM {pores3d.edm_pore_diameter(np.clip(R - np.sqrt(x ** 2 + y ** 2 + z ** 2), 0, None), 8.0)[0]:.2f} "
          f"(2R = 40), disc {d2:.2f}, two balls {d.round(1)} (18, 24), knee footprint {fp}")


def test_tube_render_known_answer():
    """Closed-tube rasterizer (hydrosim.tube_render): a straight tube of radius 5 along x, seen along +z, covers |y| <= 5, its front
    surface lies at z = -sqrt(r^2 - y^2) (within the chord sag of the 24-gon), the interpolated normal is the exact radial direction, and a shadow map along +z shadows a
    point behind the tube but not one beside it or on its lit surface."""
    import torch
    from hydrosim import tube_render as TR
    r = 5.0
    p = np.column_stack([np.linspace(-20, 20, 41), np.zeros(41), np.zeros(41)])
    V, Nn, F, _ = TR.mesh_from_lines([p], [r], sides=24, cap=6)
    t = lambda a: torch.tensor(a, dtype=torch.float32, device=TR.DEV)  # noqa: E731
    Vc, Nc, Ft = t(V), t(Nn), torch.tensor(F, dtype=torch.long, device=TR.DEV)
    g = 0.1
    grid = TR.Grid(-10.0, -8.0, g, 200, 160)
    depth, owner = TR.rasterize(Vc, Nc, Ft, grid)
    P, n = TR.surface(depth, owner, grid, Vc, Nc, Ft)
    y = (torch.arange(grid.ny).float() + 0.5) * g + grid.y0
    col = owner[:, 100].cpu() >= 0
    assert bool(col[y.abs() < 4.95].all()) and not bool(col[y.abs() > 5.05].any())
    for yy in (0.0, 3.0, -4.0):
        j = int(torch.argmin((y - yy).abs()))
        yv = float(y[j])
        z_exact = -np.sqrt(r * r - yv * yv)
        tol = r * (1 - np.cos(np.pi / 24)) / abs(z_exact / r) + 0.01          # chord sag of the 24-gon, seen along the rays
        assert abs(float(depth[j, 100]) - z_exact) < tol, (yy, float(depth[j, 100]), z_exact, tol)
        n_exact = np.array([0.0, yv / r, z_exact / r])
        ang = np.degrees(np.arccos(np.clip(float((n[j, 100].cpu().numpy() * n_exact).sum()), -1, 1)))
        assert ang < 1.5, (yy, ang)
    sm = TR.ShadowMap(np.array([0.0, 0.0, 1.0]), Vc, Nc, Ft, t(np.zeros(3)), 0.2)
    lit = sm.lit(t([[0.0, 0.0, 10.0], [0.0, 7.0, 10.0], [0.0, 0.0, -5.0]])).cpu().numpy()
    print(f"\n  tube render: depth within the 24-gon sag, normal within 1.5 deg, shadow behind/beside/top = {lit}")
    assert lit[0] == 0.0 and lit[1] == 1.0 and lit[2] == 1.0


def test_persistenz_known_answer():
    """hydrosim.persistenz: worm-like chains of known Lp give it back from the direction correlation (3D: <cos> = exp(-s / Lp), chains
    in 3D; 2D: <cos> = exp(-s / (2 Lp)), chains in a plane) within 10 %, with A = 1 within 2 %; three crossing lines get the right
    crossing order (top / below), long, complete and selected flags."""
    from hydrosim import persistenz as PZ
    rng = np.random.default_rng(3)

    def chain3(lp, n, step=0.5):
        t = rng.normal(size=3)
        t /= np.linalg.norm(t)
        T = np.empty((n, 3))
        for i in range(n):
            T[i] = t
            u = rng.normal(size=3)
            u -= u.dot(t) * t                               # perpendicular kick, <theta^2> = 2 step / Lp
            t = t + np.sqrt(step / lp) * u
            t /= np.linalg.norm(t)
        return np.cumsum(T, axis=0) * step

    def chain2(lp, n, step=0.5):
        th = np.cumsum(rng.normal(scale=np.sqrt(step / lp), size=n)) + rng.uniform(0, 2 * np.pi)
        return np.column_stack([np.cumsum(np.cos(th)), np.cumsum(np.sin(th)), np.zeros(n)]) * step

    for lp in (60.0, 150.0):
        r3 = PZ.persistence([chain3(lp, 800) for _ in range(150)], 3, fit_max_nm=100.0, max_ds=150.0, n_boot=50)
        r2 = PZ.persistence([chain2(lp, 800) for _ in range(150)], 2, fit_max_nm=100.0, max_ds=150.0, n_boot=50)
        print(f"Lp {lp:.0f}: 3D {r3['Lp']:.1f} (A {r3['A']:.3f}, ci {r3['ci68'][0]:.0f}-{r3['ci68'][1]:.0f}), "
              f"2D {r2['Lp']:.1f} (A {r2['A']:.3f})")
        assert r3["Lp"] == pytest.approx(lp, rel=0.10) and r2["Lp"] == pytest.approx(lp, rel=0.10)
        assert r3["A"] == pytest.approx(1.0, abs=0.02) and r2["A"] == pytest.approx(1.0, abs=0.02)
        assert r3["ci68"][0] < r3["Lp"] < r3["ci68"][1]
    x = np.linspace(0.0, 200.0, 401)
    A = np.column_stack([x, np.full_like(x, 100.0), np.full_like(x, 5.0)])            # top: z 5 nm, long, complete
    B = np.column_stack([np.full_like(x[:201], 50.0), x[:201], np.full_like(x[:201], 20.0)])   # under A at (50, 100); y 0..100 -> border
    Cl = np.column_stack([np.full_like(x[:121], 150.0), 40.0 + x[:121], np.full_like(x[:121], 1.0)])  # over A at (150, 100), short
    rows = PZ.select([A, B, Cl], (-10.0, 210.0, 0.0, 210.0), min_length_nm=100.0, max_under=0, edge_nm=10.0)
    cr = PZ.crossings([A, B, Cl])
    assert len(cr[0]) == 2 and len(cr[1]) == 1 and len(cr[2]) == 1
    assert [r["n_under"] for r in rows] == [1, 1, 0]
    assert [r["long"] for r in rows] == [True, True, False]
    assert [r["complete"] for r in rows] == [True, False, True]
    assert [r["selected"] for r in rows] == [False, False, False]
    rows = PZ.select([A, B, Cl], (-10.0, 210.0, 0.0, 210.0), min_length_nm=50.0, max_under=0, edge_nm=10.0)
    assert [r["selected"] for r in rows] == [False, False, True]
    assert cr[0][0]["s"] == pytest.approx(50.0, abs=0.6) and cr[0][1]["s"] == pytest.approx(150.0, abs=0.6)


def test_persistenz_msed_msmd_known_answer():
    """hydrosim.persistenz MSED and MSMD: the closed forms equal the double integral of the tangent correlation exp(-|u - v| / lam)
    (<R^2>) and its midpoint combination; the MSMD tends to s^3 / (48 Lp) in 2D; worm-like chains of known Lp (2D flat and 3D) are
    recovered within 10 % by both estimators, the noise constant c stays below 0.05 nm^2 for noise-free chains."""
    from hydrosim import persistenz as PZ
    for dims, lam_f in ((2, 2.0), (3, 1.0)):
        lp, s = 80.0, 60.0
        lam = lam_f * lp
        u = np.linspace(0, s, 1201)
        K = np.exp(-np.abs(u[:, None] - u[None, :]) / lam)
        R2 = np.trapezoid(np.trapezoid(K, u, axis=1), u)
        assert PZ.msed_wlc(s, lp, dims) == pytest.approx(R2, rel=1e-4)
        h = u[:601]
        A = np.trapezoid(np.trapezoid(K[:601, :601], h, axis=1), h)          # <|A|^2> = <R^2>(s/2)
        AB = np.trapezoid(np.trapezoid(K[:601, 600:], u[600:], axis=1), h)   # <A.B>
        assert PZ.msmd_wlc(s, lp, dims) == pytest.approx(0.25 * (2 * A - 2 * AB), rel=1e-3)
    assert PZ.msmd_wlc(2.0, 500.0, 2) == pytest.approx(2.0 ** 3 / (48 * 500.0), rel=1e-3)
    rng = np.random.default_rng(5)

    def chain3(lp, n, step=0.5):
        t = rng.normal(size=3)
        t /= np.linalg.norm(t)
        T = np.empty((n, 3))
        for i in range(n):
            T[i] = t
            v = rng.normal(size=3)
            v -= v.dot(t) * t
            t = t + np.sqrt(step / lp) * v
            t /= np.linalg.norm(t)
        return np.cumsum(T, axis=0) * step

    def chain2(lp, n, step=0.5):
        th = np.cumsum(rng.normal(scale=np.sqrt(step / lp), size=n)) + rng.uniform(0, 2 * np.pi)
        return np.column_stack([np.cumsum(np.cos(th)), np.cumsum(np.sin(th)), np.zeros(n)]) * step

    for lp in (60.0, 150.0):
        c2 = [chain2(lp, 800) for _ in range(150)]
        c3 = [chain3(lp, 800) for _ in range(150)]
        for name, f in (("MSED", PZ.msed), ("MSMD", PZ.msmd)):
            r2 = f(c2, 2, fit_max_nm=100.0, max_ds=150.0, n_boot=20)
            r3 = f(c3, 3, fit_max_nm=100.0, max_ds=150.0, n_boot=20)
            print(f"{name} Lp {lp:.0f}: 2D {r2['Lp']:.1f} (c {r2['c']:.3f}), 3D {r3['Lp']:.1f} (c {r3['c']:.3f})")
            assert r2["Lp"] == pytest.approx(lp, rel=0.10) and r3["Lp"] == pytest.approx(lp, rel=0.10)
            assert r2["c"] < 0.05 and r3["c"] < 0.05


def test_persistenz_kurtosis_easyworm_known_answer(tmp_path):
    """hydrosim.persistenz: the 2D angle-change kurtosis is 3 for worm-like chains lying flat and well above 3 at 10 nm for 3D chains
    seen in projection (Easyworm2 equilibration test); the Easyworm1 matrices of a straight line are cos 1, R = contour, delta 0, and of a
    circular arc the chord, the arc length and the sagitta rho (1 - cos(phi / 2)); write_easyworm gives a file with one struct entry per
    chain in Easyworm's field layout."""
    from scipy.io import loadmat
    from hydrosim import persistenz as PZ
    rng = np.random.default_rng(9)
    step = 0.5

    def chain2(lp, n):
        th = np.cumsum(rng.normal(scale=np.sqrt(step / lp), size=n)) + rng.uniform(0, 2 * np.pi)
        return np.column_stack([np.cumsum(np.cos(th)), np.cumsum(np.sin(th)), np.zeros(n)]) * step

    def chain3(lp, n):
        t = rng.normal(size=3)
        t /= np.linalg.norm(t)
        T = np.empty((n, 3))
        for i in range(n):
            T[i] = t
            v = rng.normal(size=3)
            v -= v.dot(t) * t
            t = t + np.sqrt(step / lp) * v
            t /= np.linalg.norm(t)
        q = np.cumsum(T, axis=0) * step
        q[:, 2] = 0.0
        return q

    k2 = PZ.angle_kurtosis([chain2(100.0, 600) for _ in range(150)], (10.0, 40.0))
    k3 = PZ.angle_kurtosis([chain3(100.0, 600) for _ in range(150)], (10.0, 40.0))
    print(f"kurtosis flat {k2}, projected {k3}")
    assert k2[10.0] == pytest.approx(3.0, abs=0.25) and k2[40.0] == pytest.approx(3.0, abs=0.25)
    assert k3[10.0] > 4.5
    x = np.arange(0.0, 50.0, 5.0)
    m = PZ.easyworm_matrices(np.column_stack([x, 0.5 * x]))
    assert np.allclose(m["corel"][:, 0], 1.0) and np.allclose(m["wormlike"][:, 0], m["wormlike"][:, 1])
    assert np.allclose(m["deviations"][:, 0], 0.0, atol=1e-9)
    N = len(x)
    assert len(m["corel"]) == len(m["wormlike"]) == len(m["deviations"]) == (N - 2) * (N - 1) // 2
    rho, phi = 40.0, np.radians(4.0)
    a = np.arange(30) * phi
    m = PZ.easyworm_matrices(np.column_stack([rho * np.cos(a), rho * np.sin(a)]))
    n2 = len(a) - 2                                                   # rows of the secants over 2 segments come first
    first_n4 = n2 + (len(a) - 3)                                      # first secant over 4 segments
    d, sec = m["deviations"][first_n4]
    assert sec == pytest.approx(2 * rho * np.sin(2 * phi), rel=1e-9)
    sag = rho * (1 - np.cos(2 * phi))                                 # the midpoint of the arc is a chain point; Easyworm1 refines the
    assert sag * 0.998 < d <= sag                                     # vertex distance to the line through it and a neighbour (slightly less)
    seg = 2 * rho * np.sin(phi / 2)
    assert m["wormlike"][0, 1] == pytest.approx(seg) and m["corel"][0, 0] == pytest.approx(np.cos(phi))
    f = tmp_path / "test_ew1.mat"
    n = PZ.write_easyworm(f, [chain2(100.0, 400), chain2(100.0, 300)], interval_nm=5.0)
    d = loadmat(f)
    assert n == 2 and d["mat_wormlike"].shape == (1, 2) and d["mat_wormlike"].dtype.names == ("wormfib",)
    assert set(d) >= {"contour_lengths", "intervals_means", "intervals_sd", "bsplines_norm", "bsplines_norm2pl", "mat_deviations",
                      "mat_correlations", "mat_wormlike"}
    assert d["intervals_means"][0, 0]["meanitv_fib"][0, 0] == pytest.approx(5.0, rel=0.02)


def test_auswertung_dez_view_known_answer():
    """3D view of the December figures (scripts/auswertung_dez/_dez.py, user 2026-12-17): the eye lies at distance d = 1.15 R / sin(17.5 deg)
    from the box centre at azimuth +20 deg (towards +x from the front view along +y) and elevation +12 deg; network -> plot coordinates is a
    rotation (determinant +1, no mirror image); the box has 12 edges of the three side lengths; scale-bar length 1, 2 or 5 x 10^n nearest
    to a fifth of the field."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("_dez", Path(__file__).resolve().parents[1] / "scripts" / "auswertung_dez" / "_dez.py")
    Z = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(Z)
    L = (300.0, 300.0, 100.0)
    c, eye, d = Z.camera(L)
    R = 0.5 * np.linalg.norm(L)
    assert np.isclose(d, 1.15 * R / np.sin(np.radians(17.5)))
    v = eye - c
    assert np.isclose(np.linalg.norm(v), d)
    assert np.isclose(np.degrees(np.arcsin(v[2] / d)), 12.0)
    assert np.isclose(np.degrees(np.arctan2(v[0], -v[1])), 20.0)
    P = np.array([[0.0, 0, 0], [1, 0, 0], [0, 1, 0], [0, 0, 1]])
    Q = Z.plot_coords([P], *L)[0]
    assert np.allclose(Q[0], [0, 300, 100])
    assert np.isclose(np.linalg.det(Q[1:] - Q[0]), 1.0)
    edges = Z.box_edges(L)
    assert len(edges) == 12
    assert sorted(np.round([np.linalg.norm(b - a) for a, b in edges]).tolist()) == [100.0] * 4 + [300.0] * 8
    assert Z.nice_length(784.0) == 200.0 and Z.nice_length(300.0) == 50.0 and Z.nice_length(2.6e5) == 50000.0


def test_emsd_power_fit_known_answer():
    """emsd_fit.emsd_power_fit (SPT eMSD estimator, 2026-12-17): an exact power law MSD = 6 D t^n over log-spaced times returns D and n
    exactly; only points inside the window count; 2D convention MSD = 4 D t^n with dim = 2; fewer than 4 points in the window raise."""
    from hydrosim import emsd_fit
    t = np.geomspace(1e-4, 1.0, 40)
    for D, n in ((2.0e5, 1.0), (3.0e4, 0.8), (1.0e3, 0.5)):
        msd = 6 * D * t ** n
        msd[t > 0.2] *= 0.1                               # outside the window: must not influence the fit
        r = emsd_fit.emsd_power_fit(t, msd, 0.01, 0.1, dim=3)
        assert np.isclose(r["D"], D, rtol=1e-9) and np.isclose(r["n"], n, rtol=1e-9) and r["n_se"] < 1e-9
        assert r["points"] == int(((t >= 0.01) & (t <= 0.1)).sum())
        r2 = emsd_fit.emsd_power_fit(t, 4 * D * t ** n, 0.01, 0.1, dim=2)
        assert np.isclose(r2["D"], D, rtol=1e-9)
    rng = np.random.default_rng(3)
    noisy = 6 * 5e4 * t ** 0.9 * np.exp(rng.normal(0, 0.02, t.size))
    r = emsd_fit.emsd_power_fit(t, noisy, 1e-3, 1.0)
    assert abs(r["n"] - 0.9) < 3 * r["n_se"] + 1e-3 and abs(np.log(r["D"] / 5e4)) < 3 * r["D_se"] / r["D"] + 1e-3
    with pytest.raises(ValueError):
        emsd_fit.emsd_power_fit(t, 6 * t, 0.5, 0.6)


def test_lambda_spt_abgleich_known_answer():
    """lambda* of scripts/auswertung_dez/lambda_spt_abgleich.py (2026-12-17): on a straight line y = 0.1 + 0.5 (lambda - 1) the crossing
    of y = 0.15 is lambda 1.1, outside the range nan, a non-increasing curve raises; two sizes whose targets both lie on their lines at
    lambda 1.17 give the chi2 minimum 1.17 with chi2 ~ 0, and the 1-sigma range widens with the errors."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("lsa", Path(__file__).resolve().parents[1] / "scripts" / "auswertung_dez" / "lambda_spt_abgleich.py")
    M = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(M)
    lams = np.array([1.0, 1.1, 1.2, 1.3])
    y = 0.1 + 0.5 * (lams - 1)
    assert np.isclose(M.crossing(lams, y, 0.15), 1.1) and np.isclose(M.crossing(lams, y, 0.2125), 1.225)
    assert np.isnan(M.crossing(lams, y, 0.5))
    with pytest.raises(ValueError):
        M.crossing(lams, y[::-1], 0.15)
    y2 = 0.03 + 0.4 * (lams - 1)
    t = [0.1 + 0.5 * 0.17, 0.03 + 0.4 * 0.17]
    lam, lo, hi, c2, _, _ = M.joint_lambda(lams, [y, y2], [np.full(4, 0.001)] * 2, t, [0.001, 0.001])
    assert abs(lam - 1.17) <= M.GRID_STEP and c2 < 1e-6 and lo < lam < hi
    _, lo2, hi2, _, _, _ = M.joint_lambda(lams, [y, y2], [np.full(4, 0.01)] * 2, t, [0.01, 0.01])
    assert hi2 - lo2 > hi - lo


def test_poren_3d_waende_known_answer():
    """Walled 3D pore size of scripts/auswertung_dez/poren_3d_waende.py (2026-12-17): in an empty cube of side a with walls on all faces
    the mean distance to the nearest face is a/8, so d_EDM,3D (factor 8) = a (grid 0.5 nm: within 5 %); the central column of half
    the width (lateral walls farther away) gives a larger value."""
    import importlib.util
    from hydrosim.recon import pores3d as RP
    spec = importlib.util.spec_from_file_location("p3w", Path(__file__).resolve().parents[1] / "scripts" / "auswertung_dez" / "poren_3d_waende.py")
    M = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(M)
    a, h = 40.0, 0.5
    F, zc = RP.slab_field([], a, a, a, h, 0.0, z_top_pad=0.0)
    d, solid = M.window_edm(F, zc, h, (a, a), a, a, 8.0)
    assert abs(d - a) / a < 0.05 and solid < 6.5 / (a / h + 1)      # only the nodes on the six faces have distance 0
    d_mid, _ = M.window_edm(F, zc, h, (a, a), a, a / 2, 8.0)
    assert d_mid > d
    lam = 1.2                                                          # expanded networks (2026-12-22): affine stretch -> lambda a
    rods, (W, H, D), win = M.stretch([np.array([[0.0, 0.0, 1.0], [10.0, 0.0, 1.0]])], (a, a, a), a, lam)
    assert np.allclose(rods[0], [[0.0, 0.0, lam], [10.0 * lam, 0.0, lam]]) and np.isclose(W, lam * a) and np.isclose(win, lam * a)
    F2, zc2 = RP.slab_field([], W, H, D, h, 0.0, z_top_pad=0.0)
    d2, _ = M.window_edm(F2, zc2, h, (W, H), D, win, 8.0)
    assert abs(d2 - lam * a) / (lam * a) < 0.05


def test_long_run_start_rule_closed_pockets_only(monkeypatch):
    """Start rule of the long BD (netzwerke_diffusion.start_rule; user, 2026-12-18: particles "in alle Poren ..., sofern sie
    reinpassen, nicht ob sie sich bewegen"): a box with only the two closed pockets of _channel_and_pockets (radius 6 and 5 nm, no
    percolating cluster) is simulated under the new rule and was "stuck" under the rule of 2026-12-09. Known answers for a = 1 nm:
    share of tracers in the larger pocket (6 - a)^3 / ((6 - a)^3 + (5 - a)^3) = 125/189 = 0.661; long-time MSD = 6/5 R'^2 per
    pocket (two uniform points in a sphere of radius R' = R - a), weighted 6/5 (125 * 25 + 64 * 16) / 189 = 26.34 nm^2; D/D0 -> 0."""
    from hydrosim import config as C
    from hydrosim import mobility
    import scripts.netzwerke.netzwerke_diffusion as ND
    n, a = 40, 1.0
    g = np.arange(n, dtype=np.float64)
    X, Y, Z = np.meshgrid(g, g, g, indexing="ij")

    def mi(d):
        return d - n * np.round(d / n)
    s1 = 6.0 - np.sqrt(mi(X - 30) ** 2 + mi(Y - 30) ** 2 + mi(Z - 30) ** 2)
    s2 = 5.0 - np.sqrt(mi(X - 0) ** 2 + mi(Y - 30) ** 2 + mi(Z - 10) ** 2)
    F = np.maximum(s1, s2).astype(np.float32)
    lab_wraps = mobility.wrapping_components(F > a)
    assert not lab_wraps[1].any()
    monkeypatch.setattr(C, "NET_LONG_START_ALL_PORES", True)
    assert ND.start_rule(F, a, C.GD_LONG_SIGMA_NM, lab_wraps) is None
    monkeypatch.setattr(C, "NET_LONG_START_ALL_PORES", False)
    assert ND.start_rule(F, a, C.GD_LONG_SIGMA_NM, lab_wraps)["status"] == "stuck"
    assert ND.start_rule(F, 5.5, C.GD_LONG_SIGMA_NM, lab_wraps)["status"] == "no room"
    res = diffusion.simulate(F, 1.0, (n, n, n), 2 * a, n_particles=8192, total_steps=60_000, n_records=24, seed=7)
    start = mobility.start_positions(F, 1.0, (n, n, n), 2 * a, 8192, 7)                # same seed and kernel as simulate
    share = float(np.mean(np.linalg.norm(mi(start - np.array([30.0, 30.0, 30.0])), axis=1) < 6.0))
    plateau = float(np.mean(res["msd"][-6:]))
    d_all, e_all = diffusion.d_eff_ratio(res)
    print(f"\npockets only: share in large pocket {share:.4f} (true 0.6614), MSD plateau {plateau:.2f} nm^2 (true 26.34), "
          f"D/D0 {d_all:.5f} +- {e_all:.5f} (true 0)")
    assert abs(share - 125 / 189) < 0.03
    assert abs(plateau - 1.2 * (125 * 25 + 64 * 16) / 189) < 0.1 * 26.34
    assert abs(d_all) < 0.01


def test_flat_tube_known_answer():
    """scripts/auswertung_dez/_three.flat_tube: straight tube (r 5, length 40) with flat ends: closed, outward faces (signed volume of
    the mesh = area of the 64-gon x length), all vertices between the end planes."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "auswertung_dez"))
    import _three as T3
    p = np.column_stack([np.linspace(0, 40, 41), np.zeros(41), np.full(41, -7.0)])
    V, N, F, z = T3.flat_tube(p, 5.0)
    a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
    vol = np.einsum("ij,ij->i", a, np.cross(b, c)).sum() / 6
    true = 0.5 * 64 * 25 * np.sin(2 * np.pi / 64) * 40
    print(f"\nflat tube: volume {vol:.3f} (true {true:.3f})")
    assert abs(vol - true) < 1e-6 * true
    assert V[:, 0].min() > -1e-9 and V[:, 0].max() < 40 + 1e-9
    assert np.all(np.einsum("ij,ij->i", np.cross(b - a, c - a), N[F[:, 0]]) > 0)
    assert np.allclose(z, -7.0)


def test_fit_rect_known_answer():
    """scripts/auswertung_dez/_three.fit_rect: camera straight down on a 400 x 200 nm box, image 1000 x 600 px. After the fit the box
    corners and the bar lie inside the 600 top rows with the margin, centred left/right; the box is width-limited, so its projected
    width is 1000 - 2 margin px; eye, direction and angle are unchanged."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "auswertung_dez"))
    import _three as T3
    cam = {"position": [200.0, -100.0, 3000.0], "focal_point": [200.0, -100.0, 0.0], "up": [0, 1, 0], "view_angle_deg": 30.0}
    P = np.array([[x, y, 0.0] for x in (0.0, 400.0) for y in (0.0, -200.0)])
    bar = np.array([[300.0, -210.0, 0.0], [380.0, -210.0, 0.0]])
    out = T3.fit_rect(cam, P, bar, 1000, 600, 20.0, margin=0.02)
    q, b = T3.project(P, out, 1000), T3.project(bar, out, 1000)
    print(f"\nfit_rect: x {q[:, 0].min():.2f}-{q[:, 0].max():.2f}, y {q[:, 1].min():.2f}-{max(q[:, 1].max(), b[:, 1].max()):.2f} px")
    assert out["position"] == cam["position"] and out["view_angle_deg"] == 30.0
    assert abs(q[:, 0].min() - 12.0) < 1e-6 and abs(q[:, 0].max() - 988.0) < 1e-6
    lo, hi = q[:, 1].min(), max(q[:, 1].max(), b[:, 1].max()) + 20.0
    assert lo >= 12.0 - 1e-6 and hi <= 588.0 + 1e-6 and abs((lo - 0) - (600 - hi)) < 1e-6


def test_volumenanteil_skalierung_known_answer():
    """scripts/auswertung_dez/volumenanteil_skalierung.scale: a network with 8 x the native volume fraction must be expanded by lambda 2
    (phi = phi_0 / lambda^3 with kept contour length and diameter, as hydrosim.expand), linear shrinkage 50 %, volume 87.5 %; the
    native volume fraction of 20 mg/mL at 1.35 g/cm^3 is 0.01481; expanding a reconstructed tube network by lambda divides its phi
    by lambda^3, so scale() of the expanded network gives 1."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "auswertung_dez"))
    import volumenanteil_skalierung as VS
    from hydrosim import config as C
    lam, s, v = VS.scale(8 * 0.0148, 0.0148)
    assert abs(lam - 2.0) < 1e-12 and abs(s - 0.5) < 1e-12 and abs(v - 0.875) < 1e-12
    pn = C.polymer_volume_fraction(20.0)
    assert abs(pn - 20.0 / 1350.0) < 1e-12
    L, r, lam0 = 3000.0, 5.0, 1.7                      # one straight tube of contour L in a box, then expanded by lam0 (contour kept)
    V0 = (L * np.pi * r ** 2) / (pn * lam0 ** 3)        # box volume so that phi = pn x lam0^3
    phi0 = L * np.pi * r ** 2 / V0
    lam1, _, _ = VS.scale(L * np.pi * r ** 2 / (V0 * lam0 ** 3), pn)
    print(f"\nvolume fraction scaling: lambda {VS.scale(phi0, pn)[0]:.6f} (true {lam0}), after expansion {lam1:.6f} (true 1)")
    assert abs(VS.scale(phi0, pn)[0] - lam0) < 1e-9 and abs(lam1 - 1.0) < 1e-9


def test_depth_order_scene_known_answer():
    """recon/order_scene.DepthOrderScene: two crossing rods of brightness 0.8 and 0.4. Far apart in depth the crossing
    pixel shows the upper rod only, also when it is only 0.1 nm higher (no shining through) and over its whole opaque width: the overlap
    region equals the image of the upper rod alone up to 8 nm from its centre line. A lower rod whose depth crosses that of the upper
    one inside the region stays below throughout. Away from the crossing the image equals that of AlphaScene."""
    import torch
    from hydrosim.recon import order_scene as GT
    from hydrosim import config as C
    lines = [np.array([[5.0, 40.0], [75.0, 40.0]]), np.array([[40.0, 5.0], [40.0, 75.0]])]
    args = ((81, 81), lines, 1.0, C.OCC_GLOCKE_SIGMA_LAW, C.OCC_GLOCKE_ONSET, C.OCC_GLOCKE_RAMP_NM, 0.25, ((np.inf, 2),), 50.0)
    s_k = torch.tensor([0.8, 0.8, 0.4, 0.4], dtype=torch.float64)
    sc, old = GT.DepthOrderScene(*args), GT.OF.AlphaScene(*args)
    G = torch.zeros(sc.bg_shape, dtype=torch.float64)
    ref = old.render_alpha(s_k, G, 1.0).numpy().reshape(81, 81)
    alone = [GT.OF.AlphaScene(args[0], [q], *args[2:]).render_alpha(torch.full((2,), v, dtype=torch.float64), G, 1.0).numpy().reshape(81, 81)
             for q, v in zip(lines, (0.8, 0.4))]
    for z, want in (((0, 0, 60, 60), 0.8), ((60, 60, 0, 0), 0.4), ((9, 9, 9.1, 9.1), 0.8), ((9.1, 9.1, 9, 9), 0.4), ((0, 17, 9, 9), 0.8)):
        sc.set_order(z)
        im = sc.render_alpha(s_k, G, 1.0).numpy().reshape(81, 81)
        print(f"\norder {z}: crossing {im[40, 40]:.5f} (true {want})")
        assert abs(im[40, 40] - want) < 1e-6
        assert np.allclose(im[:, 60:], ref[:, 60:], atol=1e-9)
        strip = (slice(33, 48), slice(28, 53)) if want == 0.8 else (slice(28, 53), slice(33, 48))
        assert np.allclose(im[strip], alone[0 if want == 0.8 else 1][strip], atol=1e-9)
    # three rods a over b (8 nm), c over a (5 nm), b over c (3 nm): a cycle; the least clear region b-c is turned as a whole, c on top of b
    tri = [np.array([[5.0, 30.0], [75.0, 30.0]]), np.array([[20.0, 5.0], [50.0, 75.0]]), np.array([[60.0, 5.0], [30.0, 75.0]])]
    cyc = GT.DepthOrderScene(args[0], tri, *args[2:])
    cyc.set_order([0.0, 60.0, 30.0, 30.0, 33.0, 33.0])
    assert (cyc.n_regions, cyc.n_turned) == (3, 1)
    im = cyc.render_alpha(torch.tensor([0.8, 0.8, 0.6, 0.6, 0.4, 0.4], dtype=torch.float64), G, 1.0).numpy().reshape(81, 81)
    assert im[52, 40] == pytest.approx(0.4, abs=0.01) and im[30, 31] == pytest.approx(0.8, abs=0.01) and im[30, 49] == pytest.approx(0.4, abs=0.01)


def test_depth_clip_to_d_known_answer(tmp_path, monkeypatch):
    """NET_DEPTH_CLIP_TO_D (user 2026-12-22): ladder_depth with 9 nm = the visible depth of a V1 fit made with 9 nm (90 nm stays 90 nm);
    depth_law carries z_max_nm = D; gauss_depth = width sqrt(ln(I0 / I)) below D and exactly D for darker lines (I0 0.8785, width
    0.7659 D: I = 0.5 -> 0.7659 * 90 * sqrt(ln 1.757) = 51.8 nm; I = 0.05 -> 0.7659 * 90 * 1.6935 = 116.7 nm -> 90 nm); without the
    clip the law reaches 116.7 nm."""
    import json as _json
    from hydrosim.recon import netzwerke as NW
    d = tmp_path / "Bilder" / "x"
    d.mkdir(parents=True)
    (d / "summary.json").write_text(_json.dumps({"visible_depth_nm": 90.0, "thickness_assumed_nm": 9.0}), encoding="utf-8")
    monkeypatch.setattr(NW.C, "TORCH_SIM_ARCHIVE", tmp_path)
    monkeypatch.setattr(NW.C, "NET_DEPTH_THICKNESS_NM", 9.0)
    monkeypatch.setattr(NW.C, "NET_DEPTH_CLIP_TO_D", True)
    law = NW.depth_law("x", "gauss_ladder")
    assert NW.ladder_depth("x") == pytest.approx(90.0)
    assert law["z_max_nm"] == pytest.approx(90.0)
    w = NW.C.NET_DEPTH_WIDTH_PER_D * 90.0
    I0 = NW.C.NET_DEPTH_LAW["I0"]
    assert NW.gauss_depth(0.5, law) == pytest.approx(w * np.sqrt(np.log(I0 / 0.5)))
    assert w * np.sqrt(np.log(I0 / 0.05)) > 110.0
    assert NW.gauss_depth(0.05, law) == pytest.approx(90.0)
    assert NW.gauss_depth(np.array([0.01, 0.9]), law) == pytest.approx([90.0, 0.0])
    monkeypatch.setattr(NW.C, "NET_DEPTH_CLIP_TO_D", False)
    free = NW.depth_law("x", "gauss_ladder")
    assert "z_max_nm" not in free
    assert NW.gauss_depth(0.05, free) == pytest.approx(w * np.sqrt(np.log(I0 / 0.05)))


def test_depth_law_ladder_and_bending_known_answer(tmp_path, monkeypatch):
    """ladder_depth: 90 nm visible depth fitted with 9 nm fibrils = 100 nm for 10 nm; an image without V1 fit raises. depth_law:
    width = 0.7659 D and bend_nm4 = Lp S with S = noise_per_D2_nm D^2. knot_fit with the bending penalty mu: a straight line stays
    exact for any mu; mu -> 0 is the plain fit; mu -> inf the least-squares straight line; a cosine with free ends and many knots
    (cos(q s), q = 2 pi n / L, amplitude 10 nm) is damped by 1 / (1 + mu q^4) in the middle; the energy of the fit is a minimum."""
    import json as _json
    from hydrosim.recon import netzwerke as NW
    d = tmp_path / "Bilder" / "x"
    d.mkdir(parents=True)
    (d / "summary.json").write_text(_json.dumps({"visible_depth_nm": 90.0, "thickness_assumed_nm": 9.0}), encoding="utf-8")
    monkeypatch.setattr(NW.C, "TORCH_SIM_ARCHIVE", tmp_path)
    monkeypatch.setattr(NW.C, "NET_DEPTH_THICKNESS_NM", 10.0)
    monkeypatch.setattr(NW.C, "NET_DEPTH_BEND", {"Lp_nm": 60.0, "noise_per_D2_nm": 0.02})
    assert NW.ladder_depth("x") == pytest.approx(100.0)
    law = NW.depth_law("x", "gauss_ladder")
    assert law["width_nm"] == pytest.approx(100.0 * NW.C.NET_DEPTH_WIDTH_PER_D)
    assert law["bend_nm4"] == pytest.approx(60.0 * 0.02 * 100.0 ** 2)
    assert NW.depth_law("x", "gauss")["bend_nm4"] == 0.0
    with pytest.raises(FileNotFoundError):
        NW.depth_law("no_v1", "gauss_ladder")

    s = np.linspace(0.0, 800.0, 1601)
    xy = np.column_stack([s, np.zeros_like(s)])
    line = 30.0 + 0.1 * s
    for mu in (1e2, 1e5, 1e9):
        assert NW.knot_fit(xy, line, 6, mu) == pytest.approx(line, abs=1e-6)
    z = 50.0 + 10.0 * np.cos(2 * np.pi * 8 * s / 800.0)                     # wavelength 100 nm
    assert NW.knot_fit(xy, z, 81, 1e-6) == pytest.approx(NW.knot_fit(xy, z, 81), abs=1e-6)
    wavy = z + 0.05 * s
    assert NW.knot_fit(xy, wavy, 81, 1e14) == pytest.approx(np.polyval(np.polyfit(s, wavy, 1), s), abs=0.05)
    mu, q = 5e4, 2 * np.pi / 100.0
    mid = (s > 300) & (s < 500)
    f = NW.knot_fit(xy, z, 81, mu)
    assert 0.5 * np.ptp(f[mid]) == pytest.approx(10.0 / (1 + mu * q ** 4), rel=0.02)

    def energy(v):
        return np.trapezoid((v - z) ** 2, s) + mu * np.trapezoid(np.gradient(np.gradient(v, s), s)[2:-2] ** 2, s[2:-2])
    assert energy(f) < energy(NW.knot_fit(xy, z, 81, 0.7 * mu)) and energy(f) < energy(NW.knot_fit(xy, z, 81, 1.4 * mu))


def test_states_of_other_depth_law_archived(tmp_path, monkeypatch):
    """netzwerke_diffusion.archive_other_law: a state folder without (or with another) depth_law.json is moved whole to the archive
    and a folder with the current law starts; a folder of the current law stays."""
    import sys as _sys
    scripts = Path(__file__).resolve().parents[1] / "scripts"
    monkeypatch.setattr(_sys, "path", [str(scripts / "netzwerke"), str(scripts / "diffusion"), *_sys.path])
    import netzwerke_diffusion as ND
    monkeypatch.setattr(ND, "ROOT", tmp_path / "Zustaende")
    law = {"law": "gauss_ladder", "width_nm": 70.0}
    monkeypatch.setattr(ND, "law_record", lambda image: dict(law))
    d = tmp_path / "Zustaende" / "gauss" / "x"
    (d / "lam1.000000").mkdir(parents=True)
    (d / "lam1.000000" / "state.json").write_text("{}", encoding="utf-8")
    assert ND.archive_other_law(d, "x") is True
    assert len(list((tmp_path / "Zustaende_Alt_Tiefengesetz").glob("*/gauss/x/lam1.000000/state.json"))) == 1
    assert [p.name for p in d.iterdir()] == ["depth_law.json"]
    assert ND.archive_other_law(d, "x") is False
    law["width_nm"] = 71.0
    assert ND.law_current(d, "x") is False


def test_tiefe_v1_v3_known_answer():
    """scripts/auswertung_dez/tiefe_v1_v3_stuetzstellen: a line offset by 5 nm and tilted by 0.3 nm/nm gives exactly these parts (tilt RMS =
    0.3 L / sqrt(12)), offset^2 + tilt^2 + shape^2 = mean(dt^2), inclinations 0 and atan 0.3; two crossing fibrils: every point is matched
    to its own fibril also at the crossing, one crossing is found and a swapped order is reported as swapped."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "auswertung_dez"))
    import tiefe_v1_v3_stuetzstellen as TV
    s = np.linspace(0.0, 100.0, 2001)
    p = TV.split_dt(s, np.full_like(s, 20.0), 25.0 + 0.3 * (s - 50.0))
    assert p["offset_nm"] == pytest.approx(5.0) and p["tilt_nm"] == pytest.approx(30.0 / np.sqrt(12.0), rel=1e-3)
    assert p["shape_nm"] < 1e-9 and p["incl_v1_deg"] == pytest.approx(0.0, abs=1e-9)
    assert p["incl_v3_deg"] == pytest.approx(np.degrees(np.arctan(0.3)))
    q = TV.split_dt(s, np.zeros_like(s), 3.0 + 0.1 * s + 4.0 * np.sin(s / 7.0))
    assert q["offset_nm"] ** 2 + q["tilt_nm"] ** 2 + q["shape_nm"] ** 2 == pytest.approx(q["dt_rms_nm"] ** 2)
    a, b = np.array([[0.0, 50.0], [100.0, 50.0]]), np.array([[50.0, 0.0], [50.0, 100.0]])

    def net(za, zb, shift=0.0):
        return TV.sample([np.column_stack([a + shift, [za, za]]), np.column_stack([b + shift, [zb, zb]])])
    V1, V3 = net(10.0, 40.0, 1.0), net(30.0, 22.0)
    m = TV.match(V1, V3)
    assert np.all(m >= 0) and np.array_equal(V1["line"][m], V3["line"])
    X = TV.crossings(V1, V3, m)
    assert len(X) == 1 and X.dz_v1_nm[0] == pytest.approx(-30.0) and X.dz_v3_nm[0] == pytest.approx(8.0)
    assert np.hypot(X.x_nm[0] - 50.0, X.y_nm[0] - 50.0) <= 1.0


def test_crossing_order_image_known_answer():
    """recon/crossing_order.image_order on a synthetic image: fibril a (axis brightness 0.8) crosses b (0.4) at right angles, a on top or b
    on top: the drawn order is found with a ratio far above the threshold; two fibrils of equal brightness and an L-shaped junction
    (no arm beyond the other line) are not judged as a clear crossing."""
    from hydrosim.recon import crossing_order as CO
    px, sig = 0.5, 4.2
    yy, xx = np.mgrid[0:240, 0:240] * px
    t = np.arange(10.0, 110.0, 0.5)
    a, b = np.column_stack([t, np.full_like(t, 60.0)]), np.column_stack([np.full_like(t, 60.0), t])

    def draw(Ia, Ib, a_top):
        A, B = Ia * np.exp(-0.5 * ((yy - 60) / sig) ** 2), Ib * np.exp(-0.5 * ((xx - 60) / sig) ** 2)
        oa, ob = np.abs(yy - 60) <= 8, np.abs(xx - 60) <= 8
        return np.where(oa & (a_top | ~ob), A, np.where(ob, B, 0.0))
    X = CO.x_crossings([a, b], 5.0)
    assert len(X) == 1 and X[0][:2] == (0, 1)
    for a_top in (True, False):
        r = CO.image_order(1000.0 * draw(0.8, 0.4, a_top), [a, b], px, 1000.0, X, sig, 5.0, 10.0)[0]
        print(f"\na on top {a_top}: upper {r['upper']}, ratio {r['ratio']:.1f}, axis {r['Ia']:.3f} {r['Ib']:.3f}")
        assert r["upper"] == (0 if a_top else 1) and r["ratio"] > 5
        assert r["Ia"] > 1.5 * r["Ib"]                       # 0.8 and 0.4; the hidden one is read low next to the dark rim
    noise = np.random.default_rng(0).normal(0, 0.05, xx.shape)
    flat = 0.5 * np.exp(-0.5 * (np.minimum(np.abs(yy - 60), np.abs(xx - 60)) / sig) ** 2) + noise       # symmetric: no order visible
    assert CO.image_order(flat, [a, b], px, 1.0, X, sig, 5.0, 10.0)[0]["ratio"] < 1.5
    assert CO.x_crossings([a, b[t <= 60.0]], 5.0) == []


def test_crossing_order_fit_depths_known_answer():
    """recon/crossing_order.fit_depths: without conditions equal to netzwerke.knot_fit with bend = Lp x noise; two equal straight lines at
    20 and 14 nm with the condition that the first is on top by 10 nm end at 12 and 22 nm (least squares: same mean, equal shares); a
    condition that already holds changes nothing; contradicting conditions stay finite; z >= 0."""
    from hydrosim.recon import crossing_order as CO, netzwerke as NW
    s = np.arange(0.0, 100.5, 0.5)
    a, b = np.column_stack([s, np.full_like(s, 50.0)]), np.column_stack([np.full_like(s, 50.0), s])
    wave = 30.0 + 0.1 * s + 5.0 * np.sin(s / 9.0)
    z = CO.fit_depths([a, b], [wave, wave], [6, 6], 900.0, 63.0, [], 10.0)
    assert z[0] == pytest.approx(NW.knot_fit(a, wave, 6, 63.0 * 900.0), abs=1e-6)
    za, zb = np.full_like(s, 20.0), np.full_like(s, 14.0)
    z = CO.fit_depths([a, b], [za, zb], [2, 2], 100.0, 63.0, [(0, 100, 1, 100)], 10.0)
    assert z[0] == pytest.approx(np.full_like(s, 12.0), abs=0.05) and z[1] == pytest.approx(np.full_like(s, 22.0), abs=0.05)
    z = CO.fit_depths([a, b], [zb, za + 10], [2, 2], 100.0, 63.0, [(0, 100, 1, 100)], 10.0)
    assert z[0] == pytest.approx(zb, abs=1e-6) and z[1] == pytest.approx(za + 10, abs=1e-6)
    z = CO.fit_depths([a, b], [za, zb], [2, 2], 100.0, 63.0, [(0, 100, 1, 100), (1, 100, 0, 100)], 10.0)
    assert np.all(np.isfinite(z)) and z[0][100] == pytest.approx(17.0, abs=0.1) and z[1][100] == pytest.approx(17.0, abs=0.1)
    z = CO.fit_depths([a, b], [np.full_like(s, 2.0), np.full_like(s, 1.0)], [2, 2], 100.0, 63.0, [(0, 100, 1, 100)], 10.0)
    assert z[0].min() >= 0 and z[1][100] - z[0][100] == pytest.approx(10.0, abs=0.2)       # slack 0.1 nm per condition


def test_state_dir_v3_42mg_known_answer():
    """hydrosim.recon.netzwerke.state_dir (2026-12-22): the 20 mg/mL networks (NET_IMAGES) and the 42 mg/mL networks of NET_IMAGES_42 have
    V3 states in NET_STATE_OUT/<RECON_PIPELINE>/<image>/lam<lambda>; a 42 mg/mL image outside NET_IMAGES_42 still reads the frozen V1
    archive TORCH_SIM_ARCHIVE/Zustaende (never written)."""
    from pathlib import Path
    from hydrosim import config as C
    from hydrosim.recon import netzwerke as NW
    im20, im42 = C.NET_IMAGES[0], C.NET_IMAGES_42[0]
    other = next(i for i in C.GD_RECON_IMAGES_42 if i not in C.NET_IMAGES_42)
    assert NW.state_dir(im20, 1.1) == Path(C.NET_STATE_OUT) / C.RECON_PIPELINE / im20 / "lam1.100000"
    assert NW.state_dir(im42, 1.0) == Path(C.NET_STATE_OUT) / C.RECON_PIPELINE / im42 / "lam1.000000"
    assert NW.state_pipeline(im42) == C.RECON_PIPELINE
    assert NW.state_dir(other, 1.0) == Path(C.TORCH_SIM_ARCHIVE) / "Zustaende" / other / "lam1.000000"
    assert NW.state_pipeline(other) == "torch"
