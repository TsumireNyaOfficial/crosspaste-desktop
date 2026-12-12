# 合规说明

**范围：** CrossPaste 桌面端（Windows / macOS / Linux）、内置 Chrome 扩展、本仓库的构建与发布流水线
**审查日期：** 2026-12-12 · **下次审查：** 每次依赖升级时，且至少每 12 个月一次

英文原文见根目录 [`COMPLIANCE.md`](../../COMPLIANCE.md)（以英文版为准）。机器可读的发现登记表在 [`compliance/findings.json`](../../compliance/findings.json)。

## 1. 合规如何被强制执行

| 门禁 | 命令 | CI |
|---|---|---|
| 网络出口白名单 | `python3 scripts/privacy/privacy_audit.py` | ✅ `privacy.yml` |
| 剪贴板内容进日志检查 | 同一脚本 | ✅ |
| 凭据泄漏扫描 | `gitleaks detect --source . --config .gitleaks.toml` | ✅ |
| 依赖许可证清单 | `python3 scripts/privacy/check_dependencies.py` | ✅ |
| 第三方声明是否最新 | `python3 scripts/privacy/render_notices.py --check` | ✅ |
| Markdown 链接完整性 | `python3 scripts/privacy/check_markdown_links.py` | ✅ |

提交 PR 前本地全跑一遍：

```bash
python3 scripts/privacy/privacy_audit.py
python3 scripts/privacy/check_dependencies.py
python3 scripts/privacy/render_notices.py --check
python3 scripts/privacy/check_markdown_links.py
```

依赖升级后刷新清单：

```bash
python3 scripts/privacy/collect_dependencies.py   # 读取 Maven Central，重写 compliance/dependencies.json
python3 scripts/privacy/render_notices.py         # 重新生成 THIRD_PARTY_NOTICES.md
```

## 2. 许可证合规

### 2.1 对外许可证

本项目采用 **GNU Affero 通用公共许可证 v3.0**（[`LICENSE`](../../LICENSE)）。以二进制分发桌面程序时，AGPL-3.0 §4–§6 要求：

| 义务 | 落实方式 |
|---|---|
| 随程序提供许可证文本 | `LICENSE` 由打包配置（`conveyor.conf`）随包分发，README 中链接 |
| 提供对应源码 | 每个 release 的对应源码即本仓库的 tag；发布说明链接到该 tag |
| 声明修改与日期 | 提交历史 + [`CHANGELOG.md`](../../CHANGELOG.md) |
| 向网络用户提供源码（§13） | CLI/MCP 均为本地服务，不对外提供托管服务，故 §13 无远程用户。若将来提供托管部署，必须公开其源码 |
| 不附加额外限制 | 贡献按同一许可证接收（inbound = outbound），无附加限制的 CLA |

### 2.2 依赖准入策略

策略：直接依赖必须至少有一个许可证落在 [`compliance/license-policy.json`](../../compliance/license-policy.json) 的白名单内。双许可证依赖取其宽松选项。

本次审查：**90 个直接依赖**，全部解析出 SPDX 标识。

| SPDX | 数量 | 代表组件 | 结论 |
|---|---|---|---|
| `Apache-2.0` | 75 | Kotlin、Compose Multiplatform、Ktor、Koin、SQLDelight、Okio | 可用，含专利授权 |
| `MIT` | 9 | MCP Kotlin SDK、dbus-java、Coil 部分 | 可用 |
| `LGPL-2.1-or-later` | 3 | JNA、JNA Platform、Logback（与 Apache-2.0 / EPL-1.0 双许可） | 可用：优先取 Apache-2.0 或 EPL-1.0；否则保持未修改、动态链接 |
| `LGPL-3.0-or-later` | 1 | JNativeHook（与 GPL-3.0-only 双许可） | 可用：取 LGPL 选项，保持库未修改 |
| `GPL-3.0-only` | 1 | JNativeHook（双许可的另一选项） | 不选用；GPL-3.0 与 AGPL-3.0 本就可组合 |
| `BSD-3-Clause` | 2 | TwelveMonkeys ImageIO | 可用 |
| `EPL-1.0` | 1 | Logback（双许可） | 可用 |
| `Unicode-3.0` | 1 | ICU4J | 可用 |
| `CC-BY-4.0` | 1 | Font Awesome Free 品牌图标 | 署名义务已记录在 [`THIRD_PARTY_NOTICES.md`](../../THIRD_PARTY_NOTICES.md) |

逐模块清单见 [`THIRD_PARTY_NOTICES.md`](../../THIRD_PARTY_NOTICES.md)。

### 2.3 每次发布的检查清单

- [ ] `THIRD_PARTY_NOTICES.md` 是最新的（`render_notices.py --check` 通过）。
- [ ] 每个产物（安装包、便携 zip、AppImage、deb、rpm、MSIX）内都有 `LICENSE`。
- [ ] 发布说明写明与二进制对应的源码 tag。
- [ ] 没有"未登记清单就合入"的依赖（许可证门禁会拦）。
- [ ] 打包进资源的原生库（Tesseract、Leptonica、OpenSSL/libcrypto）各自保留许可证文件，发布流水线负责落盘。

### 2.4 第三方商标

"Windows"、"macOS"、"Linux"、"Chrome"、"GitHub"、"JetBrains" 等名称归各自权利人所有，此处仅作描述性使用，不代表任何背书关系。

