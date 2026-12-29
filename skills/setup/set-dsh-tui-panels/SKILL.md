---
name: set-dsh-tui-panels
description: "在已装好的 dsh-tui profile 上安装配置侧栏面板四件套（GitHub / GitLab / Gitee / CNB 收件面板）。覆盖：四个 npm 包的准确包名（gitlab/gitee 无 scope 名会被 npm 品牌拦截，必须用 @theshyxin scope）、每面板前置（gh/glab CLI 登录、GITEE_TOKEN/CNB_TOKEN 用户级环境变量、公司 GitLab instanceUrl patch）、验收（Ctrl+B 胶囊列 + R/Enter/1-N/a/f 键位）、以及面板自己发版的 tag→CI 流水线与三大坑（manifest 版本同步 bump、cordis.patch.yml name 必须等于包名、新包 CDN 传播慢）。用户手动调用（/set-dsh-tui-panels）。dsh-tui 已能跑、要补收件面板时用；DSH 本体安装见 /set-dsh-tui。"
disable-model-invocation: true
---

# Set DSH TUI Panels（侧栏面板四件套）

给已经能跑的 dsh-tui profile 装上四个收件侧栏面板：**GitHub / GitLab（公司实例）/ Gitee / CNB**，最终以「`Ctrl+B` 打开胶囊列能看到四个面板标签、每个面板按 `R` 出真实数据」作为验收。

前置：dsh-tui profile 已就绪（没装过先走 [`/set-dsh-tui`](../set-dsh-tui/SKILL.md)）。本 skill 只管面板；DSH 本体安装、模型配置不在范围内。

## 四件套总表（2026-11-30 实测版本）

| 面板 | npm 包（**认准 scope**） | 实测版本 | 数据通路 | 前置凭据 |
| --- | --- | --- | --- | --- |
| GitHub | `dsh-tui-gh-panel` | 1.3.1 | gh CLI（JSON），token 不经过插件 | gh CLI 已登录 |
| GitLab（公司） | `@theshyxin/dsh-tui-gitlab-panel` | 1.0.0 | glab CLI（显式 `--hostname`） | glab 登录公司实例 |
| Gitee | `@theshyxin/dsh-tui-gitee-panel` | 1.0.2 | Gitee API v5 | `GITEE_TOKEN` 用户级环境变量 |
| CNB | `dsh-tui-cnb-panel` | 0.1.0 | cnb CLI（OpenAPI） | `CNB_TOKEN` 用户级环境变量 |

> gitlab/gitee 必须用 `@theshyxin` scope 的包（`@theshyxin/dsh-tui-gitlab-panel` / `@theshyxin/dsh-tui-gitee-panel`）：无 scope 的包名会被 npm 品牌冒用拦截。gh 的 `gh` 是缩写不算品牌，无 scope 可用。

## Step 1：通用安装（一条命令一个面板）

```bash
dsh plugin --profile dsh-tui add dsh-tui-gh-panel
dsh plugin --profile dsh-tui add @theshyxin/dsh-tui-gitlab-panel
dsh plugin --profile dsh-tui add @theshyxin/dsh-tui-gitee-panel
dsh plugin --profile dsh-tui add dsh-tui-cnb-panel
```

- 安装默认拉**最新版**（各面板实测基线版本见上表）；已装旧版时裸包名可能不升级——先 `remove` 再 `add`，急用时临时显式钉 `包名@版本`
- 命令统一写 `--profile dsh-tui`（路径 A 自举的 profile）；走路径 B 的把 `--profile` 值换成 `tui`
- 新包/新版本**CDN 传播有延迟**：官方源 1~5 分钟，npmmirror 镜像更慢——`npm view <包名> --registry=https://registry.npmjs.org` 能看到而镜像 404 属正常，等或加 `--registry=https://registry.npmjs.org`
- **装完必须重启 dsh-tui**：面板在启动时挂载，环境变量也只有新进程才带得上

## Step 2：每面板前置

### GitHub

```bash
gh auth status   # 已登录即可，面板复用 gh 登录态，token 不经过插件
```

### GitLab（公司实例 gitlab.deepexi.com，实测版本 15.2.5）

```bash
glab auth login --hostname gitlab.deepexi.com   # glab 自身登录态，token 不经过插件
```

**instanceUrl 必配**（本机 glab 默认 host 落在 gitlab.com，不配面板查不到数据）。写进 profile 的 patch 层：

```yaml
# ~/.dsh/profiles/dsh-tui/cordis.patch.yml
# row patch 会整体替换 config，两键写全
- id: gitlab-panel
  config:
    instanceUrl: 'https://gitlab.deepexi.com'
    limit: 30
```

### Gitee

```powershell
# Gitee 个人访问令牌（PAT）→ 写用户级环境变量；面板进程启动时自动导入，token 不进 config
[Environment]::SetEnvironmentVariable('GITEE_TOKEN', '<你的Gitee PAT>', 'User')
```

设置后**重启 dsh-tui**（新进程才带得上），面板自动从用户级环境变量读取。

### CNB

```powershell
# cnb CLI 装好后配 CNB_TOKEN（用户级 PAT，创建流程见 cnb-token 技能）
[Environment]::SetEnvironmentVariable('CNB_TOKEN', '<你的CNB PAT>', 'User')
```

