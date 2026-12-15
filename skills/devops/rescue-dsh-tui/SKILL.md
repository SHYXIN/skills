---
name: rescue-dsh-tui
description: "dsh-tui 改坏之后的冷启动救援：先判层（dsh 本体 / 全局瘦壳 / 运行时副本 / 只是某个功能），再用只读自检脚本取证据，然后按「备份回滚 → git 重建 → 回官方版」由轻到重还原，最后三类判据验收；附带可直接交给另一个 agent（Codex 等）执行的还原手册模板。装/升级/跟随上游/cutover 的机械步骤引用 /set-dsh-tui-fork，本技能只管「坏了怎么修」。用户手动调用（/rescue-dsh-tui）。dsh-tui 起不来、报 no dsh-tui row、改完没生效、想留还原点或换 agent 接手时用。"
disable-model-invocation: true
---

# Rescue dsh-tui（改坏了怎么救）

**触发场景**：动过 dsh-tui（换构建、覆盖文件、改配置、升级）之后它起不来、行为异常、或报 `the dsh-tui profile has no dsh-tui row`；也用于「改之前先留还原点」和「把现场交给另一个 agent 修」。

**不重叠**：装、升级、跟随上游、cutover 的机械步骤在 `/set-dsh-tui-fork`；本技能只做**判层、取证、还原、验收、交接**。故障路径与安装步骤冲突时以本技能为准，但不要把安装步骤抄进来。

## 拓扑（判层的依据）

| 层 | 定位方式 | 说明 |
| --- | --- | --- |
| DSH 本体 | `dsh`（由 PATH 解析，必要时 `Get-Command dsh`） | 宿主；坏了与本工具无关 |
| 全局瘦壳 | `(Join-Path (npm root -g) '@deepseek-harness-tui\dsh-tui')` | `dsh-tui` 命令；只自举/对齐，然后委托 |
| **运行时副本** | `%USERPROFILE%\.dsh\profiles\dsh-tui\node_modules\@deepseek-harness-tui\dsh-tui` | **真正在跑的代码** |
| 源码 | dsh-tui 的源码克隆（下文 `$repo`） | 唯一真源；HEAD 应为可用态 |

> 只覆盖运行时副本的 `lib/` 会拼出混合包：新 lib + 旧 `bin` + 旧包内 `cordis.patch.yml` → bundle patch 的 `dsh-tui` 行 apply 不上 → 报 `no dsh-tui row`。**这句话是「行没生效」，不是「配置缺行」**，`--dump-config` 有输出不能证明包是好的。

## Step 1 — 判层（先取证，别猜）

```powershell
powershell -NoProfile -File <本技能目录>\assets\check-dsh-tui.ps1 -Repo <源码克隆路径>
```

脚本只读，输出 `launcher / profile / profileDir / lib 文件数 / nested lib / bin 是否与源码一致 / dsh-tui 行 / 用户 patch / ghost log / doctor`。据表分流：

| 现象 | 判层 | 去哪 |
| --- | --- | --- |
| `dsh --version` 就失败 | DSH 本体 | Step 2 的 C |
| `dsh-tui` 命令不存在 / 版本对不上 | 全局瘦壳 | Step 4 |
| `nested lib = True` | 覆盖时套了嵌套 | Step 2 A 之后删嵌套 |
| `--dump-config` 报 `no dsh-tui row` | 混合包 | Step 2 B（整包重建） |
| 全绿但某功能异常 | 单条改动 | Step 3（git revert） |

## Step 2 — 还原（由轻到重）

先定一次源码位置，后面所有步骤都用它：

```powershell
$repo = git rev-parse --show-toplevel      # 在 dsh-tui 克隆里执行
# 或显式指定：$repo = '<源码克隆路径>'
```

### A. 用备份目录（秒级，首选）

