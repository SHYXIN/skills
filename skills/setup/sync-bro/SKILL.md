---
name: sync-bro
description: 同步并重建 Gitee 上的 bro 自洽 agent 版（theshyxin/bro 的 main），再把最新版装到本机各 agent。main 由 base（backnotprop/bro 的 main 镜像）加定制层生成：把与 pstack / dsh-tui 冲突的 bro / sharpen / recap 改名为 bro-bro / sharpen-bro / recap-bro 并同步改写 README、plugin.json、skills.sh.json 与 agents/openai.yaml。支持 --dry-run / --no-install / --agents / --repo-url。用户手动调用（/sync-bro）。
disable-model-invocation: true
---

# sync-bro

把 Gitee 的 `theshyxin/bro` 重建为**自洽的 agent 版并安装到本机**。用户说「同步 bro」「更新 bro（国内版）」「重建 bro agent 版」或手动调用 `/sync-bro` 时执行。

## 背景（Gitee 分支分工）

| 分支 | 内容 | 谁维护 |
| --- | --- | --- |
| `base` | `backnotprop/bro` `main` 的原样镜像 | GitHub Action `sync-bro.yml` 每周自动强推 |
| `main` | **自洽 agent 版** = `base` + 定制层 | 本技能重建并强推 |

定制层做两件事（脚本里逐条断言，上游改文案导致锚点丢失会直接报错而不是静默跳过）：

1. 三个冲突技能改名：`skills/bro` → `skills/bro-bro`、`skills/sharpen` → `skills/sharpen-bro`、`skills/recap` → `skills/recap-bro`（目录与 frontmatter `name` 都改）；同步改 `agents/openai.yaml` 的 `display_name` / `default_prompt`、README 技能列表、`.claude-plugin/plugin.json` 路径、`skills.sh.json` 分组；三个技能里的 `/bro` / `$bro` 等命令写法也一并改成新名。
2. 新增 `AGENT-EDITION.md` 并在 README 的 `## Skills` 前注入「Agent edition」说明；`main` 永远由 `base` 重建，不手工改。

## 前置

- `git`、`python`（或 `python3`）、`cn-skills`（本机安装用；没有就加 `--no-install`）
- 能 push 到 `git@gitee.com:theshyxin/bro.git` 的凭据（本机 SSH 已配置；可用 `BRO_GITEE_URL` / `--repo-url` 覆盖）
- 仓库里有 `SKILL.md` 同级的 `scripts/sync_bro.py`

## 步骤

在 skill 目录执行（把 `<skill-dir>` 换成实际路径）：

```bash
# 1) 先 dry-run（Gitee 仓库还没建时可直接拿上游 GitHub main 当 base 验证定制层）
python <skill-dir>/scripts/sync_bro.py --dry-run --base-url https://github.com/backnotprop/bro.git --base-ref main

# 2) Gitee 仓库建好后的正式同步：拉 Gitee base（缺则从上游 GitHub main 种 base）、推 main、装本机
python <skill-dir>/scripts/sync_bro.py

# 3) 只推 Gitee、不装本机
python <skill-dir>/scripts/sync_bro.py --no-install

# 4) 自定义本机安装的 agent 列表（默认：codebuddy,claude-code,codex,workbuddy,opencode,dsh）
python <skill-dir>/scripts/sync_bro.py --agents "codebuddy,claude-code,codex"
```

Windows 下 `python` 即可；Git Bash / macOS / Linux 用 `python3`。其他环境变量：`BRO_GITEE_URL`、`BRO_INSTALL_URL`、`BRO_AGENTS`。

脚本行为：

- 临时目录里 `git init`，拉 `origin/base`；若 `base` 不存在，从 `https://github.com/backnotprop/bro.git` 的 `main` 种 `base`；
- 从 `base` 建新 `main`，应用定制层、自检失败即中止且不推送；
- 新树与远端 `main` 完全一致时跳过推送；否则 `git push --force origin HEAD:refs/heads/main`；
- 推成功后若未加 `--no-install`，执行：
  `cn-skills add https://gitee.com/theshyxin/bro --copy --yes --global --agent <agents>`。

`GREEN:`

- `--dry-run` 输出 `dry-run: verified overlay` 且退出码 0；
- 正式运行尾部打印 `pushed agent edition to Gitee main`（或 `skip push`）和 `local install finished`；
- Gitee `main` 上 `skills/bro-bro/SKILL.md`、`skills/sharpen-bro/SKILL.md`、`skills/recap-bro/SKILL.md` 存在，`skills/bro`、`skills/sharpen`、`skills/recap` 不存在；
- 本机 `~/.agents/skills/bro-bro`、`sharpen-bro`、`recap-bro` 已更新；pstack 的 `bro`/`sharpen` 与 dsh-tui 内置 `/recap` 未被覆盖。

## 排障

| 症状 | 原因与处理 |
| --- | --- |
| `overlay anchor not found in upstream base: ...` | 上游改了定制层依赖的文案（README 技能列表、`## Skills` 标题、plugin.json / skills.sh.json 结构、openai.yaml 字段）。对照 Gitee `base` 更新 `sync_bro.py` 里的对应片段后重跑；不要跳过自检 |
| `overlay verification failed: ... still matches ...` | 上游新增了旧技能名的路径/命令引用但脚本没覆盖。看报错里的文件与模式，补进脚本再跑 |
| `cannot fetch base ...` / `remote base branch is missing` | Gitee 仓库 `theshyxin/bro` 还没创建或还没镜像 `base`。在 Gitee 建空仓库后重跑（脚本会从上游 `main` 自动种 `base`），或在 Actions 手动触发 `Sync bro to Gitee` |
| `Gitee default branch is not main` / 装出来是旧名 `bro`/`sharpen`/`recap` | 新仓库首次 push 时先推了 `base`，Gitee 默认分支被设成了 `base`；`cn-skills add` 默认克隆默认分支，于是装成上游未改名版。到 Gitee 仓库设置把默认分支改成 `main`（或 API `PATCH /repos/{owner}/{repo}` 带 `default_branch=main`）后重跑 `/sync-bro` |
| `git push` 要求认证或 403 | 本机没有 Gitee 推送凭据；确认 SSH 能访问 `git@gitee.com:theshyxin/bro.git`，或用 `BRO_GITEE_URL` / `--repo-url` 指向有权限的 URL |
| `cn-skills not found` 或安装失败 | 装 `cn-skills-cli` 后重跑，或先 `--no-install`；已推送过的 `main` 重跑会跳过推送只做安装 |

## 完成后

告诉用户：Gitee `theshyxin/bro` 的 `main` 已是自洽 agent 版（`bro-bro` / `sharpen-bro` / `recap-bro` 内置），本机已同步；之后每周 GHA 只更新 `base`，要跟上游更新时再跑一次 `/sync-bro`。日常使用直接在 agent 里用 `/bro-bro`、`/readback`、`/sharpen-bro`、`/recap-bro` 等。
