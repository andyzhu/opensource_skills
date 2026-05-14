import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "skills" / "oss-audit" / "scripts"))
import extract_licenses as el


def test_classify_permissive():
    assert el.classify_license("MIT") == "permissive"
    assert el.classify_license("Apache-2.0") == "permissive"
    assert el.classify_license("BSD-3-Clause") == "permissive"


def test_classify_strong_copyleft():
    assert el.classify_license("GPL-3.0") == "strong-copyleft"
    assert el.classify_license("AGPL-3.0") == "strong-copyleft"


def test_classify_weak_copyleft():
    assert el.classify_license("LGPL-2.1") == "weak-copyleft"
    assert el.classify_license("MPL-2.0") == "weak-copyleft"


def test_classify_unknown():
    assert el.classify_license("SOME-WEIRD-LICENSE-X") == "non-standard"


def test_classify_empty():
    assert el.classify_license("") == "unknown"


def test_extracts_npm_project_license(tmp_path):
    (tmp_path / "package.json").write_text('{"name": "x", "license": "MIT"}')
    results = el.extract_licenses(tmp_path)
    assert any(r["license"] == "MIT" and r["ecosystem"] == "npm" for r in results)


def test_extracts_npm_dep_licenses(tmp_path):
    pkg = {"name": "root", "version": "1.0.0"}
    lock = {
        "lockfileVersion": 2,
        "packages": {
            "node_modules/lodash": {"version": "4.17.21", "license": "MIT"},
            "node_modules/left-pad": {"version": "1.3.0", "license": "WTFPL"},
        },
    }
    (tmp_path / "package.json").write_text(json.dumps(pkg))
    (tmp_path / "package-lock.json").write_text(json.dumps(lock))
    results = el.extract_licenses(tmp_path)
    packages = [r["package"] for r in results]
    assert "lodash" in packages
    assert "left-pad" in packages


def test_non_standard_tier_detected(tmp_path):
    pkg = {"name": "root"}
    lock = {"lockfileVersion": 2, "packages": {
        "node_modules/weird": {"version": "1.0.0", "license": "WTFPL"},
    }}
    (tmp_path / "package.json").write_text(json.dumps(pkg))
    (tmp_path / "package-lock.json").write_text(json.dumps(lock))
    results = el.extract_licenses(tmp_path)
    weird = next(r for r in results if r["package"] == "weird")
    assert weird["tier"] == "non-standard"


def test_extracts_rust_license(tmp_path):
    (tmp_path / "Cargo.toml").write_text('[package]\nname = "x"\nlicense = "MIT"\n')
    results = el.extract_licenses(tmp_path)
    assert any(r["ecosystem"] == "rust" and r["license"] == "MIT" for r in results)


def test_empty_repo_returns_empty(tmp_path):
    assert el.extract_licenses(tmp_path) == []


def test_output_is_json_serializable(tmp_path):
    (tmp_path / "package.json").write_text('{"name": "x", "license": "MIT"}')
    json.dumps(el.extract_licenses(tmp_path))
