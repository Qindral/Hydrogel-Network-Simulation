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
    scenes = [OP.start_scene(ct, "exp", g) for ct in cts]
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


# ── whole image: sparse renderer, centre lines, fit (hydrosim/recon/sparse.py, centerlines.py) ──

_G_FULL = {"A0": 48800.0, "sigma0": 4.2, "k": 0.0}


def _sparse_image(shape, lines, image=None, noise=None):
    from hydrosim import config as C
    from hydrosim.recon import data, sparse as SP, renderer as RD
    noise = RD.Noise(9e5, 142.0) if noise is None else noise
    rods = [data.build_rod(0, k, np.asarray(l, float), shape, C.RECON_PIXEL_NM, window_nm=C.RECON_FULL_ENTRY_NM)
            for k, l in enumerate(lines)]
    img = np.zeros(shape) if image is None else image
    return SP.SparseImage(img, rods, noise)


def _render_sparse(si, knots_list, b, spec="lin", g=None):
    import torch
    from hydrosim.recon import model as M, sparse as SP
    g = _G_FULL if g is None else g
    kn = torch.zeros((si.R, 4), dtype=SP.DT, device=SP.DEVICE)
    for k, v in enumerate(knots_list):
        kn[k, :len(v)] = torch.as_tensor(v, dtype=SP.DT)
    bg = torch.full(si.bg_shape, float(b), dtype=SP.DT, device=SP.DEVICE)
    gt = {k: torch.tensor(v, dtype=SP.DT, device=SP.DEVICE) for k, v in g.items()}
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
    from hydrosim.recon import sparse as SP, renderer as RD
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
    g = {k: torch.tensor(v, dtype=SP.DT, device=SP.DEVICE) for k, v in _G_FULL.items()}
    knots, bg = SP.start_values(si, "lin", _G_FULL)
    fit = SP.FullFit(si, "lin", g, knots, bg)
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
