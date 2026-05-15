---
name: oss-audit
description: >
  This skill should be used when the user asks to "audit this repo", "scan for open-source compliance",
  "check if this project meets OSS standards", "run oss-audit", "run an OSS audit", "check for CVEs",
  "does this repo meet open-source best practices", "生成开源合规报告", "检查开源规范",
  "对仓库进行开源审计", "运行开源合规扫描",
  or asks about the open-source health or compliance of a git repository.
  Always runs all 6 audit phases (license, security, maintenance, architecture, documentation, governance).
  Flags like --report or --lang only control output format and destination — never scan scope.
  Produces a bilingual (EN + ZH) structured audit report. Supports Claude Code, Gemini CLI,
  and Codex CLI.
version: 0.1.0
---

# OSS Audit Skill | 开源审计技能

Audit any git repository against open-source standards. Output a bilingual structured report with severity-tagged findings and an overall score out of 100.

对任意 git 仓库进行开源标准审计，输出带有严重级别标记发现项和 100 分制综合评分的双语结构化报告。

---

## Quick Start | 快速开始

**Typical invocation | 典型调用:**
- "Audit the repo at `/path/to/repo`"
- "Run oss-audit on this project"
- "对 `/path/to/repo` 进行开源合规扫描"

**Output options | 输出选项:**
- Default: findings printed to terminal
- `--report`: save as `oss-audit-report.md` in the target repo
- `--lang zh`: Chinese output only | `--lang en`: English output only
- `--assert-score 90`: exit 1 if score < 90 (CI gate)

**Important: all flags above control output only — they never reduce or skip phases. Every invocation always runs all 6 phases (Phases 1–6). A new invocation with `--report` is a fresh full audit, not a re-format of a prior run's results.**

**重要：以上所有标志仅控制输出，绝不减少或跳过阶段。每次调用均完整执行全部 6 个阶段（阶段 1–6）。带 `--report` 的新调用是全新的完整审计，而非对先前运行结果的重新格式化。**

---

## Workflow | 工作流程

Follow these phases in order. Each phase feeds the next.

按顺序执行以下阶段，每个阶段的结果输入下一阶段。

### Phase 1: Locate the Plugin and Resolve Paths | 定位插件与解析路径

Determine the plugin installation path (where this SKILL.md lives) and the target repo path.

确定插件安装路径（SKILL.md 所在位置）和目标仓库路径。

```bash
# Find the plugin's scripts directory
# Plugin dir is the parent of the skills/ directory containing this SKILL.md
SCRIPTS="<plugin_dir>/skills/oss-audit/scripts"
TARGET="<path_given_by_user_or_cwd>"
```

If the user did not specify a path, use the current working directory as the target.
若用户未指定路径，则使用当前工作目录作为目标。

Verify the target is a git repository: check for a `.git` directory.
验证目标为 git 仓库：检查是否存在 `.git` 目录。

---

### Phase 2: Run Deterministic Scripts | 运行确定性脚本

Run all four scripts against the target repo. Scripts output JSON — parse the results.
对目标仓库运行全部四个脚本，脚本输出 JSON — 解析结果。

**For Claude Code (Bash tool) | Claude Code 使用方式:**

```bash
python "$SCRIPTS/check_files.py" "$TARGET"
python "$SCRIPTS/detect_manifests.py" "$TARGET"
python "$SCRIPTS/extract_licenses.py" "$TARGET"
python "$SCRIPTS/scan_vulnerabilities.py" "$TARGET"
```

**For Gemini CLI / Codex CLI:** See `references/platform-tools.md` for equivalent tool names.
**Gemini CLI / Codex CLI 用户：** 工具名称对照见 `references/platform-tools.md`。

Parse all four JSON outputs and hold results in memory for Phase 3.
解析全部四个 JSON 输出并在内存中保存结果供第三阶段使用。

---

### Phase 3: Collect Git Signals | 收集 Git 信号

Run these git commands to gather qualitative maintenance signals:
运行以下 git 命令收集定性维护信号：

```bash
git -C "$TARGET" log --since="12 months ago" --oneline | wc -l
git -C "$TARGET" shortlog -sn --since="6 months ago" | wc -l
git -C "$TARGET" log -1 --format="%ci"
```

Note: if the target is not a git repo (no `.git`), skip this phase and mark M1–M4 as "not a git repo".
注意：若目标非 git 仓库（无 `.git`），跳过此阶段并将 M1–M4 标记为"非 git 仓库"。

---

### Phase 4: Check Organization Requirements | 检查组织要求

Look for `.oss-audit/org-requirements.md` in the **target repo** (not the plugin).
在**目标仓库**（非插件）中查找 `.oss-audit/org-requirements.md`。

```
<target_repo>/.oss-audit/org-requirements.md
```

If found, read it and evaluate each checked item (`- [x]`) against what you know about the repo.
若找到，读取并根据仓库已知信息评估每个勾选项（`- [x]`）。

If not found, skip this phase and note "No org requirements configured."
若未找到，跳过此阶段并记录"未配置组织要求"。

For format guidance see `references/org-requirements.template.md`.
格式说明见 `references/org-requirements.template.md`。

---

### Phase 5: Synthesize Score and Findings | 综合评分与发现项

Using all collected data, compute findings and score:
利用所有收集的数据，计算发现项和评分：

1. Start at **100 points**.
   从 **100 分** 开始。

