---
name: setup-feishu-cli
description: 在一台新机器上配置飞书 CLI（lark-cli，npm 包 @larksuite/cli）——让 agent 能操作飞书消息/日历/云文档/多维表格/邮箱等。覆盖前置检查、安装与更新（lark-cli update）、官方 lark-* 技能包、config init / config bind 配置、OAuth 设备流登录与二维码、auth status 验证及常见排障（含 hermes 误判、缺 scope 等）。日常操作交给 lark-* 官方技能。手动调用（/setup-feishu-cli）。
---

# 飞书 CLI（lark-cli）配置

让 agent 能操作用户的飞书：消息、日历、云文档、多维表格、邮箱、任务等。飞书官方开源的 `lark-cli` 自带认证管理（OAuth 设备流 + token 刷新），**不需要在仓库或脚本里保存任何密钥**。

飞书官方的 `lark-*` 家族技能（`lark-im` / `lark-calendar` / `lark-doc` / `lark-base` 等 25 个）是 lark-cli 的使用说明书，**本技能只管装环境、配置、登录、更新和排障**，不承载业务操作。

官方资料：
- 仓库：https://github.com/larksuite/cli
- 安装指南：https://open.feishu.cn/document/no_class/mcp-archive/feishu-cli-installation-guide.md
- 官网：https://www.feishu.cn/feishu-cli

---

## Step 1 —— 探测现状（幂等）

```bash
lark-cli --version          # CLI 是否已装
lark-cli auth status --json # 配置与登录态（成功看 ok == true，不要看 code == 0）
```

三种情况：

- **CLI 未装** → 从 Step 2 开始
- **已装但 `auth status` 报未配置/未绑定** → 跳 Step 3
- **已装且 `ok: true`、用户 token 有效** → 直接可用；需要复核 token 时跑 `lark-cli auth status --json --verify`

`GREEN:` 版本与配置现状已知。

---

## Step 2 —— 安装 / 更新 CLI

前置：Node.js + npm（`npx` 随 npm 自带）。仅从源码构建才需要 Go v1.23+ 和 Python 3。

**全新安装：**

```bash
npm install -g @larksuite/cli
lark-cli --version
```

装完还要装一次官方 `lark-*` 技能包（官方安装指南标注为必需）：

```bash
npx -y skills add https://open.feishu.cn --skill -y
```

**更新（已装）：**

```bash
lark-cli update --check --json   # 只检查，不动手
lark-cli update                  # 自动识别 npm/pnpm 安装方式；同时更新 CLI 和 AI Skills
```

- 官方明确要求：**始终用 `lark-cli update` 更新**，它会同时更新 CLI 和 AI Skills；不要只用 `npm install -g @larksuite/cli@latest` 替代。
- `lark-cli update` 带 `risk: high-risk-write`；执行前先告知用户要升级到的版本并取得同意。`--force` 仅在需要强制重装时用。
- 升级顺序：先更新 CLI，再由它同步 AI Skills；用户本机已有的 `lark-*` 技能会被刷新。
- 若 `lark-cli update --json` 返回 `action: "manual_required"`（例如二进制是手动装在 `~/.local/bin/lark-cli.exe`，不是 npm/pnpm 装的），说明 CLI 本体要手动换：从输出里的 `url`（GitHub Releases）下载对应平台包（Windows 通常 `lark-cli-<版本>-windows-amd64.zip`），用同目录 `checksums.txt` 校验 SHA256，备份旧 exe 后替换并重跑 `lark-cli --version`。本次 `skills_action: synced` 已经完成，无需重复装技能包。

`GREEN:` `lark-cli --version` 输出版本号；`lark-cli update --check --json` 显示已是最新（无 `update_available`）。

---

## Step 3 —— 配置应用（独立使用主线）

```bash
lark-cli config init --new
```

这条命令会**阻塞**直到用户在浏览器完成应用创建或超时。请放到后台运行，从输出里取出验证/授权链接，再用 `lark-cli auth qrcode` 生成二维码，**URL 在前、二维码在后**一起发给用户。链接按不可修改的 opaque string 原样转发，不做 URL 编码或拼接。

`GREEN:` 配置写入成功（`lark-cli config show` 能看到当前应用），随后进入 Step 4。

### 遇到 Agent 环境误判时

若环境里有 `HERMES_HOME` / `OPENCLAW_HOME` / `LARK_CHANNEL`，lark-cli 会认为自己在代理框架里，`config init` 默认拒绝并提示 `... context detected but lark-cli is not bound to it`。处理方式二选一：

1. **独立使用（推荐）**：确认只是残留环境变量后，在当前 shell 临时清掉再重试（PowerShell：`$env:HERMES_HOME = $null`；bash：`unset HERMES_HOME`），然后重新执行 `lark-cli config init --new`。不要用 `--force-init` 在代理工作区里悄悄建一个并行应用，除非用户明确要求。
2. **确实在用 OpenClaw / Hermes / Lark Channel 且想复用其飞书应用**：先得到用户对「绑定意图」和「身份预设」的显式确认，再执行：

   ```bash
   lark-cli config bind --source hermes --identity bot-only      # source 可省，自动探测
   lark-cli config bind --source openclaw --app-id <id> --identity bot-only
   lark-cli config bind --source hermes --identity user-default  # 需要代表用户访问个人资源时才用
   ```

   - `--identity bot-only`（更安全的默认）：只以应用身份操作，**不能访问个人日历 / 邮箱 / 云盘等个人资源**。
   - `--identity user-default`：允许代表用户身份操作，才能访问个人资源；属于 impersonation，只在用户明确同意时选。
   - **禁止未经用户确认擅自 bind**；bind 会覆盖已有绑定并锁定身份策略。仅在同一个应用上改身份策略用 `config strict-mode`，不要重新 bind。

