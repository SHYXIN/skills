---
name: set-sheet
description: "在本机安装/更新 Sheet（DeepanshuMishraa/sheet：Rust 原生、本地优先的无限画布 UI 设计桌面端，Windows x64 预编译包 Sheet-windows-x64.zip，解压到 %LOCALAPPDATA%/Programs/Sheet + 开始菜单快捷方式，SHA-256 校验）并接入 MCP：DSH dsh-tui（stdio 调 sheet-mcp.exe --stdio）、Claude Code / Codex / OpenCode（HTTP http://127.0.0.1:4100/mcp）；安装 Sheet 官方设计指南技能 sheet-design-guide；用 smoke_mcp.mjs 做 HTTP + stdio 冒烟（initialize / tools/list / 可选 createDesign + writeHtml + 读回）；含目录/数据路径、端口冲突、GitHub API 限流与 CDN 被重置、DSH 配置校验、回滚说明。用户手动调用（/set-sheet）。换新机器装 Sheet、更新版本、接 Sheet MCP、agent 里没有 mcp__sheet__* 工具、或要装官方 sheet-design-guide 时用；日常在 Sheet 里设计走 sheet-design-guide，不做电子表格。"
disable-model-invocation: true
---

# Set Sheet（安装 Sheet 桌面端 + 接入 MCP 各 agent）

