"""Portable source, profile and process contracts; no scientific E2E claim."""
import ast
import hashlib
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "docs/workflow_consolidation_2026-11-16"
# 2026-12-10: migrated files moved afterwards are read at their new path (tests/fixtures/workflow_relocations.json)
RELOCATED = json.loads((ROOT / "tests/fixtures/workflow_relocations.json").read_text(encoding="utf8"))["files"]


def read_json(path):
    return json.loads(path.read_text(encoding="utf8"))


@pytest.mark.parametrize("group", ["transport", "network_report", "reconstruction_report"])
def test_reviewed_function_bodies(group):
    for rule in read_json(DOC / f"{group}_function_contracts.json"):
        tree = ast.parse((ROOT / rule["target"]).read_text(encoding="utf8"))
        fn = next(n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
                  and n.name == rule["symbol"])
        assert hashlib.sha256(ast.dump(fn, include_attributes=False).encode()).hexdigest() == rule["ast_sha256"]


def test_all_original_workflows_have_reachable_functions():
    ledger = read_json(ROOT / "docs/migration_2026-11-15/migration_ledger.json")
    workflows = {p: r for p, r in ledger.items() if p.startswith("scripts/") and r["entry_function"]}
    assert len(workflows) == 52
    for original, rule in workflows.items():
        tree = ast.parse((ROOT / RELOCATED.get(rule["target"], rule["target"])).read_text(encoding="utf8"))
        assert any(isinstance(n, ast.FunctionDef) and n.name == rule["entry_function"]
                   for n in tree.body), original


@pytest.mark.parametrize("path,modes,default", [
    ("scripts/figures/transport_report.py", ("particles", "chapter"), "particles"),
    ("scripts/figures/network_report.py", ("calibrated", "complete"), "calibrated"),
    ("scripts/reconstruction/report.py", ("final", "joint"), "final"),
])
def test_cli_modes_and_dispatch(path, modes, default):
    tree = ast.parse((ROOT / path).read_text(encoding="utf8"))
    main = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "main")
    option = next(n for n in ast.walk(main) if isinstance(n, ast.Call)
                  and isinstance(n.func, ast.Attribute) and n.func.attr == "add_argument")
    kwargs = {k.arg: ast.literal_eval(k.value) for k in option.keywords}
    assert kwargs["choices"] == modes
    assert kwargs["default"] == default
    dispatch = next(n for n in ast.walk(main) if isinstance(n, ast.Dict))
    assert tuple(ast.literal_eval(k) for k in dispatch.keys) == modes


def load_pipeline():
    spec = importlib.util.spec_from_file_location("tested_pipeline", ROOT / "scripts/reconstruction/run_pipeline.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_pipeline_process_order_and_final_mode(monkeypatch, capsys):
    """Routing stub only: does not execute or validate reconstruction."""
    module = load_pipeline()
    calls = []
    monkeypatch.setattr(module.subprocess, "run", lambda args, **kw: calls.append((args, kw)))
    module.main()
    assert len(calls) == 6
    assert [Path(args[1]).name for args, _ in calls] == [
        "sem_rod_calibration_iter1.py", "sem_rod_full_image.py",
        "sem_rod_full_recalibration.py", "sem_rod_batch.py",
        "sem_rod_pores3d.py", "report.py",
    ]
    assert calls[-1][0][2:] == ["--mode", "final"]
    assert all(kw == {"check": True} for _, kw in calls)
    assert "report.py" in capsys.readouterr().out


def test_pipeline_stops_after_failure(monkeypatch, capsys):
    """Routing stub only: checks subprocess failure propagation."""
    module = load_pipeline()
    calls = []

    def run(args, **kwargs):
        calls.append(args)
        if len(calls) == 3:
            raise subprocess.CalledProcessError(2, args)

    monkeypatch.setattr(module.subprocess, "run", run)
    with pytest.raises(subprocess.CalledProcessError):
        module.main()
    assert len(calls) == 3
    assert "sem_rod_batch.py" not in capsys.readouterr().out


def test_reconstruction_help_without_measurement_data():
    result = subprocess.run(
        [sys.executable, str(ROOT / "scripts/reconstruction/report.py"), "--help"],
        capture_output=True, text=True, check=True,
    )
    assert "--mode {final,joint}" in result.stdout
