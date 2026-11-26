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
    from hydrosim.recon import joint as JT, renderer as RD, renderer_sparse as SP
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
    from hydrosim.recon import fibres_iter as FI, model as M, renderer as RD, renderer_sparse as SP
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
    from hydrosim.recon import data, fibres_iter as FI, renderer as RD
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
    from hydrosim.recon.joint import clip_lines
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
    from hydrosim import printmodel as PM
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
    from hydrosim.recon import fibres_iter as FI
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


# ── Rod-renderer simplification (user plan 2026-11-24, recon/rod_models.py, recon/rod_protocol.py) ──
def _rod_g(**kw):
    from hydrosim.recon import rod_models as RM
    g = {"A0": 1.0, "lam": 1e12, "sigma0": 4.6, "k": 0.0, "r": 4.4, "beta": 1.0}
    g.update(kw)
    return RM.as_torch(g)


def test_rod_variant_beta0_equals_brightness_alpha():
    """beta = 0, no attenuation (lam -> inf): cylinder E = A0 alpha up to the quadrature error, also for the corrected variant
    (depth abs, sigma per node, stable alpha)."""
    import torch
    from hydrosim.recon import rod_models as RM
    d = torch.linspace(-25, 25, 501, dtype=torch.float64)
    for m in (RM.RodModel("cylinder", n_nodes=64), RM.RodModel("cylinder", depth="abs", sigma_per_node=True, stable_alpha=True, n_nodes=64)):
        g = _rod_g(beta=0.0, sigma0=1.2, r=6.0)
        E, alpha, _ = RM.rod_terms_v(m, g, torch.zeros_like(d), d)
        err = float((E - alpha).abs().max())
        print(f"\nbeta 0 limit ({m.depth}, stable {m.stable_alpha}): max |E - A0 alpha| = {err:.1e}")
        assert err < 2e-3


def test_rod_variant_sigma_to_zero_profile():
    """sigma -> 0: cylinder E -> A0 (1 - (d/r)^2)^(beta/2) inside the rod (beta = 0, 1, 2; many nodes)."""
    import torch
    from hydrosim.recon import rod_models as RM
    r = 5.0
    d = torch.linspace(-0.9 * r, 0.9 * r, 181, dtype=torch.float64)
    for beta in (0.0, 1.0, 2.0):
        g = _rod_g(beta=beta, sigma0=0.01 * r, r=r)
        E, _, _ = RM.rod_terms_v(RM.RodModel("cylinder", depth="abs", n_nodes=4000, stable_alpha=True), g, torch.zeros_like(d), d)
        true = (1 - (d / r) ** 2) ** (beta / 2)
        err = float((E - true).abs().max())
        print(f"\nsigma -> 0, beta {beta:g}: max error {err:.1e}")
        assert err < 1e-2


def test_rod_gauss_moment_small_rho():
    """rho = r / sigma <= 0.5: gauss_moment and cylinder differ by less than 0.1 % of the peak (beta 0, 1, 2; without and with
    attenuation over the surface depth); at rho = 1, beta = 0 the error is the plan's ~1.2 %."""
    import torch
    from hydrosim.recon import rod_models as RM
    d = torch.linspace(-30, 30, 2401, dtype=torch.float64)
    z = torch.zeros_like(d)
    worst = 0.0
    for lam in (1e12, 4.0, 1.0):
        for beta in (0.0, 1.0, 2.0):
            for rho in (0.25, 0.5):
                g = _rod_g(lam=lam, beta=beta, sigma0=4.6, r=rho * 4.6)
                Ec, _, _ = RM.rod_terms_v(RM.RodModel("cylinder", stable_alpha=True, n_nodes=64), g, z, d)
                Em, _, _ = RM.rod_terms_v(RM.RodModel("gauss_moment", n_nodes=64), g, z, d)
                worst = max(worst, float((Ec - Em).abs().max() / Ec.max()))
    g = _rod_g(beta=0.0, sigma0=4.6, r=4.6)
    Ec, _, _ = RM.rod_terms_v(RM.RodModel("cylinder", stable_alpha=True, n_nodes=64), g, z, d)
    Em, _, _ = RM.rod_terms_v(RM.RodModel("gauss_moment", n_nodes=64), g, z, d)
    e1 = float((Ec - Em).abs().max() / Ec.max())
    print(f"\ngauss_moment vs cylinder: rho <= 0.5 worst {100 * worst:.3f} % of the peak; rho 1, beta 0: {100 * e1:.2f} %")
    assert worst < 1e-3
    assert 0.010 < e1 < 0.014


