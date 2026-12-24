---
name: find-capability
description: "任务缺少工具/能力时自动去 ai-powered 与 GitHub 找替代（不局限 CLI：MCP server、Agent Skill、AI Agent、AI 工具、CLI、库/SDK、插件、API/云服务、Prompt 等都可以）：先查本机已装与现有技能，ai-powered MCP 搜 MCP/Skill（并用网站筛选 Platform/Pricing/Runs/Skills 等维度缩小范围），GitHub 搜未被收录的 CLI/库/插件/MCP/Skill（按 star、活跃度与 agent 友好度筛），必要时用 last30days 补最近 30 天 X/社区信号；选型/落地时检查原仓库或工具自带的官方 skill 并一并推荐/接入；给出 2-3 个候选和推荐，经用户确认后按客户端落地安装（skill 走 cn-skills/npx skills，MCP 写配置，CLI/库按 README 官方方式并验证）。当当前 agent 做不了某一步——没有对应 CLI/工具/依赖、没有可用 MCP、没有合适的 skill、需要访问没有 API 的数据、现有工具报错或能力不够，或用户问「有没有 X 的工具/能不能做 Y/有什么替代品」时自动加载。不用于能力已具备的普通编码或改 bug 任务。"
---

# Find Capability（缺工具/能力时自己去找）

## 何时自动触发

- 任务某一步现有能力做不到：缺 CLI/库/依赖、没有对应 MCP、没有可用 skill、需要访问没有 API 的数据、现有工具报错或能力不够
- 用户问「有没有能做 X 的」「有什么工具/skill/MCP/CLI 可以…」「X 的替代品」
- **先确认是真的缺**：先查本机（已装技能目录、`Get-Command`/`which`、已配 MCP、项目依赖）；能用现有能力就直接做，不要为了找而找

不触发：普通写代码、改 bug、重构——能力已具备时。

## 可找的能力类型（不局限 CLI）

任何能补上缺口、加强 agent 能力的东西都可以找；先判断形态，再决定去哪搜：

- **MCP server**：给 agent 提供工具/数据/外部系统的协议服务
- **Agent Skill**：带 SKILL.md 的指令/脚本包
- **CLI**：单二进制、npm、pipx、winget 等可调用命令
- **库 / SDK / 插件**：程序内调用，或 IDE/浏览器扩展
- **AI Agent / AI 工具 / Web 应用**：托管或本地运行的现成产品
- **API / 云服务**：HTTP API、托管模型/服务、外部数据源；注意鉴权、费用、限流与数据边界
- **Prompt 模板**：可复用的提示词/工作流模板

## 数据源

### 1. ai-powered 目录（已接入 MCP）

DSH 的 dsh-tui / web profile 已接 `mcp__ai-powered__*`（`https://ai-powered.com/api/mcp`，streamable-http，无需认证）：

| 工具 | 用途 | 要点 |
|---|---|---|
| `search_directory` | 搜 AI 工具 / Agent / MCP / Skill / Prompt | **用短关键词/任务词**（`figma`、`screenshot`、`anti slop`…）；长句常返回 0 条，换词重试 |
| `get_listing` | 看单个条目详情 | 定价、许可、GitHub 活跃度、健康状态、工具列表、技能触发时机；**推荐前必看** |
| `get_server_status` | 托管 MCP 是否在线 | 最近是否答话 + 状态页；别推已挂的 |
| `get_install_config` | 取安装配置 | 传 slug 或 query；返回对应客户端配置（密钥留占位） |

注意：`get_listing` / `get_server_status` / `get_install_config` 的 **slug 不带 `mcp/`、`skills/` 前缀**（如 `frontend-design`、`slop-patterns`）。

**没有 MCP 工具时回退**：`https://ai-powered.com/search?q=<词>`、`/llms.txt`、`/llms-full.txt`（最热 2000 条）或给 live listing URL 加 `.md` 取纯文本详情，用 PowerShell `Invoke-WebRequest` / web_fetch 抓；本机 DSH 的 Node 直连不稳，已在 `~/.dsh/.env` 配代理（接法见 `/set-ai-powered`）。其他 agent 可先按 `/set-ai-powered` 接上。
- 只找 skill 且想对比 skills.sh 生态：现有 `find-skills`（`npx skills find`）可并用。
- 只找官方 registry 的 MCP：`GET https://registry.modelcontextprotocol.io/v0/servers?search=<kw>&version=latest`。

### 1b. ai-powered 网站筛选（补充检索层）

MCP 的 `search_directory` 只支持 `query / kind / limit`，**没有 platform / pricing / runs / read-only / type / contents / license / works-with / sort 参数**。有硬约束或需要浏览时，用网站筛选（opencli 打开页面勾选，或带 query 参数用 web_fetch 抓）：

