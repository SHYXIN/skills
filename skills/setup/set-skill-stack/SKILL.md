---
name: set-skill-stack
description: "技能栈的目录与按需安装器：维护推荐技能栈的全景目录表（基线常驻 + 按需真装两级），提供按需安装流程（cn-skills add 对应条目 + 串联配套 setup 技能 + 验证）与对账流程（读表对照本机各 agent 技能目录，报缺失基线/未登记多装）。Use when 用户说想用某个还没装的技能、装 X 技能、技能栈缺什么/多了什么、对账技能目录、新机器补装技能栈，或问某个推荐技能怎么装、为什么默认没装。仓库内技能登记同步走 /skill-curator；DSH 模型层走 /set-dsh-models。"
---

# Set Skill Stack（技能栈目录 + 按需真装）

管「这台机器上技能栈装了什么、还缺什么、按需怎么补」。不管仓库内技能的登记同步（/skill-curator）、单个技能的内容修订（/skill-iterate）。

## 两级分级

- **基线**：一键脚本（install.sh / install-cn.sh）默认安装。判据两条：**零依赖**（装完不需要再补运行时、包管理器依赖或外部凭据）**且跨场景可用**（不绑单一对象或单一业务场景），装上不碍事。
- **按需**：默认不装；用到时按目录表真装。装完还要配套动作（装 hub、pip extra、配凭据、起 MCP 本体）的一律归这档；单场景工具（如 asd-ste100 只管英文文本改写）即便零依赖也留在这档。

## 目录表

### 基线（一键脚本照装）

| 件 | 来源 | 说明 |
| --- | --- | --- |
| SHYXIN/skills 本体 | 本仓库（国内走 Gitee 镜像） | 所有自研技能随包，含本技能 |
| pstack 整包 | 国内 `https://gitee.com/theshyxin/pstack`（自洽 agent 版）/ 国外 `backnotprop/pstack` | poteto-mode 路由 + playbook/principle；国内版 tdd/teach 已改名 tdd-pstack/teach-pstack、默认通用 agent |
| mattpocock/skills | `mattpocock/skills` | 与 pstack 并存；国外上游 pstack 仍用原名 tdd/teach，需排在 pstack 之后装（国内自洽版无此顺序要求） |
| opencli CLI + 全部 opencli 技能 | npm `@jackwener/opencli` + `jackwener/opencli` | 操控日常 Chrome；Chrome 扩展须手动装，装完 `opencli doctor`，细节见 /setup-opencli |
| anysearch | `anysearch-ai/anysearch-skill` | 实时搜索引擎 |
| last30days | `mvanhorn/last30days-skill` | 话题深挖；装完必跑 /setup-last30days（引擎要 Python 3.12+） |
| icm-architect | `RinDig/icm-architect` | 文件夹结构即 agent 架构：搭 ICM 工作区或重构已有目录；零依赖，直连 GitHub（无 Gitee 镜像） |
| frontend-design | `anthropics/skills --skill frontend-design` | 设计品味 skill：生成 UI 前定主题/受众、字体、排版、token（4–6 命名色 + 布局草图），点出五类用滥的 AI 风格；零依赖，直连 GitHub（无 Gitee 镜像） |
| antislop | `smartworldarafath/REA_Skill --skill antislop` | 防模板化 UI 的硬性规则（硬门槛/目的门/质量锁 + 交付 pass/fail 报告），写 UI 前加载；零依赖（验证时需 agent 能跑起应用），直连 GitHub（无 Gitee 镜像） |
| visual-verdict | `Yeachan-Heo/oh-my-claudecode --skill visual-verdict` | 截图 vs 参考图的结构化视觉 QA 判定（严格 JSON，90+ 阈值）；零依赖，直连 GitHub（无 Gitee 镜像） |
| dsh-doc + dsh-tui-guide | `github:deepseek-ai/deepseek-harness --skill dsh-doc`、`github:ccch1mneyyy/dsh-TUI --skill dsh-tui-guide` | 需 cn-skills-cli ≥ 0.1.22（稀疏拉取） |
| dp-* 公司技能 | `deepexi/skills/wangxin` | 仅国内脚本；内网权限，失败跳过不阻塞 |
| show-me | `humanlayer/skills --skill show-me` | 仅国外脚本；仓库另有自有 show-me-wx |

### 按需（默认不装，用到再装）

