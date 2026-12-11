"""
Known-answer tests of code retired on 2026-12-10 (user: "Code aufräumen, sodass Torch Rendering und das neue Gauß-Rendering übrig
bleiben"), moved verbatim from tests/test_validation.py: the rod-renderer simplification (recon/rod_models.py, rod_protocol.py), the
first occlusion model (Scene.render, fit), rank_depth, rod_contacts, the "v1" stroke profile of AlphaScene and the cube views
(recon/cube_views.py). The modules are in obsolete/src/hydrosim/recon/ (occlusion_full as occlusion_full_vor_aufraeumen_2026-12-10.py).
Not collected by pytest (outside tests/), not maintained.
"""
from __future__ import annotations
import sys
import warnings
from pathlib import Path
import numpy as np
import pytest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from hydrosim import diffusion, field, geometry, sem  # noqa: E402
from hydrosim.network import Network, NetworkParams  # noqa: E402
import hydrosim.recon.backend_full as B
import hydrosim.recon.initial_guess as IG
import hydrosim.recon.initial_guess_full as IGF
import hydrosim.recon.z_placement as ZP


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


def _occ_scene(device="cpu"):
    """Synthetic 150 x 150 px image (0.5396 nm/px): rod 0 horizontal with s 0.3 -> 0.7, rod 1 crossing it with s 0.9, rod 2 parallel to
    rod 0 at 12 nm with s 0.5 (inside the 9 nm footprints of both: occlusion without a crossing)."""
    from hydrosim.recon import occlusion_full as OF
    px = 0.539583
    lines = [np.array([[5.0, 60.0], [145.0, 60.0]]), np.array([[40.0, 5.0], [100.0, 145.0]]),
             np.array([[5.0, 60.0 + 12.0 / px], [145.0, 60.0 + 12.0 / px]])]
    sc = OF.Scene((150, 150), lines, px, 9.0, 0.25, ((25.0, 2), (50.0, 3), (np.inf, 4)), device)
    truth = np.concatenate([np.linspace(0.3, 0.7, sc.nk[0]), np.full(sc.nk[1], 0.9), np.full(sc.nk[2], 0.5)])
    return OF, sc, truth, px


def test_occlusion_hard_render_topmost_rod():
    """Hard occlusion: on the crossing only the upper rod (larger s) is seen, also where the lower rod alone would be brighter;
    no pixel is brighter than the brightest single rod; a single rod gives the cut profile exactly; uncovered pixels are 0."""
    import torch
    OF, sc, truth, px = _occ_scene()
    law = {"sigma0": 4.4152, "k": 4.1337, "g": 1.4338}
    i_max = 56841.0
    s_k = torch.as_tensor(truth, dtype=OF.DT)
    img = sc.render(s_k, i_max, law).numpy().reshape(150, 150)
    s_e, v_e = (t.numpy() for t in sc.values(s_k, i_max, law))
    pix, rod = sc.pix.numpy(), sc.rod.numpy()
    # every covered pixel shows the entry with the largest s
    order = np.lexsort((-v_e, -s_e, pix))
    first = order[np.concatenate([[True], np.diff(pix[order]) != 0])]
    assert np.allclose(img.ravel()[pix[first]], v_e[first])
    single = np.zeros(150 * 150)
    np.maximum.at(single, pix, v_e)
    assert img.max() <= single.max() + 1e-9
    # a pixel on the axis of rod 0 inside the footprint of rod 1 shows rod 1, although rod 0 is brighter there
    both = np.intersect1d(pix[rod == 0], pix[rod == 1])
    p0 = {p: v for p, v in zip(pix[rod == 0], v_e[rod == 0])}
    p1 = {p: v for p, v in zip(pix[rod == 1], v_e[rod == 1])}
    brighter_low = [p for p in both if p0[p] > p1[p]]
    assert brighter_low and all(np.isclose(img.ravel()[p], p1[p]) for p in brighter_low)
    # uncovered pixels are 0; a single rod alone reproduces its profile
    assert np.all(img.ravel()[~sc.covered().numpy()] == 0)
    sc1 = OF.Scene((150, 150), [np.array([[5.0, 75.0], [145.0, 75.0]])], px, 9.0, 0.25, ((np.inf, 2),))
    one = sc1.render(torch.tensor([0.6, 0.6], dtype=OF.DT), i_max, law).numpy().reshape(150, 150)[:, 75]
    d = np.abs(np.arange(150) - 75.0) * px
    ref = np.where(d <= 9.0, 0.6 * i_max * np.exp(-0.5 * (d / OF.sigma_law(0.6, law)) ** 2), 0.0)
    print(f"\nocclusion: {len(brighter_low)} crossing pixels where the hidden rod would be brighter; single-rod error "
          f"{np.abs(one - ref).max():.2e}")
    assert np.abs(one - ref).max() < 5e-4 * i_max      # distance to the nearest 0.25 nm sample: on the axis <= 0.125 nm


