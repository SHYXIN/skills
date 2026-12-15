# dsh-tui 改动交接单（Handoff）

> 维护方式：同一台机器只保留这一份，**每次改动更新它**，不要新建第二份。
> 文件名与位置：`%USERPROFILE%\dsh-tui-change-handoff.md`（放仓库外，源码坏了它还在）。
> 读它的人可能是冷启动的 agent：它不知道前因，只照字面执行。所以每步都要有可打印的判据。

---

## 1. 基线（写这份时实测）

| 项 | 值 |
| --- | --- |
| 时间 | `<yyyy-MM-dd HH:mm>` |
| 宿主 `dsh --version` | `<填实测>` |
| 全局瘦壳版本 | `<填实测>` |
| 运行时副本版本 | `<填实测>` |
| `lib` 文件数 | `<填实测>` |
| `nested lib` | `<True/False>` |
| `bin match`（相对源码） | `<True/False>` |
| `dsh-tui row` | `<True/False>` |
| 源码路径 | `<源码克隆绝对路径>` |
| 源码分支 / sha | `<分支> @ <sha>` |

自检命令（把输出贴到下一节）：

```powershell
powershell -NoProfile -File <技能目录>\assets\check-dst.ps1 -Repo <源码克隆绝对路径>
```

<粘贴自检输出>

---

## 2. 这次改了什么

- 意图：`<一句话：为什么改>`
- 涉及 commit：`<sha 列表>`
- 改动文件：

```
<路径>  <一句话说明>
```

- 是否已进运行时副本：`<是/否>`；进的方式：`<整包覆盖 / 只覆盖 lib（❌禁止）/ 未动>`

---

## 3. 验证跑到哪

| 命令 | 结果 | 备注 |
| --- | --- | --- |
| `npx tsc -p tsconfig.json` | `<exit 0 / 报错>` | |
| `<聚焦回归脚本>` | `<ALL PASS / N FAILED>` | |
| `pnpm verify:build` | `<通过数/总数>` | 动了共享面才跑 |
| `dsh-tui doctor` | `<全绿 / 哪项红>` | 动了包或瘦壳才跑 |
| `dsh --profile dsh-tui --dump-config` | `<exit 0 / 报错>` | 动了包内 patch 或入口才跑 |

**没跑什么（必须写，不许留空）**：

- `<例如：未在真实终端做 inline / fullscreen 手演>`
- `<例如：未在 Claude / Codex 后端上端到端跑>`
- `<例如：本地 13 个门禁红，未逐个对照父提交（已知环境敏感）>`

结论：`<可以交付 / 有条件交付（列条件）/ 不具备交付条件>`

---

## 4. 怎么退回去（三选一，写清具体值）

- 备份目录：`%USERPROFILE%\.dsh\backups\dst-<时间戳>`
- 或 git：`<分支> @ <sha>`（回退方式：`git revert <sha>` 或 `git switch <sha>`）
- 或回官方版：`npm i -g @deepseek-harness-tui/dsh-tui@<版本>` + 关窗口后把运行时副本改名让启动器重自举

回退后必须复验：`dsh-tui doctor` 全绿、`--dump-config` exit 0、自检脚本输出与 §1 一致。

---

## 5. 判层与还原（每次沿用，不重写）

### 拓扑

| 层 | 定位方式 | 说明 |
| --- | --- | --- |
| DSH 本体 | `dsh`（PATH 解析） | 宿主 |
| 全局瘦壳 | `(Join-Path (npm root -g) '@deepseek-harness-tui\dsh-tui')` | 只自举/对齐，然后委托 |
| **运行时副本** | `%USERPROFILE%\.dsh\profiles\dsh-tui\node_modules\@deepseek-harness-tui\dsh-tui` | **真正在跑的代码** |
| 源码 | `<源码克隆>` | 唯一真源 |

### 分流表

| 现象 | 判层 | 走哪 |
| --- | --- | --- |
| `dsh --version` 失败 | DSH 本体 | 回官方版兜底 |
| `dsh-tui` 命令缺失 / 版本不一致 | 全局瘦壳 | 用源码 `bin/dsh-tui.js` 覆盖，或 `npm i -g` |
| `nested lib: True` | 拷贝套了嵌套 | 删嵌套 + 复验文件数 |
| `dsh-tui row: False` 或报 `no dsh-tui row` | 混合包 | 整包覆盖（§6） |
| 全绿但某功能坏 | 单条改动 | `git revert <sha>` + `pnpm compile` + 整包覆盖 |

### 备份可用性判据

只有「完整 `lib/`」或「完整包」的备份能当回滚点：比对那份备份里 `package.json` 的 `main` 与当前构建是否一致，不一致就不是同一个包形态。

---

## 6. 整包覆盖（唯一允许的交付方式）

```powershell
$pkg = Join-Path $env:USERPROFILE '.dsh\profiles\dsh-tui\node_modules\@deepseek-harness-tui\dsh-tui'
$repo = '<源码克隆绝对路径>'
foreach ($d in 'lib','bin','cli','assets','locale','presets','tui-profile','guide') {
  New-Item -ItemType Directory -Force -Path (Join-Path $pkg $d) | Out-Null
  Copy-Item (Join-Path $repo "$d\*") (Join-Path $pkg $d) -Recurse -Force
}
foreach ($f in 'package.json','cordis.patch.yml','cordis.yml') { Copy-Item (Join-Path $repo $f) (Join-Path $pkg $f) -Force }
```

`vendor/` 保持原样。不要走包管理器的安装/自举通道（那装的是官方发行包）。

---

## 7. 坑（照抄，别创新）

1. 只覆盖 `lib/` = 混合包 = 起不来（报 `no dsh-tui row`）。
2. 进程占用会拒绝改名/删除 → 先关窗口，或 `Copy-Item -Force` 原地覆盖。
3. `Copy-Item` 到已存在目录会套嵌套 → 用 `"$src\*"` 形式。
4. `Set-Content` 写出 CRLF → 用 `[IO.File]::WriteAllText` + `UTF8Encoding($false)`。
5. `DSH_TUI_DEBUG=1` 在 TUI 里会把调试行糊满屏幕 → 交互式别用。
6. 不动 profile 级 `cordis.patch.yml`（用户自定义：模型路由/插件 patch）。

---

## 8. 交接话术

```
任务：dsh-tui 改动的收口核验 / 排障。先读 <本文件路径> 全文。
顺序：跑 §1 的自检命令 → 按 §5 分流表定位 → 按 §4 回退 → 按 §3 的三条判据验收。
硬约束：
- 只碰 %USERPROFILE%\.dsh\profiles\dsh-tui\node_modules\@deepseek-harness-tui\dsh-tui
- 不改 profile 级 cordis.patch.yml
- 整包覆盖，不许只覆盖 lib/；vendor/ 保持原样
- 不在 fork 上走包管理器的安装/自举通道
- 每步前备份到 %USERPROFILE%\.dsh\backups\dst-<时间戳>
- 改名/删除失败改用 Copy-Item -Force，不要硬删
最后报告：doctor 输出、--dump-config 退出码、自检脚本输出。
```
