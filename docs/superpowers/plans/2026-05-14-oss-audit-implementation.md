# OSS Audit Skill — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Implement the `oss-audit` skill — 5 Python scripts, 4 test files, 6 reference docs, and SKILL.md — so the plugin can scan any git repo for open-source standards compliance and passes its own self-audit gate (≥ 90/100).

**Architecture:** Hybrid — deterministic Python scripts (stdlib only, JSON stdout, exit 0 always) handle file parsing and CVE lookup; Claude handles qualitative reasoning and report generation via SKILL.md. All user-facing output is bilingual (EN + ZH).

**Tech Stack:** Python 3.10+ (stdlib only), pytest, ruff, JSON, OSV bulk data format

---

## File Map

| File | Responsibility |
|---|---|
| `.gitattributes` | Normalize line endings, suppress CRLF warnings |
| `skills/oss-audit/scripts/check_files.py` | Presence checks for 12 compliance files/dirs → JSON |
| `skills/oss-audit/scripts/detect_manifests.py` | Auto-detect package manifests in any ecosystem → JSON |
| `skills/oss-audit/scripts/extract_licenses.py` | Extract declared licenses + tier classification → JSON |
| `skills/oss-audit/scripts/scan_vulnerabilities.py` | Cross-ref deps against OSV snapshot → JSON |
| `skills/oss-audit/scripts/update_osv_snapshot.py` | Maintainer tool: download + compile OSV bulk data |
| `skills/oss-audit/scripts/data/osv-snapshot.json` | Seed snapshot (3 entries); run update script before release |
| `tests/test_check_files.py` | Tests for check_files.py |
| `tests/test_detect_manifests.py` | Tests for detect_manifests.py |
| `tests/test_extract_licenses.py` | Tests for extract_licenses.py |
| `tests/test_scan_vulnerabilities.py` | Tests for scan_vulnerabilities.py |
| `skills/oss-audit/references/ossf-criteria.md` | OSSF evaluation criteria bilingual reference |
| `skills/oss-audit/references/license-catalog.md` | SPDX ID → risk tier mapping, bilingual |
| `skills/oss-audit/references/checklist.md` | 40+ checks with severity + EN/ZH labels |
| `skills/oss-audit/references/report-template.md` | Markdown report structure, bilingual |
| `skills/oss-audit/references/platform-tools.md` | Tool name mapping: Claude / Gemini / Codex |
| `skills/oss-audit/references/org-requirements.template.md` | Org policy file template |
| `skills/oss-audit/SKILL.md` | Claude orchestration workflow |

---

## Task 1: Repository Housekeeping

**Files:**
- Create: `.gitattributes`
- Create: `tests/__init__.py`

- [ ] **Step 1: Create .gitattributes**

```
* text=auto
*.py text eol=lf
*.md text eol=lf
*.json text eol=lf
*.yml text eol=lf
*.toml text eol=lf
*.sh text eol=lf
```

Save to `.gitattributes` at repo root.

- [ ] **Step 2: Create empty tests/__init__.py**

Create `tests/__init__.py` as an empty file so pytest can discover the package.

- [ ] **Step 3: Commit**

```bash
git add .gitattributes tests/__init__.py
git commit -m "chore: add .gitattributes and tests package init"
```

---

## Task 2: check_files.py (TDD)

**Files:**
- Create: `tests/test_check_files.py`
- Create: `skills/oss-audit/scripts/check_files.py`

### What This Script Does

Checks presence of 12 compliance files/directories. Outputs JSON array.
Supports `--assert-score <N>` for CI gate (exits 1 if score < N).
CI/CD check passes if `.github/workflows` OR `.gitlab/ci` exists (either counts).
Tests check passes if any of: `tests/`, `test/`, `__tests__/`, `spec/` exists.

### Scoring (used by --assert-score only)

| Severity | Deduction |
|---|---|
| CRITICAL | 15 |
| HIGH | 8 |
| MEDIUM | 4 |
| LOW | 2 |

- [ ] **Step 1: Write the failing tests**

Create `tests/test_check_files.py`:

```python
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
```

- [ ] **Step 2: Run tests — verify they fail**

```bash
cd C:\devSource\nanhu\opensource_skills
pytest tests/test_check_files.py -v
```

Expected: `ModuleNotFoundError: No module named 'check_files'`

- [ ] **Step 3: Implement check_files.py**

Create `skills/oss-audit/scripts/check_files.py`:

```python
#!/usr/bin/env python3
"""Check for presence of expected compliance files and directories."""
import json
import sys
from pathlib import Path

CHECKS = [
    {"file": "LICENSE",          "domain": "license",       "severity_if_missing": "CRITICAL"},
    {"file": "SECURITY.md",      "domain": "security",      "severity_if_missing": "CRITICAL"},
    {"file": "README.md",        "domain": "governance",    "severity_if_missing": "HIGH"},
    {"file": "CONTRIBUTING.md",  "domain": "governance",    "severity_if_missing": "HIGH"},
    {"file": "CODE_OF_CONDUCT.md","domain": "governance",   "severity_if_missing": "MEDIUM"},
    {"file": "CHANGELOG.md",     "domain": "documentation", "severity_if_missing": "LOW"},
    {"file": "CODEOWNERS",       "domain": "governance",    "severity_if_missing": "LOW"},
    {"file": ".gitignore",       "domain": "architecture",  "severity_if_missing": "MEDIUM"},
    {"file": "docs/",            "domain": "documentation", "severity_if_missing": "LOW"},
]

SEVERITY_DEDUCTIONS = {"CRITICAL": 15, "HIGH": 8, "MEDIUM": 4, "LOW": 2}

CI_PATHS = [".github/workflows", ".gitlab/ci"]
TEST_DIRS = ["tests", "test", "__tests__", "spec"]


def check_files(repo_path: Path) -> list[dict]:
    results = []
    for check in CHECKS:
        target = repo_path / check["file"].rstrip("/")
        results.append({
            "file": check["file"],
            "present": target.exists(),
            "domain": check["domain"],
            "severity_if_missing": check["severity_if_missing"],
        })

    # CI/CD: pass if either GitHub Actions OR GitLab CI exists
    ci_present = any((repo_path / p).exists() for p in CI_PATHS)
    results.append({
        "file": "CI/CD",
        "present": ci_present,
        "domain": "architecture",
        "severity_if_missing": "HIGH",
    })

    # Tests: pass if any recognised test directory exists
    tests_present = any((repo_path / d).exists() for d in TEST_DIRS)
    results.append({
        "file": "tests/",
        "present": tests_present,
        "domain": "architecture",
        "severity_if_missing": "HIGH",
    })

    return results


def calculate_score(results: list[dict]) -> int:
    score = 100
    for r in results:
        if not r["present"]:
            score -= SEVERITY_DEDUCTIONS.get(r["severity_if_missing"], 0)
    return max(0, score)


def main() -> None:
    args = sys.argv[1:]
    assert_score = None
    repo_path_str = "."

    i = 0
    while i < len(args):
        if args[i] == "--assert-score" and i + 1 < len(args):
            assert_score = int(args[i + 1])
            i += 2
        else:
            repo_path_str = args[i]
            i += 1

    repo_path = Path(repo_path_str).resolve()
    results = check_files(repo_path)

    if assert_score is not None:
        score = calculate_score(results)
        if score < assert_score:
            print(json.dumps(results, indent=2))
            print(
                f"\nSELF-AUDIT FAILED: score {score}/100 < required {assert_score}/100",
                file=sys.stderr,
            )
            sys.exit(1)
        print(f"Self-audit passed: {score}/100 >= {assert_score}/100")
        return

    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
```

- [ ] **Step 4: Run tests — verify they pass**

```bash
pytest tests/test_check_files.py -v
```

Expected: all 8 tests PASS

- [ ] **Step 5: Run linter**

```bash
ruff check skills/oss-audit/scripts/check_files.py
```

Expected: no errors

- [ ] **Step 6: Commit**

```bash
git add skills/oss-audit/scripts/check_files.py tests/test_check_files.py tests/__init__.py
git commit -m "feat: add check_files.py with CI gate support"
```

---

## Task 3: detect_manifests.py (TDD)

**Files:**
- Create: `tests/test_detect_manifests.py`
- Create: `skills/oss-audit/scripts/detect_manifests.py`

### What This Script Does

Walks the repo looking for known manifest filenames. Returns one entry per manifest found. Supports glob patterns (e.g., `*.csproj`). Does not recurse into `node_modules/`, `.git/`, or `vendor/`.

- [ ] **Step 1: Write the failing tests**

Create `tests/test_detect_manifests.py`:

```python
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
```

- [ ] **Step 2: Run tests — verify they fail**

```bash
pytest tests/test_detect_manifests.py -v
```

Expected: `ModuleNotFoundError: No module named 'detect_manifests'`

- [ ] **Step 3: Implement detect_manifests.py**

Create `skills/oss-audit/scripts/detect_manifests.py`:

```python
#!/usr/bin/env python3
"""Detect package manifest files in a repository."""
import json
import sys
from pathlib import Path

SKIP_DIRS = {"node_modules", ".git", "vendor", ".venv", "venv", "__pycache__", ".tox"}

MANIFEST_PATTERNS: list[dict] = [
    {"ecosystem": "npm",    "filename": "package.json",   "lockfiles": ["package-lock.json", "yarn.lock", "pnpm-lock.yaml"]},
    {"ecosystem": "python", "filename": "requirements.txt","lockfiles": []},
    {"ecosystem": "python", "filename": "pyproject.toml", "lockfiles": []},
    {"ecosystem": "python", "filename": "setup.py",       "lockfiles": []},
    {"ecosystem": "python", "filename": "Pipfile",        "lockfiles": ["Pipfile.lock"]},
    {"ecosystem": "go",     "filename": "go.mod",         "lockfiles": ["go.sum"]},
    {"ecosystem": "rust",   "filename": "Cargo.toml",     "lockfiles": ["Cargo.lock"]},
    {"ecosystem": "java",   "filename": "pom.xml",        "lockfiles": []},
    {"ecosystem": "java",   "filename": "build.gradle",   "lockfiles": []},
    {"ecosystem": "java",   "filename": "build.gradle.kts","lockfiles": []},
    {"ecosystem": "ruby",   "filename": "Gemfile",        "lockfiles": ["Gemfile.lock"]},
    {"ecosystem": "php",    "filename": "composer.json",  "lockfiles": ["composer.lock"]},
    {"ecosystem": "swift",  "filename": "Package.swift",  "lockfiles": ["Package.resolved"]},
    {"ecosystem": "dotnet", "filename": "*.csproj",       "lockfiles": []},
]


def _walk(root: Path) -> list[Path]:
    """Walk directory tree, skipping known noise directories."""
    dirs: list[Path] = []
    for p in root.iterdir():
        if p.is_dir() and p.name not in SKIP_DIRS:
            dirs.append(p)
            dirs.extend(_walk(p))
    return dirs


def detect_manifests(repo_path: Path) -> list[dict]:
    search_dirs = [repo_path] + _walk(repo_path)
    results: list[dict] = []
    seen: set[str] = set()

    for pattern in MANIFEST_PATTERNS:
        filename = pattern["filename"]
        is_glob = "*" in filename

        candidates: list[Path] = []
        for d in search_dirs:
            if is_glob:
                candidates.extend(d.glob(filename))
            else:
                target = d / filename
                if target.exists() and target.is_file():
                    candidates.append(target)

        for manifest_path in candidates:
            rel = str(manifest_path.relative_to(repo_path))
            if rel in seen:
                continue
            seen.add(rel)

            lockfile = None
            for lf_name in pattern["lockfiles"]:
                lf_path = manifest_path.parent / lf_name
                if lf_path.exists():
                    lockfile = str(lf_path.relative_to(repo_path))
                    break

            results.append({
                "ecosystem": pattern["ecosystem"],
                "path": rel,
                "lockfile": lockfile,
            })

    return results


def main() -> None:
    repo_path = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    print(json.dumps(detect_manifests(repo_path), indent=2))


if __name__ == "__main__":
    main()
```

- [ ] **Step 4: Run tests — verify they pass**

```bash
pytest tests/test_detect_manifests.py -v
```

Expected: all 8 tests PASS

- [ ] **Step 5: Commit**

```bash
git add skills/oss-audit/scripts/detect_manifests.py tests/test_detect_manifests.py
git commit -m "feat: add detect_manifests.py for language-agnostic manifest discovery"
```

---

## Task 4: extract_licenses.py (TDD)

**Files:**
- Create: `tests/test_extract_licenses.py`
- Create: `skills/oss-audit/scripts/extract_licenses.py`

### What This Script Does

Reads declared licenses from manifests. Coverage by ecosystem:
- **npm**: project license from `package.json`; dep licenses from `package-lock.json` v2 (`packages["node_modules/X"]["license"]`)
- **rust**: `license` field from `Cargo.toml` (regex)
- **python**: `license` field from `pyproject.toml` (regex)
- **java**: `<license><name>` from `pom.xml` (`xml.etree.ElementTree`)
- **others**: marks as `unknown` / manual review

### License Tier Mapping

```python
LICENSE_TIERS = {
    "MIT": "permissive", "Apache-2.0": "permissive", "BSD-2-Clause": "permissive",
    "BSD-3-Clause": "permissive", "ISC": "permissive", "BSL-1.0": "permissive",
    "0BSD": "permissive", "Zlib": "permissive", "Artistic-2.0": "permissive",
    "Unlicense": "public-domain", "CC0-1.0": "public-domain",
    "MPL-2.0": "weak-copyleft", "LGPL-2.0": "weak-copyleft",
    "LGPL-2.1": "weak-copyleft", "LGPL-3.0": "weak-copyleft",
    "EPL-1.0": "weak-copyleft", "EPL-2.0": "weak-copyleft",
    "EUPL-1.1": "weak-copyleft", "CDDL-1.0": "weak-copyleft",
    "GPL-2.0": "strong-copyleft", "GPL-2.0-only": "strong-copyleft",
    "GPL-2.0-or-later": "strong-copyleft", "GPL-3.0": "strong-copyleft",
    "GPL-3.0-only": "strong-copyleft", "GPL-3.0-or-later": "strong-copyleft",
    "AGPL-3.0": "strong-copyleft", "AGPL-3.0-only": "strong-copyleft",
    "AGPL-3.0-or-later": "strong-copyleft", "SSPL-1.0": "strong-copyleft",
}
```

- [ ] **Step 1: Write the failing tests**

Create `tests/test_extract_licenses.py`:

```python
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
```

- [ ] **Step 2: Run tests — verify they fail**

```bash
pytest tests/test_extract_licenses.py -v
```

Expected: `ModuleNotFoundError: No module named 'extract_licenses'`

- [ ] **Step 3: Implement extract_licenses.py**

Create `skills/oss-audit/scripts/extract_licenses.py`:

```python
#!/usr/bin/env python3
"""Extract and tier-classify declared licenses from package manifests."""
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

LICENSE_TIERS: dict[str, str] = {
    "MIT": "permissive", "Apache-2.0": "permissive", "BSD-2-Clause": "permissive",
    "BSD-3-Clause": "permissive", "ISC": "permissive", "BSL-1.0": "permissive",
    "0BSD": "permissive", "Zlib": "permissive", "Artistic-2.0": "permissive",
    "Unlicense": "public-domain", "CC0-1.0": "public-domain",
    "MPL-2.0": "weak-copyleft", "LGPL-2.0": "weak-copyleft",
    "LGPL-2.1": "weak-copyleft", "LGPL-3.0": "weak-copyleft",
    "EPL-1.0": "weak-copyleft", "EPL-2.0": "weak-copyleft",
    "EUPL-1.1": "weak-copyleft", "CDDL-1.0": "weak-copyleft",
    "GPL-2.0": "strong-copyleft", "GPL-2.0-only": "strong-copyleft",
    "GPL-2.0-or-later": "strong-copyleft", "GPL-3.0": "strong-copyleft",
    "GPL-3.0-only": "strong-copyleft", "GPL-3.0-or-later": "strong-copyleft",
    "AGPL-3.0": "strong-copyleft", "AGPL-3.0-only": "strong-copyleft",
    "AGPL-3.0-or-later": "strong-copyleft", "SSPL-1.0": "strong-copyleft",
}


def classify_license(spdx_id: str) -> str:
    if not spdx_id or not spdx_id.strip():
        return "unknown"
    spdx = spdx_id.strip().strip("()")
    # Handle "MIT OR Apache-2.0" style — take first match
    for part in re.split(r"\s+OR\s+", spdx, flags=re.IGNORECASE):
        part = part.strip().strip("()")
        if part in LICENSE_TIERS:
            return LICENSE_TIERS[part]
    return "non-standard"


def _make_entry(package: str, version: str, license_id: str, ecosystem: str) -> dict:
    return {
        "package": package,
        "version": version,
        "license": license_id,
        "tier": classify_license(license_id),
        "ecosystem": ecosystem,
    }


def _extract_npm(repo_path: Path) -> list[dict]:
    results: list[dict] = []
    pkg_path = repo_path / "package.json"
    if not pkg_path.exists():
        return results
    try:
        pkg = json.loads(pkg_path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return results

    # Project's own license
    if lic := pkg.get("license"):
        results.append(_make_entry(pkg.get("name", "project"), pkg.get("version", ""), lic, "npm"))

    # Dep licenses from package-lock.json v2
    lock_path = repo_path / "package-lock.json"
    if not lock_path.exists():
        return results
    try:
        lock = json.loads(lock_path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return results

    for key, meta in lock.get("packages", {}).items():
        if not key.startswith("node_modules/"):
            continue
        pkg_name = key.removeprefix("node_modules/")
        lic = meta.get("license", "")
        results.append(_make_entry(pkg_name, meta.get("version", ""), lic or "unknown", "npm"))

    return results


def _extract_rust(repo_path: Path) -> list[dict]:
    cargo = repo_path / "Cargo.toml"
    if not cargo.exists():
        return []
    text = cargo.read_text(encoding="utf-8")
    m = re.search(r'^license\s*=\s*"([^"]+)"', text, re.MULTILINE)
    if not m:
        return []
    name_m = re.search(r'^name\s*=\s*"([^"]+)"', text, re.MULTILINE)
    ver_m = re.search(r'^version\s*=\s*"([^"]+)"', text, re.MULTILINE)
    return [_make_entry(
        name_m.group(1) if name_m else "project",
        ver_m.group(1) if ver_m else "",
        m.group(1),
        "rust",
    )]


def _extract_python(repo_path: Path) -> list[dict]:
    pyproject = repo_path / "pyproject.toml"
    if not pyproject.exists():
        return []
    text = pyproject.read_text(encoding="utf-8")
    m = re.search(r'^license\s*=\s*\{?\s*(?:text\s*=\s*)?"([^"]+)"', text, re.MULTILINE)
    if not m:
        return []
    name_m = re.search(r'^name\s*=\s*"([^"]+)"', text, re.MULTILINE)
    ver_m = re.search(r'^version\s*=\s*"([^"]+)"', text, re.MULTILINE)
    return [_make_entry(
        name_m.group(1) if name_m else "project",
        ver_m.group(1) if ver_m else "",
        m.group(1),
        "python",
    )]


def _extract_java(repo_path: Path) -> list[dict]:
    pom = repo_path / "pom.xml"
    if not pom.exists():
        return []
    try:
        tree = ET.parse(pom)
        root = tree.getroot()
        ns = root.tag.split("}")[0].lstrip("{") if "}" in root.tag else ""
        prefix = f"{{{ns}}}" if ns else ""

        def find(tag: str) -> str | None:
            el = root.find(f"{prefix}{tag}")
            return el.text.strip() if el is not None and el.text else None

        name = find("artifactId") or "project"
        version = find("version") or ""

        lic_els = root.findall(f".//{prefix}license")
        results = []
        for lic_el in lic_els:
            name_el = lic_el.find(f"{prefix}name")
            if name_el is not None and name_el.text:
                results.append(_make_entry(name, version, name_el.text.strip(), "java"))
        return results
    except ET.ParseError:
        return []


def extract_licenses(repo_path: Path) -> list[dict]:
    results: list[dict] = []
    results.extend(_extract_npm(repo_path))
    results.extend(_extract_rust(repo_path))
    results.extend(_extract_python(repo_path))
    results.extend(_extract_java(repo_path))
    return results


def main() -> None:
    repo_path = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    print(json.dumps(extract_licenses(repo_path), indent=2))


if __name__ == "__main__":
    main()
```

- [ ] **Step 4: Run tests — verify they pass**

```bash
pytest tests/test_extract_licenses.py -v
```

Expected: all 10 tests PASS

- [ ] **Step 5: Commit**

```bash
git add skills/oss-audit/scripts/extract_licenses.py tests/test_extract_licenses.py
git commit -m "feat: add extract_licenses.py with SPDX tier classification"
```

---

## Task 5: seed osv-snapshot.json + scan_vulnerabilities.py (TDD)

**Files:**
- Create: `skills/oss-audit/scripts/data/osv-snapshot.json`
- Create: `tests/test_scan_vulnerabilities.py`
- Create: `skills/oss-audit/scripts/scan_vulnerabilities.py`

### Version Range Logic

`version_in_range(version, introduced, fixed)` returns True if `introduced <= version < fixed`.
Parse versions as integer tuples `(major, minor, patch)`, ignoring pre-release suffixes.

### Freshness Logic

- `generated_at` + 90 days = warn threshold
- `generated_at` + 180 days = stale threshold (MEDIUM finding)
- `--check-freshness`: prints warning if stale, exits 0
- `--check-freshness --strict`: exits 1 if stale (used by weekly CI job)

- [ ] **Step 1: Create seed osv-snapshot.json**

Create `skills/oss-audit/scripts/data/osv-snapshot.json`:

```json
{
  "generated_at": "2026-05-14T00:00:00Z",
  "expires_at": "2026-08-12T00:00:00Z",
  "ecosystems": ["npm", "PyPI", "Go", "crates.io", "Maven", "RubyGems"],
  "total_entries": 3,
  "note": "Seed snapshot with 3 example entries. Run update_osv_snapshot.py before release.",
  "entries": [
    {
      "id": "CVE-2021-23337",
      "ecosystem": "npm",
      "package": "lodash",
      "ranges": [{"introduced": "0", "fixed": "4.17.21"}],
      "severity": "HIGH",
      "summary": "Prototype pollution via zipObjectDeep",
      "osv_url": "https://osv.dev/vulnerability/GHSA-29mw-wpgm-hmr9"
    },
    {
      "id": "CVE-2022-21681",
      "ecosystem": "npm",
      "package": "marked",
      "ranges": [{"introduced": "0", "fixed": "4.0.10"}],
      "severity": "HIGH",
      "summary": "Regular expression denial of service",
      "osv_url": "https://osv.dev/vulnerability/GHSA-5v2h-r2cx-5xgj"
    },
    {
      "id": "CVE-2019-20149",
      "ecosystem": "npm",
      "package": "kind-of",
      "ranges": [{"introduced": "0", "fixed": "6.0.3"}],
      "severity": "HIGH",
      "summary": "Prototype pollution",
      "osv_url": "https://osv.dev/vulnerability/GHSA-6c8f-qphg-qjgp"
    }
  ]
}
```

- [ ] **Step 2: Write the failing tests**

Create `tests/test_scan_vulnerabilities.py`:

```python
import json
import sys
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).parent.parent / "skills" / "oss-audit" / "scripts"
SNAPSHOT = SCRIPTS / "data" / "osv-snapshot.json"
sys.path.insert(0, str(SCRIPTS))
import scan_vulnerabilities as sv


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


def test_load_snapshot():
    snapshot = sv.load_snapshot(SNAPSHOT)
    assert "entries" in snapshot
    assert "generated_at" in snapshot
    assert len(snapshot["entries"]) > 0


def test_detects_vulnerable_npm_dep(tmp_path):
    lock = {
        "lockfileVersion": 2,
        "packages": {
            "node_modules/lodash": {"version": "4.17.4", "license": "MIT"},
        },
    }
    (tmp_path / "package.json").write_text("{}")
    (tmp_path / "package-lock.json").write_text(json.dumps(lock))
    results = sv.scan_vulnerabilities(tmp_path, SNAPSHOT)
    assert any(r["package"] == "lodash" and r["cve"] == "CVE-2021-23337" for r in results)


def test_no_false_positive_for_fixed_version(tmp_path):
    lock = {
        "lockfileVersion": 2,
        "packages": {
            "node_modules/lodash": {"version": "4.17.21", "license": "MIT"},
        },
    }
    (tmp_path / "package.json").write_text("{}")
    (tmp_path / "package-lock.json").write_text(json.dumps(lock))
    results = sv.scan_vulnerabilities(tmp_path, SNAPSHOT)
    assert not any(r["package"] == "lodash" for r in results)


def test_empty_repo_returns_empty(tmp_path):
    results = sv.scan_vulnerabilities(tmp_path, SNAPSHOT)
    assert results == []


def test_output_is_json_serializable(tmp_path):
    lock = {"lockfileVersion": 2, "packages": {
        "node_modules/lodash": {"version": "4.17.4"},
    }}
    (tmp_path / "package.json").write_text("{}")
    (tmp_path / "package-lock.json").write_text(json.dumps(lock))
    json.dumps(sv.scan_vulnerabilities(tmp_path, SNAPSHOT))
```

- [ ] **Step 3: Run tests — verify they fail**

```bash
pytest tests/test_scan_vulnerabilities.py -v
```

Expected: `ModuleNotFoundError: No module named 'scan_vulnerabilities'`

- [ ] **Step 4: Implement scan_vulnerabilities.py**

Create `skills/oss-audit/scripts/scan_vulnerabilities.py`:

```python
#!/usr/bin/env python3
"""Cross-reference dependency versions against the bundled OSV snapshot."""
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

DEFAULT_SNAPSHOT = Path(__file__).parent / "data" / "osv-snapshot.json"
WARN_DAYS = 90
STALE_DAYS = 180


def parse_version(v: str) -> tuple[int, ...]:
    """Parse a version string into a comparable integer tuple."""
    v = re.sub(r"[^0-9.]", "", v.lstrip("v^~>=< "))
    parts = v.split(".")
    result = []
    for p in parts[:3]:
        try:
            result.append(int(p))
        except ValueError:
            result.append(0)
    while len(result) < 3:
        result.append(0)
    return tuple(result)


def version_in_range(version: str, introduced: str, fixed: str | None) -> bool:
    v = parse_version(version)
    intro = parse_version(introduced) if introduced and introduced != "0" else (0, 0, 0)
    if fixed:
        return intro <= v < parse_version(fixed)
    return v >= intro


def load_snapshot(snapshot_path: Path) -> dict:
    return json.loads(snapshot_path.read_text(encoding="utf-8"))


def check_freshness(snapshot: dict, strict: bool = False) -> list[str]:
    """Return warning messages about snapshot age. Non-empty list = stale."""
    warnings: list[str] = []
    generated_at = datetime.fromisoformat(snapshot["generated_at"].replace("Z", "+00:00"))
    age_days = (datetime.now(timezone.utc) - generated_at).days

    if age_days > STALE_DAYS:
        msg = f"OSV snapshot is {age_days} days old (>180 days) — vulnerability data is stale"
        warnings.append(msg)
    elif age_days > WARN_DAYS:
        warnings.append(f"OSV snapshot is {age_days} days old — consider updating plugin")
    return warnings


def _get_npm_deps(repo_path: Path) -> list[tuple[str, str]]:
    """Returns list of (package_name, version) from package-lock.json."""
    lock_path = repo_path / "package-lock.json"
    if not lock_path.exists():
        return []
    try:
        lock = json.loads(lock_path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return []
    deps = []
    for key, meta in lock.get("packages", {}).items():
        if key.startswith("node_modules/"):
            name = key.removeprefix("node_modules/")
            deps.append((name, meta.get("version", "")))
    return deps


def scan_vulnerabilities(repo_path: Path, snapshot_path: Path = DEFAULT_SNAPSHOT) -> list[dict]:
    if not snapshot_path.exists():
        return []
    snapshot = load_snapshot(snapshot_path)
    entries = snapshot.get("entries", [])

    # Build index: (ecosystem, package) → list of entries
    index: dict[tuple[str, str], list[dict]] = {}
    for entry in entries:
        key = (entry["ecosystem"], entry["package"])
        index.setdefault(key, []).append(entry)

    findings: list[dict] = []

    # npm via package-lock.json
    for pkg_name, version in _get_npm_deps(repo_path):
        for entry in index.get(("npm", pkg_name), []):
            for r in entry.get("ranges", []):
                if version_in_range(version, r.get("introduced", "0"), r.get("fixed")):
                    findings.append({
                        "package": pkg_name,
                        "version": version,
                        "ecosystem": "npm",
                        "cve": entry["id"],
                        "severity": entry["severity"],
                        "summary": entry["summary"],
                        "fixed_in": r.get("fixed", "no fix available"),
                        "osv_url": entry["osv_url"],
                    })

    return findings


def main() -> None:
    args = sys.argv[1:]
    check_fresh = "--check-freshness" in args
    strict = "--strict" in args
    repo_path_str = next((a for a in args if not a.startswith("--")), ".")

    repo_path = Path(repo_path_str).resolve()
    snapshot_path = DEFAULT_SNAPSHOT

    if check_fresh:
        if not snapshot_path.exists():
            print("WARNING: OSV snapshot not found", file=sys.stderr)
            sys.exit(0)
        snapshot = load_snapshot(snapshot_path)
        warnings = check_freshness(snapshot, strict)
        for w in warnings:
            print(f"WARNING: {w}", file=sys.stderr)
        if warnings and strict:
            sys.exit(1)
        return

    findings = scan_vulnerabilities(repo_path, snapshot_path)
    print(json.dumps(findings, indent=2))


if __name__ == "__main__":
    main()
```

- [ ] **Step 5: Run tests — verify they pass**

```bash
pytest tests/test_scan_vulnerabilities.py -v
```

Expected: all 9 tests PASS

- [ ] **Step 6: Run the full test suite**

```bash
pytest tests/ -v
```

Expected: all tests PASS

- [ ] **Step 7: Run linter across all scripts**

```bash
ruff check skills/oss-audit/scripts/ tests/
```

Expected: no errors

- [ ] **Step 8: Commit**

```bash
git add skills/oss-audit/scripts/scan_vulnerabilities.py \
        skills/oss-audit/scripts/data/osv-snapshot.json \
        tests/test_scan_vulnerabilities.py
git commit -m "feat: add scan_vulnerabilities.py with OSV snapshot and version range check"
```

---

## Task 6: update_osv_snapshot.py (maintainer tool)

**Files:**
- Create: `skills/oss-audit/scripts/update_osv_snapshot.py`

No tests for this script — it makes network calls and is a dev-time tool. Run it manually before each release.

- [ ] **Step 1: Implement update_osv_snapshot.py**

Create `skills/oss-audit/scripts/update_osv_snapshot.py`:

```python
#!/usr/bin/env python3
"""
Maintainer tool: download HIGH+CRITICAL CVEs from OSV bulk data and
write to skills/oss-audit/scripts/data/osv-snapshot.json.

Usage: python update_osv_snapshot.py
Requires: network access to storage.googleapis.com
"""
import io
import json
import zipfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.request import urlopen

OUTPUT = Path(__file__).parent / "data" / "osv-snapshot.json"

ECOSYSTEMS = {
    "npm":       "npm",
    "PyPI":      "PyPI",
    "Go":        "Go",
    "crates.io": "crates.io",
    "Maven":     "Maven",
    "RubyGems":  "RubyGems",
}
BASE_URL = "https://osv-vulnerabilities.storage.googleapis.com/{ecosystem}/all.zip"
TARGET_SEVERITIES = {"HIGH", "CRITICAL"}


def fetch_ecosystem(ecosystem_key: str, ecosystem_label: str) -> list[dict]:
    url = BASE_URL.format(ecosystem=ecosystem_key)
    print(f"  Downloading {ecosystem_label}...", end=" ", flush=True)
    try:
        with urlopen(url, timeout=60) as resp:  # noqa: S310
            data = resp.read()
    except Exception as exc:
        print(f"SKIP ({exc})")
        return []

    entries: list[dict] = []
    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        for name in zf.namelist():
            if not name.endswith(".json"):
                continue
            try:
                vuln = json.loads(zf.read(name))
            except json.JSONDecodeError:
                continue

            severity = _extract_severity(vuln)
            if severity not in TARGET_SEVERITIES:
                continue

            for affected in vuln.get("affected", []):
                pkg = affected.get("package", {})
                if pkg.get("ecosystem", "").lower() != ecosystem_label.lower():
                    continue

                ranges: list[dict] = []
                for r in affected.get("ranges", []):
                    if r.get("type") != "SEMVER":
                        continue
                    intro, fixed = "", None
                    for ev in r.get("events", []):
                        if "introduced" in ev:
                            intro = ev["introduced"]
                        if "fixed" in ev:
                            fixed = ev["fixed"]
                    if intro is not None:
                        ranges.append({"introduced": intro, "fixed": fixed})

                if ranges:
                    entries.append({
                        "id": vuln.get("id", "UNKNOWN"),
                        "ecosystem": ecosystem_label,
                        "package": pkg.get("name", "unknown"),
                        "ranges": ranges,
                        "severity": severity,
                        "summary": vuln.get("summary", "")[:200],
                        "osv_url": f"https://osv.dev/vulnerability/{vuln.get('id', '')}",
                    })

    print(f"{len(entries)} entries")
    return entries


def _extract_severity(vuln: dict) -> str:
    for sev in vuln.get("severity", []):
        score = sev.get("score", "")
        if "CRITICAL" in score.upper():
            return "CRITICAL"
        if "HIGH" in score.upper():
            return "HIGH"
    # Fall back to database_specific CVSS
    for affected in vuln.get("affected", []):
        for sev in affected.get("severity", []):
            score = str(sev.get("score", ""))
            try:
                if float(score) >= 9.0:
                    return "CRITICAL"
                if float(score) >= 7.0:
                    return "HIGH"
            except ValueError:
                pass
    return "UNKNOWN"


def main() -> None:
    print("Updating OSV snapshot...")
    now = datetime.now(timezone.utc)
    expires = now + timedelta(days=90)

    all_entries: list[dict] = []
    for key, label in ECOSYSTEMS.items():
        all_entries.extend(fetch_ecosystem(key, label))

    snapshot = {
        "generated_at": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "expires_at": expires.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "ecosystems": list(ECOSYSTEMS.values()),
        "total_entries": len(all_entries),
        "entries": all_entries,
    }

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(snapshot, indent=2), encoding="utf-8")
    print(f"\nWrote {len(all_entries)} entries to {OUTPUT}")
    print(f"Snapshot valid until: {expires.strftime('%Y-%m-%d')}")


if __name__ == "__main__":
    main()
```

- [ ] **Step 2: Verify script syntax**

```bash
python -m py_compile skills/oss-audit/scripts/update_osv_snapshot.py
ruff check skills/oss-audit/scripts/update_osv_snapshot.py
```