def test_occlusion_soft_render_converges_and_fit_recovers_s():
    """Soft occlusion -> hard for large beta; the fit (annealed beta) recovers known knots from a noisy synthetic image
    (detector noise of the order of image 013) to within 0.02."""
    import torch
    OF, sc, truth, px = _occ_scene()
    law = {"sigma0": 4.4152, "k": 4.1337, "g": 1.4338}
    i_max = 56841.0
    s_k = torch.as_tensor(truth, dtype=OF.DT)
    hard = sc.render(s_k, i_max, law)
    soft = sc.render(s_k, i_max, law, beta=3000.0)
    assert float((soft - hard).abs().max()) < 1e-3 * i_max
    rng = np.random.default_rng(3)
    mean = hard.numpy().reshape(150, 150)
    var = 9e5 + 142.0 * mean
    obs = mean + rng.normal(size=mean.shape) * np.sqrt(var)
    from scipy import ndimage as ndi
    s0 = OF.s_init(sc, ndi.gaussian_filter(obs, 1.0), i_max)
    s_fit, hist = OF.fit(sc, obs, var, i_max, law, s0, (30.0, 100.0, 300.0), 200, log=lambda *_: None)
    err = np.abs(s_fit - truth)
    print(f"\nocclusion fit: start error {np.abs(s0 - truth).max():.3f}, final error {err.max():.4f}; "
          f"chi2/pixel {hist[-1]['chi2_hard'] / obs.size:.3f}")
    assert err.max() < 0.02


def test_occlusion_rank_depth_uniform():
    """z = Z (1 - F(s)): for s spread evenly over (0, 1] with equal weights the depth is linear, z = Z (1 - s); the brightest point
    lies at 0, the order in s is kept; unequal weights move the depths (a heavier rod takes a larger depth interval)."""
    from hydrosim.recon import occlusion_full as OF
    s = [np.linspace(0.001, 1, 1000)]
    z = OF.rank_depth(s, [np.ones(1000)], 50.0)[0]
    assert np.max(np.abs(z - 50.0 * (1 - s[0]))) < 0.2
    assert z[-1] == pytest.approx(0.0, abs=1e-9) and np.all(np.diff(z) <= 0)
    z2 = OF.rank_depth([np.array([0.9]), np.array([0.1])], [np.array([3.0]), np.array([1.0])], 40.0)
    assert z2[0][0] == pytest.approx(0.0) and z2[1][0] == pytest.approx(30.0)     # F(0.1) = 1/4 -> z = 40 * 3/4


