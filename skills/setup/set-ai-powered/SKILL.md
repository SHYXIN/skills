---
name: set-ai-powered
description: "把 ai-powered.com（AI 工具 / Agent / MCP / Skill 目录）接进 DSH（DeepSeek Harness）并教 agent 用它找工具：远程 MCP server https://ai-powered.com/api/mcp（streamable-http、无需认证、4 个工具 search_directory / get_listing / get_install_config / get_server_status），写各 profile 的 cordis.patch.yml（幂等检查 / 备份 / dump-config 校验 / 重启生效 / 回滚）；含代理坑实测解法——DSH 的 Node 不读 Windows 系统代理，直连 ai-powered.com 不稳定会报 mcp-client(ai-powered): server is disconnected，需在 $DSH_HOME/.env 写 HTTPS_PROXY/HTTP_PROXY/NO_PROXY（dsh-http-proxy 启动时读取），内网域名走 NO_PROXY；并注明 mcp.so 已弃用。Use when 用户要接/换 ai-powered MCP、在 DSH 里找 AI 工具或 MCP server、问 ai-powered 怎么配、遇到 ai-powered server disconnected。手动调用（/set-ai-powered）。"
disable-model-invocation: true
---

# Set AI-Powered（把 ai-powered.com 目录接进 DSH）

> 查找入口统一用 ai-powered.com（mcp.so 已弃用：无 CLI、无公开 API）。它的远程 MCP server 本机已接入 dsh-tui 与 web。

## 核心认知

- **入口**：ai-powered.com 是 AI 目录（2026-12-21 页面数字：2,278 AI tools / 867 agents / 83,429 MCP servers / 31,468 agent skills），自带远程 MCP：`https://ai-powered.com/api/mcp`，`streamable-http`，**无需认证**。
- **4 个工具**（DSH 里叫 `mcp__ai-powered__*`）：

| 工具 | 干什么 |
| --- | --- |
| `search_directory` | 自然语言问「哪个工具/MCP/skill 能干这事」或要替代品；返回匹配列表（名称/类型/摘要/slug） |
| `get_listing` | 取单个 listing 全量详情：描述、功能、定价、许可、GitHub 活跃度、健康状态、tools；技能还带何时触发、能访问什么。推荐前先看它 |
| `get_install_config` | 传 slug 或关键词，返回对应客户端的安装配置（密钥留占位） |
| `get_server_status` | 托管 MCP 最近有没有应答（别推已经挂的） |

- **DSH 的写法**：`~/.dsh/profiles/<profile>/cordis.patch.yml` 的 `- insert:` 块里加 `@deepseek-ai/dsh-mcp-client`；**profile 互相独立**（dsh-tui / web / headless / acp 各写各的）。
- **配置只在 dsh 进程启动时加载一次** → 改完必须重启对应入口，当前会话看不到。
- **代理坑（实测）**：DSH 是 Node 进程，**不读 Windows 系统代理**（本机 WinINET 是 `127.0.0.1:7897`）。直连 `ai-powered.com`（76.76.21.21）不稳定：`Test-NetConnection ai-powered.com -Port 443` 偶发 False、node fetch 偶发 `UND_ERR_CONNECT_TIMEOUT`，表现是启动报 `mcp-client(ai-powered): server is disconnected`，工具列表里没有 `mcp__ai-powered__*`。
  修法：DSH 自带 `dsh-http-proxy`，启动时读**环境变量或 `$DSH_HOME/.env`**（先 env 后 .env），写 proxy 变量即进程级生效（LLM、web 搜索、HTTP MCP 都走它）：
  ```
  # C:\Users\DEEPEXI\.dsh\.env  （即 $DSH_HOME\.env）
  HTTPS_PROXY=http://127.0.0.1:7897
  HTTP_PROXY=http://127.0.0.1:7897
  NO_PROXY=*.deepexi.com,*.deepexios.cn,localhost,127.0.0.1
  ```
  - 端口按本机代理软件的实际端口改；代理关了或换端口，改它或删掉。
  - `NO_PROXY` 让内网 LLM 网关等直连，避免全量绕代理；loopback 本身自动直连。
  - 不支持 SOCKS / PAC（会报并跳过，该协议保持直连）。

