---
name: set-reverse-api
description: "在一台新机器上安装/升级 reverse-api-engineer（rae：驱动浏览器抓网站真实流量 → 模型写成带类型的 API 客户端，支持 Python/TS/Go 等 10 种语言与可选 CLI/MCP；PyPI 包 reverse-api-engineer 0.19.0，MIT）：uv 自动选 Python ≥3.11 安装 CLI → 检查 Node ≥20.19 与 Chrome 146+ → sparse clone 官方仓库把 skills/reverse-api-engineer（含 references/）同步到检测到的 agent 技能目录 → 跑 smoke-reverse-api.ps1（--version + list --json + agent --dry-run --headless）。不默认改配置/模型 key、不装 [manual]/[codex]/[antigravity] extras、不跑真实抓包。用户手动调用（/set-reverse-api）。换新电脑准备网站 API 逆向 CLI、或升级 reverse-api-engineer 时用。"
disable-model-invocation: true
---

# Set Reverse API（新机器备好 reverse-api-engineer）

给新电脑安装 [reverse-api-engineer](https://github.com/kalil0321/reverse-api-engineer)（MIT，PyPI `reverse-api-engineer`）：

把网站变成可调用的 API：CLI 驱动浏览器（agent 模式 Playwright MCP / Chrome DevTools / 你的 Chrome，或 manual 手动操作）抓真实流量，模型读取流量写出**带类型、可直接运行的 API 客户端**（Python / JS / TS / Go / Java / C# / PHP / Ruby / C / PowerShell，可选再生成 `cli.*` 与 `mcp_server.*`）。

## 装什么 / 不装什么

```text
set-reverse-api {
  CLI:   uv tool install reverse-api-engineer（uv 自动解析/下载 Python >= 3.11）
  官方技能: sparse clone kalil0321/reverse-api-engineer 的 skills/reverse-api-engineer
            （SKILL.md + references/）→ ~/.agents/skills 及检测到的 claude / codex / codebuddy /
            workbuddy / opencode / cursor / copilot / gemini 技能目录
  环境检查: Node.js >= 20.19（agent 模式）、Chrome >= 146（headed chrome-mcp / manual）
  验收:   scripts/smoke-reverse-api.ps1（--version + list --json + agent --dry-run --headless）
  不默认做: 改 ~/.reverse-api/config.json、配模型 key/SDK、装 [manual]/[codex]/[antigravity] extras、
            安装 Playwright chromium、跑真实抓包（会开浏览器/花 token）
}
```

## 官方 skill 检查

- 有官方 skill：上游仓库 `skills/reverse-api-engineer/`（`SKILL.md` + `references/setup.md` / `sessions.md` / `troubleshooting.md`），官方安装命令是 `npx skills add kalil0321/reverse-api-engineer`。本技能用 `git sparse-checkout` 只拉该目录，备份后复制到各 agent 技能目录。
- 不安装第三方 skill，也不做领域改写。

## 新机器使用顺序

```text
新电脑 {
  1. /set-reverse-api   ← 本技能（CLI + 官方 skill + 环境/版本冒烟）
  2. 加载 reverse-api-engineer 官方 skill，按它的流程抓包/生成/验证/迭代（真实运行需模型）
}
```

## Step 1：运行安装脚本

```powershell
$SET = "$env:USERPROFILE\.agents\skills\set-reverse-api"
powershell -NoProfile -ExecutionPolicy Bypass -File "$SET\scripts\install-reverse-api.ps1"
# 只装 CLI：-SkipSkill   不跑冒烟：-SkipSmoke   指定 skill 的 git ref：-Ref main
```

前置：`uv`（装 CLI，自动选 Python ≥3.11；本机系统 Python 3.10 也能装）、`git`（同步官方 skill）；Node.js ≥ 20.19 与 Chrome ≥ 146 只检查并告警，缺失不阻塞安装但会影响 agent / headed 运行。模型按其 `sdk` 配置认证：默认 `claude` 可用 Claude Code 登录态或 `ANTHROPIC_API_KEY`；也支持 `codex` / `opencode`（含本地 Ollama）/ `copilot` / `cursor` / `agy` / `antigravity` / `hermes`。

脚本做的事：检查 uv/git → `uv tool install reverse-api-engineer`（已装则 `uv tool upgrade`）并确保 `~/.local/bin` 在 PATH → `--version` → 检查 Node / Chrome 版本（只告警）→ sparse clone 上游 `skills/reverse-api-engineer`，备份旧副本后复制到 `~/.agents\skills\reverse-api-engineer` 及检测到的 agent 目录 → 跑 `smoke-reverse-api.ps1`。

**完成标准**：输出 `REVERSE_API_READY`；smoke 输出 `[ok] REVERSE_API_SMOKE_PASS`；`reverse-api-engineer --version` 输出版本号；官方 skill 在 `~/.agents\skills\reverse-api-engineer\SKILL.md`。

非 Windows（macOS/Linux）手动等价：

```bash
uv tool install reverse-api-engineer
reverse-api-engineer --version
# 同步官方 skill（任选其一）
npx skills add kalil0321/reverse-api-engineer -y --copy -g
# 或 sparse clone：git clone --depth 1 --filter=blob:none --sparse https://github.com/kalil0321/reverse-api-engineer.git /tmp/rae \
#   && git -C /tmp/rae sparse-checkout set skills/reverse-api-engineer \
#   && cp -r /tmp/rae/skills/reverse-api-engineer ~/.agents/skills/
```

## Step 2：手工验证

```powershell
reverse-api-engineer --version      # reverse-api-engineer, version 0.19.0
Get-Content "$env:USERPROFILE\.agents\skills\reverse-api-engineer\SKILL.md" -TotalCount 6
powershell -NoProfile -ExecutionPolicy Bypass -File "$env:USERPROFILE\.agents\skills\set-reverse-api\scripts\smoke-reverse-api.ps1" -RequireSkill
# 完成标准: [ok] REVERSE_API_SMOKE_PASS
reverse-api-engineer agent -p "list top stories" -u "https://news.ycombinator.com/" --dry-run --headless
```

`agent --dry-run` 输出 JSON manifest（`status: ok`、`would_run.agent_provider/sdk/model`、`checks[]`）；缺模型 key 时相应 check 是 `warn` 而不是 error。装完新开一个 agent 会话，`reverse-api-engineer` 才会出现在技能目录缓存里。

## Step 3：用法速查（给 agent）

先加载官方 `reverse-api-engineer` skill，按它的 7 步流程走（查旧捕获 → preflight → 捕获+生成 → 验证 → engineer 迭代 → 交付）：

- **命令**：`reverse-api-engineer`（CLI 入口只有这个长命令；文档里的 `rae` 是简称，不是可执行别名）。
- **三种模式**：`manual`（你自己操作浏览器抓流量）、`agent`（模型自主驱动浏览器，默认）、`engineer <run_id>`（基于已有 HAR 重新生成）。
- **常用**：
  - `reverse-api-engineer list --search "<site>" --json` / `show <run_id> --json`
  - `reverse-api-engineer agent -p "<目标>" -u "<url>" --dry-run --headless`（preflight，不开浏览器）
  - `reverse-api-engineer agent -p "<目标>" -u "<url>" --json-stream > rae-run.ndjson 2> rae-run.log`（后台跑，结束看 result 行；`-o <dir>` 改输出目录）
  - `reverse-api-engineer run <run_id> --ls` / `run <run_id> --file <client> --json -- <args>`
  - `reverse-api-engineer engineer <run_id> -p "<增量要求>" --json`
- **配置**：`~/.reverse-api/config.json`（交互 `/settings` 修改）：`sdk`（默认 `claude`）、`agent_provider`（`chrome-mcp` / `auto` / `agent-browser`）、`output_language`、`output_dir` 等。
- **隔离/成本**：`--max-cost <usd>` 限费（`claude`/`opencode`）；`--isolated` 用本地 Ollama 只发脱敏结构给本地模型，不执行、不保留原始 HAR；`chrome-mcp` 不保存 HAR，不能 `engineer`。
- **安全边界**：只抓你有权访问的站点、遵守 ToS/限流；HAR 可能含 cookie/token，不要贴进聊天、issue 或提交。

## 实测（Windows，2026-12-26，reverse-api-engineer 0.19.0）

- 本机系统 Python 3.10，`uv tool install reverse-api-engineer` 自动选用兼容 Python 安装成功；可执行文件 `~/.local/bin/reverse-api-engineer.exe`（无 `rae` 命令）。
- `reverse-api-engineer --version` → `reverse-api-engineer, version 0.19.0`。
- `reverse-api-engineer agent -p "..." -u "https://news.ycombinator.com/" --dry-run --headless` 退出 0，JSON：`status: ok`、`would_run: {agent_provider: "chrome-mcp", sdk: "claude", model: "claude-sonnet-4-6", headless: true}`；`checks`: prompt/url/agent_provider/node/npx/output_dir = ok，`sdk:claude` = warn（`ANTHROPIC_API_KEY not set`，SDK 可能走配置/登录态）。
- 本机 Node v24.24.0、Chrome 159（≥146）；`--dry-run --headless` 不需要 Chrome 在跑，避免依赖 `chrome://inspect/#remote-debugging`。

## 排障速查

| 症状 | 原因 | 解法 |
| --- | --- | --- |
| `uv not found` / `uv tool install` 失败 | 未装 uv 或网络 | 装 uv（https://docs.astral.sh/uv/）；重跑脚本；`uv tool install reverse-api-engineer --verbose` 看原因 |
| `reverse-api-engineer` 找不到 | `~/.local/bin` 不在 PATH | 新开终端；脚本已尝试加入用户 PATH |
| `node` 版本过低 | agent 模式需要 Node ≥ 20.19（npx 启动浏览器 MCP） | 升级 Node 后重跑 |
| headed 运行 `chrome-mcp:auto-connect` error | Chrome 未开 146+ / 未启用 remote debugging | 打开 Chrome 到 `chrome://inspect/#remote-debugging` 启用 auto-connect 并接受连接提示；公开站点或无人值守加 `--headless`；或改 `agent_provider` 为 `auto`（Playwright MCP，录 HAR） |
| `sdk:claude` 是 warn / 运行报模型认证 | 默认 SDK 是 Claude，缺 API key 且没有 Claude Code 登录态 | 登录 Claude Code 或设 `ANTHROPIC_API_KEY`；或在 `/settings` 把 `sdk` 改成 `opencode`/`codex` 等；本地隔离用 `--isolated` + Ollama |
| 官方 skill 同步失败 | GitHub 直连/代理不通或 git 缺失 | 重跑脚本；或手动 `npx skills add kalil0321/reverse-api-engineer -y --copy -g`；或 `-SkipSkill` 先装 CLI |
| 真实 `agent` 运行很久 / 超时 | 抓包+生成需要数分钟，且需要 Chrome 连接提示 | 用 `--json-stream` 后台运行（`> rae-run.ndjson 2> rae-run.log &`），看末尾 `result` 事件；不要并发跑同站点 |
| `engineer` 报 misuse | `chrome-mcp` 不保存 HAR | 改用 `auto` / `agent-browser` 或 manual 抓一次，再 `engineer`；或重跑 `agent` |
| `--dry-run` 仍提示 `output_dir` / 生成 `~/.reverse-api/runs` | dry-run 只校验不抓包，但会准备运行目录 | 正常；未产生 HAR/客户端 |

## 回滚 / 卸载

```powershell
uv tool uninstall reverse-api-engineer
# 删官方 skill 副本（按需，各 agent 目录）
Remove-Item "$env:USERPROFILE\.agents\skills\reverse-api-engineer" -Recurse -Force
Remove-Item "$env:USERPROFILE\.claude\skills\reverse-api-engineer" -Recurse -Force
# 可选：清配置与历史捕获（注意 runs/HAR 可能含 cookie/token）
Remove-Item "$env:USERPROFILE\.reverse-api" -Recurse -Force
```

- 备份的旧 skill 在 `%TEMP%\reverse-api-skill-backup-<stamp>\`。
- 若脚本往用户 PATH 追加过 `~/.local/bin`，按需移除。

## 来源与实测

- 仓库：https://github.com/kalil0321/reverse-api-engineer （MIT；PyPI `reverse-api-engineer` 0.19.0，要求 Python ≥3.11）
- 官方 skill：仓库 `skills/reverse-api-engineer/SKILL.md`（+ `references/setup.md` / `sessions.md` / `troubleshooting.md`）
- 本机实测 2026-12-26：uv tool install 成功；`--version` 0.19.0；Node v24.24.0；Chrome 159.0.8154.113；`agent --dry-run --headless` 退出 0、`status=ok`、`sdk:claude` warn。
