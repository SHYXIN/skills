---
name: dst-change-handoff
description: "dsh-tui（含 dst / fork 版）改动的收口门与交接文档：每当可能弄坏这个包——覆盖运行时副本、换构建、升级依赖、改渲染/输入/渠道/设置、准备宣布完成——先写/更新一份自包含 MD（改了什么、验证跑到哪、哪些没验、怎么退回、判层自检脚本），另一个 agent 拿到这份 MD 就能冷启动排障或接手。自动触发：即将执行或刚执行完上述高风险动作、看到 no dsh-tui row / 混合包 / 版本错位、或用户说「改完了/收口/发布/升级 dsh-tui/fork」。装与升级的机械步骤在 /set-dsh-tui-fork。"
---

# dst-change-handoff（dsh-tui 改动的收口门 + 交接文档）

一份自包含 MD 同时服务两个时机：**改完收口**（证明没弄坏）与**坏了求救**（另一个 agent 冷启动读它执行）。技能不再分成「救火」与「收口」两个，MD 是唯一产物。

## 何时自动触发（硬判据，命中任一就触发）

**动作前**（还没动手，先建/更新 MD）：

- 要写 `%USERPROFILE%\.dsh\profiles\dsh-tui\node_modules\@deepseek-harness-tui\dsh-tui` 下任何文件；
- 要跑 `pnpm install` / `pnpm build` / `npm i -g` / `npm pack` / 覆盖整个 `lib/` 或整包；
- 要改 dsh-tui 源码里这几片：`src/ink/`、`src/components/PromptInput.tsx`、`src/components/Chat*`、`src/dsh-adapter/channel/`、`src/settings/`、`src/tuiDisplayPrefs.ts`、`bin/`、`cordis.patch.yml`；
- 要 merge/rebase 上游、cherry-pick 到 `fork-main`、或动依赖版本。

**动作后 / 症状出现时**：

- 看到 `the dsh-tui profile has no dsh-tui row`、`nested lib`、launcher 与 profile 版本不一致、改完没生效；
- 用户说「改完了」「收口」「发布」「升级」「dsh-tui 坏了」「让它别崩」。

**不该触发**（避免噪音）：只聊概念不问改动；只改其它仓库；只是 `/settings` 里切开关（那不算改包）；只是查询状态（那跑自检脚本就够了，不必写 MD）。

## 产物：一份 MD，落在仓库外

默认路径 `%USERPROFILE%\dsh-tui-change-handoff.md`（源码坏了它还在）。同一台机器只维护这一份：**每次改动更新它，不要新建第二份**。

模板见 `assets/handoff-template.md`。必须包含：

1. **基线**：写这份时 launcher / profile / lib 文件数 / 宿主 dsh 版本；
2. **这次改了什么**：文件清单 + 一句话意图 + 涉及的 commit；
3. **验证跑到哪**：跑了什么命令、结果、耗时；**没跑什么**（必须显式写，例如"未在真实终端手演 inline/fullscreen"）；
4. **怎么退回去**：备份路径 / git sha / `git revert` 目标，三选一写清；
5. **判层与还原**：拓扑、分流表、三条还原路径、坑表（来自模板，逐次沿用）；
6. **交接话术**：给下一个 agent 的可复制段落。

## Step 1 — 取证（只读，30 秒）

```powershell
powershell -NoProfile -File <本技能目录>\assets\check-dst.ps1 -Repo <源码克隆路径>
```

输出 `launcher / profile / profileDir / lib 文件数 / nested lib / bin match / dsh-tui row / user patch / doctor`。把这次输出原样贴进 MD 的「基线」节——下次坏了拿它 diff。

字段含义：

| 字段 | 健康值 | 异常时说明 |
| --- | --- | --- |
| `launcher` / `profile` | 两个版本相等 | 不等 = 双层错代 |
| `lib files` | 与源码构建一致 | 偏差大 = 混合包或漏拷 |
| `nested lib` | `False` | `True` = `Copy-Item` 套了嵌套 |
| `bin match` | `True`（需传 `-Repo`） | `False` = 包内 bin 与源码不同代 |
| `dsh-tui row` | `True` | `False` = 就是 `no dsh-tui row` 的成因 |
| `user patch` | `True` | 用户自定义存在；**永不动它** |

## Step 2 — 留还原点（改之前）

```powershell
$pkg = Join-Path $env:USERPROFILE '.dsh\profiles\dsh-tui\node_modules\@deepseek-harness-tui\dsh-tui'
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$bak = Join-Path $env:USERPROFILE ".dsh\backups\dst-$stamp"
New-Item -ItemType Directory -Force -Path $bak | Out-Null
foreach ($d in 'lib','bin','cli','assets','locale','presets','tui-profile','guide') {
  if (Test-Path (Join-Path $pkg $d)) { Copy-Item (Join-Path $pkg $d) (Join-Path $bak $d) -Recurse -Force }
}
foreach ($f in 'package.json','cordis.patch.yml','cordis.yml') { Copy-Item (Join-Path $pkg $f) (Join-Path $bak $f) -Force }
```

把 `$bak` 写进 MD。**只有「完整 `lib/`」或「完整包」的备份能当回滚点**；判据是那份备份里 `package.json` 的 `main` 与当前构建一致。

## Step 3 — 收口门（宣布完成前）

按改动面选验证（完整矩阵以仓库 `AGENTS.md` / `docs/contributing.md` 为准，这里只列常跑的）：

```powershell
pnpm compile                                   # 类型门 + 生成 lib/bundle（运行时读的是它）
node --import tsx/esm scripts/<相关聚焦回归>     # 改动面最近的回归
pnpm verify:build                              # 共享渲染 / 输入 / 渠道 / 设置类改动
dsh-tui doctor                                 # 动了包或瘦壳时
dsh --profile dsh-tui --dump-config            # 动了包内 patch / 入口时
```