## 3. 数据保护

### 3.1 角色

| 主体 | 角色 |
|---|---|
| 项目方 | 不是剪贴板内容的控制者或处理者——从未接收数据 |
| 用户 | 自身剪贴板数据的控制者 |
| 部署 CrossPaste 的组织 | 控制者；项目方只提供软件 |
| 用户主动分享到的第三方 | 自分享那一刻起的独立控制者 |

### 3.2 处理活动映射

| 处理活动 | 合法性基础（GDPR 第 6 条） | 说明 |
|---|---|---|
| 本地保存剪贴板历史 | 非传输；在用户设备上、由用户控制处理 | 用户可随时删除 |
| 已配对设备间局域网同步 | 履行用户指令 | 端到端加密 |
| 更新元数据读取 | 正当利益（第 6(1)(f) 条）：保持软件为最新 | 不传输个人数据，见 PRIVACY.md §2 |
| 链接预览 | 开启设置即同意；默认开启时按正当利益处理 | 已披露；一个开关可全部关闭 |
| 翻译 / 分享 | 用户明确操作 | 数据流向用户选择的第三方 |

按《个人信息保护法》（PIPL）口径同理：项目方不向处理者传输个人信息；用户是处理者并在应用内行使权利。项目方不发生数据出境，故不触发 PIPL 第 38 条的跨境提供规则。

### 3.3 数据主体权利

访问、更正、删除、限制、可携、反对，均在应用内行使（历史视图、导出、删除、全部清空），无需向项目方申请——项目方不持有副本。产品自带导出/导入路径（`PasteExportService`、`PasteImportService`）。

### 3.4 保留期

由用户设置（按时间/条数）与删除操作限定；日志按天轮转，保留 7 天、上限 10 MB。详见 [`Privacy.md`](Privacy.md) §5。

### 3.5 个人信息保护影响评估（PIA/DPIA）

项目方自身无需开展 DPIA：无系统性监控、无大规模敏感类别处理、无自动化决策、无跨境传输。采集受监管业务流程剪贴板内容的部署组织应自行开展评估，上表即为评估输入。

## 4. 安全治理

- 漏洞披露渠道与服务时限：[`SECURITY.md`](../../SECURITY.md)。
- 每次 push / PR 做凭据扫描（gitleaks，MIT 许可的二进制）。
- 构建 CI 使用最小权限 `GITHUB_TOKEN`；发布工作流保留发布所需的写权限（见发现 `SEC-002`）。
- 依赖升级由 Dependabot 驱动（[`.github/dependabot.yml`](../../.github/dependabot.yml)）。
- 没有工作流使用 `pull_request_target`，PR 代码接触不到仓库密钥。

## 5. 出口管制与制裁

CrossPaste 包含公开可得的密码软件（TLS、Ed25519/X25519 类原语来自 `dev.whyoleg.cryptography`，原生 TLS 使用 OpenSSL/libcrypto）。以开源方式发布时，多数司法辖区按"公开可得"处理，不落入出口许可范围（欧盟双用途条例 2021/821 第 5(8) 条；美国 EAR 734.7）。项目方不向受制裁方提供密码功能。使用者需自行遵守所在辖区规定。

## 6. 审查发现

状态定义：**fixed**（本次已修复）、**mitigated**（已文档化并有控制）、**accepted**（残余风险，已记录）、**open**（待办）。

| ID | 严重度 | 状态 | 发现 |
|---|---|---|---|
| PRIV-001 | 高 | fixed | 调试日志打印整个 `PasteData`，把剪贴板内容写进 `crosspaste.log` |
| PRIV-002 | 中 | mitigated | 链接预览默认开启，产生第三方出口（站点本身 + Google 图标兜底） |
| PRIV-003 | 中 | fixed | 缺少隐私、安全、合规文档 |
| PRIV-004 | 中 | fixed | 缺少针对新增出口与日志泄漏的自动化门禁 |
| COMP-001 | 中 | fixed | 第三方许可证义务未记录（GPL/LGPL/EPL/CC-BY 组件） |
| COMP-002 | 低 | fixed | 未声明 AGPL-3.0 的分发义务 |
| SEC-001 | 低 | fixed | 主 CI 工作流使用默认 token 权限 |
| SEC-002 | 低 | open | 仍有三个工作流未声明最小权限 |
| SEC-003 | 信息 | accepted | 本地历史不加密落盘（依赖系统全盘加密） |
| SEC-004 | 信息 | accepted | 本地 API 可被回环访问 |

证据路径与整改细节见 [`compliance/findings.json`](../../compliance/findings.json)。

### 建议的后续动作

1. **链接预览改为首次运行征得同意**，或新装默认关闭——这是唯一"默认开启且暴露用户内容（主机名）"的出口。
2. **补齐剩余工作流的 `permissions`**（`SEC-002`）。
3. **为每个产物发布校验和**（平台允许时再加签名），并在更新器中校验。
4. **每次 Dependabot 合并后重跑清单**；门禁能拦住遗漏，但拦不住同版本范围内的许可证变更。

## 7. 审查节奏

- 每个 PR：§1 的 CI 门禁。
- 每次依赖升级：`collect_dependencies.py` + `render_notices.py`。
- 每次发布：§2.3 的分发检查清单。
- 每年一次，或数据流有实质变化时：完整复审并更新 `compliance/findings.json`。
