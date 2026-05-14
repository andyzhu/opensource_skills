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
    # Handle "MIT OR Apache-2.0" style — take first known match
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

    if lic := pkg.get("license"):
        results.append(_make_entry(pkg.get("name", "project"), pkg.get("version", ""), lic, "npm"))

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

        results = []
        for lic_el in root.findall(f".//{prefix}license"):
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
