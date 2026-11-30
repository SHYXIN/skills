#!/usr/bin/env bash
# 复制安装（--copy）：各 agent 目录写入独立副本而非软链，不依赖 symlink
# 一键安装 SHYXIN/skills + 推荐搭配（humanlayer show-me / pstack / mattpocock / opencli / asd-ste100 / book-to-skill / rea / anysearch / last30days）到本地 agent
#
# 远程一键运行（无需克隆仓库）:
#   curl -fsSL https://raw.githubusercontent.com/SHYXIN/skills/master/install.sh | bash
#   curl -fsSL https://raw.githubusercontent.com/SHYXIN/skills/master/install.sh | bash -s -- "codebuddy claude-code codex hermes-agent opencode"
#
# 本地运行:
#   ./install.sh                                          # 默认装到 codebuddy claude-code codex hermes-agent opencode（全局）
#   ./install.sh codebuddy                               # 只装 codebuddy
#   ./install.sh "codebuddy codex"                       # 自定义 agent 列表
set -euo pipefail

AGENTS="${1:-codebuddy claude-code codex hermes-agent opencode}"

echo "📦 安装 SHYXIN/skills -> agents: $AGENTS"
# 未加引号以让空格分隔的 agent 列表展开为多个 -a 参数
npx skills@latest add SHYXIN/skills -y --copy -g -a $AGENTS

echo "📦 安装 humanlayer/skills show-me (推荐搭配) -> agents: $AGENTS"
npx skills@latest add humanlayer/skills --skill show-me -y --copy -g -a $AGENTS

# pstack 整包（poteto-mode 路由 + 23 playbook + 24 principle，自带 unslop，故不再单独装 cursor/plugins）
echo "📦 安装 pstack (推荐搭配，整包) -> agents: $AGENTS"
npx skills@latest add backnotprop/pstack -y --copy -g -a $AGENTS

# mattpocock/skills 放在 pstack 之后：同名技能 tdd/teach 后装者胜，这里让 matt 版覆盖 pstack 版
# （matt 的 tdd/teach 带额外参考文件且被其 /implement、/ask-matt 内部依赖，语义更完整）
echo "📦 安装 mattpocock/skills (推荐搭配) -> agents: $AGENTS"
npx skills@latest add mattpocock/skills -y --copy -g -a $AGENTS

# opencli：让 agent 操控用户日常 Chrome（带登录态）。CLI 是本体，技能是说明书，两者都装
# 技能装全量（usage/browser/smart-search/autofix/adapter-author），它们成套互相引用
echo "📦 安装 opencli CLI + 全部 opencli 技能 -> agents: $AGENTS"
if ! command -v opencli >/dev/null 2>&1; then
  npm install -g @jackwener/opencli
fi
npx skills@latest add jackwener/opencli -y --copy -g -a $AGENTS
echo "⚠️  opencli 还需 Chrome 扩展（无法静默安装）：https://chromewebstore.google.com/detail/opencli/ildkmabpimmkaediidaifkhjpohdnifk"
echo "    装好扩展后运行 'opencli doctor' 验证；完整引导见 setup-opencli 技能"

# asd-ste100：ASD-STE100 受控英语规则，改写给 agent 消费的英文文本（工具描述/错误消息/提示词），防误读
echo "📦 安装 asd-ste100-skill (推荐搭配) -> agents: $AGENTS"
npx skills@latest add danyuchn/asd-ste100-skill -y --copy -g -a $AGENTS

# book-to-skill：把书/文档蒸馏成结构化技能，章节按需加载省 token（PDF 等格式转换时按需补 Python 依赖）
echo "📦 安装 book-to-skill (推荐搭配) -> agents: $AGENTS"
npx skills@latest add virgiliojr94/book-to-skill -y --copy -g -a $AGENTS

# rea（Reverse Engineer Anything）：全栈逆向 MCP 的技能说明书，轻量无依赖
# MCP server 本体（npx rea-agents setup，50MB + 逆向引擎）属"要用时再装"的重型件
echo "📦 安装 rea (推荐搭配) -> agents: $AGENTS"
npx skills@latest add morluto/rea -y --copy -g -a $AGENTS

# anysearch：实时搜索引擎（通用/垂直域/批量/URL 提取），consensus-tech-research 等调研技能的搜索发现层
echo "📦 安装 anysearch (推荐搭配) -> agents: $AGENTS"
npx skills@latest add anysearch-ai/anysearch-skill -y --copy -g -a $AGENTS

# last30days：话题深挖（过去 30 天 Reddit/X/HN/YouTube/Polymarket 社区讨论），ai-daily-brief 的深挖搭档
# 引擎要求 Python 3.12+，装完跑 /setup-last30days 配解释器与最小配置
echo "📦 安装 last30days (推荐搭配) -> agents: $AGENTS"
npx skills@latest add mvanhorn/last30days-skill -y --copy -g -a $AGENTS
echo "⚠️  last30days 需要 Python 3.12+ 与环境配置，装完运行 /setup-last30days"

# Agent-Reach（Panniantong）：15 平台互联网访问路由（网页搜索/社媒/GitHub/招聘/金融），多后端（OpenCLI/平台 CLI/API）
# 运行时本体是 Python CLI：pip install agent-reach（各平台凭据配置装完按其 SKILL.md 指引/doctor 走）
echo "📦 安装 Agent-Reach (推荐搭配) -> agents: $AGENTS"
npx skills@latest add Panniantong/Agent-Reach -y --copy -g -a $AGENTS
echo "⚠️  Agent-Reach 运行时需要 Python CLI（pip install agent-reach）与各平台凭据配置，装完按其 SKILL.md 指引走 doctor 验证"

# CLI-Anything（HKUDS，68.6k★）：agent-native CLI 市场（cli-hub 包管理器 + 151 个真实软件 CLI，按需发现安装）
# 本体：pip install cli-hub（本机验证 0.4.1）；meta-skill 让 agent 自主发现/安装 per-app CLI（不整灌 151 件）
echo "📦 安装 CLI-Anything hub + meta-skill (推荐搭配) -> agents: $AGENTS"
pip install cli-hub
npx skills@latest add HKUDS/CLI-Anything -y --copy -g -a $AGENTS --skill cli-hub-meta-skill
echo "⚠️  装完运行 /setup-cli-hub 做 hub 配置与冒烟验证"

echo "✅ 完成。运行 'npx skills list' 查看已安装技能。"
