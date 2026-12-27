---
name: set-app-sprite-forge
description: "在一台新机器上安装/升级 Agent Sprite Forge（0x0funky/agent-sprite-forge）：装它的 5 个官方 skill（generate2dsprite / video2dsprite / generate2dmap / generate2dmedia / codeart2d）+ Python 依赖 → clone 官方仓库 → pip install → `tools/install_skills.py --apply --host agents` 装到 ~/.agents/skills → 验证 / 回滚。重型按需包：不复制 148MB 上游源码，不自动配 API key，不生成付费图片。用户手动调用（/set-app-sprite-forge）。要做 2D 游戏角色 / 动作 / 地图 / 特效美术时用。"
disable-model-invocation: true
---

# Set App Sprite Forge（2D 游戏美术 skill 套件 · 按需安装）

安装 [0x0funky/agent-sprite-forge](https://github.com/0x0funky/agent-sprite-forge) 的 5 个 game-art skill（MIT，8.5k★，v1.1.0）。它是一套带 Python 工具链和测试的重型包，**不默认装，不 vendor 进 SHYXIN/skills**。

配套路由：`skills/design/app-sprite-forge-usage/`（模型自动发现，只指路）。本技能只负责安装 / 升级 / 验证。

## 装什么 / 不装什么

```text
set-app-sprite-forge {
  上游 skill（5 个，装在 ~/.agents/skills）:
    generate2dsprite  角色/怪物/道具/图标/FX 的 master still、sprite sheet
    video2dsprite     从 approved master still 生成整套动作动画
    generate2dmap     俯视/横版地图、tilemap、视差背景、可玩页面
    generate2dmedia   生图/图生视频的路由（API key 或本地 CLI）
    codeart2d         代码绘制像素/矢量/UI/FX（仅最后手段）
  依赖:
    Python 3.10+ · numpy>=1.26 · Pillow>=10.1 · scipy>=1.11
    ffmpeg 5.1+（做视频动作/打包时才要；本机已是 6.1.1）
    node 22（可选；部分 JS 校验）
  不默认做:
    不配 API key —— 上游会把「已配置的 key」视为授权并计费
    不默认走付费生图/生视频；不把 148MB 上游源码搬进 SHYXIN/skills
    不装进基线（按需、用到时再装）
}
```

## Step 1：前置检查

```powershell
python --version            # 需要 3.10+
git --version
ffmpeg -version             # 做视频动作才需要（5.1+）
```

`$ASF_SRC` 用你自己选的稳定目录；下面以 `~/.agents/sources/agent-sprite-forge` 为例。

## Step 2：clone 上游 + 装依赖

```powershell
$ASF_SRC = "$env:USERPROFILE\.agents\sources\agent-sprite-forge"
if (Test-Path $ASF_SRC) { git -C $ASF_SRC pull --ff-only }
else {
  New-Item -ItemType Directory -Force (Split-Path $ASF_SRC) | Out-Null
  git clone https://github.com/0x0funky/agent-sprite-forge.git $ASF_SRC
}
python -m pip install -r "$ASF_SRC\requirements.txt"
```

## Step 3：装成 skill

DSH / 通用 hosts（读 `~/.agents/skills`）：

```powershell
python "$ASF_SRC\tools\install_skills.py" --apply --host agents
```

- 其他宿主：`--host claude`（`~/.claude/skills`）/ `--host codex`（`$CODEX_HOME/skills`）/ `--host grok`（`$GROK_HOME/skills`）；任意目录用 `--dest <path>`。
- Claude Code 官方插件通道（备选）：`claude plugin marketplace add 0x0funky/agent-sprite-forge --sparse .claude-plugin skills` → `claude plugin install agent-sprite-forge@agent-sprite-forge`，然后仍要 `pip install` 上面三件依赖。
- `--apply` 先备份旧副本到 skills 目录旁的 `skills.asf-backup-<时间>`，再换入 5 个 skill，并写 `~/.agents/skills/.agent-sprite-forge.install.json`（sha256 + source commit）。
- 只装这 5 个官方 skill 目录；别的 skill 不动。需要更新就重跑本步。

## Step 4：验证

```powershell
python "$ASF_SRC\tools\install_skills.py" --check --host agents   # 无 drift，退出码 0
foreach ($n in 'generate2dsprite','video2dsprite','generate2dmap','generate2dmedia','codeart2d') {
  Test-Path "$env:USERPROFILE\.agents\skills\$n\SKILL.md"        # 全部 True
}
```

- 新开 agent 会话后，可用 skill 目录里应出现这 5 个名字。
- 生图路由自检（可选）：按 `generate2dsprite` 的 Capability check 跑 `generate2dmedia/scripts/forge_doctor.py --host-tools none --save <out>/doctor.json`；看它的 `ROUTES` 报告哪个 API key / 本地 CLI 可用。

## Step 5：用法速查

装完后用 `/app-sprite-forge-usage`（自动路由）或直接说：

- `Use $generate2dsprite to make a master still of <角色>, side view, facing right`
- `Use $video2dsprite to animate the approved master: idle, walk, run, attack, jump, hurt`
- 地图/场景 → `generate2dmap`；只调生图/生视频 → `generate2dmedia`；纯代码绘制 → `codeart2d`（仅用户明确要求或 `route_media` 返回 no-route 时）

## 排障 / 回滚 / 卸载

- `install_skills.py --check --host agents` 报 drift：重新 `--apply`（会再备份）；若本地改过 skill，先备份你的改动。
- 没装 ffmpeg：video2dsprite 不可用；先装 ffmpeg 5.1+（`winget install Gyan.FFmpeg` 或官方下载）再重试。
- 没有 API key 且本机没有已登录的 Codex / Antigravity / Grok CLI：没有生图路由；不要硬造，按 skill 的提示转 `codeart2d`（仅当用户要求/同意）。
- 回滚：用 `~/.agents/skills.asf-backup-<时间>` 里的备份目录恢复 5 个 skill；卸载：删 `~/.agents\skills` 下这 5 个目录与 `.agent-sprite-forge.install.json`。

## 来源（2026-12-27 核对）

- 仓库：https://github.com/0x0funky/agent-sprite-forge （MIT，v1.1.0，8.5k★，1092 个文件 / 约 148MB）
- 安装脚本：`tools/install_skills.py`（`--host`：claude / codex / grok / agents；`--dest` 任意）
- 上游 README：https://github.com/0x0funky/agent-sprite-forge/blob/main/README.zh-CN.md
- 需求：Python 3.10+、numpy / Pillow / scipy、ffmpeg 5.1+；API key 或已登录 Codex / Antigravity / Grok CLI 提供生图/生视频路由
