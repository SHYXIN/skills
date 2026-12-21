---
name: set-mcpso
description: "在终端里搜 MCP 服务器并装进 DSH（DeepSeek Harness）的 profile：数据源是官方 MCP Registry 的 GET https://registry.modelcontextprotocol.io/v0/servers?search=<kw>&version=latest（mcp.so 只是社区目录站，没有官方 CLI 也没有公开 API，站内 /cli 是它收录的 CLI 工具列表）。覆盖：scripts/mcp-find.mjs 搜候选并生成 @deepseek-ai/dsh-mcp-client 配置草案（stdio 的 npx/uvx/docker 或 remote 的 streamable-http）、serverName 合法化与冲突检查、写 cordis.patch.yml（备份/追加/回滚）、重启对应 profile 生效与验证。Use when 用户说想装某个 MCP / 找个 MCP server / mcp.so 上看到的 XXX 怎么装 / 给 DSH 加 MCP / 搜一下有哪些 MCP。手动调用（/set-mcpso）。"
disable-model-invocation: true
---

# Set MCP（官方 Registry 搜索 + 装入 DSH）

给 DSH 装一个新的 MCP server：搜 → 选 → 转成 `@deepseek-ai/dsh-mcp-client` 配置 → 写进 profile → 重启验收。只管装和改 DSH 的 MCP 配置；模型路由走 `/set-dsh-models`，DSH 本体安装走 `/set-dsh-tui`。

## 核心认知

- **mcp.so 没有 CLI，也没有公开 API**：它是社区目录站（源码 `github.com/chatmcp/mcpso`），站内 `/cli` 栏目是「收录的 CLI 工具列表」（Bun、wrangler、gh…），`/api` 404，npm 上也没有官方包。真正可编程的数据源是**官方 MCP Registry**。
- **搜索接口**（实测可用）：
  ```
  GET https://registry.modelcontextprotocol.io/v0/servers?search=<kw>&limit=<N>&version=latest
  ```
  `version=latest` 必须带——不带时同一个 server 的旧版本会占满 `limit`（实测 `filesystem` 前两条全是 `isLatest:false` 旧版，过滤后剩 0 条）。返回 `servers[].server.{name,description,version,packages[],remotes[]}`，`_meta["io.modelcontextprotocol.registry/official"]` 里有 `status/isLatest`。
- **DSH 装 MCP 的写法**：`~/.dsh/profiles/<profile>/cordis.patch.yml` 的 `- insert:` 块里加一条 `@deepseek-ai/dsh-mcp-client`。**profile 之间互不相通**（dsh-tui / web / headless / acp 各写各的）。
- **配置只在 dsh 进程启动时加载一次**——改完必须重启对应入口，别改完直接问「怎么没生效」。
- **工具名**：`mcp__<serverName>__<rawName>`。`serverName` 要满足 `[A-Za-z0-9_-]{1,32}`，同一作用域内唯一。
- **stdio 环境清洗**：子进程环境会删掉匹配 `/KEY|PASSWORD|SECRET|TOKEN/i` 的变量名和所有 `DSH_*`，再合并配置里的 `env`；所以带密钥的变量**必须显式写进 `env:`**（值用 `!!js process.env.X`，不写明文）。
- **支持的 transport 只有两种**：`stdio`（command/args/env/cwd）与 `streamable-http`（url/headers）。registry 里 `sse` 类型的 remote 不能直接填。

## 工作流

### 0. 确认在改哪个 profile

先看当前活着的 dsh 进程用的 `--profile`，或直接问用户：

```powershell
Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'dsh' } | Select-Object ProcessId,CommandLine
```

没线索时默认 `dsh-tui`，但要跟用户确认。

### 1. 搜候选

```powershell
node <skill目录>\scripts\mcp-find.mjs search "<关键词>" --limit 5
```

脚本自动过滤到 latest/active，逐条输出：描述、仓库、安装方式、必填/密钥 env，以及**可直接用的 DSH yaml**（缩进已按 `- insert:` 下的 item 对齐）。要原始 JSON 加 `--json`；要连同旧版本一起看加 `--all`。

### 2. 选条目

- 优先 `packages`（npm / pypi / oci）或能直连的 `remotes`（streamable-http）。
- remote URL 带 `{region}`、`{workspaceId}` 之类占位符的，必须先替换成真实值才能用。
- `packageArguments` 需要值的参数若脚本没代进去，让用户确认值。
- 既没有 packages 也没有 remotes 的条目直接跳过。

