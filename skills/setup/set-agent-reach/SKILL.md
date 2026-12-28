---
name: set-agent-reach
description: "在一台新机器上安装/升级 Agent-Reach（只读互联网访问 CLI + 官方 agent skill）：检测 uv/agent-reach → 缺 uv 时按官方脚本装 → uv tool install 官方 GitHub Release zip（不是 PyPI 同名包）→ agent-reach setup（默认渠道 + 官方 skill）→ 验证 version/channels/doctor → 可选渠道 add/login 与 Groq/OpenAI Key → 把官方 skill link 给本机 agent 目录 → 更新/卸载。用户手动调用（/set-agent-reach）。想读小红书/B站/YouTube/Reddit/Twitter/V2EX 等平台内容、或升级 Agent-Reach 时用。"
disable-model-invocation: true
---

# Set Agent-Reach（只读互联网访问 CLI + 官方 skill）

让 agent 在本机安全地读取平台内容：B站/YouTube 字幕、V2EX/GitHub 讨论、小红书、Reddit、Twitter、雪球、招聘、小宇宙等。Agent-Reach 是**只读**工具，不会发帖、评论、点赞或私信。

> 它和基线搜索层 `anysearch` 互补：anysearch 负责通用/垂类搜索与网页正文；Agent-Reach 负责平台级内容、字幕、评论和登录后可见的信息。

## 装什么 / 不装什么

```text
set-agent-reach {
  安装: uv + Agent-Reach 1.6+（GitHub Release zip，CLI `agent-reach`）
  初始化: `agent-reach setup`（默认 github / youtube / bilibili / v2ex / web + 官方 agent skill）
  同步: `agent-reach skill link <dir>` 到 .agents / .claude / .codebuddy / .workbuddy / .config/opencode / .codex
  可选: `agent-reach add <channel>` / `agent-reach login <channel>` / `configure groq-key`
  不装: PyPI 上同名的 `agent-reach`（不是本项目）、Agent Reach Cloud、自动登录、代理或明文密码
}
```

官方 skill 由 `agent-reach setup` 从上游安装（`~/.agents/skills/agent-reach/SKILL.md`），**不要把官方 skill 复制进本仓库**。本技能只负责安装、同步、验证和卸载入口。

## 新机器顺序

```text
新电脑 {
  1. /set-agent-reach    ← 本技能
  2. 新开 agent 会话，加载官方 `agent-reach` skill
  3. 普通搜索先用 anysearch；要读平台内容再让 agent 走 agent-reach
}
```

## Step 1：运行安装脚本（Windows）

```powershell
$SET = "$env:USERPROFILE\.agents\skills\set-agent-reach"
powershell -NoProfile -ExecutionPolicy Bypass -File "$SET\scripts\install-agent-reach.ps1"
# 只装 CLI、不跑 setup：-SkipSetup
# 不自动更新已安装版本：-SkipUpdate
# 不过同步 agent 目录：-SkipAgentSync
# 不跑冒烟：-SkipSmoke
```

脚本依次做：

1. 确认 `uv` 可用；缺失时调用官方 uv 安装脚本（`https://astral.sh/uv/install.ps1`）。
2. 检查 `agent-reach version`：
   - 未安装 → `uv tool install https://github.com/Panniantong/Agent-Reach/releases/latest/download/agent-reach.zip`
   - 旧 1.5 → 用同一 zip 加 `--force`
   - 已安装的 1.6+ → `agent-reach update`（除非 `-SkipUpdate`）
3. `agent-reach setup`（默认渠道 + 安装官方 skill），除非 `-SkipSetup`。
4. 把官方 skill link 到本机已有的 agent 技能目录（`.claude` / `.codebuddy` / `.workbuddy` / `.config/opencode` / `.codex` 等）；`.agents` 由 setup 安装。
5. 跑 `scripts/smoke-agent-reach.ps1`，成功输出 `AGENT_REACH_ENV_READY` 与 `[ok] AGENT_REACH_SMOKE_PASS`。

**严禁**：`pip install agent-reach` 或从 PyPI 安装同名包。上游 README 明确说明 PyPI 上的 `agent-reach` 不是本项目。

非 Windows 手动等价命令：

