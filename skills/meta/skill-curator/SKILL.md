---
name: skill-curator
description: 维护本技能市场的 plugin.json / 分类导航 README 与磁盘上 skills/ 目录三者一致。注册新 skill、移除旧 skill、新增或迁移分类。改动文件后自动 git commit（git push 由用户手动触发）。新建/改动 set-*/setup-* 时按门禁检查工具官方 skill（有则装/同步并验证，无则写明）。要注册/移除/同步 skill 时手动调用（/skill-curator）。
disable-model-invocation: true
---

# Skill Curator

维护这个技能市场的**三处真相源（three sources of truth）** 永远一致：

1. **磁盘上的 `skills/<category>/<skill-name>/`** — 技能的实体（SKILL.md + scripts/references）
2. **`.claude-plugin/plugin.json`** — 唯一的技能注册清单
3. **`README.md`** — 只维护顶层**分类导航**（9 类目录链接 + 一句话用途）

根 README **不再逐技能登记**：不写技能清单、不维护目录树、不抄 frontmatter description。技能清单以磁盘目录和 `plugin.json` 为准。`skills/setup/README.md` 是 `set-*` / `setup-*` 的编写参考，不是技能清单，curator 不改它。

**核心概念 — curate（策展）**：策展人的职责不是创作作品，而是确保每件作品被**正确登记、归类、上架 / 下架**。本 skill 不动 SKILL.md 内容本身（那是作者 / 其他 skill 的事），只管**登记 + 归类 + 上架**。

---

## 两处同步点

### plugin.json（注册清单）

`.claude-plugin/plugin.json` → `skills[]` 数组。每个条目是相对路径字符串：`"./skills/<category>/<skill-name>"`。

- **新增 skill**：追加一行。
- **移除 skill**：删除对应行。
- **迁移 category**：改路径字符串（先 `git mv` 目录、再改注册）。

`GREEN:` `jq -r '.skills[]' .claude-plugin/plugin.json` 的每一行都对应磁盘上一个真实存在的 `skills/<path>/SKILL.md`，没有缺失、没有悬空。

### README.md（只维护分类导航）

`## 分类导航` 下每类一行：`- [<category>](./skills/<category>/) — <一句话用途>`。

- **新增 / 删除 / 重命名顶层分类**时才改这一行（以及目录 / 导航链接）。
- **增删单个技能不动根 README**；也不在 README 写技能列表或目录树。
- 分类文档（如 `skills/personal/README.md`）与编写参考（`skills/setup/README.md`）由各自 owner 维护。

`GREEN:` README 的 `## 分类导航` 与 `skills/` 下的顶层目录集合一致；根 README 中没有逐技能 bullet 或目录树。

---

## Step 1 — 探测现状（drift detection）

先把三处真相当前状态读出来：

```bash
# A. 磁盘上的技能清单（含目录名）
find skills -name SKILL.md | sort | while read f; do
  dir=$(dirname "$f"); name=$(basename "$dir"); echo "$dir  name=$name"
done

# B. 已注册的清单
cat .claude-plugin/plugin.json | jq -r '.skills[]'

# C. README 分类导航
grep -oE '^\- \[[a-z0-9-]+\]\(\./skills/' README.md | sed -E 's/.*\[([^]]+)\].*/\1/'
```

对比三份清单，得到一份 **diff**：
- **在磁盘、不在 plugin.json** → 未注册的孤儿
- **在 plugin.json、不在磁盘** → 已删除但没清理的悬空注册
- **磁盘有的顶层分类、不在 README 分类导航** → 导航漏类
- **README 有类、磁盘无该目录** → 导航悬空
- **本次涉及新建 / 改动的 `set-*` / `setup-*`** → 额外过 Step 2.5 官方 skill 必查门

`GREEN:` diff 已算出，带着明确的增删改清单进 Step 2。

---

## Step 2 — 确认策展计划

