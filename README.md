# SHYXIN Skills

个人 agent 技能集，按 9 个功能域组织。技能正文在 `skills/<分类>/<技能>/SKILL.md`，注册清单以 [`.claude-plugin/plugin.json`](./.claude-plugin/plugin.json) 为准。

> 国内用户走「国内安装」（Gitee + cn-skills，免翻墙）；国外用户走「国外安装」（GitHub + npx skills）。仓库主平台是 CNB（`shy-xin/skills`），推送后自动镜像到 GitHub 与 Gitee（见 [MIRROR.md](./MIRROR.md)）。

## 国内安装（免翻墙，推荐）

本仓库已镜像到 Gitee（`theshyxin/skills`），配合 [cn-skills-cli](https://github.com/SHYXIN/cn-skills-cli) 可从 Gitee 拉取，**无需翻墙**。仓库主平台是 CNB（`shy-xin/skills`），推送后自动镜像到 GitHub 与 Gitee（流向与密钥见 [MIRROR.md](MIRROR.md)）。`cn-skills-cli` 已内置别名：`SHYXIN/skills` / `mattpocock/skills` 会自动路由到 Gitee 镜像。

> **Windows 用户请直接看「方式二 · 手动命令」**——纯 npm + cn-skills 命令，PowerShell / CMD / Git Bash 通吃，无需 bash。上面的「方式一 · 一键脚本」是 bash 脚本，仅适用于 macOS / Linux / 装了 Git Bash 的 Windows。

**方式一 · 一键脚本（macOS / Linux / Git Bash）**

适合 bash 环境，一条命令拉取并安装全部：

```bash
git clone --depth 1 https://gitee.com/theshyxin/skills.git /tmp/skills-cn && bash /tmp/skills-cn/install-cn.sh; rm -rf /tmp/skills-cn
```

默认装到 `codebuddy,claude-code,codex,workbuddy,opencode,dsh`（全局；未装 DeepexiWorks 的机器会自动跳过 `dsh`）。

> `dsh` 目标 = **DeepexiWorks 桌面端**。它把技能复制到桌面端**当前活跃账号**的 `<DSH home>/skills`，即「发现 → 已安装技能」读取的位置；本机没装桌面端（或从没启动过）时会自动跳过，不报错、也不在当前目录留下东西；桌面端切换账号后需重跑一次。

**方式二 · 手动命令（推荐，全平台通用）**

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

# 5) 安装推荐搭配 bro 整包（Gitee 自洽 agent 版 theshyxin/bro；bro-bro / sharpen-bro / recap-bro 已避开重名）
cn-skills add https://gitee.com/theshyxin/bro --copy --yes --global --agent codebuddy,claude-code,codex,workbuddy,opencode,dsh

# 6) 安装 opencli CLI + 全部 opencli 技能（让 agent 操控日常 Chrome；CLI 已装则跳过 npm 那步）
npm install -g @jackwener/opencli --registry=https://registry.npmmirror.com
cn-skills add jackwener/opencli --copy --yes --global --agent codebuddy,claude-code,codex,workbuddy,opencode,dsh

# 注意：还需手动装 Chrome 扩展（无法静默安装）
# 装好后 opencli doctor 验证，完整引导见 setup-opencli 技能

# 7) anysearch：实时搜索引擎（通用/垂直域/批量/URL 提取），consensus-tech-research 等调研技能的搜索发现层（无 Gitee 镜像，直连 GitHub，可能慢）
cn-skills add anysearch-ai/anysearch-skill --copy --yes --global --agent codebuddy,claude-code,codex,workbuddy,opencode,dsh

# 8) last30days：话题深挖（过去 30 天 Reddit/X/YouTube/TikTok/HN/Polymarket/GitHub 社区讨论），ai-daily-brief 的深挖搭档（无 Gitee 镜像，直连 GitHub）
# 引擎要求 Python 3.12+，装完运行 /setup-last30days 配解释器与最小配置
cn-skills add mvanhorn/last30days-skill --copy --yes --global --agent codebuddy,claude-code,codex,workbuddy,opencode,dsh

# 9) icm-architect：文件夹结构即 agent 架构（ICM），搭工作区或重构已有目录（无 Gitee 镜像，直连 GitHub，可能慢）
cn-skills add RinDig/icm-architect --copy --yes --global --agent codebuddy,claude-code,codex,workbuddy,opencode,dsh

# 10) frontend-design：Anthropic 设计品味 skill（生成 UI 前定美学方向/字体/排版/token，避开 AI 套话风格；无 Gitee 镜像，直连 GitHub，可能慢）
cn-skills add anthropics/skills --skill frontend-design --copy --yes --global --agent codebuddy,claude-code,codex,workbuddy,opencode,dsh

# 11) antislop：防模板化 UI 的硬性规则 skill（硬门槛/目的门/质量锁 + 交付 pass/fail 报告；无 Gitee 镜像，直连 GitHub，可能慢）
cn-skills add smartworldarafath/REA_Skill --skill antislop --copy --yes --global --agent codebuddy,claude-code,codex,workbuddy,opencode,dsh

# 12) visual-verdict：截图 vs 参考图的结构化视觉 QA 判定（严格 JSON，90+ 阈值；无 Gitee 镜像，直连 GitHub，可能慢）
cn-skills add Yeachan-Heo/oh-my-claudecode --skill visual-verdict --copy --yes --global --agent codebuddy,claude-code,codex,workbuddy,opencode,dsh

# 13) 公司内部 dp-* 技能（DeepWorks 工具链，从公司 GitLab 拉取，需内网权限；装完见 ask-dp 路由器说明）
cn-skills add deepexi/skills/wangxin --copy --yes --global --agent codebuddy,claude-code,codex,workbuddy,opencode,dsh

# 14) dsh-doc：DSH 本体问答（前提：本机装有 DSH）
cn-skills add github:deepseek-ai/deepseek-harness --skill dsh-doc --copy --yes --global --agent codebuddy,claude-code,codex,workbuddy,opencode,dsh

# 15) dsh-tui-guide：TUI 使用手册
cn-skills add github:ccch1mneyyy/dsh-TUI --skill dsh-tui-guide --copy --yes --global --agent codebuddy,claude-code,codex,workbuddy,opencode,dsh
```

> 说明：`--agent` 逗号分隔列表在 PowerShell / CMD / Git Bash 下均可直接使用（dsh-doc/dsh-tui-guide 走稀疏拉取）。装完可用 `cn-skills update` 随时更新（详见下方「更新（国内）」）。
> 低频/按需推荐项（asd-ste100 / book-to-skill / rea / agent-reach / CLI-Anything / Orca 三件套 / Impeccable / UI craft / Design taste frontend / UI UX Pro Max）不在上面的默认清单里：想用时对 agent 说一声，由随包的 **set-skill-stack** 技能按需真装；各项目链接见下方「推荐搭配」。
> 列表里的 `dsh` = **DeepexiWorks 桌面端**；装到哪个目录、各版本怎么读，见「方式一」下的说明。

**更新（国内）**

```bash
cn-skills update            # 更新全部（lock 记录里的 skills）
cn-skills update socratic-tutor   # 只更新某个
```

> 通过 `cn-skills add` 安装的技能会自动记录 lock；`npx skills add` 装的也能更新（兼容读取同一份 `~/skills-lock.json`）。

## 国外安装（GitHub + npx skills）

通过 [vercel-labs/skills](https://github.com/vercel-labs/skills) 的 `npx skills` 安装，无需克隆本仓库。

```bash
# 一键安装（远程拉取并运行）
curl -fsSL https://raw.githubusercontent.com/SHYXIN/skills/master/install.sh | bash
# 自定义 agent：
curl -fsSL https://raw.githubusercontent.com/SHYXIN/skills/master/install.sh | bash -s -- "codebuddy claude-code codex hermes-agent opencode"
# 固定版本：把 URL 里的 master 换成 tag（如 v1.0.0）
```

```bash
# 或克隆后本地运行
git clone https://github.com/SHYXIN/skills.git && cd skills
./install.sh [agent...]

# 或只手动装本仓库：
npx skills@latest add SHYXIN/skills -y --copy -g -a codebuddy claude-code codex hermes-agent opencode
```

- 这里的 `curl … | bash` 需要 bash（macOS / Linux / Git Bash）；原生 cmd / PowerShell 请参照上面的手动命令，把 `cn-skills` 换成 `npx skills@latest`。
- **这条路装不到 `dsh`（DeepexiWorks）**：请走「国内安装」的 `cn-skills` 通道。
- 完整命令、选项与排障见 [NPX-SKILLS.md](./NPX-SKILLS.md)。

## 分类导航

- [setup](./skills/setup/) — 安装 / 接入 / 环境配置（新增 `set-*` 技能看 [编写参考](./skills/setup/README.md)）
- [thinking](./skills/thinking/) — 思维碰撞 / 澄清 / 自驱调度
- [research](./skills/research/) — 调研 / 选型 / 信息获取
- [workflow](./skills/workflow/) — 交付流程 / 验证 / 工程文档
- [design](./skills/design/) — 设计 / 可视化 / 前端
- [teaching](./skills/teaching/) — 学习 / 讲解
- [personal](./skills/personal/) — 个人 / 记忆 / 职业
- [devops](./skills/devops/) — 平台运维 / 发布 / 排障
- [meta](./skills/meta/) — 技能与 agent 文档工程

这里不再逐条列技能：`skills/` 目录本身就是清单，每个技能的用途与用法见各自 `SKILL.md`。

## 推荐搭配（按需）

一键脚本已带基线搭配；低频 / 按需项对 agent 说一声，由随包的 `set-skill-stack` 技能按需安装。各项目的完整介绍见其仓库：

- [mattpocock/skills](https://github.com/mattpocock/skills) — 社区高质量技能集（TS / 工程实践）
- [humanlayer/skills](https://github.com/humanlayer/skills) — show-me：讲解自动配图表与 HTML artifact
- [backnotprop/pstack](https://github.com/backnotprop/pstack) — 方法论底座（国内自洽版：[theshyxin/pstack](https://gitee.com/theshyxin/pstack)）
- [backnotprop/bro](https://github.com/backnotprop/bro) — 日常 QoL 小工具合集（国内自洽版：[theshyxin/bro](https://gitee.com/theshyxin/bro)）
- [jackwener/opencli](https://github.com/jackwener/opencli) — 让 agent 操控日常 Chrome（需另装 Chrome 扩展，完整引导见 `setup-opencli`）
- [danyuchn/asd-ste100-skill](https://github.com/danyuchn/asd-ste100-skill) — ASD-STE100 受控英语改写
- [hugohe3/ppt-master](https://github.com/hugohe3/ppt-master) — 从文档生成可编辑 PPTX
- [virgiliojr94/book-to-skill](https://github.com/virgiliojr94/book-to-skill) — 把书 / 资料蒸馏成技能
- [morluto/rea](https://github.com/morluto/rea) — 全栈逆向（Reverse Engineer Anything）
- [Panniantong/Agent-Reach](https://github.com/Panniantong/Agent-Reach) — 14 渠道平台级只读访问（字幕/评论/登录内容）；按需安装见 `/set-agent-reach`
- [anysearch-ai/anysearch-skill](https://github.com/anysearch-ai/anysearch-skill) — 实时搜索（通用 / 垂直 / 批量 / URL 提取）
- [mvanhorn/last30days-skill](https://github.com/mvanhorn/last30days-skill) — 近 30 天社区讨论深挖（装后跑 `/setup-last30days`）
- [RinDig/icm-architect](https://github.com/RinDig/icm-architect) — 文件夹结构即 agent 架构（ICM）
- [HKUDS/CLI-Anything](https://github.com/HKUDS/CLI-Anything) — agent-native CLI 市场
- [meta/astryx](https://github.com/meta/astryx) — Meta 开源 React 设计系统
- [google-gemini/demolab](https://github.com/google-gemini/demolab) — Gemini 团队 skill 合集：deep-research / gemini-frontend-design / nano-banana-parallax / research-visuals（Apache-2.0；按需装，见 `set-skill-stack`）
- [anthropics/skills](https://github.com/anthropics/skills) — frontend-design 等
- [smartworldarafath/REA_Skill](https://github.com/smartworldarafath/REA_Skill) — antislop 等
- [Yeachan-Heo/oh-my-claudecode](https://github.com/Yeachan-Heo/oh-my-claudecode) — visual-verdict
- [pbakaus/impeccable](https://github.com/pbakaus/impeccable) — 全流程设计工作台
- [educlopez/ui-craft](https://github.com/educlopez/ui-craft) — Web UI 工程规范
- [Leonxlnx/taste-skill](https://github.com/Leonxlnx/taste-skill) — design-taste-frontend
- [nextlevelbuilder/ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) — UI/UX 设计智能库
- [deepseek-ai/deepseek-harness](https://github.com/deepseek-ai/deepseek-harness) — DSH 官方技能（dsh-doc）
- [ccch1mneyyy/dsh-TUI](https://github.com/ccch1mneyyy/dsh-TUI) — dsh-tui-guide

> 同名技能 `tdd` / `teach` 的取舍与国内自洽版说明见 `sync-pstack` 技能。
> bro 的 Gitee 镜像与自洽版（`bro-bro` / `sharpen-bro` / `recap-bro`）说明见 `sync-bro` 技能。
