#!/usr/bin/env bash
# 国内一键安装 SHYXIN/skills + 基线推荐搭配（pstack 与 mattpocock 走 Gitee 镜像，opencli/anysearch/last30days/icm-architect/frontend-design/antislop/visual-verdict/DSH 官方技能 直连 GitHub）
# 低频项（asd-ste100 / book-to-skill / rea / agent-reach / CLI-Anything / Impeccable / UI craft / Design taste frontend）已转为按需安装：见随包的 set-skill-stack 技能
# 复制安装（--copy）：各 agent 目录写入独立副本而非软链，不依赖 symlink
#
# 远程一键运行（Gitee 对 raw 文件有反爬拦截，curl 直接拉 /raw/ 会 403，请用 clone 方式）：
#   git clone --depth 1 https://gitee.com/theshyxin/skills.git /tmp/skills-cn && bash /tmp/skills-cn/install-cn.sh; rm -rf /tmp/skills-cn
#   git clone --depth 1 https://gitee.com/theshyxin/skills.git /tmp/skills-cn && bash /tmp/skills-cn/install-cn.sh "codebuddy,claude-code,codex,workbuddy,opencode,dsh"; rm -rf /tmp/skills-cn
#
# 本地运行：
#   ./install-cn.sh                          # 默认装到 codebuddy,claude-code,codex,workbuddy,opencode,dsh（全局）
#   ./install-cn.sh "codebuddy"              # 只装 codebuddy
#   ./install-cn.sh "codebuddy,codex"        # 自定义 agent 列表（逗号分隔）
#
# dsh = DeepexiWorks 桌面端（需 cn-skills-cli >= 0.1.25）：装到桌面端当前活跃账号的
# <DSH home>/skills，即「发现 → 已安装技能」读的位置。没装桌面端时会被自动跳过，不报错。
set -euo pipefail

AGENTS="${1:-codebuddy,claude-code,codex,workbuddy,opencode,dsh}"

# cn-skills-cli 每次都升到最新（国内用 npmmirror 加速）
# 幂等：已是最新时 npm 只做一次版本查询、不做实际改动。
# dsh 目标、稀疏拉取等能力都挂在 CLI 版本上；脚本已自动升到最新。
echo "📦 升级 cn-skills-cli 到最新（国内镜像）..."
npm install -g cn-skills-cli@latest --registry=https://registry.npmmirror.com
echo "   当前版本：$(cn-skills --version 2>/dev/null || echo '未知')"

echo "📦 安装 SHYXIN/skills (Gitee) -> $AGENTS"
cn-skills add SHYXIN/skills --copy --yes --global --agent "$AGENTS"

# pstack 整包，从 Gitee 拉取自洽 agent 版（tdd/teach 已改名 tdd-pstack/teach-pstack，默认 harness 为通用 agent）
# 用完整 gitee URL：cn-skills 的 owner/repo 简写会解析到 GitHub，而 npx skills 从 Gitee 拉取会被反爬 403
echo "📦 安装 pstack 整包 (Gitee 自洽版 theshyxin/pstack) -> $AGENTS"
cn-skills add https://gitee.com/theshyxin/pstack --copy --yes --global --agent "$AGENTS"

# mattpocock/skills：pstack 自洽版已把 tdd/teach 改名为 tdd-pstack/teach-pstack，这里装 matt 的 tdd/teach 不重名；顺序保留不影响结果
echo "📦 安装 mattpocock/skills (Gitee 镜像) -> $AGENTS"
cn-skills add mattpocock/skills --copy --yes --global --agent "$AGENTS"

# bro 整包，从 Gitee 拉取自洽 agent 版（bro-bro / sharpen-bro / recap-bro，避开 pstack 与 dsh-tui 内置命令重名）
echo "📦 安装 bro 整包 (Gitee 自洽版 theshyxin/bro) -> $AGENTS"
if cn-skills add https://gitee.com/theshyxin/bro --copy --yes --global --agent "$AGENTS"; then
  :
else
  echo "⚠️  bro 安装失败（多半是 Gitee 不可达），已跳过；其余技能不受影响"
fi

# opencli：让 agent 操控用户日常 Chrome（带登录态）。CLI 是本体，技能是说明书，两者都装
# 技能装全量（usage/browser/smart-search/autofix/adapter-author），它们成套互相引用
# 注意：@jackwener/opencli 与 jackwener/opencli 均来自 GitHub/npm 官方源，国内直连可能慢或失败
echo "📦 安装 opencli CLI + 全部 opencli 技能 -> $AGENTS"
if ! command -v opencli >/dev/null 2>&1; then
  if ! npm install -g @jackwener/opencli --registry=https://registry.npmmirror.com; then
    echo "⚠️  opencli CLI 安装失败，跳过 opencli 技能"
  fi
fi
if command -v opencli >/dev/null 2>&1; then
  if cn-skills add jackwener/opencli --copy --yes --global --agent "$AGENTS"; then
    echo "⚠️  opencli 还需 Chrome 扩展（无法静默安装）：https://chromewebstore.google.com/detail/opencli/ildkmabpimmkaediidaifkhjpohdnifk"
    echo "    装好扩展后运行 'opencli doctor' 验证；完整引导见 setup-opencli 技能"
  else
    echo "⚠️  opencli 技能安装失败（多半是 GitHub 代理不可用），已跳过；其余技能不受影响"
  fi
fi

