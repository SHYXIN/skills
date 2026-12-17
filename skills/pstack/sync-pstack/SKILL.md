---
name: sync-pstack
description: 同步并重建 Gitee 上的 pstack 自洽 agent 版（theshyxin/pstack 的 main），再把最新版装到本机各 agent。main 由 base（backnotprop/pstack 的 harness 中立镜像）加定制层生成：把与 matt 冲突的 tdd/teach 改名为 tdd-pstack/teach-pstack 并重写 pstack 内部全部引用，默认 harness 从 Cursor 改为通用 agent（~/.agents/）。支持 --dry-run / --no-install / --agents。用户手动调用（/sync-pstack）。
disable-model-invocation: true
---

# sync-pstack

把 Gitee 的 `theshyxin/pstack` 重建为**自洽的 agent 版并安装到本机**。用户说「同步 pstack」「更新 pstack（国内版）」「重建 pstack agent 版」或手动调用 `/sync-pstack` 时执行。

## 背景（Gitee 分支分工）

| 分支 | 内容 | 谁维护 |
| --- | --- | --- |
| `upstream` | `cursor/plugins/pstack` 原始快照（经 `backnotprop/pstack` `upstream`） | GitHub Action `sync-pstack.yml` 每周自动强推 |
| `base` | `backnotprop/pstack` `main` 的 harness 中立镜像（原样） | 同一个 GHA 自动强推 |
| `main` | **自洽 agent 版** = `base` + 定制层 | 本技能重建并强推 |

定制层做三件事（脚本里逐条断言，上游改文案导致锚点丢失会直接报错而不是静默跳过）：

1. `skills/tdd` → `skills/tdd-pstack`，`skills/teach` → `skills/teach-pstack`（目录与 frontmatter `name` 都改）；
   同时重写 pstack 内所有引用：`/tdd`、`/teach` 命令、`skills/...` 相对链接、表格、`poteto-help`、`bug-fix` playbook、docs、automations 等，避免指到 matt 的同名技能。
2. 默认 harness 从 Cursor 改为通用 agent：`setup-pstack` 默认写 `~/.agents/pstack-models.md`；`agents/poteto-agent.md` 默认查 `~/.agents/skills/poteto-mode/SKILL.md`；`poteto-mode` 的 Harness 节把 `.agents/` 放默认。Cursor 仍保留为可选兼容项。
3. 新增 `AGENT-EDITION.md` 并在 README 镜像说明区注入「Agent edition」指引；`main` 永远由 `base` 重建，不手工改。

## 前置

- `git`、`python`（或 `python3`）、`cn-skills`（本机安装用；没有就加 `--no-install`）
- 能 push 到 `https://gitee.com/theshyxin/pstack.git` 的凭据（本机已配置的 git credential 或 `PSTACK_GITEE_URL` / `--repo-url` 覆盖）
- 仓库里有 `SKILL.md` 同级的 `scripts/sync_pstack.py`

## 步骤

在 skill 目录执行（把 `<skill-dir>` 换成实际路径）：

```bash
# 1) 先 dry-run：拉 Gitee base、应用定制层、校验引用改写和默认路径，不推送、不安装
python <skill-dir>/scripts/sync_pstack.py --dry-run

# 2) 确认无误后正式同步：推送 Gitee main + 安装到本机各 agent
python <skill-dir>/scripts/sync_pstack.py

# 3) 只推 Gitee、不装本机
python <skill-dir>/scripts/sync_pstack.py --no-install

# 自定义本机安装的 agent 列表（默认：codebuddy,claude-code,codex,workbuddy,opencode,dsh）
python <skill-dir>/scripts/sync_pstack.py --agents "codebuddy,claude-code,codex"
```

Windows 下 `python` 即可；Git Bash / macOS / Linux 用 `python3`。其他环境变量：`PSTACK_GITEE_URL`、`PSTACK_AGENTS`。

脚本行为：

- 临时目录里 `git init`，拉 `origin/main`、`origin/base`、`origin/upstream`；
- 若 `base` 不存在但 `main` 还是原始镜像，会先把当前 `main` 种为 `base`（只读不丢历史）；
- 从 `origin/base` 建新 `main`，应用定制层、自检失败即中止且不推送；
- 新树与远端 `main` 完全一致时跳过推送；否则 `git push --force origin HEAD:refs/heads/main`；
- 推成功后若未加 `--no-install`，执行：
  `cn-skills add https://gitee.com/theshyxin/pstack --copy --yes --global --agent <agents>`。

`GREEN:`

- `--dry-run` 输出 `dry-run: verified overlay` 且退出码 0；
- 正式运行尾部打印 `pushed agent edition to Gitee main`（或 `skip push`）和 `local install finished`；
- Gitee `main` 上 `skills/tdd-pstack/SKILL.md`、`skills/teach-pstack/SKILL.md` 存在，`skills/tdd`、`skills/teach` 不存在；
- 本机 `~/.agents/skills/tdd-pstack`、`teach-pstack` 已更新，matt 版的 `~/.agents/skills/tdd`、`teach` 未被覆盖。

## 排障

| 症状 | 原因与处理 |
| --- | --- |
| `overlay anchor not found in upstream base` | 上游改了定制层依赖的文案（`setup-pstack` / `poteto-agent.md` / `poteto-mode` Harness 节）。对照 Gitee `base` 更新 `sync_pstack.py` 里对应的 `*_OLD` 片段后重跑；不要跳过脚本的自检 |
| `overlay verification failed: ... still matches ...` | 上游新增了 `tdd`/`teach` 引用但脚本没覆盖。看报错里的文件与模式，补进脚本的改写/排除规则再跑 |
| `remote base branch is missing but main is already the agent edition` | GHA 还没建 `base` 且 `main` 已被定制。在 actions 页手动触发 `Sync pstack to Gitee` 工作流建 `base`，或从 `backnotprop/pstack` `main` 恢复 `base` 后再跑 |
| `git push` 要求认证或 403 | 本机没有 Gitee 推送凭据；配置 git credential（或 `git remote` 用 SSH），也可用 `PSTACK_GITEE_URL` 指向有权限的 URL。不要用匿名 HTTPS 推 |
| `cn-skills not found` 或安装失败 | 装 `cn-skills-cli` 后重跑，或先 `--no-install`；已推送过的 `main` 重跑会跳过推送只做安装 |
| 本机 pstack 旧技能还在 | `cn-skills add` 只覆盖同名/新增，不清理历史目录；旧的 `how`/`why`/`unslop` 等继续由自洽版覆盖更新，matt 的 `tdd`/`teach` 不要删 |

## 完成后

告诉用户：Gitee `theshyxin/pstack` 的 `main` 已是自洽 agent 版（`tdd-pstack` / `teach-pstack` 内置，默认 `~/.agents/`），本机已同步；之后每周 GHA 只更新 `upstream` 和 `base`，要跟上游更新时再跑一次 `/sync-pstack`。日常使用仍是直接在 agent 里用 `/poteto-mode`、`/tdd-pstack`、`/teach-pstack` 等。
