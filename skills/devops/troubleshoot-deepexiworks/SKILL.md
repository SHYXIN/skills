---
name: troubleshoot-deepexiworks
description: "滴普works（DeepexiWorks 2.0 桌面端）排障：默认只读取证，按启动时间线定位卡点，再处理卡在「正在启动本地服务…」、登录/账号恢复失败、本地服务 host 退出或超时、插件/profile/技能加载异常、启动报错或页面白屏。自动触发：用户说滴普works/DeepexiWorks 进不去、一直转圈、打不开、启动失败、登录不上、插件异常；也可手动 /troubleshoot-deepexiworks。Windows + 2.0 已实测；macOS 与 1.5.x 仅作未验证兼容提示。"
---

# Troubleshoot DeepexiWorks（滴普works 排障）

## 边界

- 适用：DeepexiWorks 桌面端 **Windows + 2.0** 的启动、登录、本地服务（host）、插件/profile、技能目录与页面加载排障。
- 模型发消息失败走 `/set-dsh-models`；从源码构建/打包走 `dw2-desktop-build`；会话取证走 `dp-session-forensics` / `dw2-session-forensics`（若本机有装）。
- 默认只读取证。结束进程、重启应用、改 profile 或清缓存前先征得用户同意；改数据前先备份。
- 不删除用户数据（`profiles\`、登录状态、会话、`skills\`）；不直接改 `app.asar`。

## 核心路径（Windows 2.0 默认）

| 用途 | 路径 |
| --- | --- |
| 安装目录 | `%LOCALAPPDATA%\Programs\DeepexiWorks` |
| 数据根 | `%APPDATA%\com.deepexi.deepexiworks` |
| 日志根 | `%APPDATA%\com.deepexi.deepexiworks.logs` |
| DSH home | `%APPDATA%\com.deepexi.deepexiworks\local-workspace\dsh` |
| Desktop profile | `<DSH home>\profiles\desktop` |
| 桌面端技能目录 | `<DSH home>\skills` |

日志字段、启动阶段编号、失败原因码、终端抓 stderr 的方法与已验证案例见 [references/logs-and-paths.md](references/logs-and-paths.md)。

## Step 1 — 一键只读取证

运行本技能目录下的取证脚本（只读，不杀进程、不改配置）：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File <本技能目录>\scripts\collect-evidence.ps1
```

若在 PowerShell 7 下也可用 `pwsh -NoProfile -File ...`。脚本输出一份 ASCII 报告：应用版本、进程角色、监听端口、最近一次 launch 的启动时间线与失败原因、profile 链接完整性、技能目录数量，以及末尾的 `SUMMARY` 摘要键值。

**完成标准**：拿到报告，能读出 `STARTUP_STATUS`、`LAST_LAUNCH_FAILED`、`HOST_PID`、`HOST_PORT`、`PROFILE_BROKEN_LINKS`。脚本跑不了时，直接按 `references/logs-and-paths.md` 手工读 `startup.json`、`startup.jsonl`、`login.jsonl`。

## Step 2 — 定位卡在哪一段

读 `startup.jsonl` 里**最后一次 `launch`**（按同一个 `pid` 截取后续事件），看 `startup-stage`、`stage-failed`、`launch-failed`。阶段顺序：

`window → login-verify → login-refresh → profile → plugin-prepare → host-load → plugin-init → plugin-check → host-ready → identity-revoke → identity-activate → ingress / page-load`

按失败阶段和 `reason` 分流：

