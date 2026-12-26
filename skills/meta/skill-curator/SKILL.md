---
name: skill-curator
description: 维护本技能市场的 plugin.json / README 与磁盘上 skills/ 目录三者一致。注册新 skill、移除旧 skill、重同步漂移的元数据。改动文件后自动 git commit（git push 由用户手动触发）。新建/改动 set-*/setup-* 时按门禁检查工具官方 skill（有则装/同步并验证，无则写明）。要注册/移除/同步 skill 时手动调用（/skill-curator）。
disable-model-invocation: true
---

# Skill Curator

维护这个技能市场的 **三处真相源（three sources of truth）** 永远一致：

1. **磁盘上的 `skills/<category>/<skill-name>/`** — 技能的实体（SKILL.md + references/）
2. **`.claude-plugin/plugin.json`** — 市场的注册清单
3. **`README.md`** — 用户的技能目录（技能列表 + 目录树）
任一源头变动，另外两个必须跟着同步。本 skill 把这套同步自动化。

**核心概念 — curate（策展）**：你是一位技能策展人。策展人的职责不是创作作品，而是确保每件作品被**正确登记、归类、上架 / 下架**。本 skill 不动 SKILL.md 内容本身（那是作者 / 其他 skill 的事），只管**登记 + 归类 + 上架**。

---

## 两处 README 同步点

### plugin.json（注册清单）

`.claude-plugin/plugin.json` → `skills[]` 数组。每个条目是相对路径字符串：`"./skills/<category>/<skill-name>"`。

- **新增 skill**：追加一行。
- **移除 skill**：删除对应行。
- **迁移 category**：改路径字符串（先 `mkdir` 新 path、`mv` 文件夹、再改注册）。

`GREEN:` `cat .claude-plugin/plugin.json | jq -r '.skills[]'` 的每一行都对应磁盘上一个真实存在的 `skills/<path>/SKILL.md`，没有缺失、没有悬空。

### README.md（两处都要同步）

| 位置 | 同步什么 | 操作 |
|---|---|---|
| **技能列表区**（`## 技能列表` 下方各 `### 类别` | 标题行 `**skill-name** — 一句话描述`（描述从 SKILL.md frontmatter description 字段抄） | 增/删/改一条 |
| **目录树区**（`## 目录结构` 下方代码块） | `skill-name/ # 备注` 行 | 增/删一行 |

`GREEN:` README.md 里两处新 skill 的信息都齐全，缺任何一个都算 not-green。

---

## Step 1 — 探测现状（drift detection）

先把三处真相当前状态读出来：

```bash
# A. 磁盘上的技能清单（含 frontmatter 名）
find skills -name SKILL.md -maxdepth 3 | sort | while read f; do
  dir=$(dirname "$f")
  name=$(grep -m1 '^name:' "$f" | sed 's/name: *//')
  echo "$dir  name=$name"
done

# B. 已注册的清单
cat .claude-plugin/plugin.json | jq -r '.skills[]'

# C. README 里出现的 skill 名（快节奏扫描）
grep -oE '^\- \*\*[a-z-]+\*\*' README.md | sed 's/- \*\*//; s/\*\*//'
```

对比三份清单，得到一份 **diff**：
- **在磁盘、不在 plugin.json** → 未注册的孤儿
- **在 plugin.json、不在磁盘** → 已删除但没清理的悬空注册
- **在 plugin.json、不在 README** → 注册了但用户看不到
- **在 README、不在 plugin.json** → 文档里有但实际没登记

`GREEN:` diff 已算出，带着明确的增删改清单进 Step 2。

---

## Step 2 — 确认策展计划

把 diff 展示给用户，生成一份**策展计划**：待注册清单、待移除清单、待同步清单。问一次"按这个走？还是要手动增删？"

`GREEN:` 用户确认了最终 plan。

---

## Step 2.5 —— set-*/setup-* 官方 skill 必查门

注册或改动 `skills/setup/` 下的 `set-*` / `setup-*` 技能时，在改元数据/commit 前先过本门禁（规则源头见 `find-capability` §4）：

- **有官方 skill**：SKILL.md 写明名称/来源/安装或同步命令/落点/验证方式；工具自带安装器优先（如 `officecli skills install`、`splice-skill`、`dws skill setup`），否则 `cn-skills` / `npx skills` / 从原仓库复制。多个专项写明默认装全量还是核心/按需、如何跳过。
- **无官方 skill**：SKILL.md 明确写「原仓库无官方 skill」，不得静默省略；第三方 skill 标明非官方。
- 不满足不发 commit：在策展报告里标红，先补 SKILL.md / 脚本再回到 Step 3/4。

`GREEN:` 涉及的 `set-*` / `setup-*` SKILL.md 里能 grep 到官方 skill 的安装/验证说明，或明确的「原仓库无官方 skill」。

---

## Step 3 —— 执行同步

按类型逐个处理：

### 3a. 注册新 skill（磁盘有、plugin.json 没有）

```bash
# 1. 改 plugin.json —— 用 jq 追加，不要手写
tmp=$(mktemp)
jq --arg p "./skills/<category>/<new-skill>" '.skills += [$p]' .claude-plugin/plugin.json > "$tmp" && mv "$tmp" .claude-plugin/plugin.md

# 2. 改 README —— 两处同步
#    a) 技能列表区（描述从 SKILL.md frontmatter 取）
#    b) 目录树区
```

`GREEN:` plugin.json 里新条目存在，对应 SKILL.md 也存在；README 两处都改完。

### 3b. 移除旧 skill（plugin.json 有、磁盘没有 或 用户要求下架）

```bash
# 1. 改 plugin.json —— jq 过滤掉
tmp=$(mktemp)
jq --arg p "./skills/<category>/<old-skill>" '.skills = [.skills[] | select(. != $p)]' .claude-plugin/plugin.json > "$tmp" && mv "$tmp" .claude-plugin/plugin.json

# 2. 改 README —— 两处同步删除
```

`GREEN:` plugin.json 不再含该 skill；README 两处都不再含 SKILL.md frontmatter 里的 `name:`。

### 3c. 重同步漂移（status 还在但 README 描述过时）

用 SKILL.md frontmatter 的 `description` 字段作权威值，覆盖 README 技能列表区的描述行。

`GREEN:` README 每条描述 = 对应 SKILL.md frontmatter `description` 字段。

---

## Step 4 — Git commit

同步全部落盘后，做一个语义化 commit：

```bash
git add -A
git status --short   # 给用户看一眼暂存了什么

# 根据操作类型生成 commit msg
#   新增: feat: add <skill-name>
#   移除: chore: remove <skill-name>
#   同步: chore: sync registry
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

### 坑 1 —— README 两处同步漏改

最常见的"半同步"：改了 plugin.json + 技能列表，忘了改目录树。每次操作后**两处同时 grep** 验证：

```bash
grep -c "<skill-name>" .claude-plugin/plugin.json README.md    # 应都 > 0（注册状态一致）
```

### 坑 2 —— plugin.json 手工编辑引入语法错

plugin.json 是 JSON，手滑少个逗号 / 引号就废。**始终用 jq 改**，不要直接改字符串。如果 jq 报错，立刻停下。

### 坑 3 —— frontmatter description 提取失败

有些 SKILL.md 的 frontmatter 用的是 `description:` 单行、有的是多行。提取时遇到歧义，直接把原始 frontmatter 段展示给用户看，让用户确认哪句是描述。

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
