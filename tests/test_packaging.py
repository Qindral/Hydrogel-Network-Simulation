"""Migration contracts independent of CUDA, private data and sibling repositories."""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "docs/migration_2026-11-15"


def test_library_bytes_preserved_except_explicit_path_change():
    baseline = json.loads((DOC / "reference_manifest.json").read_text(encoding="utf8"))
    protected = {p: digest for p, digest in baseline.items()
                 if p.startswith("hydrosim/") and p.endswith(".py") and p != "hydrosim/config.py"}
    assert protected
    for old, digest in protected.items():
        current = (ROOT / "src" / old).read_bytes()
        if hashlib.sha256(current).hexdigest() != digest:
            extensions = json.loads((ROOT / "tests/fixtures/workflow_source_extensions.json").read_text(encoding="utf8"))
            rule = extensions["src/" + old]
            assert rule["original_prefix_sha256"] == digest
            assert hashlib.sha256(current[:rule["original_prefix_bytes"]]).hexdigest() == digest, old


def test_config_science_ast_preserved():
    tree = ast.parse((ROOT / "src/hydrosim/config.py").read_text(encoding="utf8"))
    tree.body = [n for n in tree.body
                 if not (isinstance(n, ast.Import) and [a.name for a in n.names] == ["os"])
                 and not (isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "REPO_ROOT" for t in n.targets))]
    expected = json.loads((DOC / "config_science_ast.json").read_text(encoding="utf8"))
    # 2026-11-20: parameters of new workflows are appended after the original statements (tests/fixtures/workflow_additions.json);
    # the original prefix must stay identical and the appendix may only assign the listed names
    additions = json.loads((ROOT / "tests/fixtures/workflow_additions.json").read_text(encoding="utf8"))["config"]
    n = additions["original_science_statements"]
    appended = tree.body[n:]
    names = [t.id for node in appended for t in getattr(node, "targets", [])]
    assert all(isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name) for node in appended)
    assert names == additions["appended_names"]
    tree.body = tree.body[:n]
    assert hashlib.sha256(ast.dump(tree, include_attributes=False).encode()).hexdigest() == expected["sha256"]


def test_complete_original_python_mapping_and_workflow_coverage():
    mapping = json.loads((DOC / "migration_ledger.json").read_text(encoding="utf8"))
    baseline = json.loads((DOC / "reference_manifest.json").read_text(encoding="utf8"))
    assert set(mapping) == {p for p in baseline if p.endswith(".py")}
    workflows = []
    for old, entry in mapping.items():
        assert (ROOT / entry["target"]).is_file(), old
        if entry.get("entry_function"):
            workflows.append(old)
            tree = ast.parse((ROOT / entry["target"]).read_text(encoding="utf8"))
            assert any(isinstance(n, ast.FunctionDef) and n.name == entry["entry_function"] for n in tree.body), old
    assert len(workflows) == 52


def test_consolidated_functions_match_original_ast_with_named_changes_only():
    contracts = json.loads((ROOT / "tests/fixtures/migration_contracts.json").read_text(encoding="utf8"))
    assert len(contracts) == 4
    for c in contracts:
        tree = ast.parse((ROOT / c["new_file"]).read_text(encoding="utf8"))
        node = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == c["new_function"])
        assert hashlib.sha256(ast.dump(node, include_attributes=False).encode()).hexdigest() == c["expected_ast_sha256"], c


def test_installed_package_has_stable_name_and_no_root_shadow_package():
    spec = importlib.util.find_spec("hydrosim")
    assert spec and spec.origin
    assert not (ROOT / "hydrosim").exists()
    assert Path(spec.origin).parent.name == "hydrosim"