def test_rod_gauss_moment_area():
    """Integral of E over d: cylinder = gauss_moment within 0.1 %; without attenuation F and m2 equal the plan's closed forms."""
    import torch
    from hydrosim.recon import rod_models as RM
    d = torch.linspace(-60, 60, 12001, dtype=torch.float64)
    z = torch.zeros_like(d)
    for lam in (1e12, 3.0):
        for beta in (0.0, 1.0, 2.0):
            g = _rod_g(lam=lam, beta=beta)
            Ec, _, _ = RM.rod_terms_v(RM.RodModel("cylinder", n_nodes=64), g, z, d)
            Em, _, _ = RM.rod_terms_v(RM.RodModel("gauss_moment", n_nodes=64), g, z, d)
            rel = abs(float(Ec.sum() - Em.sum()) / float(Ec.sum()))
            assert rel < 1e-3, (lam, beta, rel)
            if lam > 1e9:
                Fa, m2, _, _ = RM.surface_moments(RM.RodModel("gauss_moment", n_nodes=64), g)
                Fp, m2p = RM.plan_moments(4.4, beta)
                assert abs(float(Fa) / Fp - 1) < 1e-3 and abs(float(m2) / m2p - 1) < 1e-3, (beta, float(Fa), Fp, float(m2), m2p)
                assert abs(float(Ec.sum()) * 0.01 / Fp - 1) < 1e-3
    print("\narea cylinder = gauss_moment within 0.1 %, plan formulas for F and m2 reproduced (beta 0, 1, 2)")


def test_rod_depth_gradient_below_zero():
    """dE/dz at z < 0 (whole surface above the reference, no brightness change with z): zero with the status-quo clamp, non-zero
    with depth abs and free_asym (cylinder and gauss_moment)."""
    import torch
    from hydrosim.recon import rod_models as RM
    d = torch.tensor([0.0, 3.0, 6.0], dtype=torch.float64)
    out = {}
    for model in ("cylinder", "gauss_moment"):
        for depth in ("clamp", "abs", "free_asym"):
            g = _rod_g(k=0.3, k_neg=0.2)
            if depth != "free_asym":
                g.pop("k_neg")
            z = torch.full((3,), -20.0, dtype=torch.float64, requires_grad=True)
            m = RM.RodModel(model, depth=depth, stable_alpha=True, sigma_per_node=True)
            E, _, _ = RM.rod_terms_v(m, g, z, d)
            (gz,) = torch.autograd.grad(E.sum(), z)
            out[(model, depth)] = float(gz.abs().max())
    print("\n|dE/dz| at z = -20 nm:", {f"{a}/{b}": f"{v:.1e}" for (a, b), v in out.items()})
    for model in ("cylinder", "gauss_moment"):
        assert out[(model, "clamp")] < 1e-9                  # only the brightness term with lam = 1e12 remains (~1e-13)
        assert out[(model, "abs")] > 1e-4 and out[(model, "free_asym")] > 1e-4


def test_rod_alpha_stable_far_from_axis():
    """Cylinder opacity up to |d| = 50 sigma: finite, within [0, 1], non-increasing in |d|, symmetric, equal to the status-quo
    formula near the axis (no cancellation there)."""
    import torch
    from hydrosim.recon import rod_models as RM
    sig = torch.tensor(4.6, dtype=torch.float64)
    r = torch.tensor(4.4, dtype=torch.float64)
    d = torch.linspace(-50 * 4.6, 50 * 4.6, 20001, dtype=torch.float64)
    a = RM.cyl_alpha(RM.RodModel(stable_alpha=True), r, d, sig)
    a0 = RM.cyl_alpha(RM.RodModel(), r, d, sig)
    assert torch.isfinite(a).all() and float(a.min()) >= 0.0 and float(a.max()) <= 1.0
    half = a[d >= 0]
    assert bool((half[1:] <= half[:-1]).all())
    assert torch.allclose(a, a.flip(0), rtol=0, atol=1e-15)
    near = d.abs() < 5 * 4.6
    assert float((a - a0)[near].abs().max()) < 1e-12
    print(f"\nstable alpha: min {float(a.min()):.1e}, status quo min {float(a0.min()):.1e} (negative = sign error)")


