# Changelog | 变更日志

All notable changes to this project will be documented in this file.

本文件记录本项目的所有重要变更。

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

格式基于 [Keep a Changelog](https://keepachangelog.com/en/1.0.0/)，
本项目遵循[语义化版本规范](https://semver.org/spec/v2.0.0.html)。

---

## [Unreleased]

### Added | 新增
- Initial plugin structure and compliance scaffolding
- Design specification (English + Chinese)
- `oss-audit` skill covering 6 domains: License, Security, Governance, Architecture, Documentation, Maintenance
- Dual language output (English + Simplified Chinese)
- Hybrid scan: deterministic Python scripts + Claude reasoning
- Bundled OSV snapshot for offline CVE checking (HIGH + CRITICAL only)
- Language-agnostic manifest detection (npm, PyPI, Go, Rust, Maven, RubyGems)
- Organization-specific requirements via `.oss-audit/org-requirements.md`
- Multi-platform support: Claude Code, Gemini CLI, Codex CLI
- Dual CI: GitHub Actions + GitLab CI
- Self-audit score target: ≥ 90/100
