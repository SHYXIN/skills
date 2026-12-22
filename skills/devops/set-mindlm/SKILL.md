---
name: set-mindlm
description: "在本机安装/配置 Mindlm MCP（mindlm-mcp：本地 stdio MCP server + CLI，把纯文本 / 网页 URL / PDF 转成 Markdown 大纲并导出单文件离线 HTML 思维导图；4 工具 text_to_mindmap / url_to_mindmap / pdf_to_mindmap / export_mindmap；零 API key 默认 client 模式、CLI 默认 heuristic、设 key 可切 llm 模式；Node ≥ 22.12，npm 包 v0.1.1，MIT）并接入 DSH（dsh-tui / web 的 cordis.patch.yml，stdio 用 node.exe + dist/cli.js serve 绕开 Windows npx .cmd 坑）、Claude Code（user 作用域）、Codex、CodeBuddy，统一 MINDMAP_OUTPUT_DIR 输出目录；含 MCP JSON-RPC 冒烟脚本、CLI 速查、限制与安全、与 set-markmap 的分工（Mindlm 抽大纲，markmap 出深色 100vh 交互 HTML）和回滚。用户手动调用（/set-mindlm）。换新机器装/接 Mindlm MCP、DSH 里没有 mcp__mindlm__* 工具、或想把 PDF/网页/文档一键转思维导图时用。"
disable-model-invocation: true
---

# Set Mindlm（安装 Mindlm MCP + 接入各 agent）

`mindlm-mcp` 是一个本地 stdio MCP server（同时也是 CLI）：**输入文本 / 网页 URL / 本地 PDF → 先出 Markdown 大纲 → 再导出单文件离线 HTML 思维导图**。本 skill 负责装它、接入 DSH / Claude Code / Codex / CodeBuddy、做 MCP 协议冒烟验收和排障。

- 上游：https://github.com/qingchejun/mindlm-io （MIT，v0.1.1）
- 目录收录：https://ai-powered.com/mcp/mindlm-mcp
- 本 skill 自带：`scripts/smoke_mcp.mjs` — 裸 JSON-RPC 冒烟（initialize → tools/list → text_to_mindmap → export_mindmap）
- 输出目录：统一用 `C:\Users\<你>\Documents\mindmaps`（由 `MINDMAP_OUTPUT_DIR` 指定）

## 核心认知

```text
mindlm-mcp {
  身份: 本地 stdio MCP server + CLI（npm 包 mindlm-mcp，Node >= 22.12，零 key 可用）
  启动: npx -y mindlm-mcp serve  或  node <npm-root>/mindlm-mcp/dist/cli.js serve
  4 个 MCP 工具 {
    text_to_mindmap: 文本/Markdown -> 大纲（maxDepth 2-6, maxChildren 3-15, language, export, mode）
    url_to_mindmap : http(s) 网页正文（Readability 去导航；默认拒绝私网/回环）
    pdf_to_mindmap : 本地带文字层 PDF（有书签用书签；pages="1-20"；无 OCR）
    export_mindmap : Markdown 大纲 -> 离线 HTML（offline/toolbar/initialExpandLevel/overwrite…）
  }
  写大纲的三种模式 {
    client   : MCP 默认（没 key）—— 服务端给规则草稿+清洗原文+指令，由你的模型改写大纲再 export
    heuristic: CLI 默认（没 key）—— 纯规则，快、确定、离线
    llm      : 设了 ANTHROPIC_API_KEY / OPENAI_API_KEY 才走，服务端自己调模型
  }
  HTML 导出: 约 338 KB，单文件，内嵌 d3 + markmap + 工具栏；默认白底彩色分支
}

与 /set-markmap 的分工 {
  Mindlm MCP = 原始材料（PDF/网页/长文）-> 大纲（+ 自己的 HTML）
  markmap skill = 已有 Markdown 大纲 -> 深色 100vh 自适应 HTML（build_mindmap.py）
  接力: Mindlm 出 .md 大纲 -> build_mindmap.py 出深色 HTML
}
```

## 前置

- Node.js **≥ 22.12**（本机实测 v24.9.0）
- npm（全局安装用），`~/.npm` 可写
- Windows PowerShell（下面命令以 PowerShell 为例；其它 shell 替换路径即可）
- 不需要任何 API key：无 key 时 MCP 走 `client` 模式、CLI 走 `heuristic` 模式

## Step 1：全局安装 + doctor

