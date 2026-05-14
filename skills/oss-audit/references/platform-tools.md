# Platform Tool Mapping | 平台工具映射

Tool name equivalents across Claude Code, Gemini CLI, and Codex CLI.
SKILL.md uses Claude Code tool names. Consult this file when running on other platforms.

Claude Code、Gemini CLI 和 Codex CLI 之间的工具名称对照。
SKILL.md 使用 Claude Code 工具名。在其他平台运行时参阅本文件。

---

## Core Tool Mapping | 核心工具映射

| Operation | Claude Code | Gemini CLI | Codex CLI |
|---|---|---|---|
| Read a file | `Read` | `read_file` | `read_file` |
| Write a file | `Write` | `write_file` | `write_file` |
| Edit a file | `Edit` | `edit_file` | `edit_file` |
| Run a shell command | `Bash` | `run_in_terminal` | `shell` |
| Search file contents | `Grep` | `search_files` | `grep` |
| Find files by pattern | `Glob` | `find_files` | `glob` |
| List directory | `LS` | `list_directory` | `ls` |

---

## Running Scripts | 运行脚本

### Claude Code
```bash
# Run a Python script
Bash: python skills/oss-audit/scripts/check_files.py /path/to/repo

# Run with arguments
Bash: python skills/oss-audit/scripts/scan_vulnerabilities.py /path/to/repo
```

### Gemini CLI
```bash
# Run a Python script
run_in_terminal: python skills/oss-audit/scripts/check_files.py /path/to/repo
```

### Codex CLI
```bash
# Run a Python script
shell: python skills/oss-audit/scripts/check_files.py /path/to/repo
```

---

## Reading JSON Output | 读取 JSON 输出

All scripts output JSON to stdout. Capture and parse it:

所有脚本将 JSON 输出至 stdout。捕获并解析：

### Claude Code
```
# Run the script and capture output in the tool result
Bash: python skills/oss-audit/scripts/check_files.py /path/to/repo
# The JSON is returned as the tool result — no additional parsing needed
```

### Gemini CLI
```
run_in_terminal: python skills/oss-audit/scripts/check_files.py /path/to/repo
# JSON printed to stdout is captured in the tool result
```

### Codex CLI
```
shell: python skills/oss-audit/scripts/check_files.py /path/to/repo
# JSON printed to stdout is captured in the tool result
```

---

## Git Operations | Git 操作

| Operation | Claude Code | Gemini CLI | Codex CLI |
|---|---|---|---|
| Get recent commits | `Bash: git log --oneline -20` | `run_in_terminal: git log --oneline -20` | `shell: git log --oneline -20` |
| Count recent authors | `Bash: git shortlog -sn --since="6 months ago"` | `run_in_terminal: git shortlog -sn --since="6 months ago"` | `shell: git shortlog -sn --since="6 months ago"` |
| Check last commit date | `Bash: git log -1 --format="%ci"` | `run_in_terminal: git log -1 --format="%ci"` | `shell: git log -1 --format="%ci"` |

---

## Skill Invocation Differences | 技能调用差异

### Claude Code
Skills are loaded via the `Skill` tool. SKILL.md content is injected into context automatically when the skill matches.

技能通过 `Skill` 工具加载。当技能匹配时，SKILL.md 内容自动注入上下文。

### Gemini CLI
Skills are activated via `activate_skill`. The full SKILL.md content is loaded on demand.

技能通过 `activate_skill` 激活。SKILL.md 完整内容按需加载。

### Codex CLI
Skills are loaded from the `skills/` directory automatically at session start. SKILL.md is available as context.

技能在会话开始时从 `skills/` 目录自动加载。SKILL.md 作为上下文可用。

---

## Script Paths | 脚本路径

All script paths are relative to the **plugin installation directory**, not the target repo.

所有脚本路径相对于**插件安装目录**，不是目标仓库。

| Script | Relative path |
|---|---|
| `check_files.py` | `skills/oss-audit/scripts/check_files.py` |
| `detect_manifests.py` | `skills/oss-audit/scripts/detect_manifests.py` |
| `extract_licenses.py` | `skills/oss-audit/scripts/extract_licenses.py` |
| `scan_vulnerabilities.py` | `skills/oss-audit/scripts/scan_vulnerabilities.py` |
| `update_osv_snapshot.py` | `skills/oss-audit/scripts/update_osv_snapshot.py` |
| OSV snapshot | `skills/oss-audit/scripts/data/osv-snapshot.json` |

To get the plugin directory in a script invocation, use the path relative to `SKILL.md` location or use `__file__` in Python.

在脚本调用中获取插件目录，可使用相对于 `SKILL.md` 位置的路径，或在 Python 中使用 `__file__`。
