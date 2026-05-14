# Contributing | 贡献指南

Thank you for contributing to `oss-audit`! | 感谢您为 `oss-audit` 做出贡献！

---

## Table of Contents | 目录

- [Development Setup | 开发环境搭建](#development-setup)
- [Adding a New Check | 添加新检查项](#adding-a-new-check)
- [Adding a New Ecosystem | 添加新生态系统](#adding-a-new-ecosystem)
- [Updating the OSV Snapshot | 更新 OSV 快照](#updating-the-osv-snapshot)
- [Translation Guide | 翻译指南](#translation-guide)
- [Pull Request Process | PR 流程](#pull-request-process)
- [Releasing a New Version | 发布新版本](#releasing-a-new-version)

---

## Development Setup | 开发环境搭建

Requirements | 环境要求: Python 3.10+

```bash
# Clone and enter repo
git clone <repo-url>
cd opensource_skills

# Install dev dependencies (linting + testing only)
pip install ruff pytest

# Run tests
pytest tests/ -v

# Run linter
ruff check skills/oss-audit/scripts/ tests/
```

No other dependencies required — scripts use Python stdlib only.

无需其他依赖——脚本仅使用 Python 标准库。

---

## Adding a New Check | 添加新检查项

1. Identify the domain: License, Security, Governance, Architecture, Documentation, or Maintenance
2. Add the check to the appropriate script in `skills/oss-audit/scripts/`
3. Add the check entry to `skills/oss-audit/references/checklist.md` with both EN and ZH labels and a severity
4. Add a test case to the corresponding `tests/test_<script>.py`
5. Verify the self-audit score stays ≥ 90: run the skill against this repo

新检查项步骤：
1. 确定所属域：许可证、安全、治理、架构、文档或维护性
2. 在对应脚本中添加检查逻辑
3. 在 `checklist.md` 中添加中英双语条目及严重性级别
4. 在测试文件中添加测试用例
5. 验证自我审计评分仍 ≥ 90

---

## Adding a New Ecosystem | 添加新生态系统

To support a new package manager (e.g., Swift Package Manager):

1. Add manifest detection logic to `detect_manifests.py`
2. Add license extraction logic to `extract_licenses.py`
3. Add OSV ecosystem ID to `update_osv_snapshot.py`
4. Update `skills/oss-audit/references/checklist.md` if new checks apply
5. Add tests covering the new ecosystem
6. Run `python skills/oss-audit/scripts/update_osv_snapshot.py` to include new CVE data

---

## Updating the OSV Snapshot | 更新 OSV 快照

The bundled snapshot must be refreshed before each release:

每次发布前必须刷新捆绑快照：

```bash
python skills/oss-audit/scripts/update_osv_snapshot.py
```

This downloads HIGH + CRITICAL CVEs from [osv.dev](https://osv.dev) and writes
`skills/oss-audit/scripts/data/osv-snapshot.json`.

该命令从 osv.dev 下载高危/严重 CVE 并写入快照文件。

Review the diff before committing — check for unexpected removals.
提交前请检查差异，确认无意外删除。

```bash
git diff skills/oss-audit/scripts/data/osv-snapshot.json
git add skills/oss-audit/scripts/data/osv-snapshot.json
git commit -m "chore: update OSV snapshot $(date +%Y-%m-%d)"
```

---

## Translation Guide | 翻译指南

All user-facing content must be bilingual (English + Simplified Chinese).

所有面向用户的内容必须提供中英双语版本。

Files requiring bilingual content | 需要双语的文件：
- `skills/oss-audit/references/checklist.md` — each check has EN + ZH label
- `skills/oss-audit/references/report-template.md` — section headers bilingual
- `skills/oss-audit/references/ossf-criteria.md` — criteria descriptions bilingual
- `skills/oss-audit/references/license-catalog.md` — tier names bilingual

When adding Chinese text, use Simplified Chinese (简体中文).

---

## Pull Request Process | PR 流程

1. Fork the repository and create a feature branch
2. Make your changes with tests
3. Ensure `ruff check` and `pytest` both pass
4. Verify the self-audit score is ≥ 90 (run the skill against this repo)
5. Update `CHANGELOG.md` under `[Unreleased]`
6. Open a PR using the PR template

The CI pipeline runs automatically and must pass before merge.

CI 流水线将自动运行，合并前必须通过。

---

## Releasing a New Version | 发布新版本

1. Update `CHANGELOG.md`: move `[Unreleased]` to `[vX.Y.Z] - YYYY-MM-DD`
2. Update version in `.claude-plugin/plugin.json`, `.gemini/plugin.json`, `.codex/plugin.json`
3. Run `python skills/oss-audit/scripts/update_osv_snapshot.py` and commit
4. Tag the release: `git tag -s vX.Y.Z -m "Release vX.Y.Z"` (GPG-signed)
5. Push tag: `git push origin vX.Y.Z`
6. CI self-audit gate runs automatically — merge only if score ≥ 90

---

## Code of Conduct | 行为准则

This project follows the [Contributor Covenant](CODE_OF_CONDUCT.md).
本项目遵循 [Contributor Covenant 行为准则](CODE_OF_CONDUCT.md)。
