---
name: set-freefall
description: "安装并配置 Freefall（开源语音+屏幕桌面代理，OpenAI Skydive 替代）的 Windows 预览版：校验安装 v0.3.0 MSI、写 ~/.config/freefall/config.toml 把 planner 接到任意 OpenAI 兼容视觉模型网关（tokenhub 示例，DeepSeek-V4.1-Flash）、doctor/ping/dry-run/Background 验证、Windows 预览版限制与排障、卸载回滚。语音现状：Windows MSI 暂不支持实时语音（无麦克风入口 + 缺 sounddevice/onnx 运行时），只记现状与 --voice-file 边路。用户手动调用（/set-freefall）。"
disable-model-invocation: true
---

# Set Freefall（Windows 预览版安装与模型网关配置）

在 Windows 上把 [freefall](https://github.com/walidboulanouar/freefall)（MIT，语音+屏幕桌面代理）装好、把 planner 接到一个能读图的 OpenAI 兼容网关、跑通验证。**Windows 预览版实装经验**（2026-12-20，v0.3.0，Win11 26H2 x64）；macOS 那条原生 App 路线（菜单栏 App、语音 push-to-talk、Drive、悬浮同伴）未在本机验证，不在本技能范围。装完即结束，日常怎么用看文末。

## 核心认知（先读，省一半排查）

- **Windows/Linux 是 preview，且只有终端文本客户端**：`freefall-windows.exe` 只有 `--text`，没有麦克风输入；没有 macOS 的菜单栏 App/悬浮同伴/画圈标注/语音按键。**Drive 模式被 refused**（headless 没有 consent UI）；**Background 模式必须 `--private <exe>` 绑定目标 app**；开始菜单 `Freefall` 入口是**交互式 dry-run**（只看它会怎么点，不真点）。
- **headless 客户端按设计拒绝一切确认**（源码注释：`A headless client denies every confirmation`）：凡安全门要求确认的动作——发送/删除/付款/凭据、含空格或回车的输入、Win+L/Win+R、退出/关窗快捷键等——都会以 `confirm false` 结束并停止任务。
  - 对**含空格/回车**的 `type`，安全门会因「焦点元素未知（`the focused element is unknown`）」要确认（空格可能按到焦点按钮）；plain `type "a b"` 不带元素目标必触发。
  - 绕法：写入**不含空格的单词**；或给 brain 配 `confirmations = false`（关掉确认安全门，仅适合受控测试，慎用）。macOS 原生 App 才有确认窗。
- **目标窗口不能被动遮挡**：Background 的坐标点击走 `WindowFromPoint` 校验，落点被别的窗口盖住就报 `off_target_window`、`Background pointer input refused`。运行前把目标窗口置前（或挪开遮挡）；把目标窗口先 `SetForegroundWindow` 最稳。
- **`--private` 在 Windows 上绑可执行文件名**（如 `notepad`）。`WindowsTerminal` 被拒（标签页可能装着别的程序），`ApplicationFrameHost` 被拒（Store app 用自身 exe 名，如 `Notepad`、`CalculatorApp`）。
- **模型**：任何 OpenAI 兼容网关都行（`openai-compatible:<model>`），但模型必须能读图（每轮发屏幕帧）。DeepSeek 系建议 `coordinate_space = "norm1000"`（`model_space('DeepSeek-V4.1-Flash')` 默认识别成 pixels，DeepSeek 官方 provider 是代码里强制 NORM1000 的）。
- **key 不落盘**：config 里 `[keys]` 只写**环境变量名**（如 `DTH_API_KEY`），真值放用户级环境变量；改完 env 只对**新开的进程/终端**生效。
- 客户端自动起的 brain 会加 `--only-named-hosted`：hosted 的 decider/stt 必须**在 config 里显式命名**，光有 key 不会自动用。

## 安装步骤

### 1. 下载并校验 MSI

从 [releases](https://github.com/walidboulanouar/freefall/releases/latest) 下 `Freefall-windows-x64.msi`（v0.3.0 约 31MB）和 `SHA256SUMS`。

- 官方 GitHub release 直连可能很慢（实测 ~65KB/s）；可用加速镜像（如 `https://ghfast.top/https://github.com/...`），但**必须**对官方 `SHA256SUMS` 校验：`Get-FileHash <msi> -Algorithm SHA256` 与清单中该文件那行一致。v0.3.0 实测 MSI 哈希 `3d8e58fe9de50db96f83176f8855cac56ed002b3a0c885660820832f03c96da9`（换版本以 SHA256SUMS 为准）。
- 下完 `Unblock-File <msi>`（可选，减少首次拦截）。

### 2. 安装 MSI（perMachine，要 UAC）

MSI 是 `Scope="perMachine"`，装到 `C:\Program Files\Freefall`；需要管理员权限（UAC）。装完会：把 `C:\Program Files\Freefall\bin`（含 `freefall-windows.exe`）加进 PATH、在上一级放 `freefall-brain.cmd`、加开始菜单 `Freefall`。

```powershell
$msi = "$env:TEMP\freefall-dl\Freefall-windows-x64.msi"
$log = "$env:TEMP\freefall-dl\install.log"
Start-Process msiexec.exe -ArgumentList @('/i', "`"$msi`"", '/qb', '/norestore', '/l*v', "`"$log`"") -Verb RunAs -Wait
# 或直接双击 MSI；日志搜 "Installation completed successfully"
```

未签名的 MSI 会触发 SmartScreen 提示，选“仍要运行”。装完退出码 0 且 `C:\Program Files\Freefall\freefall-windows.exe` 存在即成功。

### 3. 写 config.toml（接模型网关）

文件固定在 **`%USERPROFILE%\.config\freefall\config.toml`**（即 `C:\Users\<you>\.config\freefall\config.toml`；**不是** `%APPDATA%`）：

```toml
# planner：OpenAI 兼容网关上的视觉模型（示例：tokenhub 的 DeepSeek-V4.1-Flash）
provider = "openai-compatible:DeepSeek-V4.1-Flash"
# 离线启发式决策，不额外调云端（有 OpenAI key 可换 openai:gpt-6-luna）
decider = "local"
# DeepSeek 系用 0-1000 网格更准（默认会识别成 pixels）
coordinate_space = "norm1000"

[base_urls]
# 只写到 /v1，不带 /chat/completions；不要写死 key
openai-compatible = "https://tokenhub.deepexios.cn/gateway/api/v1"

[keys]
# 只写环境变量名；键值放用户环境变量，不落盘
openai-compatible = "DTH_API_KEY"
```

- 换别的网关/模型只改 `provider`、`[base_urls]`、`[keys]`（模型名大小写按网关实测）。DTS 网关（glm-5.x）是另一个 base_url，可按同法加。
- 设用户环境变量（key 不进文件；已有就跳过）：

```powershell
[Environment]::SetEnvironmentVariable('DTH_API_KEY', '<tokenhub-key>', 'User')
# 当前会话已开的终端不继承，测试时先 $env:DTH_API_KEY = '...'
```

### 4. 验证（三步，逐步缩小范围）

```powershell
$py = 'C:\Program Files\Freefall\brain\python\python.exe'
# ① 配置与 key（先确保当前进程有 $env:DTH_API_KEY）
& $py -I -B -m freefall.cli doctor
# 判据：openai-compatible  found in $DTH_API_KEY；Configured: provider=openai-compatible:... decider=local；屏幕采集 ok
```

```powershell
# ② 模型连通（会产生极少量费用）
& $py -I -B -m freefall.cli doctor --ping --ping-spec 'openai-compatible:DeepSeek-V4.1-Flash'
# 判据：`openai-compatible:DeepSeek-V4.1-Flash  ok  first token ... ms`
# 注意：doctor 末尾的 "To fix: 1. No model is reachable..." 即使 ping ok 也可能出现，是保守误报，以 ping 行为准
```

```powershell
# ③ dry-run：收真实屏幕 + 走模型，但不点击不输入
& 'C:\Program Files\Freefall\bin\freefall-windows.exe' --text "Look at my screen and tell me briefly what the main window is. Plan only, do not act." --yes --seconds 60
# 判据：exit 0；`brain verified`；`hosted services the brain sends screen...: ... (planner)`；`say:` 内容能描述你的真实屏幕；命令 c_... ok=true
# --yes 只自动同意“共享屏幕给哪个服务”（consent），不是同意危险动作
```

**Background 最小实测**（真动手，无风险）：先起一个空白记事本并把窗口**置前、别被遮挡**，然后：

```powershell
& 'C:\Program Files\Freefall\bin\freefall-windows.exe' --text "Type the word freefall into the Notepad document. Do not press Enter, do not save, do not close the file." --mode background --private notepad --yes --seconds 90
```

- 成功判据：exit 0、`c_... ok=true`；可再用 UI Automation 读记事本 `Document` 控件的文本核对（应只有 `freefall`，标签"已修改"，磁盘文件不变——没保存）。
- 别用带空格的文本做首次实测：会撞「含空格要确认 → headless 拒绝」；不是记事本坏了，是安全门。

### 5. 日常用法（装完后）

- 开始菜单搜 **Freefall**：交互式 dry-run（只看不点）。
- 终端真动手（当前进程要有 key 的 env；旧终端先重开）：

```powershell
freefall-windows --text "…任务…" --mode background --private notepad --yes --seconds 90
freefall-windows --text "…" --mode guide --private <exe>     # 只指导，不点击
```

- 运行前：目标窗口置前/不被遮挡；同一时刻只有一个 Freefall 在跑（已跑的 brain 会拒第二次启动）。
- 手动起 brain（换端口/换配置时）：`& 'C:\Program Files\Freefall\freefall-brain.cmd' --port 8799`；客户端 `--brain ws://127.0.0.1:8799` 连它（手工 brain 无 owner token，客户端会打印 "brain not verified"，仍可用）。

## 已知限制（Windows 预览版 v0.3.0）

- 无实时语音（见下节）；无 Drive；无悬浮同伴/画圈标注；无 macOS 菜单栏 App。
- headless 客户端拒绝一切确认 → 需要确认的动作不能做；可先停在 `--mode guide` / dry-run。
- 管理员权限窗口在前台时，Esc 两次可能收不到（Windows 不把输入传给非提权进程 hook）；点回普通窗口或关终端。
- 本地视觉模型（Ollama 等）理论可用，但没有独显/内存余量小则体验差；本技能的推荐是接云端网关。
- 本地 ONNX 语音模型不可用（见下节）。

## 语音现状（Windows）

**v0.3.0 Windows MSI 在默认安装下不能实时语音：**

- Rust 客户端无麦克风入口，只有 `--text`（issue **#1861**，PR **#930** 未合并发布）。
- MSI 未打包 `sounddevice`（`voice` extra）和 `onnxruntime`/`onnx-asr`/`numpy`（`local-stt` extra）；`speech-model status` 输出 `needs-runtime`（issue **#2497**，PR **#2499** 未发版）；嵌入 Python 没有 pip，无法直接补装。
- 默认 STT 是 `openai:gpt-4o-mini-transcribe`（要 `OPENAI_API_KEY`）；或 `gemini:<model>`（要 `GEMINI_API_KEY`/`GOOGLE_API_KEY`）；或 `deepseek:asr`（DeepSeek 官方 key + `base_urls.deepseek` 覆盖，走 `/v1/tools/asr`）。现有 tokenhub/DTS key 不是官方 key。
- 唯一边路（**非实时**）：`freefall run --voice-file <16-bit WAV> --stt whisper-local`（需另起 whisper.cpp `whisper-server`，仅 127.0.0.1）或 `--stt openai-compatible:<model>`（POST `{base_urls.openai-compatible}/audio/transcriptions`，是否有 ASR 端点取决于网关，tokenhub 未验证）。`--voice-file` 不需要 `sounddevice`。
- macOS 版才有原生 push-to-talk 语音（菜单栏 App + 麦克风/本地 STT）。想 Windows 实时语音：等 MSI 合入 #2499 / 客户端 #930，或源码 Python 环境补 `voice` extra。

## 排障速查表

| 症状 | 根因 | 修法 |
| --- | --- | --- |
| `confirm false: type "…" (the focused element is unknown)` / `Task stopped: command failed or denied` | 输入含空格/回车，安全门要确认，headless 客户端按设计拒绝 | 改无空格单词；或给 brain 配 `confirmations = false`（慎用）；或等客户端支持确认 |
| `off_target_window` / `Background pointer input refused` | 目标窗口被遮挡，或点不在目标窗口内 | 把目标 app 置前、挪开遮挡；确认 `--private <exe>` 正确；别用 `WindowsTerminal` |
| doctor 末尾 `No model is reachable` 但 ping 显示 ok | doctor 对已知 vendor key 的保守提示 | 以 `--ping --ping-spec` 结果为准，忽略 |
| `Selected model: … (needs no key)` 但实际 401/缺 key | `[keys]` 没指对环境变量名，或 env 没进当前进程 | 检查 `[keys]` 名与 `$env:<NAME>`；旧终端重开；`[Environment]::SetEnvironmentVariable(...,'User')` |
| `brain: note: … push to talk does not send your voice to openai:gpt-4o-mini-transcribe` | 默认 `stt` 是 hosted 且没命名/没 key；客户端自动起 brain 带 `--only-named-hosted` | Windows 无语音入口可忽略；要语音见上节 |
| `speech-model status` → `needs-runtime` | MSI 没带 local-stt 运行时 | Windows 暂不可用；等 #2499 或用 `--voice-file` 边路 |
| `another Freefall is running…` / 端口被占 | 已有 brain（同端口 + owner token） | 关闭已有 brain 窗口/进程；或让它自动换端口 |
| 开始菜单入口只能看不能点 | `freefall.cmd` 就是 dry-run 交互 | 终端用 `freefall-windows --mode background --private <exe>` |
| 安装时 Smart App Control/杀软提示 | MSI 未签名、部分 wheel 未签名 | 选仍要运行；看 `install.log` 与 `freefall-windows --text ...` 报错 |
| 安装报权限不足 / 没反应 | perMachine 需管理员，UAC 被取消 | 重跑并点 UAC“是”；或直接双击 MSI |

## 卸载 / 回滚

1. 设置 → 应用 → **Freefall** → 卸载（或 `msiexec /x` 同版本 MSI）；会移除 `C:\Program Files\Freefall`、PATH 条目和开始菜单项。
2. 删配置与数据：`%USERPROFILE%\.config\freefall\`（config.toml）、`%USERPROFILE%\.freefall\`（运行数据）。
3. 环境变量：`DTH_API_KEY` 等如果是本机原有 key 别删；仅为本技能新设且不用了再删。
4. 验证残留：`Test-Path 'C:\Program Files\Freefall'` 为 `False`，`Get-Command freefall-windows` 找不到。

## 实测环境与来源

- 实测：2026-12-20，freefall v0.3.0，Windows 11 26H2 x64（i5-13500H / Iris Xe / 16GB）；planner = tokenhub 网关 `DeepSeek-V4.1-Flash`（`DTH_API_KEY`），decider = local。dry-run 能准确描述当前屏幕；Background 在记事本写入单词成功（未见真实多词输入成功——受 headless 确认限制）。
- 来源：[repo](https://github.com/walidboulanouar/freefall)、[Windows client README](https://github.com/walidboulanouar/freefall/blob/main/clients/windows/README.md)、release v0.3.0 notes、issues #1861 / #2497、PRs #930 / #2499。

## 官方 skill 检查

原仓库无官方 skill（2026-12-26 查 `walidboulanouar/freefall` 无 `skills/`、`.agents/skills`、`.claude/skills`、`SKILL.md`）；本技能只装客户端与配置。