Build 段前置：PAT 需勾选 `repo-cnb-history` 读权限。

## Step 3：验收

重启 `dsh-tui` → `Ctrl+B` 打开侧栏胶囊列 → 应看到四个面板标签 → 逐个按 `R`：

| 键 | 功能 |
| --- | --- |
| `R` | 手刷（无轮询，激活即刷一次） |
| `Enter` / 点击行 | 浏览器打开对应 MR/Issue/仓库 |
| `1`-`4` / 点段头 | 折叠/展开对应段；`a` 全收全开 |
| `f` | 子串过滤，Esc 清空退出 |
| `↑↓` / 滚轮 | 选择与滚动（窗口化，段内超行显示 `(1-11/50)` 区间提示） |

四个面板的行为语义统一（骨架同源）：gh 四段（PR/Issue/Discussions/仓库速览）、gitee 三段（Issue/PR/仓库）、gitlab 三段（MR/Issue/仓库速览）、cnb 四段（MR/Issue/Build/仓库速览）。

## 坑速查表（2026-11-30 实战）

| 症状 | 原因 | 解法 |
| --- | --- | --- |
| 面板装了、重启后胶囊列里**不出现** | 插件自带的 `cordis.patch.yml` 里 `name:` 与 npm 包名不一致，服务挂不上 | 核对包内 `cordis.patch.yml` 的 `name` 必须**逐字等于** package.json 的 `name`（gitee v1.0.0 实测踩坑） |
| npm 发布被拦 / 找不到无 scope 包名 | npm 品牌冒用拦截（gitlab/gitee 全称是品牌） | 改 `@theshyxin` scope；改名时 `package.json`、包内 `cordis.patch.yml`、profile 安装名**三处同步** |
| CI 发版报 `FAIL: manifest version matches package.json` | 只 bump 了 `package.json`，`dsh-plugin.json` 没动 | **两个文件的 version 一起 bump**（check-manifest 强制一致） |
| 新包发布后 `npm view` / 安装 404 | 新包 CDN 传播慢（官方源 1~5 分钟，镜像更慢） | 官方源轮询确认后，镜像再等或安装时加 `--registry=https://registry.npmjs.org` |
| 已装旧版时裸包名升级不动 | 新版本落在已有 semver 区间内时 pnpm 不动；即便区间含新版本也不保证重装 | 先 `remove` 再 `add`（从 link 切回 npm 必须如此，pnpm add 不会覆盖已有 link 依赖）；急用时临时显式钉 `包名@版本` |
| 改包名后 profile 里残留旧 link 依赖，remove 报错 | pnpm remove 按旧名匹配不上已改名的包 | 手工编辑 profile `package.json`（删 dependencies 里旧行 + bundles 数组去重）→ `pnpm install` → 手删 node_modules 孤儿 junction |
| 按 `a` 全收全开没反应（gh/gitee 1.3.0/1.0.1 及更早） | 折叠方向写反：全折叠时调 collapseAll（零变化） | 升级 gh≥1.3.1 / gitee≥1.0.2；自研面板用 React state 存折叠（ref 不触发重渲染） |
| 面板出数据但环境变量明明设了 | 用户级环境变量只有**新进程**才带得上 | 设完重启 dsh-tui（终端里 `setx` 后当前窗口也不生效） |
| GitLab 面板空转（引导态） | instanceUrl 没配，或 glab 没登录对应实例 | Step 2 GitLab 小节；`glab auth status` 验证 |

## 面板自己的版本迭代（发版套路）

四个面板仓库均为 tag 驱动 CI 发布（GitHub Actions：push `v*` tag → build → check-manifest → `npm publish --provenance`）：

```bash
# 1. 改代码；2. 两个文件一起 bump（package.json + dsh-plugin.json）
git add -A && git commit -m "fix: ..."
git tag vX.Y.Z && git push origin vX.Y.Z   # tag 必须等于 v+package.json 版本
# 3. 盯 CI：gh run watch <run-id> --exit-status
# 4. 本机升级：dsh plugin --profile dsh-tui add <包名>@<新版本>
```

仓库：[dsh-tui-gh-panel](https://github.com/SHYXIN/dsh-tui-gh-panel) · [dsh-tui-gitlab-panel](https://github.com/SHYXIN/dsh-tui-gitlab-panel) · [dsh-tui-gitee-panel](https://github.com/SHYXIN/dsh-tui-gitee-panel) · [dsh-tui-cnb-panel](https://github.com/SHYXIN/dsh-tui-cnb-panel)（cnb-panel 无独立发版验证，其余三仓 2026-11-30 全绿实证）

## 来源

- 实测环境（2026-11 面板实测时）：Windows 11 / dsh 0.2.2-rc.5 / @deepseek-harness-tui/dsh-tui 0.20.2 / node 24.9.0 / 公司 GitLab 15.2.5；当前目标版本线（2026-12-29）：dsh 0.3.0-rc.5 + dsh-tui 0.21.4，面板未在新线上重测
- 各面板 DESIGN.md（骨架来源 dsh-tui-gh-panel，三面板复用其准入模型与交互语义）
- DSH 本体与 TUI 安装：[`/set-dsh-tui`](../set-dsh-tui/SKILL.md)

## 官方 skill 检查

未查到上游官方 skill（面板仓库只提供 dsh-tui 插件）；本技能不安装额外 skill。