**别用 `npx tsc` 代替 `pnpm compile`**：`tsc` 只更新 `lib/types`，而包的 `exports.import` 指向 `lib/bundle`；bundle 由 `scripts/bundle-runtime.mjs` 生成，只挂在 `pnpm compile` 的末尾。少了这一步，源码改了、测试过了、运行时却是旧代码。

三条判据全过才算完成：

1. `pnpm compile` exit 0（等价类型门 + bundle 生成）；
2. 改动面对应的聚焦回归 ALL PASS（把脚本名写进 MD）；
3. `dump-config` exit 0 且无 `no dsh-tui row`；动了包则再加 `doctor` 全绿，并**在新 bundle 里搜到自己的改动标记**。

**「模块能被 import」不算验证。** 未做的人工验证（真实终端 inline/fullscreen、窄宽度、真实后端）必须写进 MD 的「没跑什么」。

## Step 4 — 交付形态（改完之后）

若这次改动要落进运行时副本：**整包覆盖**，不要只覆盖 `lib/`。

```powershell
$pkg = Join-Path $env:USERPROFILE '.dsh\profiles\dsh-tui\node_modules\@deepseek-harness-tui\dsh-tui'
$repo = git rev-parse --show-toplevel
foreach ($d in 'lib','bin','cli','assets','locale','presets','tui-profile','guide') {
  New-Item -ItemType Directory -Force -Path (Join-Path $pkg $d) | Out-Null
  Copy-Item (Join-Path $repo "$d\*") (Join-Path $pkg $d) -Recurse -Force
}
foreach ($f in 'package.json','cordis.patch.yml','cordis.yml') { Copy-Item (Join-Path $repo $f) (Join-Path $pkg $f) -Force }
```

`vendor/` 保持原样（源码克隆里没有 `vendor/*/node_modules`）。不要在 fork 上走包管理器的安装/自举通道——那装的是官方发行包。

## Step 5 — 坏了怎么救（同一份 MD 就是手册）

按 MD 里的分流表走，由轻到重：

| 现象 | 走哪 |
| --- | --- |
| `dsh-tui row: False` / 报 `no dsh-tui row` | 整包覆盖（Step 4） |
| `nested lib: True` | 删嵌套 + 复验文件数 |
| `launcher` ≠ `profile` | 修全局瘦壳（`Copy-Item` 源码 `bin/dsh-tui.js`，或 `npm i -g` 回官方） |
| 全绿但某功能坏 | `git revert <sha>` + `pnpm compile` + 整包覆盖 |
| `dsh --version` 就失败 | 回官方版：`npm i -g @deepseek-harness-tui/dsh-tui@<版本>`，关窗口后把运行时副本改名让启动器重自举 |

改名被占用拒绝：先关窗口；仍失败用 `Copy-Item -Force` 原地覆盖，不要硬删。

## 坑速查表

| 症状 | 原因 | 解法 |
| --- | --- | --- |
| `no dsh-tui row` | 只覆盖了 `lib/`，包内 `bin`/`cordis.patch.yml` 还是旧的 | 整包覆盖 |
| **改完源码、运行时行为不变** | 包的 `exports.import` 指向 **`lib/bundle`**，而 `tsc` 只写 `lib/types`；bundle 由 `scripts/bundle-runtime.mjs` 生成，只在 `pnpm compile` 里被调用 | 跑 **`pnpm compile`**（不是 `npx tsc`）；覆盖后用 `Select-String -Path <pkg>\lib\bundle\* -Pattern '<新字符串>' -Recurse` 确认改动真进了 bundle |
| 改完没生效 | 运行时在 profile 副本，进程不热更新 | 关掉所有窗口重开 |
| `/settings` 看不到新设置项 | `lib/settings.json` 是生成物；或旧进程 | 整树覆盖 `lib/`；关旧窗口 |
| 包内多一层 `xxx\xxx` | `Copy-Item` 目标已存在 | 用 `"$src\*"` 形式，或删嵌套后复验文件数 |
| 覆盖后 `lib` 文件数比源码多 | 原地覆盖留下的旧 chunk（bundle 是内容哈希命名） | 先删 `lib` 再拷，或对齐文件数后清残留 |
| 打开 `DSH_TUI_DEBUG` 后界面糊满 | 该变量经 stderr 补丁把调试行写到真终端 | 交互式 TUI 不要用；用专用开关（如 `DSH_TUI_DEBUG_GHOST`） |
| 文本文件被改成 CRLF | `Set-Content` 默认 | 用 `[IO.File]::WriteAllText` + `UTF8Encoding($false)`，归一 `\n` |
| 删除/改名被拒 | 运行中进程占用 | 先关窗口；或原地覆盖 |

## 交接话术（贴进 MD 末尾）

```
任务：dsh-tui 改动的收口核验 / 排障。先读 <MD 路径> 全文。
顺序：跑 MD 里的自检脚本 → 按分流表定位 → 按「怎么退回去」执行 → 三条验收判据。
硬约束：
- 只碰 %USERPROFILE%\.dsh\profiles\dsh-tui\node_modules\@deepseek-harness-tui\dsh-tui
- 不改 profile 级 cordis.patch.yml（用户自定义：模型路由/插件 patch）
- 整包覆盖，不许只覆盖 lib/；vendor/ 保持原样
- 不在 fork 上走包管理器的安装/自举通道
- 每步前备份到 %USERPROFILE%\.dsh\backups\dst-<时间戳>
- 改名/删除失败改用 Copy-Item -Force，不要硬删
最后报告：doctor 输出、--dump-config 退出码、自检脚本输出。
```