Expected: no errors

- [ ] **Step 3: Commit**

```bash
git add skills/oss-audit/scripts/update_osv_snapshot.py
git commit -m "feat: add update_osv_snapshot.py maintainer tool for refreshing CVE data"
```

---

## Task 7: Reference Files — Criteria, Licenses, Checklist

**Files:**
- Create: `skills/oss-audit/references/ossf-criteria.md`
- Create: `skills/oss-audit/references/license-catalog.md`
- Create: `skills/oss-audit/references/checklist.md`

- [ ] **Step 1: Create ossf-criteria.md**

Create `skills/oss-audit/references/ossf-criteria.md`:

```markdown
# OSSF Evaluation Criteria | OSSF 评估标准

Reference: https://github.com/ossf/wg-best-practices-os-developers/blob/main/docs/Concise-Guide-for-Evaluating-Open-Source-Software.md

---

## Maintenance & Sustainability | 维护性与可持续性

- **Activity Level 活跃度**: Significant commits within last 12 months | 过去 12 个月内有显著提交
- **Maintainer Diversity 维护者多样性**: Multiple maintainers from different organizations | 来自不同组织的多名维护者
- **Release Recency 发布频率**: Last release within 12 months | 最近一次发布在 12 个月内
- **Version Stability 版本稳定性**: Not permanently pre-release (0.x, alpha, beta) | 未永久停留在预发布状态

## Security Practices | 安全实践

- **Best Practices Badge 最佳实践徽章**: OpenSSF Best Practices badge present | 具有 OpenSSF 最佳实践徽章
- **Security Documentation 安全文档**: SECURITY.md with disclosure policy | 具有包含披露政策的 SECURITY.md
- **Vulnerability Response 漏洞响应**: Timely CVE fixes, LTS versions | 及时修复 CVE，提供 LTS 版本
- **Dependency Health 依赖健康**: Dependencies relatively up to date | 依赖相对最新
- **No Known Critical CVEs 无已知严重漏洞**: Free from critical/high vulnerabilities | 无严重/高危漏洞
- **Testing Practices 测试实践**: Automated tests with good coverage | 自动化测试且覆盖率良好
- **Secure Defaults 安全默认值**: Default configuration is secure | 默认配置是安全的

## Adoption & Licensing | 采用度与许可证

- **License Clarity 许可证清晰度**: OSI-approved license clearly stated | 清晰声明 OSI 批准的许可证
- **License Compatibility 许可证兼容性**: No conflicts across dependency tree | 依赖树中无许可证冲突
- **Significant Adoption 显著采用度**: Used by multiple organizations | 被多个组织使用

## Code & Architecture Quality | 代码与架构质量

- **CI/CD Presence CI/CD 存在**: Automated build and test pipeline | 自动化构建和测试流水线
- **Static Analysis 静态分析**: Linting and code quality tools configured | 已配置代码检查和质量工具
- **No Malicious Code 无恶意代码**: No suspicious installation scripts | 无可疑安装脚本
- **Test Completeness 测试完整性**: All defined tests pass | 所有测试通过

## Documentation & Community | 文档与社区

- **README Quality README 质量**: Covers installation, usage, examples, license | 涵盖安装、使用、示例、许可证
- **Contribution Guide 贡献指南**: CONTRIBUTING.md present and clear | 存在清晰的 CONTRIBUTING.md
- **Code of Conduct 行为准则**: Community standards documented | 已记录社区标准
- **Issue Templates Issue 模板**: Bug and feature request templates | 缺陷和功能请求模板
- **Governance 治理**: Decision-making process documented | 已记录决策过程
- **CHANGELOG 变更日志**: Version history documented | 已记录版本历史
```

- [ ] **Step 2: Create license-catalog.md**

Create `skills/oss-audit/references/license-catalog.md`:

```markdown
# License Catalog | 许可证目录

Use this catalog to classify license SPDX identifiers into risk tiers.
使用此目录将许可证 SPDX 标识符分类到风险等级。

---

## Tier: permissive | 宽松许可证

Minimal restrictions. Safe for commercial use and integration.
限制极少，适合商业使用和集成。

| SPDX ID | Name |
|---|---|
| MIT | MIT License |
| Apache-2.0 | Apache License 2.0 |
| BSD-2-Clause | BSD 2-Clause "Simplified" |
| BSD-3-Clause | BSD 3-Clause "New" |
| ISC | ISC License |
| BSL-1.0 | Boost Software License 1.0 |
| 0BSD | BSD Zero Clause License |
| Zlib | zlib License |
| Artistic-2.0 | Artistic License 2.0 |

## Tier: public-domain | 公有领域

No copyright restrictions.
无版权限制。

| SPDX ID | Name |
|---|---|
| Unlicense | The Unlicense |
| CC0-1.0 | Creative Commons Zero v1.0 |

## Tier: weak-copyleft | 弱著佐权

Copyleft applies only to the library itself, not to code that uses it.
著佐权仅适用于库本身，不适用于使用该库的代码。

| SPDX ID | Name | Enterprise Risk |
|---|---|---|
| MPL-2.0 | Mozilla Public License 2.0 | Low — file-level |
| LGPL-2.0 | GNU Lesser GPL v2.0 | Medium — dynamic linking OK |
| LGPL-2.1 | GNU Lesser GPL v2.1 | Medium — dynamic linking OK |
| LGPL-3.0 | GNU Lesser GPL v3.0 | Medium — dynamic linking OK |
| EPL-1.0 | Eclipse Public License 1.0 | Medium |
| EPL-2.0 | Eclipse Public License 2.0 | Medium |
| EUPL-1.1 | European Union PL 1.1 | Medium |
| CDDL-1.0 | Common Development & Distribution | Medium |

## Tier: strong-copyleft | 强著佐权

Derivative works must be released under the same license.
衍生作品必须以相同许可证发布。**Enterprise legal review required.**

| SPDX ID | Name | Risk Note |
|---|---|---|
| GPL-2.0 / GPL-2.0-only | GNU GPL v2.0 | High — "viral" copyleft |
| GPL-2.0-or-later | GNU GPL v2.0+ | High |
| GPL-3.0 / GPL-3.0-only | GNU GPL v3.0 | High |
| GPL-3.0-or-later | GNU GPL v3.0+ | High |
| AGPL-3.0 / AGPL-3.0-only | GNU Affero GPL v3.0 | Critical — network use = distribution |
| AGPL-3.0-or-later | GNU Affero GPL v3.0+ | Critical |
| SSPL-1.0 | Server Side Public License | Critical — not OSI approved |

## Tier: non-standard | 非标准许可证

Unknown, proprietary, or non-OSI-approved licenses. Manual legal review required.
未知、专有或非 OSI 批准的许可证，需要法律手动审查。

Examples: WTFPL, Proprietary, Commercial, BSL (Busl-1.1 — not same as BSL-1.0)

## Tier: unknown | 未知

License not declared or not parseable. Treat as non-standard.
未声明或无法解析的许可证，视为非标准处理。
```

- [ ] **Step 3: Create checklist.md**

Create `skills/oss-audit/references/checklist.md`:

```markdown
# OSS Audit Checklist | 开源审计检查清单

Complete bilingual checklist of all checks, organized by domain.
所有检查项的完整双语检查清单，按域组织。

Severity levels | 严重性级别: CRITICAL 严重 · HIGH 高 · MEDIUM 中 · LOW 低 · INFO 信息

---

## Domain 1 — License & Compliance | 许可证与合规性

| # | Check (EN) | 检查项 (ZH) | Severity | How to Check |
|---|---|---|---|---|
| L1 | LICENSE file present | LICENSE 文件存在 | CRITICAL | check_files.py |
| L2 | License is OSI-approved | 许可证为 OSI 批准 | CRITICAL | license-catalog.md lookup |
| L3 | License risk tier classified | 许可证风险等级已分类 | HIGH | extract_licenses.py + catalog |
| L4 | SPDX identifier is valid | SPDX 标识符有效 | MEDIUM | license-catalog.md lookup |
| L5 | Dependency licenses extracted | 依赖许可证已提取 | HIGH | extract_licenses.py |
| L6 | No strong-copyleft deps without justification | 无未说明理由的强著佐权依赖 | HIGH | Claude reasoning |
| L7 | No non-standard dep licenses | 无非标准依赖许可证 | HIGH | extract_licenses.py tier |

## Domain 2 — Security | 安全

| # | Check (EN) | 检查项 (ZH) | Severity | How to Check |
|---|---|---|---|---|
| S1 | SECURITY.md present | SECURITY.md 存在 | CRITICAL | check_files.py |
| S2 | SECURITY.md has disclosure policy | SECURITY.md 包含披露政策 | CRITICAL | Claude read + reason |
| S3 | No known HIGH/CRITICAL CVEs | 无已知高危/严重 CVE | CRITICAL | scan_vulnerabilities.py |
| S4 | No hardcoded secrets in tracked files | 已跟踪文件中无硬编码密钥 | CRITICAL | Claude grep for patterns |
| S5 | Dep versions not in vulnerable ranges | 依赖版本不在漏洞范围内 | HIGH | scan_vulnerabilities.py |
| S6 | Signed commits or tag signing | 签名提交或签名标签 | LOW | git log --show-signature |

## Domain 3 — Governance & Community | 治理与社区

| # | Check (EN) | 检查项 (ZH) | Severity | How to Check |
|---|---|---|---|---|
| G1 | README.md present | README.md 存在 | HIGH | check_files.py |
| G2 | README.md is substantive (not placeholder) | README.md 内容充实 | HIGH | Claude read + reason |
| G3 | CONTRIBUTING.md present | CONTRIBUTING.md 存在 | HIGH | check_files.py |
| G4 | CODE_OF_CONDUCT.md present | CODE_OF_CONDUCT.md 存在 | MEDIUM | check_files.py |
| G5 | Issue templates present | Issue 模板存在 | MEDIUM | check_files.py |
| G6 | PR/MR template present | PR/MR 模板存在 | MEDIUM | check_files.py |
| G7 | CODEOWNERS present | CODEOWNERS 存在 | LOW | check_files.py |
| G8 | Multiple contributors in git log | git 历史有多名贡献者 | MEDIUM | git log analysis |

## Domain 4 — Architecture & Code Quality | 架构与代码质量

| # | Check (EN) | 检查项 (ZH) | Severity | How to Check |
|---|---|---|---|---|
| A1 | CI/CD workflow present | CI/CD 工作流存在 | HIGH | check_files.py |
| A2 | Test suite directory present | 测试套件目录存在 | HIGH | check_files.py |
| A3 | Linting config present | 代码检查配置存在 | MEDIUM | detect_manifests + Claude |
| A4 | .gitignore present | .gitignore 存在 | MEDIUM | check_files.py |
| A5 | No large binaries in git history | git 历史无大型二进制文件 | MEDIUM | Claude git analysis |
| A6 | Semantic versioning in tags | 标签遵循语义化版本 | LOW | git tag analysis |

## Domain 5 — Documentation | 文档

| # | Check (EN) | 检查项 (ZH) | Severity | How to Check |
|---|---|---|---|---|
| D1 | README covers install, usage, examples, license | README 涵盖安装、使用、示例、许可证 | MEDIUM | Claude read + reason |
| D2 | CHANGELOG.md present | CHANGELOG.md 存在 | LOW | check_files.py |
| D3 | docs/ directory or inline API docs | docs/ 目录或内联 API 文档 | LOW | check_files.py |
| D4 | Examples or quickstart present | 存在示例或快速入门 | LOW | Claude read README |

## Domain 6 — Maintenance & Sustainability | 维护性与可持续性

| # | Check (EN) | 检查项 (ZH) | Severity | How to Check |
|---|---|---|---|---|
| M1 | Commits within last 12 months | 过去 12 个月有提交 | HIGH | git log --since |
| M2 | More than 1 contributor | 超过 1 名贡献者 | MEDIUM | git log authors |
| M3 | No permanently-stale branches | 无长期停滞分支 | LOW | git branch analysis |
| M4 | Version not permanently pre-release | 版本未永久处于预发布状态 | LOW | git tag analysis |

## Domain 7 — Organization Requirements | 组织自定义要求 (optional)

Loaded from `.oss-audit/org-requirements.md` in the target repo if present.
若目标仓库中存在 `.oss-audit/org-requirements.md` 则加载。

Severity and check logic are defined by the organization in that file.
严重性和检查逻辑由组织在该文件中定义。

---

## Scoring Guide | 评分指南

| Domain | Max Score | Notes |
|---|---|---|
| License & Compliance | 20 | Weighted by severity of failing checks |
| Security | 20 | Weighted by severity of failing checks |
| Governance & Community | 20 | Weighted by severity of failing checks |
| Architecture & Code Quality | 20 | Weighted by severity of failing checks |
| Documentation | 10 | Weighted by severity of failing checks |
| Maintenance & Sustainability | 10 | Weighted by severity of failing checks |
| **Total** | **100** | |

Severity weight within domain (indicative): CRITICAL −80%, HIGH −50%, MEDIUM −20%, LOW −5%
```

- [ ] **Step 4: Commit**

```bash
git add skills/oss-audit/references/ossf-criteria.md \
        skills/oss-audit/references/license-catalog.md \
        skills/oss-audit/references/checklist.md
git commit -m "docs: add OSSF criteria, license catalog, and audit checklist references"
```

---

## Task 8: Reference Files — Templates and Platform Tools

**Files:**
- Create: `skills/oss-audit/references/report-template.md`
- Create: `skills/oss-audit/references/platform-tools.md`
- Create: `skills/oss-audit/references/org-requirements.template.md`

- [ ] **Step 1: Create report-template.md**

Create `skills/oss-audit/references/report-template.md`:

```markdown
# OSS Audit Report | 开源审计报告

<!-- Fill in repo name and scan date -->
**Repository | 仓库:** `<repo-name>`
**Scan Date | 扫描日期:** `<YYYY-MM-DD>`
**Plugin Version | 插件版本:** `<vX.Y.Z>`
**OSV Snapshot | OSV 快照:** `<generated_at>`
**Total Score | 总分:** `<score>/100`

---

## Executive Summary | 执行摘要

| Domain 域 | Score 分数 | Status 状态 |
|---|---|---|
| License & Compliance 许可证与合规 | X/20 | ✅ / ⚠️ / ❌ |
| Security 安全 | X/20 | ✅ / ⚠️ / ❌ |
| Governance & Community 治理与社区 | X/20 | ✅ / ⚠️ / ❌ |
| Architecture & Code Quality 架构与代码质量 | X/20 | ✅ / ⚠️ / ❌ |
| Documentation 文档 | X/10 | ✅ / ⚠️ / ❌ |
| Maintenance & Sustainability 维护性 | X/10 | ✅ / ⚠️ / ❌ |
| **Total 合计** | **X/100** | |

Score guide | 评分参考: ≥90 ✅ Excellent · 70–89 ⚠️ Needs improvement · <70 ❌ Action required

---

## Critical Findings | 严重发现

<!-- List all CRITICAL severity findings here -->
<!-- 在此列出所有严重级别发现 -->

## High Findings | 高危发现

<!-- List all HIGH severity findings here -->
<!-- 在此列出所有高危级别发现 -->

## Medium Findings | 中危发现

## Low Findings | 低危发现

## Info | 信息

---

## Domain Details | 域详情

### Domain 1 — License & Compliance | 许可证与合规性

**Project License | 项目许可证:** `<SPDX-ID>` (`<tier>`)

**Dependency Licenses | 依赖许可证:**

| Package | Version | License | Tier | Ecosystem |
|---|---|---|---|---|
| | | | | |

**Findings | 发现:**
- [ ] ...

---

### Domain 2 — Security | 安全

**CVE Findings | CVE 发现:**

| Package | Version | CVE | Severity | Fixed In | Details |
|---|---|---|---|---|---|
| | | | | | |

**Findings | 发现:**
- [ ] ...

---

### Domain 3 — Governance & Community | 治理与社区

**Findings | 发现:**
- [ ] ...

---

### Domain 4 — Architecture & Code Quality | 架构与代码质量

**Detected Ecosystems | 检测到的生态系统:** `<list>`

**Findings | 发现:**
- [ ] ...

---

### Domain 5 — Documentation | 文档

**Findings | 发现:**
- [ ] ...

---

### Domain 6 — Maintenance & Sustainability | 维护性与可持续性

**Last Commit | 最近提交:** `<date>`
**Contributors (git log) | 贡献者 (git 日志):** `<count>`

**Findings | 发现:**
- [ ] ...

---

### Domain 7 — Organization Requirements | 组织自定义要求

<!-- Only present if .oss-audit/org-requirements.md was found -->
<!-- 仅当找到 .oss-audit/org-requirements.md 时显示 -->

**Findings | 发现:**
- [ ] ...

---

## Recommended Actions | 建议措施

Priority order | 优先顺序:

1. **Immediate (CRITICAL) | 立即处理 (严重):**
   - ...

2. **Short-term (HIGH) | 短期 (高危):**
   - ...

3. **Medium-term (MEDIUM) | 中期 (中危):**
   - ...

---

*Generated by oss-audit plugin v<X.Y.Z> | 由 oss-audit 插件 v<X.Y.Z> 生成*
*OSV snapshot: <generated_at> | OSV 快照：<generated_at>*
*Vulnerability coverage: HIGH + CRITICAL CVEs only | 漏洞覆盖：仅高危和严重 CVE*
```

- [ ] **Step 2: Create platform-tools.md**

Create `skills/oss-audit/references/platform-tools.md`:

```markdown
# Platform Tool Mapping | 平台工具映射

This file maps generic actions to the correct tool names on each supported CLI platform.
Consult this file in Step 0 of the scan to ensure you use the right tools.

本文件将通用操作映射到每个支持的 CLI 平台的正确工具名称。
在扫描的步骤 0 中查阅此文件，确保使用正确的工具。

---

## Tool Mapping Table | 工具映射表

| Action 操作 | Claude Code | Gemini CLI | Codex CLI |
|---|---|---|---|
| Run shell command 运行 shell 命令 | `Bash` | `run_command` | `bash` |
| Read file content 读取文件内容 | `Read` | `read_file` | `read` |
| Find files by pattern 按模式查找文件 | `Glob` | `find_files` | `glob` |
| Search file contents 搜索文件内容 | `Grep` | `search_files` | `grep` |
| List directory 列出目录 | `Bash ls` | `list_directory` | `ls` |

> **Note 注意:** Gemini CLI and Codex CLI tool names are indicative.
> Verify against the platform's current documentation if a tool call fails.
> Gemini CLI 和 Codex CLI 工具名称仅供参考。
> 如果工具调用失败，请对照平台当前文档进行验证。

---

## Running Scripts | 运行脚本

On all platforms, scripts are invoked via the shell command tool:

所有平台均通过 shell 命令工具调用脚本：

### Claude Code
```
Bash: python skills/oss-audit/scripts/check_files.py <repo_path>
```

### Gemini CLI
```
run_command: python skills/oss-audit/scripts/check_files.py <repo_path>
```

### Codex CLI
```
bash: python skills/oss-audit/scripts/check_files.py <repo_path>
```

---

## Detecting the Current Platform | 检测当前平台

The platform is determined by which tools are available in the current session.
Try calling `Bash` first — if unavailable, try `run_command`, then `bash`.

通过当前会话中可用的工具确定平台。
首先尝试调用 `Bash`，如不可用，则尝试 `run_command`，然后是 `bash`。

---

## Git Commands | Git 命令

Git commands are identical across platforms, only the tool name changes:

Git 命令在各平台上相同，仅工具名称不同：

```bash
# Contributor count | 贡献者数量
git log --format="%ae" | sort -u | wc -l

# Recent activity | 近期活动
git log --since="1 year ago" --oneline | wc -l

# Version tags | 版本标签
git tag --list "v*" | tail -5
```
```

- [ ] **Step 3: Create org-requirements.template.md**

Create `skills/oss-audit/references/org-requirements.template.md`:

```markdown
# Organization OSS Requirements Template | 组织开源要求模板

## How to Use | 使用方法

1. Copy this file to `.oss-audit/org-requirements.md` in your repository
2. Uncomment and fill in the requirements relevant to your organization
3. The oss-audit skill will automatically pick up this file as Domain 7

1. 将此文件复制到仓库中的 `.oss-audit/org-requirements.md`
2. 取消注释并填入您组织相关的要求
3. oss-audit 技能将自动将此文件作为域 7 处理

## Format | 格式

Each requirement line:
- `- [x]` = check this requirement against the repo
- `[CRITICAL/HIGH/MEDIUM/LOW]` = severity if this requirement fails
- Description in English (and optionally Chinese)

每条要求行：
- `- [x]` = 对仓库检查此要求
- `[严重/高/中/低]` = 此要求失败时的严重性
- 用英文（以及可选的中文）描述

---

## Architecture Standards | 架构标准

# - [ ] [HIGH] All services must expose a /health endpoint
#       所有服务必须暴露 /health 端点
# - [ ] [MEDIUM] No circular dependencies between modules
#       模块之间不得有循环依赖

## Security Requirements | 安全要求

# - [ ] [CRITICAL] No GPL-3.0 or AGPL-3.0 dependencies (legal policy)
#       不得有 GPL-3.0 或 AGPL-3.0 依赖（法律政策）
# - [ ] [HIGH] All dependencies must be pinned to exact versions
#       所有依赖必须固定到确切版本
# - [ ] [HIGH] SBOM (Software Bill of Materials) must be present as sbom.json
#       软件物料清单 (SBOM) 必须以 sbom.json 形式存在

## Compliance Requirements | 合规要求

# - [ ] [HIGH] All contributors must have signed a CLA
#       所有贡献者必须签署 CLA
# - [ ] [MEDIUM] Repository must be registered in internal software catalog
#       仓库必须在内部软件目录中注册
# - [ ] [MEDIUM] License must be approved by legal team (see approved-licenses.md)
#       许可证必须经法律团队批准（见 approved-licenses.md）

## Custom Checklist | 自定义检查项

# Add any organization-specific items below | 在下方添加组织特定项目
# - [ ] [MEDIUM] ...
```

- [ ] **Step 4: Commit**

```bash
git add skills/oss-audit/references/report-template.md \
        skills/oss-audit/references/platform-tools.md \
        skills/oss-audit/references/org-requirements.template.md
git commit -m "docs: add report template, platform tools mapping, and org requirements template"
```

---

## Task 9: SKILL.md

**Files:**
- Create: `skills/oss-audit/SKILL.md`

- [ ] **Step 1: Create SKILL.md**

Create `skills/oss-audit/SKILL.md`:

````markdown
---
name: oss-audit
description: >
  This skill should be used when the user asks to "scan this repo for open source
  compliance", "audit open source standards", "check if this repo meets OSS
  requirements", "run an OSS audit", "verify open source license compliance",
  "check security of dependencies", "evaluate this project against open source
  best practices", "扫描开源合规性", "审查开源标准", "检查开源许可证",
  "开源安全审计", "验证开源最佳实践", or "检查依赖安全漏洞". Scans a git
  repository across 6 domains: License, Security, Governance, Architecture,
  Documentation, Maintenance. Optional Domain 7 from .oss-audit/org-requirements.md.
  Bilingual output (English + Chinese). Works on Claude Code, Gemini CLI, Codex CLI.
version: 0.1.0
---

# OSS Audit

Scan a git repository against open-source standards across 6 domains.
Output: severity-tagged findings + per-domain scores + optional markdown report.

## Step 0 — Language & Target Detection

**Detect language (LANG):**
- If user message contains Chinese characters or `--lang zh`: LANG=zh
- If `--lang en` specified: LANG=en
- Default: LANG=en

**Detect target repo path (REPO):**
- If a path is mentioned in the user message: use that path
- Otherwise: use current working directory (`.`)

**Detect platform tools:**
- Consult `references/platform-tools.md` for the shell command tool name on this platform
- All scripts are invoked via the shell command tool

## Step 1 — Run Scripts (Deterministic Phase)

Run each script. All output JSON to stdout and exit with code 0.
If a script produces non-JSON output or errors, log `WARN: <script> failed — partial results` and continue.

**1a. File presence checks:**
```
python skills/oss-audit/scripts/check_files.py <REPO>
```
→ Capture JSON array as FILE_RESULTS

**1b. Manifest detection:**
```
python skills/oss-audit/scripts/detect_manifests.py <REPO>
```
→ Capture JSON array as MANIFEST_RESULTS

**1c. License extraction:**
```
python skills/oss-audit/scripts/extract_licenses.py <REPO>
```
→ Capture JSON array as LICENSE_RESULTS

**1d. Vulnerability scan:**
```
python skills/oss-audit/scripts/scan_vulnerabilities.py <REPO>
```
→ Capture JSON array as CVE_RESULTS

## Step 2 — Reasoning Phase

Parse all JSON outputs from Step 1, then evaluate each domain.

### Domain 1 — License & Compliance

From FILE_RESULTS and LICENSE_RESULTS:
- CRITICAL if LICENSE file missing (L1)
- Read LICENSE file → check against `references/license-catalog.md`:
  - CRITICAL if license not OSI-approved (L2)
  - HIGH: classify tier (L3)
- MEDIUM if SPDX identifier malformed (L4)
- From LICENSE_RESULTS:
  - HIGH if any dep has tier `strong-copyleft` without a documented justification (L6)
  - HIGH if any dep has tier `non-standard` or `unknown` (L7)

### Domain 2 — Security

From FILE_RESULTS and CVE_RESULTS:
- CRITICAL if SECURITY.md missing (S1)
- Read SECURITY.md → CRITICAL if no disclosure policy found (S2)
- CRITICAL for each entry in CVE_RESULTS with severity HIGH or CRITICAL (S3)
- Scan tracked files for secret patterns: search for `password\s*=`, `api_key\s*=`,
  `secret\s*=`, `token\s*=` in non-test, non-example files → CRITICAL if found (S4)
- HIGH for each dep version in a vulnerable range per CVE_RESULTS (S5)

### Domain 3 — Governance & Community

From FILE_RESULTS:
- HIGH if README.md missing (G1)
- Read README.md → HIGH if fewer than 3 of these sections found:
  Installation, Usage, Examples, License, Contributing (G2)
