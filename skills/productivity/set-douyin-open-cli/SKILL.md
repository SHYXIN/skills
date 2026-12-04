---
name: set-douyin-open-cli
description: 在一台新机器上安装并配置抖音开放 CLI（douyin-open-cli，官方原生二进制 + 自带 Skill）——让 agent 能操作抖音开放平台：作品查询/上传/投稿、评论、搜索、用户资料、观看与互动历史、AI 分身管理。覆盖前置检查、Windows/macOS/Linux 安装、扫码授权（含非阻塞 begin/complete）、auth status 验证、权限范围警告与排障。用户手动调用（/set-douyin-open-cli）。
---

# 抖音开放 CLI（douyin-open-cli）配置

装两样东西：**CLI 本体** + **官方 Skill**（命令参考，给 agent 读）。

- 本技能只管**装机、登录、验证**。
- 登录之后的日常操作，走官方自带的 `douyin-open-cli` 技能（它会随 CLI 一起装进 Skill 目录）。
- 不要混淆：这是**抖音开放平台**（内容/评论/分身），不是「抖音云托管 CLI」（`@open-dy/cloud-cli` / `dycloud`，那是部署容器与云函数的），也不是小程序开发者工具。

---

## Step 1 —— 探测现状（幂等）

**Windows:**

```powershell
& "$env:LOCALAPPDATA\douyin-open-cli\bin\douyin-open-cli.exe" --version
```

**macOS / Linux:**

```sh
douyin-open-cli --version
```

三种情况：

- **已装且有版本号** → 跳 Step 3 验证登录态
- **已装但版本旧** → Windows 走 Step 2 加 `-Force` 重装；macOS/Linux 用 `self update`
- **没装 / 命令找不到** → 从 Step 2 开始

顺带确认 Skill 是否在位：`~/.agents/skills/douyin-open-cli/SKILL.md`（目录里应有一个 `.douyin-open-cli-managed` 标记文件，表示由安装器托管）。

`GREEN:` 两种状态已明确：「已装/未装」+「Skill 在位/缺失」。

---

## Step 2 —— 安装

不需要 Node.js，不需要管理员权限。安装器走 HTTPS、校验 SHA256 后才解压。

### Windows（PowerShell 5.1 或 7）

```powershell
$installer = Join-Path $env:TEMP "douyin-open-cli-install.ps1"
Invoke-WebRequest -UseBasicParsing `
  "https://lf-aihub.douyinpic.com/obj/developer/douyin-open-cli/install.ps1" `
  -OutFile $installer
powershell.exe -NoProfile -ExecutionPolicy Bypass -File $installer -AddToPath
```

- `-AddToPath` 只追加**用户级** PATH，不碰系统环境变量、不改执行策略
- 装完默认位置：CLI `%LOCALAPPDATA%\douyin-open-cli\bin\douyin-open-cli.exe`，Skill `%USERPROFILE%\.agents\skills\douyin-open-cli\`
- 常用参数：`-Force`（覆盖升级）、`-BinDir`、`-SkillsDir`（给别的 agent 用，如 `-SkillsDir "$HOME\.codex\skills"`）、`-Channel`、`-ConfigDir`、`-BaseUrl`、`-ArchiveDir`

`GREEN:` 安装器输出 `Installed ...douyin-open-cli.exe` + `Installed skill ...`。

### macOS / Linux

```sh
tmp_dir="$(mktemp -d)"
curl --fail --location --proto '=https' --proto-redir '=https' \
  'https://lf-aihub.douyinpic.com/obj/developer/douyin-open-cli/install.sh' \
  --output "$tmp_dir/install.sh" &&
