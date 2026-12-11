"""Verify physical separation without changing scientific functions or defaults."""
from __future__ import annotations
import ast
import importlib
import json
import runpy
import sys
from collections import Counter
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
FIXTURE=ROOT/'tests/fixtures/function_layout.json'
SUPPORT=runpy.run_path(str(Path(__file__).with_name('layout_support.py')))
ADDITIONS=json.loads((ROOT/'tests/fixtures/workflow_additions.json').read_text(encoding='utf8'))
# 2026-12-10: migrated files moved afterwards (tests/fixtures/workflow_relocations.json) are read at their new path
RELOCATED=json.loads((ROOT/'tests/fixtures/workflow_relocations.json').read_text(encoding='utf8'))['files']


def _sources(baseline):
    return [RELOCATED.get(p,p) for p in baseline['sources']]


def _listed_addition(origin):
    """Statements appended after the migration (tests/fixtures/workflow_additions.json): new parameters after the original
    statements of config.py and the listed known-answer tests in test_validation.py."""
    path,_,name=origin.rpartition(':')
    if path=='src/hydrosim/config.py':
        return name.isdigit() and int(name)>ADDITIONS['config']['original_raw_statements']
    if path=='tests/test_validation.py':
        return name in ADDITIONS['test_validation_functions']
    return False


def test_all_executable_statements_and_validation_preserved():
    baseline=json.loads(FIXTURE.read_text(encoding='utf8'))
    actual,origins=SUPPORT['inventory'](ROOT,_sources(baseline),baseline['moves'],baseline['module_renames'])
    expected=Counter(baseline['statements']); actual=Counter(actual)
    added=actual-expected
    assert not expected-actual, dict(missing=[(baseline['origins'].get(k),v) for k,v in (expected-actual).items()])
    assert all(all(_listed_addition(o) for o in origins[k]) for k in added), dict(added=[(origins[k],v) for k,v in added.items()])


def test_main_pipeline_targets_and_order():
    pipeline=importlib.import_module('scripts.reconstruction.run_pipeline')
    expected=['reconstruction/sem_rod_calibration_iter1.py','reconstruction/sem_rod_full_image.py',
              'reconstruction/sem_rod_full_recalibration.py','reconstruction/sem_rod_batch.py',
              'pores/sem_rod_pores3d.py','reconstruction/report.py']
    assert [(pipeline.HERE/name).resolve().relative_to(ROOT/'scripts').as_posix() for name,_ in pipeline.STEPS]==expected
    assert all((pipeline.HERE/name).is_file() for name,_ in pipeline.STEPS)


def test_definitions_live_in_their_task_modules():
    from hydrosim.recon import initial_guess, initial_guess_full, renderer_sparse, z_placement, uncertainty
    from hydrosim import hypopy_bridge, transport_analysis
    assert initial_guess.start_scene.__module__=='hydrosim.recon.initial_guess'
    assert initial_guess_full.start_values.__module__=='hydrosim.recon.initial_guess_full'
    assert renderer_sparse.render.__module__=='hydrosim.recon.renderer_sparse'
    assert z_placement.FullFit.__module__=='hydrosim.recon.z_placement'
    assert uncertainty.laplace.__module__=='hydrosim.recon.uncertainty'
    assert hypopy_bridge.cross_sections.__module__=='hydrosim.hypopy_bridge'
    assert transport_analysis.fit_amsden.__module__=='hydrosim.transport_analysis'
    assert not hasattr(renderer_sparse,'FullFit') and not hasattr(renderer_sparse,'start_values')
    assert not (ROOT/'src/hydrosim/recon/sparse.py').exists()


def test_scripts_are_real_implementations_without_forwarding_layers():
    baseline=json.loads(FIXTURE.read_text(encoding='utf8'))
    paths=[p for p in _sources(baseline) if p.startswith('scripts/')]
    assert len(paths)==len(set(paths))
    actual={p.relative_to(ROOT).as_posix() for p in (ROOT/'scripts').rglob('*.py') if any(isinstance(n,ast.If) and '__name__' in ast.unparse(n.test) for n in ast.parse(p.read_text(encoding='utf8')).body)}
    assert set(paths)|set(ADDITIONS['scripts'])==actual
    for path in paths+ADDITIONS['scripts']:
        tree=ast.parse((ROOT/path).read_text(encoding='utf8'))
        assert any(isinstance(n,(ast.FunctionDef,ast.ClassDef)) for n in tree.body),path
        assert not any(isinstance(n,ast.ImportFrom) and n.module=='runpy' for n in ast.walk(tree)),path
    for folder in ('1_reconstruction','2_parameters_visualisation','3_cube_diffusion_hypopy'):
        assert not (ROOT/'scripts'/folder).exists()


def test_local_import_targets_exist():
    baseline=json.loads(FIXTURE.read_text(encoding='utf8'))
    for path in _sources(baseline)+ADDITIONS['scripts']+ADDITIONS['library_modules']:
        tree=ast.parse((ROOT/path).read_text(encoding='utf8'))
        bindings=SUPPORT['import_bindings'](tree,SUPPORT['module_name'](path))
        for target in bindings.values():
            if not target.startswith(('hydrosim.','scripts.')): continue
            # Functions/attributes resolve at the longest existing module prefix.
            parts=target.split('.')
            search_root=ROOT/'src' if parts[0]=='hydrosim' else ROOT
            while parts and not search_root.joinpath(*parts).with_suffix('.py').is_file() and not search_root.joinpath(*parts,'__init__.py').is_file(): parts.pop()
            assert parts,(path,target)


def test_full_image_backend_remains_shared_for_cpu_tiles(monkeypatch):
    from hydrosim.recon import backend_full as B, data, renderer, renderer_sparse as SP, initial_guess_full as IG, z_placement as ZP
    import torch
    monkeypatch.setattr(B,'DEVICE','cpu')
    yy,xx=np.indices((33,33))
    image=1000.+10000.*np.exp(-.5*((yy-16.)/3.)**2)+8000.*np.exp(-.5*((xx-16.)/3.)**2)
    lines=[np.array([[4.,16.],[28.,16.]]),np.array([[16.,4.],[16.,28.]])]
    rods=[data.build_rod(0,i,p,image.shape,1.,window_nm=12.) for i,p in enumerate(lines)]
    si=SP.SparseImage(image,rods,renderer.Noise(9e5,142.))
    g0=dict(A0=40000.,sigma0=3.,k=0.)
    knots,bg=IG.start_values(si,'lin',g0)
    g={k:torch.tensor(v,dtype=B.DT,device=B.DEVICE) for k,v in g0.items()}
    fit=ZP.FullFit(si,'lin',g,knots,bg)
    objective,_,projection=fit.evaluate()
    assert np.isfinite(objective)
    assert si.obs.device.type==knots.device.type==bg.device.type==projection.device.type=='cpu'
    assert knots.dtype==torch.float64