把 diff 展示给用户，生成一份**策展计划**：待注册清单、待移除清单、待同步清单、分类导航改动（如有）。问一次"按这个走？还是要手动增删？"

`GREEN:` 用户确认了最终 plan。

---

## Step 2.5 — set-*/setup-* 官方 skill 必查门

注册或改动 `skills/setup/` 下的 `set-*` / `setup-*` 技能时，在改元数据 / commit 前先过本门禁（规则源头见 `find-capability` §4；编写细节见 `skills/setup/README.md`）：

- **有官方 skill**：SKILL.md 写明名称 / 来源 / 安装或同步命令 / 落点 / 验证方式；工具自带安装器优先（如 `officecli skills install`、`splice-skill`、`dws skill setup`），否则 `cn-skills` / `npx skills` / 从原仓库复制。多个专项写明默认装全量还是核心 / 按需、如何跳过。
- **无官方 skill**：SKILL.md 明确写「原仓库无官方 skill」，不得静默省略；第三方 skill 标明非官方。
- 不满足不发 commit：在策展报告里标红，先补 SKILL.md / 脚本再回到 Step 3/4。

`GREEN:` 涉及的 `set-*` / `setup-*` SKILL.md 里能 grep 到官方 skill 的安装 / 验证说明，或明确的「原仓库无官方 skill」。

---

## Step 3 —— 执行同步

按类型逐个处理：

### 3a. 注册新 skill（磁盘有、plugin.json 没有）

```bash
# 改 plugin.json —— 用 jq 追加，不要手写
tmp=$(mktemp)
jq --arg p "./skills/<category>/<new-skill>" '.skills += [$p]' .claude-plugin/plugin.json > "$tmp" && mv "$tmp" .claude-plugin/plugin.json
```

- 不逐技能改根 README；若新技能带来**全新的顶层分类**，再建目录并给 `## 分类导航` 补一行。
- 新 `set-*` / `setup-*` 先按 Step 2.5 过门禁。

`GREEN:` plugin.json 里新条目存在，对应 SKILL.md 也存在；分类导航与磁盘分类一致。

### 3b. 移除旧 skill（plugin.json 有、磁盘没有 或 用户要求下架）

```bash
tmp=$(mktemp)
jq --arg p "./skills/<category>/<old-skill>" '.skills = [.skills[] | select(. != $p)]' .claude-plugin/plugin.json > "$tmp" && mv "$tmp" .claude-plugin/plugin.json
```

若该分类已空且用户确认取消该分类：删目录并删 README 分类导航那一行。

`GREEN:` plugin.json 不再含该 skill；无悬空注册；分类导航无空类。

### 3c. 分类变更（迁移 / 新增 / 重命名顶层分类）

`git mv` 技能目录 → 批量改 `plugin.json` 里的路径 → 改 README `## 分类导航`；不要逐技能改 README。

`GREEN:` 磁盘、plugin.json、README 分类导航三处一致。

### 3d. 重同步漂移

- `plugin.json` 路径与磁盘不一致 → 以磁盘实际目录为准修正。
- README 分类导航与磁盘顶层分类不一致 → 改导航行。
- 不再做「用 SKILL.md frontmatter description 重写 README 技能条目」——根 README 不承载技能清单。

`GREEN:` 磁盘 = `plugin.json` = README 分类导航。

---

## Step 4 — Git commit

同步全部落盘后，做一个语义化 commit：

```bash
git add -A
git status --short   # 给用户看一眼暂存了什么

# 根据操作类型生成 commit msg
#   新增: feat: add <skill-name>
#   移除: chore: remove <skill-name>
#   登记/分类同步: chore: sync registry
#   分类重构: refactor(skills): ...
git commit -m "..."
```

`GREEN:` `git log -1 --oneline` 输出新 commit，`git status --short` 干净（除 commit 外无新增改动）。

**不要推送（push）。** push 是用户决定何时"上市"的动作。