```powershell
npm install -g mindlm-mcp@latest

$NODE = (Get-Command node).Source                      # 本机: C:\nvm4w\nodejs\node.exe
$CLI  = Join-Path (npm root -g) 'mindlm-mcp\dist\cli.js'  # 本机: C:\nvm4w\nodejs\node_modules\mindlm-mcp\dist\cli.js
$OUT  = "$env:USERPROFILE\Documents\mindmaps"
New-Item -ItemType Directory -Force -Path $OUT | Out-Null
$env:MINDMAP_OUTPUT_DIR = $OUT

node $CLI --version     # 完成标准: 0.1.1（或更新）
node $CLI doctor        # 完成标准: node ok；llm not configured — zero-key mode；auto mode 行正常
```

为什么用**全局安装 + node 直跑 `dist/cli.js serve`**，而不是在 MCP 配置里写 `npx -y mindlm-mcp serve`：
- Windows 上 MCP 客户端 spawn `npx`（实际是 `npx.cmd`/`.ps1` shim）容易 ENOENT；
- node 路径稳定、启动更快、不依赖每次联网拉包。
（`mindlm-mcp` 的 `.cmd` shim 仍由 npm 装在 PATH，CLI 也可以直接 `mindlm-mcp --help`。）

## Step 2：接入 DSH（dsh-tui / web）

DSH 的 stdio MCP 写在 `~/.dsh/profiles/<profile>/cordis.patch.yml`。**profile 互相独立、进程启动时只读一次**；改完必须重启对应入口。

以当前在用的 `dsh-tui` 和常用的 `web` 为例（先备份、幂等检查）：

```powershell
$f = "$env:USERPROFILE\.dsh\profiles\dsh-tui\cordis.patch.yml"
Select-String -Path $f -Pattern 'serverName:\s*mindlm'   # 已有就跳过
Copy-Item $f "$f.bak-$(Get-Date -Format yyyyMMdd-HHmmss)" -Force
```

在文件末尾追加（路径按 Step 1 的 `$NODE` / `$CLI` 换成实际值，用正斜杠）：

```yaml
# Mindlm MCP：文本/网页/PDF -> Markdown 大纲 + 离线 HTML 思维导图
- insert:
    - id: mcp-mindlm
      name: '@deepseek-ai/dsh-mcp-client'
      config:
        serverName: mindlm
        transport: stdio
        command: C:/nvm4w/nodejs/node.exe
        args: [ C:/nvm4w/nodejs/node_modules/mindlm-mcp/dist/cli.js, serve ]
        env:
          MINDMAP_OUTPUT_DIR: C:/Users/DEEPEXI/Documents/mindmaps
        cwd: !!js process.cwd()
```

`web` profile 同样再写一份。`acp` / `headless` 没有 MCP 就按需加，不要无脑改。

校验（不重启也能验证配置被接受）：

```powershell
dsh --profile dsh-tui --dump-config | Select-String 'mindlm'
# 应看到: - id: mcp-mindlm / serverName: mindlm / .../dist/cli.js
```

**重启 DSH（当前会话不会出现新工具）**。重启后新会话里工具名会是 `mcp__mindlm__text_to_mindmap` 等。

## Step 3：接入 Claude Code（user 作用域）

```powershell
$json = '{"type":"stdio","command":"C:/nvm4w/nodejs/node.exe","args":["C:/nvm4w/nodejs/node_modules/mindlm-mcp/dist/cli.js","serve"],"env":{"MINDMAP_OUTPUT_DIR":"C:/Users/DEEPEXI/Documents/mindmaps"}}'
claude mcp remove mindlm -s user 2>$null   # 已存在时先移除再写，保证 env 正确
claude mcp add-json --scope user mindlm $json
claude mcp get mindlm    # 完成标准: Status: ✔ Connected，Environment 里有 MINDMAP_OUTPUT_DIR
claude mcp list
```

实测坑：PowerShell 里用 `claude mcp add ... -e KEY=... -- node ...` 会因 `-e` 变参吞掉后续参数报 `missing required argument 'commandOrUrl'`；改用上面的 **`add-json`** 一次写全（含 env）最稳。

## Step 4：接入 Codex

```powershell
codex mcp add mindlm --env MINDMAP_OUTPUT_DIR=C:/Users/DEEPEXI/Documents/mindmaps -- C:/nvm4w/nodejs/node.exe C:/nvm4w/nodejs/node_modules/mindlm-mcp/dist/cli.js serve
codex mcp list    # 应看到 mindlm；env 值会被 ***** 掩盖，属正常
```

等价写入 `~/.codex/config.toml`：

