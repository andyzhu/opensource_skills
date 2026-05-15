import json
import sys
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).parent.parent / "skills" / "oss-audit" / "scripts"
REAL_SNAPSHOT = SCRIPTS / "data" / "osv-snapshot.json"
sys.path.insert(0, str(SCRIPTS))
import scan_vulnerabilities as sv  # noqa: E402

# Synthetic snapshot with known, stable data — tests must not depend on real snapshot content
# because the real snapshot changes over time and uses GHSA IDs, not CVE aliases.
_SYNTHETIC = {
    "generated_at": "2026-01-01T00:00:00Z",
    "expires_at": "2026-07-01T00:00:00Z",
    "entries": [
        {
            "id": "GHSA-test-lodash-vuln",
            "ecosystem": "npm",
            "package": "lodash",
            "ranges": [{"introduced": "0", "fixed": "4.17.21"}],
            "severity": "HIGH",
            "summary": "Prototype pollution via zipObjectDeep",
            "osv_url": "https://osv.dev/vulnerability/GHSA-test-lodash-vuln",
        }
    ],
}


@pytest.fixture
def synthetic_snapshot(tmp_path):
    snap = tmp_path / "osv-snapshot.json"
    snap.write_text(json.dumps(_SYNTHETIC), encoding="utf-8")
    return snap


def test_version_in_range_vulnerable():
    assert sv.version_in_range("4.17.4", "0", "4.17.21") is True


def test_version_in_range_fixed_version_not_affected():
    assert sv.version_in_range("4.17.21", "0", "4.17.21") is False


def test_version_in_range_newer_not_affected():
    assert sv.version_in_range("4.17.22", "0", "4.17.21") is False


def test_version_in_range_no_fix():
    assert sv.version_in_range("1.0.0", "0", None) is True


def test_version_in_range_before_introduced():
    assert sv.version_in_range("1.0.0", "2.0.0", "3.0.0") is False


def test_load_snapshot_structure():
    snapshot = sv.load_snapshot(REAL_SNAPSHOT)
    assert "entries" in snapshot
    assert "generated_at" in snapshot
    assert len(snapshot["entries"]) > 0


def test_detects_vulnerable_npm_dep(tmp_path, synthetic_snapshot):
    lock = {
        "lockfileVersion": 2,
        "packages": {
            "node_modules/lodash": {"version": "4.17.4", "license": "MIT"},
        },
    }
    (tmp_path / "package.json").write_text("{}")
    (tmp_path / "package-lock.json").write_text(json.dumps(lock))
    results = sv.scan_vulnerabilities(tmp_path, synthetic_snapshot)
    assert any(r["package"] == "lodash" and r["cve"] == "GHSA-test-lodash-vuln" for r in results)


def test_no_false_positive_for_fixed_version(tmp_path, synthetic_snapshot):
    lock = {
        "lockfileVersion": 2,
        "packages": {
            "node_modules/lodash": {"version": "4.17.21", "license": "MIT"},
        },
    }
    (tmp_path / "package.json").write_text("{}")
    (tmp_path / "package-lock.json").write_text(json.dumps(lock))
    results = sv.scan_vulnerabilities(tmp_path, synthetic_snapshot)
    assert not any(r["package"] == "lodash" for r in results)


def test_empty_repo_returns_empty(tmp_path, synthetic_snapshot):
    results = sv.scan_vulnerabilities(tmp_path, synthetic_snapshot)
    assert results == []


def test_output_is_json_serializable(tmp_path, synthetic_snapshot):
    lock = {"lockfileVersion": 2, "packages": {
        "node_modules/lodash": {"version": "4.17.4"},
    }}
    (tmp_path / "package.json").write_text("{}")
    (tmp_path / "package-lock.json").write_text(json.dumps(lock))
    json.dumps(sv.scan_vulnerabilities(tmp_path, synthetic_snapshot))
