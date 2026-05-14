# Organization OSS Requirements Template | 组织开源要求模板

Copy this file to `.oss-audit/org-requirements.md` in any repository you want to scan
with organization-specific rules. The oss-audit skill will automatically detect and apply it.

将此文件复制到您希望用组织特定规则扫描的任意仓库的 `.oss-audit/org-requirements.md` 中。
oss-audit 技能将自动检测并应用。

**Format | 格式:**
```
- [x] [SEVERITY] English description
      中文描述（可选）
```

Checked `[x]` = requirement is mandatory (violation = finding).
Unchecked `[ ]` = informational only (no score impact).

勾选 `[x]` = 该要求为强制项（违规 = 产生发现项）。
未勾选 `[ ]` = 仅供参考（不影响得分）。

---

## Architecture Standards | 架构标准

- [ ] [HIGH] All microservices must expose a `/health` endpoint
      所有微服务必须暴露 `/health` 端点
- [ ] [HIGH] Docker images must be based on approved base images only
      Docker 镜像必须仅基于已批准的基础镜像
- [ ] [MEDIUM] All APIs must be versioned (e.g., `/v1/`, `/v2/`)
      所有 API 必须进行版本控制（如 `/v1/`、`/v2/`）
- [ ] [MEDIUM] Infrastructure-as-code files must be present
      必须存在基础设施即代码文件
- [ ] [LOW] README must include an architecture diagram
      README 必须包含架构图

## Security Requirements | 安全要求

- [ ] [CRITICAL] No hardcoded credentials anywhere in the codebase
      代码库中任何地方均不得存在硬编码凭证
- [ ] [CRITICAL] All network traffic must use TLS 1.2+
      所有网络流量必须使用 TLS 1.2+
- [ ] [HIGH] SBOM (Software Bill of Materials) must be generated per release
      每次发布必须生成 SBOM（软件物料清单）
- [ ] [HIGH] All container images must be scanned before deployment
      所有容器镜像在部署前必须经过扫描
- [ ] [MEDIUM] Secrets management must use approved vault solution
      密钥管理必须使用已批准的保险库方案
- [ ] [MEDIUM] SAST scan must pass in CI
      CI 中 SAST 扫描必须通过
- [ ] [LOW] DAST scan configured for staging environment
      暂存环境须配置 DAST 扫描

## Compliance Requirements | 合规要求

- [ ] [CRITICAL] All dependencies must have approved licenses (see approved-licenses.md)
      所有依赖必须具有已批准的许可证（见 approved-licenses.md）
- [ ] [HIGH] No GPL/AGPL dependencies in commercial products
      商业产品中不得有 GPL/AGPL 依赖
- [ ] [HIGH] Data retention policy must be documented
      必须记录数据保留策略
- [ ] [MEDIUM] GDPR/privacy notice required if handling EU user data
      处理欧盟用户数据须具备 GDPR/隐私声明
- [ ] [MEDIUM] Accessibility (WCAG 2.1 AA) required for user-facing UIs
      面向用户的 UI 须符合无障碍标准（WCAG 2.1 AA）

## Development Standards | 开发标准

- [ ] [HIGH] Unit test coverage must be ≥ 80%
      单元测试覆盖率必须 ≥ 80%
- [ ] [HIGH] All public APIs must be documented
      所有公共 API 必须有文档
- [ ] [MEDIUM] No TODO/FIXME comments in production code
      生产代码中不得有 TODO/FIXME 注释
- [ ] [MEDIUM] All functions must have a maximum cyclomatic complexity of 10
      所有函数的最大圈复杂度不得超过 10
- [ ] [LOW] Commit messages must follow Conventional Commits format
      提交信息必须遵循约定式提交格式

## Custom Checklist | 自定义检查项

- [ ] [MEDIUM] Design specification must exist in docs/
      设计规范必须存在于 docs/ 目录中
- [ ] [LOW] Runbook must be present for production services
      生产服务必须有运行手册
- [ ] [INFO] Project roadmap should be kept up to date
      项目路线图应保持最新

---

## Notes for maintainers | 维护者说明

1. Remove or comment out lines that do not apply to your project.
   删除或注释掉不适用于您项目的行。

2. Change `[ ]` to `[x]` only for requirements you want the scanner to enforce.
   仅对您希望扫描器执行的要求将 `[ ]` 改为 `[x]`。

3. Add organization-specific requirements below the provided sections.
   在已提供章节下方添加组织特定要求。

4. Severity levels: CRITICAL=严重 / HIGH=高 / MEDIUM=中 / LOW=低 / INFO=信息
   严重级别：CRITICAL=严重 / HIGH=高 / MEDIUM=中 / LOW=低 / INFO=信息

5. This file is version-controlled with your repo — changes are auditable.
   此文件与您的仓库一起进行版本控制 — 变更可审计。
