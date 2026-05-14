# OSS Audit Skill — Design Specification

**Date:** 2026-05-14
**Status:** Approved for implementation
**Author:** andy zhu

---

## Overview

A brand-new standalone Claude Code plugin (`opensource_skills`) that scans any git
repository to verify compliance with open-source standards. The plugin is multi-platform
(Claude Code, Gemini CLI, Codex CLI), multi-language (English + Chinese), and self-auditing
— the plugin repo itself must score ≥ 90/100 against its own scan.

**Reference standards:**
- [OSSF Concise Guide for Evaluating Open Source Software](https://github.com/ossf/wg-best-practices-os-developers/blob/main/docs/Concise-Guide-for-Evaluating-Open-Source-Software.md)
- [libresource open-source-checklist](https://github.com/libresource/open-source-checklist)
- License catalog: [choosealicense.com](https://choosealicense.com/licenses/) + [LeanIX TRM](https://www.leanix.net/en/wiki/trm/open-source-licenses)

---

## Section 1 — Plugin Structure & Manifest

### Repository Layout

```
opensource_skills/                      ← root of the plugin repo (C:\devSource\nanhu\opensource_skills)
│
├── .claude-plugin/
│   └── plugin.json                     ← Claude Code manifest
│
├── .gemini/
│   └── plugin.json                     ← Gemini CLI manifest
│
├── .codex/
│   └── plugin.json                     ← Codex CLI manifest
│
├── skills/
│   └── oss-audit/                      ← the single skill in this plugin
│       ├── SKILL.md                    ← orchestration workflow (platform-agnostic)
│       ├── references/
│       │   ├── ossf-criteria.md        ← OSSF evaluation criteria (bilingual EN/ZH)
│       │   ├── license-catalog.md      ← SPDX licenses → risk tier mapping (bilingual)
│       │   ├── checklist.md            ← 40+ checks with severity + bilingual labels
│       │   ├── report-template.md      ← markdown audit report structure (bilingual)
│       │   ├── platform-tools.md       ← tool name mapping: Claude / Gemini / Codex
│       │   └── org-requirements.template.md  ← org policy placeholder template
│       └── scripts/
│           ├── check_files.py          ← file/directory presence checks
│           ├── detect_manifests.py     ← discovers package manifests (all ecosystems)
│           ├── extract_licenses.py     ← extracts + tiers dependency licenses
│           ├── scan_vulnerabilities.py ← cross-refs deps against OSV snapshot
│           ├── update_osv_snapshot.py  ← maintainer tool: refresh bundled CVE data
│           └── data/
│               └── osv-snapshot.json  ← bundled HIGH+CRITICAL CVE index (~2.9 MB)
│
├── tests/                              ← pytest test suite (repo root, not inside skills/)
│   ├── test_check_files.py
│   ├── test_detect_manifests.py
│   ├── test_extract_licenses.py
│   └── test_scan_vulnerabilities.py
│
├── .github/                            ← GitHub hosting
│   ├── ISSUE_TEMPLATE/
│   │   ├── bug_report.md
│   │   └── feature_request.md
│   ├── PULL_REQUEST_TEMPLATE.md
│   └── workflows/
│       └── ci.yml                      ← lint + test + self-audit
│
├── .gitlab/                            ← GitLab hosting
│   ├── issue_templates/
│   │   ├── bug_report.md
│   │   └── feature_request.md
│   ├── merge_request_templates/
│   │   └── default.md
│   └── ci/
│       └── .gitlab-ci.yml
│
├── .oss-audit/
│   └── org-requirements.md            ← plugin's own org policy (dogfood demo)
│
├── pyproject.toml                      ← ruff linting config + pytest config
├── .gitignore
├── LICENSE                             ← Apache-2.0
├── README.md                           ← EN + ZH usage, install on all 3 CLIs
├── SECURITY.md                         ← vulnerability disclosure policy
├── CONTRIBUTING.md                     ← dev setup, adding checks, translation guide
├── CODE_OF_CONDUCT.md                  ← Contributor Covenant v2.1
├── CHANGELOG.md                        ← Keep-a-Changelog format
└── CODEOWNERS                          ← * @<org>/maintainers (placeholder)
```

### License Choice

**Apache-2.0** — permissive, includes patent grant, enterprise-safe, compatible with
MIT and GPL-2.0+ dependencies. Scripts use Python stdlib only → zero third-party
dependency risk for the plugin itself.

### Multi-Platform Discovery

Each platform manifest points to the same `skills/oss-audit/` directory. No skill
content is duplicated across platforms. SKILL.md instructs the AI to consult
`references/platform-tools.md` for the exact tool names available on the current CLI.

---

## Section 2 — Scan Domains & Workflow

### The 6 Universal Domains (+ 1 Optional)

Every finding carries a severity: `CRITICAL` / `HIGH` / `MEDIUM` / `LOW` / `INFO`

#### Domain 1 — License & Compliance *(script-driven)*

| Check | Severity if Failing |
|---|---|
| `LICENSE` file present | CRITICAL |
| License is OSI-approved | CRITICAL |
| License risk tier classified (Permissive / Weak Copyleft / Strong Copyleft) | HIGH |
| SPDX identifier valid | MEDIUM |
| Dependency licenses extracted and tiered | HIGH |
| No license incompatibilities across dependency tree | HIGH |

#### Domain 2 — Security *(script + Claude reasoning)*

| Check | Severity if Failing |
|---|---|
| `SECURITY.md` present with disclosure policy | CRITICAL |
| No known HIGH/CRITICAL CVEs in dependencies | CRITICAL |
| No secrets or credentials in tracked files | CRITICAL |
| Dependency versions not in known-vulnerable ranges | HIGH |
| Signed commits or tag signing configured | LOW |

#### Domain 3 — Governance & Community *(script presence + Claude quality)*

| Check | Severity if Failing |
|---|---|
| `README.md` present and substantive (not placeholder) | HIGH |
| `CONTRIBUTING.md` present | HIGH |
| `CODE_OF_CONDUCT.md` present | MEDIUM |
| Issue templates present (`.github/` or `.gitlab/`) | MEDIUM |
| PR/MR template present | MEDIUM |
| `CODEOWNERS` present | LOW |
| Multiple contributors in git log | MEDIUM |

#### Domain 4 — Architecture & Code Quality *(script + Claude reasoning)*

| Check | Severity if Failing |
|---|---|
| CI/CD workflow present (GitHub Actions or GitLab CI) | HIGH |
| Test suite directory detected | HIGH |
| Linting config detected | MEDIUM |
| `.gitignore` present | MEDIUM |
| No large binary files in git history | MEDIUM |
| Semantic versioning in tags | LOW |

#### Domain 5 — Documentation *(Claude reasoning)*

| Check | Severity if Failing |
|---|---|
| README covers: install, usage, examples, license | MEDIUM |
| `CHANGELOG.md` or `RELEASES.md` present | LOW |
| `docs/` directory or inline API docs detected | LOW |
| Examples or quickstart present | LOW |

#### Domain 6 — Maintenance & Sustainability *(git log analysis)*

| Check | Severity if Failing |
|---|---|
| Commit activity within last 12 months | HIGH |
| More than 1 contributor in git log | MEDIUM |
| No permanently-stale branches | LOW |
| Version not permanently pre-release (`0.x` / `alpha`) | LOW |

#### Domain 7 — Organization Requirements *(optional, target-repo-driven)*

Present only when `.oss-audit/org-requirements.md` exists in the target repo.
Checks are defined by the organization. Severity levels are set in their policy file.
If absent: `INFO: No org-requirements.md found — using universal standards only`

---

### Workflow Sequence

```
Step 0 — Language & Target Detection
  - Detect language from user message → LANG = en | zh
    (explicit --lang flag overrides detection; default: en)
  - Identify target repo path (current directory if not specified)
  - Consult references/platform-tools.md for correct tool names on this CLI

Step 1 — Scripts: Deterministic Phase (fast, no AI)
  - check_files.py          → JSON: file/dir presence findings
  - detect_manifests.py     → JSON: manifests found per ecosystem
  - extract_licenses.py     → JSON: dependency license tiers
  - scan_vulnerabilities.py → JSON: CVE matches against OSV snapshot
  If any script fails: log WARN, continue with partial results

Step 2 — Claude: Reasoning Phase
  - Parse all JSON outputs from Step 1
  - Read README.md, CONTRIBUTING.md, SECURITY.md → quality assessment
  - Analyze git log (last 50 commits) → activity + contributor diversity
  - Check for .oss-audit/org-requirements.md → add Domain 7 if present
  - Assign severity to all findings using references/checklist.md

Step 3 — Output
  - Print severity-tagged linter-style findings to terminal (in LANG)
  - Print per-domain scores and total /100
  - Offer: "Run with --report to write oss-audit-report.md"
  - If --report: generate full markdown report using references/report-template.md
```

### Terminal Output Format

**English:**
```
[CRITICAL] LICENSE file missing
[CRITICAL] Dependency 'lodash@4.17.4' → CVE-2021-23337 (HIGH) — fixed in 4.17.21
[HIGH]     No CI/CD workflow detected
[HIGH]     CONTRIBUTING.md missing
[MEDIUM]   README.md lacks usage examples
[LOW]      CHANGELOG.md not found
──────────────────────────────────────────────────────────────
Domain scores: License 10/20 · Security 12/20 · Governance 8/20
               Architecture 14/20 · Docs 5/10 · Maintenance 7/10
Total: 56/100  |  Run with --report to write oss-audit-report.md
```

**Chinese (--lang zh):**
```
[严重] 缺少 LICENSE 文件
[严重] 依赖 'lodash@4.17.4' → CVE-2021-23337 (高危) — 修复版本: 4.17.21
[高]   未检测到 CI/CD 工作流
[高]   缺少 CONTRIBUTING.md
[中]   README.md 缺少使用示例
[低]   未找到 CHANGELOG.md
──────────────────────────────────────────────────────────────
域评分: 许可证 10/20 · 安全 12/20 · 治理 8/20
        架构 14/20 · 文档 5/10 · 可维护性 7/10
总分: 56/100  |  使用 --report 生成 oss-audit-report.md
```

---

## Section 3 — SKILL.md Design & Scripts Interface

### SKILL.md Frontmatter

```yaml
---
name: oss-audit
description: >
  This skill should be used when the user asks to "scan this repo for open source
  compliance", "audit open source standards", "check if this repo meets OSS
  requirements", "run an OSS audit", "verify open source license compliance",
  "check security of dependencies", "evaluate this project against open source
  best practices", "扫描开源合规性", "审查开源标准", "检查开源许可证",
  "开源安全审计", or "验证开源最佳实践". Scans a git repository across 6 domains
  (License, Security, Governance, Architecture, Documentation, Maintenance) plus
  optional organization-specific requirements. Supports English and Chinese output.
  Works on Claude Code, Gemini CLI, and Codex CLI.
version: 0.1.0
---
```

### SKILL.md Body Structure

```
## Overview          — purpose, 6 domains, output format summary
## Step 0            — language detection + platform tool lookup
## Step 1            — how to invoke each script, capture JSON output
## Step 2            — reasoning instructions per domain
## Step 3            — output formatting (terminal + report)
## Language Guide    — severity label translations EN↔ZH
## Additional Resources
  - references/ossf-criteria.md
  - references/license-catalog.md
  - references/checklist.md
  - references/report-template.md
  - references/platform-tools.md
  - references/org-requirements.template.md
```

Target length: 1,800–2,000 words. All domain detail lives in `references/checklist.md`.

### Scripts Interface Contract

All scripts: `python <script>.py <repo_path> [options]`
→ JSON to stdout · errors to stderr · exit code always 0 (findings are data, not failures)

#### `check_files.py <repo_path>`

```json
[
  { "file": "LICENSE",           "present": true,  "domain": "license",      "severity_if_missing": "CRITICAL" },
  { "file": "SECURITY.md",       "present": false, "domain": "security",     "severity_if_missing": "CRITICAL" },
  { "file": "CONTRIBUTING.md",   "present": true,  "domain": "governance",   "severity_if_missing": "HIGH" },
  { "file": "CODE_OF_CONDUCT.md","present": false, "domain": "governance",   "severity_if_missing": "MEDIUM" },
  { "file": ".github/workflows", "present": true,  "domain": "architecture", "severity_if_missing": "HIGH" },
  { "file": ".gitlab/ci",        "present": false, "domain": "architecture", "severity_if_missing": "HIGH" },
  { "file": "tests/",            "present": true,  "domain": "architecture", "severity_if_missing": "HIGH" }
]
```

#### `detect_manifests.py <repo_path>`

```json
[
  { "ecosystem": "npm",     "path": "package.json",     "lockfile": "package-lock.json" },
  { "ecosystem": "python",  "path": "requirements.txt", "lockfile": null },
  { "ecosystem": "go",      "path": "go.mod",           "lockfile": "go.sum" },
  { "ecosystem": "rust",    "path": "Cargo.toml",       "lockfile": "Cargo.lock" },
  { "ecosystem": "java",    "path": "pom.xml",          "lockfile": null },
  { "ecosystem": "unknown", "path": "some-other.config","lockfile": null }
]
```

#### `extract_licenses.py <repo_path> --manifests <json>`

```json
[
  { "package": "express",  "version": "4.18.2", "license": "MIT",       "tier": "permissive",      "ecosystem": "npm" },
  { "package": "left-pad", "version": "1.3.0",  "license": "WTFPL",     "tier": "non-standard",    "ecosystem": "npm" },
  { "package": "ffmpeg",   "version": "5.1.0",  "license": "GPL-2.0",   "tier": "strong-copyleft", "ecosystem": "unknown" },
  { "package": "requests", "version": "2.28.0", "license": "Apache-2.0","tier": "permissive",      "ecosystem": "python" }
]
```

License tier classification uses `references/license-catalog.md` as lookup.

Tiers:
- `permissive` — MIT, Apache-2.0, BSD, ISC, BSL-1.0, Unlicense
- `weak-copyleft` — MPL-2.0, LGPL, EPL
- `strong-copyleft` — GPL-2.0, GPL-3.0, AGPL-3.0
- `non-standard` — WTFPL, proprietary, unknown
- `public-domain` — CC0, Unlicense

#### `scan_vulnerabilities.py <repo_path> --manifests <json>`

```json
[
  {
    "package":   "lodash",
    "version":   "4.17.4",
    "ecosystem": "npm",
    "cve":       "CVE-2021-23337",
    "severity":  "HIGH",
    "summary":   "Prototype pollution via zipObjectDeep",
    "fixed_in":  "4.17.21",
    "osv_url":   "https://osv.dev/vulnerability/GHSA-29mw-wpgm-hmr9"
  }
]
```

---

## Section 4 — The Plugin Passes Its Own Audit

Target self-audit score: **≥ 90/100**

| Domain | Max | Target | Gap Explanation |
|---|---|---|---|
| License & Compliance | 20 | 20 | Apache-2.0, stdlib-only scripts, clean |
| Security | 20 | 18 | Signed commits = LOW (acceptable at v0.1.0) |
| Governance & Community | 20 | 17 | CODEOWNERS is placeholder until real org setup |
| Architecture & Code Quality | 20 | 20 | CI on both platforms, pytest, ruff |
| Documentation | 10 | 9 | CHANGELOG starts empty at v0.1.0 |
| Maintenance & Sustainability | 10 | 8 | Single committer at bootstrap |
| **Total** | **100** | **92** | Gap documented in README roadmap |

### CI Jobs (identical on GitHub Actions + GitLab CI)

```
job 1: lint        → ruff check scripts/ tests/
job 2: test        → pytest tests/ -v
job 3: self-audit  → run oss-audit against own repo, assert score ≥ 90
```

Job 3 is the enforcement gate: CI fails if the plugin stops passing its own audit.

### The `.oss-audit/org-requirements.md` Demo

The plugin ships its own filled-in org requirements file as a working example,
demonstrating the format to organizations adopting the plugin.

---

## Section 5 — OSV Vulnerability Snapshot Strategy

### Design

No network calls during scan. Instead: a pre-compiled compact index of HIGH + CRITICAL
CVEs from the OSV database, bundled at plugin release time.

**Location:** `scripts/data/osv-snapshot.json` (~2.9 MB total across all ecosystems)

### Index Format

```json
{
  "generated_at": "2026-05-14T00:00:00Z",
  "expires_at":   "2026-08-14T00:00:00Z",
  "ecosystems":   ["npm", "PyPI", "Go", "crates.io", "Maven", "RubyGems"],
  "entries": [
    {
      "id":        "CVE-2021-23337",
      "ecosystem": "npm",
      "package":   "lodash",
      "ranges":    [{ "introduced": "0", "fixed": "4.17.21" }],
      "severity":  "HIGH",
      "summary":   "Prototype pollution via zipObjectDeep",
      "osv_url":   "https://osv.dev/vulnerability/GHSA-29mw-wpgm-hmr9"
    }
  ]
}
```

### Staleness Policy

| Snapshot Age | Behaviour |
|---|---|
| < 90 days | Proceed normally |
| 90–180 days | `INFO`: snapshot is X days old, consider updating |
| > 180 days | `MEDIUM`: vulnerability data is stale (>6 months) |

### Snapshot Lifecycle

**At release time** (documented in `CONTRIBUTING.md`):
1. Run `python scripts/update_osv_snapshot.py`
2. Review diff of `osv-snapshot.json`
3. Commit: `chore: update OSV snapshot YYYY-MM-DD`
4. Tag release → CI runs self-audit gate

**Scheduled refresh:** Both CI pipelines include a weekly scheduled job that opens
an automated PR with a refreshed snapshot, keeping data fresh between releases.

### Ecosystem Coverage & Size Estimates

| Ecosystem | HIGH+CRITICAL entries | Approx. size |
|---|---|---|
| npm | ~1,800 | 1.2 MB |
| PyPI | ~900 | 0.6 MB |
| Go | ~500 | 0.3 MB |
| crates.io | ~200 | 0.1 MB |
| Maven | ~700 | 0.5 MB |
| RubyGems | ~300 | 0.2 MB |
| **Total** | **~4,400** | **~2.9 MB** |

### Scope Transparency

Printed in every scan output and documented in `SECURITY.md`:

```
INFO: Vulnerability scan covers HIGH+CRITICAL CVEs only (OSV snapshot: 2026-05-14).
      LOW/MEDIUM CVEs and zero-days are not covered.
      For comprehensive scanning use: osv-scanner, Snyk, or Dependabot.
```

---

## Dual Language Design

### Language Detection Order

1. Explicit flag `--lang zh` or `--lang en`
2. Detected from user's message language
3. Default: English

### What Is Translated

- Terminal severity labels and finding descriptions
- Generated `oss-audit-report.md` content
- Interactive Claude prompts during reasoning phase

### Bilingual Files

`references/checklist.md` and `references/report-template.md` ship with both
EN and ZH content. SKILL.md instructs Claude to select the active language in
Step 0 and use it consistently throughout.

Severity label mapping:

| English | Chinese |
|---|---|
| CRITICAL | 严重 |
| HIGH | 高 |
| MEDIUM | 中 |
| LOW | 低 |
| INFO | 信息 |

---

## Open Questions / Deferred Decisions

1. **Plugin registry publication** — which registry (Claude Code marketplace, npm, PyPI)?
   Deferred to after v1.0.0.
2. **CODEOWNERS** — requires real org/team names. Placeholder `@maintainers` at v0.1.0.
3. **Signed commits** — requires GPG key setup. Documented in CONTRIBUTING.md, not enforced in CI.
4. **Codex CLI manifest format** — confirm exact `.codex/plugin.json` schema before
   implementing (may differ from Claude/Gemini format).
5. **OSV snapshot automation** — weekly bot PR requires a service account token.
   Deferred to after initial release.

---

## Out of Scope (v1.0.0)

- External API calls (GitHub API, deps.dev, OpenSSF Scorecard API)
- Automatic fix suggestions (e.g., "run npm audit fix")
- Web UI or dashboard
- LOW/MEDIUM CVE coverage
- Binary analysis or SBOM generation
- Supply chain provenance checks (SLSA)