- HIGH if CONTRIBUTING.md missing (G3)
- MEDIUM if CODE_OF_CONDUCT.md missing (G4)
- MEDIUM if no issue templates in .github/ or .gitlab/ (G5)
- MEDIUM if no PR/MR template (G6)
- LOW if CODEOWNERS missing (G7)
- Run: `git -C <REPO> log --format="%ae" | sort -u | wc -l`
  MEDIUM if contributor count < 2 (G8)

### Domain 4 — Architecture & Code Quality

From FILE_RESULTS:
- HIGH if CI/CD missing — neither .github/workflows nor .gitlab/ci exists (A1)
- HIGH if no test directory found (A2)
- MEDIUM if .gitignore missing (A4)
Search for linting configs: `.eslintrc*`, `ruff.toml`, `.pylintrc`, `.golangci.yml`,
`pyproject.toml` with `[tool.ruff]` or `[tool.pylint]` → MEDIUM if none found (A3)
Run: `git -C <REPO> log --all --diff-filter=A -- "*.exe" "*.dll" "*.so" "*.dylib" | head -5`
MEDIUM if large binaries detected (A5)
Run: `git -C <REPO> tag --list "v*" | head -1`
LOW if no semantic version tags found (A6)

### Domain 5 — Documentation

Read README.md:
- MEDIUM if fewer than 3 of: Installation, Usage, Examples, License sections found (D1)
- LOW if CHANGELOG.md missing (D2)
- LOW if docs/ directory missing and no inline API docs pattern found (D3)
- LOW if no examples directory or examples section in README (D4)

### Domain 6 — Maintenance & Sustainability

Run: `git -C <REPO> log --since="1 year ago" --oneline | wc -l`
- HIGH if result is 0 (no commits in last 12 months) (M1)

Run: `git -C <REPO> log --format="%ae" | sort -u`
- MEDIUM if fewer than 2 unique contributor emails (M2)

Run: `git -C <REPO> tag --list "v*" | head -3`
- LOW if all tags match `0.*` or contain `alpha`/`beta`/`rc` (M4)

### Domain 7 — Organization Requirements (optional)

Check if `<REPO>/.oss-audit/org-requirements.md` exists.
- If NOT found: add `INFO: No org-requirements.md found — using universal standards only`
  (ZH: `信息: 未找到 org-requirements.md —— 仅使用通用标准`)
- If found: read the file, evaluate each `- [x]` item against the repo,
  emit a finding at the stated severity for each failing item.

## Step 3 — Score & Output

### Calculate Domain Scores

For each domain, start at max score and deduct based on findings:
- CRITICAL finding: deduct 80% of domain max
- HIGH finding: deduct 50% of domain max per finding (cap at 80%)
- MEDIUM finding: deduct 20% of domain max per finding (cap at 40%)
- LOW finding: deduct 5% of domain max per finding (cap at 10%)
- Minimum domain score: 0

Domain maxima: License 20 · Security 20 · Governance 20 · Architecture 20 · Docs 10 · Maintenance 10

### Format Terminal Output

Use LANG to select severity labels from the Language Guide below.
Group findings by severity (CRITICAL first), then domain.

```
[CRITICAL] <finding>
[HIGH]     <finding>
[MEDIUM]   <finding>
[LOW]      <finding>
[INFO]     <finding>
──────────────────────────────────────────────────────────────
Domain scores: License X/20 · Security X/20 · Governance X/20
               Architecture X/20 · Docs X/10 · Maintenance X/10
Total: X/100
```

After printing, ask: "Write full report to oss-audit-report.md? (--report)"
If user confirms: use `references/report-template.md` to generate full markdown report in LANG.
Save to `<REPO>/oss-audit-report.md`.

## Language Guide

### Severity Labels

| English | 中文 |
|---|---|
| CRITICAL | 严重 |
| HIGH | 高 |
| MEDIUM | 中 |
| LOW | 低 |
| INFO | 信息 |

### Common Finding Descriptions

| English | 中文 |
|---|---|
| LICENSE file missing | 缺少 LICENSE 文件 |
| License not OSI-approved | 许可证未获 OSI 批准 |
| SECURITY.md missing | 缺少 SECURITY.md 安全政策文件 |
| No disclosure policy in SECURITY.md | SECURITY.md 中无漏洞披露政策 |
| No CI/CD workflow detected | 未检测到 CI/CD 工作流 |
| No test directory found | 未找到测试目录 |
| CONTRIBUTING.md missing | 缺少 CONTRIBUTING.md 贡献指南 |
| CODE_OF_CONDUCT.md missing | 缺少 CODE_OF_CONDUCT.md 行为准则 |
| README.md missing | 缺少 README.md |
| README.md lacks key sections | README.md 缺少关键章节 |
| CHANGELOG.md not found | 未找到 CHANGELOG.md |
| No commits in last 12 months | 过去 12 个月内无提交记录 |
| Single contributor detected | 仅检测到一名贡献者 |
| Hardcoded secret detected | 检测到硬编码密钥 |
| OSV snapshot is stale | OSV 快照已过期 |

## Additional Resources

Consult these references as needed during the scan:

- **`references/ossf-criteria.md`** — Full OSSF evaluation criteria with explanations (bilingual)
- **`references/license-catalog.md`** — SPDX license IDs → risk tier mapping (bilingual)
- **`references/checklist.md`** — Complete checklist of all 40+ checks with severity
- **`references/report-template.md`** — Markdown report structure for --report output
- **`references/platform-tools.md`** — Tool name mapping across Claude / Gemini / Codex
- **`references/org-requirements.template.md`** — Template format for org policy files
````

- [ ] **Step 2: Commit**

```bash
git add skills/oss-audit/SKILL.md
git commit -m "feat: add SKILL.md — Claude orchestration workflow for oss-audit"
```

---

## Task 10: Verify CI Self-Audit Gate

**Files:** None — verification only

- [ ] **Step 1: Run the full test suite**

```bash
cd C:\devSource\nanhu\opensource_skills
pytest tests/ -v
```

Expected output:
```
tests/test_check_files.py ........   PASSED
tests/test_detect_manifests.py ....   PASSED
tests/test_extract_licenses.py ..........   PASSED
tests/test_scan_vulnerabilities.py .........   PASSED
```

- [ ] **Step 2: Run linter across all scripts and tests**

```bash
ruff check skills/oss-audit/scripts/ tests/
```

Expected: no errors

- [ ] **Step 3: Run the self-audit gate (simulating CI job 3)**

```bash
python skills/oss-audit/scripts/check_files.py . --assert-score 90
```

Expected:
```
Self-audit passed: 100/100 >= 90/100
```

If score < 90: a required compliance file is missing. Check which file is absent from the output JSON and add it.

- [ ] **Step 4: Verify snapshot freshness (simulating weekly CI job)**

```bash
python skills/oss-audit/scripts/scan_vulnerabilities.py . --check-freshness
```

Expected: no warnings (seed snapshot generated today)

- [ ] **Step 5: Run detect_manifests against this repo**

```bash
python skills/oss-audit/scripts/detect_manifests.py .
```

Expected: JSON with `pyproject.toml` as python ecosystem, empty otherwise (no node_modules, no go.mod).

- [ ] **Step 6: Run extract_licenses against this repo**

```bash
python skills/oss-audit/scripts/extract_licenses.py .
```

Expected: JSON with `{"package": "oss-audit", "license": "Apache-2.0", "tier": "permissive", "ecosystem": "python"}` from pyproject.toml.

- [ ] **Step 7: Final commit**

```bash
git add .
git status  # confirm nothing untracked left
git commit -m "feat: complete oss-audit skill — all scripts, tests, references, SKILL.md passing CI gate"
```

---

## Self-Review Against Spec

| Spec Requirement | Task Covering It |
|---|---|
| check_files.py → JSON with presence + severity | Task 2 |
| detect_manifests.py → language-agnostic, skip node_modules | Task 3 |
| extract_licenses.py → SPDX tier classification | Task 4 |
| scan_vulnerabilities.py → OSV ranges, version_in_range | Task 5 |
| Seed osv-snapshot.json with valid structure | Task 5 |
| update_osv_snapshot.py for maintainers | Task 6 |
| ossf-criteria.md bilingual | Task 7 |
| license-catalog.md all tiers | Task 7 |
| checklist.md 40+ checks bilingual | Task 7 |
| report-template.md bilingual | Task 8 |
| platform-tools.md Claude/Gemini/Codex | Task 8 |
| org-requirements.template.md | Task 8 |
| SKILL.md: Step 0 language + target detection | Task 9 |
| SKILL.md: Step 1 script invocations | Task 9 |
| SKILL.md: Step 2 per-domain reasoning | Task 9 |
| SKILL.md: Step 3 bilingual output + scoring | Task 9 |
| SKILL.md: Domain 7 org requirements | Task 9 |
| --assert-score 90 CI gate | Task 2 + Task 10 |
| --check-freshness for snapshot age | Task 5 + Task 10 |
| Self-audit score ≥ 90/100 | Task 10 |
| .gitattributes line endings | Task 1 |