2. Deduct for each finding:
   每项发现扣分：

   | Severity | Deduction | 中文 |
   |---|---|---|
   | CRITICAL | -15 | 严重 |
   | HIGH | -8 | 高 |
   | MEDIUM | -4 | 中 |
   | LOW | -2 | 低 |
   | INFO | 0 | 信息 |

3. Score floor is **0** (never goes negative).
   评分下限为 **0**（不会为负）。

4. Use `references/checklist.md` as the authoritative list of checks.
   使用 `references/checklist.md` 作为检查项权威列表。

5. Use `references/ossf-criteria.md` for domain evaluation guidance.
   使用 `references/ossf-criteria.md` 获取各领域评估指南。

6. Use `references/license-catalog.md` for license tier lookups.
   使用 `references/license-catalog.md` 查询许可证风险等级。

---

### Phase 6: Generate Report | 生成报告

> **Scope guarantee:** this phase runs only after Phases 1–5 have all completed. The `--report` flag changes where output goes, not what was audited. Never skip or abbreviate phases based on flags or prior session context.
>
> **范围保证：** 本阶段仅在第 1–5 阶段全部完成后运行。`--report` 标志仅改变输出目标，不影响审计范围。绝不因标志或先前会话上下文而跳过或缩减阶段。

Use `references/report-template.md` as the structure for the output.
使用 `references/report-template.md` 作为输出结构。

**Language selection | 语言选择:**
- Default: bilingual (EN labels + ZH labels side by side)
- `--lang en`: English only
- `--lang zh`: Chinese only

**Output destination | 输出目标:**
- Default: print to terminal
- `--report`: write to `<target_repo>/oss-audit-report.md`

**If `--assert-score N` was requested:**
After printing the report, check if score < N. If so, print:
```
SELF-AUDIT FAILED: score {score}/100 < required {N}/100
```
And indicate failure clearly. (In CI the calling script exits 1 via `check_files.py --assert-score`.)

---

## Key Rules | 关键规则

1. **Every invocation is a fresh full audit** — prior scan results in the same session do not count. Run all 6 phases from scratch every time, regardless of flags or earlier context.
   **每次调用均为全新完整审计** — 同一会话中的先前扫描结果不算数。无论标志或先前上下文如何，每次均从头运行全部 6 个阶段。

2. **No network calls during scan** — all data comes from local files and the bundled OSV snapshot. The `update_osv_snapshot.py` script is for maintainers only and must not be called during a scan.
   **扫描期间不发起网络请求** — 所有数据来自本地文件和捆绑的 OSV 快照。`update_osv_snapshot.py` 仅供维护者使用，扫描期间不得调用。

3. **Findings are data, not errors** — a repo with many findings still produces a complete report. Never abort a scan due to findings.
   **发现项是数据，不是错误** — 有大量发现项的仓库仍会生成完整报告，不要因发现项而中止扫描。

4. **Scripts exit 0 always** (except `--assert-score` failure and invalid arguments). If a script exits non-zero unexpectedly, report it as a scan error and continue with other phases.
   **脚本始终以退出码 0 退出**（`--assert-score` 失败和无效参数除外）。若脚本意外以非 0 退出，报告为扫描错误并继续执行其他阶段。

5. **Python stdlib only** — all scripts use only Python standard library. No pip install required.
   **仅使用 Python 标准库** — 所有脚本仅使用 Python 标准库，无需 pip install。

6. **OSV freshness** — if the snapshot is > 180 days old, add a MEDIUM finding: "OSV snapshot is stale — vulnerability data may be outdated."
   **OSV 新鲜度** — 若快照超过 180 天，添加一条 MEDIUM 发现项："OSV 快照已过期 — 漏洞数据可能不准确"。

---

## Severity Labels | 严重级别标签

| EN | ZH | Symbol |
|---|---|---|
| CRITICAL | 严重 | ❌ |
| HIGH | 高 | ⚠️ |
| MEDIUM | 中 | ⚠️ |
| LOW | 低 | ℹ️ |
| INFO | 信息 | ℹ️ |

---

## Reference Files | 参考文件

Load these as needed during the audit:

| File | When to load | 何时加载 |
|---|---|---|
| `references/ossf-criteria.md` | Phase 3–5: domain evaluation guidance | 第 3–5 阶段：领域评估指南 |
| `references/license-catalog.md` | Phase 5: license tier lookup | 第 5 阶段：许可证等级查询 |
| `references/checklist.md` | Phase 5: authoritative check list | 第 5 阶段：权威检查清单 |
| `references/report-template.md` | Phase 6: report structure | 第 6 阶段：报告结构 |
| `references/platform-tools.md` | Phase 2: if running on Gemini/Codex | 第 2 阶段：在 Gemini/Codex 运行时 |
| `references/org-requirements.template.md` | Phase 4: format reference for org policy files | 第 4 阶段：组织策略文件格式参考 |

---

## Example Invocations | 示例调用

```
# Audit current directory (terminal output, bilingual)
"Audit this repo"
"对当前仓库进行开源审计"

# Audit a specific path
"Audit /home/user/my-project"
"审计 /home/user/my-project"

# Full 6-phase audit, save report as markdown (same scope as above, different output destination)
"run an OSS audit --report"
"Audit this repo and save the report"
"审计并保存报告"

# CI gate: fail if score < 90
"Run oss-audit with --assert-score 90"

# Chinese output only
"审计此仓库，仅输出中文"
```