```bash
uv tool install https://github.com/Panniantong/Agent-Reach/releases/latest/download/agent-reach.zip
agent-reach setup
agent-reach version
agent-reach skill
```

## Step 2：手工验证

```powershell
agent-reach version                 # JSON: ok=true, result.version=1.6.x
agent-reach channels                # JSON: 渠道/动作/参数清单
agent-reach doctor --text           # 离线状态，不联网、不需要登录
agent-reach skill                   # 官方 skill 安装路径与 copies
Get-Content "$env:USERPROFILE\.agents\skills\agent-reach\SKILL.md" -TotalCount 6
powershell -NoProfile -ExecutionPolicy Bypass -File "$env:USERPROFILE\.agents\skills\set-agent-reach\scripts\smoke-agent-reach.ps1"
```

完成标准：`agent-reach version` 返回 `ok: true` 且包含 `1.6.x`；`agent-reach doctor --text` 正常输出；`.agents\skills\agent-reach\SKILL.md` 存在；冒烟输出 `[ok] AGENT_REACH_SMOKE_PASS`。

装完请开一个新的 agent 会话；`agent-reach` 与 `set-agent-reach` 才会出现在技能目录缓存里。

## Step 3：可选渠道 / 登录 / Key（由用户决定）

- 加渠道：`agent-reach add xiaohongshu`（或 `reddit` / `twitter` / `linkedin` / `boss` / `xueqiu` / `xiaoyuzhou` / `facebook` / `instagram`）。
- 需要登录的渠道：`agent-reach login <channel>` 打开官方专用浏览器窗口，**由用户本人登录**；agent 不要索要密码、不要代替登录。登录失效用同一个命令重新打开。
- 需要 Key 的渠道：小宇宙转录等由用户本人执行 `agent-reach configure groq-key`；不要要求用户把 Key 发在聊天里。
- 去掉渠道：`agent-reach remove <channel>`；退出登录：`agent-reach logout <channel>`。
- 只要求登录/验证码/限流时停下，不换账号、不换后端重试；具体状态看 `agent-reach doctor --text` 和官方 skill。

## Step 4：升级 / 卸载

```powershell
agent-reach update                  # 升级程序、渠道工具与官方 skill
agent-reach uninstall --dry-run     # 先看会删除什么，让用户确认
agent-reach uninstall               # 用户确认后执行
```

不要删除 `~/.agent-reach/` 里的配置/登录态来“修复”网络错误；先按 `doctor` / `check <channel> --text` 判断。

## 排障速查

| 症状 | 原因 | 解法 |
| --- | --- | --- |
| `agent-reach: command not found` | uv tool bin 不在 PATH | 重新打开 shell，或加入 `%USERPROFILE%\.local\bin`；`uv tool update-shell` |
| `agent-reach version` 是旧版纯文本 | 1.5 或更早 | 重跑安装脚本（会 `uv tool install --force` 升级到 1.6+） |
| `setup` 后其他 agent 看不到 skill | 上游只检测部分 agent | `agent-reach skill link <该 agent 的 skills 目录>`；`agent-reach skill` 核对 |
| `NEED_SETUP` / `NEED_LOGIN` | 渠道依赖或登录缺失 | 按 `doctor --text` / `error.hint`：`agent-reach add <channel>` 或 `agent-reach login <channel>` |
| 渠道返回 `TIMEOUT` / `RATE_LIMITED` / `PLATFORM_BLOCKED` | 网络/平台限制/验证码 | 按官方 skill 说明停止重试；不要不停换账号或后端 |
| 安装报 PyPI 包 | 误装同名包 | 用 `uv tool uninstall agent-reach` 清掉后，按本技能的 GitHub Release zip 流程重装 |

## 来源与实测

- 上游：[Panniantong/Agent-Reach](https://github.com/Panniantong/Agent-Reach)（MIT，当前版本 1.6.3）
- 官方安装说明：<https://github.com/Panniantong/Agent-Reach/blob/main/docs/install.md>
- 实测（2026-12-28）：`uv tool install .../agent-reach.zip` → 1.6.3；`agent-reach setup` 安装默认渠道与官方 skill；`version` / `channels` / `doctor --text` / `skill` 均正常；官方 skill 已同步到本机 6 个 agent 目录。
- 官方 skill 由 setup 管理；本技能不复制其正文，只做安装与同步入口。
