# OSS 审计技能 — 设计规范

**日期：** 2026-05-14
**状态：** 已批准，待实施
**作者：** andy zhu

---

## 概述

这是一个全新的独立 Claude Code 插件（`opensource_skills`），用于扫描任意 git 仓库，验证其是否符合开源标准。该插件支持多平台（Claude Code、Gemini CLI、Codex CLI）、双语（中文 + 英文），并具备自我审计能力 —— 插件本身在运行自身扫描时必须达到 ≥ 90/100 的评分。

**参考标准：**
- [OSSF 开源软件评估简明指南](https://github.com/ossf/wg-best-practices-os-developers/blob/main/docs/Concise-Guide-for-Evaluating-Open-Source-Software.md)
- [libresource 开源项目检查清单](https://github.com/libresource/open-source-checklist)
- 许可证目录：[choosealicense.com](https://choosealicense.com/licenses/) + [LeanIX TRM](https://www.leanix.net/en/wiki/trm/open-source-licenses)

---

## 第一节 — 插件结构与清单

### 仓库目录结构

```
opensource_skills/                      ← 插件仓库根目录（C:\devSource\nanhu\opensource_skills）
│
├── .claude-plugin/
│   └── plugin.json                     ← Claude Code 清单
│
├── .gemini/
│   └── plugin.json                     ← Gemini CLI 清单
│
├── .codex/
│   └── plugin.json                     ← Codex CLI 清单
│
├── skills/
│   └── oss-audit/                      ← 本插件唯一的技能
│       ├── SKILL.md                    ← 编排工作流（平台无关）
│       ├── references/
│       │   ├── ossf-criteria.md        ← OSSF 评估标准（中英双语）
│       │   ├── license-catalog.md      ← SPDX 许可证 → 风险等级映射（双语）
│       │   ├── checklist.md            ← 40+ 项检查，含严重性级别与双语标签
│       │   ├── report-template.md      ← 审计报告 Markdown 模板（双语）
│       │   ├── platform-tools.md       ← 工具名称映射：Claude / Gemini / Codex
│       │   └── org-requirements.template.md  ← 组织策略占位模板
│       └── scripts/
│           ├── check_files.py          ← 文件/目录存在性检查
│           ├── detect_manifests.py     ← 发现包清单文件（支持所有生态系统）
│           ├── extract_licenses.py     ← 提取并分级依赖许可证
│           ├── scan_vulnerabilities.py ← 对比 OSV 快照检查依赖漏洞
│           ├── update_osv_snapshot.py  ← 维护者工具：刷新捆绑 CVE 数据
│           └── data/
│               └── osv-snapshot.json  ← 捆绑的高危/严重 CVE 索引（约 2.9 MB）
│
├── tests/                              ← pytest 测试套件（仓库根目录）
│   ├── test_check_files.py
│   ├── test_detect_manifests.py
│   ├── test_extract_licenses.py
│   └── test_scan_vulnerabilities.py
│
├── .github/                            ← GitHub 托管配置
│   ├── ISSUE_TEMPLATE/
│   │   ├── bug_report.md
│   │   └── feature_request.md
│   ├── PULL_REQUEST_TEMPLATE.md
│   └── workflows/
│       └── ci.yml                      ← 代码检查 + 测试 + 自我审计
│
├── .gitlab/                            ← GitLab 托管配置
│   ├── issue_templates/
│   │   ├── bug_report.md
│   │   └── feature_request.md
│   ├── merge_request_templates/
│   │   └── default.md
│   └── ci/
│       └── .gitlab-ci.yml
│
├── .oss-audit/
│   └── org-requirements.md            ← 插件自身的组织策略（自我审计示例）
│
├── pyproject.toml                      ← ruff 代码检查配置 + pytest 配置
├── .gitignore
├── LICENSE                             ← Apache-2.0
├── README.md                           ← 中英双语使用说明，涵盖三个 CLI 平台
├── SECURITY.md                         ← 漏洞披露政策
├── CONTRIBUTING.md                     ← 开发环境搭建、添加检查项、翻译指南
├── CODE_OF_CONDUCT.md                  ← Contributor Covenant v2.1
├── CHANGELOG.md                        ← Keep-a-Changelog 格式
└── CODEOWNERS                          ← * @<org>/maintainers（占位符）
```

### 许可证选择

**Apache-2.0** —— 宽松许可证，包含专利授权，对企业友好，兼容 MIT 和 GPL-2.0+ 依赖。脚本仅使用 Python 标准库，插件本身零第三方依赖风险。

### 多平台发现机制

每个平台清单均指向同一个 `skills/oss-audit/` 目录，无需跨平台复制技能内容。SKILL.md 指示 AI 在启动时查阅 `references/platform-tools.md`，获取当前 CLI 平台对应的工具名称。

---

## 第二节 — 扫描域与工作流

### 六大通用域（+ 一个可选域）

每条发现均携带严重性级别：`严重` / `高` / `中` / `低` / `信息`

#### 域 1 — 许可证与合规性（脚本驱动）

| 检查项 | 失败时严重性 |
|---|---|
| `LICENSE` 文件存在 | 严重 |
| 许可证为 OSI 批准 | 严重 |
| 许可证风险等级已分类（宽松 / 弱著佐权 / 强著佐权） | 高 |
| SPDX 标识符有效 | 中 |
| 依赖许可证已提取并分级 | 高 |
| 依赖树中无许可证不兼容问题 | 高 |

#### 域 2 — 安全（脚本 + Claude 推理）

| 检查项 | 失败时严重性 |
|---|---|
| `SECURITY.md` 存在且包含披露政策 | 严重 |
| 依赖中无已知高危/严重 CVE | 严重 |
| 已跟踪文件中无密钥或凭据 | 严重 |
| 依赖版本未落入已知漏洞范围 | 高 |
| 已配置提交签名或标签签名 | 低 |

#### 域 3 — 治理与社区（脚本存在性检查 + Claude 质量评估）

| 检查项 | 失败时严重性 |
|---|---|
| `README.md` 存在且内容充实（非占位符） | 高 |
| `CONTRIBUTING.md` 存在 | 高 |
| `CODE_OF_CONDUCT.md` 存在 | 中 |
| Issue 模板存在（`.github/` 或 `.gitlab/`） | 中 |
| PR/MR 模板存在 | 中 |
| `CODEOWNERS` 存在 | 低 |
| git 历史中存在多名贡献者 | 中 |

#### 域 4 — 架构与代码质量（脚本 + Claude 推理）

| 检查项 | 失败时严重性 |
|---|---|
| CI/CD 工作流存在（GitHub Actions 或 GitLab CI） | 高 |
| 测试套件目录已检测到 | 高 |
| 代码检查配置已检测到 | 中 |
| `.gitignore` 存在 | 中 |
| git 历史中无大型二进制文件 | 中 |
| 标签遵循语义化版本规范 | 低 |

#### 域 5 — 文档（Claude 推理）

| 检查项 | 失败时严重性 |
|---|---|
| README 涵盖：安装、使用、示例、许可证 | 中 |
| `CHANGELOG.md` 或 `RELEASES.md` 存在 | 低 |
| 检测到 `docs/` 目录或内联 API 文档 | 低 |
| 存在示例或快速入门内容 | 低 |

#### 域 6 — 维护性与可持续性（git 日志分析）

| 检查项 | 失败时严重性 |
|---|---|
| 过去 12 个月内有提交活动 | 高 |
| git 历史中贡献者超过 1 人 | 中 |
| 无长期停滞的分支 | 低 |
| 版本号未永久停留在预发布状态（`0.x` / `alpha`） | 低 |

#### 域 7 — 组织自定义要求（可选，由目标仓库定义）

仅当目标仓库中存在 `.oss-audit/org-requirements.md` 时启用。检查项由组织自行定义，严重性级别在其策略文件中设置。
若不存在：`信息: 未找到 org-requirements.md —— 仅使用通用标准`

---

### 工作流顺序

```
步骤 0 — 语言与目标检测
  - 从用户消息中检测语言 → LANG = en | zh
    （显式 --lang 参数优先；默认：en）
  - 确认目标仓库路径（未指定时使用当前目录）
  - 查阅 references/platform-tools.md 获取当前 CLI 的正确工具名称

步骤 1 — 脚本：确定性阶段（快速，无 AI）
  - check_files.py          → JSON：文件/目录存在性发现
  - detect_manifests.py     → JSON：各生态系统检测到的清单
  - extract_licenses.py     → JSON：依赖许可证等级
  - scan_vulnerabilities.py → JSON：OSV 快照匹配的 CVE
  若任意脚本失败：记录警告，以部分结果继续执行

步骤 2 — Claude：推理阶段
  - 解析步骤 1 的所有 JSON 输出
  - 读取 README.md、CONTRIBUTING.md、SECURITY.md → 质量评估
  - 分析 git 日志（最近 50 次提交）→ 活跃度 + 贡献者多样性
  - 检查 .oss-audit/org-requirements.md → 若存在则添加域 7
  - 参照 references/checklist.md 为所有发现分配严重性

步骤 3 — 输出
  - 以 LANG 语言向终端打印按严重性分级的 lint 风格发现列表
  - 打印各域评分及总分 /100
  - 提示："使用 --report 生成 oss-audit-report.md"
  - 若携带 --report：使用 references/report-template.md 生成完整 Markdown 报告
```

### 终端输出格式

**英文（--lang en）：**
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

**中文（--lang zh）：**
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

## 第三节 — SKILL.md 设计与脚本接口

### SKILL.md 元数据（Frontmatter）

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

### SKILL.md 正文结构

```
## 概述          — 用途、六个域、输出格式摘要
## 步骤 0        — 语言检测 + 平台工具查询
## 步骤 1        — 各脚本调用方式及 JSON 输出捕获
## 步骤 2        — 各域推理指令
## 步骤 3        — 输出格式（终端 + 报告）
## 语言指南      — 严重性标签中英对照
## 补充资源
  - references/ossf-criteria.md
  - references/license-catalog.md
  - references/checklist.md
  - references/report-template.md
  - references/platform-tools.md
  - references/org-requirements.template.md
```

目标长度：1,800–2,000 词。所有域的详细检查项存放于 `references/checklist.md`。

### 脚本接口约定

所有脚本：`python <script>.py <repo_path> [options]`
→ JSON 输出至 stdout · 错误输出至 stderr · 退出码始终为 0（发现是数据，不是失败）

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

许可证分级查阅 `references/license-catalog.md`。

等级说明：
- `permissive`（宽松）—— MIT、Apache-2.0、BSD、ISC、BSL-1.0、Unlicense
- `weak-copyleft`（弱著佐权）—— MPL-2.0、LGPL、EPL
- `strong-copyleft`（强著佐权）—— GPL-2.0、GPL-3.0、AGPL-3.0
- `non-standard`（非标准）—— WTFPL、专有许可证、未知
- `public-domain`（公有领域）—— CC0、Unlicense

#### `scan_vulnerabilities.py <repo_path> --manifests <json>`

```json
[
  {
    "package":   "lodash",
    "version":   "4.17.4",
    "ecosystem": "npm",
    "cve":       "CVE-2021-23337",
    "severity":  "HIGH",
    "summary":   "通过 zipObjectDeep 实现的原型链污染",
    "fixed_in":  "4.17.21",
    "osv_url":   "https://osv.dev/vulnerability/GHSA-29mw-wpgm-hmr9"
  }
]
```

---

## 第四节 — 插件通过自身审计

自我审计目标评分：**≥ 90/100**

| 域 | 满分 | 目标 | 差距说明 |
|---|---|---|---|
| 许可证与合规性 | 20 | 20 | Apache-2.0，仅标准库，无风险 |
| 安全 | 20 | 18 | 提交签名为低级（v0.1.0 可接受） |
| 治理与社区 | 20 | 17 | CODEOWNERS 为占位符，待真实组织配置 |
| 架构与代码质量 | 20 | 20 | 双平台 CI、pytest、ruff |
| 文档 | 10 | 9 | CHANGELOG 在 v0.1.0 初始为空 |
| 维护性与可持续性 | 10 | 8 | 引导阶段仅一名提交者 |
| **合计** | **100** | **92** | 差距已在 README 路线图中说明 |

### CI 作业（GitHub Actions 与 GitLab CI 完全一致）

```
作业 1：代码检查  → ruff check scripts/ tests/
作业 2：测试      → pytest tests/ -v
作业 3：自我审计  → 对自身仓库运行 oss-audit，断言评分 ≥ 90
```

作业 3 为强制门控：若插件不能通过自身审计，CI 将失败。

### `.oss-audit/org-requirements.md` 示例文件

插件附带一份已填写的组织需求文件作为工作示例，向采用本插件的组织演示策略文件的正确格式。

---

## 第五节 — OSV 漏洞快照策略

### 设计思路

扫描过程中不发起网络请求。取而代之的是：在每次插件发布时，预编译一份来自 OSV 数据库的精简高危 CVE 索引，并随插件一同发布。

**位置：** `scripts/data/osv-snapshot.json`（跨所有生态系统合计约 2.9 MB）

### 索引格式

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
      "summary":   "通过 zipObjectDeep 实现的原型链污染",
      "osv_url":   "https://osv.dev/vulnerability/GHSA-29mw-wpgm-hmr9"
    }
  ]
}
```

### 过期策略

| 快照年龄 | 行为 |
|---|---|
| < 90 天 | 正常执行 |
| 90–180 天 | `信息`：快照已过期 X 天，建议更新插件 |
| > 180 天 | `中`：漏洞数据已陈旧（超过 6 个月） |

### 快照生命周期

**发布时**（记录于 `CONTRIBUTING.md`）：
1. 运行 `python scripts/update_osv_snapshot.py`
2. 检查 `osv-snapshot.json` 的差异（新增 CVE）
3. 提交：`chore: update OSV snapshot YYYY-MM-DD`
4. 打标签发布 → CI 运行自我审计门控

**定期刷新：** 两个 CI 平台均包含每周定时作业，自动提交带有刷新快照的 PR，确保版本间数据保持合理新鲜度。

### 生态系统覆盖范围与大小估算

| 生态系统 | 高危/严重条目数 | 约占大小 |
|---|---|---|
| npm | ~1,800 | 1.2 MB |
| PyPI | ~900 | 0.6 MB |
| Go | ~500 | 0.3 MB |
| crates.io | ~200 | 0.1 MB |
| Maven | ~700 | 0.5 MB |
| RubyGems | ~300 | 0.2 MB |
| **合计** | **~4,400** | **~2.9 MB** |

### 覆盖范围透明声明

每次扫描输出均打印，并在 `SECURITY.md` 中记录：

```
信息: 漏洞扫描仅覆盖高危/严重 CVE（OSV 快照：2026-05-14）。
      低危/中危 CVE 及零日漏洞不在检查范围内。
      如需全面扫描，请使用：osv-scanner、Snyk 或 Dependabot。
