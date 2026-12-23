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
> 低频/按需推荐项（asd-ste100 / book-to-skill / rea / agent-reach / CLI-Anything / Orca 三件套 / Impeccable / UI craft / Design taste frontend）不在上面的默认清单里：想用时对 agent 说一声，由随包的 **set-skill-stack** 技能按需真装；下文各小节保留介绍与单独装法。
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

### 教学

- **socratic-tutor** — 自适应教学技能。通过对话探测学习者的理解水平，动态调整讲解深度（术语密度、抽象层级、前置知识假设、例子复杂度），支持任意领域知识。自动跟踪学习进度，持续校准层级。内置**面试模式**（复习第 3 次起自动升级），用挑战式问题做深度检验，支持用户主动发起。

- **eli5-zh** — 像给五岁小孩一样解释（ELI5）中文版。按受众的年龄、学历、职业角色或关系，自动调整讲解的词汇、类比、语气、深度与切入角度，把任意主题、代码、概念或报错讲得任何人都能听懂。触发词如「用五岁小孩能懂的话说」「给我经理解释一下」「给我妈解释这个报错」「给设计师简化一下」。改编自 DreambigOu/ELI5，全中文化并做了适度本地化。

- **learn-by-minimal** — 从最小实例学起。用「最小可运行/可体验实例 → 逐部件点亮 → 全景可视化」的方法，带用户学会任何可拆解的知识或系统（代码框架、算法、协议、业务流程…）。先生成最小 demo 与一张 Mermaid 组件学习地图（按依赖排序），再逐个点亮部件、扩展 demo、高亮地图节点，每步用有深度的选择题/判断题校验理解，最终地图长成完整结构图即全景可视化。进度按主题存于 `~/.learn-by-minimal/<主题>/`，支持跨会话续学。


- **learn-kit** — 把任意主题或资料做成一套「思维导图 + Excel」学习包：先做 15 题盲区自测 → 盲区地图 → 6 模块学习路线 → 实战练习（自动判定）→ 图表实验室（5 种原生图表）→ 概念图解 → 资源链接 → 附件目录（agent 主动探索收集真实资料：网页 Markdown/PDF 快照、原始文件或来源 URL，记录来源与获取日期）→ 15 题后测 → 错题复盘 → 仪表盘；可选 Sheet「一页看懂」视觉海报与 zip 打包。用 学习包配置.json 驱动 scripts/build_pack.py 生成 14/15 个工作表（openpyxl：公式、数据验证、条件格式、原生图表、隐藏答案表、相对路径链接、可选海报嵌入），用 Mindlm MCP 或 /set-markmap 导出离线 HTML 思维导图；含 fetch_attachments.py、verify_pack.py、package_zip.py、pack-schema 参考与 Excel 样例。新电脑先 /set-excel，导图先 /set-mindlm 或 /set-markmap。用户手动调用（/learn-kit）。想把未知主题变成可自测、可练习、可延伸阅读、带真实附件的学习资料时用。
- **mental-map** — 领域地图师。攻克概念型学科（有理论体系、有学术争议的领域）的三阶段 skill：全量灌料（候选材料清单确认制）→ 画地图（提取专家共享的 5 个心智模型 + 3 处根本性分歧 + 共识/开放问题，产出独立可复习的 map.md）→ 自测陪练（10 道区分"真懂与背书"的鉴别题，一次一题，答错触发追问纠错）。产物按主题落盘 `learning/<主题>/`。不适用于实操型技能（学 Rust/K8s 靠动手）和单点概念澄清。user-invoked。

- **learn-by-doing** — 项目驱动式技能学习。通过做出一个真实项目习得实操技能（学 Rust、学 K8s、学框架）：Agent 设计项目并写码、逐段讲解，用户带「看懂每个动作」的目标旁观学习（阶段前置小卡 + 随手提问），每阶段以一个亲手小改动验收（可查资料，代码自己敲，跑通才过关）。项目与学习文件一体落盘（`learning/` 内 plan / cards / reviews）。与 learn-by-minimal 成系列：minimal 管理解，doing 管上手。user-invoked。

### 卡兹克 Prompt

- **bidirectional-steelman** — 在两个方向之间难以决策时，分别构建最强论证、揭示适用条件和关键分歧，并只问一个最可能改变结论的问题；适用于真正的二选一或双方向决策。
- **claim-fact-check** — 把观点、结论、数据或方案拆成可验证事实、推理结论与价值判断，通过联网证据核查事实并审查推理链；适用于用户询问某种说法是否可信。
- **cognitive-expansion** — 基于维果茨基「最近发展区」的每日认知拓展：判断用户现有认知边界，选一个略高于当前水平、经引导和独立思考能理解的主题，写一篇有案例、反问、跨学科联想、可核实引用、防重复并附 3 道非开放检验题的拓展文章，可按需改为交互网页/科普视频/连环画。用户说「每天给我写一篇打破认知盲区的文章」「用最近发展区给我推荐今天学什么」时使用。
- **cross-domain-solution-transfer** — 把用户困境抽象为跨行业的底层问题，从历史案例和至少三个相距较远的领域寻找可迁移机制，再翻译为低成本可逆实验；适用于本领域常规解法已经失效的场景。
- **dual-layer-explanation** — 用生活化小白版和准确专业版两层解释同一概念，并建立术语映射、误解提醒和理解检查；适用于学习陌生概念或从听懂过渡到真正理解。
- **first-principles-rebuild** — 把问题拆回已确认事实、未经验证的假设、真实目标与资源约束，暂时放下行业惯例并重新推导可行路径；适用于补丁累积、路径依赖或现成方案失效的复杂问题。
- **hidden-talent-discovery** — 通过最多10个主问题，从早期经历、无意识胜任区、能量模式、反复被批评的特征与羡慕线索中探索可迁移天赋，并生成有经历证据的个人天赋说明书。
- **horizontal-vertical-research** — 沿历史演化的纵轴与同类比较的横轴，对产品、公司、人物、技术、行业或事件开展可追溯深度研究；适用于需要证据、时间线、对比表和未来路径判断的研究任务。
- **life-design-blueprint** — 通过6到9个主问题梳理健康、工作、娱乐、爱、人生观与能量模式，区分重力问题和可设计问题，生成三个五年人生版本及低成本原型行动。
- **minimum-viable-experiment** — 把纠结中的决定转化为低成本、可逆、短周期的最小实验，用现实反馈验证最关键假设；适用于继续分析也难以增加确定性的选择或想法。
- **multi-expert-consultation** — 为复杂问题选择三个真正互补的专业视角，让各视角独立提出路径并互相质疑，最后综合方案、条件、风险和第一步；适用于跨学科问题，不用于模拟真实人物发言。
- **reverse-example-deconstruction** — 从用户提供的优秀产品、网页、方案、流程、数据看板或其他成品中反向拆解其有效机制，并生成可迁移规律、执行清单和练习；适用于模仿学习，不适用于没有具体范例的泛泛建议。
- **socratic-question-diagnosis** — 通过最多6轮、每次只问一个问题的苏格拉底式澄清，帮助用户从混乱困惑中找到真正值得回答的问题；适用于问题尚未定义清楚的场景，不用于直接回答简单明确的问题。

