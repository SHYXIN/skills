---
name: set-opengame-gui
description: "把 OpenGame Game UI Database 的远程 MCP server `opengame-gui` 接进 DSH（`https://gui.opengame.io/mcp`，streamable-http，无需 API key）：幂等写入各 profile 的 `cordis.patch.yml`（`@deepseek-ai/dsh-mcp-client` / `id: mcp-opengame-gui` / `serverName: opengame-gui`，写前备份 + `dsh --dump-config` 校验），处理直连超时所需的 DSH 代理（`~/.dsh/.env` 的 HTTPS_PROXY/HTTP_PROXY/NO_PROXY 合并已有键）；含重启生效、工具验收、其他客户端命令与回滚。用户手动调用（/set-opengame-gui）。换新机器接 OpenGame MCP、DSH 里没有 `mcp__opengame-gui__*` 工具、或排查远程 MCP 超时时用；配置好后做游戏 UI 参考检索走 /opengame-gui。"
disable-model-invocation: true
---

# Set OpenGame GUI（把 OpenGame Game UI Database 接进 DSH）

把 OpenGame 的远程 MCP `opengame-gui` 接进 DSH，让 agent 在设计游戏 UI 时能按游戏、屏类型、画风找参考。本技能只管**接入/校验/排障**；日常检索流程与工具用法在 `/opengame-gui` 技能。

- 入口：`https://gui.opengame.io/mcp`（远程 Streamable HTTP，**无需 API key**；只有 `get_my_library` 需要可选 `Authorization: Bearer <token>`）。
- 7 个工具：`list_types`、`search_screens`、`search_sets`、`get_set`、`get_screen`、`get_gameplay_video`、`get_my_library`。
- DSH 配置位置：`~/.dsh/profiles/<profile>/cordis.patch.yml`（profile 互相独立）。
- 配置与 `.env` 只在 dsh 进程启动时读取一次 → 改完**必须重启对应入口**；当前会话不会热加载。

## 核心认知

- DSH 写法是在 patch 末尾追加顶层 `- insert:` 项（不碰已有内容）：

  ```yaml
  # OpenGame Game UI Database MCP (remote streamable-http; no API key)
  - insert:
      - id: mcp-opengame-gui
        name: '@deepseek-ai/dsh-mcp-client'
        config:
          serverName: opengame-gui
          transport: streamable-http
          url: https://gui.opengame.io/mcp
  ```

- `serverName: opengame-gui` 合法（`[A-Za-z0-9_-]{1,32}`），工具名是 `mcp__opengame-gui__search_screens` 等。
- **代理坑（本机实测）**：DSH 的 Node 直连 `gui.opengame.io` 会超时（`UND_ERR_CONNECT_TIMEOUT`，连试 3 次 8 秒都失败）；本机系统代理是 `127.0.0.1:7897`，经代理 `curl` 正常。DSH 不读 Windows 系统代理，只读进程环境变量或 `$DSH_HOME/.env`（由 `dsh-http-proxy` 读取），需要写：

  ```dotenv
  HTTPS_PROXY=http://127.0.0.1:7897
  HTTP_PROXY=http://127.0.0.1:7897
  NO_PROXY=*.deepexi.com,*.deepexios.cn,*.deepexiworks.cn,localhost,127.0.0.1
  ```

  - 端口按本机代理软件实际端口；不支持 SOCKS/PAC。`NO_PROXY` 让内网 LLM 网关直连，避免代理挂了拖垮模型调用。
  - 本机 `C:\Users\WX847\.dsh\.env` 已在 2026-12-22 配好；脚本会保留已有键、只补缺失项并合并 `NO_PROXY`。

## 工作流

### 1. 一键配置

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File <本技能目录>\scripts\configure-mcp.ps1
# 指定 profile：-DshProfiles dsh-tui,web
# 指定代理：  -ProxyUrl http://127.0.0.1:7897   （默认读 Windows 系统代理）
# 不写 .env： -SkipProxy
```

脚本行为（幂等）：检查 `serverName: opengame-gui` 已存在就跳过；否则备份 `cordis.patch.yml.bak-opengame-gui-<时间>` 后追加 insert 块；用 `dsh --profile <p> --dump-config` 校验；按系统代理写/合并 `~/.dsh/.env`（写前备份）。

**完成标准**：输出 `OPENGAME_MCP_CONFIGURED`；`dsh --profile dsh-tui --dump-config | Select-String 'opengame-gui'` 能看到 `mcp-opengame-gui` / `serverName: opengame-gui` / `url: https://gui.opengame.io/mcp`。

