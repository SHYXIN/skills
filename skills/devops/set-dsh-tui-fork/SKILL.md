---
name: set-dsh-tui-fork
description: "dsh-tui hard fork（github.com/SHYXIN/dsh-TUI，MIT）的安装、更新、跟随上游与回滚：fork-main 产品线 = upstream main + 自研修复集；构建发布三步（pnpm build → npm pack → npm i -g tarball）；一条命令回滚官方版；真实 merge 跟随节奏；cutover（运行时 profile 副本刷新）与版本闸注意。Use when 用户要在新机器装自己 fork 版的 dsh-tui、更新 fork 版、同步上游 main、回滚官方版、问 fork 与官方版怎么切换/共存，或报 fork 构建门禁本地红。官方版安装走 /set-dsh-tui；模型路由走 /set-dsh-models。"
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

## 安装（新机器 / 首次）

前提：git + Node ≥24 + pnpm 11 + 已装 dsh（版本线见 /set-dsh-tui）。公司内网不通 GitHub 时：在能访问的机器上 `npm pack` 出 tarball 拷贝过去，直接跳到安装步。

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
git fetch upstream && git checkout fork-main && git merge upstream/main   # 真实 merge（fork-main 携带自有 delta，不是 ff）
CI=true pnpm install --frozen-lockfile && pnpm build && npm pack
npm i -g ./<新 tarball>
git push origin fork-main:main          # 发布到 GitHub
git branch -f main upstream/main        # 本地 main（review 基线）顺手刷新
```

- `fork-main` 跟踪 `origin/main`（不是 upstream/main）——跟踪没对齐先补：`git branch fork-main --set-upstream-to=origin/main`
- 跟随频率：官方发版或有需要的上游改动时即可，无需定期空跑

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

## cutover（切运行时——需关全部 TUI 会话后再做）

运行时在 profile 副本；全局装了 fork 不会自动换掉它（启动器按版本对齐，版本相同就跳过重装）。两个候选路径，选一执行：

1. 版本标记触发自举：fork 的 package.json 加本地版本标记（如 `0.20.2-fork.1`），启动器检测到版本差重装 profile 副本——这是基线规则「不自造版本号」的唯一受控例外，且需先确认版本闸对带后缀的版本号仍放行。
2. 手动同步：把全局包构建产物（`lib/`）与 `package.json` 覆盖进 profile 副本对应文件（先备份原文件），再关全部 TUI 会话重开验证。

两条路径完成后验证：确认修复行为生效（如 stdin 修复后的外部编辑器输入、技能带图）再收工。