| 栏目 | 可用筛选 | 常用入口 |
|---|---|---|
| MCP servers | Runs（Local stdio / Remote HTTP / Remote SSE）、Read-only、Pricing、Platform（CLI / Windows / Linux / macOS / self-hosted / API / Web…）、Top categories | `/mcp`、`/mcp?platform=cli`、`/local-mcp-servers`、`/remote-mcp-servers`、`/read-only-mcp-servers`、`/open-source-mcp-servers`、`/free-mcp-servers` |
| Tools | Pricing、Platform（Web/API/iOS/Android/macOS/Windows/self-hosted/CLI/Chrome extension/Linux/Slack/WhatsApp）、Top categories | `/tools`、`/tools?platform=cli`、`/open-source-ai-tools`、`/free-ai-tools` |
| Agents | Type（Hosted / Open-source / Agent framework / A2A / Grok Bot）、Pricing、Platform、Top categories | `/agents`、`/agents?platform=cli`、`/open-source-ai-agents`、`/ai-agent-frameworks`、`/hosted-ai-agents` |
| Skills | Contents（Has scripts / Instructions only）、License（Has a license / No license found）、Works with（Claude Code / Codex / Cursor / GitHub Copilot / Gemini CLI / Windsurf / Goose）、Top categories | `/skills`、`/claude-code-skills`、`/instruction-only-agent-skills` |

- **排序**：列表页支持 Popular / Newest / Most GitHub stars / Most upvoted（如 `?sort=stars`）。
- **已验证的 URL 参数**：`?platform=cli` 对 `/mcp`、`/tools`、`/agents` 生效（`/skills?platform=cli` 无结果——Skills 用 Works with）；`?pricing=FREEMIUM`、`?sort=stars` 可用，其余值以站点 UI 为准。
- **注意**：`platform=cli` 是“支持 CLI 的平台标签”，不是独立 CLI 目录；GitHub-only CLI（如 OfficeCLI）仍用下一节的 `gh search repos`。
- **常用榜单/文档**：`/categories`、`/best/*`、`/llms-full.txt`；每个 live listing 的 URL 加 `.md` 可取纯文本详情。
- **免费验证工具**：`/free-tools/skill-checker`（装前检查 GitHub skill 能做什么、能碰什么）、`/free-tools/mcp-server-test`、`/free-tools/mcp-config-generator`；客户端配置位置见 `/clients`。
- **限额**：ai-powered MCP server 免费只读，但限 30 calls/min、600/hour、2000/day、每天最多 300 个不同 listing。

### 2. GitHub 开源项目搜索（CLI / 库 / 插件 / MCP / Skill 等）

ai-powered 以 AI 产品/MCP/Skill 为主，**GitHub 上未被收录的 CLI、库、插件、MCP server、skill 等搜不到**；需要从 GitHub 找时用 `gh`：

```bash
gh search repos "<能力词> cli" --limit 20 --sort stars \
  --json fullName,description,stargazersCount,updatedAt,license
```

- 按缺口形态在能力词后加后缀分别搜：`cli`、`library`、`sdk`、`plugin`、`mcp`、`skill`；CLI 搜不到就换形态/换词。
- 从缺口抽 2-4 个能力词（如 `office`、`pdf`、`diagram`、`browser`、`memory`），不写死固定领域；必要时换词重试。
- 排除：归档、长期不更新、无许可证、无可用安装方式、不支持当前平台的仓库；过滤 awesome 列表、教程、文章合集，优先具体工具仓库。
- 排序：先看 agent-first 信号（描述/README 提到 agent、MCP、skill、非交互、JSON 输出、stdin/stdout、单二进制、CLI-friendly），再看 star 与最近活跃度。**agent-first 只是加权，不是硬门槛**。
- 读 README（`gh repo view <owner/repo>` 或抓取）确认安装方式、平台支持与真实用法；库/插件还要看语言/运行时版本、依赖重量、许可证与是否易接入当前项目；不只看 star。
- 没有 `gh`、未登录或搜索受限时：退回 GitHub 网页/API 搜索，或明确说明限制，不要静默跳过。

### 3. X/社区信号（按需，last30days）

当用户要「最近 30 天 / 社区口碑 / 大家怎么看」，或前两类候选不足时，用现有 `last30days` skill 搜近 30 天的 X/社区讨论：

- 按该 skill 自己的 SKILL.md 规则调用，不在本 skill 里复制它的引擎命令；查询词用「能力词 + 形态（cli/mcp/skill/工具等）」。
- 结果只作为候选线索；工具名/链接仍要回 GitHub 或 ai-powered 核实。
- `last30days` 不可用时注明「X/社区信号未查」，继续主流程，不阻塞。

### 4. 原仓库 / 官方内置 skill 检查（选型与落地必做）