# anysearch：实时搜索引擎（通用/垂直域/批量/URL 提取），consensus-tech-research 等调研技能的搜索发现层
# 无 Gitee 镜像，直连 GitHub（国内可能慢）
echo "📦 安装 anysearch (推荐搭配，GitHub 直连) -> $AGENTS"
if cn-skills add anysearch-ai/anysearch-skill --copy --yes --global --agent "$AGENTS"; then
  :
else
  echo "⚠️  anysearch 安装失败（多半是 GitHub 直连/代理超时），已跳过；其余技能不受影响"
fi

# last30days：话题深挖（过去 30 天 Reddit/X/HN/YouTube/Polymarket 社区讨论），ai-daily-brief 的深挖搭档
# 无 Gitee 镜像，直连 GitHub（国内可能慢）；引擎要求 Python 3.12+，装完跑 /setup-last30days 配解释器与最小配置
echo "📦 安装 last30days (推荐搭配，GitHub 直连) -> $AGENTS"
if cn-skills add mvanhorn/last30days-skill --copy --yes --global --agent "$AGENTS"; then
  echo "⚠️  last30days 需要 Python 3.12+ 与环境配置，装完运行 /setup-last30days"
else
  echo "⚠️  last30days 安装失败（多半是 GitHub 直连/代理超时），已跳过；其余技能不受影响"
fi

# icm-architect：把文件夹结构当 agent 架构（ICM）。Build 模式从流程描述里搭最小工作区，
# Restructure 模式审计已有目录；纯 Markdown + 标准库 Python、零依赖
# 无 Gitee 镜像，直连 GitHub（国内可能慢）；失败不阻塞其余安装
echo "📦 安装 icm-architect (推荐搭配，GitHub 直连) -> $AGENTS"
if cn-skills add RinDig/icm-architect --copy --yes --global --agent "$AGENTS"; then
  :
else
  echo "⚠️  icm-architect 安装失败（多半是 GitHub 直连超时），已跳过；其余技能不受影响"
fi

# frontend-design：Anthropic 设计品味 skill —— 生成 UI 前定美学方向/字体/排版/token，避开 AI 套话风格
# 无 Gitee 镜像，直连 GitHub；失败不阻塞其余安装
echo "📦 安装 anthropics/skills frontend-design (推荐搭配，GitHub 直连) -> $AGENTS"
if cn-skills add anthropics/skills --skill frontend-design --copy --yes --global --agent "$AGENTS"; then
  :
else
  echo "⚠️  frontend-design 安装失败（多半是 GitHub 直连超时），已跳过；其余技能不受影响"
fi

# antislop：写 UI 前的硬性规则（硬门槛/目的门/质量锁 + 交付 pass/fail 报告），制止通用模板 UI
# 无 Gitee 镜像，直连 GitHub；失败不阻塞其余安装
echo "📦 安装 antislop (推荐搭配，GitHub 直连) -> $AGENTS"
if cn-skills add smartworldarafath/REA_Skill --skill antislop --copy --yes --global --agent "$AGENTS"; then
  :
else
  echo "⚠️  antislop 安装失败（多半是 GitHub 直连超时），已跳过；其余技能不受影响"
fi

# visual-verdict：截图 vs 参考图的结构化视觉 QA 判定（严格 JSON，90+ 阈值），源自 oh-my-claudecode
# 无 Gitee 镜像，直连 GitHub；失败不阻塞其余安装
echo "📦 安装 visual-verdict (推荐搭配，GitHub 直连) -> $AGENTS"
if cn-skills add Yeachan-Heo/oh-my-claudecode --skill visual-verdict --copy --yes --global --agent "$AGENTS"; then
  :
else
  echo "⚠️  visual-verdict 安装失败（多半是 GitHub 直连超时），已跳过；其余技能不受影响"
fi

# DSH 官方技能：dsh-doc（DSH 本体问答，前提本机装有 DSH）+ dsh-tui-guide（TUI 使用手册）
# GitHub 直连；需 cn-skills-cli >= 0.1.22（稀疏拉取只检出技能目录，211MiB 仓库秒级；
# 旧版会整仓浅克隆，慢但可用）；dsh-tui-guide 依赖技能发现递归扫描，同样需 >= 0.1.22
echo "📦 安装 DSH 官方技能 dsh-doc + dsh-tui-guide (GitHub 直连，稀疏拉取) -> $AGENTS"
if cn-skills add github:deepseek-ai/deepseek-harness --skill dsh-doc --copy --yes --global --agent "$AGENTS"; then
  :
else
  echo "⚠️  dsh-doc 安装失败（多半是 GitHub 直连/代理超时），已跳过；其余技能不受影响"
fi
if cn-skills add github:ccch1mneyyy/dsh-TUI --skill dsh-tui-guide --copy --yes --global --agent "$AGENTS"; then
  :
else
  echo "⚠️  dsh-tui-guide 安装失败（多半是 GitHub 直连/代理超时），已跳过；其余技能不受影响"
fi

# 公司内部 dp-* 技能（DeepWorks 工具链，从公司 GitLab 拉取，需内网权限）
# 内网不通时不中断脚本，跳过并提示
echo "📦 安装 公司 dp-* 技能 (GitLab deepexi/skills/wangxin) -> $AGENTS"
if cn-skills add deepexi/skills/wangxin --copy --yes --global --agent "$AGENTS"; then
  :
else
  echo "⚠️  公司 dp-* 技能安装失败（多半是内网未连/无权限），已跳过；其余技能不受影响"
fi

echo "✅ 完成。运行 'cn-skills list' 查看已安装技能。"
echo "   若上面出现「未检测到 DeepexiWorks，已跳过 dsh」，装好桌面端并启动一次后重跑本脚本即可补上。"
