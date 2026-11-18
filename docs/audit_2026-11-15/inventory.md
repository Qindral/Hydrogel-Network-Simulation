# Vollständiges Dateiinventar

Stand 15.11.2026. Alle 113 eigenen Python-Dateien gelesen; .venv, .git, Bytecode und pytest-Cache ausgeschlossen. Keine Notebooks gefunden. Definitionen, Calls und Imports sind **lexikalisch** extrahiert, nicht mit Python-AST oder Laufzeitauflösung. Mehrzeilige Signaturen/Imports und Text in Strings können unvollständig oder falsch zugeordnet sein. Aufruflisten sind Kandidaten, keine bewiesenen Laufzeitkanten. Zweck und Methoden stammen aus den Moduldocstrings; ihre wissenschaftliche Richtigkeit ist damit nicht bestätigt. Alle aktuellen Laufzeittests: nicht ausgeführt. Historischer Stand siehe Hauptbericht.

## hydrosim/apartment.py

- Modul: `hydrosim.apartment`; 200 Textzeilen.
- Ziel: `src/hydrosim/apartment.py`.
- Einstieg: Kein __main__-Guard erkannt; Bibliothek/Test/Hilfsmodul.
- Testbezüge (lexikalische Kandidaten): tests/test_validation.py:1025, tests/test_validation.py:1054
- Migration: Mittel; primär physischer src-Umzug, relative Importe und Serialisierung prüfen. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Dummy geometry for the diffusion and pore tools (user, 2026-10-28): instead of fibrils an apartment of rooms connected by doors,
periodic in x and y (an endless floor of apartments), one storey with floor and ceiling. Lengths in cm. The same
pipeline as for the hydrogel runs on its distance field (geometry.py, diffusion.py, HyPoPy), so the outcome can be checked by
eye: pores = rooms, throats = doors, a particle wider than a door is trapped in its room.

Floor plan (periodic guillotine split): the torus W x W is split recursively along the longer side, at a grid-snapped random
position that keeps both parts at a clear floor area >= a_min and a clear side >= side_min; a part stops splitting when its
clear area is <= a_max (with probability p_stop, else it is split further if it can be). Clear = inside the walls of thickness
t, centred on the split lines (the border x = 0 / y = 0 is a wall line as well).
Doors: every pair of rooms sharing a wall of at least door width + 2 margin is a door candidate (also across the periodic
border, with its shift). A random spanning tree of the candidates gets doors; further candidates are added in random order
until the door graph winds around the torus in x and in y (else the long-time D would be 0 for every particle: the lift of a
tree to the plane is a set of disjoint copies), then each remaining candidate with probability p_extra.
Voxels: pore = clear room interiors + door openings (width w_door, height h_door from the floor) below the ceiling h_room;
solid = walls, a floor / ceiling slab of thickness t_slab above h_room (z periodic through the slab, so z never spans).
All coordinates are multiples of the grid step h, so voxel faces coincide with wall faces.
Distance field F = periodic Euclidean distance transform of the pore voxels (distance from a voxel centre to the nearest
solid voxel centre) minus h / 2: the distance to the wall surface, exact along the axes, within h / 2 near corners.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [hydrosim/apartment.py:30](../../hydrosim/apartment.py#L30) — `class Plan:` (bis Zeile 44).
- [hydrosim/apartment.py:37](../../hydrosim/apartment.py#L37) — `def clear(self, r):` (bis Zeile 40).
- [hydrosim/apartment.py:41](../../hydrosim/apartment.py#L41) — `def areas_m2(self):` (bis Zeile 44).
- [hydrosim/apartment.py:45](../../hydrosim/apartment.py#L45) — `def _split(rect, rng, a_min, a_max, side_min, t, h, p_stop, out):` (bis Zeile 66).
- [hydrosim/apartment.py:67](../../hydrosim/apartment.py#L67) — `def _overlap(a0, a1, b0, b1, W):` (bis Zeile 76).
- [hydrosim/apartment.py:77](../../hydrosim/apartment.py#L77) — `def candidates(plan, w_door, margin):` (bis Zeile 96).
- [hydrosim/apartment.py:97](../../hydrosim/apartment.py#L97) — `def _windings(n, doors):` (bis Zeile 119).
- [hydrosim/apartment.py:120](../../hydrosim/apartment.py#L120) — `def _percolates(n, doors):` (bis Zeile 124).
- [hydrosim/apartment.py:125](../../hydrosim/apartment.py#L125) — `def make_plan(W, t, a_min, a_max, side_min, w_door, margin, p_stop, p_extra, h, seed):` (bis Zeile 165).
- [hydrosim/apartment.py:134](../../hydrosim/apartment.py#L134) — `def find(u):` (bis Zeile 138).
- [hydrosim/apartment.py:166](../../hydrosim/apartment.py#L166) — `def voxels(plan, h, h_room, h_door, t_slab):` (bis Zeile 193).
- [hydrosim/apartment.py:174](../../hydrosim/apartment.py#L174) — `def idx(a, b):` (bis Zeile 175).
- [hydrosim/apartment.py:194](../../hydrosim/apartment.py#L194) — `def distance_field(pore, h, pad):` (bis Zeile 200).

Importe (deklarierte, Verwendung nicht garantiert):

- [hydrosim/apartment.py:21](../../hydrosim/apartment.py#L21) `from __future__ import annotations`
- [hydrosim/apartment.py:23](../../hydrosim/apartment.py#L23) `from dataclasses import dataclass, field`
- [hydrosim/apartment.py:25](../../hydrosim/apartment.py#L25) `import edt`
- [hydrosim/apartment.py:26](../../hydrosim/apartment.py#L26) `import numpy as np`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`tools`, `y`, `field`, `plan`, `a_max`, `lines`, `candidate`, `openings`, `h_room`, `voxels`, `cells`, `clear`, `areas_m2`, `np.array`, `np.prod`, `self.clear`, `_split`, `rng.random`, `out.append`, `if`, `else`, `max`, `side`, `np.arange`, `np.ceil`, `RuntimeError`, `float`, `rng.choice`, `_overlap`, `of`, `in`, `min`, `candidates`, `line`, `coordinate`, `enumerate`, `wall`, `abs`, `_windings`, `torus`, `range`, `append`, `np.zeros`, `stack.pop`, `stack.append`, `np.any`, `wind.append`, `tuple`, `_percolates`, `bool`, `np.linalg.matrix_rank`, `make_plan`, `np.random.default_rng`, `Plan`, `list`, `rng.permutation`, `len`, `find`, `tree`, `chosen.append`, `rest.append`, `rest2.append`, `plan.doors.append`, `mask`, `voxel`, `int`, `round`, `idx`, `np.ix_`, `distance_field`, `distance`, `pad`, `np.pad`, `edt.edt`, `np.where`, `astype`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

Kein Ausdruck durch Suchmuster erkannt; kein Nachweis von Nebenwirkungsfreiheit.

## hydrosim/config.py

- Modul: `hydrosim.config`; 606 Textzeilen.
- Ziel: `src/hydrosim/config.py`.
- Einstieg: Kein __main__-Guard erkannt; Bibliothek/Test/Hilfsmodul.
- Testbezüge (lexikalische Kandidaten): tests/test_validation.py:176, tests/test_validation.py:202, tests/test_validation.py:252, tests/test_validation.py:371, tests/test_validation.py:415, tests/test_validation.py:779, tests/test_validation.py:828, tests/test_validation.py:1241
- Migration: Mittel; primär physischer src-Umzug, relative Importe und Serialisierung prüfen. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Configuration of the hydrogel network simulation: paths, physical parameters and
model parameters. Every value states who decided it:
  # decided by user, YYYY-MM-DD      fixed by the user in the conversation
  # from <source>                    taken from a measurement or another repository
  # PROPOSED, not approved           set by Claude, open for the user to change
Units: nm, s, K, Pa s unless the name says otherwise.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [hydrosim/config.py:48](../../hydrosim/config.py#L48) — `def polymer_volume_fraction(concentration_mg_per_ml: float = CONCENTRATION_MG_PER_ML,` (bis Zeile 53).
- [hydrosim/config.py:600](../../hydrosim/config.py#L600) — `def stokes_einstein_nm2_per_s(diameter_nm: float) -> float:` (bis Zeile 606).

Importe (deklarierte, Verwendung nicht garantiert):

- [hydrosim/config.py:9](../../hydrosim/config.py#L9) `from __future__ import annotations`
- [hydrosim/config.py:11](../../hydrosim/config.py#L11) `from pathlib import Path`
- [hydrosim/config.py:13](../../hydrosim/config.py#L13) `import numpy as np`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`Path`, `resolve`, `user`, `searched`, `here`, `polymer_volume_fraction`, `rho`, `generator`, `quantities`, `approved`, `junctions`, `run`, `this`, `end`, `crossings`, `adhesion`, `model`, `images`, `nm`, `sem_parameter_refine.py`, `brightness`, `cos`, `edge`, `field`, `apart`, `densification`, `image`, `size`, `block`, `walls`, `only`, `polylines`, `thickness`, `lines`, `PROPOSED`, `dropped`, `well`, `range`, `RECON_AUTO_FIX_K`, `crop`, `rods`, `value`, `itself`, `apply`, `step`, `bright`, `RECON_LAMBDA_NM`, `renderer_calibration_image.py`, `depth`, `rod`, `search`, `RECON_ORIGINAL`, `Position`, `matching`, `knots`, `fitted`, `prior`, `profiles`, `axis`, `of`, `k`, `lam`, `valid`, `fit`, `np.log`, `shift`, `sd`, `joined`, `px`, `distance`, `exp`, `closer`, `spacing`, `tile`, `recalibration`, `D`, `tanh`, `refit`, `max`, `length`, `T1`, `T2`, `the`, `time`, `as`, `signal`, `with`, `quarter`, `reconstruction`, `analysis`, `samples`, `RECON_FIBRIL_THICKNESS_NM`, `profile`, `network`, `alone`, `groups`, `diameter`, `pore`, `diffusion`, `Analysis`, `cube`, `calibration`, `files`, `MSD_Normalize_Hydrogel_vs_Water.py`, `fibrils`, `spheres`, `box`, `in`, `exposure`, `msd_pipeline.py`, `chapter`, `pipeline`, `scan`, `d`, `Amsden`, `it`, `diffusion_match_chapter`, `off`, `particles`, `comparison`, `SIM_CUBE_D_NM`, `skeleton`, `phi`, `d_EDM`, `crops`, `report_batch.network_statistics`, `separations`, `map`, `factor`, `processes`, `variants`, `check`, `allow`, `crossing`, `originals`, `m`, `height`, `wall`, `APT_STEP_CM`, `rule`, `mask`, `axes`, `reading`, `eye`, `THRESH_LOOSE_RADIUS_NM`, `statistics`, `repetition`, `improves`, `stokes_einstein_nm2_per_s`, `ValueError`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [hydrosim/config.py:6](../../hydrosim/config.py#L6) `# PROPOSED, not approved           set by Claude, open for the user to change`
- [hydrosim/config.py:92](../../hydrosim/config.py#L92) `# Chosen state "sem_fit" (PROPOSED, open decision): top-5 of the size score with and without`
- [hydrosim/config.py:328](../../hydrosim/config.py#L328) `LYO_PIXEL_MIN_NM = 10.0                      # PROPOSED, images with larger pixels open in the Lyo profile (CPT <= 3.4 nm/px)`
- [hydrosim/config.py:408](../../hydrosim/config.py#L408) `#    contacts are bonds that open only with probability DYN_P_OPEN per breaking move, new partners may bind --`
- [hydrosim/config.py:492](../../hydrosim/config.py#L492) `EXPAND_ANCHOR_MARGIN_NM = 10.0               # PROPOSED, open slab: beads closer than this to a face of field of view x visible depth follow`

## hydrosim/diffusion.py

- Modul: `hydrosim.diffusion`; 194 Textzeilen.
- Ziel: `src/hydrosim/diffusion.py`.
- Einstieg: Kein __main__-Guard erkannt; Bibliothek/Test/Hilfsmodul.
- Testbezüge (lexikalische Kandidaten): tests/test_validation.py:18
- Migration: Mittel; primär physischer src-Umzug, relative Importe und Serialisierung prüfen. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Diffusion of spherical particles through the periodic network (GPU, numba CUDA).

Model 1, steric only. Overdamped Brownian dynamics of the particle centre with hard-core
exclusion: the centre may not enter {F <= a} (F = distance to the fibril surface,
field.py, trilinear interpolation, a = particle radius). Near walls every step is an
Euler-Maruyama step of rms BD_SIGMA_NM per axis, rejected if it ends in the excluded
region (the particle stays, time advances; converges to reflecting walls for sigma -> 0,
checked in tests). Far from walls k elementary steps are combined into one Gaussian jump
of rms sigma sqrt(k), allowed only while the wall distance exceeds BD_SAFETY times that
rms (probability of an unnoticed wall contact < 1e-8 per jump). Time is counted in
elementary steps, dt = sigma^2 / (2 D0), so D_eff / D0 does not depend on D0.
Optional path check (path_check > 0): a near-wall step is also rejected if its straight path crosses the excluded
region, for steps comparable to the wall thickness (apartment dummy, 10 cm steps, 12 cm walls); off by default.

Model 2, steric x hydrodynamic (Phillips/Brinkman, chosen by user 2026-10-12):
  D / D0 = F_hydro * S_steric,  S_steric from model 1,
  F_hydro = 1 / (1 + kappa a + (kappa a)^2 / 3)     (Brinkman effective medium,
            Phillips, Deen & Brady, AIChE J. 1989; Phillips, Biomacromolecules 2000)
  kappa = k^(-1/2), Darcy permeability of a fibre network (Jackson & James 1986):
  k = r_f^2 * 3 / (20 phi) * (-ln phi - 0.931)
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [hydrosim/diffusion.py:36](../../hydrosim/diffusion.py#L36) — `def _trilinear(F, x, y, z, h, nx, ny, nz):` (bis Zeile 50).
- [hydrosim/diffusion.py:52](../../hydrosim/diffusion.py#L52) — `def _bd(pos, img, steps, target, F, h, L, a, sigma, safety, max_sub, max_iter, states, rejected, path_check):` (bis Zeile 102).
- [hydrosim/diffusion.py:104](../../hydrosim/diffusion.py#L104) — `def _place(pos, F, h, L, a, states, max_try, ok):` (bis Zeile 119).
- [hydrosim/diffusion.py:120](../../hydrosim/diffusion.py#L120) — `def simulate(F, h, box, diameter_nm, n_particles=C.BD_N_PARTICLES, total_steps=3_000_000, n_records=40,` (bis Zeile 170).
- [hydrosim/diffusion.py:171](../../hydrosim/diffusion.py#L171) — `def d_eff_ratio(res, fit_from=0.25, n_boot=200, seed=0):` (bis Zeile 186).
- [hydrosim/diffusion.py:178](../../hydrosim/diffusion.py#L178) — `def slope(m):` (bis Zeile 179).
- [hydrosim/diffusion.py:187](../../hydrosim/diffusion.py#L187) — `def brinkman_factor(diameter_nm, phi, fibril_radius_nm):` (bis Zeile 194).

Importe (deklarierte, Verwendung nicht garantiert):

- [hydrosim/diffusion.py:23](../../hydrosim/diffusion.py#L23) `from __future__ import annotations`
- [hydrosim/diffusion.py:25](../../hydrosim/diffusion.py#L25) `import math`
- [hydrosim/diffusion.py:27](../../hydrosim/diffusion.py#L27) `import numpy as np`
- [hydrosim/diffusion.py:28](../../hydrosim/diffusion.py#L28) `from numba import cuda`
- [hydrosim/diffusion.py:29](../../hydrosim/diffusion.py#L29) `from numba.cuda.random import (create_xoroshiro128p_states, xoroshiro128p_normal_float32,`
- [hydrosim/diffusion.py:32](../../hydrosim/diffusion.py#L32) `from . import config as C`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`network`, `region`, `sqrt`, `rms`, `check`, `thickness`, `hydrodynamic`, `import`, `cuda.jit`, `_trilinear`, `int`, `math.floor`, `_bd`, `cuda.grid`, `max`, `min`, `math.sqrt`, `float`, `xoroshiro128p_normal_float32`, `range`, `_place`, `xoroshiro128p_uniform_float32`, `simulate`, `MSD`, `steps`, `path`, `F.max`, `ValueError`, `cuda.to_device`, `np.ascontiguousarray`, `np.asarray`, `create_xoroshiro128p_states`, `cuda.device_array`, `np.float32`, `ok.copy_to_host`, `all`, `RuntimeError`, `np.zeros`, `pos.copy_to_host`, `astype`, `np.unique`, `np.round`, `np.geomspace`, `np.int64`, `cuda.synchronize`, `steps.copy_to_host`, `img.copy_to_host`, `disp.append`, `d.astype`, `msd.append`, `np.mean`, `np.sum`, `print`, `rejected.copy_to_host`, `rej.sum`, `d_eff_ratio`, `part`, `slope`, `np.polyfit`, `d2.mean`, `np.random.default_rng`, `rng.integers`, `mean`, `np.std`, `brinkman_factor`, `np.exp`, `np.log`, `np.sqrt`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

Kein Ausdruck durch Suchmuster erkannt; kein Nachweis von Nebenwirkungsfreiheit.

## hydrosim/dynamic.py

- Modul: `hydrosim.dynamic`; 439 Textzeilen.
- Ziel: `src/hydrosim/dynamic.py`.
- Einstieg: Kein __main__-Guard erkannt; Bibliothek/Test/Hilfsmodul.
- Testbezüge (lexikalische Kandidaten): tests/test_validation.py:690, tests/test_validation.py:720
- Migration: Mittel; primär physischer src-Umzug, relative Importe und Serialisierung prüfen. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Dynamic network (docs/task_dynamic_network.md, user 2026-10-13): Metropolis Monte Carlo of fibril beads and spheres in
the periodic box.

Fibrils are chains of beads (spacing DYN_BEAD_NM, radius of the fibril; the tube is the union of the beads):
  - tether: neighbouring beads of a chain stay within DYN_TETHER * b,
  - bending: E = kappa (1 - cos theta) per inner bead, kappa = Lp / b (in kT; discrete worm-like chain),
  - hard core between beads of different chains (or > excl beads apart on one chain): distance >= r_i + r_j,
  - spheres: hard core against beads (>= R + r) and against each other (>= R_a + R_b).
Initial overlaps of the generator (crossing fibrils may interpenetrate) are tolerated: a move is allowed if it does not
make any overlap deeper (distance >= min(old distance, contact distance)).
Bonds: two beads of different chains (or far apart on one chain) whose surfaces are closer than DYN_BOND_GAP_NM are
bonded. A move that would take a bonded pair beyond that distance is accepted only with probability p_open per bond
(p_open = 1: as without bond); every new contact binds with probability DYN_P_FORM (user: new partners possible).
One sweep = N_beads + N_spheres move attempts on random particles; bead steps uniform in [-jitter, jitter]^3, sphere
steps uniform in [-s, s]^3 (free sphere: MSD = s^2 per sweep). jitter = 0 is the rigid (steric) scaffold.
Cell lists are updated on every accepted move (exact, no skin).
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [hydrosim/dynamic.py:33](../../hydrosim/dynamic.py#L33) — `def _mi(d, L):` (bis Zeile 36).
- [hydrosim/dynamic.py:38](../../hydrosim/dynamic.py#L38) — `def _dist2(p, q, L):` (bis Zeile 42).
- [hydrosim/dynamic.py:44](../../hydrosim/dynamic.py#L44) — `def _cell_of(p, L, nc):` (bis Zeile 50).
- [hydrosim/dynamic.py:52](../../hydrosim/dynamic.py#L52) — `def _cell_insert(c, i, head, nxt, prv, cell):` (bis Zeile 58).
- [hydrosim/dynamic.py:60](../../hydrosim/dynamic.py#L60) — `def _cell_remove(i, head, nxt, prv, cell):` (bis Zeile 69).
- [hydrosim/dynamic.py:71](../../hydrosim/dynamic.py#L71) — `def _bend(pos, prev, nxt_b, j, L, kappa):` (bis Zeile 82).
- [hydrosim/dynamic.py:84](../../hydrosim/dynamic.py#L84) — `def _excluded(i, j, chain, idx, excl):` (bis Zeile 87).
- [hydrosim/dynamic.py:91](../../hydrosim/dynamic.py#L91) — `def _run(pos, rad, chain, idx, prev, nxt_b, bonds, sph, sR, L, kappa, tmin, tmax, gap, p_open, p_form, jitter, sstep,` (bis Zeile 300).
- [hydrosim/dynamic.py:303](../../hydrosim/dynamic.py#L303) — `def beads_from_network(net, b=C.DYN_BEAD_NM):` (bis Zeile 316).
- [hydrosim/dynamic.py:317](../../hydrosim/dynamic.py#L317) — `def initial_bonds(pos, rad, chain, idx, box, gap=C.DYN_BOND_GAP_NM, excl=None, maxb=C.DYN_MAX_BONDS):` (bis Zeile 333).
- [hydrosim/dynamic.py:334](../../hydrosim/dynamic.py#L334) — `def place_spheres(pos, rad, box, diameters_counts, rng, max_try=200000):` (bis Zeile 355).
- [hydrosim/dynamic.py:356](../../hydrosim/dynamic.py#L356) — `def run(net, jitter_nm, p_open, sphere_counts, sweeps, rec_every, seed, sphere_step=C.DYN_SPHERE_STEP_NM,` (bis Zeile 366).
- [hydrosim/dynamic.py:367](../../hydrosim/dynamic.py#L367) — `def run_arrays(pos, rad, chain, idx, prev, nxt, bonds, excl, sph, sR, box, jitter_nm, p_open, sweeps, rec_every, seed,` (bis Zeile 391).
- [hydrosim/dynamic.py:392](../../hydrosim/dynamic.py#L392) — `def tamsd(traj, max_lag):` (bis Zeile 400).
- [hydrosim/dynamic.py:401](../../hydrosim/dynamic.py#L401) — `def tamsd_analysis(results, diameter_nm, lag_window=(0.05, 0.25)):` (bis Zeile 423).
- [hydrosim/dynamic.py:424](../../hydrosim/dynamic.py#L424) — `def msd_analysis(res, diameter_nm, fit_window=(0.3, 1.0)):` (bis Zeile 439).

Importe (deklarierte, Verwendung nicht garantiert):

- [hydrosim/dynamic.py:19](../../hydrosim/dynamic.py#L19) `from __future__ import annotations`
- [hydrosim/dynamic.py:21](../../hydrosim/dynamic.py#L21) `import math`
- [hydrosim/dynamic.py:23](../../hydrosim/dynamic.py#L23) `import numpy as np`
- [hydrosim/dynamic.py:24](../../hydrosim/dynamic.py#L24) `from numba import njit`
- [hydrosim/dynamic.py:26](../../hydrosim/dynamic.py#L26) `from . import config as C`
- [hydrosim/dynamic.py:27](../../hydrosim/dynamic.py#L27) `from .network import resample, wrap`
- [hydrosim/dynamic.py:319](../../hydrosim/dynamic.py#L319) `from scipy.spatial import cKDTree`
- [hydrosim/dynamic.py:336](../../hydrosim/dynamic.py#L336) `from scipy.spatial import cKDTree`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`network`, `beads`, `kappa`, `b`, `chains`, `other`, `generator`, `deeper`, `min`, `bond`, `DYN_P_FORM`, `rigid`, `move`, `njit`, `_mi`, `math.floor`, `_dist2`, `_cell_of`, `int`, `return`, `_cell_insert`, `_cell_remove`, `_bend`, `math.sqrt`, `_excluded`, `abs`, `_run`, `np.random.seed`, `np.zeros`, `bead_unw.copy`, `range`, `max`, `np.random.randint`, `np.random.random`, `in`, `bending`, `math.exp`, `math.ceil`, `mass`, `beads_from_network`, `lines`, `enumerate`, `zip`, `resample`, `pos.append`, `wrap`, `rad.append`, `np.full`, `len`, `chain.append`, `idx.append`, `np.arange`, `np.vstack`, `np.concatenate`, `np.where`, `initial_bonds`, `contact`, `rad.max`, `cKDTree`, `tree.query_pairs`, `np.ones`, `np.linalg.norm`, `place_spheres`, `space`, `sorted`, `diameters_counts.items`, `rng.uniform`, `tree.query_ball_point`, `any`, `sph.append`, `sR.append`, `RuntimeError`, `np.array`, `reshape`, `run`, `np.asarray`, `np.random.default_rng`, `run_arrays`, `pos.astype`, `copy`, `sph.astype`, `np.maximum`, `np.floor`, `astype`, `np.prod`, `from_cells`, `rad.astype`, `chain.astype`, `idx.astype`, `prev.astype`, `nxt.astype`, `sR.astype`, `float`, `sph.copy`, `pos.copy`, `tamsd`, `MSD`, `traj`, `np.mean`, `np.sum`, `tamsd_analysis`, `runs`, `window`, `np.isclose`, `trajs.append`, `curves.mean`, `np.polyfit`, `np.log`, `np.std`, `lag.tolist`, `msd.tolist`, `sum`, `msd_analysis`, `sweep`, `t.tolist`, `per.tolist`, `sel.sum`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [hydrosim/dynamic.py:168](../../hydrosim/dynamic.py#L168) `# bonds that would open`

## hydrosim/expand.py

- Modul: `hydrosim.expand`; 624 Textzeilen.
- Ziel: `src/hydrosim/expand.py`.
- Einstieg: Kein __main__-Guard erkannt; Bibliothek/Test/Hilfsmodul.
- Testbezüge (lexikalische Kandidaten): tests/test_validation.py:1075, tests/test_validation.py:1093, tests/test_validation.py:1116, tests/test_validation.py:1139, tests/test_validation.py:1168
- Migration: Mittel; primär physischer src-Umzug, relative Importe und Serialisierung prüfen. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Artificial expansion of a fibril network (user, 2026-11-10, docs/task_data_chapter_expansion.md). Purely geometric: no interaction
model (no excluded volume, no material constants); the network is scaled by a factor lambda and every fibril is then moved so that
its length, its curvature and the distances between its junctions stay as close as possible to the original, while the junctions
(contacts between fibrils) stay contacts.

Representation (Graph): every fibril is a chain of beads (spacing ~step, the exact contour length is kept); a junction is a pair of
beads on two different chains closer than contact_nm (the contact rule of the reconstruction statistics, 1.5 fibril thicknesses);
along a contact zone only the closest pair is kept (one junction per crossing, one per ~2 contact_nm along a parallel run).

Constraints, each as a dimensionless squared residual averaged over its class:
  length      r = |b| / b0 - 1                         per bond (bead to bead)
  curvature   (u - u0)^2 / <u0^2>,  u = |t(k + s) - t(k)| per bead and per scale s (EXPAND_CURV_SCALES_NM): the chord between
              unit tangents s apart (= 2 sin(theta / 2)); several scales so that a chain cannot keep its local bending angle by
              twisting into a zigzag (torsion) while losing its shape
  junction distance  (|D| - D0) / max(D0, d)           between consecutive junctions along the same chain
  contact     (|c| - c0) / d                           between the two beads of every junction (minimum image)
E = w_len <r_len^2> + w_curv <...> + w_jd <r_jd^2> + w_contact <r_c^2>. The expansion is imposed by the boundary: periodic networks
expand their box (L -> lambda L, contacts across the box faces pull the network along); open networks (reconstructed SEM slab) keep
the beads near the faces of the field of view on the affine map x -> c + lambda (x - c) (anchors: the network continues outside).
lambda is raised in steps (continuation); every step starts from the affine map of the previous solution and is solved as a
minimisation of E (scipy L-BFGS-B with the analytic gradient 2 J^T r).

If all four classes can be kept at a given lambda, the expansion is geometrically consistent; residuals that stay large show which
boundary conditions contradict each other (inventory() gives the counts behind it, e.g. the slack contour / end-to-end of the
segments between junctions and the Maxwell count of rigid fibrils pinned at their junctions).
Volume fraction: phi = sum(contour x pi r^2) / V, V = lambda^3 V0 (overlaps not removed; with kept lengths phi = phi0 / lambda^3).
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [hydrosim/expand.py:41](../../hydrosim/expand.py#L41) — `def resample_chain(P, step):` (bis Zeile 49).
- [hydrosim/expand.py:50](../../hydrosim/expand.py#L50) — `def _min_image(v, box):` (bis Zeile 53).
- [hydrosim/expand.py:55](../../hydrosim/expand.py#L55) — `class Graph:` (bis Zeile 84).
- [hydrosim/expand.py:69](../../hydrosim/expand.py#L69) — `def n_chains(self):` (bis Zeile 71).
- [hydrosim/expand.py:73](../../hydrosim/expand.py#L73) — `def chain(self):` (bis Zeile 75).
- [hydrosim/expand.py:76](../../hydrosim/expand.py#L76) — `def chains(self, X=None):` (bis Zeile 79).
- [hydrosim/expand.py:81](../../hydrosim/expand.py#L81) — `def d_ref(self):` (bis Zeile 84).
- [hydrosim/expand.py:85](../../hydrosim/expand.py#L85) — `def find_junctions(X, starts, contact_nm, step, box=None):` (bis Zeile 113).
- [hydrosim/expand.py:114](../../hydrosim/expand.py#L114) — `def build(curves, radii, contact_nm, step=None, box=None, bounds=None, anchor_margin=None, scales_nm=None, volume0=None):` (bis Zeile 142).
- [hydrosim/expand.py:145](../../hydrosim/expand.py#L145) — `def topology(G: Graph):` (bis Zeile 171).
- [hydrosim/expand.py:174](../../hydrosim/expand.py#L174) — `def junction_nodes(G: Graph):` (bis Zeile 212).
- [hydrosim/expand.py:183](../../hydrosim/expand.py#L183) — `def find(i):` (bis Zeile 187).
- [hydrosim/expand.py:213](../../hydrosim/expand.py#L213) — `def inventory(G: Graph, T=None):` (bis Zeile 259).
- [hydrosim/expand.py:260](../../hydrosim/expand.py#L260) — `def volume_fraction(G: Graph, X, lam):` (bis Zeile 265).
- [hydrosim/expand.py:271](../../hydrosim/expand.py#L271) — `def _parts(X, T, G, lam):` (bis Zeile 294).
- [hydrosim/expand.py:295](../../hydrosim/expand.py#L295) — `def _weights(T, w):` (bis Zeile 304).
- [hydrosim/expand.py:305](../../hydrosim/expand.py#L305) — `def _residual_vector(p, wf):` (bis Zeile 311).
- [hydrosim/expand.py:312](../../hydrosim/expand.py#L312) — `def _terms(p, T, G, wf):` (bis Zeile 342).
- [hydrosim/expand.py:343](../../hydrosim/expand.py#L343) — `def _jacobian(p, T, G, wf, nbead):` (bis Zeile 352).
- [hydrosim/expand.py:353](../../hydrosim/expand.py#L353) — `def _gradient(p, T, G, wf, r, nbead):` (bis Zeile 360).
- [hydrosim/expand.py:361](../../hydrosim/expand.py#L361) — `def energy(G: Graph, T, X, lam, w):` (bis Zeile 365).
- [hydrosim/expand.py:366](../../hydrosim/expand.py#L366) — `def _solve(G, T, X, lam, w, max_iter):` (bis Zeile 389).
- [hydrosim/expand.py:377](../../hydrosim/expand.py#L377) — `def fg(x):` (bis Zeile 382).
- [hydrosim/expand.py:390](../../hydrosim/expand.py#L390) — `def expand(G: Graph, lams, weights, T=None, step=None, max_iter=None, log=None, device=None):` (bis Zeile 418).
- [hydrosim/expand.py:419](../../hydrosim/expand.py#L419) — `def metrics(G: Graph, T, X, lam, weights=None):` (bis Zeile 461).
- [hydrosim/expand.py:462](../../hydrosim/expand.py#L462) — `def to_network(G: Graph, X, lam, params, kind="fibril"):` (bis Zeile 483).
- [hydrosim/expand.py:499](../../hydrosim/expand.py#L499) — `def expand_z(G: Graph, lam_z, T=None):` (bis Zeile 547).
- [hydrosim/expand.py:548](../../hydrosim/expand.py#L548) — `def volume_fraction_z(G: Graph, X, lam_z):` (bis Zeile 553).
- [hydrosim/expand.py:554](../../hydrosim/expand.py#L554) — `def lambda_z_for_phi(G: Graph, phi_target, T=None, lo=1.0, hi=40.0, tol=1e-4):` (bis Zeile 567).
- [hydrosim/expand.py:568](../../hydrosim/expand.py#L568) — `def metrics_z(G: Graph, T, X, lam_z):` (bis Zeile 605).
- [hydrosim/expand.py:606](../../hydrosim/expand.py#L606) — `def to_network_z(G: Graph, X, lam_z, params, kind="fibril"):` (bis Zeile 624).

Importe (deklarierte, Verwendung nicht garantiert):

- [hydrosim/expand.py:29](../../hydrosim/expand.py#L29) `from __future__ import annotations`
- [hydrosim/expand.py:31](../../hydrosim/expand.py#L31) `from dataclasses import dataclass, field`
- [hydrosim/expand.py:33](../../hydrosim/expand.py#L33) `import numpy as np`
- [hydrosim/expand.py:34](../../hydrosim/expand.py#L34) `from scipy.spatial import cKDTree`
- [hydrosim/expand.py:36](../../hydrosim/expand.py#L36) `from . import config as C`
- [hydrosim/expand.py:238](../../hydrosim/expand.py#L238) `from scipy.sparse import coo_matrix`
- [hydrosim/expand.py:239](../../hydrosim/expand.py#L239) `from scipy.sparse.csgraph import connected_components`
- [hydrosim/expand.py:345](../../hydrosim/expand.py#L345) `from scipy.sparse import csr_matrix`
- [hydrosim/expand.py:369](../../hydrosim/expand.py#L369) `from scipy.optimize import minimize`
- [hydrosim/expand.py:465](../../hydrosim/expand.py#L465) `from dataclasses import replace`
- [hydrosim/expand.py:466](../../hydrosim/expand.py#L466) `from .network import Network`
- [hydrosim/expand.py:501](../../hydrosim/expand.py#L501) `from scipy.sparse import coo_matrix`
- [hydrosim/expand.py:502](../../hydrosim/expand.py#L502) `from scipy.sparse.linalg import spsolve`
- [hydrosim/expand.py:608](../../hydrosim/expand.py#L608) `from dataclasses import replace`
- [hydrosim/expand.py:609](../../hydrosim/expand.py#L609) `from .network import Network`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`network`, `model`, `junctions`, `Representation`, `beads`, `contact_nm`, `kept`, `bond`, `curvature`, `t`, `s`, `apart`, `sin`, `zigzag`, `distance`, `max`, `contact`, `junction`, `box`, `networks`, `lambda`, `steps`, `E`, `other`, `inventory`, `sum`, `V0`, `resample_chain`, `ceil`, `segments`, `np.asarray`, `np.concatenate`, `np.cumsum`, `np.linalg.norm`, `np.diff`, `int`, `np.ceil`, `np.linspace`, `np.column_stack`, `np.interp`, `range`, `_min_image`, `np.round`, `map`, `volume`, `field`, `n_chains`, `len`, `chain`, `np.repeat`, `np.arange`, `chains`, `zip`, `d_ref`, `float`, `np.mean`, `find_junctions`, `zone`, `np.floor`, `np.where`, `cKDTree`, `tree.query_pairs`, `np.zeros`, `np.argsort`, `acc.setdefault`, `any`, `abs`, `lst.append`, `out.append`, `np.array`, `reshape`, `build`, `lines`, `of`, `bounds`, `face`, `enumerate`, `pieces`, `np.vstack`, `np.prod`, `np.any`, `tuple`, `sorted`, `round`, `Graph`, `topology`, `np.sqrt`, `np.sum`, `curv.append`, `np.unique`, `G.junctions.ravel`, `np.sort`, `junction_nodes`, `clusters`, `degree`, `find`, `query_pairs`, `lab.max`, `set`, `in`, `if`, `seen.add`, `G.chains`, `bead`, `np.degrees`, `np.arcsin`, `np.clip`, `th.mean`, `np.radians`, `coo_matrix`, `np.ones`, `connected_components`, `np.bincount`, `Lc.max`, `contour.sum`, `contour.max`, `has_j.sum`, `np.maximum`, `graph`, `volume_fraction`, `expansion`, `zero`, `_parts`, `append`, `_weights`, `n`, `_residual_vector`, `_terms`, `x_bead`, `_jacobian`, `X`, `ravel`, `g.ravel`, `csr_matrix`, `_gradient`, `d`, `energy`, `means`, `_solve`, `gradient`, `free.any`, `X.copy`, `fg`, `Xf.copy`, `x.reshape`, `minimize`, `res.x.reshape`, `str`, `expand`, `solution`, `minimised`, `grid.append`, `min`, `G.X0.copy`, `metrics`, `log`, `count`, `for`, `rel.append`, `fb.mean`, `np.percentile`, `np.abs`, `np.square`, `np.median`, `to_network`, `lines.append`, `ch.copy`, `rads.append`, `kinds.append`, `replace`, `Network`, `only`, `reconstructed`, `lambda_z`, `as`, `z`, `nm`, `expand_z`, `rhs.append`, `w.append`, `np.full`, `rows.append`, `cols.append`, `vals.append`, `tocsr`, `A.T.multiply`, `spsolve`, `tocsc`, `X0.copy`, `volume_fraction_z`, `lambda_z_for_phi`, `phi_target`, `f`, `ValueError`, `else`, `metrics_z`, `Projected`, `incl0.mean`, `incl.mean`, `np.ptp`, `to_network_z`, `list`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [hydrosim/expand.py:19](../../hydrosim/expand.py#L19) `expand their box (L -> lambda L, contacts across the box faces pull the network along); open networks (reconstructed SEM slab) keep`
- [hydrosim/expand.py:60](../../hydrosim/expand.py#L60) `box: np.ndarray | None              # periodic box (3,), None = open`
- [hydrosim/expand.py:61](../../hydrosim/expand.py#L61) `anchors: np.ndarray                 # (N,) bool: beads held on the affine map (open networks)`
- [hydrosim/expand.py:121](../../hydrosim/expand.py#L121) `# bridges of the generator below 2 step) collapse under load; their two ends are within contact distance, so the connection stays`

## hydrosim/field.py

- Modul: `hydrosim.field`; 134 Textzeilen.
- Ziel: `src/hydrosim/field.py`.
- Einstieg: Kein __main__-Guard erkannt; Bibliothek/Test/Hilfsmodul.
- Testbezüge (lexikalische Kandidaten): tests/test_validation.py:18
- Migration: Mittel; primär physischer src-Umzug, relative Importe und Serialisierung prüfen. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Exact distance-to-surface field of a periodic network on a regular grid (GPU, numba CUDA).

F(x) = min over capsules (|x - segment| - r)  ( < 0 inside the solid, > 0 in the pore space,
equal to the radius of the largest empty sphere centred at x).
Every capsule writes F into all grid nodes within its bounding box enlarged by r_cut
(atomic minimum), so F is exact up to r_cut and capped at r_cut beyond. The caller asks for
r_cut above every distance it needs; field_with_full_range() doubles r_cut until no node is
capped, so the full field is exact (no extrapolation, no fallback value).
Grid nodes sit at x = i h, i = 0 .. n - 1, periodic with n h = L.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [hydrosim/field.py:25](../../hydrosim/field.py#L25) — `def _splat(ax, ay, az, bx, by, bz, rad, nx, ny, nz, h, r_cut, field, first):` (bis Zeile 59).
- [hydrosim/field.py:60](../../hydrosim/field.py#L60) — `def capsules(net: Network, step=None):` (bis Zeile 70).
- [hydrosim/field.py:71](../../hydrosim/field.py#L71) — `def distance_field(net: Network, h: float, r_cut: float, batch=4096):` (bis Zeile 86).
- [hydrosim/field.py:87](../../hydrosim/field.py#L87) — `def field_with_full_range(net: Network, h: float, r_cut: float, max_r_cut: float):` (bis Zeile 98).
- [hydrosim/field.py:103](../../hydrosim/field.py#L103) — `def full_field(net: Network, h: float, r_near: float = 16.0, chunk=2_000_000):` (bis Zeile 134).

Importe (deklarierte, Verwendung nicht garantiert):

- [hydrosim/field.py:12](../../hydrosim/field.py#L12) `from __future__ import annotations`
- [hydrosim/field.py:14](../../hydrosim/field.py#L14) `import math`
- [hydrosim/field.py:16](../../hydrosim/field.py#L16) `import numpy as np`
- [hydrosim/field.py:17](../../hydrosim/field.py#L17) `from numba import cuda`
- [hydrosim/field.py:19](../../hydrosim/field.py#L19) `from .network import Network, resample, wrap`
- [hydrosim/field.py:112](../../hydrosim/field.py#L112) `from scipy.spatial import cKDTree`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`grid`, `F`, `capsules`, `r_cut`, `field_with_full_range`, `exact`, `nm`, `_splat`, `int`, `math.floor`, `min`, `math.ceil`, `max`, `range`, `math.sqrt`, `cuda.atomic.min`, `zip`, `resample`, `len`, `a.append`, `b.append`, `r.append`, `np.full`, `np.vstack`, `wrap`, `return`, `astype`, `np.concatenate`, `distance_field`, `np.round`, `np.allclose`, `ValueError`, `cuda.to_device`, `np.ascontiguousarray`, `in`, `tuple`, `np.float32`, `cuda.synchronize`, `field.copy_to_host`, `capped`, `full_field`, `f.max`, `RuntimeError`, `polyline`, `remaining`, `of`, `ripple`, `np.flatnonzero`, `F.ravel`, `net.spheres`, `cKDTree`, `np.asarray`, `np.unravel_index`, `np.column_stack`, `np.arange`, `tree.query`, `np.min`, `np.minimum`, `rad.max`, `np.any`, `out.reshape`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

Kein Ausdruck durch Suchmuster erkannt; kein Nachweis von Nebenwirkungsfreiheit.

## hydrosim/geometry.py

- Modul: `hydrosim.geometry`; 180 Textzeilen.
- Ziel: `src/hydrosim/geometry.py`.
- Einstieg: Kein __main__-Guard erkannt; Bibliothek/Test/Hilfsmodul.
- Testbezüge (lexikalische Kandidaten): tests/test_validation.py:18, tests/test_validation.py:949
- Migration: Mittel; primär physischer src-Umzug, relative Importe und Serialisierung prüfen. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Pore geometry of the 3D network from the exact distance field F (field.py).

  accessible fraction f(a)    share of the total volume where the centre of a sphere of
                              radius a fits: P(F > a)
  cavity size (3D local thickness, Hildebrand & Rueegsegger 1997): for every pore node the
                              diameter of the largest empty sphere that contains it; the
                              volume-weighted distribution, mean and median. Same algorithm
                              as HyPoPy local_thickness.py, in 3D and periodic, with exact
                              F instead of a voxel EDT for the sphere centres.
  throat size                 largest sphere diameter 2 a* for which {F > a*} spans the block
                              from face to face (6-connected grid nodes), per axis; above it a
                              particle cannot cross the block (no long-range diffusion).
  spanning fraction           share of the accessible volume that belongs to a spanning cluster
                              (the rest are closed pockets that trap a particle).
  mesh size                   xi = L_V^(-1/2) with the fibril length density L_V.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [hydrosim/geometry.py:25](../../hydrosim/geometry.py#L25) — `def lt_radii(r_max, fine_step=0.5, fine_max=16.0, growth=1.04):` (bis Zeile 32).
- [hydrosim/geometry.py:33](../../hydrosim/geometry.py#L33) — `def _dist_to_set_periodic(core, h, pad, threads):` (bis Zeile 38).
- [hydrosim/geometry.py:39](../../hydrosim/geometry.py#L39) — `def local_thickness_3d(F, h, threads=16):` (bis Zeile 52).
- [hydrosim/geometry.py:53](../../hydrosim/geometry.py#L53) — `def spanning(mask):` (bis Zeile 62).
- [hydrosim/geometry.py:63](../../hydrosim/geometry.py#L63) — `def spanning_fraction(F, a):` (bis Zeile 79).
- [hydrosim/geometry.py:80](../../hydrosim/geometry.py#L80) — `def throat_radius(F, tol=0.05):` (bis Zeile 97).
- [hydrosim/geometry.py:98](../../hydrosim/geometry.py#L98) — `def summary(F, h, length_density_nm2, particle_diameters_nm):` (bis Zeile 118).
- [hydrosim/geometry.py:119](../../hydrosim/geometry.py#L119) — `def pore_network(F, h, sigma=0.4, r_max=4, exclude_border=True):` (bis Zeile 180).

Importe (deklarierte, Verwendung nicht garantiert):

- [hydrosim/geometry.py:18](../../hydrosim/geometry.py#L18) `from __future__ import annotations`
- [hydrosim/geometry.py:20](../../hydrosim/geometry.py#L20) `import cc3d`
- [hydrosim/geometry.py:21](../../hydrosim/geometry.py#L21) `import edt`
- [hydrosim/geometry.py:22](../../hydrosim/geometry.py#L22) `import numpy as np`
- [hydrosim/geometry.py:129](../../hydrosim/geometry.py#L129) `from scipy import ndimage as ndi`
- [hydrosim/geometry.py:130](../../hydrosim/geometry.py#L130) `from scipy.spatial import cKDTree`
- [hydrosim/geometry.py:131](../../hydrosim/geometry.py#L131) `from skimage.feature import peak_local_max`
- [hydrosim/geometry.py:132](../../hydrosim/geometry.py#L132) `from skimage.segmentation import watershed`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`F`, `f`, `P`, `size`, `face`, `block`, `cluster`, `lt_radii`, `local_thickness.radii`, `np.arange`, `min`, `np.geomspace`, `max`, `int`, `np.ceil`, `np.log`, `np.array`, `np.unique`, `np.concatenate`, `_dist_to_set_periodic`, `np.pad`, `edt.edt`, `local_thickness_3d`, `diameter`, `np.zeros`, `float`, `F.max`, `core.any`, `spanning`, `axis`, `cc3d.connected_components`, `range`, `np.take`, `out.append`, `np.intersect1d`, `spanning_fraction`, `nodes`, `np.count_nonzero`, `set`, `tolist`, `np.bincount`, `lab.ravel`, `list`, `sum`, `throat_radius`, `a`, `np.asarray`, `summary`, `void.mean`, `v.mean`, `np.median`, `np.percentile`, `mean`, `np.nanmean`, `access.append`, `np.mean`, `pore_network`, `principle`, `here`, `the`, `voxels`, `dropped`, `border`, `out`, `ndi.gaussian_filter`, `np.where`, `astype`, `peak_local_max`, `pore.astype`, `tuple`, `np.argsort`, `cKDTree`, `np.ones`, `len`, `tree.query_ball_point`, `watershed`, `necks`, `ndi.maximum`, `in`, `a_all.append`, `np.minimum`, `b_all.append`, `np.maximum`, `v_all.append`, `a.astype`, `np.lexsort`, `np.column_stack`, `ravel`, `good_p.sum`, `good_t.sum`, `coord.mean`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

Kein Ausdruck durch Suchmuster erkannt; kein Nachweis von Nebenwirkungsfreiheit.

## hydrosim/hypopy_bridge.py

- Modul: `hydrosim.hypopy_bridge`; 130 Textzeilen.
- Ziel: `src/hydrosim/hypopy_bridge.py`.
- Einstieg: Kein __main__-Guard erkannt; Bibliothek/Test/Hilfsmodul.
- Testbezüge (lexikalische Kandidaten): tests/test_architecture.py:36, tests/test_validation.py:159
- Migration: Mittel; primär physischer src-Umzug, relative Importe und Serialisierung prüfen. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Access to HyPoPy (repository ../HyPoPy, imported read-only, never modified).

All pore measurements of SEM images, simulated or measured, are computed with HyPoPy's
own functions so that both sides use identical code:
  batch_unthresholded.pore_mask            threshold + HyPoPy 3x3 close/open cleanup
  batch_unthresholded.local_thickness_columns   local thickness, loose and restrictive
  Analysis_neu._compute_pore_stats          HyPoPy EDM pore diameter (6 x mean EDT)
  Analysis_neu.threshold_single_mask        pore fraction as in batch_unthresholded
  hypopy_publication.measurements.measure_pores   shape descriptors per pore
The full legacy batch (figures, threshold sweep) is run through run_batch() with
batch_unthresholded.main; its results root is redirected at runtime (module attribute,
no file change) to the simulation output folder.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [hydrosim/hypopy_bridge.py:39](../../hydrosim/hypopy_bridge.py#L39) — `def write_sem_tiff(path, image_u16, pixel_nm):` (bis Zeile 52).
- [hydrosim/hypopy_bridge.py:53](../../hydrosim/hypopy_bridge.py#L53) — `def cleaned_mask(image, threshold, bright=False):` (bis Zeile 56).
- [hydrosim/hypopy_bridge.py:57](../../hydrosim/hypopy_bridge.py#L57) — `def shape_summary(mask, pixel_um):` (bis Zeile 73).
- [hydrosim/hypopy_bridge.py:74](../../hydrosim/hypopy_bridge.py#L74) — `def hypopy_metrics(image, low, high, pixel_um, bright=False, shapes=True):` (bis Zeile 94).
- [hydrosim/hypopy_bridge.py:95](../../hydrosim/hypopy_bridge.py#L95) — `def run_batch(source, names, thresholds, out_root, prefix):` (bis Zeile 108).
- [hydrosim/hypopy_bridge.py:110](../../hydrosim/hypopy_bridge.py#L110) — `def cross_sections(F, h, positions=C.CUT_POSITIONS_NM, verbose=True):` (bis Zeile 130).

Importe (deklarierte, Verwendung nicht garantiert):

- [hydrosim/hypopy_bridge.py:15](../../hydrosim/hypopy_bridge.py#L15) `from __future__ import annotations`
- [hydrosim/hypopy_bridge.py:17](../../hydrosim/hypopy_bridge.py#L17) `import os`
- [hydrosim/hypopy_bridge.py:18](../../hydrosim/hypopy_bridge.py#L18) `import sys`
- [hydrosim/hypopy_bridge.py:19](../../hydrosim/hypopy_bridge.py#L19) `from pathlib import Path`
- [hydrosim/hypopy_bridge.py:21](../../hydrosim/hypopy_bridge.py#L21) `import numpy as np`
- [hydrosim/hypopy_bridge.py:22](../../hydrosim/hypopy_bridge.py#L22) `import tifffile`
- [hydrosim/hypopy_bridge.py:23](../../hydrosim/hypopy_bridge.py#L23) `from skimage.measure import label`
- [hydrosim/hypopy_bridge.py:25](../../hydrosim/hypopy_bridge.py#L25) `from . import config as C`
- [hydrosim/hypopy_bridge.py:31](../../hydrosim/hypopy_bridge.py#L31) `import Analysis_neu                                     # noqa: E402`
- [hydrosim/hypopy_bridge.py:32](../../hydrosim/hypopy_bridge.py#L32) `import batch_unthresholded                              # noqa: E402`
- [hydrosim/hypopy_bridge.py:33](../../hydrosim/hypopy_bridge.py#L33) `from hypopy_publication.calibration import read_calibration   # noqa: E402`
- [hydrosim/hypopy_bridge.py:34](../../hydrosim/hypopy_bridge.py#L34) `from hypopy_publication.measurements import measure_pores     # noqa: E402`
- [hydrosim/hypopy_bridge.py:111](../../hydrosim/hypopy_bridge.py#L111) `from hydrosim import hypopy_bridge as hb`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`HyPoPy`, `diameter`, `batch`, `run_batch`, `runtime`, `os.environ.setdefault`, `str`, `sys.path.insert`, `write_sem_tiff`, `Path`, `tifffile.imwrite`, `read_calibration`, `Analysis_neu.extract_scale_info`, `not`, `np.isclose`, `ValueError`, `cleaned_mask`, `batch_unthresholded.pore_mask`, `shape_summary`, `label`, `labels.max`, `measure_pores`, `np.zeros`, `to_numpy`, `len`, `in`, `np.argsort`, `np.cumsum`, `w.sum`, `float`, `np.searchsorted`, `hypopy_metrics`, `loose`, `restrictive`, `zip`, `Analysis_neu.threshold_single_mask`, `raw.mean`, `clean.mean`, `Analysis_neu._compute_pore_stats`, `clean.astype`, `items`, `out.update`, `batch_unthresholded.local_thickness_columns`, `out_root.mkdir`, `batch_unthresholded.main`, `cross_sections`, `all`, `np.ndim`, `axis`, `enumerate`, `int`, `round`, `np.take`, `LT.summary`, `LT.local_thickness`, `hb.Analysis_neu._compute_pore_stats`, `pore.astype`, `rows.append`, `pore.mean`, `print`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [hydrosim/hypopy_bridge.py:6](../../hydrosim/hypopy_bridge.py#L6) `batch_unthresholded.pore_mask            threshold + HyPoPy 3x3 close/open cleanup`
- [hydrosim/hypopy_bridge.py:27](../../hydrosim/hypopy_bridge.py#L27) `os.environ.setdefault("MPLBACKEND", "Agg")`
- [hydrosim/hypopy_bridge.py:28](../../hydrosim/hypopy_bridge.py#L28) `if str(C.HYPOPY_SOFTWARE) not in sys.path:`
- [hydrosim/hypopy_bridge.py:29](../../hydrosim/hypopy_bridge.py#L29) `sys.path.insert(0, str(C.HYPOPY_SOFTWARE))`
- [hydrosim/hypopy_bridge.py:43](../../hydrosim/hypopy_bridge.py#L43) `tifffile.imwrite(path, image_u16, ome=True,`
- [hydrosim/hypopy_bridge.py:98](../../hydrosim/hypopy_bridge.py#L98) `out_root.mkdir(parents=True, exist_ok=True)`

## hydrosim/network.py

- Modul: `hydrosim.network`; 458 Textzeilen.
- Ziel: `src/hydrosim/network.py`.
- Einstieg: Kein __main__-Guard erkannt; Bibliothek/Test/Hilfsmodul.
- Testbezüge (lexikalische Kandidaten): tests/test_validation.py:19, tests/test_validation.py:61, tests/test_validation.py:578
- Migration: Mittel; primär physischer src-Umzug, relative Importe und Serialisierung prüfen. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Fibrillar hydrogel network in a periodic block, in nm. Port of the printable network
generator Hydrogel-Data-Analysis/hydro_analysis/3D_Visualisation/3D_Print_Hydrogel
(read, not modified) with these differences, all required by the simulation:

- periodic boundaries in x, y and z instead of walls (no wall steering, no clamping);
  every distance is the minimum-image distance, so the block tiles space;
- fibril diameters drawn per fibril from a Gaussian (mean and SD from config);
- the number of fibrils is iterated until the measured solid volume fraction
  (fibrils + bridges, overlaps counted once) matches the target volume fraction;
- the solid is represented exactly as a union of spheres along every centre line
  (spacing 0.5 nm, deviation from a smooth tube <= s^2 / (8 r) = 0.005 nm); the
  convolution surface of the print version is only needed for the STL and is not used.

Construction order as in the print version: worm-like chain growth with avoidance of
nearly parallel neighbours, one smooth Bezier bridge from every free end to another
fibril, straight junctions wherever two axes come closer than r_a + r_b + MIN_GAP,
then the fibril graph is made connected and 2-edge-connected.
Added here (user, 2026-10-12: contact rules may change): adhesion at crossings before the junctions,
non-parallel fibrils passing closer than ADHESION_GAP_NM are bent into contact (adhere_crossings).
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [hydrosim/network.py:39](../../hydrosim/network.py#L39) — `def wrap(x, box):` (bis Zeile 44).
- [hydrosim/network.py:45](../../hydrosim/network.py#L45) — `def min_image(v, box):` (bis Zeile 48).
- [hydrosim/network.py:49](../../hydrosim/network.py#L49) — `def _normalize(v):` (bis Zeile 52).
- [hydrosim/network.py:53](../../hydrosim/network.py#L53) — `def bezier(p0, p1, p2, p3, step):` (bis Zeile 59).
- [hydrosim/network.py:60](../../hydrosim/network.py#L60) — `def resample(line, step):` (bis Zeile 67).
- [hydrosim/network.py:69](../../hydrosim/network.py#L69) — `class NetworkParams:` (bis Zeile 87).
- [hydrosim/network.py:89](../../hydrosim/network.py#L89) — `class Network:` (bis Zeile 124).
- [hydrosim/network.py:97](../../hydrosim/network.py#L97) — `def box(self):` (bis Zeile 99).
- [hydrosim/network.py:100](../../hydrosim/network.py#L100) — `def spheres(self, spacing=C.SPHERE_SPACING_NM):` (bis Zeile 108).
- [hydrosim/network.py:109](../../hydrosim/network.py#L109) — `def segments(self, step=C.STEP_NM):` (bis Zeile 120).
- [hydrosim/network.py:121](../../hydrosim/network.py#L121) — `def total_length_nm(self):` (bis Zeile 124).
- [hydrosim/network.py:127](../../hydrosim/network.py#L127) — `def grow_fibrils(rng, p: NetworkParams, n, radii):` (bis Zeile 165).
- [hydrosim/network.py:166](../../hydrosim/network.py#L166) — `def closest_segments(a0, a1, b0, b1):` (bis Zeile 183).
- [hydrosim/network.py:184](../../hydrosim/network.py#L184) — `def adhere_crossings(p: NetworkParams, fibrils, radii):` (bis Zeile 238).
- [hydrosim/network.py:239](../../hydrosim/network.py#L239) — `def _tangent(fibrils, c, i):` (bis Zeile 244).
- [hydrosim/network.py:245](../../hydrosim/network.py#L245) — `def _perp_towards(q, tq, target):` (bis Zeile 253).
- [hydrosim/network.py:254](../../hydrosim/network.py#L254) — `def connect_free_ends(p, fibrils, radii, tree, owner, index, unwrapped):` (bis Zeile 282).
- [hydrosim/network.py:283](../../hydrosim/network.py#L283) — `def contact_bridges(p, radii, tree, owner, index, unwrapped):` (bis Zeile 314).
- [hydrosim/network.py:315](../../hydrosim/network.py#L315) — `def _components(n, edges, skip=None):` (bis Zeile 323).
- [hydrosim/network.py:324](../../hydrosim/network.py#L324) — `def _cut_edges(n, edges):` (bis Zeile 331).
- [hydrosim/network.py:332](../../hydrosim/network.py#L332) — `def reinforce(p, fibrils, radii, owner, index, unwrapped, edges):` (bis Zeile 386).
- [hydrosim/network.py:339](../../hydrosim/network.py#L339) — `def closest_between(idx_a, idx_b):` (bis Zeile 344).
- [hydrosim/network.py:345](../../hydrosim/network.py#L345) — `def add_bridge(i, j):` (bis Zeile 356).
- [hydrosim/network.py:387](../../hydrosim/network.py#L387) — `def measure_volume_fraction(net: Network, n_points=2_000_000, seed=0):` (bis Zeile 400).
- [hydrosim/network.py:401](../../hydrosim/network.py#L401) — `def _build_once(p: NetworkParams, n: int):` (bis Zeile 433).
- [hydrosim/network.py:434](../../hydrosim/network.py#L434) — `def build_network(p: NetworkParams, max_iter=8, verbose=True) -> Network:` (bis Zeile 458).

Importe (deklarierte, Verwendung nicht garantiert):

- [hydrosim/network.py:22](../../hydrosim/network.py#L22) `from __future__ import annotations`
- [hydrosim/network.py:24](../../hydrosim/network.py#L24) `import time`
- [hydrosim/network.py:25](../../hydrosim/network.py#L25) `from dataclasses import dataclass, field`
- [hydrosim/network.py:26](../../hydrosim/network.py#L26) `from itertools import chain`
- [hydrosim/network.py:28](../../hydrosim/network.py#L28) `import networkx as nx`
- [hydrosim/network.py:29](../../hydrosim/network.py#L29) `import numpy as np`
- [hydrosim/network.py:30](../../hydrosim/network.py#L30) `from scipy.sparse import coo_matrix`
- [hydrosim/network.py:31](../../hydrosim/network.py#L31) `from scipy.sparse.csgraph import connected_components`
- [hydrosim/network.py:32](../../hydrosim/network.py#L32) `from scipy.spatial import cKDTree`
- [hydrosim/network.py:34](../../hydrosim/network.py#L34) `from . import config as C`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`walls`, `Gaussian`, `fraction`, `line`, `here`, `contact`, `wrap`, `np.floor`, `np.where`, `min_image`, `np.round`, `_normalize`, `np.linalg.norm`, `bezier`, `max`, `int`, `np.ceil`, `np.linspace`, `return`, `resample`, `np.diff`, `np.concatenate`, `np.cumsum`, `np.column_stack`, `np.interp`, `range`, `lines`, `field`, `box`, `np.asarray`, `spheres`, `centres`, `zip`, `cs.append`, `rs.append`, `np.full`, `len`, `np.vstack`, `segments`, `Capsules`, `a.append`, `b.append`, `r.append`, `total_length_nm`, `float`, `sum`, `grow_fibrils`, `parallel`, `unwrapped`, `round`, `np.sqrt`, `np.empty`, `rng.uniform`, `np.empty_like`, `rng.normal`, `np.zeros_like`, `reshape`, `cKDTree`, `version`, `tree.query_ball_point`, `np.fromiter`, `map`, `lens.sum`, `chain.from_iterable`, `np.repeat`, `np.arange`, `np.abs`, `np.einsum`, `np.maximum`, `np.add.at`, `closest_segments`, `pairs`, `np.clip`, `adhere_crossings`, `fibrils`, `exp`, `length`, `crossing`, `fibrils.reshape`, `np.tile`, `radii.max`, `tree.query_pairs`, `np.minimum`, `np.argsort`, `min`, `else`, `any`, `abs`, `accepted.get`, `accepted.setdefault`, `append`, `keep.append`, `fibrils.copy`, `np.exp`, `_tangent`, `_perp_towards`, `np.dot`, `np.cross`, `connect_free_ends`, `in`, `RuntimeError`, `np.argmin`, `bridges.append`, `brad.append`, `edges.append`, `contact_bridges`, `form`, `astype`, `np.unique`, `np.sort`, `list`, `tolist`, `_components`, `np.array`, `coo_matrix`, `np.ones`, `connected_components`, `_cut_edges`, `nx.Graph`, `g.add_nodes_from`, `g.add_edges_from`, `edges.keys`, `nx.bridges`, `reinforce`, `attachment`, `closest_between`, `ta.query`, `add_bridge`, `extra.append`, `edges.get`, `labels.max`, `np.bincount`, `np.isin`, `np.flatnonzero`, `measure_volume_fraction`, `union`, `net.spheres`, `np.random.default_rng`, `tree.query`, `rad.max`, `np.isfinite`, `np.any`, `inside.mean`, `_build_once`, `ValueError`, `np.zeros`, `for`, `edges.items`, `fibril`, `degree.min`, `np.median`, `Network`, `build_network`, `time.perf_counter`, `np.prod`, `print`, `tried.values`, `net.stats.update`, `SE`, `density`, `net.total_length_nm`, `time`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

Kein Ausdruck durch Suchmuster erkannt; kein Nachweis von Nebenwirkungsfreiheit.

## hydrosim/plotting.py

- Modul: `hydrosim.plotting`; 76 Textzeilen.
- Ziel: `src/hydrosim/plotting.py`.
- Einstieg: Kein __main__-Guard erkannt; Bibliothek/Test/Hilfsmodul.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel; primär physischer src-Umzug, relative Importe und Serialisierung prüfen. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Figure helpers following Styleguide_Figures_Dissertation.md (v2) of Hydrogel-Data-Analysis:
rcParams from its thesis.mplstyle, width classes, particle-size colours imported from
Correlations.SIZE_COLORS (never copied), DLS labels from core.io.get_dls_labels().
Plots are saved as PDF, images as PNG at 600 dpi, never with bbox_inches="tight".
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [hydrosim/plotting.py:39](../../hydrosim/plotting.py#L39) — `def style():` (bis Zeile 43).
- [hydrosim/plotting.py:44](../../hydrosim/plotting.py#L44) — `def size_color(dls_label_nm, dls_map):` (bis Zeile 49).
- [hydrosim/plotting.py:50](../../hydrosim/plotting.py#L50) — `def add_log_minor_ticks(ax, axis="both"):` (bis Zeile 56).
- [hydrosim/plotting.py:57](../../hydrosim/plotting.py#L57) — `def panel_label(ax, text, x=0.03, y=0.97, color="black"):` (bis Zeile 60).
- [hydrosim/plotting.py:61](../../hydrosim/plotting.py#L61) — `def scalebar(ax, length_px, label, color="white", pad=0.04, height_frac=0.012):` (bis Zeile 70).
- [hydrosim/plotting.py:71](../../hydrosim/plotting.py#L71) — `def save(fig, path):` (bis Zeile 76).

Importe (deklarierte, Verwendung nicht garantiert):

- [hydrosim/plotting.py:7](../../hydrosim/plotting.py#L7) `from __future__ import annotations`
- [hydrosim/plotting.py:9](../../hydrosim/plotting.py#L9) `import sys`
- [hydrosim/plotting.py:10](../../hydrosim/plotting.py#L10) `from contextlib import contextmanager`
- [hydrosim/plotting.py:12](../../hydrosim/plotting.py#L12) `import matplotlib`
- [hydrosim/plotting.py:15](../../hydrosim/plotting.py#L15) `import matplotlib.pyplot as plt  # noqa: E402`
- [hydrosim/plotting.py:16](../../hydrosim/plotting.py#L16) `import numpy as np  # noqa: E402`
- [hydrosim/plotting.py:17](../../hydrosim/plotting.py#L17) `from matplotlib.ticker import LogLocator, NullFormatter  # noqa: E402`
- [hydrosim/plotting.py:19](../../hydrosim/plotting.py#L19) `from . import config as C  # noqa: E402`
- [hydrosim/plotting.py:23](../../hydrosim/plotting.py#L23) `from hydro_analysis.MSD_Trackmate.Validation_Claude.Correlations import SIZE_COLORS  # noqa: E402`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`Styleguide_Figures_Dissertation.md`, `Correlations.SIZE_COLORS`, `core.io.get_dls_labels`, `matplotlib.use`, `str`, `sys.path.insert`, `reference`, `Hydrated`, `style`, `plt.style.context`, `size_color`, `next`, `dls_map.items`, `add_log_minor_ticks`, `in`, `getattr`, `a.get_scale`, `a.set_minor_locator`, `LogLocator`, `np.arange`, `a.set_minor_formatter`, `NullFormatter`, `panel_label`, `ax.text`, `scalebar`, `get_array`, `ax.add_patch`, `plt.Rectangle`, `save`, `path.parent.mkdir`, `fig.savefig`, `plt.close`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [hydrosim/plotting.py:21](../../hydrosim/plotting.py#L21) `if str(C.HYDRO_ANALYSIS_ROOT) not in sys.path:`
- [hydrosim/plotting.py:22](../../hydrosim/plotting.py#L22) `sys.path.insert(0, str(C.HYDRO_ANALYSIS_ROOT))`
- [hydrosim/plotting.py:71](../../hydrosim/plotting.py#L71) `def save(fig, path):`
- [hydrosim/plotting.py:72](../../hydrosim/plotting.py#L72) `path.parent.mkdir(parents=True, exist_ok=True)`

## hydrosim/printmodel.py

- Modul: `hydrosim.printmodel`; 223 Textzeilen.
- Ziel: `src/hydrosim/printmodel.py`.
- Einstieg: Kein __main__-Guard erkannt; Bibliothek/Test/Hilfsmodul.
- Testbezüge (lexikalische Kandidaten): tests/test_validation.py:893
- Migration: Mittel; primär physischer src-Umzug, relative Importe und Serialisierung prüfen. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Printable model of a reconstructed SEM image (user, 2026-10-16): a base plate with the binary SEM image engraved, a
margin with raised label and scale bar, and the reconstructed fibres above it, joined to the plate. Every connected
group of fibres that does not reach the plate gets a vertical pillar from its lowest point down into the plate, so no
part floats.

Geometry in mm, z up (plate top at z = 0). The solid is the region F < 0 of a signed distance field on a regular grid
(union = minimum, subtraction = maximum with the negated field); the surface is extracted with marching cubes, which
gives a closed (watertight) mesh.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [hydrosim/printmodel.py:18](../../hydrosim/printmodel.py#L18) — `def resample_polyline(p, step):` (bis Zeile 28).
- [hydrosim/printmodel.py:29](../../hydrosim/printmodel.py#L29) — `class Grid:` (bis Zeile 41).
- [hydrosim/printmodel.py:32](../../hydrosim/printmodel.py#L32) — `def __init__(self, lo, hi, h):` (bis Zeile 37).
- [hydrosim/printmodel.py:38](../../hydrosim/printmodel.py#L38) — `def full(self, value):` (bis Zeile 41).
- [hydrosim/printmodel.py:42](../../hydrosim/printmodel.py#L42) — `def tubes_sdf(grid, lines, radius, F=None, step=None):` (bis Zeile 71).
- [hydrosim/printmodel.py:72](../../hydrosim/printmodel.py#L72) — `def interval_sdf(v, a, b):` (bis Zeile 76).
- [hydrosim/printmodel.py:77](../../hydrosim/printmodel.py#L77) — `def box_sdf(grid, lo, hi):` (bis Zeile 85).
- [hydrosim/printmodel.py:86](../../hydrosim/printmodel.py#L86) — `def mask_sdf_2d(grid, mask, x0, y0, pix):` (bis Zeile 101).
- [hydrosim/printmodel.py:102](../../hydrosim/printmodel.py#L102) — `def extrude(grid, d2, z0, z1):` (bis Zeile 107).
- [hydrosim/printmodel.py:108](../../hydrosim/printmodel.py#L108) — `def cylinder_sdf(grid, xy, r, z0, z1):` (bis Zeile 114).
- [hydrosim/printmodel.py:115](../../hydrosim/printmodel.py#L115) — `def fibre_groups(lines, radius, plate_z, overlap, step=0.1):` (bis Zeile 143).
- [hydrosim/printmodel.py:144](../../hydrosim/printmodel.py#L144) — `def surface(F, grid):` (bis Zeile 157).
- [hydrosim/printmodel.py:158](../../hydrosim/printmodel.py#L158) — `def write_stl(path, verts, faces, title):` (bis Zeile 171).
- [hydrosim/printmodel.py:172](../../hydrosim/printmodel.py#L172) — `def stamp_cylinder(F, grid, xy, r, z0, z1):` (bis Zeile 185).
- [hydrosim/printmodel.py:186](../../hydrosim/printmodel.py#L186) — `def weld(verts, faces, tol=1e-4):` (bis Zeile 202).
- [hydrosim/printmodel.py:203](../../hydrosim/printmodel.py#L203) — `def sink_for_groups(lowest_z, n, floor, radius, overlap, margin=0.2):` (bis Zeile 211).
- [hydrosim/printmodel.py:212](../../hydrosim/printmodel.py#L212) — `def fill_cavities(F, h):` (bis Zeile 223).

Importe (deklarierte, Verwendung nicht garantiert):

- [hydrosim/printmodel.py:11](../../hydrosim/printmodel.py#L11) `from __future__ import annotations`
- [hydrosim/printmodel.py:13](../../hydrosim/printmodel.py#L13) `import numpy as np`
- [hydrosim/printmodel.py:14](../../hydrosim/printmodel.py#L14) `from scipy import ndimage as ndi`
- [hydrosim/printmodel.py:15](../../hydrosim/printmodel.py#L15) `from scipy.spatial import cKDTree`
- [hydrosim/printmodel.py:126](../../hydrosim/printmodel.py#L126) `from scipy.sparse import coo_matrix`
- [hydrosim/printmodel.py:127](../../hydrosim/printmodel.py#L127) `from scipy.sparse.csgraph import connected_components`
- [hydrosim/printmodel.py:149](../../hydrosim/printmodel.py#L149) `from skimage.measure import marching_cubes`
- [hydrosim/printmodel.py:216](../../hydrosim/printmodel.py#L216) `import cc3d`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`image`, `up`, `grid`, `closed`, `resample_polyline`, `polyline`, `np.asarray`, `np.linalg.norm`, `np.diff`, `np.concatenate`, `np.cumsum`, `np.linspace`, `max`, `int`, `np.ceil`, `np.column_stack`, `np.interp`, `range`, `h`, `__init__`, `float`, `tuple`, `zip`, `np.arange`, `enumerate`, `full`, `np.full`, `tubes_sdf`, `polylines`, `F`, `grid.full`, `np.vstack`, `cKDTree`, `np.meshgrid`, `X.ravel`, `Y.ravel`, `min`, `np.abs`, `sel.any`, `m.sum`, `tree.query`, `np.where`, `np.isfinite`, `astype`, `reshape`, `np.minimum`, `sl.reshape`, `interval_sdf`, `np.maximum`, `box_sdf`, `box`, `np.sqrt`, `out.astype`, `mask_sdf_2d`, `distance`, `pixel`, `at`, `y`, `returns`, `ndi.distance_transform_edt`, `ndi.map_coordinates`, `extrude`, `shape`, `cylinder_sdf`, `fibre_groups`, `Returns`, `point`, `len`, `tree.query_pairs`, `coo_matrix`, `np.ones`, `keep.sum`, `connected_components`, `np.zeros`, `np.argmin`, `surface`, `in`, `eps`, `np.pad`, `marching_cubes`, `write_stl`, `np.cross`, `open`, `fh.write`, `title.encode`, `ljust`, `np.uint32`, `tobytes`, `rec.tobytes`, `stamp_cylinder`, `window`, `np.searchsorted`, `weld`, `tol`, `degenerate`, `int64`, `np.round`, `v0.min`, `k.max`, `np.unique`, `inv.ravel`, `sink_for_groups`, `shift`, `overlap`, `np.sort`, `fill_cavities`, `solid`, `cc3d.connected_components`, `ravel`, `np.setdiff1d`, `np.isin`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [hydrosim/printmodel.py:78](../../hydrosim/printmodel.py#L78) `"""Exact signed distance to an axis-aligned box (float32, broadcast over the axes to save memory)."""`
- [hydrosim/printmodel.py:165](../../hydrosim/printmodel.py#L165) `with open(path, "wb") as fh:`

## hydrosim/recon/backend_full.py

- Modul: `hydrosim.recon.backend_full`; 15 Textzeilen.
- Ziel: `src/hydrosim/recon/backend_full.py`.
- Einstieg: Kein __main__-Guard erkannt; Bibliothek/Test/Hilfsmodul.
- Testbezüge (lexikalische Kandidaten): tests/test_architecture.py:74, tests/test_validation.py:20
- Migration: Mittel; primär physischer src-Umzug, relative Importe und Serialisierung prüfen. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Shared whole-image tensor state and tensor construction. Tile workers update DEVICE here.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [hydrosim/recon/backend_full.py:13](../../hydrosim/recon/backend_full.py#L13) — `def _t(a, dtype=DT):` (bis Zeile 15).

Importe (deklarierte, Verwendung nicht garantiert):

- [hydrosim/recon/backend_full.py:2](../../hydrosim/recon/backend_full.py#L2) `from __future__ import annotations`
- [hydrosim/recon/backend_full.py:3](../../hydrosim/recon/backend_full.py#L3) `import numpy as np`
- [hydrosim/recon/backend_full.py:4](../../hydrosim/recon/backend_full.py#L4) `import torch`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`torch.cuda.is_available`, `_t`, `torch.as_tensor`, `np.asarray`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

Kein Ausdruck durch Suchmuster erkannt; kein Nachweis von Nebenwirkungsfreiheit.

## hydrosim/recon/centerlines.py

- Modul: `hydrosim.recon.centerlines`; 445 Textzeilen.
- Ziel: `src/hydrosim/recon/centerlines.py`.
- Einstieg: Kein __main__-Guard erkannt; Bibliothek/Test/Hilfsmodul.
- Testbezüge (lexikalische Kandidaten): tests/test_validation.py:416
- Migration: Mittel; primär physischer src-Umzug, relative Importe und Serialisierung prüfen. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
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
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [hydrosim/recon/centerlines.py:39](../../hydrosim/recon/centerlines.py#L39) — `def ridge_strength(image, scale=None, normals=False):` (bis Zeile 56).
- [hydrosim/recon/centerlines.py:57](../../hydrosim/recon/centerlines.py#L57) — `def ridge_core(R, v):` (bis Zeile 68).
- [hydrosim/recon/centerlines.py:69](../../hydrosim/recon/centerlines.py#L69) — `def noise_ridge_level(noise, level, scale=None, shape=(512, 512), seed=0):` (bis Zeile 78).
- [hydrosim/recon/centerlines.py:79](../../hydrosim/recon/centerlines.py#L79) — `def _neighbours(sk, y, x):` (bis Zeile 86).
- [hydrosim/recon/centerlines.py:87](../../hydrosim/recon/centerlines.py#L87) — `def _order_chain(pixels):` (bis Zeile 103).
- [hydrosim/recon/centerlines.py:105](../../hydrosim/recon/centerlines.py#L105) — `def skeleton_branches(mask):` (bis Zeile 127).
- [hydrosim/recon/centerlines.py:128](../../hydrosim/recon/centerlines.py#L128) — `def _direction(chain, at_start, n=10):` (bis Zeile 136).
- [hydrosim/recon/centerlines.py:138](../../hydrosim/recon/centerlines.py#L138) — `def prune_spurs(branches, min_len):` (bis Zeile 148).
- [hydrosim/recon/centerlines.py:149](../../hydrosim/recon/centerlines.py#L149) — `def merge_close_junctions(branches, junctions, max_len):` (bis Zeile 183).
- [hydrosim/recon/centerlines.py:157](../../hydrosim/recon/centerlines.py#L157) — `def find(j):` (bis Zeile 161).
- [hydrosim/recon/centerlines.py:184](../../hydrosim/recon/centerlines.py#L184) — `def link_through_junctions(branches, junctions, cos_min):` (bis Zeile 250).
- [hydrosim/recon/centerlines.py:251](../../hydrosim/recon/centerlines.py#L251) — `def split_at_kinks(chains, half_window_px, max_angle_deg):` (bis Zeile 284).
- [hydrosim/recon/centerlines.py:285](../../hydrosim/recon/centerlines.py#L285) — `def bridge_gaps(chains, max_gap, cos_min, lateral_px=None):` (bis Zeile 364).
- [hydrosim/recon/centerlines.py:366](../../hydrosim/recon/centerlines.py#L366) — `def refine(chain_rc, image, step_px=None, smooth_px=None, max_shift=None):` (bis Zeile 399).
- [hydrosim/recon/centerlines.py:401](../../hydrosim/recon/centerlines.py#L401) — `def extract(image, noise, log=print):` (bis Zeile 429).
- [hydrosim/recon/centerlines.py:430](../../hydrosim/recon/centerlines.py#L430) — `def compare_to_manual(rods, manual, tol_px=3.0):` (bis Zeile 445).

Importe (deklarierte, Verwendung nicht garantiert):

- [hydrosim/recon/centerlines.py:24](../../hydrosim/recon/centerlines.py#L24) `from __future__ import annotations`
- [hydrosim/recon/centerlines.py:26](../../hydrosim/recon/centerlines.py#L26) `import numpy as np`
- [hydrosim/recon/centerlines.py:27](../../hydrosim/recon/centerlines.py#L27) `from scipy import ndimage as ndi`
- [hydrosim/recon/centerlines.py:28](../../hydrosim/recon/centerlines.py#L28) `from scipy.signal import savgol_filter`
- [hydrosim/recon/centerlines.py:29](../../hydrosim/recon/centerlines.py#L29) `from skimage.feature import hessian_matrix, hessian_matrix_eigvals`
- [hydrosim/recon/centerlines.py:30](../../hydrosim/recon/centerlines.py#L30) `from skimage.filters import apply_hysteresis_threshold`
- [hydrosim/recon/centerlines.py:31](../../hydrosim/recon/centerlines.py#L31) `from skimage.morphology import skeletonize`
- [hydrosim/recon/centerlines.py:33](../../hydrosim/recon/centerlines.py#L33) `from .. import config as C`
- [hydrosim/recon/centerlines.py:302](../../hydrosim/recon/centerlines.py#L302) `from scipy.spatial import cKDTree`
- [hydrosim/recon/centerlines.py:433](../../hydrosim/recon/centerlines.py#L433) `from scipy.spatial import cKDTree`
- [hydrosim/recon/centerlines.py:434](../../hydrosim/recon/centerlines.py#L434) `from .data import resample`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`image`, `fibril`, `noise`, `core`, `pixels`, `spurs`, `merged`, `line`, `well`, `kinks`, `profile`, `ridge_strength`, `max`, `ridge`, `as`, `hessian_matrix`, `image.astype`, `hessian_matrix_eigvals`, `np.maximum`, `or`, `np.stack`, `np.where`, `np.linalg.norm`, `ridge_core`, `astype`, `np.ones_like`, `in`, `ndi.map_coordinates`, `noise_ridge_level`, `the`, `np.random.default_rng`, `rng.normal`, `np.sqrt`, `noise.var`, `np.full`, `int`, `float`, `np.std`, `_neighbours`, `_order_chain`, `branch`, `set`, `sum`, `next`, `if`, `and`, `nxt.sort`, `abs`, `chain.append`, `seen.add`, `skeleton_branches`, `Branches`, `skeletonize`, `ndi.convolve`, `sk.astype`, `np.ones`, `ndi.label`, `ndi.binary_dilation`, `ndi.find_objects`, `enumerate`, `np.nonzero`, `list`, `zip`, `tolist`, `ends.append`, `min`, `branches.append`, `np.asarray`, `ndi.center_of_mass`, `range`, `_direction`, `len`, `prune_spurs`, `end`, `out.append`, `merge_close_junctions`, `junctions`, `one`, `find`, `np.vstack`, `np.ptp`, `members.pop`, `keep.append`, `groups.setdefault`, `append`, `np.mean`, `groups.items`, `link_through_junctions`, `junction`, `inc.setdefault`, `inc.items`, `cand.append`, `sorted`, `while`, `visited.add`, `from`, `pts.append`, `seq.append`, `break`, `rods.append`, `split_at_kinks`, `np.cos`, `np.deg2rad`, `np.sum`, `cuts.append`, `np.argmin`, `bridge_gaps`, `cKDTree`, `np.array`, `query_pairs`, `visit.add`, `np.ceil`, `np.outer`, `np.arange`, `refine`, `chain`, `Returns`, `np.hypot`, `np.diff`, `np.concatenate`, `np.cumsum`, `np.linspace`, `np.column_stack`, `np.interp`, `savgol_filter`, `np.gradient`, `ndi.gaussian_filter`, `ravel`, `reshape`, `np.clip`, `np.argmax`, `np.abs`, `extract`, `of`, `arrays`, `np.median`, `apply_hysteresis_threshold`, `log`, `compare_to_manual`, `part`, `resample`, `np.zeros`, `tree.query`, `cov.mean`, `mean`, `cov.any`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

Kein Ausdruck durch Suchmuster erkannt; kein Nachweis von Nebenwirkungsfreiheit.

## hydrosim/recon/data.py

- Modul: `hydrosim.recon.data`; 252 Textzeilen.
- Ziel: `src/hydrosim/recon/data.py`.
- Einstieg: Kein __main__-Guard erkannt; Bibliothek/Test/Hilfsmodul.
- Testbezüge (lexikalische Kandidaten): tests/test_architecture.py:74, tests/test_validation.py:177, tests/test_validation.py:372, tests/test_validation.py:433, tests/test_validation.py:528, tests/test_validation.py:829, tests/test_validation.py:1215
- Migration: Mittel; primär physischer src-Umzug, relative Importe und Serialisierung prüfen. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Segmented SEM crops: pixels, centre lines and the fixed pixel geometry of every rod.

Input (read-only): the four crops in RECON_CROP_DIR carry the segmentation as ImageJ overlay
polylines; the pixel values are read from the original RECON_ORIGINAL at the crop position,
because the crops are exact copies of it except for 189 pixels of a burned-in ROI line in
crop 1 (value 63406), which the original does not have.

Coordinates. ImageJ polylines use pixel-corner coordinates, the centre of pixel i lies at
i + 0.5, so array coordinate = ROI coordinate - 0.5. Lengths of the model are in nm.

Geometry per rod and pixel (fixed in iteration 1, the XY centre line is not fitted):
  s   arc length of the closest centre-line point (nm), clamped to the rod
  d   signed perpendicular distance to the centre line (nm)
  u0, u1  axial distance to the start / end of the rod (nm, negative beyond the end)
An end closer than RECON_BORDER_PX to the crop border leaves the crop; the polyline is
extended outwards there by RECON_EXTEND_PX so that no end taper appears inside the crop.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [hydrosim/recon/data.py:33](../../hydrosim/recon/data.py#L33) — `class Rod:` (bis Zeile 54).
- [hydrosim/recon/data.py:56](../../hydrosim/recon/data.py#L56) — `class Crop:` (bis Zeile 69).
- [hydrosim/recon/data.py:66](../../hydrosim/recon/data.py#L66) — `def shape(self):` (bis Zeile 69).
- [hydrosim/recon/data.py:70](../../hydrosim/recon/data.py#L70) — `def crop_files():` (bis Zeile 73).
- [hydrosim/recon/data.py:74](../../hydrosim/recon/data.py#L74) — `def read_polylines(path):` (bis Zeile 86).
- [hydrosim/recon/data.py:87](../../hydrosim/recon/data.py#L87) — `def resample(xy, step):` (bis Zeile 96).
- [hydrosim/recon/data.py:97](../../hydrosim/recon/data.py#L97) — `def _leaves(p, shape, tol):` (bis Zeile 101).
- [hydrosim/recon/data.py:102](../../hydrosim/recon/data.py#L102) — `def knot_count(length_nm):` (bis Zeile 108).
- [hydrosim/recon/data.py:109](../../hydrosim/recon/data.py#L109) — `def spline_basis(knots, s, deriv=0):` (bis Zeile 121).
- [hydrosim/recon/data.py:122](../../hydrosim/recon/data.py#L122) — `def pixel_geometry(line_nm, s_line, shape, pixel_nm):` (bis Zeile 137).
- [hydrosim/recon/data.py:138](../../hydrosim/recon/data.py#L138) — `def pixel_geometry_window(line_nm, s_line, shape, pixel_nm, window_nm):` (bis Zeile 161).
- [hydrosim/recon/data.py:162](../../hydrosim/recon/data.py#L162) — `def build_rod(crop_index, roi_index, xy, shape, pixel_nm, window_nm=None, n_knots=None):` (bis Zeile 196).
- [hydrosim/recon/data.py:197](../../hydrosim/recon/data.py#L197) — `def original_image():` (bis Zeile 205).
- [hydrosim/recon/data.py:206](../../hydrosim/recon/data.py#L206) — `def load_crop(index, original=None, rois=None):` (bis Zeile 231).
- [hydrosim/recon/data.py:232](../../hydrosim/recon/data.py#L232) — `def select_isolated_rods(crop, n=2):` (bis Zeile 252).

Importe (deklarierte, Verwendung nicht garantiert):

- [hydrosim/recon/data.py:19](../../hydrosim/recon/data.py#L19) `from __future__ import annotations`
- [hydrosim/recon/data.py:21](../../hydrosim/recon/data.py#L21) `from dataclasses import dataclass, field`
- [hydrosim/recon/data.py:23](../../hydrosim/recon/data.py#L23) `import numpy as np`
- [hydrosim/recon/data.py:24](../../hydrosim/recon/data.py#L24) `import roifile`
- [hydrosim/recon/data.py:25](../../hydrosim/recon/data.py#L25) `import tifffile`
- [hydrosim/recon/data.py:26](../../hydrosim/recon/data.py#L26) `from scipy.interpolate import CubicSpline`
- [hydrosim/recon/data.py:27](../../hydrosim/recon/data.py#L27) `from scipy.spatial import cKDTree`
- [hydrosim/recon/data.py:29](../../hydrosim/recon/data.py#L29) `from .. import config as C`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`Input`, `pixel`, `point`, `line`, `rod`, `vertices`, `crop`, `flattened`, `field`, `z`, `entries`, `score`, `file`, `shape`, `crop_files`, `int`, `p.stem.split`, `sorted`, `C.RECON_CROP_DIR.glob`, `read_polylines`, `polylines`, `set`, `enumerate`, `roifile.roiread`, `np.asarray`, `r.coordinates`, `tuple`, `np.round`, `ravel`, `seen.add`, `out.append`, `resample`, `np.hypot`, `np.diff`, `np.concatenate`, `np.cumsum`, `max`, `np.ceil`, `np.linspace`, `np.column_stack`, `np.interp`, `_leaves`, `knot_count`, `ValueError`, `spline_basis`, `values`, `clamped`, `np.clip`, `len`, `np.zeros`, `np.eye`, `CubicSpline`, `cs`, `pixel_geometry`, `u1`, `ii.ravel`, `jj.ravel`, `astype`, `np.gradient`, `np.linalg.norm`, `cKDTree`, `query`, `pixel_geometry_window`, `np.floor`, `line_nm.min`, `line_nm.max`, `min`, `build_rod`, `float`, `np.sum`, `np.vstack`, `np.outer`, `Rod`, `original_image`, `tifffile.TiffFile`, `t.asarray`, `np.isclose`, `load_crop`, `tifffile.imread`, `np.any`, `original.max`, `append`, `np.ones`, `np.abs`, `near.reshape`, `Crop`, `image.astype`, `differ.sum`, `select_isolated_rods`, `rods`, `score.append`, `np.zeros_like`, `range`, `sum`, `np.argsort`, `dict`, `zip`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [hydrosim/recon/data.py:210](../../hydrosim/recon/data.py#L210) `raw = tifffile.imread(path)`

## hydrosim/recon/fibres_iter.py

- Modul: `hydrosim.recon.fibres_iter`; 236 Textzeilen.
- Ziel: `src/hydrosim/recon/fibres_iter.py`.
- Einstieg: Kein __main__-Guard erkannt; Bibliothek/Test/Hilfsmodul.
- Testbezüge (lexikalische Kandidaten): tests/test_validation.py:780, tests/test_validation.py:829, tests/test_validation.py:1243
- Migration: Mittel; primär physischer src-Umzug, relative Importe und Serialisierung prüfen. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Iterative fibre reconstruction from the joint BSE + SE depth fit (user, 2026-10-15): as few fibres as possible, every
fibre between FIBRE_MIN_NM and FIBRE_MAX_NM long, FIBRE_ITERATIONS iterations, residuals recorded per iteration.

One iteration:
 1. link   the current units (fibres of the last iteration + the reservoir of short pieces) into chains with
           fibrils.link (direction, lateral offset, depth step, distance), thresholds relaxed per iteration
           (FIBRE_LINK_SCHEDULE: link distance factor, minimum cos, depth step);
 2. length chains shorter than FIBRE_MIN_NM are not drawn but kept in the reservoir (they come back when a later
           link makes them part of a long enough fibre); chains longer than FIBRE_MAX_NM are split into equal parts;
 3. fit    every fibre is one rod with one depth knot per FIBRE_KNOT_NM (natural cubic spline), start values from
           the depth along the chain; joint BSE + SE fit (recon/joint.py) of depths, widths, renderers, q, backgrounds;
 4. prune  a fibre is removed (to the reservoir) when hiding it raises F by less than the BIC penalty
           0.5 (n_knots + 1) ln(n_bins_BSE + n_bins_SE); refit;
 5. record F, chi2 per profile bin and NCC of both images, number and lengths of the fibres.
Hiding a fibre = pushing its depth below the visible limit (it neither shines nor covers anything).
The profile bins of the objective exist only around the fibres that are modelled, so chi2 per bin is measured on
different pixels in every iteration; residual_stats on fixed_mask (all segments of iteration 0) and on the whole image
is the comparable measure. Variant 'tails' (extend_to_min): pieces < FIBRE_MIN_NM are kept as fibres of the minimum
length whose prolongation the fit may put below the visible limit or that continue outside the image.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [hydrosim/recon/fibres_iter.py:34](../../hydrosim/recon/fibres_iter.py#L34) — `def chain_units(units, link, accept=None):` (bis Zeile 62).
- [hydrosim/recon/fibres_iter.py:36](../../hydrosim/recon/fibres_iter.py#L36) — `class U:                                                     # duck type of data.Rod for fibrils.link` (bis Zeile 38).
- [hydrosim/recon/fibres_iter.py:37](../../hydrosim/recon/fibres_iter.py#L37) — `def __init__(self, xy):` (bis Zeile 38).
- [hydrosim/recon/fibres_iter.py:63](../../hydrosim/recon/fibres_iter.py#L63) — `def bright_bridge(image, rel, smooth_px=2.0, end_px=6.0, quantile=0.1):` (bis Zeile 87).
- [hydrosim/recon/fibres_iter.py:72](../../hydrosim/recon/fibres_iter.py#L72) — `def at(p):` (bis Zeile 74).
- [hydrosim/recon/fibres_iter.py:75](../../hydrosim/recon/fibres_iter.py#L75) — `def disc(p):` (bis Zeile 79).
- [hydrosim/recon/fibres_iter.py:80](../../hydrosim/recon/fibres_iter.py#L80) — `def accept(a, b):` (bis Zeile 84).
- [hydrosim/recon/fibres_iter.py:88](../../hydrosim/recon/fibres_iter.py#L88) — `def length_nm(xy_px, px_nm):` (bis Zeile 91).
- [hydrosim/recon/fibres_iter.py:92](../../hydrosim/recon/fibres_iter.py#L92) — `def split_long(chain, px_nm, max_nm):` (bis Zeile 102).
- [hydrosim/recon/fibres_iter.py:103](../../hydrosim/recon/fibres_iter.py#L103) — `def extend_to_min(chain, px_nm, min_nm, shape, z_deep):` (bis Zeile 143).
- [hydrosim/recon/fibres_iter.py:144](../../hydrosim/recon/fibres_iter.py#L144) — `def fixed_mask(rods, shape):` (bis Zeile 157).
- [hydrosim/recon/fibres_iter.py:158](../../hydrosim/recon/fibres_iter.py#L158) — `def residual_stats(img, sim, noise, masks):` (bis Zeile 173).
- [hydrosim/recon/fibres_iter.py:174](../../hydrosim/recon/fibres_iter.py#L174) — `def build_fibre_rods(chains, shape, px_nm):` (bis Zeile 188).
- [hydrosim/recon/fibres_iter.py:189](../../hydrosim/recon/fibres_iter.py#L189) — `def fibre_units(rods, knots):` (bis Zeile 198).
- [hydrosim/recon/fibres_iter.py:199](../../hydrosim/recon/fibres_iter.py#L199) — `def metrics(fit: JT.JointFit, rods, px_nm):` (bis Zeile 207).
- [hydrosim/recon/fibres_iter.py:208](../../hydrosim/recon/fibres_iter.py#L208) — `def make_fit(img_b, img_s, noise_b, noise_s, rods, knots0, state, eta0=None):` (bis Zeile 217).
- [hydrosim/recon/fibres_iter.py:218](../../hydrosim/recon/fibres_iter.py#L218) — `def prune(fit: JT.JointFit, rods, n_bins, log=print):` (bis Zeile 236).

Importe (deklarierte, Verwendung nicht garantiert):

- [hydrosim/recon/fibres_iter.py:22](../../hydrosim/recon/fibres_iter.py#L22) `from __future__ import annotations`
- [hydrosim/recon/fibres_iter.py:24](../../hydrosim/recon/fibres_iter.py#L24) `import math`
- [hydrosim/recon/fibres_iter.py:26](../../hydrosim/recon/fibres_iter.py#L26) `import numpy as np`
- [hydrosim/recon/fibres_iter.py:27](../../hydrosim/recon/fibres_iter.py#L27) `import torch`
- [hydrosim/recon/fibres_iter.py:29](../../hydrosim/recon/fibres_iter.py#L29) `from .. import config as C`
- [hydrosim/recon/fibres_iter.py:30](../../hydrosim/recon/fibres_iter.py#L30) `from hydrosim.recon import data, fibrils as FB, joint as JT, renderer_sparse as SP`
- [hydrosim/recon/fibres_iter.py:31](../../hydrosim/recon/fibres_iter.py#L31) `import hydrosim.recon.backend_full as B`
- [hydrosim/recon/fibres_iter.py:68](../../hydrosim/recon/fibres_iter.py#L68) `from scipy import ndimage as ndi`
- [hydrosim/recon/fibres_iter.py:162](../../hydrosim/recon/fibres_iter.py#L162) `from scipy import ndimage as ndi`
- [hydrosim/recon/fibres_iter.py:220](../../hydrosim/recon/fibres_iter.py#L220) `from . import model as M`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`fit`, `units`, `fibrils.link`, `iteration`, `reservoir`, `FIBRE_KNOT_NM`, `removed`, `ln`, `limit`, `fixed_mask`, `chain_units`, `xy_px`, `z`, `of`, `__init__`, `U`, `np.full`, `len`, `FB.link`, `int`, `np.ceil`, `np.linalg.norm`, `np.arange`, `xs.append`, `np.outer`, `zs.append`, `out.append`, `np.vstack`, `np.concatenate`, `bright_bridge`, `link`, `accept`, `image`, `brightnesses`, `ndi.gaussian_filter`, `np.asarray`, `at`, `ndi.map_coordinates`, `np.clip`, `disc`, `float`, `np.column_stack`, `mean`, `max`, `np.linspace`, `np.quantile`, `min`, `length_nm`, `np.sum`, `np.hypot`, `np.diff`, `split_long`, `math.ceil`, `np.cumsum`, `np.searchsorted`, `zip`, `np.split`, `extend_to_min`, `border`, `z_deep`, `dict`, `round`, `in`, `lim.append`, `np.zeros`, `parts.append`, `rods`, `np.abs`, `m.reshape`, `residual_stats`, `pixel`, `noise.var`, `gaussian_filter`, `Returns`, `np.sqrt`, `masks.items`, `np.mean`, `sum`, `m.sum`, `build_fibre_rods`, `enumerate`, `data.build_rod`, `data.spline_basis`, `np.linalg.lstsq`, `rods.append`, `knots0.append`, `fibre_units`, `line`, `it`, `astype`, `units.append`, `metrics`, `fit.evaluate`, `np.array`, `L.sum`, `np.median`, `L.min`, `L.max`, `make_fit`, `SP.SparseImage`, `torch.zeros`, `torch.as_tensor`, `JT.JointFit`, `clone`, `prune`, `M.scale`, `fit.pack`, `fit.objective`, `detach`, `fit.knots.clone`, `torch.no_grad`, `range`, `kn.clone`, `math.log`, `log`, `penalty`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

Kein Ausdruck durch Suchmuster erkannt; kein Nachweis von Nebenwirkungsfreiheit.

## hydrosim/recon/fibrils.py

- Modul: `hydrosim.recon.fibrils`; 196 Textzeilen.
- Ziel: `src/hydrosim/recon/fibrils.py`.
- Einstieg: Kein __main__-Guard erkannt; Bibliothek/Test/Hilfsmodul.
- Testbezüge (lexikalische Kandidaten): tests/test_validation.py:515, tests/test_validation.py:527, tests/test_validation.py:544
- Migration: Mittel; primär physischer src-Umzug, relative Importe und Serialisierung prüfen. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Fibrils from rod segments: segments end at junctions and gaps (centerlines.py); here segments whose
ends face each other are joined when direction AND depth continue, which the 2D linking could not
use. A fibril passing over a crossing keeps its depth, the fibril passing under it keeps its own.

Link criteria for two segment ends a, b (all RECON_FIB_*):
  distance <= LINK_PX, ends anti-parallel within acos(COS), each end in front of the other,
  lateral offset <= 4 px + 0.2 distance, depth step |z_a - z_b| <= max(DZ_NM, 2 sqrt(sd_a^2 + sd_b^2)).
Cost = (1 - cos) / (1 - COS) + (dz / dz_max)^2 + distance / LINK_PX; greedy, lowest cost first, every
end used once.

Persistence length from the tangent correlation along the fibrils (contour step 1 nm, tangents over
2 nm): 3D (x, y and z in the estimated depth scale) <t(s) . t(s + ds)> = A exp(-ds / Lp), and the 2D
projection, which for a chain lying flat (CPT-collapsed) follows A exp(-ds / (2 Lp)). Fit of ln <cos>
with intercept (A absorbs centre-line noise) on 2 nm < ds <= FIT_NM, bootstrap over fibrils.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [hydrosim/recon/fibrils.py:24](../../hydrosim/recon/fibrils.py#L24) — `def rod_ends(rods, z_lines, sd, n_dir=None):` (bis Zeile 40).
- [hydrosim/recon/fibrils.py:41](../../hydrosim/recon/fibrils.py#L41) — `def link(rods, z_lines, sd, link_px=None, cos_min=None, dz_nm=None, accept=None):` (bis Zeile 108).
- [hydrosim/recon/fibrils.py:109](../../hydrosim/recon/fibrils.py#L109) — `def fibril_geometry(fib, rods, z_lines, px_nm):` (bis Zeile 131).
- [hydrosim/recon/fibrils.py:132](../../hydrosim/recon/fibrils.py#L132) — `def resample_3d(xy, z, step):` (bis Zeile 141).
- [hydrosim/recon/fibrils.py:142](../../hydrosim/recon/fibrils.py#L142) — `def tangent_correlation(curves, step=1.0, tan_nm=2.0, max_ds=60.0, dims=3):` (bis Zeile 167).
- [hydrosim/recon/fibrils.py:168](../../hydrosim/recon/fibrils.py#L168) — `def persistence(curves, dims, fit_nm=None, n_boot=200, seed=0, tan_nm=2.0):` (bis Zeile 196).
- [hydrosim/recon/fibrils.py:177](../../hydrosim/recon/fibrils.py#L177) — `def lp_of(num, cnt):` (bis Zeile 183).

Importe (deklarierte, Verwendung nicht garantiert):

- [hydrosim/recon/fibrils.py:17](../../hydrosim/recon/fibrils.py#L17) `from __future__ import annotations`
- [hydrosim/recon/fibrils.py:19](../../hydrosim/recon/fibrils.py#L19) `import numpy as np`
- [hydrosim/recon/fibrils.py:21](../../hydrosim/recon/fibrils.py#L21) `from .. import config as C`
- [hydrosim/recon/fibrils.py:49](../../hydrosim/recon/fibrils.py#L49) `from scipy.spatial import cKDTree`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`gaps`, `b`, `acos`, `max`, `sqrt`, `fibrils`, `t`, `exp`, `flat`, `intercept`, `rod_ends`, `points`, `directions`, `depths`, `int`, `round`, `enumerate`, `zip`, `min`, `len`, `in`, `np.linalg.norm`, `ends.append`, `float`, `link`, `function`, `bool`, `False`, `np.array`, `cKDTree`, `tree.query_pairs`, `abs`, `accept`, `np.hypot`, `cand.append`, `set`, `sorted`, `range`, `while`, `seen.add`, `visit.add`, `seq.append`, `if`, `fibrils.append`, `fibril_geometry`, `Polyline`, `np.linspace`, `astype`, `np.ceil`, `np.arange`, `xs.append`, `np.outer`, `zs.append`, `np.vstack`, `np.concatenate`, `resample_3d`, `np.column_stack`, `np.diff`, `np.cumsum`, `np.interp`, `tangent_correlation`, `curves`, `np.zeros`, `per_curve.append`, `np.maximum`, `np.sum`, `v.sum`, `persistence`, `lp_of`, `ok.sum`, `np.polyfit`, `np.log`, `np.sqrt`, `nums.sum`, `cnts.sum`, `np.random.default_rng`, `rng.integers`, `boot.append`, `sum`, `np.asarray`, `np.isfinite`, `np.percentile`, `else`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

Kein Ausdruck durch Suchmuster erkannt; kein Nachweis von Nebenwirkungsfreiheit.

## hydrosim/recon/initial_guess.py

- Modul: `hydrosim.recon.initial_guess`; 32 Textzeilen.
- Ziel: `src/hydrosim/recon/initial_guess.py`.
- Einstieg: Kein __main__-Guard erkannt; Bibliothek/Test/Hilfsmodul.
- Testbezüge (lexikalische Kandidaten): tests/test_architecture.py:35, tests/test_architecture.py:74, tests/test_validation.py:21, tests/test_validation.py:22
- Migration: Mittel; primär physischer src-Umzug, relative Importe und Serialisierung prüfen. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Crop initial estimates: measured brightness, background and depth scene (original CPU convention).
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [hydrosim/recon/initial_guess.py:9](../../hydrosim/recon/initial_guess.py#L9) — `def rod_brightness(ct: CropTensors):` (bis Zeile 18).
- [hydrosim/recon/initial_guess.py:19](../../hydrosim/recon/initial_guess.py#L19) — `def background_start(ct: CropTensors):` (bis Zeile 22).
- [hydrosim/recon/initial_guess.py:23](../../hydrosim/recon/initial_guess.py#L23) — `def start_scene(ct, spec, g_nat, b0=None):` (bis Zeile 32).

Importe (deklarierte, Verwendung nicht garantiert):

- [hydrosim/recon/initial_guess.py:2](../../hydrosim/recon/initial_guess.py#L2) `from __future__ import annotations`
- [hydrosim/recon/initial_guess.py:3](../../hydrosim/recon/initial_guess.py#L3) `import numpy as np`
- [hydrosim/recon/initial_guess.py:4](../../hydrosim/recon/initial_guess.py#L4) `import torch`
- [hydrosim/recon/initial_guess.py:5](../../hydrosim/recon/initial_guess.py#L5) `from . import model as M`
- [hydrosim/recon/initial_guess.py:6](../../hydrosim/recon/initial_guess.py#L6) `from .renderer import DEVICE, DT, CropTensors`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`scene`, `rod_brightness`, `rod`, `ct.crop.image.ravel`, `np.abs`, `ct.crop.valid.ravel`, `out.append`, `float`, `np.median`, `sel.any`, `np.asarray`, `background_start`, `np.percentile`, `start_scene`, `np.where`, `np.isfinite`, `M.depth_from_brightness`, `torch.zeros`, `enumerate`, `M.Scene`, `torch.tensor`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

Kein Ausdruck durch Suchmuster erkannt; kein Nachweis von Nebenwirkungsfreiheit.

## hydrosim/recon/initial_guess_full.py

- Modul: `hydrosim.recon.initial_guess_full`; 38 Textzeilen.
- Ziel: `src/hydrosim/recon/initial_guess_full.py`.
- Einstieg: Kein __main__-Guard erkannt; Bibliothek/Test/Hilfsmodul.
- Testbezüge (lexikalische Kandidaten): tests/test_architecture.py:35, tests/test_architecture.py:74, tests/test_validation.py:22
- Migration: Mittel; primär physischer src-Umzug, relative Importe und Serialisierung prüfen. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Whole-image initial depth/background estimates; actual implementation, no optimization.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [hydrosim/recon/initial_guess_full.py:12](../../hydrosim/recon/initial_guess_full.py#L12) — `def start_values(si: SparseImage, spec, g_nat):` (bis Zeile 38).

Importe (deklarierte, Verwendung nicht garantiert):

- [hydrosim/recon/initial_guess_full.py:2](../../hydrosim/recon/initial_guess_full.py#L2) `from __future__ import annotations`
- [hydrosim/recon/initial_guess_full.py:3](../../hydrosim/recon/initial_guess_full.py#L3) `import numpy as np`
- [hydrosim/recon/initial_guess_full.py:4](../../hydrosim/recon/initial_guess_full.py#L4) `import torch`
- [hydrosim/recon/initial_guess_full.py:5](../../hydrosim/recon/initial_guess_full.py#L5) `from .. import config as C`
- [hydrosim/recon/initial_guess_full.py:6](../../hydrosim/recon/initial_guess_full.py#L6) `from . import model as M`
- [hydrosim/recon/initial_guess_full.py:7](../../hydrosim/recon/initial_guess_full.py#L7) `from hydrosim.recon.backend_full import _t`
- [hydrosim/recon/initial_guess_full.py:8](../../hydrosim/recon/initial_guess_full.py#L8) `import hydrosim.recon.backend_full as B`
- [hydrosim/recon/initial_guess_full.py:9](../../hydrosim/recon/initial_guess_full.py#L9) `from .renderer_sparse import SparseImage`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`start_values`, `background`, `np.linspace`, `np.zeros`, `enumerate`, `max`, `int`, `np.percentile`, `_t`, `si.bg_field`, `cpu`, `numpy`, `ravel`, `torch.zeros`, `np.abs`, `sel.any`, `np.partition`, `min`, `len`, `np.median`, `img.ravel`, `M.depth_from_brightness`, `np.array`, `float`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

Kein Ausdruck durch Suchmuster erkannt; kein Nachweis von Nebenwirkungsfreiheit.

## hydrosim/recon/interactive.py

- Modul: `hydrosim.recon.interactive`; 151 Textzeilen.
- Ziel: `src/hydrosim/recon/interactive.py`.
- Einstieg: Kein __main__-Guard erkannt; Bibliothek/Test/Hilfsmodul.
- Testbezüge (lexikalische Kandidaten): tests/test_validation.py:972
- Migration: Mittel; primär physischer src-Umzug, relative Importe und Serialisierung prüfen. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Post-processing of one reconstructed SEM image (result folder of pipeline.run_image) for the interactive tool
scripts/reconstruction/sem_interactive.py: fibril thickness, fibril length, depth scale and the 3D pore size,
all without refitting the image.

Depth: the reconstruction gives depth = (z - z_top) c, c from the X crossings at the fibril thickness d_ref
(report_batch.rod_depth_lines). c, every depth and D_vis are proportional to the assumed thickness d; z_factor is a
free factor on top (user setting): depth(d, z_factor) = depth_ref d / d_ref z_factor.
Fibril length: rods are joined end to end with fibrils.link (the rule of the pipeline, link distance free, 0 = no
joining; the depth test runs in fit units as in the pipeline); a joined fibril is one polyline through its rods and
the gap between two rods is bridged by a straight piece, which counts as fibre in the 3D model and the pore
analysis. A chain longer than the maximum length is split between rods (a single rod is never cut); fibrils shorter
than the minimum length are left out.
Pores: pores3d.analyse on the central window (as pores3d.rods_3d), tube radius d / 2. With link 0, minimum
length 0, d = d_ref and z_factor 1 the result equals sem_rod_pores3d.py.

Resolution profiles: unit_scale k = 1 for CPT images. For lyophilised images (strands of LYO_STRAND_THICKNESS_NM) the
image is reconstructed in model units with pixel size / k, k = LYO_STRAND_THICKNESS_NM / RECON_FIBRIL_THICKNESS_NM, so
that a strand plays the role of the 9 nm fibril and every length parameter of the CPT method scales with it
(reconstruct(); k stored in profile.json of the result folder). Recon holds real units (pixel size, depths x k); the
pore analysis runs in model units and its lengths are scaled back by k.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [hydrosim/recon/interactive.py:38](../../hydrosim/recon/interactive.py#L38) — `class Recon:` (bis Zeile 68).
- [hydrosim/recon/interactive.py:49](../../hydrosim/recon/interactive.py#L49) — `def load(cls, img_dir):` (bis Zeile 59).
- [hydrosim/recon/interactive.py:61](../../hydrosim/recon/interactive.py#L61) — `def size_nm(self):` (bis Zeile 63).
- [hydrosim/recon/interactive.py:65](../../hydrosim/recon/interactive.py#L65) — `def d_ref_nm(self):` (bis Zeile 68).
- [hydrosim/recon/interactive.py:69](../../hydrosim/recon/interactive.py#L69) — `def reconstruct(path, out_dir, unit_scale=1.0, log=print, pixel_nm=None):` (bis Zeile 80).
- [hydrosim/recon/interactive.py:81](../../hydrosim/recon/interactive.py#L81) — `def depth_factor(d_nm, z_factor, d_ref_nm=None):` (bis Zeile 84).
- [hydrosim/recon/interactive.py:85](../../hydrosim/recon/interactive.py#L85) — `def fibrils(rec, link_nm):` (bis Zeile 98).
- [hydrosim/recon/interactive.py:99](../../hydrosim/recon/interactive.py#L99) — `def _length(p):` (bis Zeile 102).
- [hydrosim/recon/interactive.py:103](../../hydrosim/recon/interactive.py#L103) — `def polylines(rec, fibs, factor, max_len_nm=None):` (bis Zeile 127).
- [hydrosim/recon/interactive.py:108](../../hydrosim/recon/interactive.py#L108) — `def close(parts):` (bis Zeile 111).
- [hydrosim/recon/interactive.py:128](../../hydrosim/recon/interactive.py#L128) — `def pores(rec, lines, factor, d_nm, window_nm=None, h=None):` (bis Zeile 151).

Importe (deklarierte, Verwendung nicht garantiert):

- [hydrosim/recon/interactive.py:23](../../hydrosim/recon/interactive.py#L23) `from __future__ import annotations`
- [hydrosim/recon/interactive.py:25](../../hydrosim/recon/interactive.py#L25) `import json`
- [hydrosim/recon/interactive.py:26](../../hydrosim/recon/interactive.py#L26) `from dataclasses import dataclass, field`
- [hydrosim/recon/interactive.py:27](../../hydrosim/recon/interactive.py#L27) `from pathlib import Path`
- [hydrosim/recon/interactive.py:28](../../hydrosim/recon/interactive.py#L28) `from types import SimpleNamespace`
- [hydrosim/recon/interactive.py:30](../../hydrosim/recon/interactive.py#L30) `import numpy as np`
- [hydrosim/recon/interactive.py:32](../../hydrosim/recon/interactive.py#L32) `from .. import config as C`
- [hydrosim/recon/interactive.py:50](../../hydrosim/recon/interactive.py#L50) `from .report_batch import rod_depth_lines`
- [hydrosim/recon/interactive.py:72](../../hydrosim/recon/interactive.py#L72) `from . import pipeline`
- [hydrosim/recon/interactive.py:89](../../hydrosim/recon/interactive.py#L89) `from . import fibrils as FB, pipeline`
- [hydrosim/recon/interactive.py:90](../../hydrosim/recon/interactive.py#L90) `from .data import resample`
- [hydrosim/recon/interactive.py:131](../../hydrosim/recon/interactive.py#L131) `from . import pores3d as P3`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`image`, `d_ref`, `top`, `depth`, `fibrils.link`, `rods`, `window`, `images`, `it`, `reconstruct`, `units`, `vertices`, `field`, `length`, `load`, `Path`, `rod_depth_lines`, `float`, `json.loads`, `prof.read_text`, `prof.exists`, `s.get`, `cls`, `np.asarray`, `tuple`, `size_nm`, `d_ref_nm`, `calibration`, `pipeline.load_image`, `out_dir.mkdir`, `write_text`, `json.dumps`, `str`, `pipeline.run_array`, `depth_factor`, `fibrils`, `range`, `len`, `pipeline.set_pixel_size`, `SimpleNamespace`, `resample`, `np.full`, `FB.link`, `_length`, `np.sum`, `np.linalg.norm`, `np.diff`, `polylines`, `One`, `nm`, `close`, `np.vstack`, `out.append`, `lengths.append`, `np.column_stack`, `parts.append`, `np.array`, `pores`, `min`, `inside.sum`, `rods.append`, `P3.analyse`, `r.update`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [hydrosim/recon/interactive.py:49](../../hydrosim/recon/interactive.py#L49) `def load(cls, img_dir):`
- [hydrosim/recon/interactive.py:54](../../hydrosim/recon/interactive.py#L54) `k = float(json.loads(prof.read_text(encoding="utf-8"))["unit_scale"]) if prof.exists() else 1.0`
- [hydrosim/recon/interactive.py:75](../../hydrosim/recon/interactive.py#L75) `out_dir.mkdir(parents=True, exist_ok=True)`
- [hydrosim/recon/interactive.py:76](../../hydrosim/recon/interactive.py#L76) `(out_dir / "profile.json").write_text(json.dumps({"unit_scale": unit_scale, "pixel_nm_real": meta["pixel_nm"],`

## hydrosim/recon/joint.py

- Modul: `hydrosim.recon.joint`; 179 Textzeilen.
- Ziel: `src/hydrosim/recon/joint.py`.
- Einstieg: Kein __main__-Guard erkannt; Bibliothek/Test/Hilfsmodul.
- Testbezüge (lexikalische Kandidaten): tests/test_validation.py:742, tests/test_validation.py:867
- Migration: Mittel; primär physischer src-Umzug, relative Importe und Serialisierung prüfen. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Joint depth fit of two simultaneously acquired detector images of the same scan (T1 = BSE, T2 = SE; FEI dual
detector, pixel-registered). User, 2026-10-15: use the second signal to constrain the depth.

Shared by both images: centre lines, the depth knots of every rod and its width factor eta (the fibril).
Per image: renderer (A0, sigma0, k), background grid and noise model. The SE signal falls off with depth on its own
scale: it is rendered with z / q (q = SE visible depth / BSE visible depth, fitted), i.e. brightness, visibility limit
and width growth of the SE image follow the stretched depth axis, the depth order (occlusion) is the same.

Objective: F_BSE + F_SE of renderer_sparse.components (Gaussian-stroke renderer, censored mean, var = a + b I), the curvature
prior of the knots counted once, the width prior of eta once.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [hydrosim/recon/joint.py:26](../../hydrosim/recon/joint.py#L26) — `def clip_lines(lines_px, z_lines, window, px_nm, min_nm):` (bis Zeile 44).
- [hydrosim/recon/joint.py:45](../../hydrosim/recon/joint.py#L45) — `class JointFit:` (bis Zeile 179).
- [hydrosim/recon/joint.py:46](../../hydrosim/recon/joint.py#L46) — `def __init__(self, si_b, si_s, spec, knots, bg_b, bg_s, eta, gu_b=None, gu_s=None, g_b=None, g_s=None, q=1.0,` (bis Zeile 58).
- [hydrosim/recon/joint.py:59](../../hydrosim/recon/joint.py#L59) — `def pack(self):` (bis Zeile 70).
- [hydrosim/recon/joint.py:71](../../hydrosim/recon/joint.py#L71) — `def unpack(self, x):` (bis Zeile 94).
- [hydrosim/recon/joint.py:95](../../hydrosim/recon/joint.py#L95) — `def globals_(self, gu_b, gu_s):` (bis Zeile 99).
- [hydrosim/recon/joint.py:100](../../hydrosim/recon/joint.py#L100) — `def objective(self, x, detail=False):` (bis Zeile 112).
- [hydrosim/recon/joint.py:113](../../hydrosim/recon/joint.py#L113) — `def part(self, x, which):` (bis Zeile 129).
- [hydrosim/recon/joint.py:130](../../hydrosim/recon/joint.py#L130) — `def optimise(self, max_iter=1000, log=print):` (bis Zeile 169).
- [hydrosim/recon/joint.py:138](../../hydrosim/recon/joint.py#L138) — `def closure():` (bis Zeile 160).
- [hydrosim/recon/joint.py:171](../../hydrosim/recon/joint.py#L171) — `def q(self):` (bis Zeile 173).
- [hydrosim/recon/joint.py:174](../../hydrosim/recon/joint.py#L174) — `def evaluate(self):` (bis Zeile 179).

Importe (deklarierte, Verwendung nicht garantiert):

- [hydrosim/recon/joint.py:13](../../hydrosim/recon/joint.py#L13) `from __future__ import annotations`
- [hydrosim/recon/joint.py:15](../../hydrosim/recon/joint.py#L15) `import time`
- [hydrosim/recon/joint.py:17](../../hydrosim/recon/joint.py#L17) `import numpy as np`
- [hydrosim/recon/joint.py:18](../../hydrosim/recon/joint.py#L18) `import torch`
- [hydrosim/recon/joint.py:20](../../hydrosim/recon/joint.py#L20) `from .. import config as C`
- [hydrosim/recon/joint.py:21](../../hydrosim/recon/joint.py#L21) `from . import model as M`
- [hydrosim/recon/joint.py:22](../../hydrosim/recon/joint.py#L22) `from hydrosim.recon import renderer_sparse as SP`
- [hydrosim/recon/joint.py:23](../../hydrosim/recon/joint.py#L23) `import hydrosim.recon.backend_full as B`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`scan`, `eta`, `renderer`, `q`, `order`, `renderer_sparse.components`, `clip_lines`, `window`, `image`, `of`, `polylines`, `enumerate`, `zip`, `np.asarray`, `np.flatnonzero`, `np.diff`, `np.concatenate`, `inside.astype`, `len`, `np.sum`, `np.hypot`, `out.append`, `__init__`, `torch.zeros`, `torch.tensor`, `float`, `torch.log`, `SP.smooth`, `si_b.obs.reshape`, `si_s.obs.reshape`, `torch.as_tensor`, `pack`, `parts.append`, `self.bg_b.reshape`, `self.bg_s.reshape`, `torch.cat`, `detach`, `clone`, `unpack`, `int`, `self.opt_mask.sum`, `self.knots.detach`, `masked_scatter`, `self.free.sum`, `self.eta.detach`, `self.bg_b.numel`, `reshape`, `globals_`, `M.natural`, `objective`, `self.unpack`, `self.globals_`, `torch.exp`, `SP.render`, `SP.components`, `sum`, `return`, `part`, `optimise`, `self.pack`, `requires_grad_`, `torch.optim.LBFGS`, `x0.detach`, `time.time`, `closure`, `opt.zero_grad`, `self.part`, `torch.isfinite`, `x0.sum`, `fb.backward`, `fs.backward`, `all`, `torch.nan_to_num`, `f.item`, `log`, `opt.step`, `knots.detach`, `bg_b.detach`, `bg_s.detach`, `lq.detach`, `eta.detach`, `gu_b.detach`, `gu_s.detach`, `evaluations`, `evaluate`, `torch.no_grad`, `self.objective`, `torch.is_tensor`, `v.numel`, `c.items`, `f`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

Kein Ausdruck durch Suchmuster erkannt; kein Nachweis von Nebenwirkungsfreiheit.

## hydrosim/recon/model.py

- Modul: `hydrosim.recon.model`; 118 Textzeilen.
- Ziel: `src/hydrosim/recon/model.py`.
- Einstieg: Kein __main__-Guard erkannt; Bibliothek/Test/Hilfsmodul.
- Testbezüge (lexikalische Kandidaten): tests/test_validation.py:186, tests/test_validation.py:294, tests/test_validation.py:318, tests/test_validation.py:382, tests/test_validation.py:780, tests/test_validation.py:893, tests/test_validation.py:1274
- Migration: Mittel; primär physischer src-Umzug, relative Importe und Serialisierung prüfen. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Rod model and renderer parameters.

Rod: XY centre line fixed (data.Rod). Free is the depth z(s) of the rod top below the
reference along the arc length s, a natural cubic spline through 2-4 knot values
(data.knot_count: 2 knots = offset and slope for the short border pieces). z >= 0 points
into the sample. Reference z = 0: the highest point of all training rods (gauge, see
optimize.py); the absolute depth below the cut surface is not part of the model.

Global renderer parameters (the same for all crops, one image, one detector setting):
  A0      signal of a rod top at z = 0 (counts, profile peak)
  brightness law "exp": A(z) = A0 exp(-z / lam), lam FIXED at RECON_LAMBDA_NM (scale unit)
  brightness law "lin": A(z) = A0 (1 - z / D)_+^gamma as hydrosim/sem.py, D = RECON_FIT_DEPTH_NM (internal unit),
          gamma = SEM_DEPTH_EXPONENT (both fixed)
  sigma0  apparent half width (Gaussian sd, nm) of a rod at z = 0
  k       growth of the width with depth, sigma(z)^2 = sigma0^2 + (k z)^2
Cross-section ("shape"):
  gauss   Gaussian stroke (default): emission A(z) g(d), opacity g(d), g = exp(-d^2 / 2 sigma^2)
  cyl     comparison model, cylinder of radius r with profile P(t) = (1 - (t/r)^2)^(beta/2)
          (beta = 1 projected thickness, 0 flat, < 0 bright SE rims), every surface point
          attenuated with its own depth, blurred with sigma; extra parameters r, beta
Specs: "exp", "lin" (Gaussian stroke), "exp-cyl" (cylinder, lam free, comparison only).
Parameters are optimised in an unconstrained space (log for positive values,
beta = BETA_MIN + softplus(raw)).

Depth scale. For the Gaussian stroke the image is exactly invariant under
(z, lam, k) -> (c z, c lam, k / c) (and (z, D, k) -> (c z, c D, k / c) for "lin"): brightness and
width only fix the optical depth z / lam. With a free exponent gamma the power law is nearly
invariant as well (tests: scale off by a factor 0.4-1.7 between noise realisations). The length
scale is therefore FIXED from outside (lam or D); depths in nm are conditional on that value and
scale linearly with it.
Per crop (scene, not renderer): background level b (counts) of the unsegmented deeper material.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [hydrosim/recon/model.py:51](../../hydrosim/recon/model.py#L51) — `def natural(spec, gu):` (bis Zeile 58).
- [hydrosim/recon/model.py:59](../../hydrosim/recon/model.py#L59) — `def unconstrained(spec, values, device="cpu"):` (bis Zeile 66).
- [hydrosim/recon/model.py:67](../../hydrosim/recon/model.py#L67) — `def natural_jacobian(spec, gu):` (bis Zeile 74).
- [hydrosim/recon/model.py:75](../../hydrosim/recon/model.py#L75) — `def scale(spec, g=None):` (bis Zeile 81).
- [hydrosim/recon/model.py:82](../../hydrosim/recon/model.py#L82) — `def brightness(spec, g, z):` (bis Zeile 87).
- [hydrosim/recon/model.py:88](../../hydrosim/recon/model.py#L88) — `def depth_from_brightness(spec, g, ratio):` (bis Zeile 95).
- [hydrosim/recon/model.py:96](../../hydrosim/recon/model.py#L96) — `def start_values(spec, A0, k):` (bis Zeile 104).
- [hydrosim/recon/model.py:106](../../hydrosim/recon/model.py#L106) — `class Scene:` (bis Zeile 118).
- [hydrosim/recon/model.py:115](../../hydrosim/recon/model.py#L115) — `def clone(self):` (bis Zeile 118).

Importe (deklarierte, Verwendung nicht garantiert):

- [hydrosim/recon/model.py:34](../../hydrosim/recon/model.py#L34) `from __future__ import annotations`
- [hydrosim/recon/model.py:36](../../hydrosim/recon/model.py#L36) `from dataclasses import dataclass`
- [hydrosim/recon/model.py:38](../../hydrosim/recon/model.py#L38) `import numpy as np`
- [hydrosim/recon/model.py:39](../../hydrosim/recon/model.py#L39) `import torch`
- [hydrosim/recon/model.py:40](../../hydrosim/recon/model.py#L40) `import torch.nn.functional as F`
- [hydrosim/recon/model.py:42](../../hydrosim/recon/model.py#L42) `from .. import config as C`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`fixed`, `z`, `values`, `rods`, `parameters`, `A`, `exp`, `RECON_LAMBDA_NM`, `A0`, `RECON_FIT_DEPTH_NM`, `SEM_DEPTH_EXPONENT`, `width`, `sigma`, `section`, `stroke`, `g`, `P`, `space`, `softplus`, `under`, `and`, `well`, `outside`, `crop`, `b`, `natural`, `enumerate`, `F.softplus`, `torch.exp`, `unconstrained`, `float`, `v.append`, `np.log`, `np.expm1`, `torch.tensor`, `natural_jacobian`, `j.append`, `torch.sigmoid`, `torch.stack`, `scale`, `Fixed`, `spec.startswith`, `brightness`, `torch.clamp`, `depth_from_brightness`, `np.clip`, `start_values`, `C.RECON_START.items`, `knots`, `line`, `clone`, `Scene`, `self.knots.detach`, `self.b.detach`, `self.shift.detach`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

Kein Ausdruck durch Suchmuster erkannt; kein Nachweis von Nebenwirkungsfreiheit.

## hydrosim/recon/optimize.py

- Modul: `hydrosim.recon.optimize`; 241 Textzeilen.
- Ziel: `src/hydrosim/recon/optimize.py`.
- Einstieg: Kein __main__-Guard erkannt; Bibliothek/Test/Hilfsmodul.
- Testbezüge (lexikalische Kandidaten): tests/test_validation.py:318, tests/test_validation.py:349
- Migration: Mittel; primär physischer src-Umzug, relative Importe und Serialisierung prüfen. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Crop z placement and renderer calibration: Fit, L-BFGS and alternating/cross-validation loops.

Initial estimates live in initial_guess.py; uncertainty and profile evaluation
live in uncertainty.py. Existing objective, gauge, hops and convergence settings
are retained. This module contains the original crop optimizer implementation.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [hydrosim/recon/optimize.py:25](../../hydrosim/recon/optimize.py#L25) — `class Fit:` (bis Zeile 140).
- [hydrosim/recon/optimize.py:28](../../hydrosim/recon/optimize.py#L28) — `def __init__(self, spec, cts, gu, scenes, gauge):` (bis Zeile 30).
- [hydrosim/recon/optimize.py:31](../../hydrosim/recon/optimize.py#L31) — `def z_ref(self, scenes):` (bis Zeile 35).
- [hydrosim/recon/optimize.py:36](../../hydrosim/recon/optimize.py#L36) — `def objective(self, gu, scenes, detail=False):` (bis Zeile 48).
- [hydrosim/recon/optimize.py:49](../../hydrosim/recon/optimize.py#L49) — `def normalise_gauge(self):` (bis Zeile 56).
- [hydrosim/recon/optimize.py:57](../../hydrosim/recon/optimize.py#L57) — `def evaluate(self):` (bis Zeile 61).
- [hydrosim/recon/optimize.py:63](../../hydrosim/recon/optimize.py#L63) — `def pack(self, free_global, fit_scene, gu=None, scenes=None):` (bis Zeile 73).
- [hydrosim/recon/optimize.py:74](../../hydrosim/recon/optimize.py#L74) — `def unpack(self, x, free_global, fit_scene):` (bis Zeile 94).
- [hydrosim/recon/optimize.py:95](../../hydrosim/recon/optimize.py#L95) — `def optimise(self, free_global, fit_scene, max_iter=400):` (bis Zeile 112).
- [hydrosim/recon/optimize.py:101](../../hydrosim/recon/optimize.py#L101) — `def fun(x):` (bis Zeile 104).
- [hydrosim/recon/optimize.py:113](../../hydrosim/recon/optimize.py#L113) — `def n_global(self):` (bis Zeile 115).
- [hydrosim/recon/optimize.py:116](../../hydrosim/recon/optimize.py#L116) — `def z_step(self, hops=True):` (bis Zeile 132).
- [hydrosim/recon/optimize.py:133](../../hydrosim/recon/optimize.py#L133) — `def renderer_step(self):` (bis Zeile 135).
- [hydrosim/recon/optimize.py:136](../../hydrosim/recon/optimize.py#L136) — `def joint_step(self, free_global=None):` (bis Zeile 140).
- [hydrosim/recon/optimize.py:141](../../hydrosim/recon/optimize.py#L141) — `def lbfgs(fun, x0, max_iter=400):` (bis Zeile 166).
- [hydrosim/recon/optimize.py:147](../../hydrosim/recon/optimize.py#L147) — `def closure():` (bis Zeile 156).
- [hydrosim/recon/optimize.py:167](../../hydrosim/recon/optimize.py#L167) — `def start_fit(spec, cts, k0):` (bis Zeile 178).
- [hydrosim/recon/optimize.py:179](../../hydrosim/recon/optimize.py#L179) — `def natural_numpy(spec, gu):` (bis Zeile 182).
- [hydrosim/recon/optimize.py:183](../../hydrosim/recon/optimize.py#L183) — `def fit_test(spec, gu, ct, hops=True):` (bis Zeile 190).
- [hydrosim/recon/optimize.py:191](../../hydrosim/recon/optimize.py#L191) — `def calibrate(spec, cts, rounds=None, test_ct=None, log=print, label=""):` (bis Zeile 231).
- [hydrosim/recon/optimize.py:232](../../hydrosim/recon/optimize.py#L232) — `def cross_validate(spec, cts_by_crop, log=print):` (bis Zeile 241).

Importe (deklarierte, Verwendung nicht garantiert):

- [hydrosim/recon/optimize.py:7](../../hydrosim/recon/optimize.py#L7) `from __future__ import annotations`
- [hydrosim/recon/optimize.py:9](../../hydrosim/recon/optimize.py#L9) `import time`
- [hydrosim/recon/optimize.py:11](../../hydrosim/recon/optimize.py#L11) `import numpy as np`
- [hydrosim/recon/optimize.py:12](../../hydrosim/recon/optimize.py#L12) `import torch`
- [hydrosim/recon/optimize.py:14](../../hydrosim/recon/optimize.py#L14) `from .. import config as C`
- [hydrosim/recon/optimize.py:15](../../hydrosim/recon/optimize.py#L15) `from . import model as M`
- [hydrosim/recon/optimize.py:16](../../hydrosim/recon/optimize.py#L16) `from . import score as SC`
- [hydrosim/recon/optimize.py:17](../../hydrosim/recon/optimize.py#L17) `from .renderer import DEVICE, DT, CropTensors, render`
- [hydrosim/recon/optimize.py:18](../../hydrosim/recon/optimize.py#L18) `from hydrosim.recon.initial_guess import background_start`
- [hydrosim/recon/optimize.py:19](../../hydrosim/recon/optimize.py#L19) `from hydrosim.recon.initial_guess import rod_brightness`
- [hydrosim/recon/optimize.py:20](../../hydrosim/recon/optimize.py#L20) `from hydrosim.recon.initial_guess import start_scene`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`__init__`, `z_ref`, `torch.zeros`, `torch.stack`, `ct.z_gauge`, `min`, `zip`, `objective`, `M.natural`, `self.z_ref`, `render`, `SC.components`, `sum`, `comps.append`, `return`, `normalise_gauge`, `torch.no_grad`, `evaluate`, `self.objective`, `float`, `SC.as_floats`, `pack`, `reshape`, `parts.append`, `torch.cat`, `detach`, `clone`, `unpack`, `int`, `free_global.sum`, `self.gu.clone`, `torch.where`, `torch.zeros_like`, `gu.index_put`, `free_global.nonzero`, `flatten`, `s.mask.sum`, `masked_scatter`, `s.shift.numel`, `scenes.append`, `M.Scene`, `optimise`, `torch.as_tensor`, `self.pack`, `x0.numel`, `self.evaluate`, `fun`, `self.unpack`, `lbfgs`, `gu.detach`, `s.knots.detach`, `s.b.detach`, `s.shift.detach`, `self.normalise_gauge`, `n_global`, `len`, `z_step`, `np.zeros`, `self.n_global`, `self.optimise`, `enumerate`, `range`, `x.clone`, `abs`, `renderer_step`, `np.ones`, `joint_step`, `x0.clone`, `requires_grad_`, `torch.optim.LBFGS`, `closure`, `opt.zero_grad`, `torch.isfinite`, `torch.tensor`, `x.sum`, `f.backward`, `f.item`, `x.detach`, `opt.step`, `start_fit`, `background_start`, `max`, `np.nanmax`, `rod_brightness`, `M.start_values`, `M.unconstrained`, `start_scene`, `Fit`, `f.normalise_gauge`, `natural_numpy`, `items`, `fit_test`, `z`, `gu.clone`, `f.z_step`, `calibrate`, `start`, `step`, `refitted`, `f.renderer_step`, `log`, `time.time`, `f.joint_step`, `f.evaluate`, `ft.evaluate`, `history.append`, `np.round`, `tolist`, `if`, `cross_validate`, `cts_by_crop.items`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

Kein Ausdruck durch Suchmuster erkannt; kein Nachweis von Nebenwirkungsfreiheit.

## hydrosim/recon/pipeline.py

- Modul: `hydrosim.recon.pipeline`; 283 Textzeilen.
- Ziel: `src/hydrosim/recon/pipeline.py`.
- Einstieg: Kein __main__-Guard erkannt; Bibliothek/Test/Hilfsmodul.
- Testbezüge (lexikalische Kandidaten): tests/test_validation.py:1005
- Migration: Mittel; primär physischer src-Umzug, relative Importe und Serialisierung prüfen. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Reconstruction of one SEM image, the method of the whole image 013 (sem_rod_full_image.py +
sem_rod_full_recalibration.py) as one function for any CPT evaluation image:

  noise model -> centre lines -> start values -> calibration (renderer A0, sigma0, k; per-rod widths;
  z; background; visibility limit) -> prune (below the visible depth / not brighter than the
  background) -> refit -> fibril thickness, depth scale from the X crossings -> fibrils, persistence.

Differences to the detailed run of 013 (time): no cross-validation per image (done on 013), no
block Hessian; the measurement sd at a crossing is the systematic sd per rod (RECON_FULL_SYS_SD_NM,
dominant on 013). All lengths in px are set from nm for the pixel size of the image
(RECON_BATCH_PX_FROM_NM). The brightness law "lin" (iteration 1) is used for all images; for
secondary-electron images (detector T2) it is not tested.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [hydrosim/recon/pipeline.py:33](../../hydrosim/recon/pipeline.py#L33) — `def set_pixel_size(px_nm):` (bis Zeile 39).
- [hydrosim/recon/pipeline.py:40](../../hydrosim/recon/pipeline.py#L40) — `def tiff_pixel_nm(t):` (bis Zeile 60).
- [hydrosim/recon/pipeline.py:61](../../hydrosim/recon/pipeline.py#L61) — `def load_image(path, pixel_nm=None):` (bis Zeile 88).
- [hydrosim/recon/pipeline.py:89](../../hydrosim/recon/pipeline.py#L89) — `def _wq(x, w, q):` (bis Zeile 93).
- [hydrosim/recon/pipeline.py:95](../../hydrosim/recon/pipeline.py#L95) — `def run_image(path, out_dir, log=print):` (bis Zeile 100).
- [hydrosim/recon/pipeline.py:101](../../hydrosim/recon/pipeline.py#L101) — `def run_array(image, meta, out_dir, log=print, path=None):` (bis Zeile 251).
- [hydrosim/recon/pipeline.py:111](../../hydrosim/recon/pipeline.py#L111) — `def cached(name, fn):` (bis Zeile 120).
- [hydrosim/recon/pipeline.py:135](../../hydrosim/recon/pipeline.py#L135) — `def start_gu(si):` (bis Zeile 144).
- [hydrosim/recon/pipeline.py:147](../../hydrosim/recon/pipeline.py#L147) — `def calibrate():` (bis Zeile 168).
- [hydrosim/recon/pipeline.py:174](../../hydrosim/recon/pipeline.py#L174) — `def refit():` (bis Zeile 186).
- [hydrosim/recon/pipeline.py:211](../../hydrosim/recon/pipeline.py#L211) — `def fib():` (bis Zeile 222).
- [hydrosim/recon/pipeline.py:253](../../hydrosim/recon/pipeline.py#L253) — `def _figures(out_dir, image, rods2, z_lines, z_top, c, D_vis, fb, sim, noise):` (bis Zeile 283).

Importe (deklarierte, Verwendung nicht garantiert):

- [hydrosim/recon/pipeline.py:15](../../hydrosim/recon/pipeline.py#L15) `from __future__ import annotations`
- [hydrosim/recon/pipeline.py:17](../../hydrosim/recon/pipeline.py#L17) `import json`
- [hydrosim/recon/pipeline.py:18](../../hydrosim/recon/pipeline.py#L18) `import pickle`
- [hydrosim/recon/pipeline.py:19](../../hydrosim/recon/pipeline.py#L19) `import time`
- [hydrosim/recon/pipeline.py:20](../../hydrosim/recon/pipeline.py#L20) `from pathlib import Path`
- [hydrosim/recon/pipeline.py:22](../../hydrosim/recon/pipeline.py#L22) `import numpy as np`
- [hydrosim/recon/pipeline.py:23](../../hydrosim/recon/pipeline.py#L23) `import tifffile`
- [hydrosim/recon/pipeline.py:24](../../hydrosim/recon/pipeline.py#L24) `import torch`
- [hydrosim/recon/pipeline.py:26](../../hydrosim/recon/pipeline.py#L26) `from .. import config as C`
- [hydrosim/recon/pipeline.py:27](../../hydrosim/recon/pipeline.py#L27) `import hydrosim.recon.backend_full as B`
- [hydrosim/recon/pipeline.py:28](../../hydrosim/recon/pipeline.py#L28) `import hydrosim.recon.initial_guess_full as IGF`
- [hydrosim/recon/pipeline.py:29](../../hydrosim/recon/pipeline.py#L29) `import hydrosim.recon.z_placement as ZP`
- [hydrosim/recon/pipeline.py:103](../../hydrosim/recon/pipeline.py#L103) `from ..reference import noise_model`
- [hydrosim/recon/pipeline.py:104](../../hydrosim/recon/pipeline.py#L104) `from hydrosim.recon import centerlines as CL, data, fibrils as FB, model as M, scale as SC, renderer_sparse as SP`
- [hydrosim/recon/pipeline.py:105](../../hydrosim/recon/pipeline.py#L105) `from .renderer import Noise`
- [hydrosim/recon/pipeline.py:254](../../hydrosim/recon/pipeline.py#L254) `import matplotlib.pyplot as plt`
- [hydrosim/recon/pipeline.py:255](../../hydrosim/recon/pipeline.py#L255) `from matplotlib.collections import LineCollection`
- [hydrosim/recon/pipeline.py:256](../../hydrosim/recon/pipeline.py#L256) `from .. import plotting as PL`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`calibration`, `prune`, `image`, `rod`, `images`, `set_pixel_size`, `float`, `C.RECON_BATCH_PX_FROM_NM.items`, `max`, `setattr`, `int`, `round`, `tiff_pixel_nm`, `size`, `TIFF`, `inch`, `tags.get`, `str`, `get`, `strip`, `load_image`, `tags`, `tifffile.TiffFile`, `t.asarray`, `else`, `md.get`, `ValueError`, `Path`, `in`, `mean`, `scan`, `det.get`, `dmd.get`, `list`, `im.astype`, `_wq`, `np.argsort`, `np.interp`, `np.cumsum`, `w.sum`, `run_image`, `run_array`, `metadata`, `cache.mkdir`, `cached`, `p.exists`, `pickle.load`, `open`, `time.time`, `fn`, `pickle.dump`, `log`, `meta.get`, `M.scale`, `noise_model`, `Noise`, `np.median`, `geometry`, `CL.extract`, `data.build_rod`, `enumerate`, `len`, `start_gu`, `np.abs`, `sel.any`, `axis.append`, `image.ravel`, `np.percentile`, `M.unconstrained`, `calibrate`, `SP.SparseImage`, `IGF.start_values`, `not`, `torch.isfinite`, `all`, `ZP.FullFit`, `f.optimise`, `M.natural`, `items`, `si.bg_field`, `cpu`, `numpy`, `np.array`, `np.ones`, `min`, `and`, `np.sqrt`, `noise.var`, `f.knots.cpu`, `f.eta.cpu`, `f.gu.cpu`, `f.bg.cpu`, `torch.cuda.empty_cache`, `torch.cuda.is_available`, `zip`, `refit`, `torch.as_tensor`, `f.evaluate`, `c.items`, `sim.cpu`, `astype`, `z.mean`, `SP.width_factor`, `SC.x_crossings`, `abs`, `np.full`, `thickness`, `SC.fit`, `np.concatenate`, `fib`, `FB.link`, `FB.fibril_geometry`, `np.sum`, `np.linalg.norm`, `np.diff`, `np.column_stack`, `np.isfinite`, `FB.resample_3d`, `FB.persistence`, `sel`, `_figures`, `np.round`, `tolist`, `sum`, `q.get`, `write_text`, `json.dumps`, `plt.imsave`, `PL.style`, `plt.subplots`, `ax.imshow`, `ax.set_xticks`, `ax.set_yticks`, `np.linspace`, `range`, `LineCollection`, `lc.set_array`, `np.asarray`, `lc.set_clim`, `ax.add_collection`, `fig.colorbar`, `cb.set_label`, `layer`, `cb.ax.tick_params`, `PL.scalebar`, `PL.save`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [hydrosim/recon/pipeline.py:37](../../hydrosim/recon/pipeline.py#L37) `setattr(C, key, int(round(v)) if key in C.RECON_BATCH_INT_KEYS else float(v))`
- [hydrosim/recon/pipeline.py:109](../../hydrosim/recon/pipeline.py#L109) `cache.mkdir(parents=True, exist_ok=True)`
- [hydrosim/recon/pipeline.py:114](../../hydrosim/recon/pipeline.py#L114) `return pickle.load(open(p, "rb"))`
- [hydrosim/recon/pipeline.py:117](../../hydrosim/recon/pipeline.py#L117) `pickle.dump(r, open(p, "wb"))`
- [hydrosim/recon/pipeline.py:247](../../hydrosim/recon/pipeline.py#L247) `(out_dir / "summary.json").write_text(json.dumps(summary, indent=1, default=float), encoding="utf-8")`
- [hydrosim/recon/pipeline.py:248](../../hydrosim/recon/pipeline.py#L248) `(out_dir / "rods.json").write_text(json.dumps({"summary": summary, "rods": rods_json}, default=float), encoding="utf-8")`
- [hydrosim/recon/pipeline.py:282](../../hydrosim/recon/pipeline.py#L282) `PL.save(fig, out_dir / "depth_map.png")`

## hydrosim/recon/pores3d.py

- Modul: `hydrosim.recon.pores3d`; 106 Textzeilen.
- Ziel: `src/hydrosim/recon/pores3d.py`.
- Einstieg: Kein __main__-Guard erkannt; Bibliothek/Test/Hilfsmodul.
- Testbezüge (lexikalische Kandidaten): tests/test_validation.py:557
- Migration: Mittel; primär physischer src-Umzug, relative Importe und Serialisierung prüfen. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
3D pore sizes of a reconstructed SEM slab: local thickness (largest inscribed sphere, Hildebrand &
Rueegsegger 1997, the 3D version of HyPoPy's local thickness) of the space between the fibrils.

Solid: every rod is a tube of the true fibril thickness (RECON_FIBRIL_THICKNESS_NM, decided by user)
around its centre line (x, y from the image, depth from the fit, report_batch.rod_depth_lines).
Grid h nm; F = distance to the nearest centre line - r (Euclidean distance transform of the
voxelised centre lines, error <= h / 2). The slab is not periodic and incomplete: above the top
fibril layer is free space, below the visible depth the fibrils are not seen. The domain faces are
treated as walls (spheres cannot cross them) and only the core is evaluated (depth 0.25-0.75 D_vis,
CORE_MARGIN_NM from the image border), where the detection is most complete and a wall is at least
0.25 D_vis away. Missing fibrils make the pores larger, the walls cut the largest spheres: both
biases are discussed in the report.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [hydrosim/recon/pores3d.py:24](../../hydrosim/recon/pores3d.py#L24) — `def slab_field(rods, width_nm, height_nm, depth_nm, h, radius, z_top_pad=None):` (bis Zeile 49).
- [hydrosim/recon/pores3d.py:50](../../hydrosim/recon/pores3d.py#L50) — `def local_thickness(F, h):` (bis Zeile 62).
- [hydrosim/recon/pores3d.py:63](../../hydrosim/recon/pores3d.py#L63) — `def analyse(rods, width_nm, height_nm, D_vis, h=None, radius=None, margin=None):` (bis Zeile 86).
- [hydrosim/recon/pores3d.py:87](../../hydrosim/recon/pores3d.py#L87) — `def rods_3d(img_dir, window_nm=None):` (bis Zeile 106).

Importe (deklarierte, Verwendung nicht garantiert):

- [hydrosim/recon/pores3d.py:15](../../hydrosim/recon/pores3d.py#L15) `from __future__ import annotations`
- [hydrosim/recon/pores3d.py:17](../../hydrosim/recon/pores3d.py#L17) `import edt`
- [hydrosim/recon/pores3d.py:18](../../hydrosim/recon/pores3d.py#L18) `import numpy as np`
- [hydrosim/recon/pores3d.py:20](../../hydrosim/recon/pores3d.py#L20) `from .. import config as C`
- [hydrosim/recon/pores3d.py:21](../../hydrosim/recon/pores3d.py#L21) `from ..geometry import lt_radii`
- [hydrosim/recon/pores3d.py:90](../../hydrosim/recon/pores3d.py#L90) `from .report_batch import rod_depth_lines`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`thickness`, `line`, `r`, `walls`, `evaluated`, `slab_field`, `int`, `np.ceil`, `np.zeros`, `np.linalg.norm`, `np.diff`, `np.concatenate`, `np.cumsum`, `np.arange`, `np.column_stack`, `np.interp`, `range`, `np.round`, `astype`, `edt.edt`, `np.minimum`, `local_thickness`, `diameter`, `space`, `lt_radii`, `float`, `F.max`, `core.any`, `analyse`, `np.ix_`, `np.histogram`, `max`, `v.max`, `void.mean`, `v.mean`, `np.median`, `np.percentile`, `Fc.max`, `mean`, `edges.tolist`, `hist.sum`, `tolist`, `rods_3d`, `as`, `nm`, `window_nm`, `rod_depth_lines`, `min`, `inside.sum`, `rods.append`, `s.get`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

Kein Ausdruck durch Suchmuster erkannt; kein Nachweis von Nebenwirkungsfreiheit.

## hydrosim/recon/position.py

- Modul: `hydrosim.recon.position`; 80 Textzeilen.
- Ziel: `src/hydrosim/recon/position.py`.
- Einstieg: Kein __main__-Guard erkannt; Bibliothek/Test/Hilfsmodul.
- Testbezüge (lexikalische Kandidaten): tests/test_validation.py:1214
- Migration: Mittel; primär physischer src-Umzug, relative Importe und Serialisierung prüfen. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Position of the centre lines: lateral shift of every rod that fits the image best (user, 2026-11-11: "before changing the
renderer we must improve the position of the rods"). For a crop or tile with all its lines (hand-drawn or automatic).

Model of the image, only as much renderer as the position needs (additive Gaussian strokes, no depth, no occlusion):
  I(pixel) = b + sum_k A_k(s) exp(-(d_k - delta_k)^2 / 2 sigma^2) T_k
d_k, s: signed perpendicular distance to and arc length along centre line k (data.build_rod), T_k the end taper of data /
renderer, A_k(s) the amplitude along the rod (the spline basis of the depth knots, data.knot_count), b a constant background,
sigma one apparent width for all rods, delta_k one lateral shift per rod. For given (sigma, delta) the model is linear in
(b, amplitude knots): weighted linear least squares (weights 1 / noise sd); only sigma and the delta_k are searched
(scipy least_squares on the projected residual). Rods shorter than POS_FIT_MIN_LENGTH_NM keep delta = 0 (border pieces: their
shift is not determined), |delta| <= POS_FIT_MAX_SHIFT_NM.

Why not the crest of the local cross profile: tested on the user's crops of image 013 (2026-11-11), following the nearest
brightness or ridge-strength crest vertex by vertex lowered chi2 only where a line was grossly beside an isolated fibril
(crop 3) and raised it in the three other crops (wobble along the rod next to crossings and neighbours, border pieces pulled
away). The shift that minimises chi2 lowers it in all four by construction and is one number per rod.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [hydrosim/recon/position.py:29](../../hydrosim/recon/position.py#L29) — `def design(rods, delta, sigma):` (bis Zeile 37).
- [hydrosim/recon/position.py:38](../../hydrosim/recon/position.py#L38) — `def shift_line(xy, delta_px):` (bis Zeile 45).
- [hydrosim/recon/position.py:46](../../hydrosim/recon/position.py#L46) — `def fit_position(image, lines, var, pixel_nm):` (bis Zeile 80).
- [hydrosim/recon/position.py:57](../../hydrosim/recon/position.py#L57) — `def solve(x):` (bis Zeile 62).

Importe (deklarierte, Verwendung nicht garantiert):

- [hydrosim/recon/position.py:19](../../hydrosim/recon/position.py#L19) `from __future__ import annotations`
- [hydrosim/recon/position.py:21](../../hydrosim/recon/position.py#L21) `import numpy as np`
- [hydrosim/recon/position.py:22](../../hydrosim/recon/position.py#L22) `from scipy import optimize`
- [hydrosim/recon/position.py:23](../../hydrosim/recon/position.py#L23) `from scipy.special import ndtr`
- [hydrosim/recon/position.py:25](../../hydrosim/recon/position.py#L25) `from .. import config as C`
- [hydrosim/recon/position.py:26](../../hydrosim/recon/position.py#L26) `from . import data`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`best`, `lines`, `needs`, `I`, `A_k`, `exp`, `k`, `rod`, `given`, `in`, `squares`, `searched`, `fibril`, `crops`, `design`, `basis_kj`, `delta`, `sigma`, `np.ones`, `len`, `zip`, `np.exp`, `ndtr`, `range`, `np.column_stack`, `shift_line`, `normal`, `data.resample`, `np.asarray`, `np.gradient`, `np.maximum`, `np.linalg.norm`, `fit_position`, `of`, `pixel`, `data.build_rod`, `enumerate`, `np.sqrt`, `ravel`, `img.ravel`, `np.array`, `int`, `free.sum`, `solve`, `np.zeros`, `np.linalg.lstsq`, `np.log`, `optimize.least_squares`, `np.concatenate`, `np.full`, `amp.append`, `float`, `np.mean`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

Kein Ausdruck durch Suchmuster erkannt; kein Nachweis von Nebenwirkungsfreiheit.

## hydrosim/recon/renderer.py

- Modul: `hydrosim.recon.renderer`; 209 Textzeilen.
- Ziel: `src/hydrosim/recon/renderer.py`.
- Einstieg: Kein __main__-Guard erkannt; Bibliothek/Test/Hilfsmodul.
- Testbezüge (lexikalische Kandidaten): tests/test_architecture.py:35, tests/test_architecture.py:74, tests/test_validation.py:186, tests/test_validation.py:201, tests/test_validation.py:221, tests/test_validation.py:237, tests/test_validation.py:253, tests/test_validation.py:271, tests/test_validation.py:294, tests/test_validation.py:318, tests/test_validation.py:349, tests/test_validation.py:372, tests/test_validation.py:382, tests/test_validation.py:397, tests/test_validation.py:416, tests/test_validation.py:446, tests/test_validation.py:742, tests/test_validation.py:780, tests/test_validation.py:829, tests/test_validation.py:1274
- Migration: Mittel; primär physischer src-Umzug, relative Importe und Serialisierung prüfen. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Differentiable renderer: rods with depth profile z(s) -> expected SEM counts (PyTorch).

Gaussian stroke (default, model.py). Per rod k and pixel (perpendicular distance d, arc
length s, axial distances u0, u1 to the rod ends, data.py):
  z = z_k(s) - z_ref                           depth of the rod below the reference
  sigma^2 = sigma0^2 + (k max(z, 0))^2         apparent width grows with depth
  alpha_k = exp(-d^2 / 2 sigma^2) T_k          opacity, T_k = Phi(u0/sigma) Phi(u1/sigma) at rod ends
  E_k = A(z) alpha_k                           emission, A(z) = brightness law (model.py)
Comparison model "exp-cyl-free": E_k = int P(t) A(z + r - sqrt(r^2 - t^2)) G_sigma(d - t) dt (t = r sin phi,
Gauss-Legendre in phi), alpha_k = Phi((r - d)/sigma) - Phi((-r - d)/sigma).
Occlusion ("over" compositing, upper rod wins, soft depth order with temperature tau):
  O_k = prod_{j != k} (1 - alpha_j sigmoid((z_k - z_j) / tau))
  I = b prod_j (1 - alpha_j) + sum_k E_k O_k
The width acts across the rod, exact for locally straight rods; along the axis it enters only
at the rod ends. Detector: linear counts, Gaussian noise var = a + b_n I (measured on the whole
original image, reference.noise_model); values below 0 are clipped by the instrument, so the
expected count is the censored mean E[max(X, 0)] = mu Phi(mu/s) + s phi(mu/s).
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [hydrosim/recon/renderer.py:37](../../hydrosim/recon/renderer.py#L37) — `def _t(a, dtype=DT):` (bis Zeile 40).
- [hydrosim/recon/renderer.py:41](../../hydrosim/recon/renderer.py#L41) — `def _phi_cdf(x):` (bis Zeile 44).
- [hydrosim/recon/renderer.py:47](../../hydrosim/recon/renderer.py#L47) — `class Noise:` (bis Zeile 56).
- [hydrosim/recon/renderer.py:53](../../hydrosim/recon/renderer.py#L53) — `def var(self, mean):` (bis Zeile 56).
- [hydrosim/recon/renderer.py:57](../../hydrosim/recon/renderer.py#L57) — `class CropTensors:` (bis Zeile 161).
- [hydrosim/recon/renderer.py:60](../../hydrosim/recon/renderer.py#L60) — `def __init__(self, crop, noise: Noise, rod_ids=None):` (bis Zeile 94).
- [hydrosim/recon/renderer.py:95](../../hydrosim/recon/renderer.py#L95) — `def _profile_bins(self, rods):` (bis Zeile 134).
- [hydrosim/recon/renderer.py:135](../../hydrosim/recon/renderer.py#L135) — `def _window(self, rods):` (bis Zeile 142).
- [hydrosim/recon/renderer.py:143](../../hydrosim/recon/renderer.py#L143) — `def z_line(self, knots):` (bis Zeile 146).
- [hydrosim/recon/renderer.py:147](../../hydrosim/recon/renderer.py#L147) — `def set_gauge_rods(self, rods):` (bis Zeile 154).
- [hydrosim/recon/renderer.py:155](../../hydrosim/recon/renderer.py#L155) — `def z_gauge(self, knots):` (bis Zeile 161).
- [hydrosim/recon/renderer.py:166](../../hydrosim/recon/renderer.py#L166) — `def _quadrature(n):` (bis Zeile 172).
- [hydrosim/recon/renderer.py:173](../../hydrosim/recon/renderer.py#L173) — `def rod_terms(spec, g, z, d, n_nodes=C.RECON_QUAD_NODES):` (bis Zeile 188).
- [hydrosim/recon/renderer.py:190](../../hydrosim/recon/renderer.py#L190) — `def render(ct: CropTensors, spec, g, scene, z_ref, tau=C.RECON_ORDER_TAU_NM, n_nodes=C.RECON_QUAD_NODES,` (bis Zeile 209).

Importe (deklarierte, Verwendung nicht garantiert):

- [hydrosim/recon/renderer.py:20](../../hydrosim/recon/renderer.py#L20) `from __future__ import annotations`
- [hydrosim/recon/renderer.py:22](../../hydrosim/recon/renderer.py#L22) `import math`
- [hydrosim/recon/renderer.py:23](../../hydrosim/recon/renderer.py#L23) `from dataclasses import dataclass`
- [hydrosim/recon/renderer.py:25](../../hydrosim/recon/renderer.py#L25) `import numpy as np`
- [hydrosim/recon/renderer.py:26](../../hydrosim/recon/renderer.py#L26) `import torch`
- [hydrosim/recon/renderer.py:27](../../hydrosim/recon/renderer.py#L27) `from scipy import ndimage as ndi`
- [hydrosim/recon/renderer.py:29](../../hydrosim/recon/renderer.py#L29) `from .. import config as C`
- [hydrosim/recon/renderer.py:30](../../hydrosim/recon/renderer.py#L30) `from . import model as M`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`z`, `counts`, `stroke`, `pixel`, `z_k`, `max`, `exp`, `Phi`, `A`, `law`, `P`, `sqrt`, `G_sigma`, `dt`, `Occlusion`, `sigmoid`, `prod_j`, `I`, `phi`, `small`, `dominate`, `_t`, `torch.as_tensor`, `np.asarray`, `_phi_cdf`, `torch.erf`, `math.sqrt`, `variance`, `var`, `np.maximum`, `__init__`, `len`, `crop.image.ravel`, `ndi.gaussian_filter`, `noise.var`, `ravel`, `crop.valid.ravel`, `np.zeros`, `enumerate`, `np.stack`, `lb.append`, `lr.append`, `np.full`, `np.concatenate`, `np.array`, `range`, `self._profile_bins`, `self._window`, `_profile_bins`, `by`, `int`, `np.ceil`, `self.crop.valid.ravel`, `np.round`, `np.abs`, `np.nonzero`, `np.clip`, `astype`, `pix.append`, `bins.append`, `list`, `np.repeat`, `np.arange`, `np.tile`, `np.bincount`, `np.ones`, `used.sum`, `self.crop.image.ravel`, `self.var.cpu`, `numpy`, `_window`, `ndi.binary_erosion`, `eroded.ravel`, `z_line`, `return`, `sum`, `set_gauge_rods`, `np.isin`, `self.line_rod.cpu`, `sel.any`, `ValueError`, `z_gauge`, `z_ref`, `self.z_line`, `getattr`, `_quadrature`, `np.polynomial.legendre.leggauss`, `rod_terms`, `E`, `alpha`, `d`, `torch.sqrt`, `torch.clamp`, `torch.exp`, `M.brightness`, `torch.cos`, `torch.sin`, `render`, `torch.sigmoid`, `torch.eye`, `torch.where`, `torch.ones_like`, `prod`, `mu_c.reshape`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

Kein Ausdruck durch Suchmuster erkannt; kein Nachweis von Nebenwirkungsfreiheit.

## hydrosim/recon/renderer_sparse.py

- Modul: `hydrosim.recon.renderer_sparse`; 257 Textzeilen.
- Ziel: `src/hydrosim/recon/renderer_sparse.py`.
- Einstieg: Kein __main__-Guard erkannt; Bibliothek/Test/Hilfsmodul.
- Testbezüge (lexikalische Kandidaten): tests/test_architecture.py:35, tests/test_architecture.py:74, tests/test_validation.py:372, tests/test_validation.py:382, tests/test_validation.py:446, tests/test_validation.py:742, tests/test_validation.py:780, tests/test_validation.py:1274
- Migration: Mittel; primär physischer src-Umzug, relative Importe und Serialisierung prüfen. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Whole image with many rods: sparse version of renderer.py and score.py (GPU).

Each rod only touches pixels within RECON_FULL_ENTRY_NM of its centre line (its "entries";
exp(-d^2 / 2 sigma0^2) < 1e-6 beyond); occlusion pairs are formed only between entries closer
than RECON_FULL_PAIR_NM (error <= 83 counts, < 0.1 noise sd). The image is the same "over" composition as in
renderer.py, written per entry:
  log T(pixel)   = sum over entries of log(1 - alpha_e)                (background visibility)
  log O_e        = sum over the other entries b at the same pixel of
                   log(1 - alpha_b sigmoid((z_e - z_b) / tau))         (occlusion of entry e)
  I(pixel)       = b(pixel) T(pixel) + sum_e E_e O_e
with alpha, E, the censored mean and the brightness law exactly as in renderer.py
(tests: identical to the dense renderer on a crop). The background b(pixel) is a smooth field,
bilinear between nodes every RECON_FULL_BG_SPACING_PX (deeper, unresolved material varies over
the image), with a second-difference prior.

Score as score.py: perpendicular profiles (chi2 with detector noise), NCC and gradient
similarity of the smoothed images within the rod window, worm-like-chain prior on z(s).
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [hydrosim/recon/renderer_sparse.py:38](../../hydrosim/recon/renderer_sparse.py#L38) — `class SparseImage:` (bis Zeile 168).
- [hydrosim/recon/renderer_sparse.py:41](../../hydrosim/recon/renderer_sparse.py#L41) — `def __init__(self, image, rods, noise, valid=None, free=None, core=None):` (bis Zeile 105).
- [hydrosim/recon/renderer_sparse.py:106](../../hydrosim/recon/renderer_sparse.py#L106) — `def _pairs(self, e_pix, absd):` (bis Zeile 125).
- [hydrosim/recon/renderer_sparse.py:126](../../hydrosim/recon/renderer_sparse.py#L126) — `def _profile_bins(self, rods, e_pix, e_rod, e_d, e_s, e_u0, e_u1):` (bis Zeile 157).
- [hydrosim/recon/renderer_sparse.py:158](../../hydrosim/recon/renderer_sparse.py#L158) — `def _bg_grid(self):` (bis Zeile 161).
- [hydrosim/recon/renderer_sparse.py:162](../../hydrosim/recon/renderer_sparse.py#L162) — `def bg_field(self, grid):` (bis Zeile 164).
- [hydrosim/recon/renderer_sparse.py:165](../../hydrosim/recon/renderer_sparse.py#L165) — `def z_line(self, knots):` (bis Zeile 168).
- [hydrosim/recon/renderer_sparse.py:169](../../hydrosim/recon/renderer_sparse.py#L169) — `def width_factor(eta):` (bis Zeile 178).
- [hydrosim/recon/renderer_sparse.py:179](../../hydrosim/recon/renderer_sparse.py#L179) — `def render(si: SparseImage, spec, g, knots, bg_grid, tau=C.RECON_ORDER_TAU_NM, eta=None, vis=False):` (bis Zeile 211).
- [hydrosim/recon/renderer_sparse.py:212](../../hydrosim/recon/renderer_sparse.py#L212) — `def _gauss_kernel(sigma, device):` (bis Zeile 218).
- [hydrosim/recon/renderer_sparse.py:219](../../hydrosim/recon/renderer_sparse.py#L219) — `def smooth(img, sigma=C.RECON_SMOOTH_PX):` (bis Zeile 226).
- [hydrosim/recon/renderer_sparse.py:227](../../hydrosim/recon/renderer_sparse.py#L227) — `def sobel(img):` (bis Zeile 232).
- [hydrosim/recon/renderer_sparse.py:233](../../hydrosim/recon/renderer_sparse.py#L233) — `def components(si: SparseImage, sim, knots, bg_grid, obs_smooth=None):` (bis Zeile 257).

Importe (deklarierte, Verwendung nicht garantiert):

- [hydrosim/recon/renderer_sparse.py:20](../../hydrosim/recon/renderer_sparse.py#L20) `from __future__ import annotations`
- [hydrosim/recon/renderer_sparse.py:22](../../hydrosim/recon/renderer_sparse.py#L22) `import math`
- [hydrosim/recon/renderer_sparse.py:24](../../hydrosim/recon/renderer_sparse.py#L24) `import numpy as np`
- [hydrosim/recon/renderer_sparse.py:25](../../hydrosim/recon/renderer_sparse.py#L25) `import torch`
- [hydrosim/recon/renderer_sparse.py:26](../../hydrosim/recon/renderer_sparse.py#L26) `import torch.nn.functional as F`
- [hydrosim/recon/renderer_sparse.py:28](../../hydrosim/recon/renderer_sparse.py#L28) `from .. import config as C`
- [hydrosim/recon/renderer_sparse.py:29](../../hydrosim/recon/renderer_sparse.py#L29) `from . import model as M`
- [hydrosim/recon/renderer_sparse.py:30](../../hydrosim/recon/renderer_sparse.py#L30) `from .renderer import _phi_cdf`
- [hydrosim/recon/renderer_sparse.py:31](../../hydrosim/recon/renderer_sparse.py#L31) `from hydrosim.recon.backend_full import _t`
- [hydrosim/recon/renderer_sparse.py:32](../../hydrosim/recon/renderer_sparse.py#L32) `import hydrosim.recon.backend_full as B`
- [hydrosim/recon/renderer_sparse.py:45](../../hydrosim/recon/renderer_sparse.py#L45) `from scipy import ndimage as ndi`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`score.py`, `line`, `exp`, `RECON_FULL_PAIR_NM`, `T`, `log`, `sigmoid`, `I`, `b`, `renderer.py`, `RECON_FULL_BG_SPACING_PX`, `profiles`, `z`, `entries`, `__init__`, `fitted`, `it`, `len`, `max`, `columns`, `np.ones`, `np.asarray`, `_t`, `image.ravel`, `noise.var`, `ndi.gaussian_filter`, `ravel`, `enumerate`, `e_pix.append`, `e_rod.append`, `np.full`, `e_d.append`, `e_u0.append`, `e_u1.append`, `e_s.append`, `np.zeros`, `e_basis.append`, `np.concatenate`, `self._pairs`, `np.abs`, `lb.append`, `lr.append`, `np.array`, `range`, `self._profile_bins`, `self.core_np.ravel`, `int`, `np.ceil`, `ndi.binary_erosion`, `eroded.ravel`, `self._bg_grid`, `_pairs`, `rod`, `np.nonzero`, `np.argsort`, `same.any`, `_profile_bins`, `np.maximum`, `np.round`, `astype`, `np.cumsum`, `self.valid_np.ravel`, `np.clip`, `np.bincount`, `np.arange`, `used.sum`, `self.image.ravel`, `self.var.cpu`, `numpy`, `np.repeat`, `_bg_grid`, `bg_field`, `F.interpolate`, `z_line`, `return`, `sum`, `width_factor`, `tanh`, `sigma0`, `torch.is_tensor`, `torch.exp`, `torch.tanh`, `np.exp`, `np.tanh`, `render`, `offset`, `anything`, `M.scale`, `F.softplus`, `torch.sigmoid`, `torch.sqrt`, `torch.clamp`, `_phi_cdf`, `M.brightness`, `torch.log1p`, `torch.zeros`, `index_add_`, `si.pair_a.numel`, `torch.zeros_like`, `si.bg_field`, `reshape`, `math.sqrt`, `mu_c.reshape`, `_gauss_kernel`, `math.ceil`, `torch.arange`, `k.sum`, `smooth`, `F.conv2d`, `F.pad`, `k.view`, `sobel`, `torch.tensor`, `kx.view`, `kx.t`, `contiguous`, `view`, `components`, `sim.reshape`, `chi2_bins.sum`, `si.window.reshape`, `si.obs.reshape`, `o.mean`, `s.mean`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

Kein Ausdruck durch Suchmuster erkannt; kein Nachweis von Nebenwirkungsfreiheit.

## hydrosim/recon/report.py

- Modul: `hydrosim.recon.report`; 471 Textzeilen.
- Ziel: `src/hydrosim/recon/report.py`.
- Einstieg: Kein __main__-Guard erkannt; Bibliothek/Test/Hilfsmodul.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel; primär physischer src-Umzug, relative Importe und Serialisierung prüfen. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Outputs of iteration 1: figures (style guide via hydrosim/plotting.py), one JSON per crop and
report.md. Reads only the results assembled by scripts/reconstruction/sem_rod_calibration_iter1.py.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [hydrosim/recon/report.py:25](../../hydrosim/recon/report.py#L25) — `def _img(ax, im, title, cmap="gray", vmin=None, vmax=None):` (bis Zeile 32).
- [hydrosim/recon/report.py:33](../../hydrosim/recon/report.py#L33) — `def _lines(ax, crop, labels=True):` (bis Zeile 41).
- [hydrosim/recon/report.py:42](../../hydrosim/recon/report.py#L42) — `def _scalebar(ax, crop, nm=10.0):` (bis Zeile 46).
- [hydrosim/recon/report.py:47](../../hydrosim/recon/report.py#L47) — `def fig_segmentation(out, crops):` (bis Zeile 58).
- [hydrosim/recon/report.py:59](../../hydrosim/recon/report.py#L59) — `def _sim(fit, i):` (bis Zeile 64).
- [hydrosim/recon/report.py:65](../../hydrosim/recon/report.py#L65) — `def fig_crop(out, tag, fit, i, zl, test_zl=None, draws=None, title=""):` (bis Zeile 111).
- [hydrosim/recon/report.py:112](../../hydrosim/recon/report.py#L112) — `def fig_profiles(out, fit, tag):` (bis Zeile 142).
- [hydrosim/recon/report.py:143](../../hydrosim/recon/report.py#L143) — `def fig_cv(out, results):` (bis Zeile 160).
- [hydrosim/recon/report.py:161](../../hydrosim/recon/report.py#L161) — `def _interval(x, dF, thr):` (bis Zeile 176).
- [hydrosim/recon/report.py:177](../../hydrosim/recon/report.py#L177) — `def fig_profile_likelihood(out, unc, law):` (bis Zeile 214).
- [hydrosim/recon/report.py:215](../../hydrosim/recon/report.py#L215) — `def _rod_json(e, scale):` (bis Zeile 228).
- [hydrosim/recon/report.py:229](../../hydrosim/recon/report.py#L229) — `def write_all(out, results, cts, rebuild, log):` (bis Zeile 322).
- [hydrosim/recon/report.py:323](../../hydrosim/recon/report.py#L323) — `def crops_name(ct):` (bis Zeile 326).
- [hydrosim/recon/report.py:327](../../hydrosim/recon/report.py#L327) — `def _jd(o):` (bis Zeile 336).
- [hydrosim/recon/report.py:337](../../hydrosim/recon/report.py#L337) — `def write_model3d(out, results, fit, zl, c4):` (bis Zeile 360).
- [hydrosim/recon/report.py:361](../../hydrosim/recon/report.py#L361) — `def _fmt_ci(ci):` (bis Zeile 367).
- [hydrosim/recon/report.py:368](../../hydrosim/recon/report.py#L368) — `def write_report(out, results, fit, zl, comps, renderer, prof_ci, rod_ci, c4, lap, scale):` (bis Zeile 471).

Importe (deklarierte, Verwendung nicht garantiert):

- [hydrosim/recon/report.py:5](../../hydrosim/recon/report.py#L5) `from __future__ import annotations`
- [hydrosim/recon/report.py:7](../../hydrosim/recon/report.py#L7) `import json`
- [hydrosim/recon/report.py:9](../../hydrosim/recon/report.py#L9) `import matplotlib.pyplot as plt`
- [hydrosim/recon/report.py:10](../../hydrosim/recon/report.py#L10) `import numpy as np`
- [hydrosim/recon/report.py:11](../../hydrosim/recon/report.py#L11) `import torch`
- [hydrosim/recon/report.py:13](../../hydrosim/recon/report.py#L13) `from .. import config as C`
- [hydrosim/recon/report.py:14](../../hydrosim/recon/report.py#L14) `from .. import plotting as PL`
- [hydrosim/recon/report.py:15](../../hydrosim/recon/report.py#L15) `from . import model as M`
- [hydrosim/recon/report.py:16](../../hydrosim/recon/report.py#L16) `from . import optimize as OP`
- [hydrosim/recon/report.py:17](../../hydrosim/recon/report.py#L17) `from . import score as SC`
- [hydrosim/recon/report.py:18](../../hydrosim/recon/report.py#L18) `from .renderer import render`
- [hydrosim/recon/report.py:19](../../hydrosim/recon/report.py#L19) `import hydrosim.recon.uncertainty as UNC`
- [hydrosim/recon/report.py:369](../../hydrosim/recon/report.py#L369) `from . import report_text as T`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`figures`, `_img`, `ax.imshow`, `ax.set_title`, `ax.set_xticks`, `ax.set_yticks`, `_lines`, `enumerate`, `len`, `ax.plot`, `ax.text`, `r.name.split`, `_scalebar`, `PL.scalebar`, `fig_segmentation`, `PL.style`, `plt.subplots`, `zip`, `np.percentile`, `fig.tight_layout`, `PL.save`, `_sim`, `torch.no_grad`, `M.natural`, `render`, `fit.z_ref`, `cpu`, `numpy`, `fig_crop`, `np.sqrt`, `ct.noise.var`, `plt.figure`, `fig.add_gridspec`, `fig.add_subplot`, `range`, `set_clim`, `fig.colorbar`, `cb.ax.tick_params`, `a.plot`, `a.fill_between`, `np.asarray`, `a.invert_yaxis`, `a.set_xlabel`, `s`, `a.set_ylabel`, `z`, `fit.spec.startswith`, `M.scale`, `a.legend`, `fig.suptitle`, `fig.subplots_adjust`, `fig.savefig`, `plt.close`, `fig_profiles`, `rod`, `min`, `int`, `np.ceil`, `axs.ravel`, `torch.as_tensor`, `SC.profile_means`, `ct.prof_obs.numpy`, `np.round`, `np.unique`, `np.array`, `mean`, `ax.tick_params`, `ax.axis`, `legend`, `fig.supxlabel`, `d`, `fig.supylabel`, `fig_cv`, `np.atleast_1d`, `items`, `np.mean`, `train`, `ax.set_xlabel`, `set_ylabel`, `_interval`, `thr`, `np.argmin`, `fig_profile_likelihood`, `list`, `max`, `ax.axhline`, `scale`, `get_gridspec`, `ax.remove`, `ax.set_ylim`, `reference`, `ax.set_ylabel`, `ax.legend`, `_rod_json`, `round`, `bool`, `tolist`, `float`, `write_all`, `rebuild`, `UNC.z_lines`, `fit.n_global`, `fit.evaluate`, `prof_ci.get`, `glob.items`, `nm`, `str`, `fold`, `rod_ci.get`, `next`, `rods_json.append`, `crops_name`, `SC.as_floats`, `write_text`, `json.dumps`, `in`, `ft.n_global`, `ft.evaluate`, `zd.mean`, `var`, `crop.valid.mean`, `fixed`, `write_report`, `write_model3d`, `log`, `_jd`, `isinstance`, `o.item`, `o.tolist`, `view`, `np.linspace`, `astype`, `rods.append`, `_fmt_ci`, `L.append`, `Strich`, `join`, `Helligkeitsgesetzes`, `Runden`, `Parameter`, `SD`, `Intervall`, `renderer.items`, `Rand`, `Tiefenskala`, `Training`, `Test`, `Referenz`, `nge`, `Auslassen`, `json.loads`, `read_text`, `d.get`, `bchen`, `Verschiebung`, `fest`, `Kreuzung`, `T.determinability`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [hydrosim/recon/report.py:56](../../hydrosim/recon/report.py#L56) `PL.save(fig, out / "segmentation_centrelines.png")`
- [hydrosim/recon/report.py:106](../../hydrosim/recon/report.py#L106) `PL.save(fig, out / f"crop_{tag}.png")`
- [hydrosim/recon/report.py:140](../../hydrosim/recon/report.py#L140) `PL.save(fig, out / f"profiles_{tag}.png")`
- [hydrosim/recon/report.py:158](../../hydrosim/recon/report.py#L158) `PL.save(fig, out / "cross_validation.pdf")`
- [hydrosim/recon/report.py:162](../../hydrosim/recon/report.py#L162) `"""Values where the profile stays below thr (linear interpolation, None = open)."""`
- [hydrosim/recon/report.py:212](../../hydrosim/recon/report.py#L212) `PL.save(fig, out / "profile_likelihood.pdf")`
- [hydrosim/recon/report.py:284](../../hydrosim/recon/report.py#L284) `(out / f"crop_{c}.json").write_text(json.dumps(js, indent=2, default=_jd), encoding="utf-8")`
- [hydrosim/recon/report.py:312](../../hydrosim/recon/report.py#L312) `(out / f"crop_{key}.json").write_text(json.dumps(js, indent=2, default=_jd), encoding="utf-8")`
- [hydrosim/recon/report.py:356](../../hydrosim/recon/report.py#L356) `(out / "model3d.json").write_text(json.dumps({"pixel_nm": px, "rods": rods,`
- [hydrosim/recon/report.py:427](../../hydrosim/recon/report.py#L427) `js = json.loads((out / f"crop_{c}.json").read_text(encoding="utf-8"))`
- [hydrosim/recon/report.py:470](../../hydrosim/recon/report.py#L470) `(out / "report.md").write_text("\n".join(L), encoding="utf-8")`

## hydrosim/recon/report_batch.py

- Modul: `hydrosim.recon.report_batch`; 342 Textzeilen.
- Ziel: `src/hydrosim/recon/report_batch.py`.
- Einstieg: Kein __main__-Guard erkannt; Bibliothek/Test/Hilfsmodul.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel; primär physischer src-Umzug, relative Importe und Serialisierung prüfen. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Overview over all CPT images (scripts/reconstruction/sem_rod_batch.py): summary.csv, figures, report.md (German).
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [hydrosim/recon/report_batch.py:13](../../hydrosim/recon/report_batch.py#L13) — `def _conc(name):` (bis Zeile 17).
- [hydrosim/recon/report_batch.py:18](../../hydrosim/recon/report_batch.py#L18) — `def _mag(name):` (bis Zeile 22).
- [hydrosim/recon/report_batch.py:23](../../hydrosim/recon/report_batch.py#L23) — `def _f(v, fmt="{:.1f}"):` (bis Zeile 26).
- [hydrosim/recon/report_batch.py:27](../../hydrosim/recon/report_batch.py#L27) — `def write(out, results, log):` (bis Zeile 91).
- [hydrosim/recon/report_batch.py:84](../../hydrosim/recon/report_batch.py#L84) — `def grp(sel):` (bis Zeile 87).
- [hydrosim/recon/report_batch.py:146](../../hydrosim/recon/report_batch.py#L146) — `def rod_depth_lines(img_dir):` (bis Zeile 170).
- [hydrosim/recon/report_batch.py:171](../../hydrosim/recon/report_batch.py#L171) — `def fig_depth_statistics(out, names):` (bis Zeile 208).
- [hydrosim/recon/report_batch.py:209](../../hydrosim/recon/report_batch.py#L209) — `def network_statistics(out, names, contact_factor=1.5, arm_nm=5.0, edge_nm=20.0):` (bis Zeile 309).
- [hydrosim/recon/report_batch.py:269](../../hydrosim/recon/report_batch.py#L269) — `def find(i):` (bis Zeile 273).
- [hydrosim/recon/report_batch.py:310](../../hydrosim/recon/report_batch.py#L310) — `def connectivity(out, names, factors=(1.0, 1.5, 2.0)):` (bis Zeile 342).

Importe (deklarierte, Verwendung nicht garantiert):

- [hydrosim/recon/report_batch.py:2](../../hydrosim/recon/report_batch.py#L2) `from __future__ import annotations`
- [hydrosim/recon/report_batch.py:4](../../hydrosim/recon/report_batch.py#L4) `import re`
- [hydrosim/recon/report_batch.py:6](../../hydrosim/recon/report_batch.py#L6) `import matplotlib.pyplot as plt`
- [hydrosim/recon/report_batch.py:7](../../hydrosim/recon/report_batch.py#L7) `import numpy as np`
- [hydrosim/recon/report_batch.py:9](../../hydrosim/recon/report_batch.py#L9) `from .. import config as C`
- [hydrosim/recon/report_batch.py:10](../../hydrosim/recon/report_batch.py#L10) `from .. import plotting as PL`
- [hydrosim/recon/report_batch.py:150](../../hydrosim/recon/report_batch.py#L150) `import json`
- [hydrosim/recon/report_batch.py:151](../../hydrosim/recon/report_batch.py#L151) `import pickle`
- [hydrosim/recon/report_batch.py:152](../../hydrosim/recon/report_batch.py#L152) `from . import data`
- [hydrosim/recon/report_batch.py:216](../../hydrosim/recon/report_batch.py#L216) `from scipy.spatial import cKDTree`
- [hydrosim/recon/report_batch.py:314](../../hydrosim/recon/report_batch.py#L314) `from scipy.sparse import coo_matrix`
- [hydrosim/recon/report_batch.py:315](../../hydrosim/recon/report_batch.py#L315) `from scipy.sparse.csgraph import connected_components`
- [hydrosim/recon/report_batch.py:316](../../hydrosim/recon/report_batch.py#L316) `from scipy.spatial import cKDTree`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`images`, `report.md`, `_conc`, `re.match`, `int`, `m.group`, `_mag`, `re.search`, `_`, `_f`, `or`, `isinstance`, `np.isfinite`, `fmt.format`, `write`, `results.items`, `sorted`, `s.get`, `rows.append`, `open`, `fh.write`, `join`, `else`, `str`, `PL.style`, `plt.subplots`, `np.arange`, `len`, `enumerate`, `errorbar`, `max`, `plot`, `axhline`, `set_ylabel`, `D_vis`, `third`, `ax.set_xticks`, `ax.set_xticklabels`, `split`, `fig.tight_layout`, `PL.save`, `size`, `ax.plot`, `ax.axhline`, `ax.set_xlabel`, `ax.set_ylabel`, `FWHM`, `ax.set_ylim`, `grp`, `sel`, `np.nanmedian`, `med`, `BSE`, `SE`, `kalibriert`, `nm`, `Bildern`, `Bilder`, `Pixel`, `Breite`, `Median`, `np.sqrt`, `L.append`, `Gruppen`, `bad.items`, `Kreuzungen`, `Tiefen`, `rfe`, `e`, `Pixeln`, `vermischt`, `write_text`, `log`, `rod_depth_lines`, `image`, `of`, `json.loads`, `read_text`, `pickle.load`, `np.nonzero`, `np.asarray`, `np.concatenate`, `np.cumsum`, `np.hypot`, `np.diff`, `data.knot_count`, `data.spline_basis`, `np.linspace`, `out.append`, `float`, `fig_depth_statistics`, `z`, `np.full`, `np.array`, `np.degrees`, `np.arctan`, `abs`, `res.items`, `n.startswith`, `np.histogram`, `h.sum`, `set_xlabel`, `layer`, `depth`, `set_xlim`, `plane`, `network_statistics`, `rods`, `density`, `node`, `crossings`, `y`, `P.append`, `np.column_stack`, `np.interp`, `Z.append`, `ID.append`, `A.append`, `Ls.append`, `np.vstack`, `cKDTree`, `Ls.sum`, `core.sum`, `range`, `in`, `min`, `tree.query_ball_point`, `conn_end_pts.append`, `round`, `cluster`, `list`, `find`, `query_pairs`, `groups.setdefault`, `append`, `groups.values`, `nodes_deg.append`, `tree.query_pairs`, `set`, `seen.add`, `dz.append`, `np.median`, `Ls.mean`, `nodes_deg.mean`, `np.mean`, `np.sum`, `connectivity`, `pts.append`, `ids.append`, `coo_matrix`, `np.ones`, `connected_components`, `np.bincount`, `Lc.max`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [hydrosim/recon/report_batch.py:44](../../hydrosim/recon/report_batch.py#L44) `with open(out / "summary.csv", "w", encoding="utf-8") as fh:`
- [hydrosim/recon/report_batch.py:71](../../hydrosim/recon/report_batch.py#L71) `PL.save(fig, out / "summary_per_image.pdf")`
- [hydrosim/recon/report_batch.py:82](../../hydrosim/recon/report_batch.py#L82) `PL.save(fig, out / "width_vs_pixel.pdf")`
- [hydrosim/recon/report_batch.py:142](../../hydrosim/recon/report_batch.py#L142) `(out / "report.md").write_text("\n".join(L), encoding="utf-8")`
- [hydrosim/recon/report_batch.py:153](../../hydrosim/recon/report_batch.py#L153) `s = json.loads((img_dir / "summary.json").read_text(encoding="utf-8"))`
- [hydrosim/recon/report_batch.py:154](../../hydrosim/recon/report_batch.py#L154) `lines = pickle.load(open(img_dir / "cache" / "centrelines.pkl", "rb"))`
- [hydrosim/recon/report_batch.py:155](../../hydrosim/recon/report_batch.py#L155) `keep = pickle.load(open(img_dir / "cache" / "calibration.pkl", "rb"))["keep"]`
- [hydrosim/recon/report_batch.py:156](../../hydrosim/recon/report_batch.py#L156) `knots = pickle.load(open(img_dir / "cache" / "refit.pkl", "rb"))["knots"]`
- [hydrosim/recon/report_batch.py:205](../../hydrosim/recon/report_batch.py#L205) `PL.save(fig, out / "depth_occupancy_and_tilt.png")`

## hydrosim/recon/report_full.py

- Modul: `hydrosim.recon.report_full`; 246 Textzeilen.
- Ziel: `src/hydrosim/recon/report_full.py`.
- Einstieg: Kein __main__-Guard erkannt; Bibliothek/Test/Hilfsmodul.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel; primär physischer src-Umzug, relative Importe und Serialisierung prüfen. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Outputs for the whole image (scripts/reconstruction/sem_rod_full_image.py): figures, rods.json / rods.csv,
comparison with iteration 1, report.md. Figures follow the style guide via hydrosim/plotting.py.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [hydrosim/recon/report_full.py:22](../../hydrosim/recon/report_full.py#L22) — `def _gray(ax, image, extent=None):` (bis Zeile 28).
- [hydrosim/recon/report_full.py:29](../../hydrosim/recon/report_full.py#L29) — `def fig_centrelines(out, image, cl):` (bis Zeile 42).
- [hydrosim/recon/report_full.py:43](../../hydrosim/recon/report_full.py#L43) — `def rod_profiles(si, knots, cov, draws, D):` (bis Zeile 64).
- [hydrosim/recon/report_full.py:65](../../hydrosim/recon/report_full.py#L65) — `def _z_at(r, knots, s_rel_nm):` (bis Zeile 69).
- [hydrosim/recon/report_full.py:70](../../hydrosim/recon/report_full.py#L70) — `def compare_iteration1(si, knots, cl):` (bis Zeile 102).
- [hydrosim/recon/report_full.py:103](../../hydrosim/recon/report_full.py#L103) — `def fig_images(out, image, sim, si):` (bis Zeile 124).
- [hydrosim/recon/report_full.py:125](../../hydrosim/recon/report_full.py#L125) — `def image_frame(prof, D, q=0.01):` (bis Zeile 138).
- [hydrosim/recon/report_full.py:139](../../hydrosim/recon/report_full.py#L139) — `def fig_depth_map(out, image, prof, D):` (bis Zeile 161).
- [hydrosim/recon/report_full.py:162](../../hydrosim/recon/report_full.py#L162) — `def fig_depth_distribution(out, prof, D):` (bis Zeile 180).
- [hydrosim/recon/report_full.py:181](../../hydrosim/recon/report_full.py#L181) — `def fig_compare(out, rows):` (bis Zeile 199).
- [hydrosim/recon/report_full.py:200](../../hydrosim/recon/report_full.py#L200) — `def write_all(out, image, si, fit, sim, comp, cl, unc, law, g_nat, log, tiled=None):` (bis Zeile 246).

Importe (deklarierte, Verwendung nicht garantiert):

- [hydrosim/recon/report_full.py:5](../../hydrosim/recon/report_full.py#L5) `from __future__ import annotations`
- [hydrosim/recon/report_full.py:7](../../hydrosim/recon/report_full.py#L7) `import json`
- [hydrosim/recon/report_full.py:9](../../hydrosim/recon/report_full.py#L9) `import matplotlib.pyplot as plt`
- [hydrosim/recon/report_full.py:10](../../hydrosim/recon/report_full.py#L10) `import numpy as np`
- [hydrosim/recon/report_full.py:11](../../hydrosim/recon/report_full.py#L11) `from matplotlib.collections import LineCollection`
- [hydrosim/recon/report_full.py:12](../../hydrosim/recon/report_full.py#L12) `from scipy.spatial import cKDTree`
- [hydrosim/recon/report_full.py:14](../../hydrosim/recon/report_full.py#L14) `from .. import config as C`
- [hydrosim/recon/report_full.py:15](../../hydrosim/recon/report_full.py#L15) `from .. import plotting as PL`
- [hydrosim/recon/report_full.py:16](../../hydrosim/recon/report_full.py#L16) `from . import data`
- [hydrosim/recon/report_full.py:17](../../hydrosim/recon/report_full.py#L17) `from . import model as M`
- [hydrosim/recon/report_full.py:201](../../hydrosim/recon/report_full.py#L201) `from . import report_full_text as T`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`image`, `_gray`, `np.percentile`, `ax.imshow`, `ax.set_xticks`, `ax.set_yticks`, `fig_centrelines`, `np.random.default_rng`, `PL.style`, `plt.subplots`, `ax.plot`, `plt.cm.tab20`, `rng.integers`, `PL.scalebar`, `fig.subplots_adjust`, `PL.save`, `rod_profiles`, `sd`, `and`, `D`, `determined`, `enumerate`, `np.minimum`, `np.sqrt`, `np.clip`, `np.einsum`, `r.basis_line.mean`, `float`, `max`, `np.array`, `mean`, `z.mean`, `out.append`, `bool`, `dm.std`, `len`, `_z_at`, `data.spline_basis`, `compare_iteration1`, `pts.append`, `owner.append`, `np.full`, `sidx.append`, `np.arange`, `cKDTree`, `np.vstack`, `np.concatenate`, `in`, `json.loads`, `read_text`, `dict`, `data.read_polylines`, `data.crop_files`, `data.resample`, `np.asarray`, `tree.query`, `ok.sum`, `rows.append`, `ok.mean`, `z1.mean`, `zf.mean`, `int`, `set`, `fig_images`, `si.noise.var`, `plt.imsave`, `simulated`, `ax.set_title`, `fig.colorbar`, `cb.ax.tick_params`, `image_frame`, `z`, `A0`, `scale`, `np.argsort`, `np.interp`, `np.cumsum`, `w.sum`, `fig_depth_map`, `np.linspace`, `astype`, `range`, `list`, `LineCollection`, `lc.set_array`, `lc.set_clim`, `ax.add_collection`, `cb.set_label`, `layer`, `fig_depth_distribution`, `np.floor`, `z_all.min`, `np.ceil`, `z_all.max`, `hist`, `axvline`, `set_xlabel`, `set_ylabel`, `length`, `rod`, `fig.tight_layout`, `fig_compare`, `np.isfinite`, `zip`, `startswith`, `min`, `ax.set_xlim`, `ax.set_ylim`, `ax.set_xlabel`, `ax.set_ylabel`, `ax.legend`, `write_all`, `fit.knots.cpu`, `numpy`, `sim.cpu`, `hasattr`, `M.scale`, `rods_json.append`, `round`, `np.round`, `tolist`, `str`, `comp.items`, `write_text`, `json.dumps`, `open`, `fh.write`, `T.write_report`, `log`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [hydrosim/recon/report_full.py:40](../../hydrosim/recon/report_full.py#L40) `PL.save(fig, out / "centrelines.png")`
- [hydrosim/recon/report_full.py:82](../../hydrosim/recon/report_full.py#L82) `js = json.loads((C.RECON_OUT / f"crop_{c if c < 4 else '4b'}.json").read_text(encoding="utf-8"))`
- [hydrosim/recon/report_full.py:121](../../hydrosim/recon/report_full.py#L121) `PL.save(fig, out / "measured_simulated_residual.png")`
- [hydrosim/recon/report_full.py:159](../../hydrosim/recon/report_full.py#L159) `PL.save(fig, out / "depth_map.png")`
- [hydrosim/recon/report_full.py:178](../../hydrosim/recon/report_full.py#L178) `PL.save(fig, out / "depth_distribution.pdf")`
- [hydrosim/recon/report_full.py:197](../../hydrosim/recon/report_full.py#L197) `PL.save(fig, out / "compare_iteration1.pdf")`
- [hydrosim/recon/report_full.py:236](../../hydrosim/recon/report_full.py#L236) `(out / "rods.json").write_text(json.dumps({"meta": meta, "rods": rods_json}), encoding="utf-8")`
- [hydrosim/recon/report_full.py:237](../../hydrosim/recon/report_full.py#L237) `with open(out / "rods.csv", "w", encoding="utf-8") as fh:`
- [hydrosim/recon/report_full.py:242](../../hydrosim/recon/report_full.py#L242) `(out / "compare_iteration1.json").write_text(json.dumps(rows, indent=1), encoding="utf-8")`

## hydrosim/recon/report_full_text.py

- Modul: `hydrosim.recon.report_full_text`; 220 Textzeilen.
- Ziel: `src/hydrosim/recon/report_full_text.py`.
- Einstieg: Kein __main__-Guard erkannt; Bibliothek/Test/Hilfsmodul.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel; primär physischer src-Umzug, relative Importe und Serialisierung prüfen. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
report.md for the whole image (German, language of the user); numbers from report_full.py.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [hydrosim/recon/report_full_text.py:9](../../hydrosim/recon/report_full_text.py#L9) — `def _wq(x, w, q):` (bis Zeile 14).
- [hydrosim/recon/report_full_text.py:15](../../hydrosim/recon/report_full_text.py#L15) — `def write_report(out, cl, si, comp, unc, prof, rows, law, g_nat, D, z_top, fac, res, tiled=None):` (bis Zeile 33).

Importe (deklarierte, Verwendung nicht garantiert):

- [hydrosim/recon/report_full_text.py:2](../../hydrosim/recon/report_full_text.py#L2) `from __future__ import annotations`
- [hydrosim/recon/report_full_text.py:4](../../hydrosim/recon/report_full_text.py#L4) `import numpy as np`
- [hydrosim/recon/report_full_text.py:6](../../hydrosim/recon/report_full_text.py#L6) `from .. import config as C`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`image`, `_wq`, `np.argsort`, `np.cumsum`, `w.sum`, `float`, `np.interp`, `write_report`, `np.array`, `sum`, `np.concatenate`, `np.full`, `len`, `w_all.sum`, `in`, `si.window.cpu`, `numpy`, `reshape`, `np.mean`, `np.abs`, `L.append`, `z`, `Mittellinien`, `Verfahren`, `Faserskala`, `Filters`, `Faser`, `verbinden`, `trennen`, `verschieben`, `Abdeckung`, `np.nanmean`, `startswith`, `lens.sum`, `np.median`, `nm`, `np.percentile`, `Profil`, `Renderer`, `si.pair_a.numel`, `berlappungspaare`, `px`, `Antwort`, `bchen`, `festlegen`, `Bildes`, `min`, `Hintergrundgitter`, `markiert`, `statistisch`, `Bezugssystem`, `Gesamtbild`, `np.isfinite`, `dz.mean`, `np.sqrt`, `mean`, `Fit`, `Kacheln`, `werden`, `adz.max`, `write_text`, `join`, `Faserabschnitte`, `teilweise`, `rt`, `Unsicherheiten`, `Konvention`, `behandeln`, `Fibrillen`, `Netz`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [hydrosim/recon/report_full_text.py:174](../../hydrosim/recon/report_full_text.py#L174) `(out / "report.md").write_text("\n".join(L) + "\n", encoding="utf-8")`

## hydrosim/recon/report_recal.py

- Modul: `hydrosim.recon.report_recal`; 253 Textzeilen.
- Ziel: `src/hydrosim/recon/report_recal.py`.
- Einstieg: Kein __main__-Guard erkannt; Bibliothek/Test/Hilfsmodul.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel; primär physischer src-Umzug, relative Importe und Serialisierung prüfen. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Outputs of the whole-image recalibration (scripts/reconstruction/sem_rod_full_recalibration.py): figures, JSON,
report.md (German). Depth convention (user, 2026-10-12: "max Tiefe, Faserdicke darf verbessert
werden"): depth below the top fibril layer, depth = (z - z_top) c, z_top = length-weighted 1 %
quantile of z, c = scale from the X crossings (scale.py); the visible depth is the depth at which
the signal vanishes, D_vis = (D_fit - z_top) c.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [hydrosim/recon/report_recal.py:23](../../hydrosim/recon/report_recal.py#L23) — `def _gray(ax, image):` (bis Zeile 29).
- [hydrosim/recon/report_recal.py:30](../../hydrosim/recon/report_recal.py#L30) — `def _wq(x, w, q):` (bis Zeile 34).
- [hydrosim/recon/report_recal.py:35](../../hydrosim/recon/report_recal.py#L35) — `def write_all(out, image, rods_all, keep, rods, k2, rods2, cv, fin, ref, unc, sc, fb, g1, g, law, noise,` (bis Zeile 157).

Importe (deklarierte, Verwendung nicht garantiert):

- [hydrosim/recon/report_recal.py:8](../../hydrosim/recon/report_recal.py#L8) `from __future__ import annotations`
- [hydrosim/recon/report_recal.py:10](../../hydrosim/recon/report_recal.py#L10) `import json`
- [hydrosim/recon/report_recal.py:12](../../hydrosim/recon/report_recal.py#L12) `import matplotlib.pyplot as plt`
- [hydrosim/recon/report_recal.py:13](../../hydrosim/recon/report_recal.py#L13) `import numpy as np`
- [hydrosim/recon/report_recal.py:14](../../hydrosim/recon/report_recal.py#L14) `from matplotlib.collections import LineCollection`
- [hydrosim/recon/report_recal.py:15](../../hydrosim/recon/report_recal.py#L15) `from scipy import stats`
- [hydrosim/recon/report_recal.py:17](../../hydrosim/recon/report_recal.py#L17) `from .. import config as C`
- [hydrosim/recon/report_recal.py:18](../../hydrosim/recon/report_recal.py#L18) `from .. import plotting as PL`
- [hydrosim/recon/report_recal.py:19](../../hydrosim/recon/report_recal.py#L19) `from . import fibrils as FB`
- [hydrosim/recon/report_recal.py:20](../../hydrosim/recon/report_recal.py#L20) `from . import model as M`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`recalibration`, `report.md`, `convention`, `crossings`, `_gray`, `np.percentile`, `ax.imshow`, `ax.set_xticks`, `ax.set_yticks`, `_wq`, `np.argsort`, `float`, `np.interp`, `np.cumsum`, `w.sum`, `write_all`, `M.scale`, `enumerate`, `np.concatenate`, `np.full`, `len`, `zip`, `np.asarray`, `depth`, `in`, `np.sqrt`, `noise.var`, `plt.imsave`, `PL.style`, `plt.subplots`, `np.linspace`, `astype`, `range`, `list`, `LineCollection`, `lc.set_array`, `lc.set_clim`, `ax.add_collection`, `fig.colorbar`, `cb.set_label`, `layer`, `cb.ax.tick_params`, `PL.scalebar`, `PL.save`, `np.random.default_rng`, `plt.cm.tab20`, `rng.integers`, `else`, `ax.plot`, `fig.subplots_adjust`, `hist`, `axvline`, `set_xlabel`, `FWHM`, `set_ylabel`, `plot`, `np.arange`, `delta_c.max`, `np.median`, `stats.exponnorm.pdf`, `stats.norm.pdf`, `fig.tight_layout`, `axhline`, `set_ylim`, `D_vis`, `np.exp`, `separation`, `legend`, `rods_json.append`, `int`, `round`, `np.round`, `tolist`, `FB.fibril_geometry`, `max`, `fibs.append`, `write_text`, `json.dumps`, `np.array`, `Modellkorrekturen`, `sum`, `nachkalibriert`, `gefittet`, `L.append`, `bchen`, `nm`, `Tiefe`, `rfe`, `Kreuzungen`, `Mischmodell`, `verschmolzen`, `Kreuzung`, `maximale`, `Breite`, `nge`, `zusammenpassen`, `Abschnitten`, `nf.max`, `fl.max`, `Tangentenkorrelation`, `Lp`, `liegend`, `Knicke`, `ttet`, `Messung`, `bernehmen`, `Netzwerksimulation`, `join`, `log`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [hydrosim/recon/report_recal.py:73](../../hydrosim/recon/report_recal.py#L73) `PL.save(fig, out / "depth_map.png")`
- [hydrosim/recon/report_recal.py:85](../../hydrosim/recon/report_recal.py#L85) `PL.save(fig, out / "fibrils.png")`
- [hydrosim/recon/report_recal.py:109](../../hydrosim/recon/report_recal.py#L109) `PL.save(fig, out / "width_and_crossings.pdf")`
- [hydrosim/recon/report_recal.py:127](../../hydrosim/recon/report_recal.py#L127) `PL.save(fig, out / "scale_and_persistence.pdf")`
- [hydrosim/recon/report_recal.py:149](../../hydrosim/recon/report_recal.py#L149) `(out / "rods.json").write_text(json.dumps({"meta": meta, "rods": rods_json}), encoding="utf-8")`
- [hydrosim/recon/report_recal.py:150](../../hydrosim/recon/report_recal.py#L150) `(out / "fibrils.json").write_text(json.dumps({"meta": meta, "fibrils": fibs}), encoding="utf-8")`
- [hydrosim/recon/report_recal.py:250](../../hydrosim/recon/report_recal.py#L250) `(out / "report.md").write_text("\n".join(L), encoding="utf-8")`

## hydrosim/recon/report_text.py

- Modul: `hydrosim.recon.report_text`; 240 Textzeilen.
- Ziel: `src/hydrosim/recon/report_text.py`.
- Einstieg: Kein __main__-Guard erkannt; Bibliothek/Test/Hilfsmodul.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel; primär physischer src-Umzug, relative Importe und Serialisierung prüfen. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Fixed text blocks of report.md (German, language of the user); numbers come from report.py.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [hydrosim/recon/report_text.py:140](../../hydrosim/recon/report_text.py#L140) — `def determinability(results, scale, law):` (bis Zeile 146).

Importe (deklarierte, Verwendung nicht garantiert):

- [hydrosim/recon/report_text.py:2](../../hydrosim/recon/report_text.py#L2) `from __future__ import annotations`
- [hydrosim/recon/report_text.py:4](../../hydrosim/recon/report_text.py#L4) `from .. import config as C`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`report.md`, `bchen`, `Ausschnitte`, `bchenenden`, `Original`, `z`, `Knoten`, `Bildentstehung`, `exp`, `A`, `mit`, `sigmoid`, `ab`, `max`, `Querprofil`, `Projektionsdicke`, `Profil`, `hung`, `nm`, `Form`, `Tiefe`, `unter`, `counts`, `Strich`, `Zylinder`, `klein`, `Mittellinie`, `nge`, `Abstand`, `verglichen`, `nicht`, `Kreuzungen`, `Kette`, `ein`, `BFGS`, `Starts`, `Helligkeit`, `Schritt`, `Hessian`, `Profilterms`, `Eichrichtung`, `Likelihoods`, `Kovarianz`, `vorab`, `Renderer`, `Startwerten`, `R4`, `determinability`, `join`, `unc.get`, `systematisch`, `Ausschnitts`, `berein`, `Bereiche`, `bertrag`, `exponentielle`, `Kippserienpaar`, `Nebenbedingung`, `Nachbarstrukturen`, `segmentieren`, `freigeben`, `Breite`, `s`, `Helligkeitsbereich`, `eichen`, `lin`, `nachsegmentieren`, `XY`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

Kein Ausdruck durch Suchmuster erkannt; kein Nachweis von Nebenwirkungsfreiheit.

## hydrosim/recon/scale.py

- Modul: `hydrosim.recon.scale`; 92 Textzeilen.
- Ziel: `src/hydrosim/recon/scale.py`.
- Einstieg: Kein __main__-Guard erkannt; Bibliothek/Test/Hilfsmodul.
- Testbezüge (lexikalische Kandidaten): tests/test_validation.py:476
- Migration: Mittel; primär physischer src-Umzug, relative Importe und Serialisierung prüfen. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Depth scale (visible depth D) from the crossings of the fibrils.

Brightness and width fix the depth only up to a scale (exact symmetry, iteration 1). Crossings carry
a length: where one fibril passes over another, their axes are at least one fibril thickness d
apart, unless the two are fused. Model for the depth difference at a crossing, measured in the
frame of the fit (scale D_fit) as Delta = |z_a - z_b|:
  true separation T = 0                 with probability f   (fused / merged crossing)
                    = d + G, G ~ Exp(g) otherwise            (free crossing, gap G >= 0)
  Delta = | T / c + e |,  e ~ N(0, s_i^2)                     (c = D_true / D_fit, s_i measurement sd)
T / c + e is exponentially modified Gaussian (closed form); the absolute value folds it at 0.
Maximum likelihood over (c, f, g); profile likelihood of c gives the interval.
Then D_true = c D_fit and every depth scales with c.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [hydrosim/recon/scale.py:21](../../hydrosim/recon/scale.py#L21) — `def _pdf(delta, c, f, g, d, s):` (bis Zeile 30).
- [hydrosim/recon/scale.py:31](../../hydrosim/recon/scale.py#L31) — `def nll(theta, delta, s, d):` (bis Zeile 36).
- [hydrosim/recon/scale.py:37](../../hydrosim/recon/scale.py#L37) — `def fit(delta, s, d, c0=1.0):` (bis Zeile 62).
- [hydrosim/recon/scale.py:51](../../hydrosim/recon/scale.py#L51) — `def prof(logc):` (bis Zeile 54).
- [hydrosim/recon/scale.py:63](../../hydrosim/recon/scale.py#L63) — `def x_crossings(rods, knots, min_arm_nm=5.0, tol_px=0.5):` (bis Zeile 92).

Importe (deklarierte, Verwendung nicht garantiert):

- [hydrosim/recon/scale.py:15](../../hydrosim/recon/scale.py#L15) `from __future__ import annotations`
- [hydrosim/recon/scale.py:17](../../hydrosim/recon/scale.py#L17) `import numpy as np`
- [hydrosim/recon/scale.py:18](../../hydrosim/recon/scale.py#L18) `from scipy import optimize, stats`
- [hydrosim/recon/scale.py:66](../../hydrosim/recon/scale.py#L66) `from scipy.spatial import cKDTree`
- [hydrosim/recon/scale.py:67](../../hydrosim/recon/scale.py#L67) `from .. import config as C`
- [hydrosim/recon/scale.py:68](../../hydrosim/recon/scale.py#L68) `from .data import spline_basis`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`scale`, `fit`, `f`, `Exp`, `otherwise`, `N`, `Gaussian`, `over`, `_pdf`, `crossing`, `stats.norm.pdf`, `stats.exponnorm.pdf`, `nll`, `np.exp`, `np.sum`, `np.log`, `np.maximum`, `of`, `np.asarray`, `np.broadcast_to`, `np.shape`, `in`, `np.array`, `optimize.minimize`, `float`, `prof`, `np.linspace`, `inside.min`, `inside.max`, `len`, `else`, `int`, `x_crossings`, `sides`, `enumerate`, `pts.append`, `own.append`, `np.full`, `sl.append`, `np.arange`, `np.vstack`, `np.concatenate`, `cKDTree`, `query_pairs`, `min`, `max`, `spline_basis`, `tolist`, `list`, `out.values`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

Kein Ausdruck durch Suchmuster erkannt; kein Nachweis von Nebenwirkungsfreiheit.

## hydrosim/recon/score.py

- Modul: `hydrosim.recon.score`; 93 Textzeilen.
- Ziel: `src/hydrosim/recon/score.py`.
- Einstieg: Kein __main__-Guard erkannt; Bibliothek/Test/Hilfsmodul.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel; primär physischer src-Umzug, relative Importe und Serialisierung prüfen. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Score of a rendered crop against the measured crop.

  S = (chi2_profile + 2 prior) / N_bins  +  W_NCC (1 - NCC)  +  W_GRAD (1 - G)

1. Perpendicular profiles (main term). Pixels near each rod are binned by arc length
   (RECON_PROFILE_BIN_S_NM, long enough to average the beading of the fibrils) and by
   signed distance to the axis (1 px). Measured and simulated bin means are compared with
   the detector noise of the bin mean: chi2 = sum (o - m)^2 / var(o). This compares
   brightness, width and shape of the cross-profile along the rod, which is exactly where
   the depth information sits (darker and broader = deeper), and ignores everything that
   is not near a segmented rod. chi2 / N = 1 for a perfect model with pure detector noise.
2. NCC on Gaussian-smoothed images (RECON_SMOOTH_PX) within the score window: global
   agreement of the pattern, insensitive to offset and gain, noise suppressed.
3. Gradient similarity G = sum g_o . g_m / sum |g_o| |g_m| (Sobel on the smoothed images):
   edges, ends and crossings (which rod is on top) in the right place and direction.
4. Prior: worm-like chain, (Lp / 2) int z''(s)^2 ds per rod, the negative log density of
   the bending of a chain with persistence length Lp (small slopes).
Weights fixed before the fit (config, PROPOSED). For the fit and for the uncertainties the
crops enter with weight N_bins / 2 (pseudo log-likelihood F = sum_c N_c S_c / 2, so the
profile term is a proper Gaussian log-likelihood).
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [hydrosim/recon/score.py:36](../../hydrosim/recon/score.py#L36) — `def _gauss_kernel(sigma):` (bis Zeile 44).
- [hydrosim/recon/score.py:45](../../hydrosim/recon/score.py#L45) — `def smooth(img, sigma=C.RECON_SMOOTH_PX):` (bis Zeile 52).
- [hydrosim/recon/score.py:53](../../hydrosim/recon/score.py#L53) — `def sobel(img):` (bis Zeile 60).
- [hydrosim/recon/score.py:61](../../hydrosim/recon/score.py#L61) — `def profile_means(ct: CropTensors, sim):` (bis Zeile 66).
- [hydrosim/recon/score.py:67](../../hydrosim/recon/score.py#L67) — `def prior(ct: CropTensors, scene, lp=C.RECON_PRIOR_LP_NM):` (bis Zeile 71).
- [hydrosim/recon/score.py:72](../../hydrosim/recon/score.py#L72) — `def components(ct: CropTensors, sim, scene):` (bis Zeile 90).
- [hydrosim/recon/score.py:91](../../hydrosim/recon/score.py#L91) — `def as_floats(comp):` (bis Zeile 93).

Importe (deklarierte, Verwendung nicht garantiert):

- [hydrosim/recon/score.py:23](../../hydrosim/recon/score.py#L23) `from __future__ import annotations`
- [hydrosim/recon/score.py:25](../../hydrosim/recon/score.py#L25) `import math`
- [hydrosim/recon/score.py:27](../../hydrosim/recon/score.py#L27) `import torch`
- [hydrosim/recon/score.py:28](../../hydrosim/recon/score.py#L28) `import torch.nn.functional as F`
- [hydrosim/recon/score.py:30](../../hydrosim/recon/score.py#L30) `from .. import config as C`
- [hydrosim/recon/score.py:31](../../hydrosim/recon/score.py#L31) `from .renderer import DEVICE, DT, CropTensors`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`W_NCC`, `W_GRAD`, `profiles`, `length`, `axis`, `sum`, `var`, `sits`, `images`, `crossings`, `Lp`, `fit`, `_gauss_kernel`, `int`, `math.ceil`, `torch.arange`, `torch.exp`, `k.sum`, `smooth`, `F.conv2d`, `F.pad`, `k.view`, `sobel`, `torch.tensor`, `kx.view`, `kx.t`, `contiguous`, `view`, `profile_means`, `sim.reshape`, `torch.zeros`, `index_add_`, `prior`, `components`, `ct.window.reshape`, `ct.obs.reshape`, `o.mean`, `s.mean`, `torch.sqrt`, `as_floats`, `float`, `v.detach`, `torch.is_tensor`, `comp.items`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

Kein Ausdruck durch Suchmuster erkannt; kein Nachweis von Nebenwirkungsfreiheit.

## hydrosim/recon/synthetic.py

- Modul: `hydrosim.recon.synthetic`; 123 Textzeilen.
- Ziel: `src/hydrosim/recon/synthetic.py`.
- Einstieg: Kein __main__-Guard erkannt; Bibliothek/Test/Hilfsmodul.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel; primär physischer src-Umzug, relative Importe und Serialisierung prüfen. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Synthetic SEM image of a generated 3D network with the calibrated rod renderer (whole-image model):
the forward model of the reconstruction, used to test the reconstruction against a known truth and to
compare generated networks with the measured images.

1. The periodic network (network.py) is cut at height z0; the beam looks along -z, the depth below
   the top fibril layer is depth = z0 - z.
2. Every fibril piece with 0 <= depth <= D_vis inside the field of view (periodic images in x, y) is a
   rod: projected centre line (px) and true depth along it.
3. The depth is mapped into the frame of the renderer fit (lin law, D_fit = RECON_FIT_DEPTH_NM):
   z_fit = z_top + depth / c, with c and z_top of a reference image (summary of the batch), so that
   the synthetic image has the brightness-depth relation measured there. Knots of every rod are the
   least-squares spline fit of that depth profile.
4. Rendered with renderer_sparse.render (visibility limit, per-rod widths, background constant), detector noise
   var = a + b I of the reference, clipped at 0.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [hydrosim/recon/synthetic.py:28](../../hydrosim/recon/synthetic.py#L28) — `def network_pieces(net: Network, z0, D_vis, fov_nm, step=0.5, margin_nm=None, kinds=("fibril", "end")):` (bis Zeile 56).
- [hydrosim/recon/synthetic.py:57](../../hydrosim/recon/synthetic.py#L57) — `def rods_from_pieces(pieces, shape, pixel_nm, min_len_px=4.0):` (bis Zeile 75).
- [hydrosim/recon/synthetic.py:76](../../hydrosim/recon/synthetic.py#L76) — `def render_image(rods, truth, shape, noise, g, c, z_top, bg, eta=None, seed=0):` (bis Zeile 92).
- [hydrosim/recon/synthetic.py:93](../../hydrosim/recon/synthetic.py#L93) — `def scene(net: Network, ref_name, seed, D_vis=None, z0=None):` (bis Zeile 123).

Importe (deklarierte, Verwendung nicht garantiert):

- [hydrosim/recon/synthetic.py:17](../../hydrosim/recon/synthetic.py#L17) `from __future__ import annotations`
- [hydrosim/recon/synthetic.py:19](../../hydrosim/recon/synthetic.py#L19) `import numpy as np`
- [hydrosim/recon/synthetic.py:20](../../hydrosim/recon/synthetic.py#L20) `import torch`
- [hydrosim/recon/synthetic.py:22](../../hydrosim/recon/synthetic.py#L22) `from .. import config as C`
- [hydrosim/recon/synthetic.py:23](../../hydrosim/recon/synthetic.py#L23) `from ..network import Network, resample, wrap`
- [hydrosim/recon/synthetic.py:24](../../hydrosim/recon/synthetic.py#L24) `from . import data`
- [hydrosim/recon/synthetic.py:25](../../hydrosim/recon/synthetic.py#L25) `import hydrosim.recon.backend_full as B`
- [hydrosim/recon/synthetic.py:78](../../hydrosim/recon/synthetic.py#L78) `from hydrosim.recon import renderer_sparse as SP`
- [hydrosim/recon/synthetic.py:99](../../hydrosim/recon/synthetic.py#L99) `import json`
- [hydrosim/recon/synthetic.py:100](../../hydrosim/recon/synthetic.py#L100) `import pickle`
- [hydrosim/recon/synthetic.py:101](../../hydrosim/recon/synthetic.py#L101) `from .renderer import Noise`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`renderer`, `network`, `view`, `line`, `fit`, `image`, `renderer_sparse.render`, `network_pieces`, `as`, `xy_nm`, `depth_nm`, `bridges`, `zip`, `resample`, `np.floor`, `np.arange`, `int`, `np.ceil`, `ok.any`, `np.nonzero`, `np.diff`, `np.split`, `len`, `pieces.append`, `np.column_stack`, `rods_from_pieces`, `objects`, `np.hypot`, `seg.sum`, `np.concatenate`, `data.build_rod`, `np.cumsum`, `data.spline_basis`, `np.clip`, `np.linalg.lstsq`, `rods.append`, `truth.append`, `render_image`, `SP.SparseImage`, `np.zeros`, `torch.zeros`, `enumerate`, `torch.as_tensor`, `torch.full`, `float`, `torch.tensor`, `g.items`, `torch.no_grad`, `SP.render`, `cpu`, `numpy`, `np.random.default_rng`, `np.maximum`, `rng.normal`, `np.sqrt`, `noise.var`, `scene`, `ref_name`, `D_vis`, `z0`, `json.loads`, `read_text`, `pickle.load`, `open`, `Noise`, `max`, `tuple`, `reference`, `rng.choice`, `np.median`, `list`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [hydrosim/recon/synthetic.py:103](../../hydrosim/recon/synthetic.py#L103) `s = json.loads((ref / "summary.json").read_text(encoding="utf-8"))`
- [hydrosim/recon/synthetic.py:104](../../hydrosim/recon/synthetic.py#L104) `refit = pickle.load(open(ref / "cache" / "refit.pkl", "rb"))`
- [hydrosim/recon/synthetic.py:105](../../hydrosim/recon/synthetic.py#L105) `a, b = pickle.load(open(ref / "cache" / "noise.pkl", "rb"))`

## hydrosim/recon/tiles.py

- Modul: `hydrosim.recon.tiles`; 122 Textzeilen.
- Ziel: `src/hydrosim/recon/tiles.py`.
- Einstieg: Kein __main__-Guard erkannt; Bibliothek/Test/Hilfsmodul.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel; primär physischer src-Umzug, relative Importe und Serialisierung prüfen. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Tiled fit of the whole image: the image is cut into tiles that are fitted independently and in
parallel (CPU processes), which is possible because a rod only touches pixels within
RECON_FULL_ENTRY_NM of its centre line.

Per tile: the rods whose centre-line midpoint lies in the tile are free; every other rod that
reaches into the tile plus a halo of RECON_FULL_TILE_HALO_PX is rendered with its current z
(fixed). The score counts only profile bins and window pixels inside the tile itself, the halo
only provides the correct surroundings. The rods keep their global geometry (same knots as in the
global fit); only their pixel entries are cut to the tile region. Each tile has its own smooth
background grid. Sweeps run as Jacobi iterations (all tiles from the previous state); a final
short global polishing step (all rods, global background) removes the tile seams.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [hydrosim/recon/tiles.py:28](../../hydrosim/recon/tiles.py#L28) — `def assign(rods, shape, tile_px):` (bis Zeile 36).
- [hydrosim/recon/tiles.py:37](../../hydrosim/recon/tiles.py#L37) — `def _cut_rod(r, y0, y1, x0, x1, w_full):` (bis Zeile 47).
- [hydrosim/recon/tiles.py:48](../../hydrosim/recon/tiles.py#L48) — `def tile_jobs(image, rods, knots, bg_field, tile_px, halo_px):` (bis Zeile 73).
- [hydrosim/recon/tiles.py:74](../../hydrosim/recon/tiles.py#L74) — `def _run_tile(job, spec, g_nat, noise_ab, max_iter, threads, device="cpu"):` (bis Zeile 92).
- [hydrosim/recon/tiles.py:93](../../hydrosim/recon/tiles.py#L93) — `def tiled_fit(image, rods, noise, spec, g_nat, knots, bg_field, tile_px=None, halo_px=None, sweeps=None,` (bis Zeile 122).

Importe (deklarierte, Verwendung nicht garantiert):

- [hydrosim/recon/tiles.py:14](../../hydrosim/recon/tiles.py#L14) `from __future__ import annotations`
- [hydrosim/recon/tiles.py:16](../../hydrosim/recon/tiles.py#L16) `import os`
- [hydrosim/recon/tiles.py:17](../../hydrosim/recon/tiles.py#L17) `import time`
- [hydrosim/recon/tiles.py:18](../../hydrosim/recon/tiles.py#L18) `from concurrent.futures import ProcessPoolExecutor`
- [hydrosim/recon/tiles.py:19](../../hydrosim/recon/tiles.py#L19) `from dataclasses import replace`
- [hydrosim/recon/tiles.py:21](../../hydrosim/recon/tiles.py#L21) `import numpy as np`
- [hydrosim/recon/tiles.py:23](../../hydrosim/recon/tiles.py#L23) `from .. import config as C`
- [hydrosim/recon/tiles.py:24](../../hydrosim/recon/tiles.py#L24) `import hydrosim.recon.backend_full as B`
- [hydrosim/recon/tiles.py:25](../../hydrosim/recon/tiles.py#L25) `import hydrosim.recon.z_placement as ZP`
- [hydrosim/recon/tiles.py:75](../../hydrosim/recon/tiles.py#L75) `import torch`
- [hydrosim/recon/tiles.py:78](../../hydrosim/recon/tiles.py#L78) `from hydrosim.recon import renderer_sparse as SP`
- [hydrosim/recon/tiles.py:79](../../hydrosim/recon/tiles.py#L79) `from .renderer import Noise`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`parallel`, `z`, `geometry`, `iterations`, `step`, `assign`, `int`, `np.ceil`, `np.array`, `len`, `np.clip`, `astype`, `_cut_rod`, `keep.any`, `replace`, `tile_jobs`, `range`, `np.nonzero`, `divmod`, `max`, `min`, `enumerate`, `idx.append`, `cut.append`, `np.asarray`, `np.zeros`, `jobs.append`, `np.isin`, `_run_tile`, `torch.set_num_threads`, `SP.SparseImage`, `Noise`, `np.linspace`, `round`, `torch.as_tensor`, `np.ix_`, `torch.tensor`, `g_nat.items`, `ZP.FullFit`, `time.time`, `fit.optimise`, `fit.knots.cpu`, `numpy`, `tiled_fit`, `knots`, `os.cpu_count`, `knots.copy`, `ProcessPoolExecutor`, `ex.submit`, `f.result`, `times.append`, `np.abs`, `log`, `tiles`, `np.median`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

Kein Ausdruck durch Suchmuster erkannt; kein Nachweis von Nebenwirkungsfreiheit.

## hydrosim/recon/truthcheck.py

- Modul: `hydrosim.recon.truthcheck`; 58 Textzeilen.
- Ziel: `src/hydrosim/recon/truthcheck.py`.
- Einstieg: Kein __main__-Guard erkannt; Bibliothek/Test/Hilfsmodul.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel; primär physischer src-Umzug, relative Importe und Serialisierung prüfen. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Comparison of a reconstruction of a synthetic image (synthetic.py) with its known truth: depth error of
the matched centre-line points, estimated vs true visible depth, persistence length measured by the same
estimator on the true visible fibril pieces and on the reconstruction.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [hydrosim/recon/truthcheck.py:18](../../hydrosim/recon/truthcheck.py#L18) — `def compare(out_dir, match_px=2.0):` (bis Zeile 58).
- [hydrosim/recon/truthcheck.py:43](../../hydrosim/recon/truthcheck.py#L43) — `def lp(curves_xyz, dims):` (bis Zeile 46).

Importe (deklarierte, Verwendung nicht garantiert):

- [hydrosim/recon/truthcheck.py:6](../../hydrosim/recon/truthcheck.py#L6) `from __future__ import annotations`
- [hydrosim/recon/truthcheck.py:8](../../hydrosim/recon/truthcheck.py#L8) `import pickle`
- [hydrosim/recon/truthcheck.py:10](../../hydrosim/recon/truthcheck.py#L10) `import numpy as np`
- [hydrosim/recon/truthcheck.py:11](../../hydrosim/recon/truthcheck.py#L11) `from scipy.spatial import cKDTree`
- [hydrosim/recon/truthcheck.py:13](../../hydrosim/recon/truthcheck.py#L13) `from .. import config as C`
- [hydrosim/recon/truthcheck.py:14](../../hydrosim/recon/truthcheck.py#L14) `from . import fibrils as FB`
- [hydrosim/recon/truthcheck.py:15](../../hydrosim/recon/truthcheck.py#L15) `from .report_batch import rod_depth_lines`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`image`, `compare`, `pickle.load`, `open`, `rod_depth_lines`, `np.vstack`, `np.concatenate`, `cKDTree`, `np.zeros`, `len`, `tree.query`, `rec_d.append`, `true_d.append`, `query`, `float`, `np.mean`, `np.any`, `range`, `int`, `np.polyfit`, `lp`, `FB.resample_3d`, `FB.persistence`, `np.column_stack`, `np.median`, `np.abs`, `np.sqrt`, `np.corrcoef`, `get`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [hydrosim/recon/truthcheck.py:19](../../hydrosim/recon/truthcheck.py#L19) `tr = pickle.load(open(out_dir / "truth.pkl", "rb"))`

## hydrosim/recon/uncertainty.py

- Modul: `hydrosim.recon.uncertainty`; 175 Textzeilen.
- Ziel: `src/hydrosim/recon/uncertainty.py`.
- Einstieg: Kein __main__-Guard erkannt; Bibliothek/Test/Hilfsmodul.
- Testbezüge (lexikalische Kandidaten): tests/test_architecture.py:35
- Migration: Mittel; primär physischer src-Umzug, relative Importe und Serialisierung prüfen. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Crop-fit uncertainty: Hessian/Laplace, depth profiles, profile likelihood and renderer draws.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [hydrosim/recon/uncertainty.py:11](../../hydrosim/recon/uncertainty.py#L11) — `def flat_all(fit):` (bis Zeile 15).
- [hydrosim/recon/uncertainty.py:16](../../hydrosim/recon/uncertainty.py#L16) — `def hessian(fit):` (bis Zeile 27).
- [hydrosim/recon/uncertainty.py:20](../../hydrosim/recon/uncertainty.py#L20) — `def fun(x):` (bis Zeile 23).
- [hydrosim/recon/uncertainty.py:28](../../hydrosim/recon/uncertainty.py#L28) — `def laplace(fit, scene_only=False):` (bis Zeile 67).
- [hydrosim/recon/uncertainty.py:68](../../hydrosim/recon/uncertainty.py#L68) — `def global_uncertainty(fit, lap):` (bis Zeile 79).
- [hydrosim/recon/uncertainty.py:80](../../hydrosim/recon/uncertainty.py#L80) — `def z_lines(fit, cov=None, offset=0):` (bis Zeile 104).
- [hydrosim/recon/uncertainty.py:105](../../hydrosim/recon/uncertainty.py#L105) — `def profile_global(fit, name, values, log=print):` (bis Zeile 126).
- [hydrosim/recon/uncertainty.py:127](../../hydrosim/recon/uncertainty.py#L127) — `def rod_mean_depth(fit, scenes, crop_pos, rod_k):` (bis Zeile 133).
- [hydrosim/recon/uncertainty.py:134](../../hydrosim/recon/uncertainty.py#L134) — `def profile_rod_offset(fit, crop_pos, rod_k, shifts, stiff_nm=0.02):` (bis Zeile 163).
- [hydrosim/recon/uncertainty.py:151](../../hydrosim/recon/uncertainty.py#L151) — `def fun(x):` (bis Zeile 155).
- [hydrosim/recon/uncertainty.py:164](../../hydrosim/recon/uncertainty.py#L164) — `def renderer_draws(spec, gu, cov_u, ct, n=C.RECON_RENDERER_SAMPLES, seed=0):` (bis Zeile 175).

Importe (deklarierte, Verwendung nicht garantiert):

- [hydrosim/recon/uncertainty.py:2](../../hydrosim/recon/uncertainty.py#L2) `from __future__ import annotations`
- [hydrosim/recon/uncertainty.py:3](../../hydrosim/recon/uncertainty.py#L3) `import numpy as np`
- [hydrosim/recon/uncertainty.py:4](../../hydrosim/recon/uncertainty.py#L4) `import torch`
- [hydrosim/recon/uncertainty.py:5](../../hydrosim/recon/uncertainty.py#L5) `from .. import config as C`
- [hydrosim/recon/uncertainty.py:6](../../hydrosim/recon/uncertainty.py#L6) `from . import model as M`
- [hydrosim/recon/uncertainty.py:7](../../hydrosim/recon/uncertainty.py#L7) `from .renderer import DEVICE, DT`
- [hydrosim/recon/uncertainty.py:8](../../hydrosim/recon/uncertainty.py#L8) `from .optimize import natural_numpy, lbfgs, fit_test`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`flat_all`, `torch.ones`, `fit.n_global`, `fit.pack`, `hessian`, `parameters`, `fun`, `fit.unpack`, `fit.objective`, `torch.autograd.functional.hessian`, `H.detach`, `laplace`, `direction`, `term`, `fixed`, `H.clone`, `x0.numel`, `list`, `np.zeros`, `enumerate`, `zip`, `range`, `int`, `sum`, `labels.append`, `H.cpu`, `numpy`, `np.linalg.norm`, `np.eye`, `np.outer`, `np.linalg.eigh`, `max`, `abs`, `np.where`, `fit.evaluate`, `x0.cpu`, `global_uncertainty`, `M.natural_jacobian`, `cpu`, `natural_numpy`, `np.sqrt`, `np.clip`, `np.diag`, `float`, `z_lines`, `z`, `np.einsum`, `r.basis_line.mean`, `z.mean`, `rods.append`, `out.append`, `profile_global`, `index`, `fit.gu.clone`, `s.clone`, `base_gu.clone`, `M.unconstrained`, `np.ones`, `fit.z_step`, `fit.joint_step`, `log`, `join`, `np.asarray`, `rod_mean_depth`, `reference`, `ct.z_line`, `fit.z_ref`, `profile_rod_offset`, `at`, `parameter`, `torch.no_grad`, `fit.normalise_gauge`, `lbfgs`, `renderer_draws`, `np.random.default_rng`, `np.linalg.cholesky`, `len`, `torch.as_tensor`, `rng.normal`, `fit_test`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

Kein Ausdruck durch Suchmuster erkannt; kein Nachweis von Nebenwirkungsfreiheit.

## hydrosim/recon/z_placement.py

- Modul: `hydrosim.recon.z_placement`; 180 Textzeilen.
- Ziel: `src/hydrosim/recon/z_placement.py`.
- Einstieg: Kein __main__-Guard erkannt; Bibliothek/Test/Hilfsmodul.
- Testbezüge (lexikalische Kandidaten): tests/test_architecture.py:35, tests/test_architecture.py:74, tests/test_validation.py:23
- Migration: Mittel; primär physischer src-Umzug, relative Importe und Serialisierung prüfen. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Whole-image depth/background fit, optional renderer calibration and conditional covariance.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [hydrosim/recon/z_placement.py:11](../../hydrosim/recon/z_placement.py#L11) — `class FullFit:` (bis Zeile 123).
- [hydrosim/recon/z_placement.py:16](../../hydrosim/recon/z_placement.py#L16) — `def __init__(self, si, spec, g, knots, bg_grid, eta=None, fit_eta=False, gu=None, fit_globals=False,` (bis Zeile 28).
- [hydrosim/recon/z_placement.py:29](../../hydrosim/recon/z_placement.py#L29) — `def pack(self):` (bis Zeile 40).
- [hydrosim/recon/z_placement.py:41](../../hydrosim/recon/z_placement.py#L41) — `def unpack(self, x):` (bis Zeile 59).
- [hydrosim/recon/z_placement.py:60](../../hydrosim/recon/z_placement.py#L60) — `def renderer(self, gu):` (bis Zeile 65).
- [hydrosim/recon/z_placement.py:66](../../hydrosim/recon/z_placement.py#L66) — `def objective(self, x, detail=False):` (bis Zeile 76).
- [hydrosim/recon/z_placement.py:77](../../hydrosim/recon/z_placement.py#L77) — `def optimise(self, max_iter=2000, log=print):` (bis Zeile 110).
- [hydrosim/recon/z_placement.py:84](../../hydrosim/recon/z_placement.py#L84) — `def closure():` (bis Zeile 98).
- [hydrosim/recon/z_placement.py:111](../../hydrosim/recon/z_placement.py#L111) — `def evaluate(self):` (bis Zeile 115).
- [hydrosim/recon/z_placement.py:116](../../hydrosim/recon/z_placement.py#L116) — `def hvp(self, v):` (bis Zeile 123).
- [hydrosim/recon/z_placement.py:124](../../hydrosim/recon/z_placement.py#L124) — `def block_covariance(fit: FullFit, groups, log=print):` (bis Zeile 161).
- [hydrosim/recon/z_placement.py:162](../../hydrosim/recon/z_placement.py#L162) — `def colour_groups(rods, shape, reach_nm=10.0):` (bis Zeile 180).

Importe (deklarierte, Verwendung nicht garantiert):

- [hydrosim/recon/z_placement.py:2](../../hydrosim/recon/z_placement.py#L2) `from __future__ import annotations`
- [hydrosim/recon/z_placement.py:3](../../hydrosim/recon/z_placement.py#L3) `import numpy as np`
- [hydrosim/recon/z_placement.py:4](../../hydrosim/recon/z_placement.py#L4) `import torch`
- [hydrosim/recon/z_placement.py:5](../../hydrosim/recon/z_placement.py#L5) `from .. import config as C`
- [hydrosim/recon/z_placement.py:6](../../hydrosim/recon/z_placement.py#L6) `from . import model as M`
- [hydrosim/recon/z_placement.py:7](../../hydrosim/recon/z_placement.py#L7) `import hydrosim.recon.backend_full as B`
- [hydrosim/recon/z_placement.py:8](../../hydrosim/recon/z_placement.py#L8) `from .renderer_sparse import render, components, smooth`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`Optional`, `eta`, `gu`, `limit`, `__init__`, `given`, `torch.zeros`, `smooth`, `si.obs.reshape`, `torch.as_tensor`, `pack`, `parts.append`, `self.bg.reshape`, `torch.cat`, `detach`, `clone`, `unpack`, `len`, `int`, `self.opt_mask.sum`, `self.knots.detach`, `masked_scatter`, `self.free.sum`, `self.eta.detach`, `reshape`, `renderer`, `M.natural`, `dict`, `objective`, `self.unpack`, `self.renderer`, `render`, `components`, `sum`, `return`, `optimise`, `self.pack`, `requires_grad_`, `torch.optim.LBFGS`, `float`, `x0.detach`, `closure`, `opt.zero_grad`, `self.objective`, `torch.isfinite`, `torch.tensor`, `x0.sum`, `f.backward`, `all`, `torch.nan_to_num`, `f.item`, `opt.step`, `log`, `knots.detach`, `bg.detach`, `eta.detach`, `gu.detach`, `self.evaluate`, `evaluate`, `torch.no_grad`, `torch.is_tensor`, `v.numel`, `c.items`, `hvp`, `torch.autograd.grad`, `hv.detach`, `block_covariance`, `si.mask.cpu`, `numpy`, `mask.sum`, `np.ones`, `np.arange`, `fit.pack`, `numel`, `np.zeros`, `enumerate`, `range`, `fit.hvp`, `cpu`, `fit.evaluate`, `max`, `np.zeros_like`, `np.ix_`, `np.linalg.eigh`, `np.where`, `abs`, `colour_groups`, `cores`, `set`, `np.abs`, `owner.get`, `add`, `owner.setdefault`, `append`, `np.argsort`, `list`, `np.nonzero`, `colour.max`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

Kein Ausdruck durch Suchmuster erkannt; kein Nachweis von Nebenwirkungsfreiheit.

## hydrosim/recon/__init__.py

- Modul: `hydrosim.recon.__init__`; 2 Textzeilen.
- Ziel: `src/hydrosim/recon/__init__.py`.
- Einstieg: Kein __main__-Guard erkannt; Bibliothek/Test/Hilfsmodul.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel; primär physischer src-Umzug, relative Importe und Serialisierung prüfen. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
SEM reconstruction: actual initialization, rendering, depth-fit and uncertainty modules; see README.md.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

Keine erkannt.

Importe (deklarierte, Verwendung nicht garantiert):

Keine erkannt.

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):



Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

Kein Ausdruck durch Suchmuster erkannt; kein Nachweis von Nebenwirkungsfreiheit.

## hydrosim/reference.py

- Modul: `hydrosim.reference`; 120 Textzeilen.
- Ziel: `src/hydrosim/reference.py`.
- Einstieg: Kein __main__-Guard erkannt; Bibliothek/Test/Hilfsmodul.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel; primär physischer src-Umzug, relative Importe und Serialisierung prüfen. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Measured reference: HyPoPy run Porenanalyse_Auswertungsbilder_20261008_205336 (chosen by
the user, 2026-10-12). Raw SEM TIFFs are read-only. Selection (decided by user, 2026-10-12):
group CPT, 20 mg/mL, pixel size 0.770833 nm, HyPoPy QC "ok". Every row of the run that is
not used is written to the exclusion log with the reason.

For every selected image this module recomputes, with HyPoPy's own functions and the
thresholds and preprocessing stored in the run, the same measures as for the simulated
images (hypopy_bridge.hypopy_metrics), and measures the detector appearance used to
calibrate the SEM model: intensity percentiles, autocorrelation, and the noise variance
as a function of brightness.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [hydrosim/reference.py:25](../../hydrosim/reference.py#L25) — `def find_raw(name: str) -> Path:` (bis Zeile 34).
- [hydrosim/reference.py:35](../../hydrosim/reference.py#L35) — `def select_reference():` (bis Zeile 53).
- [hydrosim/reference.py:54](../../hydrosim/reference.py#L54) — `def acf(image, max_lag=40):` (bis Zeile 61).
- [hydrosim/reference.py:62](../../hydrosim/reference.py#L62) — `def noise_model(image, n_bins=24):` (bis Zeile 79).
- [hydrosim/reference.py:80](../../hydrosim/reference.py#L80) — `def appearance_stats(image):` (bis Zeile 89).
- [hydrosim/reference.py:90](../../hydrosim/reference.py#L90) — `def analyse_reference(verbose=True):` (bis Zeile 117).
- [hydrosim/reference.py:118](../../hydrosim/reference.py#L118) — `def batch_unthresholded_prepare(path):` (bis Zeile 120).

Importe (deklarierte, Verwendung nicht garantiert):

- [hydrosim/reference.py:13](../../hydrosim/reference.py#L13) `from __future__ import annotations`
- [hydrosim/reference.py:15](../../hydrosim/reference.py#L15) `from pathlib import Path`
- [hydrosim/reference.py:17](../../hydrosim/reference.py#L17) `import numpy as np`
- [hydrosim/reference.py:18](../../hydrosim/reference.py#L18) `import pandas as pd`
- [hydrosim/reference.py:19](../../hydrosim/reference.py#L19) `from scipy import ndimage as ndi`
- [hydrosim/reference.py:21](../../hydrosim/reference.py#L21) `from . import config as C`
- [hydrosim/reference.py:22](../../hydrosim/reference.py#L22) `from . import hypopy_bridge as hb`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`Porenanalyse_Auswertungsbilder_20261008_205336`, `Selection`, `images`, `find_raw`, `root.is_dir`, `sorted`, `root.rglob`, `FileNotFoundError`, `select_reference`, `pd.read_csv`, `astype`, `str.replace`, `names.str.split`, `pd.Series`, `file.str.startswith`, `pd.to_numeric`, `np.isclose`, `copy`, `pd.DataFrame`, `len`, `sel.reset_index`, `acf`, `y`, `image.astype`, `image.mean`, `np.fft.rfft2`, `np.fft.irfft2`, `np.conj`, `float`, `noise_model`, `difference`, `var`, `ndi.gaussian_filter`, `np.quantile`, `np.linspace`, `zip`, `np.median`, `np.abs`, `xs.append`, `mean`, `vs.append`, `ns.append`, `m.sum`, `map`, `np.column_stack`, `np.ones_like`, `np.sqrt`, `np.linalg.lstsq`, `appearance_stats`, `np.percentile`, `analyse_reference`, `measures`, `sel.iterrows`, `batch_unthresholded_prepare`, `hb.batch_unthresholded.prepare_processed`, `hb.hypopy_metrics`, `acfs.append`, `app.pop`, `rows.append`, `str`, `app.items`, `print`, `run`, `np.max`, `RuntimeError`, `np.asarray`, `hb.batch_unthresholded.prepare`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

Kein Ausdruck durch Suchmuster erkannt; kein Nachweis von Nebenwirkungsfreiheit.

## hydrosim/segmentation.py

- Modul: `hydrosim.segmentation`; 100 Textzeilen.
- Ziel: `src/hydrosim/segmentation.py`.
- Einstieg: Kein __main__-Guard erkannt; Bibliothek/Test/Hilfsmodul.
- Testbezüge (lexikalische Kandidaten): tests/test_validation.py:611
- Migration: Mittel; primär physischer src-Umzug, relative Importe und Serialisierung prüfen. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Geometry-informed thresholds of the two HyPoPy categories (user, 2026-10-12): the
restrictive threshold segments the through pores (no fibril within the visible layer
THRESH_THROUGH_DEPTH_NM becomes pore); the loose threshold segments only the first fibril
layer as solid, the rest is pore (THRESH_FIRST_LAYER_DEPTH_NM). Each threshold is the one
whose HyPoPy mask (threshold + HyPoPy 3x3 cleanup, the mask HyPoPy measures) has the largest
overlap (intersection over union) with the rule mask drawn from the fibril axes.
The axes are the true ones of a synthetic image, or the reconstructed ones (recon/), which
exist for measured and synthetic images alike, so both sides can use the same rule.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [hydrosim/segmentation.py:20](../../hydrosim/segmentation.py#L20) — `def iou(a, b):` (bis Zeile 24).
- [hydrosim/segmentation.py:25](../../hydrosim/segmentation.py#L25) — `def calibrate_threshold(image, truth, n_coarse=64, n_fine=48):` (bis Zeile 40).
- [hydrosim/segmentation.py:41](../../hydrosim/segmentation.py#L41) — `def rule_mask(lines, shape, pixel_nm, radius_nm, max_depth_nm, spacing_px=0.25):` (bis Zeile 64).
- [hydrosim/segmentation.py:65](../../hydrosim/segmentation.py#L65) — `def hypopy_by_rule(image, lines, pixel_nm, radius_nm=None, through_nm=None, first_nm=None, shapes=True):` (bis Zeile 79).
- [hydrosim/segmentation.py:80](../../hydrosim/segmentation.py#L80) — `def reconstructed_rule_depths(summary):` (bis Zeile 87).
- [hydrosim/segmentation.py:88](../../hydrosim/segmentation.py#L88) — `def hypopy_by_user_rule(image, lines, pixel_nm, D_vis_nm, shapes=False):` (bis Zeile 100).

Importe (deklarierte, Verwendung nicht garantiert):

- [hydrosim/segmentation.py:11](../../hydrosim/segmentation.py#L11) `from __future__ import annotations`
- [hydrosim/segmentation.py:13](../../hydrosim/segmentation.py#L13) `import numpy as np`
- [hydrosim/segmentation.py:14](../../hydrosim/segmentation.py#L14) `from scipy.spatial import cKDTree`
- [hydrosim/segmentation.py:16](../../hydrosim/segmentation.py#L16) `from . import config as C`
- [hydrosim/segmentation.py:17](../../hydrosim/segmentation.py#L17) `from .hypopy_bridge import cleaned_mask, hypopy_metrics`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`categories`, `pores`, `pore`, `mask`, `overlap`, `ones`, `iou`, `np.count_nonzero`, `calibrate_threshold`, `Threshold`, `np.unique`, `np.quantile`, `np.linspace`, `round`, `float`, `cleaned_mask`, `np.array`, `sorted`, `int`, `np.nanargmax`, `max`, `min`, `len`, `np.nanmax`, `rule_mask`, `pixel`, `xy_px`, `depth_nm`, `spacing_px`, `np.asarray`, `np.concatenate`, `np.cumsum`, `np.hypot`, `np.diff`, `np.ceil`, `np.column_stack`, `np.interp`, `pts.append`, `np.ones`, `np.vstack`, `np.zeros`, `cKDTree`, `query`, `xx.ravel`, `yy.ravel`, `pore.ravel`, `hypopy_by_rule`, `hypopy_metrics`, `out.update`, `first.mean`, `through.mean`, `reconstructed_rule_depths`, `axes`, `fibril`, `depth`, `summary.get`, `hypopy_by_user_rule`, `thresholds`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

Kein Ausdruck durch Suchmuster erkannt; kein Nachweis von Nebenwirkungsfreiheit.

## hydrosim/sem.py

- Modul: `hydrosim.sem`; 162 Textzeilen.
- Ziel: `src/hydrosim/sem.py`.
- Einstieg: Kein __main__-Guard erkannt; Bibliothek/Test/Hilfsmodul.
- Testbezüge (lexikalische Kandidaten): tests/test_validation.py:18
- Migration: Mittel; primär physischer src-Umzug, relative Importe und Serialisierung prüfen. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Simulated SEM image of a cross-section through the network (CPT sample, 350k x class).

Geometry. The block is cut at height z0; everything above z0 is removed. The beam looks
along -z. For every pixel (orthographic ray through the pixel centre) the first solid
surface below the cut is found exactly from the sphere union of the network:
  sphere chord at the ray  [zc - w, zc + w],  w = sqrt(r^2 - rho^2)
  chord entirely below z0  -> surface hit at depth z0 - (zc + w), normal tilt cos = w / r
  chord crossing z0        -> the fibril is cut: flat cut face at depth 0, cos = 1
  chord entirely above z0  -> removed by the cut
Nearer fibrils hide deeper ones (overlap), because only the first hit counts.

Signal (secondary electrons). Brightness falls with depth and is exactly zero below the
visible depth (decided by user, 2026-10-12: 33 nm, three fibril layers; nothing deeper
carries any brightness information):
  S = (1 - depth / D_vis)^gamma * min(1 / cos(tilt), SEC_MAX)       for depth < D_vis
  S = 0                                                              otherwise
The 1 / cos term is the topographic edge contrast of SE imaging (Reimer, Scanning
Electron Microscopy, 1998, ch. 4): flanks seen at glancing angle are brighter, which
produces the bright fibril rims. The image is then blurred with a Gaussian probe
(sigma calibrated against the reference images), mapped to the 16-bit range of the
reference images and given signal-dependent Gaussian noise var = a + b * I with a, b
measured on the reference images.

Ground truth per pixel, from the same ray cast:
  through pore ("Durchstichpore")   no solid within the visible depth
  top-layer pore                    no solid within SEM_TOP_LAYER_DEPTH_NM
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [hydrosim/sem.py:42](../../hydrosim/sem.py#L42) — `class DepthMap:` (bis Zeile 48).
- [hydrosim/sem.py:50](../../hydrosim/sem.py#L50) — `def _cast_kernel(x, y, r, zr, pixel_nm, h, w, visible_depth, depth, cos_t):` (bis Zeile 76).
- [hydrosim/sem.py:77](../../hydrosim/sem.py#L77) — `def cast_depth(net: Network, z0: float, pixel_nm=C.SEM_PIXEL_NM, shape=C.SEM_SHAPE,` (bis Zeile 101).
- [hydrosim/sem.py:102](../../hydrosim/sem.py#L102) — `def signal(dm: DepthMap, visible_depth=C.SEM_VISIBLE_DEPTH_NM, gamma=C.SEM_DEPTH_EXPONENT,` (bis Zeile 111).
- [hydrosim/sem.py:112](../../hydrosim/sem.py#L112) — `def truth_masks(dm: DepthMap, visible_depth=C.SEM_VISIBLE_DEPTH_NM, top_depth=C.SEM_TOP_LAYER_DEPTH_NM):` (bis Zeile 116).
- [hydrosim/sem.py:118](../../hydrosim/sem.py#L118) — `class Appearance:` (bis Zeile 126).
- [hydrosim/sem.py:127](../../hydrosim/sem.py#L127) — `def _acf_shape(image, max_lag):` (bis Zeile 134).
- [hydrosim/sem.py:135](../../hydrosim/sem.py#L135) — `def calibrate_appearance(signals, ref_table, ref_acfs, max_lag=8, sigmas=np.arange(0.5, 10.01, 0.1)):` (bis Zeile 154).
- [hydrosim/sem.py:155](../../hydrosim/sem.py#L155) — `def form_image(s, app: Appearance, rng):` (bis Zeile 162).

Importe (deklarierte, Verwendung nicht garantiert):

- [hydrosim/sem.py:29](../../hydrosim/sem.py#L29) `from __future__ import annotations`
- [hydrosim/sem.py:31](../../hydrosim/sem.py#L31) `from dataclasses import dataclass`
- [hydrosim/sem.py:33](../../hydrosim/sem.py#L33) `import numpy as np`
- [hydrosim/sem.py:34](../../hydrosim/sem.py#L34) `from numba import njit`
- [hydrosim/sem.py:35](../../hydrosim/sem.py#L35) `from scipy import ndimage as ndi`
- [hydrosim/sem.py:37](../../hydrosim/sem.py#L37) `from . import config as C`
- [hydrosim/sem.py:38](../../hydrosim/sem.py#L38) `from .network import Network, min_image`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`network`, `pixel`, `sqrt`, `ones`, `Signal`, `depth`, `min`, `cos`, `imaging`, `probe`, `pore`, `cut`, `beam`, `njit`, `_cast_kernel`, `range`, `max`, `int`, `np.floor`, `np.ceil`, `np.sqrt`, `cast_depth`, `np.array`, `np.any`, `ValueError`, `net.spheres`, `min_image`, `float`, `rad.max`, `in`, `xs.append`, `ys.append`, `rs.append`, `zs.append`, `np.full`, `np.ones`, `np.concatenate`, `astype`, `DepthMap`, `signal`, `np.zeros_like`, `np.isfinite`, `np.minimum`, `np.maximum`, `truth_masks`, `offset`, `zero`, `_acf_shape`, `image.astype`, `image.mean`, `np.fft.rfft2`, `np.fft.irfft2`, `np.conj`, `calibrate_appearance`, `np.arange`, `shape`, `np.median`, `ndi.gaussian_filter`, `cost.append`, `np.sum`, `np.mean`, `np.argmin`, `ravel`, `np.percentile`, `Appearance`, `np.asarray`, `form_image`, `rng.normal`, `np.clip`, `np.rint`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

Kein Ausdruck durch Suchmuster erkannt; kein Nachweis von Nebenwirkungsfreiheit.

## hydrosim/spt.py

- Modul: `hydrosim.spt`; 94 Textzeilen.
- Ziel: `src/hydrosim/spt.py`.
- Einstieg: Kein __main__-Guard erkannt; Bibliothek/Test/Hilfsmodul.
- Testbezüge (lexikalische Kandidaten): tests/test_validation.py:635, tests/test_validation.py:655
- Migration: Mittel; primär physischer src-Umzug, relative Importe und Serialisierung prüfen. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Simulated single-particle tracking in the network, evaluated exactly as the measured SPT data.

1. Brownian dynamics in the periodic network (diffusion.simulate, steric, reflecting fibrils) with the local free
   diffusivity D0 * F_hydro (D0 from DLS, F_hydro Brinkman as in diffusion.py): one elementary step of rms sigma
   lasts dt = sigma^2 / (2 D0 F_hydro), so a movie frame of 1 / fps is round(2 D0 F_hydro / (fps sigma^2)) steps.
2. Positions are recorded at every frame; the track is the projection on the image plane (x, y), optionally with
   Gaussian localisation noise per coordinate, as pixel coordinates (mpp um per px), one trajectory per particle.
3. The tracks go through Hydrogel-Data-Analysis core.analysis.perform_msd_analysis (imported read-only, unchanged):
   trackpy ensemble MSD, power-law fit MSD = A t^n over the first fit points, D = A / 4, anomalous exponent n,
   localisation error from the intercept of a linear fit.
4. Motion blur (exposure_s > 0): a frame is the mean of n_sub positions inside its exposure window, as a camera
   integrates during t_E. analyse_blur() evaluates such tracks with the user's current pipeline (2026-10-27,
   core.analysis.perform_msd_analysis_blur_locerror, general model of E046 B: MSD with motion blur and a fixed
   localisation error sigma, K in um^2 s^-n, exponent n; the uncorrected power-law fit is returned beside it).
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [hydrosim/spt.py:28](../../hydrosim/spt.py#L28) — `def _analysis(name="perform_msd_analysis"):` (bis Zeile 34).
- [hydrosim/spt.py:35](../../hydrosim/spt.py#L35) — `def steps_per_frame(D0_nm2_s, f_hydro, fps, sigma=C.BD_SIGMA_NM):` (bis Zeile 38).
- [hydrosim/spt.py:39](../../hydrosim/spt.py#L39) — `def simulate_tracks(F, h, box, diameter_nm, D0_nm2_s, f_hydro, fps, n_frames, n_particles, seed=1, exposure_s=0.0,` (bis Zeile 60).
- [hydrosim/spt.py:61](../../hydrosim/spt.py#L61) — `def tracks_dataframe(disp_nm, mpp_um, loc_sd_nm=0.0, seed=0):` (bis Zeile 72).
- [hydrosim/spt.py:73](../../hydrosim/spt.py#L73) — `def analyse(df, mpp_um, fps):` (bis Zeile 82).
- [hydrosim/spt.py:83](../../hydrosim/spt.py#L83) — `def analyse_blur(df, mpp_um, fps, sigma_loc_nm, exposure_ms):` (bis Zeile 94).

Importe (deklarierte, Verwendung nicht garantiert):

- [hydrosim/spt.py:17](../../hydrosim/spt.py#L17) `from __future__ import annotations`
- [hydrosim/spt.py:19](../../hydrosim/spt.py#L19) `import sys`
- [hydrosim/spt.py:21](../../hydrosim/spt.py#L21) `import numpy as np`
- [hydrosim/spt.py:22](../../hydrosim/spt.py#L22) `import pandas as pd`
- [hydrosim/spt.py:24](../../hydrosim/spt.py#L24) `from . import config as C`
- [hydrosim/spt.py:25](../../hydrosim/spt.py#L25) `from . import diffusion`
- [hydrosim/spt.py:31](../../hydrosim/spt.py#L31) `from hydro_analysis.core import analysis`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`network`, `F_hydro`, `round`, `plane`, `coordinates`, `core.analysis.perform_msd_analysis`, `blur`, `analyse_blur`, `pipeline`, `_analysis`, `str`, `sys.path.insert`, `getattr`, `steps_per_frame`, `int`, `simulate_tracks`, `Displacements`, `diffusion.simulate`, `np.arange`, `np.concatenate`, `np.zeros`, `ValueError`, `np.round`, `astype`, `ravel`, `np.unique`, `rec.min`, `reshape`, `mean`, `tracks_dataframe`, `DataFrame`, `np.random.default_rng`, `normal`, `np.repeat`, `np.tile`, `pd.DataFrame`, `analyse`, `D`, `in`, `index.values.astype`, `tolist`, `values.astype`, `K`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [hydrosim/spt.py:29](../../hydrosim/spt.py#L29) `if str(C.HYDRO_ANALYSIS_ROOT) not in sys.path:`
- [hydrosim/spt.py:30](../../hydrosim/spt.py#L30) `sys.path.insert(0, str(C.HYDRO_ANALYSIS_ROOT))`

## hydrosim/transport_analysis.py

- Modul: `hydrosim.transport_analysis`; 104 Textzeilen.
- Ziel: `src/hydrosim/transport_analysis.py`.
- Einstieg: Kein __main__-Guard erkannt; Bibliothek/Test/Hilfsmodul.
- Testbezüge (lexikalische Kandidaten): tests/test_architecture.py:36
- Migration: Mittel; primär physischer src-Umzug, relative Importe und Serialisierung prüfen. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Shared measured-data statistics, normalized diffusion, Amsden and exponent fits. Original algorithms.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [hydrosim/transport_analysis.py:11](../../hydrosim/transport_analysis.py#L11) — `def amsden(rs, xi, rf=None):` (bis Zeile 15).
- [hydrosim/transport_analysis.py:16](../../hydrosim/transport_analysis.py#L16) — `def fit_amsden(sizes_nm, ratios, errors, rf=None):` (bis Zeile 28).
- [hydrosim/transport_analysis.py:35](../../hydrosim/transport_analysis.py#L35) — `def exponent_model(r_nm, c, xi_nm):` (bis Zeile 39).
- [hydrosim/transport_analysis.py:40](../../hydrosim/transport_analysis.py#L40) — `def fit_exponent(d_nm, n, n_err):` (bis Zeile 65).
- [hydrosim/transport_analysis.py:66](../../hydrosim/transport_analysis.py#L66) — `def ratio_err(dn, dd, en, ed):` (bis Zeile 70).
- [hydrosim/transport_analysis.py:71](../../hydrosim/transport_analysis.py#L71) — `def per_file(path):` (bis Zeile 83).
- [hydrosim/transport_analysis.py:84](../../hydrosim/transport_analysis.py#L84) — `def stats(a):` (bis Zeile 89).
- [hydrosim/transport_analysis.py:90](../../hydrosim/transport_analysis.py#L90) — `def series(gel, water, nominal, xs):` (bis Zeile 104).

Importe (deklarierte, Verwendung nicht garantiert):

- [hydrosim/transport_analysis.py:2](../../hydrosim/transport_analysis.py#L2) `from __future__ import annotations`
- [hydrosim/transport_analysis.py:3](../../hydrosim/transport_analysis.py#L3) `import pickle`
- [hydrosim/transport_analysis.py:4](../../hydrosim/transport_analysis.py#L4) `import warnings`
- [hydrosim/transport_analysis.py:5](../../hydrosim/transport_analysis.py#L5) `from collections import defaultdict`
- [hydrosim/transport_analysis.py:6](../../hydrosim/transport_analysis.py#L6) `import numpy as np`
- [hydrosim/transport_analysis.py:7](../../hydrosim/transport_analysis.py#L7) `from scipy.optimize import OptimizeWarning, curve_fit`
- [hydrosim/transport_analysis.py:8](../../hydrosim/transport_analysis.py#L8) `from . import config as C`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`amsden`, `np.exp`, `fit_amsden`, `np.isfinite`, `m.sum`, `np.all`, `warnings.catch_warnings`, `warnings.simplefilter`, `curve_fit`, `float`, `np.sqrt`, `in`, `np.logspace`, `exponent_model`, `n`, `c`, `radius`, `fit_exponent`, `script`, `sqrt`, `separately`, `np.asarray`, `len`, `np.sum`, `None`, `ratio_err`, `per_file`, `cache`, `defaultdict`, `pickle.load`, `open`, `values`, `v.get`, `append`, `fr.get`, `stats`, `return`, `a.mean`, `a.std`, `int`, `else`, `series`, `zip`, `ratios.append`, `errors.append`, `n_mean.append`, `n_sd.append`, `np.array`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [hydrosim/transport_analysis.py:74](../../hydrosim/transport_analysis.py#L74) `for v in pickle.load(open(path, "rb")).values():`

## hydrosim/__init__.py

- Modul: `hydrosim.__init__`; 2 Textzeilen.
- Ziel: `src/hydrosim/__init__.py`.
- Einstieg: Kein __main__-Guard erkannt; Bibliothek/Test/Hilfsmodul.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel; primär physischer src-Umzug, relative Importe und Serialisierung prüfen. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Kein Moduldocstring
```

Definitionen (inklusive Methoden und lokaler Funktionen):

Keine erkannt.

Importe (deklarierte, Verwendung nicht garantiert):

Keine erkannt.

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):



Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

Kein Ausdruck durch Suchmuster erkannt; kein Nachweis von Nebenwirkungsfreiheit.

## scripts/analysis/data_chapter_crops.py

- Modul: `scripts.analysis.data_chapter_crops`; 157 Textzeilen.
- Ziel: `scripts/reconstruction/run.py`.
- Einstieg: `if __name__ == "__main__"` vorhanden.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel bis hoch; echte Ablaufsteuerung übernehmen, globale Zustände, Varianten, Cachepfade und Prozessisolation erhalten. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Crops for the data chapter (user, 2026-11-10, docs/task_data_chapter_expansion.md, second and third message): the user's square crops
(DATA_CHAPTER_CROPS) with the measured SEM image, the simulated (rendered) SEM image and the 3D model.

  demo     "DemonstrationsAusschnitt" 20mg_50nm_500kx_013-2.tif = crop 2 of iteration 1 (76 x 76 px, one hand-drawn polyline as ImageJ
           overlay), rendered with the final renderer of iteration 1 (RECON_OUT/cache/final_lin.pkl), depth profile of the rod
           (knots of crop_2.json)
  ladder   "Ausschnitt Ladder" and
  example  "Ausschnitt Example": crops of DATA_CHAPTER_IMAGE; their position in the original is found by template matching and must be
           pixel-identical (else the script stops). Measured image, simulated image of the whole-image reconstruction (Rekonstruktion_Batch,
           refit.pkl 'sim'), rods (x, y, depth in nm) and the X crossings inside the crop with their depth difference.
  ladder statistics: all X crossings of the 7 BSE images with their depth difference (fit frame and nm) and the depth-scale fit
           (scale.pkl: c, f, g, profile likelihood) of every image.
Everything is read from the reconstruction caches and the SEM files (read-only); output OUTPUT_ROOT/data_chapter/crops.npz + crops.json.
Figures: scripts/figures/figures_data_chapter.py.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [scripts/analysis/data_chapter_crops.py:40](../../scripts/analysis/data_chapter_crops.py#L40) — `def crop_hand_drawn():` (bis Zeile 67).
- [scripts/analysis/data_chapter_crops.py:68](../../scripts/analysis/data_chapter_crops.py#L68) — `def batch_image(name):` (bis Zeile 88).
- [scripts/analysis/data_chapter_crops.py:89](../../scripts/analysis/data_chapter_crops.py#L89) — `def locate(crop, image):` (bis Zeile 97).
- [scripts/analysis/data_chapter_crops.py:98](../../scripts/analysis/data_chapter_crops.py#L98) — `def main():` (bis Zeile 154).

Importe (deklarierte, Verwendung nicht garantiert):

- [scripts/analysis/data_chapter_crops.py:21](../../scripts/analysis/data_chapter_crops.py#L21) `from __future__ import annotations`
- [scripts/analysis/data_chapter_crops.py:23](../../scripts/analysis/data_chapter_crops.py#L23) `import json`
- [scripts/analysis/data_chapter_crops.py:24](../../scripts/analysis/data_chapter_crops.py#L24) `import pickle`
- [scripts/analysis/data_chapter_crops.py:25](../../scripts/analysis/data_chapter_crops.py#L25) `import sys`
- [scripts/analysis/data_chapter_crops.py:26](../../scripts/analysis/data_chapter_crops.py#L26) `from pathlib import Path`
- [scripts/analysis/data_chapter_crops.py:28](../../scripts/analysis/data_chapter_crops.py#L28) `import numpy as np`
- [scripts/analysis/data_chapter_crops.py:33](../../scripts/analysis/data_chapter_crops.py#L33) `from hydrosim import config as C  # noqa: E402`
- [scripts/analysis/data_chapter_crops.py:42](../../scripts/analysis/data_chapter_crops.py#L42) `from scripts.reconstruction import sem_rod_calibration_iter1 as IT`
- [scripts/analysis/data_chapter_crops.py:43](../../scripts/analysis/data_chapter_crops.py#L43) `import tifffile`
- [scripts/analysis/data_chapter_crops.py:44](../../scripts/analysis/data_chapter_crops.py#L44) `from hydrosim.recon import data, report as REP`
- [scripts/analysis/data_chapter_crops.py:45](../../scripts/analysis/data_chapter_crops.py#L45) `from hydrosim.recon.renderer import CropTensors, Noise`
- [scripts/analysis/data_chapter_crops.py:70](../../scripts/analysis/data_chapter_crops.py#L70) `from hydrosim.recon import data, pipeline as PP, report_batch as RB, scale as SC`
- [scripts/analysis/data_chapter_crops.py:91](../../scripts/analysis/data_chapter_crops.py#L91) `from skimage.feature import match_template`
- [scripts/analysis/data_chapter_crops.py:99](../../scripts/analysis/data_chapter_crops.py#L99) `import tifffile`
- [scripts/analysis/data_chapter_crops.py:100](../../scripts/analysis/data_chapter_crops.py#L100) `from hydrosim.recon import pipeline as PP`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`chapter`, `crops`, `simulated`, `rod`, `identical`, `reconstruction`, `rods`, `difference`, `fit`, `files`, `data_chapter_crops.py`, `sys.path.insert`, `str`, `Path`, `resolve`, `sys.stdout.reconfigure`, `crop_hand_drawn`, `polyline`, `it`, `data.original_image`, `Noise`, `pickle.load`, `open`, `CropTensors`, `data.load_crop`, `IT.rebuild`, `list`, `index`, `tifffile.imread`, `astype`, `np.array_equal`, `ct.crop.image.astype`, `ValueError`, `REP._sim`, `json.loads`, `read_text`, `zip`, `np.concatenate`, `np.cumsum`, `np.linalg.norm`, `np.diff`, `data.spline_basis`, `np.asarray`, `np.clip`, `rods.append`, `sim.astype`, `batch_image`, `lines`, `crossings`, `PP.set_pixel_size`, `tuple`, `data.build_rod`, `enumerate`, `SC.x_crossings`, `RB.rod_depth_lines`, `abs`, `locate`, `Position`, `image`, `match_template`, `np.unravel_index`, `int`, `np.argmax`, `float`, `r.max`, `bool`, `main`, `OUT.mkdir`, `len`, `print`, `PP.load_image`, `image.astype`, `np.column_stack`, `in`, `at`, `join`, `else`, `tolist`, `np.savez_compressed`, `write_text`, `json.dumps`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [scripts/analysis/data_chapter_crops.py:30](../../scripts/analysis/data_chapter_crops.py#L30) `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- [scripts/analysis/data_chapter_crops.py:31](../../scripts/analysis/data_chapter_crops.py#L31) `sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "reconstruction"))  # script dependency`
- [scripts/analysis/data_chapter_crops.py:32](../../scripts/analysis/data_chapter_crops.py#L32) `sys.path.insert(0, str(Path(__file__).resolve().parent))`
- [scripts/analysis/data_chapter_crops.py:47](../../scripts/analysis/data_chapter_crops.py#L47) `noise = Noise(*pickle.load(open(C.RECON_OUT / "cache" / "noise.pkl", "rb")))`
- [scripts/analysis/data_chapter_crops.py:49](../../scripts/analysis/data_chapter_crops.py#L49) `fin = pickle.load(open(C.RECON_OUT / "cache" / "final_lin.pkl", "rb"))`
- [scripts/analysis/data_chapter_crops.py:53](../../scripts/analysis/data_chapter_crops.py#L53) `user = tifffile.imread(C.DATA_CHAPTER_CROPS["demo"]).astype(float)`
- [scripts/analysis/data_chapter_crops.py:57](../../scripts/analysis/data_chapter_crops.py#L57) `js = json.loads((C.RECON_OUT / "crop_2.json").read_text(encoding="utf-8"))`
- [scripts/analysis/data_chapter_crops.py:72](../../scripts/analysis/data_chapter_crops.py#L72) `s = json.loads((d / "summary.json").read_text(encoding="utf-8"))`
- [scripts/analysis/data_chapter_crops.py:74](../../scripts/analysis/data_chapter_crops.py#L74) `cl = pickle.load(open(d / "cache" / "centrelines.pkl", "rb"))`
- [scripts/analysis/data_chapter_crops.py:75](../../scripts/analysis/data_chapter_crops.py#L75) `keep = pickle.load(open(d / "cache" / "calibration.pkl", "rb"))["keep"]`
- [scripts/analysis/data_chapter_crops.py:76](../../scripts/analysis/data_chapter_crops.py#L76) `ref = pickle.load(open(d / "cache" / "refit.pkl", "rb"))`
- [scripts/analysis/data_chapter_crops.py:101](../../scripts/analysis/data_chapter_crops.py#L101) `OUT.mkdir(parents=True, exist_ok=True)`
- [scripts/analysis/data_chapter_crops.py:124](../../scripts/analysis/data_chapter_crops.py#L124) `cr = tifffile.imread(C.DATA_CHAPTER_CROPS[key]).astype(float)`
- [scripts/analysis/data_chapter_crops.py:142](../../scripts/analysis/data_chapter_crops.py#L142) `sc = pickle.load(open(C.RECON_BATCH_OUT / name / "cache" / "scale.pkl", "rb"))["user"]`
- [scripts/analysis/data_chapter_crops.py:151](../../scripts/analysis/data_chapter_crops.py#L151) `(OUT / "crops.json").write_text(json.dumps(meta, indent=1, default=float), encoding="utf-8")`

## scripts/analysis/diameter_comparison.py

- Modul: `scripts.analysis.diameter_comparison`; 98 Textzeilen.
- Ziel: `scripts/diffusion/fit_parameters.py`.
- Einstieg: `if __name__ == "__main__"` vorhanden.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel bis hoch; echte Ablaufsteuerung übernehmen, globale Zustände, Varianten, Cachepfade und Prozessisolation erhalten. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Fibril diameter comparison (user, 2026-11-10): the running fibril diameter 10 nm against 3, 7 and 14 nm, only for the mean pore size
(HyPoPy d_EDM on the geometric cross-sections, not local thickness) and xi of the Amsden fit of the simulation.

Every diameter is one cube of cube_particles.run. DIAM_CMP_MODE "same skeleton" (user, 2026-11-11): the network of chapter_d10
(SIM_CUBE_* parameters, d 10 nm, phi 4.29 %) is kept line by line and only every radius is scaled by d / 10 nm, so phi ~ d^2
(the volume fraction is measured again by Monte Carlo). Mode "same phi" (first run, 2026-11-10): a new network per d at phi
DIAM_CMP_PHI. Diameter sd DIAM_CMP_SD_REL x d, same particle list. d = 10 nm is the cube chapter_d10 in both modes (cached).
Output: OUTPUT_ROOT/cube_particles/chapter_skel_d<d> or chapter_d<d> (cube + particles, see cube_particles.py) and
OUTPUT_ROOT/diameter_comparison/diameter_comparison.json: per diameter phi, fibril length density, HyPoPy d_EDM (mean +- SD over the
cross-sections), xi of the Amsden fit of the long-time D/D0 and of the SPT-like K/D0, each with r_f = d / 2 (the user's _fit_xi) and
with the r_f of the user's script (fit_amsden). Figure: scripts/2_parameters_visualisation/figures_diameter_comparison.py.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [scripts/analysis/diameter_comparison.py:42](../../scripts/analysis/diameter_comparison.py#L42) — `def cfg_for(d):` (bis Zeile 51).
- [scripts/analysis/diameter_comparison.py:52](../../scripts/analysis/diameter_comparison.py#L52) — `def skeleton_network(d):` (bis Zeile 65).
- [scripts/analysis/diameter_comparison.py:66](../../scripts/analysis/diameter_comparison.py#L66) — `def row_of(d, s):` (bis Zeile 76).
- [scripts/analysis/diameter_comparison.py:67](../../scripts/analysis/diameter_comparison.py#L67) — `def xi(key):` (bis Zeile 69).
- [scripts/analysis/diameter_comparison.py:77](../../scripts/analysis/diameter_comparison.py#L77) — `def main():` (bis Zeile 95).

Importe (deklarierte, Verwendung nicht garantiert):

- [scripts/analysis/diameter_comparison.py:18](../../scripts/analysis/diameter_comparison.py#L18) `from __future__ import annotations`
- [scripts/analysis/diameter_comparison.py:20](../../scripts/analysis/diameter_comparison.py#L20) `import json`
- [scripts/analysis/diameter_comparison.py:21](../../scripts/analysis/diameter_comparison.py#L21) `import pickle`
- [scripts/analysis/diameter_comparison.py:22](../../scripts/analysis/diameter_comparison.py#L22) `import sys`
- [scripts/analysis/diameter_comparison.py:23](../../scripts/analysis/diameter_comparison.py#L23) `from dataclasses import replace`
- [scripts/analysis/diameter_comparison.py:24](../../scripts/analysis/diameter_comparison.py#L24) `import time`
- [scripts/analysis/diameter_comparison.py:25](../../scripts/analysis/diameter_comparison.py#L25) `from pathlib import Path`
- [scripts/analysis/diameter_comparison.py:30](../../scripts/analysis/diameter_comparison.py#L30) `from hydrosim import config as C  # noqa: E402`
- [scripts/analysis/diameter_comparison.py:31](../../scripts/analysis/diameter_comparison.py#L31) `from scripts.diffusion import cube_particles as CP  # noqa: E402`
- [scripts/analysis/diameter_comparison.py:32](../../scripts/analysis/diameter_comparison.py#L32) `import numpy as np  # noqa: E402`
- [scripts/analysis/diameter_comparison.py:33](../../scripts/analysis/diameter_comparison.py#L33) `from hydrosim.network import Network  # noqa: E402`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`comparison`, `size`, `chapter_d10`, `modes`, `d_EDM`, `script`, `diameter_comparison.py`, `sys.path.insert`, `str`, `Path`, `resolve`, `sys.stdout.reconfigure`, `cfg_for`, `CP.default_cfg`, `cfg.update`, `float`, `round`, `skeleton_network`, `nm`, `path.exists`, `CP.run`, `pickle.load`, `open`, `replace`, `net.stats.items`, `in`, `SE`, `Network`, `np.array`, `np.asarray`, `list`, `row_of`, `xi`, `s.get`, `main`, `OUT.mkdir`, `time.time`, `print`, `cfg.get`, `rows.append`, `rows.sort`, `write_text`, `json.dumps`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [scripts/analysis/diameter_comparison.py:27](../../scripts/analysis/diameter_comparison.py#L27) `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- [scripts/analysis/diameter_comparison.py:28](../../scripts/analysis/diameter_comparison.py#L28) `sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "diffusion"))  # script dependency`
- [scripts/analysis/diameter_comparison.py:29](../../scripts/analysis/diameter_comparison.py#L29) `sys.path.insert(0, str(Path(__file__).resolve().parent))`
- [scripts/analysis/diameter_comparison.py:58](../../scripts/analysis/diameter_comparison.py#L58) `net = pickle.load(open(path, "rb"))`
- [scripts/analysis/diameter_comparison.py:78](../../scripts/analysis/diameter_comparison.py#L78) `OUT.mkdir(parents=True, exist_ok=True)`
- [scripts/analysis/diameter_comparison.py:91](../../scripts/analysis/diameter_comparison.py#L91) `(OUT / "diameter_comparison.json").write_text(json.dumps({"mode": C.DIAM_CMP_MODE, "phi_target": C.DIAM_CMP_PHI, "pore": C.DIAM_CMP_PORE, "rows": rows,`

## scripts/analysis/sem_final_evaluation.py

- Modul: `scripts.analysis.sem_final_evaluation`; 104 Textzeilen.
- Ziel: `scripts/reconstruction/report.py`.
- Einstieg: `if __name__ == "__main__"` vorhanden.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel bis hoch; echte Ablaufsteuerung übernehmen, globale Zustände, Varianten, Cachepfade und Prozessisolation erhalten. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Final evaluation of the main pipeline 2D SEM image -> 3D reconstruction -> 3D pore size (consumer: reads the results
of sem_rod_batch.py and sem_rod_pores3d.py only, no refits). One row per reconstructed 20 mg/mL image: depth and
network of the visible layer (network_statistics_20mg.json), 3D pore size of the layer (pores3d.json: local thickness,
largest sphere, porosity) and HyPoPy's 2D local thickness of the same image (reference run, loose / restrictive).
Group mean +- SD over the 20 mg/mL BSE images (T1; as the batch report, the SE images are listed but not pooled).
Figure: volume-weighted 3D pore-size distribution per image and 3D mean vs HyPoPy 2D per image.

Runs from the file; output RECON_BATCH_OUT/final_evaluation (table CSV, JSON, figure PDF).
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [scripts/analysis/sem_final_evaluation.py:37](../../scripts/analysis/sem_final_evaluation.py#L37) — `def load():` (bis Zeile 53).
- [scripts/analysis/sem_final_evaluation.py:54](../../scripts/analysis/sem_final_evaluation.py#L54) — `def figure(t, pores):` (bis Zeile 82).
- [scripts/analysis/sem_final_evaluation.py:83](../../scripts/analysis/sem_final_evaluation.py#L83) — `def main():` (bis Zeile 101).

Importe (deklarierte, Verwendung nicht garantiert):

- [scripts/analysis/sem_final_evaluation.py:15](../../scripts/analysis/sem_final_evaluation.py#L15) `from __future__ import annotations`
- [scripts/analysis/sem_final_evaluation.py:17](../../scripts/analysis/sem_final_evaluation.py#L17) `import json`
- [scripts/analysis/sem_final_evaluation.py:18](../../scripts/analysis/sem_final_evaluation.py#L18) `import sys`
- [scripts/analysis/sem_final_evaluation.py:19](../../scripts/analysis/sem_final_evaluation.py#L19) `from pathlib import Path`
- [scripts/analysis/sem_final_evaluation.py:21](../../scripts/analysis/sem_final_evaluation.py#L21) `import numpy as np`
- [scripts/analysis/sem_final_evaluation.py:22](../../scripts/analysis/sem_final_evaluation.py#L22) `import pandas as pd`
- [scripts/analysis/sem_final_evaluation.py:25](../../scripts/analysis/sem_final_evaluation.py#L25) `from hydrosim import config as C  # noqa: E402`
- [scripts/analysis/sem_final_evaluation.py:26](../../scripts/analysis/sem_final_evaluation.py#L26) `from hydrosim import plotting as PL  # noqa: E402`
- [scripts/analysis/sem_final_evaluation.py:55](../../scripts/analysis/sem_final_evaluation.py#L55) `import matplotlib.pyplot as plt`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`size`, `layer`, `image`, `images`, `final_evaluation`, `sem_final_evaluation.py`, `sys.path.insert`, `str`, `Path`, `resolve`, `sys.stdout.reconfigure`, `load`, `json.loads`, `read_text`, `sorted`, `set`, `r.update`, `hp.get`, `rows.append`, `print`, `pd.DataFrame`, `figure`, `PL.style`, `plt.subplots`, `np.asarray`, `plot`, `np.diff`, `set_xlabel`, `diameter`, `set_ylabel`, `density`, `np.arange`, `len`, `set_xticks`, `n.replace`, `zip`, `set_ylim`, `np.nanmax`, `to_numpy`, `legend`, `PL.panel_label`, `fig.tight_layout`, `PL.save`, `main`, `in`, `tolist`, `mean`, `to_dict`, `std`, `OUT.mkdir`, `t.to_csv`, `write_text`, `json.dumps`, `t.to_dict`, `depth`, `core`, `p90`, `loose`, `restrictive`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [scripts/analysis/sem_final_evaluation.py:24](../../scripts/analysis/sem_final_evaluation.py#L24) `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- [scripts/analysis/sem_final_evaluation.py:37](../../scripts/analysis/sem_final_evaluation.py#L37) `def load():`
- [scripts/analysis/sem_final_evaluation.py:38](../../scripts/analysis/sem_final_evaluation.py#L38) `net = json.loads((C.RECON_BATCH_OUT / "network_statistics_20mg.json").read_text(encoding="utf-8"))`
- [scripts/analysis/sem_final_evaluation.py:39](../../scripts/analysis/sem_final_evaluation.py#L39) `pores = json.loads((C.RECON_BATCH_OUT / "pores3d.json").read_text(encoding="utf-8"))`
- [scripts/analysis/sem_final_evaluation.py:80](../../scripts/analysis/sem_final_evaluation.py#L80) `PL.save(fig, OUT / "final_evaluation.pdf")`
- [scripts/analysis/sem_final_evaluation.py:84](../../scripts/analysis/sem_final_evaluation.py#L84) `t, pores = load()`
- [scripts/analysis/sem_final_evaluation.py:88](../../scripts/analysis/sem_final_evaluation.py#L88) `OUT.mkdir(parents=True, exist_ok=True)`
- [scripts/analysis/sem_final_evaluation.py:89](../../scripts/analysis/sem_final_evaluation.py#L89) `t.to_csv(OUT / "final_evaluation_per_image.csv", sep=";", index=False)`
- [scripts/analysis/sem_final_evaluation.py:90](../../scripts/analysis/sem_final_evaluation.py#L90) `(OUT / "final_evaluation.json").write_text(json.dumps({"per_image": t.to_dict("records"), "20mg_bse": group},`

## scripts/analysis/sem_joint_summary.py

- Modul: `scripts.analysis.sem_joint_summary`; 94 Textzeilen.
- Ziel: `scripts/reconstruction/report.py`.
- Einstieg: `if __name__ == "__main__"` vorhanden.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel bis hoch; echte Ablaufsteuerung übernehmen, globale Zustände, Varianten, Cachepfade und Prozessisolation erhalten. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Summary of the joint BSE + SE fits of all pairs on the crop (sem_joint_bse_se.py). A crop has few X crossings, so the
depth scale c of a single crop is poorly determined; here c is also fitted to the pooled crossings (all pairs, and per
pixel size, PROPOSED), each image keeping its own top depth z_top: D_vis = (D_fit - z_top) c of the BSE signal ((q_fit D_fit - z_top) c for the
swapped pairs, whose knots are in the frame of the SE image). Reference: the whole-image fit of
013/014 (170 crossings). Output RECON_JOINT_OUT/summary_pairs.json. Runs from the file; only reads the fit results.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [scripts/analysis/sem_joint_summary.py:29](../../scripts/analysis/sem_joint_summary.py#L29) — `def crossings(res, pk):` (bis Zeile 39).
- [scripts/analysis/sem_joint_summary.py:40](../../scripts/analysis/sem_joint_summary.py#L40) — `def main():` (bis Zeile 91).
- [scripts/analysis/sem_joint_summary.py:67](../../scripts/analysis/sem_joint_summary.py#L67) — `def pooled(keys):` (bis Zeile 70).

Importe (deklarierte, Verwendung nicht garantiert):

- [scripts/analysis/sem_joint_summary.py:12](../../scripts/analysis/sem_joint_summary.py#L12) `from __future__ import annotations`
- [scripts/analysis/sem_joint_summary.py:14](../../scripts/analysis/sem_joint_summary.py#L14) `import json`
- [scripts/analysis/sem_joint_summary.py:15](../../scripts/analysis/sem_joint_summary.py#L15) `import pickle`
- [scripts/analysis/sem_joint_summary.py:16](../../scripts/analysis/sem_joint_summary.py#L16) `import sys`
- [scripts/analysis/sem_joint_summary.py:17](../../scripts/analysis/sem_joint_summary.py#L17) `import warnings`
- [scripts/analysis/sem_joint_summary.py:18](../../scripts/analysis/sem_joint_summary.py#L18) `from pathlib import Path`
- [scripts/analysis/sem_joint_summary.py:20](../../scripts/analysis/sem_joint_summary.py#L20) `import numpy as np`
- [scripts/analysis/sem_joint_summary.py:23](../../scripts/analysis/sem_joint_summary.py#L23) `from hydrosim import config as C  # noqa: E402`
- [scripts/analysis/sem_joint_summary.py:31](../../scripts/analysis/sem_joint_summary.py#L31) `from hydrosim.recon import data, pipeline, scale as SC`
- [scripts/analysis/sem_joint_summary.py:41](../../scripts/analysis/sem_joint_summary.py#L41) `from hydrosim.recon import model as M, scale as SC`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`crop`, `crossings`, `signal`, `sem_joint_summary.py`, `sys.path.insert`, `str`, `Path`, `resolve`, `sys.stdout.reconfigure`, `warnings.filterwarnings`, `differences`, `pipeline.set_pixel_size`, `data.build_rod`, `enumerate`, `SC.x_crossings`, `np.array`, `abs`, `main`, `M.scale`, `np.sqrt`, `not`, `exists`, `json.loads`, `read_text`, `pickle.load`, `open`, `size`, `rows.append`, `bool`, `res.get`, `int`, `len`, `print`, `np.round`, `tolist`, `pooled`, `np.concatenate`, `SC.fit`, `np.full`, `list`, `sorted`, `write_text`, `json.dumps`, `pools.items`, `nm`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [scripts/analysis/sem_joint_summary.py:22](../../scripts/analysis/sem_joint_summary.py#L22) `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- [scripts/analysis/sem_joint_summary.py:49](../../scripts/analysis/sem_joint_summary.py#L49) `res = json.loads((d / "joint_summary.json").read_text(encoding="utf-8"))`
- [scripts/analysis/sem_joint_summary.py:50](../../scripts/analysis/sem_joint_summary.py#L50) `pk = pickle.load(open(d / "joint_result.pkl", "rb"))`
- [scripts/analysis/sem_joint_summary.py:81](../../scripts/analysis/sem_joint_summary.py#L81) `full = json.loads((C.RECON_JOINT_OUT / "20mg_50nm_500kx_013__20mg_50nm_500kx_014" / "joint_summary.json").read_text(encoding="utf-8"))`
- [scripts/analysis/sem_joint_summary.py:84](../../scripts/analysis/sem_joint_summary.py#L84) `(C.RECON_JOINT_OUT / "summary_pairs.json").write_text(json.dumps(out, indent=1, default=float), encoding="utf-8")`

## scripts/analysis/__init__.py

- Modul: `scripts.analysis.__init__`; 2 Textzeilen.
- Ziel: `scripts/analysis/__init__.py`.
- Einstieg: Kein __main__-Guard erkannt; Bibliothek/Test/Hilfsmodul.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel bis hoch; echte Ablaufsteuerung übernehmen, globale Zustände, Varianten, Cachepfade und Prozessisolation erhalten. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Cached reconstruction statistics and parameter comparisons. Entrypoints run from the file without arguments.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

Keine erkannt.

Importe (deklarierte, Verwendung nicht garantiert):

Keine erkannt.

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):



Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

Kein Ausdruck durch Suchmuster erkannt; kein Nachweis von Nebenwirkungsfreiheit.

## scripts/diffusion/amsden_fit.py

- Modul: `scripts.diffusion.amsden_fit`; 183 Textzeilen.
- Ziel: `scripts/diffusion/simulate.py`.
- Einstieg: `if __name__ == "__main__"` vorhanden.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel bis hoch; echte Ablaufsteuerung übernehmen, globale Zustände, Varianten, Cachepfade und Prozessisolation erhalten. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Normalised D_eff / D0, anomalous exponent n and Amsden fit of the pore size, for the simulated cube and the measured
20 mg/mL SPT data, the same way as Hydrogel-Data-Analysis MSD_Normalize_Hydrogel_vs_Water.py (re-implemented here,
that file is read-only and plots on import of its main):

  D per file (perform_msd_analysis), mean and SD over files per size; ratio D_gel / D_water with Gaussian error
  propagation; nominal sizes > AMSDEN_IMMOBILE_NOMINAL_NM enter with ratio 0 (not fitted, the fit uses ratio > 0);
  x = DLS size (size_override_nm); Amsden D/D0 = exp(-pi ((r_s + r_f) / (xi + r_f))^2), r_s = d / 2,
  r_f = AMSDEN_RF_NM, curve_fit with sigma = errors, absolute_sigma False.

Simulation: tracks of the accessible sizes in the cube (hydrosim/spt.py, BD + Brinkman, 60 fps, SPT_SIM_FRAMES frames),
'water' = free diffusion with the same D0 and the same evaluation; the SPT_SIM_PARTICLES tracks are split into
SPT_SIM_GROUPS groups that play the role of files. Variants without and with the measured localisation error.
Output OUTPUT_ROOT/<CUBE_STATE>/complete_run/amsden (JSON, tracks, figure).
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [scripts/diffusion/amsden_fit.py:66](../../scripts/diffusion/amsden_fit.py#L66) — `def simulate_groups(F, h, box, phi):` (bis Zeile 106).
- [scripts/diffusion/amsden_fit.py:107](../../scripts/diffusion/amsden_fit.py#L107) — `def main():` (bis Zeile 180).

Importe (deklarierte, Verwendung nicht garantiert):

- [scripts/diffusion/amsden_fit.py:20](../../scripts/diffusion/amsden_fit.py#L20) `from __future__ import annotations`
- [scripts/diffusion/amsden_fit.py:22](../../scripts/diffusion/amsden_fit.py#L22) `import json`
- [scripts/diffusion/amsden_fit.py:23](../../scripts/diffusion/amsden_fit.py#L23) `import pickle`
- [scripts/diffusion/amsden_fit.py:24](../../scripts/diffusion/amsden_fit.py#L24) `import sys`
- [scripts/diffusion/amsden_fit.py:25](../../scripts/diffusion/amsden_fit.py#L25) `import time`
- [scripts/diffusion/amsden_fit.py:26](../../scripts/diffusion/amsden_fit.py#L26) `import warnings`
- [scripts/diffusion/amsden_fit.py:27](../../scripts/diffusion/amsden_fit.py#L27) `from collections import defaultdict`
- [scripts/diffusion/amsden_fit.py:28](../../scripts/diffusion/amsden_fit.py#L28) `from pathlib import Path`
- [scripts/diffusion/amsden_fit.py:30](../../scripts/diffusion/amsden_fit.py#L30) `import numpy as np`
- [scripts/diffusion/amsden_fit.py:31](../../scripts/diffusion/amsden_fit.py#L31) `from scipy.optimize import OptimizeWarning, curve_fit`
- [scripts/diffusion/amsden_fit.py:34](../../scripts/diffusion/amsden_fit.py#L34) `from hydrosim import config as C  # noqa: E402`
- [scripts/diffusion/amsden_fit.py:35](../../scripts/diffusion/amsden_fit.py#L35) `from hydrosim.transport_analysis import amsden`
- [scripts/diffusion/amsden_fit.py:36](../../scripts/diffusion/amsden_fit.py#L36) `from hydrosim.transport_analysis import exponent_model`
- [scripts/diffusion/amsden_fit.py:37](../../scripts/diffusion/amsden_fit.py#L37) `from hydrosim.transport_analysis import fit_amsden`
- [scripts/diffusion/amsden_fit.py:38](../../scripts/diffusion/amsden_fit.py#L38) `from hydrosim.transport_analysis import fit_exponent`
- [scripts/diffusion/amsden_fit.py:39](../../scripts/diffusion/amsden_fit.py#L39) `from hydrosim.transport_analysis import per_file`
- [scripts/diffusion/amsden_fit.py:40](../../scripts/diffusion/amsden_fit.py#L40) `from hydrosim.transport_analysis import series`
- [scripts/diffusion/amsden_fit.py:41](../../scripts/diffusion/amsden_fit.py#L41) `from hydrosim.transport_analysis import stats`
- [scripts/diffusion/amsden_fit.py:68](../../scripts/diffusion/amsden_fit.py#L68) `from hydrosim import diffusion, spt`
- [scripts/diffusion/amsden_fit.py:70](../../scripts/diffusion/amsden_fit.py#L70) `from hydro_analysis.core.io import get_dls_reference_maps`
- [scripts/diffusion/amsden_fit.py:109](../../scripts/diffusion/amsden_fit.py#L109) `from hydro_analysis.core.io import get_dls_reference_maps`
- [scripts/diffusion/amsden_fit.py:111](../../scripts/diffusion/amsden_fit.py#L111) `from hydro_analysis.core.io import get_dls_sizes`
- [scripts/diffusion/amsden_fit.py:146](../../scripts/diffusion/amsden_fit.py#L146) `from hydrosim import plotting as P`
- [scripts/diffusion/amsden_fit.py:147](../../scripts/diffusion/amsden_fit.py#L147) `from hydrosim.plotting import plt`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`MSD_Normalize_Hydrogel_vs_Water.py`, `file`, `size`, `exp`, `pi`, `cube`, `amsden`, `amsden_fit.py`, `sys.path.insert`, `str`, `Path`, `resolve`, `sys.stdout.reconfigure`, `warnings.filterwarnings`, `simulate_groups`, `get_dls_reference_maps`, `pickle.load`, `open`, `defaultdict`, `np.full`, `sorted`, `float`, `np.squeeze`, `diffusion.brinkman_factor`, `np.mean`, `int`, `time.time`, `path.exists`, `np.load`, `spt.simulate_tracks`, `np.savez_compressed`, `meas.get`, `get`, `m.get`, `np.array_split`, `np.arange`, `in`, `spt.analyse`, `spt.tracks_dataframe`, `append`, `print`, `stats`, `main`, `OUT.mkdir`, `get_dls_sizes`, `np.array`, `cache`, `xs.tolist`, `per_file`, `sets.items`, `series`, `fit_amsden`, `np.where`, `np.sqrt`, `np.maximum`, `averages`, `enumerate`, `wavg.get`, `fr.get`, `sizes_dls.get`, `fit_exponent`, `r.tolist`, `e.tolist`, `nm.tolist`, `nsd.tolist`, `n_se.tolist`, `dsz.tolist`, `join`, `zip`, `np.isfinite`, `nm`, `write_text`, `json.dumps`, `P.style`, `plt.subplots`, `np.logspace`, `np.log10`, `errorbar`, `plot`, `np.linspace`, `min`, `exponent_model`, `set_xlim`, `set_ylim`, `set_xlabel`, `diameter`, `set_ylabel`, `legend`, `axhline`, `P.panel_label`, `P.save`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [scripts/diffusion/amsden_fit.py:33](../../scripts/diffusion/amsden_fit.py#L33) `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- [scripts/diffusion/amsden_fit.py:69](../../scripts/diffusion/amsden_fit.py#L69) `sys.path.insert(0, str(C.HYDRO_ANALYSIS_ROOT))`
- [scripts/diffusion/amsden_fit.py:72](../../scripts/diffusion/amsden_fit.py#L72) `meas = pickle.load(open(C.SPT_RESULT_FILE, "rb"))`
- [scripts/diffusion/amsden_fit.py:86](../../scripts/diffusion/amsden_fit.py#L86) `z = np.load(path)`
- [scripts/diffusion/amsden_fit.py:108](../../scripts/diffusion/amsden_fit.py#L108) `sys.path.insert(0, str(C.HYDRO_ANALYSIS_ROOT))`
- [scripts/diffusion/amsden_fit.py:110](../../scripts/diffusion/amsden_fit.py#L110) `OUT.mkdir(parents=True, exist_ok=True)`
- [scripts/diffusion/amsden_fit.py:116](../../scripts/diffusion/amsden_fit.py#L116) `cache = lambda st: pickle.load(open(C.CACHE_DIR / f"cube_{C.CUBE_STATE}_{st}.pkl", "rb"))`
- [scripts/diffusion/amsden_fit.py:130](../../scripts/diffusion/amsden_fit.py#L130) `wavg = pickle.load(open(C.SPT_RESULT_FILE, "rb"))`
- [scripts/diffusion/amsden_fit.py:145](../../scripts/diffusion/amsden_fit.py#L145) `(OUT / "amsden.json").write_text(json.dumps(res, indent=1, default=float), encoding="utf-8")`
- [scripts/diffusion/amsden_fit.py:177](../../scripts/diffusion/amsden_fit.py#L177) `P.save(fig, OUT / "deff_d0_and_exponent_amsden.pdf")`

## scripts/diffusion/cube_complete_run.py

- Modul: `scripts.diffusion.cube_complete_run`; 115 Textzeilen.
- Ziel: `scripts/diffusion/simulate.py`.
- Einstieg: `if __name__ == "__main__"` vorhanden.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel bis hoch; echte Ablaufsteuerung übernehmen, globale Zustände, Varianten, Cachepfade und Prozessisolation erhalten. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Complete run on the calibrated cube (user, 2026-10-13): geometric cross-sections in x, y and z (pore = outside the
fibrils, no SEM grey image, no thresholds) -> HyPoPy local thickness and EDM pore size; comparison with the 3D pore
size of the volume (largest inscribed sphere, throat); SPT-like diffusion of the six DLS particle sizes evaluated with
the measured-data pipeline (hydrosim/spt.py): D and anomalous exponent, with and without the measured localisation error.
Reads the cube caches of cube_measured.py; output OUTPUT_ROOT/<CUBE_STATE>/complete_run.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [scripts/diffusion/cube_complete_run.py:32](../../scripts/diffusion/cube_complete_run.py#L32) — `def cache(stage):` (bis Zeile 38).
- [scripts/diffusion/cube_complete_run.py:39](../../scripts/diffusion/cube_complete_run.py#L39) — `def spt_runs(F, h, box, phi):` (bis Zeile 87).
- [scripts/diffusion/cube_complete_run.py:88](../../scripts/diffusion/cube_complete_run.py#L88) — `def main():` (bis Zeile 112).

Importe (deklarierte, Verwendung nicht garantiert):

- [scripts/diffusion/cube_complete_run.py:12](../../scripts/diffusion/cube_complete_run.py#L12) `from __future__ import annotations`
- [scripts/diffusion/cube_complete_run.py:14](../../scripts/diffusion/cube_complete_run.py#L14) `import json`
- [scripts/diffusion/cube_complete_run.py:15](../../scripts/diffusion/cube_complete_run.py#L15) `import pickle`
- [scripts/diffusion/cube_complete_run.py:16](../../scripts/diffusion/cube_complete_run.py#L16) `import sys`
- [scripts/diffusion/cube_complete_run.py:17](../../scripts/diffusion/cube_complete_run.py#L17) `import time`
- [scripts/diffusion/cube_complete_run.py:18](../../scripts/diffusion/cube_complete_run.py#L18) `import warnings`
- [scripts/diffusion/cube_complete_run.py:19](../../scripts/diffusion/cube_complete_run.py#L19) `from pathlib import Path`
- [scripts/diffusion/cube_complete_run.py:21](../../scripts/diffusion/cube_complete_run.py#L21) `import numpy as np`
- [scripts/diffusion/cube_complete_run.py:24](../../scripts/diffusion/cube_complete_run.py#L24) `from hydrosim import config as C  # noqa: E402`
- [scripts/diffusion/cube_complete_run.py:25](../../scripts/diffusion/cube_complete_run.py#L25) `from hydrosim.hypopy_bridge import cross_sections`
- [scripts/diffusion/cube_complete_run.py:40](../../scripts/diffusion/cube_complete_run.py#L40) `from hydrosim import diffusion, spt`
- [scripts/diffusion/cube_complete_run.py:42](../../scripts/diffusion/cube_complete_run.py#L42) `from hydro_analysis.core.io import get_dls_labels, get_dls_reference_maps, get_dls_sizes`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`cube`, `z`, `volume`, `pipeline`, `cube_complete_run.py`, `sys.path.insert`, `str`, `Path`, `resolve`, `sys.stdout.reconfigure`, `warnings.filterwarnings`, `cache`, `open`, `pickle.load`, `spt_runs`, `get_dls_reference_maps`, `get_dls_sizes`, `get_dls_labels`, `sorted`, `float`, `np.squeeze`, `diffusion.brinkman_factor`, `np.mean`, `meas.get`, `get`, `m.get`, `in`, `F.max`, `print`, `rows.append`, `time.time`, `spt.simulate_tracks`, `int`, `row.update`, `spt.analyse`, `spt.tracks_dataframe`, `np.isfinite`, `np.sqrt`, `np.sum`, `astype`, `s`, `main`, `OUT.mkdir`, `cross_sections`, `np.savez_compressed`, `np.array`, `lt.mean`, `lt.std`, `edm.mean`, `edm.std`, `tolist`, `write_text`, `json.dumps`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [scripts/diffusion/cube_complete_run.py:23](../../scripts/diffusion/cube_complete_run.py#L23) `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- [scripts/diffusion/cube_complete_run.py:33](../../scripts/diffusion/cube_complete_run.py#L33) `with open(C.CACHE_DIR / f"cube_{C.CUBE_STATE}_{stage}.pkl", "rb") as fh:`
- [scripts/diffusion/cube_complete_run.py:34](../../scripts/diffusion/cube_complete_run.py#L34) `return pickle.load(fh)`
- [scripts/diffusion/cube_complete_run.py:41](../../scripts/diffusion/cube_complete_run.py#L41) `sys.path.insert(0, str(C.HYDRO_ANALYSIS_ROOT))`
- [scripts/diffusion/cube_complete_run.py:44](../../scripts/diffusion/cube_complete_run.py#L44) `meas = pickle.load(open(C.SPT_RESULT_FILE, "rb"))`
- [scripts/diffusion/cube_complete_run.py:89](../../scripts/diffusion/cube_complete_run.py#L89) `OUT.mkdir(parents=True, exist_ok=True)`
- [scripts/diffusion/cube_complete_run.py:107](../../scripts/diffusion/cube_complete_run.py#L107) `(OUT / "complete_run.json").write_text(json.dumps(summary, indent=1, default=float), encoding="utf-8")`

## scripts/diffusion/cube_particles.py

- Modul: `scripts.diffusion.cube_particles`; 305 Textzeilen.
- Ziel: `scripts/diffusion/simulate.py`.
- Einstieg: `if __name__ == "__main__"` vorhanden.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel bis hoch; echte Ablaufsteuerung übernehmen, globale Zustände, Varianten, Cachepfade und Prozessisolation erhalten. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Cube defined by parameters, chosen particle sizes simulated through it (user, 2026-10-28). Parameters: the SIM_CUBE_* block of
hydrosim/config.py (fibril diameter, phi, persistence and contour length, cube edge, seed, hydrodynamics, particle list).
Other scripts call run(cfg, out, net) with their own parameter set (diameter_comparison.py) or with a network built elsewhere
(expansion_network.py: expanded SEM cube).

Cube (cached as cube.json + network.pkl in OUTPUT_ROOT/cube_particles/<SIM_CUBE_NAME>; a changed parameter set under the same
name is refused, give it a new name):
  network (hydrosim.network), exact distance field on the 1 nm grid;
  3D pores: maximum inscribed sphere (local thickness, 2 nm grid), percolation throat (1 nm grid), SNOW pore network;
  accessible fraction and spanning share of the accessible space per particle;
  HyPoPy local thickness and EDM on geometric cross-sections every SIM_CUBE_CUT_STEP_NM (hypopy_bridge.cross_sections).
Per particle (cached as particle_d<d>.json, so a longer particle list only computes the new sizes):
  D0 = Stokes-Einstein (TEMPERATURE_K, VISCOSITY_PA_S); F_hydro = Brinkman (fibril radius d / 2) or 1 (SIM_CUBE_HYDRO);
  long-time D_eff / D0 = steric BD (diffusion.simulate, d_eff_ratio) x F_hydro;
  SPT-like tracks as diffusion_match_chapter: 60 fps, motion blur SPT_EXPOSURE_MS, localisation sigma of the particle list,
  SPT_SIM_PARTICLES tracks of SPT_SIM_FRAMES frames in SPT_SIM_GROUPS 'files' through the user's
  perform_msd_analysis_blur_locerror (spt.analyse_blur): K / D0, exponent n, uncorrected D / D0 and n (mean +- SE of the files);
  2D MSD of the blurred positions without noise (for the figure), trapped = no spanning accessible cluster.
Summary (summary.json): table of all particles, the user's Amsden fit (fit_amsden, r_f of the user's script) of the long-time D/D0
and of the SPT K/D0 of the mobile particles, the same with r_f = d / 2 of the simulated fibrils (keys *_rf_d, the user's _fit_xi),
measured SPT values of the DLS sizes 35 / 50 nm beside them (diffusion_match_chapter.measured).
Figures: scripts/figures/figures_cube_particles.py.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [scripts/diffusion/cube_particles.py:50](../../scripts/diffusion/cube_particles.py#L50) — `def default_cfg():` (bis Zeile 58).
- [scripts/diffusion/cube_particles.py:59](../../scripts/diffusion/cube_particles.py#L59) — `def params(cfg):` (bis Zeile 67).
- [scripts/diffusion/cube_particles.py:68](../../scripts/diffusion/cube_particles.py#L68) — `def sigma_loc(d, spec):` (bis Zeile 81).
- [scripts/diffusion/cube_particles.py:82](../../scripts/diffusion/cube_particles.py#L82) — `def f_hydro(d_particle, phi, cfg):` (bis Zeile 90).
- [scripts/diffusion/cube_particles.py:91](../../scripts/diffusion/cube_particles.py#L91) — `def build_cube(cfg, out, net=None):` (bis Zeile 167).
- [scripts/diffusion/cube_particles.py:168](../../scripts/diffusion/cube_particles.py#L168) — `def run_particle(net, F, cube, d, spec, k, cfg, out):` (bis Zeile 245).
- [scripts/diffusion/cube_particles.py:246](../../scripts/diffusion/cube_particles.py#L246) — `def amsden(rows, key, err, r_f_nm=None):` (bis Zeile 264).
- [scripts/diffusion/cube_particles.py:265](../../scripts/diffusion/cube_particles.py#L265) — `def run(cfg, out, net=None):` (bis Zeile 298).
- [scripts/diffusion/cube_particles.py:299](../../scripts/diffusion/cube_particles.py#L299) — `def main():` (bis Zeile 302).

Importe (deklarierte, Verwendung nicht garantiert):

- [scripts/diffusion/cube_particles.py:29](../../scripts/diffusion/cube_particles.py#L29) `from __future__ import annotations`
- [scripts/diffusion/cube_particles.py:31](../../scripts/diffusion/cube_particles.py#L31) `import json`
- [scripts/diffusion/cube_particles.py:32](../../scripts/diffusion/cube_particles.py#L32) `import pickle`
- [scripts/diffusion/cube_particles.py:33](../../scripts/diffusion/cube_particles.py#L33) `import sys`
- [scripts/diffusion/cube_particles.py:34](../../scripts/diffusion/cube_particles.py#L34) `import time`
- [scripts/diffusion/cube_particles.py:35](../../scripts/diffusion/cube_particles.py#L35) `import warnings`
- [scripts/diffusion/cube_particles.py:36](../../scripts/diffusion/cube_particles.py#L36) `from pathlib import Path`
- [scripts/diffusion/cube_particles.py:38](../../scripts/diffusion/cube_particles.py#L38) `import numpy as np`
- [scripts/diffusion/cube_particles.py:42](../../scripts/diffusion/cube_particles.py#L42) `from hydrosim import config as C  # noqa: E402`
- [scripts/diffusion/cube_particles.py:43](../../scripts/diffusion/cube_particles.py#L43) `from hydrosim.hypopy_bridge import cross_sections`
- [scripts/diffusion/cube_particles.py:72](../../scripts/diffusion/cube_particles.py#L72) `from scripts.diffusion.diffusion_match_chapter import dls`
- [scripts/diffusion/cube_particles.py:83](../../scripts/diffusion/cube_particles.py#L83) `from hydrosim import diffusion`
- [scripts/diffusion/cube_particles.py:94](../../scripts/diffusion/cube_particles.py#L94) `from hydrosim import field, geometry`
- [scripts/diffusion/cube_particles.py:95](../../scripts/diffusion/cube_particles.py#L95) `from hydrosim.network import NetworkParams, build_network, measure_volume_fraction`
- [scripts/diffusion/cube_particles.py:96](../../scripts/diffusion/cube_particles.py#L96) `from hydrosim.hypopy_bridge import cross_sections`
- [scripts/diffusion/cube_particles.py:134](../../scripts/diffusion/cube_particles.py#L134) `from hydrosim import hypopy_bridge as hb`
- [scripts/diffusion/cube_particles.py:170](../../scripts/diffusion/cube_particles.py#L170) `from hydrosim import diffusion, geometry, spt`
- [scripts/diffusion/cube_particles.py:171](../../scripts/diffusion/cube_particles.py#L171) `from scripts.diffusion.diffusion_match_chapter import mean_se`
- [scripts/diffusion/cube_particles.py:250](../../scripts/diffusion/cube_particles.py#L250) `from scripts.diffusion.diffusion_match_chapter import user_amsden`
- [scripts/diffusion/cube_particles.py:267](../../scripts/diffusion/cube_particles.py#L267) `from scripts.diffusion.diffusion_match_chapter import measured`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`it`, `config.py`, `run`, `set`, `elsewhere`, `Cube`, `network`, `sphere`, `throat`, `SIM_CUBE_CUT_STEP_NM`, `particle`, `Einstein`, `Brinkman`, `BD`, `perform_msd_analysis_blur_locerror`, `n`, `noise`, `Summary`, `fit`, `fibrils`, `them`, `cube_particles.py`, `sys.path.insert`, `str`, `Path`, `resolve`, `sys.stdout.reconfigure`, `warnings.filterwarnings`, `default_cfg`, `cube`, `outside`, `params`, `cfg.get`, `sigma_loc`, `sigma`, `float`, `dls`, `sizes.items`, `abs`, `pickle.load`, `open`, `res.get`, `get`, `np.isfinite`, `fit.get`, `ValueError`, `f_hydro`, `np.squeeze`, `diffusion.brinkman_factor`, `build_cube`, `pores`, `in`, `or`, `np.broadcast_to`, `np.asarray`, `json.loads`, `path.read_text`, `path.exists`, `time.time`, `if`, `exists`, `build_network`, `NetworkParams`, `pickle.dump`, `np.allclose`, `measure_volume_fraction`, `net.stats.update`, `SE`, `net.stats.setdefault`, `sum`, `field.full_field`, `astype`, `print`, `F.max`, `np.linalg.norm`, `np.diff`, `zip`, `np.prod`, `np.ascontiguousarray`, `geometry.summary`, `np.histogram`, `np.arange`, `v.max`, `geometry.throat_radius`, `geometry.pore_network`, `np.save`, `lt.astype`, `np.nanmean`, `mean`, `nm`, `len`, `Lv.min`, `tuple`, `cross_sections`, `np.savez_compressed`, `range`, `np.take`, `int`, `round`, `pooled.append`, `hb.batch_unthresholded.lt.local_thickness`, `np.concatenate`, `np.array`, `pooled.max`, `th.tolist`, `tolist`, `np.median`, `lt2.mean`, `lt2.std`, `edm.mean`, `edm.std`, `np.mean`, `path.write_text`, `json.dumps`, `run_particle`, `C.stokes_einstein_nm2_per_s`, `geometry.spanning_fraction`, `diffusion.simulate`, `room`, `diffusion.d_eff_ratio`, `spt.simulate_tracks`, `except`, `np.array_split`, `files.append`, `spt.analyse_blur`, `spt.tracks_dataframe`, `converge`, `failed.append`, `mean_se`, `np.sqrt`, `np.sum`, `amsden`, `script`, `r_f`, `user_amsden`, `key`, `err`, `map`, `A.fit_amsden`, `d.tolist`, `A._fit_xi`, `A._xi_single_point`, `out.mkdir`, `enumerate`, `r.get`, `measured`, `write_text`, `main`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [scripts/diffusion/cube_particles.py:40](../../scripts/diffusion/cube_particles.py#L40) `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- [scripts/diffusion/cube_particles.py:41](../../scripts/diffusion/cube_particles.py#L41) `sys.path.insert(0, str(Path(__file__).resolve().parent))`
- [scripts/diffusion/cube_particles.py:75](../../scripts/diffusion/cube_particles.py#L75) `res = pickle.load(open(C.SPT_RESULT_FILE, "rb"))`
- [scripts/diffusion/cube_particles.py:100](../../scripts/diffusion/cube_particles.py#L100) `cube = json.loads(path.read_text(encoding="utf-8")) if path.exists() else None`
- [scripts/diffusion/cube_particles.py:105](../../scripts/diffusion/cube_particles.py#L105) `net = pickle.load(open(out / "network.pkl", "rb"))`
- [scripts/diffusion/cube_particles.py:110](../../scripts/diffusion/cube_particles.py#L110) `pickle.dump(net, open(out / "network.pkl", "wb"))`
- [scripts/diffusion/cube_particles.py:118](../../scripts/diffusion/cube_particles.py#L118) `pickle.dump(net, open(out / "network.pkl", "wb"))`
- [scripts/diffusion/cube_particles.py:131](../../scripts/diffusion/cube_particles.py#L131) `np.save(out / "lt3d_2nm.npy", lt.astype(np.float16))`
- [scripts/diffusion/cube_particles.py:163](../../scripts/diffusion/cube_particles.py#L163) `path.write_text(json.dumps(cube, indent=1, default=float), encoding="utf-8")`
- [scripts/diffusion/cube_particles.py:174](../../scripts/diffusion/cube_particles.py#L174) `row = json.loads(path.read_text(encoding="utf-8"))`
- [scripts/diffusion/cube_particles.py:190](../../scripts/diffusion/cube_particles.py#L190) `path.write_text(json.dumps(row, indent=1, default=float), encoding="utf-8")`
- [scripts/diffusion/cube_particles.py:199](../../scripts/diffusion/cube_particles.py#L199) `path.write_text(json.dumps(row, indent=1, default=float), encoding="utf-8")`
- [scripts/diffusion/cube_particles.py:209](../../scripts/diffusion/cube_particles.py#L209) `path.write_text(json.dumps(row, indent=1, default=float), encoding="utf-8")`
- [scripts/diffusion/cube_particles.py:222](../../scripts/diffusion/cube_particles.py#L222) `path.write_text(json.dumps(row, indent=1, default=float), encoding="utf-8")`
- [scripts/diffusion/cube_particles.py:239](../../scripts/diffusion/cube_particles.py#L239) `path.write_text(json.dumps(row, indent=1, default=float), encoding="utf-8")`
- [scripts/diffusion/cube_particles.py:268](../../scripts/diffusion/cube_particles.py#L268) `out.mkdir(parents=True, exist_ok=True)`
- [scripts/diffusion/cube_particles.py:289](../../scripts/diffusion/cube_particles.py#L289) `(out / "summary.json").write_text(json.dumps(summary, indent=1, default=float), encoding="utf-8")`

## scripts/diffusion/cube_uncertainty.py

- Modul: `scripts.diffusion.cube_uncertainty`; 116 Textzeilen.
- Ziel: `scripts/network_expansion/generate.py`.
- Einstieg: `if __name__ == "__main__"` vorhanden.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel bis hoch; echte Ablaufsteuerung übernehmen, globale Zustände, Varianten, Cachepfade und Prozessisolation erhalten. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Uncertainty of the 3D pore sizes and of the diffusion of the calibrated cube: network realisations (UNC_SEEDS at
the cube parameters) and the ranges of the calibration (UNC_PHI, UNC_LP_NM, one at a time, other parameters at
the cube values). Per point: periodic cube CUBE_L_NM, exact distance field, cavity size (local thickness),
throat, Brownian dynamics at UNC_DIAMETERS_NM times the Brinkman factor (as cube_measured.py).

Runs from the file; caches CACHE_DIR/unc_*.pkl, output OUTPUT_ROOT/cube_uncertainty (D60) or
OUTPUT_ROOT/<CUBE_STATE>/uncertainty (table, JSON, figure).
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [scripts/diffusion/cube_uncertainty.py:34](../../scripts/diffusion/cube_uncertainty.py#L34) — `def points():` (bis Zeile 40).
- [scripts/diffusion/cube_uncertainty.py:41](../../scripts/diffusion/cube_uncertainty.py#L41) — `def run(kind, phi, lp, seed):` (bis Zeile 76).
- [scripts/diffusion/cube_uncertainty.py:77](../../scripts/diffusion/cube_uncertainty.py#L77) — `def main():` (bis Zeile 113).

Importe (deklarierte, Verwendung nicht garantiert):

- [scripts/diffusion/cube_uncertainty.py:14](../../scripts/diffusion/cube_uncertainty.py#L14) `from __future__ import annotations`
- [scripts/diffusion/cube_uncertainty.py:16](../../scripts/diffusion/cube_uncertainty.py#L16) `import json`
- [scripts/diffusion/cube_uncertainty.py:17](../../scripts/diffusion/cube_uncertainty.py#L17) `import pickle`
- [scripts/diffusion/cube_uncertainty.py:18](../../scripts/diffusion/cube_uncertainty.py#L18) `import sys`
- [scripts/diffusion/cube_uncertainty.py:19](../../scripts/diffusion/cube_uncertainty.py#L19) `import time`
- [scripts/diffusion/cube_uncertainty.py:20](../../scripts/diffusion/cube_uncertainty.py#L20) `import warnings`
- [scripts/diffusion/cube_uncertainty.py:21](../../scripts/diffusion/cube_uncertainty.py#L21) `from pathlib import Path`
- [scripts/diffusion/cube_uncertainty.py:23](../../scripts/diffusion/cube_uncertainty.py#L23) `import numpy as np`
- [scripts/diffusion/cube_uncertainty.py:24](../../scripts/diffusion/cube_uncertainty.py#L24) `import pandas as pd`
- [scripts/diffusion/cube_uncertainty.py:27](../../scripts/diffusion/cube_uncertainty.py#L27) `from hydrosim import config as C  # noqa: E402`
- [scripts/diffusion/cube_uncertainty.py:42](../../scripts/diffusion/cube_uncertainty.py#L42) `from hydrosim import diffusion, field, geometry`
- [scripts/diffusion/cube_uncertainty.py:43](../../scripts/diffusion/cube_uncertainty.py#L43) `from hydrosim.network import NetworkParams, build_network`
- [scripts/diffusion/cube_uncertainty.py:78](../../scripts/diffusion/cube_uncertainty.py#L78) `from hydrosim import plotting as P`
- [scripts/diffusion/cube_uncertainty.py:79](../../scripts/diffusion/cube_uncertainty.py#L79) `from hydrosim.plotting import plt`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`realisations`, `calibration`, `size`, `factor`, `cube_uncertainty`, `uncertainty`, `cube_uncertainty.py`, `sys.path.insert`, `str`, `Path`, `resolve`, `sys.stdout.reconfigure`, `warnings.filterwarnings`, `points`, `run`, `path.exists`, `pickle.load`, `open`, `time.time`, `NetworkParams`, `build_network`, `sum`, `np.linalg.norm`, `np.diff`, `zip`, `in`, `field.full_field`, `astype`, `np.ascontiguousarray`, `geometry.summary`, `list`, `geometry.throat_radius`, `float`, `np.nanmean`, `diffusion.brinkman_factor`, `np.mean`, `F.max`, `diffusion.simulate`, `int`, `diffusion.d_eff_ratio`, `np.squeeze`, `pickle.dump`, `main`, `OUT.mkdir`, `rows.append`, `print`, `join`, `D0`, `pd.DataFrame`, `c.startswith`, `mean`, `std`, `min`, `max`, `df.to_csv`, `write_text`, `json.dumps`, `summary.items`, `P.style`, `plt.subplots`, `np.array`, `enumerate`, `iterrows`, `ax.plot`, `ax.set_yscale`, `P.add_log_minor_ticks`, `ax.set_ylim`, `ax.set_xlabel`, `d`, `ax.set_ylabel`, `ax.legend`, `P.save`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [scripts/diffusion/cube_uncertainty.py:26](../../scripts/diffusion/cube_uncertainty.py#L26) `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- [scripts/diffusion/cube_uncertainty.py:46](../../scripts/diffusion/cube_uncertainty.py#L46) `return pickle.load(open(path, "rb"))`
- [scripts/diffusion/cube_uncertainty.py:73](../../scripts/diffusion/cube_uncertainty.py#L73) `pickle.dump(row, open(path, "wb"))`
- [scripts/diffusion/cube_uncertainty.py:80](../../scripts/diffusion/cube_uncertainty.py#L80) `OUT.mkdir(parents=True, exist_ok=True)`
- [scripts/diffusion/cube_uncertainty.py:93](../../scripts/diffusion/cube_uncertainty.py#L93) `df.to_csv(OUT / "uncertainty_points.csv", index=False)`
- [scripts/diffusion/cube_uncertainty.py:94](../../scripts/diffusion/cube_uncertainty.py#L94) `(OUT / "uncertainty_summary.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")`
- [scripts/diffusion/cube_uncertainty.py:110](../../scripts/diffusion/cube_uncertainty.py#L110) `P.save(fig, OUT / "diffusion_uncertainty.pdf")`

## scripts/diffusion/diffusion_match.py

- Modul: `scripts.diffusion.diffusion_match`; 175 Textzeilen.
- Ziel: `scripts/diffusion/fit_parameters.py`.
- Einstieg: `if __name__ == "__main__"` vorhanden.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel bis hoch; echte Ablaufsteuerung übernehmen, globale Zustände, Varianten, Cachepfade und Prozessisolation erhalten. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Network matched to the measured particle diffusion (user, 2026-10-13): vary fibre volume fraction and fibril (contour)
length (MATCH_POINTS) of the rigid network until D/D0 and the anomalous exponent n of the six SPT particle sizes agree
with the measurement. Every point: periodic cube MATCH_L_NM -> distance field -> 3D pore size -> SPT-like tracks of every
size that fits (hydrosim/spt.py: BD + Brinkman, 60 fps, SPT_SIM_FRAMES frames, SPT_SIM_PARTICLES tracks in
SPT_SIM_GROUPS 'files') -> D_gel / D_water, n, Amsden and exponent fit exactly as amsden_fit.py (functions imported).

Score: sqrt(mean z^2) over D/D0 (35, 50 nm; z with the measured file-to-file SD), n (35, 50 nm; same) and the 100 nm
particles (measured immobile: z = D/D0 / 0.02, PROPOSED tolerance). Output OUTPUT_ROOT/diffusion_match.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [scripts/diffusion/diffusion_match.py:43](../../scripts/diffusion/diffusion_match.py#L43) — `def water_runs(nominal, d, D0):` (bis Zeile 55).
- [scripts/diffusion/diffusion_match.py:56](../../scripts/diffusion/diffusion_match.py#L56) — `def groups(disp, loc=0.0):` (bis Zeile 64).
- [scripts/diffusion/diffusion_match.py:65](../../scripts/diffusion/diffusion_match.py#L65) — `def run_point(phi, lc, maps, nominal):` (bis Zeile 108).
- [scripts/diffusion/diffusion_match.py:109](../../scripts/diffusion/diffusion_match.py#L109) — `def evaluate(pt, water, nominal, xs, dsz, meas):` (bis Zeile 136).
- [scripts/diffusion/diffusion_match.py:137](../../scripts/diffusion/diffusion_match.py#L137) — `def main():` (bis Zeile 172).

Importe (deklarierte, Verwendung nicht garantiert):

- [scripts/diffusion/diffusion_match.py:15](../../scripts/diffusion/diffusion_match.py#L15) `from __future__ import annotations`
- [scripts/diffusion/diffusion_match.py:17](../../scripts/diffusion/diffusion_match.py#L17) `import json`
- [scripts/diffusion/diffusion_match.py:18](../../scripts/diffusion/diffusion_match.py#L18) `import pickle`
- [scripts/diffusion/diffusion_match.py:19](../../scripts/diffusion/diffusion_match.py#L19) `import sys`
- [scripts/diffusion/diffusion_match.py:20](../../scripts/diffusion/diffusion_match.py#L20) `import time`
- [scripts/diffusion/diffusion_match.py:21](../../scripts/diffusion/diffusion_match.py#L21) `import warnings`
- [scripts/diffusion/diffusion_match.py:22](../../scripts/diffusion/diffusion_match.py#L22) `from collections import defaultdict`
- [scripts/diffusion/diffusion_match.py:23](../../scripts/diffusion/diffusion_match.py#L23) `from pathlib import Path`
- [scripts/diffusion/diffusion_match.py:25](../../scripts/diffusion/diffusion_match.py#L25) `import numpy as np`
- [scripts/diffusion/diffusion_match.py:29](../../scripts/diffusion/diffusion_match.py#L29) `from hydrosim import config as C  # noqa: E402`
- [scripts/diffusion/diffusion_match.py:30](../../scripts/diffusion/diffusion_match.py#L30) `from hydrosim.transport_analysis import fit_amsden, fit_exponent, per_file, series, stats  # noqa: E402`
- [scripts/diffusion/diffusion_match.py:31](../../scripts/diffusion/diffusion_match.py#L31) `from hydrosim.transport_analysis import fit_amsden`
- [scripts/diffusion/diffusion_match.py:32](../../scripts/diffusion/diffusion_match.py#L32) `from hydrosim.transport_analysis import fit_exponent`
- [scripts/diffusion/diffusion_match.py:33](../../scripts/diffusion/diffusion_match.py#L33) `from hydrosim.transport_analysis import per_file`
- [scripts/diffusion/diffusion_match.py:34](../../scripts/diffusion/diffusion_match.py#L34) `from hydrosim.transport_analysis import series`
- [scripts/diffusion/diffusion_match.py:35](../../scripts/diffusion/diffusion_match.py#L35) `from hydrosim.transport_analysis import stats`
- [scripts/diffusion/diffusion_match.py:45](../../scripts/diffusion/diffusion_match.py#L45) `from hydrosim import spt`
- [scripts/diffusion/diffusion_match.py:57](../../scripts/diffusion/diffusion_match.py#L57) `from hydrosim import spt`
- [scripts/diffusion/diffusion_match.py:66](../../scripts/diffusion/diffusion_match.py#L66) `from hydrosim import diffusion, field, geometry, spt`
- [scripts/diffusion/diffusion_match.py:67](../../scripts/diffusion/diffusion_match.py#L67) `from hydrosim.network import NetworkParams, build_network`
- [scripts/diffusion/diffusion_match.py:139](../../scripts/diffusion/diffusion_match.py#L139) `from hydro_analysis.core.io import get_dls_reference_maps, get_dls_sizes`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`diffusion`, `fibril`, `length`, `fits`, `amsden_fit.py`, `sqrt`, `D0`, `n`, `particles`, `diffusion_match.py`, `sys.path.insert`, `str`, `Path`, `resolve`, `sys.stdout.reconfigure`, `warnings.filterwarnings`, `water_runs`, `evaluation`, `int`, `path.exists`, `np.load`, `np.full`, `spt.simulate_tracks`, `np.savez_compressed`, `groups`, `np.array_split`, `np.arange`, `spt.analyse`, `spt.tracks_dataframe`, `D.append`, `n.append`, `run_point`, `json.loads`, `path.read_text`, `mkdir`, `time.time`, `NetworkParams`, `build_network`, `pickle.dump`, `open`, `sum`, `np.linalg.norm`, `np.diff`, `zip`, `in`, `field.full_field`, `astype`, `geometry.summary`, `np.ascontiguousarray`, `geometry.throat_radius`, `float`, `np.squeeze`, `diffusion.brinkman_factor`, `np.mean`, `F.max`, `np.nanmean`, `gel.items`, `info.items`, `path.write_text`, `json.dumps`, `evaluate`, `defaultdict`, `items`, `series`, `enumerate`, `np.isfinite`, `stats`, `np.array`, `len`, `np.where`, `np.sqrt`, `np.maximum`, `fit_amsden`, `fit_exponent`, `nominal.index`, `z.append`, `r.tolist`, `e.tolist`, `nm.tolist`, `n_se.tolist`, `np.square`, `main`, `OUT.mkdir`, `get_dls_reference_maps`, `get_dls_sizes`, `sorted`, `sizes.get`, `per_file`, `mr.tolist`, `max`, `mn.tolist`, `mnsd.tolist`, `print`, `round`, `rows.append`, `nm`, `rows.sort`, `write_text`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [scripts/diffusion/diffusion_match.py:27](../../scripts/diffusion/diffusion_match.py#L27) `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- [scripts/diffusion/diffusion_match.py:28](../../scripts/diffusion/diffusion_match.py#L28) `sys.path.insert(0, str(Path(__file__).resolve().parent))`
- [scripts/diffusion/diffusion_match.py:48](../../scripts/diffusion/diffusion_match.py#L48) `return np.load(path)["disp"]`
- [scripts/diffusion/diffusion_match.py:71](../../scripts/diffusion/diffusion_match.py#L71) `return json.loads(path.read_text(encoding="utf-8"))`
- [scripts/diffusion/diffusion_match.py:72](../../scripts/diffusion/diffusion_match.py#L72) `(OUT / name).mkdir(parents=True, exist_ok=True)`
- [scripts/diffusion/diffusion_match.py:78](../../scripts/diffusion/diffusion_match.py#L78) `pickle.dump(net, open(OUT / name / "network.pkl", "wb"))`
- [scripts/diffusion/diffusion_match.py:105](../../scripts/diffusion/diffusion_match.py#L105) `path.write_text(json.dumps(out, indent=1, default=float), encoding="utf-8")`
- [scripts/diffusion/diffusion_match.py:138](../../scripts/diffusion/diffusion_match.py#L138) `sys.path.insert(0, str(C.HYDRO_ANALYSIS_ROOT))`
- [scripts/diffusion/diffusion_match.py:140](../../scripts/diffusion/diffusion_match.py#L140) `OUT.mkdir(parents=True, exist_ok=True)`
- [scripts/diffusion/diffusion_match.py:168](../../scripts/diffusion/diffusion_match.py#L168) `(OUT / "diffusion_match.json").write_text(json.dumps({"measured": meas, "rows": rows}, indent=1, default=float), encoding="utf-8")`

## scripts/diffusion/diffusion_match_chapter.py

- Modul: `scripts.diffusion.diffusion_match_chapter`; 274 Textzeilen.
- Ziel: `scripts/diffusion/fit_parameters.py`.
- Einstieg: `if __name__ == "__main__"` vorhanden.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel bis hoch; echte Ablaufsteuerung übernehmen, globale Zustände, Varianten, Cachepfade und Prozessisolation erhalten. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Network matched to the Amsden fit of the data chapter (user, 2026-10-27): fibril diameter 10 nm (CHAPTER_D_NM, variant
20 nm = literal 'radius 10 nm'), fibre volume fraction phi scanned (CHAPTER_PHI) until the simulated SPT D_eff/D0 of the
35 and 50 nm particles - the inputs of the user's Amsden fit - agree with the measurement; then the pore sizes of the
matched network: 3D maximum inscribed sphere (local thickness, SNOW pore network) and HyPoPy on geometric cross-sections.

Measurement (read-only caches, recomputed here; the values of the data chapter are shown beside them):
  K / D0  per size = fit_results_MSD of msd_20mg_result.pkl (user's pipeline 2026-10-27: general motion-blur + fixed
          sigma model, E046 B) / DLS D0, error propagated with the user's _ratio_with_error;
  xi      = the user's fit_amsden (MSD_Deff_over_D0_vs_Size_20mg_Amsden.py, imported read-only: Amsden 2022 eq 3,
          r_f = 1.5 nm, weighted with absolute errors);
  n       = exponent of the same fit (0.80 / 0.31).
Simulation per network (periodic cube CHAPTER_L_NM, seed CHAPTER_SEED, Lp CUBE_PERSISTENCE_NM, contour CHAPTER_CONTOUR_NM):
  BD + Brinkman (fibril radius d / 2) at 60 fps with continuous exposure SPT_EXPOSURE_MS (motion blur, hydrosim/spt.py),
  Gaussian localisation noise = the measured sigma of each size, SPT_SIM_PARTICLES tracks of SPT_SIM_FRAMES frames in
  SPT_SIM_GROUPS 'files', each evaluated with the user's perform_msd_analysis_blur_locerror (spt.analyse_blur);
  K / D0 = mean K over the files / DLS D0; xi with the user's fit_amsden and the MEASURED error bars as weights (the fit
  sees the simulation with the weighting of the measurement). Checks (not in the score): n, the 100 nm particle (throat
  and spanning share of the accessible space), FRAP d = 9 nm (long-time BD D/D0 x Brinkman, CHAPTER_FRAP).
Score (PROPOSED): sqrt(mean z^2) of K/D0 at 35 and 50 nm, z with the measured error bars. phi* = minimum of the score
interpolated over the scan (log K/D0 linear in phi), recomputed as an extra point and as the final network
(CHAPTER_FINAL_L_NM). Output OUTPUT_ROOT/diffusion_match_chapter.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [scripts/diffusion/diffusion_match_chapter.py:51](../../scripts/diffusion/diffusion_match_chapter.py#L51) — `def user_amsden():` (bis Zeile 60).
- [scripts/diffusion/diffusion_match_chapter.py:61](../../scripts/diffusion/diffusion_match_chapter.py#L61) — `def dls():` (bis Zeile 66).
- [scripts/diffusion/diffusion_match_chapter.py:67](../../scripts/diffusion/diffusion_match_chapter.py#L67) — `def measured():` (bis Zeile 94).
- [scripts/diffusion/diffusion_match_chapter.py:95](../../scripts/diffusion/diffusion_match_chapter.py#L95) — `def spt_files(disp, sigma, seed):` (bis Zeile 104).
- [scripts/diffusion/diffusion_match_chapter.py:105](../../scripts/diffusion/diffusion_match_chapter.py#L105) — `def mean_se(a):` (bis Zeile 110).
- [scripts/diffusion/diffusion_match_chapter.py:111](../../scripts/diffusion/diffusion_match_chapter.py#L111) — `def point_name(d, phi, L, seed):` (bis Zeile 114).
- [scripts/diffusion/diffusion_match_chapter.py:115](../../scripts/diffusion/diffusion_match_chapter.py#L115) — `def run_point(d, phi, L, seed, meas, final=False):` (bis Zeile 217).
- [scripts/diffusion/diffusion_match_chapter.py:218](../../scripts/diffusion/diffusion_match_chapter.py#L218) — `def evaluate(pt, meas):` (bis Zeile 230).
- [scripts/diffusion/diffusion_match_chapter.py:231](../../scripts/diffusion/diffusion_match_chapter.py#L231) — `def best_phi(rows, meas):` (bis Zeile 250).
- [scripts/diffusion/diffusion_match_chapter.py:251](../../scripts/diffusion/diffusion_match_chapter.py#L251) — `def main():` (bis Zeile 271).

Importe (deklarierte, Verwendung nicht garantiert):

- [scripts/diffusion/diffusion_match_chapter.py:28](../../scripts/diffusion/diffusion_match_chapter.py#L28) `from __future__ import annotations`
- [scripts/diffusion/diffusion_match_chapter.py:30](../../scripts/diffusion/diffusion_match_chapter.py#L30) `import json`
- [scripts/diffusion/diffusion_match_chapter.py:31](../../scripts/diffusion/diffusion_match_chapter.py#L31) `import pickle`
- [scripts/diffusion/diffusion_match_chapter.py:32](../../scripts/diffusion/diffusion_match_chapter.py#L32) `import sys`
- [scripts/diffusion/diffusion_match_chapter.py:33](../../scripts/diffusion/diffusion_match_chapter.py#L33) `import time`
- [scripts/diffusion/diffusion_match_chapter.py:34](../../scripts/diffusion/diffusion_match_chapter.py#L34) `import warnings`
- [scripts/diffusion/diffusion_match_chapter.py:35](../../scripts/diffusion/diffusion_match_chapter.py#L35) `from pathlib import Path`
- [scripts/diffusion/diffusion_match_chapter.py:37](../../scripts/diffusion/diffusion_match_chapter.py#L37) `import numpy as np`
- [scripts/diffusion/diffusion_match_chapter.py:41](../../scripts/diffusion/diffusion_match_chapter.py#L41) `from hydrosim import config as C  # noqa: E402`
- [scripts/diffusion/diffusion_match_chapter.py:42](../../scripts/diffusion/diffusion_match_chapter.py#L42) `from hydrosim.hypopy_bridge import cross_sections`
- [scripts/diffusion/diffusion_match_chapter.py:52](../../scripts/diffusion/diffusion_match_chapter.py#L52) `import matplotlib`
- [scripts/diffusion/diffusion_match_chapter.py:57](../../scripts/diffusion/diffusion_match_chapter.py#L57) `import MSD_Deff_over_D0_vs_Size_20mg_Amsden as A`
- [scripts/diffusion/diffusion_match_chapter.py:63](../../scripts/diffusion/diffusion_match_chapter.py#L63) `from hydro_analysis.core.io import get_dls_reference_maps, get_dls_sizes`
- [scripts/diffusion/diffusion_match_chapter.py:97](../../scripts/diffusion/diffusion_match_chapter.py#L97) `from hydrosim import spt`
- [scripts/diffusion/diffusion_match_chapter.py:117](../../scripts/diffusion/diffusion_match_chapter.py#L117) `from hydrosim import diffusion, field, geometry, spt`
- [scripts/diffusion/diffusion_match_chapter.py:118](../../scripts/diffusion/diffusion_match_chapter.py#L118) `from hydrosim.network import NetworkParams, build_network`
- [scripts/diffusion/diffusion_match_chapter.py:119](../../scripts/diffusion/diffusion_match_chapter.py#L119) `from hydrosim.hypopy_bridge import cross_sections`
- [scripts/diffusion/diffusion_match_chapter.py:154](../../scripts/diffusion/diffusion_match_chapter.py#L154) `from hydrosim import hypopy_bridge as hb`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`chapter`, `nm`, `scanned`, `sphere`, `Measurement`, `msd_20mg_result.pkl`, `fit_amsden`, `fit`, `network`, `Brinkman`, `SPT_EXPOSURE_MS`, `perform_msd_analysis_blur_locerror`, `weights`, `Checks`, `particle`, `Score`, `sqrt`, `scan`, `diffusion_match_chapter.py`, `sys.path.insert`, `str`, `Path`, `resolve`, `sys.stdout.reconfigure`, `warnings.filterwarnings`, `data`, `immobile`, `user_amsden`, `matplotlib.use`, `in`, `dls`, `get_dls_reference_maps`, `get_dls_sizes`, `measured`, `pickle.load`, `open`, `float`, `zip`, `A._ratio_with_error`, `list`, `A.fit_amsden`, `np.array`, `tolist`, `files.values`, `f.get`, `map`, `append`, `sum`, `w.sum`, `spt_files`, `np.array_split`, `np.arange`, `rows.append`, `spt.analyse_blur`, `spt.tracks_dataframe`, `int`, `mean_se`, `np.asarray`, `np.isfinite`, `return`, `a.mean`, `a.std`, `np.sqrt`, `len`, `else`, `point_name`, `run_point`, `SPT`, `path.exists`, `json.loads`, `path.read_text`, `folder.mkdir`, `time.time`, `NetworkParams`, `build_network`, `pickle.dump`, `np.linalg.norm`, `np.diff`, `field.full_field`, `astype`, `print`, `np.ascontiguousarray`, `geometry.summary`, `np.histogram`, `v.max`, `geometry.throat_radius`, `np.nanmean`, `th.tolist`, `sections`, `cross_sections`, `tuple`, `lt2.mean`, `lt2.std`, `edm.mean`, `edm.std`, `np.mean`, `np.savez_compressed`, `range`, `np.take`, `round`, `pooled.append`, `hb_lt.local_thickness`, `np.concatenate`, `pooled.max`, `geometry.pore_network`, `mean`, `np.median`, `np.save`, `lt.astype`, `np.squeeze`, `diffusion.brinkman_factor`, `F.max`, `spt.simulate_tracks`, `np.sum`, `except`, `D0`, `diffusion.simulate`, `diffusion.d_eff_ratio`, `next`, `bool`, `evaluate`, `path.write_text`, `json.dumps`, `get`, `np.all`, `z.tolist`, `best_phi`, `phi`, `sorted`, `np.linspace`, `ph.min`, `ph.max`, `enumerate`, `max`, `zz.append`, `np.exp`, `np.interp`, `np.log`, `np.square`, `ok.sum`, `np.argsort`, `min`, `np.argmin`, `score.min`, `main`, `OUT.mkdir`, `write_text`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [scripts/diffusion/diffusion_match_chapter.py:39](../../scripts/diffusion/diffusion_match_chapter.py#L39) `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- [scripts/diffusion/diffusion_match_chapter.py:40](../../scripts/diffusion/diffusion_match_chapter.py#L40) `sys.path.insert(0, str(Path(__file__).resolve().parent))`
- [scripts/diffusion/diffusion_match_chapter.py:55](../../scripts/diffusion/diffusion_match_chapter.py#L55) `if str(p) not in sys.path:`
- [scripts/diffusion/diffusion_match_chapter.py:56](../../scripts/diffusion/diffusion_match_chapter.py#L56) `sys.path.insert(0, str(p))`
- [scripts/diffusion/diffusion_match_chapter.py:62](../../scripts/diffusion/diffusion_match_chapter.py#L62) `sys.path.insert(0, str(C.HYDRO_ANALYSIS_ROOT))`
- [scripts/diffusion/diffusion_match_chapter.py:70](../../scripts/diffusion/diffusion_match_chapter.py#L70) `res = pickle.load(open(C.SPT_RESULT_FILE, "rb"))`
- [scripts/diffusion/diffusion_match_chapter.py:83](../../scripts/diffusion/diffusion_match_chapter.py#L83) `files = pickle.load(open(C.SPT_FILES_GEL, "rb"))`
- [scripts/diffusion/diffusion_match_chapter.py:124](../../scripts/diffusion/diffusion_match_chapter.py#L124) `return json.loads(path.read_text(encoding="utf-8"))`
- [scripts/diffusion/diffusion_match_chapter.py:125](../../scripts/diffusion/diffusion_match_chapter.py#L125) `folder.mkdir(parents=True, exist_ok=True)`
- [scripts/diffusion/diffusion_match_chapter.py:131](../../scripts/diffusion/diffusion_match_chapter.py#L131) `pickle.dump(net, open(folder / "network.pkl", "wb"))`
- [scripts/diffusion/diffusion_match_chapter.py:169](../../scripts/diffusion/diffusion_match_chapter.py#L169) `np.save(folder / "lt3d_2nm.npy", lt.astype(np.float16))`
- [scripts/diffusion/diffusion_match_chapter.py:210](../../scripts/diffusion/diffusion_match_chapter.py#L210) `path.write_text(json.dumps(out, indent=1, default=float), encoding="utf-8")`
- [scripts/diffusion/diffusion_match_chapter.py:252](../../scripts/diffusion/diffusion_match_chapter.py#L252) `OUT.mkdir(parents=True, exist_ok=True)`
- [scripts/diffusion/diffusion_match_chapter.py:254](../../scripts/diffusion/diffusion_match_chapter.py#L254) `(OUT / "measured.json").write_text(json.dumps(meas, indent=1, default=float), encoding="utf-8")`
- [scripts/diffusion/diffusion_match_chapter.py:268](../../scripts/diffusion/diffusion_match_chapter.py#L268) `(OUT / "summary.json").write_text(json.dumps(summary, indent=1, default=float), encoding="utf-8")`

## scripts/diffusion/diffusion_match_loc.py

- Modul: `scripts.diffusion.diffusion_match_loc`; 76 Textzeilen.
- Ziel: `scripts/diffusion/fit_parameters.py`.
- Einstieg: `if __name__ == "__main__"` vorhanden.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel bis hoch; echte Ablaufsteuerung übernehmen, globale Zustände, Varianten, Cachepfade und Prozessisolation erhalten. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Does the measured localisation error explain the measured anomalous exponent? For selected networks of the diffusion
match (diffusion_match.py), the tracks of 35 and 50 nm particles are simulated again (same network, same settings) and
evaluated without and with Gaussian localisation noise equal to the measured sigma_loc of each size (from the
intercept of the user's linear MSD fit, msd_20mg_result.pkl). Output OUTPUT_ROOT/diffusion_match/loc_error.json.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [scripts/diffusion/diffusion_match_loc.py:33](../../scripts/diffusion/diffusion_match_loc.py#L33) — `def main():` (bis Zeile 73).

Importe (deklarierte, Verwendung nicht garantiert):

- [scripts/diffusion/diffusion_match_loc.py:11](../../scripts/diffusion/diffusion_match_loc.py#L11) `from __future__ import annotations`
- [scripts/diffusion/diffusion_match_loc.py:13](../../scripts/diffusion/diffusion_match_loc.py#L13) `import json`
- [scripts/diffusion/diffusion_match_loc.py:14](../../scripts/diffusion/diffusion_match_loc.py#L14) `import pickle`
- [scripts/diffusion/diffusion_match_loc.py:15](../../scripts/diffusion/diffusion_match_loc.py#L15) `import sys`
- [scripts/diffusion/diffusion_match_loc.py:16](../../scripts/diffusion/diffusion_match_loc.py#L16) `import warnings`
- [scripts/diffusion/diffusion_match_loc.py:17](../../scripts/diffusion/diffusion_match_loc.py#L17) `from pathlib import Path`
- [scripts/diffusion/diffusion_match_loc.py:19](../../scripts/diffusion/diffusion_match_loc.py#L19) `import numpy as np`
- [scripts/diffusion/diffusion_match_loc.py:23](../../scripts/diffusion/diffusion_match_loc.py#L23) `from hydrosim import config as C  # noqa: E402`
- [scripts/diffusion/diffusion_match_loc.py:24](../../scripts/diffusion/diffusion_match_loc.py#L24) `from hydrosim.transport_analysis import stats  # noqa: E402`
- [scripts/diffusion/diffusion_match_loc.py:25](../../scripts/diffusion/diffusion_match_loc.py#L25) `from scripts.diffusion.diffusion_match import OUT, groups, water_runs  # noqa: E402`
- [scripts/diffusion/diffusion_match_loc.py:26](../../scripts/diffusion/diffusion_match_loc.py#L26) `from hydrosim.transport_analysis import stats`
- [scripts/diffusion/diffusion_match_loc.py:34](../../scripts/diffusion/diffusion_match_loc.py#L34) `from hydrosim import diffusion, field, spt`
- [scripts/diffusion/diffusion_match_loc.py:36](../../scripts/diffusion/diffusion_match_loc.py#L36) `from hydro_analysis.core.io import get_dls_reference_maps`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`match`, `again`, `size`, `diffusion_match_loc.py`, `sys.path.insert`, `str`, `Path`, `resolve`, `sys.stdout.reconfigure`, `warnings.filterwarnings`, `main`, `get_dls_reference_maps`, `pickle.load`, `open`, `field.full_field`, `astype`, `in`, `float`, `np.squeeze`, `diffusion.brinkman_factor`, `int`, `path.exists`, `np.load`, `spt.simulate_tracks`, `np.savez_compressed`, `water_runs`, `groups`, `stats`, `print`, `write_text`, `json.dumps`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [scripts/diffusion/diffusion_match_loc.py:21](../../scripts/diffusion/diffusion_match_loc.py#L21) `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- [scripts/diffusion/diffusion_match_loc.py:22](../../scripts/diffusion/diffusion_match_loc.py#L22) `sys.path.insert(0, str(Path(__file__).resolve().parent))`
- [scripts/diffusion/diffusion_match_loc.py:35](../../scripts/diffusion/diffusion_match_loc.py#L35) `sys.path.insert(0, str(C.HYDRO_ANALYSIS_ROOT))`
- [scripts/diffusion/diffusion_match_loc.py:38](../../scripts/diffusion/diffusion_match_loc.py#L38) `meas = pickle.load(open(C.SPT_RESULT_FILE, "rb"))`
- [scripts/diffusion/diffusion_match_loc.py:41](../../scripts/diffusion/diffusion_match_loc.py#L41) `net = pickle.load(open(OUT / name / "network.pkl", "rb"))`
- [scripts/diffusion/diffusion_match_loc.py:50](../../scripts/diffusion/diffusion_match_loc.py#L50) `disp = np.load(path)["disp"]`
- [scripts/diffusion/diffusion_match_loc.py:70](../../scripts/diffusion/diffusion_match_loc.py#L70) `(OUT / "loc_error.json").write_text(json.dumps(res, indent=1, default=float), encoding="utf-8")`

## scripts/diffusion/dynamic_scan.py

- Modul: `scripts.diffusion.dynamic_scan`; 91 Textzeilen.
- Ziel: `scripts/diffusion/dynamic.py`.
- Einstieg: `if __name__ == "__main__"` vorhanden.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel bis hoch; echte Ablaufsteuerung übernehmen, globale Zustände, Varianten, Cachepfade und Prozessisolation erhalten. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Dynamic network scan (docs/task_dynamic_network.md, user 2026-10-13): Monte-Carlo jitter of the fibrils of the calibrated
cube (DYN_JITTER_NM) with dynamic bonds (open with DYN_P_OPEN per breaking move, every new contact binds), and the rigid
scaffold (jitter 0) as reference. Spheres of the SPT sizes (DYN_SPHERES) move by MC steps of DYN_SPHERE_STEP_NM;
D/D0 and the anomalous exponent from the time-averaged MSD pooled over DYN_SEEDS runs (hydrosim/dynamic.py).
Runs in parallel processes; each run cached as npz. Output OUTPUT_ROOT/<CUBE_STATE>/dynamic.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [scripts/diffusion/dynamic_scan.py:32](../../scripts/diffusion/dynamic_scan.py#L32) — `def configs():` (bis Zeile 37).
- [scripts/diffusion/dynamic_scan.py:38](../../scripts/diffusion/dynamic_scan.py#L38) — `def one(args):` (bis Zeile 52).
- [scripts/diffusion/dynamic_scan.py:53](../../scripts/diffusion/dynamic_scan.py#L53) — `def load(path):` (bis Zeile 57).
- [scripts/diffusion/dynamic_scan.py:58](../../scripts/diffusion/dynamic_scan.py#L58) — `def main():` (bis Zeile 88).

Importe (deklarierte, Verwendung nicht garantiert):

- [scripts/diffusion/dynamic_scan.py:12](../../scripts/diffusion/dynamic_scan.py#L12) `from __future__ import annotations`
- [scripts/diffusion/dynamic_scan.py:14](../../scripts/diffusion/dynamic_scan.py#L14) `import json`
- [scripts/diffusion/dynamic_scan.py:15](../../scripts/diffusion/dynamic_scan.py#L15) `import pickle`
- [scripts/diffusion/dynamic_scan.py:16](../../scripts/diffusion/dynamic_scan.py#L16) `import sys`
- [scripts/diffusion/dynamic_scan.py:17](../../scripts/diffusion/dynamic_scan.py#L17) `import time`
- [scripts/diffusion/dynamic_scan.py:18](../../scripts/diffusion/dynamic_scan.py#L18) `import warnings`
- [scripts/diffusion/dynamic_scan.py:19](../../scripts/diffusion/dynamic_scan.py#L19) `from concurrent.futures import ProcessPoolExecutor`
- [scripts/diffusion/dynamic_scan.py:20](../../scripts/diffusion/dynamic_scan.py#L20) `from pathlib import Path`
- [scripts/diffusion/dynamic_scan.py:22](../../scripts/diffusion/dynamic_scan.py#L22) `import numpy as np`
- [scripts/diffusion/dynamic_scan.py:25](../../scripts/diffusion/dynamic_scan.py#L25) `from hydrosim import config as C  # noqa: E402`
- [scripts/diffusion/dynamic_scan.py:40](../../scripts/diffusion/dynamic_scan.py#L40) `from hydrosim import dynamic as DY`
- [scripts/diffusion/dynamic_scan.py:59](../../scripts/diffusion/dynamic_scan.py#L59) `from hydrosim import dynamic as DY`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`scan`, `cube`, `bonds`, `scaffold`, `sizes`, `runs`, `dynamic_scan.py`, `sys.path.insert`, `str`, `Path`, `resolve`, `warnings.filterwarnings`, `configs`, `one`, `path.exists`, `pickle.load`, `open`, `time.time`, `DY.run`, `np.savez_compressed`, `load`, `np.load`, `float`, `main`, `sys.stdout.reconfigure`, `OUT.mkdir`, `ProcessPoolExecutor`, `min`, `len`, `enumerate`, `ex.map`, `print`, `np.mean`, `max`, `DY.tamsd_analysis`, `rows.append`, `join`, `write_text`, `json.dumps`, `C.DYN_SPHERES.items`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [scripts/diffusion/dynamic_scan.py:3](../../scripts/diffusion/dynamic_scan.py#L3) `cube (DYN_JITTER_NM) with dynamic bonds (open with DYN_P_OPEN per breaking move, every new contact binds), and the rigid`
- [scripts/diffusion/dynamic_scan.py:24](../../scripts/diffusion/dynamic_scan.py#L24) `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- [scripts/diffusion/dynamic_scan.py:44](../../scripts/diffusion/dynamic_scan.py#L44) `net = pickle.load(open(C.CACHE_DIR / f"cube_{C.CUBE_STATE}_network.pkl", "rb"))`
- [scripts/diffusion/dynamic_scan.py:53](../../scripts/diffusion/dynamic_scan.py#L53) `def load(path):`
- [scripts/diffusion/dynamic_scan.py:54](../../scripts/diffusion/dynamic_scan.py#L54) `z = np.load(path)`
- [scripts/diffusion/dynamic_scan.py:61](../../scripts/diffusion/dynamic_scan.py#L61) `OUT.mkdir(parents=True, exist_ok=True)`
- [scripts/diffusion/dynamic_scan.py:69](../../scripts/diffusion/dynamic_scan.py#L69) `runs = [load(OUT / f"run_j{j:g}_p{p:g}_s{s}.npz") for s in SEEDS]`
- [scripts/diffusion/dynamic_scan.py:82](../../scripts/diffusion/dynamic_scan.py#L82) `(OUT / "dynamic_scan.json").write_text(json.dumps({"rows": rows, "sweeps": C.DYN_SWEEPS, "seeds": SEEDS,`

## scripts/diffusion/spt_comparison.py

- Modul: `scripts.diffusion.spt_comparison`; 150 Textzeilen.
- Ziel: `scripts/diffusion/fit_parameters.py`.
- Einstieg: `if __name__ == "__main__"` vorhanden.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel bis hoch; echte Ablaufsteuerung übernehmen, globale Zustände, Varianten, Cachepfade und Prozessisolation erhalten. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Comparison of the simulated particle diffusion with the measured one (SPT, 20 mg/mL) and a diagnostic of the
assumption "no swelling or shrinking" (user, 2026-10-12): at which fibre volume fraction does a network of the
calibrated kind (9 nm fibrils, Lp CUBE_PERSISTENCE_NM, isotropic) give the measured D/D0?

Measured: D_eff (SPT, MSD fit, trajectory-weighted, SPT_RESULT_FILE, read-only) / D0 (DLS, water) per particle
size, with Gaussian ratio-error propagation, as Hydrogel-Data-Analysis
MSD_Deff_over_D0_vs_Size_20mg_WeightedAvg.py (re-implemented here: two lines, the file is not imported).
Simulated: for every phi in SPT_SCAN_PHI a periodic cube CUBE_L_NM, exact distance field, Brownian dynamics
(steric D/D0) at the DLS diameters of the measured sizes, times the Brinkman factor (hydrodynamic).

Runs from the file; caches in CACHE_DIR/spt_scan_*.pkl, output OUTPUT_ROOT/spt_comparison.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [scripts/diffusion/spt_comparison.py:38](../../scripts/diffusion/spt_comparison.py#L38) — `def measured_spt():` (bis Zeile 58).
- [scripts/diffusion/spt_comparison.py:59](../../scripts/diffusion/spt_comparison.py#L59) — `def scan_point(phi, diameters):` (bis Zeile 89).
- [scripts/diffusion/spt_comparison.py:90](../../scripts/diffusion/spt_comparison.py#L90) — `def main():` (bis Zeile 147).

Importe (deklarierte, Verwendung nicht garantiert):

- [scripts/diffusion/spt_comparison.py:18](../../scripts/diffusion/spt_comparison.py#L18) `from __future__ import annotations`
- [scripts/diffusion/spt_comparison.py:20](../../scripts/diffusion/spt_comparison.py#L20) `import json`
- [scripts/diffusion/spt_comparison.py:21](../../scripts/diffusion/spt_comparison.py#L21) `import pickle`
- [scripts/diffusion/spt_comparison.py:22](../../scripts/diffusion/spt_comparison.py#L22) `import sys`
- [scripts/diffusion/spt_comparison.py:23](../../scripts/diffusion/spt_comparison.py#L23) `import time`
- [scripts/diffusion/spt_comparison.py:24](../../scripts/diffusion/spt_comparison.py#L24) `import warnings`
- [scripts/diffusion/spt_comparison.py:25](../../scripts/diffusion/spt_comparison.py#L25) `from pathlib import Path`
- [scripts/diffusion/spt_comparison.py:27](../../scripts/diffusion/spt_comparison.py#L27) `import numpy as np`
- [scripts/diffusion/spt_comparison.py:28](../../scripts/diffusion/spt_comparison.py#L28) `import pandas as pd`
- [scripts/diffusion/spt_comparison.py:31](../../scripts/diffusion/spt_comparison.py#L31) `from hydrosim import config as C  # noqa: E402`
- [scripts/diffusion/spt_comparison.py:40](../../scripts/diffusion/spt_comparison.py#L40) `from hydro_analysis.core.io import get_dls_reference_maps, get_dls_sizes`
- [scripts/diffusion/spt_comparison.py:60](../../scripts/diffusion/spt_comparison.py#L60) `from hydrosim import diffusion, field`
- [scripts/diffusion/spt_comparison.py:61](../../scripts/diffusion/spt_comparison.py#L61) `from hydrosim.network import NetworkParams, build_network`
- [scripts/diffusion/spt_comparison.py:91](../../scripts/diffusion/spt_comparison.py#L91) `from hydrosim import plotting as P`
- [scripts/diffusion/spt_comparison.py:92](../../scripts/diffusion/spt_comparison.py#L92) `from hydrosim.plotting import plt`
- [scripts/diffusion/spt_comparison.py:126](../../scripts/diffusion/spt_comparison.py#L126) `from hydro_analysis.core.io import get_dls_labels`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`one`, `kind`, `D_eff`, `D0`, `MSD_Deff_over_D0_vs_Size_20mg_WeightedAvg.py`, `dynamics`, `factor`, `spt_comparison.py`, `sys.path.insert`, `str`, `Path`, `resolve`, `sys.stdout.reconfigure`, `warnings.filterwarnings`, `measured_spt`, `open`, `pickle.load`, `get_dls_reference_maps`, `get_dls_sizes`, `sorted`, `get`, `fit.get`, `np.isfinite`, `rows.append`, `float`, `sizes.get`, `np.sqrt`, `pd.DataFrame`, `scan_point`, `path.exists`, `time.time`, `NetworkParams`, `build_network`, `field.full_field`, `astype`, `diffusion.brinkman_factor`, `np.mean`, `F.max`, `diffusion.simulate`, `int`, `diffusion.d_eff_ratio`, `np.squeeze`, `pickle.dump`, `main`, `OUT.mkdir`, `print`, `meas.round`, `to_string`, `list`, `join`, `meas.iterrows`, `np.isclose`, `sort_values`, `np.log`, `np.maximum`, `to_numpy`, `range`, `len`, `np.interp`, `est.append`, `est.to_string`, `pd.ExcelWriter`, `meas.to_excel`, `sim.to_excel`, `est.to_excel`, `write_text`, `json.dumps`, `meas.to_dict`, `sim.to_dict`, `est.to_dict`, `get_dls_labels`, `items`, `P.style`, `plt.subplots`, `P.size_color`, `ax.plot`, `ax.axhspan`, `ax.axhline`, `ax.axvline`, `ax.set_yscale`, `P.add_log_minor_ticks`, `ax.set_ylim`, `ax.set_xlabel`, `ax.set_ylabel`, `ax.legend`, `P.save`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [scripts/diffusion/spt_comparison.py:30](../../scripts/diffusion/spt_comparison.py#L30) `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- [scripts/diffusion/spt_comparison.py:39](../../scripts/diffusion/spt_comparison.py#L39) `sys.path.insert(0, str(C.HYDRO_ANALYSIS_ROOT))`
- [scripts/diffusion/spt_comparison.py:41](../../scripts/diffusion/spt_comparison.py#L41) `with open(C.SPT_RESULT_FILE, "rb") as fh:`
- [scripts/diffusion/spt_comparison.py:42](../../scripts/diffusion/spt_comparison.py#L42) `res = pickle.load(fh)`
- [scripts/diffusion/spt_comparison.py:64](../../scripts/diffusion/spt_comparison.py#L64) `return pickle.load(open(path, "rb"))`
- [scripts/diffusion/spt_comparison.py:86](../../scripts/diffusion/spt_comparison.py#L86) `pickle.dump(out, open(path, "wb"))`
- [scripts/diffusion/spt_comparison.py:93](../../scripts/diffusion/spt_comparison.py#L93) `OUT.mkdir(parents=True, exist_ok=True)`
- [scripts/diffusion/spt_comparison.py:120](../../scripts/diffusion/spt_comparison.py#L120) `meas.to_excel(xw, sheet_name="measured_spt", index=False)`
- [scripts/diffusion/spt_comparison.py:121](../../scripts/diffusion/spt_comparison.py#L121) `sim.to_excel(xw, sheet_name="simulated_scan", index=False)`
- [scripts/diffusion/spt_comparison.py:122](../../scripts/diffusion/spt_comparison.py#L122) `est.to_excel(xw, sheet_name="phi_matching", index=False)`
- [scripts/diffusion/spt_comparison.py:123](../../scripts/diffusion/spt_comparison.py#L123) `(OUT / "spt_comparison.json").write_text(json.dumps({"measured": meas.to_dict("records"), "simulated": sim.to_dict("records"),`
- [scripts/diffusion/spt_comparison.py:125](../../scripts/diffusion/spt_comparison.py#L125) `sys.path.insert(0, str(C.HYDRO_ANALYSIS_ROOT))`
- [scripts/diffusion/spt_comparison.py:144](../../scripts/diffusion/spt_comparison.py#L144) `P.save(fig, OUT / "spt_vs_simulation_phi_scan.pdf")`

## scripts/diffusion/__init__.py

- Modul: `scripts.diffusion.__init__`; 2 Textzeilen.
- Ziel: `scripts/diffusion/__init__.py`.
- Einstieg: Kein __main__-Guard erkannt; Bibliothek/Test/Hilfsmodul.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel bis hoch; echte Ablaufsteuerung übernehmen, globale Zustände, Varianten, Cachepfade und Prozessisolation erhalten. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Brownian dynamics, SPT and transport fits. Entrypoints run from the file without arguments.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

Keine erkannt.

Importe (deklarierte, Verwendung nicht garantiert):

Keine erkannt.

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):



Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

Kein Ausdruck durch Suchmuster erkannt; kein Nachweis von Nebenwirkungsfreiheit.

## scripts/expansion/expansion_diffusion.py

- Modul: `scripts.expansion.expansion_diffusion`; 100 Textzeilen.
- Ziel: `scripts/diffusion/simulate.py`.
- Einstieg: `if __name__ == "__main__"` vorhanden.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel bis hoch; echte Ablaufsteuerung übernehmen, globale Zustände, Varianten, Cachepfade und Prozessisolation erhalten. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Diffusion through the expanded gel (user, 2026-11-10, docs/task_data_chapter_expansion.md: "dem Aufblähen wie die Partikel durch das
Gel diffundieren"). Reads the expanded SEM cubes of expansion_network.py (OUTPUT_ROOT/expansion/cube_networks/<variant>_lam<lambda>.pkl,
variants EXPAND_CUBE_VARIANTS, one per phi of EXPAND_CUBE_PHI; lambda = 1 only once) and runs every one through cube_particles.run: 3D pores, HyPoPy d_EDM
on the cross-sections, long-time BD and SPT-like tracks of SIM_CUBE_PARTICLES (user's pipeline), Amsden fit (r_f = d / 2 = 4.5 nm and
the user's r_f).
The distance field needs a box edge that is a whole number of grid steps: every network is scaled by kappa = round(lambda L) / (lambda L)
(|kappa - 1| <= 0.002, stored as 'grid_kappa'); its volume fraction is measured again (Monte Carlo) by cube_particles.
Output OUTPUT_ROOT/expansion/diffusion/<name>/ (cube_particles layout) and expansion/diffusion/expansion_diffusion.json.
Figure: 2_parameters_visualisation/figures_data_chapter.py (expansion_diffusion.pdf).
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [scripts/expansion/expansion_diffusion.py:40](../../scripts/expansion/expansion_diffusion.py#L40) — `def on_grid(net, h=C.FIELD_H_NM):` (bis Zeile 51).
- [scripts/expansion/expansion_diffusion.py:52](../../scripts/expansion/expansion_diffusion.py#L52) — `def main():` (bis Zeile 97).
- [scripts/expansion/expansion_diffusion.py:82](../../scripts/expansion/expansion_diffusion.py#L82) — `def xi(key):` (bis Zeile 84).

Importe (deklarierte, Verwendung nicht garantiert):

- [scripts/expansion/expansion_diffusion.py:16](../../scripts/expansion/expansion_diffusion.py#L16) `from __future__ import annotations`
- [scripts/expansion/expansion_diffusion.py:18](../../scripts/expansion/expansion_diffusion.py#L18) `import json`
- [scripts/expansion/expansion_diffusion.py:19](../../scripts/expansion/expansion_diffusion.py#L19) `import pickle`
- [scripts/expansion/expansion_diffusion.py:20](../../scripts/expansion/expansion_diffusion.py#L20) `import re`
- [scripts/expansion/expansion_diffusion.py:21](../../scripts/expansion/expansion_diffusion.py#L21) `import sys`
- [scripts/expansion/expansion_diffusion.py:22](../../scripts/expansion/expansion_diffusion.py#L22) `import time`
- [scripts/expansion/expansion_diffusion.py:23](../../scripts/expansion/expansion_diffusion.py#L23) `from dataclasses import replace`
- [scripts/expansion/expansion_diffusion.py:24](../../scripts/expansion/expansion_diffusion.py#L24) `from pathlib import Path`
- [scripts/expansion/expansion_diffusion.py:26](../../scripts/expansion/expansion_diffusion.py#L26) `import numpy as np`
- [scripts/expansion/expansion_diffusion.py:31](../../scripts/expansion/expansion_diffusion.py#L31) `from hydrosim import config as C  # noqa: E402`
- [scripts/expansion/expansion_diffusion.py:32](../../scripts/expansion/expansion_diffusion.py#L32) `from hydrosim.network import Network  # noqa: E402`
- [scripts/expansion/expansion_diffusion.py:33](../../scripts/expansion/expansion_diffusion.py#L33) `from scripts.diffusion import cube_particles as CP  # noqa: E402`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`gel`, `expansion_network.py`, `SIM_CUBE_PARTICLES`, `fit`, `round`, `again`, `figures_data_chapter.py`, `expansion_diffusion.py`, `sys.path.insert`, `str`, `Path`, `resolve`, `sys.stdout.reconfigure`, `on_grid`, `steps`, `kappa`, `np.asarray`, `np.round`, `replace`, `tuple`, `float`, `net.stats.items`, `in`, `SE`, `np.allclose`, `Network`, `main`, `OUT.mkdir`, `v.replace`, `SRC.glob`, `re.search`, `lam`, `group`, `jobs.append`, `FileNotFoundError`, `jobs.sort`, `C.EXPAND_CUBE_VARIANTS.index`, `json.loads`, `path.read_text`, `path.exists`, `time.time`, `pickle.load`, `open`, `CP.default_cfg`, `cfg.update`, `print`, `nm`, `CP.run`, `xi`, `s.get`, `rows.sort`, `path.write_text`, `json.dumps`, `list`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [scripts/expansion/expansion_diffusion.py:28](../../scripts/expansion/expansion_diffusion.py#L28) `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- [scripts/expansion/expansion_diffusion.py:29](../../scripts/expansion/expansion_diffusion.py#L29) `sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "diffusion"))  # script dependency`
- [scripts/expansion/expansion_diffusion.py:30](../../scripts/expansion/expansion_diffusion.py#L30) `sys.path.insert(0, str(Path(__file__).resolve().parent))`
- [scripts/expansion/expansion_diffusion.py:53](../../scripts/expansion/expansion_diffusion.py#L53) `OUT.mkdir(parents=True, exist_ok=True)`
- [scripts/expansion/expansion_diffusion.py:66](../../scripts/expansion/expansion_diffusion.py#L66) `rows = json.loads(path.read_text(encoding="utf-8"))["rows"] if path.exists() else []`
- [scripts/expansion/expansion_diffusion.py:72](../../scripts/expansion/expansion_diffusion.py#L72) `net, kappa = on_grid(pickle.load(open(f, "rb")))`
- [scripts/expansion/expansion_diffusion.py:92](../../scripts/expansion/expansion_diffusion.py#L92) `path.write_text(json.dumps({"variants": list(C.EXPAND_CUBE_VARIANTS), "state": C.EXPAND_CUBE_STATE,`

## scripts/expansion/expansion_network.py

- Modul: `scripts.expansion.expansion_network`; 262 Textzeilen.
- Ziel: `scripts/network_expansion/expand.py`.
- Einstieg: `if __name__ == "__main__"` vorhanden.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel bis hoch; echte Ablaufsteuerung übernehmen, globale Zustände, Varianten, Cachepfade und Prozessisolation erhalten. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Artificial expansion of the network (user, 2026-11-10, docs/task_data_chapter_expansion.md), geometry part (hydrosim/expand.py).

A  Experimental network geometry: the 3D reconstructions of the 7 BSE 20 mg/mL images (Rekonstruktion_Batch, read-only):
   fibrils = chains of rods joined by recon/fibrils.link (cache fibrils.pkl), x, y in nm, depth below the top layer in nm
   (report_batch.rod_depth_lines, fibril thickness 9 nm); junctions = axes closer than EXPAND_CONTACT_FACTOR x 9 nm (the contact rule
   of the reconstruction statistics). Inventory: fibril lengths, segments between junctions (contour, end-to-end, slack), curvature on
   EXPAND_CURV_SCALES_NM, junction degree, components, Maxwell counts, phi of the slab (field of view x visible depth).
   Expansion of the open slab (beads within EXPAND_ANCHOR_MARGIN_NM of a face follow the affine map) over a lambda grid up to beyond the
   factor of the cube: all EXPAND_WEIGHTS variants for EXPAND_DETAIL_IMAGE, "balanced", EXPAND_FIGURE_VARIANT and "contacts released"
   for the others. Residuals of the open slab count only elements with at least one free (non-anchor) bead.
B  The periodic SEM cube EXPAND_CUBE_STATE (phi 0.12, d 9 nm; the 3D stand-in of the experimental network, calibrated against the
   reconstruction statistics incl. its detection losses): chains = fibrils and end bridges, junctions by the same contact rule;
   expansion of the box for all variants to the lambdas of EXPAND_CUBE_PHI, lambda = (phi_MC(1) / phi)^(1/3) with phi_MC the Monte-Carlo
   volume fraction of the tube union; the expanded networks of EXPAND_CUBE_VARIANTS are written for expansion_diffusion.py.
Factor of the expansion: lambda_20mg = (phi0 / EXPAND_PHI_TARGET)^(1/3), given for the reconstructed slab, its core (middle half of
D_vis, network_statistics_20mg.json) and the cube.

Every (network, variant) pair is one task in its own process (numpy is single-threaded here); results cached in OUTPUT_ROOT/expansion/
tasks/<network>__<variant>.pkl, assembled into expansion_images.json, expansion_cube.json, detail_<image>.npz (beads before / after of
the detail image for the crops) and cube_networks/<variant>_lam<lambda>.pkl (EXPAND_CUBE_VARIANTS; assemble_cube() can run as soon as the cube tasks are done). Figures: 2_parameters_visualisation/figures_data_chapter.py.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [scripts/expansion/expansion_network.py:55](../../scripts/expansion/expansion_network.py#L55) — `def log(msg):` (bis Zeile 60).
- [scripts/expansion/expansion_network.py:61](../../scripts/expansion/expansion_network.py#L61) — `def jsonable(o):` (bis Zeile 74).
- [scripts/expansion/expansion_network.py:75](../../scripts/expansion/expansion_network.py#L75) — `def summarise_inventory(inv):` (bis Zeile 91).
- [scripts/expansion/expansion_network.py:94](../../scripts/expansion/expansion_network.py#L94) — `def image_curves(name):` (bis Zeile 115).
- [scripts/expansion/expansion_network.py:116](../../scripts/expansion/expansion_network.py#L116) — `def image_graph(name):` (bis Zeile 121).
- [scripts/expansion/expansion_network.py:122](../../scripts/expansion/expansion_network.py#L122) — `def cube_network():` (bis Zeile 125).
- [scripts/expansion/expansion_network.py:126](../../scripts/expansion/expansion_network.py#L126) — `def cube_graph(net):` (bis Zeile 130).
- [scripts/expansion/expansion_network.py:131](../../scripts/expansion/expansion_network.py#L131) — `def lambda_grid(extra):` (bis Zeile 136).
- [scripts/expansion/expansion_network.py:137](../../scripts/expansion/expansion_network.py#L137) — `def cube_lambdas(net):` (bis Zeile 141).
- [scripts/expansion/expansion_network.py:144](../../scripts/expansion/expansion_network.py#L144) — `def run_task(task):` (bis Zeile 161).
- [scripts/expansion/expansion_network.py:162](../../scripts/expansion/expansion_network.py#L162) — `def assemble_cube(net=None, Gc=None, inv_c=None, lams=None):` (bis Zeile 191).
- [scripts/expansion/expansion_network.py:192](../../scripts/expansion/expansion_network.py#L192) — `def main():` (bis Zeile 259).

Importe (deklarierte, Verwendung nicht garantiert):

- [scripts/expansion/expansion_network.py:27](../../scripts/expansion/expansion_network.py#L27) `from __future__ import annotations`
- [scripts/expansion/expansion_network.py:29](../../scripts/expansion/expansion_network.py#L29) `import json`
- [scripts/expansion/expansion_network.py:30](../../scripts/expansion/expansion_network.py#L30) `import os`
- [scripts/expansion/expansion_network.py:31](../../scripts/expansion/expansion_network.py#L31) `import pickle`
- [scripts/expansion/expansion_network.py:32](../../scripts/expansion/expansion_network.py#L32) `import sys`
- [scripts/expansion/expansion_network.py:33](../../scripts/expansion/expansion_network.py#L33) `import time`
- [scripts/expansion/expansion_network.py:34](../../scripts/expansion/expansion_network.py#L34) `import warnings`
- [scripts/expansion/expansion_network.py:35](../../scripts/expansion/expansion_network.py#L35) `from pathlib import Path`
- [scripts/expansion/expansion_network.py:40](../../scripts/expansion/expansion_network.py#L40) `import numpy as np  # noqa: E402`
- [scripts/expansion/expansion_network.py:43](../../scripts/expansion/expansion_network.py#L43) `from hydrosim import config as C  # noqa: E402`
- [scripts/expansion/expansion_network.py:44](../../scripts/expansion/expansion_network.py#L44) `from hydrosim import expand as E  # noqa: E402`
- [scripts/expansion/expansion_network.py:96](../../scripts/expansion/expansion_network.py#L96) `from hydrosim.recon import report_batch as RB`
- [scripts/expansion/expansion_network.py:165](../../scripts/expansion/expansion_network.py#L165) `from hydrosim.network import measure_volume_fraction`
- [scripts/expansion/expansion_network.py:193](../../scripts/expansion/expansion_network.py#L193) `from multiprocessing import Pool`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`network`, `part`, `images`, `fibrils.link`, `nm`, `junctions`, `slab`, `free`, `EXPAND_CUBE_STATE`, `phi_MC`, `core`, `Every`, `process`, `npz`, `pkl`, `assemble_cube`, `expansion_network.py`, `os.environ.setdefault`, `sys.path.insert`, `str`, `Path`, `resolve`, `sys.stdout.reconfigure`, `warnings.filterwarnings`, `log`, `print`, `open`, `fh.write`, `time.strftime`, `jsonable`, `isinstance`, `o.items`, `o.tolist`, `np.isfinite`, `float`, `int`, `summarise_inventory`, `in`, `np.median`, `np.mean`, `np.percentile`, `len`, `sum`, `mean`, `np.bincount`, `tolist`, `image_curves`, `polylines`, `RB.rod_depth_lines`, `pickle.load`, `s.get`, `np.column_stack`, `parts.append`, `curves.append`, `np.vstack`, `rod_of.append`, `image_graph`, `E.build`, `np.full`, `cube_network`, `cube_graph`, `enumerate`, `lambda_grid`, `round`, `np.arange`, `sorted`, `cube_lambdas`, `run_task`, `variant.replace`, `replace`, `path.exists`, `time.time`, `E.topology`, `E.expand`, `res.items`, `X.astype`, `pickle.dump`, `E.inventory`, `mkdir`, `v.replace`, `any`, `abs`, `lams.values`, `E.to_network`, `astype`, `measure_volume_fraction`, `enet.stats.update`, `SE`, `rows.append`, `rows`, `write_text`, `json.dumps`, `main`, `OUT.mkdir`, `TASKS.mkdir`, `json.loads`, `read_text`, `inventories`, `components`, `G.anchors.mean`, `list`, `lam.values`, `not`, `exists`, `min`, `Pool`, `pool.imap_unordered`, `done`, `line.strip`, `inv_img.items`, `for`, `definition`, `E.metrics`, `m.get`, `keepX.update`, `items`, `keepX.items`, `k.split`, `np.savez_compressed`, `np.array`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [scripts/expansion/expansion_network.py:9](../../scripts/expansion/expansion_network.py#L9) `Expansion of the open slab (beads within EXPAND_ANCHOR_MARGIN_NM of a face follow the affine map) over a lambda grid up to beyond the`
- [scripts/expansion/expansion_network.py:11](../../scripts/expansion/expansion_network.py#L11) `for the others. Residuals of the open slab count only elements with at least one free (non-anchor) bead.`
- [scripts/expansion/expansion_network.py:37](../../scripts/expansion/expansion_network.py#L37) `os.environ.setdefault("OMP_NUM_THREADS", "1")`
- [scripts/expansion/expansion_network.py:38](../../scripts/expansion/expansion_network.py#L38) `os.environ.setdefault("MKL_NUM_THREADS", "1")`
- [scripts/expansion/expansion_network.py:39](../../scripts/expansion/expansion_network.py#L39) `os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")`
- [scripts/expansion/expansion_network.py:42](../../scripts/expansion/expansion_network.py#L42) `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- [scripts/expansion/expansion_network.py:57](../../scripts/expansion/expansion_network.py#L57) `with open(OUT / "run_log.txt", "a", encoding="utf-8") as fh:`
- [scripts/expansion/expansion_network.py:99](../../scripts/expansion/expansion_network.py#L99) `fb = pickle.load(open(d / "cache" / "fibrils.pkl", "rb"))["fibrils"]`
- [scripts/expansion/expansion_network.py:123](../../scripts/expansion/expansion_network.py#L123) `return pickle.load(open(C.CACHE_DIR / f"cube_{C.EXPAND_CUBE_STATE}_network.pkl", "rb"))`
- [scripts/expansion/expansion_network.py:158](../../scripts/expansion/expansion_network.py#L158) `pickle.dump(out, open(path, "wb"))`
- [scripts/expansion/expansion_network.py:172](../../scripts/expansion/expansion_network.py#L172) `(OUT / "cube_networks").mkdir(exist_ok=True)`
- [scripts/expansion/expansion_network.py:174](../../scripts/expansion/expansion_network.py#L174) `r = pickle.load(open(TASKS / f"{CUBE}__{v.replace(' ', '_').replace('+', 'and')}.pkl", "rb"))`
- [scripts/expansion/expansion_network.py:184](../../scripts/expansion/expansion_network.py#L184) `pickle.dump(enet, open(OUT / "cube_networks" / f"{v.replace(' ', '_')}_lam{l_:.4f}.pkl", "wb"))`
- [scripts/expansion/expansion_network.py:188](../../scripts/expansion/expansion_network.py#L188) `(OUT / "expansion_cube.json").write_text(json.dumps(jsonable(cube), indent=1), encoding="utf-8")`
- [scripts/expansion/expansion_network.py:194](../../scripts/expansion/expansion_network.py#L194) `OUT.mkdir(parents=True, exist_ok=True)`
- [scripts/expansion/expansion_network.py:195](../../scripts/expansion/expansion_network.py#L195) `TASKS.mkdir(exist_ok=True)`
- [scripts/expansion/expansion_network.py:200](../../scripts/expansion/expansion_network.py#L200) `stats = json.loads((C.RECON_BATCH_OUT / "network_statistics_20mg.json").read_text(encoding="utf-8"))`
- [scripts/expansion/expansion_network.py:228](../../scripts/expansion/expansion_network.py#L228) `r = pickle.load(open(p, "rb"))`
- [scripts/expansion/expansion_network.py:241](../../scripts/expansion/expansion_network.py#L241) `r = pickle.load(open(TASKS / f"{nw}__{v.replace(' ', '_').replace('+', 'and')}.pkl", "rb"))`
- [scripts/expansion/expansion_network.py:255](../../scripts/expansion/expansion_network.py#L255) `(OUT / "expansion_images.json").write_text(json.dumps(res, indent=1), encoding="utf-8")`

## scripts/expansion/expansion_z.py

- Modul: `scripts.expansion.expansion_z`; 108 Textzeilen.
- Ziel: `scripts/network_expansion/expand.py`.
- Einstieg: `if __name__ == "__main__"` vorhanden.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel bis hoch; echte Ablaufsteuerung übernehmen, globale Zustände, Varianten, Cachepfade und Prozessisolation erhalten. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Expansion of the reconstructed network along z only (user, 2026-11-11: "eine Version, in der nur z aufgebläht wird. Das ist plausibel.
Die Parameter, die man aus dem SEM-Bild herauslesen kann bezüglich der Länge zwischen den Kreuzungen und auch die Kurvigkeit, soll
erhalten bleiben"; "Ich bin eher für Kontakterhalt als Längenerhalt").

Model (hydrosim/expand.expand_z): x and y of every bead stay as reconstructed, so the projected lengths between crossings and the
projected curvature - everything the SEM image shows - are kept exactly; every junction keeps its contact (the z offset of its two
beads); every bond takes the z increment of the affine expansion lambda_z as far as the contacts allow.
lambda_z from the polymer amount: the gel holds a fixed amount of polymer (20 mg/mL), so the volume has to grow by phi0 / 1.48 %
(lambda_z = phi0 / EXPAND_Z_PHI_TARGET, as lambda^3 = phi0 / phi of the isotropic expansion). The tilted fibrils get longer in 3D on
the way; with their radius kept, the tubes then hold more volume than the polymer can fill: phi_tube(lambda_z) is reported, and its
limit for lambda_z -> infinity, phi_inf = sum(pi r^2 |dz0|) / V0 (only the z increments grow), shows whether 1.48 % can be reached
as a tube volume at all (lambda_z_tube, None if phi_inf >= 1.48 %).

Networks: the 7 reconstructed BSE slabs (as expansion_network.py; open, no anchors needed because x, y do not move) and the periodic
SEM cube (EXPAND_CUBE_STATE; Lz -> lambda_z Lz). For the cube the target is set on the Monte Carlo volume fraction of the tube union:
the tube sum is scaled by phi_MC0 / phi_sum0 of the start (overlaps of touching fibrils); cube_particles measures phi again.

Output OUTPUT_ROOT/expansion/z/: expansion_z.json (per network: phi0, lambda_z for 1.48 %, metrics over lambda_z), detail_<image>.npz
(beads before / after for the figure), cube_networks/z_lam<lambda_z>.pkl (one per EXPAND_Z_CUBE_PHI, for expansion_z_diffusion.py).
Figure: scripts/figures/figures_data_chapter.py.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [scripts/expansion/expansion_z.py:46](../../scripts/expansion/expansion_z.py#L46) — `def phi_inf(G):` (bis Zeile 51).
- [scripts/expansion/expansion_z.py:52](../../scripts/expansion/expansion_z.py#L52) — `def series(G, T, lam_star):` (bis Zeile 60).
- [scripts/expansion/expansion_z.py:61](../../scripts/expansion/expansion_z.py#L61) — `def main():` (bis Zeile 105).

Importe (deklarierte, Verwendung nicht garantiert):

- [scripts/expansion/expansion_z.py:27](../../scripts/expansion/expansion_z.py#L27) `from __future__ import annotations`
- [scripts/expansion/expansion_z.py:29](../../scripts/expansion/expansion_z.py#L29) `import json`
- [scripts/expansion/expansion_z.py:30](../../scripts/expansion/expansion_z.py#L30) `import pickle`
- [scripts/expansion/expansion_z.py:31](../../scripts/expansion/expansion_z.py#L31) `import sys`
- [scripts/expansion/expansion_z.py:32](../../scripts/expansion/expansion_z.py#L32) `import time`
- [scripts/expansion/expansion_z.py:33](../../scripts/expansion/expansion_z.py#L33) `from pathlib import Path`
- [scripts/expansion/expansion_z.py:35](../../scripts/expansion/expansion_z.py#L35) `import numpy as np`
- [scripts/expansion/expansion_z.py:39](../../scripts/expansion/expansion_z.py#L39) `from hydrosim import config as C, expand as E  # noqa: E402`
- [scripts/expansion/expansion_z.py:40](../../scripts/expansion/expansion_z.py#L40) `from scripts.expansion import expansion_network as EN  # noqa: E402`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`only`, `Model`, `contact`, `polymer`, `phi_tube`, `sum`, `V0`, `all`, `slabs`, `cube`, `start`, `expansion_z.json`, `npz`, `pkl`, `expansion_z.py`, `sys.path.insert`, `str`, `Path`, `resolve`, `sys.stdout.reconfigure`, `phi_inf`, `np.abs`, `np.diff`, `G.chains`, `float`, `np.sum`, `np.asarray`, `series`, `np.unique`, `np.round`, `np.concatenate`, `np.linspace`, `E.expand_z`, `rows.append`, `E.metrics_z`, `main`, `OUT.mkdir`, `mkdir`, `time.time`, `EN.image_graph`, `E.topology`, `E.volume_fraction_z`, `E.lambda_z_for_phi`, `int`, `len`, `print`, `nm`, `np.savez_compressed`, `EN.cube_network`, `EN.cube_graph`, `E.to_network_z`, `pickle.dump`, `open`, `list`, `map`, `write_text`, `json.dumps`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [scripts/expansion/expansion_z.py:15](../../scripts/expansion/expansion_z.py#L15) `Networks: the 7 reconstructed BSE slabs (as expansion_network.py; open, no anchors needed because x, y do not move) and the periodic`
- [scripts/expansion/expansion_z.py:37](../../scripts/expansion/expansion_z.py#L37) `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- [scripts/expansion/expansion_z.py:38](../../scripts/expansion/expansion_z.py#L38) `sys.path.insert(0, str(Path(__file__).resolve().parent))`
- [scripts/expansion/expansion_z.py:62](../../scripts/expansion/expansion_z.py#L62) `OUT.mkdir(parents=True, exist_ok=True)`
- [scripts/expansion/expansion_z.py:63](../../scripts/expansion/expansion_z.py#L63) `(OUT / "cube_networks").mkdir(exist_ok=True)`
- [scripts/expansion/expansion_z.py:95](../../scripts/expansion/expansion_z.py#L95) `pickle.dump(nz, open(OUT / "cube_networks" / f"z_lam{lz:.4f}.pkl", "wb"))`
- [scripts/expansion/expansion_z.py:102](../../scripts/expansion/expansion_z.py#L102) `(OUT / "expansion_z.json").write_text(json.dumps(res, indent=1, default=float), encoding="utf-8")`

## scripts/expansion/expansion_z_diffusion.py

- Modul: `scripts.expansion.expansion_z_diffusion`; 70 Textzeilen.
- Ziel: `scripts/diffusion/simulate.py`.
- Einstieg: `if __name__ == "__main__"` vorhanden.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel bis hoch; echte Ablaufsteuerung übernehmen, globale Zustände, Varianten, Cachepfade und Prozessisolation erhalten. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Diffusion through the SEM cube expanded along z only (user, 2026-11-11; expansion_z.py). Reads OUTPUT_ROOT/expansion/z/cube_networks/
z_lam<lambda_z>.pkl (one per EXPAND_Z_CUBE_PHI; box Lx = Ly = 300 nm, Lz = lambda_z 300 nm, fibril radius kept) and runs each through
cube_particles.run (3D pores, HyPoPy d_EDM on the same number of cuts per axis spread over each edge, long-time BD, SPT-like tracks of
the x, y projection = the SEM image plane, Amsden fit with r_f = d / 2 = 4.5 nm and the user's r_f). The box edges are put on the field
grid by one factor per axis (expansion_diffusion.on_grid). Unexpanded cube: the lambda = 1 row of expansion_diffusion.py.
Output OUTPUT_ROOT/expansion/z/diffusion/<name>/ and expansion/z/diffusion/expansion_z_diffusion.json.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [scripts/expansion/expansion_z_diffusion.py:34](../../scripts/expansion/expansion_z_diffusion.py#L34) — `def main():` (bis Zeile 67).
- [scripts/expansion/expansion_z_diffusion.py:54](../../scripts/expansion/expansion_z_diffusion.py#L54) — `def xi(key):` (bis Zeile 56).

Importe (deklarierte, Verwendung nicht garantiert):

- [scripts/expansion/expansion_z_diffusion.py:13](../../scripts/expansion/expansion_z_diffusion.py#L13) `from __future__ import annotations`
- [scripts/expansion/expansion_z_diffusion.py:15](../../scripts/expansion/expansion_z_diffusion.py#L15) `import json`
- [scripts/expansion/expansion_z_diffusion.py:16](../../scripts/expansion/expansion_z_diffusion.py#L16) `import pickle`
- [scripts/expansion/expansion_z_diffusion.py:17](../../scripts/expansion/expansion_z_diffusion.py#L17) `import re`
- [scripts/expansion/expansion_z_diffusion.py:18](../../scripts/expansion/expansion_z_diffusion.py#L18) `import sys`
- [scripts/expansion/expansion_z_diffusion.py:19](../../scripts/expansion/expansion_z_diffusion.py#L19) `import time`
- [scripts/expansion/expansion_z_diffusion.py:20](../../scripts/expansion/expansion_z_diffusion.py#L20) `from pathlib import Path`
- [scripts/expansion/expansion_z_diffusion.py:25](../../scripts/expansion/expansion_z_diffusion.py#L25) `from hydrosim import config as C  # noqa: E402`
- [scripts/expansion/expansion_z_diffusion.py:26](../../scripts/expansion/expansion_z_diffusion.py#L26) `from scripts.diffusion import cube_particles as CP  # noqa: E402`
- [scripts/expansion/expansion_z_diffusion.py:27](../../scripts/expansion/expansion_z_diffusion.py#L27) `from scripts.expansion.expansion_diffusion import on_grid  # noqa: E402`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`only`, `pkl`, `cube_particles.run`, `axis`, `expansion_z_diffusion.py`, `sys.path.insert`, `str`, `Path`, `resolve`, `sys.stdout.reconfigure`, `main`, `OUT.mkdir`, `sorted`, `float`, `re.search`, `lam`, `group`, `SRC.glob`, `FileNotFoundError`, `json.loads`, `path.read_text`, `path.exists`, `time.time`, `on_grid`, `pickle.load`, `open`, `tuple`, `CP.default_cfg`, `cfg.update`, `list`, `print`, `nm`, `CP.run`, `xi`, `s.get`, `path.write_text`, `json.dumps`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [scripts/expansion/expansion_z_diffusion.py:22](../../scripts/expansion/expansion_z_diffusion.py#L22) `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- [scripts/expansion/expansion_z_diffusion.py:23](../../scripts/expansion/expansion_z_diffusion.py#L23) `sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "diffusion"))  # script dependency`
- [scripts/expansion/expansion_z_diffusion.py:24](../../scripts/expansion/expansion_z_diffusion.py#L24) `sys.path.insert(0, str(Path(__file__).resolve().parent))`
- [scripts/expansion/expansion_z_diffusion.py:35](../../scripts/expansion/expansion_z_diffusion.py#L35) `OUT.mkdir(parents=True, exist_ok=True)`
- [scripts/expansion/expansion_z_diffusion.py:40](../../scripts/expansion/expansion_z_diffusion.py#L40) `rows = json.loads(path.read_text(encoding="utf-8"))["rows"] if path.exists() else []`
- [scripts/expansion/expansion_z_diffusion.py:44](../../scripts/expansion/expansion_z_diffusion.py#L44) `net, kappa = on_grid(pickle.load(open(f, "rb")))`
- [scripts/expansion/expansion_z_diffusion.py:63](../../scripts/expansion/expansion_z_diffusion.py#L63) `path.write_text(json.dumps({"state": C.EXPAND_CUBE_STATE, "phi_target_20mg": C.EXPAND_Z_PHI_TARGET, "rows": rows,`

## scripts/expansion/__init__.py

- Modul: `scripts.expansion.__init__`; 2 Textzeilen.
- Ziel: `scripts/expansion/__init__.py`.
- Einstieg: Kein __main__-Guard erkannt; Bibliothek/Test/Hilfsmodul.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel bis hoch; echte Ablaufsteuerung übernehmen, globale Zustände, Varianten, Cachepfade und Prozessisolation erhalten. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Network expansion and downstream diffusion workflows. Entrypoints run from the file without arguments.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

Keine erkannt.

Importe (deklarierte, Verwendung nicht garantiert):

Keine erkannt.

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):



Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

Kein Ausdruck durch Suchmuster erkannt; kein Nachweis von Nebenwirkungsfreiheit.

## scripts/figures/figures.py

- Modul: `scripts.figures.figures`; 394 Textzeilen.
- Ziel: `scripts/additional/historical_sem_fit.py`.
- Einstieg: `if __name__ == "__main__"` vorhanden.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel bis hoch; echte Ablaufsteuerung übernehmen, globale Zustände, Varianten, Cachepfade und Prozessisolation erhalten. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Figures and the result workbook (consumer stage: reads caches only, never raw data, no refits).

Reads:  cache/reference.pkl, cache/sem_sweep.pkl (sem_parameter_fit.py),
        cache/state_wet.pkl, cache/state_sem_fit.pkl (network_states.py)
Writes: figures/*.pdf (plots), figures/*.png (images, 600 dpi), hydrogel_simulation_results.xlsx
Raw reference SEM image for the side-by-side panel is read once, read-only.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [scripts/figures/figures.py:40](../../scripts/figures/figures.py#L40) — `def load(name):` (bis Zeile 44).
- [scripts/figures/figures.py:45](../../scripts/figures/figures.py#L45) — `def col(base, cat, suffix):` (bis Zeile 48).
- [scripts/figures/figures.py:49](../../scripts/figures/figures.py#L49) — `def fig_fit(sweep, ref):` (bis Zeile 90).
- [scripts/figures/figures.py:91](../../scripts/figures/figures.py#L91) — `def fig_refine(refine):` (bis Zeile 121).
- [scripts/figures/figures.py:122](../../scripts/figures/figures.py#L122) — `def _crop(a):` (bis Zeile 127).
- [scripts/figures/figures.py:128](../../scripts/figures/figures.py#L128) — `def _gray(ax, img, lo=0.5, hi=99.9):` (bis Zeile 133).
- [scripts/figures/figures.py:134](../../scripts/figures/figures.py#L134) — `def fig_sem(state, ref):` (bis Zeile 176).
- [scripts/figures/figures.py:177](../../scripts/figures/figures.py#L177) — `def matplotlib_cmap():` (bis Zeile 181).
- [scripts/figures/figures.py:182](../../scripts/figures/figures.py#L182) — `def _ref_row(row):` (bis Zeile 188).
- [scripts/figures/figures.py:189](../../scripts/figures/figures.py#L189) — `def fig_iou(state):` (bis Zeile 204).
- [scripts/figures/figures.py:205](../../scripts/figures/figures.py#L205) — `def pore_table(states, ref):` (bis Zeile 231).
- [scripts/figures/figures.py:232](../../scripts/figures/figures.py#L232) — `def fig_pores(table):` (bis Zeile 254).
- [scripts/figures/figures.py:255](../../scripts/figures/figures.py#L255) — `def fig_diffusion(states, dls):` (bis Zeile 302).
- [scripts/figures/figures.py:303](../../scripts/figures/figures.py#L303) — `def fig_ratio(states, table):` (bis Zeile 330).
- [scripts/figures/figures.py:331](../../scripts/figures/figures.py#L331) — `def fig_network(states):` (bis Zeile 349).
- [scripts/figures/figures.py:350](../../scripts/figures/figures.py#L350) — `def workbook(sweep, refine, ref, states, table):` (bis Zeile 368).
- [scripts/figures/figures.py:369](../../scripts/figures/figures.py#L369) — `def main():` (bis Zeile 391).

Importe (deklarierte, Verwendung nicht garantiert):

- [scripts/figures/figures.py:13](../../scripts/figures/figures.py#L13) `from __future__ import annotations`
- [scripts/figures/figures.py:15](../../scripts/figures/figures.py#L15) `import pickle`
- [scripts/figures/figures.py:16](../../scripts/figures/figures.py#L16) `import sys`
- [scripts/figures/figures.py:17](../../scripts/figures/figures.py#L17) `import warnings`
- [scripts/figures/figures.py:18](../../scripts/figures/figures.py#L18) `from pathlib import Path`
- [scripts/figures/figures.py:20](../../scripts/figures/figures.py#L20) `import numpy as np`
- [scripts/figures/figures.py:21](../../scripts/figures/figures.py#L21) `import pandas as pd`
- [scripts/figures/figures.py:24](../../scripts/figures/figures.py#L24) `from hydrosim import config as C  # noqa: E402`
- [scripts/figures/figures.py:25](../../scripts/figures/figures.py#L25) `from hydrosim import plotting as P  # noqa: E402`
- [scripts/figures/figures.py:26](../../scripts/figures/figures.py#L26) `from hydrosim.plotting import plt  # noqa: E402`
- [scripts/figures/figures.py:27](../../scripts/figures/figures.py#L27) `from matplotlib.ticker import FormatStrFormatter, ScalarFormatter  # noqa: E402`
- [scripts/figures/figures.py:135](../../scripts/figures/figures.py#L135) `from hydrosim import hypopy_bridge as hb`
- [scripts/figures/figures.py:136](../../scripts/figures/figures.py#L136) `from hydrosim import reference as R`
- [scripts/figures/figures.py:178](../../scripts/figures/figures.py#L178) `from matplotlib.colors import ListedColormap`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`workbook`, `sem_sweep.pkl`, `state_sem_fit.pkl`, `pdf`, `png`, `figures.py`, `sys.path.insert`, `str`, `Path`, `resolve`, `run`, `crop`, `thickness`, `diameter`, `load`, `open`, `pickle.load`, `col`, `fig_fit`, `sorted`, `unique`, `P.style`, `plt.subplots`, `zip`, `axes.ravel`, `in`, `mean`, `std`, `ax.axhspan`, `ax.axhline`, `sort_values`, `ax.plot`, `ax.set_xlabel`, `ax.set_ylabel`, `ax.set_yscale`, `P.add_log_minor_ticks`, `ax.set_yticks`, `ax.yaxis.set_major_formatter`, `ScalarFormatter`, `get_legend_handles_labels`, `fig.legend`, `P.panel_label`, `P.save`, `ax.legend`, `fig_refine`, `enumerate`, `ax.axvline`, `FormatStrFormatter`, `ax.set_title`, `_crop`, `_gray`, `np.percentile`, `ax.imshow`, `ax.set_axis_off`, `fig_sem`, `hb.batch_unthresholded.prepare`, `R.find_raw`, `hb.batch_unthresholded.prepare_processed`, `_ref_row`, `plt.figure`, `range`, `panels.append`, `fig.add_axes`, `hb.cleaned_mask`, `contour`, `m.astype`, `np.where`, `np.isfinite`, `imshow`, `set_facecolor`, `set_axis_off`, `astype`, `matplotlib_cmap`, `meas_ax.contour`, `P.scalebar`, `ListedColormap`, `pd.read_csv`, `str.endswith`, `fig_iou`, `np.asarray`, `Threshold`, `ax.set_ylim`, `pore_table`, `category`, `loose`, `restrictive`, `rows.append`, `len`, `states.values`, `v.mean`, `v.std`, `cavity`, `throat`, `pd.DataFrame`, `fig_pores`, `isin`, `reset_index`, `np.arange`, `t.iterrows`, `ax.errorbar`, `ax.set_yticklabels`, `c.split`, `ax.set_xscale`, `size`, `fig_diffusion`, `P.size_color`, `t`, `r.items`, `steric`, `notna`, `any`, `ax.text`, `ax.get_xaxis_transform`, `values`, `d`, `fig_ratio`, `dict`, `for`, `set_ylabel`, `fig_network`, `fig.add_subplot`, `np.split`, `np.flatnonzero`, `np.any`, `np.abs`, `np.diff`, `np.floor`, `setter`, `x`, `y`, `ax.set_zlabel`, `z`, `ax.tick_params`, `pd.ExcelWriter`, `getattr`, `dir`, `k.isupper`, `to_excel`, `ref.drop`, `c.startswith`, `table.to_excel`, `main`, `warnings.filterwarnings`, `if`, `exists`, `FileNotFoundError`, `print`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [scripts/figures/figures.py:23](../../scripts/figures/figures.py#L23) `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- [scripts/figures/figures.py:40](../../scripts/figures/figures.py#L40) `def load(name):`
- [scripts/figures/figures.py:41](../../scripts/figures/figures.py#L41) `with open(C.CACHE_DIR / name, "rb") as fh:`
- [scripts/figures/figures.py:42](../../scripts/figures/figures.py#L42) `return pickle.load(fh)`
- [scripts/figures/figures.py:76](../../scripts/figures/figures.py#L76) `P.save(fig, FIG_DIR / "sem_fit_measures_vs_densification.pdf")`
- [scripts/figures/figures.py:88](../../scripts/figures/figures.py#L88) `P.save(fig, FIG_DIR / "sem_fit_score.pdf")`
- [scripts/figures/figures.py:119](../../scripts/figures/figures.py#L119) `P.save(fig, FIG_DIR / "sem_fit_refinement_score.pdf")`
- [scripts/figures/figures.py:173](../../scripts/figures/figures.py#L173) `P.save(fig, FIG_DIR / f"sem_simulated_vs_measured_{state['name']}.png")`
- [scripts/figures/figures.py:202](../../scripts/figures/figures.py#L202) `P.save(fig, FIG_DIR / f"sem_threshold_iou_{state['name']}.pdf")`
- [scripts/figures/figures.py:252](../../scripts/figures/figures.py#L252) `P.save(fig, FIG_DIR / "pore_size_comparison.pdf")`
- [scripts/figures/figures.py:273](../../scripts/figures/figures.py#L273) `P.save(fig, FIG_DIR / "diffusion_msd_dls_sizes.pdf")`
- [scripts/figures/figures.py:300](../../scripts/figures/figures.py#L300) `P.save(fig, FIG_DIR / "diffusion_vs_particle_size.pdf")`
- [scripts/figures/figures.py:328](../../scripts/figures/figures.py#L328) `P.save(fig, FIG_DIR / "diffusion_vs_size_over_pore_size.pdf")`
- [scripts/figures/figures.py:347](../../scripts/figures/figures.py#L347) `P.save(fig, FIG_DIR / f"network_block_{s['name']}.png")`
- [scripts/figures/figures.py:354](../../scripts/figures/figures.py#L354) `.to_excel(xw, sheet_name="config", index=False)`
- [scripts/figures/figures.py:355](../../scripts/figures/figures.py#L355) `ref.drop(columns=[c for c in ref.columns if c.startswith("app_")]).to_excel(xw, sheet_name="reference_measured", index=False)`
- [scripts/figures/figures.py:356](../../scripts/figures/figures.py#L356) `sweep["score"].to_excel(xw, sheet_name="fit_score", index=False)`
- [scripts/figures/figures.py:357](../../scripts/figures/figures.py#L357) `sweep["images"].to_excel(xw, sheet_name="fit_images", index=False)`
- [scripts/figures/figures.py:358](../../scripts/figures/figures.py#L358) `refine["score"].to_excel(xw, sheet_name="refine_score", index=False)`
- [scripts/figures/figures.py:359](../../scripts/figures/figures.py#L359) `table.to_excel(xw, sheet_name="pore_size_comparison", index=False)`
- [scripts/figures/figures.py:361](../../scripts/figures/figures.py#L361) `s["sem_table"].to_excel(xw, sheet_name=f"{s['name']}_sem", index=False)`
- [scripts/figures/figures.py:362](../../scripts/figures/figures.py#L362) `pd.DataFrame([s["cube"]["geometry"]]).to_excel(xw, sheet_name=f"{s['name']}_geometry3d", index=False)`
- [scripts/figures/figures.py:363](../../scripts/figures/figures.py#L363) `pd.DataFrame(s["cube"]["access"]).to_excel(xw, sheet_name=f"{s['name']}_accessible", index=False)`
- [scripts/figures/figures.py:365](../../scripts/figures/figures.py#L365) `.to_excel(xw, sheet_name=f"{s['name']}_diffusion", index=False)`
- [scripts/figures/figures.py:371](../../scripts/figures/figures.py#L371) `ref, _, _ = load("reference.pkl")`
- [scripts/figures/figures.py:372](../../scripts/figures/figures.py#L372) `sweep = load("sem_sweep.pkl")`
- [scripts/figures/figures.py:374](../../scripts/figures/figures.py#L374) `refine = load("sem_refine.pkl")`
- [scripts/figures/figures.py:376](../../scripts/figures/figures.py#L376) `states = {n: load(f"state_{n}.pkl") for n in STATES if (C.CACHE_DIR / f"state_{n}.pkl").exists()}`

## scripts/figures/figures_apartment_dummy.py

- Modul: `scripts.figures.figures_apartment_dummy`; 109 Textzeilen.
- Ziel: `scripts/additional/apartment.py`.
- Einstieg: `if __name__ == "__main__"` vorhanden.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel bis hoch; echte Ablaufsteuerung übernehmen, globale Zustände, Varianten, Cachepfade und Prozessisolation erhalten. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Figures of the apartment dummy (consumer of scripts/networks/apartment_dummy.py, reads OUTPUT_ROOT/apartment_dummy;
panel F also reads OUTPUT_ROOT/cube_particles/<SIM_CUBE_NAME> of cube_particles.py when it exists):
  apartment_dummy.pdf  A floor plan at z = 1 m (cut through the doors); B clear room areas; C pore-size distributions
                       (3D maximum inscribed sphere, SNOW pores, HyPoPy LT of the floor plan) with door width and particle sizes;
                       D D(t)/D0 = MSD / (6 D0 t); E long-time D/D0 vs particle diameter, step check;
                       F D/D0 vs particle diameter / throat diameter: apartment and hydrogel cube
  floor_plan.png       the floor plan alone
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [scripts/figures/figures_apartment_dummy.py:32](../../scripts/figures/figures_apartment_dummy.py#L32) — `def load(name):` (bis Zeile 35).
- [scripts/figures/figures_apartment_dummy.py:36](../../scripts/figures/figures_apartment_dummy.py#L36) — `def floor(ax, img):` (bis Zeile 41).
- [scripts/figures/figures_apartment_dummy.py:42](../../scripts/figures/figures_apartment_dummy.py#L42) — `def main():` (bis Zeile 106).

Importe (deklarierte, Verwendung nicht garantiert):

- [scripts/figures/figures_apartment_dummy.py:14](../../scripts/figures/figures_apartment_dummy.py#L14) `from __future__ import annotations`
- [scripts/figures/figures_apartment_dummy.py:16](../../scripts/figures/figures_apartment_dummy.py#L16) `import json`
- [scripts/figures/figures_apartment_dummy.py:17](../../scripts/figures/figures_apartment_dummy.py#L17) `import sys`
- [scripts/figures/figures_apartment_dummy.py:18](../../scripts/figures/figures_apartment_dummy.py#L18) `from pathlib import Path`
- [scripts/figures/figures_apartment_dummy.py:20](../../scripts/figures/figures_apartment_dummy.py#L20) `import numpy as np`
- [scripts/figures/figures_apartment_dummy.py:23](../../scripts/figures/figures_apartment_dummy.py#L23) `from hydrosim import config as C  # noqa: E402`
- [scripts/figures/figures_apartment_dummy.py:24](../../scripts/figures/figures_apartment_dummy.py#L24) `from hydrosim import plotting as P  # noqa: E402`
- [scripts/figures/figures_apartment_dummy.py:25](../../scripts/figures/figures_apartment_dummy.py#L25) `from hydrosim.plotting import plt  # noqa: E402`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`dummy`, `m`, `distributions`, `D`, `figures_apartment_dummy.py`, `sys.path.insert`, `str`, `Path`, `resolve`, `sys.stdout.reconfigure`, `load`, `json.loads`, `read_text`, `floor`, `ax.imshow`, `ax.set_axis_off`, `P.scalebar`, `main`, `np.load`, `dict`, `zip`, `plt.cm.viridis`, `np.linspace`, `len`, `P.style`, `plt.subplots`, `set_title`, `np.array`, `ax.hist`, `np.arange`, `ax.axvspan`, `ax.set_xlabel`, `area`, `ax.set_ylabel`, `ax.legend`, `ax.step`, `c.sum`, `np.diff`, `pd_.max`, `ax.axvline`, `diameter`, `density`, `ax.set_xlim`, `ax.plot`, `ax.set_xscale`, `P.add_log_minor_ticks`, `Time`, `ax.set_ylim`, `for`, `bd.items`, `ax.errorbar`, `tuple`, `apartment`, `if`, `exists`, `sorted`, `p.get`, `cube`, `axs.ravel`, `P.panel_label`, `fig.subplots_adjust`, `P.save`, `print`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [scripts/figures/figures_apartment_dummy.py:22](../../scripts/figures/figures_apartment_dummy.py#L22) `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- [scripts/figures/figures_apartment_dummy.py:32](../../scripts/figures/figures_apartment_dummy.py#L32) `def load(name):`
- [scripts/figures/figures_apartment_dummy.py:33](../../scripts/figures/figures_apartment_dummy.py#L33) `return json.loads((OUT / name).read_text(encoding="utf-8"))`
- [scripts/figures/figures_apartment_dummy.py:43](../../scripts/figures/figures_apartment_dummy.py#L43) `summ, pores = load("summary.json"), load("pores.json")`
- [scripts/figures/figures_apartment_dummy.py:44](../../scripts/figures/figures_apartment_dummy.py#L44) `cuts = np.load(OUT / "cuts.npz")`
- [scripts/figures/figures_apartment_dummy.py:45](../../scripts/figures/figures_apartment_dummy.py#L45) `bd = {(r["diameter_cm"], r["step_cm"]): load(f"bd_d{r['diameter_cm']:g}_step{r['step_cm']:g}.json") for r in summ["diffusion"]}`
- [scripts/figures/figures_apartment_dummy.py:89](../../scripts/figures/figures_apartment_dummy.py#L89) `cs = json.loads((CUBE / "summary.json").read_text(encoding="utf-8"))`
- [scripts/figures/figures_apartment_dummy.py:99](../../scripts/figures/figures_apartment_dummy.py#L99) `P.save(fig, OUT / "apartment_dummy.pdf")`
- [scripts/figures/figures_apartment_dummy.py:103](../../scripts/figures/figures_apartment_dummy.py#L103) `P.save(fig, OUT / "floor_plan.png")`

## scripts/figures/figures_complete_run.py

- Modul: `scripts.figures.figures_complete_run`; 126 Textzeilen.
- Ziel: `scripts/network_expansion/report.py`.
- Einstieg: `if __name__ == "__main__"` vorhanden.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel bis hoch; echte Ablaufsteuerung übernehmen, globale Zustände, Varianten, Cachepfade und Prozessisolation erhalten. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Figures of the complete run on the calibrated cube (consumer: reads complete_run.json, the example cross-sections and
the cube geometry cache; no computation besides the HyPoPy local-thickness map of the three example sections).
Style: Styleguide_Figures_Dissertation.md (hydrosim/plotting.py). Output OUTPUT_ROOT/<CUBE_STATE>/complete_run/figures.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [scripts/figures/figures_complete_run.py:29](../../scripts/figures/figures_complete_run.py#L29) — `def fig_sections(examples):` (bis Zeile 51).
- [scripts/figures/figures_complete_run.py:52](../../scripts/figures/figures_complete_run.py#L52) — `def fig_pores(run, geo):` (bis Zeile 77).
- [scripts/figures/figures_complete_run.py:78](../../scripts/figures/figures_complete_run.py#L78) — `def fig_msd(run):` (bis Zeile 112).
- [scripts/figures/figures_complete_run.py:113](../../scripts/figures/figures_complete_run.py#L113) — `def main():` (bis Zeile 123).

Importe (deklarierte, Verwendung nicht garantiert):

- [scripts/figures/figures_complete_run.py:10](../../scripts/figures/figures_complete_run.py#L10) `from __future__ import annotations`
- [scripts/figures/figures_complete_run.py:12](../../scripts/figures/figures_complete_run.py#L12) `import json`
- [scripts/figures/figures_complete_run.py:13](../../scripts/figures/figures_complete_run.py#L13) `import pickle`
- [scripts/figures/figures_complete_run.py:14](../../scripts/figures/figures_complete_run.py#L14) `import sys`
- [scripts/figures/figures_complete_run.py:15](../../scripts/figures/figures_complete_run.py#L15) `import warnings`
- [scripts/figures/figures_complete_run.py:16](../../scripts/figures/figures_complete_run.py#L16) `from pathlib import Path`
- [scripts/figures/figures_complete_run.py:18](../../scripts/figures/figures_complete_run.py#L18) `import numpy as np`
- [scripts/figures/figures_complete_run.py:21](../../scripts/figures/figures_complete_run.py#L21) `from hydrosim import config as C  # noqa: E402`
- [scripts/figures/figures_complete_run.py:22](../../scripts/figures/figures_complete_run.py#L22) `from hydrosim import plotting as P  # noqa: E402`
- [scripts/figures/figures_complete_run.py:23](../../scripts/figures/figures_complete_run.py#L23) `from hydrosim.plotting import plt  # noqa: E402`
- [scripts/figures/figures_complete_run.py:31](../../scripts/figures/figures_complete_run.py#L31) `from hydrosim import hypopy_bridge as hb`
- [scripts/figures/figures_complete_run.py:80](../../scripts/figures/figures_complete_run.py#L80) `from hydro_analysis.core.io import get_dls_labels`
- [scripts/figures/figures_complete_run.py:103](../../scripts/figures/figures_complete_run.py#L103) `from matplotlib.ticker import FixedFormatter, FixedLocator`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`cube`, `Styleguide_Figures_Dissertation.md`, `figures_complete_run.py`, `sys.path.insert`, `str`, `Path`, `resolve`, `fig_sections`, `LT.local_thickness`, `examples.items`, `max`, `float`, `m.max`, `maps.values`, `P.style`, `plt.figure`, `plt.get_cmap`, `copy`, `cmap.set_bad`, `enumerate`, `maps.items`, `fig.add_axes`, `np.ma.masked_where`, `ax.imshow`, `ax.set_axis_off`, `P.panel_label`, `ax.text`, `fig.colorbar`, `cb.set_label`, `thickness`, `P.save`, `fig_pores`, `len`, `reshape`, `sum`, `counts.sum`, `np.diff`, `plt.subplots`, `ax.fill_between`, `size`, `w.max`, `in`, `ax.axvline`, `ax.plot`, `np.full`, `ax.set_xlabel`, `ax.set_ylabel`, `density`, `ax.set_xlim`, `ax.set_ylim`, `ax.legend`, `fig_msd`, `get_dls_labels`, `items`, `r.get`, `P.size_color`, `np.asarray`, `m.get`, `fit`, `ax.set_xscale`, `ax.set_yscale`, `P.add_log_minor_ticks`, `ax.xaxis.set_major_locator`, `FixedLocator`, `ax.xaxis.set_major_formatter`, `FixedFormatter`, `MSD`, `main`, `warnings.filterwarnings`, `json.loads`, `read_text`, `dict`, `np.load`, `pickle.load`, `open`, `print`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [scripts/figures/figures_complete_run.py:20](../../scripts/figures/figures_complete_run.py#L20) `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- [scripts/figures/figures_complete_run.py:49](../../scripts/figures/figures_complete_run.py#L49) `P.save(fig, FIG / "cross_sections_local_thickness.png")`
- [scripts/figures/figures_complete_run.py:75](../../scripts/figures/figures_complete_run.py#L75) `P.save(fig, FIG / "pore_size_2d_vs_3d.pdf")`
- [scripts/figures/figures_complete_run.py:79](../../scripts/figures/figures_complete_run.py#L79) `sys.path.insert(0, str(C.HYDRO_ANALYSIS_ROOT))`
- [scripts/figures/figures_complete_run.py:110](../../scripts/figures/figures_complete_run.py#L110) `P.save(fig, FIG / "msd_simulated_vs_spt.pdf")`
- [scripts/figures/figures_complete_run.py:115](../../scripts/figures/figures_complete_run.py#L115) `run = json.loads((RUN / "complete_run.json").read_text(encoding="utf-8"))`
- [scripts/figures/figures_complete_run.py:116](../../scripts/figures/figures_complete_run.py#L116) `ex = dict(np.load(RUN / "cross_sections_examples.npz"))`
- [scripts/figures/figures_complete_run.py:117](../../scripts/figures/figures_complete_run.py#L117) `geo = pickle.load(open(C.CACHE_DIR / f"cube_{C.CUBE_STATE}_geometry.pkl", "rb"))`

## scripts/figures/figures_cube.py

- Modul: `scripts.figures.figures_cube`; 292 Textzeilen.
- Ziel: `scripts/network_expansion/report.py`.
- Einstieg: `if __name__ == "__main__"` vorhanden.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel bis hoch; echte Ablaufsteuerung übernehmen, globale Zustände, Varianten, Cachepfade und Prozessisolation erhalten. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Figures and workbook of the calibrated 20 mg/mL network (consumer stage: reads caches and result files only,
no refits). Style: Styleguide_Figures_Dissertation.md (hydrosim/plotting.py), plots PDF, images PNG 600 dpi,
English labels, no titles.

Reads:  CACHE_DIR/cube_<CUBE_STATE>_{network,geometry,print,diffusion,sem_D<D>}.pkl (cube_measured.py)
        CUBE_CAL_OUT/**/result.json, CUBE_CAL_OUT/block_D<D>/measured_hypopy_rule.json (cube_calibration.py)
        CUBE_CAL_OUT/block_D<D>/<point with the cube parameters>/synthetic_sem.npy (SEM figure, no tiling)
        RECON_BATCH_OUT/network_statistics_20mg.json, pores3d.json (measured images)
        OUTPUT_ROOT/spt_comparison/spt_comparison.json (spt_comparison.py: measured SPT D/D0)
        OUTPUT_ROOT/print_<edge>mm/*_summary.json (cube_print.py)
        the measured image REF (read-only) for the side-by-side panel
Writes: <STATE_DIR>/figures_cube/*.pdf|png, <STATE_DIR>/hydrogel_cube_results.xlsx (STATE_DIR = OUTPUT_ROOT for the D60
        cube, OUTPUT_ROOT/<CUBE_STATE> otherwise)
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [scripts/figures/figures_cube.py:49](../../scripts/figures/figures_cube.py#L49) — `def cache(stage):` (bis Zeile 53).
- [scripts/figures/figures_cube.py:54](../../scripts/figures/figures_cube.py#L54) — `def measured():` (bis Zeile 58).
- [scripts/figures/figures_cube.py:59](../../scripts/figures/figures_cube.py#L59) — `def calibration():` (bis Zeile 70).
- [scripts/figures/figures_cube.py:71](../../scripts/figures/figures_cube.py#L71) — `def _crop(a):` (bis Zeile 76).
- [scripts/figures/figures_cube.py:77](../../scripts/figures/figures_cube.py#L77) — `def fig_sem(img_meas, img_syn, thr_meas, thr_syn, px):` (bis Zeile 95).
- [scripts/figures/figures_cube.py:96](../../scripts/figures/figures_cube.py#L96) — `def fig_calibration(cal, meas):` (bis Zeile 131).
- [scripts/figures/figures_cube.py:132](../../scripts/figures/figures_cube.py#L132) — `def fig_lp(cal, meas):` (bis Zeile 155).
- [scripts/figures/figures_cube.py:156](../../scripts/figures/figures_cube.py#L156) — `def fig_pores(geo, hyp_cube, hyp_meas, pores3d_meas):` (bis Zeile 182).
- [scripts/figures/figures_cube.py:183](../../scripts/figures/figures_cube.py#L183) — `def fig_diffusion(bd, geo, dls, spt):` (bis Zeile 210).
- [scripts/figures/figures_cube.py:211](../../scripts/figures/figures_cube.py#L211) — `def fig_network(net):` (bis Zeile 236).
- [scripts/figures/figures_cube.py:237](../../scripts/figures/figures_cube.py#L237) — `def main():` (bis Zeile 289).

Importe (deklarierte, Verwendung nicht garantiert):

- [scripts/figures/figures_cube.py:20](../../scripts/figures/figures_cube.py#L20) `from __future__ import annotations`
- [scripts/figures/figures_cube.py:22](../../scripts/figures/figures_cube.py#L22) `import json`
- [scripts/figures/figures_cube.py:23](../../scripts/figures/figures_cube.py#L23) `import pickle`
- [scripts/figures/figures_cube.py:24](../../scripts/figures/figures_cube.py#L24) `import sys`
- [scripts/figures/figures_cube.py:25](../../scripts/figures/figures_cube.py#L25) `import warnings`
- [scripts/figures/figures_cube.py:26](../../scripts/figures/figures_cube.py#L26) `from pathlib import Path`
- [scripts/figures/figures_cube.py:28](../../scripts/figures/figures_cube.py#L28) `import numpy as np`
- [scripts/figures/figures_cube.py:29](../../scripts/figures/figures_cube.py#L29) `import pandas as pd`
- [scripts/figures/figures_cube.py:32](../../scripts/figures/figures_cube.py#L32) `from hydrosim import config as C  # noqa: E402`
- [scripts/figures/figures_cube.py:33](../../scripts/figures/figures_cube.py#L33) `from hydrosim import plotting as P  # noqa: E402`
- [scripts/figures/figures_cube.py:34](../../scripts/figures/figures_cube.py#L34) `from hydrosim.plotting import plt  # noqa: E402`
- [scripts/figures/figures_cube.py:80](../../scripts/figures/figures_cube.py#L80) `from hydrosim import hypopy_bridge as hb`
- [scripts/figures/figures_cube.py:145](../../scripts/figures/figures_cube.py#L145) `from matplotlib.ticker import FixedLocator, FixedFormatter`
- [scripts/figures/figures_cube.py:240](../../scripts/figures/figures_cube.py#L240) `from hydro_analysis.core.io import get_dls_labels`
- [scripts/figures/figures_cube.py:241](../../scripts/figures/figures_cube.py#L241) `from hydrosim.recon import pipeline`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`network`, `Styleguide_Figures_Dissertation.md`, `pkl`, `measured_hypopy_rule.json`, `synthetic_sem.npy`, `pores3d.json`, `spt_comparison.json`, `_summary.json`, `REF`, `hydrogel_cube_results.xlsx`, `figures_cube.py`, `sys.path.insert`, `str`, `Path`, `resolve`, `density`, `cache`, `open`, `pickle.load`, `measured`, `json.loads`, `read_text`, `pd.DataFrame`, `dict`, `m.items`, `calibration`, `sorted`, `C.CUBE_CAL_OUT.glob`, `f.read_text`, `grp.startswith`, `float`, `grp.split`, `rows.append`, `_crop`, `fig_sem`, `thresholds`, `np.percentile`, `P.style`, `plt.figure`, `enumerate`, `fig.add_axes`, `ax.imshow`, `ax.set_axis_off`, `in`, `ax.contour`, `hb.cleaned_mask`, `astype`, `P.panel_label`, `P.scalebar`, `P.save`, `fig_calibration`, `list`, `groups.append`, `len`, `plt.subplots`, `ax.axvspan`, `np.arange`, `sub.iterrows`, `mean`, `std`, `ax.plot`, `np.isclose`, `sel.iterrows`, `ax.axvline`, `ax.set_yticks`, `ax.set_yticklabels`, `ax.set_xlabel`, `ax.set_xlim`, `ax.legend`, `fig_lp`, `str.startswith`, `sort_values`, `ax.axhspan`, `ax.axhline`, `ax.set_xscale`, `P.add_log_minor_ticks`, `ax.xaxis.set_major_locator`, `FixedLocator`, `ax.xaxis.set_major_formatter`, `FixedFormatter`, `length`, `ax.set_ylabel`, `fig_pores`, `thickness`, `reshape`, `sum`, `counts.sum`, `np.diff`, `ax.fill_between`, `w.max`, `ax.errorbar`, `size`, `max`, `ax.set_ylim`, `fig_diffusion`, `steric`, `hydrodynamic`, `ax.text`, `ax.get_xaxis_transform`, `dls.values`, `P.size_color`, `mL`, `d`, `fig_network`, `fig.add_subplot`, `plt.get_cmap`, `zip`, `np.floor`, `np.flatnonzero`, `np.abs`, `box.min`, `np.split`, `cmap`, `setter`, `ax.set_box_aspect`, `ax.grid`, `x`, `y`, `ax.set_zlabel`, `z`, `ax.tick_params`, `main`, `warnings.filterwarnings`, `FIG.mkdir`, `rule.items`, `por.values`, `get_dls_labels`, `items`, `parameters`, `pipeline.load_image`, `np.load`, `rule.set_index`, `np.mean`, `np.std`, `next`, `glob`, `pd.ExcelWriter`, `getattr`, `dir`, `k.isupper`, `to_excel`, `meas.to_excel`, `rule.to_excel`, `cal.drop`, `np.isscalar`, `pr.items`, `print_sum.items`, `print`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [scripts/figures/figures_cube.py:31](../../scripts/figures/figures_cube.py#L31) `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- [scripts/figures/figures_cube.py:50](../../scripts/figures/figures_cube.py#L50) `with open(C.CACHE_DIR / f"cube_{C.CUBE_STATE}_{stage}.pkl", "rb") as fh:`
- [scripts/figures/figures_cube.py:51](../../scripts/figures/figures_cube.py#L51) `return pickle.load(fh)`
- [scripts/figures/figures_cube.py:55](../../scripts/figures/figures_cube.py#L55) `m = json.loads((C.RECON_BATCH_OUT / "network_statistics_20mg.json").read_text(encoding="utf-8"))`
- [scripts/figures/figures_cube.py:62](../../scripts/figures/figures_cube.py#L62) `r = json.loads(f.read_text(encoding="utf-8"))`
- [scripts/figures/figures_cube.py:93](../../scripts/figures/figures_cube.py#L93) `P.save(fig, FIG / "sem_measured_vs_synthetic.png")`
- [scripts/figures/figures_cube.py:129](../../scripts/figures/figures_cube.py#L129) `P.save(fig, FIG / "calibration_z_scores.pdf")`
- [scripts/figures/figures_cube.py:153](../../scripts/figures/figures_cube.py#L153) `P.save(fig, FIG / "persistence_length_calibration.pdf")`
- [scripts/figures/figures_cube.py:180](../../scripts/figures/figures_cube.py#L180) `P.save(fig, FIG / "pore_sizes_cube_vs_measured.pdf")`
- [scripts/figures/figures_cube.py:208](../../scripts/figures/figures_cube.py#L208) `P.save(fig, FIG / "diffusion_vs_particle_size.pdf")`
- [scripts/figures/figures_cube.py:234](../../scripts/figures/figures_cube.py#L234) `P.save(fig, FIG / "cube_network_3d.png")`
- [scripts/figures/figures_cube.py:239](../../scripts/figures/figures_cube.py#L239) `sys.path.insert(0, str(C.HYDRO_ANALYSIS_ROOT))`
- [scripts/figures/figures_cube.py:242](../../scripts/figures/figures_cube.py#L242) `FIG.mkdir(parents=True, exist_ok=True)`
- [scripts/figures/figures_cube.py:246](../../scripts/figures/figures_cube.py#L246) `rule = json.loads((C.CUBE_CAL_OUT / f"block_{D}" / "measured_hypopy_rule.json").read_text(encoding="utf-8"))`
- [scripts/figures/figures_cube.py:250](../../scripts/figures/figures_cube.py#L250) `por = json.loads((C.RECON_BATCH_OUT / "pores3d.json").read_text(encoding="utf-8"))`
- [scripts/figures/figures_cube.py:259](../../scripts/figures/figures_cube.py#L259) `img_syn = np.load(Path(r["path"]) / "synthetic_sem.npy")`
- [scripts/figures/figures_cube.py:262](../../scripts/figures/figures_cube.py#L262) `img_syn = np.load(C.OUTPUT_ROOT / C.CUBE_STATE / f"synthetic_sem_{D}.npy")`
- [scripts/figures/figures_cube.py:269](../../scripts/figures/figures_cube.py#L269) `spt = json.loads((C.OUTPUT_ROOT / "spt_comparison" / "spt_comparison.json").read_text(encoding="utf-8"))["measured"]`
- [scripts/figures/figures_cube.py:272](../../scripts/figures/figures_cube.py#L272) `print_sum = json.loads(next((C.OUTPUT_ROOT / f"print_{C.PRINT_EDGE_MM:g}mm").glob("*_summary.json")).read_text(encoding="utf-8"))`
- [scripts/figures/figures_cube.py:276](../../scripts/figures/figures_cube.py#L276) `.to_excel(xw, sheet_name="config", index=False)`
- [scripts/figures/figures_cube.py:277](../../scripts/figures/figures_cube.py#L277) `meas.to_excel(xw, sheet_name="measured_network_stats", index=False)`
- [scripts/figures/figures_cube.py:278](../../scripts/figures/figures_cube.py#L278) `rule.to_excel(xw, sheet_name="measured_hypopy_rule", index=False)`
- [scripts/figures/figures_cube.py:279](../../scripts/figures/figures_cube.py#L279) `cal.drop(columns=["path"]).to_excel(xw, sheet_name="calibration_points", index=False)`
- [scripts/figures/figures_cube.py:280](../../scripts/figures/figures_cube.py#L280) `pd.DataFrame([geo["geometry"]]).to_excel(xw, sheet_name="cube_geometry_3d", index=False)`
- [scripts/figures/figures_cube.py:281](../../scripts/figures/figures_cube.py#L281) `pd.DataFrame(geo["access"]).to_excel(xw, sheet_name="cube_accessible_volume", index=False)`
- [scripts/figures/figures_cube.py:282](../../scripts/figures/figures_cube.py#L282) `pd.DataFrame(bd).to_excel(xw, sheet_name="cube_diffusion", index=False)`
- [scripts/figures/figures_cube.py:283](../../scripts/figures/figures_cube.py#L283) `pd.DataFrame([{k: v for k, v in sem["hypopy"].items() if np.isscalar(v)}]).to_excel(xw, sheet_name="cube_hypopy_rule", index=False)`
- [scripts/figures/figures_cube.py:284](../../scripts/figures/figures_cube.py#L284) `pd.DataFrame([{k: v for k, v in pr.items() if np.isscalar(v)}]).to_excel(xw, sheet_name="cube_print_check", index=False)`
- [scripts/figures/figures_cube.py:285](../../scripts/figures/figures_cube.py#L285) `pd.DataFrame([{k: v for k, v in print_sum.items() if np.isscalar(v)}]).to_excel(xw, sheet_name="print_200mm", index=False)`

## scripts/figures/figures_cube_particles.py

- Modul: `scripts.figures.figures_cube_particles`; 119 Textzeilen.
- Ziel: `scripts/diffusion/report.py`.
- Einstieg: `if __name__ == "__main__"` vorhanden.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel bis hoch; echte Ablaufsteuerung übernehmen, globale Zustände, Varianten, Cachepfade und Prozessisolation erhalten. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Figures of the parameter-defined cube and its particles (consumer of scripts/diffusion/cube_particles.py, reads
OUTPUT_ROOT/cube_particles/<SIM_CUBE_NAME> only):
  cube_particles.pdf   A D_eff/D0 vs particle diameter: long-time BD (steric x F_hydro), SPT K/D0 (user's pipeline), measured
                       SPT and FRAP, Amsden curves; B exponent n of the SPT fit; C 2D MSD of the blurred tracks vs lag time;
                       D pore-size distributions (3D maximum inscribed sphere, SNOW pores, HyPoPy LT of the cross-sections)
  cross_section.png    geometric cross-section of the cube (pore white, fibrils black)
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [scripts/figures/figures_cube_particles.py:30](../../scripts/figures/figures_cube_particles.py#L30) — `def user_amsden():` (bis Zeile 37).
- [scripts/figures/figures_cube_particles.py:38](../../scripts/figures/figures_cube_particles.py#L38) — `def density(hist, k=2):` (bis Zeile 44).
- [scripts/figures/figures_cube_particles.py:45](../../scripts/figures/figures_cube_particles.py#L45) — `def main():` (bis Zeile 116).

Importe (deklarierte, Verwendung nicht garantiert):

- [scripts/figures/figures_cube_particles.py:13](../../scripts/figures/figures_cube_particles.py#L13) `from __future__ import annotations`
- [scripts/figures/figures_cube_particles.py:15](../../scripts/figures/figures_cube_particles.py#L15) `import json`
- [scripts/figures/figures_cube_particles.py:16](../../scripts/figures/figures_cube_particles.py#L16) `import sys`
- [scripts/figures/figures_cube_particles.py:17](../../scripts/figures/figures_cube_particles.py#L17) `from pathlib import Path`
- [scripts/figures/figures_cube_particles.py:19](../../scripts/figures/figures_cube_particles.py#L19) `import numpy as np`
- [scripts/figures/figures_cube_particles.py:22](../../scripts/figures/figures_cube_particles.py#L22) `from hydrosim import config as C  # noqa: E402`
- [scripts/figures/figures_cube_particles.py:23](../../scripts/figures/figures_cube_particles.py#L23) `from hydrosim import plotting as P  # noqa: E402`
- [scripts/figures/figures_cube_particles.py:24](../../scripts/figures/figures_cube_particles.py#L24) `from hydrosim.plotting import plt  # noqa: E402`
- [scripts/figures/figures_cube_particles.py:34](../../scripts/figures/figures_cube_particles.py#L34) `import MSD_Deff_over_D0_vs_Size_20mg_Amsden as A`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`particles`, `BD`, `D0`, `distributions`, `cube`, `figures_cube_particles.py`, `sys.path.insert`, `str`, `Path`, `resolve`, `sys.stdout.reconfigure`, `user_amsden`, `in`, `density`, `np.array`, `len`, `reshape`, `sum`, `c.sum`, `np.diff`, `main`, `json.loads`, `read_text`, `plt.cm.viridis`, `np.linspace`, `P.style`, `plt.subplots`, `max`, `zip`, `ax.errorbar`, `ax.plot`, `SPT`, `A.amsden_ratio`, `key.endswith`, `ax.set_xlabel`, `diameter`, `ax.set_ylabel`, `ax.set_xlim`, `ax.set_ylim`, `ax.legend`, `ax.axhline`, `ax.set_xscale`, `ax.set_yscale`, `P.add_log_minor_ticks`, `time`, `MSD`, `LT`, `ax.step`, `ax.hist`, `np.arange`, `pd_.max`, `ax.axvline`, `axs.ravel`, `P.panel_label`, `fig.subplots_adjust`, `P.save`, `np.load`, `ax.imshow`, `ax.set_axis_off`, `P.scalebar`, `print`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [scripts/figures/figures_cube_particles.py:21](../../scripts/figures/figures_cube_particles.py#L21) `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- [scripts/figures/figures_cube_particles.py:32](../../scripts/figures/figures_cube_particles.py#L32) `if str(p) not in sys.path:`
- [scripts/figures/figures_cube_particles.py:33](../../scripts/figures/figures_cube_particles.py#L33) `sys.path.insert(0, str(p))`
- [scripts/figures/figures_cube_particles.py:47](../../scripts/figures/figures_cube_particles.py#L47) `summ = json.loads((OUT / "summary.json").read_text(encoding="utf-8"))`
- [scripts/figures/figures_cube_particles.py:48](../../scripts/figures/figures_cube_particles.py#L48) `cube = json.loads((OUT / "cube.json").read_text(encoding="utf-8"))`
- [scripts/figures/figures_cube_particles.py:49](../../scripts/figures/figures_cube_particles.py#L49) `rows = [json.loads((OUT / f"particle_d{d:g}.json").read_text(encoding="utf-8")) for d, _ in C.SIM_CUBE_PARTICLES]`
- [scripts/figures/figures_cube_particles.py:106](../../scripts/figures/figures_cube_particles.py#L106) `P.save(fig, OUT / "cube_particles.pdf")`
- [scripts/figures/figures_cube_particles.py:108](../../scripts/figures/figures_cube_particles.py#L108) `ex = np.load(OUT / "cross_sections_examples.npz")`
- [scripts/figures/figures_cube_particles.py:113](../../scripts/figures/figures_cube_particles.py#L113) `P.save(fig, OUT / "cross_section.png")`

## scripts/figures/figures_data_chapter.py

- Modul: `scripts.figures.figures_data_chapter`; 791 Textzeilen.
- Ziel: `scripts/reconstruction/report.py`.
- Einstieg: `if __name__ == "__main__"` vorhanden.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel bis hoch; echte Ablaufsteuerung übernehmen, globale Zustände, Varianten, Cachepfade und Prozessisolation erhalten. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Figures of the data chapter (user, 2026-11-10, docs/task_data_chapter_expansion.md); consumer, only reads:
  OUTPUT_ROOT/data_chapter/crops.npz|json        (scripts/analysis/data_chapter_crops.py)
  OUTPUT_ROOT/expansion/*                         (scripts/expansion/expansion_network.py, expansion_diffusion.py)
  OUTPUT_ROOT/diameter_comparison/*.json          (scripts/analysis/diameter_comparison.py)
Output OUTPUT_ROOT/data_chapter/figures (crops PNG 600 dpi, plots PDF; sidecar JSON with the numbers shown):
  crop_hand_drawn.png            demonstration crop, hand-drawn fibril (013-2 = crop 2 of iteration 1): measured + user's polyline | simulated | 3D model
  crop_ladder.png                ladder system, the user's "Ladder" crop: measured (X crossings with depth step) | simulated | 3D
                                 model with the rungs (depth step at every crossing)
  ladder_depth_scale.pdf         depth differences at all X crossings of 013 with the fitted mixture (fused / free, rung d_f), profile
                                 likelihood of the visible depth, visible depth of the 7 BSE images
  crop_example.png               the user's "Example" crop: measured (X crossings) | simulated | 3D model
  crop_example_expanded.png      the same crop: 3D original | expanded by lambda_20mg (only the junctions held) | bond strain
  expansion_inventory.pdf        segment slack, junction degree, fibril length (7 images + cube)
  expansion_consistency.pdf      residuals of length, curvature, junction distance vs lambda for every weighting (013 slab, cube)
  expansion_phi.pdf              polymer volume fraction vs lambda (slabs, cube) against 20 mg/mL
  expansion_diffusion.pdf        D/D0 vs particle size and xi / HyPoPy d_EDM vs phi of the expanded cube (if expansion_diffusion ran)
  diameter_comparison.pdf        HyPoPy d_EDM and Amsden xi vs fibril diameter 3 / 7 / 10 / 14 nm
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [scripts/figures/figures_data_chapter.py:49](../../scripts/figures/figures_data_chapter.py#L49) — `def sidecar(name, data):` (bis Zeile 52).
- [scripts/figures/figures_data_chapter.py:55](../../scripts/figures/figures_data_chapter.py#L55) — `def render3d(tubes, clim, radius, spheres=(), box=None, size=1400, elev=40.0, azim=20.0, colors_=None, cmap=DEPTH_CMAP, zoom=1.0,` (bis Zeile 107).
- [scripts/figures/figures_data_chapter.py:108](../../scripts/figures/figures_data_chapter.py#L108) — `def smooth_line(P, sc, step=1.0, width=3):` (bis Zeile 123).
- [scripts/figures/figures_data_chapter.py:124](../../scripts/figures/figures_data_chapter.py#L124) — `def to_plot(P_nm):` (bis Zeile 128).
- [scripts/figures/figures_data_chapter.py:129](../../scripts/figures/figures_data_chapter.py#L129) — `def clip_runs(P, lo, hi, margin=0.0):` (bis Zeile 143).
- [scripts/figures/figures_data_chapter.py:146](../../scripts/figures/figures_data_chapter.py#L146) — `def sem_panel(ax, img, lo, hi, px_nm, bar_nm, label):` (bis Zeile 156).
- [scripts/figures/figures_data_chapter.py:157](../../scripts/figures/figures_data_chapter.py#L157) — `def img_panel(ax, img, label):` (bis Zeile 162).
- [scripts/figures/figures_data_chapter.py:163](../../scripts/figures/figures_data_chapter.py#L163) — `def depth_colorbar(fig, ax, clim, text="Depth below top layer (nm)"):` (bis Zeile 166).
- [scripts/figures/figures_data_chapter.py:167](../../scripts/figures/figures_data_chapter.py#L167) — `def three_panels():` (bis Zeile 176).
- [scripts/figures/figures_data_chapter.py:177](../../scripts/figures/figures_data_chapter.py#L177) — `def colorbar_below(fig, ax, sm, label):` (bis Zeile 186).
- [scripts/figures/figures_data_chapter.py:189](../../scripts/figures/figures_data_chapter.py#L189) — `def fig_hand(A, M):` (bis Zeile 219).
- [scripts/figures/figures_data_chapter.py:222](../../scripts/figures/figures_data_chapter.py#L222) — `def rods_in_window(A, M, lo_nm, hi_nm, margin_nm):` (bis Zeile 230).
- [scripts/figures/figures_data_chapter.py:231](../../scripts/figures/figures_data_chapter.py#L231) — `def crop_figure(A, M, x0, y0, side_px, name, label_extra=None, crossings=None, rungs=False, local_depth=False, focus=None, label_dz=False):` (bis Zeile 293).
- [scripts/figures/figures_data_chapter.py:296](../../scripts/figures/figures_data_chapter.py#L296) — `def fig_ladder(M):` (bis Zeile 354).
- [scripts/figures/figures_data_chapter.py:357](../../scripts/figures/figures_data_chapter.py#L357) — `def fig_expanded_crop(M, info):` (bis Zeile 427).
- [scripts/figures/figures_data_chapter.py:430](../../scripts/figures/figures_data_chapter.py#L430) — `def fig_expansion():` (bis Zeile 522).
- [scripts/figures/figures_data_chapter.py:525](../../scripts/figures/figures_data_chapter.py#L525) — `def fig_expansion_diffusion():` (bis Zeile 615).
- [scripts/figures/figures_data_chapter.py:618](../../scripts/figures/figures_data_chapter.py#L618) — `def fig_diameter():` (bis Zeile 659).
- [scripts/figures/figures_data_chapter.py:662](../../scripts/figures/figures_data_chapter.py#L662) — `def crop_runs(X, st, inside):` (bis Zeile 677).
- [scripts/figures/figures_data_chapter.py:678](../../scripts/figures/figures_data_chapter.py#L678) — `def fig_expanded_crop_z(M, info):` (bis Zeile 729).
- [scripts/figures/figures_data_chapter.py:730](../../scripts/figures/figures_data_chapter.py#L730) — `def fig_expansion_z():` (bis Zeile 766).
- [scripts/figures/figures_data_chapter.py:767](../../scripts/figures/figures_data_chapter.py#L767) — `def main():` (bis Zeile 788).

Importe (deklarierte, Verwendung nicht garantiert):

- [scripts/figures/figures_data_chapter.py:24](../../scripts/figures/figures_data_chapter.py#L24) `from __future__ import annotations`
- [scripts/figures/figures_data_chapter.py:26](../../scripts/figures/figures_data_chapter.py#L26) `import json`
- [scripts/figures/figures_data_chapter.py:27](../../scripts/figures/figures_data_chapter.py#L27) `import sys`
- [scripts/figures/figures_data_chapter.py:28](../../scripts/figures/figures_data_chapter.py#L28) `from pathlib import Path`
- [scripts/figures/figures_data_chapter.py:30](../../scripts/figures/figures_data_chapter.py#L30) `import numpy as np`
- [scripts/figures/figures_data_chapter.py:33](../../scripts/figures/figures_data_chapter.py#L33) `from hydrosim import config as C  # noqa: E402`
- [scripts/figures/figures_data_chapter.py:34](../../scripts/figures/figures_data_chapter.py#L34) `from hydrosim import plotting as PL  # noqa: E402`
- [scripts/figures/figures_data_chapter.py:35](../../scripts/figures/figures_data_chapter.py#L35) `import matplotlib.pyplot as plt  # noqa: E402`
- [scripts/figures/figures_data_chapter.py:36](../../scripts/figures/figures_data_chapter.py#L36) `from matplotlib import cm, colors  # noqa: E402`
- [scripts/figures/figures_data_chapter.py:59](../../scripts/figures/figures_data_chapter.py#L59) `import pyvista as pv`
- [scripts/figures/figures_data_chapter.py:297](../../scripts/figures/figures_data_chapter.py#L297) `from hydrosim.recon import scale as SC`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`chapter`, `json`, `figures`, `fibril`, `measured`, `rungs`, `mixture`, `lambda_20mg`, `length`, `weighting`, `lambda`, `cube`, `figures_data_chapter.py`, `sys.path.insert`, `str`, `Path`, `resolve`, `sys.stdout.reconfigure`, `sidecar`, `write_text`, `json.dumps`, `rendering`, `render3d`, `Tubes`, `of`, `scalar`, `spheres`, `pv.Plotter`, `pl.set_background`, `enumerate`, `len`, `smooth_line`, `pv.lines_from_points`, `pl.add_mesh`, `line.tube`, `np.atleast_2d`, `pv.Sphere`, `pv.Line`, `tube`, `in`, `pv.Box`, `outline`, `pl.enable_parallel_projection`, `np.asarray`, `float`, `np.linalg.norm`, `np.radians`, `np.array`, `np.sin`, `np.cos`, `front`, `box`, `panel`, `np.cross`, `pu.max`, `pu.min`, `pr.max`, `pr.min`, `tuple`, `pl.reset_camera_clipping_range`, `max`, `pl.screenshot`, `pl.close`, `points`, `np.concatenate`, `np.cumsum`, `np.diff`, `np.linspace`, `int`, `np.column_stack`, `np.interp`, `range`, `np.ones`, `np.convolve`, `np.vstack`, `to_plot`, `frame`, `clip_runs`, `np.all`, `cur.append`, `runs.append`, `sem_panel`, `ax.imshow`, `ax.set_xlim`, `ax.set_ylim`, `ax.set_autoscale_on`, `ax.set_xticks`, `ax.set_yticks`, `PL.scalebar`, `PL.panel_label`, `img_panel`, `ax.set_axis_off`, `depth_colorbar`, `layer`, `colorbar_below`, `cm.ScalarMappable`, `colors.Normalize`, `three_panels`, `side`, `bars`, `plt.figure`, `fig.set_layout_engine`, `fig.add_axes`, `ax.get_position`, `fig.get_figheight`, `fig.colorbar`, `cb.set_label`, `cb.ax.tick_params`, `fig_hand`, `np.percentile`, `zf.min`, `depth.max`, `PL.style`, `plot`, `depth`, `ax.set_anchor`, `PL.save`, `fit`, `rods_in_window`, `astype`, `out.append`, `crop_figure`, `colour`, `slice`, `round`, `the`, `crop`, `zz.min`, `zz.max`, `np.floor`, `np.ceil`, `or`, `min`, `sorted`, `crossing`, `np.argmin`, `np.hypot`, `zz.append`, `rung_list.append`, `annotate`, `text`, `x.get`, `info.update`, `fig_ladder`, `np.sqrt`, `plt.subplots`, `np.arange`, `a.hist`, `SC._pdf`, `np.full_like`, `np.exp`, `a.plot`, `fused`, `a.axvline`, `a.text`, `a.get_ylim`, `a.set_xlabel`, `z`, `a.set_ylabel`, `a.legend`, `plt.get_cmap`, `lad.items`, `b.plot`, `pn.min`, `cols`, `n.replace`, `rows.append`, `b.axhline`, `b.set_ylim`, `b.set_xlim`, `b.set_xlabel`, `b.set_ylabel`, `b.legend`, `c.errorbar`, `c.axhline`, `Ds.mean`, `Ds.std`, `c.set_xticks`, `c.set_xticklabels`, `replace`, `c.set_ylabel`, `c.legend`, `fig.tight_layout`, `fig_expanded_crop`, `json.loads`, `read_text`, `np.load`, `k.startswith`, `abs`, `k.split`, `key.split`, `zip`, `tubes0.append`, `tubes1.append`, `strain.append`, `all1.min`, `all1.max`, `np.ravel`, `all0.min`, `all0.max`, `np.clip`, `strain`, `next`, `np.median`, `B`, `fig_expansion`, `change`, `slab`, `C.EXPAND_DETAIL_IMAGE.replace`, `items`, `a.set_ylim`, `a.set_title`, `legend`, `E.items`, `ax.plot`, `m.get`, `ax.axhline`, `mL`, `ax.set_yscale`, `ax.set_xlabel`, `ax.set_ylabel`, `ax.legend`, `PL.add_log_minor_ticks`, `np.maximum`, `hist`, `dh.sum`, `np.logspace`, `set_yscale`, `set_xlabel`, `set_ylabel`, `degree`, `set_xlim`, `set_xscale`, `isinstance`, `fig_expansion_diffusion`, `p.exists`, `print`, `p.read_text`, `cmap`, `np.log`, `styles.get`, `col_of`, `q.get`, `trapped`, `a.errorbar`, `a.set_yscale`, `diameter`, `A`, `SPT`, `phi`, `a.inset_axes`, `colors.ListedColormap`, `colors.LogNorm`, `cb.set_ticks`, `cb.set_ticklabels`, `cb.ax.minorticks_off`, `r.get`, `b.errorbar`, `pz.read_text`, `pz.exists`, `b.axvline`, `c.axvline`, `c.set_xlim`, `c.set_ylim`, `c.set_xlabel`, `fig_diameter`, `a.annotate`, `d`, `a.set_xticks`, `b.set_xticks`, `d_EDM`, `only`, `crop_runs`, `fig_expanded_crop_z`, `map`, `np.max`, `np.abs`, `np.ptp`, `fig_expansion_z`, `series.append`, `axhline`, `set_yticks`, `set_yticklabels`, `get_legend_handles_labels`, `contour`, `Inclination`, `a_.set_xlabel`, `main`, `OUT.mkdir`, `if`, `exists`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [scripts/figures/figures_data_chapter.py:32](../../scripts/figures/figures_data_chapter.py#L32) `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- [scripts/figures/figures_data_chapter.py:50](../../scripts/figures/figures_data_chapter.py#L50) `(OUT / f"{name}.json").write_text(json.dumps(data, indent=1, default=float), encoding="utf-8")`
- [scripts/figures/figures_data_chapter.py:213](../../scripts/figures/figures_data_chapter.py#L213) `PL.save(fig, OUT / "crop_hand_drawn.png")`
- [scripts/figures/figures_data_chapter.py:284](../../scripts/figures/figures_data_chapter.py#L284) `PL.save(fig, OUT / f"{name}.png")`
- [scripts/figures/figures_data_chapter.py:349](../../scripts/figures/figures_data_chapter.py#L349) `PL.save(fig, OUT / "ladder_depth_scale.pdf")`
- [scripts/figures/figures_data_chapter.py:358](../../scripts/figures/figures_data_chapter.py#L358) `E = json.loads((EXP / "expansion_images.json").read_text(encoding="utf-8"))[C.EXPAND_DETAIL_IMAGE]`
- [scripts/figures/figures_data_chapter.py:359](../../scripts/figures/figures_data_chapter.py#L359) `Z = np.load(EXP / f"detail_{C.EXPAND_DETAIL_IMAGE}.npz")`
- [scripts/figures/figures_data_chapter.py:419](../../scripts/figures/figures_data_chapter.py#L419) `PL.save(fig, OUT / "crop_example_expanded.png")`
- [scripts/figures/figures_data_chapter.py:431](../../scripts/figures/figures_data_chapter.py#L431) `E = json.loads((EXP / "expansion_images.json").read_text(encoding="utf-8"))`
- [scripts/figures/figures_data_chapter.py:432](../../scripts/figures/figures_data_chapter.py#L432) `Cb = json.loads((EXP / "expansion_cube.json").read_text(encoding="utf-8"))`
- [scripts/figures/figures_data_chapter.py:457](../../scripts/figures/figures_data_chapter.py#L457) `PL.save(fig, OUT / "expansion_consistency.pdf")`
- [scripts/figures/figures_data_chapter.py:479](../../scripts/figures/figures_data_chapter.py#L479) `PL.save(fig, OUT / "expansion_phi.pdf")`
- [scripts/figures/figures_data_chapter.py:509](../../scripts/figures/figures_data_chapter.py#L509) `PL.save(fig, OUT / "expansion_inventory.pdf")`
- [scripts/figures/figures_data_chapter.py:530](../../scripts/figures/figures_data_chapter.py#L530) `R = json.loads(p.read_text(encoding="utf-8"))`
- [scripts/figures/figures_data_chapter.py:579](../../scripts/figures/figures_data_chapter.py#L579) `Rz = json.loads(pz.read_text(encoding="utf-8"))["rows"] if pz.exists() else []`
- [scripts/figures/figures_data_chapter.py:612](../../scripts/figures/figures_data_chapter.py#L612) `PL.save(fig, OUT / "expansion_diffusion.pdf")`
- [scripts/figures/figures_data_chapter.py:623](../../scripts/figures/figures_data_chapter.py#L623) `R = json.loads(p.read_text(encoding="utf-8"))`
- [scripts/figures/figures_data_chapter.py:653](../../scripts/figures/figures_data_chapter.py#L653) `PL.save(fig, OUT / "diameter_comparison.pdf")`
- [scripts/figures/figures_data_chapter.py:684](../../scripts/figures/figures_data_chapter.py#L684) `Z = np.load(p)`
- [scripts/figures/figures_data_chapter.py:720](../../scripts/figures/figures_data_chapter.py#L720) `PL.save(fig, OUT / "crop_example_expanded_z.png")`
- [scripts/figures/figures_data_chapter.py:734](../../scripts/figures/figures_data_chapter.py#L734) `R = json.loads(p.read_text(encoding="utf-8"))`
- [scripts/figures/figures_data_chapter.py:760](../../scripts/figures/figures_data_chapter.py#L760) `PL.save(fig, OUT / "expansion_z.pdf")`
- [scripts/figures/figures_data_chapter.py:768](../../scripts/figures/figures_data_chapter.py#L768) `OUT.mkdir(parents=True, exist_ok=True)`
- [scripts/figures/figures_data_chapter.py:769](../../scripts/figures/figures_data_chapter.py#L769) `A = np.load(SRC / "crops.npz")`
- [scripts/figures/figures_data_chapter.py:770](../../scripts/figures/figures_data_chapter.py#L770) `M = json.loads((SRC / "crops.json").read_text(encoding="utf-8"))`

## scripts/figures/figures_diffusion_chapter.py

- Modul: `scripts.figures.figures_diffusion_chapter`; 191 Textzeilen.
- Ziel: `scripts/diffusion/report.py`.
- Einstieg: `if __name__ == "__main__"` vorhanden.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel bis hoch; echte Ablaufsteuerung übernehmen, globale Zustände, Varianten, Cachepfade und Prozessisolation erhalten. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Figures and table of the network matched to the data chapter (consumer of
scripts/diffusion/diffusion_match_chapter.py, reads OUTPUT_ROOT/diffusion_match_chapter only):
  scan_vs_phi.pdf          K/D0 (35, 50 nm), Amsden xi and exponent n over phi, one row per fibril diameter, measured bands
  final_amsden_pores.pdf   final networks: D_eff/D0 vs size with the user's Amsden curve (r_f 1.5 nm), n vs size,
                           pore-size distributions (3D maximum inscribed sphere, SNOW pores, HyPoPy LT of the cross-sections)
  final_cross_sections.png one geometric cross-section per final network (pore white, fibrils black)
  table.json               numbers of the HTML page
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [scripts/figures/figures_diffusion_chapter.py:33](../../scripts/figures/figures_diffusion_chapter.py#L33) — `def load(name):` (bis Zeile 36).
- [scripts/figures/figures_diffusion_chapter.py:37](../../scripts/figures/figures_diffusion_chapter.py#L37) — `def user_amsden():` (bis Zeile 44).
- [scripts/figures/figures_diffusion_chapter.py:45](../../scripts/figures/figures_diffusion_chapter.py#L45) — `def rebin(hist, k):` (bis Zeile 51).
- [scripts/figures/figures_diffusion_chapter.py:52](../../scripts/figures/figures_diffusion_chapter.py#L52) — `def kr(pt, s, key="K_ratio"):` (bis Zeile 55).
- [scripts/figures/figures_diffusion_chapter.py:56](../../scripts/figures/figures_diffusion_chapter.py#L56) — `def scan_figure(summ, meas):` (bis Zeile 93).
- [scripts/figures/figures_diffusion_chapter.py:94](../../scripts/figures/figures_diffusion_chapter.py#L94) — `def final_figure(summ, meas):` (bis Zeile 150).
- [scripts/figures/figures_diffusion_chapter.py:151](../../scripts/figures/figures_diffusion_chapter.py#L151) — `def table(summ, meas, finals):` (bis Zeile 179).
- [scripts/figures/figures_diffusion_chapter.py:180](../../scripts/figures/figures_diffusion_chapter.py#L180) — `def main():` (bis Zeile 188).

Importe (deklarierte, Verwendung nicht garantiert):

- [scripts/figures/figures_diffusion_chapter.py:14](../../scripts/figures/figures_diffusion_chapter.py#L14) `from __future__ import annotations`
- [scripts/figures/figures_diffusion_chapter.py:16](../../scripts/figures/figures_diffusion_chapter.py#L16) `import json`
- [scripts/figures/figures_diffusion_chapter.py:17](../../scripts/figures/figures_diffusion_chapter.py#L17) `import sys`
- [scripts/figures/figures_diffusion_chapter.py:18](../../scripts/figures/figures_diffusion_chapter.py#L18) `from pathlib import Path`
- [scripts/figures/figures_diffusion_chapter.py:20](../../scripts/figures/figures_diffusion_chapter.py#L20) `import numpy as np`
- [scripts/figures/figures_diffusion_chapter.py:23](../../scripts/figures/figures_diffusion_chapter.py#L23) `from hydrosim import config as C  # noqa: E402`
- [scripts/figures/figures_diffusion_chapter.py:24](../../scripts/figures/figures_diffusion_chapter.py#L24) `from hydrosim import plotting as P  # noqa: E402`
- [scripts/figures/figures_diffusion_chapter.py:25](../../scripts/figures/figures_diffusion_chapter.py#L25) `from hydrosim.plotting import plt  # noqa: E402`
- [scripts/figures/figures_diffusion_chapter.py:41](../../scripts/figures/figures_diffusion_chapter.py#L41) `import MSD_Deff_over_D0_vs_Size_20mg_Amsden as A`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`chapter`, `D0`, `curve`, `distributions`, `network`, `figures_diffusion_chapter.py`, `sys.path.insert`, `str`, `Path`, `resolve`, `sys.stdout.reconfigure`, `nm`, `load`, `json.loads`, `read_text`, `user_amsden`, `in`, `rebin`, `merged`, `np.array`, `len`, `reshape`, `sum`, `kr`, `get`, `scan_figure`, `list`, `P.style`, `plt.subplots`, `enumerate`, `sorted`, `ax.axhspan`, `ax.errorbar`, `ax.set_xlabel`, `ax.set_ylabel`, `ax.set_ylim`, `ax.legend`, `ax.set_title`, `ax.plot`, `ax.axvline`, `P.panel_label`, `P.save`, `final_figure`, `items`, `np.linspace`, `A.amsden_ratio`, `finals.items`, `ax.set_xlim`, `diameter`, `ax.axhline`, `ax.step`, `c.sum`, `np.diff`, `density`, `zip`, `np.load`, `ax.imshow`, `ax.set_axis_off`, `P.scalebar`, `table`, `write_text`, `json.dumps`, `rows.items`, `print`, `main`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [scripts/figures/figures_diffusion_chapter.py:22](../../scripts/figures/figures_diffusion_chapter.py#L22) `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- [scripts/figures/figures_diffusion_chapter.py:33](../../scripts/figures/figures_diffusion_chapter.py#L33) `def load(name):`
- [scripts/figures/figures_diffusion_chapter.py:34](../../scripts/figures/figures_diffusion_chapter.py#L34) `return json.loads((OUT / name / "point.json").read_text(encoding="utf-8"))`
- [scripts/figures/figures_diffusion_chapter.py:39](../../scripts/figures/figures_diffusion_chapter.py#L39) `if str(p) not in sys.path:`
- [scripts/figures/figures_diffusion_chapter.py:40](../../scripts/figures/figures_diffusion_chapter.py#L40) `sys.path.insert(0, str(p))`
- [scripts/figures/figures_diffusion_chapter.py:62](../../scripts/figures/figures_diffusion_chapter.py#L62) `pts = sorted([load(n) for n in info["scan"]] + [load(info["star"])], key=lambda p: p["phi_target"])`
- [scripts/figures/figures_diffusion_chapter.py:91](../../scripts/figures/figures_diffusion_chapter.py#L91) `P.save(fig, OUT / "scan_vs_phi.pdf")`
- [scripts/figures/figures_diffusion_chapter.py:96](../../scripts/figures/figures_diffusion_chapter.py#L96) `finals = {v: load(info["final"]) for v, info in summ["variants"].items()}`
- [scripts/figures/figures_diffusion_chapter.py:138](../../scripts/figures/figures_diffusion_chapter.py#L138) `P.save(fig, OUT / "final_amsden_pores.pdf")`
- [scripts/figures/figures_diffusion_chapter.py:142](../../scripts/figures/figures_diffusion_chapter.py#L142) `ex = np.load(OUT / pt["name"] / "cross_sections_examples.npz")`
- [scripts/figures/figures_diffusion_chapter.py:147](../../scripts/figures/figures_diffusion_chapter.py#L147) `P.save(fig, OUT / "final_cross_sections.png")`
- [scripts/figures/figures_diffusion_chapter.py:170](../../scripts/figures/figures_diffusion_chapter.py#L170) `for p in sorted([load(n) for n in info["scan"]] + [load(info["star"])], key=lambda p: p["phi"])]`
- [scripts/figures/figures_diffusion_chapter.py:172](../../scripts/figures/figures_diffusion_chapter.py#L172) `(OUT / "table.json").write_text(json.dumps({"measured": meas, "final": rows, "scan": scan}, indent=1, default=float), encoding="utf-8")`
- [scripts/figures/figures_diffusion_chapter.py:181](../../scripts/figures/figures_diffusion_chapter.py#L181) `summ = json.loads((OUT / "summary.json").read_text(encoding="utf-8"))`
- [scripts/figures/figures_diffusion_chapter.py:182](../../scripts/figures/figures_diffusion_chapter.py#L182) `meas = json.loads((OUT / "measured.json").read_text(encoding="utf-8"))`

## scripts/figures/__init__.py

- Modul: `scripts.figures.__init__`; 2 Textzeilen.
- Ziel: `scripts/figures/__init__.py`.
- Einstieg: Kein __main__-Guard erkannt; Bibliothek/Test/Hilfsmodul.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel bis hoch; echte Ablaufsteuerung übernehmen, globale Zustände, Varianten, Cachepfade und Prozessisolation erhalten. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Figures and tables consuming computed caches. Entrypoints run from the file without arguments.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

Keine erkannt.

Importe (deklarierte, Verwendung nicht garantiert):

Keine erkannt.

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):



Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

Kein Ausdruck durch Suchmuster erkannt; kein Nachweis von Nebenwirkungsfreiheit.

## scripts/historical_fits/network_states.py

- Modul: `scripts.historical_fits.network_states`; 268 Textzeilen.
- Ziel: `scripts/additional/historical_sem_fit.py`.
- Einstieg: `if __name__ == "__main__"` vorhanden.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel bis hoch; echte Ablaufsteuerung übernehmen, globale Zustände, Varianten, Cachepfade und Prozessisolation erhalten. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Full pipeline for two network states (compute stage):
  wet      phi = c / rho = 1.48 % (20 mg/mL, 1.35 g/cm^3), the hydrated gel
  sem_fit  phi = q * 1.48 % with the best-fitting q and Lp of sem_parameter_fit.py,
           the network whose simulated SEM images match the measured HyPoPy results
Both use the fitted persistence length and the same SEM detector model (calibrated on sem_fit).

Per state:
 1. SEM: three network realisations of the periodic SEM block, two cuts each (6 images);
    detector model calibrated against the reference images; thresholds from the geometry
    (max IoU with the top-layer and through-pore truth masks); images written as calibrated
    OME-TIFF and measured by HyPoPy (unchanged legacy batch with figures, plus the same
    HyPoPy functions on the truth masks = pore size from the geometry in 2D).
 2. Geometry: periodic cube, exact distance field (1 nm grid), 3D cavity size (local
    thickness), throat diameter (percolation), accessible and spanning volume per particle
    size, mesh size; STL of the block scaled for 3D printing.
 3. Diffusion: BD of particles (steric) in the cube, D_eff / D0 per diameter, MSD in physical
    time (Stokes-Einstein D0 at 20 degC in water); steric x hydrodynamic (Phillips/Brinkman).

Reads:  cache/reference.pkl, cache/sem_sweep.pkl (from sem_parameter_fit.py)
Writes: cache/state_<name>.pkl, sem_images/<name>/*.tif and a HyPoPy result folder,
        geometry/<name>_block.stl, tables in <state> subfolders, network_states_exclusions.csv
Used by: figures.py
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [scripts/historical_fits/network_states.py:60](../../scripts/historical_fits/network_states.py#L60) — `def dls_diameters():` (bis Zeile 65).
- [scripts/historical_fits/network_states.py:66](../../scripts/historical_fits/network_states.py#L66) — `def best_fit():` (bis Zeile 70).
- [scripts/historical_fits/network_states.py:71](../../scripts/historical_fits/network_states.py#L71) — `def sem_job(q, lp, seed):` (bis Zeile 84).
- [scripts/historical_fits/network_states.py:85](../../scripts/historical_fits/network_states.py#L85) — `def measure_job(image, truth_top, truth_through, low, high, prep):` (bis Zeile 110).
- [scripts/historical_fits/network_states.py:111](../../scripts/historical_fits/network_states.py#L111) — `def run_sem(name, q, lp, ref, acfs, pool, excl, app=None):` (bis Zeile 153).
- [scripts/historical_fits/network_states.py:154](../../scripts/historical_fits/network_states.py#L154) — `def write_stl(path, F, h, scale_mm_per_nm, name):` (bis Zeile 171).
- [scripts/historical_fits/network_states.py:172](../../scripts/historical_fits/network_states.py#L172) — `def run_cube(name, q, lp, diameters, excl):` (bis Zeile 232).
- [scripts/historical_fits/network_states.py:233](../../scripts/historical_fits/network_states.py#L233) — `def main():` (bis Zeile 265).

Importe (deklarierte, Verwendung nicht garantiert):

- [scripts/historical_fits/network_states.py:29](../../scripts/historical_fits/network_states.py#L29) `from __future__ import annotations`
- [scripts/historical_fits/network_states.py:31](../../scripts/historical_fits/network_states.py#L31) `import os`
- [scripts/historical_fits/network_states.py:32](../../scripts/historical_fits/network_states.py#L32) `import pickle`
- [scripts/historical_fits/network_states.py:33](../../scripts/historical_fits/network_states.py#L33) `import sys`
- [scripts/historical_fits/network_states.py:34](../../scripts/historical_fits/network_states.py#L34) `import time`
- [scripts/historical_fits/network_states.py:35](../../scripts/historical_fits/network_states.py#L35) `import warnings`
- [scripts/historical_fits/network_states.py:36](../../scripts/historical_fits/network_states.py#L36) `from concurrent.futures import ProcessPoolExecutor`
- [scripts/historical_fits/network_states.py:37](../../scripts/historical_fits/network_states.py#L37) `from pathlib import Path`
- [scripts/historical_fits/network_states.py:39](../../scripts/historical_fits/network_states.py#L39) `import numpy as np`
- [scripts/historical_fits/network_states.py:40](../../scripts/historical_fits/network_states.py#L40) `import pandas as pd`
- [scripts/historical_fits/network_states.py:43](../../scripts/historical_fits/network_states.py#L43) `from hydrosim import config as C  # noqa: E402`
- [scripts/historical_fits/network_states.py:62](../../scripts/historical_fits/network_states.py#L62) `from hydro_analysis.core.io import get_dls_labels`
- [scripts/historical_fits/network_states.py:73](../../scripts/historical_fits/network_states.py#L73) `from hydrosim import sem`
- [scripts/historical_fits/network_states.py:74](../../scripts/historical_fits/network_states.py#L74) `from hydrosim.network import NetworkParams, build_network`
- [scripts/historical_fits/network_states.py:89](../../scripts/historical_fits/network_states.py#L89) `from hydrosim import hypopy_bridge as hb`
- [scripts/historical_fits/network_states.py:90](../../scripts/historical_fits/network_states.py#L90) `from hydrosim.segmentation import calibrate_threshold`
- [scripts/historical_fits/network_states.py:91](../../scripts/historical_fits/network_states.py#L91) `import preprocessing`
- [scripts/historical_fits/network_states.py:112](../../scripts/historical_fits/network_states.py#L112) `from hydrosim import sem`
- [scripts/historical_fits/network_states.py:113](../../scripts/historical_fits/network_states.py#L113) `from hydrosim.hypopy_bridge import run_batch, write_sem_tiff`
- [scripts/historical_fits/network_states.py:114](../../scripts/historical_fits/network_states.py#L114) `from hydrosim.segmentation import calibrate_threshold`
- [scripts/historical_fits/network_states.py:155](../../scripts/historical_fits/network_states.py#L155) `from skimage.measure import marching_cubes`
- [scripts/historical_fits/network_states.py:173](../../scripts/historical_fits/network_states.py#L173) `from hydrosim import diffusion, field, geometry`
- [scripts/historical_fits/network_states.py:174](../../scripts/historical_fits/network_states.py#L174) `from hydrosim.network import NetworkParams, build_network`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`states`, `model`, `each`, `geometry`, `HyPoPy`, `field`, `size`, `diameter`, `particles`, `time`, `hydrodynamic`, `sem_sweep.pkl`, `experiments`, `network_states.py`, `sys.path.insert`, `str`, `Path`, `resolve`, `images`, `dls_diameters`, `float`, `get_dls_labels`, `items`, `best_fit`, `parameters`, `sem_job`, `warnings.filterwarnings`, `build_network`, `NetworkParams`, `sem.cast_depth`, `out.append`, `dm.depth.astype`, `dm.cos_tilt.astype`, `sem.signal`, `astype`, `measure_job`, `image`, `masks`, `hb.hypopy_metrics`, `preprocessing.apply`, `calibrate_threshold`, `in`, `mask.mean`, `lt.summary`, `lt.local_thickness`, `hb.Analysis_neu._compute_pore_stats`, `mask.astype`, `hb.shape_summary`, `run_sem`, `pool.submit`, `f.result`, `sem.calibrate_appearance`, `np.random.default_rng`, `int`, `folder.mkdir`, `sem.form_image`, `sem.DepthMap`, `sem.truth_masks`, `write_sem_tiff`, `names.append`, `it.update`, `futs.append`, `zip`, `rows.append`, `print`, `len`, `run_batch`, `it.pop`, `pd.DataFrame`, `write_stl`, `np.pad`, `marching_cubes`, `np.cross`, `np.linalg.norm`, `np.zeros`, `keep.sum`, `open`, `fh.write`, `name.encode`, `ljust`, `np.uint32`, `tobytes`, `rec.tobytes`, `run_cube`, `time.perf_counter`, `field.full_field`, `net.total_length_nm`, `F.max`, `nm`, `sorted`, `set`, `np.ascontiguousarray`, `geometry.summary`, `geometry.throat_radius`, `np.nanmean`, `np.mean`, `geometry.spanning_fraction`, `np.histogram`, `np.arange`, `lt.max`, `stl_dir.mkdir`, `next`, `np.exp`, `diffusion.brinkman_factor`, `else`, `C.stokes_einstein_nm2_per_s`, `np.squeeze`, `row.update`, `excl.append`, `bd.append`, `diffusion.simulate`, `diffusion.d_eff_ratio`, `np.isfinite`, `copy`, `main`, `pickle.load`, `states.items`, `ProcessPoolExecutor`, `tuple`, `dls.values`, `pickle.dump`, `d.mkdir`, `sem_table.to_csv`, `to_csv`, `r.items`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [scripts/historical_fits/network_states.py:42](../../scripts/historical_fits/network_states.py#L42) `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- [scripts/historical_fits/network_states.py:61](../../scripts/historical_fits/network_states.py#L61) `sys.path.insert(0, str(C.HYDRO_ANALYSIS_ROOT))`
- [scripts/historical_fits/network_states.py:67](../../scripts/historical_fits/network_states.py#L67) `"""Chosen fit parameters (config, from sem_parameter_refine.py; open decision)."""`
- [scripts/historical_fits/network_states.py:121](../../scripts/historical_fits/network_states.py#L121) `folder.mkdir(parents=True, exist_ok=True)`
- [scripts/historical_fits/network_states.py:165](../../scripts/historical_fits/network_states.py#L165) `with open(path, "wb") as fh:`
- [scripts/historical_fits/network_states.py:194](../../scripts/historical_fits/network_states.py#L194) `stl_dir.mkdir(parents=True, exist_ok=True)`
- [scripts/historical_fits/network_states.py:236](../../scripts/historical_fits/network_states.py#L236) `with open(C.CACHE_DIR / "reference.pkl", "rb") as fh:`
- [scripts/historical_fits/network_states.py:237](../../scripts/historical_fits/network_states.py#L237) `ref, acfs, ref_excl = pickle.load(fh)`
- [scripts/historical_fits/network_states.py:252](../../scripts/historical_fits/network_states.py#L252) `with open(C.CACHE_DIR / f"state_{name}.pkl", "wb") as fh:`
- [scripts/historical_fits/network_states.py:253](../../scripts/historical_fits/network_states.py#L253) `pickle.dump(out, fh)`
- [scripts/historical_fits/network_states.py:255](../../scripts/historical_fits/network_states.py#L255) `d.mkdir(parents=True, exist_ok=True)`
- [scripts/historical_fits/network_states.py:256](../../scripts/historical_fits/network_states.py#L256) `sem_table.to_csv(d / f"{name}_sem_hypopy_and_geometry.csv", index=False)`
- [scripts/historical_fits/network_states.py:257](../../scripts/historical_fits/network_states.py#L257) `pd.DataFrame([cube["geometry"]]).to_csv(d / f"{name}_geometry_3d.csv", index=False)`
- [scripts/historical_fits/network_states.py:258](../../scripts/historical_fits/network_states.py#L258) `pd.DataFrame(cube["access"]).to_csv(d / f"{name}_accessible_volume.csv", index=False)`
- [scripts/historical_fits/network_states.py:260](../../scripts/historical_fits/network_states.py#L260) `.to_csv(d / f"{name}_diffusion.csv", index=False)`
- [scripts/historical_fits/network_states.py:263](../../scripts/historical_fits/network_states.py#L263) `.to_csv(C.OUTPUT_ROOT / "network_states_exclusions.csv", index=False)`

## scripts/historical_fits/sem_parameter_fit.py

- Modul: `scripts.historical_fits.sem_parameter_fit`; 141 Textzeilen.
- Ziel: `scripts/additional/historical_sem_fit.py`.
- Einstieg: `if __name__ == "__main__"` vorhanden.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel bis hoch; echte Ablaufsteuerung übernehmen, globale Zustände, Varianten, Cachepfade und Prozessisolation erhalten. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Fit of the network parameters against the measured SEM pore analysis (compute stage).

Question: which densification q = phi_SEM / phi_wet and persistence length Lp make the
simulated SEM cross-sections give the same HyPoPy results (pore fractions, pore sizes,
pore shapes, loose and restrictive category) as the 11 measured CPT images of the
20 mg/mL gel at 0.77 nm/px (HyPoPy run 20261008_205336)?

Per sweep point (q, Lp): two network realisations (seeds) in the periodic SEM block, two
cuts each (4 images). The detector model (probe blur, intensity mapping, noise) is
calibrated per point against the reference images; the loose / restrictive thresholds are
set from the geometry (maximum IoU with the top-layer / through-pore truth masks); then
HyPoPy measures the images with the same functions as the reference.

Reads:  cache/reference.pkl (written here if missing, from the raw reference TIFFs, read-only)
Writes: cache/sem_sweep.pkl, sem_fit/sem_sweep_images.csv, sem_fit/sem_sweep_score.csv,
        sem_fit/sem_fit_exclusions.csv
Used by: sem_fit_figures.py, network_states.py (best-fit parameters).
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [scripts/historical_fits/sem_parameter_fit.py:46](../../scripts/historical_fits/sem_parameter_fit.py#L46) — `def load_reference():` (bis Zeile 56).
- [scripts/historical_fits/sem_parameter_fit.py:57](../../scripts/historical_fits/sem_parameter_fit.py#L57) — `def run_point(q, lp, seeds):` (bis Zeile 93).
- [scripts/historical_fits/sem_parameter_fit.py:94](../../scripts/historical_fits/sem_parameter_fit.py#L94) — `def score_table(df, ref):` (bis Zeile 108).
- [scripts/historical_fits/sem_parameter_fit.py:109](../../scripts/historical_fits/sem_parameter_fit.py#L109) — `def main():` (bis Zeile 138).

Importe (deklarierte, Verwendung nicht garantiert):

- [scripts/historical_fits/sem_parameter_fit.py:24](../../scripts/historical_fits/sem_parameter_fit.py#L24) `from __future__ import annotations`
- [scripts/historical_fits/sem_parameter_fit.py:26](../../scripts/historical_fits/sem_parameter_fit.py#L26) `import os`
- [scripts/historical_fits/sem_parameter_fit.py:27](../../scripts/historical_fits/sem_parameter_fit.py#L27) `import pickle`
- [scripts/historical_fits/sem_parameter_fit.py:28](../../scripts/historical_fits/sem_parameter_fit.py#L28) `import sys`
- [scripts/historical_fits/sem_parameter_fit.py:29](../../scripts/historical_fits/sem_parameter_fit.py#L29) `import time`
- [scripts/historical_fits/sem_parameter_fit.py:30](../../scripts/historical_fits/sem_parameter_fit.py#L30) `import warnings`
- [scripts/historical_fits/sem_parameter_fit.py:31](../../scripts/historical_fits/sem_parameter_fit.py#L31) `from concurrent.futures import ProcessPoolExecutor, as_completed`
- [scripts/historical_fits/sem_parameter_fit.py:32](../../scripts/historical_fits/sem_parameter_fit.py#L32) `from pathlib import Path`
- [scripts/historical_fits/sem_parameter_fit.py:34](../../scripts/historical_fits/sem_parameter_fit.py#L34) `import numpy as np`
- [scripts/historical_fits/sem_parameter_fit.py:35](../../scripts/historical_fits/sem_parameter_fit.py#L35) `import pandas as pd`
- [scripts/historical_fits/sem_parameter_fit.py:38](../../scripts/historical_fits/sem_parameter_fit.py#L38) `from hydrosim import config as C  # noqa: E402`
- [scripts/historical_fits/sem_parameter_fit.py:49](../../scripts/historical_fits/sem_parameter_fit.py#L49) `from hydrosim import reference as R`
- [scripts/historical_fits/sem_parameter_fit.py:60](../../scripts/historical_fits/sem_parameter_fit.py#L60) `from hydrosim import sem`
- [scripts/historical_fits/sem_parameter_fit.py:61](../../scripts/historical_fits/sem_parameter_fit.py#L61) `from hydrosim.hypopy_bridge import hypopy_metrics`
- [scripts/historical_fits/sem_parameter_fit.py:62](../../scripts/historical_fits/sem_parameter_fit.py#L62) `from hydrosim.network import NetworkParams, build_network`
- [scripts/historical_fits/sem_parameter_fit.py:63](../../scripts/historical_fits/sem_parameter_fit.py#L63) `from hydrosim.segmentation import calibrate_threshold`
- [scripts/historical_fits/sem_parameter_fit.py:113](../../scripts/historical_fits/sem_parameter_fit.py#L113) `from hydrosim import sem  # noqa: F401  (compiles the numba kernel once before the pool)`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`analysis`, `results`, `px`, `point`, `realisations`, `each`, `model`, `geometry`, `reference.pkl`, `network_states.py`, `experiments`, `sem_parameter_fit.py`, `sys.path.insert`, `str`, `Path`, `resolve`, `load_reference`, `path.exists`, `C.CACHE_DIR.mkdir`, `open`, `pickle.dump`, `R.analyse_reference`, `pickle.load`, `run_point`, `warnings.filterwarnings`, `time.perf_counter`, `build_network`, `NetworkParams`, `sem.cast_depth`, `items.append`, `sem.signal`, `sem.calibrate_appearance`, `np.random.default_rng`, `int`, `sem.form_image`, `sem.truth_masks`, `calibrate_threshold`, `hypopy_metrics`, `rows.append`, `float`, `mean`, `score_table`, `for`, `df.groupby`, `len`, `std`, `z2.append`, `np.mean`, `stats.append`, `pd.DataFrame`, `sort_values`, `reset_index`, `main`, `OUT_DIR.mkdir`, `F401`, `ProcessPoolExecutor`, `pool.submit`, `enumerate`, `as_completed`, `f.result`, `print`, `s`, `df.to_csv`, `score.to_csv`, `excl.to_csv`, `pd.set_option`, `head`, `round`, `to_string`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [scripts/historical_fits/sem_parameter_fit.py:37](../../scripts/historical_fits/sem_parameter_fit.py#L37) `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- [scripts/historical_fits/sem_parameter_fit.py:50](../../scripts/historical_fits/sem_parameter_fit.py#L50) `C.CACHE_DIR.mkdir(parents=True, exist_ok=True)`
- [scripts/historical_fits/sem_parameter_fit.py:51](../../scripts/historical_fits/sem_parameter_fit.py#L51) `with open(path, "wb") as fh:`
- [scripts/historical_fits/sem_parameter_fit.py:52](../../scripts/historical_fits/sem_parameter_fit.py#L52) `pickle.dump(R.analyse_reference(), fh)`
- [scripts/historical_fits/sem_parameter_fit.py:53](../../scripts/historical_fits/sem_parameter_fit.py#L53) `with open(path, "rb") as fh:`
- [scripts/historical_fits/sem_parameter_fit.py:54](../../scripts/historical_fits/sem_parameter_fit.py#L54) `return pickle.load(fh)`
- [scripts/historical_fits/sem_parameter_fit.py:59](../../scripts/historical_fits/sem_parameter_fit.py#L59) `os.environ["OMP_NUM_THREADS"] = "1"`
- [scripts/historical_fits/sem_parameter_fit.py:111](../../scripts/historical_fits/sem_parameter_fit.py#L111) `OUT_DIR.mkdir(parents=True, exist_ok=True)`
- [scripts/historical_fits/sem_parameter_fit.py:129](../../scripts/historical_fits/sem_parameter_fit.py#L129) `with open(C.CACHE_DIR / "sem_sweep.pkl", "wb") as fh:`
- [scripts/historical_fits/sem_parameter_fit.py:130](../../scripts/historical_fits/sem_parameter_fit.py#L130) `pickle.dump({"images": df, "score": score, "seeds": SEEDS}, fh)`
- [scripts/historical_fits/sem_parameter_fit.py:131](../../scripts/historical_fits/sem_parameter_fit.py#L131) `df.to_csv(OUT_DIR / "sem_sweep_images.csv", index=False)`
- [scripts/historical_fits/sem_parameter_fit.py:132](../../scripts/historical_fits/sem_parameter_fit.py#L132) `score.to_csv(OUT_DIR / "sem_sweep_score.csv", index=False)`
- [scripts/historical_fits/sem_parameter_fit.py:133](../../scripts/historical_fits/sem_parameter_fit.py#L133) `excl.to_csv(OUT_DIR / "sem_fit_exclusions.csv", index=False)`

## scripts/historical_fits/sem_parameter_refine.py

- Modul: `scripts.historical_fits.sem_parameter_refine`; 145 Textzeilen.
- Ziel: `scripts/additional/historical_sem_fit.py`.
- Einstieg: `if __name__ == "__main__"` vorhanden.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel bis hoch; echte Ablaufsteuerung übernehmen, globale Zustände, Varianten, Cachepfade und Prozessisolation erhalten. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Refinement of the SEM fit (compute stage), after sem_parameter_fit.py showed that
(a) the loose category matches at q ~ 20 and the restrictive one at q ~ 30, and
(b) the shape targets (circularity, solidity of the restrictive pores) dominate the
    equal-weight score and push the optimum to the grid edge (q = 40).

Varied here, on the same simulated images per sweep point:
  q x Lp                  finer grid around the restrictive match
  top-layer depth         5.5 / 8 / 11 nm (truth mask of the loose category; PROPOSED value 11 nm)
  preprocessing           "none" (user, 2026-10-12) and, as a sensitivity check only,
                          "reference median": HyPoPy preprocessing with the median settings of
                          the 11 reference images, before thresholding (the measured thresholds
                          were set on preprocessed images)
Two scores: all 12 targets ("all"), and pore fraction + pore size only ("size").

Reads:  cache/reference.pkl; reference run summary (preprocessing settings)
Writes: cache/sem_refine.pkl, sem_fit/sem_refine_images.csv, sem_fit/sem_refine_score.csv
Used by: network_states.py (state "sem_fit"), figures.py
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [scripts/historical_fits/sem_parameter_refine.py:52](../../scripts/historical_fits/sem_parameter_refine.py#L52) — `def reference_preprocessing():` (bis Zeile 59).
- [scripts/historical_fits/sem_parameter_refine.py:60](../../scripts/historical_fits/sem_parameter_refine.py#L60) — `def run_point(q, lp, prep):` (bis Zeile 98).
- [scripts/historical_fits/sem_parameter_refine.py:99](../../scripts/historical_fits/sem_parameter_refine.py#L99) — `def scores(df, ref):` (bis Zeile 112).
- [scripts/historical_fits/sem_parameter_refine.py:113](../../scripts/historical_fits/sem_parameter_refine.py#L113) — `def main():` (bis Zeile 142).

Importe (deklarierte, Verwendung nicht garantiert):

- [scripts/historical_fits/sem_parameter_refine.py:24](../../scripts/historical_fits/sem_parameter_refine.py#L24) `from __future__ import annotations`
- [scripts/historical_fits/sem_parameter_refine.py:26](../../scripts/historical_fits/sem_parameter_refine.py#L26) `import os`
- [scripts/historical_fits/sem_parameter_refine.py:27](../../scripts/historical_fits/sem_parameter_refine.py#L27) `import pickle`
- [scripts/historical_fits/sem_parameter_refine.py:28](../../scripts/historical_fits/sem_parameter_refine.py#L28) `import sys`
- [scripts/historical_fits/sem_parameter_refine.py:29](../../scripts/historical_fits/sem_parameter_refine.py#L29) `import time`
- [scripts/historical_fits/sem_parameter_refine.py:30](../../scripts/historical_fits/sem_parameter_refine.py#L30) `import warnings`
- [scripts/historical_fits/sem_parameter_refine.py:31](../../scripts/historical_fits/sem_parameter_refine.py#L31) `from concurrent.futures import ProcessPoolExecutor, as_completed`
- [scripts/historical_fits/sem_parameter_refine.py:32](../../scripts/historical_fits/sem_parameter_refine.py#L32) `from pathlib import Path`
- [scripts/historical_fits/sem_parameter_refine.py:34](../../scripts/historical_fits/sem_parameter_refine.py#L34) `import numpy as np`
- [scripts/historical_fits/sem_parameter_refine.py:35](../../scripts/historical_fits/sem_parameter_refine.py#L35) `import pandas as pd`
- [scripts/historical_fits/sem_parameter_refine.py:39](../../scripts/historical_fits/sem_parameter_refine.py#L39) `from hydrosim import config as C  # noqa: E402`
- [scripts/historical_fits/sem_parameter_refine.py:40](../../scripts/historical_fits/sem_parameter_refine.py#L40) `from scripts.historical_fits.sem_parameter_fit import load_reference  # noqa: E402`
- [scripts/historical_fits/sem_parameter_refine.py:63](../../scripts/historical_fits/sem_parameter_refine.py#L63) `from hydrosim import sem`
- [scripts/historical_fits/sem_parameter_refine.py:64](../../scripts/historical_fits/sem_parameter_refine.py#L64) `from hydrosim.hypopy_bridge import batch_unthresholded, hypopy_metrics`
- [scripts/historical_fits/sem_parameter_refine.py:65](../../scripts/historical_fits/sem_parameter_refine.py#L65) `from hydrosim.network import NetworkParams, build_network`
- [scripts/historical_fits/sem_parameter_refine.py:66](../../scripts/historical_fits/sem_parameter_refine.py#L66) `from hydrosim.segmentation import calibrate_threshold`
- [scripts/historical_fits/sem_parameter_refine.py:67](../../scripts/historical_fits/sem_parameter_refine.py#L67) `import preprocessing   # HyPoPy module, on sys.path through hypopy_bridge`
- [scripts/historical_fits/sem_parameter_refine.py:118](../../scripts/historical_fits/sem_parameter_refine.py#L118) `from hydrosim import sem  # noqa: F401`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`fit`, `that`, `and`, `targets`, `edge`, `nm`, `thresholding`, `only`, `summary`, `network_states.py`, `experiments`, `sem_parameter_refine.py`, `sys.path.insert`, `str`, `Path`, `resolve`, `PROPOSED`, `reference_preprocessing`, `pd.read_csv`, `load_reference`, `astype`, `str.replace`, `str.split`, `isin`, `float`, `np.median`, `run_point`, `warnings.filterwarnings`, `time.perf_counter`, `build_network`, `NetworkParams`, `sem.cast_depth`, `items.append`, `sem.signal`, `sem.calibrate_appearance`, `np.random.default_rng`, `int`, `sem.form_image`, `preprocessing.apply`, `sem.truth_masks`, `variants.items`, `calibrate_threshold`, `hypopy_metrics`, `rows.append`, `through.mean`, `top.mean`, `scores`, `df.groupby`, `dict`, `zip`, `mean`, `std`, `np.mean`, `out.append`, `pd.DataFrame`, `main`, `print`, `ProcessPoolExecutor`, `pool.submit`, `enumerate`, `as_completed`, `f.result`, `len`, `s`, `open`, `pickle.dump`, `df.to_csv`, `sc.to_csv`, `pd.set_option`, `in`, `sort_values`, `head`, `round`, `to_string`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [scripts/historical_fits/sem_parameter_refine.py:37](../../scripts/historical_fits/sem_parameter_refine.py#L37) `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- [scripts/historical_fits/sem_parameter_refine.py:38](../../scripts/historical_fits/sem_parameter_refine.py#L38) `sys.path.insert(0, str(Path(__file__).resolve().parent))`
- [scripts/historical_fits/sem_parameter_refine.py:62](../../scripts/historical_fits/sem_parameter_refine.py#L62) `os.environ["OMP_NUM_THREADS"] = "1"`
- [scripts/historical_fits/sem_parameter_refine.py:67](../../scripts/historical_fits/sem_parameter_refine.py#L67) `import preprocessing   # HyPoPy module, on sys.path through hypopy_bridge`
- [scripts/historical_fits/sem_parameter_refine.py:130](../../scripts/historical_fits/sem_parameter_refine.py#L130) `with open(C.CACHE_DIR / "sem_refine.pkl", "wb") as fh:`
- [scripts/historical_fits/sem_parameter_refine.py:131](../../scripts/historical_fits/sem_parameter_refine.py#L131) `pickle.dump({"images": df, "score": sc, "preprocessing": prep, "seeds": SEEDS}, fh)`
- [scripts/historical_fits/sem_parameter_refine.py:132](../../scripts/historical_fits/sem_parameter_refine.py#L132) `df.to_csv(OUT_DIR / "sem_refine_images.csv", index=False)`
- [scripts/historical_fits/sem_parameter_refine.py:133](../../scripts/historical_fits/sem_parameter_refine.py#L133) `sc.to_csv(OUT_DIR / "sem_refine_score.csv", index=False)`

## scripts/historical_fits/__init__.py

- Modul: `scripts.historical_fits.__init__`; 2 Textzeilen.
- Ziel: `scripts/historical_fits/__init__.py`.
- Einstieg: Kein __main__-Guard erkannt; Bibliothek/Test/Hilfsmodul.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel bis hoch; echte Ablaufsteuerung übernehmen, globale Zustände, Varianten, Cachepfade und Prozessisolation erhalten. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Historical SEM densification experiments (kept reproducible). Entrypoints run from the file without arguments.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

Keine erkannt.

Importe (deklarierte, Verwendung nicht garantiert):

Keine erkannt.

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`experiments`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

Kein Ausdruck durch Suchmuster erkannt; kein Nachweis von Nebenwirkungsfreiheit.

## scripts/networks/apartment_dummy.py

- Modul: `scripts.networks.apartment_dummy`; 178 Textzeilen.
- Ziel: `scripts/additional/apartment.py`.
- Einstieg: `if __name__ == "__main__"` vorhanden.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel bis hoch; echte Ablaufsteuerung übernehmen, globale Zustände, Varianten, Cachepfade und Prozessisolation erhalten. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Dummy cube (user, 2026-10-28): an apartment of rooms (3-17 m^2, 2.60 m high) connected by doors instead of fibrils, run through
the same pore and diffusion tools as the hydrogel; particles 1, 50, 80 and 100 cm, free diffusion constants, BD step ~10 cm.
Geometry: hydrosim/apartment.py (periodic floor, lengths in cm), parameters APT_* in hydrosim/config.py.

Pores (geometric):
  rooms           clear floor areas of the plan (the truth), doors per room;
  3D              maximum inscribed sphere (local thickness, grid 2 x APT_GRID_CM), percolation throat (APT_GRID_CM),
                  SNOW pore network, accessible fraction and spanning share per particle;
  HyPoPy          local thickness and EDM on cuts at APT_CUT_Z_CM (horizontal = floor plan) and at the same x, y (vertical).
Mesh size (three readings, none is the fibril L_V^-1/2 of the hydrogel):
  chord           mean free chord 4 V_pore / S_wall (Cauchy; S from the voxel faces, exact for the axis-aligned walls);
  room spacing    sqrt(mean clear room area);
  Amsden xi       the user's _fit_xi (Amsden 2022 eq 3) of the long-time D/D0 of the mobile particles with r_f = half the
                  wall thickness (an analogue only: walls are plates, not fibres).
Diffusion: steric BD (diffusion.simulate, path check h / 2 against tunnelling through the 12 cm walls with 10 cm steps),
APT_BD_PARTICLES particles, APT_BD_STEPS steps at APT_STEP_CM; long-time D/D0 (d_eff_ratio) and D(t)/D0 = MSD / (6 D0 t),
t = steps * step^2 / (2 D0) with the free APT_D0_CM2_S. Step check: 1 and 80 cm again with APT_STEP_CHECK_CM (steps scaled
with (APT_STEP_CM / step)^2, same physical time). No hydrodynamics. Output OUTPUT_ROOT/apartment_dummy (cached per stage).
Figures: scripts/figures/figures_apartment_dummy.py.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [scripts/networks/apartment_dummy.py:49](../../scripts/networks/apartment_dummy.py#L49) — `def build():` (bis Zeile 62).
- [scripts/networks/apartment_dummy.py:63](../../scripts/networks/apartment_dummy.py#L63) — `def wall_area_cm2(pore):` (bis Zeile 67).
- [scripts/networks/apartment_dummy.py:68](../../scripts/networks/apartment_dummy.py#L68) — `def pores(plan, pore, F):` (bis Zeile 115).
- [scripts/networks/apartment_dummy.py:116](../../scripts/networks/apartment_dummy.py#L116) — `def run_bd(F, d, step, steps, seed):` (bis Zeile 137).
- [scripts/networks/apartment_dummy.py:138](../../scripts/networks/apartment_dummy.py#L138) — `def amsden_xi(rows, pore_out):` (bis Zeile 150).
- [scripts/networks/apartment_dummy.py:151](../../scripts/networks/apartment_dummy.py#L151) — `def main():` (bis Zeile 175).

Importe (deklarierte, Verwendung nicht garantiert):

- [scripts/networks/apartment_dummy.py:26](../../scripts/networks/apartment_dummy.py#L26) `from __future__ import annotations`
- [scripts/networks/apartment_dummy.py:28](../../scripts/networks/apartment_dummy.py#L28) `import json`
- [scripts/networks/apartment_dummy.py:29](../../scripts/networks/apartment_dummy.py#L29) `import pickle`
- [scripts/networks/apartment_dummy.py:30](../../scripts/networks/apartment_dummy.py#L30) `import sys`
- [scripts/networks/apartment_dummy.py:31](../../scripts/networks/apartment_dummy.py#L31) `import time`
- [scripts/networks/apartment_dummy.py:32](../../scripts/networks/apartment_dummy.py#L32) `import warnings`
- [scripts/networks/apartment_dummy.py:33](../../scripts/networks/apartment_dummy.py#L33) `from pathlib import Path`
- [scripts/networks/apartment_dummy.py:35](../../scripts/networks/apartment_dummy.py#L35) `import numpy as np`
- [scripts/networks/apartment_dummy.py:40](../../scripts/networks/apartment_dummy.py#L40) `from hydrosim import config as C  # noqa: E402`
- [scripts/networks/apartment_dummy.py:41](../../scripts/networks/apartment_dummy.py#L41) `from hydrosim.hypopy_bridge import cross_sections`
- [scripts/networks/apartment_dummy.py:50](../../scripts/networks/apartment_dummy.py#L50) `from hydrosim import apartment as ap`
- [scripts/networks/apartment_dummy.py:69](../../scripts/networks/apartment_dummy.py#L69) `from hydrosim import geometry`
- [scripts/networks/apartment_dummy.py:70](../../scripts/networks/apartment_dummy.py#L70) `from hydrosim.hypopy_bridge import cross_sections`
- [scripts/networks/apartment_dummy.py:117](../../scripts/networks/apartment_dummy.py#L117) `from hydrosim import diffusion`
- [scripts/networks/apartment_dummy.py:140](../../scripts/networks/apartment_dummy.py#L140) `from scripts.diffusion.diffusion_match_chapter import user_amsden`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`cube`, `rooms`, `apartment.py`, `Pores`, `plan`, `sphere`, `throat`, `APT_CUT_Z_CM`, `y`, `size`, `S_wall`, `sqrt`, `_fit_xi`, `thickness`, `BD`, `D0`, `D`, `APT_STEP_CHECK_CM`, `with`, `apartment_dummy`, `apartment_dummy.py`, `sys.path.insert`, `str`, `Path`, `resolve`, `sys.stdout.reconfigure`, `warnings.filterwarnings`, `build`, `path.exists`, `pickle.load`, `open`, `ap.make_plan`, `pickle.dump`, `ap.voxels`, `ap.distance_field`, `int`, `np.ceil`, `wall_area_cm2`, `faces`, `float`, `sum`, `np.count_nonzero`, `np.roll`, `range`, `pores`, `json.loads`, `path.read_text`, `time.time`, `plan.areas_m2`, `np.bincount`, `np.array`, `ravel`, `len`, `np.ascontiguousarray`, `geometry.local_thickness_3d`, `np.histogram`, `np.arange`, `v.max`, `geometry.throat_radius`, `floor`, `geometry.pore_network`, `deg.mean`, `deg.tolist`, `areas.tolist`, `areas.mean`, `np.median`, `pore.mean`, `v.mean`, `np.percentile`, `F.max`, `tolist`, `th.tolist`, `np.nanmean`, `mean`, `np.sqrt`, `np.mean`, `geometry.spanning_fraction`, `np.save`, `lt.astype`, `print`, `areas.min`, `areas.max`, `cm`, `cross_sections`, `np.savez_compressed`, `np.take`, `round`, `in`, `lt2.mean`, `lt2.std`, `edm.mean`, `edm.std`, `path.write_text`, `json.dumps`, `run_bd`, `tuple`, `diffusion.simulate`, `diffusion.d_eff_ratio`, `t.tolist`, `amsden_xi`, `fit`, `user_amsden`, `next`, `map`, `zip`, `A._fit_xi`, `d.tolist`, `main`, `OUT.mkdir`, `enumerate`, `p.items`, `getattr`, `dir`, `k.startswith`, `write_text`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [scripts/networks/apartment_dummy.py:37](../../scripts/networks/apartment_dummy.py#L37) `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- [scripts/networks/apartment_dummy.py:38](../../scripts/networks/apartment_dummy.py#L38) `sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "diffusion"))  # script dependency`
- [scripts/networks/apartment_dummy.py:39](../../scripts/networks/apartment_dummy.py#L39) `sys.path.insert(0, str(Path(__file__).resolve().parent))`
- [scripts/networks/apartment_dummy.py:53](../../scripts/networks/apartment_dummy.py#L53) `plan = pickle.load(open(path, "rb"))`
- [scripts/networks/apartment_dummy.py:57](../../scripts/networks/apartment_dummy.py#L57) `pickle.dump(plan, open(path, "wb"))`
- [scripts/networks/apartment_dummy.py:73](../../scripts/networks/apartment_dummy.py#L73) `return json.loads(path.read_text(encoding="utf-8"))`
- [scripts/networks/apartment_dummy.py:98](../../scripts/networks/apartment_dummy.py#L98) `np.save(OUT / "lt3d.npy", lt.astype(np.float16))`
- [scripts/networks/apartment_dummy.py:112](../../scripts/networks/apartment_dummy.py#L112) `path.write_text(json.dumps(out, indent=1, default=float), encoding="utf-8")`
- [scripts/networks/apartment_dummy.py:120](../../scripts/networks/apartment_dummy.py#L120) `return json.loads(path.read_text(encoding="utf-8"))`
- [scripts/networks/apartment_dummy.py:132](../../scripts/networks/apartment_dummy.py#L132) `path.write_text(json.dumps(out, indent=1, default=float), encoding="utf-8")`
- [scripts/networks/apartment_dummy.py:152](../../scripts/networks/apartment_dummy.py#L152) `OUT.mkdir(parents=True, exist_ok=True)`
- [scripts/networks/apartment_dummy.py:170](../../scripts/networks/apartment_dummy.py#L170) `(OUT / "summary.json").write_text(json.dumps(summary, indent=1, default=float), encoding="utf-8")`

## scripts/networks/cube_calibration.py

- Modul: `scripts.networks.cube_calibration`; 171 Textzeilen.
- Ziel: `scripts/network_expansion/generate.py`.
- Einstieg: `if __name__ == "__main__"` vorhanden.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel bis hoch; echte Ablaufsteuerung übernehmen, globale Zustände, Varianten, Cachepfade und Prozessisolation erhalten. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Calibration of the network generator against the measured 20 mg/mL images (user, 2026-10-12: volume fraction as
the dry measured sample, contact rules may change for more contacts and connected ends; visible depth 85 nm;
HyPoPy thresholds by the rule through pores / first fibril layer).

Every point of CUBE_CAL_POINTS (phi, adhesion gap, Lp, contour length[, seed]): periodic block CUBE_CAL_BOX_NM
(first round: cube CUBE_L_NM, results in CUBE_CAL_OUT, the block in CUBE_CAL_OUT/block) -> synthetic SEM
image with the renderer of image 013 -> the same reconstruction as the measured images -> network statistics
(report_batch.network_statistics), truth check, HyPoPy by the rule with the true axes and with the
reconstructed axes. The measured images get HyPoPy by the rule with their reconstructed axes, so that the
comparison uses the same rule and the same detection on both sides.

Score: sqrt(mean z^2) over CUBE_CAL_TARGETS, z = (sim - mean) / sd of the 7 BSE 20 mg images.
Runs from the file; caches and results in CUBE_CAL_OUT (never in the repository).
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [scripts/networks/cube_calibration.py:44](../../scripts/networks/cube_calibration.py#L44) — `def log(msg):` (bis Zeile 51).
- [scripts/networks/cube_calibration.py:52](../../scripts/networks/cube_calibration.py#L52) — `def measured_images():` (bis Zeile 56).
- [scripts/networks/cube_calibration.py:57](../../scripts/networks/cube_calibration.py#L57) — `def hypopy_keys(h, prefix):` (bis Zeile 63).
- [scripts/networks/cube_calibration.py:64](../../scripts/networks/cube_calibration.py#L64) — `def measured_rule():` (bis Zeile 84).
- [scripts/networks/cube_calibration.py:85](../../scripts/networks/cube_calibration.py#L85) — `def point_name(pt):` (bis Zeile 89).
- [scripts/networks/cube_calibration.py:90](../../scripts/networks/cube_calibration.py#L90) — `def run_point(pt):` (bis Zeile 136).
- [scripts/networks/cube_calibration.py:137](../../scripts/networks/cube_calibration.py#L137) — `def main():` (bis Zeile 168).

Importe (deklarierte, Verwendung nicht garantiert):

- [scripts/networks/cube_calibration.py:20](../../scripts/networks/cube_calibration.py#L20) `from __future__ import annotations`
- [scripts/networks/cube_calibration.py:22](../../scripts/networks/cube_calibration.py#L22) `import json`
- [scripts/networks/cube_calibration.py:23](../../scripts/networks/cube_calibration.py#L23) `import pickle`
- [scripts/networks/cube_calibration.py:24](../../scripts/networks/cube_calibration.py#L24) `import sys`
- [scripts/networks/cube_calibration.py:25](../../scripts/networks/cube_calibration.py#L25) `import time`
- [scripts/networks/cube_calibration.py:26](../../scripts/networks/cube_calibration.py#L26) `import warnings`
- [scripts/networks/cube_calibration.py:27](../../scripts/networks/cube_calibration.py#L27) `from pathlib import Path`
- [scripts/networks/cube_calibration.py:29](../../scripts/networks/cube_calibration.py#L29) `import numpy as np`
- [scripts/networks/cube_calibration.py:30](../../scripts/networks/cube_calibration.py#L30) `import pandas as pd`
- [scripts/networks/cube_calibration.py:34](../../scripts/networks/cube_calibration.py#L34) `from hydrosim import config as C  # noqa: E402`
- [scripts/networks/cube_calibration.py:69](../../scripts/networks/cube_calibration.py#L69) `from hydrosim.recon import pipeline`
- [scripts/networks/cube_calibration.py:70](../../scripts/networks/cube_calibration.py#L70) `from hydrosim.recon.report_batch import rod_depth_lines`
- [scripts/networks/cube_calibration.py:71](../../scripts/networks/cube_calibration.py#L71) `from hydrosim.segmentation import hypopy_by_rule, reconstructed_rule_depths`
- [scripts/networks/cube_calibration.py:91](../../scripts/networks/cube_calibration.py#L91) `from hydrosim.network import NetworkParams, build_network`
- [scripts/networks/cube_calibration.py:92](../../scripts/networks/cube_calibration.py#L92) `from hydrosim.recon import pipeline, synthetic as SY, truthcheck`
- [scripts/networks/cube_calibration.py:93](../../scripts/networks/cube_calibration.py#L93) `from hydrosim.recon.report_batch import network_statistics, rod_depth_lines`
- [scripts/networks/cube_calibration.py:94](../../scripts/networks/cube_calibration.py#L94) `from hydrosim.segmentation import hypopy_by_rule, reconstructed_rule_depths`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`images`, `CUBE_CAL_POINTS`, `CUBE_CAL_BOX_NM`, `statistics`, `sqrt`, `CUBE_CAL_OUT`, `cube_calibration.py`, `sys.path.insert`, `str`, `Path`, `resolve`, `sys.stdout.reconfigure`, `warnings.filterwarnings`, `log`, `time.strftime`, `print`, `LOG.append`, `OUT.mkdir`, `write_text`, `join`, `measured_images`, `json.loads`, `read_text`, `m.items`, `hypopy_keys`, `h.get`, `measured_rule`, `path.exists`, `path.read_text`, `pipeline.load_image`, `rod_depth_lines`, `reconstructed_rule_depths`, `hypopy_by_rule`, `path.write_text`, `json.dumps`, `point_name`, `len`, `run_point`, `res_path.exists`, `res_path.read_text`, `d.mkdir`, `time.time`, `net_path.exists`, `pickle.load`, `open`, `NetworkParams`, `build_network`, `pickle.dump`, `Kreuzungen`, `SY.scene`, `pipeline.set_pixel_size`, `rec.mkdir`, `np.save`, `astype`, `dict`, `pipeline.run_array`, `network_statistics`, `truthcheck.compare`, `res_path.write_text`, `main`, `float`, `np.mean`, `meas.values`, `np.std`, `mh.values`, `gemessen`, `items`, `np.sqrt`, `z.values`, `r.update`, `z.items`, `rows.append`, `HyPoPy`, `pd.DataFrame`, `sort_values`, `groupby`, `list`, `mean`, `grp.size`, `sum`, `mean.sort_values`, `mean.to_csv`, `mean.round`, `to_string`, `df.to_csv`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [scripts/networks/cube_calibration.py:32](../../scripts/networks/cube_calibration.py#L32) `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- [scripts/networks/cube_calibration.py:48](../../scripts/networks/cube_calibration.py#L48) `OUT.mkdir(parents=True, exist_ok=True)`
- [scripts/networks/cube_calibration.py:49](../../scripts/networks/cube_calibration.py#L49) `(OUT / "run_log.txt").write_text("\n".join(LOG) + "\n", encoding="utf-8")`
- [scripts/networks/cube_calibration.py:53](../../scripts/networks/cube_calibration.py#L53) `m = json.loads((C.RECON_BATCH_OUT / "network_statistics_20mg.json").read_text(encoding="utf-8"))`
- [scripts/networks/cube_calibration.py:68](../../scripts/networks/cube_calibration.py#L68) `return json.loads(path.read_text(encoding="utf-8"))`
- [scripts/networks/cube_calibration.py:81](../../scripts/networks/cube_calibration.py#L81) `path.write_text(json.dumps(res, indent=1, default=float), encoding="utf-8")`
- [scripts/networks/cube_calibration.py:99](../../scripts/networks/cube_calibration.py#L99) `return json.loads(res_path.read_text(encoding="utf-8"))`
- [scripts/networks/cube_calibration.py:100](../../scripts/networks/cube_calibration.py#L100) `d.mkdir(parents=True, exist_ok=True)`
- [scripts/networks/cube_calibration.py:106](../../scripts/networks/cube_calibration.py#L106) `net = pickle.load(open(net_path, "rb"))`
- [scripts/networks/cube_calibration.py:111](../../scripts/networks/cube_calibration.py#L111) `pickle.dump(net, open(net_path, "wb"))`
- [scripts/networks/cube_calibration.py:117](../../scripts/networks/cube_calibration.py#L117) `rec.mkdir(exist_ok=True)`
- [scripts/networks/cube_calibration.py:118](../../scripts/networks/cube_calibration.py#L118) `np.save(d / "synthetic_sem.npy", sc["image"].astype(np.float32))`
- [scripts/networks/cube_calibration.py:119](../../scripts/networks/cube_calibration.py#L119) `pickle.dump({"truth": sc["truth"], "c": sc["c"], "z_top": sc["z_top"], "D_vis": sc["D_vis"], "net": {"Lp_nm": lp}},`
- [scripts/networks/cube_calibration.py:120](../../scripts/networks/cube_calibration.py#L120) `open(rec / "truth.pkl", "wb"))`
- [scripts/networks/cube_calibration.py:133](../../scripts/networks/cube_calibration.py#L133) `res_path.write_text(json.dumps(out, indent=1, default=float), encoding="utf-8")`
- [scripts/networks/cube_calibration.py:162](../../scripts/networks/cube_calibration.py#L162) `mean.to_csv(OUT / "calibration_by_parameters.csv")`
- [scripts/networks/cube_calibration.py:164](../../scripts/networks/cube_calibration.py#L164) `df.to_csv(OUT / "calibration_points.csv", index=False)`
- [scripts/networks/cube_calibration.py:165](../../scripts/networks/cube_calibration.py#L165) `(OUT / "measured_reference.json").write_text(json.dumps({"targets": ref, "hypopy_rule": href}, indent=1), encoding="utf-8")`

## scripts/networks/cube_measured.py

- Modul: `scripts.networks.cube_measured`; 238 Textzeilen.
- Ziel: `scripts/network_expansion/generate.py`.
- Einstieg: `if __name__ == "__main__"` vorhanden.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel bis hoch; echte Ablaufsteuerung übernehmen, globale Zustände, Varianten, Cachepfade und Prozessisolation erhalten. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
3D cube of the measured 20 mg/mL network and the original program on it (docs/task_network_from_sem.md;
user, 2026-10-12: no swelling or shrinking, i.e. the SEM network is the gel network).

Runs from the file, no console arguments. Stages cached in CACHE_DIR/cube_<state>_*.pkl, output to
OUTPUT_ROOT/<CUBE_STATE> (never into the repository).

  1  network: periodic cube CUBE_L_NM, fibre volume fraction CUBE_PHI, thickness 9 nm, persistence length
  2  exact distance field (GPU), 3D geometry: cavity size (local thickness), throats, accessible and
     spanning volume per particle diameter (hydrosim/geometry.py, as network_states.run_cube)
  3  print check: solid connected components of the cube cut out of the periodic network (26-connected);
     STL of the whole cube and of its largest component only, printed at CUBE_PRINT_MM
  4  diffusion: Brownian dynamics per particle diameter (DLS sizes + fine list), steric x Brinkman
  5  SEM: synthetic image of the cube (tiled periodically over the field of view of image 013) with the
     renderer calibrated on 013 (recon/synthetic.scene, visible depth 85 nm); reconstruction with the same
     pipeline as the real images; HyPoPy with the user's threshold rule (segmentation.hypopy_by_rule) from the
     reconstructed axes (as for the measured images) and from the true axes
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [scripts/networks/cube_measured.py:48](../../scripts/networks/cube_measured.py#L48) — `def log(msg):` (bis Zeile 55).
- [scripts/networks/cube_measured.py:56](../../scripts/networks/cube_measured.py#L56) — `def done(msg):` (bis Zeile 59).
- [scripts/networks/cube_measured.py:60](../../scripts/networks/cube_measured.py#L60) — `def cached(name, fn):` (bis Zeile 73).
- [scripts/networks/cube_measured.py:74](../../scripts/networks/cube_measured.py#L74) — `def write_stl(path, G, h, scale_mm_per_nm, title):` (bis Zeile 92).
- [scripts/networks/cube_measured.py:93](../../scripts/networks/cube_measured.py#L93) — `def dls_diameters():` (bis Zeile 98).
- [scripts/networks/cube_measured.py:99](../../scripts/networks/cube_measured.py#L99) — `def main():` (bis Zeile 235).
- [scripts/networks/cube_measured.py:107](../../scripts/networks/cube_measured.py#L107) — `def net_stage():` (bis Zeile 111).
- [scripts/networks/cube_measured.py:121](../../scripts/networks/cube_measured.py#L121) — `def field_stage():` (bis Zeile 123).
- [scripts/networks/cube_measured.py:127](../../scripts/networks/cube_measured.py#L127) — `def geo_stage():` (bis Zeile 136).
- [scripts/networks/cube_measured.py:145](../../scripts/networks/cube_measured.py#L145) — `def print_stage():` (bis Zeile 166).
- [scripts/networks/cube_measured.py:173](../../scripts/networks/cube_measured.py#L173) — `def bd_stage():` (bis Zeile 194).
- [scripts/networks/cube_measured.py:199](../../scripts/networks/cube_measured.py#L199) — `def sem_stage():` (bis Zeile 217).

Importe (deklarierte, Verwendung nicht garantiert):

- [scripts/networks/cube_measured.py:23](../../scripts/networks/cube_measured.py#L23) `from __future__ import annotations`
- [scripts/networks/cube_measured.py:25](../../scripts/networks/cube_measured.py#L25) `import json`
- [scripts/networks/cube_measured.py:26](../../scripts/networks/cube_measured.py#L26) `import pickle`
- [scripts/networks/cube_measured.py:27](../../scripts/networks/cube_measured.py#L27) `import sys`
- [scripts/networks/cube_measured.py:28](../../scripts/networks/cube_measured.py#L28) `import time`
- [scripts/networks/cube_measured.py:29](../../scripts/networks/cube_measured.py#L29) `import warnings`
- [scripts/networks/cube_measured.py:30](../../scripts/networks/cube_measured.py#L30) `from pathlib import Path`
- [scripts/networks/cube_measured.py:32](../../scripts/networks/cube_measured.py#L32) `import numpy as np`
- [scripts/networks/cube_measured.py:33](../../scripts/networks/cube_measured.py#L33) `import pandas as pd`
- [scripts/networks/cube_measured.py:38](../../scripts/networks/cube_measured.py#L38) `from hydrosim import config as C  # noqa: E402`
- [scripts/networks/cube_measured.py:76](../../scripts/networks/cube_measured.py#L76) `from skimage.measure import marching_cubes`
- [scripts/networks/cube_measured.py:95](../../scripts/networks/cube_measured.py#L95) `from hydro_analysis.core.io import get_dls_labels`
- [scripts/networks/cube_measured.py:100](../../scripts/networks/cube_measured.py#L100) `from hydrosim import diffusion, field, geometry`
- [scripts/networks/cube_measured.py:101](../../scripts/networks/cube_measured.py#L101) `from hydrosim.network import NetworkParams, build_network`
- [scripts/networks/cube_measured.py:146](../../scripts/networks/cube_measured.py#L146) `import cc3d`
- [scripts/networks/cube_measured.py:200](../../scripts/networks/cube_measured.py#L200) `from hydrosim.recon import pipeline, synthetic as SY`
- [scripts/networks/cube_measured.py:201](../../scripts/networks/cube_measured.py#L201) `from hydrosim.recon.report_batch import rod_depth_lines`
- [scripts/networks/cube_measured.py:202](../../scripts/networks/cube_measured.py#L202) `from hydrosim.segmentation import hypopy_by_rule, reconstructed_rule_depths`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`it`, `field`, `size`, `diameter`, `network`, `cube`, `rule`, `axes`, `cube_measured.py`, `sys.path.insert`, `str`, `Path`, `resolve`, `sys.stdout.reconfigure`, `warnings.filterwarnings`, `log`, `time.strftime`, `print`, `LOG.append`, `OUT.mkdir`, `write_text`, `join`, `done`, `cached`, `path.exists`, `open`, `pickle.load`, `time.time`, `fn`, `path.parent.mkdir`, `pickle.dump`, `write_stl`, `closed`, `np.pad`, `float`, `marching_cubes`, `astype`, `np.cross`, `np.linalg.norm`, `np.zeros`, `int`, `keep.sum`, `fh.write`, `title.encode`, `ljust`, `np.uint32`, `len`, `tobytes`, `rec.tobytes`, `dls_diameters`, `sorted`, `get_dls_labels`, `values`, `main`, `net_stage`, `NetworkParams`, `build_network`, `bridges`, `sum`, `np.diff`, `zip`, `in`, `field_stage`, `field.full_field`, `F.astype`, `set`, `round`, `geo_stage`, `np.ascontiguousarray`, `geometry.summary`, `geometry.throat_radius`, `geo.update`, `np.nanmean`, `np.mean`, `geometry.spanning_fraction`, `np.histogram`, `np.arange`, `lt.max`, `copy`, `e`, `print_stage`, `cc3d.connected_components`, `np.bincount`, `lab.ravel`, `np.argmax`, `stl_dir.mkdir`, `F.copy`, `np.sort`, `vol.sum`, `loose.sum`, `tolist`, `Teile`, `bd_stage`, `next`, `diffusion.brinkman_factor`, `C.stokes_einstein_nm2_per_s`, `np.squeeze`, `F.max`, `row.update`, `diffusion.simulate`, `diffusion.d_eff_ratio`, `rows.append`, `sem_stage`, `SY.scene`, `pipeline.set_pixel_size`, `np.save`, `img.astype`, `rec_dir.mkdir`, `pipeline.run_array`, `dict`, `rod_depth_lines`, `reconstructed_rule_depths`, `hypopy_by_rule`, `nm`, `pd.DataFrame`, `to_csv`, `sem.items`, `json.dumps`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [scripts/networks/cube_measured.py:35](../../scripts/networks/cube_measured.py#L35) `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- [scripts/networks/cube_measured.py:36](../../scripts/networks/cube_measured.py#L36) `sys.path.insert(0, str(Path(__file__).resolve().parent))`
- [scripts/networks/cube_measured.py:52](../../scripts/networks/cube_measured.py#L52) `OUT.mkdir(parents=True, exist_ok=True)`
- [scripts/networks/cube_measured.py:53](../../scripts/networks/cube_measured.py#L53) `(OUT / "run_log.txt").write_text("\n".join(LOG) + "\n", encoding="utf-8")`
- [scripts/networks/cube_measured.py:63](../../scripts/networks/cube_measured.py#L63) `with open(path, "rb") as fh:`
- [scripts/networks/cube_measured.py:64](../../scripts/networks/cube_measured.py#L64) `return pickle.load(fh)`
- [scripts/networks/cube_measured.py:67](../../scripts/networks/cube_measured.py#L67) `path.parent.mkdir(parents=True, exist_ok=True)`
- [scripts/networks/cube_measured.py:68](../../scripts/networks/cube_measured.py#L68) `with open(path, "wb") as fh:`
- [scripts/networks/cube_measured.py:69](../../scripts/networks/cube_measured.py#L69) `pickle.dump(res, fh)`
- [scripts/networks/cube_measured.py:86](../../scripts/networks/cube_measured.py#L86) `with open(path, "wb") as fh:`
- [scripts/networks/cube_measured.py:94](../../scripts/networks/cube_measured.py#L94) `sys.path.insert(0, str(C.HYDRO_ANALYSIS_ROOT))`
- [scripts/networks/cube_measured.py:156](../../scripts/networks/cube_measured.py#L156) `stl_dir.mkdir(parents=True, exist_ok=True)`
- [scripts/networks/cube_measured.py:206](../../scripts/networks/cube_measured.py#L206) `np.save(OUT / f"synthetic_sem_D{C.SEM_VISIBLE_DEPTH_NM:g}.npy", img.astype(np.float32))`
- [scripts/networks/cube_measured.py:208](../../scripts/networks/cube_measured.py#L208) `rec_dir.mkdir(parents=True, exist_ok=True)`
- [scripts/networks/cube_measured.py:209](../../scripts/networks/cube_measured.py#L209) `pickle.dump({"truth": truth, "c": sc["c"], "z_top": sc["z_top"], "D_vis": sc["D_vis"],`
- [scripts/networks/cube_measured.py:210](../../scripts/networks/cube_measured.py#L210) `"net": {"Lp_nm": C.CUBE_PERSISTENCE_NM}}, open(rec_dir / "truth.pkl", "wb"))`
- [scripts/networks/cube_measured.py:225](../../scripts/networks/cube_measured.py#L225) `OUT.mkdir(parents=True, exist_ok=True)`
- [scripts/networks/cube_measured.py:226](../../scripts/networks/cube_measured.py#L226) `pd.DataFrame([g]).to_csv(OUT / f"{NAME}_geometry_3d.csv", index=False)`
- [scripts/networks/cube_measured.py:227](../../scripts/networks/cube_measured.py#L227) `pd.DataFrame(geo["access"]).to_csv(OUT / f"{NAME}_accessible_volume.csv", index=False)`
- [scripts/networks/cube_measured.py:228](../../scripts/networks/cube_measured.py#L228) `pd.DataFrame(bd).to_csv(OUT / f"{NAME}_diffusion.csv", index=False)`
- [scripts/networks/cube_measured.py:232](../../scripts/networks/cube_measured.py#L232) `(OUT / f"{NAME}_summary.json").write_text(json.dumps(summary, indent=1, default=float), encoding="utf-8")`

## scripts/networks/__init__.py

- Modul: `scripts.networks.__init__`; 2 Textzeilen.
- Ziel: `scripts/networks/__init__.py`.
- Einstieg: Kein __main__-Guard erkannt; Bibliothek/Test/Hilfsmodul.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel bis hoch; echte Ablaufsteuerung übernehmen, globale Zustände, Varianten, Cachepfade und Prozessisolation erhalten. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Network generation, calibration and multi-stage cube workflows. Entrypoints run from the file without arguments.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

Keine erkannt.

Importe (deklarierte, Verwendung nicht garantiert):

Keine erkannt.

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):



Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

Kein Ausdruck durch Suchmuster erkannt; kein Nachweis von Nebenwirkungsfreiheit.

## scripts/pores/sem_rod_pores3d.py

- Modul: `scripts.pores.sem_rod_pores3d`; 57 Textzeilen.
- Ziel: `scripts/reconstruction/run.py`.
- Einstieg: `if __name__ == "__main__"` vorhanden.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel bis hoch; echte Ablaufsteuerung übernehmen, globale Zustände, Varianten, Cachepfade und Prozessisolation erhalten. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
3D pore sizes (largest inscribed sphere / local thickness) of the reconstructed 20 mg/mL CPT images,
compared with HyPoPy's 2D local thickness of the same images (reference run). Runs from the file;
reads RECON_BATCH_OUT, writes RECON_BATCH_OUT/pores3d.json. Method: hydrosim/recon/pores3d.py.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [scripts/pores/sem_rod_pores3d.py:27](../../scripts/pores/sem_rod_pores3d.py#L27) — `def hypopy_values():` (bis Zeile 34).
- [scripts/pores/sem_rod_pores3d.py:35](../../scripts/pores/sem_rod_pores3d.py#L35) — `def main():` (bis Zeile 54).

Importe (deklarierte, Verwendung nicht garantiert):

- [scripts/pores/sem_rod_pores3d.py:10](../../scripts/pores/sem_rod_pores3d.py#L10) `from __future__ import annotations`
- [scripts/pores/sem_rod_pores3d.py:12](../../scripts/pores/sem_rod_pores3d.py#L12) `import json`
- [scripts/pores/sem_rod_pores3d.py:13](../../scripts/pores/sem_rod_pores3d.py#L13) `import sys`
- [scripts/pores/sem_rod_pores3d.py:14](../../scripts/pores/sem_rod_pores3d.py#L14) `import time`
- [scripts/pores/sem_rod_pores3d.py:15](../../scripts/pores/sem_rod_pores3d.py#L15) `from pathlib import Path`
- [scripts/pores/sem_rod_pores3d.py:17](../../scripts/pores/sem_rod_pores3d.py#L17) `import pandas as pd`
- [scripts/pores/sem_rod_pores3d.py:21](../../scripts/pores/sem_rod_pores3d.py#L21) `from hydrosim import config as C  # noqa: E402`
- [scripts/pores/sem_rod_pores3d.py:22](../../scripts/pores/sem_rod_pores3d.py#L22) `from hydrosim.recon import pores3d as P3  # noqa: E402`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`sizes`, `images`, `sem_rod_pores3d.py`, `sys.path.insert`, `str`, `Path`, `resolve`, `sys.stdout.reconfigure`, `hypopy_values`, `pd.read_csv`, `astype`, `str.replace`, `str.split`, `t.iterrows`, `main`, `json.loads`, `out_path.read_text`, `out_path.exists`, `sorted`, `C.RECON_BATCH_OUT.iterdir`, `p.name.startswith`, `and`, `exists`, `time.time`, `P3.rods_3d`, `P3.analyse`, `r.update`, `hp.get`, `out_path.write_text`, `json.dumps`, `print`, `get`, `float`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [scripts/pores/sem_rod_pores3d.py:19](../../scripts/pores/sem_rod_pores3d.py#L19) `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- [scripts/pores/sem_rod_pores3d.py:38](../../scripts/pores/sem_rod_pores3d.py#L38) `res = json.loads(out_path.read_text(encoding="utf-8")) if out_path.exists() else {}`
- [scripts/pores/sem_rod_pores3d.py:49](../../scripts/pores/sem_rod_pores3d.py#L49) `out_path.write_text(json.dumps(res, indent=1, default=float), encoding="utf-8")`

## scripts/pores/threshold_rule_sensitivity.py

- Modul: `scripts.pores.threshold_rule_sensitivity`; 59 Textzeilen.
- Ziel: `scripts/reconstruction/validate.py`.
- Einstieg: `if __name__ == "__main__"` vorhanden.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel bis hoch; echte Ablaufsteuerung übernehmen, globale Zustände, Varianten, Cachepfade und Prozessisolation erhalten. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Sensitivity of the loose HyPoPy threshold to the depth of the 'first fibril layer' (user rule 2026-10-12, read as
axis depth <= THRESH_FIRST_LAYER_DEPTH_NM): loose threshold and HyPoPy measures for every depth in
THRESH_FIRST_LAYER_SENSITIVITY_NM on the measured 20 mg BSE images (reconstructed axes). The restrictive
threshold does not depend on it. Runs from the file; output CUBE_CAL_OUT/threshold_first_layer_sensitivity.csv.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [scripts/pores/threshold_rule_sensitivity.py:28](../../scripts/pores/threshold_rule_sensitivity.py#L28) — `def main():` (bis Zeile 56).

Importe (deklarierte, Verwendung nicht garantiert):

- [scripts/pores/threshold_rule_sensitivity.py:11](../../scripts/pores/threshold_rule_sensitivity.py#L11) `from __future__ import annotations`
- [scripts/pores/threshold_rule_sensitivity.py:13](../../scripts/pores/threshold_rule_sensitivity.py#L13) `import json`
- [scripts/pores/threshold_rule_sensitivity.py:14](../../scripts/pores/threshold_rule_sensitivity.py#L14) `import sys`
- [scripts/pores/threshold_rule_sensitivity.py:15](../../scripts/pores/threshold_rule_sensitivity.py#L15) `import warnings`
- [scripts/pores/threshold_rule_sensitivity.py:16](../../scripts/pores/threshold_rule_sensitivity.py#L16) `from pathlib import Path`
- [scripts/pores/threshold_rule_sensitivity.py:18](../../scripts/pores/threshold_rule_sensitivity.py#L18) `import pandas as pd`
- [scripts/pores/threshold_rule_sensitivity.py:22](../../scripts/pores/threshold_rule_sensitivity.py#L22) `from hydrosim import config as C  # noqa: E402`
- [scripts/pores/threshold_rule_sensitivity.py:29](../../scripts/pores/threshold_rule_sensitivity.py#L29) `from hydrosim import hypopy_bridge as hb`
- [scripts/pores/threshold_rule_sensitivity.py:30](../../scripts/pores/threshold_rule_sensitivity.py#L30) `from hydrosim.recon import pipeline`
- [scripts/pores/threshold_rule_sensitivity.py:31](../../scripts/pores/threshold_rule_sensitivity.py#L31) `from hydrosim.recon.report_batch import rod_depth_lines`
- [scripts/pores/threshold_rule_sensitivity.py:32](../../scripts/pores/threshold_rule_sensitivity.py#L32) `from hydrosim.segmentation import calibrate_threshold, rule_mask`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`images`, `threshold_rule_sensitivity.py`, `sys.path.insert`, `str`, `Path`, `resolve`, `sys.stdout.reconfigure`, `warnings.filterwarnings`, `main`, `json.loads`, `read_text`, `m.items`, `pipeline.load_image`, `rod_depth_lines`, `rule_mask`, `calibrate_threshold`, `hb.cleaned_mask`, `LT.summary`, `LT.local_thickness`, `float`, `mask.mean`, `clean.mean`, `rows.append`, `print`, `pd.DataFrame`, `C.CUBE_CAL_OUT.mkdir`, `df.to_csv`, `df.groupby`, `agg`, `round`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [scripts/pores/threshold_rule_sensitivity.py:20](../../scripts/pores/threshold_rule_sensitivity.py#L20) `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- [scripts/pores/threshold_rule_sensitivity.py:33](../../scripts/pores/threshold_rule_sensitivity.py#L33) `m = json.loads((C.RECON_BATCH_OUT / "network_statistics_20mg.json").read_text(encoding="utf-8"))`
- [scripts/pores/threshold_rule_sensitivity.py:52](../../scripts/pores/threshold_rule_sensitivity.py#L52) `C.CUBE_CAL_OUT.mkdir(parents=True, exist_ok=True)`
- [scripts/pores/threshold_rule_sensitivity.py:53](../../scripts/pores/threshold_rule_sensitivity.py#L53) `df.to_csv(C.CUBE_CAL_OUT / "threshold_first_layer_sensitivity.csv", index=False)`

## scripts/pores/threshold_user_rule.py

- Modul: `scripts.pores.threshold_user_rule`; 83 Textzeilen.
- Ziel: `scripts/reconstruction/validate.py`.
- Einstieg: `if __name__ == "__main__"` vorhanden.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel bis hoch; echte Ablaufsteuerung übernehmen, globale Zustände, Varianten, Cachepfade und Prozessisolation erhalten. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
HyPoPy with the threshold rule derived from the user's own thresholds (2026-10-13, config THRESH_USER_THRESHOLDS,
THRESH_STRICT_RADIUS_NM, THRESH_LOOSE_*): the 7 measured 20 mg/mL BSE images and the synthetic image of the calibrated
network (block, reconstructed and true axes), plus HyPoPy at the user's thresholds themselves for comparison.
Runs from the file; output CUBE_CAL_OUT/block_D<D>/hypopy_user_rule.json.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [scripts/pores/threshold_user_rule.py:30](../../scripts/pores/threshold_user_rule.py#L30) — `def d_vis(s):` (bis Zeile 33).
- [scripts/pores/threshold_user_rule.py:34](../../scripts/pores/threshold_user_rule.py#L34) — `def main():` (bis Zeile 80).

Importe (deklarierte, Verwendung nicht garantiert):

- [scripts/pores/threshold_user_rule.py:11](../../scripts/pores/threshold_user_rule.py#L11) `from __future__ import annotations`
- [scripts/pores/threshold_user_rule.py:13](../../scripts/pores/threshold_user_rule.py#L13) `import json`
- [scripts/pores/threshold_user_rule.py:14](../../scripts/pores/threshold_user_rule.py#L14) `import pickle`
- [scripts/pores/threshold_user_rule.py:15](../../scripts/pores/threshold_user_rule.py#L15) `import sys`
- [scripts/pores/threshold_user_rule.py:16](../../scripts/pores/threshold_user_rule.py#L16) `import warnings`
- [scripts/pores/threshold_user_rule.py:17](../../scripts/pores/threshold_user_rule.py#L17) `from pathlib import Path`
- [scripts/pores/threshold_user_rule.py:19](../../scripts/pores/threshold_user_rule.py#L19) `import numpy as np`
- [scripts/pores/threshold_user_rule.py:22](../../scripts/pores/threshold_user_rule.py#L22) `from hydrosim import config as C  # noqa: E402`
- [scripts/pores/threshold_user_rule.py:35](../../scripts/pores/threshold_user_rule.py#L35) `from hydrosim import hypopy_bridge as hb`
- [scripts/pores/threshold_user_rule.py:36](../../scripts/pores/threshold_user_rule.py#L36) `from hydrosim.recon import pipeline`
- [scripts/pores/threshold_user_rule.py:37](../../scripts/pores/threshold_user_rule.py#L37) `from hydrosim.recon.report_batch import rod_depth_lines`
- [scripts/pores/threshold_user_rule.py:38](../../scripts/pores/threshold_user_rule.py#L38) `from hydrosim.segmentation import hypopy_by_user_rule`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`thresholds`, `network`, `threshold_user_rule.py`, `sys.path.insert`, `str`, `Path`, `resolve`, `sys.stdout.reconfigure`, `warnings.filterwarnings`, `d_vis`, `s.get`, `main`, `next`, `blk.glob`, `abs`, `json.loads`, `f.read_text`, `read_text`, `m.items`, `np.load`, `rod_depth_lines`, `pickle.load`, `open`, `pipeline.load_image`, `images.append`, `hypopy_by_user_rule`, `row.update`, `name.replace`, `hb.hypopy_metrics`, `in`, `print`, `float`, `np.mean`, `np.std`, `measured`, `round`, `summ.items`, `write_text`, `json.dumps`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [scripts/pores/threshold_user_rule.py:21](../../scripts/pores/threshold_user_rule.py#L21) `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- [scripts/pores/threshold_user_rule.py:42](../../scripts/pores/threshold_user_rule.py#L42) `if abs(json.loads(f.read_text(encoding="utf-8"))["phi_target"] - C.CUBE_PHI) < 1e-9)`
- [scripts/pores/threshold_user_rule.py:43](../../scripts/pores/threshold_user_rule.py#L43) `m = json.loads((C.RECON_BATCH_OUT / "network_statistics_20mg.json").read_text(encoding="utf-8"))`
- [scripts/pores/threshold_user_rule.py:46](../../scripts/pores/threshold_user_rule.py#L46) `syn = np.load(point / "synthetic_sem.npy")`
- [scripts/pores/threshold_user_rule.py:48](../../scripts/pores/threshold_user_rule.py#L48) `truth = pickle.load(open(point / "reconstruction" / "truth.pkl", "rb"))["truth"]`
- [scripts/pores/threshold_user_rule.py:77](../../scripts/pores/threshold_user_rule.py#L77) `(blk / "hypopy_user_rule.json").write_text(json.dumps(out, indent=1, default=float), encoding="utf-8")`

## scripts/pores/__init__.py

- Modul: `scripts.pores.__init__`; 2 Textzeilen.
- Ziel: `scripts/pores/__init__.py`.
- Einstieg: Kein __main__-Guard erkannt; Bibliothek/Test/Hilfsmodul.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel bis hoch; echte Ablaufsteuerung übernehmen, globale Zustände, Varianten, Cachepfade und Prozessisolation erhalten. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
3D pore geometry and HyPoPy threshold analysis. Entrypoints run from the file without arguments.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

Keine erkannt.

Importe (deklarierte, Verwendung nicht garantiert):

Keine erkannt.

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):



Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

Kein Ausdruck durch Suchmuster erkannt; kein Nachweis von Nebenwirkungsfreiheit.

## scripts/printing/cube_print.py

- Modul: `scripts.printing.cube_print`; 91 Textzeilen.
- Ziel: `scripts/additional/print_models.py`.
- Einstieg: `if __name__ == "__main__"` vorhanden.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel bis hoch; echte Ablaufsteuerung übernehmen, globale Zustände, Varianten, Cachepfade und Prozessisolation erhalten. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Printable cube of the calibrated 20 mg/mL network (user, 2026-10-13: rod diameter 4 mm, cube 20 x 20 x 20 cm,
scaled / cut out, saved as STL).

Scale: PRINT_ROD_DIAMETER_MM per CUBE_D_MEAN_NM (4 mm per 9 nm = 0.444 mm/nm); edge of network cut out:
PRINT_EDGE_MM / scale = 450 nm. The network is generated periodic with that edge (same parameters as the
analysed cube, seed PRINT_SEED) and cut at the periodic faces, so the cube faces cut through fibrils as a
block cut out of a larger gel would. Surface: exact distance field (grid FIELD_H_NM), marching cubes, faces
closed. Two STL files: the whole cube and its largest connected part only (loose pieces dropped).

Runs from the file; output OUTPUT_ROOT/print_<edge>mm (never into the repository).
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [scripts/printing/cube_print.py:41](../../scripts/printing/cube_print.py#L41) — `def main():` (bis Zeile 88).

Importe (deklarierte, Verwendung nicht garantiert):

- [scripts/printing/cube_print.py:17](../../scripts/printing/cube_print.py#L17) `from __future__ import annotations`
- [scripts/printing/cube_print.py:19](../../scripts/printing/cube_print.py#L19) `import json`
- [scripts/printing/cube_print.py:20](../../scripts/printing/cube_print.py#L20) `import pickle`
- [scripts/printing/cube_print.py:21](../../scripts/printing/cube_print.py#L21) `import sys`
- [scripts/printing/cube_print.py:22](../../scripts/printing/cube_print.py#L22) `import time`
- [scripts/printing/cube_print.py:23](../../scripts/printing/cube_print.py#L23) `from pathlib import Path`
- [scripts/printing/cube_print.py:25](../../scripts/printing/cube_print.py#L25) `import numpy as np`
- [scripts/printing/cube_print.py:31](../../scripts/printing/cube_print.py#L31) `from hydrosim import config as C  # noqa: E402`
- [scripts/printing/cube_print.py:32](../../scripts/printing/cube_print.py#L32) `from scripts.networks.cube_measured import write_stl  # noqa: E402`
- [scripts/printing/cube_print.py:42](../../scripts/printing/cube_print.py#L42) `import cc3d`
- [scripts/printing/cube_print.py:43](../../scripts/printing/cube_print.py#L43) `from hydrosim import field`
- [scripts/printing/cube_print.py:44](../../scripts/printing/cube_print.py#L44) `from hydrosim.network import NetworkParams, build_network`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`network`, `CUBE_D_MEAN_NM`, `edge`, `field`, `only`, `mm`, `cube_print.py`, `sys.path.insert`, `str`, `Path`, `resolve`, `sys.stdout.reconfigure`, `main`, `OUT.mkdir`, `time.time`, `print`, `net_path.exists`, `pickle.load`, `open`, `NetworkParams`, `build_network`, `pickle.dump`, `field.full_field`, `astype`, `cc3d.connected_components`, `np.bincount`, `lab.ravel`, `int`, `np.argmax`, `np.sort`, `np.arange`, `len`, `write_stl`, `triangles`, `F.copy`, `float`, `vol.sum`, `loose.sum`, `tolist`, `write_text`, `json.dumps`, `fertig`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [scripts/printing/cube_print.py:27](../../scripts/printing/cube_print.py#L27) `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- [scripts/printing/cube_print.py:28](../../scripts/printing/cube_print.py#L28) `sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "networks"))  # script dependency`
- [scripts/printing/cube_print.py:29](../../scripts/printing/cube_print.py#L29) `sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "networks"))   # cube_measured.write_stl`
- [scripts/printing/cube_print.py:45](../../scripts/printing/cube_print.py#L45) `OUT.mkdir(parents=True, exist_ok=True)`
- [scripts/printing/cube_print.py:51](../../scripts/printing/cube_print.py#L51) `net = pickle.load(open(net_path, "rb"))`
- [scripts/printing/cube_print.py:57](../../scripts/printing/cube_print.py#L57) `pickle.dump(net, open(net_path, "wb"))`
- [scripts/printing/cube_print.py:84](../../scripts/printing/cube_print.py#L84) `(OUT / f"{tag}_summary.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")`

## scripts/printing/cube_print_pores.py

- Modul: `scripts.printing.cube_print_pores`; 154 Textzeilen.
- Ziel: `scripts/additional/print_models.py`.
- Einstieg: `if __name__ == "__main__"` vorhanden.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel bis hoch; echte Ablaufsteuerung übernehmen, globale Zustände, Varianten, Cachepfade und Prozessisolation erhalten. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Printed cubes of the SEM-calibrated network PRINT_CUBE_STATE (user, 2026-10-16): edge PRINT_CUBE_EDGE_MM, scaled
(PRINT_CUBE_VARIANTS) so that the mean rod diameter is 5 mm, and so that the mean 3D pore (cavity local thickness of the
analysed cube) is 20 mm. The cube is cut out of the periodic network at PRINT_CUBE_ORIGIN_NM; every fibre, end piece
and contact bridge is a rod of its own diameter (scaled). Parts that the cut separates from the network are dropped
(no floating part), enclosed air pockets filled; surface by marching cubes (hydrosim/printmodel.py), watertight STL.

Pore network of the printed piece (hydrosim/geometry.pore_network on the exact distance field of the network, 1 nm grid,
pores cut by the cube faces left out): pore diameters, throats between neighbouring pores (smallest, quantiles),
coordination, scaled to mm.

Runs from the file; output OUTPUT_ROOT/print_cube_<state>.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [scripts/printing/cube_print_pores.py:37](../../scripts/printing/cube_print_pores.py#L37) — `def log(msg):` (bis Zeile 40).
- [scripts/printing/cube_print_pores.py:41](../../scripts/printing/cube_print_pores.py#L41) — `def pieces_in_window(net, lo, hi, margin):` (bis Zeile 61).
- [scripts/printing/cube_print_pores.py:62](../../scripts/printing/cube_print_pores.py#L62) — `def build(net, tag, s, edge_nm, origin, F_nm, t0):` (bis Zeile 128).
- [scripts/printing/cube_print_pores.py:129](../../scripts/printing/cube_print_pores.py#L129) — `def main():` (bis Zeile 151).

Importe (deklarierte, Verwendung nicht garantiert):

- [scripts/printing/cube_print_pores.py:18](../../scripts/printing/cube_print_pores.py#L18) `from __future__ import annotations`
- [scripts/printing/cube_print_pores.py:20](../../scripts/printing/cube_print_pores.py#L20) `import json`
- [scripts/printing/cube_print_pores.py:21](../../scripts/printing/cube_print_pores.py#L21) `import pickle`
- [scripts/printing/cube_print_pores.py:22](../../scripts/printing/cube_print_pores.py#L22) `import sys`
- [scripts/printing/cube_print_pores.py:23](../../scripts/printing/cube_print_pores.py#L23) `import time`
- [scripts/printing/cube_print_pores.py:24](../../scripts/printing/cube_print_pores.py#L24) `import warnings`
- [scripts/printing/cube_print_pores.py:25](../../scripts/printing/cube_print_pores.py#L25) `from pathlib import Path`
- [scripts/printing/cube_print_pores.py:27](../../scripts/printing/cube_print_pores.py#L27) `import numpy as np`
- [scripts/printing/cube_print_pores.py:30](../../scripts/printing/cube_print_pores.py#L30) `from hydrosim import config as C  # noqa: E402`
- [scripts/printing/cube_print_pores.py:44](../../scripts/printing/cube_print_pores.py#L44) `from hydrosim.network import resample`
- [scripts/printing/cube_print_pores.py:63](../../scripts/printing/cube_print_pores.py#L63) `import cc3d`
- [scripts/printing/cube_print_pores.py:64](../../scripts/printing/cube_print_pores.py#L64) `import pyvista as pv`
- [scripts/printing/cube_print_pores.py:65](../../scripts/printing/cube_print_pores.py#L65) `from hydrosim import geometry as G, printmodel as PM`
- [scripts/printing/cube_print_pores.py:130](../../scripts/printing/cube_print_pores.py#L130) `from hydrosim import field`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`PRINT_CUBE_STATE`, `scaled`, `pore`, `diameter`, `dropped`, `cubes`, `piece`, `pores`, `cube_print_pores.py`, `sys.path.insert`, `str`, `Path`, `resolve`, `sys.stdout.reconfigure`, `warnings.filterwarnings`, `log`, `print`, `time.strftime`, `pieces_in_window`, `np.asarray`, `zip`, `np.mod`, `resample`, `len`, `np.nonzero`, `np.abs`, `np.diff`, `max`, `L.min`, `np.split`, `in`, `if`, `q.max`, `all`, `and`, `q.min`, `out.append`, `float`, `build`, `PM.Grid`, `g.full`, `np.array`, `np.round`, `radius`, `np.unique`, `for`, `PM.tubes_sdf`, `np.maximum`, `PM.box_sdf`, `rods`, `time.time`, `cc3d.connected_components`, `np.bincount`, `lab.ravel`, `int`, `np.argmax`, `np.sort`, `np.arange`, `PM.fill_cavities`, `PM.weld`, `PM.surface`, `pv.PolyData`, `np.column_stack`, `np.full`, `ravel`, `mesh.connectivity`, `PM.write_stl`, `loose.sum`, `cnt.sum`, `astype`, `round`, `np.roll`, `np.tile`, `G.pore_network`, `np.percentile`, `np.mean`, `radii.min`, `radii.max`, `pd.mean`, `q`, `td.min`, `td.mean`, `tolist`, `pv.Plotter`, `p.add_mesh`, `mesh.decimate`, `p.enable_eye_dome_lighting`, `p.screenshot`, `render`, `main`, `OUT.mkdir`, `pickle.load`, `open`, `json.loads`, `read_text`, `field.full_field`, `results.append`, `write_text`, `json.dumps`, `done`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [scripts/printing/cube_print_pores.py:29](../../scripts/printing/cube_print_pores.py#L29) `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- [scripts/printing/cube_print_pores.py:96](../../scripts/printing/cube_print_pores.py#L96) `f"{n} triangles, open edges {mesh.n_open_edges}, shells {shells} -> {stl.name} ({time.time() - t0:.0f} s)")`
- [scripts/printing/cube_print_pores.py:131](../../scripts/printing/cube_print_pores.py#L131) `OUT.mkdir(parents=True, exist_ok=True)`
- [scripts/printing/cube_print_pores.py:133](../../scripts/printing/cube_print_pores.py#L133) `net = pickle.load(open(C.CACHE_DIR / f"cube_{C.PRINT_CUBE_STATE}_network.pkl", "rb"))`
- [scripts/printing/cube_print_pores.py:134](../../scripts/printing/cube_print_pores.py#L134) `s_ = json.loads((C.OUTPUT_ROOT / C.PRINT_CUBE_STATE / f"{C.PRINT_CUBE_STATE}_summary.json").read_text(encoding="utf-8"))`
- [scripts/printing/cube_print_pores.py:146](../../scripts/printing/cube_print_pores.py#L146) `(OUT / "summary.json").write_text(json.dumps({"state": C.PRINT_CUBE_STATE, "edge_mm": C.PRINT_CUBE_EDGE_MM,`

## scripts/printing/sem_print_model.py

- Modul: `scripts.printing.sem_print_model`; 206 Textzeilen.
- Ziel: `scripts/additional/print_models.py`.
- Einstieg: `if __name__ == "__main__"` vorhanden.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel bis hoch; echte Ablaufsteuerung übernehmen, globale Zustände, Varianten, Cachepfade und Prozessisolation erhalten. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Printable STL of the reconstructed SEM image (user, 2026-10-16): base plate with the binary SEM image engraved
(PRINT_SEM_ENGRAVE_MM, the user's loose threshold of the image), a margin below it with the raised label PRINT_SEM_LABEL
and a scale bar, and above the plate the reconstructed fibres (iterative fibres PRINT_SEM_SOURCE incl. the invisible
prolongations) as rods of PRINT_SEM_ROD_DIAMETER_MM (scale = rod / fibril thickness; the field is a crop of the image with
longest side PRINT_SEM_LONG_SIDE_MM), depth at PRINT_SEM_Z_FACTOR of the xy scale. The top fibre layer is on top; the
network is sunk into the plate until PRINT_SEM_GROUND_GROUPS groups reach it, and cut flat at the plate underside.
Every connected group of fibres without contact to the plate gets a vertical pillar from its lowest point into the plate
(hydrosim/printmodel.py), so nothing floats.

Output OUTPUT_ROOT/print_sem_<image>: STL, preview figure, summary JSON. Runs from the file; the measured image is only
read.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [scripts/printing/sem_print_model.py:37](../../scripts/printing/sem_print_model.py#L37) — `def log(msg):` (bis Zeile 40).
- [scripts/printing/sem_print_model.py:41](../../scripts/printing/sem_print_model.py#L41) — `def label_mask(width_mm, height_mm, pix, lines, bar_mm, bar_text):` (bis Zeile 60).
- [scripts/printing/sem_print_model.py:61](../../scripts/printing/sem_print_model.py#L61) — `def main():` (bis Zeile 179).
- [scripts/printing/sem_print_model.py:180](../../scripts/printing/sem_print_model.py#L180) — `def preview(out, lines, r, pillars, mask, lm, W, H, B, M, pix, lp, name):` (bis Zeile 203).

Importe (deklarierte, Verwendung nicht garantiert):

- [scripts/printing/sem_print_model.py:18](../../scripts/printing/sem_print_model.py#L18) `from __future__ import annotations`
- [scripts/printing/sem_print_model.py:20](../../scripts/printing/sem_print_model.py#L20) `import json`
- [scripts/printing/sem_print_model.py:21](../../scripts/printing/sem_print_model.py#L21) `import pickle`
- [scripts/printing/sem_print_model.py:22](../../scripts/printing/sem_print_model.py#L22) `import sys`
- [scripts/printing/sem_print_model.py:23](../../scripts/printing/sem_print_model.py#L23) `import time`
- [scripts/printing/sem_print_model.py:24](../../scripts/printing/sem_print_model.py#L24) `import warnings`
- [scripts/printing/sem_print_model.py:25](../../scripts/printing/sem_print_model.py#L25) `from pathlib import Path`
- [scripts/printing/sem_print_model.py:27](../../scripts/printing/sem_print_model.py#L27) `import numpy as np`
- [scripts/printing/sem_print_model.py:30](../../scripts/printing/sem_print_model.py#L30) `from hydrosim import config as C  # noqa: E402`
- [scripts/printing/sem_print_model.py:43](../../scripts/printing/sem_print_model.py#L43) `from PIL import Image, ImageDraw, ImageFont`
- [scripts/printing/sem_print_model.py:62](../../scripts/printing/sem_print_model.py#L62) `import cc3d`
- [scripts/printing/sem_print_model.py:63](../../scripts/printing/sem_print_model.py#L63) `from skimage.morphology import remove_small_objects`
- [scripts/printing/sem_print_model.py:64](../../scripts/printing/sem_print_model.py#L64) `from hydrosim import printmodel as PM`
- [scripts/printing/sem_print_model.py:65](../../scripts/printing/sem_print_model.py#L65) `from hydrosim.recon import joint as JT, pipeline`
- [scripts/printing/sem_print_model.py:151](../../scripts/printing/sem_print_model.py#L151) `import pyvista as pv`
- [scripts/printing/sem_print_model.py:182](../../scripts/printing/sem_print_model.py#L182) `import matplotlib.pyplot as plt`
- [scripts/printing/sem_print_model.py:183](../../scripts/printing/sem_print_model.py#L183) `from hydrosim import plotting as P`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`image`, `engraved`, `fibres`, `PRINT_SEM_ROD_DIAMETER_MM`, `plate`, `sem_print_model.py`, `sys.path.insert`, `str`, `Path`, `resolve`, `sys.stdout.reconfigure`, `warnings.filterwarnings`, `log`, `print`, `time.strftime`, `label_mask`, `Raster`, `int`, `round`, `Image.new`, `ImageDraw.Draw`, `ImageFont.truetype`, `dr.text`, `dr.rectangle`, `dr.textlength`, `np.asarray`, `main`, `time.time`, `out.mkdir`, `json.loads`, `read_text`, `pickle.load`, `open`, `pipeline.load_image`, `nm`, `min`, `np.clip`, `len`, `xys.append`, `deps.append`, `np.interp`, `np.linspace`, `JT.clip_lines`, `max`, `d.max`, `up`, `scale`, `np.column_stack`, `crop`, `d.min`, `groove`, `PM.fibre_groups`, `PM.sink_for_groups`, `range`, `np.round`, `sorted`, `tolist`, `grounded.sum`, `remove_small_objects`, `mask.mean`, `PM.Grid`, `np.prod`, `PM.box_sdf`, `PM.mask_sdf_2d`, `np.maximum`, `PM.extrude`, `np.minimum`, `label`, `PM.stamp_cylinder`, `PM.tubes_sdf`, `astype`, `PM.fill_cavities`, `solid`, `cc3d.connected_components`, `PM.surface`, `cubes`, `PM.weld`, `pv.PolyData`, `np.full`, `ravel`, `mesh.connectivity`, `mesh.decimate`, `mesh.extract_feature_edges`, `mesh.faces.reshape`, `PM.write_stl`, `reshape`, `float`, `write_text`, `json.dumps`, `preview`, `done`, `model`, `P.style`, `plt.subplots`, `imshow`, `plt.get_cmap`, `mean`, `plot`, `cm`, `set_xlim`, `set_ylim`, `set_aspect`, `set_xlabel`, `x`, `set_ylabel`, `y`, `axhspan`, `z`, `P.save`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [scripts/printing/sem_print_model.py:29](../../scripts/printing/sem_print_model.py#L29) `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- [scripts/printing/sem_print_model.py:70](../../scripts/printing/sem_print_model.py#L70) `out.mkdir(parents=True, exist_ok=True)`
- [scripts/printing/sem_print_model.py:72](../../scripts/printing/sem_print_model.py#L72) `meta = json.loads((src / "iterations.json").read_text(encoding="utf-8"))`
- [scripts/printing/sem_print_model.py:73](../../scripts/printing/sem_print_model.py#L73) `fib = pickle.load(open(src / "fibres.pkl", "rb"))[it]`
- [scripts/printing/sem_print_model.py:156](../../scripts/printing/sem_print_model.py#L156) `log(f"welded: {n_full} triangles, open edges {open_full}, shells {shells} ({time.time() - t0:.0f} s)")`
- [scripts/printing/sem_print_model.py:165](../../scripts/printing/sem_print_model.py#L165) `log(f"written {n} triangles, open edges {mesh.n_open_edges}, non-manifold edges {nonman}: {stl}")`
- [scripts/printing/sem_print_model.py:175](../../scripts/printing/sem_print_model.py#L175) `(out / "summary.json").write_text(json.dumps(summary, indent=1, default=float), encoding="utf-8")`
- [scripts/printing/sem_print_model.py:201](../../scripts/printing/sem_print_model.py#L201) `P.save(fig, out / f"{name}_print_preview.png")`

## scripts/printing/__init__.py

- Modul: `scripts.printing.__init__`; 2 Textzeilen.
- Ziel: `scripts/printing/__init__.py`.
- Einstieg: Kein __main__-Guard erkannt; Bibliothek/Test/Hilfsmodul.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel bis hoch; echte Ablaufsteuerung übernehmen, globale Zustände, Varianten, Cachepfade und Prozessisolation erhalten. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Printable geometry and STL export. Entrypoints run from the file without arguments.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

Keine erkannt.

Importe (deklarierte, Verwendung nicht garantiert):

Keine erkannt.

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):



Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

Kein Ausdruck durch Suchmuster erkannt; kein Nachweis von Nebenwirkungsfreiheit.

## scripts/reconstruction/renderer_calibration_auto.py

- Modul: `scripts.reconstruction.renderer_calibration_auto`; 394 Textzeilen.
- Ziel: `scripts/reconstruction/calibrate.py`.
- Einstieg: `if __name__ == "__main__"` vorhanden.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel bis hoch; echte Ablaufsteuerung übernehmen, globale Zustände, Varianten, Cachepfade und Prozessisolation erhalten. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Renderer calibration on the AUTOMATIC centre lines (user, 2026-11-11: "das blaue ist wesentlich besser als das handgezeichnete.
könntest du anhand des Blauen, den rendrer optimieren. d.h. -> rods in z verschieben, dann den renderer bzgl dieser z Höhe
anpassen"). Blue = the cached automatic centre lines of the whole image (batch, recon/centerlines.extract), as they are (the
shifted 'green' lines of position_refinement_test.py are not used), including lines that pass up to RECON_AUTO_MARGIN_NM
outside a crop.

Decided by the user (2026-11-11): the width growth k stays at 0 (RECON_AUTO_FIX_K); the reference z = 0 comes only from rods
whose axis is visible in the crop (RECON_AUTO_GAUGE_MIN_NM); deep, fragmented rods do not calibrate the renderer; no rods are
added from the residual; law exp only.
Loop on the three training crops of image 013 (RECON_TRAIN_CROPS), at most RECON_AUTO_ROUNDS rounds, stop when the objective
of the whole crops changes by less than RECON_AUTO_STOP_REL in a round:
  1. z step      depth knots of every rod + background on the whole crops, renderer fixed (recon/optimize.Fit.z_step; round 1
                 with the per-rod hops RECON_Z_HOPS_NM)
  2. renderer step  A0 and sigma0 with these depths fixed, scored only around the calibration rods (axis >= RECON_AUTO_CAL_MIN_NM
                 inside the crop, brightness >= RECON_AUTO_CAL_MIN_BRIGHT of the brightest): pixels closer than
                 RECON_MASK_OTHER_NM to any other rod are masked (they are still rendered)
  no joint polish (it would let the masked rods act on the renderer again).
Test: crop RECON_TEST_CROP with the renderer fixed (z and background only, without hops), with the automatic lines and the
renderer of this run, and with the hand lines and the renderer of the hand-line run (final_<law>.pkl of RECON_ITER1_OUT).
Compared per crop: score S of recon/score.py (profile bins around the rods of each line set: not the same pixels for the two
sets) and chi2 per pixel over the WHOLE crop ((image - simulated)^2 / var, var from the smoothed image: the same pixels).
CPU (dense renderer of iteration 1). Output RECON_AUTO_OUT: cache/, calibration.json, run_log.txt, crop_<n>.png.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [scripts/reconstruction/renderer_calibration_auto.py:58](../../scripts/reconstruction/renderer_calibration_auto.py#L58) — `def log(msg):` (bis Zeile 64).
- [scripts/reconstruction/renderer_calibration_auto.py:65](../../scripts/reconstruction/renderer_calibration_auto.py#L65) — `def cached(name, fn):` (bis Zeile 75).
- [scripts/reconstruction/renderer_calibration_auto.py:76](../../scripts/reconstruction/renderer_calibration_auto.py#L76) — `def state(fit):` (bis Zeile 80).
- [scripts/reconstruction/renderer_calibration_auto.py:81](../../scripts/reconstruction/renderer_calibration_auto.py#L81) — `def rebuild(st, cts):` (bis Zeile 86).
- [scripts/reconstruction/renderer_calibration_auto.py:87](../../scripts/reconstruction/renderer_calibration_auto.py#L87) — `def auto_crop(index, original, lines):` (bis Zeile 106).
- [scripts/reconstruction/renderer_calibration_auto.py:107](../../scripts/reconstruction/renderer_calibration_auto.py#L107) — `def linked_lines(lines, depth=None, image=None, max_nm=None):` (bis Zeile 144).
- [scripts/reconstruction/renderer_calibration_auto.py:118](../../scripts/reconstruction/renderer_calibration_auto.py#L118) — `def resampled(p, z):` (bis Zeile 123).
- [scripts/reconstruction/renderer_calibration_auto.py:145](../../scripts/reconstruction/renderer_calibration_auto.py#L145) — `def inside_length(crop):` (bis Zeile 155).
- [scripts/reconstruction/renderer_calibration_auto.py:156](../../scripts/reconstruction/renderer_calibration_auto.py#L156) — `def classify(crops, noise):` (bis Zeile 188).
- [scripts/reconstruction/renderer_calibration_auto.py:189](../../scripts/reconstruction/renderer_calibration_auto.py#L189) — `def alternate(full, masked, rounds):` (bis Zeile 212).
- [scripts/reconstruction/renderer_calibration_auto.py:213](../../scripts/reconstruction/renderer_calibration_auto.py#L213) — `def pixel_chi2(fit, noise):` (bis Zeile 226).
- [scripts/reconstruction/renderer_calibration_auto.py:227](../../scripts/reconstruction/renderer_calibration_auto.py#L227) — `def figure(index, image, hand, auto, noise, path):` (bis Zeile 255).
- [scripts/reconstruction/renderer_calibration_auto.py:256](../../scripts/reconstruction/renderer_calibration_auto.py#L256) — `def export_3d(path, variants, extra):` (bis Zeile 274).
- [scripts/reconstruction/renderer_calibration_auto.py:275](../../scripts/reconstruction/renderer_calibration_auto.py#L275) — `def figure_links(index, original, raw, linked, path):` (bis Zeile 318).
- [scripts/reconstruction/renderer_calibration_auto.py:319](../../scripts/reconstruction/renderer_calibration_auto.py#L319) — `def main():` (bis Zeile 391).
- [scripts/reconstruction/renderer_calibration_auto.py:342](../../scripts/reconstruction/renderer_calibration_auto.py#L342) — `def run():` (bis Zeile 344).
- [scripts/reconstruction/renderer_calibration_auto.py:352](../../scripts/reconstruction/renderer_calibration_auto.py#L352) — `def test(fit, ct):` (bis Zeile 354).

Importe (deklarierte, Verwendung nicht garantiert):

- [scripts/reconstruction/renderer_calibration_auto.py:29](../../scripts/reconstruction/renderer_calibration_auto.py#L29) `from __future__ import annotations`
- [scripts/reconstruction/renderer_calibration_auto.py:31](../../scripts/reconstruction/renderer_calibration_auto.py#L31) `import json`
- [scripts/reconstruction/renderer_calibration_auto.py:32](../../scripts/reconstruction/renderer_calibration_auto.py#L32) `import pickle`
- [scripts/reconstruction/renderer_calibration_auto.py:33](../../scripts/reconstruction/renderer_calibration_auto.py#L33) `import sys`
- [scripts/reconstruction/renderer_calibration_auto.py:34](../../scripts/reconstruction/renderer_calibration_auto.py#L34) `import time`
- [scripts/reconstruction/renderer_calibration_auto.py:35](../../scripts/reconstruction/renderer_calibration_auto.py#L35) `from pathlib import Path`
- [scripts/reconstruction/renderer_calibration_auto.py:37](../../scripts/reconstruction/renderer_calibration_auto.py#L37) `import numpy as np`
- [scripts/reconstruction/renderer_calibration_auto.py:38](../../scripts/reconstruction/renderer_calibration_auto.py#L38) `import torch`
- [scripts/reconstruction/renderer_calibration_auto.py:41](../../scripts/reconstruction/renderer_calibration_auto.py#L41) `from hydrosim import config as C  # noqa: E402`
- [scripts/reconstruction/renderer_calibration_auto.py:44](../../scripts/reconstruction/renderer_calibration_auto.py#L44) `from hydrosim.recon import data, model as M, optimize as OP  # noqa: E402`
- [scripts/reconstruction/renderer_calibration_auto.py:45](../../scripts/reconstruction/renderer_calibration_auto.py#L45) `from hydrosim.recon.renderer import DEVICE, DT, CropTensors, Noise, render  # noqa: E402`
- [scripts/reconstruction/renderer_calibration_auto.py:46](../../scripts/reconstruction/renderer_calibration_auto.py#L46) `import hydrosim.recon.initial_guess as IG`
- [scripts/reconstruction/renderer_calibration_auto.py:91](../../scripts/reconstruction/renderer_calibration_auto.py#L91) `import tifffile`
- [scripts/reconstruction/renderer_calibration_auto.py:113](../../scripts/reconstruction/renderer_calibration_auto.py#L113) `from hydrosim.recon import fibres_iter as FI`
- [scripts/reconstruction/renderer_calibration_auto.py:160](../../scripts/reconstruction/renderer_calibration_auto.py#L160) `import dataclasses`
- [scripts/reconstruction/renderer_calibration_auto.py:215](../../scripts/reconstruction/renderer_calibration_auto.py#L215) `from scipy import ndimage as ndi`
- [scripts/reconstruction/renderer_calibration_auto.py:228](../../scripts/reconstruction/renderer_calibration_auto.py#L228) `import matplotlib.pyplot as plt`
- [scripts/reconstruction/renderer_calibration_auto.py:229](../../scripts/reconstruction/renderer_calibration_auto.py#L229) `from hydrosim import plotting as PL`
- [scripts/reconstruction/renderer_calibration_auto.py:277](../../scripts/reconstruction/renderer_calibration_auto.py#L277) `import matplotlib.pyplot as plt`
- [scripts/reconstruction/renderer_calibration_auto.py:278](../../scripts/reconstruction/renderer_calibration_auto.py#L278) `import tifffile`
- [scripts/reconstruction/renderer_calibration_auto.py:279](../../scripts/reconstruction/renderer_calibration_auto.py#L279) `from scipy.spatial import cKDTree`
- [scripts/reconstruction/renderer_calibration_auto.py:280](../../scripts/reconstruction/renderer_calibration_auto.py#L280) `from hydrosim import plotting as PL`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`lines`, `image`, `are`, `user`, `crop`, `fixed`, `rods`, `masked`, `polish`, `run`, `score.py`, `CPU`, `renderer_calibration_auto.py`, `sys.path.insert`, `str`, `Path`, `resolve`, `sys.stdout.reconfigure`, `log`, `time.strftime`, `print`, `LOG.append`, `write_text`, `join`, `cached`, `path.exists`, `pickle.load`, `open`, `time.time`, `fn`, `pickle.dump`, `state`, `fit.gu.cpu`, `numpy`, `s.knots.cpu`, `float`, `rebuild`, `M.Scene`, `torch.as_tensor`, `torch.tensor`, `zip`, `OP.Fit`, `auto_crop`, `side`, `tifffile.imread`, `data.crop_files`, `data.resample`, `np.asarray`, `np.array`, `np.flatnonzero`, `np.diff`, `np.concatenate`, `ins.astype`, `if`, `rods.append`, `data.build_rod`, `len`, `data.Crop`, `astype`, `np.ones`, `linked_lines`, `fibres`, `FIBRE_LINK_SCHEDULE`, `fit`, `limited`, `resampled`, `np.cumsum`, `np.hypot`, `np.linspace`, `max`, `int`, `np.ceil`, `np.column_stack`, `np.interp`, `enumerate`, `data.knot_count`, `units.append`, `data.spline_basis`, `FI.length_nm`, `np.median`, `L`, `sum`, `bright`, `FI.bright_bridge`, `min`, `FI.chain_units`, `step`, `inside_length`, `Length`, `out.append`, `ins.sum`, `classify`, `crops.items`, `CropTensors`, `IG.rod_brightness`, `IG.background_start`, `np.where`, `np.nanmax`, `info.values`, `info.items`, `np.nan_to_num`, `np.abs`, `reshape`, `ct.set_gauge_rods`, `dataclasses.replace`, `ctm.set_gauge_rods`, `axis`, `valid.mean`, `alternate`, `crops`, `list`, `not`, `OP.start_fit`, `range`, `f.z_step`, `fm.evaluate`, `fm.optimise`, `f.evaluate`, `OP.natural_numpy`, `hist.append`, `np.round`, `tolist`, `abs`, `pixel_chi2`, `M.natural`, `torch.no_grad`, `fit.z_ref`, `render`, `cpu`, `noise.var`, `ndi.gaussian_filter`, `np.mean`, `figure`, `np.percentile`, `PL.style`, `plt.subplots`, `imshow`, `plot`, `set_title`, `np.sqrt`, `axs.ravel`, `ax.set_xticks`, `ax.set_yticks`, `ax.set_xlim`, `ax.set_ylim`, `fig.suptitle`, `fig.tight_layout`, `fig.savefig`, `viewer`, `path.with_name`, `plt.close`, `export_3d`, `polylines`, `variants.items`, `knots.cpu`, `round`, `path.write_text`, `json.dumps`, `figure_links`, `fillings`, `cKDTree`, `np.vstack`, `linked.items`, `ax.imshow`, `ax.plot`, `tree.query`, `gap.astype`, `g.mean`, `np.sum`, `ax.text`, `ax.set_title`, `bridges`, `main`, `OUT.mkdir`, `CACHE.mkdir`, `data.original_image`, `Noise`, `original.astype`, `data.load_crop`, `crops_h.items`, `ValueError`, `sorted`, `set`, `test`, `OP.fit_test`, `renderer`, `t_u.evaluate`, `fh.evaluate`, `fa.evaluate`, `rows.append`, `g_h.items`, `g_a.items`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [scripts/reconstruction/renderer_calibration_auto.py:40](../../scripts/reconstruction/renderer_calibration_auto.py#L40) `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- [scripts/reconstruction/renderer_calibration_auto.py:62](../../scripts/reconstruction/renderer_calibration_auto.py#L62) `(OUT / "run_log.txt").write_text("\n".join(LOG) + "\n", encoding="utf-8")`
- [scripts/reconstruction/renderer_calibration_auto.py:68](../../scripts/reconstruction/renderer_calibration_auto.py#L68) `return pickle.load(open(path, "rb"))`
- [scripts/reconstruction/renderer_calibration_auto.py:71](../../scripts/reconstruction/renderer_calibration_auto.py#L71) `pickle.dump(res, open(path, "wb"))`
- [scripts/reconstruction/renderer_calibration_auto.py:93](../../scripts/reconstruction/renderer_calibration_auto.py#L93) `h, w = tifffile.imread(data.crop_files()[index]).shape`
- [scripts/reconstruction/renderer_calibration_auto.py:116](../../scripts/reconstruction/renderer_calibration_auto.py#L116) `kn = pickle.load(open(C.RECON_BATCH_OUT / Path(C.RECON_ORIGINAL).stem / "cache" / "calibration.pkl", "rb"))["knots"]`
- [scripts/reconstruction/renderer_calibration_auto.py:251](../../scripts/reconstruction/renderer_calibration_auto.py#L251) `except OSError:                                         # the file is open in a viewer (Windows lock)`
- [scripts/reconstruction/renderer_calibration_auto.py:272](../../scripts/reconstruction/renderer_calibration_auto.py#L272) `path.write_text(json.dumps(out), encoding="utf-8")`
- [scripts/reconstruction/renderer_calibration_auto.py:282](../../scripts/reconstruction/renderer_calibration_auto.py#L282) `h, w = tifffile.imread(data.crop_files()[index]).shape`
- [scripts/reconstruction/renderer_calibration_auto.py:320](../../scripts/reconstruction/renderer_calibration_auto.py#L320) `OUT.mkdir(parents=True, exist_ok=True)`
- [scripts/reconstruction/renderer_calibration_auto.py:321](../../scripts/reconstruction/renderer_calibration_auto.py#L321) `CACHE.mkdir(exist_ok=True)`
- [scripts/reconstruction/renderer_calibration_auto.py:323](../../scripts/reconstruction/renderer_calibration_auto.py#L323) `noise = Noise(*pickle.load(open(HAND / "noise.pkl", "rb")))`
- [scripts/reconstruction/renderer_calibration_auto.py:324](../../scripts/reconstruction/renderer_calibration_auto.py#L324) `lines = pickle.load(open(C.RECON_BATCH_OUT / Path(C.RECON_ORIGINAL).stem / "cache" / "centrelines.pkl", "rb"))`
- [scripts/reconstruction/renderer_calibration_auto.py:325](../../scripts/reconstruction/renderer_calibration_auto.py#L325) `hand_fin = pickle.load(open(HAND / f"final_{LAW}.pkl", "rb"))`
- [scripts/reconstruction/renderer_calibration_auto.py:386](../../scripts/reconstruction/renderer_calibration_auto.py#L386) `(OUT / "calibration.json").write_text(json.dumps({"law": LAW, "rounds": rounds, "renderer_hand": g_h, "renderer_automatic": g_a,`

## scripts/reconstruction/renderer_calibration_image.py

- Modul: `scripts.reconstruction.renderer_calibration_image`; 255 Textzeilen.
- Ziel: `scripts/reconstruction/calibrate.py`.
- Einstieg: `if __name__ == "__main__"` vorhanden.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel bis hoch; echte Ablaufsteuerung übernehmen, globale Zustände, Varianten, Cachepfade und Prozessisolation erhalten. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Renderer calibration on the WHOLE image 013 (user, 2026-11-13: "der unterschied ist nur marginal evtl ändert sich das mit einer
Eichung auf größerer Fläche"), for the automatic centre lines as they are and linked (bright bridges <= RECON_AUTO_BRIDGE_MAX_NM,
depth rule; renderer_calibration_auto.linked_lines). Same decisions as on the crops: law exp, width growth k fixed at 0, one
width for all rods, deep / fragmented rods do not calibrate the renderer, no rods from the residual.

Image binned RECON_IMG_BIN x RECON_IMG_BIN (pixel lengths from nm, recon/pipeline.set_pixel_size), sparse renderer on the GPU
(recon/renderer_sparse.py). Loop, at most RECON_AUTO_ROUNDS rounds, stop below RECON_AUTO_STOP_REL:
  1. z step         depth knots of all rods + background grid, renderer fixed, all pixels
  2. renderer step  A0 and sigma0 with depths and background fixed (FullFit fit_knots=False), scored only around the
                    calibration rods (length >= RECON_AUTO_CAL_MIN_NM, on-axis brightness above the local background
                    >= RECON_AUTO_CAL_MIN_BRIGHT of the brightest rod); pixels closer than RECON_MASK_OTHER_NM to another rod
                    do not count
Reference z = 0 afterwards: the RECON_IMG_TOP_QUANTILE length-weighted quantile of all depths; A0 is given at that depth.
Compared: chi2 per pixel of the whole image and inside the windows of the four hand-drawn crops, for both line sets, each
with its own renderer and with the renderer of the other (the effect of the linking alone).
Output RECON_IMG_OUT: cache/, calibration.json, run_log.txt, image_<set>.png (measured / simulated / residual).
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [scripts/reconstruction/renderer_calibration_image.py:49](../../scripts/reconstruction/renderer_calibration_image.py#L49) — `def log(msg):` (bis Zeile 55).
- [scripts/reconstruction/renderer_calibration_image.py:56](../../scripts/reconstruction/renderer_calibration_image.py#L56) — `def cached(name, fn):` (bis Zeile 66).
- [scripts/reconstruction/renderer_calibration_image.py:67](../../scripts/reconstruction/renderer_calibration_image.py#L67) — `def bin_image(img, f):` (bis Zeile 71).
- [scripts/reconstruction/renderer_calibration_image.py:72](../../scripts/reconstruction/renderer_calibration_image.py#L72) — `def make_rods(image, lines):` (bis Zeile 78).
- [scripts/reconstruction/renderer_calibration_image.py:79](../../scripts/reconstruction/renderer_calibration_image.py#L79) — `def build(image, noise, lines):` (bis Zeile 106).
- [scripts/reconstruction/renderer_calibration_image.py:107](../../scripts/reconstruction/renderer_calibration_image.py#L107) — `def calibrate(image, noise, lines):` (bis Zeile 135).
- [scripts/reconstruction/renderer_calibration_image.py:136](../../scripts/reconstruction/renderer_calibration_image.py#L136) — `def depths_only(image, noise, lines, gu):` (bis Zeile 147).
- [scripts/reconstruction/renderer_calibration_image.py:148](../../scripts/reconstruction/renderer_calibration_image.py#L148) — `def evaluate(image, noise, lines, st, windows):` (bis Zeile 174).
- [scripts/reconstruction/renderer_calibration_image.py:175](../../scripts/reconstruction/renderer_calibration_image.py#L175) — `def figure(image, sim, noise, title, path):` (bis Zeile 198).
- [scripts/reconstruction/renderer_calibration_image.py:199](../../scripts/reconstruction/renderer_calibration_image.py#L199) — `def main():` (bis Zeile 252).

Importe (deklarierte, Verwendung nicht garantiert):

- [scripts/reconstruction/renderer_calibration_image.py:23](../../scripts/reconstruction/renderer_calibration_image.py#L23) `from __future__ import annotations`
- [scripts/reconstruction/renderer_calibration_image.py:25](../../scripts/reconstruction/renderer_calibration_image.py#L25) `import json`
- [scripts/reconstruction/renderer_calibration_image.py:26](../../scripts/reconstruction/renderer_calibration_image.py#L26) `import pickle`
- [scripts/reconstruction/renderer_calibration_image.py:27](../../scripts/reconstruction/renderer_calibration_image.py#L27) `import sys`
- [scripts/reconstruction/renderer_calibration_image.py:28](../../scripts/reconstruction/renderer_calibration_image.py#L28) `import time`
- [scripts/reconstruction/renderer_calibration_image.py:29](../../scripts/reconstruction/renderer_calibration_image.py#L29) `from pathlib import Path`
- [scripts/reconstruction/renderer_calibration_image.py:31](../../scripts/reconstruction/renderer_calibration_image.py#L31) `import numpy as np`
- [scripts/reconstruction/renderer_calibration_image.py:32](../../scripts/reconstruction/renderer_calibration_image.py#L32) `import torch`
- [scripts/reconstruction/renderer_calibration_image.py:35](../../scripts/reconstruction/renderer_calibration_image.py#L35) `from hydrosim import config as C  # noqa: E402`
- [scripts/reconstruction/renderer_calibration_image.py:36](../../scripts/reconstruction/renderer_calibration_image.py#L36) `import hydrosim.recon.backend_full as B`
- [scripts/reconstruction/renderer_calibration_image.py:37](../../scripts/reconstruction/renderer_calibration_image.py#L37) `import hydrosim.recon.initial_guess_full as IGF`
- [scripts/reconstruction/renderer_calibration_image.py:38](../../scripts/reconstruction/renderer_calibration_image.py#L38) `import hydrosim.recon.z_placement as ZP`
- [scripts/reconstruction/renderer_calibration_image.py:73](../../scripts/reconstruction/renderer_calibration_image.py#L73) `from hydrosim.recon import data`
- [scripts/reconstruction/renderer_calibration_image.py:81](../../scripts/reconstruction/renderer_calibration_image.py#L81) `from hydrosim.recon import renderer_sparse as SP`
- [scripts/reconstruction/renderer_calibration_image.py:108](../../scripts/reconstruction/renderer_calibration_image.py#L108) `from hydrosim.recon import model as M, renderer_sparse as SP`
- [scripts/reconstruction/renderer_calibration_image.py:138](../../scripts/reconstruction/renderer_calibration_image.py#L138) `from hydrosim.recon import model as M, renderer_sparse as SP`
- [scripts/reconstruction/renderer_calibration_image.py:150](../../scripts/reconstruction/renderer_calibration_image.py#L150) `from scipy import ndimage as ndi`
- [scripts/reconstruction/renderer_calibration_image.py:151](../../scripts/reconstruction/renderer_calibration_image.py#L151) `from hydrosim.recon import model as M, renderer_sparse as SP`
- [scripts/reconstruction/renderer_calibration_image.py:176](../../scripts/reconstruction/renderer_calibration_image.py#L176) `import matplotlib.pyplot as plt`
- [scripts/reconstruction/renderer_calibration_image.py:177](../../scripts/reconstruction/renderer_calibration_image.py#L177) `from hydrosim import plotting as PL`
- [scripts/reconstruction/renderer_calibration_image.py:200](../../scripts/reconstruction/renderer_calibration_image.py#L200) `import tifffile`
- [scripts/reconstruction/renderer_calibration_image.py:201](../../scripts/reconstruction/renderer_calibration_image.py#L201) `from hydrosim.reference import noise_model`
- [scripts/reconstruction/renderer_calibration_image.py:202](../../scripts/reconstruction/renderer_calibration_image.py#L202) `from hydrosim.recon import data, pipeline as PP`
- [scripts/reconstruction/renderer_calibration_image.py:203](../../scripts/reconstruction/renderer_calibration_image.py#L203) `from hydrosim.recon.renderer import Noise`
- [scripts/reconstruction/renderer_calibration_image.py:204](../../scripts/reconstruction/renderer_calibration_image.py#L204) `from scripts.reconstruction import renderer_calibration_auto as RA`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`linked`, `RECON_IMG_BIN`, `GPU`, `fixed`, `rods`, `other`, `png`, `renderer_calibration_image.py`, `sys.path.insert`, `str`, `Path`, `resolve`, `sys.stdout.reconfigure`, `log`, `time.strftime`, `print`, `LOG.append`, `write_text`, `join`, `cached`, `path.exists`, `pickle.load`, `open`, `time.time`, `fn`, `pickle.dump`, `bin_image`, `reshape`, `mean`, `make_rods`, `np.sum`, `np.hypot`, `np.diff`, `data.build_rod`, `enumerate`, `build`, `step`, `SP.SparseImage`, `float`, `np.percentile`, `IGF.start_values`, `si.bg_field`, `cpu`, `numpy`, `ravel`, `np.full`, `len`, `np.abs`, `max`, `sel.any`, `np.median`, `image.ravel`, `np.array`, `bright.max`, `np.ones`, `core.reshape`, `L.sum`, `int`, `cal.sum`, `core.mean`, `np.isfinite`, `calibrate`, `M.unconstrained`, `range`, `ZP.FullFit`, `fz.optimise`, `fr.evaluate`, `fr.optimise`, `evaluate`, `M.natural`, `items`, `hist.append`, `nm`, `abs`, `knots.cpu`, `bg.cpu`, `gu.cpu`, `depths_only`, `renderer`, `torch.as_tensor`, `f.optimise`, `f.knots.cpu`, `f.bg.cpu`, `pixel`, `dict`, `t`, `torch.no_grad`, `SP.render`, `noise.var`, `ndi.gaussian_filter`, `np.concatenate`, `np.argsort`, `np.cumsum`, `w.sum`, `np.interp`, `sum`, `r2.mean`, `windows.items`, `np.exp`, `in`, `figure`, `PL.style`, `plt.subplots`, `imshow`, `set_title`, `measured`, `np.sqrt`, `ax.set_xticks`, `ax.set_yticks`, `fig.suptitle`, `fig.tight_layout`, `fig.savefig`, `viewer`, `path.with_name`, `plt.close`, `main`, `OUT.mkdir`, `CACHE.mkdir`, `PP.load_image`, `np.asarray`, `RA.linked_lines`, `data.crop_files`, `tifffile.imread`, `PP.set_pixel_size`, `noise_model`, `Noise`, `torch.cuda.is_available`, `list`, `sets.items`, `sets.pop`, `res.pop`, `else`, `res.items`, `json.dumps`, `fits.items`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [scripts/reconstruction/renderer_calibration_image.py:34](../../scripts/reconstruction/renderer_calibration_image.py#L34) `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- [scripts/reconstruction/renderer_calibration_image.py:53](../../scripts/reconstruction/renderer_calibration_image.py#L53) `(OUT / "run_log.txt").write_text("\n".join(LOG) + "\n", encoding="utf-8")`
- [scripts/reconstruction/renderer_calibration_image.py:59](../../scripts/reconstruction/renderer_calibration_image.py#L59) `return pickle.load(open(path, "rb"))`
- [scripts/reconstruction/renderer_calibration_image.py:62](../../scripts/reconstruction/renderer_calibration_image.py#L62) `pickle.dump(res, open(path, "wb"))`
- [scripts/reconstruction/renderer_calibration_image.py:194](../../scripts/reconstruction/renderer_calibration_image.py#L194) `except OSError:                                         # the file is open in a viewer (Windows lock)`
- [scripts/reconstruction/renderer_calibration_image.py:205](../../scripts/reconstruction/renderer_calibration_image.py#L205) `OUT.mkdir(parents=True, exist_ok=True)`
- [scripts/reconstruction/renderer_calibration_image.py:206](../../scripts/reconstruction/renderer_calibration_image.py#L206) `CACHE.mkdir(exist_ok=True)`
- [scripts/reconstruction/renderer_calibration_image.py:209](../../scripts/reconstruction/renderer_calibration_image.py#L209) `raw = [np.asarray(v, float) for v in pickle.load(open(cl, "rb"))]`
- [scripts/reconstruction/renderer_calibration_image.py:217](../../scripts/reconstruction/renderer_calibration_image.py#L217) `h, w = tifffile.imread(p).shape`
- [scripts/reconstruction/renderer_calibration_image.py:247](../../scripts/reconstruction/renderer_calibration_image.py#L247) `(OUT / "calibration.json").write_text(json.dumps(`

## scripts/reconstruction/run_pipeline.py

- Modul: `scripts.reconstruction.run_pipeline`; 38 Textzeilen.
- Ziel: `scripts/reconstruction/run.py`.
- Einstieg: `if __name__ == "__main__"` vorhanden.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel bis hoch; echte Ablaufsteuerung übernehmen, globale Zustände, Varianten, Cachepfade und Prozessisolation erhalten. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Main pipeline, in order: 2D SEM image -> 3D reconstruction -> 3D pore size -> final evaluation (scripts/README.md).
Every step runs as its own process (sem_rod_batch.py uses multiprocessing) and caches its stages, so a rerun skips
finished work and only computes what is missing. Stops at the first failing step. Runs from the file.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [scripts/reconstruction/run_pipeline.py:28](../../scripts/reconstruction/run_pipeline.py#L28) — `def main():` (bis Zeile 35).

Importe (deklarierte, Verwendung nicht garantiert):

- [scripts/reconstruction/run_pipeline.py:10](../../scripts/reconstruction/run_pipeline.py#L10) `from __future__ import annotations`
- [scripts/reconstruction/run_pipeline.py:12](../../scripts/reconstruction/run_pipeline.py#L12) `import subprocess`
- [scripts/reconstruction/run_pipeline.py:13](../../scripts/reconstruction/run_pipeline.py#L13) `import sys`
- [scripts/reconstruction/run_pipeline.py:14](../../scripts/reconstruction/run_pipeline.py#L14) `import time`
- [scripts/reconstruction/run_pipeline.py:15](../../scripts/reconstruction/run_pipeline.py#L15) `from pathlib import Path`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`evaluation`, `process`, `run_pipeline.py`, `Path`, `resolve`, `reconstruction`, `main`, `time.time`, `print`, `subprocess.run`, `str`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [scripts/reconstruction/run_pipeline.py:12](../../scripts/reconstruction/run_pipeline.py#L12) `import subprocess`
- [scripts/reconstruction/run_pipeline.py:32](../../scripts/reconstruction/run_pipeline.py#L32) `subprocess.run([sys.executable, str(HERE / name)], check=True)`

## scripts/reconstruction/sem_fibres_convergence.py

- Modul: `scripts.reconstruction.sem_fibres_convergence`; 70 Textzeilen.
- Ziel: `scripts/reconstruction/validate.py`.
- Einstieg: `if __name__ == "__main__"` vorhanden.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel bis hoch; echte Ablaufsteuerung übernehmen, globale Zustände, Varianten, Cachepfade und Prozessisolation erhalten. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Convergence check of the iterative fibre reconstruction: the last iteration of the variant FIBRE_READING (user,
2026-10-15) is fitted further in FIBRE_CONV_BLOCKS (blocks x L-BFGS iterations, the same objective and fibres); after
every block F and the fixed residual measure (residual_stats on the whole image) are recorded. Small changes = the
residuals per iteration of sem_fibres_iterative.py are not limited by the iteration budget of the fits.
Start: fibres.pkl and checkpoint.pkl of that iteration (renderers, backgrounds, q). Output FIBRE_OUT/<pair>/<variant>/
convergence.json. Runs from the file.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [scripts/reconstruction/sem_fibres_convergence.py:31](../../scripts/reconstruction/sem_fibres_convergence.py#L31) — `def main():` (bis Zeile 67).
- [scripts/reconstruction/sem_fibres_convergence.py:50](../../scripts/reconstruction/sem_fibres_convergence.py#L50) — `def measure(block, seconds):` (bis Zeile 57).

Importe (deklarierte, Verwendung nicht garantiert):

- [scripts/reconstruction/sem_fibres_convergence.py:13](../../scripts/reconstruction/sem_fibres_convergence.py#L13) `from __future__ import annotations`
- [scripts/reconstruction/sem_fibres_convergence.py:15](../../scripts/reconstruction/sem_fibres_convergence.py#L15) `import json`
- [scripts/reconstruction/sem_fibres_convergence.py:16](../../scripts/reconstruction/sem_fibres_convergence.py#L16) `import pickle`
- [scripts/reconstruction/sem_fibres_convergence.py:17](../../scripts/reconstruction/sem_fibres_convergence.py#L17) `import sys`
- [scripts/reconstruction/sem_fibres_convergence.py:18](../../scripts/reconstruction/sem_fibres_convergence.py#L18) `import time`
- [scripts/reconstruction/sem_fibres_convergence.py:19](../../scripts/reconstruction/sem_fibres_convergence.py#L19) `from pathlib import Path`
- [scripts/reconstruction/sem_fibres_convergence.py:21](../../scripts/reconstruction/sem_fibres_convergence.py#L21) `import numpy as np`
- [scripts/reconstruction/sem_fibres_convergence.py:22](../../scripts/reconstruction/sem_fibres_convergence.py#L22) `import torch`
- [scripts/reconstruction/sem_fibres_convergence.py:26](../../scripts/reconstruction/sem_fibres_convergence.py#L26) `from hydrosim import config as C  # noqa: E402`
- [scripts/reconstruction/sem_fibres_convergence.py:27](../../scripts/reconstruction/sem_fibres_convergence.py#L27) `from scripts.reconstruction.sem_fibres_iterative import load_pair, log  # noqa: E402`
- [scripts/reconstruction/sem_fibres_convergence.py:28](../../scripts/reconstruction/sem_fibres_convergence.py#L28) `import hydrosim.recon.backend_full as B`
- [scripts/reconstruction/sem_fibres_convergence.py:32](../../scripts/reconstruction/sem_fibres_convergence.py#L32) `from hydrosim.recon import data, fibres_iter as FI, renderer_sparse as SP`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`FIBRE_READING`, `FIBRE_CONV_BLOCKS`, `measure`, `iteration`, `sem_fibres_convergence.py`, `sys.path.insert`, `str`, `Path`, `resolve`, `main`, `load_pair`, `pickle.load`, `open`, `torch.as_tensor`, `isinstance`, `items`, `enumerate`, `data.build_rod`, `np.asarray`, `np.interp`, `np.linspace`, `len`, `np.linalg.lstsq`, `rods.append`, `knots.append`, `FI.make_fit`, `np.array`, `fit.evaluate`, `FI.residual_stats`, `sb.cpu`, `numpy`, `ss.cpu`, `log`, `time.time`, `range`, `fit.optimise`, `rec.append`, `write_text`, `json.dumps`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [scripts/reconstruction/sem_fibres_convergence.py:24](../../scripts/reconstruction/sem_fibres_convergence.py#L24) `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- [scripts/reconstruction/sem_fibres_convergence.py:25](../../scripts/reconstruction/sem_fibres_convergence.py#L25) `sys.path.insert(0, str(Path(__file__).resolve().parent))`
- [scripts/reconstruction/sem_fibres_convergence.py:35](../../scripts/reconstruction/sem_fibres_convergence.py#L35) `ck = pickle.load(open(out / "checkpoint.pkl", "rb"))`
- [scripts/reconstruction/sem_fibres_convergence.py:37](../../scripts/reconstruction/sem_fibres_convergence.py#L37) `fib = pickle.load(open(out / "fibres.pkl", "rb"))[it]`
- [scripts/reconstruction/sem_fibres_convergence.py:63](../../scripts/reconstruction/sem_fibres_convergence.py#L63) `(out / "convergence.json").write_text(json.dumps({"variant": C.FIBRE_READING, "iteration": it, "n_fibres": len(rods),`

## scripts/reconstruction/sem_fibres_iterative.py

- Modul: `scripts.reconstruction.sem_fibres_iterative`; 251 Textzeilen.
- Ziel: `scripts/reconstruction/run.py`.
- Einstieg: `if __name__ == "__main__"` vorhanden.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel bis hoch; echte Ablaufsteuerung übernehmen, globale Zustände, Varianten, Cachepfade und Prozessisolation erhalten. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Iterative fibre reconstruction of one SEM image pair with the joint BSE + SE fit (user, 2026-10-15): FIBRE_ITERATIONS
iterations, as few fibres as possible, fibre length FIBRE_MIN_NM..FIBRE_MAX_NM (hydrosim/recon/fibres_iter.py).
Starts from the joint reconstruction (sem_joint_bse_se.py). Iteration 0 = the joint fit of the segments.
Two readings of the length rule (FIBRE_VARIANTS): 'literal' (pieces < FIBRE_MIN_NM are not drawn, they wait in the
reservoir for a later link) and 'tails' (such a piece is the visible part of a fibre of at least FIBRE_MIN_NM whose
prolongation may lie below the visible limit or outside the image).
Residuals per iteration: objective chi2 per profile bin (its bins depend on the fibres) and the fixed yardstick
(residual_stats on the band around all segments of iteration 0 and on the whole image).
Output FIBRE_OUT/<pair>/<variant>: iterations.json, fibres.pkl (per iteration), maps_<it>.npz (residual maps).
Runs from the file.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [scripts/reconstruction/sem_fibres_iterative.py:43](../../scripts/reconstruction/sem_fibres_iterative.py#L43) — `def log(msg):` (bis Zeile 46).
- [scripts/reconstruction/sem_fibres_iterative.py:47](../../scripts/reconstruction/sem_fibres_iterative.py#L47) — `class Ctx:` (bis Zeile 50).
- [scripts/reconstruction/sem_fibres_iterative.py:51](../../scripts/reconstruction/sem_fibres_iterative.py#L51) — `def record(ctx, fit, rods, it, label, out, extra):` (bis Zeile 77).
- [scripts/reconstruction/sem_fibres_iterative.py:78](../../scripts/reconstruction/sem_fibres_iterative.py#L78) — `def resume(out, FI, img_b, img_s, noise_b, noise_s, px, state0):` (bis Zeile 114).
- [scripts/reconstruction/sem_fibres_iterative.py:115](../../scripts/reconstruction/sem_fibres_iterative.py#L115) — `def load_pair():` (bis Zeile 163).
- [scripts/reconstruction/sem_fibres_iterative.py:164](../../scripts/reconstruction/sem_fibres_iterative.py#L164) — `def main():` (bis Zeile 248).
- [scripts/reconstruction/sem_fibres_iterative.py:172](../../scripts/reconstruction/sem_fibres_iterative.py#L172) — `def segments_start():` (bis Zeile 183).

Importe (deklarierte, Verwendung nicht garantiert):

- [scripts/reconstruction/sem_fibres_iterative.py:17](../../scripts/reconstruction/sem_fibres_iterative.py#L17) `from __future__ import annotations`
- [scripts/reconstruction/sem_fibres_iterative.py:19](../../scripts/reconstruction/sem_fibres_iterative.py#L19) `import json`
- [scripts/reconstruction/sem_fibres_iterative.py:20](../../scripts/reconstruction/sem_fibres_iterative.py#L20) `import pickle`
- [scripts/reconstruction/sem_fibres_iterative.py:21](../../scripts/reconstruction/sem_fibres_iterative.py#L21) `import sys`
- [scripts/reconstruction/sem_fibres_iterative.py:22](../../scripts/reconstruction/sem_fibres_iterative.py#L22) `import time`
- [scripts/reconstruction/sem_fibres_iterative.py:23](../../scripts/reconstruction/sem_fibres_iterative.py#L23) `import warnings`
- [scripts/reconstruction/sem_fibres_iterative.py:24](../../scripts/reconstruction/sem_fibres_iterative.py#L24) `from pathlib import Path`
- [scripts/reconstruction/sem_fibres_iterative.py:26](../../scripts/reconstruction/sem_fibres_iterative.py#L26) `import numpy as np`
- [scripts/reconstruction/sem_fibres_iterative.py:27](../../scripts/reconstruction/sem_fibres_iterative.py#L27) `import tifffile`
- [scripts/reconstruction/sem_fibres_iterative.py:28](../../scripts/reconstruction/sem_fibres_iterative.py#L28) `import torch`
- [scripts/reconstruction/sem_fibres_iterative.py:32](../../scripts/reconstruction/sem_fibres_iterative.py#L32) `from hydrosim import config as C  # noqa: E402`
- [scripts/reconstruction/sem_fibres_iterative.py:33](../../scripts/reconstruction/sem_fibres_iterative.py#L33) `from scripts.reconstruction.sem_joint_bse_se import find_raw  # noqa: E402`
- [scripts/reconstruction/sem_fibres_iterative.py:34](../../scripts/reconstruction/sem_fibres_iterative.py#L34) `import hydrosim.recon.backend_full as B`
- [scripts/reconstruction/sem_fibres_iterative.py:35](../../scripts/reconstruction/sem_fibres_iterative.py#L35) `import hydrosim.recon.initial_guess_full as IGF`
- [scripts/reconstruction/sem_fibres_iterative.py:52](../../scripts/reconstruction/sem_fibres_iterative.py#L52) `from hydrosim.recon import fibres_iter as FI, model as M`
- [scripts/reconstruction/sem_fibres_iterative.py:82](../../scripts/reconstruction/sem_fibres_iterative.py#L82) `from hydrosim.recon import renderer_sparse as SP`
- [scripts/reconstruction/sem_fibres_iterative.py:118](../../scripts/reconstruction/sem_fibres_iterative.py#L118) `from hydrosim.reference import noise_model`
- [scripts/reconstruction/sem_fibres_iterative.py:119](../../scripts/reconstruction/sem_fibres_iterative.py#L119) `from hydrosim.recon import data, fibres_iter as FI, model as M, pipeline, renderer_sparse as SP`
- [scripts/reconstruction/sem_fibres_iterative.py:120](../../scripts/reconstruction/sem_fibres_iterative.py#L120) `from hydrosim.recon.renderer import Noise`
- [scripts/reconstruction/sem_fibres_iterative.py:165](../../scripts/reconstruction/sem_fibres_iterative.py#L165) `from hydrosim.recon import fibres_iter as FI`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`fit`, `FIBRE_MAX_NM`, `reconstruction`, `rule`, `bin`, `yardstick`, `fibres.pkl`, `npz`, `sem_fibres_iterative.py`, `sys.path.insert`, `str`, `Path`, `resolve`, `sys.stdout.reconfigure`, `warnings.filterwarnings`, `iteration`, `log`, `print`, `time.strftime`, `record`, `FI.metrics`, `fit.evaluate`, `sb.cpu`, `numpy`, `ss.cpu`, `FI.residual_stats`, `np.savez_compressed`, `rb.astype`, `rs.astype`, `sb.astype`, `ss.astype`, `fit.knots.cpu`, `fit.eta.cpu`, `M.scale`, `enumerate`, `fibres.append`, `r.line_px.tolist`, `z.tolist`, `float`, `np.mean`, `getattr`, `np.array`, `dict`, `vis.sum`, `int`, `sum`, `resume`, `None`, `otherwise`, `fixed`, `p.exists`, `json.loads`, `p.read_text`, `pickle.load`, `open`, `items`, `len`, `cp.exists`, `torch.as_tensor`, `isinstance`, `np.asarray`, `units.append`, `np.linspace`, `astype`, `FI.build_fibre_rods`, `FI.make_fit`, `torch.zeros_like`, `fit.optimise`, `torch.cuda.empty_cache`, `load_pair`, `pair`, `root.mkdir`, `read_text`, `Ctx`, `pipeline.load_image`, `tifffile.imread`, `find_raw`, `pipeline.set_pixel_size`, `Noise`, `max`, `np.median`, `noise_model`, `data.build_rod`, `zip`, `FI.fixed_mask`, `np.zeros`, `np.ceil`, `band.sum`, `px`, `band.mean`, `whole.sum`, `M.unconstrained`, `SP.SparseImage`, `IGF.start_values`, `v.sum`, `ctx.masks.items`, `setattr`, `main`, `segments_start`, `segments`, `f0.optimise`, `Segmente`, `FI.fibre_units`, `out.mkdir`, `range`, `time.time`, `FI.chain_units`, `FI.split_long`, `FI.length_nm`, `FI.extend_to_min`, `chains`, `nm`, `FI.prune`, `keep_f.all`, `fit2.optimise`, `dF.min`, `in`, `hist.append`, `fit2.knots.cpu`, `write_text`, `json.dumps`, `pickle.dump`, `v.cpu`, `torch.is_tensor`, `state.items`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [scripts/reconstruction/sem_fibres_iterative.py:30](../../scripts/reconstruction/sem_fibres_iterative.py#L30) `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- [scripts/reconstruction/sem_fibres_iterative.py:31](../../scripts/reconstruction/sem_fibres_iterative.py#L31) `sys.path.insert(0, str(Path(__file__).resolve().parent))`
- [scripts/reconstruction/sem_fibres_iterative.py:86](../../scripts/reconstruction/sem_fibres_iterative.py#L86) `hist = json.loads(p.read_text(encoding="utf-8"))["history"]`
- [scripts/reconstruction/sem_fibres_iterative.py:87](../../scripts/reconstruction/sem_fibres_iterative.py#L87) `fibres_per_it = {int(k): v for k, v in pickle.load(open(out / "fibres.pkl", "rb")).items()}`
- [scripts/reconstruction/sem_fibres_iterative.py:95](../../scripts/reconstruction/sem_fibres_iterative.py#L95) `ck = pickle.load(open(cp, "rb"))`
- [scripts/reconstruction/sem_fibres_iterative.py:123](../../scripts/reconstruction/sem_fibres_iterative.py#L123) `root.mkdir(parents=True, exist_ok=True)`
- [scripts/reconstruction/sem_fibres_iterative.py:125](../../scripts/reconstruction/sem_fibres_iterative.py#L125) `jsum = json.loads((jdir / "joint_summary.json").read_text(encoding="utf-8"))`
- [scripts/reconstruction/sem_fibres_iterative.py:126](../../scripts/reconstruction/sem_fibres_iterative.py#L126) `jres = pickle.load(open(jdir / "joint_result.pkl", "rb"))`
- [scripts/reconstruction/sem_fibres_iterative.py:129](../../scripts/reconstruction/sem_fibres_iterative.py#L129) `ctx.img_s = tifffile.imread(find_raw(se)).astype(float)[:ctx.img_b.shape[0], :ctx.img_b.shape[1]]`
- [scripts/reconstruction/sem_fibres_iterative.py:136](../../scripts/reconstruction/sem_fibres_iterative.py#L136) `a, b = pickle.load(open(bdir / "noise.pkl", "rb"))`
- [scripts/reconstruction/sem_fibres_iterative.py:140](../../scripts/reconstruction/sem_fibres_iterative.py#L140) `cl = pickle.load(open(bdir / "centrelines.pkl", "rb"))`
- [scripts/reconstruction/sem_fibres_iterative.py:141](../../scripts/reconstruction/sem_fibres_iterative.py#L141) `keep = pickle.load(open(bdir / "calibration.pkl", "rb"))["keep"]`
- [scripts/reconstruction/sem_fibres_iterative.py:160](../../scripts/reconstruction/sem_fibres_iterative.py#L160) `setattr(ctx, k, v)`
- [scripts/reconstruction/sem_fibres_iterative.py:186](../../scripts/reconstruction/sem_fibres_iterative.py#L186) `out.mkdir(exist_ok=True)`
- [scripts/reconstruction/sem_fibres_iterative.py:238](../../scripts/reconstruction/sem_fibres_iterative.py#L238) `(out / "iterations.json").write_text(json.dumps(dict(meta_out, variant=variant, history=hist), indent=1, default=float),`
- [scripts/reconstruction/sem_fibres_iterative.py:240](../../scripts/reconstruction/sem_fibres_iterative.py#L240) `pickle.dump(fibres_per_it, open(out / "fibres.pkl", "wb"))`
- [scripts/reconstruction/sem_fibres_iterative.py:241](../../scripts/reconstruction/sem_fibres_iterative.py#L241) `pickle.dump({"iteration": it, "state": {k: (v.cpu().numpy() if torch.is_tensor(v) else v) for k, v in state.items()},`
- [scripts/reconstruction/sem_fibres_iterative.py:242](../../scripts/reconstruction/sem_fibres_iterative.py#L242) `"units": units, "reservoir": reservoir}, open(out / "checkpoint.pkl", "wb"))`

## scripts/reconstruction/sem_interactive.py

- Modul: `scripts.reconstruction.sem_interactive`; 557 Textzeilen.
- Ziel: `scripts/reconstruction/interactive.py`.
- Einstieg: `if __name__ == "__main__"` vorhanden.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel bis hoch; echte Ablaufsteuerung übernehmen, globale Zustände, Varianten, Cachepfade und Prozessisolation erhalten. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Interactive tool for one SEM image (user, 2026-10-26): open an image and reconstruct it in 3D (the method of
sem_rod_batch.py, cached), or open a finished reconstruction; then with sliders fibril thickness, fibril length
(joining distance, minimum and maximum length) and depth scale, 3D view, and the 3D pore size of the current setting.
Post-processing without refit: hydrosim/recon/interactive.py.

Resolution profiles: "CPT (nm)" and "Lyo (µm)" (lyophilised samples: strands instead of fibrils, reconstructed in model
units with unit scale LYO_STRAND_THICKNESS_NM / RECON_FIBRIL_THICKNESS_NM, lengths LYO_LENGTH_RANGE_NM allowed). The
profile is chosen from the pixel size (LYO_PIXEL_MIN_NM) and can be changed before reconstructing.

Runs from the file (window, no console arguments). The image is only read. Output OUTPUT_ROOT/single_image/<image>
(Lyo: <image>_lyo): cache of the reconstruction and, after "Speichern", interactive/pore_runs.csv|json and the figures.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [scripts/reconstruction/sem_interactive.py:55](../../scripts/reconstruction/sem_interactive.py#L55) — `def segments(lines, cols=(0, 1), scale=1.0):` (bis Zeile 61).
- [scripts/reconstruction/sem_interactive.py:62](../../scripts/reconstruction/sem_interactive.py#L62) — `class App:` (bis Zeile 542).
- [scripts/reconstruction/sem_interactive.py:63](../../scripts/reconstruction/sem_interactive.py#L63) — `def __init__(self, root):` (bis Zeile 154).
- [scripts/reconstruction/sem_interactive.py:156](../../scripts/reconstruction/sem_interactive.py#L156) — `def slider(self, parent, key, hint):` (bis Zeile 165).
- [scripts/reconstruction/sem_interactive.py:167](../../scripts/reconstruction/sem_interactive.py#L167) — `def P(self):` (bis Zeile 169).
- [scripts/reconstruction/sem_interactive.py:170](../../scripts/reconstruction/sem_interactive.py#L170) — `def val_nm(self, key):` (bis Zeile 172).
- [scripts/reconstruction/sem_interactive.py:173](../../scripts/reconstruction/sem_interactive.py#L173) — `def apply_profile(self, reload):` (bis Zeile 202).
- [scripts/reconstruction/sem_interactive.py:203](../../scripts/reconstruction/sem_interactive.py#L203) — `def say(self, msg):` (bis Zeile 205).
- [scripts/reconstruction/sem_interactive.py:206](../../scripts/reconstruction/sem_interactive.py#L206) — `def poll(self):` (bis Zeile 229).
- [scripts/reconstruction/sem_interactive.py:230](../../scripts/reconstruction/sem_interactive.py#L230) — `def buttons(self):` (bis Zeile 236).
- [scripts/reconstruction/sem_interactive.py:238](../../scripts/reconstruction/sem_interactive.py#L238) — `def open_image(self):` (bis Zeile 271).
- [scripts/reconstruction/sem_interactive.py:272](../../scripts/reconstruction/sem_interactive.py#L272) — `def reconstruct(self):` (bis Zeile 287).
- [scripts/reconstruction/sem_interactive.py:279](../../scripts/reconstruction/sem_interactive.py#L279) — `def work():` (bis Zeile 285).
- [scripts/reconstruction/sem_interactive.py:288](../../scripts/reconstruction/sem_interactive.py#L288) — `def open_result(self):` (bis Zeile 316).
- [scripts/reconstruction/sem_interactive.py:317](../../scripts/reconstruction/sem_interactive.py#L317) — `def load_rec(self, folder):` (bis Zeile 333).
- [scripts/reconstruction/sem_interactive.py:335](../../scripts/reconstruction/sem_interactive.py#L335) — `def schedule(self):` (bis Zeile 339).
- [scripts/reconstruction/sem_interactive.py:340](../../scripts/reconstruction/sem_interactive.py#L340) — `def factor(self):` (bis Zeile 345).
- [scripts/reconstruction/sem_interactive.py:346](../../scripts/reconstruction/sem_interactive.py#L346) — `def set_dvis(self):` (bis Zeile 355).
- [scripts/reconstruction/sem_interactive.py:356](../../scripts/reconstruction/sem_interactive.py#L356) — `def clear_dvis(self):` (bis Zeile 360).
- [scripts/reconstruction/sem_interactive.py:361](../../scripts/reconstruction/sem_interactive.py#L361) — `def crossings_ci(self):` (bis Zeile 369).
- [scripts/reconstruction/sem_interactive.py:370](../../scripts/reconstruction/sem_interactive.py#L370) — `def update_model(self):` (bis Zeile 394).
- [scripts/reconstruction/sem_interactive.py:395](../../scripts/reconstruction/sem_interactive.py#L395) — `def redraw(self):` (bis Zeile 399).
- [scripts/reconstruction/sem_interactive.py:400](../../scripts/reconstruction/sem_interactive.py#L400) — `def draw_image(self):` (bis Zeile 416).
- [scripts/reconstruction/sem_interactive.py:417](../../scripts/reconstruction/sem_interactive.py#L417) — `def draw_3d(self):` (bis Zeile 435).
- [scripts/reconstruction/sem_interactive.py:436](../../scripts/reconstruction/sem_interactive.py#L436) — `def draw_lengths(self):` (bis Zeile 451).
- [scripts/reconstruction/sem_interactive.py:453](../../scripts/reconstruction/sem_interactive.py#L453) — `def settings(self):` (bis Zeile 457).
- [scripts/reconstruction/sem_interactive.py:458](../../scripts/reconstruction/sem_interactive.py#L458) — `def run_pores(self):` (bis Zeile 482).
- [scripts/reconstruction/sem_interactive.py:472](../../scripts/reconstruction/sem_interactive.py#L472) — `def work():` (bis Zeile 480).
- [scripts/reconstruction/sem_interactive.py:483](../../scripts/reconstruction/sem_interactive.py#L483) — `def show_pores(self, r):` (bis Zeile 508).
- [scripts/reconstruction/sem_interactive.py:509](../../scripts/reconstruction/sem_interactive.py#L509) — `def open_3d(self):` (bis Zeile 527).
- [scripts/reconstruction/sem_interactive.py:528](../../scripts/reconstruction/sem_interactive.py#L528) — `def save(self):` (bis Zeile 542).
- [scripts/reconstruction/sem_interactive.py:543](../../scripts/reconstruction/sem_interactive.py#L543) — `def main():` (bis Zeile 554).

Importe (deklarierte, Verwendung nicht garantiert):

- [scripts/reconstruction/sem_interactive.py:18](../../scripts/reconstruction/sem_interactive.py#L18) `from __future__ import annotations`
- [scripts/reconstruction/sem_interactive.py:20](../../scripts/reconstruction/sem_interactive.py#L20) `import json`
- [scripts/reconstruction/sem_interactive.py:21](../../scripts/reconstruction/sem_interactive.py#L21) `import queue`
- [scripts/reconstruction/sem_interactive.py:22](../../scripts/reconstruction/sem_interactive.py#L22) `import sys`
- [scripts/reconstruction/sem_interactive.py:23](../../scripts/reconstruction/sem_interactive.py#L23) `import threading`
- [scripts/reconstruction/sem_interactive.py:24](../../scripts/reconstruction/sem_interactive.py#L24) `import time`
- [scripts/reconstruction/sem_interactive.py:25](../../scripts/reconstruction/sem_interactive.py#L25) `import tkinter as tk`
- [scripts/reconstruction/sem_interactive.py:26](../../scripts/reconstruction/sem_interactive.py#L26) `import traceback`
- [scripts/reconstruction/sem_interactive.py:27](../../scripts/reconstruction/sem_interactive.py#L27) `from pathlib import Path`
- [scripts/reconstruction/sem_interactive.py:28](../../scripts/reconstruction/sem_interactive.py#L28) `from tkinter import filedialog, messagebox, simpledialog, ttk`
- [scripts/reconstruction/sem_interactive.py:30](../../scripts/reconstruction/sem_interactive.py#L30) `import numpy as np`
- [scripts/reconstruction/sem_interactive.py:31](../../scripts/reconstruction/sem_interactive.py#L31) `from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg`
- [scripts/reconstruction/sem_interactive.py:32](../../scripts/reconstruction/sem_interactive.py#L32) `from matplotlib.collections import LineCollection`
- [scripts/reconstruction/sem_interactive.py:33](../../scripts/reconstruction/sem_interactive.py#L33) `from matplotlib.figure import Figure`
- [scripts/reconstruction/sem_interactive.py:34](../../scripts/reconstruction/sem_interactive.py#L34) `from mpl_toolkits.mplot3d.art3d import Line3DCollection`
- [scripts/reconstruction/sem_interactive.py:37](../../scripts/reconstruction/sem_interactive.py#L37) `from hydrosim import config as C  # noqa: E402`
- [scripts/reconstruction/sem_interactive.py:38](../../scripts/reconstruction/sem_interactive.py#L38) `from hydrosim.recon import interactive as IA  # noqa: E402`
- [scripts/reconstruction/sem_interactive.py:242](../../scripts/reconstruction/sem_interactive.py#L242) `from hydrosim.recon import pipeline`
- [scripts/reconstruction/sem_interactive.py:305](../../scripts/reconstruction/sem_interactive.py#L305) `from hydrosim.recon import pipeline`
- [scripts/reconstruction/sem_interactive.py:510](../../scripts/reconstruction/sem_interactive.py#L510) `import pyvista as pv`
- [scripts/reconstruction/sem_interactive.py:534](../../scripts/reconstruction/sem_interactive.py#L534) `import pandas as pd`
- [scripts/reconstruction/sem_interactive.py:545](../../scripts/reconstruction/sem_interactive.py#L545) `import ctypes`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`image`, `length`, `CPT`, `Lyo`, `size`, `file`, `sem_interactive.py`, `sys.path.insert`, `str`, `Path`, `resolve`, `slider`, `segments`, `np.stack`, `return`, `np.concatenate`, `else`, `np.zeros`, `len`, `__init__`, `root.title`, `queue.Queue`, `ttk.Frame`, `top.pack`, `ttk.Button`, `pack`, `ttk.Label`, `tk.StringVar`, `ttk.Combobox`, `list`, `cb.pack`, `cb.bind`, `self.apply_profile`, `self.b_recon.pack`, `self.status.pack`, `body.pack`, `left.pack`, `left.pack_propagate`, `self.slider`, `ttk.Separator`, `teilen`, `self.l_fib.pack`, `Skalierung`, `tk.DoubleVar`, `tk.Scale`, `self.schedule`, `row.pack`, `ttk.Entry`, `self.l_dunit.pack`, `self.l_z.pack`, `fein`, `grob`, `self.b_pores.pack`, `Fenster`, `self.b_3d.pack`, `self.b_save.pack`, `self.l_pores.pack`, `right.pack`, `ttk.Notebook`, `nb.pack`, `nb.add`, `Figure`, `FigureCanvasTkAgg`, `cv.get_tk_widget`, `add_subplot`, `ttk.Treeview`, `self.tree.column`, `self.tree.pack`, `tk.Text`, `self.log.pack`, `root.after`, `lab.pack`, `sc.pack`, `h.pack`, `P`, `self.v_prof.get`, `val_nm`, `get`, `apply_profile`, `self.sl.items`, `sc.configure`, `var.set`, `lab.configure`, `configure`, `Fibrillen`, `self.v_z.set`, `self.v_dset.set`, `self.l_dunit.configure`, `zip`, `self.tree.heading`, `in`, `self.tree.delete`, `self.tree.get_children`, `if`, `exists`, `self.load_rec`, `self.status.configure`, `self.redraw`, `self.buttons`, `say`, `self.q.put`, `poll`, `self.q.get_nowait`, `self.log.configure`, `self.log.insert`, `time.strftime`, `self.log.see`, `self.show_pores`, `messagebox.showerror`, `val.splitlines`, `self.root.after`, `buttons`, `b.configure`, `self.b_save.configure`, `self.b_recon.configure`, `open_image`, `filedialog.askopenfilename`, `Bild`, `pipeline.load_image`, `simpledialog.askfloat`, `Kalibrierung`, `self.say`, `self.v_prof.set`, `Helligkeitsgesetz`, `Bildern`, `m`, `reconstruct`, `uft`, `work`, `IA.reconstruct`, `traceback.format_exc`, `threading.Thread`, `start`, `open_result`, `filedialog.askdirectory`, `Rekonstruktion`, `not`, `and`, `json.loads`, `read_text`, `s.get`, `f.exists`, `messagebox.askyesno`, `prof.read_text`, `prof.exists`, `gefunden`, `load_rec`, `IA.Recon.load`, `next`, `PROFILES.items`, `abs`, `float`, `self.update_model`, `schedule`, `self.root.after_cancel`, `factor`, `crossings`, `self.v_z.get`, `IA.depth_factor`, `self.val_nm`, `set_dvis`, `self.v_dset.get`, `replace`, `clear_dvis`, `crossings_ci`, `d`, `update_model`, `IA.fibrils`, `self.factor`, `IA.polylines`, `self.l_fib.configure`, `np.median`, `np.percentile`, `self.lengths.max`, `self.crossings_ci`, `self.l_z.configure`, `redraw`, `self.draw_image`, `self.draw_3d`, `self.draw_lengths`, `draw_image`, `fig.clear`, `fig.add_axes`, `ax.imshow`, `LineCollection`, `ax.add_collection`, `ax.set_xlim`, `ax.set_ylim`, `fig.colorbar`, `Tiefe`, `ax.set_axis_off`, `draw_idle`, `draw_3d`, `ax.clear`, `ax.add_collection3d`, `Line3DCollection`, `max`, `dep.max`, `ax.set_zlim`, `ax.set_box_aspect`, `ax.set_xlabel`, `x`, `ax.set_ylabel`, `y`, `ax.set_zlabel`, `draw_lengths`, `fig.add_subplot`, `np.linspace`, `allL.max`, `ax.hist`, `ax.axvline`, `ax.legend`, `settings`, `run_pores`, `Auswertefenster`, `self.settings`, `self.v_h.get`, `startswith`, `time.time`, `IA.pores`, `r.update`, `show_pores`, `self.runs.append`, `self.tree.insert`, `g`, `self.l_pores.configure`, `Poren`, `np.asarray`, `ax.plot`, `np.diff`, `Porendurchmesser`, `open_3d`, `pts.append`, `cells.append`, `np.arange`, `dep.append`, `pv.PolyData`, `np.vstack`, `pv.Plotter`, `pl.add_mesh`, `poly.tube`, `pl.show_grid`, `offen`, `pl.show`, `save`, `d.mkdir`, `pd.DataFrame`, `to_csv`, `write_text`, `json.dumps`, `savefig`, `main`, `ctypes.windll.shcore.SetProcessDpiAwareness`, `tk.Tk`, `root.geometry`, `App`, `root.mainloop`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [scripts/reconstruction/sem_interactive.py:2](../../scripts/reconstruction/sem_interactive.py#L2) `Interactive tool for one SEM image (user, 2026-10-26): open an image and reconstruct it in 3D (the method of`
- [scripts/reconstruction/sem_interactive.py:3](../../scripts/reconstruction/sem_interactive.py#L3) `sem_rod_batch.py, cached), or open a finished reconstruction; then with sliders fibril thickness, fibril length`
- [scripts/reconstruction/sem_interactive.py:36](../../scripts/reconstruction/sem_interactive.py#L36) `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- [scripts/reconstruction/sem_interactive.py:127](../../scripts/reconstruction/sem_interactive.py#L127) `self.b_save = ttk.Button(left, text="Speichern", command=self.save, state="disabled")`
- [scripts/reconstruction/sem_interactive.py:296](../../scripts/reconstruction/sem_interactive.py#L296) `s = json.loads((p / "summary.json").read_text(encoding="utf-8"))`
- [scripts/reconstruction/sem_interactive.py:307](../../scripts/reconstruction/sem_interactive.py#L307) `px = json.loads(prof.read_text(encoding="utf-8")).get("pixel_nm_real") if prof.exists() else None`
- [scripts/reconstruction/sem_interactive.py:318](../../scripts/reconstruction/sem_interactive.py#L318) `rec = IA.Recon.load(folder)`
- [scripts/reconstruction/sem_interactive.py:528](../../scripts/reconstruction/sem_interactive.py#L528) `def save(self):`
- [scripts/reconstruction/sem_interactive.py:530](../../scripts/reconstruction/sem_interactive.py#L530) `d.mkdir(parents=True, exist_ok=True)`
- [scripts/reconstruction/sem_interactive.py:535](../../scripts/reconstruction/sem_interactive.py#L535) `pd.DataFrame(rows).to_csv(d / f"pore_runs_{stamp}.csv", sep=";", index=False)`
- [scripts/reconstruction/sem_interactive.py:536](../../scripts/reconstruction/sem_interactive.py#L536) `(d / f"pore_runs_{stamp}.json").write_text(json.dumps({"image": self.name, "profile": self.v_prof.get(),`

## scripts/reconstruction/sem_joint_bse_se.py

- Modul: `scripts.reconstruction.sem_joint_bse_se`; 191 Textzeilen.
- Ziel: `scripts/reconstruction/run.py`.
- Einstieg: `if __name__ == "__main__"` vorhanden.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel bis hoch; echte Ablaufsteuerung übernehmen, globale Zustände, Varianten, Cachepfade und Prozessisolation erhalten. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Joint BSE + SE depth reconstruction (user, 2026-10-15): the T1 (BSE) and T2 (SE) images of the same scan share the
depth of every fibril (hydrosim/recon/joint.py). Starts from the BSE-only reconstruction of the batch (centre lines,
kept rods, knots, widths, renderer); SE renderer, background and noise model are new; q = SE / BSE visible-depth ratio
is fitted. Compared: depths (joint vs BSE only), width-depth coupling, how well the SE image is explained by the
BSE-only depths vs the joint depths, and the depth scale from the X crossings (same rule as the pipeline).
All pairs of RECON_JOINT_PAIRS (and RECON_JOINT_PAIRS_SWAPPED, roles swapped) on the central RECON_JOINT_CROP of the images (user, 2026-10-15: subset to save time;
the first whole-image fit of 013/014 is in RECON_JOINT_OUT/<pair> without the _crop suffix).
Output RECON_JOINT_OUT/<pair>_crop. Runs from the file; measured images are only read.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [scripts/reconstruction/sem_joint_bse_se.py:38](../../scripts/reconstruction/sem_joint_bse_se.py#L38) — `def find_raw(name):` (bis Zeile 44).
- [scripts/reconstruction/sem_joint_bse_se.py:45](../../scripts/reconstruction/sem_joint_bse_se.py#L45) — `def depth_scale(rods, knots, z_lines, D_fit):` (bis Zeile 57).
- [scripts/reconstruction/sem_joint_bse_se.py:58](../../scripts/reconstruction/sem_joint_bse_se.py#L58) — `def crop_window(shape, crop):` (bis Zeile 65).
- [scripts/reconstruction/sem_joint_bse_se.py:66](../../scripts/reconstruction/sem_joint_bse_se.py#L66) — `def crop_rods(rods, ref, window, shape):` (bis Zeile 90).
- [scripts/reconstruction/sem_joint_bse_se.py:91](../../scripts/reconstruction/sem_joint_bse_se.py#L91) — `def run_pair(bse, se, crop=None, swapped=False):` (bis Zeile 178).
- [scripts/reconstruction/sem_joint_bse_se.py:179](../../scripts/reconstruction/sem_joint_bse_se.py#L179) — `def main():` (bis Zeile 188).

Importe (deklarierte, Verwendung nicht garantiert):

- [scripts/reconstruction/sem_joint_bse_se.py:15](../../scripts/reconstruction/sem_joint_bse_se.py#L15) `from __future__ import annotations`
- [scripts/reconstruction/sem_joint_bse_se.py:17](../../scripts/reconstruction/sem_joint_bse_se.py#L17) `import glob`
- [scripts/reconstruction/sem_joint_bse_se.py:18](../../scripts/reconstruction/sem_joint_bse_se.py#L18) `import json`
- [scripts/reconstruction/sem_joint_bse_se.py:19](../../scripts/reconstruction/sem_joint_bse_se.py#L19) `import pickle`
- [scripts/reconstruction/sem_joint_bse_se.py:20](../../scripts/reconstruction/sem_joint_bse_se.py#L20) `import sys`
- [scripts/reconstruction/sem_joint_bse_se.py:21](../../scripts/reconstruction/sem_joint_bse_se.py#L21) `import time`
- [scripts/reconstruction/sem_joint_bse_se.py:22](../../scripts/reconstruction/sem_joint_bse_se.py#L22) `import warnings`
- [scripts/reconstruction/sem_joint_bse_se.py:23](../../scripts/reconstruction/sem_joint_bse_se.py#L23) `from pathlib import Path`
- [scripts/reconstruction/sem_joint_bse_se.py:25](../../scripts/reconstruction/sem_joint_bse_se.py#L25) `import numpy as np`
- [scripts/reconstruction/sem_joint_bse_se.py:26](../../scripts/reconstruction/sem_joint_bse_se.py#L26) `import tifffile`
- [scripts/reconstruction/sem_joint_bse_se.py:27](../../scripts/reconstruction/sem_joint_bse_se.py#L27) `import torch`
- [scripts/reconstruction/sem_joint_bse_se.py:30](../../scripts/reconstruction/sem_joint_bse_se.py#L30) `from hydrosim import config as C  # noqa: E402`
- [scripts/reconstruction/sem_joint_bse_se.py:31](../../scripts/reconstruction/sem_joint_bse_se.py#L31) `import hydrosim.recon.backend_full as B`
- [scripts/reconstruction/sem_joint_bse_se.py:32](../../scripts/reconstruction/sem_joint_bse_se.py#L32) `import hydrosim.recon.initial_guess_full as IGF`
- [scripts/reconstruction/sem_joint_bse_se.py:46](../../scripts/reconstruction/sem_joint_bse_se.py#L46) `from hydrosim.recon import scale as SC`
- [scripts/reconstruction/sem_joint_bse_se.py:47](../../scripts/reconstruction/sem_joint_bse_se.py#L47) `from hydrosim.recon.pipeline import _wq`
- [scripts/reconstruction/sem_joint_bse_se.py:69](../../scripts/reconstruction/sem_joint_bse_se.py#L69) `from hydrosim.recon import data, joint as JT`
- [scripts/reconstruction/sem_joint_bse_se.py:95](../../scripts/reconstruction/sem_joint_bse_se.py#L95) `from hydrosim.reference import noise_model`
- [scripts/reconstruction/sem_joint_bse_se.py:96](../../scripts/reconstruction/sem_joint_bse_se.py#L96) `from hydrosim.recon import data, joint as JT, model as M, pipeline, renderer_sparse as SP`
- [scripts/reconstruction/sem_joint_bse_se.py:97](../../scripts/reconstruction/sem_joint_bse_se.py#L97) `from hydrosim.recon.renderer import Noise`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`reconstruction`, `T1`, `T2`, `fibril`, `batch`, `depths`, `crossings`, `RECON_JOINT_PAIRS`, `images`, `sem_joint_bse_se.py`, `sys.path.insert`, `str`, `Path`, `resolve`, `sys.stdout.reconfigure`, `warnings.filterwarnings`, `find_raw`, `glob.glob`, `FileNotFoundError`, `depth_scale`, `SC.x_crossings`, `np.array`, `abs`, `SC.fit`, `np.full`, `len`, `np.sqrt`, `np.concatenate`, `zip`, `_wq`, `int`, `crop_window`, `window`, `min`, `crop_rods`, `enumerate`, `np.cumsum`, `np.hypot`, `np.diff`, `lines.append`, `zs.append`, `np.interp`, `JT.clip_lines`, `data.build_rod`, `np.linspace`, `kn.append`, `np.linalg.lstsq`, `out.append`, `eta.append`, `np.zeros`, `max`, `print`, `run_pair`, `image`, `is`, `out.mkdir`, `time.time`, `pipeline.load_image`, `tifffile.imread`, `astype`, `pipeline.set_pixel_size`, `M.scale`, `pickle.load`, `open`, `Noise`, `float`, `np.median`, `noise_model`, `SP.SparseImage`, `torch.as_tensor`, `np.asarray`, `M.unconstrained`, `img_s.ravel`, `np.abs`, `if`, `any`, `np.percentile`, `IGF.start_values`, `T`, `JT.JointFit`, `knots_b.clone`, `bg_b0.clone`, `bg_s0.clone`, `eta_b.clone`, `gu_b.clone`, `gu_s.clone`, `torch.zeros_like`, `f0.optimise`, `f0.evaluate`, `f0.bg_b.clone`, `f0.bg_s.clone`, `f0.gu_b.clone`, `f0.gu_s.clone`, `fj.optimise`, `fj.evaluate`, `fj.knots.cpu`, `numpy`, `z.mean`, `fj.eta.cpu`, `np.corrcoef`, `M.natural`, `items`, `corr`, `in`, `tolist`, `write_text`, `json.dumps`, `pickle.dump`, `sim_b.cpu`, `sim_s.cpu`, `res.items`, `torch.cuda.empty_cache`, `main`, `exists`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [scripts/reconstruction/sem_joint_bse_se.py:7](../../scripts/reconstruction/sem_joint_bse_se.py#L7) `All pairs of RECON_JOINT_PAIRS (and RECON_JOINT_PAIRS_SWAPPED, roles swapped) on the central RECON_JOINT_CROP of the images (user, 2026-10-15: subset to save time;`
- [scripts/reconstruction/sem_joint_bse_se.py:29](../../scripts/reconstruction/sem_joint_bse_se.py#L29) `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- [scripts/reconstruction/sem_joint_bse_se.py:99](../../scripts/reconstruction/sem_joint_bse_se.py#L99) `out.mkdir(parents=True, exist_ok=True)`
- [scripts/reconstruction/sem_joint_bse_se.py:102](../../scripts/reconstruction/sem_joint_bse_se.py#L102) `img_s = tifffile.imread(find_raw(se)).astype(float)[:img_b.shape[0], :img_b.shape[1]]`
- [scripts/reconstruction/sem_joint_bse_se.py:107](../../scripts/reconstruction/sem_joint_bse_se.py#L107) `cl = pickle.load(open(bdir / "centrelines.pkl", "rb"))`
- [scripts/reconstruction/sem_joint_bse_se.py:108](../../scripts/reconstruction/sem_joint_bse_se.py#L108) `keep = pickle.load(open(bdir / "calibration.pkl", "rb"))["keep"]`
- [scripts/reconstruction/sem_joint_bse_se.py:109](../../scripts/reconstruction/sem_joint_bse_se.py#L109) `ref = pickle.load(open(bdir / "refit.pkl", "rb"))`
- [scripts/reconstruction/sem_joint_bse_se.py:110](../../scripts/reconstruction/sem_joint_bse_se.py#L110) `a, b = pickle.load(open(bdir / "noise.pkl", "rb"))`
- [scripts/reconstruction/sem_joint_bse_se.py:168](../../scripts/reconstruction/sem_joint_bse_se.py#L168) `(out / "joint_summary.json").write_text(json.dumps(res, indent=1, default=float), encoding="utf-8")`
- [scripts/reconstruction/sem_joint_bse_se.py:169](../../scripts/reconstruction/sem_joint_bse_se.py#L169) `pickle.dump({"knots_joint": kj, "eta_joint": eta_j, "knots_bse": knots_np, "eta_bse": eta_np, "z_mean_bse": zb_m,`
- [scripts/reconstruction/sem_joint_bse_se.py:172](../../scripts/reconstruction/sem_joint_bse_se.py#L172) `open(out / "joint_result.pkl", "wb"))`

## scripts/reconstruction/sem_rod_batch.py

- Modul: `scripts.reconstruction.sem_rod_batch`; 83 Textzeilen.
- Ziel: `scripts/reconstruction/run.py`.
- Einstieg: `if __name__ == "__main__"` vorhanden.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel bis hoch; echte Ablaufsteuerung übernehmen, globale Zustände, Varianten, Cachepfade und Prozessisolation erhalten. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Rod reconstruction on all CPT evaluation images (task docs/task_sem_rod_batch.md).

Runs from the file, no console arguments. Input RECON_BATCH_IN (read-only, TIFF files of the top
folder; the PNG and the folder "obsolete" are not used), output RECON_BATCH_OUT/<image>/ plus
summary.csv, summary.json and report.md in RECON_BATCH_OUT. Each image runs in its own process
(recon/pipeline.py, pixel parameters from nm); finished images are cached and skipped.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [scripts/reconstruction/sem_rod_batch.py:30](../../scripts/reconstruction/sem_rod_batch.py#L30) — `def log(msg):` (bis Zeile 37).
- [scripts/reconstruction/sem_rod_batch.py:38](../../scripts/reconstruction/sem_rod_batch.py#L38) — `def _worker(path):` (bis Zeile 53).
- [scripts/reconstruction/sem_rod_batch.py:44](../../scripts/reconstruction/sem_rod_batch.py#L44) — `def wlog(m):` (bis Zeile 46).
- [scripts/reconstruction/sem_rod_batch.py:54](../../scripts/reconstruction/sem_rod_batch.py#L54) — `def main():` (bis Zeile 80).

Importe (deklarierte, Verwendung nicht garantiert):

- [scripts/reconstruction/sem_rod_batch.py:13](../../scripts/reconstruction/sem_rod_batch.py#L13) `from __future__ import annotations`
- [scripts/reconstruction/sem_rod_batch.py:15](../../scripts/reconstruction/sem_rod_batch.py#L15) `import json`
- [scripts/reconstruction/sem_rod_batch.py:16](../../scripts/reconstruction/sem_rod_batch.py#L16) `import multiprocessing as mp`
- [scripts/reconstruction/sem_rod_batch.py:17](../../scripts/reconstruction/sem_rod_batch.py#L17) `import sys`
- [scripts/reconstruction/sem_rod_batch.py:18](../../scripts/reconstruction/sem_rod_batch.py#L18) `import time`
- [scripts/reconstruction/sem_rod_batch.py:19](../../scripts/reconstruction/sem_rod_batch.py#L19) `import traceback`
- [scripts/reconstruction/sem_rod_batch.py:20](../../scripts/reconstruction/sem_rod_batch.py#L20) `from concurrent.futures import ProcessPoolExecutor`
- [scripts/reconstruction/sem_rod_batch.py:21](../../scripts/reconstruction/sem_rod_batch.py#L21) `from pathlib import Path`
- [scripts/reconstruction/sem_rod_batch.py:25](../../scripts/reconstruction/sem_rod_batch.py#L25) `from hydrosim import config as C  # noqa: E402`
- [scripts/reconstruction/sem_rod_batch.py:40](../../scripts/reconstruction/sem_rod_batch.py#L40) `from hydrosim.recon import pipeline`
- [scripts/reconstruction/sem_rod_batch.py:76](../../scripts/reconstruction/sem_rod_batch.py#L76) `from hydrosim.recon import report_batch`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`images`, `RECON_BATCH_IN`, `process`, `sem_rod_batch.py`, `sys.path.insert`, `str`, `Path`, `resolve`, `log`, `time.strftime`, `print`, `LOG.append`, `C.RECON_BATCH_OUT.mkdir`, `write_text`, `join`, `_worker`, `sys.stdout.reconfigure`, `wlog`, `lines.append`, `pipeline.run_image`, `traceback.format_exc`, `main`, `sorted`, `C.RECON_BATCH_IN.glob`, `len`, `files.sort`, `mp.get_context`, `time.time`, `ProcessPoolExecutor`, `ex.submit`, `result`, `nm`, `float`, `splitlines`, `json.dumps`, `report_batch.write`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [scripts/reconstruction/sem_rod_batch.py:23](../../scripts/reconstruction/sem_rod_batch.py#L23) `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- [scripts/reconstruction/sem_rod_batch.py:34](../../scripts/reconstruction/sem_rod_batch.py#L34) `C.RECON_BATCH_OUT.mkdir(parents=True, exist_ok=True)`
- [scripts/reconstruction/sem_rod_batch.py:35](../../scripts/reconstruction/sem_rod_batch.py#L35) `(C.RECON_BATCH_OUT / "run_log.txt").write_text("\n".join(LOG) + "\n", encoding="utf-8")`
- [scripts/reconstruction/sem_rod_batch.py:75](../../scripts/reconstruction/sem_rod_batch.py#L75) `(C.RECON_BATCH_OUT / "summary.json").write_text(json.dumps(results, indent=1, default=float), encoding="utf-8")`

## scripts/reconstruction/sem_rod_calibration_iter1.py

- Modul: `scripts.reconstruction.sem_rod_calibration_iter1`; 313 Textzeilen.
- Ziel: `scripts/reconstruction/calibrate.py`.
- Einstieg: `if __name__ == "__main__"` vorhanden.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel bis hoch; echte Ablaufsteuerung übernehmen, globale Zustände, Varianten, Cachepfade und Prozessisolation erhalten. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
SEM rod renderer, iteration 1: calibration of the imaging model on segmented crops.
Task: docs/task_sem_rod_renderer_iteration1.md, decisions of the user in PLAN.md (A.1).

Runs from the file, no console arguments. All output goes to RECON_ITER1_OUT (never into the
repository); the input crops and the original image are only read. Every stage is cached
in RECON_ITER1_OUT/cache, delete a cache file to recompute that stage (first run 2026-10-12: RECON_OUT).

Stages
  1  data: crops 1-3 (training, all rods incl. border pieces), crop 4 (test), noise model
  2  shape comparison: cylinder cross-section (beta fixed, lam free) vs Gaussian stroke
  3  leave-one-crop-out cross-validation of the brightness laws "exp" and "lin"
  4  final calibration on crops 1-3 with the better law
  5  uncertainties: Laplace (Hessian), profile likelihoods (renderer, rod depths, depth scale)
  6  crop 4 with the renderer fixed: 4a (2 selected rods, rest masked), 4b (all rods)
  7  steric check of the depth scale at crossings
  8  figures, JSON per crop, report.md (recon/report.py), copy of the code
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [scripts/reconstruction/sem_rod_calibration_iter1.py:50](../../scripts/reconstruction/sem_rod_calibration_iter1.py#L50) — `def log(msg):` (bis Zeile 56).
- [scripts/reconstruction/sem_rod_calibration_iter1.py:57](../../scripts/reconstruction/sem_rod_calibration_iter1.py#L57) — `def done(msg):` (bis Zeile 60).
- [scripts/reconstruction/sem_rod_calibration_iter1.py:61](../../scripts/reconstruction/sem_rod_calibration_iter1.py#L61) — `def cached(name, fn):` (bis Zeile 73).
- [scripts/reconstruction/sem_rod_calibration_iter1.py:75](../../scripts/reconstruction/sem_rod_calibration_iter1.py#L75) — `def state(fit):` (bis Zeile 80).
- [scripts/reconstruction/sem_rod_calibration_iter1.py:81](../../scripts/reconstruction/sem_rod_calibration_iter1.py#L81) — `def rebuild(st, cts):` (bis Zeile 86).
- [scripts/reconstruction/sem_rod_calibration_iter1.py:87](../../scripts/reconstruction/sem_rod_calibration_iter1.py#L87) — `def crossings(fit):` (bis Zeile 108).
- [scripts/reconstruction/sem_rod_calibration_iter1.py:109](../../scripts/reconstruction/sem_rod_calibration_iter1.py#L109) — `def main():` (bis Zeile 281).
- [scripts/reconstruction/sem_rod_calibration_iter1.py:131](../../scripts/reconstruction/sem_rod_calibration_iter1.py#L131) — `def shape_comparison():` (bis Zeile 153).
- [scripts/reconstruction/sem_rod_calibration_iter1.py:161](../../scripts/reconstruction/sem_rod_calibration_iter1.py#L161) — `def run_cv(law=law):` (bis Zeile 168).
- [scripts/reconstruction/sem_rod_calibration_iter1.py:181](../../scripts/reconstruction/sem_rod_calibration_iter1.py#L181) — `def final():` (bis Zeile 183).
- [scripts/reconstruction/sem_rod_calibration_iter1.py:192](../../scripts/reconstruction/sem_rod_calibration_iter1.py#L192) — `def uncertainties():` (bis Zeile 211).
- [scripts/reconstruction/sem_rod_calibration_iter1.py:221](../../scripts/reconstruction/sem_rod_calibration_iter1.py#L221) — `def shift_check():` (bis Zeile 236).
- [scripts/reconstruction/sem_rod_calibration_iter1.py:244](../../scripts/reconstruction/sem_rod_calibration_iter1.py#L244) — `def crop4_stage(ct):` (bis Zeile 248).
- [scripts/reconstruction/sem_rod_calibration_iter1.py:282](../../scripts/reconstruction/sem_rod_calibration_iter1.py#L282) — `def profile_scale(fit, law, scale_tau=False):` (bis Zeile 310).

Importe (deklarierte, Verwendung nicht garantiert):

- [scripts/reconstruction/sem_rod_calibration_iter1.py:23](../../scripts/reconstruction/sem_rod_calibration_iter1.py#L23) `from __future__ import annotations`
- [scripts/reconstruction/sem_rod_calibration_iter1.py:25](../../scripts/reconstruction/sem_rod_calibration_iter1.py#L25) `import pickle`
- [scripts/reconstruction/sem_rod_calibration_iter1.py:26](../../scripts/reconstruction/sem_rod_calibration_iter1.py#L26) `import shutil`
- [scripts/reconstruction/sem_rod_calibration_iter1.py:27](../../scripts/reconstruction/sem_rod_calibration_iter1.py#L27) `import sys`
- [scripts/reconstruction/sem_rod_calibration_iter1.py:28](../../scripts/reconstruction/sem_rod_calibration_iter1.py#L28) `import time`
- [scripts/reconstruction/sem_rod_calibration_iter1.py:29](../../scripts/reconstruction/sem_rod_calibration_iter1.py#L29) `from pathlib import Path`
- [scripts/reconstruction/sem_rod_calibration_iter1.py:31](../../scripts/reconstruction/sem_rod_calibration_iter1.py#L31) `import numpy as np`
- [scripts/reconstruction/sem_rod_calibration_iter1.py:32](../../scripts/reconstruction/sem_rod_calibration_iter1.py#L32) `import torch`
- [scripts/reconstruction/sem_rod_calibration_iter1.py:36](../../scripts/reconstruction/sem_rod_calibration_iter1.py#L36) `from hydrosim import config as C  # noqa: E402`
- [scripts/reconstruction/sem_rod_calibration_iter1.py:39](../../scripts/reconstruction/sem_rod_calibration_iter1.py#L39) `from hydrosim.recon import data, model as M, optimize as OP, report as REP  # noqa: E402`
- [scripts/reconstruction/sem_rod_calibration_iter1.py:40](../../scripts/reconstruction/sem_rod_calibration_iter1.py#L40) `from hydrosim.recon.renderer import DEVICE, DT, CropTensors, Noise  # noqa: E402`
- [scripts/reconstruction/sem_rod_calibration_iter1.py:41](../../scripts/reconstruction/sem_rod_calibration_iter1.py#L41) `from hydrosim.reference import noise_model  # noqa: E402`
- [scripts/reconstruction/sem_rod_calibration_iter1.py:42](../../scripts/reconstruction/sem_rod_calibration_iter1.py#L42) `import hydrosim.recon.uncertainty as UNC`
- [scripts/reconstruction/sem_rod_calibration_iter1.py:289](../../scripts/reconstruction/sem_rod_calibration_iter1.py#L289) `import hydrosim.recon.renderer as RDM`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`PLAN.md`, `RECON_ITER1_OUT`, `stage`, `section`, `Laplace`, `likelihoods`, `report.md`, `sem_rod_calibration_iter1.py`, `sys.path.insert`, `str`, `Path`, `resolve`, `sys.stdout.reconfigure`, `log`, `time.strftime`, `print`, `LOG.append`, `write_text`, `join`, `done`, `cached`, `path.exists`, `open`, `pickle.load`, `time.time`, `fn`, `pickle.dump`, `fit`, `state`, `fit.gu.cpu`, `numpy`, `s.knots.cpu`, `float`, `rebuild`, `M.Scene`, `torch.as_tensor`, `torch.tensor`, `zip`, `OP.Fit`, `crossings`, `crossing`, `range`, `len`, `np.abs`, `int`, `np.argmin`, `np.isfinite`, `out.append`, `abs`, `main`, `OUT.mkdir`, `CACHE.mkdir`, `data.original_image`, `Noise`, `noise_model`, `original.astype`, `data.load_crop`, `CropTensors`, `data.select_isolated_rods`, `list`, `crops.items`, `I`, `REP.fig_segmentation`, `Ausschnitte`, `shape_comparison`, `OP.calibrate`, `f.evaluate`, `rows.append`, `stroke`, `OP.natural_numpy`, `in`, `g.update`, `M.unconstrained`, `s.clone`, `np.ones`, `fc.optimise`, `fc.z_step`, `fc.joint_step`, `fc.evaluate`, `round`, `items`, `Zylinder`, `run_cv`, `OP.cross_validate`, `folds.items`, `h.items`, `np.mean`, `min`, `np.median`, `final`, `fit.evaluate`, `Kalibrierung`, `uncertainties`, `UNC.laplace`, `UNC.global_uncertainty`, `max`, `np.linspace`, `UNC.profile_global`, `enumerate`, `UNC.profile_rod_offset`, `profile_scale`, `Hessian`, `shift_check`, `UNC.z_lines`, `torch.zeros`, `fs.z_step`, `fs.joint_step`, `fs.evaluate`, `crop4_stage`, `OP.fit_test`, `UNC.renderer_draws`, `ft.evaluate`, `M.scale`, `REP.write_all`, `code.mkdir`, `src.is_dir`, `shutil.copytree`, `shutil.ignore_patterns`, `shutil.copy2`, `scale`, `order`, `getattr`, `fit.gu.clone`, `setattr`, `gu0.clone`, `torch.no_grad`, `index`, `np.log`, `fit.joint_step`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [scripts/reconstruction/sem_rod_calibration_iter1.py:34](../../scripts/reconstruction/sem_rod_calibration_iter1.py#L34) `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- [scripts/reconstruction/sem_rod_calibration_iter1.py:54](../../scripts/reconstruction/sem_rod_calibration_iter1.py#L54) `(OUT / "run_log.txt").write_text("\n".join(LOG) + "\n", encoding="utf-8")`
- [scripts/reconstruction/sem_rod_calibration_iter1.py:64](../../scripts/reconstruction/sem_rod_calibration_iter1.py#L64) `with open(path, "rb") as fh:`
- [scripts/reconstruction/sem_rod_calibration_iter1.py:65](../../scripts/reconstruction/sem_rod_calibration_iter1.py#L65) `return pickle.load(fh)`
- [scripts/reconstruction/sem_rod_calibration_iter1.py:68](../../scripts/reconstruction/sem_rod_calibration_iter1.py#L68) `with open(path, "wb") as fh:`
- [scripts/reconstruction/sem_rod_calibration_iter1.py:69](../../scripts/reconstruction/sem_rod_calibration_iter1.py#L69) `pickle.dump(res, fh)`
- [scripts/reconstruction/sem_rod_calibration_iter1.py:110](../../scripts/reconstruction/sem_rod_calibration_iter1.py#L110) `OUT.mkdir(parents=True, exist_ok=True)`
- [scripts/reconstruction/sem_rod_calibration_iter1.py:111](../../scripts/reconstruction/sem_rod_calibration_iter1.py#L111) `CACHE.mkdir(exist_ok=True)`
- [scripts/reconstruction/sem_rod_calibration_iter1.py:271](../../scripts/reconstruction/sem_rod_calibration_iter1.py#L271) `code.mkdir(exist_ok=True)`
- [scripts/reconstruction/sem_rod_calibration_iter1.py:294](../../scripts/reconstruction/sem_rod_calibration_iter1.py#L294) `setattr(C, attr, base * c)`
- [scripts/reconstruction/sem_rod_calibration_iter1.py:305](../../scripts/reconstruction/sem_rod_calibration_iter1.py#L305) `setattr(C, attr, base)`

## scripts/reconstruction/sem_rod_full_image.py

- Modul: `scripts.reconstruction.sem_rod_full_image`; 191 Textzeilen.
- Ziel: `scripts/reconstruction/run.py`.
- Einstieg: `if __name__ == "__main__"` vorhanden.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel bis hoch; echte Ablaufsteuerung übernehmen, globale Zustände, Varianten, Cachepfade und Prozessisolation erhalten. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
SEM rod renderer on the whole image 20mg_50nm_500kx_013 (task docs/task_sem_rod_full_image.md).

Runs from the file, no console arguments. The renderer of iteration 1 is held fixed (law
RECON_FULL_LAW, A0, sigma0, k from <RECON_OUT>/cache/final_<law>.pkl); free are the depth
profiles z(s) of all automatically found rods and a smooth background field. Output only to
RECON_FULL_OUT, stages cached in RECON_FULL_OUT/cache (delete a file to recompute it).

Stages
  1  centre lines (recon/centerlines.py), comparison with the manual polylines of crops 1-4
  2  sparse image and start values (recon/renderer_sparse.py)
  3  fit of z and background (L-BFGS on the GPU)
  4  uncertainties: block Hessian per rod (reduced chi2), refits for renderer draws
  5  comparison with iteration 1 on the manually segmented rods
  6  figures, rods.json / rods.csv, report.md (recon/report_full.py)
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [scripts/reconstruction/sem_rod_full_image.py:50](../../scripts/reconstruction/sem_rod_full_image.py#L50) — `def log(msg):` (bis Zeile 56).
- [scripts/reconstruction/sem_rod_full_image.py:57](../../scripts/reconstruction/sem_rod_full_image.py#L57) — `def done(msg):` (bis Zeile 60).
- [scripts/reconstruction/sem_rod_full_image.py:61](../../scripts/reconstruction/sem_rod_full_image.py#L61) — `def cached(name, fn):` (bis Zeile 73).
- [scripts/reconstruction/sem_rod_full_image.py:74](../../scripts/reconstruction/sem_rod_full_image.py#L74) — `def iteration1():` (bis Zeile 82).
- [scripts/reconstruction/sem_rod_full_image.py:83](../../scripts/reconstruction/sem_rod_full_image.py#L83) — `def build_rods(lines, shape):` (bis Zeile 87).
- [scripts/reconstruction/sem_rod_full_image.py:88](../../scripts/reconstruction/sem_rod_full_image.py#L88) — `def g_tensor(law, gu):` (bis Zeile 91).
- [scripts/reconstruction/sem_rod_full_image.py:92](../../scripts/reconstruction/sem_rod_full_image.py#L92) — `def main():` (bis Zeile 188).
- [scripts/reconstruction/sem_rod_full_image.py:102](../../scripts/reconstruction/sem_rod_full_image.py#L102) — `def centre_lines():` (bis Zeile 110).
- [scripts/reconstruction/sem_rod_full_image.py:127](../../scripts/reconstruction/sem_rod_full_image.py#L127) — `def fit_stage():` (bis Zeile 133).
- [scripts/reconstruction/sem_rod_full_image.py:141](../../scripts/reconstruction/sem_rod_full_image.py#L141) — `def unc_stage():` (bis Zeile 152).
- [scripts/reconstruction/sem_rod_full_image.py:159](../../scripts/reconstruction/sem_rod_full_image.py#L159) — `def tiled_stage():` (bis Zeile 171).

Importe (deklarierte, Verwendung nicht garantiert):

- [scripts/reconstruction/sem_rod_full_image.py:21](../../scripts/reconstruction/sem_rod_full_image.py#L21) `from __future__ import annotations`
- [scripts/reconstruction/sem_rod_full_image.py:23](../../scripts/reconstruction/sem_rod_full_image.py#L23) `import pickle`
- [scripts/reconstruction/sem_rod_full_image.py:24](../../scripts/reconstruction/sem_rod_full_image.py#L24) `import sys`
- [scripts/reconstruction/sem_rod_full_image.py:25](../../scripts/reconstruction/sem_rod_full_image.py#L25) `import time`
- [scripts/reconstruction/sem_rod_full_image.py:26](../../scripts/reconstruction/sem_rod_full_image.py#L26) `from pathlib import Path`
- [scripts/reconstruction/sem_rod_full_image.py:28](../../scripts/reconstruction/sem_rod_full_image.py#L28) `import numpy as np`
- [scripts/reconstruction/sem_rod_full_image.py:29](../../scripts/reconstruction/sem_rod_full_image.py#L29) `import torch`
- [scripts/reconstruction/sem_rod_full_image.py:33](../../scripts/reconstruction/sem_rod_full_image.py#L33) `from hydrosim import config as C  # noqa: E402`
- [scripts/reconstruction/sem_rod_full_image.py:37](../../scripts/reconstruction/sem_rod_full_image.py#L37) `from hydrosim.recon import centerlines as CL, data, model as M, renderer_sparse as SP, tiles as TL  # noqa: E402`
- [scripts/reconstruction/sem_rod_full_image.py:38](../../scripts/reconstruction/sem_rod_full_image.py#L38) `from hydrosim.recon import report_full as REP  # noqa: E402`
- [scripts/reconstruction/sem_rod_full_image.py:39](../../scripts/reconstruction/sem_rod_full_image.py#L39) `from hydrosim.recon.renderer import Noise  # noqa: E402`
- [scripts/reconstruction/sem_rod_full_image.py:40](../../scripts/reconstruction/sem_rod_full_image.py#L40) `import hydrosim.recon.backend_full as B`
- [scripts/reconstruction/sem_rod_full_image.py:41](../../scripts/reconstruction/sem_rod_full_image.py#L41) `import hydrosim.recon.initial_guess_full as IGF`
- [scripts/reconstruction/sem_rod_full_image.py:42](../../scripts/reconstruction/sem_rod_full_image.py#L42) `import hydrosim.recon.z_placement as ZP`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`fixed`, `z`, `cache`, `lines`, `values`, `background`, `rod`, `report.md`, `sem_rod_full_image.py`, `sys.path.insert`, `str`, `Path`, `resolve`, `sys.stdout.reconfigure`, `draws`, `log`, `time.strftime`, `print`, `LOG.append`, `write_text`, `join`, `done`, `cached`, `path.exists`, `open`, `pickle.load`, `time.time`, `fn`, `pickle.dump`, `iteration1`, `load`, `np.asarray`, `Noise`, `build_rods`, `data.build_rod`, `enumerate`, `g_tensor`, `v.to`, `M.natural`, `torch.as_tensor`, `items`, `main`, `OUT.mkdir`, `CACHE.mkdir`, `float`, `g_nat.items`, `data.original_image`, `astype`, `centre_lines`, `CL.extract`, `in`, `data.read_polylines`, `data.crop_files`, `manual.append`, `CL.compare_to_manual`, `np.array`, `np.sum`, `np.hypot`, `np.diff`, `sum`, `REP.fig_centrelines`, `len`, `bchen`, `np.median`, `lens.sum`, `Mittellinien`, `SP.SparseImage`, `si.pair_a.numel`, `fit_stage`, `IGF.start_values`, `ZP.FullFit`, `f.evaluate`, `f.optimise`, `f.knots.cpu`, `numpy`, `f.bg.cpu`, `fit.evaluate`, `unc_stage`, `ZP.colour_groups`, `ZP.block_covariance`, `np.random.default_rng`, `np.linalg.cholesky`, `np.eye`, `range`, `rng.normal`, `fit.knots.clone`, `fit.bg.clone`, `fd.optimise`, `draws.append`, `fd.knots.cpu`, `fit`, `tiled_stage`, `TL.tiled_fit`, `knots0.cpu`, `si.bg_field`, `cpu`, `ft.evaluate`, `ft.optimise`, `ft.knots.cpu`, `ft.bg.cpu`, `M.scale`, `np.minimum`, `mean`, `next`, `l.split`, `split`, `any`, `s`, `poliert`, `np.abs`, `np.percentile`, `REP.write_all`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [scripts/reconstruction/sem_rod_full_image.py:31](../../scripts/reconstruction/sem_rod_full_image.py#L31) `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- [scripts/reconstruction/sem_rod_full_image.py:54](../../scripts/reconstruction/sem_rod_full_image.py#L54) `(OUT / "run_log.txt").write_text("\n".join(LOG) + "\n", encoding="utf-8")`
- [scripts/reconstruction/sem_rod_full_image.py:64](../../scripts/reconstruction/sem_rod_full_image.py#L64) `with open(path, "rb") as fh:`
- [scripts/reconstruction/sem_rod_full_image.py:65](../../scripts/reconstruction/sem_rod_full_image.py#L65) `return pickle.load(fh)`
- [scripts/reconstruction/sem_rod_full_image.py:68](../../scripts/reconstruction/sem_rod_full_image.py#L68) `with open(path, "wb") as fh:`
- [scripts/reconstruction/sem_rod_full_image.py:69](../../scripts/reconstruction/sem_rod_full_image.py#L69) `pickle.dump(res, fh)`
- [scripts/reconstruction/sem_rod_full_image.py:76](../../scripts/reconstruction/sem_rod_full_image.py#L76) `load = lambda n: pickle.load(open(C.RECON_OUT / "cache" / f"{n}.pkl", "rb"))`
- [scripts/reconstruction/sem_rod_full_image.py:78](../../scripts/reconstruction/sem_rod_full_image.py#L78) `fin = load(f"final_{law}")`
- [scripts/reconstruction/sem_rod_full_image.py:79](../../scripts/reconstruction/sem_rod_full_image.py#L79) `unc = load(f"uncertainty_{law}")`
- [scripts/reconstruction/sem_rod_full_image.py:80](../../scripts/reconstruction/sem_rod_full_image.py#L80) `return law, np.asarray(fin["state"]["gu"]), np.asarray(unc["cov_u"]), Noise(*load("noise"))`
- [scripts/reconstruction/sem_rod_full_image.py:93](../../scripts/reconstruction/sem_rod_full_image.py#L93) `OUT.mkdir(parents=True, exist_ok=True)`
- [scripts/reconstruction/sem_rod_full_image.py:94](../../scripts/reconstruction/sem_rod_full_image.py#L94) `CACHE.mkdir(exist_ok=True)`

## scripts/reconstruction/sem_rod_full_recalibration.py

- Modul: `scripts.reconstruction.sem_rod_full_recalibration`; 287 Textzeilen.
- Ziel: `scripts/reconstruction/calibrate.py`.
- Einstieg: `if __name__ == "__main__"` vorhanden.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel bis hoch; echte Ablaufsteuerung übernehmen, globale Zustände, Varianten, Cachepfade und Prozessisolation erhalten. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Whole image, step 2: renderer recalibrated on the whole image, model corrections, depth scale and
fibril thickness from the data, fibrils and persistence length.
Task and user answers: docs/task_sem_rod_full_image.md (answers of 2026-10-12).

Runs from the file, no console arguments. Starts from the cached results of
scripts/reconstruction/sem_rod_full_image.py (centre lines, fit with the renderer of iteration 1). Output only to
RECON_FULL_OUT / RECON_FULL_RECAL_DIR, stages cached there.

Stages
  1  prune: rods below the visible depth or not brighter than their background are dropped
  2  checkerboard cross-validation over the 24 tiles: renderer (A0, sigma0, k) + widths + z fitted on
     one colour, only widths + z on the other; test score vs the renderer of iteration 1
  3  final calibration on the whole image (renderer, per-rod widths, z, background, visibility limit),
     prune again, refit
  4  uncertainties: block Hessian per rod, refits with the two cross-validation renderers
  5  fibril thickness from the per-rod widths; depth scale D from the X crossings (scale.py)
  6  fibrils (fibrils.py) and persistence length in the estimated scale
  7  figures, JSON, report (recon/report_recal.py)
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [scripts/reconstruction/sem_rod_full_recalibration.py:53](../../scripts/reconstruction/sem_rod_full_recalibration.py#L53) — `def log(msg):` (bis Zeile 59).
- [scripts/reconstruction/sem_rod_full_recalibration.py:60](../../scripts/reconstruction/sem_rod_full_recalibration.py#L60) — `def done(msg):` (bis Zeile 63).
- [scripts/reconstruction/sem_rod_full_recalibration.py:64](../../scripts/reconstruction/sem_rod_full_recalibration.py#L64) — `def cached(name, fn):` (bis Zeile 76).
- [scripts/reconstruction/sem_rod_full_recalibration.py:77](../../scripts/reconstruction/sem_rod_full_recalibration.py#L77) — `def free_gpu():` (bis Zeile 82).
- [scripts/reconstruction/sem_rod_full_recalibration.py:83](../../scripts/reconstruction/sem_rod_full_recalibration.py#L83) — `def tile_colour(shape):` (bis Zeile 88).
- [scripts/reconstruction/sem_rod_full_recalibration.py:89](../../scripts/reconstruction/sem_rod_full_recalibration.py#L89) — `def rod_colour(rods, shape):` (bis Zeile 93).
- [scripts/reconstruction/sem_rod_full_recalibration.py:94](../../scripts/reconstruction/sem_rod_full_recalibration.py#L94) — `def mean_z(rods, knots):` (bis Zeile 97).
- [scripts/reconstruction/sem_rod_full_recalibration.py:98](../../scripts/reconstruction/sem_rod_full_recalibration.py#L98) — `def prune(rods, knots, bg_field, g_nat, noise, spec):` (bis Zeile 111).
- [scripts/reconstruction/sem_rod_full_recalibration.py:112](../../scripts/reconstruction/sem_rod_full_recalibration.py#L112) — `def main():` (bis Zeile 284).
- [scripts/reconstruction/sem_rod_full_recalibration.py:125](../../scripts/reconstruction/sem_rod_full_recalibration.py#L125) — `def prune0():` (bis Zeile 130).
- [scripts/reconstruction/sem_rod_full_recalibration.py:142](../../scripts/reconstruction/sem_rod_full_recalibration.py#L142) — `def make_fit(free, core, gu, fit_globals, knots, bg, eta=None):` (bis Zeile 148).
- [scripts/reconstruction/sem_rod_full_recalibration.py:154](../../scripts/reconstruction/sem_rod_full_recalibration.py#L154) — `def cv_stage(train=train, test=test):` (bis Zeile 170).
- [scripts/reconstruction/sem_rod_full_recalibration.py:178](../../scripts/reconstruction/sem_rod_full_recalibration.py#L178) — `def final_stage():` (bis Zeile 187).
- [scripts/reconstruction/sem_rod_full_recalibration.py:192](../../scripts/reconstruction/sem_rod_full_recalibration.py#L192) — `def refit_stage():` (bis Zeile 201).
- [scripts/reconstruction/sem_rod_full_recalibration.py:209](../../scripts/reconstruction/sem_rod_full_recalibration.py#L209) — `def unc_stage():` (bis Zeile 223).
- [scripts/reconstruction/sem_rod_full_recalibration.py:240](../../scripts/reconstruction/sem_rod_full_recalibration.py#L240) — `def scale_stage():` (bis Zeile 248).
- [scripts/reconstruction/sem_rod_full_recalibration.py:257](../../scripts/reconstruction/sem_rod_full_recalibration.py#L257) — `def fib_stage():` (bis Zeile 269).

Importe (deklarierte, Verwendung nicht garantiert):

- [scripts/reconstruction/sem_rod_full_recalibration.py:25](../../scripts/reconstruction/sem_rod_full_recalibration.py#L25) `from __future__ import annotations`
- [scripts/reconstruction/sem_rod_full_recalibration.py:27](../../scripts/reconstruction/sem_rod_full_recalibration.py#L27) `import gc`
- [scripts/reconstruction/sem_rod_full_recalibration.py:28](../../scripts/reconstruction/sem_rod_full_recalibration.py#L28) `import pickle`
- [scripts/reconstruction/sem_rod_full_recalibration.py:29](../../scripts/reconstruction/sem_rod_full_recalibration.py#L29) `import sys`
- [scripts/reconstruction/sem_rod_full_recalibration.py:30](../../scripts/reconstruction/sem_rod_full_recalibration.py#L30) `import time`
- [scripts/reconstruction/sem_rod_full_recalibration.py:31](../../scripts/reconstruction/sem_rod_full_recalibration.py#L31) `from pathlib import Path`
- [scripts/reconstruction/sem_rod_full_recalibration.py:33](../../scripts/reconstruction/sem_rod_full_recalibration.py#L33) `import numpy as np`
- [scripts/reconstruction/sem_rod_full_recalibration.py:34](../../scripts/reconstruction/sem_rod_full_recalibration.py#L34) `import torch`
- [scripts/reconstruction/sem_rod_full_recalibration.py:39](../../scripts/reconstruction/sem_rod_full_recalibration.py#L39) `from hydrosim import config as C  # noqa: E402`
- [scripts/reconstruction/sem_rod_full_recalibration.py:43](../../scripts/reconstruction/sem_rod_full_recalibration.py#L43) `from hydrosim.recon import data, fibrils as FB, model as M, scale as SC, renderer_sparse as SP, tiles as TL  # noqa: E402`
- [scripts/reconstruction/sem_rod_full_recalibration.py:44](../../scripts/reconstruction/sem_rod_full_recalibration.py#L44) `from scripts.reconstruction import sem_rod_full_image as BASE  # noqa: E402`
- [scripts/reconstruction/sem_rod_full_recalibration.py:45](../../scripts/reconstruction/sem_rod_full_recalibration.py#L45) `import hydrosim.recon.backend_full as B`
- [scripts/reconstruction/sem_rod_full_recalibration.py:46](../../scripts/reconstruction/sem_rod_full_recalibration.py#L46) `import hydrosim.recon.z_placement as ZP`
- [scripts/reconstruction/sem_rod_full_recalibration.py:279](../../scripts/reconstruction/sem_rod_full_recalibration.py#L279) `from hydrosim.recon import report_recal as REP`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`task_sem_rod_full_image.md`, `sem_rod_full_image.py`, `renderer`, `image`, `crossings`, `fibrils`, `report`, `sem_rod_full_recalibration.py`, `sys.path.insert`, `str`, `Path`, `resolve`, `sys.stdout.reconfigure`, `log`, `time.strftime`, `print`, `LOG.append`, `write_text`, `join`, `done`, `cached`, `path.exists`, `open`, `pickle.load`, `time.time`, `fn`, `pickle.dump`, `free_gpu`, `gc.collect`, `torch.cuda.is_available`, `torch.cuda.empty_cache`, `tile_colour`, `return`, `rod_colour`, `TL.assign`, `mean_z`, `np.array`, `mean`, `enumerate`, `prune`, `sd`, `M.scale`, `np.ones`, `len`, `float`, `min`, `max`, `int`, `round`, `np.exp`, `and`, `np.sqrt`, `noise.var`, `main`, `OUT.mkdir`, `CACHE.mkdir`, `BASE.iteration1`, `M.natural`, `torch.as_tensor`, `items`, `data.original_image`, `astype`, `BASE.build_rods`, `prune0`, `SP.SparseImage`, `si.bg_field`, `cpu`, `numpy`, `zip`, `sum`, `make_fit`, `ZP.FullFit`, `gu.clone`, `in`, `cv_stage`, `f.optimise`, `f.gu.detach`, `clone`, `gu_tr.cpu`, `f.evaluate`, `ft.optimise`, `ft.evaluate`, `final_stage`, `f.si.bg_field`, `f.knots.cpu`, `f.eta.cpu`, `f.gu.cpu`, `f.bg.cpu`, `refit_stage`, `c.items`, `bchen`, `g.items`, `g1.items`, `unc_stage`, `ZP.colour_groups`, `ZP.block_covariance`, `f.knots.clone`, `f.bg.clone`, `f.eta.clone`, `fd.optimise`, `draws.append`, `fd.knots.cpu`, `r.basis_line.mean`, `np.abs`, `Unsicherheiten`, `np.median`, `Renderer`, `rod`, `np.percentile`, `scale_stage`, `SC.x_crossings`, `abs`, `SC.fit`, `user`, `Breiten`, `fib_stage`, `FB.link`, `FB.fibril_geometry`, `np.sum`, `np.linalg.norm`, `np.diff`, `np.column_stack`, `FB.resample_3d`, `FB.persistence`, `Fibrillen`, `nf.max`, `nm`, `REP.write_all`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [scripts/reconstruction/sem_rod_full_recalibration.py:36](../../scripts/reconstruction/sem_rod_full_recalibration.py#L36) `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- [scripts/reconstruction/sem_rod_full_recalibration.py:37](../../scripts/reconstruction/sem_rod_full_recalibration.py#L37) `sys.path.insert(0, str(Path(__file__).resolve().parent))`
- [scripts/reconstruction/sem_rod_full_recalibration.py:57](../../scripts/reconstruction/sem_rod_full_recalibration.py#L57) `(OUT / "run_log.txt").write_text("\n".join(LOG) + "\n", encoding="utf-8")`
- [scripts/reconstruction/sem_rod_full_recalibration.py:67](../../scripts/reconstruction/sem_rod_full_recalibration.py#L67) `with open(path, "rb") as fh:`
- [scripts/reconstruction/sem_rod_full_recalibration.py:68](../../scripts/reconstruction/sem_rod_full_recalibration.py#L68) `return pickle.load(fh)`
- [scripts/reconstruction/sem_rod_full_recalibration.py:71](../../scripts/reconstruction/sem_rod_full_recalibration.py#L71) `with open(path, "wb") as fh:`
- [scripts/reconstruction/sem_rod_full_recalibration.py:72](../../scripts/reconstruction/sem_rod_full_recalibration.py#L72) `pickle.dump(res, fh)`
- [scripts/reconstruction/sem_rod_full_recalibration.py:113](../../scripts/reconstruction/sem_rod_full_recalibration.py#L113) `OUT.mkdir(parents=True, exist_ok=True)`
- [scripts/reconstruction/sem_rod_full_recalibration.py:114](../../scripts/reconstruction/sem_rod_full_recalibration.py#L114) `CACHE.mkdir(exist_ok=True)`
- [scripts/reconstruction/sem_rod_full_recalibration.py:120](../../scripts/reconstruction/sem_rod_full_recalibration.py#L120) `cl = pickle.load(open(base_cache / "centrelines.pkl", "rb"))`
- [scripts/reconstruction/sem_rod_full_recalibration.py:121](../../scripts/reconstruction/sem_rod_full_recalibration.py#L121) `prev = pickle.load(open(base_cache / f"fit_{law}.pkl", "rb"))`

## scripts/reconstruction/__init__.py

- Modul: `scripts.reconstruction.__init__`; 2 Textzeilen.
- Ziel: `scripts/reconstruction/__init__.py`.
- Einstieg: Kein __main__-Guard erkannt; Bibliothek/Test/Hilfsmodul.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel bis hoch; echte Ablaufsteuerung übernehmen, globale Zustände, Varianten, Cachepfade und Prozessisolation erhalten. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
SEM reconstruction and renderer calibration. Entrypoints run from the file without arguments.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

Keine erkannt.

Importe (deklarierte, Verwendung nicht garantiert):

Keine erkannt.

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):



Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

Kein Ausdruck durch Suchmuster erkannt; kein Nachweis von Nebenwirkungsfreiheit.

## scripts/validation/detection_vs_manual.py

- Modul: `scripts.validation.detection_vs_manual`; 188 Textzeilen.
- Ziel: `scripts/reconstruction/validate.py`.
- Einstieg: `if __name__ == "__main__"` vorhanden.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel bis hoch; echte Ablaufsteuerung übernehmen, globale Zustände, Varianten, Cachepfade und Prozessisolation erhalten. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Automatic centre lines against the user's hand-drawn polylines (user, 2026-11-11: "wie läuft der Test nun auf dem neuen Bild?
Wieviele Fasern werden gefunden").

For every crop <image>[-n].tif in MANUAL_TEST_DIRS (ImageJ overlay polylines, read-only): the original <image>.tif in SEM_DATA_ROOT,
the crop position in it (template matching, then the share of identical pixels), the automatic centre lines of the whole image
(recon/centerlines.extract with the pixel parameters of the batch, recon/pipeline.set_pixel_size) and, where the image has a batch
reconstruction, also the rods kept after the depth fit (calibration.pkl 'keep'; images without one are reconstructed here the same way, OUTPUT_ROOT/detection_test/recon). Inside the crop:
  hand fibrils (number, length), automatic lines touching the crop,
  recall = share of the hand-drawn length closer than DETECT_TOL_NM to an automatic line, found fibrils = hand fibrils with at
  least DETECT_FOUND_SHARE of their length covered, precision = share of the automatic length inside the crop closer than
  DETECT_TOL_NM to a hand line (meaningful only if every visible fibril of the crop is drawn), mean distance of the covered part.
Output OUTPUT_ROOT/detection_test/: detection.json, one overlay PNG per crop (hand magenta, automatic cyan, kept after the fit: solid).
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [scripts/validation/detection_vs_manual.py:38](../../scripts/validation/detection_vs_manual.py#L38) — `def crops():` (bis Zeile 43).
- [scripts/validation/detection_vs_manual.py:44](../../scripts/validation/detection_vs_manual.py#L44) — `def locate(crop, image):` (bis Zeile 51).
- [scripts/validation/detection_vs_manual.py:52](../../scripts/validation/detection_vs_manual.py#L52) — `def auto_lines(name, image, meta):` (bis Zeile 80).
- [scripts/validation/detection_vs_manual.py:81](../../scripts/validation/detection_vs_manual.py#L81) — `def clip_to(xy, x0, y0, w, h):` (bis Zeile 88).
- [scripts/validation/detection_vs_manual.py:89](../../scripts/validation/detection_vs_manual.py#L89) — `def evaluate(hand, auto, keep, win, px):` (bis Zeile 125).
- [scripts/validation/detection_vs_manual.py:126](../../scripts/validation/detection_vs_manual.py#L126) — `def figure(img, hand, A, touch, keep, win, px, title, path):` (bis Zeile 150).
- [scripts/validation/detection_vs_manual.py:151](../../scripts/validation/detection_vs_manual.py#L151) — `def main():` (bis Zeile 185).

Importe (deklarierte, Verwendung nicht garantiert):

- [scripts/validation/detection_vs_manual.py:19](../../scripts/validation/detection_vs_manual.py#L19) `from __future__ import annotations`
- [scripts/validation/detection_vs_manual.py:21](../../scripts/validation/detection_vs_manual.py#L21) `import json`
- [scripts/validation/detection_vs_manual.py:22](../../scripts/validation/detection_vs_manual.py#L22) `import pickle`
- [scripts/validation/detection_vs_manual.py:23](../../scripts/validation/detection_vs_manual.py#L23) `import re`
- [scripts/validation/detection_vs_manual.py:24](../../scripts/validation/detection_vs_manual.py#L24) `import sys`
- [scripts/validation/detection_vs_manual.py:25](../../scripts/validation/detection_vs_manual.py#L25) `from pathlib import Path`
- [scripts/validation/detection_vs_manual.py:27](../../scripts/validation/detection_vs_manual.py#L27) `import numpy as np`
- [scripts/validation/detection_vs_manual.py:30](../../scripts/validation/detection_vs_manual.py#L30) `from hydrosim import config as C  # noqa: E402`
- [scripts/validation/detection_vs_manual.py:45](../../scripts/validation/detection_vs_manual.py#L45) `from skimage.feature import match_template`
- [scripts/validation/detection_vs_manual.py:54](../../scripts/validation/detection_vs_manual.py#L54) `from hydrosim.reference import noise_model`
- [scripts/validation/detection_vs_manual.py:55](../../scripts/validation/detection_vs_manual.py#L55) `from hydrosim.recon import centerlines as CL, pipeline as PP`
- [scripts/validation/detection_vs_manual.py:56](../../scripts/validation/detection_vs_manual.py#L56) `from hydrosim.recon.renderer import Noise`
- [scripts/validation/detection_vs_manual.py:83](../../scripts/validation/detection_vs_manual.py#L83) `from hydrosim.recon.data import resample`
- [scripts/validation/detection_vs_manual.py:90](../../scripts/validation/detection_vs_manual.py#L90) `from scipy.spatial import cKDTree`
- [scripts/validation/detection_vs_manual.py:127](../../scripts/validation/detection_vs_manual.py#L127) `import matplotlib.pyplot as plt`
- [scripts/validation/detection_vs_manual.py:128](../../scripts/validation/detection_vs_manual.py#L128) `from hydrosim import plotting as PL`
- [scripts/validation/detection_vs_manual.py:152](../../scripts/validation/detection_vs_manual.py#L152) `from hydrosim.recon import data, pipeline as PP`
- [scripts/validation/detection_vs_manual.py:153](../../scripts/validation/detection_vs_manual.py#L153) `import tifffile`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`polylines`, `MANUAL_TEST_DIRS`, `it`, `image`, `fit`, `fibrils`, `line`, `crop`, `detection_vs_manual.py`, `sys.path.insert`, `str`, `Path`, `resolve`, `sys.stdout.reconfigure`, `pipeline.run_image`, `only`, `crops`, `sorted`, `glob`, `re.sub`, `locate`, `match_template`, `np.unravel_index`, `int`, `np.argmax`, `float`, `np.mean`, `r.max`, `auto_lines`, `lines`, `PP.set_pixel_size`, `if`, `exists`, `pickle.load`, `open`, `np.asarray`, `not`, `PP.run_image`, `print`, `run`, `cache.exists`, `computed`, `noise_model`, `Noise`, `max`, `np.median`, `CL.extract`, `cache.parent.mkdir`, `pickle.dump`, `clip_to`, `window`, `resample`, `evaluate`, `enumerate`, `len`, `np.vstack`, `np.zeros`, `cKDTree`, `tA.query`, `np.full`, `per.append`, `cov.mean`, `mean`, `cov.any`, `np.array`, `L.sum`, `np.sum`, `np.nanmean`, `any`, `query`, `tK.query`, `figure`, `np.percentile`, `PL.style`, `plt.subplots`, `ax.imshow`, `ax.set_xticks`, `ax.set_yticks`, `plot`, `set_title`, `hand`, `automatic`, `fig.suptitle`, `fig.tight_layout`, `fig.savefig`, `plt.close`, `main`, `OUT.mkdir`, `PP.load_image`, `tifffile.imread`, `astype`, `data.resample`, `data.read_polylines`, `res.update`, `list`, `rows.append`, `res.get`, `sum`, `in`, `write_text`, `json.dumps`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [scripts/validation/detection_vs_manual.py:29](../../scripts/validation/detection_vs_manual.py#L29) `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- [scripts/validation/detection_vs_manual.py:60](../../scripts/validation/detection_vs_manual.py#L60) `cl = pickle.load(open(bd / "centrelines.pkl", "rb"))`
- [scripts/validation/detection_vs_manual.py:61](../../scripts/validation/detection_vs_manual.py#L61) `keep = pickle.load(open(bd / "calibration.pkl", "rb"))["keep"] if (bd / "calibration.pkl").exists() else None`
- [scripts/validation/detection_vs_manual.py:67](../../scripts/validation/detection_vs_manual.py#L67) `cl = pickle.load(open(rd / "cache" / "centrelines.pkl", "rb"))`
- [scripts/validation/detection_vs_manual.py:68](../../scripts/validation/detection_vs_manual.py#L68) `keep = pickle.load(open(rd / "cache" / "calibration.pkl", "rb"))["keep"]`
- [scripts/validation/detection_vs_manual.py:72](../../scripts/validation/detection_vs_manual.py#L72) `return pickle.load(open(cache, "rb")), None, "computed (no batch reconstruction)"`
- [scripts/validation/detection_vs_manual.py:76](../../scripts/validation/detection_vs_manual.py#L76) `cache.parent.mkdir(parents=True, exist_ok=True)`
- [scripts/validation/detection_vs_manual.py:77](../../scripts/validation/detection_vs_manual.py#L77) `pickle.dump(cl, open(cache, "wb"))`
- [scripts/validation/detection_vs_manual.py:154](../../scripts/validation/detection_vs_manual.py#L154) `OUT.mkdir(parents=True, exist_ok=True)`
- [scripts/validation/detection_vs_manual.py:164](../../scripts/validation/detection_vs_manual.py#L164) `cr = tifffile.imread(path).astype(float)`
- [scripts/validation/detection_vs_manual.py:181](../../scripts/validation/detection_vs_manual.py#L181) `(OUT / "detection.json").write_text(json.dumps({"tol_nm": C.DETECT_TOL_NM, "found_share": C.DETECT_FOUND_SHARE, "total": tot,`

## scripts/validation/dummy_crop.py

- Modul: `scripts.validation.dummy_crop`; 183 Textzeilen.
- Ziel: `scripts/reconstruction/validate.py`.
- Einstieg: `if __name__ == "__main__"` vorhanden.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel bis hoch; echte Ablaufsteuerung übernehmen, globale Zustände, Varianten, Cachepfade und Prozessisolation erhalten. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Dummy example: the whole reconstruction chain on one small real crop (user, 2026-11-11, DUMMY_CROP = "erster Test"/
20mg_50nm_350kx_012.tif, 168 x 135 px, 0.77 nm/px, 17 hand-drawn fibrils).

The crop (pixels of the original at the matched position) runs through recon/pipeline.run_array - the same function as every batch
image - twice:
  auto   centre lines found automatically (recon/centerlines.extract) on the crop,
  hand   the user's polylines as centre lines (written into the pipeline cache before the run),
  snap   the user's polylines moved onto the ridge centre (recon/centerlines.refine, the sub-pixel step of the automatic lines:
         densified, smoothed, every vertex shifted across the line to the brightness peak, at most RECON_FULL_MAX_SHIFT_PX),
so that the line finding and the renderer / depth fit can be judged separately. The noise model is taken from the whole original
(a crop is too small for it) and written into both caches. The steps are then shown one by one: measured crop, ridge strength and
ridge mask, skeleton, automatic vs hand lines, simulated image, residual, depth along the lines, X crossings with the depth
difference. The depth scale needs >= 20 X crossings (pipeline); with fewer, depths stay in the internal fit frame (D_fit).
Output OUTPUT_ROOT/dummy_crop/: auto/, hand/ (pipeline layout), steps.png, dummy_crop.json.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [scripts/validation/dummy_crop.py:39](../../scripts/validation/dummy_crop.py#L39) — `def load():` (bis Zeile 54).
- [scripts/validation/dummy_crop.py:55](../../scripts/validation/dummy_crop.py#L55) — `def run_variant(tag, sub, meta, noise_ab, lines=None):` (bis Zeile 69).
- [scripts/validation/dummy_crop.py:70](../../scripts/validation/dummy_crop.py#L70) — `def crossings(tag, sub_shape, meta):` (bis Zeile 84).
- [scripts/validation/dummy_crop.py:85](../../scripts/validation/dummy_crop.py#L85) — `def snap(hand, sub, meta):` (bis Zeile 96).
- [scripts/validation/dummy_crop.py:97](../../scripts/validation/dummy_crop.py#L97) — `def figure(sub, meta, noise, hand, res, path):` (bis Zeile 152).
- [scripts/validation/dummy_crop.py:113](../../scripts/validation/dummy_crop.py#L113) — `def img(ax, a, title, cmap="gray", vmin=lo, vmax=hi):` (bis Zeile 117).
- [scripts/validation/dummy_crop.py:153](../../scripts/validation/dummy_crop.py#L153) — `def main():` (bis Zeile 180).

Importe (deklarierte, Verwendung nicht garantiert):

- [scripts/validation/dummy_crop.py:21](../../scripts/validation/dummy_crop.py#L21) `from __future__ import annotations`
- [scripts/validation/dummy_crop.py:23](../../scripts/validation/dummy_crop.py#L23) `import json`
- [scripts/validation/dummy_crop.py:24](../../scripts/validation/dummy_crop.py#L24) `import pickle`
- [scripts/validation/dummy_crop.py:25](../../scripts/validation/dummy_crop.py#L25) `import re`
- [scripts/validation/dummy_crop.py:26](../../scripts/validation/dummy_crop.py#L26) `import sys`
- [scripts/validation/dummy_crop.py:27](../../scripts/validation/dummy_crop.py#L27) `from pathlib import Path`
- [scripts/validation/dummy_crop.py:29](../../scripts/validation/dummy_crop.py#L29) `import numpy as np`
- [scripts/validation/dummy_crop.py:33](../../scripts/validation/dummy_crop.py#L33) `from hydrosim import config as C  # noqa: E402`
- [scripts/validation/dummy_crop.py:40](../../scripts/validation/dummy_crop.py#L40) `import tifffile`
- [scripts/validation/dummy_crop.py:41](../../scripts/validation/dummy_crop.py#L41) `from hydrosim.recon import data, pipeline as PP`
- [scripts/validation/dummy_crop.py:42](../../scripts/validation/dummy_crop.py#L42) `from scripts.validation.detection_vs_manual import locate`
- [scripts/validation/dummy_crop.py:56](../../scripts/validation/dummy_crop.py#L56) `from hydrosim.recon import pipeline as PP`
- [scripts/validation/dummy_crop.py:72](../../scripts/validation/dummy_crop.py#L72) `from hydrosim.recon import data, pipeline as PP, scale as SC`
- [scripts/validation/dummy_crop.py:87](../../scripts/validation/dummy_crop.py#L87) `from hydrosim.recon import centerlines as CL, pipeline as PP`
- [scripts/validation/dummy_crop.py:88](../../scripts/validation/dummy_crop.py#L88) `from hydrosim.recon.data import resample`
- [scripts/validation/dummy_crop.py:98](../../scripts/validation/dummy_crop.py#L98) `import matplotlib.pyplot as plt`
- [scripts/validation/dummy_crop.py:99](../../scripts/validation/dummy_crop.py#L99) `from matplotlib.collections import LineCollection`
- [scripts/validation/dummy_crop.py:100](../../scripts/validation/dummy_crop.py#L100) `from hydrosim import plotting as PL`
- [scripts/validation/dummy_crop.py:101](../../scripts/validation/dummy_crop.py#L101) `from hydrosim.recon import centerlines as CL, pipeline as PP`
- [scripts/validation/dummy_crop.py:105](../../scripts/validation/dummy_crop.py#L105) `from skimage.filters import apply_hysteresis_threshold`
- [scripts/validation/dummy_crop.py:106](../../scripts/validation/dummy_crop.py#L106) `from skimage.morphology import skeletonize`
- [scripts/validation/dummy_crop.py:154](../../scripts/validation/dummy_crop.py#L154) `from hydrosim.reference import noise_model`
- [scripts/validation/dummy_crop.py:155](../../scripts/validation/dummy_crop.py#L155) `from hydrosim.recon.renderer import Noise`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`crop`, `automatically`, `lines`, `centre`, `original`, `crossings`, `frame`, `dummy_crop.py`, `sys.path.insert`, `str`, `Path`, `resolve`, `sys.stdout.reconfigure`, `load`, `re.sub`, `PP.load_image`, `tifffile.imread`, `astype`, `locate`, `ValueError`, `copy`, `data.read_polylines`, `dict`, `list`, `run_variant`, `tag`, `mkdir`, `pickle.dump`, `open`, `np.asarray`, `PP.run_array`, `print`, `json.loads`, `read_text`, `pickle.load`, `depths`, `PP.set_pixel_size`, `data.build_rod`, `tuple`, `enumerate`, `SC.x_crossings`, `snap`, `CL.refine`, `resample`, `out.append`, `figure`, `CL.ridge_strength`, `CL.noise_ridge_level`, `float`, `np.median`, `apply_hysteresis_threshold`, `CL.ridge_core`, `np.percentile`, `max`, `np.max`, `np.concatenate`, `res.values`, `PL.style`, `plt.subplots`, `len`, `img`, `ax.imshow`, `ax.set_xticks`, `ax.set_yticks`, `ax.set_title`, `np.where`, `mask`, `skeletonize`, `plot`, `np.sqrt`, `noise.var`, `residual`, `depth`, `zip`, `np.linspace`, `range`, `LineCollection`, `plt.Normalize`, `lc.set_array`, `ax.add_collection`, `ax.plot`, `ravel`, `ax.set_xlim`, `ax.set_ylim`, `fig.tight_layout`, `fig.savefig`, `plt.close`, `main`, `OUT.mkdir`, `noise_model`, `Noise`, `in`, `int`, `np.sum`, `abs`, `write_text`, `json.dumps`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [scripts/validation/dummy_crop.py:31](../../scripts/validation/dummy_crop.py#L31) `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- [scripts/validation/dummy_crop.py:32](../../scripts/validation/dummy_crop.py#L32) `sys.path.insert(0, str(Path(__file__).resolve().parent))`
- [scripts/validation/dummy_crop.py:39](../../scripts/validation/dummy_crop.py#L39) `def load():`
- [scripts/validation/dummy_crop.py:45](../../scripts/validation/dummy_crop.py#L45) `raw = tifffile.imread(C.DUMMY_CROP).astype(float)`
- [scripts/validation/dummy_crop.py:58](../../scripts/validation/dummy_crop.py#L58) `(d / "cache").mkdir(parents=True, exist_ok=True)`
- [scripts/validation/dummy_crop.py:59](../../scripts/validation/dummy_crop.py#L59) `pickle.dump(noise_ab, open(d / "cache" / "noise.pkl", "wb"))`
- [scripts/validation/dummy_crop.py:61](../../scripts/validation/dummy_crop.py#L61) `pickle.dump([np.asarray(v, float) for v in lines], open(d / "cache" / "centrelines.pkl", "wb"))`
- [scripts/validation/dummy_crop.py:63](../../scripts/validation/dummy_crop.py#L63) `rods = json.loads((d / "rods.json").read_text(encoding="utf-8"))["rods"]`
- [scripts/validation/dummy_crop.py:64](../../scripts/validation/dummy_crop.py#L64) `cal = pickle.load(open(d / "cache" / "calibration.pkl", "rb"))`
- [scripts/validation/dummy_crop.py:65](../../scripts/validation/dummy_crop.py#L65) `ref = pickle.load(open(d / "cache" / "refit.pkl", "rb"))`
- [scripts/validation/dummy_crop.py:66](../../scripts/validation/dummy_crop.py#L66) `cl = pickle.load(open(d / "cache" / "centrelines.pkl", "rb"))`
- [scripts/validation/dummy_crop.py:75](../../scripts/validation/dummy_crop.py#L75) `cl = pickle.load(open(d / "cache" / "centrelines.pkl", "rb"))`
- [scripts/validation/dummy_crop.py:76](../../scripts/validation/dummy_crop.py#L76) `keep = pickle.load(open(d / "cache" / "calibration.pkl", "rb"))["keep"]`
- [scripts/validation/dummy_crop.py:77](../../scripts/validation/dummy_crop.py#L77) `ref = pickle.load(open(d / "cache" / "refit.pkl", "rb"))`
- [scripts/validation/dummy_crop.py:156](../../scripts/validation/dummy_crop.py#L156) `OUT.mkdir(parents=True, exist_ok=True)`
- [scripts/validation/dummy_crop.py:157](../../scripts/validation/dummy_crop.py#L157) `image, sub, meta, hand, name = load()`
- [scripts/validation/dummy_crop.py:177](../../scripts/validation/dummy_crop.py#L177) `(OUT / "dummy_crop.json").write_text(json.dumps(out, indent=1, default=float), encoding="utf-8")`

## scripts/validation/position_refinement_test.py

- Modul: `scripts.validation.position_refinement_test`; 137 Textzeilen.
- Ziel: `scripts/reconstruction/validate.py`.
- Einstieg: `if __name__ == "__main__"` vorhanden.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel bis hoch; echte Ablaufsteuerung übernehmen, globale Zustände, Varianten, Cachepfade und Prozessisolation erhalten. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Position of the centre lines (user, 2026-11-11: "before changing the renderer we must improve the position of the rods - make
some improvements"): recon/position.fit_position (one lateral shift per rod, chosen by the fit of additive Gaussian strokes)
applied to the user's hand-drawn polylines and to the automatic centre lines, on every crop <image>[-n].tif of MANUAL_TEST_DIRS
(read-only). CPU only.

Per crop and line set (hand; automatic = cached centre lines of the batch / detection test, pieces inside the crop):
  chi2 per pixel of the stroke fit with the lines as they are and with the fitted shifts (both with their own best width),
  the shift of every rod (nm; rods shorter than POS_FIT_MIN_LENGTH_NM are not moved), the fitted apparent width.
Output OUTPUT_ROOT/position_test/: position.json, one overlay PNG per crop (lines as they are: magenta / cyan, shifted: yellow /
green). The pipeline (centerlines.extract, the depth fit) is not changed by this script.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [scripts/validation/position_refinement_test.py:35](../../scripts/validation/position_refinement_test.py#L35) — `def cached_centrelines(name):` (bis Zeile 44).
- [scripts/validation/position_refinement_test.py:45](../../scripts/validation/position_refinement_test.py#L45) — `def clip_pieces(xy, shape, min_pts=8):` (bis Zeile 52).
- [scripts/validation/position_refinement_test.py:53](../../scripts/validation/position_refinement_test.py#L53) — `def summary(res):` (bis Zeile 61).
- [scripts/validation/position_refinement_test.py:62](../../scripts/validation/position_refinement_test.py#L62) — `def figure(sub, sets, title, path):` (bis Zeile 85).
- [scripts/validation/position_refinement_test.py:86](../../scripts/validation/position_refinement_test.py#L86) — `def main():` (bis Zeile 134).

Importe (deklarierte, Verwendung nicht garantiert):

- [scripts/validation/position_refinement_test.py:17](../../scripts/validation/position_refinement_test.py#L17) `from __future__ import annotations`
- [scripts/validation/position_refinement_test.py:19](../../scripts/validation/position_refinement_test.py#L19) `import json`
- [scripts/validation/position_refinement_test.py:20](../../scripts/validation/position_refinement_test.py#L20) `import pickle`
- [scripts/validation/position_refinement_test.py:21](../../scripts/validation/position_refinement_test.py#L21) `import re`
- [scripts/validation/position_refinement_test.py:22](../../scripts/validation/position_refinement_test.py#L22) `import sys`
- [scripts/validation/position_refinement_test.py:23](../../scripts/validation/position_refinement_test.py#L23) `import time`
- [scripts/validation/position_refinement_test.py:24](../../scripts/validation/position_refinement_test.py#L24) `from pathlib import Path`
- [scripts/validation/position_refinement_test.py:26](../../scripts/validation/position_refinement_test.py#L26) `import numpy as np`
- [scripts/validation/position_refinement_test.py:29](../../scripts/validation/position_refinement_test.py#L29) `from hydrosim import config as C  # noqa: E402`
- [scripts/validation/position_refinement_test.py:63](../../scripts/validation/position_refinement_test.py#L63) `import matplotlib.pyplot as plt`
- [scripts/validation/position_refinement_test.py:64](../../scripts/validation/position_refinement_test.py#L64) `from hydrosim import plotting as PL`
- [scripts/validation/position_refinement_test.py:87](../../scripts/validation/position_refinement_test.py#L87) `import tifffile`
- [scripts/validation/position_refinement_test.py:88](../../scripts/validation/position_refinement_test.py#L88) `from scipy import ndimage as ndi`
- [scripts/validation/position_refinement_test.py:89](../../scripts/validation/position_refinement_test.py#L89) `from skimage.feature import match_template`
- [scripts/validation/position_refinement_test.py:90](../../scripts/validation/position_refinement_test.py#L90) `from hydrosim.reference import noise_model`
- [scripts/validation/position_refinement_test.py:91](../../scripts/validation/position_refinement_test.py#L91) `from hydrosim.recon import data, pipeline as PP, position as PS`
- [scripts/validation/position_refinement_test.py:92](../../scripts/validation/position_refinement_test.py#L92) `from hydrosim.recon.renderer import Noise`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`lines`, `position.fit_position`, `MANUAL_TEST_DIRS`, `set`, `shifts`, `rod`, `crop`, `pipeline`, `position_refinement_test.py`, `sys.path.insert`, `str`, `Path`, `resolve`, `sys.stdout.reconfigure`, `cached_centrelines`, `cache`, `in`, `p.exists`, `np.asarray`, `pickle.load`, `open`, `clip_pieces`, `np.flatnonzero`, `np.diff`, `np.concatenate`, `ins.astype`, `zip`, `summary`, `int`, `len`, `sum`, `float`, `np.median`, `np.abs`, `max`, `bool`, `figure`, `np.percentile`, `PL.style`, `plt.subplots`, `ax.imshow`, `ax.plot`, `ax.set_xlim`, `ax.set_ylim`, `ax.set_xticks`, `ax.set_yticks`, `ax.set_title`, `fig.suptitle`, `fig.tight_layout`, `fig.savefig`, `plt.close`, `main`, `OUT.mkdir`, `time.time`, `sorted`, `glob`, `re.sub`, `PP.load_image`, `noise_model`, `Noise`, `PP.set_pixel_size`, `tifffile.imread`, `astype`, `match_template`, `np.unravel_index`, `np.argmax`, `noise.var`, `ndi.gaussian_filter`, `data.read_polylines`, `data.resample`, `np.array`, `PS.fit_position`, `sets.append`, `nm`, `rows.append`, `print`, `write_text`, `json.dumps`, `getattr`, `dir`, `k.startswith`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [scripts/validation/position_refinement_test.py:28](../../scripts/validation/position_refinement_test.py#L28) `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- [scripts/validation/position_refinement_test.py:41](../../scripts/validation/position_refinement_test.py#L41) `return [np.asarray(v, float) for v in pickle.load(open(p, "rb"))]`
- [scripts/validation/position_refinement_test.py:93](../../scripts/validation/position_refinement_test.py#L93) `OUT.mkdir(parents=True, exist_ok=True)`
- [scripts/validation/position_refinement_test.py:106](../../scripts/validation/position_refinement_test.py#L106) `cr = tifffile.imread(path).astype(float)`
- [scripts/validation/position_refinement_test.py:130](../../scripts/validation/position_refinement_test.py#L130) `(OUT / "position.json").write_text(json.dumps({"parameters": {k: getattr(C, k) for k in dir(C) if k.startswith("POS_FIT_")},`

## scripts/validation/renderer_transfer_test.py

- Modul: `scripts.validation.renderer_transfer_test`; 103 Textzeilen.
- Ziel: `scripts/reconstruction/validate.py`.
- Einstieg: `if __name__ == "__main__"` vorhanden.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel bis hoch; echte Ablaufsteuerung übernehmen, globale Zustände, Varianten, Cachepfade und Prozessisolation erhalten. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Renderer of iteration 1 on crops of other images (user, 2026-11-11: "Evtl kannst du damit den Renderer Testen und verbessern").

Renderer: final calibration of iteration 1 (law RECON_FULL_LAW) of the run with the corrected segmentation (RECON_ITER1_OUT) and,
for comparison, of the first run (RECON_OUT). Test crops: every crop of MANUAL_TEST_DIRS[1] ("erster Test", other images than 013) with
the user's polylines as rods (geometry as in iteration 1, pixel parameters from nm via recon/pipeline.set_pixel_size), and crop 4 of
013 (the test crop of iteration 1) as reference. Per crop and renderer:
  fixed   renderer fixed (A0, sigma0, k), only depths and background fitted (as the crop-4 test of iteration 1);
  own     renderer calibrated on this crop alone (lower bound of the score for this model);
  shape   A0 of 'own', sigma0 and k of iteration 1, depths and background refitted (does the shape of the renderer transfer when
          only the brightness scale of the image differs?).
Score S as in iteration 1 (~1 for a perfect model). Output OUTPUT_ROOT/detection_test/renderer_transfer.json.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [scripts/validation/renderer_transfer_test.py:37](../../scripts/validation/renderer_transfer_test.py#L37) — `def test_crop(path, k):` (bis Zeile 55).
- [scripts/validation/renderer_transfer_test.py:56](../../scripts/validation/renderer_transfer_test.py#L56) — `def main():` (bis Zeile 100).

Importe (deklarierte, Verwendung nicht garantiert):

- [scripts/validation/renderer_transfer_test.py:18](../../scripts/validation/renderer_transfer_test.py#L18) `from __future__ import annotations`
- [scripts/validation/renderer_transfer_test.py:20](../../scripts/validation/renderer_transfer_test.py#L20) `import json`
- [scripts/validation/renderer_transfer_test.py:21](../../scripts/validation/renderer_transfer_test.py#L21) `import pickle`
- [scripts/validation/renderer_transfer_test.py:22](../../scripts/validation/renderer_transfer_test.py#L22) `import re`
- [scripts/validation/renderer_transfer_test.py:23](../../scripts/validation/renderer_transfer_test.py#L23) `import sys`
- [scripts/validation/renderer_transfer_test.py:24](../../scripts/validation/renderer_transfer_test.py#L24) `from pathlib import Path`
- [scripts/validation/renderer_transfer_test.py:26](../../scripts/validation/renderer_transfer_test.py#L26) `import numpy as np`
- [scripts/validation/renderer_transfer_test.py:30](../../scripts/validation/renderer_transfer_test.py#L30) `from hydrosim import config as C  # noqa: E402`
- [scripts/validation/renderer_transfer_test.py:39](../../scripts/validation/renderer_transfer_test.py#L39) `import tifffile`
- [scripts/validation/renderer_transfer_test.py:40](../../scripts/validation/renderer_transfer_test.py#L40) `from hydrosim.recon import data, pipeline as PP`
- [scripts/validation/renderer_transfer_test.py:41](../../scripts/validation/renderer_transfer_test.py#L41) `from hydrosim.reference import noise_model`
- [scripts/validation/renderer_transfer_test.py:42](../../scripts/validation/renderer_transfer_test.py#L42) `from hydrosim.recon.renderer import Noise`
- [scripts/validation/renderer_transfer_test.py:43](../../scripts/validation/renderer_transfer_test.py#L43) `from scripts.validation.detection_vs_manual import locate`
- [scripts/validation/renderer_transfer_test.py:57](../../scripts/validation/renderer_transfer_test.py#L57) `import torch`
- [scripts/validation/renderer_transfer_test.py:58](../../scripts/validation/renderer_transfer_test.py#L58) `from hydrosim.recon import data, model as M, optimize as OP`
- [scripts/validation/renderer_transfer_test.py:59](../../scripts/validation/renderer_transfer_test.py#L59) `from hydrosim.recon.renderer import CropTensors, DEVICE, DT, Noise`
- [scripts/validation/renderer_transfer_test.py:70](../../scripts/validation/renderer_transfer_test.py#L70) `from hydrosim.recon import pipeline as PP`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`images`, `segmentation`, `run`, `rods`, `fixed`, `fitted`, `alone`, `refitted`, `renderer_transfer_test.py`, `sys.path.insert`, `str`, `Path`, `resolve`, `sys.stdout.reconfigure`, `renderer`, `test_crop`, `crop`, `re.sub`, `PP.load_image`, `PP.set_pixel_size`, `tifffile.imread`, `astype`, `locate`, `data.build_rod`, `data.read_polylines`, `data.Crop`, `np.ones`, `noise_model`, `Noise`, `main`, `in`, `p.exists`, `pickle.load`, `open`, `FileNotFoundError`, `if`, `exists`, `items.append`, `data.load_crop`, `data.original_image`, `enumerate`, `sorted`, `glob`, `CropTensors`, `OP.calibrate`, `OP.natural_numpy`, `len`, `own.evaluate`, `renderers.items`, `torch.as_tensor`, `OP.fit_test`, `dict`, `M.unconstrained`, `fixed.evaluate`, `shape.evaluate`, `rows.append`, `print`, `join`, `write_text`, `json.dumps`, `list`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [scripts/validation/renderer_transfer_test.py:28](../../scripts/validation/renderer_transfer_test.py#L28) `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- [scripts/validation/renderer_transfer_test.py:29](../../scripts/validation/renderer_transfer_test.py#L29) `sys.path.insert(0, str(Path(__file__).resolve().parent))`
- [scripts/validation/renderer_transfer_test.py:47](../../scripts/validation/renderer_transfer_test.py#L47) `raw = tifffile.imread(path).astype(float)`
- [scripts/validation/renderer_transfer_test.py:65](../../scripts/validation/renderer_transfer_test.py#L65) `renderers[tag] = pickle.load(open(p, "rb"))["state"]["gu"]`
- [scripts/validation/renderer_transfer_test.py:72](../../scripts/validation/renderer_transfer_test.py#L72) `n013 = Noise(*pickle.load(open((C.RECON_ITER1_OUT if (C.RECON_ITER1_OUT / "cache" / "noise.pkl").exists() else C.RECON_OUT)`
- [scripts/validation/renderer_transfer_test.py:96](../../scripts/validation/renderer_transfer_test.py#L96) `(OUT / "renderer_transfer.json").write_text(json.dumps({"law": law, "renderers": list(renderers), "rows": rows}, indent=1, default=float),`

## scripts/validation/sem_synthetic_check.py

- Modul: `scripts.validation.sem_synthetic_check`; 85 Textzeilen.
- Ziel: `scripts/reconstruction/validate.py`.
- Einstieg: `if __name__ == "__main__"` vorhanden.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel bis hoch; echte Ablaufsteuerung übernehmen, globale Zustände, Varianten, Cachepfade und Prozessisolation erhalten. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
End-to-end check with known truth (task docs/task_network_from_sem.md): generate a 3D network with the
measured 20 mg/mL statistics, render a synthetic SEM image with the renderer calibrated on image 013,
run the same reconstruction pipeline and compare (a) with the truth of the network, (b) with the
measured images. Runs from the file; output RECON_BATCH_OUT/../Synthetisch/<name>.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [scripts/validation/sem_synthetic_check.py:37](../../scripts/validation/sem_synthetic_check.py#L37) — `def main():` (bis Zeile 82).

Importe (deklarierte, Verwendung nicht garantiert):

- [scripts/validation/sem_synthetic_check.py:11](../../scripts/validation/sem_synthetic_check.py#L11) `from __future__ import annotations`
- [scripts/validation/sem_synthetic_check.py:13](../../scripts/validation/sem_synthetic_check.py#L13) `import json`
- [scripts/validation/sem_synthetic_check.py:14](../../scripts/validation/sem_synthetic_check.py#L14) `import pickle`
- [scripts/validation/sem_synthetic_check.py:15](../../scripts/validation/sem_synthetic_check.py#L15) `import sys`
- [scripts/validation/sem_synthetic_check.py:16](../../scripts/validation/sem_synthetic_check.py#L16) `import time`
- [scripts/validation/sem_synthetic_check.py:17](../../scripts/validation/sem_synthetic_check.py#L17) `from pathlib import Path`
- [scripts/validation/sem_synthetic_check.py:19](../../scripts/validation/sem_synthetic_check.py#L19) `import numpy as np`
- [scripts/validation/sem_synthetic_check.py:23](../../scripts/validation/sem_synthetic_check.py#L23) `from hydrosim import config as C  # noqa: E402`
- [scripts/validation/sem_synthetic_check.py:27](../../scripts/validation/sem_synthetic_check.py#L27) `from hydrosim.network import NetworkParams, build_network  # noqa: E402`
- [scripts/validation/sem_synthetic_check.py:28](../../scripts/validation/sem_synthetic_check.py#L28) `from hydrosim.recon import pipeline, synthetic as SY  # noqa: E402`
- [scripts/validation/sem_synthetic_check.py:29](../../scripts/validation/sem_synthetic_check.py#L29) `from hydrosim.recon.renderer import Noise  # noqa: E402`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`truth`, `compare`, `sem_synthetic_check.py`, `sys.path.insert`, `str`, `Path`, `resolve`, `sys.stdout.reconfigure`, `statistics`, `main`, `name`, `mkdir`, `json.loads`, `read_text`, `pickle.load`, `open`, `Noise`, `max`, `tuple`, `pipeline.set_pixel_size`, `time.time`, `net_path.exists`, `NetworkParams`, `build_network`, `pickle.dump`, `print`, `len`, `SY.network_pieces`, `SY.rods_from_pieces`, `np.random.default_rng`, `rng.choice`, `float`, `np.median`, `SY.render_image`, `np.save`, `img.astype`, `np.percentile`, `round`, `pipeline.load_image`, `list`, `pipeline.run_array`, `json.dumps`, `in`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [scripts/validation/sem_synthetic_check.py:21](../../scripts/validation/sem_synthetic_check.py#L21) `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`
- [scripts/validation/sem_synthetic_check.py:40](../../scripts/validation/sem_synthetic_check.py#L40) `(out / "cache").mkdir(parents=True, exist_ok=True)`
- [scripts/validation/sem_synthetic_check.py:42](../../scripts/validation/sem_synthetic_check.py#L42) `s = json.loads((ref_dir / "summary.json").read_text(encoding="utf-8"))`
- [scripts/validation/sem_synthetic_check.py:43](../../scripts/validation/sem_synthetic_check.py#L43) `refit = pickle.load(open(ref_dir / "cache" / "refit.pkl", "rb"))`
- [scripts/validation/sem_synthetic_check.py:44](../../scripts/validation/sem_synthetic_check.py#L44) `a, b = pickle.load(open(ref_dir / "cache" / "noise.pkl", "rb"))`
- [scripts/validation/sem_synthetic_check.py:56](../../scripts/validation/sem_synthetic_check.py#L56) `net = pickle.load(open(net_path, "rb"))`
- [scripts/validation/sem_synthetic_check.py:61](../../scripts/validation/sem_synthetic_check.py#L61) `pickle.dump(net, open(net_path, "wb"))`
- [scripts/validation/sem_synthetic_check.py:71](../../scripts/validation/sem_synthetic_check.py#L71) `np.save(out / "synthetic.npy", img.astype(np.float32))`
- [scripts/validation/sem_synthetic_check.py:72](../../scripts/validation/sem_synthetic_check.py#L72) `pickle.dump({"truth": truth, "rods_vertices": [r.vertices_px for r in rods], "c": c, "z_top": z_top,`
- [scripts/validation/sem_synthetic_check.py:73](../../scripts/validation/sem_synthetic_check.py#L73) `"D_vis": D_vis, "net": NET}, open(out / "truth.pkl", "wb"))`

## scripts/validation/__init__.py

- Modul: `scripts.validation.__init__`; 2 Textzeilen.
- Ziel: `scripts/validation/__init__.py`.
- Einstieg: Kein __main__-Guard erkannt; Bibliothek/Test/Hilfsmodul.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel bis hoch; echte Ablaufsteuerung übernehmen, globale Zustände, Varianten, Cachepfade und Prozessisolation erhalten. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Reconstruction diagnostics and synthetic validation. Entrypoints run from the file without arguments.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

Keine erkannt.

Importe (deklarierte, Verwendung nicht garantiert):

Keine erkannt.

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):



Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

Kein Ausdruck durch Suchmuster erkannt; kein Nachweis von Nebenwirkungsfreiheit.

## scripts/__init__.py

- Modul: `scripts.__init__`; 2 Textzeilen.
- Ziel: `scripts/__init__.py`.
- Einstieg: Kein __main__-Guard erkannt; Bibliothek/Test/Hilfsmodul.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Mittel bis hoch; echte Ablaufsteuerung übernehmen, globale Zustände, Varianten, Cachepfade und Prozessisolation erhalten. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
File-run workflows, grouped by task; imports never start their main runs.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

Keine erkannt.

Importe (deklarierte, Verwendung nicht garantiert):

Keine erkannt.

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):



Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

Kein Ausdruck durch Suchmuster erkannt; kein Nachweis von Nebenwirkungsfreiheit.

## tests/layout_support.py

- Modul: `tests.layout_support`; 102 Textzeilen.
- Ziel: `tests/layout_support.py`.
- Einstieg: Kein __main__-Guard erkannt; Bibliothek/Test/Hilfsmodul.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Niedrig bis mittel; Import-/Fixturepfade anpassen, Assertions behalten. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Source-level proof for function relocation; never executes scientific code.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [tests/layout_support.py:10](../../tests/layout_support.py#L10) — `def module_name(path):` (bis Zeile 14).
- [tests/layout_support.py:15](../../tests/layout_support.py#L15) — `def import_bindings(tree,module):` (bis Zeile 36).
- [tests/layout_support.py:37](../../tests/layout_support.py#L37) — `def resolve_reference(node,bindings):` (bis Zeile 44).
- [tests/layout_support.py:45](../../tests/layout_support.py#L45) — `def canonical_reference(reference,moves,renames):` (bis Zeile 55).
- [tests/layout_support.py:56](../../tests/layout_support.py#L56) — `def affected(reference,moves,renames):` (bis Zeile 60).
- [tests/layout_support.py:61](../../tests/layout_support.py#L61) — `def normalized(node,bindings,moves,renames):` (bis Zeile 89).
- [tests/layout_support.py:62](../../tests/layout_support.py#L62) — `class Normalize(ast.NodeTransformer):` (bis Zeile 82).
- [tests/layout_support.py:63](../../tests/layout_support.py#L63) — `def generic_visit(self,n):` (bis Zeile 67).
- [tests/layout_support.py:68](../../tests/layout_support.py#L68) — `def visit_Import(self,n): return None` (bis Zeile 68).
- [tests/layout_support.py:69](../../tests/layout_support.py#L69) — `def visit_ImportFrom(self,n): return None` (bis Zeile 69).
- [tests/layout_support.py:70](../../tests/layout_support.py#L70) — `def visit_Expr(self,n):` (bis Zeile 72).
- [tests/layout_support.py:73](../../tests/layout_support.py#L73) — `def visit_Attribute(self,n):` (bis Zeile 77).
- [tests/layout_support.py:78](../../tests/layout_support.py#L78) — `def visit_Name(self,n):` (bis Zeile 82).
- [tests/layout_support.py:90](../../tests/layout_support.py#L90) — `def inventory(root,paths,moves,renames):` (bis Zeile 102).

Importe (deklarierte, Verwendung nicht garantiert):

- [tests/layout_support.py:2](../../tests/layout_support.py#L2) `from __future__ import annotations`
- [tests/layout_support.py:3](../../tests/layout_support.py#L3) `import ast`
- [tests/layout_support.py:4](../../tests/layout_support.py#L4) `import hashlib`
- [tests/layout_support.py:5](../../tests/layout_support.py#L5) `import importlib.util`
- [tests/layout_support.py:6](../../tests/layout_support.py#L6) `from collections import Counter`
- [tests/layout_support.py:7](../../tests/layout_support.py#L7) `from pathlib import Path`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`module_name`, `Path`, `with_suffix`, `join`, `import_bindings`, `module.endswith`, `module.rpartition`, `ast.walk`, `isinstance`, `item.name.split`, `importlib.util.resolve_name`, `resolve_reference`, `bindings.get`, `canonical_reference`, `sorted`, `moves.items`, `len`, `reference.startswith`, `renames.items`, `affected`, `any`, `moves.values`, `renames.values`, `normalized`, `Normalize`, `generic_visit`, `super`, `n.body.pop`, `visit_Import`, `visit_ImportFrom`, `visit_Expr`, `ast.unparse`, `in`, `self.generic_visit`, `visit_Attribute`, `ast.copy_location`, `ast.Name`, `visit_Name`, `ast.parse`, `visit`, `hashlib.sha256`, `ast.dump`, `encode`, `hexdigest`, `inventory`, `Counter`, `read_text`, `enumerate`, `origins.setdefault`, `append`, `getattr`, `str`, `dict`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [tests/layout_support.py:71](../../tests/layout_support.py#L71) `if isinstance(n.value,ast.Call) and ast.unparse(n.value.func) in ('sys.path.insert','sys.path.append'): return None`
- [tests/layout_support.py:87](../../tests/layout_support.py#L87) `return hashlib.sha256(ast.dump(tree,include_attributes=False).encode()).hexdigest()`
- [tests/layout_support.py:93](../../tests/layout_support.py#L93) `tree=ast.parse((root/path).read_text(encoding='utf8'))`

## tests/test_architecture.py

- Modul: `tests.test_architecture`; 90 Textzeilen.
- Ziel: `tests/test_architecture.py`.
- Einstieg: Kein __main__-Guard erkannt; Bibliothek/Test/Hilfsmodul.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Niedrig bis mittel; Import-/Fixturepfade anpassen, Assertions behalten. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Verify physical separation without changing scientific functions or defaults.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [tests/test_architecture.py:18](../../tests/test_architecture.py#L18) — `def test_all_executable_statements_and_validation_preserved():` (bis Zeile 24).
- [tests/test_architecture.py:25](../../tests/test_architecture.py#L25) — `def test_main_pipeline_targets_and_order():` (bis Zeile 33).
- [tests/test_architecture.py:34](../../tests/test_architecture.py#L34) — `def test_definitions_live_in_their_task_modules():` (bis Zeile 47).
- [tests/test_architecture.py:48](../../tests/test_architecture.py#L48) — `def test_scripts_are_real_implementations_without_forwarding_layers():` (bis Zeile 59).
- [tests/test_architecture.py:60](../../tests/test_architecture.py#L60) — `def test_local_import_targets_exist():` (bis Zeile 72).
- [tests/test_architecture.py:73](../../tests/test_architecture.py#L73) — `def test_full_image_backend_remains_shared_for_cpu_tiles(monkeypatch):` (bis Zeile 90).

Importe (deklarierte, Verwendung nicht garantiert):

- [tests/test_architecture.py:2](../../tests/test_architecture.py#L2) `from __future__ import annotations`
- [tests/test_architecture.py:3](../../tests/test_architecture.py#L3) `import ast`
- [tests/test_architecture.py:4](../../tests/test_architecture.py#L4) `import importlib`
- [tests/test_architecture.py:5](../../tests/test_architecture.py#L5) `import json`
- [tests/test_architecture.py:6](../../tests/test_architecture.py#L6) `import runpy`
- [tests/test_architecture.py:7](../../tests/test_architecture.py#L7) `import sys`
- [tests/test_architecture.py:8](../../tests/test_architecture.py#L8) `from collections import Counter`
- [tests/test_architecture.py:9](../../tests/test_architecture.py#L9) `from pathlib import Path`
- [tests/test_architecture.py:10](../../tests/test_architecture.py#L10) `import numpy as np`
- [tests/test_architecture.py:35](../../tests/test_architecture.py#L35) `from hydrosim.recon import initial_guess, initial_guess_full, renderer_sparse, z_placement, uncertainty`
- [tests/test_architecture.py:36](../../tests/test_architecture.py#L36) `from hydrosim import hypopy_bridge, transport_analysis`
- [tests/test_architecture.py:74](../../tests/test_architecture.py#L74) `from hydrosim.recon import backend_full as B, data, renderer, renderer_sparse as SP, initial_guess_full as IG, z_placement as ZP`
- [tests/test_architecture.py:75](../../tests/test_architecture.py#L75) `import torch`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`Path`, `resolve`, `sys.path.insert`, `str`, `runpy.run_path`, `with_name`, `test_all_executable_statements_and_validation_preserved`, `json.loads`, `FIXTURE.read_text`, `Counter`, `dict`, `get`, `in`, `items`, `test_main_pipeline_targets_and_order`, `importlib.import_module`, `relative_to`, `as_posix`, `all`, `is_file`, `test_definitions_live_in_their_task_modules`, `hasattr`, `not`, `exists`, `test_scripts_are_real_implementations_without_forwarding_layers`, `p.startswith`, `len`, `set`, `ast.parse`, `read_text`, `any`, `isinstance`, `ast.walk`, `test_local_import_targets_exist`, `bindings.values`, `target.startswith`, `target.split`, `ROOT.joinpath`, `with_suffix`, `parts.pop`, `test_full_image_backend_remains_shared_for_cpu_tiles`, `monkeypatch.setattr`, `np.indices`, `np.exp`, `np.array`, `data.build_rod`, `enumerate`, `SP.SparseImage`, `renderer.Noise`, `IG.start_values`, `torch.tensor`, `g0.items`, `ZP.FullFit`, `fit.evaluate`, `np.isfinite`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [tests/test_architecture.py:13](../../tests/test_architecture.py#L13) `sys.path.insert(0,str(ROOT))`
- [tests/test_architecture.py:19](../../tests/test_architecture.py#L19) `baseline=json.loads(FIXTURE.read_text(encoding='utf8'))`
- [tests/test_architecture.py:49](../../tests/test_architecture.py#L49) `baseline=json.loads(FIXTURE.read_text(encoding='utf8'))`
- [tests/test_architecture.py:53](../../tests/test_architecture.py#L53) `tree=ast.parse((ROOT/path).read_text(encoding='utf8'))`
- [tests/test_architecture.py:61](../../tests/test_architecture.py#L61) `baseline=json.loads(FIXTURE.read_text(encoding='utf8'))`
- [tests/test_architecture.py:63](../../tests/test_architecture.py#L63) `tree=ast.parse((ROOT/path).read_text(encoding='utf8'))`
- [tests/test_architecture.py:76](../../tests/test_architecture.py#L76) `monkeypatch.setattr(B,'DEVICE','cpu')`

## tests/test_validation.py

- Modul: `tests.test_validation`; 1299 Textzeilen.
- Ziel: `tests/test_validation.py`.
- Einstieg: Kein __main__-Guard erkannt; Bibliothek/Test/Hilfsmodul.
- Testbezüge (lexikalische Kandidaten): Keine direkte Importzeile erkannt; indirekte Abdeckung unbekannt.
- Migration: Niedrig bis mittel; Import-/Fixturepfade anpassen, Assertions behalten. Automatisierbar: Pfadzuordnung teilweise; fachliche Zusammenführung nein.

Zweck, Einheiten und wissenschaftliche Methoden laut Quelle:

```text
Validation of every numerical building block against known answers (synthetic data only,
nothing is written to the results folder). Run: .venv\\Scripts\\python.exe -m pytest tests -s
Each test prints the recovered versus the true value.
```

Definitionen (inklusive Methoden und lokaler Funktionen):

- [tests/test_validation.py:26](../../tests/test_validation.py#L26) — `def make_net(box, lines, radius):` (bis Zeile 30).
- [tests/test_validation.py:31](../../tests/test_validation.py#L31) — `def per_axis_ratio(res, fit_from=0.25, n_boot=100):` (bis Zeile 45).
- [tests/test_validation.py:46](../../tests/test_validation.py#L46) — `def test_distance_field_line():` (bis Zeile 58).
- [tests/test_validation.py:59](../../tests/test_validation.py#L59) — `def test_full_field_matches_exact():` (bis Zeile 70).
- [tests/test_validation.py:71](../../tests/test_validation.py#L71) — `def test_free_diffusion():` (bis Zeile 80).
- [tests/test_validation.py:82](../../tests/test_validation.py#L82) — `def test_cylinder_array_rayleigh(sigma):` (bis Zeile 100).
- [tests/test_validation.py:101](../../tests/test_validation.py#L101) — `def test_cubic_lattice_geometry():` (bis Zeile 122).
- [tests/test_validation.py:123](../../tests/test_validation.py#L123) — `def test_ogston_accessible_fraction():` (bis Zeile 143).
- [tests/test_validation.py:144](../../tests/test_validation.py#L144) — `def test_sem_depth_single_fibril():` (bis Zeile 156).
- [tests/test_validation.py:157](../../tests/test_validation.py#L157) — `def test_hypopy_local_thickness_disk():` (bis Zeile 167).
- [tests/test_validation.py:168](../../tests/test_validation.py#L168) — `def test_brinkman_limits():` (bis Zeile 172).
- [tests/test_validation.py:175](../../tests/test_validation.py#L175) — `def _rod_crop(index, shape, lines, image=None):` (bis Zeile 183).
- [tests/test_validation.py:184](../../tests/test_validation.py#L184) — `def _render_np(spec, g_nat, crop, knots_list, b, noise, z_ref=0.0):` (bis Zeile 196).
- [tests/test_validation.py:197](../../tests/test_validation.py#L197) — `def test_rod_renderer_gaussian_profile():` (bis Zeile 217).
- [tests/test_validation.py:218](../../tests/test_validation.py#L218) — `def test_rod_renderer_censored_mean():` (bis Zeile 231).
- [tests/test_validation.py:232](../../tests/test_validation.py#L232) — `def test_rod_renderer_cylinder_quadrature():` (bis Zeile 249).
- [tests/test_validation.py:250](../../tests/test_validation.py#L250) — `def test_rod_renderer_occlusion():` (bis Zeile 267).
- [tests/test_validation.py:268](../../tests/test_validation.py#L268) — `def _synthetic_scene(seed=0, spec="exp", g=None):` (bis Zeile 289).
- [tests/test_validation.py:290](../../tests/test_validation.py#L290) — `def test_rod_depth_scale_symmetry():` (bis Zeile 314).
- [tests/test_validation.py:315](../../tests/test_validation.py#L315) — `def test_rod_depth_recovery_fixed_renderer():` (bis Zeile 334).
- [tests/test_validation.py:335](../../tests/test_validation.py#L335) — `def _relative_depths(cts, scenes, truth):` (bis Zeile 343).
- [tests/test_validation.py:345](../../tests/test_validation.py#L345) — `def test_rod_calibration_recovers_renderer(spec):` (bis Zeile 364).
- [tests/test_validation.py:370](../../tests/test_validation.py#L370) — `def _sparse_image(shape, lines, image=None, noise=None):` (bis Zeile 379).
- [tests/test_validation.py:380](../../tests/test_validation.py#L380) — `def _render_sparse(si, knots_list, b, spec="lin", g=None):` (bis Zeile 392).
- [tests/test_validation.py:393](../../tests/test_validation.py#L393) — `def test_sparse_renderer_matches_dense():` (bis Zeile 410).
- [tests/test_validation.py:411](../../tests/test_validation.py#L411) — `def test_centerlines_synthetic():` (bis Zeile 441).
- [tests/test_validation.py:442](../../tests/test_validation.py#L442) — `def test_sparse_fit_recovers_depths():` (bis Zeile 471).
- [tests/test_validation.py:472](../../tests/test_validation.py#L472) — `def test_scale_from_crossings():` (bis Zeile 489).
- [tests/test_validation.py:490](../../tests/test_validation.py#L490) — `def _wlc(n, lp, step, dims, rng):` (bis Zeile 510).
- [tests/test_validation.py:512](../../tests/test_validation.py#L512) — `def test_persistence_wlc(dims):` (bis Zeile 522).
- [tests/test_validation.py:523](../../tests/test_validation.py#L523) — `def test_fibril_linking_uses_depth():` (bis Zeile 540).
- [tests/test_validation.py:541](../../tests/test_validation.py#L541) — `def test_persistence_with_centreline_noise():` (bis Zeile 552).
- [tests/test_validation.py:553](../../tests/test_validation.py#L553) — `def test_pores3d_known_answers():` (bis Zeile 572).
- [tests/test_validation.py:573](../../tests/test_validation.py#L573) — `def test_adhesion_brings_crossing_into_contact():` (bis Zeile 605).
- [tests/test_validation.py:585](../../tests/test_validation.py#L585) — `def min_gap(f):` (bis Zeile 588).
- [tests/test_validation.py:606](../../tests/test_validation.py#L606) — `def test_threshold_rule_masks():` (bis Zeile 630).
- [tests/test_validation.py:631](../../tests/test_validation.py#L631) — `def test_spt_pipeline_free_diffusion():` (bis Zeile 650).
- [tests/test_validation.py:651](../../tests/test_validation.py#L651) — `def test_spt_motion_blur_and_user_pipeline():` (bis Zeile 673).
- [tests/test_validation.py:674](../../tests/test_validation.py#L674) — `def _dyn_chains(n_chains, n_beads, spacing, box, b=3.0, r=4.5, offset=(0.0, 0.0, 0.0)):` (bis Zeile 686).
- [tests/test_validation.py:687](../../tests/test_validation.py#L687) — `def test_dynamic_free_sphere_and_bending():` (bis Zeile 716).
- [tests/test_validation.py:717](../../tests/test_validation.py#L717) — `def test_dynamic_bonds_open_only_with_probability():` (bis Zeile 737).
- [tests/test_validation.py:738](../../tests/test_validation.py#L738) — `def test_joint_bse_se_fit_recovers_depths_and_q():` (bis Zeile 773).
- [tests/test_validation.py:774](../../tests/test_validation.py#L774) — `def test_iterative_fibres_link_prune_and_length():` (bis Zeile 822).
- [tests/test_validation.py:823](../../tests/test_validation.py#L823) — `def test_fibre_tails_and_fixed_residual_measure():` (bis Zeile 863).
- [tests/test_validation.py:864](../../tests/test_validation.py#L864) — `def test_clip_lines_to_window():` (bis Zeile 885).
- [tests/test_validation.py:886](../../tests/test_validation.py#L886) — `def test_printmodel_tube_volume_groups_pillars_and_closed_mesh():` (bis Zeile 942).
- [tests/test_validation.py:943](../../tests/test_validation.py#L943) — `def test_pore_network_two_spheres_and_neck():` (bis Zeile 964).
- [tests/test_validation.py:965](../../tests/test_validation.py#L965) — `def test_interactive_fibril_length_depth_scale_and_pores():` (bis Zeile 999).
- [tests/test_validation.py:1000](../../tests/test_validation.py#L1000) — `def test_tiff_pixel_size_without_fei(tmp_path):` (bis Zeile 1018).
- [tests/test_validation.py:1019](../../tests/test_validation.py#L1019) — `def test_apartment_field_doors_and_winding():` (bis Zeile 1048).
- [tests/test_validation.py:1049](../../tests/test_validation.py#L1049) — `def test_apartment_bd_slit_two_thirds():` (bis Zeile 1070).
- [tests/test_validation.py:1071](../../tests/test_validation.py#L1071) — `def test_expand_junctions_crossing_and_parallel_run():` (bis Zeile 1088).
- [tests/test_validation.py:1089](../../tests/test_validation.py#L1089) — `def test_expand_chain_slack_then_uniform_stretch():` (bis Zeile 1112).
- [tests/test_validation.py:1113](../../tests/test_validation.py#L1113) — `def test_expand_free_chains_periodic_volume_fraction():` (bis Zeile 1132).
- [tests/test_validation.py:1133](../../tests/test_validation.py#L1133) — `def test_expand_z_tilted_chain_contact_kept_and_lambda_for_phi():` (bis Zeile 1164).
- [tests/test_validation.py:1165](../../tests/test_validation.py#L1165) — `def test_expand_jacobian_against_finite_differences():` (bis Zeile 1194).
- [tests/test_validation.py:1195](../../tests/test_validation.py#L1195) — `def _stroke_image(lines, amps, shape, px, sigma_nm, bg, noise_ab, seed):` (bis Zeile 1208).
- [tests/test_validation.py:1209](../../tests/test_validation.py#L1209) — `def test_fit_position_two_crossing_rods_displaced():` (bis Zeile 1237).
- [tests/test_validation.py:1238](../../tests/test_validation.py#L1238) — `def test_bright_bridge_links_only_under_a_brighter_fibril():` (bis Zeile 1268).
- [tests/test_validation.py:1269](../../tests/test_validation.py#L1269) — `def test_sparse_renderer_step_recovers_width_and_brightness():` (bis Zeile 1299).

Importe (deklarierte, Verwendung nicht garantiert):

- [tests/test_validation.py:6](../../tests/test_validation.py#L6) `from __future__ import annotations`
- [tests/test_validation.py:8](../../tests/test_validation.py#L8) `import sys`
- [tests/test_validation.py:9](../../tests/test_validation.py#L9) `import warnings`
- [tests/test_validation.py:10](../../tests/test_validation.py#L10) `from pathlib import Path`
- [tests/test_validation.py:12](../../tests/test_validation.py#L12) `import numpy as np`
- [tests/test_validation.py:13](../../tests/test_validation.py#L13) `import pytest`
- [tests/test_validation.py:18](../../tests/test_validation.py#L18) `from hydrosim import diffusion, field, geometry, sem  # noqa: E402`
- [tests/test_validation.py:19](../../tests/test_validation.py#L19) `from hydrosim.network import Network, NetworkParams  # noqa: E402`
- [tests/test_validation.py:20](../../tests/test_validation.py#L20) `import hydrosim.recon.backend_full as B`
- [tests/test_validation.py:21](../../tests/test_validation.py#L21) `import hydrosim.recon.initial_guess as IG`
- [tests/test_validation.py:22](../../tests/test_validation.py#L22) `import hydrosim.recon.initial_guess_full as IGF`
- [tests/test_validation.py:23](../../tests/test_validation.py#L23) `import hydrosim.recon.z_placement as ZP`
- [tests/test_validation.py:61](../../tests/test_validation.py#L61) `from hydrosim.network import build_network`
- [tests/test_validation.py:159](../../tests/test_validation.py#L159) `from hydrosim.hypopy_bridge import batch_unthresholded`
- [tests/test_validation.py:176](../../tests/test_validation.py#L176) `from hydrosim import config as C`
- [tests/test_validation.py:177](../../tests/test_validation.py#L177) `from hydrosim.recon import data`
- [tests/test_validation.py:185](../../tests/test_validation.py#L185) `import torch`
- [tests/test_validation.py:186](../../tests/test_validation.py#L186) `from hydrosim.recon import model as M, renderer as RD`
- [tests/test_validation.py:201](../../tests/test_validation.py#L201) `from hydrosim.recon import renderer as RD`
- [tests/test_validation.py:202](../../tests/test_validation.py#L202) `from hydrosim import config as C`
- [tests/test_validation.py:220](../../tests/test_validation.py#L220) `import torch`
- [tests/test_validation.py:221](../../tests/test_validation.py#L221) `from hydrosim.recon import renderer as RD`
- [tests/test_validation.py:235](../../tests/test_validation.py#L235) `import torch`
- [tests/test_validation.py:236](../../tests/test_validation.py#L236) `from scipy.stats import norm`
- [tests/test_validation.py:237](../../tests/test_validation.py#L237) `from hydrosim.recon import renderer as RD`
- [tests/test_validation.py:252](../../tests/test_validation.py#L252) `from hydrosim import config as C`
- [tests/test_validation.py:253](../../tests/test_validation.py#L253) `from hydrosim.recon import renderer as RD`
- [tests/test_validation.py:271](../../tests/test_validation.py#L271) `from hydrosim.recon import renderer as RD`
- [tests/test_validation.py:293](../../tests/test_validation.py#L293) `import torch`
- [tests/test_validation.py:294](../../tests/test_validation.py#L294) `from hydrosim.recon import model as M, renderer as RD`
- [tests/test_validation.py:318](../../tests/test_validation.py#L318) `from hydrosim.recon import model as M, optimize as OP, renderer as RD`
- [tests/test_validation.py:349](../../tests/test_validation.py#L349) `from hydrosim.recon import optimize as OP, renderer as RD`
- [tests/test_validation.py:371](../../tests/test_validation.py#L371) `from hydrosim import config as C`
- [tests/test_validation.py:372](../../tests/test_validation.py#L372) `from hydrosim.recon import data, renderer_sparse as SP, renderer as RD`
- [tests/test_validation.py:381](../../tests/test_validation.py#L381) `import torch`
- [tests/test_validation.py:382](../../tests/test_validation.py#L382) `from hydrosim.recon import model as M, renderer_sparse as SP`
- [tests/test_validation.py:397](../../tests/test_validation.py#L397) `from hydrosim.recon import renderer as RD`
- [tests/test_validation.py:415](../../tests/test_validation.py#L415) `from hydrosim import config as C`
- [tests/test_validation.py:416](../../tests/test_validation.py#L416) `from hydrosim.recon import centerlines as CL, renderer as RD`
- [tests/test_validation.py:433](../../tests/test_validation.py#L433) `from hydrosim.recon.data import resample`
- [tests/test_validation.py:434](../../tests/test_validation.py#L434) `from scipy.spatial import cKDTree`
- [tests/test_validation.py:445](../../tests/test_validation.py#L445) `import torch`
- [tests/test_validation.py:446](../../tests/test_validation.py#L446) `from hydrosim.recon import renderer_sparse as SP, renderer as RD`
- [tests/test_validation.py:476](../../tests/test_validation.py#L476) `from hydrosim.recon import scale`
- [tests/test_validation.py:515](../../tests/test_validation.py#L515) `from hydrosim.recon import fibrils as FB`
- [tests/test_validation.py:526](../../tests/test_validation.py#L526) `from types import SimpleNamespace`
- [tests/test_validation.py:527](../../tests/test_validation.py#L527) `from hydrosim.recon import fibrils as FB`
- [tests/test_validation.py:528](../../tests/test_validation.py#L528) `from hydrosim.recon.data import resample`
- [tests/test_validation.py:544](../../tests/test_validation.py#L544) `from hydrosim.recon import fibrils as FB`
- [tests/test_validation.py:557](../../tests/test_validation.py#L557) `from hydrosim.recon import pores3d as P3`
- [tests/test_validation.py:578](../../tests/test_validation.py#L578) `from hydrosim.network import adhere_crossings, closest_segments`
- [tests/test_validation.py:611](../../tests/test_validation.py#L611) `from hydrosim.segmentation import calibrate_threshold, rule_mask`
- [tests/test_validation.py:635](../../tests/test_validation.py#L635) `from hydrosim import spt`
- [tests/test_validation.py:655](../../tests/test_validation.py#L655) `from hydrosim import spt`
- [tests/test_validation.py:690](../../tests/test_validation.py#L690) `from hydrosim import dynamic as DY`
- [tests/test_validation.py:720](../../tests/test_validation.py#L720) `from hydrosim import dynamic as DY`
- [tests/test_validation.py:741](../../tests/test_validation.py#L741) `import torch`
- [tests/test_validation.py:742](../../tests/test_validation.py#L742) `from hydrosim.recon import joint as JT, renderer as RD, renderer_sparse as SP`
- [tests/test_validation.py:778](../../tests/test_validation.py#L778) `import torch`
- [tests/test_validation.py:779](../../tests/test_validation.py#L779) `from hydrosim import config as C`
- [tests/test_validation.py:780](../../tests/test_validation.py#L780) `from hydrosim.recon import fibres_iter as FI, model as M, renderer as RD, renderer_sparse as SP`
- [tests/test_validation.py:828](../../tests/test_validation.py#L828) `from hydrosim import config as C`
- [tests/test_validation.py:829](../../tests/test_validation.py#L829) `from hydrosim.recon import data, fibres_iter as FI, renderer as RD`
- [tests/test_validation.py:867](../../tests/test_validation.py#L867) `from hydrosim.recon.joint import clip_lines`
- [tests/test_validation.py:891](../../tests/test_validation.py#L891) `import cc3d`
- [tests/test_validation.py:892](../../tests/test_validation.py#L892) `import pyvista as pv`
- [tests/test_validation.py:893](../../tests/test_validation.py#L893) `from hydrosim import printmodel as PM`
- [tests/test_validation.py:948](../../tests/test_validation.py#L948) `from scipy import ndimage as ndi`
- [tests/test_validation.py:949](../../tests/test_validation.py#L949) `from hydrosim import geometry as G`
- [tests/test_validation.py:972](../../tests/test_validation.py#L972) `from hydrosim.recon import interactive as IA`
- [tests/test_validation.py:1004](../../tests/test_validation.py#L1004) `import tifffile`
- [tests/test_validation.py:1005](../../tests/test_validation.py#L1005) `from hydrosim.recon import pipeline`
- [tests/test_validation.py:1025](../../tests/test_validation.py#L1025) `from hydrosim import apartment as ap`
- [tests/test_validation.py:1054](../../tests/test_validation.py#L1054) `from hydrosim import apartment as ap`
- [tests/test_validation.py:1075](../../tests/test_validation.py#L1075) `from hydrosim import expand as E`
- [tests/test_validation.py:1093](../../tests/test_validation.py#L1093) `from hydrosim import expand as E`
- [tests/test_validation.py:1116](../../tests/test_validation.py#L1116) `from hydrosim import expand as E`
- [tests/test_validation.py:1139](../../tests/test_validation.py#L1139) `from hydrosim import expand as E`
- [tests/test_validation.py:1168](../../tests/test_validation.py#L1168) `from hydrosim import expand as E`
- [tests/test_validation.py:1197](../../tests/test_validation.py#L1197) `from scipy.spatial import cKDTree`
- [tests/test_validation.py:1213](../../tests/test_validation.py#L1213) `from scipy.spatial import cKDTree`
- [tests/test_validation.py:1214](../../tests/test_validation.py#L1214) `from hydrosim.recon import position as PS`
- [tests/test_validation.py:1215](../../tests/test_validation.py#L1215) `from hydrosim.recon.data import resample`
- [tests/test_validation.py:1241](../../tests/test_validation.py#L1241) `from hydrosim import config as C`
- [tests/test_validation.py:1242](../../tests/test_validation.py#L1242) `from scipy import ndimage as ndi`
- [tests/test_validation.py:1243](../../tests/test_validation.py#L1243) `from hydrosim.recon import fibres_iter as FI`
- [tests/test_validation.py:1273](../../tests/test_validation.py#L1273) `import torch`
- [tests/test_validation.py:1274](../../tests/test_validation.py#L1274) `from hydrosim.recon import model as M, renderer_sparse as SP, renderer as RD`

Aufrufkandidaten (intern und extern; Aliasauflösung nicht vollständig):

`answers`, `sys.path.insert`, `str`, `Path`, `resolve`, `warnings.filterwarnings`, `make_net`, `NetworkParams`, `tuple`, `Network`, `np.asarray`, `np.full`, `len`, `per_axis_ratio`, `astype`, `np.random.default_rng`, `range`, `np.polyfit`, `out.append`, `f`, `d2.mean`, `err.append`, `np.std`, `rng.integers`, `mean`, `test_distance_field_line`, `field.distance_field`, `np.meshgrid`, `np.arange`, `np.hypot`, `np.minimum`, `np.abs`, `max`, `print`, `test_full_field_matches_exact`, `field`, `build_network`, `field.full_field`, `field.field_with_full_range`, `test_free_diffusion`, `diffusion.simulate`, `diffusion.d_eff_ratio`, `abs`, `pytest.mark.parametrize`, `test_cylinder_array_rayleigh`, `cylinders`, `np.sqrt`, `int`, `test_cubic_lattice_geometry`, `sqrt`, `np.array`, `geometry.throat_radius`, `F.max`, `nm`, `np.all`, `test_ogston_accessible_fraction`, `lines`, `P`, `exp`, `rng.uniform`, `p.copy`, `lines.append`, `in`, `float`, `np.mean`, `np.exp`, `test_sem_depth_single_fibril`, `fibril`, `face`, `sem.cast_depth`, `min`, `np.isinf`, `test_hypopy_local_thickness_disk`, `lt.summary`, `lt.local_thickness`, `px`, `test_brinkman_limits`, `diffusion.brinkman_factor`, `_rod_crop`, `data.build_rod`, `enumerate`, `np.zeros`, `data.Crop`, `np.ones`, `_render_np`, `RD.CropTensors`, `torch.zeros`, `torch.as_tensor`, `M.Scene`, `torch.tensor`, `M.unconstrained`, `torch.no_grad`, `RD.render`, `M.natural`, `numpy`, `test_rod_renderer_gaussian_profile`, `b`, `RD.Noise`, `counts`, `true.max`, `test_rod_renderer_censored_mean`, `np.maximum`, `rng.normal`, `RD._phi_cdf`, `torch.exp`, `test_rod_renderer_cylinder_quadrature`, `profile`, `attenuation`, `A0`, `Phi`, `torch.linspace`, `RD.rod_terms`, `torch.zeros_like`, `norm.cdf`, `d.numpy`, `E.numpy`, `quadrature`, `alpha.numpy`, `test_rod_renderer_occlusion`, `upper`, `crossing`, `_synthetic_scene`, `list`, `np.linspace`, `zip`, `zf`, `noise.var`, `crops.append`, `truth.append`, `test_rod_depth_scale_symmetry`, `image`, `imgs.append`, `test_rod_depth_recovery_fixed_renderer`, `rods`, `IG.start_scene`, `OP.Fit`, `f.z_step`, `errs.append`, `z_fit.mean`, `z_true.mean`, `_relative_depths`, `test_rod_calibration_recovers_renderer`, `fixed`, `point`, `OP.calibrate`, `OP.natural_numpy`, `fit`, `_sparse_image`, `SP.SparseImage`, `_render_sparse`, `torch.full`, `g.items`, `SP.render`, `cpu`, `test_sparse_renderer_matches_dense`, `offs`, `dense.max`, `test_centerlines_synthetic`, `np.column_stack`, `np.sin`, `curved.tolist`, `CL.extract`, `CL.compare_to_manual`, `all`, `resample`, `cKDTree`, `query`, `test_sparse_fit_recovers_depths`, `_G_FULL.items`, `IGF.start_values`, `ZP.FullFit`, `fit.optimise`, `fit.bg.mean`, `test_scale_from_crossings`, `crossings`, `c`, `rng.random`, `np.where`, `rng.exponential`, `scale.fit`, `_wlc`, `np.cos`, `np.linalg.norm`, `P.append`, `test_persistence_wlc`, `FB.persistence`, `test_fibril_linking_uses_depth`, `SimpleNamespace`, `seg`, `FB.link`, `zl`, `any`, `link`, `test_persistence_with_centreline_noise`, `chains`, `test_pores3d_known_answers`, `lattice`, `P3.slab_field`, `P3.local_thickness`, `round`, `test_adhesion_brings_crossing_into_contact`, `touch`, `np.full_like`, `np.stack`, `min_gap`, `np.repeat`, `np.tile`, `closest_segments`, `adhere_crossings`, `test_threshold_rule_masks`, `layer`, `deeper`, `footprints`, `rule_mask`, `calibrate_threshold`, `test_spt_pipeline_free_diffusion`, `pipeline`, `s`, `spt.simulate_tracks`, `spt.analyse`, `spt.tracks_dataframe`, `test_spt_motion_blur_and_user_pipeline`, `exposure`, `D`, `model`, `np.sum`, `spt.analyse_blur`, `_dyn_chains`, `pos.append`, `chain.append`, `idx.append`, `np.vstack`, `np.concatenate`, `test_dynamic_free_sphere_and_bending`, `coth`, `DY.run_arrays`, `DY.msd_analysis`, `np.diff`, `cos.append`, `np.tanh`, `test_dynamic_bonds_open_only_with_probability`, `contact`, `open`, `DY.initial_bonds`, `sum`, `bonds.copy`, `test_joint_bse_se_fit_recovers_depths_and_q`, `g_s.items`, `JT.JointFit`, `test_iterative_fibres_link_prune_and_length`, `fibre`, `reservoir`, `decoy`, `FI.chain_units`, `sorted`, `FI.length_nm`, `FI.build_fibre_rods`, `FI.make_fit`, `FI.metrics`, `FI.prune`, `np.argmax`, `np.median`, `np.round`, `tolist`, `keep.tolist`, `keep.sum`, `test_fibre_tails_and_fixed_residual_measure`, `FI.extend_to_min`, `np.ptp`, `FI.fixed_mask`, `m.sum`, `FI.residual_stats`, `test_clip_lines_to_window`, `edges`, `clip_lines`, `np.allclose`, `np.interp`, `assert`, `and`, `test_printmodel_tube_volume_groups_pillars_and_closed_mesh`, `L`, `surface`, `PM.Grid`, `PM.tubes_sdf`, `np.argmin`, `plate`, `PM.fibre_groups`, `lab.tolist`, `grounded.tolist`, `PM.sink_for_groups`, `groups`, `stand.tolist`, `stand.sum`, `PM.box_sdf`, `PM.stamp_cylinder`, `F.copy`, `PM.cylinder_sdf`, `np.array_equal`, `cc3d.connected_components`, `PM.surface`, `pv.PolyData`, `ravel`, `points`, `PM.weld`, `m2.decimate`, `PM.fill_cavities`, `connectivity`, `shell`, `test_pore_network_two_spheres_and_neck`, `pores`, `G.pore_network`, `ndi.distance_transform_edt`, `np.sort`, `test_interactive_fibril_length_depth_scale_and_pores`, `reconstruction`, `k`, `IA.Recon`, `IA.fibrils`, `IA.depth_factor`, `IA.polylines`, `IA.pores`, `test_tiff_pixel_size_without_fei`, `TIFFs`, `cm`, `inch`, `tifffile.imwrite`, `pipeline.load_image`, `pytest.raises`, `test_apartment_field_doors_and_winding`, `apartment`, `border`, `width`, `span`, `x`, `ap.Plan`, `ap.voxels`, `ap.distance_field`, `voxel`, `centre`, `ap._windings`, `np.isnan`, `ap._percolates`, `ap.make_plan`, `p.areas_m2`, `a.min`, `a.max`, `test_apartment_bd_slit_two_thirds`, `BD`, `ceiling`, `slab`, `test_expand_junctions_crossing_and_parallel_run`, `zone`, `E.build`, `E.junction_nodes`, `junction`, `deg.tolist`, `junctions`, `test_expand_chain_slack_then_uniform_stretch`, `chain`, `E.expand`, `test_expand_free_chains_periodic_volume_fraction`, `curves.append`, `test_expand_z_tilted_chain_contact_kept_and_lambda_for_phi`, `A`, `box`, `lambda_z_for_phi`, `E.topology`, `E.expand_z`, `E.volume_fraction_z`, `E.metrics_z`, `E.lambda_z_for_phi`, `test_expand_jacobian_against_finite_differences`, `expand`, `np.cumsum`, `E._weights`, `E._jacobian`, `E._parts`, `toarray`, `E._residual_vector`, `np.zeros_like`, `X.copy`, `Xp.reshape`, `Xm.reshape`, `E._gradient`, `_stroke_image`, `strokes`, `polylines`, `ii.ravel`, `jj.ravel`, `np.clip`, `reshape`, `test_fit_position_two_crossing_rods_displaced`, `fibrils`, `start.append`, `PS.shift_line`, `PS.fit_position`, `rms`, `test_bright_bridge_links_only_under_a_brighter_fibril`, `gap`, `ndi.gaussian_filter`, `b.max`, `normal`, `FI.bright_bridge`, `acc`, `test_sparse_renderer_step_recovers_width_and_brightness`, `k_fixed`, `knots.clone`, `fit.renderer`, `items`

Ein-/Ausgabe- und Seiteneffekt-Fundstellen (Lesen/Schreiben aus konkretem Ausdruck ablesen):

- [tests/test_validation.py:15](../../tests/test_validation.py#L15) `sys.path.insert(0, str(Path(__file__).resolve().parents[1]))`
- [tests/test_validation.py:105](../../tests/test_validation.py#L105) `# 3 x 3 x 3 cells so that the open-box spanning test sees a periodic lattice`
- [tests/test_validation.py:719](../../tests/test_validation.py#L719) `pair stays within the bond distance; with p_open = 1 bonds open (and re-form, new partners allowed)."""`
- [tests/test_validation.py:890](../../tests/test_validation.py#L890) `one connected solid and a closed marching-cubes surface (no open edges)."""`
- [tests/test_validation.py:924](../../tests/test_validation.py#L924) `print(f"components {ncomp}, triangles {len(f)}, open edges {mesh.n_open_edges}")`
- [tests/test_validation.py:939](../../tests/test_validation.py#L939) `print(f"grid on the faces: open edges {m2.n_open_edges}")`
- [tests/test_validation.py:1007](../../tests/test_validation.py#L1007) `tifffile.imwrite(tmp_path / "cm.tif", a, resolution=(55598.489, 55598.489), resolutionunit="CENTIMETER")`
- [tests/test_validation.py:1008](../../tests/test_validation.py#L1008) `tifffile.imwrite(tmp_path / "um.tif", a, imagej=True, resolution=(1 / 0.18, 1 / 0.18), metadata={"unit": "micron"})`
- [tests/test_validation.py:1009](../../tests/test_validation.py#L1009) `tifffile.imwrite(tmp_path / "dpi.tif", a, resolution=(192.0, 192.0), resolutionunit="INCH")`

