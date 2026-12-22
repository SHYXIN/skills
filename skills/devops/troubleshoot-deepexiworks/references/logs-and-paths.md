# 日志、路径与事件参考（DeepexiWorks 2.0 / Windows）

本文件是 `troubleshoot-deepexiworks` 的外置参考，按需查阅。以下均在本机 2.0.0 实测过；macOS 与 1.5.x 未实测。

## 目录与文件

### 安装与产品配置

- 可执行文件：`%LOCALAPPDATA%\Programs\DeepexiWorks\DeepexiWorks.exe`
  - 应用版本看 exe 的 `VersionInfo.ProductVersion`（2.0 实测为 `2.0.0`）。
- `resources\product.json`：环境名、`authBase`、`platformUrl`、`backendBase`、`modelBaseUrl` 等（公开配置，不含密钥）。
- `resources\app.asar`：桌面壳与内置 DSH runtime；**只读参考，不要直接改**。

### 数据根 `%APPDATA%\com.deepexi.deepexiworks`

| 路径 | 用途 |
| --- | --- |
| `startup.json` | 最近状态：`status`（`loading` / `ready` / `failed`）、`mainPid`、`appPath`、`backendEnvironment`、`executionMode`、`platform`、`arch` |
| `login-status.json` | 登录状态摘要，如 `stage: signed-in` |
| `login.enc` | 登录凭据密文；不要手工编辑 |
| `local-workspace\dsh\` | 2.0 本地工作区的 DSH home |
| `local-workspace\dsh\profiles\desktop\package.json` | desktop profile 的 `bundles` 与 `dependencies`（插件 `link:` 路径） |
| `local-workspace\dsh\profiles\desktop\.dsh-market\local-packages\package-*\` | 插件市场本地包 |
| `local-workspace\dsh\profiles\desktop\.plugin-manager\logs\operation-*\pnpm.log` | 最近一次插件安装/更新的 pnpm 日志 |
| `local-workspace\dsh\skills\<name>\SKILL.md` | 桌面端技能发现目录（真实目录；junction/symlink 会被跳过） |

profile 里 `dependencies` 的值形如 `link:C:/Users/.../.dsh-market/local-packages/package-XXXX/node_modules/<包>`。`link:` 目标不存在就是断链，可能表现为 host 启动失败（`missing-dependency` / `host-exited`）。

### 日志根 `%APPDATA%\com.deepexi.deepexiworks.logs`

| 文件 | 内容 |
| --- | --- |
| `startup.jsonl` | 最有用：`launch`、`startup-stage`（带**名称**）、`stage-failed`、`launch-failed`、`plugin-timing`、`navigation`、`mounted` 等。上限 4 MB，超限轮转为 `startup.jsonl.1` |
| `login.jsonl` | 登录恢复与就绪：`login-restore`、`login-activation-failed`、`signed-out-recovery`、`desktop-ready` |
| `desktop\main.jsonl` | 生命周期镜像：`desktop-start`、`startup-stage`（stage 是**数字**）、`desktop-start-failed`、`desktop-ready` |
| `desktop\subprocess.jsonl` | host 子进程的 stdout/stderr **只记事件类别 kind，不保存原文**（实测失败时只有 `stderr:0` / `stderr:6`） |
| `desktop\renderer.jsonl`、`gpu.jsonl`、`resources.jsonl` | 渲染器警告、GPU、进程资源采样 |
| `desktop\network.jsonl`、`crashes.jsonl`、`updater.jsonl` | 按事件产生，不一定存在 |

日志行是 JSON；`startup.jsonl` / `login.jsonl` 同时有 `pid`、`version`、`event`，用 `pid` 过滤才能只看某一次启动。

## 启动阶段

`startup.jsonl` 用名称，`desktop\main.jsonl` 用数字索引：

| 数字 | 阶段名 | 含义 |
| --- | --- | --- |
| 0 | `window` | 创建加载窗口 |
| 1 | `login-verify` | 校验登录态 |
| 2 | `login-refresh` | 刷新登录态 |
| 3 | `profile` | 准备 profile |
| 4 | `plugin-prepare` | 插件预准备 |
| 5 | `host-load` | 启动本地服务 host 并收到 `starting` |
| 6 | `plugin-init` | host 内插件初始化 |
| 7 | `plugin-check` | 必需插件/路由检查 |
| 8 | `host-ready` | 本地服务就绪（监听端口） |
| 9 | `identity-revoke` | 撤销身份 |
| 10 | `identity-activate` | 激活身份 |
| 11 | `page-load` | 页面加载完成 |
| 12 | `host-restart` | host 重启（非首次启动） |
| 13 | `ingress` | loopback ingress 建立 |

`desktop-ready` 是成功终点，出现在 `login.jsonl` / `desktop\main.jsonl`。`startup-stage` 的 `outcome` 有 `completed` / `failed`。

## 失败原因码

来自桌面壳 `startupFailureReason(error)` 的映射：

| reason | 触发条件 |
| --- | --- |
| `host-exited` | 子进程就绪前退出：`Desktop Host exited before readiness or shutdown (...)` |
| `host-timeout` | `Desktop Host readiness timed out (...)` |
| `missing-dependency` | 报错含 `Cannot find module/package`，或模块加载失败映射到该值 |
| `required-plugin` | `Required Desktop plugin did not start` |
| `host-identity` | 报错含 `Desktop Host identity` |
| 原始错误码 | `EACCES` / `EPERM` / `ENOENT` / `ENOSPC` / `EBUSY` / `ENAMETOOLONG` / `ERR_MODULE_NOT_FOUND` / `MODULE_NOT_FOUND` |
| `unknown` | 以上都不匹配 |

## 进程与端口基线

正常运行时有两类关键进程（进程名都叫 `DeepexiWorks.exe`）：

- **主进程**：`startup.json mainPid`，无 `--type=` 参数。
- **host 子进程**：命令行含 `--expose-internals ... --import .../teams-preload.js ... @deepseek-ai/dsh-desktop-host/lib/index.js ...`；父进程是主进程。
- 其余为 Chromium 子进程：`--type=gpu-process`、`--type=renderer`、`--type=utility` 等。

healthy 时：

- `startup.json status = ready`；
- `login.jsonl` 最新 `desktop-ready`；
- host 进程存在，监听 `127.0.0.1:<随机端口>`（主进程也监听一个 loopback 端口）。
- 可用 `Get-NetTCPConnection -State Listen | Where-Object OwningProcess -in <app pids>` 核对。

## 手工读最近一次启动

```powershell
$log = Join-Path $env:APPDATA 'com.deepexi.deepexiworks.logs\startup.jsonl'
$events = Get-Content $log -Tail 2000 | ForEach-Object { try { $_ | ConvertFrom-Json } catch {} }
$launch = $events | Where-Object event -eq 'launch' | Select-Object -Last 1
$events | Where-Object { $_.pid -eq $launch.pid -and $_.at -ge $launch.at } |
  Where-Object { $_.event -notin @('plugin-timing','plugin-prefetch') } |
  Sort-Object at | Format-Table at, event, stage, reason, outcome, elapsedMs -AutoSize