```toml
[mcp_servers.mindlm]
command = "C:/nvm4w/nodejs/node.exe"
args = ["C:/nvm4w/nodejs/node_modules/mindlm-mcp/dist/cli.js", "serve"]

[mcp_servers.mindlm.env]
MINDMAP_OUTPUT_DIR = "C:/Users/DEEPEXI/Documents/mindmaps"
```

## Step 5：接入 CodeBuddy（`~/.codebuddy/mcp.json`）

先备份 `~/.codebuddy/mcp.json`，在 `mcpServers` 下加 `mindlm`：

```json
"mindlm": {
  "type": "stdio",
  "command": "C:/nvm4w/nodejs/node.exe",
  "args": ["C:/nvm4w/nodejs/node_modules/mindlm-mcp/dist/cli.js", "serve"],
  "env": { "MINDMAP_OUTPUT_DIR": "C:/Users/DEEPEXI/Documents/mindmaps" }
}
```

改完用任意 JSON 解析器校验一遍（如 `Get-Content ~/.codebuddy/mcp.json -Raw | ConvertFrom-Json`）。没有 CodeBuddy CLI 时这个文件就是最终生效点。

## Step 6：MCP 冒烟验收

```powershell
node "$env:USERPROFILE\.agents\skills\set-mindlm\scripts\smoke_mcp.mjs"
# 可选: node <...>/smoke_mcp.mjs --cli "$CLI" --out "$env:TEMP"
```

脚本做的事：spawn `node <cli> serve` → `initialize` → `notifications/initialized` → `tools/list`（断言 4 个工具齐全）→ `text_to_mindmap`（heuristic）→ `export_mindmap` 写一个临时 HTML 并检查文件存在、>100KB。完成标准：输出 `[ok] smoke passed`，退出码 0。

实测基线（2026-12-22，mindlm-mcp 0.1.1）：`initialize` 返回 `mindlm-mcp 0.1.1`；4 工具 `text_to_mindmap, url_to_mindmap, pdf_to_mindmap, export_mindmap`；导出 345,310 bytes（约 338 KB）离线单文件，无外部 `<script src>` / `<link href>`。

agent 内实测：DSH 重启后工具列表出现 `mcp__mindlm__*`；对一段“本地跑大模型”文本调用 `text_to_mindmap(mode=auto)` 会返回草稿 + sourceText + 指令（client 模式），改写大纲后调 `export_mindmap` 即得导图。导出的 Mindlm HTML 是**白底彩色分支**（与 `/set-markmap` 的深色 100vh 版不同）。

## 日常使用

```powershell
# CLI（不经过 MCP）
node $CLI doctor
node $CLI demo --no-open
node $CLI text notes.md -o notes.html --md          # 文本；- 读 stdin
node $CLI url https://example.com/article -o article.html --open
node $CLI pdf paper.pdf --pages 1-20 -o paper.html
node $CLI export outline.md -o map.html
node $CLI serve                                      # 手工起 MCP server（stdio）

# 在 agent 里
# 「把 C:\path\paper.pdf 转成思维导图」
# 「把 https://example.com/article 转成思维导图」
# 「用 mcp__mindlm__text_to_mindmap 把这段笔记整理成导图」
```

常用参数：`--mode heuristic|llm`、`--depth`、`--max-children`、`--lang`、`--no-offline`、`--no-toolbar`、`--overwrite`、`--env-file`。CLI 默认 `heuristic`（无 key），MCP 默认 `client`（无 key，模型改写大纲）；设了 `ANTHROPIC_API_KEY` / `OPENAI_API_KEY` 才走 `llm` 模式。

## 配置（全部可选）

| 环境变量 | 默认 | 作用 |
| --- | --- | --- |
| `MINDMAP_OUTPUT_DIR` | `./mindmaps` | 导出 HTML 的目录 |
| `ANTHROPIC_API_KEY` / `OPENAI_API_KEY` | — | 设了才启用 `llm` 模式 |
| `OPENAI_BASE_URL` | `https://api.openai.com/v1` | OpenAI 兼容端点 |
| `MINDMAP_LLM_MODEL` | Anthropic 内置默认 | OpenAI 兼容端点时必填 |
| `MINDMAP_LLM_PROVIDER` | 自动推断 | `anthropic` / `openai` |
| `MINDMAP_ALLOW_PRIVATE_HOSTS` | `false` | 允许 `url_to_mindmap` 抓 localhost/私网 |
| `MINDMAP_MAX_INPUT_CHARS` | `200000` | 输入字符上限（超出截断，不分块） |
| `MINDMAP_CLIENT_MAX_CHARS` | `60000` | client 模式回给模型的原文上限 |

