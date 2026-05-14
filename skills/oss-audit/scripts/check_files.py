#!/usr/bin/env python3
"""Check for presence of expected compliance files and directories."""
import json
import sys
from pathlib import Path

CHECKS = [
    {"file": "LICENSE",            "domain": "license",       "severity_if_missing": "CRITICAL"},
    {"file": "SECURITY.md",        "domain": "security",      "severity_if_missing": "CRITICAL"},
    {"file": "README.md",          "domain": "governance",    "severity_if_missing": "HIGH"},
    {"file": "CONTRIBUTING.md",    "domain": "governance",    "severity_if_missing": "HIGH"},
    {"file": "CODE_OF_CONDUCT.md", "domain": "governance",    "severity_if_missing": "MEDIUM"},
    {"file": "CHANGELOG.md",       "domain": "documentation", "severity_if_missing": "LOW"},
    {"file": "CODEOWNERS",         "domain": "governance",    "severity_if_missing": "LOW"},
    {"file": ".gitignore",         "domain": "architecture",  "severity_if_missing": "MEDIUM"},
    {"file": "docs/",              "domain": "documentation", "severity_if_missing": "LOW"},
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
        if args[i] == "--assert-score":
            if i + 1 >= len(args):
                print("error: --assert-score requires an integer argument", file=sys.stderr)
                sys.exit(1)
            try:
                assert_score = int(args[i + 1])
            except ValueError:
                print(
                    f"error: --assert-score value must be an integer, got: {args[i + 1]!r}",
                    file=sys.stderr,
                )
                sys.exit(1)
            i += 2
        else:
            repo_path_str = args[i]
            i += 1

    repo_path = Path(repo_path_str).resolve()

    if not repo_path.is_dir():
        print(
            f"error: repo path does not exist or is not a directory: {repo_path}",
            file=sys.stderr,
        )
        sys.exit(1)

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