def test_occlusion_rod_contacts_known_geometry():
    """Interpenetration of cylinders r = 5 nm: two crossing straight rods with axes 7 nm apart in z (crossing between sample points)
    overlap by 3 nm ('cross'); a rod whose end lies 4 nm from another overlaps by 6 nm ('end'); rods 13 nm and 20 nm apart do not."""
    from hydrosim.recon import occlusion_full as OF
    A = np.array([[-40.0, 0, 0], [40.0, 0, 0]])
    B = np.array([[0.37, -40, 7.0], [0.37, 40, 7.0]])
    C_ = np.array([[-40.0, 0.2, 20.0], [40.0, 0.2, 20.0]])
    D = np.array([[20.0, 4.0, 0.0], [20.0, 40.0, 0.0]])
    con = {(c["rod_a"], c["rod_b"]): c for c in OF.rod_contacts([A, B, C_, D], 5.0, end_nm=5.0, step_nm=1.0)}
    assert set(con) == {(0, 1), (0, 3)}, con
    assert con[(0, 1)]["d_nm"] == pytest.approx(7.0, abs=1e-6) and con[(0, 1)]["kind"] == "cross"
    assert con[(0, 1)]["depth_nm"] == pytest.approx(3.0, abs=1e-6)
    assert con[(0, 3)]["d_nm"] == pytest.approx(4.0, abs=1e-6) and con[(0, 3)]["kind"] == "end"


def test_occlusion_v1_profile_stroke_and_fit():
    """V1 profile (Gaussian stroke, constant sigma, opacity g): one rod over a constant background gives exactly
    s I_max g + (1 - g) B; at the crossing of a bright rod over a dark one the axis pixel shows the bright rod only (g = 1); the fit
    recovers known knots and a smooth background from a noisy image."""
    import torch
    from scipy import ndimage as ndi
    from hydrosim.recon import occlusion_full as OF
    px, sg, i_max, Bc = 0.539583, 4.2224, 56841.0, 7000.0
    mk = lambda lines: OF.AlphaScene((150, 150), lines, px, None, 2 / 3, 3.0, 0.25, ((25.0, 2), (50.0, 3), (np.inf, 4)), 30.0,
                                     profile="v1", v1_sigma_nm=sg, v1_reach_sigma=4.0)
    sc1 = mk([np.array([[5.0, 75.0], [145.0, 75.0]])])
    one = sc1.render_alpha(torch.tensor([0.6] * sc1.K, dtype=OF.DT), torch.full(sc1.bg_shape, Bc, dtype=OF.DT), i_max).numpy()
    d = np.abs(np.arange(150) - 75.0) * px
    g = np.exp(-0.5 * (d / sg) ** 2)
    prof = np.where(d <= 4.0 * sg, 0.6 * i_max * g + (1 - g) * Bc, Bc)
    err = np.abs(one.reshape(150, 150)[:, 75] - prof).max()
    lines = [np.array([[5.0, 60.0], [145.0, 60.0]]), np.array([[75.0, 5.0], [75.0, 145.0]])]
    sc = mk(lines)
    truth = np.concatenate([np.full(sc.nk[0], 0.4), np.full(sc.nk[1], 0.85)])
    img = sc.render_alpha(torch.as_tensor(truth, dtype=OF.DT), torch.zeros(sc.bg_shape, dtype=OF.DT), i_max).numpy().reshape(150, 150)
    assert img[60, 75] == pytest.approx(0.85 * i_max, rel=1e-5)     # nearest 0.25 nm sample
    lines = [np.array([[5.0, 60.0], [145.0, 60.0]]), np.array([[40.0, 5.0], [100.0, 145.0]]),
             np.array([[5.0, 60.0 + 12.0 / px], [145.0, 60.0 + 12.0 / px]])]
    sc = mk(lines)
    truth = np.concatenate([np.linspace(0.3, 0.7, sc.nk[0]), np.full(sc.nk[1], 0.9), np.full(sc.nk[2], 0.5)])
    ny, nx = sc.bg_shape
    G_true = 5000.0 + 3000.0 * np.add.outer(np.linspace(0, 1, ny), np.linspace(0, 1, nx))
    mean = sc.render_alpha(torch.as_tensor(truth, dtype=OF.DT), torch.as_tensor(G_true, dtype=OF.DT), i_max).numpy().reshape(150, 150)
    var = 9e5 + 142.0 * mean
    obs = mean + np.random.default_rng(5).normal(size=mean.shape) * np.sqrt(var)
    s0 = OF.s_init(sc, ndi.gaussian_filter(obs, 1.0), i_max)
    s_fit, G_fit, hist = OF.fit_alpha(sc, obs, var, i_max, s0, OF.bg_init(sc, obs), (30.0, 100.0, 300.0, 1000.0), 200,
                                      log=lambda *_: None, bg_mode="nonneg")
    print(f"\nV1 profile: single rod error {err:.1f} counts, s error {np.abs(s_fit - truth).max():.4f}, "
          f"chi2/pixel {hist[-1]['chi2_hard'] / obs.size:.3f}")
    assert err < 5e-4 * i_max      # distance to the nearest 0.25 nm sample
    assert np.abs(s_fit - truth).max() < 0.02


