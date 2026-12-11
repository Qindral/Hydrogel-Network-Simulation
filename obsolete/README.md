# obsolete

Scripts that are no longer needed to make figures (user, 2026-12-10, docs/task_netzwerke_torch_gauss.md: ".py Skripte, die nicht mehr
benötigt werden zum erstellen von Grafiken dürfen in den Ordner obsolete geschoben werden"). Kept for reference; they are not run and
not maintained, and their imports (`_common`, `rechne_rekonstruktionen`, ...) assume their old folder `scripts/grafiken_data/`.

| Script | Did | Replaced by |
|---|---|---|
| `grafiken_data/rechne_rekonstruktionen.py` | V1 states (λ 1, 1.3) and short BD of all 20 mg/mL reconstructions | `scripts/netzwerke/netzwerke_diffusion.py` (both pipelines); V1 results frozen in `Netzwerke_Torch_Gauss/Torch_Simulation_V1` |
| `grafiken_data/rechne_rekonstruktionen_42mg.py` | V1 states of the 42 mg/mL reconstructions | V1 archive (`Zustaende/42mg_*`), read by `hydrosim.recon.netzwerke.state_dir` |
| `grafiken_data/rechne_diffusion_lang.py` | 0.3 s BD in the V1 states | `scripts/netzwerke/netzwerke_diffusion.py` (same rule, particles 3–80 nm, λ 1–1.3) |
| `grafiken_data/rechne_aufblaehung.py` | bisection states of the swelling match (V1, 013) | λ series 1.0/1.1/1.2/1.3 of `netzwerke_diffusion.py` |
| `grafiken_data/abb_amsden_3d.py` | Amsden figure, V1 networks | `scripts/netzwerke/netzwerke_diffusion_abb.py` (`abb_amsden_torch_gauss.pdf`) |
| `grafiken_data/abb_aufblaehung_diffusion.py` | D/D0 against λ with SPT bands (V1, 013) | `netzwerke_diffusion_abb.py` (`abb_35_50_lambda.pdf`) |
| `grafiken_data/abb_rek3_diffusion_nativ.py` | SPT-like short runs (particle_d*.json) in V1 states | `netzwerke_diffusion_abb.py` (Amsden figure, λ = 1 and 1.3) |

## Renderers and Methods-chapter exploration (2026-12-10)

User, 2026-12-10: "beginne den Code aufzuräumen, sodass Torch Rendering und das neue Gauß-Rendering übrig bleiben ... und die Skripte
für die Bilderstellung auch aufgeräumt sind für das Methoden-Chapter und das Data-Chapter". Kept: Torch Simulation (V1:
`scripts/reconstruction/run_pipeline.py`, `sem_rod_*`, `hydrosim.recon.model/renderer/...`; results frozen in the V1 archive) and Gauss
Simulation (V3: `scripts/reconstruction/occlusion_batch.py`, `hydrosim.recon.occlusion_full` with the bell `OCC_GLOCKE_*`, depth law
`NET_DEPTH_LAW` in `hydrosim.recon.netzwerke`). Moved here unchanged (imports assume their old folders; `hydrosim.recon.rod_*` and
`cube_views` are no longer importable from the package):

| Path here | Was | Why retired |
|---|---|---|
| `src/hydrosim/recon/rod_models.py`, `rod_protocol.py`, `rod_compare.py` | rod-renderer simplification (cylinder → Gaussian profile, protocol runs, 2026-11-24/25) | third renderer, superseded by V3 |
| `scripts/reconstruction/rod_renderer_simplification.py`, `rod_renderer_compare.py` | runs and comparisons of that protocol | as above |
| `src/hydrosim/recon/cube_views.py`, `scripts/reconstruction/occlusion_cube_views.py` | fibril cube seen from six faces, depth law per face (log / stretched) | checks the former log depth law |
| `scripts/reconstruction/occlusion_reconstruction.py` | occlusion renderer variants on 013 (transparency onset, joins, XY) | variants; the Gauss Simulation is `occlusion_batch.py` |
| `scripts/reconstruction/occlusion_depth_profile.py` (+ template) | φ(z) and 3D page of the batch with z = −λ ln s | former depth law |
| `src/hydrosim/recon/occlusion_full_vor_aufraeumen_2026-12-10.py` | `occlusion_full.py` before the clean-up | additive/hard first model (`Scene.render`, `fit`), "v1" stroke profile, `rank_depth`, `rod_contacts` removed from the package |
| `scripts/reconstruction/occlusion_batch_vor_aufraeumen_2026-12-10.py` | `occlusion_batch.py` before the clean-up | `--profile alpha|v1`, `--knot-nm`, log depth law removed |
| `src/hydrosim/recon/netzwerke_vor_aufraeumen_2026-12-10.py` | `netzwerke.py` before `brightness_along` was split off | reference |
| `tests/test_validation_obsolet_2026-12-10.py` | the 23 known-answer tests of the code above, verbatim | listed in `tests/fixtures/workflow_additions.json` → `retired_2026_12_10` |
| `methoden_exploration/*` | exploration scripts of `examples/Methodenteil_Bilder` (2026-12-02 … 12-10): bell/profile comparisons with V1, knot spacing, crossing steps and the log law (`stufen_kreuzungen.py`), uniform depth, transparency variants, crop comparisons, `tiefe_3d_013.py`, `renderer_angleichen.wl` | derivations that led to the present renderer and depth law; the Methods-chapter figures are now `scripts/grafiken_methoden` |
| `config_entfernt_2026-12-10.md` | 45 config entries read only by the code in this folder (ROD_*, OCC_CUT_NM, OCC_MODEL, OCC_UNIFORM_DEPTH_NM, OCC_V1_REACH_SIGMA, CUBEVIEW_*, GD_* of the former Data scripts), verbatim with origin | user, 2026-12-10: "entfernen"; copy back what a script here needs |
| `methoden_exploration/methode_rekonstruktion_vor_gauss_2026-12-10.tex` | Methods text before the Gauss Simulation (σ(s) renderer, log depth law from the crossing steps) | rewritten for the glocke renderer, the Gaussian depth law and 4 points per fibril |

Not retired but moved (2026-12-10, user: "das Printing als eigenen Code verwalten. -> abhängige Skripte mitnehmen"): `joint.py`,
`fibres_iter.py`, `printmodel.py` → `src/hydrosim/printing/`; `sem_joint_bse_se.py`, `sem_fibres_iterative.py`, `sem_fibres_convergence.py`
→ `scripts/printing/` (`tests/fixtures/workflow_relocations.json`).
