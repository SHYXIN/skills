# 镜像同步说明（Mirror）

主平台：**CNB**（`shy-xin/skills`）。

## 同步流向

```
CNB (shy-xin/skills)  ← 主平台
   └─ .cnb.yml 触发 → GitHub (SHYXIN/skills)  +  Gitee (theshyxin/skills)
```

- GitHub 上的 `mirror-to-gitee.yml` 保留作兜底（Gitee 为终点，不回推）。
- GitHub 上的 `mirror-to-cnb.yml` 已改名 `.disabled`，避免 CNB↔GitHub 死循环。

## 密钥来源（imports）

CNB 不会把仓库设置里的密钥注入 `.cnb.yml`，需用「密钥仓库」+ `imports`：

- 密钥仓库：`shy-xin/secrets`（私有）
- 文件：`skills/envs.yml`，经 `.cnb.yml` 顶部 `imports:` 注入为环境变量：
  - `GITHUB_TOKEN`：具备 `repo` 权限的 GitHub PAT
  - `GITEE_SSH_KEY`：本机 `~/.ssh/id_rsa` 私钥全文（Gitee SSH 认证；可选，未配置时跳过 Gitee 同步）

## 改代码走 CNB

在 CNB 上 push `master` 即自动镜像到 GitHub 与 Gitee。直接推 GitHub 也行，会经 `mirror-to-gitee.yml` 兜底到 Gitee（不回推 CNB）。

## 推荐搭配 pstack 的国内镜像与自洽 agent 版

「推荐搭配」里的 pstack 走独立仓库，不随本仓库同步。链路是**镜像的镜像 + 定制层**：

```
cursor/plugins/pstack (Cursor 原始)          ← 真·上游
   └─ 由 backnotprop 维护 → backnotprop/pstack (GitHub)
         main     = 叠加 harness 中立化改动
         upstream = 上游原样快照
      └─ 本仓 GHA 定时同步（sync-pstack.yml）→ Gitee theshyxin/pstack
            upstream ← backnotprop upstream（原始快照）
            base     ← backnotprop main（harness 中立基础版）
            main     = base + 定制层（自洽 agent 版，/sync-pstack 重建并强推）
```

- `backnotprop/pstack` 本身就是 cursor/plugins/pstack 的镜像，其 `main` 已叠了 harness 中立化改动、`upstream` 分支存上游原样。本仓 GHA 只做二级原样镜像，不直接对接 cursor 原始仓。
- **GHA 只维护 `upstream` 与 `base`，绝不写 `main`**，避免覆盖自洽定制层。每周一（UTC 03:00）自动拉 `backnotprop/pstack` 的 `upstream` 与 `main`、分别 `--force` 推到 Gitee `upstream` 与 `base`，也可在 Actions 页手动 `workflow_dispatch` 触发。复用本仓已有的 `GITEE_SSH_KEY` 密钥（与 `mirror-to-gitee.yml` 同一把），无需新配置。
- **Gitee `main` = 自洽 agent 版**，由本仓库的 `/sync-pstack` 技能（`skills/setup/sync-pstack/`）在本地从 `base` 重建：把与 matt 冲突的 `tdd`/`teach` 改名为 `tdd-pstack`/`teach-pstack` 并重写 pstack 内部全部引用，默认 harness 从 Cursor 改为通用 agent（`~/.agents/`），然后强推 Gitee `main`；推完自动用 `cn-skills add` 同步本机（`--no-install` 可跳过）。脚本带 dry-run 与改写自检，锚点失配会直接报错。
- 上游 `backnotprop/pstack` 没有 tag/release，且 `npx skills add` 不支持 `@tag`/`--ref`：国外安装直接跟 `backnotprop/pstack` 的 `main`（原名 tdd/teach，仍与 matt 重名，安装顺序见 README）；国内安装跟 Gitee 自洽版 `main`。
- 同步**只动分支、不搬 tag**：冻结版本 tag 不会被上游覆盖或前移。
- pstack 迭代快且有过破坏性改版（其 README 记有 0.15.3 锁旧模型配置的先例），升级仍是显式动作：GHA 拉下新 `upstream`/`base` 后，本地跑一次 `/sync-pstack`（建议先 `--dry-run`）验证再推 `main`；需要冻结版时再手工打 tag。

## bro 镜像（theshyxin/bro）

```
backnotprop/bro (GitHub) main
   └─ 本仓 GHA 定时同步（sync-bro.yml）→ Gitee theshyxin/bro
         base ← backnotprop/bro main（原样镜像）
         main = base + 定制层（自洽 agent 版，/sync-bro 重建并强推）
```

- GHA 只维护 `base`，绝不写 `main`；每周一 UTC 03:30（北京时间 11:30）自动拉 `backnotprop/bro` 的 `main` 强推到 Gitee `base`，也可在 Actions 页手动 `workflow_dispatch` 触发；复用 `GITEE_SSH_KEY`。
- Gitee `main` 由本仓库的 `/sync-bro` 技能（`skills/setup/sync-bro/`）从 `base` 重建：把与 pstack / dsh-tui 冲突的 `bro` / `sharpen` / `recap` 改名为 `bro-bro` / `sharpen-bro` / `recap-bro`，同步改 README、`plugin.json`、`skills.sh.json` 与各 `agents/openai.yaml`；推完自动 `cn-skills add` 本机（`--no-install` 可跳过），支持 `--dry-run` 与锚点自检。
- 上游仓库根目录没有 LICENSE（仅 `skills/sharpen/LICENSE` 为 MIT），Gitee 镜像原样搬运，分发/再发布前请自行确认授权。

## 参考来源 / References

> 每条技术断言的来源与信任等级见 `sources/cnb-mirror-setup.md`。下面仅列关键一手链接。

- CNB CLI 文档：https://docs.cnb.cool/zh/plugin/public/cnbcool/cnb-cli.html
- CNB 官方技能包（cnb-skill，含 `cnb git-credential` 凭据助手、CNB 平台操作技能，`npx skills add https://cnb.cool/cnb/skills/cnb-skill.git` 安装）：https://cnb.cool/cnb/skills/cnb-skill
- CNB 流水线语法（grammar）：https://docs.cnb.cool/zh/build/grammar.html
- CNB 环境变量（env）：https://docs.cnb.cool/zh/build/env.html
- CNB OpenAPI 规范（swagger.json）：https://api.cnb.cool/swagger.json
- CNB 提交签名验证指南：https://docs.cnb.cool/zh/guide/commit-signature-verification.html
- Gitee 帮助中心（仓库镜像 / 私人令牌）：https://help.gitee.com/repository/settings/sync-between-gitee-github
- GitHub 个人访问令牌文档：https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens

> 安全提示：文档中不得出现真实密钥值（GITHUB_TOKEN、GITEE_SSH_KEY、CNB PAT）。密钥仅经 `shy-xin/secrets` 仓库的 `skills/envs.yml` 通过 `imports:` 注入。
