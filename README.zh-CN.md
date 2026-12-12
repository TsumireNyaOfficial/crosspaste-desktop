<div align="center">
   <img src="doc/zh/marketing.webp" width="986px" height="518px" alt="海报" />
   <h1>CrossPaste：跨设备的通用粘贴板</h1>
   <p>
      <b>复制一次，在所有设备上粘贴。局域网直连，端到端加密，不经过任何服务器。</b>
      <br />
      <br />
      <a href="https://github.com/CrossPaste/crosspaste-desktop/blob/main/README.md">English</a>
       ·
      <b>简体中文</b>
       ·
      <a href="https://github.com/CrossPaste/crosspaste-desktop/blob/main/README.zh-Hant.md">繁體中文</a>
       ·
      <a href="https://github.com/CrossPaste/crosspaste-desktop/blob/main/README.ja.md">日本語</a>
       ·
      <a href="https://github.com/CrossPaste/crosspaste-desktop/blob/main/README.ko.md">한국어</a>
       ·
      <a href="https://github.com/CrossPaste/crosspaste-desktop/blob/main/README.de.md">Deutsch</a>
       ·
      <a href="https://github.com/CrossPaste/crosspaste-desktop/blob/main/README.es.md">Español</a>
       ·
      <a href="https://github.com/CrossPaste/crosspaste-desktop/blob/main/README.fr.md">Français</a>
       ·
      <a href="https://github.com/CrossPaste/crosspaste-desktop/blob/main/README.pt.md">Português</a>
       ·
      <a href="https://github.com/CrossPaste/crosspaste-desktop/blob/main/README.tr.md">Türkçe</a>
       ·
      <a href="https://github.com/CrossPaste/crosspaste-desktop/blob/main/README.fa.md">فارسی</a>
      <br />
      <a href="https://crosspaste.com/" target="_blank">官方网站</a>
       ·
      <a href="https://deepwiki.com/CrossPaste/crosspaste-desktop" target="_blank">Wiki</a>
       ·
      <a href="https://crosspaste.com/download" target="_blank">下载</a>
       ·
      <a href="https://crosspaste.com/video?from=github" target="_blank">视频</a>
      <br />
   </p>

   <a href="https://trendshift.io/repositories/15491?utm_source=repository-badge&amp;utm_medium=badge&amp;utm_campaign=badge-repository-15491" target="_blank" rel="noopener noreferrer"><img src="https://trendshift.io/api/badge/repositories/15491" alt="CrossPaste%2Fcrosspaste-desktop | Trendshift" width="250" height="55"/></a>
   <a href="https://trendshift.io/repositories/15491?utm_source=trendshift-badge&amp;utm_medium=badge&amp;utm_campaign=badge-trendshift-15491" target="_blank" rel="noopener noreferrer"><img src="https://trendshift.io/api/badge/trendshift/repositories/15491/weekly?language=Kotlin" alt="CrossPaste%2Fcrosspaste-desktop | Trendshift" width="250" height="55"/></a>

   [![Main CI Test](https://github.com/CrossPaste/crosspaste-desktop/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/CrossPaste/crosspaste-desktop/actions/workflows/ci.yml)
   [![Build Release](https://github.com/CrossPaste/crosspaste-desktop/actions/workflows/build-release.yml/badge.svg)](https://github.com/CrossPaste/crosspaste-desktop/actions/workflows/build-release.yml)
   ![Dependabot](https://img.shields.io/badge/Dependabot-enabled-2cbe4e.svg?logo=dependabot&logoColor=white)
   [![Compose-Multiplatform](https://img.shields.io/badge/UI-Compose%20Multiplatform-3a7af2?logo=jetpackcompose&logoColor=white)](https://github.com/JetBrains/compose-multiplatform)
   [![Sqlite](https://img.shields.io/badge/Database-Sqlite-39477F?logo=sqlite&logoColor=white)](https://www.sqlite.org/)
   ![Kotlin](https://img.shields.io/badge/Lang-Kotlin-0095D5.svg?logo=kotlin&logoColor=white)
   ![OS](https://img.shields.io/badge/OS-Windows%20%7C%20macOS%20%7C%20Linux-2cbe4e)
   [![Download](https://img.shields.io/badge/Download-v2.3.2-2cbe4e?logo=download&link=https://crosspaste.com/download)](https://crosspaste.com/download)
   [![AGPL-3.0](https://img.shields.io/badge/License-AGPL%20v3-2cbe4e.svg)](https://github.com/CrossPaste/crosspaste-desktop/blob/main/LICENSE)
   [![Listed on mcpservers.org](https://mcpservers.org/badge.svg)](https://mcpservers.org/servers/crosspaste/crosspaste-desktop)
   [![Ask DeepWiki](https://img.shields.io/badge/Ask-DeepWiki-2cbe4e)](https://deepwiki.com/CrossPaste/crosspaste-desktop)

   <a href="https://github.com/sponsors/CrossPaste"><img src="https://img.shields.io/badge/sponsor-30363D?style=social&logo=GitHub-Sponsors&logoColor=#white" height="30px"></a>
   <img src="https://img.shields.io/github/stars/CrossPaste/crosspaste-desktop?style=social" height="30px">
</div>

## 一句话

剪贴板是跨设备协作里最频繁、也最没被认真对待的一环：微信发给自己、备忘录中转、远程桌面里再粘一次。
CrossPaste 把它做成一件事——**复制一次，需要的地方直接粘贴**，历史留在本机，同步只在你自己配对过的设备之间发生。

- **本地优先**：没有账号、没有云、没有遥测。数据落盘在你机器上。
- **端到端加密**：跨设备流量用非对称加密协商出的会话密钥加密，配对需 PIN 校验。
- **局域网直连**：mDNS 发现 + 直连传输，不经过中转服务器，也不依赖外网。

> 本文用简明技术中文（STC）书写：结论先行、短句、可执行命令。英文版见 [README.md](./README.md)。

## 30 秒上手

| 目标 | 做法 |
|---|---|
| 装 | 从[下载页](https://crosspaste.com/download)取对应平台安装包（Windows / macOS / Linux） |
| 跨设备 | 两台机器都装好 → 设备页发起配对 → 对齐 PIN → 之后复制即同步 |
| 查历史 | 全局快捷键呼出面板，或点托盘图标 |
| 终端里用 | 安装 CLI 后 `crosspaste paste --json`，详见[命令行指南](doc/zh/CLI.md) |
| 浏览器里用 | 装 [Chrome 扩展](./web/README.md)，独立管理本机历史；跨设备同步仍用桌面端 |

## 能力

| 能力 | 说明 |
|---|---|
| 实时同步 | 配对设备之间即时推送，局域网内延迟通常在毫秒级 |
| 类型覆盖 | 文本、颜色、URL、HTML、RTF、图片、文件 |
| 历史检索 | 本地全文搜索；图片可本地 OCR 后参与搜索 |
| OCR | 内置 Tesseract，全程离线，截图不出设备 |
| 智能清理 | 按时间/条数自动清理，可设上限 |
| MCP 服务 | 通过 Model Context Protocol 把历史暴露给 AI 助手（Claude 等） |
| 命令行 | 复制、粘贴、搜索、监听，适合脚本化 |
| Chrome 扩展 | 浏览器侧独立管理本机历史 |
| 多语言 | 界面文案持续由社区翻译 |

## 数据流向

一句话：**没有服务器可以收你的数据，因为根本没有服务器。**

| 数据 | 去哪 | 何时 | 开关 |
|---|---|---|---|
| 剪贴板内容 | 你配对过的设备（端到端加密，局域网） | 发生同步 | 解绑设备 / 关同步 |
| 更新元数据 | `oss.crosspaste.com`、`crosspaste.com` | 每 2 小时检查一次，无标识 | 防火墙拦截即可 |
| 链接主机名 | 被复制链接所在站点、`t1.gstatic.com` | 开启"链接预览"时（默认开） | 设置 → 粘贴板 → 链接预览 |
| 条目全文 | `translate.googleapis.com` | 你主动点"翻译" | 不用该功能 |
| 分享内容 | 对应社交平台 | 你主动点"分享"（浏览器打开） | 不用该功能 |

完整清单、日志策略与落盘加密说明见 [隐私说明](doc/zh/Privacy.md)；许可证义务与门禁见 [合规说明](doc/zh/Compliance.md)；漏洞报告见 [SECURITY.md](./SECURITY.md)。

## 开发

```bash
git clone https://github.com/CrossPaste/crosspaste-desktop.git
cd crosspaste-desktop
./gradlew app:run          # 首次会下载 JBR 与 Gradle 依赖
```

常用命令：

| 命令 | 作用 |
|---|---|
| `./gradlew app:run` | 启动桌面端 |
| `./gradlew :core:build :shared:build :app:build` | 全量构建 |
| `./gradlew app:desktopTest` | 快速测试层（默认，排除集成测试） |
| `./gradlew app:desktopTest -PintegrationTests` | 含真实网络/进程的集成测试层 |
| `./gradlew ktlintCheck` | 代码风格检查 |
| `./gradlew ktlintFormat` | 自动格式化 |
| `./gradlew :web:build` | 构建 Chrome 扩展，产物在 `web/dist/` |

提交前跑一遍隐私合规门禁（与 CI 相同）：

```bash
python3 scripts/privacy/privacy_audit.py
python3 scripts/privacy/check_dependencies.py
python3 scripts/privacy/render_notices.py --check
python3 scripts/privacy/check_markdown_links.py
```

### 网络受限

若出现 `java.net.SocketException: Connection reset`，说明依赖拉取被中断。给 Gradle 配代理：在
[gradle.properties](./gradle.properties) 中追加

```properties
systemProp.https.proxyHost=localhost
systemProp.https.proxyPort=8080
systemProp.https.proxyUser=userid
systemProp.https.proxyPassword=password
systemProp.http.nonProxyHosts=*.nonproxyrepos.com|localhost
```

### 构建 Chrome 扩展

扩展在 [`web/`](./web) 下，Gradle 构建，需要 Node.js ≥ 20：

```bash
./gradlew :web:build     # 产物在 web/dist/
```

打开 `chrome://extensions/` → 开启**开发者模式** → **加载已解压的扩展程序** → 选 `web/dist/`。
细节见 [web/README.md](./web/README.md)。

## 目录

| 路径 | 内容 |
|---|---|
| `app/` | 桌面端：`commonMain` 跨平台业务，`desktopMain` 平台实现 |
| `core/` | 剪贴板条目、序列化、通用模型（桌面端与移动端共享） |
| `shared/` | 跨模块共享代码 |
| `cli/` | Kotlin/Native 命令行客户端 |
| `web/` | Chrome 扩展（MV3） |
| `doc/` | 开发文档：`en/` 与 `zh/` 对照 |
| `compliance/` | 出口白名单、依赖许可证清单、审查发现登记表 |
| `scripts/privacy/` | 隐私合规门禁脚本 |

## 质量与门禁

| 工作流 | 检查内容 |
|---|---|
| [`ci.yml`](./.github/workflows/ci.yml) | 编译、快速测试、CLI 交叉编译、Web 构建、打包前置校验 |
| [`build-release.yml`](./.github/workflows/build-release.yml) | 各平台产物打包与发布 |
| [`privacy.yml`](./.github/workflows/privacy.yml) | 网络出口白名单、日志泄漏、凭据扫描、依赖许可证、Markdown 链接 |

`privacy.yml` 全部只读、不需要密钥，因此在任何 fork 上都能直接跑通。

## 路线图

CrossPaste 仍在快速演进。**v2.2** 带来了完整命令行模式——在终端里复制、粘贴、搜索历史。接下来：

- [ ] **插件系统**：让社区扩展自定义粘贴类型与集成能力

完整规划见[路线图](doc/zh/Roadmap.md)。

## 常见问题

已收集的问题见[常见问题](doc/zh/FQA.md)。没覆盖到就[开 issue](https://github.com/CrossPaste/crosspaste-desktop/issues/new/choose)。

## 支持项目

- **🌟 Star**：零成本，最有效。
- **🪲 报 Bug**：到[问题追踪器](https://github.com/CrossPaste/crosspaste-desktop/issues/new/choose)提交。
- **📖 翻译**：帮忙润色[各语言文案](https://github.com/CrossPaste/crosspaste-desktop/tree/main/app/src/desktopMain/resources/i18n)。
- **📝 贡献代码**：先读[贡献指南](doc/zh/Contributing.md)。
- **💖 赞助**：通过 [GitHub Sponsors](https://github.com/sponsors/CrossPaste) 支持持续开发。

## 贡献者

<!-- contributors --><a href="https://github.com/guiyanakuang"><img src="https://wsrv.nl/?url=github.com/guiyanakuang.png&w=120&h=120&fit=cover&mask=circle&output=png" width="60" height="60" alt="guiyanakuang" /></a>&nbsp;<a href="https://github.com/BiFangKNT"><img src="https://wsrv.nl/?url=github.com/BiFangKNT.png&w=120&h=120&fit=cover&mask=circle&output=png" width="60" height="60" alt="BiFangKNT" /></a>&nbsp;<a href="https://github.com/amir1376"><img src="https://wsrv.nl/?url=github.com/amir1376.png&w=120&h=120&fit=cover&mask=circle&output=png" width="60" height="60" alt="amir1376" /></a>&nbsp;<a href="https://github.com/Blushyes"><img src="https://wsrv.nl/?url=github.com/Blushyes.png&w=120&h=120&fit=cover&mask=circle&output=png" width="60" height="60" alt="Blushyes" /></a>&nbsp;<a href="https://github.com/emmanuel-ferdman"><img src="https://wsrv.nl/?url=github.com/emmanuel-ferdman.png&w=120&h=120&fit=cover&mask=circle&output=png" width="60" height="60" alt="emmanuel-ferdman" /></a>&nbsp;<a href="https://github.com/Fldicoahkiin"><img src="https://wsrv.nl/?url=github.com/Fldicoahkiin.png&w=120&h=120&fit=cover&mask=circle&output=png" width="60" height="60" alt="Fldicoahkiin" /></a>&nbsp;<a href="https://github.com/mvanhorn"><img src="https://wsrv.nl/?url=github.com/mvanhorn.png&w=120&h=120&fit=cover&mask=circle&output=png" width="60" height="60" alt="mvanhorn" /></a>&nbsp;<a href="https://github.com/swording-k"><img src="https://wsrv.nl/?url=github.com/swording-k.png&w=120&h=120&fit=cover&mask=circle&output=png" width="60" height="60" alt="swording-k" /></a>&nbsp;<a href="https://github.com/YuShenLiu06"><img src="https://wsrv.nl/?url=github.com/YuShenLiu06.png&w=120&h=120&fit=cover&mask=circle&output=png" width="60" height="60" alt="YuShenLiu06" /></a>&nbsp;<a href="https://github.com/sunxiang0918"><img src="https://wsrv.nl/?url=github.com/sunxiang0918.png&w=120&h=120&fit=cover&mask=circle&output=png" width="60" height="60" alt="sunxiang0918" /></a>&nbsp;<a href="https://github.com/Burakceliks"><img src="https://wsrv.nl/?url=github.com/Burakceliks.png&w=120&h=120&fit=cover&mask=circle&output=png" width="60" height="60" alt="Burakceliks" /></a>&nbsp;<!-- contributors -->

## 赞助

<!-- sponsors --><a href="https://github.com/liaokaime"><img src="https://wsrv.nl/?url=github.com/liaokaime.png&w=120&h=120&fit=cover&mask=circle&output=png" width="60" height="60" alt="liaokai" /></a>&nbsp;<a href="https://github.com/jaepil-choi"><img src="https://wsrv.nl/?url=github.com/jaepil-choi.png&w=120&h=120&fit=cover&mask=circle&output=png" width="60" height="60" alt="Jaepil.Choi" /></a>&nbsp;<!-- sponsors -->