## 限制与安全

- **纯 JS 渲染的 SPA**：`url_to_mindmap` 抓不到内容（无 headless 浏览器）→ 复制正文走 `text_to_mindmap`
- **扫描 PDF / 图片**：没有文字层就失败（无 OCR）
- **Word / PPT / Excel / 本地 .html**：不直接支持 → 先转 PDF / Markdown / txt；本地 .html 提取正文或起本地服务并设 `MINDMAP_ALLOW_PRIVATE_HOSTS=true`
- **heuristic 只是草稿**：可能挑错句子 → 用 MCP 的 `client` 模式让模型改写
- 不登录、不处理付费墙；SSRF 防护默认挡回环/私网/云元数据；单次抓取 5MB、15s 超时、最多 5 跳；PDF 50MB / 300 页
- 导出不渲染原始 HTML（防注入），内联 JSON 会转义 `</script>`；无遥测、无托管后端

## 排障速查

| 症状 | 原因 | 解法 |
| --- | --- | --- |
| DSH 重启后仍没有 `mcp__mindlm__*` 工具 | 写错 profile（当前是 `dsh-tui` 不是 web）；YAML 缩进/没重启；stdio 启动失败 | `dsh --profile dsh-tui --dump-config \| Select-String mindlm`；确认 `$DSH_PROFILE`；`node <cli> serve` 手工看 stderr；改完重启 |
| 启动报 npx / spawn ENOENT | 配置里写了 `npx`（Windows .cmd shim） | 改成 `command: node.exe` + `args: [dist/cli.js, serve]`（见 Step 2） |
| Claude Code 报 `missing required argument 'commandOrUrl'` | PowerShell 下 `-e` 变参吞参数 | 用 `claude mcp add-json --scope user mindlm '<json>'`（Step 3） |
| Claude `claude mcp list` 显示 failed | 路径错 / node 版本 < 22.12 | `claude mcp get mindlm` 看完整命令；先 `node <cli> doctor` |
| 导出落点不在 `Documents\mindmaps` | 配置没带 `MINDMAP_OUTPUT_DIR`，用了 cwd 默认 `./mindmaps` | 补 env 后重启/重连；或在工具调用里显式传 `outputPath` |
| 默认 MCP 只回了草稿，没导出 HTML | 无 key 时 MCP 是 `client` 模式，草稿只是中间产物 | 按返回的 instructions 重写大纲，再调 `export_mindmap`；或改 `mode=heuristic` 直接拿最终大纲 |
| `url_to_mindmap` 拒绝 localhost/私网 | SSRF 防护 | 本地页面提取正文走 text；确需抓私网设 `MINDMAP_ALLOW_PRIVATE_HOSTS=true` |
| 想深色 100vh HTML / 底部不被截 | Mindlm 自带导出是白底 markmap | 用 `/set-markmap`：取 Mindlm 的 `.md` 大纲 → `build_mindmap.py` |
| `npx -y mindlm-mcp` 首次很慢 | 每次拉包/缓存 | 全局安装 `npm i -g mindlm-mcp@latest` 后用 node 直跑 |

## 回滚 / 卸载

```powershell
# DSH: 删掉 profiles\dsh-tui / web 的 mcp-mindlm 块（或恢复对应的 cordis.patch.yml.bak-*），重启
# Claude Code:
claude mcp remove mindlm -s user
# Codex: 删除 ~/.codex/config.toml 里的 [mcp_servers.mindlm*] 段（或 codex mcp remove mindlm）
# CodeBuddy: 恢复 ~/.codebuddy/mcp.json.bak-* 或删除 mindlm 键
npm uninstall -g mindlm-mcp
```

导出到 `Documents\mindmaps` 的 HTML 是自包含文件，卸载 MCP 后仍可继续打开。

## 来源与实测

- 仓库：https://github.com/qingchejun/mindlm-io ，npm：`mindlm-mcp@0.1.1`（MIT）
- 收录页：https://ai-powered.com/mcp/mindlm-mcp
- 2026-12-22 本机实测：Node v24.9.0；全局安装 `C:\nvm4w\nodejs\node_modules\mindlm-mcp`；MCP 冒烟通过（`smoke_mcp.mjs`）；DSH `dsh-tui`/`web` `--dump-config` 识别 `mcp-mindlm`；Claude Code `✔ Connected`；Codex `codex mcp list` 可见 `mindlm`；CodeBuddy `mcp.json` 写入成功
- 相关：`/set-markmap`（markmap skill 安装 + Markdown→深色 100vh HTML 生成）
