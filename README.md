# SHYXIN Skills

个人 agent 技能集，按 9 个功能域组织。技能正文在 `skills/<分类>/<技能>/SKILL.md`，注册清单以 [`.claude-plugin/plugin.json`](./.claude-plugin/plugin.json) 为准。

> 国内用户走「国内安装」（Gitee + cn-skills，免翻墙）；国外用户走「国外安装」（GitHub + npx skills）。仓库主平台是 CNB（`shy-xin/skills`），推送后自动镜像到 GitHub 与 Gitee（见 [MIRROR.md](./MIRROR.md)）。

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

## 国内安装（免翻墙，推荐）

本仓库已镜像到 Gitee（`theshyxin/skills`），配合 [cn-skills-cli](https://github.com/SHYXIN/cn-skills-cli) 从 Gitee 拉取。`cn-skills-cli` 已内置别名：`SHYXIN/skills` 会自动路由到 Gitee 镜像。

**手动命令（推荐，Windows / macOS / Linux 通用）**

```bash
npm install -g cn-skills-cli@latest --registry=https://registry.npmmirror.com
cn-skills add SHYXIN/skills --copy --yes --global --agent codebuddy,claude-code,codex,workbuddy,opencode,dsh
cn-skills update            # 更新全部
cn-skills update <技能名>   # 只更新一个
```

`--agent` 逗号列表在 PowerShell / CMD / Git Bash 均可直接用。`dsh` = DeepexiWorks 桌面端（装到当前活跃账号的 `<DSH home>/skills`；未装会自动跳过；切换账号后重跑）。Windows 原生 cmd / PowerShell 请用上面的手动命令，不要跑下面的 bash 一键脚本。

**一键脚本（macOS / Linux / Git Bash）**

```bash
git clone --depth 1 https://gitee.com/theshyxin/skills.git /tmp/skills-cn && bash /tmp/skills-cn/install-cn.sh; rm -rf /tmp/skills-cn
# 自定义 agent 列表：
git clone --depth 1 https://gitee.com/theshyxin/skills.git /tmp/skills-cn && bash /tmp/skills-cn/install-cn.sh "codebuddy,claude-code,codex"; rm -rf /tmp/skills-cn
```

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

## 推荐搭配（按需）

一键脚本已带基线搭配；低频 / 按需项对 agent 说一声，由随包的 `set-skill-stack` 技能按需安装。各项目的完整介绍见其仓库：

- [mattpocock/skills](https://github.com/mattpocock/skills) — 社区高质量技能集（TS / 工程实践）
- [humanlayer/skills](https://github.com/humanlayer/skills) — show-me：讲解自动配图表与 HTML artifact
- [backnotprop/pstack](https://github.com/backnotprop/pstack) — 方法论底座（国内自洽版：[theshyxin/pstack](https://gitee.com/theshyxin/pstack)）
- [jackwener/opencli](https://github.com/jackwener/opencli) — 让 agent 操控日常 Chrome（需另装 Chrome 扩展，完整引导见 `setup-opencli`）
- [danyuchn/asd-ste100-skill](https://github.com/danyuchn/asd-ste100-skill) — ASD-STE100 受控英语改写
- [hugohe3/ppt-master](https://github.com/hugohe3/ppt-master) — 从文档生成可编辑 PPTX
- [virgiliojr94/book-to-skill](https://github.com/virgiliojr94/book-to-skill) — 把书 / 资料蒸馏成技能
- [morluto/rea](https://github.com/morluto/rea) — 全栈逆向（Reverse Engineer Anything）
- [Panniantong/Agent-Reach](https://github.com/Panniantong/Agent-Reach) — 15 平台互联网访问路由
- [anysearch-ai/anysearch-skill](https://github.com/anysearch-ai/anysearch-skill) — 实时搜索（通用 / 垂直 / 批量 / URL 提取）
- [mvanhorn/last30days-skill](https://github.com/mvanhorn/last30days-skill) — 近 30 天社区讨论深挖（装后跑 `/setup-last30days`）
- [RinDig/icm-architect](https://github.com/RinDig/icm-architect) — 文件夹结构即 agent 架构（ICM）
- [HKUDS/CLI-Anything](https://github.com/HKUDS/CLI-Anything) — agent-native CLI 市场
- [meta/astryx](https://github.com/meta/astryx) — Meta 开源 React 设计系统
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
