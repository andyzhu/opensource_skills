# OSSF Evaluation Criteria | OSSF 评估标准

Reference for Claude when evaluating a repository against OSSF best practices.
供 Claude 在评估仓库是否符合 OSSF 最佳实践时参考。

---

## Domain 1: Maintenance | 维护性

**What to look for | 检查要点**

| Signal | Severity if absent | 中文 |
|---|---|---|
| Commits within the last 12 months | HIGH | 过去 12 个月内有提交记录 |
| Issues and PRs responded to within 30 days | MEDIUM | 30 天内有 Issue/PR 响应 |
| At least 2 active maintainers | MEDIUM | 至少 2 名活跃维护者 |
| Releases tagged in the last 12 months | LOW | 过去 12 个月内有版本发布 |
| CHANGELOG or release notes present | LOW | 存在 CHANGELOG 或发布说明 |

**How to evaluate | 评估方法**

Use `git log --since="12 months ago" --oneline` to check commit recency.
Check issue/PR timestamps via GitHub/GitLab API or `gh` CLI.
Count unique authors in recent commits: `git shortlog -sn --since="6 months ago"`.

使用 `git log --since="12 months ago" --oneline` 检查提交时间。
通过 GitHub/GitLab API 或 `gh` CLI 检查 Issue/PR 时间戳。
统计近期提交的唯一作者数：`git shortlog -sn --since="6 months ago"`。

---

## Domain 2: Security | 安全性

**What to look for | 检查要点**

| Signal | Severity if absent | 中文 |
|---|---|---|
| SECURITY.md with disclosure policy | CRITICAL | 存在含披露政策的 SECURITY.md |
| No secrets committed (API keys, tokens, PEM files) | CRITICAL | 无已提交的密钥（API key、令牌、PEM 文件）|
| Dependencies free of known HIGH/CRITICAL CVEs | HIGH | 依赖项无已知 HIGH/CRITICAL CVE |
| Signed releases (GPG or sigstore) | MEDIUM | 发布版本已签名（GPG 或 sigstore）|
| Branch protection on main/master | MEDIUM | main/master 分支已设保护规则 |
| 2FA required for contributors | MEDIUM | 贡献者须启用双因素认证 |
| Dependency update automation (Dependabot/Renovate) | LOW | 已配置依赖自动更新（Dependabot/Renovate）|

**How to evaluate | 评估方法**

Check for secrets: look for patterns like `sk-`, `ghp_`, `-----BEGIN`, `AWS_SECRET`, `.pem`, `.key` in committed files.
Check CVEs: run `scan_vulnerabilities.py` against the repo.
Check SECURITY.md: verify it contains a contact email or disclosure URL and defines scope.

检查密钥：在已提交文件中查找 `sk-`、`ghp_`、`-----BEGIN`、`AWS_SECRET`、`.pem`、`.key` 等模式。
检查 CVE：对仓库运行 `scan_vulnerabilities.py`。
检查 SECURITY.md：验证其包含联系邮箱或披露 URL 并定义了范围。

---

## Domain 3: License & Compliance | 许可证与合规性

**What to look for | 检查要点**

| Signal | Severity if absent | 中文 |
|---|---|---|
| LICENSE file present at root | CRITICAL | 根目录存在 LICENSE 文件 |
| SPDX identifier in LICENSE | HIGH | LICENSE 中包含 SPDX 标识符 |
| All dependencies have declared licenses | HIGH | 所有依赖已声明许可证 |
| No strong-copyleft deps in permissive-licensed project | HIGH | 宽松协议项目中无强 Copyleft 依赖 |
| CONTRIBUTING.md present | HIGH | 存在 CONTRIBUTING.md |
| CODE_OF_CONDUCT.md present | MEDIUM | 存在 CODE_OF_CONDUCT.md |

**License risk tiers | 许可证风险等级**

See `license-catalog.md` for the full SPDX ID → tier mapping.
完整的 SPDX ID → 风险等级映射见 `license-catalog.md`。

**Copyleft compatibility check | Copyleft 兼容性检查**

If the project is MIT/Apache/BSD-licensed but a dependency is GPL/AGPL:
- For a library: strong-copyleft dep is HIGH risk (infectiousness)
- For an application: GPL dep may be acceptable; AGPL dep is HIGH risk if network-exposed
- For a CLI tool: GPL dep is generally acceptable

