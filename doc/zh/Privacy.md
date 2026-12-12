# 隐私说明

**适用版本：** CrossPaste 桌面端（Windows / macOS / Linux）与内置 Chrome 扩展
**文档版本：** 1.0 · **更新日期：** 2026-12-12
**联系方式：** [support@crosspaste.com](mailto:support@crosspaste.com) · [提交 issue](https://github.com/CrossPaste/crosspaste-desktop/issues)

英文原文见根目录 [`PRIVACY.md`](../../PRIVACY.md)（以英文版为准；两者不一致时按英文版修订）。

## 结论先行

| 问题 | 回答 |
|---|---|
| 有没有账号体系、云端同步？ | **没有。** 配对在本地完成，没有可登录的服务器。 |
| 采不采集统计、埋点、崩溃日志？ | **不采集。** 没有链接任何分析 SDK。 |
| 项目方能读到我的剪贴板吗？ | **不能。** 内容只存在于你的设备和你配对过的设备之间，跨设备流量端到端加密。 |
| 有什么会离开设备？ | 只有更新元数据读取；以及你**主动开启或点击**的链接预览、分享、翻译。 |
| 本地历史加密吗？ | 传输加密；**本地数据库不加密**，见 §3。 |

## 1. 本地存了什么

| 数据 | 用途 | 位置 |
|---|---|---|
| 剪贴板条目：文本、HTML、RTF、图片、文件、颜色、URL | 历史、搜索、粘贴 | 数据目录下的 SQLite |
| OCR 文本、缩略图 | 本地搜索与预览 | 同一数据目录 |
| 配对状态：对端身份、公钥、同步游标 | 决定哪些设备可以同步 | SQLite（`SecureDatabase`） |
| 长期密钥与加密密钥 | 设备身份、端到端加密 | 系统凭据库：Windows 凭据管理器 / macOS 钥匙串 / Linux libsecret、KWallet |
| 配置：设置项、来源排除规则 | 行为控制 | 数据目录下的 JSON |
| 日志 `crosspaste.log` | 排障 | 数据目录，按天轮转，保留 7 天 / 上限 10 MB |

平台路径：

- **Windows：** `%APPDATA%\CrossPaste`
- **macOS：** `~/Library/Application Support/CrossPaste`
- **Linux：** `${XDG_DATA_HOME:-~/.local/share}/CrossPaste`

**不存**：账号标识、广告 ID、设备指纹、键盘记录、被排除应用的剪贴板内容。

### 3. 关于落盘加密

跨设备同步是端到端加密的（见 [`SECURITY.md`](../../SECURITY.md)）。本地 SQLite 与图片/文件缓存**不由 CrossPaste 加密**：能读到你用户目录的人就能读到你的历史。需要更强保护时请开启系统全盘加密（BitLocker / FileVault / LUKS）——本项目有意把落盘加密交给操作系统，而不是再叠一层开机自动解锁的弱方案。

### 4. 关于日志

日志按设计不含剪贴板内容，并由 CI 强制：`scripts/privacy/privacy_audit.py` 一旦发现 logger 能触及承载内容的对象就让构建失败。日志里只有时间、模块名、paste id、类型、大小和错误信息。调试模式（设置 → 高级）提高详细度，但仍然脱敏。

## 2. 会离开设备的数据（完整清单）

清单来自 [`compliance/egress-allowlist.json`](../../compliance/egress-allowlist.json)，CI 会用源码树核对——新增端点必须有条目才能合入。

| 目标 | 触发时机 | 发什么 | 能否关闭 |
|---|---|---|---|
| `oss.crosspaste.com` | 每 2 小时检查更新 | 一个 `GET metadata.properties`。无标识、无剪贴板内容 | 不可单独关闭；防火墙拦掉只会失去更新提示 |
| `crosspaste.com` | 上一条失败时的兜底 | `GET /api/desktop.json`。无标识 | 同上 |
| 你复制的链接所在站点 | 开启"链接预览"（默认**开**） | 请求该 URL 的 Open Graph 信息及其 `/favicon.ico`，等于告诉该站点"有设备存了这条链接" | 设置 → 粘贴板 → 关闭**链接预览** |
| `t1.gstatic.com`（Google） | 站点没有图标时的兜底 | 该链接的**主机名** | 同上 |
| `translate.googleapis.com`（Google） | 你对某条目主动点**翻译** | 该条目的**全文** | 不点翻译，或卸载内置插件 |
| 分享目标（微博、Telegram、Facebook、LinkedIn、Reddit、X） | 你主动点**分享** | 被分享的文本/URL，作为链接在浏览器打开；CrossPaste 本身不发帖 | 不使用分享 |
| 你配对过的设备 | 发生同步 | 剪贴板内容，端到端加密，走局域网 | 解除配对，或关闭同步 |

补充：

- **不存在遥测端点。** 代码里的 "telemetry" 只指本地进程内的配对结果观察者（`PairingV3TelemetryObserver`），默认空实现，不产生任何 I/O。
- **链接预览是唯一"默认开启且会暴露用户内容（主机名）"的出口。** 保留默认开启的理由是：剪贴板里只有一条裸链接时很难辨认。认为主机名也敏感就关掉，其他功能不受影响。
- **Chrome 扩展**只通过 native messaging 与本机应用通信，自身不发网络请求。

## 3. 项目方明确不做的事

- 不把剪贴板上传到项目方或第三方服务器。
- 不读取你排除列表之外应用的剪贴板。
- 不上报使用统计、功能开关、A/B 分组。
- 不出售、出租、共享个人数据——没有数据可卖。
- 不要求邮箱、手机号、社交账号登录。

## 4. 你的控制项

| 控制项 | 位置 | 效果 |
|---|---|---|
| 暂停捕获 | 托盘菜单 | 不再记录新条目 |
| 来源排除 | 设置 → 粘贴板 | 忽略指定应用（密码管理器等）的剪贴板 |
| 链接预览 | 设置 → 粘贴板 | 关闭唯一会暴露链接主机名的出口 |
| 自动清理 / 历史上限 | 设置 → 存储 | 按时间或条数限制保留 |
| 清空历史 | 设置 → 存储 | 删除条目及其缓存文件 |
| 解除配对 | 设备页 | 撤销同步，对端读不到新条目 |
| 调试日志 | 设置 → 高级 | 默认关闭；开启后内容仍脱敏 |
| 便携版 | 下载页 | 全部状态放在你指定的目录 |

## 5. 保留与删除

- 历史保留到你删除或清理规则命中为止；没有服务端副本。
- 删除条目会删除数据库行；图片/文件条目同时删除缓存文件。
- 卸载应用**故意**保留数据目录（重装后历史还在）。要彻底清除，请删除 §1 中的目录。
- 日志按天轮转，保留 7 天、上限 10 MB。

由于项目方不接收任何数据，不存在"向项目方申请删除"的流程。你分享给第三方（例如聊天软件）的内容适用该第三方的策略。

## 6. 你的权利

CrossPaste 在你的设备上、由你控制地处理剪贴板数据。按 GDPR 口径，项目方既不是控制者也不是处理者——它从未收到数据。因此访问、更正、删除、可携、反对等权利，直接在应用内行使（查看、导出、删除、清空），无需向项目方申请。

组织部署时，该组织是其用户数据的控制者，适用常规终端安全管控。GDPR 与《个人信息保护法》（PIPL）的映射见 [`Compliance.md`](Compliance.md) §4。

## 7. 政策变更

实质性变更通过 pull request 修改本文件，理由写在 commit message 里，并记录到 [`CHANGELOG.md`](../../CHANGELOG.md)。由于本文描述的是可观察行为，任何网络出口变化都必须同步更新 [`compliance/egress-allowlist.json`](../../compliance/egress-allowlist.json)——CI 强制两者一致。

## 8. 自行验证

```bash
# 列出所有可能被访问的主机及其用途、开关
jq -r '.hosts | to_entries[] | "\(.key)\t\(.value.purpose)"' compliance/egress-allowlist.json

# 跑与 CI 相同的门禁
python3 scripts/privacy/privacy_audit.py
python3 scripts/privacy/check_dependencies.py

# 运行时观察（macOS / Linux）
lsof -i -P -n | grep -i crosspaste
```

发现与本文不符的行为，就是隐私缺陷——请按 [`SECURITY.md`](../../SECURITY.md) 报告。