### 2. 重启 + 验收

重启 dsh-tui（或 web）后，在新会话里确认工具出现：

- 调 `mcp__opengame-gui__list_types` 应返回 `sets` / `screens` / `categories` 等 JSON（2026-12-22 快照：1574 套、15112 屏、1574 套有视频）。
- 或调 `mcp__opengame-gui__search_screens { "query": "zelda", "type": ["hud"], "limit": 1 }`，应返回 `total_screens: 49`、`total_sets: 26` 左右的结果。
- 本机 2026-12-22 实测重启后 `search_screens` 与 `get_screen`（返回 960px 图片）均正常。

不重启当前会话也能做的网络冒烟（用代理直接打 MCP）：

```powershell
curl.exe -sS --max-time 30 -x http://127.0.0.1:7897 -X POST https://gui.opengame.io/mcp `
  -H 'content-type: application/json' -H 'accept: application/json, text/event-stream' `
  --data '{\"jsonrpc\":\"2.0\",\"id\":1,\"method\":\"tools/list\",\"params\":{}}'
```

看到 `tools` 数组且含 `search_screens` 即远端可达（注意这是网络检查，不代表当前 DSH 已加载配置）。

### 3. 排障

| 现象 | 处理 |
| --- | --- |
| 重启后没有 `mcp__opengame-gui__*` | 确认 `dsh --profile dsh-tui --dump-config` 有 opengame-gui；确认是在写 patch/.env **之后**重启的；查启动日志 `mcp-client(opengame-gui)` 报错 |
| `server is disconnected` / 超时 | 检查 `~/.dsh/.env` 有 HTTPS_PROXY/HTTP_PROXY 且代理端口在听；`curl.exe -x http://127.0.0.1:7897 ...` 能通；代理软件关了就得重新开或换端口后重跑脚本 |
| 只有 `get_my_library` 失败 | 它需要可选 token：在 https://opengame.io/settings/tokens 建带 read scope 的 token，并把 `Authorization: Bearer <token>` 加到该 MCP 的 headers；不要回显 token |
| 改了配置不生效 | DSH 进程只在启动时读 cordis.patch.yml 与 .env；重启对应入口（dsh-tui 重开 / web 重启） |
| 写 .env 后内网模型失败 | 检查 `NO_PROXY` 是否包含内网域名（`*.deepexi.com,*.deepexios.cn,*.deepexiworks.cn,localhost,127.0.0.1`） |

### 4. 回滚

- 恢复 `~/.dsh/profiles/<profile>/cordis.patch.yml.bak-opengame-gui-*`（或只删 `mcp-opengame-gui` 的 `- insert:` 块）。
- 如果不再有其它远程 MCP 需要代理，删掉 `~/.dsh/.env` 里的 `HTTPS_PROXY`/`HTTP_PROXY`/`NO_PROXY` 三行（若还有 ai-powered 等远程 MCP 在用则保留）；恢复 `.env.bak-opengame-gui-*` 亦可。
- 重启 DSH 生效。

## 其它客户端

- **Claude Code**：`claude mcp add --transport http --scope user opengame-gui https://gui.opengame.io/mcp`
- **Codex**：`codex mcp add opengame-gui --url https://gui.opengame.io/mcp`
- **OpenCode**（`~/.config/opencode/opencode.json` 的 `mcp`）：`"opengame-gui": { "type": "remote", "url": "https://gui.opengame.io/mcp", "enabled": true }`
- 这些客户端同样受直连超时影响，需要在各自环境里能走代理；本机只在 DSH 里配置并实测过。

## 边界

- 本技能只负责接入/校验/回滚 OpenGame MCP；设计游戏 UI 时怎么搜、怎么看图、怎么给参考，走 `/opengame-gui`。
- 不需要 Google Sheets/电子表格；不要把 token 写进 skill、日志或提交。

## 官方 skill 检查

上游 `opengamehq/game-ui-database` 无官方 skill；日常检索流程用本仓库的 `opengame-gui` 技能。
