import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "skills" / "oss-audit" / "scripts"))
import detect_manifests as dm


def test_detects_npm(tmp_path):
    (tmp_path / "package.json").write_text('{"name": "x"}')
    results = dm.detect_manifests(tmp_path)
    assert any(r["ecosystem"] == "npm" for r in results)


def test_detects_npm_with_lockfile(tmp_path):
    (tmp_path / "package.json").write_text('{"name": "x"}')
    (tmp_path / "package-lock.json").write_text("{}")
    results = dm.detect_manifests(tmp_path)
    npm = next(r for r in results if r["ecosystem"] == "npm")
    assert npm["lockfile"] is not None
    assert "package-lock.json" in npm["lockfile"]


def test_detects_python_requirements(tmp_path):
    (tmp_path / "requirements.txt").write_text("requests==2.28.0")
    results = dm.detect_manifests(tmp_path)
    assert any(r["ecosystem"] == "python" for r in results)


def test_detects_go(tmp_path):
    (tmp_path / "go.mod").write_text("module example.com\n\ngo 1.21")
    results = dm.detect_manifests(tmp_path)
    assert any(r["ecosystem"] == "go" for r in results)


def test_detects_rust(tmp_path):
    (tmp_path / "Cargo.toml").write_text('[package]\nname = "x"\nversion = "0.1.0"')
    results = dm.detect_manifests(tmp_path)
    assert any(r["ecosystem"] == "rust" for r in results)


def test_detects_java_pom(tmp_path):
    (tmp_path / "pom.xml").write_text("<project></project>")
    results = dm.detect_manifests(tmp_path)
    assert any(r["ecosystem"] == "java" for r in results)


def test_skips_node_modules(tmp_path):
    nm = tmp_path / "node_modules" / "lodash"
    nm.mkdir(parents=True)
    (nm / "package.json").write_text('{"name": "lodash"}')
    (tmp_path / "package.json").write_text('{"name": "root"}')
    results = dm.detect_manifests(tmp_path)
    paths = [r["path"] for r in results if r["ecosystem"] == "npm"]
    assert all("node_modules" not in p for p in paths)


def test_empty_repo_returns_empty(tmp_path):
    assert dm.detect_manifests(tmp_path) == []


def test_output_is_json_serializable(tmp_path):
    (tmp_path / "package.json").write_text('{"name": "x"}')
    json.dumps(dm.detect_manifests(tmp_path))