def test_rod_image_render_matches_dense(monkeypatch):
    """Whole-image rendering of rod_models.render_image (status-quo cylinder and the corrected gauss_moment) equals the dense crop
    rendering render_v when the sparse cut-offs are lifted (entries over the whole image, occlusion pairs at any distance)."""
    import torch
    from hydrosim import config as C
    from hydrosim.recon import data, model as M, rod_models as RM, renderer as RD, renderer_sparse as SP
    _rod_default_pixel_config(monkeypatch)
    monkeypatch.setattr(C, "RECON_FULL_PAIR_NM", 1e4)
    shape = (70, 90)
    lines = [[[-0.5, 20.0], [89.5, 55.0]], [[30.0, 69.5], [70.0, -0.5]], [[10.0, 60.0], [40.0, 45.0]]]
    noise = RD.Noise(9e5, 142.0)
    crop = _rod_crop(1, shape, lines, image=np.random.default_rng(0).normal(20000, 1500, shape))
    ct = RD.CropTensors(crop, noise)
    rods = [data.build_rod(0, k, np.asarray(l, float), shape, C.RECON_PIXEL_NM, window_nm=1e4) for k, l in enumerate(lines)]
    si = SP.SparseImage(crop.image, rods, noise)
    g = {"A0": 110000.0, "lam": 3.4, "sigma0": 4.6, "k": 0.08, "r": 4.4, "beta": 1.0}
    kn = torch.zeros((3, 4), dtype=RD.DT)
    for k, (r, z) in enumerate(zip(crop.rods, (0.5, 2.0, 6.0))):
        kn[k, :r.n_knots] = torch.as_tensor(np.linspace(z, z + 1.5, r.n_knots), dtype=RD.DT)
    for m in (RM.RodModel(), RM.RodModel("gauss_moment", depth="abs", sigma_per_node=True, positive="softplus", stable_alpha=True)):
        gt = RM.as_torch(g)
        with torch.no_grad():
            dense = RM.render_v(ct, m, gt, M.Scene(kn, ct.mask, torch.tensor(3000.0, dtype=RD.DT)), torch.tensor(0.4, dtype=RD.DT)).numpy()
            kb = kn.to(B.DEVICE)
            z = (si.e_basis * kb[si.e_rod]).sum(-1) - 0.4
            gs = {k: v.to(B.DEVICE) for k, v in gt.items()}
            sparse = RM.render_image(si, m, gs, z, torch.full(si.bg_shape, 3000.0, dtype=RD.DT, device=B.DEVICE)).cpu().numpy()
        err = np.abs(dense - sparse).max() / dense.max()
        print(f"\n{m.model}/{m.depth}: whole-image renderer vs dense, max relative difference {err:.1e}")
        assert err < 1e-10


@pytest.mark.skipif(not __import__("torch").cuda.is_available(), reason="no GPU")
def test_rod_models_gpu_status_quo_identical():
    """On the GPU the status-quo cylinder takes the general branch of rod_models._cylinder: the same numbers as renderer.rod_terms
    on the CPU (float64)."""
    import torch
    from hydrosim.recon import rod_models as RM, renderer as RD
    z = torch.linspace(-3, 25, 4001, dtype=torch.float64)
    d = torch.linspace(-20, 20, 4001, dtype=torch.float64)
    g = _rod_g(A0=110000.0, lam=3.4, k=0.08)
    E0, a0, s0 = RD.rod_terms("exp-cyl-free", g, z, d)
    E1, a1, s1 = RM.rod_terms_v(RM.RodModel(), {k: v.cuda() for k, v in g.items()}, z.cuda(), d.cuda())
    err = max(float((E0 - E1.cpu()).abs().max() / E0.abs().max()), float((a0 - a1.cpu()).abs().max()), float((s0 - s1.cpu()).abs().max()))
    print(f"\nGPU vs CPU status quo: max relative difference {err:.1e}")
    assert err < 1e-12