备份在 `%USERPROFILE%\.dsh\backups\`。**只有「完整 `lib/`」或「完整包」的备份能当回滚点**；判据是比对那份备份里 `package.json` 的 `main` 与当前构建是否一致，不一致就不是同一个包形态，别拿来当还原源。

```powershell
$pkg = Join-Path $env:USERPROFILE '.dsh\profiles\dsh-tui\node_modules\@deepseek-harness-tui\dsh-tui'
$bak = Join-Path $env:USERPROFILE '.dsh\backups\<选定的备份>'
Remove-Item (Join-Path $pkg 'lib') -Recurse -Force
Copy-Item (Join-Path $bak 'lib') (Join-Path $pkg 'lib') -Recurse -Force
```

判据：`(Get-ChildItem (Join-Path $pkg 'lib') -Recurse -File).Count` 等于备份里的数量，且 `Test-Path (Join-Path $pkg 'lib\lib')` 为 `False`。

### B. 从 git 重建（备份不可用）

```powershell
Set-Location $repo
git status --short          # 有残留改动先 git stash
git switch <产品分支>
pnpm compile                # tsc + 生成 lib/
```

然后**整包**覆盖（不要只拷 `lib/`；`vendor/` 保持原样——源码克隆里没有 `vendor/*/node_modules`）：

```powershell
$pkg = Join-Path $env:USERPROFILE '.dsh\profiles\dsh-tui\node_modules\@deepseek-harness-tui\dsh-tui'
foreach ($d in 'lib','bin','cli','assets','locale','presets','tui-profile','guide') {
  New-Item -ItemType Directory -Force -Path (Join-Path $pkg $d) | Out-Null
  Copy-Item (Join-Path $repo "$d\*") (Join-Path $pkg $d) -Recurse -Force
}
foreach ($f in 'package.json','cordis.patch.yml','cordis.yml') { Copy-Item (Join-Path $repo $f) (Join-Path $pkg $f) -Force }
```

不要在 fork 上走包管理器的安装/自举通道：那条路装的是官方发行包，会把自研改动冲掉。

### C. 回官方版（保命，放弃自研改动）

```powershell
npm i -g @deepseek-harness-tui/dsh-tui@<官方版本>
```

再让启动器重新自举官方 profile：关掉所有 dsh-tui 窗口后，把运行时副本移走（或改名），下次 `dsh-tui` 会重新装一份官方 profile。

```powershell
$pkg = Join-Path $env:USERPROFILE '.dsh\profiles\dsh-tui\node_modules\@deepseek-harness-tui\dsh-tui'
Rename-Item $pkg "$pkg.broken-$(Get-Date -Format 'yyyyMMdd-HHmmss')"
```

改名被运行中进程拒绝：先关窗口；仍失败改用 `Copy-Item -Force` 原地覆盖，不要硬删。

## Step 3 — 只回滚一条改动（功能级）

```powershell
Set-Location $repo
git revert --no-edit <sha>   # 保留历史；比 reset --hard 安全
pnpm compile
```

然后按 Step 2 B 整包覆盖 + Step 5 验收。纯开关类问题先走 `/settings`，不要动代码。

## Step 4 — 只修全局瘦壳

```powershell
$g = Join-Path (npm root -g) '@deepseek-harness-tui\dsh-tui'
Copy-Item (Join-Path $repo 'bin\dsh-tui.js') (Join-Path $g 'bin\dsh-tui.js') -Force
dsh-tui version
```

兜底：`npm i -g @deepseek-harness-tui/dsh-tui@<官方版本>`（瘦壳自包含单文件，不会碰 profile）。

## Step 5 — 验收（三条全过才算完）

```powershell
dsh-tui doctor                       # 全 ✓，含 launcher ↔ profile: 已对齐
dsh --profile dsh-tui --dump-config  # exit 0，无 no dsh-tui row
powershell -NoProfile -File <本技能目录>\assets\check-dsh-tui.ps1 -Repo $repo
```

再加一条人工：**关掉所有旧窗口 → 在新窗口看行为**。模块能被 import 不算验证。

## Step 6 — 交给另一个 agent（冷启动交接）

本机还没有还原手册时，按 `assets/runbook-template.md` 生成一份，填好真实路径与基线，落到仓库**外面**的固定位置（例如 `%USERPROFILE%\dsh-tui-restore-runbook.md`），这样源码坏了它还在。

交接话术（复制给 Codex / 其它 agent）：

```
任务：把本机 dsh-tui 还原到可用状态。
先读 <runbook 路径>，严格按它执行：判层 → 还原 → 验收，每步打印成功判据。
硬约束：
- 只碰 %USERPROFILE%\.dsh\profiles\dsh-tui\node_modules\@deepseek-harness-tui\dsh-tui
- 不改 profile 级 cordis.patch.yml（那是用户自定义：模型路由/插件 patch）
- 整包覆盖，不许只覆盖 lib/；vendor/ 保持原样
- 不在 fork 上走包管理器的安装/自举通道
- 每步前备份到 %USERPROFILE%\.dsh\backups\restore-<时间戳>
- 改名/删除失败就改用 Copy-Item -Force，不要硬删
最后报告：doctor 输出、--dump-config 退出码、check 脚本结果。
```

## 坑速查表

| 症状 | 原因 | 解法 |
| --- | --- | --- |
| `no dsh-tui row` | 只覆盖了 `lib/`，包内 `bin`/`cordis.patch.yml` 还是旧的 | Step 2 B 整包覆盖 |
| 改完没生效 | 运行时在 profile 副本，进程不热更新 | 关掉所有窗口重开；确认改的是副本不是全局瘦壳 |
| `/settings` 看不到新设置项 | `lib/settings.json` 是生成物；或旧进程 | 整树覆盖 `lib/`；关旧窗口 |
| 包内多一层 `xxx\xxx` | `Copy-Item` 目标已存在 | 用 `"$src\*"` 形式，或删嵌套后复验文件数 |
| 打开 `DSH_TUI_DEBUG` 后界面糊满 | 该变量会经 stderr 补丁把调试行写到真终端 | 交互式 TUI 不要用；功能诊断用专用开关（如 `DSH_TUI_DEBUG_GHOST`） |
| 文本文件被改成 CRLF | `Set-Content` 默认 | 用 `[IO.File]::WriteAllText` + `UTF8Encoding($false)`，并归一 `\n` |
| 删除/改名被拒 | 运行中进程占用 | 先关窗口；或原地覆盖 |

## 预防（改之前做）

1. 动手前备份运行时副本到你读得懂的名字（`dsh-tui-<改动>-<时间戳>`）。
2. 一次只改一类东西；改完立刻跑 `check-dsh-tui.ps1` 留一份输出，出问题能对比。
3. 高危改动（整包替换、依赖升级）先写好 Step 6 的手册再动手。
