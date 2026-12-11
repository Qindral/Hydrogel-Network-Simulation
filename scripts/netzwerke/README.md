# scripts/netzwerke

Two reconstruction pipelines (user, 2026-12-10, `docs/task_netzwerke_torch_gauss.md`):

- **Gauss Simulation** (`gauss`, V3, standard, `C.RECON_PIPELINE`): occlusion renderer with the bell fitted to V1.
- **Torch Simulation** (`torch`, V1): never recomputed; read from the frozen archive `Netzwerke_Torch_Gauss/Torch_Simulation_V1`.

Order of the scripts:

1. `torch_archiv.py`: freezes all V1 results into the archive (sha256 manifest, read-only). Use `--pruefen` to check it.
2. `rekonstruktion.py [--pipeline gauss|torch]`: gauss runs `scripts/reconstruction/occlusion_batch.py` on `C.NET_IMAGES`; torch checks the archive.
3. `netzwerke_vergleich.py`: position, depth, counts and network measures of both pipelines (HTML page 37).
4. `netzwerke_diffusion.py [--pipeline gauss|torch|beide]`: 3D states, HyPoPy 3D and 0.3 s BD for λ 1–1.3 and 12–70 nm (`C.NET_PARTICLES_NM`, user 2026-12-11). Takes many hours.
5. `netzwerke_diffusion_abb.py`: Amsden λ 1 and 1.3, 35/50 nm against λ with SPT, HyPoPy 3D (HTML page 38).
6. `netzwerke_3d_ansicht.py`: both networks of every image side by side in 3D with their depth distributions (PDF per image, HTML page 41 rotatable).

Library code: `hydrosim.recon.netzwerke`. Tests: `tests/test_validation.py::test_netzwerke_*`.
