#!/usr/bin/env bash
# 复制安装（--copy）：各 agent 目录写入独立副本而非软链，不依赖 symlink
# 一键安装 SHYXIN/skills + 基线推荐搭配（humanlayer show-me / pstack / mattpocock / opencli / anysearch / last30days / icm-architect / frontend-design / antislop / visual-verdict）到本地 agent
# 低频项（asd-ste100 / book-to-skill / rea / agent-reach / CLI-Anything / Impeccable / UI craft / Design taste frontend）已转为按需安装：见随包的 set-skill-stack 技能
#
# 远程一键运行（无需克隆仓库）:
#   curl -fsSL https://raw.githubusercontent.com/SHYXIN/skills/master/install.sh | bash
#   curl -fsSL https://raw.githubusercontent.com/SHYXIN/skills/master/install.sh | bash -s -- "codebuddy claude-code codex hermes-agent opencode"
#
# 本地运行:
#   ./install.sh                                          # 默认装到 codebuddy claude-code codex hermes-agent opencode（全局）
#   ./install.sh codebuddy                               # 只装 codebuddy
#   ./install.sh "codebuddy codex"                       # 自定义 agent 列表
#
# 注意：本脚本走上游 vercel-labs/skills（npx skills），其 agent 注册表里没有 dsh，
# 装不到 DeepexiWorks 桌面端；需要 dsh 请用国内通道 install-cn.sh（cn-skills）。
set -euo pipefail

AGENTS="${1:-codebuddy claude-code codex hermes-agent opencode}"

echo "📦 安装 SHYXIN/skills -> agents: $AGENTS"
# 未加引号以让空格分隔的 agent 列表展开为多个 -a 参数
npx skills@latest add SHYXIN/skills -y --copy -g -a $AGENTS

echo "📦 安装 humanlayer/skills show-me (推荐搭配) -> agents: $AGENTS"
npx skills@latest add humanlayer/skills --skill show-me -y --copy -g -a $AGENTS

# pstack 整包（国外上游 backnotprop/pstack，仍用原名 tdd/teach；自带 unslop，故不再单独装 cursor/plugins）
echo "📦 安装 pstack (推荐搭配，整包) -> agents: $AGENTS"
npx skills@latest add backnotprop/pstack -y --copy -g -a $AGENTS

# mattpocock/skills 放在 pstack 之后：国外上游 pstack 用原名 tdd/teach，后装者胜，这里让 matt 版覆盖 pstack 版
# （matt 的 tdd/teach 带额外参考文件且被其 /implement、/ask-matt 内部依赖，语义更完整）
# 国内 Gitee 自洽版已把 pstack 的 tdd/teach 改名为 tdd-pstack/teach-pstack，无此顺序要求
echo "📦 安装 mattpocock/skills (推荐搭配) -> agents: $AGENTS"
npx skills@latest add mattpocock/skills -y --copy -g -a $AGENTS

# opencli：让 agent 操控用户日常 Chrome（带登录态）。CLI 是本体，技能是说明书，两者都装
# 技能装全量（usage/browser/smart-search/autofix/adapter-author），它们成套互相引用
echo "📦 安装 opencli CLI + 全部 opencli 技能 -> agents: $AGENTS"
if ! command -v opencli >/dev/null 2>&1; then
  if ! npm install -g @jackwener/opencli; then
    echo "⚠️  opencli CLI 安装失败，跳过 opencli 技能"
  fi
fi
if command -v opencli >/dev/null 2>&1; then
  if npx skills@latest add jackwener/opencli -y --copy -g -a $AGENTS; then
    echo "⚠️  opencli 还需 Chrome 扩展（无法静默安装）：https://chromewebstore.google.com/detail/opencli/ildkmabpimmkaediidaifkhjpohdnifk"
    echo "    装好扩展后运行 'opencli doctor' 验证；完整引导见 setup-opencli 技能"
  else
    echo "⚠️  opencli 技能安装失败，已跳过；其余技能不受影响"
  fi
fi

# anysearch：实时搜索引擎（通用/垂直域/批量/URL 提取），consensus-tech-research 等调研技能的搜索发现层
echo "📦 安装 anysearch (推荐搭配) -> agents: $AGENTS"
if npx skills@latest add anysearch-ai/anysearch-skill -y --copy -g -a $AGENTS; then
  :
else
  echo "⚠️  anysearch 安装失败，已跳过；其余技能不受影响"
fi

# last30days：话题深挖（过去 30 天 Reddit/X/HN/YouTube/Polymarket 社区讨论），ai-daily-brief 的深挖搭档
# 引擎要求 Python 3.12+，装完跑 /setup-last30days 配解释器与最小配置
echo "📦 安装 last30days (推荐搭配) -> agents: $AGENTS"
if npx skills@latest add mvanhorn/last30days-skill -y --copy -g -a $AGENTS; then
  echo "⚠️  last30days 需要 Python 3.12+ 与环境配置，装完运行 /setup-last30days"
else
  echo "⚠️  last30days 安装失败，已跳过；其余技能不受影响"
fi

# icm-architect：把文件夹结构当 agent 架构（ICM）。Build 模式从流程描述里搭最小工作区，
# Restructure 模式审计已有目录；纯 Markdown + 标准库 Python、零依赖，无 Gitee 镜像、直连 GitHub
echo "📦 安装 icm-architect (推荐搭配，GitHub 直连) -> agents: $AGENTS"
if npx skills@latest add RinDig/icm-architect -y --copy -g -a $AGENTS; then
  :
else
  echo "⚠️  icm-architect 安装失败，已跳过；其余技能不受影响"
fi

# frontend-design：Anthropic 设计品味 skill —— 生成 UI 前定美学方向/字体/排版/token，避开 AI 套话风格
echo "📦 安装 anthropics/skills frontend-design (推荐搭配) -> agents: $AGENTS"
if npx skills@latest add anthropics/skills --skill frontend-design -y --copy -g -a $AGENTS; then
  :
else
  echo "⚠️  frontend-design 安装失败，已跳过；其余技能不受影响"
fi

# antislop：写 UI 前的硬性规则（硬门槛/目的门/质量锁 + 交付 pass/fail 报告），制止通用模板 UI
echo "📦 安装 antislop (推荐搭配) -> agents: $AGENTS"
if npx skills@latest add smartworldarafath/REA_Skill --skill antislop -y --copy -g -a $AGENTS; then
  :
else
  echo "⚠️  antislop 安装失败，已跳过；其余技能不受影响"
fi

# visual-verdict：截图 vs 参考图的结构化视觉 QA 判定（严格 JSON，90+ 阈值），源自 oh-my-claudecode
echo "📦 安装 visual-verdict (推荐搭配) -> agents: $AGENTS"
if npx skills@latest add Yeachan-Heo/oh-my-claudecode --skill visual-verdict -y --copy -g -a $AGENTS; then
  :
else
  echo "⚠️  visual-verdict 安装失败，已跳过；其余技能不受影响"
fi

echo "✅ 完成。运行 'npx skills list' 查看已安装技能。"