sh "$tmp_dir/install.sh"
```

默认 CLI 在 `~/.local/bin/douyin-open-cli`，Skill 在 `~/.agents/skills/douyin-open-cli/`。
命令找不到时把 `~/.local/bin` 加进 PATH（临时：`export PATH="$HOME/.local/bin:$PATH"`，永久则写进 shell 配置）。

`GREEN:` CLI 与 Skill 均落地。

### 安装脚本用不了时的兜底

Windows 下载版本化 ZIP（`douyin-open-cli-<version>-windows-<amd64|arm64>.zip`）+ `SHA256SUMS-<version>` 校验后解压，Skill 与 CLI 就放在 ZIP 的 `skills/` 与可执行文件里。**校验和与包来自同一来源，只能证明传输完整，不能证明来源可信**——组织策略禁止跑脚本时才走这条路，别为了省事绕开校验。

---

## Step 3 —— 扫码登录

```powershell
douyin-open-cli auth login
```

- 返回里的 `qr_image_path` 指向二维码 PNG，**直接展示给用户**，用抖音 App 扫码确认
- 已有满足当前权限要求的登录态时会复用，不重复扫码

**agent 走非阻塞流程**（推荐，避免命令挂死等人工）：

```powershell
douyin-open-cli auth login --begin      # 起登录，拿 qr_image_path
# 展示二维码给用户扫码后：
douyin-open-cli auth login --complete   # 查一次结果
```

`--complete` 仍返回 `pending` 时，按返回的 `retry_after_seconds` 等待再查，不要死循环轮询。
`--force` 用于强制重新授权（换账号、权限变更后）。

`GREEN:` `auth status` 返回 `"logged_in": true`、`missing_scopes` 为空。

---

## Step 4 —— 冒烟验证

```powershell
douyin-open-cli auth status
douyin-open-cli video list --count 3
```

`GREEN:` `auth status` 是 `{"ok":true,...,"logged_in":true,...}`；`video list` 返回真实作品数据（没有作品时返回空列表也算通）。

**实测（2026-12-04，v1.0.6）：**

- 登录成功后 `credential_status: "valid"`、`missing_scopes: []`、`reauthorization_required: false`
- **`expires_at` 只有签发后约 6 小时**（登录 17:27 → 23:27 到期）。它不是长期凭据，隔天用之前先跑一次 `auth status`，别假设还活着
- **`video list` 的 `AwemeList` 可能只回填部分条目**：`--count 3` 时 `ItemIds` 给了 3 个 id，`AwemeList` 只有 1 条完整详情。要逐条明细就按 `ItemIds` 逐条 `video get --video-id <id>` 补全
- 两种命令返回路径**不一样**：`video list` 在 `data.data.AwemeList[]`；`video get` 在 `data.data.VideoInfo["<video_id>"].ItemInfo`（另含 `NotExistVideos` 列表标记取不到的视频）

---

## 权限范围：必须先跟用户讲清楚

**登录会一次性申请本版本的全部默认 scope（22 个），其中包含写权限**：`video.create`（发视频）、`douyin_comment_write`（发评论/回复）、`aweme_ai.avatar.*_write` 与 `openapi_create_avatar`（创建/修改分身与人设音色）。

因此：

- 扫码前告诉用户「这会授予发视频、发评论、改分身等写权限」，不要静默让他点确认
- 任何写命令（`video publish`、`comment create`、`avatar *` 改动类）**必须先 `--dry-run` 预览、再带 `--yes` 执行，且执行前得到用户明确同意**
- 只读命令（`video list`、`user info`、`search`、`history`）不受此限

---

## 命令面速查

| 命令组 | 能做什么 |
|---|---|
| `auth` | `login` / `logout` / `status` |
| `video` | `list` 作品列表、`get` 详情、`text` / `parse` 取文案、`upload` 上传、`upload-image` 封面、`publish` 投稿 |
| `comment` | 查评论、发评论、回复 |
| `search` | V3 搜内容与用户 |
| `user` | 资料、收藏、喜欢 |
| `history` | 观看 / 评论 / 搜索历史 |
| `avatar` | 创建分身、场景与运行时、人设、音色 |
| `high-code-avatar` | 自建 Agent 分身、上传代码包、发布 |
| `self` | `update`（检查 / 升级） |

细则读官方 Skill 的 `references/`（`cli.md`、`auth.md`、`video/publish.md` 等），别凭记忆拼参数。

通用约定：输出默认 JSON（`--output json`）；`--debug` 打印脱敏请求诊断；复杂 JSON 用 `--data '@C:\path\request.json'` 从无 BOM 的 UTF-8 文件传入。

---

## 升级

- **macOS / Linux**：`douyin-open-cli self update`（`--check` 只检查）。另外每 24 小时会自动向 `open.douyin.com` 的版本接口查一次，发现新版自动下载校验后无缝切换
- **Windows 不支持 `self update`**：重新下载 `install.ps1` 再跑一次

```powershell
$installer = Join-Path $env:TEMP "douyin-open-cli-install.ps1"
Invoke-WebRequest -UseBasicParsing "https://lf-aihub.douyinpic.com/obj/developer/douyin-open-cli/install.ps1" -OutFile $installer
powershell.exe -NoProfile -ExecutionPolicy Bypass -File $installer -Force -AddToPath
```

首次用了自定义 `-BinDir` / `-SkillsDir` 的话，升级要传同样的参数，否则会装到默认位置。

---

## 排障

| 症状 | 原因与处理 |
|---|---|
| 装完 `douyin-open-cli` 还是 command not found | PATH 已改但当前进程没重载。**重开终端和 agent**；急着用就调完整路径 `%LOCALAPPDATA%\douyin-open-cli\bin\douyin-open-cli.exe` |
| 安装被脚本执行策略拦下 | 改用 Step 2 的 ZIP 手动安装，**不要**为了这个去改组织的执行策略 |
| `auth status` 里 `logged_in: false` + `credential_status: missing` | 没登录，走 Step 3 |
| `missing_scopes` 非空 / `reauthorization_required: true` | CLI 升版后新增了权限，`auth login --force` 重新授权 |
| 登录一直 `pending` | 用户还没扫或没确认；按 `retry_after_seconds` 重试，别高频轮询 |
| 二维码打不开 | `qr_image_path` 是本地 PNG，直接展示图片，不要转成链接让用户点 |
| 换了 `DOUYIN_OPEN_CLI_CONFIG_DIR` 后渠道/登录态丢了 | 该变量决定配置目录，安装后不要再改；要改就整体迁移旧目录内容 |
| Windows 想 `self update` | 不支持，按「升级」一节重跑 install.ps1 `-Force` |
| 写入类命令报需要确认 | 加 `--yes`；先 `--dry-run` 看清要发什么再执行 |

环境变量：`DOUYIN_OPEN_CLI_CONFIG_DIR`（绝对配置目录）、`DOUYIN_OPEN_CLI_SKILLS_DIR`（Skill 目录）、`DOUYIN_OPEN_CLI_RELEASE_BASE_URL`（发行源）、`DOUYIN_OPEN_CLI_NO_UPDATE_CHECK`（**已不能关闭**自动更新检测，别再指望它）。

安装渠道用 `-Channel`（`aihsx` 小红书创作者 / `kaka` 兴趣卡官号 / `zhendi` 兴趣卡小程序 / `kpznx` 开放平台站内信 / `syhcb` 商业化传播）；不传则记为 `cli`。

---

## 完成后

告诉用户：CLI 与 Skill 都装好了，接下来直接用自然语言说「看看我最近发的视频」「搜一下 XX」「把这条视频发出去」即可；实际命令由官方 `douyin-open-cli` 技能承载。本技能只在**换机器、升级、重新授权**时才需要再跑。
