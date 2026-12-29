---
name: set-dsh-tui-fork
description: "dsh-tui hard fork（github.com/SHYXIN/dsh-TUI，MIT）的安装、更新、跟随上游与回滚：fork-main 产品线 = upstream main + 自研修复集；构建发布三步（pnpm build → npm pack → npm i -g tarball）；一条命令回滚官方版；真实 merge 跟随节奏；cutover 必须整包覆盖 profile 副本（只换 lib 会拼出混合包、启动报 no dsh-tui row）与版本闸注意。Use when 用户要在新机器装自己 fork 版的 dsh-tui、更新 fork 版、同步上游 main、回滚官方版、问 fork 与官方版怎么切换/共存，或报 fork 构建门禁本地红。官方版安装走 /set-dsh-tui；模型路由走 /set-dsh-models。"
---

# Set dsh-tui Fork（fork 版 TUI 安装与维护）

管 hard fork（`github.com/SHYXIN/dsh-TUI`，MIT）的构建、安装、更新、回滚、跟随上游。不管官方版安装（/set-dsh-tui）、模型路由（/set-dsh-models）、仓库内技能登记（/skill-curator）。

## 三层拓扑（分清谁在跑）

| 位置 | 角色 |
| --- | --- |
| 全局 npm 包的 `dsh-tui` bin | 启动器（瘦壳）：自举、版本对齐，执行委托给 profile 副本 |
| `~/.dsh/profiles/dsh-tui/node_modules/` 里的插件副本 | **真正在跑的运行时** |
| git 仓库的 `fork-main` 分支 | 产品线 = upstream main 最新 + 自研修复集 |

## 基线与修复集

- `fork-main` = upstream main 最新 tip + 自研修复（每个修复一个 cherry-pick commit，进 fork-main 即发布候选）。
- package.json version 保持与上游一致：fork 身份靠 git 提交区分，不靠版本号，也不自造版本号去碰版本闸。
- fork 的 GitHub main 即产品线（`git push origin fork-main:main` 发布）。保留 GitHub fork 关系，方便随时 compare 上游。

## 远端约定

| 远端 | 指向 | 用途 |
| --- | --- | --- |
| `origin` | `github.com/SHYXIN/dsh-TUI` | 我的 fork，产品线发布目标 |
| `upstream` | `github.com/ccch1mneyyy/dsh-TUI` | 上游，跟随 merge 的来源 |

fresh clone 自己的 fork 天然只有 `origin`，补一条 `upstream` 即可。老 clone 若仍是「`origin`=上游 / `fork`=我的」（早期从上游 clone 再加 fork 的形态），一次性改名，分支跟踪会跟着搬：

```bash
git remote rename origin upstream && git remote rename fork origin
```

## 跟哪条上游线（2026-12-29 核对）

- 上游 `main` 已到 **0.22.1** → 验证基线 **DSH 0.4.0-rc.1**。
- DSH Go 最新 2.3.3 的插件模板只声明 `engines.dsh <0.4.0-0`（`skills/dsh-go-plugin/template-package.json`），DSH Go 还没声明适配 0.4。**以 DSH Go 为主要宿主时，fork 跟到 `v0.21.4`**（验证基线 **DSH 0.3.0-rc.5**）。
- 等 DSH Go 放开 0.4 再跟 `v0.22.1`；不要默认 merge `upstream/main`。

## 安装（新机器 / 首次）

前提：git + Node ≥24.22.3（DSH 0.3.0-rc.5 起 engines 为 `^24.22.3 || >=26.13.1`，0.4.0-rc.1 相同）+ pnpm 11（仓库 packageManager 固定 `pnpm@11.21.0`）+ 已装 dsh（版本线见 /set-dsh-tui）。公司内网不通 GitHub 时：在能访问的机器上 `npm pack` 出 tarball 拷贝过去，直接跳到安装步。

```bash
git clone https://github.com/SHYXIN/dsh-TUI.git
cd dsh-TUI
git remote add upstream https://github.com/ccch1mneyyy/dsh-TUI.git   # fresh clone 只有 origin
git switch -c fork-main --track origin/main                          # 远端为 main，本地产品线分支自建
CI=true pnpm install --frozen-lockfile    # 无 TTY 报 purge 确认时需要 CI=true
pnpm build                                # 全部构建门禁
npm pack                                  # 产出 deepseek-harness-tui-dsh-tui-<版本>.tgz
npm i -g ./deepseek-harness-tui-dsh-tui-<版本>.tgz
```

## 更新（跟随上游）

```bash
git fetch upstream --tags && git checkout fork-main
git merge v0.21.4          # DSH Go 兼容线；真实 merge（fork-main 携带自有 delta，不是 ff）
# git merge upstream/main  # 最新 0.22.1 线（DSH 0.4.0-rc.1，等 DSH Go 放开 0.4 再用）
CI=true pnpm install --frozen-lockfile && pnpm build && npm pack
npm i -g ./<新 tarball>
git push origin fork-main:main          # 发布到 GitHub
git branch -f main upstream/main        # 本地 main（review 基线）顺手刷新
```

- `fork-main` 跟踪 `origin/main`（不是 upstream/main）——跟踪没对齐先补：`git branch fork-main --set-upstream-to=origin/main`
- 跟随频率：官方发版或有需要的上游改动时再跟，无需定期空跑；跟之前先看目标宿主声明的 DSH 上限（DSH Go 2.3.3 只声明 <0.4.0-0，所以当前停在 `v0.21.4`）。

