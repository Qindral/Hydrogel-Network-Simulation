# Zusätzliche statische Kandidaten

Diese Liste ist keine Löschfreigabe. Konfidenz mittel für fehlende lexikalische Verwendung im jeweiligen Modul, niedrig für tatsächliche Entbehrlichkeit (Re-Exports, Seiteneffektimporte und dynamische Zugriffe möglich). Ruff/Vulture nicht ausgeführt.

| Datei | Zeile | Binding | Import |
|---|---:|---|---|
| hydrosim/recon/optimize.py | 17 | `CropTensors` | `from .renderer import DEVICE, DT, CropTensors, render` |
| hydrosim/recon/report.py | 16 | `OP` | `from . import optimize as OP` |
| hydrosim/recon/synthetic.py | 23 | `wrap` | `from ..network import Network, resample, wrap` |
| hydrosim/recon/truthcheck.py | 13 | `C` | `from .. import config as C` |
| scripts/diffusion/amsden_fit.py | 31 | `OptimizeWarning` | `from scipy.optimize import OptimizeWarning, curve_fit` |
| scripts/historical_fits/network_states.py | 31 | `os` | `import os` |
| scripts/historical_fits/sem_parameter_refine.py | 64 | `batch_unthresholded` | `from hydrosim.hypopy_bridge import batch_unthresholded, hypopy_metrics` |
| scripts/reconstruction/sem_fibres_convergence.py | 32 | `SP` | `from hydrosim.recon import data, fibres_iter as FI, renderer_sparse as SP` |

Nichtverwendete lokale Variablen und Attribute konnten ohne Scope-/AST-Analyse nicht zuverlässig bestimmt werden.

## Erkannte identische normalisierte Körper

### hydrosim/expand.py:183 find / hydrosim/recon/report_batch.py:269 find

```python
while parent[i] != i:
parent[i] = parent[parent[i]]
i = parent[i]
return i
```

Textgleichheit belegt; Defaults, globale Bindungen, Closures und wissenschaftliche Äquivalenz nicht dadurch bewiesen.

### hydrosim/recon/backend_full.py:13 _t / hydrosim/recon/renderer.py:37 _t

```python
return torch.as_tensor(np.asarray(a), dtype=dtype, device=DEVICE)
```

Textgleichheit belegt; Defaults, globale Bindungen, Closures und wissenschaftliche Äquivalenz nicht dadurch bewiesen.

### hydrosim/recon/pipeline.py:89 _wq / hydrosim/recon/report_recal.py:30 _wq

```python
o = np.argsort(x)
return float(np.interp(q, np.cumsum(w[o]) / w.sum(), x[o]))
```

Textgleichheit belegt; Defaults, globale Bindungen, Closures und wissenschaftliche Äquivalenz nicht dadurch bewiesen.

### scripts/diffusion/cube_complete_run.py:32 cache / scripts/figures/figures_cube.py:49 cache

```python
with open(C.CACHE_DIR / f"cube_{C.CUBE_STATE}_{stage}.pkl", "rb") as fh:
return pickle.load(fh)
```

Textgleichheit belegt; Defaults, globale Bindungen, Closures und wissenschaftliche Äquivalenz nicht dadurch bewiesen.

### scripts/expansion/expansion_diffusion.py:82 xi / scripts/expansion/expansion_z_diffusion.py:54 xi

```python
q = s.get(key)
return None if not q else {"xi_nm": q["xi_nm"], "xi_err_nm": q["xi_err_nm"], "r_f_nm": q["r_f_nm"], "diameters_nm": q["diameters_nm"]}
```

Textgleichheit belegt; Defaults, globale Bindungen, Closures und wissenschaftliche Äquivalenz nicht dadurch bewiesen.

### scripts/figures/figures.py:122 _crop / scripts/figures/figures_cube.py:71 _crop

```python
h, w = a.shape[:2]
r0, c0 = (h - CROP[0]) // 2, (w - CROP[1]) // 2
return a[r0:r0 + CROP[0], c0:c0 + CROP[1]]
```

Textgleichheit belegt; Defaults, globale Bindungen, Closures und wissenschaftliche Äquivalenz nicht dadurch bewiesen.

