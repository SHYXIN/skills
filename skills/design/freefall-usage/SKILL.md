---
name: freefall-usage
description: "Freefall（Windows 桌面代理）用法路由：用户要用 Freefall 看屏幕、在桌面上点击 / 输入 / 执行任务（guide / background 模式）时用；先 load 本技能看 CLI、安全限制与语音现状。缺安装走 /set-freefall。"
---

# Freefall Usage（Windows 桌面代理用法）

用户点名用 Freefall 看屏幕、代点、代输入时，按这里用。安装和模型网关配置走 `/set-freefall`（手动）。

## 何时用

- 用户说「用 Freefall 看屏幕 / 操作这个窗口 / 帮我点 / 做这个桌面任务」，或点名 `--mode guide` / `--mode background`。
- 只是看它打算怎么做：`--mode guide`（只指导、不点击）或开始菜单里的 Freefall（交互式 dry-run）。
- 只有用户明确要求真的点击/输入时，才用 `--mode background`。

## 先检查

- `Get-Command freefall-windows` 有结果 = 已安装；没装 → 告诉用户运行 `/set-freefall`。
- 当前进程要有 key 的环境变量；旧终端先重开。配置在 `%USERPROFILE%\.config\freefall\config.toml`，不打印 key。
- 运行前把目标窗口置前、不要被遮挡；同一时刻只能跑一个 Freefall（已有的 brain 会拒绝第二次启动）。

## 命令行

```powershell
freefall-windows --text "…任务…" --mode guide --private <exe>     # 只指导，不点击
freefall-windows --text "…任务…" --mode background --private notepad --yes --seconds 90
```

- `--private` 绑的是**可执行文件名**（如 `notepad`、`Notepad`、`CalculatorApp`）；`WindowsTerminal`、`ApplicationFrameHost` 会被拒。
- 开始菜单的 Freefall 入口是交互式 dry-run，不是真动手。
- 一般不用手动起 brain；真要换端口：`& 'C:\Program Files\Freefall\freefall-brain.cmd' --port 8799`，客户端加 `--brain ws://127.0.0.1:8799`。

## 必知的限制（Windows 预览版 v0.3.0）

- headless 客户端**拒绝一切确认**：发送 / 删除 / 付款 / 凭据、含空格或回车的输入、Win+L / Win+R、退出 / 关窗快捷键等会以 `confirm false` 停止。优先换无空格单词或 `guide`；不要把 `confirmations = false` 当默认绕法。
- Background 的点击必须落在目标窗口里；被遮挡会报 `off_target_window`。先把目标窗口置前。
- **Windows 预览版没有实时语音**；只有 `--voice-file <16-bit WAV>` 的非实时边路（要 whisper-server 或网关 ASR）。没有 Drive、悬浮同伴、菜单栏 app。
- planner 必须能读图；本地视觉模型偏弱，推荐用已配好的 OpenAI 兼容视觉网关；`coordinate_space`、`[keys]` 都按 config 走。
- 常见失败：`confirm false` → 见上；`off_target_window` → 置前窗口 / 改 `--private`；`another Freefall is running` → 关掉旧 brain 或换端口；`needs-runtime` → Windows 语音暂不可用。

## 边界

- 用户点名 Freefall 才走这条；别拿它替代 `computer-use`、`orca-cli` 等其它 GUI 自动化入口。
- 不帮用户绕过安全门，不用它做未授权的危险 / 不可逆操作。
