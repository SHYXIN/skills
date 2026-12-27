---
name: set-impeccable
description: "在一台新机器上安装 Impeccable（pbakaus/impeccable，Apache-2.0）设计总监级前端设计 skill：npx impeccable install --yes --global --no-hooks → 核验 .agents/.claude/.github 全局安装 → 补拷 codebuddy/workbuddy/opencode → 确认 impeccable skill 可加载。自带 shape/init/critique/audit/polish/animate 等 24 个命令；shape 可在写代码前产出确认过的设计 brief。默认不装 Windows 未验证的设计 hook。用户手动调用（/set-impeccable）。"
disable-model-invocation: true
---

# Set Impeccable（设计总监 skill · 安装）

[pbakaus/impeccable](https://github.com/pbakaus/impeccable) 是设计总监级的前端设计 skill：`shape` 在写代码前把 UX/UI 设计 brief 谈清楚，`init` 写 `PRODUCT.md`，`document` 生成 `DESIGN.md`，`critique` / `audit` / `polish` / `animate` 等用于审查和打磨（Apache-2.0，约 131.5k★）。官方提供 DSH 的插件/hook，但 README 明确 **Windows 未验证，仅 Linux x64 验证过**。

本技能只负责安装官方 `impeccable` skill；装好后直接由官方的 `impeccable` skill 接管，不另写 usage 路由。**默认装 skill，不装 hook。**

## 装什么 / 不装什么

```text
set-impeccable {
  source:   pbakaus/impeccable（Apache-2.0，2026-12-27 实测 skill version 4.13.21）
  install:  npx --yes impeccable install --yes --global --no-hooks
  skill:    ~/.agents/skills/impeccable/
            （SKILL.md + reference/ + scripts/impeccable.cmd + agents/）
  自动装到: .claude、.agents、.github（官方 CLI 的自动探测；实测只装了这 3 个）
  手工补齐: .codebuddy、.workbuddy、.config/opencode —— 从 .agents/skills/impeccable 整目录复制
  不顺带装: hook / dsh-plugin（Windows 未验证）；其他 agent 的 agents/ 子 agent
}
```

当前机器已装到 5 个全局目录：`~/.agents/skills`、`~/.claude/skills`、`~/.codebuddy/skills`、`~/.workbuddy/skills`、`~/.config/opencode/skills`。

前置：Node.js / npx + 网络。不需要账号或 API Key（skill 本身不要求登录；`npx impeccable` 的 skill 安装也不走登录）。

## Step 1：装官方 skill（不装 hook）

```powershell
npx --yes impeccable install --yes --global --no-hooks
```

- `--yes --global` 非交互装到用户级；`--no-hooks` 明确不碰 hook manifest。
- 实测输出会装到 `.claude` / `.agents` / `.github`（`global`），并给 Claude Code、Codex CLI、GitHub Copilot 安装 agents 文件；**不会自动覆盖我们平时同步的 codebuddy / workbuddy / opencode 三个目录**。
- 不跑裸 `npx impeccable install`（交互）；也不在这个 Windows 机器上启用 hook。

## Step 2：补齐其它全局目录

官方 CLI 没覆盖的三个目录，从 `.agents` 整目录复制（不要只复制 `SKILL.md`，`reference/` 和 `scripts/` 也要）：

```powershell
$src = "$env:USERPROFILE\.agents\skills\impeccable"
foreach ($d in @(
  "$env:USERPROFILE\.codebuddy\skills",
  "$env:USERPROFILE\.workbuddy\skills",
  "$env:USERPROFILE\.config\opencode\skills"
)) {
  New-Item -ItemType Directory -Force -Path $d | Out-Null
  Copy-Item $src (Join-Path $d 'impeccable') -Recurse -Force
}
```

这一套五目录同步沿用 SHYXIN/skills 的安装面纪律（`~/.agents` 是主副本，其余四个是各 agent 的副本）。

## Step 3：验证

```powershell
$p = "$env:USERPROFILE\.agents\skills\impeccable"
Test-Path "$p\SKILL.md"                      # True
Test-Path "$p\scripts\impeccable.cmd"        # Windows 上 Skill 用的 launcher
(Get-Content "$p\SKILL.md" -TotalCount 12) -match 'version: 4\.13\.21'
foreach ($d in @('.claude','.codebuddy','.workbuddy','.config/opencode')) {
  Test-Path "$env:USERPROFILE\$d\skills\impeccable\SKILL.md"
}
```

- 新会话技能列表应出现 `impeccable`（model-invocable；`set-impeccable` 有 `disable-model-invocation: true`，不自动触发）。
- 不需要在这里跑它的 `detect` / `init` / `shape`；这些是使用期动作，按官方 `impeccable` skill 的 SKILL.md 走。

## 关键用法（写给使用者，不代劳）

- **写代码前先 design**：`/impeccable init` 先固定 `PRODUCT.md`；`/impeccable shape` 是显式的「Plan UX and UI before code」——只产出待确认的设计 brief，**不写代码、不落 visual direction contract**。确认 brief 之后再进入实现，能减少生成后再返工。
- `document` 生成 `DESIGN.md`；`critique` / `audit` 是事后审查，不是前置设计。
- `shape` 会问 purpose / people / outcome 等 2-3 个问题，然后要求明确确认；如果用户只要实现、不要 brief，就不要硬走 shape。

## Windows 上的 hook / DSH 插件

- 先读官方说明：Impeccable 的 DSH hook 在 `.dsh/skills/impeccable/dsh-plugin`；README 写的是 **Linux x64 已验证，Windows 未测试/视为不支持**（Windows 上 DSH 没有 shell 时无法 spawn `impeccable.cmd`）。
- **默认不装 hook**（Step 1 的 `--no-hooks` 就是为此）；Windows 上不要因为装 skill 就顺带开 hook。
- skill 本体不依赖 hook；`npx impeccable detect <path>` 的 CLI detector 可以单独用，但本技能没有实测它在 Windows 的 hook 行为。
- 以后在 Linux/官方修复后要装：按上游 `.dsh/skills/impeccable/dsh-plugin/README.md`，在 DSH Plugins → Add plugin 选 `dsh-plugin` 目录；本技能不代做。

## 更新 / 回滚 / 卸载

- 更新：`npx --yes impeccable update --yes --global --no-hooks`，再按 Step 2 补齐并验证（或重跑 Step 1；`--force` 可强制替换）。
- 回滚/卸载：删除 `~/.agents/skills/impeccable` 及 4 个副本目录（`~/.claude/skills/impeccable`、`~/.codebuddy/skills/impeccable`、`~/.workbuddy/skills/impeccable`、`~/.config/opencode/skills/impeccable`）；不要删用户项目里的 `PRODUCT.md` / `DESIGN.md` / `.impeccable/`。安装器写入的 `~/.claude/agents`、`~/.codex/agents`、`~/.copilot/agents` 若要清，先列出确认再删。

## 来源

- https://github.com/pbakaus/impeccable （Apache-2.0，约 131.5k★，2026-12-27 实测）
- 官方 skill：`impeccable`，`metadata.version: 4.13.21`；`reference/shape.md` 的标题即 “Discover what should be made and how it should work, then return a confirmed design brief without code.”
- 本机实测安装日期：2026-12-27；`npx impeccable install --yes --global --no-hooks` 成功。