找到候选后，别只拿二进制 / MCP / 库：先查原仓库或产品有没有自带 agent skill，有就一并评估、推荐和安装。

- **GitHub 仓库**：`gh api repos/<owner>/<repo>/contents --jq '.[].name'` 看是否有 `skills/`、`skill/`、`.claude/skills/`、`.agents/skills/`、`SKILL.md`；再读 README 里 skill / agent / install 段落。例：OfficeCLI 的 `skills/` 含 base + 10 个专项（仓库目录 `officecli-docx` 对应 CLI 名 `word` 等）。
- **工具自带安装器**：跑 `<tool> skills list` / `<tool> --help` / `<tool> install --help`；例：`officecli skills list`、`officecli skills install <name>`、`officecli load_skill <name>`。
- **MCP / 库 / 插件**：看 README / 包内目录有没有 `skills/`、`SKILL.md`、prompt 模板或 skills 安装命令；部分 MCP 安装配置也附推荐 skill。
- **装前检查**：可用 ai-powered `/free-tools/skill-checker` 看 GitHub skill 能做什么、能碰什么；仍要读 SKILL.md 与其脚本，注意许可证、依赖、副作用。
- **怎么处理**：
  - 有官方 skill → 在候选对比里写「配套官方 skill：<name>」；落地时一并装/注册（工具自带命令优先，否则 `cn-skills` / `npx skills` / 复制到 agent 技能目录）。多个专项默认先问用户装全量还是核心/按需。
  - 没有官方 skill → 明确写「原仓库无官方 skill」，不要静默省略；第三方 skill 仅作备选并标明非官方。
  - 与已装 skill 重叠（如 `officecli` 的 `excel` vs 现有 `xlsx`）→ 先说明冲突/重叠，让用户决定保留哪个，不悄悄双装。

## 工作流

1. **一句话说清缺口**：「缺的是<干什么>的能力」，避免被泛需求带偏。
2. **先查本机**：已装技能（`~/.agents/skills` 等）、`Get-Command`/`which`、已配 MCP（`~/.dsh/profiles/*/cordis.patch.yml`、`components.json` 等）、`package.json` / `pyproject.toml`。
3. **搜**：
   - MCP / Skill / AI 工具 / Agent / Prompt：`mcp__ai-powered__search_directory(query="短词", kind?, limit=8)`；0 条就换词（先名词后任务：`pdf` → `pdf to markdown` → `document extraction`）。
   - 硬约束/浏览：按「ai-powered 网站筛选」用 `/mcp`、`/tools`、`/agents`、`/skills` 的 Platform / Pricing / Runs / Read-only / Type / Contents / License / Works with、排序与榜单缩小范围（这些筛选 MCP 工具没有）。
   - GitHub 未收录的（CLI / 库 / 插件 / MCP / Skill 等）：按「GitHub 开源项目搜索」用 `gh search repos`，按形态加 `cli`/`library`/`sdk`/`plugin`/`mcp`/`skill` 等词；需要最近 30 天社区信号时再跑 `last30days`。
4. **筛**：先按用户硬约束过一遍（平台/系统、免费开源、本地/远程、只读、技能 Works with 等，用「ai-powered 网站筛选」）；再对前 2-4 个候选 `get_listing(slug)` 并/或读 GitHub README；看 Pricing / Licence / Health / 最近提交 / 工具数 / 安装方式 / 风险；托管 MCP 再 `get_server_status(slug)`；优先免费开源、维护活跃、自带安装配置、对 agent 友好；标出付费 / 需 API key / 需账号 / 需交互登录的；同时按「4. 原仓库 / 官方内置 skill 检查」查原仓库/工具是否带官方 skill（有则纳入候选与落地计划，没有就注明）。
5. **给选项（默认先问再装）**：2-3 个候选 + 1 个推荐 + 理由/成本/风险，并标注配套官方 skill（有/无）；问用户选哪个/装哪个、装到哪个 agent（AI 工具/Agent/Prompt 则问要不要试用或落盘）。只有用户已明确说「自己找并装上」才跳过确认，且必须先看 `SKILL.md` / README。
6. **落地**：
   - **agent skill**：
     - 国内：`cn-skills add <owner/repo> --skill <name> --copy --yes --global --agent <agents>`
     - 国外：`npx skills@latest add <owner/repo> --skill <name> -y --copy -g -a <agents>`
     - 装完确认 `~/.agents/skills/<name>/SKILL.md` 存在。
   - **MCP（DSH）**：备份后写 `~/.dsh/profiles/<profile>/cordis.patch.yml`：
     ```yaml
     - insert:
         - id: mcp-<name>
           name: '@deepseek-ai/dsh-mcp-client'
           config:
             serverName: <name>
             transport: streamable-http
             url: <url>
     ```
     stdio 用 `command / args / env / cwd`；`dsh --profile <profile> --dump-config` 校验；提醒重启。含密钥用 `!!js process.env.X`，**不写明文**。
   - **MCP（其它客户端）**：`get_install_config(slug, client)` 原样给用户，或按其格式写入 `.mcp.json` / `~/.claude.json` / `~/.codex/config.toml` 等。
   - **CLI**：按候选 README 的官方方式（单二进制 / 发布页 / `npm i -g` / `pipx install` / `winget install` 等）；默认先给命令并确认，安装后运行 `--help` / `--version` 验证；说明文件落点与卸载方式。
   - **库 / SDK / 插件**：按 README 的包管理器/安装说明（`npm i` / `pip install` / `cargo add` / IDE 扩展等）给出命令并确认；说明版本、依赖、许可证与卸载方式。
   - **官方内置 skill**：原仓库/工具自带 skill 时，和主能力一起装/注册（工具自带安装器如 `officecli skills install <name>` 优先；否则 `cn-skills` / `npx skills` / 复制到 agent 技能目录），装后确认目录；多个专项默认先问装全量还是核心/按需；与已有 skill 重叠时先说明。
   - **AI 工具 / Agent / Prompt / API**：给官网/入口、价格、数据边界、是否需要登录/鉴权；Prompt 给可复制模板或落盘文件；API 给端点、鉴权方式与最小调用示例。