---

## Step 5 — 本地体验（push 前的试用环）

commit 完成后，**先本地安装试用，满意再 push**。`cn-skills add` 支持本地路径源（官方源格式含
`./local/path`），不需要先推远端。

按本次 curate 涉及的技能，给用户输出定制好的命令（用户自己执行，curator 不代跑）：

```bash
# 仓库根 = 含 skills/ 目录的那层（本仓库即仓库根目录）
# 新增/修改 N 个技能时：每技能一条 add 命令（重复 --skill 后者覆盖前者，见坑 5）
cn-skills add <仓库根路径> --skill <skill-a> --copy --yes --global --agent codebuddy,claude-code,codex,workbuddy,opencode
cn-skills add <仓库根路径> --skill <skill-b> --copy --yes --global --agent codebuddy,claude-code,codex,workbuddy,opencode
```

要点：

- **`--copy` 是快照语义的硬要求**：cn-skills 默认 installMode 是 symlink；本地路径装快照副本
  必须带 `--copy`（各 agent 目录写独立文件、不依赖软链）。装的是快照副本，之后再改仓库文件
  **不会自动反映**——每轮迭代后都要重跑一次上面的 add 命令刷新
- 只装改动的技能（`--skill`），别全量重装一遍。注意：重复 `--skill` **后者覆盖前者**（见坑 5）——
  多技能逐条单跑，每条补齐 `--copy --yes --agent`
- **非交互参数是硬要求**：`--yes` + 显式 `--agent`（逗号分隔列表，需 `cn-skills-cli >= 0.1.16`），
  缺了会弹交互选择，在 agent 代跑（非 TTY）下什么都装不上。上面模板命令已带齐是安全的；
  若因故临时拼命令（如指定 `--skill` 单装），**必须同样补上这两个参数**
- 用户体验说"没问题" → 提示 `git push`（push 永远用户手动触发）
- 用户说有问题 → 回到对应技能修，重新走 Step 3/4/5

> 国外环境可等价改用 `npx skills@latest`，用法与坑见仓库根 `NPX-SKILLS.md`。

`GREEN:` 用户拿到了可直接复制执行的本地安装命令，且命令里的 `--skill` 列表与本次 curate
的改动集一致。

---

## Pitfalls

### 坑 1 —— 根 README 又写回技能清单 / 目录树

根 README 只保留分类导航；技能清单以磁盘 + `plugin.json` 为准。每次操作后 grep 验证：

```bash
grep -oE '^\- \[[a-z0-9-]+\]\(\./skills/' README.md
```

### 坑 2 —— plugin.json 手工编辑引入语法错

plugin.json 是 JSON，手滑少个逗号 / 引号就废。**始终用 jq 改**，不要直接改字符串。如果 jq 报错，立刻停下。

### 坑 3 —— 加了新分类却忘了改 README 分类导航

`skills/` 顶层目录与 README `## 分类导航` 要一一对应；新增 / 迁移 / 删除分类后两边都 grep 一次。

### 坑 4 —— commit msg 自动生成的偏差

commit msg 类型判断（feat / chore / sync）靠 diff 推断，如果同一轮混了增删改，用 `chore: sync registry` 兜底。用户读过 `git log` 可以后改。

### 坑 5 —— 多技能安装重复 `--skill` 后者覆盖前者

一条命令传两次 `--skill`（`--skill a --skill b`）只装最后一个，前者**静默丢弃**（cn-skills-cli
v0.1.22 实测：2026-11-30 装双技能只上了 1 个）。多技能**逐条单跑**，每条都带齐
`--copy --yes --agent`；或先单技能试装确认当前版本支持逗号列表（`--skill a,b`）再合并。

---

## Rollback

```bash
git log --oneline -5          # 重置最近一次 curator 同步
git reset HEAD~1 --mixed      # 取消 commit，改动保留在工作区
# 然后重度跑一次 curator 即可
```
