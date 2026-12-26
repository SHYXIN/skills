# bro（Gitee 镜像与自洽版）

`backnotprop/bro` 是 [backnotprop](https://github.com/backnotprop) 的日常 QoL skill 合集（白话说清、对齐、复盘、状态板、独立评审等）。本仓库不手工放副本，而是在 Gitee [`theshyxin/bro`](https://gitee.com/theshyxin/bro) 维护镜像与自洽 agent 版。

## 分支分工

- `base`：`backnotprop/bro` `main` 的原样镜像，由 `.github/workflows/sync-bro.yml` 每周自动强推。
- `main`：自洽 agent 版，由 [`/sync-bro`](./SKILL.md) 从 `base` 重建并强推。

## 定制层

与 pstack / dsh-tui 冲突的三个技能改名（其余保持上游原名）：

- `bro` → `bro-bro`（pstack 已有 `bro`）
- `sharpen` → `sharpen-bro`（pstack 已有 `sharpen`）
- `recap` → `recap-bro`（dsh-tui 内置 `/recap`）

同步更新 frontmatter `name`、`agents/openai.yaml`、README 技能列表、`.claude-plugin/plugin.json` 与 `skills.sh.json`。详见 [`AGENT-EDITION.md`](https://gitee.com/theshyxin/bro/blob/main/AGENT-EDITION.md)（生成后存在于 Gitee `main`）。

## 安装

```bash
cn-skills add https://gitee.com/theshyxin/bro --copy --yes --global --agent codebuddy,claude-code,codex,workbuddy,opencode,dsh
```

## 维护约定

- 改定制层只改 `sync-bro/scripts/sync_bro.py`，然后重跑 `/sync-bro`；不要手改 Gitee `main`。
- 上游改动导致脚本锚点失配时，脚本会报错而不是静默跳过；按报错更新对应片段后重跑。
