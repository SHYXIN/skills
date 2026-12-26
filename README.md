# SHYXIN Skills

个人 Claude Code 技能集。

> 国内用户请走「国内安装」（从 Gitee 拉取，免翻墙）；国外用户走「国外安装」（GitHub + npx skills）。

## 国内安装（免翻墙，推荐）

本仓库已镜像到 Gitee（`theshyxin/skills`），配合 [cn-skills-cli](https://github.com/SHYXIN/cn-skills-cli) 可从 Gitee 拉取，**无需翻墙**。仓库主平台是 CNB（`shy-xin/skills`），推送后自动镜像到 GitHub 与 Gitee（流向与密钥见 [MIRROR.md](MIRROR.md)）。`cn-skills-cli` 已内置别名：`SHYXIN/skills` / `mattpocock/skills` 会自动路由到 Gitee 镜像。

> **Windows 用户请直接看「方式一 · 手动命令」**——纯 npm + cn-skills 命令，PowerShell / CMD / Git Bash 通吃，无需 bash。下面的「一键脚本」是 bash 脚本，仅适用于 macOS / Linux / 装了 Git Bash 的 Windows。

**方式一 · 手动命令（推荐，全平台通用）**

在任意终端（PowerShell / CMD / bash）逐条执行：

```bash
# 1) 安装 cn-skills-cli（国内镜像加速；@latest 保证拿到最新 CLI）
npm install -g cn-skills-cli@latest --registry=https://registry.npmmirror.com

# 2) 安装本仓库技能（自动走 Gitee）
cn-skills add SHYXIN/skills --copy --yes --global --agent codebuddy,claude-code,codex,workbuddy,opencode,dsh

# 3) 安装推荐搭配 pstack 整包（Gitee 自洽 agent 版 theshyxin/pstack，用完整 URL；已内置 tdd-pstack/teach-pstack）
cn-skills add https://gitee.com/theshyxin/pstack --copy --yes --global --agent codebuddy,claude-code,codex,workbuddy,opencode,dsh

# 4) 安装推荐搭配 mattpocock/skills（Gitee 镜像；pstack 自洽版已改名，安装顺序不再影响 tdd/teach）
cn-skills add mattpocock/skills --copy --yes --global --agent codebuddy,claude-code,codex,workbuddy,opencode,dsh

# 5) 安装 opencli CLI + 全部 opencli 技能（让 agent 操控日常 Chrome；CLI 已装则跳过 npm 那步）
npm install -g @jackwener/opencli --registry=https://registry.npmmirror.com
cn-skills add jackwener/opencli --copy --yes --global --agent codebuddy,claude-code,codex,workbuddy,opencode,dsh

# 注意：还需手动装 Chrome 扩展（无法静默安装），见下文 opencli 一节
# 装好后 opencli doctor 验证，完整引导见 setup-opencli 技能

# 6) anysearch：实时搜索引擎（通用/垂直域/批量/URL 提取），consensus-tech-research 等调研技能的搜索发现层（无 Gitee 镜像，直连 GitHub，可能慢）
cn-skills add anysearch-ai/anysearch-skill --copy --yes --global --agent codebuddy,claude-code,codex,workbuddy,opencode,dsh

# 7) last30days：话题深挖（过去 30 天 Reddit/X/YouTube/TikTok/HN/Polymarket/GitHub 社区讨论），ai-daily-brief 的深挖搭档（无 Gitee 镜像，直连 GitHub）
# 引擎要求 Python 3.12+，装完运行 /setup-last30days 配解释器与最小配置
cn-skills add mvanhorn/last30days-skill --copy --yes --global --agent codebuddy,claude-code,codex,workbuddy,opencode,dsh

# 8) icm-architect：文件夹结构即 agent 架构（ICM），搭工作区或重构已有目录（无 Gitee 镜像，直连 GitHub，可能慢）
cn-skills add RinDig/icm-architect --copy --yes --global --agent codebuddy,claude-code,codex,workbuddy,opencode,dsh

# 9) frontend-design：Anthropic 设计品味 skill（生成 UI 前定美学方向/字体/排版/token，避开 AI 套话风格；无 Gitee 镜像，直连 GitHub，可能慢）
cn-skills add anthropics/skills --skill frontend-design --copy --yes --global --agent codebuddy,claude-code,codex,workbuddy,opencode,dsh

# 10) antislop：防模板化 UI 的硬性规则 skill（硬门槛/目的门/质量锁 + 交付 pass/fail 报告；无 Gitee 镜像，直连 GitHub，可能慢）
cn-skills add smartworldarafath/REA_Skill --skill antislop --copy --yes --global --agent codebuddy,claude-code,codex,workbuddy,opencode,dsh

# 11) visual-verdict：截图 vs 参考图的结构化视觉 QA 判定（严格 JSON，90+ 阈值；无 Gitee 镜像，直连 GitHub，可能慢）
cn-skills add Yeachan-Heo/oh-my-claudecode --skill visual-verdict --copy --yes --global --agent codebuddy,claude-code,codex,workbuddy,opencode,dsh

# 12) 公司内部 dp-* 技能（DeepWorks 工具链，从公司 GitLab 拉取，需内网权限；装完见 ask-dp 路由器说明）
cn-skills add deepexi/skills/wangxin --copy --yes --global --agent codebuddy,claude-code,codex,workbuddy,opencode,dsh

# 13) dsh-doc：DSH 本体问答（前提：本机装有 DSH）
cn-skills add github:deepseek-ai/deepseek-harness --skill dsh-doc --copy --yes --global --agent codebuddy,claude-code,codex,workbuddy,opencode,dsh

# 14) dsh-tui-guide：TUI 使用手册
cn-skills add github:ccch1mneyyy/dsh-TUI --skill dsh-tui-guide --copy --yes --global --agent codebuddy,claude-code,codex,workbuddy,opencode,dsh
```

> 说明：`--agent` 逗号分隔列表在 PowerShell / CMD / Git Bash 下均可直接使用（dsh-doc/dsh-tui-guide 走稀疏拉取）。装完可用 `cn-skills update` 随时更新（详见下方「更新（国内）」）。
> 低频/按需推荐项（asd-ste100 / book-to-skill / rea / agent-reach / CLI-Anything / Orca 三件套 / Impeccable / UI craft / Design taste frontend / UI UX Pro Max）不在上面的默认清单里：想用时对 agent 说一声，由随包的 **set-skill-stack** 技能按需真装；下文各小节保留介绍与单独装法。
> 列表里的 `dsh` = **DeepexiWorks 桌面端**；装到哪个目录、各版本怎么读，见「方式二」下的说明。

**方式二 · 一键脚本（macOS / Linux / Git Bash）**

适合 bash 环境，一条命令拉取并安装全部：

```bash
git clone --depth 1 https://gitee.com/theshyxin/skills.git /tmp/skills-cn && bash /tmp/skills-cn/install-cn.sh; rm -rf /tmp/skills-cn
```

默认装到 `codebuddy,claude-code,codex,workbuddy,opencode,dsh`（全局；未装 DeepexiWorks 的机器会自动跳过 `dsh`）。

> `dsh` 目标 = **DeepexiWorks 桌面端**。它把技能复制到桌面端**当前活跃账号**的 `<DSH home>/skills`，即「发现 → 已安装技能」读取的位置；本机没装桌面端（或从没启动过）时会自动跳过，不报错、也不在当前目录留下东西；桌面端切换账号后需重跑一次。

自定义 agent 列表（逗号分隔）：

```bash
git clone --depth 1 https://gitee.com/theshyxin/skills.git /tmp/skills-cn && bash /tmp/skills-cn/install-cn.sh "codebuddy,claude-code,codex"; rm -rf /tmp/skills-cn
```

> ⚠️ Windows 注意：原生 cmd / PowerShell **没有 bash**，直接跑会报 `execvpe(/bin/bash) failed`（落到 WSL 且 WSL 未装 bash 时）。Windows 用户请用上面的「方式一 · 手动命令」。

**更新（国内）**

```bash
cn-skills update            # 更新全部（lock 记录里的 skills）
cn-skills update socratic-tutor   # 只更新某个
```

> 通过 `cn-skills add` 安装的技能会自动记录 lock；`npx skills add` 装的也能更新（兼容读取同一份 `~/skills-lock.json`）。

## 国外安装（GitHub + npx skills）

本仓库技能通过 [vercel-labs/skills](https://github.com/vercel-labs/skills) 提供的 `npx skills` 工具安装，**无需克隆本仓库**。

> Windows 用户：这里的 `curl … | bash` 同样需要 bash 环境（macOS / Linux / Git Bash）。原生 cmd / PowerShell 下可参照「国内安装 · 方式一」的手动命令，把 `cn-skills` 换成 `npx skills@latest` 逐条执行即可。

> **这条路装不到 `dsh`（DeepexiWorks）**：上游 `npx skills` 的 agent 注册表里没有该目标，`-a dsh` 会被忽略。需要装到 DeepexiWorks 请走「国内安装」（`cn-skills`）通道。

**方式一 · 一键安装（推荐，免下载仓库）**

```bash
curl -fsSL https://raw.githubusercontent.com/SHYXIN/skills/master/install.sh | bash
```

脚本会远程拉取并直接运行，依次安装本仓库技能与基线推荐搭配（国外安装的 `backnotprop/pstack` 仍用原名 `tdd`/`teach`，所以 **mattpocock/skills 置于 pstack 之后**以采用 matt 版；国内 Gitee 自洽版已改名为 `tdd-pstack`/`teach-pstack`，无此顺序要求——见「同名技能」一节），默认装到 `codebuddy claude-code codex hermes-agent opencode`（全局）。低频/按需项（asd-ste100 / book-to-skill / rea / agent-reach / CLI-Anything / Impeccable / UI craft / Design taste frontend）已转按需，见随包的 set-skill-stack 技能。

自定义 agent 列表：

```bash
curl -fsSL https://raw.githubusercontent.com/SHYXIN/skills/master/install.sh | bash -s -- "codebuddy claude-code codex hermes-agent opencode"
```

如需固定到某个稳定版本（推荐生产环境使用），把 URL 中的 `master` 换成 release tag，例如 `v1.0.0`：

```bash
curl -fsSL https://raw.githubusercontent.com/SHYXIN/skills/v1.0.0/install.sh | bash
```

**方式二 · 克隆后本地运行**

```bash
git clone https://github.com/SHYXIN/skills.git
cd skills
./install.sh                      # 默认装到 codebuddy claude-code codex hermes-agent opencode（全局）
./install.sh codebuddy           # 只装 codebuddy
./install.sh "codebuddy codex"   # 自定义 agent 列表
```

**方式三 · 手动命令**

```bash
# 安装本仓库技能
npx skills@latest add SHYXIN/skills -y --copy -g -a codebuddy claude-code codex hermes-agent opencode

# 同时安装推荐搭配（顺序有意义：matt 放最后，让 tdd/teach 采用 matt 版）
npx skills@latest add humanlayer/skills --skill show-me -y --copy -g -a codebuddy claude-code codex hermes-agent opencode
npx skills@latest add backnotprop/pstack -y --copy -g -a codebuddy claude-code codex hermes-agent opencode
npx skills@latest add mattpocock/skills -y --copy -g -a codebuddy claude-code codex hermes-agent opencode

# opencli：让 agent 操控日常 Chrome（CLI 已装则跳过 npm 那步；技能装全量，成套互相引用）
npm install -g @jackwener/opencli
npx skills@latest add jackwener/opencli -y --copy -g -a codebuddy claude-code codex hermes-agent opencode

# last30days：话题深挖（过去 30 天 Reddit/X/YouTube/TikTok/HN/Polymarket/GitHub 社区讨论），ai-daily-brief 的深挖搭档（装完运行 /setup-last30days）
npx skills@latest add mvanhorn/last30days-skill -y --copy -g -a codebuddy claude-code codex hermes-agent opencode

# icm-architect：文件夹结构即 agent 架构（ICM），搭工作区或把已有目录审计重构为 ICM
npx skills@latest add RinDig/icm-architect -y --copy -g -a codebuddy claude-code codex hermes-agent opencode

# frontend-design：Anthropic 设计品味 skill（生成 UI 前定美学方向/字体/排版/token，避开 AI 套话风格）
npx skills@latest add anthropics/skills --skill frontend-design -y --copy -g -a codebuddy claude-code codex hermes-agent opencode

# antislop：防模板化 UI 的硬性规则（硬门槛/目的门/质量锁 + 交付 pass/fail 报告）
npx skills@latest add smartworldarafath/REA_Skill --skill antislop -y --copy -g -a codebuddy claude-code codex hermes-agent opencode

# visual-verdict：截图 vs 参考图的结构化视觉 QA 判定（严格 JSON，90+ 阈值）
npx skills@latest add Yeachan-Heo/oh-my-claudecode --skill visual-verdict -y --copy -g -a codebuddy claude-code codex hermes-agent opencode

# 注意：还需手动装 Chrome 扩展（无法静默安装），见下文 opencli 一节
# 装好后 opencli doctor 验证，完整引导见 setup-opencli 技能
```

安装后，在对应 agent 中即可使用以下技能。

## 推荐搭配

### mattpocock/skills

[mattpocock/skills](https://github.com/mattpocock/skills) 是社区高质量技能集（TypeScript / 工程实践向）。上面的一键脚本已默认一并安装；如需单独安装：

```bash
npx skills@latest add mattpocock/skills -y --copy -g -a codebuddy claude-code codex hermes-agent opencode
```

### humanlayer/skills (show-me)

[humanlayer/skills](https://github.com/humanlayer/skills) 中的 **show-me** 技能：讲解当前主题时自动配简洁图表、代码形状草图和聚焦的 HTML artifact。国外一键脚本（`install.sh`）默认安装；国内 `install-cn.sh` 不含，如需请单独安装：

```bash
npx skills@latest add humanlayer/skills --skill show-me -y --copy -g -a codebuddy claude-code codex hermes-agent opencode
```

### pstack

[backnotprop/pstack](https://github.com/backnotprop/pstack) 是 [cursor/plugins](https://github.com/cursor/plugins) 的独立镜像，作者 Lauren Tan（poteto）。它是一套**方法论底座**：入口技能 `/poteto-mode` 会按任务匹配 playbook（bug fix / perf / feature / refactoring / prototype / shipping / 无人值守等 23 个），再按步骤调 `/how`、`/why`、`/architect`、`/arena`、`/swarm`、`/interrogate`、`/tdd-pstack`、`/unslop` 等技能，并用 24 条 principle 作为判断标准。核心主张是"走得快先扎得深"，写更少但更高质量的代码，用可验证的工作换取自如的并行。

本仓库按**整包**安装。pstack 自带 `unslop`，因此不再单独安装 `cursor/plugins` 的 unslop（两者同源，独立安装会导致同名技能双副本、更新/卸载互相打架）。一键脚本已默认安装；如需单独安装：

```bash
npx skills@latest add backnotprop/pstack -y --copy -g -a codebuddy claude-code codex hermes-agent opencode
```

pstack 还随附 `poteto-agent` 与 `Comment Sicko` 两个子代理定义（在 `agents/` 下），但 `npx skills` 只安装 `skills/` 里的技能，**子代理不会自动落地**。缺失时 poteto-mode 会降级为"普通子代理 + 固定前缀"运行（pstack 的 Harness 章节写明此路径），功能可用，只是不复用 `poteto-agent` 的完整读取流程。国内安装走 Gitee 的**自洽 agent 版** `theshyxin/pstack`（`main` 由 `/sync-pstack` 从 `base` 重建：`tdd`/`teach` 改名 `tdd-pstack`/`teach-pstack`、默认 harness 从 Cursor 改为通用 agent，详见 [AGENT-EDITION.md](https://gitee.com/theshyxin/pstack/blob/main/AGENT-EDITION.md)；每周 GHA 只同步原始 `upstream`/`base` 分支，不碰 `main`，冻结 tag 见仓内 `refs/tags`）。注意必须用**完整 Gitee URL**（`owner/repo` 简写会解析到 GitHub，从 Gitee 拉取也会被反爬）：

```bash
cn-skills add https://gitee.com/theshyxin/pstack --copy --yes --global --agent codebuddy,claude-code,codex,workbuddy,opencode,dsh
```

要跟随上游更新国内自洽版并同步本机，用本仓库的 `/sync-pstack` 技能（见下方 pstack 分类）。

### opencli

[jackwener/opencli](https://github.com/jackwener/opencli) 让 agent 操控你的日常 Chrome（带全部登录态）。一键脚本已默认安装（CLI + 全部 opencli 技能）；如需单独安装：

```bash
npx skills@latest add jackwener/opencli -y --copy -g -a codebuddy claude-code codex hermes-agent opencode
```

> 注意：还需手动装 Chrome 扩展（无法静默安装）：<https://chromewebstore.google.com/detail/opencli/ildkmabpimmkaediidaifkhjpohdnifk>，装好后 `opencli doctor` 验证。完整引导见 setup-opencli 技能。

### asd-ste100-skill

[danyuchn/asd-ste100-skill](https://github.com/danyuchn/asd-ste100-skill) 把航空航天受控英语标准 ASD-STE100 改造成 Claude Code 技能：改写给 agent 消费的英文文本（工具描述、错误消息、系统提示词、跨 agent 指令），消除歧义防止下游误读。与 [writing-for-agents-wx](#技能列表)（中文写作规范）是英文侧的天然搭档。**已转为按需安装**（默认不装）——对 agent 说想用时由随包的 set-skill-stack 技能真装；如需单独安装：

```bash
npx skills@latest add danyuchn/asd-ste100-skill -y --copy -g -a codebuddy claude-code codex hermes-agent opencode
```

### ppt-master

[hugohe3/ppt-master](https://github.com/hugohe3/ppt-master) 从任意文档生成可编辑的原生 PPTX：幻灯片生成、页面视觉重构、品牌/风格/版式工作区、原生模板填充、成品增强，支持讲解词与动画。**不随一键脚本安装**——子目录 64MB 且带 Python 依赖（`requirements.txt`），属"要用时再装"的重型工具，需要 PPT 能力时单独安装：

```bash
npx skills@latest add hugohe3/ppt-master -y --copy -g -a codebuddy claude-code codex hermes-agent opencode
```

### book-to-skill

[virgiliojr94/book-to-skill](https://github.com/virgiliojr94/book-to-skill) 把技术书、文档夹或一组资料蒸馏成**结构化技能**（不是摘要）：框架、决策规则、反模式、术语表、速查表，章节文件按需加载，回答基于原文不幻觉——官方实测比整本塞上下文省 24–51 倍 token。输入不限书籍：内部文档、品牌手册、论文集、RFC 都行。**已转为按需安装**（默认不装）——对 agent 说想用时由随包的 set-skill-stack 技能真装；如需单独安装：

```bash
npx skills@latest add virgiliojr94/book-to-skill -y --copy -g -a codebuddy claude-code codex hermes-agent opencode
```

> 注意：转换 PDF/EPUB/DOCX 等格式时按需安装 Python 依赖（`pip install "book-to-skill[pdf]"` 等，纯 Markdown 免依赖）；对 Python 3.9+。

### rea（Reverse Engineer Anything）

[morluto/rea](https://github.com/morluto/rea) 一个 MCP 覆盖全栈逆向：原生二进制（配合 Hopper/Ghidra/IDA）、Electron/JavaScript、.NET 程序集、网站行为——看中某个应用的特性，让 agent 拆解它怎么实现、出示证据、指导复刻。分析全程本地运行。**已转为按需安装**（默认不装）——对 agent 说想用时由随包的 set-skill-stack 技能装**技能本体**（`reverse-engineer-anything`，纯说明书，轻量无依赖）；**MCP server 本体**（`npx rea-agents setup`，仓库 50MB）与原生分析引擎属"要用时再装"的重型件，需要逆向能力时单独安装：

```bash
npx skills@latest add morluto/rea -y --copy -g -a codebuddy claude-code codex hermes-agent opencode   # 技能（按需装，见 set-skill-stack）
npx rea-agents setup                                                                  # MCP server（要用时再装）
```

### Agent-Reach

[Panniantong/Agent-Reach](https://github.com/Panniantong/Agent-Reach) 15 平台互联网访问路由（网页搜索 / 社媒 / GitHub / 招聘 / 金融等），多后端（OpenCLI / 平台 CLI / API）。**按需安装**（默认不装）——对 agent 说想用时由随包的 set-skill-stack 技能装技能本体；运行时另需 Python CLI 与各平台凭据配置：

```bash
npx skills@latest add Panniantong/Agent-Reach -y --copy -g -a codebuddy claude-code codex hermes-agent opencode
pip install agent-reach   # 运行时本体；装完按其 SKILL.md 指引配置凭据并走 doctor 验证
```

### anysearch-ai/anysearch-skill

[anysearch-ai/anysearch-skill](https://github.com/anysearch-ai/anysearch-skill) 是实时搜索引擎：通用网页搜索、垂直领域搜索（股票/学术/法律/代码等）、并行批量搜索和 URL 内容提取，匿名可用（API key 仅提高限额）。`consensus-tech-research` 等调研技能用它做搜索发现层。上游活跃版本化，**不 vendored 进本仓库**，随推荐搭配外部安装；一键脚本已默认安装，如需单独安装：

```bash
npx skills@latest add anysearch-ai/anysearch-skill -y --copy -g -a codebuddy claude-code codex hermes-agent opencode
```

国内无 Gitee 镜像，`cn-skills` 直连 GitHub（可能慢）：

```bash
cn-skills add anysearch-ai/anysearch-skill --copy --yes --global --agent codebuddy,claude-code,codex,workbuddy,opencode,dsh
```

### last30days

[mvanhorn/last30days-skill](https://github.com/mvanhorn/last30days-skill) 研究任意话题在过去 30 天的真实社区讨论：拉 Reddit / X / YouTube / TikTok / HN / Polymarket / GitHub 的帖子与互动数据，合成带引用的报告。是 [ai-daily-brief](#技能列表)（每日固定简报）的深挖搭档——daily-brief 管"今天有什么"，last30days 管"这件事 30 天内大家怎么说"。HN / Polymarket / GitHub / YouTube / Reddit 源免 API key；X / TikTok / Instagram 需 ScrapeCreators key（1 万次免费）。上游活跃版本化（v4.x），**不 vendored 进本仓库**，随推荐搭配外部安装；一键脚本已默认安装，如需单独安装：

```bash
npx skills@latest add mvanhorn/last30days-skill -y --copy -g -a codebuddy claude-code codex hermes-agent opencode
```

国内无 Gitee 镜像，`cn-skills` 直连 GitHub（可能慢）：

```bash
cn-skills add mvanhorn/last30days-skill --copy --yes --global --agent codebuddy,claude-code,codex,workbuddy,opencode,dsh
```

> 引擎要求 **Python 3.12+**（版本门禁），装完运行 `/setup-last30days` 配置解释器（`LAST30DAYS_PYTHON`）与最小配置。国内网络下 Reddit 与 keyless 网页搜索基本指望不上（直连与代理均被拦），靠宿主 WebSearch 补证据——详见 setup-last30days 技能。

### icm-architect

[RinDig/icm-architect](https://github.com/RinDig/icm-architect) 把**文件夹结构当成 agent 架构**（ICM，Interpretable Context Methodology，MIT，方法出自 [arXiv:2603.16021](https://arxiv.org/abs/2603.16021)）：编号文件夹承担顺序、层级承担上下文作用域、纯 Markdown 承担状态，入口一个只做路由的 `AGENTS.md`，**每一步必须停在检查点**上（人 / 脚本 / 小模型，非人的检查写 `check.md` 记 `pass`/`fail`，fail 就地停车）。两种模式：**Build**（从你描述的流程里提取已有结构，搭最小工作区）与 **Restructure**（审计已有目录、先给迁移映射表等你批准、再复制校验后删原件）；五种 form 可嵌套：Pipeline / Record library / Knowledge bundle / Context map / System map。纯 Markdown + 标准库 Python，零依赖，任何能读 `SKILL.md` 的 agent 都能用；验收标准是「冷走测试」——无记忆的 agent 只靠文件就能答出我在哪、下一步去哪、现在什么状态。一键脚本已默认安装，如需单独安装：

```bash
npx skills@latest add RinDig/icm-architect -y --copy -g -a codebuddy claude-code codex hermes-agent opencode
```

国内无 Gitee 镜像，`cn-skills` 直连 GitHub（可能慢）：

```bash
cn-skills add RinDig/icm-architect --copy --yes --global --agent codebuddy,claude-code,codex,workbuddy,opencode,dsh
```

> 触发词：`ICM this` / "structure this for agents" / "map this repo" / "audit this folder"。它不写业务代码，产物是一套能被任意 agent 冷读的文件夹；若整件事一条存下来的 prompt 就能搞定，它会直接劝你别建工作区（防过度结构化是它的显式护栏）。

### CLI-Anything (CLI-Hub)

[HKUDS/CLI-Anything](https://github.com/HKUDS/CLI-Anything) 是 agent-native CLI 市场：79 个 CLI 让 agent 操控真实 GUI 软件（GIMP、Kdenlive、Blender、LibreOffice 等），全部支持 JSON 输出与 REPL；另有 matrix 机制把"做个视频""批量出图"这类跨工具任务打包成能力矩阵，按需装单项能力。**已转为按需安装**（默认不装）——对 agent 说想用时由随包的 set-skill-stack 技能真装 meta-skill。装好后 agent 自己查目录、自己装，用户不用记命令。技能（meta-skill）+ 包管理器（hub）两层配合：

```bash
# 1) meta-skill：让 agent 自主发现/安装 CLI
npx skills@latest add HKUDS/CLI-Anything --skill cli-hub-meta-skill -y --copy -g -a codebuddy claude-code codex hermes-agent opencode

# 2) hub 包管理器（Python >=3.10；有 uv 走 uv tool install，exe 自动进 PATH）
uv tool install cli-anything-hub   # 没有 uv 时用下一行；pyenv 多版本机器勿裸 pip，见下方注意行
pip install cli-anything-hub
```

国内无 Gitee 镜像，`cn-skills` 直连 GitHub（可能慢）：

```bash
cn-skills add HKUDS/CLI-Anything --skill cli-hub-meta-skill --copy --yes --global --agent codebuddy,claude-code,codex,workbuddy,opencode,dsh
```

> hub 安装双分支：有 uv 首选 `uv tool install`；无 uv 且 pyenv-win 多版本共存时勿裸 `pip install`（会装进全局 shim 指向的旧版本），要用所选版本的解释器直装并手工把 `Scripts/` 加进 PATH。已知坑：部分 `cli-anything-*` 包有 wheel 空包 bug（需源码装）；npm 层版本可能落后 repo（新特性未发布）；Python 壳成功不代表真依赖就位。细节与修法见 `/setup-cli-hub`；CLI 首选零依赖的（hacker-feeds-cli / cc-switch / pm2 / clibrowser / mermaid）验证链路再上真实 GUI 软件。

### Astryx（Meta 设计系统）

[meta/astryx](https://github.com/meta/astryx) 是 Meta 开源的 React 设计系统（React 19+ / StyleX，Beta）：174 个可访问组件、CSS 变量主题、暗色模式，主打「人和 AI agent 用同一套工具」——`astryx init` 把完整使用规则写进项目的 `AGENTS.md`/`GEMINI.md`（managed block，幂等，不覆盖已有内容），agent 读文档即按与人相同的方式搭 UI。

```bash
npm install @astryxdesign/core @astryxdesign/theme-neutral @stylexjs/stylex
npm install -D @astryxdesign/cli react react-dom
npx astryx init && npx astryx theme add neutral
```

工作流：`astryx build "<描述>"` 推荐模板 → `template <name> <path>` scaffold → `component <Name>` 读 props → `doctor --built <dir>` 交付门禁。agent 处理时加 `--json` / `--dense` 省 token。实测坑（模板依赖不代装、init 产物命名与 README 出入等）见 `/astryx-usage`；组件细节一律运行时 `astryx docs` / `search`，本仓库技能不搬运。

### frontend-design（Anthropic）

[anthropics/skills](https://github.com/anthropics/skills) 里的 **frontend-design** 技能（MIT）：把 agent 当设计负责人——先定主题/受众，再选字体、排版、token（4–6 个命名色 + 布局 ASCII 草图），明确点出五类用滥的 AI 风格（奶油底+衬线、黑底+荧光绿、统一圆角 SaaS 卡片等）；流程 plan → review → build → critique。生成 UI 前加载，当主品味 skill 用。一键脚本已默认安装；如需单独安装：

```bash
# 国外（npx skills）
npx skills@latest add anthropics/skills --skill frontend-design -y --copy -g -a codebuddy claude-code codex hermes-agent opencode

# 国内（cn-skills，直连 GitHub，可能慢）
cn-skills add anthropics/skills --skill frontend-design --copy --yes --global --agent codebuddy,claude-code,codex,workbuddy,opencode,dsh
```

### antislop（防模板化 UI 规则）

[smartworldarafath/REA_Skill](https://github.com/smartworldarafath/REA_Skill) 里的 **antislop** 技能（MIT）：写 UI 前加载的硬性规则——硬门槛（文案/数字真实、移动端、键盘可达、对比度、真实状态）、目的门（每种视觉技巧必须写明理由）、质量锁，并产出 pass/fail 交付报告。与 frontend-design 分工：它管「过滤通用模板」，不供品牌风格；别和其它品味 skill 叠太多。一键脚本已默认安装；如需单独安装：

```bash
# 国外（npx skills）
npx skills@latest add smartworldarafath/REA_Skill --skill antislop -y --copy -g -a codebuddy claude-code codex hermes-agent opencode

# 国内（cn-skills，直连 GitHub，可能慢）
cn-skills add smartworldarafath/REA_Skill --skill antislop --copy --yes --global --agent codebuddy,claude-code,codex,workbuddy,opencode,dsh
```

### visual-verdict（视觉 QA 判定）

[Yeachan-Heo/oh-my-claudecode](https://github.com/Yeachan-Heo/oh-my-claudecode)（MIT）的 **visual-verdict**（上游路径 `skills/visual-verdict/SKILL.md`）：把生成的 UI 截图与一张或多张参考图对比，返回严格 JSON 判定（`score` 0-100 / `verdict` pass·revise·fail / `category_match` / `differences` / `suggestions` / `reasoning`），目标阈值 90+，用于截图还原度、布局/间距/字体/配色一致性验收。原仓库内置的中文改写副本已删除，改为外链上游以跟随更新（上游为英文版；单独安装时其 bundled playbook 引用可能悬空，不影响主流程）。一键脚本已默认安装；如需单独安装：

```bash
# 国外（npx skills）
npx skills@latest add Yeachan-Heo/oh-my-claudecode --skill visual-verdict -y --copy -g -a codebuddy claude-code codex hermes-agent opencode

# 国内（cn-skills，直连 GitHub，可能慢）
cn-skills add Yeachan-Heo/oh-my-claudecode --skill visual-verdict --copy --yes --global --agent codebuddy,claude-code,codex,workbuddy,opencode,dsh
```

### Impeccable（全流程设计工作台，按需）

[pbakaus/impeccable](https://github.com/pbakaus/impeccable)（Apache-2.0）的 **impeccable**：设计总监级全流程工具箱——`critique` / `audit` / `polish` / `animate` / `typeset` / `layout` / `init` / `document` / `extract` / `live` 等 20+ 命令，分 Persuade/Operate/Read/Experience 四种模式，覆盖网站、落地页、dashboard、组件、原生 iOS/Android 与设计系统（DESIGN.md），可用浏览器/截图验渲染。体量较大（带 Node 脚本与 30+ references），**默认不装**；日常有 frontend-design + antislop 即可，需要审计、改版、动效或设计系统时再装。官方安装器 `npx impeccable install` 会额外写设计 hook 与 subagents；只要技能本体可用下面的通道：

```bash
# 官方安装器（技能 + 设计 hook + subagents）
npx impeccable install

# 国外（npx skills）
npx skills@latest add pbakaus/impeccable --skill impeccable -y --copy -g -a codebuddy claude-code codex hermes-agent opencode

# 国内（cn-skills，直连 GitHub，可能慢）
cn-skills add pbakaus/impeccable --skill impeccable --copy --yes --global --agent codebuddy,claude-code,codex,workbuddy,opencode,dsh
```

### UI craft（Web UI 工程规范，按需）

[educlopez/ui-craft](https://github.com/educlopez/ui-craft)（MIT）的 **ui-craft**：设计工程师系统——反 slop 规则、编码前 Discovery、项目设计记忆 `.ui-craft/`（brief / tokens / decisions / patterns / surfaces）、4 个旋钮（CRAFT_LEVEL / MOTION_INTENSITY / VISUAL_DENSITY / DESIGN_VARIANCE）、tokens / 状态设计 / 表单 / AI chat / 动效 / 可访问性 / 数据可视化，以及 review / polish / finalize 交付门禁。Web-only（不含原生 App、代码编辑器、实时协作 UI、HTML 邮件），说明量约 500 KB、全量加载上下文重，**默认不装**；适合建立项目级 Web UI 规范与评审门禁时按需装：

```bash
# 国外（npx skills）
npx skills@latest add educlopez/ui-craft --skill ui-craft -y --copy -g -a codebuddy claude-code codex hermes-agent opencode

# 国内（cn-skills，直连 GitHub，可能慢）
cn-skills add educlopez/ui-craft --skill ui-craft --copy --yes --global --agent codebuddy,claude-code,codex,workbuddy,opencode,dsh
```

### Design taste frontend（落地页 / 作品集，按需）

[Leonxlnx/taste-skill](https://github.com/Leonxlnx/taste-skill)（MIT，v2.6）的 **design-taste-frontend**（上游目录 `skills/taste-skill`）：面向落地页、作品集和改版——先输出一行 Design Read，再设 VARIANCE / MOTION / DENSITY 三个旋钮，按 brief 选官方设计系统包（Fluent / Carbon / Polaris / Primer / GOV.UK / shadcn 等），附 React/Next + Tailwind v4 + Motion 的工程约定与反模板规则，带 scripts/references（部分脚本需 Node 22+）。明确不覆盖 dashboard、数据表、多步骤产品 UI；**默认不装**，做营销页/作品集时按需装：

```bash
# 国外（npx skills）
npx skills@latest add Leonxlnx/taste-skill --skill design-taste-frontend -y --copy -g -a codebuddy claude-code codex hermes-agent opencode

# 国内（cn-skills，直连 GitHub，可能慢）
cn-skills add Leonxlnx/taste-skill --skill design-taste-frontend --copy --yes --global --agent codebuddy,claude-code,codex,workbuddy,opencode,dsh
```

### UI UX Pro Max（设计智能库，按需）

[nextlevelbuilder/ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill)（MIT，v2.15）是面向跨平台 UI/UX 的设计智能 skill：内置 80 种风格、194 套配色、74 组字体搭配、25 个图表与 23 种技术栈指南，以及本地设计系统生成器（搜索脚本只用 Python 3 标准库，不联网、不需要 API Key；支持 React / Next.js / Vue / Svelte / Flutter / SwiftUI / Tailwind / shadcn/ui 等）。它覆盖设计系统与样式检索、图表选型、技术栈规范，和我们已有的 frontend-design / antislop / visual-verdict / Impeccable / UI craft 有重叠但视角不同，定位为**按需设计搭配**，不进基线。官方 `ui-ux-pro-max-cli` 安装：

```bash
# 安装 CLI（npm 包名是 ui-ux-pro-max-cli，命令是 uipro）
npm install -g ui-ux-pro-max-cli

# 全局安装到已支持的 agent（常用：claude / codebuddy / codex / opencode；也可 --ai all）
uipro init --ai claude --global
uipro init --ai codebuddy --global
uipro init --ai codex --global
uipro init --ai opencode --global
# 通用 .agents 技能目录
uipro init --ai universal --global

# 验证（搜索脚本不需要联网）
uipro --version
python3 ~/.agents/skills/ui-ux-pro-max/scripts/search.py "dashboard" --domain style

# 仅给当前项目安装（不加 --global）
uipro init --ai claude
```

上游支持 Claude Code / Cursor / Codex / CodeBuddy / OpenCode 等 25+ agent；本仓库的 WorkBuddy / DSH / `.config/opencode` 若未被 `--ai all` 覆盖，可用新版 `cn-skills sync` 从 `~/.agents/skills` 补齐（不联网、不改 lock，冲突默认跳过）：

```bash
cn-skills sync ui-ux-pro-max design-system brand design slides ui-styling banner-design --agent workbuddy,opencode --dry-run
cn-skills sync ui-ux-pro-max design-system brand design slides ui-styling banner-design --agent workbuddy,opencode --yes
```

装前确认 `python3 --version` 可用；`uipro uninstall --global` 可卸载。本项目已登记在 `set-skill-stack` 的按需目录表中，**默认不装**；需要专业设计系统、样式检索或跨平台 UI 规范时再装。

### DSH 官方技能（dsh-doc / dsh-tui-guide）

[deepseek-ai/deepseek-harness](https://github.com/deepseek-ai/deepseek-harness)（MIT）官方 agent preset 自带的 **dsh-doc**：DSH 本体的问答导游——功能、profile 配置、插件、技能机制的问题从**本机安装版**文档与源码作答（前提：本机装有 DSH）。[ccch1mneyyy/dsh-TUI](https://github.com/ccch1mneyyy/dsh-TUI) 的 **dsh-tui-guide**：DSH 全屏终端 TUI 的使用手册（键位、斜杠命令、配置、主题）。**不随国外一键脚本安装**；国内 `install-cn.sh` 已包含，如需单独安装：

```bash
# dsh-doc：DSH 本体问答（前提：本机装有 DSH）
cn-skills add github:deepseek-ai/deepseek-harness --skill dsh-doc --copy --yes --global --agent codebuddy,claude-code,codex,workbuddy,opencode,dsh

# dsh-tui-guide：TUI 使用手册
cn-skills add github:ccch1mneyyy/dsh-TUI --skill dsh-tui-guide --copy --yes --global --agent codebuddy,claude-code,codex,workbuddy,opencode,dsh
```

> ⚡ 两个仓库都不小（harness 211 MiB / dsh-TUI 53 MiB），**走稀疏拉取**：只检出技能目录，不支持时退化为整仓浅克隆。`npx skills` 暂无此优化（上游整仓克隆，harness 直装不现实）；国外环境可用 tree 链接直装单枚技能，仍需克隆整仓、量力而行。harness 仓库另带的技能是 DSH 仓库贡献者的开发流程件（dsh-code-review、dsh-pr-description 等），外部用户无需安装。

### 同名技能：tdd / teach

pstack 与 `mattpocock/skills` 只有两个技能重名：

| 技能 | pstack 版 | matt 版 |
|------|-----------|---------|
| `tdd` | 精简版「TDD Bug Fix」，仅在明确要求或存在便宜测试点时触发 | 完整 red-green-refactor 参考（含 tests/mocking 指南），被 matt 的 `/implement`、`/ask-matt` 内部依赖 |
| `teach` | 一次性讲清某段代码/变更（内部跑 `/how`、`/why`） | 有状态、跨多次会话的学习工作区 |

`npx skills` / `cn-skills` 把技能平铺到同一目录（`~/.agents/skills/<name>`），**同名后装者胜、无冲突提示**。

- **国内 Gitee 自洽版**（`cn-skills add https://gitee.com/theshyxin/pstack`）：`main` 由 `/sync-pstack` 从 `base` 重建，pstack 的 `tdd`/`teach` 已改为 `tdd-pstack`/`teach-pstack`，pstack 内部引用也全部改指向新名字；matt 版仍是 `tdd`/`teach`，两者互不覆盖，安装顺序无关。
- **国外上游版**（`backnotprop/pstack`）：仍使用原名 `tdd`/`teach`，所以 `install.sh` 仍把 mattpocock/skills 放在 pstack 之后，让 matt 版生效；想要 pstack 版就调换两块顺序（后装者胜）。

## npx skills 用法

完整命令参考（来源格式、私有仓库、选项表、安装范围/方式、环境变量、本地克隆后安装等）见 **[NPX-SKILLS.md](./NPX-SKILLS.md)**。

## 技能列表

### setup — 安装与接入

- **bot-skill-sync** — 把本地技能同步到 bot 宿主（open-superagent DSH 技能目录）：list 对比两端清单、push 覆盖推送（保护远端 .env 与 DEPLOY-NOTES.md）、remove 软删到 /tmp 备份。升级/下线/盘点 bot 技能时使用。

- **cnb-token** — 引导用户创建或粘贴 CNB 访问令牌（PAT）并持久化，安装 cnb CLI 并配置 git 凭据，使 cnb 命令行与 git push/pull 到 cnb.cool 免密可用。首次配置 CNB 工具链、cnb 命令报 401/403、或 git 推拉 cnb.cool 要求认证时使用。

- **gitlab-runner-provision** — 从一台新机器开始，完成「SSH 免登录 → 安装 Docker → 安装/注册 GitLab Runner → 最小 CI/CD 成功」的全流程引导。半自动：SKILL.md 给出步骤与命令模板，scripts/ 提供检测/配置/校验脚本，用户只需提供机器地址与 GitLab token。当用户说"配 runner"、"新机器装 gitlab runner"、"给 gitlab 加个 runner"、"跑通 CICD"时触发。

- **machine-snap** — agent 工具箱快照与还原：whitelist.json 记录有利于 agent 工作的 CLI 白名单（core = agent 直接用的 CLI 如 rg/jq/fzf/duckdb/sg/http，coreRuntimes = MCP/skills 依赖的 runtime），doctor 逐条对账本机在位情况，restore 照单还原 + 三客户端 MCP 配置 + PATH 增量，redact 出脱敏版。换新电脑快速给 agent 配齐工具箱时用。用户手动调用（/machine-snap）。

- **rust-windows-setup** — Windows 上安装 Rust 工具链（含需要 C 编译器的项目，如 rusqlite）。覆盖 rustup 国内镜像加速、Missing manifest 修复、MinGW/MSVC 选择、dlltool/ld 的 PATH 坑。在 Windows 配 Rust 环境或遇到 'Missing manifest' / 'dlltool not found' 报错时使用。

- **set-ai-powered** — 把 ai-powered.com（AI 工具 / Agent / MCP / Skill 目录）接进 DSH（DeepSeek Harness）并教 agent 用它找工具：远程 MCP server https://ai-powered.com/api/mcp（streamable-http、无需认证、4 个工具 search_directory / get_listing / get_install_config / get_server_status），写各 profile 的 cordis.patch.yml（幂等检查 / 备份 / dump-config 校验 / 重启生效 / 回滚）；含代理坑实测解法——DSH 的 Node 不读 Windows 系统代理，直连 ai-powered.com 不稳定会报 mcp-client(ai-powered): server is disconnected，需在 $DSH_HOME/.env 写 HTTPS_PROXY/HTTP_PROXY/NO_PROXY（dsh-http-proxy 启动时读取），内网域名走 NO_PROXY；并注明 mcp.so 已弃用。Use when 用户要接/换 ai-powered MCP、在 DSH 里找 AI 工具或 MCP server、问 ai-powered 怎么配、遇到 ai-powered server disconnected。手动调用（/set-ai-powered）。

- **set-douyin-open-cli** — 在一台新机器上安装并配置抖音开放 CLI（douyin-open-cli，官方原生二进制 + 自带 Skill）——让 agent 能操作抖音开放平台：作品查询/上传/投稿、评论、搜索、用户资料、观看与互动历史、AI 分身管理。覆盖前置检查、Windows/macOS/Linux 安装、扫码授权（含非阻塞 begin/complete）、auth status 验证、权限范围警告与排障。用户手动调用（/set-douyin-open-cli）。

- **set-dsh-models** — DSH（DeepSeek Harness）模型路由层的配置与排障：写/改各 profile 的 cordis.patch.yml 模型配置（自定义 OpenAI 兼容网关 provider、默认模型 agent-default-model、多模态 input 声明、禁用内置官方路由），并定位发消息失败类问题。Use when 用户报 DSH/web 面板/dsh-tui/orca chat 发消息 0s 或几秒后失败、no API key / MISSING_CREDENTIAL、no configured model、贴图报「当前模型不支持图片」或 does not declare image input、改了 patch 没生效、旧会话模型路由异常、想换默认模型/增删模型目录/从下拉移除官方模型，或问 orca 的 dsh chat 用哪个 profile。DSH 本体与 TUI 安装走 /set-dsh-tui。

- **set-dsh-tui** — 在本机安装 DSH CLI 并配置 TUI 终端界面的完整流程。覆盖：npm 装 dsh（选型警告：用 rc 别用 alpha）、profile 体系认知（web/headless/tui 各自独立）、credentials 凭据服务机制、自定义模型 patch（dts + tokenhub 双网关实测配置，含 baseURL/模型名大小写/多模态声明三坑）、TUI 插件两条安装路径（A：全局启动器 dsh-tui 自动自举；B：plugin-manager 手动装 + 版本豁免）、win32 自带全权限说明；侧栏面板四件套（gh/gitlab/gitee/cnb 收件面板）另见 /set-dsh-tui-panels。用户手动调用（/set-dsh-tui）。换新机器或帮别人配 DSH 时用。

- **set-dsh-tui-fork** — dsh-tui hard fork（github.com/SHYXIN/dsh-TUI，MIT）的安装、更新、跟随上游与回滚：fork-main 产品线 = upstream main + 自研修复集；构建发布三步（pnpm build → npm pack → npm i -g tarball）；一条命令回滚官方版；真实 merge 跟随节奏；cutover 必须整包覆盖 profile 副本（只换 lib 会拼出混合包、启动报 no dsh-tui row）与版本闸注意。Use when 用户要在新机器装自己 fork 版的 dsh-tui、更新 fork 版、同步上游 main、回滚官方版、问 fork 与官方版怎么切换/共存，或报 fork 构建门禁本地红。官方版安装走 /set-dsh-tui；模型路由走 /set-dsh-models。

- **set-dsh-tui-panels** — 在已装好的 dsh-tui profile 上安装配置侧栏面板四件套（GitHub / GitLab / Gitee / CNB 收件面板）。覆盖：四个 npm 包的准确包名（gitlab/gitee 无 scope 名会被 npm 品牌拦截，必须用 @theshyxin scope）、每面板前置（gh/glab CLI 登录、GITEE_TOKEN/CNB_TOKEN 用户级环境变量、公司 GitLab instanceUrl patch）、验收（Ctrl+B 胶囊列 + R/Enter/1-N/a/f 键位）、以及面板自己发版的 tag→CI 流水线与三大坑（manifest 版本同步 bump、cordis.patch.yml name 必须等于包名、新包 CDN 传播慢）。用户手动调用（/set-dsh-tui-panels）。dsh-tui 已能跑、要补收件面板时用；DSH 本体安装见 /set-dsh-tui。

- **set-engram** — 给本机安装/升级 engram（AI coding agent 持久记忆系统：单 Go 二进制 + SQLite，MCP/CLI/TUI 三用）并把任意 AI coding agent 接入它，幂等写入 ~/.agents/AGENTS.md 全局纪律块。覆盖：Windows 安装两条路径（GitHub release zip 实测 / Go install）、doctor 体检、save/search/timeline/stats 常用命令、codebuddy mcp.json 注册模板、升级时 exe 被 agent 的 MCP 常驻进程占用的处理、实测坑（更新检查每次调用拖慢 2-4 秒、搜索偏关键词、scope 是枚举）。用户手动调用（/set-engram）。换新机器配记忆工具、升级 engram、给新 agent 接记忆时用。

- **set-excel** — 在一台新机器上把 Excel 相关能力准备好（通用 Excel 任务与 learn-kit 的附件/海报前置）：安装/检查 Python 库 openpyxl、pandas、xlsxwriter、markitdown、pillow；从 anthropics/skills（Apache-2.0）稀疏拉取官方 xlsx 技能（含公式/格式规范、recalc.py 重算脚本）并幂等复制到各 agent 技能目录（~/.agents/skills 为主，检测到 Claude Code / Codex / CodeBuddy / WorkBuddy / OpenCode / Cursor / Copilot / Gemini 的 skills 目录就复制）；检测 Excel 桌面端与 LibreOffice（LibreOffice 只提示不默认装，xlsx 的 recalc.py 需要它）；用 openpyxl 冒烟生成/重读带公式、数据验证和图表的小工作簿。不默认安装 excel-mcp-server；不做业务表格内容。用户手动调用（/set-excel）。补装/更新 xlsx 技能或 Python Excel 库，或为 learn-kit 准备附件抓取/海报依赖时用。

- **set-freefall** — 安装并配置 Freefall（开源语音+屏幕桌面代理，OpenAI Skydive 替代）的 Windows 预览版：校验安装 v0.3.0 MSI、写 ~/.config/freefall/config.toml 把 planner 接到任意 OpenAI 兼容视觉模型网关（tokenhub 示例，DeepSeek-V4.1-Flash）、doctor/ping/dry-run/Background 验证、Windows 预览版限制与排障、卸载回滚。语音现状：Windows MSI 暂不支持实时语音（无麦克风入口 + 缺 sounddevice/onnx 运行时），只记现状与 --voice-file 边路。用户手动调用（/set-freefall）。

- **set-lightpanda** — 在一台有 Docker + Nginx 的 Linux 服务器上部署 Lightpanda Browser（Zig 写的 headless 浏览器，专为 AI agent 设计）的 MCP 服务，并接入本机 agent CLI。覆盖：镜像离线搬运（服务器直连 Docker Hub 慢时本地中转）、MCP-only 容器启动、Nginx 反代（硬编码 Host 校验坑：域名必须改写 Host 头）、IP 白名单（MCP 无鉴权时的唯一防线）、codebuddy/claude mcp add 接入、端到端验收、镜像升级。用户手动调用（/set-lightpanda）。

- **set-mindlm** — 在本机安装/配置 Mindlm MCP（mindlm-mcp：本地 stdio MCP server + CLI，把纯文本 / 网页 URL / PDF 转成 Markdown 大纲并导出单文件离线 HTML 思维导图；4 工具 text_to_mindmap / url_to_mindmap / pdf_to_mindmap / export_mindmap；零 API key 默认 client 模式、CLI 默认 heuristic、设 key 可切 llm 模式；Node ≥ 22.12，npm 包 v0.1.1，MIT）并接入 DSH（dsh-tui / web 的 cordis.patch.yml，stdio 用 node.exe + dist/cli.js serve 绕开 Windows npx .cmd 坑）、Claude Code（user 作用域）、Codex、CodeBuddy，统一 MINDMAP_OUTPUT_DIR 输出目录；含 MCP JSON-RPC 冒烟脚本、CLI 速查、限制与安全，以及回滚。用户手动调用（/set-mindlm）。换新机器装/接 Mindlm MCP、DSH 里没有 mcp__mindlm__* 工具、或想把 PDF/网页/文档一键转思维导图时用。

- **set-officecli** — 在一台新机器上安装/升级 OfficeCLI（AI 友好的 .docx/.xlsx/.pptx 命令行工具：单二进制、无需安装 Office）：检测现有安装 → 从 GitHub Releases 下载 Windows x64/ARM64 或指定版本（SHA256 校验）→ 安装到 ~/.local/bin 并确保 PATH → 运行 officecli skills install 给检测到的 agent 装官方 base officecli 技能 → 默认再装 10 个官方专项 skill（word/excel/pptx/word-form/data-dashboard/financial-model/academic-paper/pitch-deck/morph-ppt/morph-ppt-3d；-SkipExtraSkills 可只装 base）→ 跑 docx/xlsx/pptx 冒烟（创建、读回、公式求值、validate）。不默认注册 MCP、不装 MarkItDown。用户手动调用（/set-officecli）。换新电脑准备办公文档 CLI、或升级 OfficeCLI 时用。

- **set-opengame-gui** — 把 OpenGame Game UI Database 的远程 MCP server `opengame-gui` 接进 DSH（`https://gui.opengame.io/mcp`，streamable-http，无需 API key）：幂等写入各 profile 的 `cordis.patch.yml`（`@deepseek-ai/dsh-mcp-client` / `id: mcp-opengame-gui` / `serverName: opengame-gui`，写前备份 + `dsh --dump-config` 校验），处理直连超时所需的 DSH 代理（`~/.dsh/.env` 的 HTTPS_PROXY/HTTP_PROXY/NO_PROXY 合并已有键）；含重启生效、工具验收、其他客户端命令与回滚。用户手动调用（/set-opengame-gui）。换新机器接 OpenGame MCP、DSH 里没有 `mcp__opengame-gui__*` 工具、或排查远程 MCP 超时时用；配置好后做游戏 UI 参考检索走 /opengame-gui。

- **set-openmausbot** — 在一台有 Docker 的 Linux 服务器上从零部署 OpenMausBot（开源 AI bot 车队聊天壳），并出公网 HTTPS 地址。覆盖：镜像离线搬运（服务器直连 ghcr.io 超时时）、邮箱验证码登录（QQ 码易混淆推荐 Gmail）、容器常驻启动、cloudflared 二进制手动落位（大文件下载被掐时）、设备配对（每个新设备一次）、OpenAI-compat 引擎接入（直写 config.json）、BYO-VPS 云端电脑（bot 的 Computer 容器跑本服务器，含老内核补丁）、端到端验收。用户手动调用（/set-openmausbot）。

- **set-orca** — 安装 Orca 客户端并按需补装 3 个官方技能：orca-cli、orca-computer-use、orchestration（不装其余 8 个）。覆盖检测 orca CLI/常见安装路径、缺客户端时下载官方 Windows 安装包并启动安装、用 orca skills install 写入 ~/.agents/skills 并链接各 agent、幂等重跑与验证；仅手动调用（/set-orca）。

- **set-sheet** — 在本机安装/更新 Sheet（DeepanshuMishraa/sheet：Rust 原生、本地优先的无限画布 UI 设计桌面端，Windows x64 预编译包 Sheet-windows-x64.zip，解压到 %LOCALAPPDATA%/Programs/Sheet + 开始菜单快捷方式，SHA-256 校验）并接入 MCP：DSH dsh-tui（stdio 调 sheet-mcp.exe --stdio）、Claude Code / Codex / OpenCode（HTTP http://127.0.0.1:4100/mcp）；安装 Sheet 官方设计指南技能 sheet-design-guide；用 smoke_mcp.mjs 做 HTTP + stdio 冒烟（initialize / tools/list / 可选 createDesign + writeHtml + 读回）；含目录/数据路径、端口冲突、GitHub API 限流与 CDN 被重置、DSH 配置校验、回滚说明。用户手动调用（/set-sheet）。换新机器装 Sheet、更新版本、接 Sheet MCP、agent 里没有 mcp__sheet__* 工具、或要装官方 sheet-design-guide 时用；日常在 Sheet 里设计走 sheet-design-guide，不做电子表格。

- **set-skill-stack** — 技能栈的目录与按需安装器：维护推荐技能栈的全景目录表（基线常驻 + 按需真装两级），提供按需安装流程（cn-skills add 对应条目 + 串联配套 setup 技能 + 验证）与对账流程（读表对照本机各 agent 技能目录，报缺失基线/未登记多装）。Use when 用户说想用某个还没装的技能、装 X 技能、技能栈缺什么/多了什么、对账技能目录、新机器补装技能栈，或问某个推荐技能怎么装、为什么默认没装。仓库内技能登记同步走 /skill-curator；DSH 模型层走 /set-dsh-models。

- **set-video** — 在一台新机器上安装/升级 agent 视频剪辑与配音工具链：splice-cli（agent-first 视频剪辑 CLI，MIT，npm splice-cli，JSON 项目 + ffmpeg 渲染，自带 splice skill）+ edge-tts（微软 Edge 神经语音 CLI，免费无 API key，输出 MP3 + SRT）→ 检测现有安装 → npm/uv 安装 → 把 splice skill 同步到检测到的 agent 技能目录 → 用 scripts/split_srt.py 把 edge-tts 过长的 SRT 按标点拆短（不拆会溢出画面）→ 跑 scripts/smoke-video.ps1 端到端冒烟（中文旁白→拆字幕→splice 剪辑/标题/缩放/烧字幕/响度归一→ffprobe/帧校验）。不默认装 ASR key、付费 TTS、ElevenLabs 或 eva 等模板 skill。用户手动调用（/set-video）。换新电脑准备 agent 剪辑配音、或升级 splice/edge-tts 时用。

- **set-worktrunk** — 安装并配置 worktrunk（git worktree 管理 CLI，为并行 AI agent 工作流设计）。覆盖 Windows 本机安装全链路：winget 安装、PATH 验证、shell 集成（bash/powershell）、Windows Terminal wt.exe 撞名提醒（本机用 git-wt）、CoW 构建缓存不可用说明。装完即结束；日常 worktree 操作归 worktree skill。触发词：装 worktrunk / git-wt 找不到 / wt switch 不存在。

- **setup-claude-code** — 在一台新机器上初始化 Claude Code 的关键设置：skipWebFetchPreflight（跳过 WebFetch 域名预检，解决国内网络下 'Unable to verify if domain is safe to fetch' 报错）、permissions.defaultMode: bypassPermissions（完全权限，不再弹确认框）。幂等改写 ~/.claude/settings.json，含 JSON 校验。首次配置 Claude Code、或 WebFetch 报域名校验错误、或想关掉权限确认框时使用。

- **setup-cli-hub** — 在一台新机器上配置 CLI-Anything / CLI-Hub（HKUDS，agent-native CLI 市场：cli-hub 包管理器 + 79 个让 agent 操控真实软件的 CLI + matrix 能力矩阵）。覆盖 hub 安装（双分支：有 uv 走 uv tool install，免 PATH 加固；只有 pyenv-win 时版本内直装 + Scripts 目录进 PATH）、cli-hub-meta-skill 安装（agent 自主发现/安装 CLI）、冒烟验证与三大安装坑（wheel 空包 bug、npm 版本断层、Python 壳≠真依赖）。手动调用（/setup-cli-hub）。

- **setup-dws** — 在一台新机器上配置 dws CLI（钉钉 Workspace CLI，npm 包 dingtalk-workspace-cli）——让 agent 能操作钉钉消息/日历/文档/待办/审批等 25+ 服务。覆盖前置检查、npm 安装、OAuth 扫码登录、auth status 验证与常见排障。用户手动调用（/setup-dws）。

- **setup-feishu-cli** — 在一台新机器上配置飞书 CLI（lark-cli，npm 包 @larksuite/cli）——让 agent 能操作飞书消息/日历/云文档/多维表格/邮箱等。覆盖前置检查、安装与更新（lark-cli update）、官方 lark-* 技能包、config init / config bind 配置、OAuth 设备流登录与二维码、auth status 验证及常见排障（含 hermes 误判、缺 scope 等）。日常操作交给 lark-* 官方技能。手动调用（/setup-feishu-cli）。

- **setup-git-bash** — 在装好 Git for Windows 的机器上，把 Git Bash 注册成 Windows Terminal 的 profile（下拉菜单出现 Git Bash 项，可设为默认）。覆盖：检测 Git 安装路径、固定 GUID、settings.json 安全插入（带备份、JSON 校验、幂等）、设默认 profile、验证。装完即结束；日常 bash 操作不经本技能。触发词：Windows Terminal 没有 Git Bash / 终端下拉菜单缺 Git Bash / 把 Git Bash 加进终端。

- **setup-last30days** — 在一台新机器上配置 last30days 研究技能（mvanhorn/last30days-skill，话题深挖：过去 30 天 Reddit/X/YouTube/TikTok/HN/Polymarket/GitHub 社区讨论，ai-daily-brief 的深挖搭档）。覆盖 Python 3.12+ 解析（LAST30DAYS_PYTHON 用户级环境变量，含 pyenv 版本过旧/shim 损坏等坑）、~/.config/last30days/.env 最小配置（SETUP_COMPLETE=true 跳过 setup wizard）、--diagnose 免费源健康检查与 --quick 冒烟、国内网络下 Reddit/网页搜索不可用的替代策略。手动调用（/setup-last30days）。

- **setup-opencli** — 在一台新机器上配置 OpenCLI——让 AI agent 通过 Chrome 扩展桥接操控用户日常 Chrome（带登录态）。覆盖前置检查、npm 安装 CLI、引导安装 Chrome 扩展、opencli doctor 验证、冒烟测试与常见排障（扩展 Reconnecting、daemon 未启动等）。换新机器要配浏览器桥接时手动调用（/setup-opencli）。

- **setup-tapd** — 在一台新机器上配置 tapd-cli（TAPD OpenAPI CLI）——让 agent 能查询/更新 TAPD 需求、缺陷、任务、评论、迭代、Wiki、测试用例等。覆盖 exe 获取（官方 cnb.cool 发版页）、用户级环境变量三件套（TAPD_API_ENDPOINT / TAPD_TOKEN / TAPD_WORKSPACE_IDS）、只读命令验证与排障。用户手动调用（/setup-tapd）。

- **setup-tencent-docs** — 在一台新机器上配置腾讯文档（docs.qq.com）访问——安装官方 tencent-docs 技能、配置 TENCENT_DOCS_TOKEN 用户级环境变量、API 连通性验证与排障。无本地 CLI，认证走个人 token。用户手动调用（/setup-tencent-docs）。

- **ssh-key-setup** — 在一台新机器上生成一对 SSH 密钥并登记到多个远端 git 服务（gitLab、GitHub、Gitee 等）。每台机器只生成一次密钥，同一把公钥可登记到任意多个远端；最后 ssh -T 验证每个远端连通、清除 https 残留凭据。换新机器要配 git SSH 时手动调用（/ssh-key-setup）。

- **sync-pstack** — 同步并重建 Gitee 上的 pstack 自洽 agent 版（theshyxin/pstack 的 main），再把最新版装到本机各 agent。main 由 base（backnotprop/pstack 的 harness 中立镜像）加定制层生成：把与 matt 冲突的 tdd/teach 改名为 tdd-pstack/teach-pstack 并重写 pstack 内部全部引用，默认 harness 从 Cursor 改为通用 agent（~/.agents/）。支持 --dry-run / --no-install / --agents。用户手动调用（/sync-pstack）。

- **sync-workbuddy** — 把技能仓库的本地克隆同步（复制覆盖）到 WorkBuddy 的 ~/.workbuddy/skills/。npx skills 暂不支持 workbuddy agent，故用直接复制；只增改、永不删除目标目录中已有技能。适用于改完 skill 后同步、新电脑初始化 WorkBuddy 环境。

### thinking — 思维与澄清

- **ask-wx** — 问该用哪个技能或流程。A router over the skills in this repo's main flow. 当用户说「该用哪个」「ask-wx」「从哪开始」「这个情况用什么技能」，或面对多个相似技能拿不准时触发。

- **bidirectional-steelman** — 在两个方向之间难以决策时，分别构建最强论证、揭示适用条件和关键分歧，并只问一个最可能改变结论的问题；适用于真正的二选一或双方向决策。

- **claim-fact-check** — 把观点、结论、数据或方案拆成可验证事实、推理结论与价值判断，通过联网证据核查事实并审查推理链；适用于用户询问某种说法是否可信。

- **closed-loop** — 把一件事逼到真正闭环：动态体检差距清单（排序 + 指定首选）、每一步带推荐推进、曳光弹端到端拿证据。约束 AI——宣布完成必须附证据。用户手动调用（/closed-loop），当你要确认「这事真的完成了吗」时用。

- **cn-brief-wx** — 当用户被 agent/大模型的英文步骤、工具调用或输出搞晕、跟不上时，用中文复述"刚才做了什么、为什么、现在到哪了"。触发：用户说"中文说一遍""刚才干了啥""用中文复盘""我跟不上""这都英文看不懂"，或一段英文密集的工具调用/输出后用户流露困惑。仅做中文汇报，不替用户改方向、不自动继续任务。

- **cognitive-expansion** — 基于维果茨基「最近发展区」的每日认知拓展：判断用户现有认知边界，选一个略高于当前水平、经引导和独立思考能理解的主题，写一篇有案例、反问、跨学科联想、可核实引用、防重复并附 3 道非开放检验题的拓展文章，可按需改为交互网页/科普视频/连环画。用户说「每天给我写一篇打破认知盲区的文章」「用最近发展区给我推荐今天学什么」时使用。

- **consensus-check** — 共识审计：grill、访谈或长讨论结束后，把双方达成的共识逐条罗列并具体化到可检验的细节，暴露隐藏的模糊点。用户手动调用（/consensus-check），想确认「我们真的对齐了吗」时用。

- **cross-domain-solution-transfer** — 把用户困境抽象为跨行业的底层问题，从历史案例和至少三个相距较远的领域寻找可迁移机制，再翻译为低成本可逆实验；适用于本领域常规解法已经失效的场景。

- **dual-layer-explanation** — 用生活化小白版和准确专业版两层解释同一概念，并建立术语映射、误解提醒和理解检查；适用于学习陌生概念或从听懂过渡到真正理解。

- **first-principles-rebuild** — 把问题拆回已确认事实、未经验证的假设、真实目标与资源约束，暂时放下行业惯例并重新推导可行路径；适用于补丁累积、路径依赖或现成方案失效的复杂问题。

- **goal-recall** — 强制回忆锚点：重读对话开头找回最初目标与步骤计划，用对话中的实际工作证据对照出「已完成/进行中/卡住/未开始」，输出状态卡后立即继续干活。用户说「回顾目标」「goal」「跑偏了」「我们在干什么」「想想当初」「现在到哪一步了」时使用；模型自查发现当前讨论远离原始目标时也应主动调用。不落盘——对话历史是唯一真相源，每次回忆从现场重建。

- **grill-one** — 单问版 grilling。用于把用户的计划、决策或想法通过追问打磨清楚，但每轮只问一个问题，避免一次抛出多个问题。适合用户明确要求“一次只问一个问题”或希望更慢、更聚焦的设计访谈。

- **grill-one-with-docs** — 单问版 grill-with-docs。一轮一问把计划或设计打磨清楚，同时随手沉淀文档（ADR 与术语表）。用户手动调用（/grill-one-with-docs）。

- **handoff-wx** — 把当前对话压缩成交接文档，供下一个 agent 会话无缝接手。适用于任何场景（开发/调研/写作/协作），不限代码。用户说"交接""handoff""存个交接文档""下个会话继续"时使用。用户手动调用（/handoff-wx）。

- **hidden-talent-discovery** — 通过最多10个主问题，从早期经历、无意识胜任区、能量模式、反复被批评的特征与羡慕线索中探索可迁移天赋，并生成有经历证据的个人天赋说明书。

- **horizontal-vertical-research** — 沿历史演化的纵轴与同类比较的横轴，对产品、公司、人物、技术、行业或事件开展可追溯深度研究；适用于需要证据、时间线、对比表和未来路径判断的研究任务。

- **lean-describe-wx** — 用户描述一个东西但信息不足以开工时（丢截图说「加个类似的功能」「帮我看看这个」、描述含糊就要你干活），立即回一组 lean 引导词让用户一轮填空锁定对象，再组装成可复制给任何 agent 的结构化描述；任何领域通用。用户说「引导词」「帮我把这事说清楚」「/lean-describe-wx」时也触发。

- **life-design-blueprint** — 通过6到9个主问题梳理健康、工作、娱乐、爱、人生观与能量模式，区分重力问题和可设计问题，生成三个五年人生版本及低成本原型行动。

- **loop-driver** — 环式自进化调度器。把任务逼成一个自我改进的循环：收集目标 → 按经验选 skill 组合 → 执行 → 用闭环信号记分 → 沉淀到 ledger 并调权重 → 等下一个目标，一圈比一圈选得准。人只在无共识决策和红线处被拍板。说"转起来""跑一整个循环""让 loop 转一圈"时手动调用（/loop-driver）。

- **minimum-viable-experiment** — 把纠结中的决定转化为低成本、可逆、短周期的最小实验，用现实反馈验证最关键假设；适用于继续分析也难以增加确定性的选择或想法。

- **multi-expert-consultation** — 为复杂问题选择三个真正互补的专业视角，让各视角独立提出路径并互相质疑，最后综合方案、条件、风险和第一步；适用于跨学科问题，不用于模拟真实人物发言。

- **next-step** — 规划"下一步做什么"：做完一段事或卡住时，列出 3-5 个带价值/代价/何时选/可照做动作的下一步并标出性价比最高者。用户手动调用（/next-step）。

- **playbook** — 领域专家路线：先给 2-3 个候选行家角色让用户拍板，再按该行当手册给当前局面一条带顺序、完成标准、坑位预警的推荐路线。手动调用（/playbook），方向已定、想知道「行家会怎么走」时用。

- **retro-wx** — 复盘一次编码会话（中文版，支持复盘任意 harness 的历史会话）。

- **reverse-example-deconstruction** — 从用户提供的优秀产品、网页、方案、流程、数据看板或其他成品中反向拆解其有效机制，并生成可迁移规律、执行清单和练习；适用于模仿学习，不适用于没有具体范例的泛泛建议。

- **show-me-wx** — 通用结果导览——AI 长时间工作后，把已完成工作的 shape 摊给用户看：做了什么、产出了什么（文件/URL/目录/图）、按目的推荐游览路线。不限代码，调研/开发/部署/写作都适用。用户说"show me""给我看看成果""这都做了啥""导览一下产物"时使用。用户手动调用（/show-me-wx）。

- **socratic-question-diagnosis** — 通过逐个提问、每轮只问一个问题的苏格拉底式澄清，帮助用户从混乱困惑中找到真正值得回答的问题；适用于问题尚未定义清楚的场景，不用于直接回答简单明确的问题。

- **wait-what-wx** — 停。上一句没说清——重讲一遍。

- **where-am-i-wx** — 迷路就喊"where am i"——画出当前任务/对话的决策地图：走到哪了、还有什么路、每步该懂什么。

### research — 调研与信息

- **ai-daily-brief** — 一次性生成「AI HOT 每日新闻 + GitHub 热门仓库 + Star History 月报」中文简报。用户说"今天AI圈新闻""AI每日简报""AI HOT""github热门仓库""AI圈动态"时使用。AI 新闻走 aihot.news 匿名只读 API，GitHub trending 走 github.com/trending（WebFetch），Star History 走其 newsletter RSS，均免 API Key。支持「今天(24h)」「本周(7d)」「最热(hot-topics)」三种模式。

- **article-fetch-wx** — 文章发现与抓取：按公众号/作者/关键词找文章列表并批量抽取全文——公众号用搜狗微信（www.sogou.com/iweixin）或网易/搜狐等镜像找近期文章，anysearch extract 读正文，反爬页面用 opencli browser 兜底；镜像不覆盖全量历史。用户说“抓某公众号/某作者的文章”“找几篇文章全文”“批量读文章”时使用。

- **bookpipe** — forcoder.net → suufun.com 加速 → book-to-skill 转换的每日书籍流水线，下载到 skill 全链路闭环。带 URL 跑单本（下载+解压+即记账）；不带参数抓今日书目并分级预勾选（AI/编程默认勾选，MP4 永不自动）；status 三态查漏单（下载未转/已转未提交/已闭环）；转换默认值已固化（technical+study、落 book-skills、scan/validate 绿、登记、commit），不再每次询问。浏览器操作走 opencli session bookpipe（认证在浏览器，脚本零凭据），hCaptcha 暂停等人工。

- **consensus-tech-research** — 基于已达成的设计共识，调研并比较适合的技术库、包或框架，输出有证据支撑的技术选型报告与推荐结论。在 grilling、grill-me 或 grill-with-docs 达成共识后，需要技术调研、框架比较、依赖选型，或为 to-spec 准备技术决策时使用。

- **dsh-plugin-brief** — 一次性生成「DSH 插件动态 + 周下载热榜」中文简报。用户说"DSH插件新闻""DSH插件动态""dsh插件热榜""最近有什么新插件""插件市场有什么新的"时使用。动态走 awesome-dsh-plugin 目录 index.json（三镜像源轮询），热榜走 npm 官方下载量 API，均免 API Key、匿名只读。支持「今天(24h)」「本周(7d，默认)」「30天」三种窗口。ai-daily-brief 的姊妹篇。

- **find-capability** — 任务缺少工具/能力时自动去 ai-powered 与 GitHub 找替代（不局限 CLI：MCP server、Agent Skill、AI Agent、AI 工具、CLI、库/SDK、插件、API/云服务、Prompt 等都可以）：先查本机已装与现有技能，ai-powered MCP 搜 MCP/Skill（并用网站筛选 Platform/Pricing/Runs/Skills 等维度缩小范围），GitHub 搜未被收录的 CLI/库/插件/MCP/Skill（按 star、活跃度与 agent 友好度筛），必要时用 last30days 补最近 30 天 X/社区信号；选型/落地时检查原仓库或工具自带的官方 skill 并一并推荐/接入；给出 2-3 个候选和推荐，经用户确认后按客户端落地安装（skill 走 cn-skills/npx skills，MCP 写配置，CLI/库按 README 官方方式并验证）。当当前 agent 做不了某一步——没有对应 CLI/工具/依赖、没有可用 MCP、没有合适的 skill、需要访问没有 API 的数据、现有工具报错或能力不够，或用户问「有没有 X 的工具/能不能做 Y/有什么替代品」时自动加载。不用于能力已具备的普通编码或改 bug 任务。

- **firecrawl-usage** — Firecrawl 抓取服务的 agent 使用元工作流。何时用（批量 crawl 整站、search 全文返回、changeTracking 页面监控、Alexandria 结构化数据源）、三层接入（零安装 npx / login 解锁 / Local 版）、CLI 速查、实测坑。触发词："firecrawl"、"抓取"、"整站爬"、"批量抓网页"。与 web-reader-wx 分工：单页读取走那个路由器，本技能管 Firecrawl 产品线。不搬运 API/SDK 细节——运行时以 CLI help 和官方文档为准。

- **oss-contribute** — GitHub 开源贡献第三步：fork → 改 → PR。在 <root>/<owner>/<repo> 工作区建分支、实现 oss-triage 选出的 issue 改动、本地验证、push 到自己的 fork、按上游 CONTRIBUTING 开 PR，并在 review 后跟进。fork、push、开 PR、issue 留言等改动 GitHub 共享状态的操作一律先征得确认。触发词：「提 PR」「贡献到 <repo>」「把 #<n> 做掉」。

- **oss-finder** — GitHub 项目发现：按贡献 / 选型 / 学习三种意图搜索、评估、推荐。贡献意图用 gh CLI 按默认画像搜候选并打分，产出候选清单（后续走 oss-triage）；选型和学习走「web 发现社区共识 → gh 验证硬指标」两段式，选型产出对比决策表，学习产出带阅读路径的推荐。触发词：「找开源项目」「有什么项目可以贡献」「帮我找个开源项目」「找个库用」「推荐个工具」「想读好代码」「学架构看什么源码」；贡献意图已指定仓库时不要用本技能，直接走 oss-triage / oss-contribute；选型 / 学习意图指定了仓库时本技能接，跳过发现段直接评估。

- **oss-triage** — GitHub 开源贡献第二步：选 issue + 读代码。给定目标仓库（用户指定或 oss-finder 选出的候选），用 gh CLI 拉取候选 issue（good first issue / help wanted），筛选出「未分配、无关联 PR、仍有效」的可接 issue，浅克隆到 <root> 读代码，验证 issue 现状并给出「选题 + 改动方案」。触发词：「给 <repo> 挑个 issue」「这个项目能做什么」「看看这个 issue 能不能接」。

- **research-wx** — 针对高信任的一手来源调研一个问题，并把发现作为 Markdown 文件存进仓库。当用户想调研某个主题、收集文档或 API 事实、或把阅读功课委派给后台 agent 时使用。

- **source-trace-wx** — 在 agent 回答之后，追踪这条回答的原始依据与来源。当用户说“查出处”“show sources”“原始依据在哪”“这条回答的来源是什么”或想核实用以支撑某条回答的网址/文档时使用；先列出对话里 agent 真实读过的来源，再对没有出处的 claim 去一手来源补查，并写成 Markdown 文件。

- **web-reader-wx** — 网页读取工具路由器：在 WebFetch、lightpanda MCP、opencli browser 之间按任务性质一次选对。抓取/读取网页内容、JS 渲染页面、网页截图、网页交互（点击/填表）、WebFetch 失败换工具时使用。

### workflow — 交付流程

- **branch-management** — 通用 Git 分支管理操作技能。用于在当前仓库中新建 feature 分支、同步 develop、提交并 push、MR 前检查、合并后清理分支。分支名默认 feature/<initials>-YYYYMMDD-<task>，initials 从 git config 读取（skill.initials），不硬编码用户身份。提交前校验作者邮箱（skill.email），不一致则拒绝提交。会主动执行低风险 Git 操作；历史重写、远端删除、生产分支相关动作需明确确认。

- **doc-append-log** — 维护"只追加、不改写"的项目文档/日志历史机制：每次变更新建 YYYY-MM-DD_主题.md，并用 INDEX.md 时间线索引串联，供 CodeBuddy / Claude Code / Codex 等智能体阅读完整历史。当用户说"记录一下""写个日志""追加文档""整理文档历史""建个 docs 索引""把这次改动记下来"时使用。model-invoked。

- **domain-modeling-wx** — 构建并打磨项目的领域模型。讨论代码库术语、写/改 GLOSSARY.md（术语）、CONTEXT.md（关系/对话/歧义）或记录 ADR 时使用。GLOSSARY.md 与 matt 的 domain-modeling 完全兼容；CONTEXT.md 是 wx 扩展层。

- **pathfinder** — 拒绝许愿的任务找路手册。当任务不知道怎么下手、缺工具缺依赖、被用户要求「想办法」「找路」「别放弃」、或你准备说「做不到」之前使用——系统性穷尽途径：盘点现有弹药 → 写缺口清单 → 找开源复用 → 造 → 带证据回报。

- **step-card-wx** — 生成保姆级测试/操作步骤卡，让不看代码的人也能照着走并把结果交回判定。基础档=通用操作指引（分步+命令原文+说明）；验收档=叠加排雷第0步+每步预期结果+测试者/判定者分离闭环。用于"给我测试步骤""怎么测""写个操作指引""验收步骤卡"等场景。

- **verify-manual-after-implementation** — 在 to-spec -> to-tickets -> implement-spec 或类似实现流程完成后，生成可人工打开网站/API/CLI 执行的验收手册。用于用户要求“生成测试手册”“手动验收”“怎么打开网站测试”“implement 完之后验收”“写一份手动测试指南”“补 dev.sh 后生成验收手册”等场景。会审计当前仓库、必要时创建 scripts/dev.sh，并输出 docs/verification/manual-test-guide.md；手册中的验收步骤采用结构化「操作」约定，可被 verify-run 技能直接照单自动执行。

- **verify-replay** — 在 verify-run 验证报告全绿后，把本次执行过程固化为 YAML 回放清单，供后续 agent+opencli 快速回归重放。用于用户要求"固化回放""生成回归清单""把这次验证存成可重放的""以后一键回归"等场景。报告有 fail 时拒绝固化。

- **verify-run** — opencli 驱动的通用自动验证执行器。三档输入自动探测：有验收手册则照单执行；有仓库无手册则轻量审计现场推导验证步骤；只有 URL 则探索式驱动。产出带证据（截图/API 响应/控制台错误）的 Markdown 验证报告。用于用户要求"自动验证""帮我跑一遍验收""验证这个网站能不能用""执行验收手册""回归验证一下"等场景。

- **worktree** — 通用 Git worktree 隔离工作技能。用 git worktree 做目录级任务隔离：从基线分支切 feature 分支到主仓库旁的 .wt-<短任务名> 目录、在 worktree 里开发提交、合并后清理 worktree 与分支。支持多 worktree 并行与归属盘点（不碰别人的工作现场）。分支命名、基线判断、提交规范沿用 branch-management 技能。一切删除动作执行前必须先向用户确认。

### design — 设计与可视化

- **astryx-usage** — Meta 开源设计系统 Astryx 的 agent 使用元工作流。何时用（前端/UI 任务且项目未装 Astryx 时建议 init）、五步工作流（build → template → component → doctor --built 交付门禁）、agent 向 CLI flag（--json/--dense/--zh）、实测坑。触发词："astryx"、"搭页面"、"做 UI"、"新建页面"、"设计系统"。明确不覆盖组件 API——运行时以项目 AGENTS.md 和 astryx docs/search 为准。

- **excalidraw-diagram** — 手绘风 Excalidraw 图生成技能——把自然语言或结构化需求变成 .excalidraw 文件与可分享链接。基于 excalidraw-cli（npx 首次自动下载）生成流程图、关系图、思维导图、架构图、数据流图、泳道图、类图、时序图、ER 图共 9 类，内置「图要论证不是陈列」方法论与配色单一真源。仅显式调用 /excalidraw-diagram 时触发。

- **image-to-svg-flowchart** — 把已有的流程图/架构图/泳道图截图或图片，还原成可编辑的矢量 SVG + 单文件交互 HTML。先用视觉读图理解结构，再用 OpenCV(cv2) 辅助检测节点/色块坐标并生成 debug 叠图校验，然后编写通用 layout JSON 渲染 SVG/HTML；支持节点点击显示节点标题/阶段/泳道、默认 100% 完整展示、Ctrl+滚轮/按钮缩放和拖动平移。适用于用户提供流程图图片并要求「照着这张图重画成 SVG / 可编辑流程图 / 交互流程图 / 还原流程图」；不用于凭空画图或业务数据映射。

- **modern-web-guidance-usage** — Google 官方 Web 现代化指导工具（Chrome/Edge/Firefox/MDN 联合维护）的 agent 使用元工作流。何时用（写 Web UI/CSS/客户端 JS 前查最佳实践、扫描旧代码现代化机会）、CLI 三入口（search/retrieve/legacy-scan）、实测坑、与 astryx-usage/firecrawl-usage 的边界。触发词："modern-web-guidance"、"web 最佳实践"、"legacy-scan"、"现代化扫描"、"过时写法"。不搬运 262 条指南内容——运行时以 CLI 输出为准。

- **opengame-gui** — 做游戏 UI / 游戏界面设计时，用 OpenGame Game UI Database（MCP server `opengame-gui`，工具 `mcp__opengame-gui__*`）按游戏、屏幕类型、美术风格、品类、平台、年代、视角找参考画面与整套界面。自动触发：用户要做游戏 HUD、主菜单、背包、地图、技能树、角色选择、商店、任务、结算、设置等界面，或说「参考某某游戏的界面」「游戏 UI 灵感」「游戏界面风格」「找几个游戏 UI 参考」；也用于为 Sheet / Figma / Web 游戏界面设计收集视觉参考。工具不可用时按 references/setup.md 接入。不用于电子表格；参考图是 AI 生成的概念图，不是真实游戏截图。

- **tui-diagram** — TUI 终端字符画图技能——用 Unicode 盒线字符（┌─┐│└┘ → ▼）在 Claude Code / CodeBuddy 等纯终端 Agent 里直接画流程图、架构图、时序图、状态机、层级树、对比矩阵、数据条、UI 线框、时间线。仅显式调用 /tui-diagram 时触发；被调用时自动分析当前对话上下文选最合适的图型。用户说「存下来」时把图追加到工作目录根部的 diagrams.md。

- **visualise** — 在对话中直接渲染内联交互式可视化——SVG 图、HTML 组件、图表、讲解图。当用户要求画图、做图、画流程图、架构图、数据可视化、UI mockup，或说'画个图''show me''draw''map out''visualize''diagram'时触发；即使没明说，只要主题有空间/顺序/系统性关系、用图比文字更清楚，也应主动使用。

- **webshot** — 把 HTML（文件/字符串）或 URL 用系统已有浏览器（Edge/Chrome/Chromium/Brave 自动探测）无头渲染成 PNG 截图。用户说「截图」「HTML转图片」「网页截图」「把这个页面出成图」「README 配图」「生成分享图」「图表截成 PNG」时使用。零依赖零安装——只探测本机已有浏览器，全没有才报安装指引。支持宽高、2x 缩放、等待 JS 渲染（图表类页面）。

### teaching — 学习与讲解

- **eli5-zh** — 用符合特定受众理解水平的方式，解释任意主题、代码、概念或报错。当用户说「用五岁小孩能懂的话说」「ELI5」「给我经理解释一下」「给五年级学生讲讲」「讲给外行听」「用大白话讲」「给我妈解释这个错误」「给设计师简化一下」，或要求向某个具体的人/人群解释事物（如「给我老板讲讲」「怎么跟我老婆说清楚」），或想按某个层级理解某事物、面向非技术受众求解释时触发。即便是不完整提及，如「给我老婆讲」「告诉我老板」，也应触发本技能。

- **guided-book-reader** — 带读英文技术书 PDF 的工作流 skill。用于用户想认真阅读一本英文技术书、论文集或长篇 PDF，并希望 Codex 先读取和解析 PDF、转成 txt、按章节拆分，然后用中文为主的 teach 风格逐小节讲解、出选择题检查理解，并把每节阅读总结追加到 notes markdown。

- **learn-by-doing** — 项目驱动式技能学习：通过做出一个真实东西来习得实操技能（学 Rust、学 K8s、学某框架）。Agent 负责设计与写码并逐段讲解，用户带着「看懂每个动作」的目标旁观学习，每阶段以一个亲手小改动验收（可查资料，代码自己敲）。触发词：「带我做项目学 X」「learn-by-doing」「用项目带学」「我想做出来一个 X」 。不适用于概念型学科的地图式理解（那是灌料+心智模型的领地）。

- **learn-by-minimal** — 用「定位 → 最小实例 → 逐部件扩展 → 全景可视化」的方法，带用户学会任何可拆解的知识或系统。当用户想学某个框架/库/算法/协议/业务流程/概念，并希望从最小可运行或可体验的 demo 起步、一步步搞懂每个部件、最后看到整体结构时使用。触发词：「教我 XXX」「用最小 demo 学一下 XXX」「从零带我学 XXX」「一步步学 XXX」「最小实例学 XXX」「learn-by-minimal XXX」。也适用于「我想搞懂 React/Vue/TCP/快速排序/下单链路…是怎么搭起来的」这类诉求。非适用：纯事实查询、代码调试、一次性问答、无需结构化渐进学习的简单问题。

- **learn-kit** — 学习包生成器（一个 skill，两种模式，默认速通包）：**速通包（sprint，默认）**把任意主题做成固定 6 模块 + 15 前测/15 后测的 Excel 学习包，并自动补一份单文件交互式学习主页 HTML（另可选 Word 手册、PPT 汇报、思维导图、海报、真实附件与 zip）；**学习蓝图（blueprint）**用 Learning Blueprint 定义能力节点/诊断/练习/掌握证据/来源，生成单文件交互 HTML、Word/PPT/Excel，支持来源质检、旧包迁移与真实学习者试点。用户手动调用（/learn-kit）；未指定时走速通包，明确需要蓝图能力时切学习蓝图。想把主题做成可自测、可练习、可复习、可追溯的学习资料时用。

- **mental-map** — 领域地图师：攻克概念型学科的三阶段学习法——全量灌料（材料清单确认制）→ 画地图（专家心智模型 + 根本性分歧 + 共识/开放问题，产出独立可复习的 map.md）→ 自测陪练（鉴别题逐题问答，答错触发追问纠错）。触发词：「帮我攻克」「画出这个领域的地图」「48小时学完」「mental-map」。不适用于实操型技能和单点概念澄清。

- **socratic-tutor** — 自适应教学 skill，根据用户实际理解水平动态调整讲解深度。 当用户想学习某知识、要求适合自己水平的解释、或接触新话题时触发。 触发词："教我"、"我想学"、"解释一下"、"我不懂"、"怎么理解"、"什么是"、"帮我理解"、 "我是新手"、"入门"、"深入讲讲"、"讲简单点"、"讲深入一点"、"学习"。 面试触发词："来一轮面试"、"面试模式"、"考考我"、"challenge me"、"面试"。 当用户提出一个知识性问题时，也可以触发——先提供简要回答，然后主动询问是否想深入了解。 不适用于：代码调试、文件操作、项目管理、纯事实查询（无学习意图的请求）。

### personal — 个人与记忆

- **agent-memory-sync** — 把本机各 AI agent（codebuddy/Claude Code/Codex/DSH/WorkBuddy 等）的历史记忆扫描出来、增量导入 engram 持久记忆库，并生成用户级 AGENTS.md 记忆指引。覆盖：混合扫描（内置适配器 + 兜底特征扫描 + 人肉勾选）、按工作区分库（project 名自动推断）、增量同步（内容指纹对比只灌新增变更）、首跑对账已有条目、AGENTS.md 指引段幂等更新、跨项目纪律类记忆 global scope 约定。用户手动调用（/agent-memory-sync）。换新机器迁移记忆、定期同步、接入新 agent 记忆源时用。

- **engram-usage** — engram 记忆库日常使用手册。当要往 engram 存结论/决策/踩坑、判断一条信息值不值得存成记忆、或需要查重/合并/时间线等高级操作时使用。装机/升级/接入走 /set-engram；分库与触发纪律见 ~/.agents/AGENTS.md（缺失则提示用户先跑 /set-engram 写入）。

- **interview-coach** — 面试备战教练，通过知识梳理、问答练习和全真模拟三种模式帮求职者系统准备面试， 覆盖技术面试（算法、系统设计、编码）和行为面试（STAR、文化匹配）。 触发词："帮我准备面试"、"面试准备"、"考考我"、"来一轮模拟面试"、"模拟面试"、 "帮我梳理考点"、"明天面试"、"面试模式"、"准备面试"。 当用户提到在准备某公司面试时也应主动触发。 不适用于：纯知识问答、简历修改、职业规划咨询。

- **upward-networking** — 设计真诚、克制、可执行的向上社交和高价值关系经营动作，支持邀约、请教、跟进、复盘，以及可选的 Obsidian 笔记草稿。想走向上社交流程时手动调用（/upward-networking）。

- **weekly-report** — 把多人的例会全文（如钉钉/飞书导出的周会记录）整理成单人周报邮件正文。 自动提取指定成员（默认 王鑫）的「本周内容/本周进度」与「下周计划」， 并基于本周工作（含自学的新技术）起草「新技术/个人思考」一段， 输出带主题行的三段式邮件正文，可直接复制发送。要把例会记录整理成周报时手动调用（/weekly-report [成员名]）。

- **wx-flow** — 王鑫个人全任务流程驱动器（适用于所有代码任务，不限仓库）。 五个阶段：需求澄清（grill）→ 隔离判断（worktree 硬裁决）→ 开发 → 收尾验证（按改动类型分流提示）→ 提交 + 清理（三档停靠：只提交 / 提交+push / 完整 MR，兜底只提交，升级由用户触发）。AI 领路， 每个阶段收口处停下等用户拍板后再进下一阶段。 要跑完整代码任务流程时手动调用（/wx-flow）。动机：并行 agent 会话共用一个工作区时， 未提交改动会被另一会话的 git 操作清掉——隔离判断前置到动工之前。

### devops — 平台运维

- **dst-change-handoff** — dsh-tui（含 dst / fork 版）改动的收口门与交接文档：每当可能弄坏这个包——覆盖运行时副本、换构建、升级依赖、改渲染/输入/渠道/设置、准备宣布完成——先写/更新一份自包含 MD（改了什么、验证跑到哪、哪些没验、怎么退回、判层自检脚本），另一个 agent 拿到这份 MD 就能冷启动排障或接手。自动触发：即将执行或刚执行完上述高风险动作、看到 no dsh-tui row / 混合包 / 版本错位、或用户说「改完了/收口/发布/升级 dsh-tui/fork」。装与升级的机械步骤在 /set-dsh-tui-fork。

- **gitlab** — GitLab 平台操作技能，覆盖任意 GitLab 实例的全部远端交互：MR 生命周期（创建/查看/合并/关闭/rebase）、reviewer/assignee、labels/milestone、approve 与评论讨论；以及 REST API 调用（curl + PRIVATE-TOKEN）、CI pipeline 查询、tag/发布操作、分支保护（protected_branches 禁直推）、token/凭据获取。凡是涉及 GitLab 实例、GitLab API、MR、pipeline、tag、分支保护、凭据的任务就用本技能。本地 git 流程（建分支 / commit / push）见 branch-management。

- **npm-publish** — 把本地 npm 包发到 registry.npmjs.org 的完整流程（首次配置 + 日常发包，同一个技能内两段）。覆盖：镜像源与官方源的区分、npm adduser 设备授权登录、passkey/WebAuthn 2FA（npm 已停用 TOTP 新建）、CI 发版主线（Granular Token + GitHub Actions NPM_TOKEN + release 触发，已实证）、发包前预检（包名占用 / publishConfig / prepublishOnly）、发后验证，以及 ENEEDAUTH / EOTP / 403 / EPUBLISHCONFLICT 排障。触发词：npm 发包 / npm publish 报错 / 新电脑发包 / ENEEDAUTH / EOTP / npm 2FA 没有验证器选项 / 账号要 --otp / GitHub Actions 发 npm。user-invoked：只允许用户手动调用，不得自动触发。

- **repo-init** — 仓库初始化引导器（一次性仪式）。两条路径：新仓库从 0 到 1 （init → 远程 → 分支模型 → 脚手架 → 点亮 → 保护）；存量仓库只补缺。 说「初始化仓库 / 新建仓库」或「给这个仓库补规范」时手动调用（/repo-init）。

- **troubleshoot-deepexiworks** — 滴普works（DeepexiWorks 2.0 桌面端）排障：默认只读取证，按启动时间线定位卡点，再处理卡在「正在启动本地服务…」、登录/账号恢复失败、本地服务 host 退出或超时、插件/profile/技能加载异常、启动报错或页面白屏。自动触发：用户说滴普works/DeepexiWorks 进不去、一直转圈、打不开、启动失败、登录不上、插件异常；也可手动 /troubleshoot-deepexiworks。Windows + 2.0 已实测；macOS 与 1.5.x 仅作未验证兼容提示。

### meta — 技能与文档工程

- **skill-curator** — 维护本技能市场的 plugin.json / README 与磁盘上 skills/ 目录三者一致。注册新 skill、移除旧 skill、重同步漂移的元数据。改动文件后自动 git commit（git push 由用户手动触发）。新建/改动 set-*/setup-* 时按门禁检查工具官方 skill（有则装/同步并验证，无则写明）。要注册/移除/同步 skill 时手动调用（/skill-curator）。

- **skill-iterate** — 迭代打磨一个已存在的 skill：把一次使用中的摩擦（误触发、抢跑、粒度不对、步骤缺失）变成一个小步修改，并同步真相源。文本审计（授权检查/no-op 判定）派全新上下文子 agent 冷眼执行，摩擦取证与改法拍板留主会话。用于用户说「这个 skill 又踩坑了」「改一下 XX skill」「skill 触发不对」，或复盘/评审发现某 skill 需要修订。

- **writing-for-agents-wx** — 给 agent 写文档时使用：创建或编辑 skill、修改 AGENTS.md 或 CLAUDE.md，或编写任何 agent 会读取的规则/上下文文档。关注点不是产出一致的文本，而是让 agent 每次都走同一套过程。

### 公司（已迁出）

公司内部 dp-* 技能（DeepWorks 工具链：ask-dp / dp-ask-deepworks / dp-ask-teams / dp-eval-run / dp-session-forensics(-cloud) / dp-dev-bootstrap / dp-deepworks-dev-start / dp-knowledge-compile / dp-dth-key-setup / dp-console-admin）**已迁移到公司 GitLab [deepsense/skills](https://gitlab.deepexi.com/deepsense/skills) 的 `wangxin/` 目录**，本仓库不再维护。一键安装：`cn-skills add deepexi/skills/wangxin --copy --yes --global`（需内网权限，见上方「国内安装」的 dp-* 步骤）。

## 目录结构

```
skills/
├── setup/             # 安装 / 接入 / 环境配置技能（36）
│   ├── bot-skill-sync/  # 本地技能同步到 bot 宿主（list 对比 / push 覆盖保护 .env / remove 软删备份）
│   ├── cnb-token/  # CNB 访问令牌初始化（PAT 创建+持久化，建仓前置）
│   ├── gitlab-runner-provision/  # GitLab Runner 新机器部署（SSH→Docker→Runner→CI 跑通）
│   ├── machine-snap/  # 机器级环境快照（CLI+MCP+PATH → manifest，新机 restore）
│   ├── rust-windows-setup/  # Windows 上稳健安装 Rust 工具链（含 C 编译器依赖，如 rusqlite）
│   ├── set-ai-powered/  # ai-powered.com 目录 MCP 接入 DSH（4 工具 / 代理坑 ~/.dsh/.env / 写 profile 校验）
│   ├── set-douyin-open-cli/  # 抖音开放 CLI：免 Node 安装 + 扫码授权（begin/complete）+ scope 写权限告知 + Windows 无 self update
│   ├── set-dsh-models/  # DSH 模型路由配置与排障（patch 模板 / 两行 schema / 症状速查 / 禁用内置官方路由 / orca acp 特例）
│   ├── set-dsh-tui/  # DSH CLI 安装 + TUI 配置（profile 体系→凭据服务→模型 patch→权限→TUI 插件豁免安装）
│   ├── set-dsh-tui-fork/  # dsh-tui hard fork 安装/更新/跟随/回滚（fork-main 产品线，tarball 发布）
│   ├── set-dsh-tui-panels/  # 侧栏面板四件套（GitHub/GitLab/Gitee/CNB 收件面板安装与配置）
│   ├── set-engram/  # engram 安装/升级 + 多 agent 接入（CLI/MCP，doctor 验收）
│   ├── set-excel/  # 通用 Excel 技能与 learn-kit 附件/海报前置：Python 库 + 官方 xlsx 技能（learn-kit xlsx 已改用 OfficeCLI）
│   ├── set-freefall/  # Freefall Windows 预览版：MSI 校验安装 + tokenhub 模型网关配置 + dry-run/Background 验证 + 语音现状
│   ├── set-lightpanda/  # Lightpanda Browser MCP 服务器部署（镜像搬运→容器→Nginx 反代+白名单→接入→验收→升级）
│   ├── set-mindlm/  # Mindlm MCP 安装/接入（DSH/Claude/Codex/CodeBuddy）+ JSON-RPC 冒烟
│   ├── set-officecli/  # 新机 OfficeCLI：release+SHA256 → ~/.local/bin → base+10 专项 skill → docx/xlsx/pptx 冒烟
│   ├── set-opengame-gui/  # OpenGame Game UI Database 远程 MCP 接入 DSH（patch + 代理 env + 校验/回滚）
│   ├── set-openmausbot/  # OpenMausBot 服务器部署（镜像离线搬运→登录→隧道→配对→引擎→验收）
│   ├── set-orca/  # Orca 客户端 + 3 个官方技能按需安装（orca-cli / orca-computer-use / orchestration）
│   ├── set-sheet/  # Sheet 桌面端安装/更新 + MCP 接入（DSH/Claude/Codex/OpenCode）+ 官方设计指南技能 + 冒烟
│   ├── set-skill-stack/  # 技能栈目录 + 按需真装（基线/按需两级目录表 + 按需安装器 + 对账）
│   ├── set-video/  # 新机 agent 视频剪辑+配音：splice-cli + edge-tts → splice skill 同步 → SRT 拆行 → 端到端冒烟
│   ├── set-worktrunk/  # worktrunk CLI 一次性安装配置：winget+PATH+shell 集成+Windows 撞名/CoW 说明
│   ├── setup-claude-code/  # 新机器 Claude Code 关键设置：跳过 WebFetch 预检 + 完全权限
│   ├── setup-cli-hub/  # CLI-Anything/CLI-Hub：hub 双分支安装（uv tool / pyenv 直装）+ meta-skill + 冒烟 + 三大坑
│   ├── setup-dws/  # 钉钉 dws CLI：npm 安装 + OAuth 扫码登录（认证自管，零环境变量）
│   ├── setup-feishu-cli/  # 飞书 lark-cli：安装/更新 + 官方 lark-* 技能包 + config init/bind + 设备流登录 + 排障
│   ├── setup-git-bash/  # 把 Git Bash 注册进 Windows Terminal：固定 GUID 幂等写入 + 备份校验回滚 + fragment 备选
│   ├── setup-last30days/  # last30days 研究技能环境配置：LAST30DAYS_PYTHON 解析 + 最小配置 + diagnose/冒烟 + 国内网络替代策略
│   ├── setup-opencli/  # OpenCLI 浏览器桥接配置：CLI + Chrome 扩展 + doctor 验证
│   ├── setup-tapd/  # TAPD tapd-cli：官方发版页 exe + 用户级 env 三件套（endpoint/token/workspace）
│   ├── setup-tencent-docs/  # 腾讯文档：官方技能安装 + TENCENT_DOCS_TOKEN 用户级 env（无本地 CLI）
│   ├── ssh-key-setup/  # 新机器 SSH 密钥初始化 + 多端登记
│   ├── sync-pstack/  # 从 base 重建自洽 agent 版（tdd/teach 改名 + 重写引用 + Cursor→通用 agent）
│   └── sync-workbuddy/  # 技能仓库克隆 → WorkBuddy 技能目录复制同步（含脚本）
├── thinking/          # 思维碰撞 / 澄清 / 自驱调度技能（29）
│   ├── ask-wx/  # 工作流主线路由器：默认 grill-one-with-docs 入口，中后段指向 matt 系
│   ├── bidirectional-steelman/  # 双向钢人论证
│   ├── claim-fact-check/  # 事实核查与推理审查
│   ├── closed-loop/  # 广义闭环驱动器：动态闭环体检 + 可选陪跑 + 曳光弹验证硬门槛
│   ├── cn-brief-wx/  # 中文简报：把 agent 的英文步骤/工具调用/输出翻译成中文复述
│   ├── cognitive-expansion/  # 最近发展区每日认知拓展
│   ├── consensus-check/  # 共识审计：共识清单具体化对账，标 ✅/⚠️/❓ 暴露隐藏模糊点
│   ├── cross-domain-solution-transfer/  # 跨领域借解
│   ├── dual-layer-explanation/  # 双层解释法
│   ├── first-principles-rebuild/  # 第一性原理重建
│   ├── goal-recall/  # 强制回忆锚点（状态卡对照目标，找回最初计划继续干）
│   ├── grill-one/  # 单问版 grilling
│   ├── grill-one-with-docs/  # 单问版 grill-with-docs（访谈+ADR/术语表沉淀）
│   ├── handoff-wx/  # 泛化交接文档：压缩当前对话供下个 agent 接手（temp/tmp handoffs 存储，不限代码）
│   ├── hidden-talent-discovery/  # 挖掘隐藏天赋
│   ├── horizontal-vertical-research/  # 横纵分析法
│   ├── lean-describe-wx/  # 模糊描述快速锁定：lean 引导词一轮填空 + 可携带描述
│   ├── life-design-blueprint/  # 人生设计术
│   ├── loop-driver/  # 环式自进化调度器：收目标→选组合→执行→记分→沉淀调权重，skill 内容不污染
│   ├── minimum-viable-experiment/  # 最小可行实验
│   ├── multi-expert-consultation/  # 多专家会诊
│   ├── next-step/  # 下一步规划：复盘现状 + 3-5 个带价值/代价/何时选的下一步，标出性价比最高
│   ├── playbook/  # 领域专家路线：行家视角给带顺序/完成标准/坑位预警的推荐路线，可多专家会诊
│   ├── retro-wx/  # 会话复盘：七类扫描改环境，支持 grep 五源历史会话，只提议不执行
│   ├── reverse-example-deconstruction/  # 反向拆解
│   ├── show-me-wx/  # 通用结果导览：产物地图 + 图示 + 游览路线（save 可落盘，不限代码）
│   ├── socratic-question-diagnosis/  # 苏格拉底式提问
│   ├── wait-what-wx/  # 没懂就喊停（中文版）
│   └── where-am-i-wx/  # 迷路就喊地图：当前任务/对话的决策定位图（中文版）
├── research/          # 调研 / 选型 / 信息获取技能（13）
│   ├── ai-daily-brief/  # AI 每日简报（AI HOT 新闻 + GitHub trending + Star History 月报）
│   ├── article-fetch-wx/  # 文章发现与抓取（公众号搜狗/镜像列表 + anysearch extract + opencli 兜底）
│   ├── bookpipe/  # forcoder 每日书籍流水线（suufun 加速 + book-to-skill 闭环转换 + 防漏单）
│   ├── consensus-tech-research/  # 基于共识的技术选型调研
│   ├── dsh-plugin-brief/  # DSH 插件简报（插件动态 + 周下载热榜，ai-daily-brief 姊妹篇）
│   ├── find-capability/  # 缺工具/能力时自动用 ai-powered 找替代（search → listing → status → install）
│   ├── firecrawl-usage/  # Firecrawl 抓取服务元工作流（何时用/三层接入/CLI 速查/实测坑）
│   ├── oss-contribute/  # GitHub 开源贡献第三步：fork → 改 → PR（全确认制）
│   ├── oss-finder/  # GitHub 项目发现：贡献/选型/学习三意图（gh + web 两段式）
│   ├── oss-triage/  # GitHub 开源贡献第二步：选 issue + 读代码
│   ├── research-wx/  # 中文版研究：后台 agent 调研一手来源，结论带出处存进仓库
│   ├── source-trace-wx/  # 追踪回答的原始依据与来源（一手来源补查）
│   └── web-reader-wx/  # 网页读取工具路由器（WebFetch/lightpanda/opencli browser 三分流 + 降级链）
├── workflow/          # 交付流程 / 验证 / 工程文档技能（9）
│   ├── branch-management/  # 通用 Git 分支管理操作
│   ├── doc-append-log/  # 只追加文档/日志历史机制（INDEX.md + 脚本，目录无关）
│   ├── domain-modeling-wx/  # 领域建模 wx 版（GLOSSARY 术语层 + CONTEXT 关系层 + ADR）
│   ├── pathfinder/  # 拒绝许愿的任务找路手册（盘点→缺口→开源→造→证据回报）
│   ├── step-card-wx/  # 保姆级测试/操作步骤卡（基础档+验收档）
│   ├── verify-manual-after-implementation/  # 实现后手动验收手册生成（含结构化操作约定）
│   ├── verify-replay/  # 验证全绿后固化 YAML 回放清单
│   ├── verify-run/  # opencli 通用自动验证执行器（手册/仓库/URL 三档输入）
│   └── worktree/  # Git worktree 隔离工作：.wt- 目录隔离、全生命周期、归属盘点
├── design/            # 设计 / 可视化 / 前端技能（8）
│   ├── astryx-usage/  # Astryx 设计系统 agent 元工作流：何时 init + 五步循环 + agent flag + 实测坑（不覆盖组件 API）
│   ├── excalidraw-diagram/  # 手绘风 Excalidraw 图生成（.excalidraw 文件 + 分享链接）
│   ├── image-to-svg-flowchart/  # 图片流程图 → 可编辑 SVG + 交互 HTML（cv2 测坐标 + 通用 layout）
│   ├── modern-web-guidance-usage/  # Web 现代化最佳实践查询+旧代码扫描（search/retrieve/legacy-scan）
│   ├── opengame-gui/  # 游戏 UI 参考检索（OpenGame Game UI Database MCP：按游戏/屏类型/画风找参考）
│   ├── tui-diagram/  # TUI 终端字符画图（Unicode 盒线，9 类图型路由）
│   ├── visualise/  # 内联可视化渲染（SVG/HTML/Chart.js，含 references/ 规范）
│   └── webshot/  # HTML → PNG 截图（浏览器无头渲染，自动探测 Edge/Chrome）
├── teaching/          # 学习 / 讲解技能（7）
│   ├── eli5-zh/  # 用符合特定受众理解水平的方式，解释任意主题、代码、概念或报错
│   ├── guided-book-reader/  # 英文技术书 PDF 带读
│   ├── learn-by-doing/  # 项目驱动式技能学习：通过做出一个真实东西来习得实操技能（学 Rust、学 K8s、学某框
│   ├── learn-by-minimal/  # 用「定位 → 最小实例 → 逐部件扩展 → 全景可视化」的方法，带用户学会任何可拆解的知
│   ├── learn-kit/  # 学习包生成器（默认速通包：Excel/Word/PPT/导图/附件/海报+自动交互HTML；可选学习蓝图：来源质检/旧包迁移/试点）
│   ├── mental-map/  # 领域地图师：攻克概念型学科的三阶段学习法——全量灌料（材料清单确认制）→ 画地图（专家心
│   └── socratic-tutor/  # 自适应教学 skill，根据用户实际理解水平动态调整讲解深度
├── personal/          # 个人 / 记忆 / 职业技能（6）
│   ├── agent-memory-sync/  # 各 agent 记忆 → engram 增量同步（扫描→勾选→指纹增量→AGENTS.md 指引）
│   ├── engram-usage/  # engram 记忆库日常使用手册（查重/合并/时间线）
│   ├── interview-coach/  # 面试备战教练
│   ├── upward-networking/  # 向上社交和高价值关系经营
│   ├── weekly-report/  # 周报生成器（例会全文 → 单人周报邮件正文）
│   └── wx-flow/  # 个人全任务流程驱动器（grill → 隔离 → 开发 → 验证 → 三档停靠提交）
├── devops/            # 平台运维 / 发布 / 排障技能（5）
│   ├── dst-change-handoff/  # dsh-tui 改动的收口门与交接单（自动触发：可能弄坏包的动作；产出一份自包含 MD）
│   ├── gitlab/  # GitLab 平台操作（MR 生命周期 / API·pipeline·tag·分支保护·凭据 / reviewer·assignee / glab→curl 兜底）
│   ├── npm-publish/  # npm 发包：publishConfig 钉源 + 设备授权登录 + passkey 2FA + 发前预检 + 排障（TOTP 已停用）
│   ├── repo-init/  # 仓库初始化引导器（新仓 0→1 / 存量补缺 / 分支保护）
│   └── troubleshoot-deepexiworks/  # 滴普works 2.0 排障（只读取证脚本 + 启动阶段/失败原因/分级修复）
└── meta/              # 技能与 agent 文档工程技能（3）
    ├── skill-curator/  # 技能市场策展（plugin.json / README / 磁盘三者一致）
    ├── skill-iterate/  # skill 迭代打磨：摩擦→小步修改（±10 行），同步真相源，只提议 commit
    └── writing-for-agents-wx/  # 写给 agent 的文档（中文版写作规范）
```

## 后续计划

持续添加新技能，包括但不限于：

- 写作类
- 分析类
- 更多开发工作流类
