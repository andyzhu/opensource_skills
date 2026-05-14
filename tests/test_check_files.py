import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "skills" / "oss-audit" / "scripts"))
import check_files as cf


def test_detects_present_file(tmp_path):
    (tmp_path / "LICENSE").write_text("Apache-2.0")
    results = cf.check_files(tmp_path)
    r = next(x for x in results if x["file"] == "LICENSE")
    assert r["present"] is True


def test_detects_missing_file(tmp_path):
    results = cf.check_files(tmp_path)
    r = next(x for x in results if x["file"] == "SECURITY.md")
    assert r["present"] is False
    assert r["severity_if_missing"] == "CRITICAL"


def test_ci_passes_with_github_only(tmp_path):
    (tmp_path / ".github" / "workflows").mkdir(parents=True)
    results = cf.check_files(tmp_path)
    r = next(x for x in results if x["file"] == "CI/CD")
    assert r["present"] is True


def test_ci_passes_with_gitlab_only(tmp_path):
    (tmp_path / ".gitlab" / "ci").mkdir(parents=True)
    results = cf.check_files(tmp_path)
    r = next(x for x in results if x["file"] == "CI/CD")
    assert r["present"] is True


def test_tests_passes_with_test_dir(tmp_path):
    (tmp_path / "test").mkdir()
    results = cf.check_files(tmp_path)
    r = next(x for x in results if x["file"] == "tests/")
    assert r["present"] is True


def test_score_perfect_repo(tmp_path):
    for f in ["LICENSE", "SECURITY.md", "CONTRIBUTING.md", "CODE_OF_CONDUCT.md",
              "README.md", "CHANGELOG.md", "CODEOWNERS", ".gitignore"]:
        (tmp_path / f).write_text("x")
    (tmp_path / ".github" / "workflows").mkdir(parents=True)
    (tmp_path / "tests").mkdir()
    (tmp_path / "docs").mkdir()
    results = cf.check_files(tmp_path)
    assert cf.calculate_score(results) == 100


def test_score_empty_repo_below_60(tmp_path):
    results = cf.check_files(tmp_path)
    assert cf.calculate_score(results) < 60


def test_output_is_json_serializable(tmp_path):
    results = cf.check_files(tmp_path)
    json.dumps(results)  # must not raise


import subprocess


def test_assert_score_fails_below_threshold(tmp_path):
    result = subprocess.run(
        [sys.executable, str(Path(__file__).parent.parent / "skills" / "oss-audit" / "scripts" / "check_files.py"),
         "--assert-score", "100", str(tmp_path)],
        capture_output=True, text=True
    )
    assert result.returncode == 1
    assert "SELF-AUDIT FAILED" in result.stderr


def test_assert_score_passes_above_threshold(tmp_path):
    for f in ["LICENSE", "SECURITY.md", "CONTRIBUTING.md", "CODE_OF_CONDUCT.md",
              "README.md", "CHANGELOG.md", "CODEOWNERS", ".gitignore"]:
        (tmp_path / f).write_text("x")
    (tmp_path / ".github" / "workflows").mkdir(parents=True)
    (tmp_path / "tests").mkdir()
    (tmp_path / "docs").mkdir()
    result = subprocess.run(
        [sys.executable, str(Path(__file__).parent.parent / "skills" / "oss-audit" / "scripts" / "check_files.py"),
         "--assert-score", "100", str(tmp_path)],
        capture_output=True, text=True
    )
    assert result.returncode == 0
    assert "Self-audit passed" in result.stdout
