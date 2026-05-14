# Organization OSS Requirements | 组织开源要求
# This is the oss-audit plugin's own policy file — it doubles as a worked example.
# 这是 oss-audit 插件自身的策略文件，同时作为填写示例。
#
# Copy this format to .oss-audit/org-requirements.md in any repo you want to scan
# with organization-specific rules.
# 将此格式复制到您希望扫描的任意仓库的 .oss-audit/org-requirements.md 文件中。

## Architecture Standards | 架构标准

- [x] [HIGH] Scripts must use Python stdlib only — no third-party runtime dependencies
      脚本必须仅使用 Python 标准库，不得引入第三方运行时依赖
- [x] [HIGH] All scripts must output JSON to stdout for composability
      所有脚本必须将 JSON 输出至 stdout 以便组合使用
- [x] [MEDIUM] Plugin must support at least 2 AI CLI platforms
      插件必须支持至少 2 个 AI CLI 平台

## Security Requirements | 安全要求

- [x] [CRITICAL] No network calls during scan execution
      扫描执行期间不得发起网络请求
- [x] [CRITICAL] Bundled OSV snapshot must not be older than 180 days
      捆绑的 OSV 快照不得超过 180 天
- [x] [HIGH] All scripts must exit with code 0 (findings are data, not errors)
      所有脚本必须以退出码 0 退出（发现是数据，不是错误）

## Compliance Requirements | 合规要求

- [x] [HIGH] Plugin repo must score ≥ 90/100 on its own oss-audit scan
      插件仓库在自身 oss-audit 扫描中必须达到 ≥ 90/100
- [x] [HIGH] All user-facing output must be available in English and Chinese
      所有面向用户的输出必须提供英文和中文版本
- [x] [MEDIUM] CHANGELOG must be updated before each release
      每次发布前必须更新 CHANGELOG

## Custom Checklist | 自定义检查项

- [x] [MEDIUM] Design specification must exist in docs/superpowers/specs/
      设计规范必须存在于 docs/superpowers/specs/ 目录中
- [x] [LOW] Both English and Chinese design documents must be present
      必须同时提供英文和中文设计文档