def _rod_default_pixel_config(monkeypatch):
    """Restore the pixel-size dependent configuration of 013 for this test: pipeline.set_pixel_size (called by other tests) changes
    RECON_PIXEL_NM and the px lengths (e.g. the background grid spacing) of hydrosim.config for the whole process."""
    from hydrosim import config as C
    from hydrosim.recon import pipeline as PP
    monkeypatch.setattr(C, "RECON_PIXEL_NM", 0.539583)
    for key in C.RECON_BATCH_PX_FROM_NM:
        monkeypatch.setattr(C, key, getattr(C, key))
    PP.set_pixel_size(0.539583)


def _rod_image_data(image, lines, noise):
    from hydrosim import config as C
    from hydrosim.recon import rod_protocol as RP
    return RP.ImageData(image=image, noise=noise, lines=[np.asarray(l, float) for l in lines], line_ids=list(range(len(lines))),
                        px=C.RECON_PIXEL_NM, bin=1, name="synthetic", line_source="test")


def _rod_synthetic(seed, with_hidden=False):
    """Synthetic image with known rods (gauss_moment renderer, noise of the measured order), optional hidden weak deep rod that is
    not in the rod list. The highest rod (z = 0) is flat, so its mean z is the gauge."""
    from hydrosim.recon import rod_models as RM, rod_protocol as RP, renderer as RD
    m = RM.RodModel("gauss_moment", depth="abs", sigma_per_node=True, positive="softplus", stable_alpha=True)
    g = {"A0": 90000.0, "lam": 4.0, "sigma0": 4.5, "k": 0.05, "r": 4.4, "beta": 1.0}
    noise = RD.Noise(9e5, 142.0)
    shape = (150, 180)
    lines = [[[-0.5, 20.0], [179.5, 95.0]], [[40.0, 149.5], [120.0, -0.5]], [[-0.5, 120.0], [80.0, 149.5]]]
    zs = [[0.0, 0.0, 0.0], [2.0, 4.0, 6.0], [5.0, 5.0, 5.0]]
    hidden = [[95.0, 149.5], [179.5, 70.0]]
    draw = lines + ([hidden] if with_hidden else [])
    zz = zs + ([[9.0, 9.0, 9.0]] if with_hidden else [])
    dat = _rod_image_data(np.zeros(shape), draw, noise)
    rods, ids = RP.make_rods(dat)
    kn = np.zeros((len(rods), 4))
    for k, r in enumerate(rods):
        kn[k, :r.n_knots] = np.interp(np.linspace(0, 1, r.n_knots), [0, 0.5, 1], zz[k])
    probe = RP.ImageFit(m, dat, rods, ids, len(rods), RM.unconstrained(m, g), kn, np.full((3, 3), 2500.0))
    mu = probe.simulate(knots=probe.knots)
    rng = np.random.default_rng(seed)
    img = np.maximum(mu + rng.normal(size=shape) * np.sqrt(noise.var(mu)), 0)
    truth = [r.basis_line @ kn[k, :r.n_knots] for k, r in enumerate(rods)][:len(lines)]
    return m, g, noise, _rod_image_data(img, lines, noise), truth, hidden


def _rod_fit(m, g, dat, start_z=3.0):
    from hydrosim.recon import rod_models as RM, rod_protocol as RP
    rods, ids = RP.make_rods(dat)
    g0 = dict(g, A0=0.95 * g["A0"], sigma0=4.3, k=0.07)     # near the truth: A0 F(r) is a valley (r -> 0, A0 -> inf) far from it
    kn = np.zeros((len(rods), 4))
    for k, r in enumerate(rods):
        kn[k, :r.n_knots] = start_z
    mf = RM.RodModel(**{**m.as_dict(), "lam_free": False})
    bg = np.full((3, 3), float(np.percentile(dat.image, 20)))
    return RP.ImageFit(mf, dat, rods, ids, len(rods), RM.unconstrained(mf, g0), kn, bg)


