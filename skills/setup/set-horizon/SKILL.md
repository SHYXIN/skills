---
name: set-horizon
description: "在一台新机器上安装 Horizon（Thysrael/Horizon，MIT，AI 新闻雷达）：clone 官方仓库到独立目录 → uv sync（Python 3.11.5+，uv 可管）→ 装官方 `horizon` skill（npx skills add Thysrael/Horizon --skill horizon -g，DSH 可拷 skills/horizon 到 ~/.agents/skills）→ 写最小 data/config.json（OpenAI 兼容模型 + DTH_API_KEY 等用户 key / 来源 / languages）→ 跑一次生成中文日报。含实测：1 个 RSS、1 条入选、约 40 秒；NO_PROXY 的 ::1,[::1] 让 httpx 报 Invalid port 的修法；验证与回滚。不复制 19MB 上游进 SHYXIN/skills，不默认设定时/邮件/webhook，不写 key。用户手动调用（/set-horizon）。要装/试 Horizon 每日新闻雷达时用。"
disable-model-invocation: true
---

# Set Horizon（AI 新闻雷达 · 安装）

[Thysrael/Horizon](https://github.com/Thysrael/Horizon) 是自托管的 AI 新闻雷达：RSS / HN / Reddit / GitHub / X 等来源 → profile 打分/去重/限额 → 中英文每日简报 → Markdown / GitHub Pages / 邮件 / 微信 / webhook（MIT，v2.0.0）。

上游自带官方 **`horizon`** skill（负责装好后的配置、来源、profile、运行、定时、排错）；本技能只管把 checkout、依赖和这个 skill 装到位。完成后由 `horizon` skill 接管，**不再另造 usage 路由**。

## 装什么 / 不装什么

```text
set-horizon {
  checkout:  独立目录（本机实测 D:\code_project\github-proj\Horizon）
  runtime:   uv sync → .venv（Python 3.11.5+；uv 可下 3.14）
  skill:     官方 Thysrael/Horizon 的 skills/horizon → ~/.agents/skills/horizon
             （整目录：SKILL.md + scripts/ + references/ + evals/）
  config:    data/config.json（从 data/config.example.json 生成；最小 1 个 RSS 即可）
  不默认做:  不复制 ~19MB 上游进 SHYXIN/skills；不配 .env 密钥；不启用邮件 /
             微信 / webhook；不建 GitHub Actions 定时；不加 Twitter/OpenBB 额外依赖
}
```

前置：Git；`uv`（本机 0.9.22，已含 Python 3.11.14 / 3.14.2）；`uv sync` 会装全部基础依赖。Horizon 官方 skill 的触发词是「Horizon / 新闻雷达 / daily digest / profile」等；装好后出现在技能目录里。

## Step 1：clone + 装依赖

```powershell
$HORIZON = "D:\code_project\github-proj\Horizon"
if (Test-Path $HORIZON) { git -C $HORIZON pull --ff-only }
else { git clone https://github.com/Thysrael/Horizon.git $HORIZON }
Set-Location $HORIZON
uv sync
uv run horizon --help      # 能打印 usage 就说明运行时装好了
```

## Step 2：装官方 horizon skill

```powershell
npx skills@latest add Thysrael/Horizon --skill horizon -g -a universal --copy --yes --no-telemetry
```

- 也可从 checkout 直接把整个 `skills\horizon` 复制到 `~/.agents\skills\horizon`（Codex/DSH 位置）；官方 docs/agent-skill.md 里列了 Claude Code → `~/.claude/skills/horizon`、OpenCode → `~/.config/opencode/skills/horizon`。
- 验证：`~/.agents/skills/horizon/SKILL.md` 存在；新会话技能列表出现 `horizon`。
- 之后要使用它时，把 checkout 路径给 agent，或设用户环境变量 `HORIZON_PATH`（本机已指向上面目录）。

## Step 3：最小配置（n=1 试跑）

`data/config.json`（gitignored；不要打印 key）。可以从 example 复制后改：

- `ai.provider = "openai"`；`ai.base_url = "https://tokenhub.deepexios.cn/gateway/api/v1"`；`ai.model = "DeepSeek-V4.1-Flash"`；`ai.api_key_env = "DTH_API_KEY"`；`ai.languages = ["zh"]`
- 真实 key 只在用户级环境变量 `DTH_API_KEY`（或 `.env`）里；本技能不打印、不落盘。
- `sources` 只留 1 个 RSS（例：Simon Willison `https://simonwillison.net/atom/everything/`，profile `tech-news`），其余 source `enabled=false`
- `processing.default_profile = "tech-news"`；`profile_settings.tech-news.threshold = 5`；`digest.max_items = 3`；`collection.time_window_hours = 24`
- `email/webhook/wechat.enabled=false`

API key 在 PowerShell 当前进程里没有时，用 `[Environment]::GetEnvironmentVariable('DTH_API_KEY','User')` 取（只赋值，不打印）。`uv run` 可能把原 NO_PROXY 重新带进来（见下）。

## Step 4：跑一次验证

```powershell
uv run horizon --hours 24 -l INFO
```

- 成功末尾：`Horizon completed successfully`；`data/summaries/horizon-<日期>-<语言>.md` 生成；实测 2026-12-27：2 条 fetched → 1 条 selected → 1 条 enriched，40.6 秒，token 10,070（in 6,690 / out 3,380）。
- 中文摘要示例行：`# Horizon 每日速递 - 2026-12-27`；`从 2 条内容中筛选出 1 条重要资讯。`
- 结构验证：`uv run python skills\horizon\scripts\horizon_ops.py --horizon-path . validate_config --params '{}'` 应 `ok:true`、`missing_env:[]`。
- 验证时先确认三件事：config 能过校验 → 模型有响应 → summary 文件真生成；只看到 help 不算跑通。

## 实测坑

- **`httpx.InvalidURL: Invalid port: ':1]'`**：本机 NO_PROXY 含 `::1,[::1]`，httpx 的 URLPattern 不接受。只在启动 Horizon 的进程里把 NO_PROXY/no_proxy 的 `::1,[::1]` 去掉（保留 `*.deepexios.cn` 等直连域）；不要改系统设置。
  在 Windows PowerShell 里直接 `$env:NO_PROXY=...` 后 Python 可能仍读到旧值；可让 Python 启动脚本在 `import httpx` 前 `os.environ['NO_PROXY'] = os.environ['no_proxy'] = '<clean>'` 再 `from src.main import main; main()`。
- **没有可用模型 key**：`validate_config` 的 `missing_env` 会指出来；别把 `.env` key 打出来。可用 `DTH_API_KEY` + tokenhub 的 OpenAI-compatible base_url（本机实测 OK），或换 `ai.provider/model/base_url/api_key_env` 成你有的。
- **窗口时间**：`--hours 24` 可能抓到很少或 0 条；换 `--hours 48` 或换 RSS 源；0 条不等于报错。
- 不要把 GitHub Actions 定时 / 微信 / 邮件 / webhook 当安装必需品；先跑通只落盘的版本。

## 更新 / 回滚 / 卸载

- 更新：`git -C $HORIZON pull --ff-only` → `uv sync` → 重装 `horizon` skill（重复 Step 2）。
- 回滚：`git -C $HORIZON checkout <旧 commit>`；skill 重装旧版；数据在 `data/` 下由 gitignore 保护。
- 卸载：删 `~/.agents/skills/horizon`（及各 agent 的副本）、checkout 目录，及想清掉的 `HORIZON_PATH` 用户变量。

## 来源

- https://github.com/Thysrael/Horizon （MIT，v2.0.0，约 20.3k★；`skills/horizon` 官方 skill）
- https://github.com/Thysrael/Horizon/blob/main/docs/agent-skill.md
- 实测 2026-12-27：checkout `D:\code_project\github-proj\Horizon`；uv sync；1 个 RSS（Simon Willison）；zh；24h。