```

---

## 双语设计

### 语言检测顺序

1. 显式参数 `--lang zh` 或 `--lang en`
2. 从用户消息语言中检测
3. 默认：英文

### 翻译范围

- 终端严重性标签与发现描述
- 生成的 `oss-audit-report.md` 内容
- 推理阶段 Claude 的交互提示

### 双语文件

`references/checklist.md` 与 `references/report-template.md` 同时包含中英文内容。SKILL.md 指示 Claude 在步骤 0 中确定活跃语言，并在整个流程中保持一致。

严重性标签对照：

| 英文 | 中文 |
|---|---|
| CRITICAL | 严重 |
| HIGH | 高 |
| MEDIUM | 中 |
| LOW | 低 |
| INFO | 信息 |

---

## 待解决事项 / 延期决策

1. **插件注册发布** —— 发布至哪个注册表（Claude Code 市场、npm、PyPI）？延期至 v1.0.0 之后。
2. **CODEOWNERS** —— 需要真实的组织/团队名称。v0.1.0 使用 `@maintainers` 占位。
3. **提交签名** —— 需要 GPG 密钥配置。记录于 CONTRIBUTING.md，不在 CI 中强制执行。
4. **Codex CLI 清单格式** —— 实施前需确认 `.codex/plugin.json` 的确切 Schema（可能与 Claude/Gemini 格式不同）。
5. **OSV 快照自动化** —— 每周 Bot PR 需要服务账号令牌。延期至首次发布之后。

---

## 超出范围（v1.0.0）

- 外部 API 调用（GitHub API、deps.dev、OpenSSF Scorecard API）
- 自动修复建议（如"运行 npm audit fix"）
- Web UI 或仪表盘
- 低危/中危 CVE 覆盖
- 二进制分析或 SBOM 生成
- 供应链溯源检查（SLSA）