def test_rod_protocol_z_within_uncertainty_and_reproducible(tmp_path, monkeypatch):
    """Synthetic whole image with known depths (gauss_moment, noise of the measured order, depth scale lam known): the protocol fit
    (recipe + block Laplace) finds every rod's mean z (relative to the highest point, the gauge) within 3 reported sd; two identical
    runs give byte-identical params.csv (deterministic kernels, also on the GPU)."""
    from hydrosim.recon import rod_protocol as RP
    _rod_default_pixel_config(monkeypatch)
    RP._deterministic()
    m, g, noise, dat, truth, _ = _rod_synthetic(seed=3)
    tables = []
    for run in range(2):
        f = _rod_fit(m, g, dat)
        log = RP.DecisionLog(tmp_path, echo=None)
        f.run_step("z start", np.zeros(f.n_global(), bool), True, 300)    # z first: from z = 3 nm everywhere the renderer step
        RP.fit_recipe(f, {"alternations": 2, "max_iter": 300}, log)      # alone runs into the valley r -> 0, A0 -> inf
        lap = RP.laplace(f)
        rows = RP.rod_table(f, lap)
        RP.write_csv(rows, tmp_path / f"params{run}.csv")
        tables.append((tmp_path / f"params{run}.csv").read_bytes())
    z_true = np.array([z.mean() for z in truth])
    top = min(z.min() for z in truth)
    errs = np.array([r["z_nm"] for r in rows]) - (z_true - top)
    sd = np.array([r["z_sd_nm"] for r in rows])
    print(f"\nsynthetic z: errors {np.round(errs, 3).tolist()} nm, reported sd {np.round(sd, 3).tolist()} nm (reference rod "
          f"{lap['ref_rod']}, s2 {lap['s2']:.2f})")
    assert np.all(np.abs(errs) <= 3 * sd + 0.05)
    assert tables[0] == tables[1]


def test_rod_phase_c_finds_hidden_deep_rod(tmp_path, monkeypatch):
    """A weak deep rod that is missing from the rod list is found by the phase-C loop on the whole image: every accepted rod lies on
    the hidden line (it crosses a rod in front, so it may be found in two pieces), together they cover most of it, no phantom rods."""
    from scipy.spatial import cKDTree
    from hydrosim import config as C
    from hydrosim.recon import rod_protocol as RP
    _rod_default_pixel_config(monkeypatch)
    RP._deterministic()
    m, g, noise, dat, truth, hidden = _rod_synthetic(seed=5, with_hidden=True)
    f = _rod_fit(m, g, dat)
    log = RP.DecisionLog(tmp_path, echo=None)
    f.run_step("z start", np.zeros(f.n_global(), bool), True, 300)
    RP.fit_recipe(f, {"alternations": 1, "max_iter": 300}, log)
    cfg = {"optimizer": {"alternations": 1, "max_iter": 300},
           "refit": {"max_new_rods": 4, "max_candidates": 8, "scales_sigma0": [1.0, 1.5, 2.0, 3.0], "snr_min": 5.0, "stop_frac": 0.4,
                     "min_length_nm": 10.0, "z_max_nm": 40.0, "add_rod_min_dbic": 10.0, "add_rod_min_contrast": 1.0,
                     "parallel_dist_nm": 10.0, "parallel_deg": 15.0}}
    f2, info = RP.refit_loop(f, cfg, log, tmp_path, figures=False)
    acc = info["accepted"]
    print(f"\nphase C: accepted {[(a['rod_id'], round(a['dBIC'], 1), round(a['contrast'], 2), round(a['z_nm'], 2)) for a in acc]}, "
          f"rejected {[(a['rod_id'], round(a['dBIC'], 1), round(a['contrast'], 2)) for a in info['rejected']]}")
    assert 1 <= len(acc) <= 2
    hid = np.asarray(hidden)
    t = np.linspace(0, 1, 400)[:, None]
    dense = hid[0] + t * (hid[1] - hid[0])
    covered = np.zeros(len(dense), bool)
    for rid, xy in f2.extra():
        new = np.asarray(xy, float)
        dist, _ = cKDTree(dense).query(new)
        print(f"rod {rid}: distance of the found centre line to the hidden one: median {np.median(dist) * C.RECON_PIXEL_NM:.2f} nm")
        assert np.median(dist) * C.RECON_PIXEL_NM < 2.0
        covered |= cKDTree(new).query(dense)[0] * C.RECON_PIXEL_NM < 3.0
    print(f"hidden line covered: {covered.mean():.2f}")
    assert covered.mean() > 0.6