> 这 13 个是直接复制/改编自数字生命卡兹克的 Prompt：12 个来自社区改写仓库 [liunianlh/kazik-12-prompts-skills](https://github.com/liunianlh/kazik-12-prompts-skills)，`cognitive-expansion` 来自 2026-12-23 文章。出处与权利说明见 `skills/kazik/NOTICE.md`。

### 面试

- **interview-coach** — 面试备战教练。通过知识梳理、问答练习和全真模拟三种模式，帮求职者系统准备面试。覆盖技术面试（算法、系统设计、编码）和行为面试（STAR、文化匹配）。内置 5 家公司情报（字节/阿里/Google/Amazon/腾讯），支持能力图谱追踪、错题本和艾宾浩斯复习计划。进度文件独立存储于 `~/.interview-coach/`，更新 skill 不丢数据。

### 验证

- **verify-manual-after-implementation** — 实现完成后的通用手动验收手册生成器。适用于 `to-spec -> to-tickets -> implement-spec` 后，自动审计仓库、必要时补 `scripts/dev.sh`，并生成 `docs/verification/manual-test-guide.md`；验收步骤采用结构化「操作」约定（open/click/fill/curl/wait 动词 + 预期），可被 verify-run 照单自动执行。
- **verify-run** — opencli 驱动的通用自动验证执行器。三档输入自动探测：有验收手册照单执行、有仓库无手册轻量审计现场推导、只有 URL 探索式驱动；每步 pass/fail 带证据（截图/响应），产出 `docs/verification/verify-run-report.md`。与 verify-manual-after-implementation / verify-replay 成系列。
- **verify-replay** — 验证全绿后的回放清单固化。把 verify-run 跑通的执行过程固化为 YAML 步骤清单（`docs/verification/replay.yml`），重放由 agent+opencli 逐条执行、agent 判定断言；报告有 fail 时拒绝固化（YAML 是执行产物，不是预生成物）。

### 搜索

- **web-reader-wx** — 网页读取工具路由器：按任务性质在 WebFetch（静态最省）、lightpanda MCP（JS 渲染+匿名交互）、opencli browser（真实 Chrome 登录态+像素截图）之间一次选对，附降级链与反模式；含 lightpanda 的部署事实与 opencli browser 分工要点。
- **article-fetch-wx** — 文章发现与抓取：按公众号/作者/关键词找文章列表并批量抽取全文——公众号用搜狗微信（www.sogou.com/iweixin）或网易/搜狐等镜像找近期文章，anysearch extract 读正文，反爬页面用 opencli browser 兜底；镜像不覆盖全量历史。用户说“抓某公众号/某作者的文章”“找几篇文章全文”“批量读文章”时使用。

### 效率

- **consensus-tech-research** — 基于已达成的设计共识，调研并比较适合的技术库、包或框架，输出有证据支撑的技术选型报告与推荐结论。在 grilling、grill-me 或 grill-with-docs 达成共识后，需要技术调研、框架比较、依赖选型，或为 to-spec 准备技术决策时使用。

- **guided-book-reader** — 带读英文技术书 PDF 的工作流技能。用于认真阅读英文技术书、论文集或长篇 PDF：先读取和解析 PDF、转成 txt、按章节拆分，再用中文为主的 teach 风格逐小节讲解、出选择题检查理解，并把每节阅读总结追加到 notes markdown。

- **bookpipe** — forcoder.net → suufun.com 加速 → book-to-skill 的每日书籍流水线，下载到 skill 闭环。带 URL 跑单本全链路（下载+解压+即记账）；不带参数抓今日书目并分级预勾选（AI/编程默认勾选，MP4 永不自动）；status 三态查漏单，转换默认值已固化不再问。浏览器操作走 opencli（认证零凭据进脚本），hCaptcha 暂停等人工。

- **show-me-wx** — 通用结果导览：AI 长时间工作后，把已完成工作的 shape 摊给用户看。四节骨架（一句话总览 / 产物地图 / 图示 / 推荐路线），节固定内容自适应裁剪；图示双轨自适应——图进对话走 tui-diagram 字符画、图进文件/网页走 mermaid，默认 1 张总览、节点超 ~10 拆分且每张一个焦点；参数含 save 落盘（temp/ → tmp/ → OS 临时目录的 show-me/ 子目录）。不限代码，调研/开发/部署/写作都适用。与 where-am-i-wx 成对：过程迷路喊地图，做完想看成果喊导览。user-invoked。
- **handoff-wx** — 把当前对话压缩成交接文档，供下一个 agent 会话无缝接手。适用于任何场景（开发/调研/写作/协作），不限代码。存储按序探测当前目录的 `temp/handoffs/` → `tmp/handoffs/`，都没有则退回 OS 临时目录；文件名 `YYYY-MM-DD_HHMM_主题.md`。保留原版纪律：不复制已有工件（只给路径/URL 指针）、脱敏、参数=下个会话重点。改编自 mattpocock/skills 的 handoff，与其存取策略不同。user-invoked。
- **domain-modeling-wx** — 构建并打磨项目的领域模型：讨论代码库术语、写/改 GLOSSARY.md（术语层，与 matt 上游完全兼容）、CONTEXT.md（关系/对话/歧义 wx 扩展层）或记录 ADR 时使用。
- **goal-recall** — 强制回忆锚点：重读对话开头找回最初目标与步骤计划，用对话中的实际工作证据对照出「已完成/进行中/卡住/未开始」，输出状态卡后立即继续干活。用户说「回顾目标」「goal」「跑偏了」「我们在干什么」「想想当初」「现在到哪一步了」时使用；模型自查发现当前讨论远离原始目标时也应主动调用。不落盘——对话历史是唯一真相源，每次回忆从现场重建。

- **grill-one** — 单问版 grilling。用于把用户的计划、决策或想法通过追问打磨清楚，但每轮只问一个问题，避免一次抛出多个问题。适合用户明确要求“一次只问一个问题”或希望更慢、更聚焦的设计访谈。
- **grill-one-with-docs** — 单问版 grill-with-docs。边访谈边沉淀文档：调 grill-one 一轮一问打磨设计，调 domain-modeling-wx 把术语写进 GLOSSARY.md（与 matt 上游兼容）、术语关系/歧义写进 CONTEXT.md、决策写进 ADR。原版（grilling 多问版）来自 mattpocock/skills，install.sh 会配套安装。
- **retro-wx** — 复盘一次编码会话，向 agent 的环境提出改进建议（改环境不改代码，只提议不执行）。按导航/自动检查/编码标准/steering 瘦身/工具经济/no-op/信息可达七类扫描痛点，按严重度排序；默认复盘当前会话，也可直接 grep 本机五源会话日志（codebuddy/claude/codex/copilot/pi 的 jsonl，无需服务）复盘任意 harness 的历史会话，落点含个人 skills 仓库新 skill 提议与 auto-memory。改编自 mattpocock/skills 的 retro（主体同构），与 matt 版共存。user-invoked。
- **ask-wx** — 工作流主线路由器：问该用哪个技能。入口裁决区默认 `/grill-one-with-docs`（有工作目录即起步：单问快磨 + GLOSSARY/CONTEXT/ADR 沉淀），无工作目录退 `/grill-one`，确定走 matt 全流程想多问深挖才用 matt 的 grill-with-docs；共识已定走 consensus-tech-research 选型。主流含原型绕行（handoff 出 → prototype → handoff 回）与 matt 系中后段（spec/tickets/implement/review），验证层（代码产物 verify-run 系 / agent 行为载体 agent-eval-first）与复盘（retro vs retro-wx）用自有技能；附纠错层（where-am-i-wx/wait-what-wx/source-trace-wx/next-step/show-me-wx）与支线（triage/diagnosing-bugs/wayfinder/research-wx）。推荐前必读目标技能的 SKILL.md。user-invoked。
- **step-card-wx** — 生成保姆级测试/操作步骤卡，让不看代码的人也能照着走并把结果交回判定。基础档=通用操作指引（分步+命令原文+说明）；验收档=叠加排雷第0步+每步预期结果+测试者/判定者分离闭环。用于"给我测试步骤""怎么测""写个操作指引""验收步骤卡"等场景。
- **rust-windows-setup** — Windows 上安装 Rust 工具链（含需要 C 编译器的项目，如 rusqlite）。覆盖 rustup 国内镜像加速、Missing manifest 修复、MinGW/MSVC 选择、dlltool/ld 的 PATH 坑。在 Windows 配 Rust 环境或遇到 'Missing manifest' / 'dlltool not found' 报错时使用。


- **ssh-key-setup** — 新机器 SSH 密钥初始化。生成一对 ed25519 密钥（一机一钥），登记到任意多个远端 git 服务（gitLab / GitHub / Gitee 等），逐一 `ssh -T` 验证，清除旧 https/PAT 凭据残留。全中文引导，不自动上传密钥（由用户粘贴入库），含 4 条踩坑记录（CRLF、老 sshd、2FA 绕过、一机一钥）。
- **sync-workbuddy** — 把技能仓库的本地克隆同步（复制覆盖）到 WorkBuddy 的 `~/.workbuddy/skills/`。WorkBuddy 不在 `npx skills` 支持的 agent 列表里，故用脚本直接复制；只增改、永不删除目标目录中已有技能（第三方/商店安装的不受影响）。适用于改完 skill 后同步到本机 WorkBuddy、新电脑初始化 WorkBuddy 环境。

- **branch-management** — 通用 Git 分支管理操作技能。用于在当前仓库中新建 feature 分支、同步 develop、提交并 push、MR 前检查、合并后清理分支。分支名默认 `feature/<initials>-YYYYMMDD-<task>`，initials 从 git config 读取（`skill.initials`），不硬编码用户身份。提交前校验作者邮箱（`skill.email`），不一致则拒绝提交。会主动执行低风险 Git 操作；历史重写、远端删除、生产分支相关动作需明确确认。
- **worktree** — 通用 Git worktree 隔离工作技能。从基线分支切 feature 分支到主仓库旁的 `.wt-<短任务名>` 目录做目录级隔离，覆盖创建 → 开发 → 合并后清理全生命周期；支持多 worktree 并行与归属盘点（按分支名前缀判断，只动自己的）。分支命名/提交规范沿用 branch-management；一切删除动作（含 worktree、本地/远端分支）执行前必须先确认。本机装了 worktrunk（`git-wt`）时提供可选加速通道（list/switch/remove/step commit），删除确认语义对 git-wt 同样生效。
- **set-worktrunk** — worktrunk（git worktree 管理 CLI，为并行 AI agent 设计）的一次性安装配置：winget 安装、PATH 验证、shell 集成、Windows Terminal wt.exe 撞名提醒（本机用 git-wt）、NTFS 下 CoW 构建缓存不可用说明。装完即结束，日常操作归 worktree skill。
- **set-freefall** — 安装并配置 Freefall（开源语音+屏幕桌面代理，OpenAI Skydive 替代）的 Windows 预览版：校验安装 v0.3.0 MSI、写 ~/.config/freefall/config.toml 把 planner 接到任意 OpenAI 兼容视觉模型网关（tokenhub 示例，DeepSeek-V4.1-Flash）、doctor/ping/dry-run/Background 验证、Windows 预览版限制与排障、卸载回滚。语音现状：Windows MSI 暂不支持实时语音（无麦克风入口 + 缺 sounddevice/onnx 运行时），只记现状与 --voice-file 边路。用户手动调用（/set-freefall）。
- **set-douyin-open-cli** — 抖音开放 CLI（douyin-open-cli，官方原生二进制 + 自带 Skill）的新机器安装配置：免 Node/免管理员，Windows 走 install.ps1 -AddToPath、macOS/Linux 走 install.sh，覆盖扫码授权（含 `--begin`/`--complete` 非阻塞流程）、`auth status` 验证、**登录即授予 22 个 scope 含发视频/发评论写权限**的告知纪律、Windows 不支持 `self update` 的升级路径与排障表。装完即结束，日常操作归官方 douyin-open-cli skill。
- **oss-finder** — GitHub 项目发现：按贡献 / 选型 / 学习三种意图搜索、评估、推荐。贡献意图用 gh CLI 按默认画像（近期活跃、中等规模、带 good first issue）搜候选打分；选型和学习走「web 发现社区共识 → gh 验证硬指标」两段式，分别产出对比决策表与带阅读路径的推荐。
- **oss-triage** — GitHub 开源贡献第二步：选 issue + 读代码。给定目标仓库，拉取 good first issue / help wanted 候选，筛掉已认领、有关联 PR、已过期的，浅克隆到 `<workspace>/oss-proj/<owner>/<repo>` 读代码验证，输出「选题 + 改动方案」。
- **oss-contribute** — GitHub 开源贡献第三步：fork → 改 → PR。在 `<workspace>/oss-proj` 工作区建分支实现改动、本地验证、push 到自己的 fork、按上游 CONTRIBUTING 开 PR 并跟进 review；fork、push、PR、留言一律先确认。

- **writing-for-agents-wx** — 中文版写给 agent 的文档写作规范（skill / AGENTS.md / CLAUDE.md）：让 agent 每次走同一套过程，而非产出相同文本。覆盖 context pointer、信息层级、完成标准、引导词与删减等杠杆。

- **wait-what-wx** — 中文版「没懂就喊停」：agent 上一句没说清时，让你手动触发它重讲——补上下文、用更短更主动的句式（技术词保留英文原词）、用词遵循 `GLOSSARY.md` 的通用语言（多 context 跟 `GLOSSARY-MAP.md`）、表达方式参考 `CONTEXT.md` 的 `## Example dialogue` 示范对话。双层承接 domain-modeling-wx。user-invoked，模型不会自触发。

- **where-am-i-wx** — 中文版「迷路就喊地图」：任务/对话中不知道走到哪时，手动触发画一张纯文字决策地图——已定结论、📍当前位置、未决问题、被否决的选项（附否决原因），关键节点旁标注前置知识（名词+一句话解释，深挖交给 eli5-zh / learn-by-minimal）。与 wait-what-wx 成对：单点没懂→重讲那句；整体迷路→喊地图。user-invoked，模型不会自触发。

- **ai-daily-brief** — AI 每日简报：把「AI HOT 每日新闻」「GitHub 热门仓库」和「Star History 月报」合并成一份中文简报，一次调用出完整结果。AI 新闻走 aihot.news 匿名只读 API，GitHub trending 走 github.com/trending（WebFetch），Star History 走其 newsletter RSS，均免 API Key；支持「今天(24h)」「本周(7d)」「最热(hot-topics)」三种模式。model-invoked。
- **find-capability** — 任务缺少工具/能力时自动去 ai-powered 目录找替代：当当前 agent 做不了某一步——没有对应 CLI/工具/依赖、没有可用 MCP、没有合适的 skill、需要访问没有 API 的数据、现有工具报错或能力不够，或用户问「有没有 X 的工具/能不能做 Y/有什么替代品」时自动加载。流程：先查本机已装与现有技能，再用 ai-powered 的 MCP 工具（search_directory → get_listing → get_server_status → get_install_config）搜工具/Agent/MCP/Skill 候选，按免费/开源/维护活跃/健康度筛选，给出 2-3 个候选和推荐，经用户确认后按客户端落地安装（skill 走 cn-skills/npx skills，MCP 写 DSH cordis.patch.yml 或用 get_install_config，CLI 走 npm/pipx/winget 等）。不用于能力已具备的普通编码或改 bug 任务。
- **dsh-plugin-brief** — DSH 插件简报：一次性生成「DSH 插件动态 + 周下载热榜」中文简报。动态走 awesome-dsh-plugin 目录 index.json（三镜像源轮询），热榜走 npm 官方下载量 API，均免 API Key、匿名只读；支持「今天(24h)」「本周(7d)」「30天」三种窗口。ai-daily-brief 的姊妹篇。

- **upward-networking** — 设计真诚、克制、可执行的向上社交和高价值关系经营动作，支持邀约、请教、跟进、复盘，以及可选的 Obsidian 笔记草稿。想走向上社交流程时手动调用（/upward-networking）。

- **doc-append-log** — 只追加、不改写的文档/日志历史机制。每次变更新建 `YYYY-MM-DD_主题.md`，并用 `INDEX.md` 时间线索引（含"当前事实/当前参考/历史背景"状态）串联，供 CodeBuddy / Claude Code / Codex 等智能体阅读完整历史；目录无关（自动定位 docs/log/logs/ 等，也接受显式路径），附带 `init_index.sh` / `append_entry.sh` / `locate_docs.sh` 三个幂等脚本。model-invoked。
- **next-step** — 规划"下一步做什么"：用户做完一段事或卡住时，列出 3-5 个带价值/代价/何时选/可照做动作的下一步并标出性价比最高者。适用代码/学习/生活/通用。用户手动调用（/next-step）。
- **closed-loop** — 把一件事逼到真正闭环：动态体检差距清单（排序 + 指定首选）、每一步带推荐推进、曳光弹端到端拿证据。约束 AI——宣布完成必须附证据。用户手动调用（/closed-loop），当你要确认「这事真的完成了吗」时用。
- **playbook** — 领域专家路线：先给 2-3 个候选行家角色让用户拍板，再按该行当手册给当前局面一条带顺序、完成标准、坑位预警的推荐路线；复杂权衡可升级多专家会诊。方向已定、想知道「行家会怎么走」时手动调用（/playbook）。
- **consensus-check** — 共识审计：grill、访谈或长讨论结束后，把双方达成的共识逐条罗列并具体化到可检验细节，标出 ✅ 已对齐 / ⚠️ 有出入 / ❓ AI 补全，暴露隐藏的模糊点。想确认「我们真的对齐了吗」时手动调用（/consensus-check）。
- **skill-iterate** — 迭代打磨一个已存在的 skill：把一次使用中的摩擦（误触发、抢跑、粒度不对、步骤缺失）变成一个小步修改，并同步真相源。文本审计（授权检查/no-op 判定）派全新上下文子 agent 冷眼执行，摩擦取证与改法拍板留主会话。user-invoked。
- **loop-driver** — 环式自进化调度器。把任务逼成一个自我改进的循环：收集目标 → 按经验选 skill 组合 → 执行 → 用闭环信号记分 → 沉淀到 ledger 并调权重 → 等下一个目标，一圈比一圈选得准。人只在无共识决策和红线处被拍板。说"转起来""跑一整个循环""让 loop 转一圈"时手动调用（/loop-driver）。
- **cn-brief-wx** — 中文简报：agent 刚才的英文步骤/工具调用/输出看不懂时，用中文复述"做了什么、为什么、现在到哪"，不替你改方向。model-invoked。
- **research-wx** — 中文版 research：派后台 agent 调研一手来源，结论写成带出处的 Markdown 存进仓库。model-invoked。
- **skill-curator** — 技能市场策展人：维护 plugin.json / README 与磁盘上 skills/ 目录三者一致（注册新技能、移除旧技能、重同步漂移），改动后自动 git commit（push 由用户手动触发），含本地安装试用环与非交互参数硬要求。手动调用（/skill-curator）。

- **source-trace-wx** — 追踪 agent 回答的原始依据与来源。先列出对话里真实读过的来源，再对没有出处的 claim 去一手来源（官方文档/源码/规范/第一方 API）补查，写成注明出处、区分一手/二手信任级的 Markdown 文件。触发词如「查出处」「原始依据在哪」。model-invoked。

- **setup-opencli** — 在一台新机器上配置 OpenCLI 浏览器桥接：让 agent 通过 Chrome 扩展操控用户日常 Chrome（带全部登录态）。覆盖前置检查、npm 安装 CLI、引导安装 Chrome 扩展、opencli doctor 验证、冒烟测试与常见排障（扩展 Reconnecting、daemon 未启动等）。手动调用（/setup-opencli）。

- **setup-dws** — 在一台新机器上配置 dws CLI（钉钉 Workspace CLI，npm 包 dingtalk-workspace-cli）：让 agent 操作钉钉消息/日历/文档/待办等 25+ 服务。覆盖 npm 安装、OAuth 扫码登录（认证 dws 自管，无需配环境变量）、auth status 验证与排障。手动调用（/setup-dws）。

- **setup-feishu-cli** — 在一台新机器上配置飞书 CLI（lark-cli，npm 包 @larksuite/cli）——让 agent 能操作飞书消息/日历/云文档/多维表格/邮箱等。覆盖前置检查、安装与更新（lark-cli update）、官方 lark-* 技能包、config init / config bind 配置、OAuth 设备流登录与二维码、auth status 验证及常见排障（含 hermes 误判、缺 scope 等）。日常操作交给 lark-* 官方技能。手动调用（/setup-feishu-cli）。

- **setup-tapd** — 在一台新机器上配置 tapd-cli（TAPD OpenAPI CLI）：覆盖从官方 cnb.cool 发版页获取 exe、用户级环境变量三件套（TAPD_API_ENDPOINT / TAPD_TOKEN / TAPD_WORKSPACE_IDS，个人访问令牌不进仓库）、只读命令验证与排障。手动调用（/setup-tapd）。

- **setup-tencent-docs** — 在一台新机器上配置腾讯文档访问：安装官方 tencent-docs 技能、配置 TENCENT_DOCS_TOKEN 用户级环境变量（tokenUrl 页面自助获取）、API 连通性验证与排障。无本地 CLI，纯 token 认证。手动调用（/setup-tencent-docs）。

- **setup-claude-code** — 在新机器上初始化 Claude Code 关键设置：`skipWebFetchPreflight`（跳过 WebFetch 域名预检，解决国内网络 "Unable to verify if domain is safe to fetch" 报错）、`permissions.defaultMode: bypassPermissions`（完全权限免确认框）。幂等改写 `~/.claude/settings.json`，含 JSON 校验、生效条件说明与 5 条踩坑记录。手动调用（/setup-claude-code）。


- **setup-last30days** — 在一台新机器上配置 last30days 研究技能（mvanhorn/last30days-skill，话题深挖：过去 30 天 Reddit/X/YouTube/TikTok/HN/Polymarket/GitHub 社区讨论，ai-daily-brief 的深挖搭档）。覆盖 Python 3.12+ 解析（LAST30DAYS_PYTHON 用户级环境变量，含 pyenv 版本过旧/shim 损坏等坑）、~/.config/last30days/.env 最小配置（SETUP_COMPLETE=true 跳过 setup wizard）、--diagnose 免费源健康检查与 --quick 冒烟、国内网络下 Reddit/网页搜索不可用的替代策略。手动调用（/setup-last30days）。

- **setup-cli-hub** — 在一台新机器上配置 CLI-Anything / CLI-Hub（HKUDS，agent-native CLI 市场：cli-hub 包管理器 + 79 个让 agent 操控真实软件的 CLI + matrix 能力矩阵）。覆盖 hub 安装（双分支：有 uv 走 uv tool install，免 PATH 加固；只有 pyenv-win 时版本内直装 + Scripts 目录进 PATH）、cli-hub-meta-skill 安装（agent 自主发现/安装 CLI）、零依赖 CLI 冒烟验证与三大安装坑（wheel 空包 bug、npm 版本断层、Python 壳≠真依赖）。手动调用（/setup-cli-hub）。

- **setup-git-bash** — 在装好 Git for Windows 的机器上，把 Git Bash 注册成 Windows Terminal 的 profile（下拉菜单出现 Git Bash 项，可设为默认）。覆盖 Git 安装路径检测（`where git` 反推）、固定 GUID 幂等写入 settings.json（备份 + JSON 校验 + 回滚）、可选设默认 profile 与验证（菜单可见 + `$MINGW_PREFIX` 非空），含 `python -c` 内插 Windows 路径触发 unicode 转义报错的踩坑与 `sys.argv` 修法；另附 fragment 文件方案（多机器脚本化更稳，不动 settings.json 主体）。装完即结束。手动调用（/setup-git-bash）。

- **lean-describe-wx** — 用户描述一个东西但信息不足以开工时（丢截图说「加个类似的功能」「帮我看看这个」、描述含糊就要你干活），立即回一组 lean 引导词让用户一轮填空锁定对象，再组装成可复制给任何 agent 的结构化描述；任何领域通用。用户说「引导词」「帮我把这事说清楚」「/lean-describe-wx」时也触发。

- **pathfinder** — 拒绝许愿的任务找路手册：盘点现有弹药 → 写缺口清单 → 找开源复用 → 造 → 带证据回报。

### DevOps

- **bot-skill-sync** — 把本地技能同步到 bot 宿主（open-superagent DSH 技能目录）：list 对比两端清单、push 覆盖推送（保护远端 .env 与 DEPLOY-NOTES.md，推送前后 md5 校验）、remove 软删到 /tmp 备份并记台账。宿主地址不内置，环境事实从运行时记忆取。升级/下线/盘点 bot 技能时使用。手动调用（/bot-skill-sync）。

- **gitlab-runner-provision** — GitLab Runner 新机器部署全流程引导：SSH 免登录 → 安装 Docker → 安装/注册 GitLab Runner → 最小 CI/CD 流水线跑通。半自动（scripts/ 做检测/生成/校验），通用化不绑定具体机器，验收标准是 push hello-world 流水线变绿。

- **set-openmausbot** — 在一台有 Docker 的 Linux 服务器上从零部署 OpenMausBot（开源 AI bot 车队聊天壳）并出公网 HTTPS 地址。覆盖：镜像离线搬运（服务器直连 ghcr.io 超时时）、邮箱验证码登录（QQ 码易混淆推荐 Gmail）、容器常驻启动、cloudflared 二进制手动落位、设备配对（每个新设备一次）、OpenAI-compat 引擎接入（直写 config.json）、端到端验收与排障速查。环境事实（服务器地址/邮箱/key）一律占位符，由运行时记忆提供。手动调用（/set-openmausbot）。
- **set-excel** — 在一台新机器上把 Excel 相关能力准备好（learn-kit 的前置）：安装/检查 Python 库 openpyxl、pandas、xlsxwriter、markitdown、pillow；从 anthropics/skills（Apache-2.0）稀疏拉取官方 xlsx 技能（含公式/格式规范、recalc.py 重算脚本）并幂等复制到各 agent 技能目录（~/.agents/skills 为主，检测到 Claude Code / Codex / CodeBuddy / WorkBuddy / OpenCode / Cursor / Copilot / Gemini 的 skills 目录就复制）；检测 Excel 桌面端与 LibreOffice（LibreOffice 只提示不默认装，xlsx 的 recalc.py 需要它）；用 openpyxl 冒烟生成/重读带公式、数据验证和图表的小工作簿。不默认安装 excel-mcp-server；不做业务表格内容。用户手动调用（/set-excel）。换新电脑跑 /learn-kit 之前先跑本技能，或补装/更新 xlsx 技能与 Python Excel 库时用。
- **set-lightpanda** — 在一台有 Docker + Nginx 的 Linux 服务器上部署 Lightpanda Browser（Zig 写的 headless 浏览器，专为 AI agent 设计）的 MCP 服务，并接入本机 agent CLI。覆盖：镜像离线搬运（服务器直连 Docker Hub 慢时本地中转）、MCP-only 容器启动、Nginx 反代（硬编码 Host 校验坑：域名必须改写 Host 头）、IP 白名单（MCP 无鉴权时的唯一防线）、codebuddy/claude mcp add 接入、端到端验收、镜像升级。用户手动调用（/set-lightpanda）。
- **set-markmap** — 在本机安装/更新 mindmap-markmap-viewer 技能（Markdown 大纲 → 单文件离线交互思维导图，markmap.js：缩放/折叠/导出 SVG·PNG）并同步到各 agent 技能目录（~/.agents/skills 为主；检测到 Claude Code / Codex / CodeBuddy / WorkBuddy / OpenCode 的 skills 目录就幂等复制）；随包附带通用生成脚本 build_mindmap.py（自动补预设、展开层级、关键词过滤，输出单文件离线 HTML，并固化 100vh 自适应高度 + 窗口 resize 自动 fit 修复，解决地图下半部分被 888px 固定高度截断），含验收、用法速查、排障与回滚；不负责从 PDF/网页抽大纲（Mindlm MCP 的活）、不产出 .xmind。用户手动调用（/set-markmap）。换新机器配思维导图技能、更新 markmap skill、把 Markdown 大纲出成交互 HTML 时用。
- **set-mindlm** — 在本机安装/配置 Mindlm MCP（mindlm-mcp：本地 stdio MCP server + CLI，把纯文本 / 网页 URL / PDF 转成 Markdown 大纲并导出单文件离线 HTML 思维导图；4 工具 text_to_mindmap / url_to_mindmap / pdf_to_mindmap / export_mindmap；零 API key 默认 client 模式、CLI 默认 heuristic、设 key 可切 llm 模式；Node ≥ 22.12，npm 包 v0.1.1，MIT）并接入 DSH（dsh-tui / web 的 cordis.patch.yml，stdio 用 node.exe + dist/cli.js serve 绕开 Windows npx .cmd 坑）、Claude Code（user 作用域）、Codex、CodeBuddy，统一 MINDMAP_OUTPUT_DIR 输出目录；含 MCP JSON-RPC 冒烟脚本、CLI 速查、限制与安全、与 set-markmap 的分工（Mindlm 抽大纲，markmap 出深色 100vh 交互 HTML）和回滚。用户手动调用（/set-mindlm）。换新机器装/接 Mindlm MCP、DSH 里没有 mcp__mindlm__* 工具、或想把 PDF/网页/文档一键转思维导图时用。
- **set-ai-powered** — 把 ai-powered.com（AI 工具 / Agent / MCP / Skill 目录）接进 DSH（DeepSeek Harness）并教 agent 用它找工具：远程 MCP server https://ai-powered.com/api/mcp（streamable-http、无需认证、4 个工具 search_directory / get_listing / get_install_config / get_server_status），写各 profile 的 cordis.patch.yml（幂等检查 / 备份 / dump-config 校验 / 重启生效 / 回滚）；含代理坑实测解法——DSH 的 Node 不读 Windows 系统代理，直连 ai-powered.com 不稳定会报 mcp-client(ai-powered): server is disconnected，需在 $DSH_HOME/.env 写 HTTPS_PROXY/HTTP_PROXY/NO_PROXY（dsh-http-proxy 启动时读取），内网域名走 NO_PROXY；并注明 mcp.so 已弃用。Use when 用户要接/换 ai-powered MCP、在 DSH 里找 AI 工具或 MCP server、问 ai-powered 怎么配、遇到 ai-powered server disconnected。手动调用（/set-ai-powered）。
- **set-dsh-tui** — 本机安装 DSH CLI 并配置 TUI 终端界面：profile 体系认知（web/headless/tui 各自独立不继承）、credentials 凭据服务机制（.credentials.yaml + 插件注入）、自定义模型 patch 实测模板（DTH + DTS 双路由 + danger-full-access 权限）、headless credentials 插件默认禁用坑、@deepseek-harness-tui/dsh-tui 插件安装（含 0.1.x 传递依赖 allow-version 豁免）。换新机器或帮别人配 DSH 时用。手动调用（/set-dsh-tui）。
- **set-dsh-tui-panels** — 在 dsh-tui profile 上安装侧栏面板四件套（GitHub/GitLab/Gitee/CNB 收件面板）：准确 npm 包名（gitlab/gitee 必须 @theshyxin scope，无 scope 名被 npm 品牌拦截）、每面板前置（gh/glab CLI 登录、GITEE_TOKEN/CNB_TOKEN 用户级环境变量、公司 GitLab instanceUrl patch）、验收键位（Ctrl+B 胶囊列 + R/Enter/1-N/a/f）、tag→CI 发版套路与三大坑（manifest 同步 bump / patch name=包名 / 新包 CDN 传播）。dsh-tui 能跑后补面板时用。手动调用（/set-dsh-tui-panels）。
- **set-dsh-tui-fork** — dsh-tui hard fork（github.com/SHYXIN/dsh-TUI，MIT）的安装、更新、跟随上游与回滚：fork-main 产品线 = upstream main + 自研修复集；构建发布三步（pnpm build → npm pack → npm i -g tarball）；一条命令回滚官方版；真实 merge 跟随节奏；cutover 必须整包覆盖 profile 副本（只换 lib 会拼出混合包、启动报 no dsh-tui row）与版本闸注意。Use when 用户要在新机器装自己 fork 版的 dsh-tui、更新 fork 版、同步上游 main、回滚官方版、问 fork 与官方版怎么切换/共存，或报 fork 构建门禁本地红。官方版安装走 /set-dsh-tui；模型路由走 /set-dsh-models。

- **dst-change-handoff** — dsh-tui（含 dst / fork 版）改动的收口门与交接文档：每当可能弄坏这个包——覆盖运行时副本、换构建、升级依赖、改渲染/输入/渠道/设置、准备宣布完成——先写/更新一份自包含 MD（改了什么、验证跑到哪、哪些没验、怎么退回、判层自检脚本），另一个 agent 拿到这份 MD 就能冷启动排障或接手。自动触发：即将执行或刚执行完上述高风险动作、看到 no dsh-tui row / 混合包 / 版本错位、或用户说「改完了/收口/发布/升级 dsh-tui/fork」。装与升级的机械步骤在 /set-dsh-tui-fork。

- **set-dsh-models** — DSH（DeepSeek Harness）模型路由层的配置与排障：写/改各 profile 的 cordis.patch.yml 模型配置（自定义 OpenAI 兼容网关 provider、默认模型 agent-default-model、多模态 input 声明、禁用内置官方路由），并定位发消息失败类问题。Use when 用户报 DSH/web 面板/dsh-tui/orca chat 发消息 0s 或几秒后失败、no API key / MISSING_CREDENTIAL、no configured model、贴图报「当前模型不支持图片」或 does not declare image input、改了 patch 没生效、旧会话模型路由异常、想换默认模型/增删模型目录/从下拉移除官方模型，或问 orca 的 dsh chat 用哪个 profile。DSH 本体与 TUI 安装走 /set-dsh-tui。
- **troubleshoot-deepexiworks** — 滴普works（DeepexiWorks 2.0 桌面端）排障：默认只读取证，按启动时间线定位卡点，再处理卡在「正在启动本地服务…」、登录/账号恢复失败、本地服务 host 退出或超时、插件/profile/技能加载异常、启动报错或页面白屏。自动触发：用户说滴普works/DeepexiWorks 进不去、一直转圈、打不开、启动失败、登录不上、插件异常；也可手动 /troubleshoot-deepexiworks。Windows + 2.0 已实测；macOS 与 1.5.x 仅作未验证兼容提示。
- **set-skill-stack** — 技能栈的目录与按需安装器：全景目录表（基线常驻 + 按需真装两级，每条带来源/装法/配套 setup 技能/验证），按需安装流程（cn-skills add + setup 串联 + 验收）与对账流程（对照本机各 agent 技能目录报缺失/多装）。Use when 用户想用某个还没装的技能、装 X 技能、技能栈缺什么/多了什么、对账技能目录、新机器补装技能栈，或问某个推荐技能为什么默认没装。仓库内技能登记同步走 /skill-curator。
- **set-orca** — 安装 Orca 客户端并只补装 3 个官方技能（`orca-cli` / `orca-computer-use` / `orchestration`）：检测 `orca` CLI、缺客户端时下载官方安装包并启动安装、用 `orca skills install` 幂等写入 `~/.agents/skills` 并链接各 agent、验证；不装其余 8 个 Orca 技能。作为按需项，通过 `/set-orca` 手动调用。
- **set-opengame-gui** — 把 OpenGame Game UI Database 的远程 MCP server `opengame-gui` 接进 DSH（`https://gui.opengame.io/mcp`，streamable-http，无需 API key）：幂等写入各 profile 的 `cordis.patch.yml`（`@deepseek-ai/dsh-mcp-client` / `id: mcp-opengame-gui` / `serverName: opengame-gui`，写前备份 + `dsh --dump-config` 校验），处理直连超时所需的 DSH 代理（`~/.dsh/.env` 的 HTTPS_PROXY/HTTP_PROXY/NO_PROXY 合并已有键）；含重启生效、工具验收、其他客户端命令与回滚。用户手动调用（/set-opengame-gui）。换新机器接 OpenGame MCP、DSH 里没有 `mcp__opengame-gui__*` 工具、或排查远程 MCP 超时时用；配置好后做游戏 UI 参考检索走 /opengame-gui。
- **set-sheet** — 在本机安装/更新 Sheet（DeepanshuMishraa/sheet：Rust 原生、本地优先的无限画布 UI 设计桌面端，Windows x64 预编译包 Sheet-windows-x64.zip，解压到 %LOCALAPPDATA%/Programs/Sheet + 开始菜单快捷方式，SHA-256 校验）并接入 MCP：DSH dsh-tui（stdio 调 sheet-mcp.exe --stdio）、Claude Code / Codex / OpenCode（HTTP http://127.0.0.1:4100/mcp）；安装 Sheet 官方设计指南技能 sheet-design-guide；用 smoke_mcp.mjs 做 HTTP + stdio 冒烟（initialize / tools/list / 可选 createDesign + writeHtml + 读回）；含目录/数据路径、端口冲突、GitHub API 限流与 CDN 被重置、DSH 配置校验、回滚说明。用户手动调用（/set-sheet）。换新机器装 Sheet、更新版本、接 Sheet MCP、agent 里没有 mcp__sheet__* 工具、或要装官方 sheet-design-guide 时用；日常在 Sheet 里设计走 sheet-design-guide，不做电子表格。
- **set-engram** — 给本机安装/升级 engram（AI coding agent 持久记忆系统：单 Go 二进制 + SQLite，MCP/CLI/TUI 三用）并把任意 agent 接入它：Windows 两条安装路径（GitHub release zip 实测 / Go install）、doctor 体检、save/search/timeline/stats 速查、codebuddy mcp.json 注册模板、升级时 exe 被 MCP 常驻进程占用的处理、实测坑（更新检查拖慢 2-4 秒、搜索偏关键词、scope 是枚举）。换新机器配记忆工具、升级 engram、给新 agent 接记忆时用。手动调用（/set-engram）。记忆内容迁移导入配对用 /agent-memory-sync。

- **gitlab** — GitLab 平台操作技能（只做平台层，本地 git 流程归 branch-management）：MR 创建/查看/合并/关闭/rebase、指定审核者(reviewer)与指派人(assignee)、labels/milestone、approve 与评论讨论；MR 之外的 REST API 调用、CI pipeline 查询、tag/发布操作、分支保护（protected_branches 禁直推）、token/凭据获取；内置 glab 优先 + 挂死/误报 422 时改 curl + PRIVATE-TOKEN 直连 API 的兜底，以及合并前 merge-tree 冲突预检。通用化不绑定实例，本机/公司特有信息隔离在 references/。凡是涉及 GitLab 实例、GitLab API、MR、pipeline、tag、分支保护、凭据的任务触发。

- **repo-init** — 仓库初始化引导器（一次性仪式）。两条路径：新仓库从 0 到 1（git init → 远程建仓 GitLab/GitHub → dev→main|master 分支模型 → 脚手架落盘 → push 点亮 → 设分支保护）；存量仓库只补缺、不改既有，不一致仅标注。GLOSSARY/CONTEXT 遵 domain-modeling-wx 纪律，GitLab 平台操作引用 gitlab skill。手动调用（/repo-init）。

- **npm-publish** — 把本地 npm 包发到 registry.npmjs.org（首次配置 + 日常发包两段合一的单技能，前置检测自动分流）。覆盖：镜像源不接 publish 的根因与 `publishConfig` 钉源、`npm adduser` 设备授权（≠ passkey）、passkey/WebAuthn 2FA（npm 已永久停用 TOTP 新建，2FA 页面只有 Security key）、发包前预检（包名占用 / prepublishOnly）、发后 `npm view` 验证，以及 ENEEDAUTH / EOTP / 403 / EPUBLISHCONFLICT 与「gh keyring 报红跟 npm 无关」等真实踩坑。附截至 2026-11 的政策事实与来源链接（bypass-2FA token 直发 2027-01 取消，CI 走 trusted publishing）。发布不可逆，故只允许手动调用（/npm-publish）。

### 个人

- **weekly-report** — 周报生成器。把多人的例会全文（如钉钉/飞书导出的周会记录）整理成单人周报邮件正文，自动提取指定成员（默认 王鑫）的「本周内容/进度」与「下周计划」，并起草「新技术/个人思考」一段，输出带主题行的三段式邮件正文。调用：`/weekly-report [成员名]`。

- **wx-flow** — 个人全任务流程驱动器（适用于所有代码任务，不限仓库）。五个阶段：需求澄清（grill）→ 隔离判断（worktree 硬裁决）→ 开发 → 收尾验证（按改动类型分流提示）→ 提交 + 清理（三档停靠：只提交 / 提交+push / 完整 MR，兜底只提交，升级由用户触发）。AI 领路，每个阶段收口处停下等用户拍板后再进下一阶段。调用：`/wx-flow`。

- **machine-snap** — agent 工具箱快照与还原：whitelist.json 记录有利于 agent 工作的 CLI 白名单（core = agent 直接用的 CLI 如 rg/jq/fzf/duckdb/sg/http，coreRuntimes = MCP/skills 依赖的 runtime），doctor 逐条对账本机在位情况，restore 照单还原 + 三客户端 MCP 配置 + PATH 增量，redact 出脱敏版。换新电脑快速给 agent 配齐工具箱时用。用户手动调用（/machine-snap）。
- **agent-memory-sync** — 把本机各 AI agent（codebuddy/Claude Code/Codex/DSH/WorkBuddy 等）的历史记忆增量导入 engram 持久记忆库，并生成用户级 AGENTS.md 记忆指引：混合扫描（内置适配器 + 兜底特征扫描 + 人肉勾选）、按工作区分库、内容指纹对比只灌增量、跨项目纪律类记忆 global scope 约定。三条纪律：md 记忆源只读、写入只进 engram、入库前列清单人肉勾选。换新机器迁移记忆、定期同步时用。手动调用（/agent-memory-sync）。前置：engram 已装（/set-engram）。

- **agent-memory-sync** — 各 agent 历史记忆 → engram 增量同步器：混合扫描（codebuddy 双层记忆 + claude/codex/DSH/WorkBuddy 探测点 + 兜底特征扫描，清单人肉勾选）、按工作区分库（project 名推断）、内容指纹增量只灌新增变更、首跑 --reconcile 对账已有条目、AGENTS.md 指引段幂等生成、跨项目纪律类 global scope 约定。md 源只读，写入只进 engram。换新机迁移记忆、定期同步、接新记忆源时用。手动调用（/agent-memory-sync）。


- **engram-usage** — engram 记忆库日常使用手册：存结论/决策/踩坑前先 search 查重；高级操作（查重/合并/时间线/tui）。装机走 /set-engram。

### 前端开发

- **astryx-usage** — Meta 开源设计系统 Astryx（React 19+/StyleX，Beta）的 agent 使用元工作流：何时用（前端任务且项目未 init 时建议接入）、五步工作流（build → template → component → doctor --built 交付门禁）、agent 向 CLI flag（--json/--dense/--zh）、实测坑（模板依赖不代装、init 产物命名与文档出入、Beta 漂移）。明确不覆盖组件 API——运行时以项目 AGENTS.md 与 `astryx docs`/`search` 为准。手动调用（/astryx-usage）。

### 后端开发


### pstack（同步与自洽版）

> Gitee 的 `theshyxin/pstack` 由本分类的 `sync-pstack` 维护自洽 agent 版；旧的 `tdd-pstack`/`teach-pstack` 手工副本已移除（现在随 Gitee `main` 内置）。详见 [skills/pstack/README.md](./skills/pstack/README.md)。

- **sync-pstack** — 同步并重建 Gitee 上的 pstack 自洽 agent 版（theshyxin/pstack 的 main），再把最新版装到本机各 agent。main 由 base（backnotprop/pstack 的 harness 中立镜像）加定制层生成：把与 matt 冲突的 tdd/teach 改名为 tdd-pstack/teach-pstack 并重写 pstack 内部全部引用，默认 harness 从 Cursor 改为通用 agent（~/.agents/）。支持 --dry-run / --no-install / --agents。用户手动调用（/sync-pstack）。

### 公司（已迁出）

公司内部 dp-* 技能（DeepWorks 工具链：ask-dp / dp-ask-deepworks / dp-ask-teams / dp-eval-run / dp-session-forensics(-cloud) / dp-dev-bootstrap / dp-deepworks-dev-start / dp-knowledge-compile / dp-dth-key-setup / dp-console-admin）**已迁移到公司 GitLab [deepsense/skills](https://gitlab.deepexi.com/deepsense/skills) 的 `wangxin/` 目录**，本仓库不再维护。一键安装：`cn-skills add deepexi/skills/wangxin --copy --yes --global`（需内网权限，见上方「国内安装」的 dp-* 步骤）。

### 设计

- **visualise** — 内联可视化渲染技能。把 SVG 图表、HTML 交互组件、Chart.js 图表等直接渲染进对话（sandboxed iframe，token 流式输出），用于画流程图、架构图、数据可视化、UI mockup、对比布局等；内置 design-system / diagrams / components / charts 四套参考规范（位于 `references/`）。触发：用户说"画个图""visualize""diagram""show me""对比布局"。
- **tui-diagram** — TUI 终端字符画图技能。用 Unicode 盒线字符（┌─┐│└┘ → ▼）在 Claude Code / CodeBuddy 等纯终端 Agent 里直接画流程图、架构图、时序图、状态机、层级树、对比矩阵、数据条、UI 线框、时间线共 9 类图；被调用时按对话上下文自动选型，内置中英混排宽度对齐规则。说"存下来"时能转 Mermaid 的图转入工作目录根部 `diagrams.md`，转不了的以 text 块原样保留。触发：仅显式调用 /tui-diagram。
- **excalidraw-diagram** — 手绘风 Excalidraw 图生成技能。基于 `excalidraw-cli`（统一 `npx -y excalidraw-cli@0.0.2`，首次运行自动下载，无需全局安装）把需求变成 `.excalidraw` 文件，需要时再 `export` 成 excalidraw.com 可分享链接。内置「图要论证不是陈列」方法论、9 类图型选型（流程/关系/思维导图/架构/数据流/泳道/类图/时序/ER）与配色单一真源（浅色 + 深色）。与 `visualise`（对话内联）、`tui-diagram`（终端字符）三线分离。触发：仅显式调用 /excalidraw-diagram。
- **image-to-svg-flowchart** — 把已有的流程图/架构图/泳道图截图还原成可编辑矢量 SVG + 单文件交互 HTML。流程：视觉读图 → OpenCV(cv2) 检测节点/色块坐标并生成 debug 叠图校验 → 通用 layout JSON → 渲染；交互 HTML 默认 100% 完整展示、下方工具条、Ctrl+滚轮/拖动平移、点击节点显示节点编号/阶段/泳道/标签/描述；不绑定业务字段，不做 Excel/规则映射。缺 cv2 自动装 `opencv-python-headless`，失败降级为人工估坐标。触发：用户提供流程图截图并要求「照着这张图重画成 SVG / 可编辑流程图 / 交互流程图 / 还原流程图」。
- **opengame-gui** — 做游戏 UI / 游戏界面设计时，用 OpenGame Game UI Database（MCP server `opengame-gui`，工具 `mcp__opengame-gui__*`）按游戏、屏幕类型、美术风格、品类、平台、年代、视角找参考画面与整套界面。自动触发：用户要做游戏 HUD、主菜单、背包、地图、技能树、角色选择、商店、任务、结算、设置等界面，或说「参考某某游戏的界面」「游戏 UI 灵感」「游戏界面风格」「找几个游戏 UI 参考」；也用于为 Sheet / Figma / Web 游戏界面设计收集视觉参考。工具不可用时按 references/setup.md 接入。不用于电子表格；参考图是 AI 生成的概念图，不是真实游戏截图。
- **webshot** — HTML/URL → PNG 截图技能。用系统已有浏览器（Edge/Chrome/Chromium/Brave 自动探测，零安装）无头渲染 HTML 文件、字符串或网址为 PNG；支持宽高、2x 缩放、等待 JS 渲染（--virtual-time-budget，图表类页面）。内置浏览器探测链脚本 webshot.ps1（防 stderr 误杀、输出校验）。触发：用户说"截图""HTML转图片""网页截图""README 配图""生成分享图""图表截成 PNG"。

### CNB

- **cnb-token** — 引导用户创建或粘贴 CNB 访问令牌（PAT）并持久化，安装 cnb CLI 并配置 git 凭据，使 cnb 命令行与 git push/pull 到 cnb.cool 免密可用。首次配置 CNB 工具链、cnb 命令报 401/403、或 git 推拉 cnb.cool 要求认证时使用。

### Web

- **firecrawl-usage** — Firecrawl 抓取服务的 agent 使用元工作流。何时用（批量 crawl 整站转 Markdown、search 全文返回、changeTracking 页面监控、Alexandria 结构化数据源）、三层接入（零安装 npx scrape 免注册 / login --browser 解锁 crawl·search·map / Local 版 cargo install，Windows 未实测）、CLI 速查与实测坑（无 --markdown flag、Cloud 代理隧道坑、scrape 是唯一免 key 操作）。与 web-reader-wx 分工：单页读取走那个路由器，批量/搜索取数走本技能。
- **modern-web-guidance-usage** — Google 官方 Web 现代化指导工具（Chrome/Edge/Firefox/MDN 联合维护）的 agent 使用元工作流。何时用（写 Web UI/CSS/客户端 JS 前查最佳实践、legacy-scan 扫描旧代码现代化机会）、CLI 三入口（search/retrieve/legacy-scan --json）、实测坑（install 非 TTY 必须带参、query 不带框架名、遥测关闭）。与 astryx-usage 分工：那个管组件从哪来，本技能管代码写法对不对。

## 目录结构

```
skills/
├── teaching/          # 教学类技能
│   ├── socratic-tutor/
│   ├── eli5-zh/
│   ├── learn-by-minimal/
│   ├── learn-kit/    # 主题→思维导图+Excel 学习包（盲区自测/学习路线/练习/图表/链接/仪表盘）
│   ├── mental-map/
│   └── learn-by-doing/
├── kazik/             # 卡兹克 Prompt 合集（12 个方法 skill + 每日认知拓展）
│   ├── bidirectional-steelman/  # 双向钢人论证
│   ├── claim-fact-check/  # 事实核查与推理审查
│   ├── cognitive-expansion/  # 最近发展区每日认知拓展
│   ├── cross-domain-solution-transfer/  # 跨领域借解
│   ├── dual-layer-explanation/  # 双层解释法
│   ├── first-principles-rebuild/  # 第一性原理重建
│   ├── hidden-talent-discovery/  # 挖掘隐藏天赋
│   ├── horizontal-vertical-research/  # 横纵分析法
│   ├── life-design-blueprint/  # 人生设计术
│   ├── minimum-viable-experiment/  # 最小可行实验
│   ├── multi-expert-consultation/  # 多专家会诊
│   ├── reverse-example-deconstruction/  # 反向拆解
│   └── socratic-question-diagnosis/  # 苏格拉底式提问
├── productivity/      # 效率类技能
│   ├── bookpipe/  # forcoder 每日书籍流水线（suufun 加速 + book-to-skill 闭环转换 + 防漏单）
│   ├── guided-book-reader/  # 英文技术书 PDF 带读
│   ├── interview-coach/  # 面试备战教练
│   ├── grill-one/  # 单问版 grilling
│   ├── grill-one-with-docs/  # 单问版 grill-with-docs（访谈+ADR/术语表沉淀）
│   ├── lean-describe-wx/  # 模糊描述快速锁定：lean 引导词一轮填空 + 可携带描述
│   ├── domain-modeling-wx/  # 领域建模 wx 版（GLOSSARY 术语层 + CONTEXT 关系层 + ADR）
│   ├── retro-wx/  # 会话复盘：七类扫描改环境，支持 grep 五源历史会话，只提议不执行
│   ├── ask-wx/  # 工作流主线路由器：默认 grill-one-with-docs 入口，中后段指向 matt 系
│   ├── goal-recall/  # 强制回忆锚点（状态卡对照目标，找回最初计划继续干）
│   ├── step-card-wx/  # 保姆级测试/操作步骤卡（基础档+验收档）
│   ├── verify-manual-after-implementation/  # 实现后手动验收手册生成（含结构化操作约定）
│   ├── verify-run/  # opencli 通用自动验证执行器（手册/仓库/URL 三档输入）
│   ├── verify-replay/  # 验证全绿后固化 YAML 回放清单
│   ├── ssh-key-setup/ # 新机器 SSH 密钥初始化 + 多端登记
│   ├── sync-workbuddy/ # 技能仓库克隆 → WorkBuddy 技能目录复制同步（含脚本）
│   ├── branch-management/ # 通用 Git 分支管理操作
│   ├── pathfinder/   # 拒绝许愿的任务找路手册（盘点→缺口→开源→造→证据回报）
│   ├── worktree/  # Git worktree 隔离工作：.wt- 目录隔离、全生命周期、归属盘点
│   ├── set-worktrunk/ # worktrunk CLI 一次性安装配置：winget+PATH+shell 集成+Windows 撞名/CoW 说明
│   ├── set-freefall/  # Freefall Windows 预览版：MSI 校验安装 + tokenhub 模型网关配置 + dry-run/Background 验证 + 语音现状
│   ├── set-douyin-open-cli/ # 抖音开放 CLI：免 Node 安装 + 扫码授权（begin/complete）+ scope 写权限告知 + Windows 无 self update
│   ├── consensus-tech-research/ # 基于共识的技术选型调研
│   ├── writing-for-agents-wx/  # 写给 agent 的文档（中文版写作规范）
│   ├── wait-what-wx/  # 没懂就喊停（中文版）
│   ├── where-am-i-wx/  # 迷路就喊地图：当前任务/对话的决策定位图（中文版）
│   ├── source-trace-wx/  # 追踪回答的原始依据与来源（一手来源补查）
│   ├── ai-daily-brief/  # AI 每日简报（AI HOT 新闻 + GitHub trending + Star History 月报）
│   ├── dsh-plugin-brief/  # DSH 插件简报（插件动态 + 周下载热榜，ai-daily-brief 姊妹篇）
│   ├── web-reader-wx/  # 网页读取工具路由器（WebFetch/lightpanda/opencli browser 三分流 + 降级链）
│   ├── article-fetch-wx/  # 文章发现与抓取（公众号搜狗/镜像列表 + anysearch extract + opencli 兜底）
│   ├── upward-networking/ # 向上社交和高价值关系经营
│   ├── doc-append-log/  # 只追加文档/日志历史机制（INDEX.md + 脚本，目录无关）
│   ├── find-capability/  # 缺工具/能力时自动用 ai-powered 找替代（search → listing → status → install）
│   ├── next-step/  # 下一步规划：复盘现状 + 3-5 个带价值/代价/何时选的下一步，标出性价比最高
│   ├── oss-finder/  # GitHub 项目发现：贡献/选型/学习三意图（gh + web 两段式）
│   ├── oss-triage/  # GitHub 开源贡献第二步：选 issue + 读代码
│   ├── oss-contribute/  # GitHub 开源贡献第三步：fork → 改 → PR（全确认制）
│   ├── closed-loop/  # 广义闭环驱动器：动态闭环体检 + 可选陪跑 + 曳光弹验证硬门槛
│   ├── playbook/  # 领域专家路线：行家视角给带顺序/完成标准/坑位预警的推荐路线，可多专家会诊
│   ├── consensus-check/  # 共识审计：共识清单具体化对账，标 ✅/⚠️/❓ 暴露隐藏模糊点
│   ├── skill-iterate/  # skill 迭代打磨：摩擦→小步修改（±10 行），同步真相源，只提议 commit
│   ├── loop-driver/  # 环式自进化调度器：收目标→选组合→执行→记分→沉淀调权重，skill 内容不污染
│   ├── cn-brief-wx/  # 中文简报：把 agent 的英文步骤/工具调用/输出翻译成中文复述
│   ├── research-wx/  # 中文版研究：后台 agent 调研一手来源，结论带出处存进仓库
│   ├── rust-windows-setup/  # Windows 上稳健安装 Rust 工具链（含 C 编译器依赖，如 rusqlite）
│   ├── setup-opencli/  # OpenCLI 浏览器桥接配置：CLI + Chrome 扩展 + doctor 验证
│   ├── setup-dws/  # 钉钉 dws CLI：npm 安装 + OAuth 扫码登录（认证自管，零环境变量）
│   ├── setup-feishu-cli/  # 飞书 lark-cli：安装/更新 + 官方 lark-* 技能包 + config init/bind + 设备流登录 + 排障
│   ├── setup-tapd/  # TAPD tapd-cli：官方发版页 exe + 用户级 env 三件套（endpoint/token/workspace）
│   ├── setup-tencent-docs/  # 腾讯文档：官方技能安装 + TENCENT_DOCS_TOKEN 用户级 env（无本地 CLI）
│   ├── setup-claude-code/  # 新机器 Claude Code 关键设置：跳过 WebFetch 预检 + 完全权限
│   ├── setup-last30days/  # last30days 研究技能环境配置：LAST30DAYS_PYTHON 解析 + 最小配置 + diagnose/冒烟 + 国内网络替代策略
│   ├── setup-cli-hub/  # CLI-Anything/CLI-Hub：hub 双分支安装（uv tool / pyenv 直装）+ meta-skill + 冒烟 + 三大坑
│   ├── setup-git-bash/  # 把 Git Bash 注册进 Windows Terminal：固定 GUID 幂等写入 + 备份校验回滚 + fragment 备选
│   ├── handoff-wx/  # 泛化交接文档：压缩当前对话供下个 agent 接手（temp/tmp handoffs 存储，不限代码）
│   └── show-me-wx/  # 通用结果导览：产物地图 + 图示 + 游览路线（save 可落盘，不限代码）
├── frontend/           # 前端开发类技能
│   ├── astryx-usage/  # Astryx 设计系统 agent 元工作流：何时 init + 五步循环 + agent flag + 实测坑（不覆盖组件 API）
├── design/            # 设计 / 可视化类技能
│   ├── visualise/      # 内联可视化渲染（SVG/HTML/Chart.js，含 references/ 规范）
│   ├── tui-diagram/    # TUI 终端字符画图（Unicode 盒线，9 类图型路由）
│   ├── excalidraw-diagram/ # 手绘风 Excalidraw 图生成（.excalidraw 文件 + 分享链接）
│   ├── image-to-svg-flowchart/ # 图片流程图 → 可编辑 SVG + 交互 HTML（cv2 测坐标 + 通用 layout）
│   ├── opengame-gui/    # 游戏 UI 参考检索（OpenGame Game UI Database MCP：按游戏/屏类型/画风找参考）
│   └── webshot/        # HTML → PNG 截图（浏览器无头渲染，自动探测 Edge/Chrome）
├── backend/           # 后端开发类技能
├── pstack/            # pstack 自洽版同步（Gitee main 重建 + 本机安装）
│   └── sync-pstack/   # 从 base 重建自洽 agent 版（tdd/teach 改名 + 重写引用 + Cursor→通用 agent）
├── cnb/               # CNB 平台相关技能（建仓/提交/PR/流水线入口）
│   └── cnb-token/  # CNB 访问令牌初始化（PAT 创建+持久化，建仓前置）
├── web/               # 网页抓取 / Web 开发知识类技能
│   ├── firecrawl-usage/  # Firecrawl 抓取服务元工作流（何时用/三层接入/CLI 速查/实测坑）
│   └── modern-web-guidance-usage/  # Web 现代化最佳实践查询+旧代码扫描（search/retrieve/legacy-scan）
├── devops/            # 运维 / CI-CD 类技能
│   ├── bot-skill-sync/  # 本地技能同步到 bot 宿主（list 对比 / push 覆盖保护 .env / remove 软删备份）
│   ├── gitlab-runner-provision/  # GitLab Runner 新机器部署（SSH→Docker→Runner→CI 跑通）
│   ├── gitlab/  # GitLab 平台操作（MR 生命周期 / API·pipeline·tag·分支保护·凭据 / reviewer·assignee / glab→curl 兜底）
│   ├── npm-publish/  # npm 发包：publishConfig 钉源 + 设备授权登录 + passkey 2FA + 发前预检 + 排障（TOTP 已停用）
│   ├── set-openmausbot/  # OpenMausBot 服务器部署（镜像离线搬运→登录→隧道→配对→引擎→验收）
│   ├── set-excel/    # 新机 Excel 前置：Python 库（openpyxl/pandas/xlsxwriter/markitdown）+ 官方 xlsx 技能
│   ├── set-lightpanda/  # Lightpanda Browser MCP 服务器部署（镜像搬运→容器→Nginx 反代+白名单→接入→验收→升级）
│   ├── set-markmap/  # markmap 思维导图技能安装/同步 + Markdown→离线 HTML 生成（100vh 自适应 + 预设/展开/搜索）
│   ├── set-mindlm/  # Mindlm MCP 安装/接入（DSH/Claude/Codex/CodeBuddy）+ JSON-RPC 冒烟
│   ├── set-ai-powered/  # ai-powered.com 目录 MCP 接入 DSH（4 工具 / 代理坑 ~/.dsh/.env / 写 profile 校验）
│   ├── set-dsh-tui/  # DSH CLI 安装 + TUI 配置（profile 体系→凭据服务→模型 patch→权限→TUI 插件豁免安装）
│   ├── set-dsh-tui-panels/  # 侧栏面板四件套（GitHub/GitLab/Gitee/CNB 收件面板安装与配置）
│   ├── set-dsh-tui-fork/  # dsh-tui hard fork 安装/更新/跟随/回滚（fork-main 产品线，tarball 发布）
│   ├── dst-change-handoff/  # dsh-tui 改动的收口门与交接单（自动触发：可能弄坏包的动作；产出一份自包含 MD）
│   ├── set-dsh-models/  # DSH 模型路由配置与排障（patch 模板 / 两行 schema / 症状速查 / 禁用内置官方路由 / orca acp 特例）
│   ├── set-orca/  # Orca 客户端 + 3 个官方技能按需安装（orca-cli / orca-computer-use / orchestration）
│   ├── set-skill-stack/  # 技能栈目录 + 按需真装（基线/按需两级目录表 + 按需安装器 + 对账）
│   ├── set-engram/   # engram 安装/升级 + 多 agent 接入（CLI/MCP，doctor 验收）
│   ├── set-sheet/    # Sheet 桌面端安装/更新 + MCP 接入（DSH/Claude/Codex/OpenCode）+ 官方设计指南技能 + 冒烟
│   ├── set-opengame-gui/  # OpenGame Game UI Database 远程 MCP 接入 DSH（patch + 代理 env + 校验/回滚）
│   ├── troubleshoot-deepexiworks/  # 滴普works 2.0 排障（只读取证脚本 + 启动阶段/失败原因/分级修复）
│   └── repo-init/  # 仓库初始化引导器（新仓 0→1 / 存量补缺 / 分支保护）
├── personal/          # 个人效率类技能
│   ├── weekly-report/  # 周报生成器（例会全文 → 单人周报邮件正文）
│   ├── wx-flow/        # 个人全任务流程驱动器（grill → 隔离 → 开发 → 验证 → 三档停靠提交）
│   ├── machine-snap/   # 机器级环境快照（CLI+MCP+PATH → manifest，新机 restore）
│   ├── agent-memory-sync/ # 各 agent 记忆 → engram 增量同步（扫描→勾选→指纹增量→AGENTS.md 指引）
│   ├── engram-usage/  # engram 记忆库日常使用手册（查重/合并/时间线）
└── skill-curator/     # 技能市场策展（plugin.json / README / 磁盘三者一致）
```

## 后续计划

持续添加新技能，包括但不限于：

- 写作类
- 分析类
- 更多开发工作流类