7. **回执**：装了哪个（来源/版本/落点）、官方 skill 装了哪些/没装哪些、没装的候选、怎么撤销（删目录/删块/恢复 `.bak`/卸载命令）、是否要重启。

## 避坑

- 不要默认只找 CLI：先判断缺口形态（MCP / Skill / CLI / 库 / 插件 / Agent / AI 工具 / Prompt），必要时同时比较 2 种形态的候选。
- GitHub 搜索按形态换后缀（`cli` / `library` / `sdk` / `plugin` / `mcp` / `skill`），不要只搜 `cli`。
- `search_directory` 长句空结果 → 换短词重试。
- `get_listing` 的 slug **不要带前缀**。
- ai-powered 条目含自动同步条目、质量参差：`get_listing` 看 star / 最近提交 / 许可 / 定价再推。
- `search_directory` 只有 query/kind/limit；Platform / Pricing / Runs / Read-only / Type / Contents / License / Works with / Sort 要用 ai-powered 网站筛选页，不要因为工具没返回就当作没有。
- `platform=cli` 是“支持 CLI 的平台标签”（MCP 34,021 / Tools 218 / Agents 383），不是独立 CLI 目录；GitHub-only CLI 仍走 `gh search repos`。Skills 的 `platform=cli` 无结果——用 Works with / Contents / License。
- ai-powered MCP server 免费只读，但限 30 calls/min、600/hour、2000/day、每天最多 300 个不同 listing；批量搜索先控制调用或用网站榜单。
- 装前可用 `/free-tools/skill-checker` 看 GitHub skill 能做什么、能碰什么；MCP 配置/客户端位置可查 `/clients` 与 `/free-tools/mcp-config-generator`。
- GitHub 搜索别只看 star：agent-first 信号、最近提交、README 可安装性都要看；过滤 awesome 列表/教程。
- 库/插件引入前看依赖重量、许可证、运行时版本与供应链风险；能用轻量 skill/CLI 解决就别引入重依赖。
- 装能力别漏原仓库/工具自带 skill：先查 `skills/`、`SKILL.md`、`.claude/skills`、`.agents/skills` 和 `<tool> skills list/install`；仓库目录名和 CLI 名可能不同（OfficeCLI `officecli-docx`→`word`）。
- 官方 skill 也可能与现有 skill 重叠/重复（如 OfficeCLI `excel` vs `xlsx`）；默认不要悄悄双装，先说明再让用户选。
- `officecli skills install` 默认只装 base，专项要 `load_skill` 或 `skills install <name>`；别以为安装主工具就自动带上全部 skill（本仓库 `set-officecli` 已按用户偏好默认全装）。
- CLI 安装前先读 README，优先官方推荐方式；装后跑 `--help`/`--version`；不支持的平台明确说。
- X/社区信号只作线索，必须回 GitHub/ai-powered 核实；`last30days` 不可用就注明跳过。
- 别重复装：先查本机已有（`find-skills`、同类 skill、已配 MCP）。
- 第三方 skill 有脚本/指令风险：装前先看 SKILL.md；有副作用（写配置、花钱、要 key）先确认。
- 别和 `find-skills` 打架：skill 域优先 ai-powered（信息更全）；skills.sh 的 `npx skills find` 可补查。
- DSH 改了 `cordis.patch.yml` 只在进程启动时读一次 → 重启对应 profile 才生效。
