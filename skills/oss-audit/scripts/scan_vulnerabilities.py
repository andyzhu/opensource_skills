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


def check_freshness(snapshot: dict) -> list[str]:
    """Return warning messages about snapshot age. Non-empty list means stale."""
    warnings: list[str] = []
    generated_at = datetime.fromisoformat(snapshot["generated_at"].replace("Z", "+00:00"))
    age_days = (datetime.now(timezone.utc) - generated_at).days

    if age_days > STALE_DAYS:
        warnings.append(
            f"OSV snapshot is {age_days} days old (>180 days) — vulnerability data is stale"
        )
    elif age_days > WARN_DAYS:
        warnings.append(f"OSV snapshot is {age_days} days old — consider updating plugin")
    return warnings


def _get_npm_deps(repo_path: Path) -> list[tuple[str, str]]:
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

    index: dict[tuple[str, str], list[dict]] = {}
    for entry in entries:
        key = (entry["ecosystem"], entry["package"])
        index.setdefault(key, []).append(entry)

    findings: list[dict] = []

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

    snapshot_path = DEFAULT_SNAPSHOT

    if check_fresh:
        if not snapshot_path.exists():
            print("WARNING: OSV snapshot not found", file=sys.stderr)
            sys.exit(0)
        snapshot = load_snapshot(snapshot_path)
        warnings = check_freshness(snapshot)
        for w in warnings:
            print(f"WARNING: {w}", file=sys.stderr)
        if warnings and strict:
            sys.exit(1)
        return

    repo_path = Path(repo_path_str).resolve()
    findings = scan_vulnerabilities(repo_path, snapshot_path)
    print(json.dumps(findings, indent=2))


if __name__ == "__main__":
    main()