## 回滚（一条命令回官方）

```bash
npm i -g @deepseek-harness-tui/dsh-tui@<官方版本>
```

回官方后 fork 的自研修复随之消失，恢复 fork 再走一遍「安装」即可。

## 坑速查表

| 症状 | 原因 | 解法 |
| --- | --- | --- |
| `npm i -g <本地路径>` 后全局树被卸光 | pnpm workspace 仓库不能直接 npm i -g 本地路径（npm 不认 pnpm 虚拟 store，会清掉原包依赖树） | 只走 `npm pack` → tarball 安装；被卸光先 `npm i -g @deepseek-harness-tui/dsh-tui@<官方版本>` 恢复，再走正确姿势 |
| 装了 fork 版但 TUI 行为没变 | 运行时加载的是 profile 副本，全局包只是启动器 | 见下「cutover」；或删掉 profile 副本重跑启动器自举 |
| `pnpm install` 报 purge 确认中止 | 无 TTY 交互 | 命令前加 `CI=true` |
| 本地门禁 3 个左右红（verify:contract / web-coexistence / terminal-images 等） | 本机 dsh 版本落后 main 契约线，环境敏感门禁不匹配 | 预期现象：修复相关的门禁（handoff-stdin 等）与 tsc 必须绿即可；fork CI 干净环境为准；或升级本机 dsh 后复跑 |
| 版本闸拦截插件加载 | 插件声明版本与 dsh 版本线不匹配 | fork 不自造版本号即可过闸；确需版本标记时先验证兼容清单 |
| 启动报 `the dsh-tui profile has no dsh-tui row` | cutover 只覆盖了 `lib/`：新 lib + 旧 `bin` + 旧包内 `cordis.patch.yml`；bundle patch 的 `dsh-tui` 行 apply 不上 | 整包覆盖（见 cutover）；`--dump-config` 里有行 ≠ 行生效 |
| 换完 `lib/` 后 `/settings` 里看不到新设置项 | `lib/settings.json` 是生成的清单，不是代码；旧进程也不会热更新 | 整树覆盖 `lib/`（含 `settings.json`），并关掉所有旧窗口重开 |
| 同步后包内多出一层嵌套目录（如 `guide\guide`） | `Copy-Item` 目标已存在时会套一层 | 用 `Copy-Item "$src\*" $dst -Recurse -Force`，或事后删除嵌套并复验文件数 |

## cutover（切运行时——整包覆盖，禁止只覆盖 lib/）

运行时在 profile 副本；全局装了 fork 不会自动换掉它（启动器按版本对齐，版本相同就跳过重装）。

**必须整包覆盖。** 新构建的 `package.json` 里 `main` 可能已从 `lib/types` 换成 `lib/bundle`；只覆盖 `lib/` 会拼出「新 lib + 旧 `bin/dsh-tui.js` + 旧包内 `cordis.patch.yml`」的混合包，bundle patch 里 `dsh-tui` 那一行 apply 不上，`host-entry` 兜底抛：

```
the dsh-tui profile has no dsh-tui row
```

这句话是「行没生效」，不是「配置里没这行」——`dsh --profile dsh-tui --dump-config` 里那行一直存在，所以别拿 `--dump-config` 有输出来证明包是好的。

要同步的条目（少一个都可能拼错代际）：

```text
bin/  lib/  cli/  assets/  locale/  presets/  tui-profile/  guide/  vendor/
cordis.patch.yml  cordis.yml  package.json
```

步骤：

1. **备份**现有包（至少 `bin/`、`lib/`、`package.json`、包内 `cordis.patch.yml`）。注意：**混合状态下的备份不是有效回滚点**——可靠回滚源是仓库 git（`git switch --detach <sha>` → `pnpm build` 重建）。
2. **关掉所有 dsh-tui 窗口**。仍被占用时 `Rename-Item`/删除会失败，改用 `Copy-Item -Force` 原地覆盖，不要先删目录。
3. `Copy-Item` 到已存在的目录会**套一层嵌套**（`Copy-Item guide $pkg\guide` → `$pkg\guide\guide`）。同步子目录用 `Copy-Item "$src\*" $dst -Recurse -Force`，或事后检查并删掉嵌套。
4. **不要碰** profile 级 `~/.dsh/profiles/dsh-tui/cordis.patch.yml`（用户自定义：模型路由、插件 patch）——它和包内那份是同名不同文件。

另一种路径（版本标记触发自举：`package.json` 加本地标记如 `0.21.4-fork.1` 让启动器重装 profile）属「不自造版本号」的唯一受控例外，需先确认版本闸对带后缀的版本号仍放行。

收工标准（三条全过才算完）：

```powershell
dsh-tui doctor                      # 全绿，且 launcher ↔ profile 已对齐
dsh --profile dsh-tui --dump-config # exit 0，无 no dsh-tui row
```

再加一条人工确认：**关掉全部旧窗口 → 在新窗口看行为**（如 stdin 修复后的外部编辑器输入、技能带图、设置里能看到新项）。「模块能被 import」不算验证。

## 官方 skill 检查

上游 `ccch1mneyyy/dsh-TUI` 与 `SHYXIN/dsh-TUI` 的 `.agents/skills/` 是仓库自身开发维护技能（audit/bug/pr/review 等），不是用户端使用 skill；本技能不安装它们。