### 3. 落配置

写前备份：

```powershell
$f="$env:USERPROFILE\.dsh\profiles\<profile>\cordis.patch.yml"
Copy-Item $f "$f.bak-$(Get-Date -Format yyyyMMdd-HHmmss)"
```

stdio 形态（**放进已有 `- insert:` 的 item 列表里，缩进对齐现有项**；没有 `- insert:` 块就在文件末尾新建一个顶层 `- insert:`）：

```yaml
- insert:
    - id: mcp-<serverName>
      name: '@deepseek-ai/dsh-mcp-client'
      config:
        serverName: <serverName>
        transport: stdio
        command: npx
        args: ['-y', '<package>']
        env:
          GITHUB_TOKEN: !!js process.env.GITHUB_TOKEN
        cwd: !!js process.cwd()
```

streamable-http 形态：

```yaml
- insert:
    - id: mcp-<serverName>
      name: '@deepseek-ai/dsh-mcp-client'
      config:
        serverName: <serverName>
        transport: streamable-http
        url: https://.../mcp
```

需要鉴权头时（值仍走环境变量，不写明文）：

```yaml
        headers:
          Authorization: !!js '`Bearer ${process.env.MCP_TOKEN}`'
```

写前检查：
- `serverName` 不重名：`Select-String -Path "$env:USERPROFILE\.dsh\profiles\*\cordis.patch.yml" -Pattern 'serverName:'`
- 必填/密钥 env 的值：提醒用户先在**启动 dsh 的那个环境**里导出这些变量，否则表达式是 `undefined`；不要把真实密钥写进 yaml
- `!!js` 表达式可用（engram 的 `cwd: !!js process.cwd()` 就是同款）

### 4. 重启 + 验收

- 重启对应入口（dsh-tui 重开；web 重启进程；orca chat 关页重开）
- 验收：新会话里让 agent 调一次该 server 的工具（工具名以 `mcp__<serverName>__` 开头）；或看启动输出有没有该 server 的连接报错
- 初始连接失败时 harness 仍会启动，只是工具不出现、并记一条错误

**不打扰当前会话的验法（用 headless 一次性跑，实测通）**：

```powershell
# 1) 先确认 YAML 被接受、且新条目进了组合后的配置（不启动任何东西）
dsh --profile headless --dump-config | Select-String "serverName"

# 2) 一次性 task：让模型真的调那个工具，输出原样回来
$env:DSH_PERMISSION_MODE = 'danger-full-access'
$env:DTH_API_KEY = [Environment]::GetEnvironmentVariable('DTH_API_KEY','User')   # headless 走 tokenhub 时用；值不要打印
dsh --profile headless --approval-policy never "调用 mcp__<serverName>__<tool> 工具，参数 message='ping-ok'，把返回原样打印"
```

实测样例：`io.github.modelcontextprotocol/server-everything`（npm `@modelcontextprotocol/server-everything`，stdio / npx）写进 headless profile 后，模型成功调用 `mcp__server-everything__echo`，返回 `Echo: ping-ok`；验完用备份恢复即可。

### 5. 回滚

删掉加的 `- id: mcp-<serverName>` 块，或从 `.bak-*` 恢复，重启。

## 实测坑

- **`version=latest` 不带会误判「没结果」**：同一 server 的多版本会挤占 limit，见上。
- **remote 只有 `remotes` 没有 `packages`**（或反过来）：脚本两种都处理，remotes 才会打印 yaml。
- **sse 类型的 remote 不支持**：脚本会标 ⚠，别硬填。
- **Windows 下 `command: npx`**：实测通（2026-12-21，server-everything 在 headless profile 上成功拉起并调通）。底层是 MCP SDK 的 `StdioClientTransport`（cross-spawn），能解析 `.cmd`；若哪天报 ENOENT 再改 `npx.cmd` 或绝对路径。
- **npx 首次拉起要下载包**，慢或离线失败 → 看 stderr / 启动日志。
- **headless profile 缺 `@deepseek-ai/dsh-hooks-claude-code`**：启动会打一条 `1 entry did not activate` 的 warning（全局 patch 里 orca 的 hook 插件），与 MCP 无关，忽略即可。
- **环境清洗**：父进程里名字含 `TOKEN/KEY/SECRET/PASSWORD` 的变量会被剥掉，必须在 `env:` 显式传。

## 目录

- `scripts/mcp-find.mjs` — 搜官方 registry + 生成 yaml 草案（node 18+ 内置 fetch，无依赖）
