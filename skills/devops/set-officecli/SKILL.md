---
name: set-officecli
description: "在一台新机器上安装/升级 OfficeCLI（AI 友好的 .docx/.xlsx/.pptx 命令行工具：单二进制、无需安装 Office）：检测现有安装 → 从 GitHub Releases 下载 Windows x64/ARM64 或指定版本（SHA256 校验）→ 安装到 ~/.local/bin 并确保 PATH → 运行 officecli skills install 给检测到的 agent（Claude Code / Codex / Copilot / OpenCode / DSH 等）装官方 officecli 技能 → 跑 docx/xlsx/pptx 冒烟（创建、读回、公式求值、validate）。不默认注册 MCP、不装 MarkItDown、不改 learn-kit 的 openpyxl 依赖。用户手动调用（/set-officecli）。换新电脑准备办公文档 CLI、或升级 OfficeCLI 时用。"
disable-model-invocation: true
---

# Set OfficeCLI（新机器先备好 Office 文档 CLI）

给新电脑安装 OfficeCLI（[iOfficeAI/OfficeCLI](https://github.com/iOfficeAI/OfficeCLI)，Apache-2.0），并装好官方 `officecli` 技能。**不默认注册 MCP，不装 MarkItDown，不改 learn-kit 的 openpyxl 依赖。**

## 装什么 / 不装什么

```text
set-officecli {
  CLI 二进制: officecli.exe → ~/.local/bin/officecli.exe（最新 release，SHA256 校验；Windows x64/ARM64）
  官方技能: 运行 officecli skills install → 检测到的 agent 各自装 officecli skill
  验收: officecli --version + scripts/smoke-officecli.ps1（docx / xlsx / pptx）
  不默认做: MCP 注册（officecli mcp <agent>）、MarkItDown、learn-kit 迁移
}
```

## 新机器使用顺序

```text
新电脑 {
  1. /set-officecli   ← 本技能（OfficeCLI + 官方 officecli 技能）
  2. 让 agent 用 officecli 处理 .docx / .xlsx / .pptx
}
```

## Step 1：运行安装脚本

```powershell
$SET = "$env:USERPROFILE\.agents\skills\set-officecli"
powershell -NoProfile -ExecutionPolicy Bypass -File "$SET\scripts\install-officecli.ps1"
```

参数：

| 参数 | 作用 |
| --- | --- |
| `-Version v1.0.166` | 指定 release tag；默认取 GitHub latest |
| `-ProxyUrl http://127.0.0.1:7897` | 下载走代理；默认自动读 Windows 系统代理 |
| `-LocalBinary <path>` | 离线使用已下载的 officecli exe（跳过下载，仅验版本） |
| `-SkipSkills` | 不运行 `officecli skills install` |
| `-SkipSmoke` | 不跑 docx/xlsx/pptx 冒烟 |

脚本做的事：检查 Windows/架构 → 解析最新 release → 下载二进制和 `SHA256SUMS` 并校验 → 备份旧 exe 到 `%TEMP%\officecli-backup-<stamp>` → 复制到 `~/.local/bin`，必要时把该目录加入用户 PATH → `officecli --version` → `officecli skills install` → 跑 `smoke-officecli.ps1`。

**完成标准**：输出 `OFFICECLI_ENV_READY`；冒烟输出 `[ok] OFFICECLI_SMOKE_PASS`；`officecli --version` 有版本号。

## Step 2：手工验证

```powershell
officecli --version
Get-Content "$env:USERPROFILE\.agents\skills\officecli\SKILL.md" -TotalCount 6
powershell -NoProfile -ExecutionPolicy Bypass -File "$env:USERPROFILE\.agents\skills\set-officecli\scripts\smoke-officecli.ps1"
# 完成标准: [ok] OFFICECLI_SMOKE_PASS
```

装完新开一个 agent 会话，`officecli` 技能才会出现在技能目录缓存里。

## Step 3：MCP 与技能

- 本技能只运行 `officecli skills install`，**不注册 MCP**。
- 需要 MCP 时另跑 `officecli mcp <agent>`（如 `claude`、`codex`、`dsh`），再重启对应 agent；不把 MCP 注册塞进默认安装。
- 官方还提供 `word` / `excel` / `pptx` / `word-form` / `data-dashboard` / `financial-model` 等专项技能；需要时用 `officecli skills install <skill-name>`。

## Step 4：与 learn-kit 的关系

- learn-kit 的 `build_pack.py` / `verify_pack.py` 仍硬依赖 openpyxl，附件抓取仍需 bs4/markdownify；**OfficeCLI 不能直接替换这些 Python 依赖**。
- 未来若要迁移 learn-kit 到 OfficeCLI，属于单独评估：需重写生成器/校验器并回归 14 张表、公式、图表、超链接；本技能不自动改 learn-kit。

## 排障速查

| 症状 | 原因 | 解法 |
| --- | --- | --- |
| GitHub API / release 下载失败 | 网络或代理 | 加 `-ProxyUrl`，或先手动下载到本地用 `-LocalBinary` |
| `SHA256 mismatch` | 下载损坏/代理改写 | 删临时目录重跑；检查代理 |
| `officecli` 命令找不到 | `~/.local/bin` 不在当前 PATH | 新开终端；脚本已尝试加入用户 PATH |
| agent 里没有 officecli 技能 | 技能目录缓存未刷新/未检测到 agent | 新开会话；手动跑 `officecli skills install` 或 `officecli skills install officecli dsh` |
| 冒烟失败 | 权限/文件被占用/临时目录异常 | 关闭占用文件后重跑 smoke；看具体阶段输出 |
| 脚本执行被拦截 | PowerShell ExecutionPolicy | 用脚本中的 `-ExecutionPolicy Bypass` 调用 |
| ARM64 机器装错包 | 架构识别 | 设环境变量或用 `-LocalBinary` 指定 `officecli-win-arm64.exe` |
| 文件被 resident 占用 | officecli 后台常驻 | `officecli close <file>` 后再交给非 officecli 程序读 |

## 回滚 / 卸载

- 删除 `~/.local/bin/officecli.exe`；旧版在 `%TEMP%\officecli-backup-<stamp>\officecli.exe`。
- 删除各 agent 技能目录下的 `officecli`（`~/.agents/skills/officecli`、`~/.claude/skills/officecli`、`~/.dsh/skills/officecli` 等）。
- 若脚本给用户 PATH 追加了 `~/.local/bin`，按需从用户 PATH 移除。
- 本技能不写 MCP 配置；如果后来手动注册过 MCP，需自行删对应配置。

## 来源与实测

- 项目：https://github.com/iOfficeAI/OfficeCLI （Apache-2.0，release `v1.0.166`）
- 2026-12-24 本机实测：Windows x64；`officecli-win-x64.exe` SHA256 与 `SHA256SUMS` 一致；`officecli skills install` 装到 7 个检测到的 agent；smoke 的 docx/xlsx/pptx 均通过，`=SUM(B2:B2)` 自动求值为 90。