把 [DeepanshuMishraa/sheet](https://github.com/DeepanshuMishraa/sheet)（MIT）装到本机并接进 coding agent。Sheet 是 Rust 原生本地优先的设计桌面端，内置 loopback MCP（`http://127.0.0.1:4100/mcp`，70 个工具）；另带官方设计指南技能 `sheet-design-guide`。

- 实测基线：Windows x64 + Sheet `v1.0.2`（2026-12-22）。
- 安装目录：`%LOCALAPPDATA%\Programs\Sheet`（`Sheet.exe` + `sheet-mcp.exe` + 许可证）。
- 用户数据：`%APPDATA%\Sheet`（`sheet.db`、`assets\`、`settings.json`、`handoff.key`）。备份时 `sheet.db` 和 `assets\` 要一起备；应用运行时不要直接写 `sheet.db`。
- 本技能自带脚本（均在 `scripts\` 下）：
  - `install-sheet.ps1` — 拉最新/指定 release、SHA-256 校验、解压安装、开始菜单快捷方式、旧版备份。
  - `configure-mcp.ps1` — 幂等写入 Claude Code / Codex / OpenCode / DSH 的 MCP 配置，写前备份。
  - `install-design-guide.ps1` — 稀疏拉取上游 `skills/sheet-design-guide` 并复制到本机技能目录。
  - `smoke_mcp.mjs` — HTTP + stdio 冒烟（默认只读；`--create-design` 才建测试设计并写读回）。

## 核心认知

- `Sheet.exe` 打开桌面窗口时自动在 `127.0.0.1:4100` 起 MCP；窗口关掉后可用随包 `sheet-mcp.exe --stdio` 让客户端拉起的进程继续读写同一个 SQLite。
- 支持的客户端与官方配置格式：

| 客户端 | 配置位置 | 传输 |
| --- | --- | --- |
| Claude Code | `~/.claude.json` 顶层 `mcpServers.sheet` | HTTP `http://127.0.0.1:4100/mcp` |
| Codex | `~/.codex/config.toml` 的 `[mcp_servers.sheet]` | HTTP `url = "http://127.0.0.1:4100/mcp"` |
| OpenCode | `~/.config/opencode/opencode.json` 的 `mcp.sheet` | `{"type":"remote","url":...,"enabled":true}` |
| DSH（`dsh-tui` profile） | `~/.dsh/profiles/dsh-tui/cordis.patch.yml` 的 `mcp-sheet` | stdio：`sheet-mcp.exe --stdio` |

- Sheet 设置界面 **Settings → Agents** 原生支持 8 个客户端（Claude Code、Codex、Cursor、VS Code、GitHub Copilot、OpenCode、Antigravity、Pi），不支持 DSH；Cursor/Antigravity/Pi 等可直接用 Sheet UI 的 Connect / Install skill。
- MCP 连接与官方设计技能是两件事：只配 MCP 不会自动装 `sheet-design-guide`；后者指导 agent 在 Sheet 里做设计、截图验收与草稿评审。
- `claude mcp get sheet` 在 Sheet 没启动时会报 `ECONNREFUSED`，这是预期——先启动 Sheet 或改用 stdio。

## Step 1 — 安装 / 更新

更新前先让用户关闭 Sheet（`Sheet.exe` 运行中无法替换）；确认后再结束残留 `Sheet` 进程。新装直接跑：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File <本技能目录>\scripts\install-sheet.ps1
```

常用参数：

- `-ProxyUrl http://127.0.0.1:<port>`：GitHub release CDN 直连被重置时走代理（本机实测 `7897` 可用）。
- `-ZipPath <zip> -ExpectedSha256 <hash>`：离线/已下载 zip；`-Version v1.0.2` 指定版本；`-NoShortcut` 不建快捷方式；`-CheckOnly` 只查最新版与已装文件。
- GitHub API 匿名限流时脚本会自动用已登录的 `gh api` 兜底；`gh` 也不可用且没给 `-ZipPath` 才失败。

**完成标准**：输出 `SHEET_INSTALLED version=...`，`%LOCALAPPDATA%\Programs\Sheet\Sheet.exe` 与 `sheet-mcp.exe` 存在；旧版已生成 `%TEMP%\sheet-install-backup-<time>`；开始菜单有 `Sheet.lnk`。

## Step 2 — 配置 MCP

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File <本技能目录>\scripts\configure-mcp.ps1
# 指定 DSH profiles（默认只写 dsh-tui）：-DshProfiles dsh-tui,web
# 改端口/地址：-Url http://127.0.0.1:<port>/mcp
```

行为：

- 每个配置文件先备份为 `<文件>.bak-setsheet-<时间>`；可重复运行。
- Claude Code / Codex 通过各自官方 CLI 写入（user/global 作用域）；OpenCode 合并 JSON 的 `mcp.sheet`。
- DSH 只对传入的 profile 追加 `- insert: id: mcp-sheet / @deepseek-ai/dsh-mcp-client / transport: stdio / command: <安装目录>/sheet-mcp.exe / args: ["--stdio"]`；已有 `serverName: sheet` 就跳过。
- 写入后若 `dsh` 在 PATH 中，会跑 `dsh --profile <p> --dump-config` 校验出现 `sheet-mcp`。

**注意**：DSH 只在启动时读配置；当前会话不会凭空多出工具，需重启 DSH 后新会话里才会出现 `mcp__sheet__*` 工具。

**完成标准**：脚本输出 `MCP_CONFIGURED`；Sheet 启动后 `claude mcp get sheet` 显示 `Connected`；Codex `codex mcp get sheet` 显示 `url = http://127.0.0.1:4100/mcp`；DSH `--dump-config` 能看到 `mcp-sheet`。

## Step 3 — 安装官方设计技能

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File <本技能目录>\scripts\install-design-guide.ps1
```

脚本用 `git clone --depth 1 --filter=blob:none --sparse` 拉上游 `skills/sheet-design-guide`，复制到 `~/.agents/skills` 及本机已存在的 `~/.claude/skills`、`~/.codex/skills`、`~/.config/opencode/skills`、`~/.cursor/skills`、`~/.copilot/skills`、`~/.gemini/antigravity/skills`；已有旧副本移到 `%TEMP%\sheet-design-guide-backup-<time>`。也可在 Sheet 的 **Settings → Agents → Install skill** 里装。

**完成标准**：输出 `DESIGN_GUIDE_INSTALLED dirs=N`，目标目录含 `SKILL.md` + `references\`（共 11 个文件）。

## Step 4 — 启动与冒烟验收

启动 `%LOCALAPPDATA%\Programs\Sheet\Sheet.exe`，等 `GET http://127.0.0.1:4100/ready` 返回 `{"ready":true}`（本机约 1 秒；窗口标题为 `Rune Event Target` 属正常）。

```powershell
# 默认只读：HTTP /ready + initialize + tools/list(70) + listDesigns，再测 stdio
node <本技能目录>\scripts\smoke_mcp.mjs

# 完整读写闭环（会新建并保留一个测试设计，删除前先问用户）
node <本技能目录>\scripts\smoke_mcp.mjs --create-design --design-name "Sheet smoke test"
```

`--create-design` 流程：`createDesign` → `writeHtml` → `getWebHTML` 读回校验 → `finishWork`，打印 `smoke_design_id`。**完成标准**：结束出现 `SMOKE_PASS`（同时 `HTTP_SMOKE_PASS` / `STDIO_SMOKE_PASS`）；`--create-design` 时 `writeHtml_applied: true` 且 `readback_contains_text: true`。

## 排障

| 现象 | 处理 |
| --- | --- |
| `Invoke-RestMethod` 403 rate limit | 脚本自动走 `gh api`；仍失败先 `gh auth login`，或 `-ZipPath` + `-ExpectedSha256` |
| GitHub CDN `Connection was reset` | 加 `-ProxyUrl http://127.0.0.1:7897`（按本机代理端口）或手动下载 zip 后 `-ZipPath` |
| 更新时文件被占用 | 关闭 Sheet 窗口；仍残留则确认后 `Stop-Process -Name Sheet -Force` 再跑安装 |
| 端口 4100 被占 | 启动前设 `SHEET_MCP_ADDR=127.0.0.1:<新端口>`，再用 `configure-mcp.ps1 -Url http://127.0.0.1:<新端口>/mcp` 并重启各客户端 |
| DSH 里没有 `mcp__sheet__*` | 重启 DSH（配置只读一次）；`dsh --profile dsh-tui --dump-config` 查 `mcp-sheet`/`sheet-mcp`；确认 `sheet-mcp.exe` 在安装目录 |
| Claude 报 `ECONNREFUSED` | Sheet 没在运行或端口被改；启动 Sheet 后重查，或让该客户端改走 stdio |
| `sheet-mcp.exe` 缺失/版本不匹配 | 重跑 `install-sheet.ps1` 更新；更新后重启旧的独立 `sheet-mcp.exe` 进程 |
| 启动崩溃/异常 | 看 `%APPDATA%\Sheet\crash.log`；`stderr` 的 GPU 选择信息属正常 |

macOS / Linux（**未在本技能实测**）：macOS 用 `brew install --cask deepanshumishraa/tap/sheet` 或 release DMG；Linux 用 `Sheet-linux-x64.tar.gz` 解压后跑 `./Sheet/install-desktop.sh`。不要直接照搬本技能的 Windows 脚本与路径。

## 回滚 / 卸载

- MCP 配置：用各配置旁的 `.bak-setsheet-<时间>` 覆盖回去；或 `claude mcp remove sheet -s user`、`codex mcp remove sheet`、删 OpenCode `mcp.sheet`、删 DSH patch 里的 `mcp-sheet` 块。
- 应用：删 `%LOCALAPPDATA%\Programs\Sheet` 和 `%APPDATA%\Microsoft\Windows\Start Menu\Programs\Sheet.lnk`；旧版安装备份在 `%TEMP%\sheet-install-backup-*`。
- 用户数据 `%APPDATA%\Sheet` 默认保留；要删之前先备份 `sheet.db` + `assets\` 并征得用户同意。

## 边界

- 在 Sheet 里做设计/改稿/验收/导出走 `sheet-design-guide`；本技能只管安装、接入、校验、升级和回滚。
- 不适用于 Google Sheets / 电子表格；不要直接把 Token/密钥写进 skill 或日志。
