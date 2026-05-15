# oss-audit

[![License](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)
[![OpenSSF Best Practices](https://bestpractices.coreinfrastructure.org/projects/0/badge)](https://bestpractices.coreinfrastructure.org/projects/0)

Scan any git repository against open-source standards — license compliance, security, governance, architecture, documentation, and maintenance — with a single command.

扫描任意 git 仓库，验证其是否符合开源标准——涵盖许可证合规、安全、治理、架构、文档与可维护性。

---

## Skills in this plugin | 插件技能列表

| Skill | Description 描述 | Install 安装 |
|-------|-----------------|-------------|
| [`oss-audit`](#usage--使用方法) | Scan any repo for open-source compliance across license, security, governance, architecture, docs, and maintenance. 扫描仓库的许可证、安全、治理、架构、文档与可维护性合规性。 | `/plugin install oss-audit@opensource_skills` |

> More skills coming. To contribute a new skill, see [CONTRIBUTING.md](CONTRIBUTING.md).
>
> 更多技能持续更新中。如需贡献新技能，请参阅 [CONTRIBUTING.md](CONTRIBUTING.md)。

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

Two ways to install — **as a plugin** (registers the whole repo with the agent) or **as a skill** (installs just the `oss-audit` skill files).

---

### Option A: Install as a Claude Code plugin | 安装为 Claude Code 插件

Registers the repo as a plugin source and makes the skill permanently available across all sessions.

Run these two commands inside a Claude Code session:

```
# Register the GitHub repo once per machine
/plugin marketplace add https://github.com/andyzhu/opensource_skills

# Install the oss-audit skill
/plugin install oss-audit@opensource_skills
```

After installation the skill is available in every future Claude Code session automatically.

安装后技能在所有后续 Claude Code 会话中自动生效，无需额外参数。

> **Codex CLI and Gemini CLI** use different plugin installation mechanisms. Refer to the
> [Codex CLI documentation](https://github.com/openai/codex) and
> [Gemini CLI documentation](https://github.com/google-gemini/gemini-cli) for their respective
> plugin setup commands.

---

### Option B: Install as a skill | 安装为独立 Skill

Installs just the `oss-audit` skill files into your agent's skills directory — no plugin registration needed. Use `npx skills` for automatic placement or copy manually.

#### Via `npx skills` — global (all projects) | npx skills 全局安装

```bash
npx skills add andyzhu/opensource_skills --skill oss-audit -g
```

The `-g` flag installs to the user-level skills directory (`~/.claude/skills/` for Claude Code, equivalent paths for other agents) so the skill is available in every project on this machine.

#### Via `npx skills` — project-level (this project only) | npx skills 项目级安装

Run inside your project directory:

```bash
npx skills add andyzhu/opensource_skills --skill oss-audit
```

This places the skill into `.claude/skills/` (and equivalent directories for other agents) and records the install in `skills-lock.json` for reproducible team setups. To restore on another machine:

```bash
npx skills experimental_install
```

#### Manual install — global | 手动安装（全局）

```bash
# Clone once
git clone https://github.com/andyzhu/opensource_skills.git /tmp/oss_source

# Claude Code — macOS / Linux
cp -r /tmp/oss_source/skills/oss-audit ~/.claude/skills/

# Claude Code — Windows (PowerShell)
Copy-Item -Recurse /tmp/oss_source/skills/oss-audit "$env:USERPROFILE\.claude\skills\"
```

For Codex CLI and Gemini CLI global paths, check their respective documentation.

#### Manual install — project-local | 手动安装（项目本地）

```bash
mkdir -p .claude/skills
cp -r /tmp/oss_source/skills/oss-audit .claude/skills/
```

The skill is self-contained — it brings its own scripts, references, and OSV snapshot. No additional dependencies needed.

该 Skill 自包含，携带自身脚本、参考文件及 OSV 快照，无需额外安装依赖。

---

## Usage | 使用方法

> All prompts below run the same **6-phase full audit** (license, security, maintenance, architecture, documentation, governance). Flags like `--report` and `--lang` only change **output format and destination** — they never reduce or skip phases.
>
> 以下所有提示词均运行相同的**6 阶段完整审计**（许可证、安全、维护性、架构、文档、治理）。`--report`、`--lang` 等标志仅改变**输出格式和目标**，不会减少或跳过任何阶段。

### Full compliance scan — print to terminal | 完整合规扫描（输出到终端）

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

### Full compliance scan — save report to file | 完整合规扫描（结果保存到文件）

```
run an OSS audit --report
```

> Same 6-phase audit as above. `--report` writes the results to `oss-audit-report.md` in the target repo instead of printing to terminal. It does **not** trigger a different or more complete scan than running without `--report`.
>
> 与上方相同的 6 阶段审计。`--report` 将结果写入目标仓库的 `oss-audit-report.md`，而非输出到终端。它**不会**触发与不带 `--report` 时不同或更完整的扫描。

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

> Snapshot covers: npm, PyPI, Go, crates.io, Maven, RubyGems (~18,800 entries)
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
