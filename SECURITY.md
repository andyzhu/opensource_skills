# Security Policy | 安全政策

## Supported Versions | 支持的版本

| Version | Supported |
|---|---|
| latest (main branch) | ✅ |
| older tags | ❌ |

## Reporting a Vulnerability | 报告漏洞

**Do not open a public GitHub/GitLab issue for security vulnerabilities.**

请勿通过公开的 GitHub/GitLab Issue 报告安全漏洞。

### How to Report | 报告方式

Send a report to the maintainer via email with the subject line:
`[oss-audit SECURITY] <brief description>`

请通过电子邮件向维护者发送报告，邮件主题格式：
`[oss-audit SECURITY] <简要描述>`

Include in your report | 报告内容请包含：
- Description of the vulnerability | 漏洞描述
- Steps to reproduce | 复现步骤
- Potential impact | 潜在影响
- Suggested fix (if any) | 建议修复方案（如有）

### Response Timeline | 响应时间

| Milestone | Target | 目标 |
|---|---|---|
| Acknowledge receipt | 72 hours | 确认收到 72 小时内 |
| Initial assessment | 7 days | 初步评估 7 天内 |
| Patch released | 14 days (critical), 30 days (high) | 发布补丁：严重 14 天，高危 30 天 |
| Public disclosure | After patch ships | 公开披露：补丁发布后 |

No public disclosure will be made until a fix is available and deployed.

在修复方案发布并部署之前，不会进行公开披露。

## Scope | 范围

This policy covers the `oss-audit` plugin code and its bundled scripts.

本政策覆盖 `oss-audit` 插件代码及其捆绑脚本。

**In scope | 在范围内：**
- Vulnerabilities in Python scripts under `skills/oss-audit/scripts/`
- Malicious content in the bundled `osv-snapshot.json`
- Logic errors that cause false-negative security findings

**Out of scope | 范围外：**
- Vulnerabilities in the AI model itself (Claude / Gemini / Codex)
- Issues in target repos being scanned (those are findings, not vulnerabilities)
- OSV database accuracy (report those to [osv.dev](https://osv.dev))

## Known Limitations | 已知局限性

The bundled OSV snapshot covers **HIGH + CRITICAL CVEs only**. LOW and MEDIUM severity
CVEs, and zero-day vulnerabilities, are not detected. This is by design and documented
in every scan output.

捆绑的 OSV 快照**仅覆盖高危和严重级别的 CVE**。低危、中危 CVE 以及零日漏洞不在检测范围内。
这是设计决策，并在每次扫描输出中注明。