def test_cube_views_geometry_and_truth():
    """Periodic cube views: a straight line through the boundary splits into two pieces inside [0, L)^3; the face coordinates map
    (x, y, z) as documented; the tiled view covers the field; at a crossing of two lines 10 and 30 nm deep only the deeper one is
    hidden (within the cover radius), and matching respects the direction."""
    from hydrosim.recon import cube_views as CV
    L = 100.0
    pcs = CV.split_periodic([np.array([[80.0, 50.0, 10.0], [130.0, 50.0, 10.0]])], L, 0.5)
    assert len(pcs) == 2 and all(np.all((p >= 0) & (p < L)) for p, _ in pcs)
    assert sum(np.ptp(p[:, 0]) for p, _ in pcs) == pytest.approx(50.0, abs=1.0)
    pt = np.array([[10.0, 20.0, 30.0]])
    exp = {"+z": (10, 20, 70), "-z": (10, 20, 30), "+x": (20, 30, 90), "-x": (20, 30, 10), "+y": (10, 30, 80), "-y": (10, 30, 20)}
    for f, e in exp.items():
        assert np.allclose(CV.face_coords(pt, f, L)[0], e)
    a = np.array([[0.0, 50.0, 90.0], [99.0, 50.0, 90.0]])            # seen from +z: d = 10 nm, along u
    b = np.array([[50.0, 0.0, 70.0], [50.0, 99.0, 70.0]])            # d = 30 nm, along v
    v = CV.view([(a, 0), (b, 1)], "+z", L, 150.0, 150.0, 60.0, 5.0)
    assert len(v) == 2 * 6          # each line in 3 x 2 tiles: u copies at -100, 0, 100 reach (-5, 155); v copies at 50, 150
    deep = CV.view([(np.array([[0.0, 50.0, 10.0], [99.0, 50.0, 10.0]]), 2)], "+z", L, 150.0, 150.0, 60.0, 5.0)
    assert deep == []                                                # 90 nm deep, beyond depth_max
    T = CV.Truth(CV.view([(a, 0), (b, 1)], "+z", L, 100.0, 100.0, 60.0, 0.0), 0.5, 5.0)
    near = np.hypot(T.p[:, 0] - 50.0, T.p[:, 1] - 50.0) < 4.0
    assert np.all(T.hidden[near & (T.line == 1)]) and not np.any(T.hidden[T.line == 0])
    assert not np.any(T.hidden[(T.line == 1) & (np.abs(T.p[:, 1] - 50.0) > 6.0)])
    m = T.match(np.array([[50.0, 51.0], [50.0, 51.0]]), np.array([[1.0, 0.0], [0.0, 1.0]]), 3.0, 30.0)
    assert T.line[m[0]] == 0 and T.line[m[1]] == 1
    c = np.array([[0.0, 51.5, 60.0], [99.0, 51.5, 60.0]])            # parallel to a, 1.5 nm beside it, 40 nm deep: a is chosen
    T2 = CV.Truth(CV.view([(a, 0), (c, 2)], "+z", L, 100.0, 100.0, 60.0, 0.0), 0.5, 5.0)
    m2 = T2.match(np.array([[30.0, 51.4]]), np.array([[1.0, 0.0]]), 3.0, 30.0)
    assert T2.line[m2[0]] == 0
    d = np.array([[30.0, 40.0, 80.0], [30.0, 60.0, 80.0]])            # deep fibre (60 nm) crossing under a reconstructed rod along a
    T3 = CV.Truth(CV.view([(a, 0), (d, 3)], "+z", L, 100.0, 100.0, 60.0, 0.0), 0.5, 5.0)
    xr = np.arange(20.0, 40.0, 1.0)
    xy = np.column_stack([xr, np.full(len(xr), 52.5)])                 # 2.5 nm beside a
    tg = np.column_stack([np.cos(np.radians(25.0)) * np.ones(len(xr)), np.sin(np.radians(25.0)) * np.ones(len(xr))])
    m3 = T3.match_rods(xy, tg, np.zeros(len(xr), int), xr - 20.0, 3.0, 70.0, 10.0)
    assert np.all(T3.line[m3] == 0)
    top_at = lambda q: np.where(np.abs(q[:, 1] - 50.0) < 4.0, 0, np.where(np.abs(q[:, 0] - 30.0) < 4.0, 1, -1))
    xs = np.arange(10.0, 60.0, 1.0)                                    # rod along a, crossing the deep fibre at x = 30 (piece 1 on top there
    m4 = T3.match_top(np.column_stack([xs, np.full(len(xs), 51.0)]), np.zeros(len(xs), int), xs - 10.0,   # only in this toy map)
                      lambda q: np.where(np.abs(q[:, 0] - 30.0) < 2.0, 1, 0), 10.0, 3.0)
    assert np.all(T3.piece[m4] == 0)
    m5 = T3.match_top(np.array([[30.0, 70.0]]), np.zeros(1, int), np.zeros(1), top_at, 10.0, 3.0)
    assert T3.piece[m5[0]] == 1 and T3.p[m5[0], 2] == pytest.approx(20.0)     # z = 80 seen from +z: d = 100 - 80
    from scipy.sparse.csgraph import dijkstra
    e1 = np.array([[10.0, 20.0, 95.0], [40.0, 20.0, 95.0]])            # two pieces meeting end to end (0.5 nm apart), one apart
    e2 = np.array([[40.5, 20.0, 95.0], [40.5, 50.0, 95.0]])
    e3 = np.array([[45.0, 20.0, 95.0], [80.0, 20.0, 95.0]])            # 5 nm beyond e1: not linked
    T4 = CV.Truth(CV.view([(e1, 0), (e2, 1), (e3, 2)], "+z", L, 100.0, 100.0, 60.0, 0.0), 0.5, 5.0)
    D = dijkstra(T4.graph(1.0), indices=[int(np.argmin(np.hypot(T4.p[:, 0] - 10.0, T4.p[:, 1] - 20.0)))])[0]
    end2 = int(np.argmin(np.hypot(T4.p[:, 0] - 40.5, T4.p[:, 1] - 50.0)))
    assert D[end2] == pytest.approx(60.5, abs=0.6)
    assert np.all(np.isinf(D[T4.piece == 2]))


def test_cube_views_depth_laws():
    """Depth-law fits recover known laws exactly: z = a - lam ln s, z = a + Z (1 - F(s)) for s with a known distribution, and the
    isotonic fit is monotone and exact for a monotone law."""
    from hydrosim.recon import cube_views as CV
    rng = np.random.default_rng(3)
    z = rng.permutation(np.linspace(2, 62, 2001))                    # evenly spaced (exact distribution), s <= 1
    s = np.exp(-(z - 2.0) / 15.0)
    a, lam = CV.fit_log(s, z, 1e-6)
    assert a == pytest.approx(2.0, abs=1e-9) and lam == pytest.approx(15.0, abs=1e-9)
    F = CV.cdf_weighted(s, np.ones_like(s))
    a2, Z = CV.fit_rank(F(s), z)
    assert Z == pytest.approx(60.0, abs=0.1) and a2 == pytest.approx(2.0, abs=0.1)
    ss, zz = CV.fit_isotonic(s, z)
    assert np.all(np.diff(zz) <= 1e-12) and CV.rms(zz - (2.0 - 15.0 * np.log(ss))) < 1e-9
