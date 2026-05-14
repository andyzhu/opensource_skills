# oss-audit

[![License](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)
[![OpenSSF Best Practices](https://bestpractices.coreinfrastructure.org/projects/0/badge)](https://bestpractices.coreinfrastructure.org/projects/0)

Scan any git repository against open-source standards — license compliance, security, governance, architecture, documentation, and maintenance — with a single command.

扫描任意 git 仓库，验证其是否符合开源标准——涵盖许可证合规、安全、治理、架构、文档与可维护性。

---

## What It Checks | 检查内容

| Domain 域 | Checks 检查项 | Max Score 满分 |
|---|---|---|
| License & Compliance 许可证与合规 | OSI approval, SPDX ID, dep tiers | 20 |
| Security 安全 | SECURITY.md, CVEs, secrets | 20 |
| Governance & Community 治理与社区 | README, CONTRIBUTING, CoC, templates | 20 |
| Architecture & Code Quality 架构与代码质量 | CI/CD, tests, linting | 20 |
| Documentation 文档 | README quality, CHANGELOG, examples | 10 |
| Maintenance & Sustainability 维护性 | Activity, contributors, versioning | 10 |
| **Total 合计** | | **100** |

---

## Installation | 安装

### Claude Code

```bash
claude plugins install opensource_skills
```

### Gemini CLI

```bash
gemini plugins install opensource_skills
```

### Codex CLI

```bash
codex plugins install opensource_skills
```

---

## Usage | 使用方法

### Basic scan | 基础扫描

```
# English output (default)
scan this repo for open source compliance

# Chinese output | 中文输出
扫描开源合规性
```

### Scan a specific path | 扫描指定路径

```
audit open source standards at /path/to/repo
```

### Generate a full report | 生成完整报告

```
run an OSS audit --report
```

### With org-specific requirements | 包含组织自定义要求

Place your policy file in the target repo:

```
<your-repo>/.oss-audit/org-requirements.md
```

See [skills/oss-audit/references/org-requirements.template.md](skills/oss-audit/references/org-requirements.template.md) for the format.

---

## Example Output | 输出示例

### English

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

### 中文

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

## Vulnerability Coverage | 漏洞覆盖

Dependency vulnerability scanning uses a **bundled OSV snapshot** (HIGH + CRITICAL severity only). No network calls during scan.

依赖漏洞扫描使用**捆绑的 OSV 快照**（仅涵盖高危/严重级别），扫描过程不发起网络请求。

> Snapshot covers: npm, PyPI, Go, crates.io, Maven, RubyGems (~4,400 entries, ~2.9 MB)
>
> For comprehensive scanning use: [osv-scanner](https://github.com/google/osv-scanner), [Snyk](https://snyk.io), or [Dependabot](https://docs.github.com/en/code-security/dependabot).

---

## Organization Requirements | 组织自定义要求

Add a `.oss-audit/org-requirements.md` file to any repo to extend the scan with organization-specific checks (Domain 7).

在任意仓库中添加 `.oss-audit/org-requirements.md` 文件，可通过组织自定义检查项（域 7）扩展扫描范围。

---

## Self-Audit Score | 自我审计评分

This plugin repo scores **92/100** against its own scan. See the [design spec](docs/superpowers/specs/2026-05-14-oss-audit-skill-design.md) for the breakdown.

本插件仓库在自身扫描中得分 **92/100**。详见[设计规范](docs/superpowers/specs/2026-05-14-oss-audit-skill-design-zh.md)。

---

## Contributing | 贡献指南

See [CONTRIBUTING.md](CONTRIBUTING.md). | 请参阅 [CONTRIBUTING.md](CONTRIBUTING.md)。

## Security | 安全

See [SECURITY.md](SECURITY.md). | 请参阅 [SECURITY.md](SECURITY.md)。

## License | 许可证

Apache-2.0 — see [LICENSE](LICENSE).