## 工作流

### 0. 确认目标 profile

```powershell
Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'dsh' } | Select-Object ProcessId,CommandLine
```

或直接问用户；多入口就逐个写（本机已写 dsh-tui、web）。

### 1. 幂等检查 + 写入

```powershell
$f = "$env:USERPROFILE\.dsh\profiles\<profile>\cordis.patch.yml"
Select-String -Path $f -Pattern 'serverName: ai-powered'   # 已有就跳过
Copy-Item $f "$f.bak-$(Get-Date -Format yyyyMMdd-HHmmss)"
```

在文件末尾追加（顶层 `- insert:` 项即可，不碰已有内容）：

```yaml
- insert:
    - id: mcp-ai-powered
      name: '@deepseek-ai/dsh-mcp-client'
      config:
        serverName: ai-powered
        transport: streamable-http
        url: https://ai-powered.com/api/mcp
```

`serverName` 合法（`[A-Za-z0-9_-]{1,32}`），工具名会是 `mcp__ai-powered__search_directory` 等。

### 2. 代理（直连不稳时必做）

按「代理坑」写 `$DSH_HOME\.env`（本机 `C:\Users\DEEPEXI\.dsh\.env`），已有就补齐缺的行。

### 3. 校验配置被接受

```powershell
dsh --profile <profile> --dump-config | Select-String 'ai-powered'
```

应看到 `- id: mcp-ai-powered`、`serverName: ai-powered`、`url: https://ai-powered.com/api/mcp`。

### 4. 重启 + 验收

- dsh-tui 重开；web 重启进程；orca chat 关页重开。当前在跑的会话看不到新工具。
- 新会话里工具列表出现 `mcp__ai-powered__*`，或让 agent「用 search_directory 搜 figma」。
- 不打扰当前会话的端到端验法（实测通）：把 insert 块存成临时 patch 文件，然后：
  ```powershell
  $env:DTH_API_KEY = [Environment]::GetEnvironmentVariable('DTH_API_KEY','User')
  $env:DSH_PERMISSION_MODE = 'danger-full-access'
  dsh --profile headless --patch <临时patch.yml> --approval-policy never "调用 mcp__ai-powered__search_directory 工具，query 设为 'figma'，limit 设为 3，列出结果名称和类型"
  ```
  实测（2026-12-21）：只靠 `~/.dsh/.env` 的代理，返回 Figma Skill / Figma MCP 等 3 条；验完删临时 patch。

### 5. 回滚

删 profile 里的 `- id: mcp-ai-powered` 块（或恢复 `.bak-*`），删掉 `~/.dsh/.env` 里对应行，重启。

## 其它客户端

- Claude Code：`claude mcp add --transport http ai-powered https://ai-powered.com/api/mcp`（加 `--scope user` 全局，或 `--scope project` 写 `.mcp.json`）
- `.mcp.json` / Cursor / VS Code 等：
  ```json
  {"mcpServers": {"ai-powered": {"type": "http", "url": "https://ai-powered.com/api/mcp"}}}
  ```
- Claude Desktop / ChatGPT：Connectors 里填同一个 URL（详见 https://ai-powered.com/mcp-server）。

## 已知注意

- `get_install_config` 返回的是 Claude Code / Cursor / Codex 等客户端的配置格式；**DSH 的 cordis.patch.yml 仍需按 `@deepseek-ai/dsh-mcp-client` 模板转换**（serverName / transport / command 或 url）。
- ai-powered 收录量大但含自动同步条目，推荐前用 `get_listing` 看 star / 最近提交 / 许可 / 定价。
- 本机实测的 `dsh-http-proxy` 行为：只认 env 或 `$DSH_HOME/.env`，不读系统代理；SOCKS/PAC 不支持。

## 官方 skill 检查

未发现上游官方 skill（ai-powered.com 只提供远程 MCP）；本技能不安装额外 skill。目录里找工具/技能的流程用本仓库 `find-capability`。
