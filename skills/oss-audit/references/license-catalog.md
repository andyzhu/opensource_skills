# License Catalog | 许可证目录

SPDX identifier → risk tier mapping used by `extract_licenses.py` and Claude during audit.
`extract_licenses.py` 和 Claude 在审计时使用的 SPDX 标识符 → 风险等级映射。

---

## Risk Tiers | 风险等级

| Tier | Description | 中文描述 |
|---|---|---|
| `permissive` | Use freely; attribution required | 可自由使用，需署名 |
| `public-domain` | No restrictions | 无任何限制 |
| `weak-copyleft` | Modifications to the library itself must be shared; application code unaffected | 对库本身的修改须开放，不影响应用代码 |
| `strong-copyleft` | Derivative works and linked code must use the same license | 衍生作品及链接代码须采用相同许可证 |
| `non-standard` | Not in SPDX — requires manual legal review | 非 SPDX 标准 — 需人工法律审查 |
| `unknown` | No license declared — treat as proprietary | 未声明许可证 — 视同专有 |

---

## Permissive Licenses | 宽松型许可证

Safe for commercial use and integration into any project.
适用于商业用途及任何项目集成。

| SPDX ID | Common Name | Notes |
|---|---|---|
| `MIT` | MIT License | Most popular; attribution required |
| `Apache-2.0` | Apache License 2.0 | Includes patent grant |
| `BSD-2-Clause` | BSD 2-Clause "Simplified" | Minimal restrictions |
| `BSD-3-Clause` | BSD 3-Clause "New" | Adds non-endorsement clause |
| `ISC` | ISC License | Functionally equivalent to MIT |
| `BSL-1.0` | Boost Software License 1.0 | No restrictions on binary distribution |
| `0BSD` | BSD Zero Clause License | No restrictions at all |
| `Zlib` | zlib License | Similar to MIT |
| `Artistic-2.0` | Artistic License 2.0 | Common in Perl ecosystem |

---

## Public Domain | 公共领域

No copyright restrictions.
无版权限制。

| SPDX ID | Common Name | Notes |
|---|---|---|
| `Unlicense` | The Unlicense | Explicit public domain dedication |
| `CC0-1.0` | Creative Commons Zero v1.0 | Waives all rights globally |

---

## Weak Copyleft | 弱 Copyleft 型许可证

Modifications to the licensed component must be open-sourced under the same license,
but applications using it as a library are not affected.
对被许可组件的修改须以相同许可证开放，但将其作为库使用的应用不受影响。

| SPDX ID | Common Name | Scope of copyleft |
|---|---|---|
| `MPL-2.0` | Mozilla Public License 2.0 | File-level |
| `LGPL-2.0` | GNU LGPL v2.0 | Library modifications only |
| `LGPL-2.1` | GNU LGPL v2.1 | Library modifications only (most common) |
| `LGPL-3.0` | GNU LGPL v3.0 | Library modifications only |
| `EPL-1.0` | Eclipse Public License 1.0 | Module-level |
| `EPL-2.0` | Eclipse Public License 2.0 | Module-level; compatible with GPL-2.0+ |
| `EUPL-1.1` | European Union PL 1.1 | Compatible with several licenses |
| `CDDL-1.0` | Common Development and Distribution License | File-level |

---

## Strong Copyleft | 强 Copyleft 型许可证

**High risk for proprietary or permissive-licensed projects.**
Including a strong-copyleft dependency may require releasing your entire application under the same license.

**对专有或宽松协议项目风险较高。**
引入强 Copyleft 依赖可能要求以相同许可证发布整个应用程序。

| SPDX ID | Common Name | Key risk |
|---|---|---|
| `GPL-2.0` / `GPL-2.0-only` | GNU GPL v2.0 | Propagates to linked code |
| `GPL-2.0-or-later` | GNU GPL v2.0+ | Propagates to linked code |
| `GPL-3.0` / `GPL-3.0-only` | GNU GPL v3.0 | Propagates; includes patent retaliation |
| `GPL-3.0-or-later` | GNU GPL v3.0+ | Propagates; includes patent retaliation |
| `AGPL-3.0` / `AGPL-3.0-only` | GNU AGPL v3.0 | GPL-3.0 + network use triggers copyleft |
| `AGPL-3.0-or-later` | GNU AGPL v3.0+ | Most restrictive for SaaS |
| `SSPL-1.0` | Server Side Public License 1.0 | Requires open-sourcing entire stack |

---

## Common Non-Standard Licenses | 常见非标准许可证

Require manual review by legal team.
需法务团队人工审查。

| Identifier | Notes | 备注 |
|---|---|---|
| `WTFPL` | Do What The F* You Want | Effectively public domain but legally informal |
| `JSON` | JSON License | "shall be used for Good, not Evil" — legally ambiguous |
| `CC-BY-4.0` | Creative Commons Attribution 4.0 | Fine for content; not recommended for software |
| `CC-BY-SA-4.0` | Creative Commons Attribution-ShareAlike 4.0 | Copyleft for content |
| `Proprietary` / `Commercial` | Proprietary license | Cannot redistribute |
| `SEE LICENSE IN LICENSE` | Non-standard reference | Must read LICENSE file manually |

---

## Compatibility Quick Reference | 兼容性速查

Can project license A include a dependency with license B?

项目许可证 A 是否可以引入许可证 B 的依赖？

| Project \ Dependency | permissive | weak-copyleft | GPL-2.0 | GPL-3.0 | AGPL-3.0 |
|---|---|---|---|---|---|
| MIT / Apache-2.0 | ✅ | ✅ (lib use) | ⚠️ app | ⚠️ app | ❌ if network |
| GPL-2.0 | ✅ | ✅ | ✅ | ❌ incompatible | ❌ |
| GPL-3.0 | ✅ | ✅ | ✅ (v2+) | ✅ | ❌ |
| AGPL-3.0 | ✅ | ✅ | ✅ (v2+) | ✅ | ✅ |
| Proprietary | ✅ | ⚠️ | ❌ | ❌ | ❌ |

✅ Compatible | ⚠️ Conditional | ❌ Incompatible
✅ 兼容 | ⚠️ 有条件 | ❌ 不兼容
