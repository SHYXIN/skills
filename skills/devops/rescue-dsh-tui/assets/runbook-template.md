# dsh-tui 还原手册（本机实例，交给别的 agent 执行）

> 用法：复制本模板 → 填掉 `<...>` 占位 → 落到仓库**外面**的固定路径（如 `%USERPROFILE%\dsh-tui-restore-runbook.md`），这样仓库坏了它还在。
> 读者是**冷启动的 agent**：它不知道前因后果，只能照字面执行。所以每步都要有可打印的成功判据。

## 0. 这台机器的三层拓扑

| 层 | 路径 | 基线值（写手册当天实测） |
| --- | --- | --- |
| DSH 本体 | `dsh` | `<写手册当天 dsh --version 的输出>` |
| 全局瘦壳 | `<npm root -g>\@deepseek-harness-tui\dsh-tui` | `<版本 / bin sha 前缀>` |
| **运行时副本** | `%USERPROFILE%\.dsh\profiles\dsh-tui\node_modules\@deepseek-harness-tui\dsh-tui` | `<版本 / lib 文件数>` |
| 源码仓库 | `<仓库路径>` | `<分支> @ <sha>` |

**铁律**：只覆盖 `lib/` 会拼出混合包 → 报 `the dsh-tui profile has no dsh-tui row`。必须整包。

## 1. 判层（先跑自检，别猜）

```powershell
powershell -NoProfile -File <技能目录>\assets\check-dsh-tui.ps1 -Repo <仓库路径>
```

| 现象 | 判层 | 章节 |
| --- | --- | --- |
| `dsh --version` 失败 | DSH 本体 | §4 C |
| `dsh-tui` 命令缺失 / 版本错位 | 全局瘦壳 | §3 |
| `nested lib = True` | 嵌套目录 | §2 A 后删嵌套 |
| `--dump-config` 报 `no dsh-tui row` | 混合包 | §2 B |
| 全绿但功能异常 | 单条改动 | §2 C |

## 2. 还原路径

### A. 备份目录（首选，秒级）

本机可用备份（只列「完整 `lib/` 或完整包」的；混合包备份禁止用）：

| 目录 | 内容 | 可用 |
| --- | --- | --- |
| `<backup-1>` | `<完整 lib/，N 文件>` | ✅ |
| `<backup-2>` | `<全局瘦壳 bin>` | ✅ 只回滚瘦壳 |
| `<backup-3>` | `<混合包>` | ❌ 事故现场 |

```powershell
$pkg = Join-Path $env:USERPROFILE '.dsh\profiles\dsh-tui\node_modules\@deepseek-harness-tui\dsh-tui'
$bak = Join-Path $env:USERPROFILE '.dsh\backups\<选定的备份>'
Remove-Item (Join-Path $pkg 'lib') -Recurse -Force
Copy-Item (Join-Path $bak 'lib') (Join-Path $pkg 'lib') -Recurse -Force
(Get-ChildItem (Join-Path $pkg 'lib') -Recurse -File).Count      # 判据：等于备份里的数量
Test-Path (Join-Path $pkg 'lib\lib')                              # 判据：False
```

### B. 从 git 重建

```powershell
cd <仓库路径>
git status --short          # 有残留先 stash
git switch <分支>
git log --oneline -1        # 记下还原目标 sha
pnpm compile                # 判据：exit 0
```

整包覆盖（`vendor/` 保持原样——仓库没有 `vendor/*/node_modules`）：

```powershell
$pkg = Join-Path $env:USERPROFILE '.dsh\profiles\dsh-tui\node_modules\@deepseek-harness-tui\dsh-tui'
$repo = '<仓库路径>'
foreach ($d in 'lib','bin','cli','assets','locale','presets','tui-profile','guide') {
  New-Item -ItemType Directory -Force -Path (Join-Path $pkg $d) | Out-Null
  Copy-Item (Join-Path $repo "$d\*") (Join-Path $pkg $d) -Recurse -Force
}
foreach ($f in 'package.json','cordis.patch.yml','cordis.yml') { Copy-Item (Join-Path $repo $f) (Join-Path $pkg $f) -Force }
```

### C. 回官方版（保命）

```powershell
npm i -g @deepseek-harness-tui/dsh-tui@<官方版本>
# 关掉所有 dsh-tui 窗口后，把坏掉的副本移走，让启动器重新自举官方 profile
```

## 3. 只修全局瘦壳

```powershell
$g = Join-Path (npm root -g) '@deepseek-harness-tui\dsh-tui'
Copy-Item (Join-Path '<仓库路径>' 'bin\dsh-tui.js') (Join-Path $g 'bin\dsh-tui.js') -Force
dsh-tui version
```

## 4. 验收（三条全过 + 一条人工）

```powershell
dsh-tui doctor                       # 全 ✓，launcher ↔ profile 已对齐
dsh --profile dsh-tui --dump-config  # exit 0，无 no dsh-tui row
powershell -NoProfile -File <技能目录>\assets\check-dsh-tui.ps1 -Repo <仓库路径>
```

人工：**关掉所有旧窗口 → 新窗口看行为**。「模块能被 import」不算验证。

## 5. 坑（照抄，别创新）

1. 只覆盖 `lib/` = 混合包 = 起不来。
2. 别用 `dsh plugin add` / 启动器自举装 fork（会拉官方包）。
3. 进程占用会拒绝改名/删除 → 先关窗口，或 `Copy-Item -Force` 原地覆盖。
4. `Copy-Item` 到已存在目录会套嵌套 → 用 `"$src\*"`，或事后删嵌套。
5. `Set-Content` 写出 CRLF → 用 `[IO.File]::WriteAllText` + `UTF8Encoding($false)`。
6. `DSH_TUI_DEBUG=1` 在 TUI 里会把调试行糊满屏幕 → 交互式别用。
7. 不动 profile 级 `cordis.patch.yml`（用户自定义：模型路由/插件 patch）。

## 6. 交接话术

```
任务：把本机 dsh-tui 还原到可用状态。
按本手册 §1 判层 → 对应章节还原 → §4 验收，每步打印成功判据。
硬约束：整包覆盖（不许只覆盖 lib）、vendor 保持原样、不动 profile 级配置、
不用 plugin add 自举、每步前备份到 %USERPROFILE%\.dsh\backups\restore-<时间戳>、
改名失败改 Copy-Item -Force。
最后报告：doctor 输出、--dump-config 退出码、check 脚本结果。
```