1. **启动阶段失败 / 一直停在「正在启动本地服务…」**（缺 `desktop-ready`，通常 `startup.json` 为 `failed` 或 `loading`）
   - `host-ready` + `reason=host-exited`：本地服务子进程在就绪前退出。若日志里没有 `host-load` 阶段，说明 host 在发出 `starting` 前就退了。**先确认**是否结束全部 `DeepexiWorks.exe` 进程后重启；仍失败再查 profile 的 `link:` 依赖是否有断链、最近是否动过插件、`.plugin-manager\logs` 最新 pnpm 日志，并用参考文档里的终端重定向法抓 host 的真实 stderr。host stderr 原文不进 `subprocess.jsonl`（只记录 kind），所以旧日志无法回溯原文，不要编造。
   - `host-timeout`：host 进程活着但就绪超时。看 `plugin-init` 耗时、profile 依赖安装是否卡住、网络/registry；先保留现场再决定是否重启。
   - `missing-dependency` / `ERR_MODULE_NOT_FOUND` / `MODULE_NOT_FOUND`：插件依赖缺失或 `link:` 目标不存在。检查 profile `package.json` 与 `.dsh-market\local-packages`，通过插件市场/包管理器修复，改 profile 前备份。
   - `required-plugin`：就绪必需的登录/tokenhub 插件没起来。对照 `startup.jsonl` 的 `plugin-timing` 与 host 输出，必要时重新登录。
   - `host-identity`：身份激活失败，先重新登录；仍失败按登录分支查。
   - `plugin-prepare` / `plugin-init` / `plugin-check`：插件准备/加载异常，读对应 `plugin-timing` 和最新 `.plugin-manager\logs\operation-*\pnpm.log`；最近装过插件就先回滚该插件。
   - `profile` 或 `login-*`：转登录分支。
   - `EACCES` / `EPERM` / `ENOENT` / `ENOSPC` / `EBUSY` / `ENAMETOOLONG`：权限、磁盘空间、文件占用或路径过长；查磁盘剩余空间、杀软占用、残留进程。
   - `unknown`：按参考文档抓终端 stderr，不猜。

2. **登录 / 账号恢复失败**
   - 读 `login.jsonl`：`login-restore` 的 `outcome`、`login-activation-failed` 的 `stage/reason`、`signed-out-recovery`；再看 `login-status.json` 的 `stage`。
   - `reason=host-exited` → 回到启动分支。
   - 凭据被拒（`login-cleared reason=credential-rejected`）→ 备份登录状态后重新登录；网络/代理问题先看 `resources\product.json` 的 `authBase` 是否可达，并检查系统代理/时间。不要手工编辑 `login.enc`。

3. **能启动但页面白屏 / 功能异常**
   - 看 `page-load` 阶段、`desktop\renderer.jsonl`、`desktop\gpu.jsonl`；确认 `startup.json status=ready` 且本地服务端口在听。仍无头绪就带上日志路径请用户配合从终端复现。

4. **技能不显示 / 装了没用**
   - 桌面端扫描 `<DSH home>\skills` 下的真实目录（`SKILL.md`），junction/symlink 会被跳过；切换账号后活跃 home 会变。
   - 核对 `<DSH home>\skills\<name>\SKILL.md` 存在且不是链接；用 `cn-skills add ... --agent dsh` 重装或复制真实目录，重开桌面端验证。

5. **进程/端口基线（健康态）**
   - 主进程：`startup.json mainPid` 对应 `DeepexiWorks.exe`。
   - Host 子进程：另一个 `DeepexiWorks.exe`，命令行含 `dsh-desktop-host`。
   - Host 监听 `127.0.0.1:<随机端口>`；主进程也有一个 loopback 监听端口。缺 host 进程或无 host 端口是异常信号。

**完成标准**：能说出「哪次启动、卡在哪个 stage、失败 reason 是什么、属于哪条分支」。说不出就继续取证，不下结论。

## Step 3 — 修复与复测

任何改动前，先告诉用户要执行的动作与影响，涉及结束进程/重启/改 profile/清缓存先等确认；改动前把目标文件或目录备份到 `%TEMP%\deepexiworks-backup-<时间>`。

推荐修复阶梯：

1. **残留进程/单实例锁**（确认后）：结束全部 `DeepexiWorks.exe` 进程 → 重新启动 → 观察日志。正常启动通常十几到几十秒，首次装插件可能更久。
2. **插件/profile 异常**：备份 `profiles\desktop\package.json` 和待改目录 → 核对/恢复 `link:` 目标或通过插件市场重装插件 → 重启；不要整目录删除 `local-workspace\dsh`。
3. **登录异常**：备份登录状态文件后重登；先排除网络/代理。
4. **新机器/跨平台（macOS、1.5.x）**：只帮助定位数据与日志目录，不照搬 Windows 命令；明确标注未实测。

**完成标准（复测）**：`startup.json` 为 `ready`；`login.jsonl` 最新一次为 `desktop-ready`；存在 host 进程且监听 loopback 端口；用户确认界面能正常进入。仍失败就带着新证据回到 Step 2，并说明「重复失败」而不是套上次结论。

## Step 4 — 向用户汇报

按以下顺序给结论：

1. 症状与发生时间；
2. 证据（文件 + 事件 + stage/reason）；
3. 根因判断，分清「日志已证实」与「推测」；日志只存了 kind 时直说原文不可回溯；
4. 做了/建议做什么、复测结果；
5. 若复发，下一步具体取证动作（如终端重定向抓 stderr）。