```

如果 `plugin-timing` 很多把 launch 挤出最近 2000 行，改用 `-Tail 5000` 或先 `Select-String '"event":"launch"'` 找偏移。

## 终端抓 host stderr（复发时）

`subprocess.jsonl` 不存原文，所以需要时由主进程从终端启动并重定向输出（本机实测能拿到 `dsh web: ...` 与 `dsh: warning/Error`；主进程会先把 token 脱敏成 `[redacted]`）。**先征得用户同意并确认没有其它 DeepexiWorks 进程占用单实例锁**：

```powershell
$exe = Join-Path $env:LOCALAPPDATA 'Programs\DeepexiWorks\DeepexiWorks.exe'
$out = Join-Path $env:TEMP 'deepexiworks-stdout.log'
$err = Join-Path $env:TEMP 'deepexiworks-stderr.log'
Remove-Item $out, $err -ErrorAction SilentlyContinue
$p = Start-Process -FilePath $exe -RedirectStandardOutput $out -RedirectStandardError $err -PassThru
Start-Sleep -Seconds 30
Get-Content $err -Tail 100
Get-Content $out -Tail 100
```

`$p.Id` 是主进程 PID。应用起来了就让用户继续用；仍卡住就保留 `$out` / `$err` 作为证据。

## 已验证案例：卡在「正在启动本地服务…」（2026-12-22）

现象：窗口停在 «正在启动本地服务…»，进程都在但无本地服务端口。日志（本地时间 21:07:20–24）：

- `startup.jsonl`：`launch` → `window` / `login-verify` / `profile` / `plugin-prepare` 完成 → `host-ready` **failed**（330 ms），重试第二次 `profile` / `plugin-prepare` → `host-ready` **failed**（257 ms）→ `stage-failed reason=host-exited` → `launch-failed reason=host-exited`。**没有 `host-load` 阶段**。
- `login.jsonl`：`login-activation-failed stage=open-workspace reason=host-exited`、`signed-out-recovery outcome=failed reason=host-exited`、`desktop-start-failed`。
- `desktop\main.jsonl`：`startup-stage stage=8 failed=true` 两次（8 = `host-ready`），随后 `desktop-start-failed`。
- `desktop\subprocess.jsonl`：该时间点只有 `stderr:0` ×22、`stderr:6` ×4，没有原文。
- 窗口进程仍在、`startup.json status=failed`，但没有 host 监听端口。

处理与结论：确认无未保存操作后结束全部 `DeepexiWorks.exe`，重新启动；约 23 秒后 `desktop-ready`，host 正常监听 `127.0.0.1:<port>`。同一版本、同一 profile 重启即恢复，说明不是登录/网络问题，也不是 profile/插件损坏；属于 host 启动阶段的瞬时退出。由于日志不保留 host stderr 原文，那次瞬时退出的具体报错不可回溯；复发时用上面的终端重定向法抓原文。

## macOS / 1.5.x

未实测。不要照搬上述 `%APPDATA%` / `%LOCALAPPDATA%` 路径与事件格式：先确认安装版本，从进程命令行、安装目录和用户数据目录实际探测日志位置，并把不确定处明确标注为未验证后再动手。