`GREEN:` `lark-cli config show` 能看到配置，且没有未处理的绑定报错。

---

## Step 4 —— 登录（引导用户授权）

默认用推荐 scope 授权：

```bash
lark-cli auth login --recommend
```

它同样会阻塞。**在 agent 里优先用拆分流程（split-flow）**，避免用户在同一轮看不到链接：

```bash
lark-cli auth login --recommend --no-wait --json
```

1. 从 JSON 提取 `verification_url` 和 `device_code`；
2. 生成二维码：`lark-cli auth qrcode <verification_url> --output feishu-login.png`（路径只用当前目录下的相对路径）；
3. 把 **URL 和二维码** 发给用户，并明确说「请完成授权后回来告诉我，我会帮你完成后续步骤」；
4. **结束本轮**，不要马上轮询；
5. 用户回复已授权后，再执行 `lark-cli auth login --device-code <device_code>`。

注意：

- `auth login` 必须带范围参数之一：`--recommend`、`--domain ...`（可重复/逗号分隔）或 `--scope "..."`；多次登录的 scope 会累积（增量授权）。
- 需要更多业务域时用 `--domain all` 或按域指定（如 `--domain calendar,task`）；最小权限优先用 `--scope`。
- 若输出提示 `refresh_token_issued: false` / `no_refresh_token`，要转告用户：该身份约 2 小时后失效且无法自动续期，需应用管理员在开发者后台开启「刷新 user_access_token」并发布版本后重新登录。
- `bot-only` 身份不需要 `auth login`，缺权限时让用户在开发者后台给应用开 scope。

`GREEN:` `lark-cli auth status --json --verify` 中 `ok: true`，且用户身份 token 有效（查看 `identities.user.tokenStatus`）。

---

## Step 5 —— 验证与冒烟

```bash
lark-cli auth status --json --verify   # 登录态和 token 服务端校验
lark-cli doctor                        # 配置、认证、连通性体检（--offline 只查本地）
lark-cli whoami                        # 当前生效身份（user / bot）
```

再跑一条对应 `lark-*` 技能里的**只读**命令确认端到端可用（例如 `lark-cli calendar +agenda`）。

`GREEN:` `auth status` 为 `ok: true`，`doctor` 无阻断项，只读命令返回真实数据。

---

## 排障

| 症状 | 原因与处理 |
|------|-----------|
| `hermes context detected but lark-cli is not bound to it` | 环境里有 `HERMES_HOME` / `OPENCLAW_HOME` / `LARK_CHANNEL` 残留。独立使用：清掉该变量后重试；确实在用这些代理框架：经用户确认后用 `lark-cli config bind`（默认 `--identity bot-only`） |
| `config init` 在 agent 里拒绝初始化 | 同上：清掉 agent 环境变量重试，或在用户明确要独立应用时加 `--force-init`；不要绕过用户确认 |
| `missing_scopes` / 权限不足 | 看错误里的 `console_url`。`bot` 身份去开发者后台开通 scope（**不要**对 bot 跑 `auth login`）；`user` 身份用 `lark-cli auth login --scope "<missing_scope>" --no-wait --json` 增量授权 |
| `auth login` 报错缺少范围 | 必须带 `--recommend` / `--domain` / `--scope` 之一 |
| 输出了授权链接但用户说没看到 | 不要在同一轮展示链接后立刻 `--device-code`；改用 `--no-wait --json` 拆分流程，下一轮再完成 |
| `auth status` 成功却按 `code == 0` 判失败 | JSON 成功信封没有顶层 `code`；用 `ok == true` 或退出码 0 判断 |
| `tokenStatus` 过期 / `refresh_token_issued: false` | 重新 `auth login` 授权；`refresh_token_issued: false` 需管理员开启刷新权限并发布应用 |
| 输出 `_notice.update` 或 Skills 标旧 | 跑 `lark-cli update`（同时更新 CLI 和 AI Skills）；脚本里可加 `LARKSUITE_CLI_NO_UPDATE_NOTIFIER=1 LARKSUITE_CLI_NO_SKILLS_NOTIFIER=1` 抑制提示 |
| `lark-cli update` 返回 `manual_required` | CLI 不是 npm/pnpm 安装的，自动更新不可用：按输出 URL 去 GitHub Releases 下载对应平台包，校验 `checksums.txt` 后替换旧二进制；或改用 npm 全局安装接管后续升级 |
| `lark-cli: command not found` | 开新终端刷新 PATH；`npm root -g` 查全局目录，确认 bin 在 PATH |
| npm 安装/更新慢 | 用国内镜像：`npm install -g @larksuite/cli --registry=https://registry.npmmirror.com` |
| `unsafe file path` | `--file` / `--output` / `--output-dir` 只接受当前工作目录下的相对路径，改相对路径 |
| 身份选错、bot 查不到个人资源 | 显式加 `--as user`（需 user 身份已登录授权）或 `--as bot`；用 `lark-cli whoami` 确认当前身份 |

---

## 完成后

告诉用户：直接用自然语言说「看下我今天的日程」「读一下这个飞书文档」「往多维表格写条记录」即可；日常操作由对应 `lark-*` 家族技能承载，本技能只在换机器、升级 CLI、首次配置或 token 彻底过期时才需要。**本技能仓库不保存任何飞书密钥。**
