# pstack

pstack 相关的发布与同步技能；pstack 本体（60 个技能）不再以手工副本形式放进本仓库，而是由 Gitee 的 [`theshyxin/pstack`](https://gitee.com/theshyxin/pstack) 承载自洽的 agent 版。

## 为什么不在本仓库放副本

pstack 与 `mattpocock/skills` 只有两个同名技能：`tdd` 和 `teach`。以前这里放了两份改名副本（`tdd-pstack` / `teach-pstack`）手工跟上游同步，容易过时且只覆盖这两个技能。

现在改为在 Gitee 仓 `theshyxin/pstack` 的 `main` 上统一生成**自洽 agent 版**：

- `tdd` / `teach` 改名为 `tdd-pstack` / `teach-pstack`，pstack 内部所有引用（路由表、相对链接、playbook、docs）同步改写，不再指到 matt 版；
- 默认 harness 从 Cursor 改为通用 agent（`~/.agents/pstack-models.md`、`~/.agents/skills/`），Cursor 仍保留为可选项；
- 其余 58 个技能保持上游原名；matt 版的 `tdd` / `teach` 不再被覆盖。

分支分工：Gitee `upstream` / `base` 由 GitHub Action 自动镜像 `backnotprop/pstack` 原始分支；`main` 由本目录的 `sync-pstack` 技能从 `base` 重建并强推。

## 本目录技能

- **sync-pstack** — 重建 Gitee `main` 自洽版并同步到本机 agent 目录。手动调用 `/sync-pstack`，详见 [sync-pstack/SKILL.md](./sync-pstack/SKILL.md)。

## 维护约定

- 改定制层只改 `sync-pstack/scripts/sync_pstack.py`（及 SKILL.md 里的锚点说明），然后重跑 `/sync-pstack`；不要手改 Gitee `main`。
- 上游改动导致脚本锚点失配时，脚本会报错而不是静默跳过；按报错更新对应 `*_OLD` 片段。
