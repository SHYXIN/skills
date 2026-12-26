# setup 技能编写参考

新增或改动 `skills/setup/` 下的 `set-*` / `setup-*` 技能时看这里。这里只写编写约定；具体技能看各自 `SKILL.md`，全量清单以 `plugin.json` 和磁盘目录为准。

## 1. 归类与命名

- 装工具、接服务、配新机环境的技能放 `skills/setup/`。
- 目录名 = frontmatter `name`：`set-<tool>` 用于安装 / 升级 / 接入工具与技能；`setup-<tool>` 用于新机环境初始化或配置。
- 用户手动调用：`disable-model-invocation: true`；description 写清做什么、覆盖哪些步骤、不做什么、触发词，以「用户手动调用（/<name>）。」收尾。

## 2. 标准结构

- `SKILL.md`：装什么 / 不装什么 → 新机器顺序 → Step 安装 → 手工验证 → 用法速查（如需）→ 排障速查 → 回滚 / 卸载 → 来源与实测。
- `scripts/install-<tool>.ps1`：幂等（检测现有安装 → 安装 / 升级 → 验证）；提供 `-SkipSmoke` 等跳过开关；不静默写密钥；结束输出 `<TOOL>_ENV_READY`，失败输出 `<TOOL>_ENV_FAILED: 原因`。Windows PowerShell 5.1 下脚本只输出 ASCII（中文文案放 UTF-8 数据文件再读入）。
- `scripts/smoke-<tool>.ps1`：在临时目录真实端到端跑一遍（产出真实文件并校验，如命令读回 / ffprobe / validate），不碰生产账号；成功输出 `[ok] <TOOL>_SMOKE_PASS`，失败输出 `*_SMOKE_FAILED` + 原因。
- 可选 `scripts/` 辅助脚本与 `references/`；重活放脚本，SKILL.md 只留入口和判据。

## 3. 官方 skill 必查门

规则源头见 `find-capability` §4 与 `skill-curator` Step 2.5。动手前先查工具原仓库 / 自带安装器（`<tool> skills list/install --help`、`skills/`、`SKILL.md`、`.claude/skills`、`.agents/skills`）：

- **有官方 skill**：SKILL.md 写明名称、来源、安装或同步命令、落点与验证方式，并在安装步骤或脚本里真装 / 同步。工具自带安装器优先（如 `officecli skills install`、`splice-skill`、`dws skill setup`）；多专项写明默认装全量还是按需、如何跳过。
- **无官方 skill**：在 SKILL.md 明确写「原仓库无官方 skill」，不要静默省略；第三方 skill 标明非官方。
- 未交代官方 skill 的 `set-*` / `setup-*` 不提交：`skill-curator` 登记时会卡住。

## 4. 注册与校验

1. 跑 `install-*.ps1` 与 `smoke-*.ps1`，确认分别输出 `*_ENV_READY` 与 `[ok] *_SMOKE_PASS`（Windows 至少测 Windows PowerShell 5.1）。
2. 调 `/skill-curator` 登记 `plugin.json`；根 README 只在增删顶层分类时改分类导航，不逐技能登记，也不维护目录树。
3. 需要本机 agent 立刻可用时，把技能目录同步到已有的 agent 技能目录（`~/.agents/skills` 为主；符号链接 / Junction 自动生效，复制式目录按需覆盖）。

## 5. 范例指针

直接翻现成写法：`set-officecli`（GitHub Release 下载 + SHA256 + 官方 skill 安装）、`set-video`（npm + uv 双工具 + 官方 skill 同步 + 端到端冒烟）、`setup-dws`（CLI + OAuth 登录 + 官方 dingtalk-* 技能家族）。
