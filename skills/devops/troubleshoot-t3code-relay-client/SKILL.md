---
name: troubleshoot-t3code-relay-client
description: "T3 Code（pingdotgg/t3code）开启 T3 Connect 时报「Could not install the relay client.」：界面文案会吞掉真实原因，本 skill 读本机 trace 确认是否为 cloudflared 下载失败（download_failed），按 T3 钉死的版本与 sha256 经代理下载并放进托管目录。触发：T3 Connect 安装报错、无法安装 relay client、Could not install the relay client、Could not download the relay client、T3 Code 的 T3 Connect 一直装不上。Windows 已实测；macOS、Linux 未验证。"
---

# T3 Code relay client 安装失败（T3 Connect）

## 边界

- 适用：Windows 上 T3 Code（`%LOCALAPPDATA%\Programs\t3code`）打开 T3 Connect 时报 `Could not install the relay client.`，且 trace 里真实原因是 `download_failed`。
- 只自动修这一个原因。其他 `RelayClientInstallFailedError` 原因（`invalid_checksum`、`validation_failed`、`write_failed`、`install_locked`、`override_missing`、`unsupported_platform`）由脚本如实报出，按 Step 2 转人工处理。
- T3 Connect 其他故障（隧道离线、7844 端口、登录／设备审批等）不在本 skill 范围，看官方 `docs/user/t3-connect-troubleshooting.md`。
- Windows 已实测；macOS / Linux 未验证，不提供命令。

## 核心事实

- “relay client” 是 Cloudflare 的 `cloudflared`。T3 Code 首次开启 T3 Connect 时从 GitHub Releases 下载它，版本、URL、sha256 钉死在 T3 源码 `packages/shared/src/relayClient.ts`（写本文时是 `2026.12.2`）。装好的位置：`<baseDir>\tools\cloudflared\<版本>\win32-<x64|arm64>\cloudflared.exe`。
- 界面上的 `Could not install the relay client.` 是兜底文案。真实异常在 `<baseDir>\userdata\logs\server.trace.ndjson*`：`exception.type = RelayClientInstallFailedError`，`exception.message` 才是具体原因（如 `Could not download the relay client.`）。trace 会轮转成 `.1`、`.2`，要一起看。
- `baseDir` 默认 `%USERPROFILE%\.t3`；设了 `T3CODE_HOME` 则用该值。
- T3 服务端下载用 Node HTTP 客户端，不读 Windows 注册表系统代理——系统能上网、T3 却下载失败是常见现象。所以修复是“把校验过的二进制放进托管目录”，不依赖 T3 自己能否出网。

## Step 1 — 诊断（只读）

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File "<本 skill 目录>\scripts\fix-relay-client.ps1"
```

脚本只读，输出 `PINNED_VERSION/URL/SHA256`、`MANAGED_STATUS`、`LATEST_INSTALL_FAILURE`、`PROXY_CANDIDATES`、`VERDICT`。版本与 sha256 优先从本机已装应用的 `server.asar` 解析，解析不到才用内置常量；`baseDir` 非默认时加 `-BaseDir <路径>`。

**完成标准**：拿到 `VERDICT` 和 `LATEST_INSTALL_FAILURE` 里的 `reason`。

## Step 2 — 判读

| VERDICT / reason | 含义 | 动作 |
| --- | --- | --- |
| `VERDICT: ready` | 托管目录已有合法二进制，或 `T3CODE_CLOUDFLARED_PATH` 可用 | 无需修复，回 T3 Connect 弹窗点 Continue |
| `download_failed` | 下载 cloudflared 被墙、重置或超时 | 走 Step 3 |
| `invalid_checksum` | 下载内容与钉死 sha256 不符（代理改写／版本漂移） | 重试；仍失败查代理或走“手工兜底” |
| `validation_failed` | 下载的二进制跑不起来或版本不符（杀毒拦截等） | 关掉杀软拦截后重试，或走“手工兜底” |
| `write_failed` | 托管目录写失败（权限／磁盘／占用） | 查目录权限和磁盘空间后重跑 Step 3 |
| `install_locked` | 另一个安装在进行或残留锁 | 完全退出 T3 Code 后重试 |
| `override_missing` | `T3CODE_CLOUDFLARED_PATH` 指向无效 | 修正或删除该环境变量 |
| `unsupported_platform` | 没有该平台二进制 | 无法自动安装 |
| `unknown` + 无失败记录 | 还没触发过安装 | 先在 T3 里点一次 Continue 触发安装，再重跑 Step 1 |

## Step 3 — 修复

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File "<本 skill 目录>\scripts\fix-relay-client.ps1" -Fix
```

需要显式代理时加 `-Proxy http://127.0.0.1:7897`；不传则依次用 `HTTPS_PROXY` / `HTTP_PROXY` 环境变量、Windows 注册表系统代理、直连。

脚本流程：解析钉死版本 → 按候选代理下载到临时目录 → sha256 必须等于钉死值 → `cloudflared --version` 必须等于钉死版本 → 放进托管目录并复核。任一步失败即中止，不会把坏文件写进托管目录；只在 `download_failed`（或尚无失败记录）时执行，其他 reason 直接拒绝。

**完成标准**：输出 `RESULT: installed ...` 且退出码 0。

## Step 4 — 验证

回到 T3 Code 的 T3 Connect 弹窗点 Continue（无需重启）。重跑 Step 1 应仍为 `VERDICT: ready`；若仍报错，看新的 `LATEST_INSTALL_FAILURE` reason 回到 Step 2。

**完成标准**：T3 Connect 不再报安装错误，能进入下一步（连接设备）。

## 手工兜底

- **托管目录不可写／baseDir 特殊**：用 Step 1 输出的 `PINNED_URL` 手工下载，`Get-FileHash -Algorithm SHA256` 比对 `PINNED_SHA256`，把文件放到 `MANAGED_PATH`，或设用户级 `T3CODE_CLOUDFLARED_PATH=<路径>`（cloudflared 版本需 >= `2026.10.3`），重启 T3 Code。
- **让 T3 自己走代理下载**：设置 `HTTPS_PROXY=http://127.0.0.1:7897` 和 `NODE_USE_ENV_PROXY=1`，重启 T3 Code（必须带 `NODE_USE_ENV_PROXY`，T3 才会读环境变量代理）。

## 回滚

删除 `MANAGED_PATH` 里的 `cloudflared.exe`（下次会自动重装），或删除 `T3CODE_CLOUDFLARED_PATH` 环境变量，然后重启 T3 Code。

## 依据

- t3code 源码：`packages/shared/src/relayClient.ts`（钉死版本、下载 URL、sha256、托管路径、错误文案）、`apps/web/src/cloud/relayClientInstall.ts`（界面兜底文案）。
- 已安装应用：`%LOCALAPPDATA%\Programs\t3code\resources\server.asar` 内含同一份钉死版本表，脚本从它解析。
- 官方排障：`docs/user/t3-connect-troubleshooting.md`。
