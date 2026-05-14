# OSS Audit Checklist | 开源审计检查清单

40+ checks across 6 domains. Severity labels: CRITICAL 严重 / HIGH 高 / MEDIUM 中 / LOW 低 / INFO 信息

---

## Domain 1: License & Compliance | 许可证与合规性

| # | Check | Severity | 检查项 |
|---|---|---|---|
| L1 | `LICENSE` file present at repo root | CRITICAL | 根目录存在 LICENSE 文件 |
| L2 | License is a recognized SPDX identifier | HIGH | 许可证为已知 SPDX 标识符 |
| L3 | All direct dependencies have declared licenses | HIGH | 所有直接依赖已声明许可证 |
| L4 | No strong-copyleft dep in a permissive-licensed project | HIGH | 宽松协议项目中无强 Copyleft 依赖 |
| L5 | No `unknown` license among dependencies | MEDIUM | 依赖项中无未知许可证 |
| L6 | `CONTRIBUTING.md` present | HIGH | 存在 CONTRIBUTING.md |
| L7 | `CODE_OF_CONDUCT.md` present | MEDIUM | 存在 CODE_OF_CONDUCT.md |
| L8 | License is compatible with declared usage | MEDIUM | 许可证与声明的用途兼容 |

---

## Domain 2: Security | 安全性

| # | Check | Severity | 检查项 |
|---|---|---|---|
| S1 | `SECURITY.md` present with disclosure policy | CRITICAL | 存在含披露政策的 SECURITY.md |
| S2 | No secrets committed (API keys, tokens, certs) | CRITICAL | 无已提交的密钥（API key、令牌、证书）|
| S3 | No HIGH/CRITICAL CVEs in direct dependencies | HIGH | 直接依赖中无 HIGH/CRITICAL CVE |
| S4 | No HIGH/CRITICAL CVEs in transitive dependencies | HIGH | 传递依赖中无 HIGH/CRITICAL CVE |
| S5 | OSV snapshot is fresh (< 90 days) | MEDIUM | OSV 快照为最新（< 90 天）|
| S6 | Branch protection enabled on default branch | MEDIUM | 默认分支已启用分支保护 |
| S7 | Signed releases (GPG or sigstore) | MEDIUM | 发布版本已签名（GPG 或 sigstore）|
| S8 | 2FA required for all contributors | MEDIUM | 所有贡献者须启用双因素认证 |
| S9 | Dependency update automation configured | LOW | 已配置依赖自动更新 |
| S10 | No binary blobs in repo (unexpected) | MEDIUM | 仓库中无意外的二进制 blob |

---

## Domain 3: Maintenance | 维护性

| # | Check | Severity | 检查项 |
|---|---|---|---|
| M1 | Commits within the last 12 months | HIGH | 过去 12 个月内有提交记录 |
| M2 | Issues responded to within 30 days (recent) | MEDIUM | 近期 Issue 在 30 天内获得响应 |
| M3 | PRs/MRs merged or closed within 60 days | MEDIUM | PR/MR 在 60 天内已合并或关闭 |
| M4 | At least 2 distinct recent contributors | MEDIUM | 至少 2 名不同的近期贡献者 |
| M5 | Version release within the last 12 months | LOW | 过去 12 个月内有版本发布 |
| M6 | `CHANGELOG.md` or release notes present | LOW | 存在 CHANGELOG.md 或发布说明 |
| M7 | Project is not archived or read-only | HIGH | 项目未被归档或设为只读 |

---

## Domain 4: Architecture & Quality | 架构与质量

| # | Check | Severity | 检查项 |
|---|---|---|---|
| A1 | CI/CD pipeline configured (GitHub Actions or GitLab CI) | HIGH | 已配置 CI/CD（GitHub Actions 或 GitLab CI）|
| A2 | Test suite present (`tests/`, `test/`, `__tests__/`, `spec/`) | HIGH | 存在测试套件 |
| A3 | `.gitignore` present | MEDIUM | 存在 .gitignore |
| A4 | Linting / static analysis in CI | LOW | CI 中包含代码检查/静态分析 |
| A5 | Test coverage instrumented | LOW | 已配置测试覆盖率 |
| A6 | Dependencies are pinned to exact versions | LOW | 依赖版本已固定 |
| A7 | No deprecated dependencies (major version behind) | LOW | 无已废弃的依赖项（落后主版本）|
| A8 | Build is reproducible (lockfile committed) | MEDIUM | 构建可重现（lockfile 已提交）|

---

## Domain 5: Documentation | 文档

| # | Check | Severity | 检查项 |
|---|---|---|---|
| D1 | `README.md` present at root | HIGH | 根目录存在 README.md |
| D2 | README has one-sentence project description | HIGH | README 包含一句话项目描述 |
| D3 | README has installation instructions | MEDIUM | README 包含安装说明 |
| D4 | README has usage example | MEDIUM | README 包含使用示例 |
| D5 | `docs/` directory or external docs link present | LOW | 存在 docs/ 目录或外部文档链接 |
| D6 | API documented (if library) | LOW | 已提供 API 文档（如为库项目）|
| D7 | `CHANGELOG.md` follows Keep-a-Changelog format | LOW | CHANGELOG.md 遵循 Keep-a-Changelog 格式 |

---

## Domain 6: Governance | 治理

| # | Check | Severity | 检查项 |
|---|---|---|---|
| G1 | `CODEOWNERS` file present | LOW | 存在 CODEOWNERS 文件 |
| G2 | Issue templates present | LOW | 存在 Issue 模板 |
| G3 | PR/MR templates present | LOW | 存在 PR/MR 模板 |
| G4 | Project owned by organization (not personal account) | INFO | 项目归属组织（非个人账户）|
| G5 | Roadmap or project board visible | INFO | 存在公开路线图或项目看板 |
| G6 | Multiple maintainers | INFO | 有多名维护者 |
| G7 | Governance document present (GOVERNANCE.md) | INFO | 存在治理文档（GOVERNANCE.md）|

---

## Custom Organization Checks | 组织自定义检查

Read from `.oss-audit/org-requirements.md` in the **target repo** (not this plugin).
Target format: `- [x] [SEVERITY] Description`

从**目标仓库**（非本插件）的 `.oss-audit/org-requirements.md` 读取。
目标格式：`- [x] [严重级别] 描述`

---

## Severity Definitions | 严重级别定义

| Level | EN | ZH | Score impact |
|---|---|---|---|
| CRITICAL | Critical — blocks release | 严重 — 阻塞发布 | -15 |
| HIGH | High — must fix | 高 — 必须修复 | -8 |
| MEDIUM | Medium — should fix | 中 — 应当修复 | -4 |
| LOW | Low — nice to have | 低 — 建议修复 | -2 |
| INFO | Informational | 信息 | 0 |
