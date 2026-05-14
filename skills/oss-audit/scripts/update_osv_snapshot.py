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


def _extract_severity(vuln: dict) -> str:
    for sev in vuln.get("severity", []):
        score = str(sev.get("score", "")).upper()
        if "CRITICAL" in score:
            return "CRITICAL"
        if "HIGH" in score:
            return "HIGH"
    for affected in vuln.get("affected", []):
        for sev in affected.get("severity", []):
            try:
                score_val = float(sev.get("score", 0))
                if score_val >= 9.0:
                    return "CRITICAL"
                if score_val >= 7.0:
                    return "HIGH"
            except (ValueError, TypeError):
                pass
    return "UNKNOWN"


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


def main() -> None:
    print("Updating OSV snapshot...")
    now = datetime.now(timezone.utc)
    expires_at = now + timedelta(days=180)

    all_entries: list[dict] = []
    for key, label in ECOSYSTEMS.items():
        all_entries.extend(fetch_ecosystem(key, label))

    snapshot = {
        "generated_at": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "expires_at": expires_at.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "ecosystems": list(ECOSYSTEMS.values()),
        "total_entries": len(all_entries),
        "note": (
            "HIGH+CRITICAL CVEs only. Run update_osv_snapshot.py to refresh before release."
        ),
        "entries": all_entries,
    }

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(snapshot, indent=2), encoding="utf-8")
    print(f"\nWrote {len(all_entries)} entries to {OUTPUT}")


if __name__ == "__main__":
    main()