若项目采用 MIT/Apache/BSD 许可但依赖项为 GPL/AGPL：
- 库项目：强 Copyleft 依赖为 HIGH 风险（传染性）
- 应用项目：GPL 依赖可能可接受；若网络暴露则 AGPL 依赖为 HIGH 风险
- CLI 工具：GPL 依赖通常可接受

---

## Domain 4: Architecture & Quality | 架构与质量

**What to look for | 检查要点**

| Signal | Severity if absent | 中文 |
|---|---|---|
| CI/CD pipeline configured | HIGH | 已配置 CI/CD 流水线 |
| Test suite present | HIGH | 存在测试套件 |
| .gitignore present | MEDIUM | 存在 .gitignore |
| No binary blobs committed (except intended assets) | MEDIUM | 无已提交的二进制 blob（预期资产除外）|
| Linting or static analysis in CI | LOW | CI 中包含代码检查或静态分析 |
| Test coverage instrumented | LOW | 已配置测试覆盖率工具 |

**How to evaluate | 评估方法**

CI check: look for `.github/workflows/*.yml` or `.gitlab/ci/*.yml` with test or lint jobs.
Test check: look for `tests/`, `test/`, `__tests__/`, `spec/` directories containing test files.
Binary blobs: `git ls-files | xargs file | grep -v text` — flag unexpected binaries.

CI 检查：查找包含测试或代码检查作业的 `.github/workflows/*.yml` 或 `.gitlab/ci/*.yml`。
测试检查：查找包含测试文件的 `tests/`、`test/`、`__tests__/`、`spec/` 目录。
二进制 blob：`git ls-files | xargs file | grep -v text` — 标记意外的二进制文件。

---

## Domain 5: Documentation | 文档

**What to look for | 检查要点**

| Signal | Severity if absent | 中文 |
|---|---|---|
| README.md at root | HIGH | 根目录存在 README.md |
| README describes what the project does | HIGH | README 描述了项目用途 |
| README includes install/usage instructions | MEDIUM | README 包含安装/使用说明 |
| docs/ directory or wiki present | LOW | 存在 docs/ 目录或 Wiki |
| API documentation (if library) | LOW | 存在 API 文档（如为库项目）|
| CHANGELOG present | LOW | 存在 CHANGELOG |

**README quality signals | README 质量信号**

A README scores higher if it includes:
- One-sentence project description
- Badges (build status, license, coverage)
- Installation instructions
- Usage example (code block)
- Link to full docs

README 包含以下内容时得分更高：
- 一句话项目描述
- 徽章（构建状态、许可证、覆盖率）
- 安装说明
- 使用示例（代码块）
- 完整文档链接

---

## Domain 6: Governance | 治理

**What to look for | 检查要点**

| Signal | Severity if absent | 中文 |
|---|---|---|
| CODEOWNERS file | LOW | 存在 CODEOWNERS 文件 |
| Issue templates present | LOW | 存在 Issue 模板 |
| PR/MR templates present | LOW | 存在 PR/MR 模板 |
| Roadmap or project board visible | INFO | 存在公开的路线图或项目看板 |
| Multiple maintainers or org-owned | INFO | 有多名维护者或归属组织所有 |

---

## Scoring Guidance | 评分指引

Scores are computed by `check_files.py` for file-presence checks. For qualitative signals
(README quality, commit recency, branch protection), Claude applies the following:

文件存在性检查由 `check_files.py` 计算得分。对于定性信号（README 质量、提交时间、分支保护），
Claude 按以下规则评估：

| Severity | Score impact | 中文影响 |
|---|---|---|
| CRITICAL missing | -15 | 严重缺失 -15 分 |
| HIGH missing | -8 | 高风险缺失 -8 分 |
| MEDIUM missing | -4 | 中等缺失 -4 分 |
| LOW missing | -2 | 低风险缺失 -2 分 |
| INFO | 0 | 信息提示，不扣分 |

A score ≥ 90 means the repo meets the threshold for self-audit CI gate pass.
得分 ≥ 90 表示仓库满足自审 CI 门控通过条件。
