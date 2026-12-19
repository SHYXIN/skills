---
name: set-orca
description: "安装 Orca 客户端并按需补装 3 个官方技能：orca-cli、orca-computer-use、orchestration（不装其余 8 个）。覆盖检测 orca CLI/常见安装路径、缺客户端时下载官方 Windows 安装包并启动安装、用 orca skills install 写入 ~/.agents/skills 并链接各 agent、幂等重跑与验证；仅手动调用（/set-orca）。"
disable-model-invocation: true
---

# Set Orca（客户端 + 3 个官方技能，按需）

把 Orca 装到「`orca` CLI 可用 + `orca-cli` / `orca-computer-use` / `orchestration` 三个技能能被 agent 发现」为止。只装这 3 个，**不要 `--all`**，不装其余 8 个 Orca 技能。

## 先理解关系

- 安装 Orca 客户端（exe）会带来 `orca` CLI 和内置技能指南（`orca skills list` 能看到 11 个），但**不会自动把这些技能写入 agent 的技能目录**。
- 要让 `~/.agents/skills/` 和 Claude/Codex/DSH 等真正发现技能，需要执行 `orca skills install`（或在 Orca 界面点 Update skills）；本技能负责这一步。
- `orca skills install` 幂等；已安装且内容一致的技能会显示 `keep`。

## Step 1 — 检测 orca CLI

```powershell
Get-Command orca -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Source
orca --version
```

- 如果 `orca` 不在 PATH，但 Windows 已安装客户端，常见位置是：
  `%LOCALAPPDATA%\Programs\orca\resources\bin\orca.exe`（macOS/Linux 以 `where`/`which` 为准）。
  找到后可直接用完整路径执行；或重开终端让 PATH 刷新。
- 都没有 → 走 Step 2。

## Step 2 — 缺客户端时安装 Orca（Windows）

Windows 官方最新安装包：

```powershell
$installer = Join-Path $env:TEMP 'orca-windows-setup.exe'
Invoke-WebRequest -Uri 'https://github.com/stablyai/orca/releases/latest/download/orca-windows-setup.exe' -OutFile $installer
Start-Process -FilePath $installer -Wait
```

- 会弹 UAC / 安装向导，需要用户确认；安装完成后重开终端（或直接使用 Step 1 的常见安装路径）。
- 下载失败时改用浏览器打开 `https://orca.dev/download` 手动安装，装好后重跑 `/set-orca`。
- macOS：`brew install --cask stablyai/orca/orca`；Linux：从 `https://orca.dev/download` 取 AppImage 或对应包管理器。
- 安装后验证 `orca --version` 有输出；否则不要继续执行后续技能安装。

## Step 3 — 安装 3 个技能

```powershell
orca skills install --skill orca-cli --skill orca-computer-use --skill orchestration
```

- 也可显式指定目标 agent：`--agent claude,codex,dsh`（不传则按 Orca 检测结果自动安装）。
- 不要用 `--all`；不要手工复制 `orca/skills` 下的 `SKILL.md`。
- 如果输出里有 skipped（例如旧版本副本带额外文件），先看提示；确认后可加 `--force`（Orca 会把被替换副本备份到 `~/.agents/.orca-skill-backups` 再覆盖）。

## Step 4 — 验证

```powershell
orca skills install --skill orca-cli --skill orca-computer-use --skill orchestration --dry-run
orca skills get orca-cli
```

- `--dry-run` 应对这 3 个技能显示已安装/`keep`（不应再出现新增安装）。
- 检查共享目录（Windows）：
  `%USERPROFILE%\.agents\skills\orca-cli\SKILL.md`、
  `...\orca-computer-use\SKILL.md`、`...\orchestration\SKILL.md`。
- 需要时执行 `orca status --json` 确认 Orca 客户端运行状态；computer-use 实际驱动窗口前需 Orca 已启动。
- 告知用户：重启/新建 agent 会话后技能才被重新发现。

## 边界

- 本技能只负责 Orca 客户端与这 3 个官方技能的安装/校验；日常 Orca 使用见 `orca-cli`、`orca-computer-use`、`orchestration`。
- 不安装 `orca-emulator*`、`orca-jira`、`orca-linear`、`jira-tickets`、`linear-tickets`、`orca-per-workspace-env`、`orca-plugin-authoring` 等其他 Orca 技能。
- 不再维护 Windows-MCP / agent-desktop 两套独立 GUI 自动化方案；桌面 GUI 自动化统一走 Orca computer-use。
