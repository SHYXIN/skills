---
name: find-capability
description: "任务缺少工具/能力时自动去 ai-powered 目录找替代：当当前 agent 做不了某一步——没有对应 CLI/工具/依赖、没有可用 MCP、没有合适的 skill、需要访问没有 API 的数据、现有工具报错或能力不够，或用户问「有没有 X 的工具/能不能做 Y/有什么替代品」时自动加载。流程：先查本机已装与现有技能，再用 ai-powered 的 MCP 工具（search_directory → get_listing → get_server_status → get_install_config）搜工具/Agent/MCP/Skill 候选，按免费/开源/维护活跃/健康度筛选，给出 2-3 个候选和推荐，经用户确认后按客户端落地安装（skill 走 cn-skills/npx skills，MCP 写 DSH cordis.patch.yml 或用 get_install_config，CLI 走 npm/pipx/winget 等）。不用于能力已具备的普通编码或改 bug 任务。"
---

# Find Capability（缺工具/能力时自己去找）

## 何时自动触发

- 任务某一步现有能力做不到：缺 CLI/库/依赖、没有对应 MCP、没有可用 skill、需要访问没有 API 的数据、现有工具报错或能力不够
- 用户问「有没有能做 X 的」「有什么工具/skill/MCP 可以…」「X 的替代品」
- **先确认是真的缺**：先查本机（已装技能目录、`Get-Command`/`which`、已配 MCP、项目依赖）；能用现有能力就直接做，不要为了找而找

不触发：普通写代码、改 bug、重构——能力已具备时。

## 数据源：ai-powered 目录（已接入 MCP）

DSH 的 dsh-tui / web profile 已接 `mcp__ai-powered__*`（`https://ai-powered.com/api/mcp`，streamable-http，无需认证）：

| 工具 | 用途 | 要点 |
|---|---|---|
| `search_directory` | 搜工具 / Agent / MCP / Skill | **用短关键词/任务词**（`figma`、`screenshot`、`anti slop`…）；长句常返回 0 条，换词重试 |
| `get_listing` | 看单个条目详情 | 定价、许可、GitHub 活跃度、健康状态、工具列表、技能触发时机；**推荐前必看** |
| `get_server_status` | 托管 MCP 是否在线 | 最近是否答话 + 状态页；别推已挂的 |
| `get_install_config` | 取安装配置 | 传 slug 或 query；返回对应客户端配置（密钥留占位） |

注意：`get_listing` / `get_server_status` / `get_install_config` 的 **slug 不带 `mcp/`、`skills/` 前缀**（如 `frontend-design`、`slop-patterns`）。

**没有 MCP 工具时回退**：`https://ai-powered.com/search?q=<词>`（或 `/llms.txt`）用 PowerShell `Invoke-WebRequest` / web_fetch 抓；本机 DSH 的 Node 直连不稳，已在 `~/.dsh/.env` 配代理（接法见 `/set-ai-powered`）。其他 agent 可先按 `/set-ai-powered` 接上。
- 只找 skill 且想对比 skills.sh 生态：现有 `find-skills`（`npx skills find`）可并用。
- 只找官方 registry 的 MCP：`GET https://registry.modelcontextprotocol.io/v0/servers?search=<kw>&version=latest`。

## 工作流

1. **一句话说清缺口**：「缺的是<干什么>的能力」，避免被泛需求带偏。
2. **先查本机**：已装技能（`~/.agents/skills` 等）、`Get-Command`/`which`、已配 MCP（`~/.dsh/profiles/*/cordis.patch.yml`、`components.json` 等）、`package.json` / `pyproject.toml`。
3. **搜**：`mcp__ai-powered__search_directory(query="短词", kind?, limit=8)`；0 条就换词（先名词后任务：`pdf` → `pdf to markdown` → `document extraction`）。
4. **筛**：对前 2-4 个 `get_listing(slug)`；看 Pricing / Licence / Health / 最近提交 / 工具数 / 风险；托管 MCP 再 `get_server_status(slug)`；优先免费开源、维护活跃、自带安装配置；标出付费 / 需 API key / 需账号的。
5. **给选项（默认先问再装）**：2-3 个候选 + 1 个推荐 + 理由/成本/风险；问用户装哪个、装到哪个 agent。只有用户已明确说「自己找并装上」才跳过确认，且必须先看 `SKILL.md` / README。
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
   - **CLI**：`npm i -g` / `pipx install` / `winget install` 等；给出命令并执行（或在用户确认后执行）。
7. **回执**：装了哪个（来源/版本/落点）、没装的候选、怎么撤销（删目录/删块/恢复 `.bak`）、是否要重启。

## 避坑

- `search_directory` 长句空结果 → 换短词重试。
- `get_listing` 的 slug **不要带前缀**。
- ai-powered 条目含自动同步条目、质量参差：`get_listing` 看 star / 最近提交 / 许可 / 定价再推。
- 别重复装：先查本机已有（`find-skills`、同类 skill、已配 MCP）。
- 第三方 skill 有脚本/指令风险：装前先看 SKILL.md；有副作用（写配置、花钱、要 key）先确认。
- 别和 `find-skills` 打架：skill 域优先 ai-powered（信息更全）；skills.sh 的 `npx skills find` 可补查。
- DSH 改了 `cordis.patch.yml` 只在进程启动时读一次 → 重启对应 profile 才生效。