| 技能 | 装法 | 用途 | 装完动作 | 验证 |
| --- | --- | --- | --- | --- |
| CLI-Anything meta-skill | `cn-skills add HKUDS/CLI-Anything --skill cli-hub-meta-skill --copy --yes --global --agent <agents>` | agent 自主发现/安装真实软件 CLI | hub 另装：有 uv 走 `uv tool install cli-anything-hub`，否则所选解释器 `pip install cli-anything-hub` → 跑 /setup-cli-hub | `cli-hub list` 出目录 |
| book-to-skill | `cn-skills add virgiliojr94/book-to-skill --copy --yes --global --agent <agents>` | 书/文档蒸馏成结构化技能 | PDF/EPUB/DOCX 转换时按需 `pip install "book-to-skill[pdf]"`（纯 Markdown 免依赖） | 拣一节试转 |
| rea | `cn-skills add morluto/rea --copy --yes --global --agent <agents>` | 全栈逆向的技能说明书（轻量无依赖） | 要真逆向时另装 MCP 本体 `npx rea-agents setup`（重型件） | SKILL.md 可加载 |
| agent-reach | 运行 `/set-agent-reach`（官方安装：`uv tool install https://github.com/Panniantong/Agent-Reach/releases/latest/download/agent-reach.zip` → `agent-reach setup`；**不要从 PyPI 安装同名包**） | 平台级只读互联网访问：B站/YouTube 字幕、V2EX/GitHub、小红书/Reddit/Twitter、雪球、招聘、小宇宙等 14 渠道；官方云端另提供 60+ 源 | 需 uv；部分渠道要用户本人登录，转录等要 Groq/OpenAI Key；`setup` 会安装官方 agent skill，其他 agent 目录可用 `agent-reach skill link <dir>` 补齐 | `agent-reach version` 输出 JSON 且 `ok=true`；`agent-reach channels` 正常；`agent-reach doctor --text` 正常；`~/.agents/skills/agent-reach/SKILL.md` 存在 |
| asd-ste100 | `cn-skills add danyuchn/asd-ste100-skill --copy --yes --global --agent <agents>` | 受控英语改写给 agent 消费的英文文本，防误读 | 无 | 装入即用 |
| Impeccable | 运行 `/set-impeccable`（`npx impeccable install --yes --global --no-hooks` → 补 codebuddy/workbuddy/opencode 三个全局目录） | 设计总监级全流程：shape/init 先定设计 brief，critique/audit/polish/animate/设计系统 DESIGN.md（体量大、带 Node 脚本） | 默认不装 hook（Windows 未验证）；官方 CLI 只自动装 .claude/.agents/.github，其余按 set 技能补齐 | `~/.agents/skills/impeccable/SKILL.md` 存在；技能列表出现 `impeccable` |
| UI craft | `cn-skills add educlopez/ui-craft --skill ui-craft --copy --yes --global --agent <agents>` | Web UI 工程设计规范：反 slop、Discovery、`.ui-craft/` 设计记忆、tokens/状态/表单/门禁 | 无 | 装入即用 |
| Design taste frontend | `cn-skills add Leonxlnx/taste-skill --skill design-taste-frontend --copy --yes --global --agent <agents>` | 落地页/作品集/改版专用：Design Read + 三旋钮 + 官方设计系统选型 | 无（上游 scripts 部分需 Node 22+） | 装入即用 |
| UI UX Pro Max | `npm install -g ui-ux-pro-max-cli` → `uipro init --ai all --global`（或 `--ai universal --global` / 按 agent 逐个 `--ai claude|codebuddy|codex|opencode --global`） | 设计智能库：80 风格 / 194 配色 / 74 字体搭配 / 25 图表 / 23 技术栈 + 本地设计系统生成器；MIT；按需的设计增强（与 frontend-design / antislop / visual-verdict / Impeccable / UI craft 互补，默认不装） | Python 3.x（搜索脚本仅标准库，无网络/API Key）；给项目目录安装用 `uipro init --ai <agent>`（去掉 `--global`）；上游未覆盖的 agent 用新版 `cn-skills sync <skill...> --agent <agent> --yes` 从 `~/.agents/skills` 补齐（不联网、不改 lock） | `uipro --version`；`~/.agents/skills/ui-ux-pro-max/SKILL.md` 存在；`python3 <skill>/scripts/search.py "dashboard" --domain style` 有结果 |
| Gemini DemoLab（deep-research / gemini-frontend-design / nano-banana-parallax / research-visuals） | `cn-skills add google-gemini/demolab --skill deep-research,gemini-frontend-design,nano-banana-parallax,research-visuals --copy --yes --global --agent <agents>`（或官方 `npx skills add google-gemini/demolab --skill <name>`） | Google Gemini 团队的 4 个创作/前端/研究视觉 skill（Apache-2.0）：多 agent 深度调研、前端设计、滚动视差 4K 故事站、研究配图；与 frontend-design / antislop / research-wx / visualise 有部分重叠，按 skill 挑着装 | 纯指令类无需动作；`nano-banana-parallax` 需在 skill 的 `scripts/` 下 `npm install && npx playwright install chromium`；`nano-banana-parallax` / `research-visuals` 的图像生成需 `GEMINI_API_KEY`（Nano Banana 3） | `~/.agents/skills/<name>/SKILL.md` 存在 |
| Orca CLI + computer use + orchestration | 运行 `/set-orca`（缺 Orca 客户端时先按技能下载安装官方客户端；装好后执行 `orca skills install --skill orca-cli --skill orca-computer-use --skill orchestration`） | 桌面 GUI 自动化（accessibility tree）+ Orca 多 worker 编排 | 需 Orca 客户端；只装这 3 个，勿用 `--all` | `orca skills install ... --dry-run` 显示 keep；`~/.agents/skills/{orca-cli,orca-computer-use,orchestration}/SKILL.md` 存在 |
| 跨端 App 官方指南包（Android / Flutter / Expo / .NET / Windows / Web） | 运行 `/set-app-guidance`（按项目栈装对应官方包：`android/skills`、`flutter/agent-plugins`、`expo/skills`、`dotnet/skills`、`microsoft/win-dev-skills`、`modern-web-guidance`） | 移动 / 桌面 App 开发的官方最佳实践；模型自动路由见随包 `app-guidance-usage` | 只装当前项目栈，项目级优先；Apple / Tauri 无官方包，不默认装社区包 | 对应 agent 的 skills 列表出现目标包 |
| Agent Sprite Forge（2D 游戏美术） | 运行 `/set-app-sprite-forge`（clone `0x0funky/agent-sprite-forge` → pip 依赖 → `install_skills.py --apply --host agents`，装 5 个 skill） | 游戏角色 / 动作 / 地图 / 特效 / 可玩场景美术；模型自动路由见 `app-sprite-forge-usage` | 重型按需包：Python 3.10+、numpy/Pillow/scipy，视频要 ffmpeg 5.1+；生图/生视频会走 API（计费）或已登录的本地 CLI | 5 个 `~/.agents/skills/{generate2dsprite,video2dsprite,generate2dmap,generate2dmedia,codeart2d}/SKILL.md` 存在；`install_skills.py --check --host agents` 无 drift |
| Horizon（AI 新闻雷达） | 运行 `/set-horizon`（clone `Thysrael/Horizon` → `uv sync` → 装官方 `horizon` skill → 写最小 `data/config.json`） | 自托管个人新闻雷达：多源抓取、profile 打分/去重、中英文每日简报与投递 | Python 3.11.5+（uv 可管）；要 LLM API（本机 DTH_API_KEY + tokenhub OpenAI 兼容可跑）；不默认配邮件/微信/webhook/定时 | 官方 `horizon` skill 在列表里；`uv run horizon --help` 有输出；`data/summaries/horizon-*-zh.md` 生成 |

## 按需真装流程

1. 从目录表找到条目，按「装法」列执行（`<agents>` 用逗号分隔的 agent 列表）
2. 有「装完动作」列的，装完技能接着做（setup 技能 / 运行时本体）
3. 按「验证」列验收，通过才算装完
4. 多个技能用单个 `--skill` 后接多个名称；不要重复写多个 `--skill`（cn-skills 后者覆盖前者，静默丢弃）

## 对账流程

1. 列本机各 agent 技能目录的实际安装（`~/.agents/skills`、`~/.codebuddy/skills`、`~/.claude/skills` 等）
2. 对照目录表：基线缺了 → 按表补装；表外多装的 → 列出来问用户是登记进目录表还是卸载；仓库里已删除的随包技能直接卸载，不进目录表
3. `skills-lock.json` 只覆盖 cn-skills 装的部分，npx skills / 手工装的不在内——对账以本表为准，lock 作交叉参考

## 安装面同步纪律

本表是技能栈的运行时唯一真源。README 安装段、install.sh、install-cn.sh 是它的派生面：改基线/按需构成时，表 + 两个脚本 + README 安装段一起动，或交 /skill-curator 对账，不许只改一处。
