#!/usr/bin/env python3
"""Detect package manifest files in a repository."""
import json
import sys
from pathlib import Path

SKIP_DIRS = {"node_modules", ".git", "vendor", ".venv", "venv", "__pycache__", ".tox"}

MANIFEST_PATTERNS: list[dict] = [
    {"ecosystem": "npm",    "filename": "package.json",
     "lockfiles": ["package-lock.json", "yarn.lock", "pnpm-lock.yaml"]},
    {"ecosystem": "python", "filename": "requirements.txt","lockfiles": []},
    {"ecosystem": "python", "filename": "pyproject.toml",  "lockfiles": []},
    {"ecosystem": "python", "filename": "setup.py",        "lockfiles": []},
    {"ecosystem": "python", "filename": "Pipfile",         "lockfiles": ["Pipfile.lock"]},
    {"ecosystem": "go",     "filename": "go.mod",          "lockfiles": ["go.sum"]},
    {"ecosystem": "rust",   "filename": "Cargo.toml",      "lockfiles": ["Cargo.lock"]},
    {"ecosystem": "java",   "filename": "pom.xml",         "lockfiles": []},
    {"ecosystem": "java",   "filename": "build.gradle",    "lockfiles": []},
    {"ecosystem": "java",   "filename": "build.gradle.kts","lockfiles": []},
    {"ecosystem": "ruby",   "filename": "Gemfile",         "lockfiles": ["Gemfile.lock"]},
    {"ecosystem": "php",    "filename": "composer.json",   "lockfiles": ["composer.lock"]},
    {"ecosystem": "swift",  "filename": "Package.swift",   "lockfiles": ["Package.resolved"]},
    {"ecosystem": "dotnet", "filename": "*.csproj",        "lockfiles": []},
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