### scripts/figures/figures_cube_particles.py:30 user_amsden / scripts/figures/figures_diffusion_chapter.py:37 user_amsden

```python
for p in (C.HYDRO_ANALYSIS_ROOT, C.HYDRO_ANALYSIS_ROOT / "hydro_analysis" / "MSD_Trackmate"):
if str(p) not in sys.path:
sys.path.insert(0, str(p))
import MSD_Deff_over_D0_vs_Size_20mg_Amsden as A
return A
```

Textgleichheit belegt; Defaults, globale Bindungen, Closures und wissenschaftliche Äquivalenz nicht dadurch bewiesen.

### scripts/networks/cube_calibration.py:44 log / scripts/networks/cube_measured.py:48 log

```python
line = f"[{time.strftime('%H:%M:%S')}] {msg}"
print(line, flush=True)
LOG.append(line)
OUT.mkdir(parents=True, exist_ok=True)
(OUT / "run_log.txt").write_text("\n".join(LOG) + "\n", encoding="utf-8")
```

Textgleichheit belegt; Defaults, globale Bindungen, Closures und wissenschaftliche Äquivalenz nicht dadurch bewiesen.

### scripts/printing/cube_print_pores.py:37 log / scripts/printing/sem_print_model.py:37 log / scripts/reconstruction/sem_fibres_iterative.py:43 log

```python
print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)
```

Textgleichheit belegt; Defaults, globale Bindungen, Closures und wissenschaftliche Äquivalenz nicht dadurch bewiesen.

### scripts/reconstruction/renderer_calibration_auto.py:58 log / scripts/reconstruction/renderer_calibration_image.py:49 log / scripts/reconstruction/sem_rod_calibration_iter1.py:50 log / scripts/reconstruction/sem_rod_full_image.py:50 log / scripts/reconstruction/sem_rod_full_recalibration.py:53 log

```python
line = f"[{time.strftime('%H:%M:%S')}] {msg}"
print(line, flush=True)
LOG.append(line)
(OUT / "run_log.txt").write_text("\n".join(LOG) + "\n", encoding="utf-8")
```

Textgleichheit belegt; Defaults, globale Bindungen, Closures und wissenschaftliche Äquivalenz nicht dadurch bewiesen.

### scripts/reconstruction/renderer_calibration_auto.py:65 cached / scripts/reconstruction/renderer_calibration_image.py:56 cached

```python
path = CACHE / f"{name}.pkl"
if path.exists():
return pickle.load(open(path, "rb"))
t0 = time.time()
res = fn()
pickle.dump(res, open(path, "wb"))
log(f"  stage {name}: {time.time() - t0:.0f} s")
return res
```

Textgleichheit belegt; Defaults, globale Bindungen, Closures und wissenschaftliche Äquivalenz nicht dadurch bewiesen.

### scripts/reconstruction/renderer_calibration_auto.py:81 rebuild / scripts/reconstruction/sem_rod_calibration_iter1.py:81 rebuild

```python
scenes = [M.Scene(torch.as_tensor(k, dtype=DT, device=DEVICE), ct.mask, torch.tensor(b, dtype=DT, device=DEVICE))
for k, b, ct in zip(st["knots"], st["b"], cts)]
return OP.Fit(st["spec"], cts, torch.as_tensor(st["gu"], dtype=DT, device=DEVICE), scenes, st["gauge"])
```

Textgleichheit belegt; Defaults, globale Bindungen, Closures und wissenschaftliche Äquivalenz nicht dadurch bewiesen.

### scripts/reconstruction/sem_rod_calibration_iter1.py:61 cached / scripts/reconstruction/sem_rod_full_image.py:61 cached / scripts/reconstruction/sem_rod_full_recalibration.py:64 cached

```python
path = CACHE / f"{name}.pkl"
if path.exists():
with open(path, "rb") as fh:
return pickle.load(fh)
t0 = time.time()
res = fn()
with open(path, "wb") as fh:
pickle.dump(res, fh)
log(f"  stage {name}: {time.time() - t0:.0f} s")
return res
```

Textgleichheit belegt; Defaults, globale Bindungen, Closures und wissenschaftliche Äquivalenz nicht dadurch bewiesen.