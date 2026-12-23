---
name: set-excel
description: "在一台新机器上把 Excel 相关能力准备好（learn-kit 的前置）：安装/检查 Python 库 openpyxl、pandas、xlsxwriter、markitdown、pillow；从 anthropics/skills（Apache-2.0）稀疏拉取官方 xlsx 技能（含公式/格式规范、recalc.py 重算脚本）并幂等复制到各 agent 技能目录（~/.agents/skills 为主，检测到 Claude Code / Codex / CodeBuddy / WorkBuddy / OpenCode / Cursor / Copilot / Gemini 的 skills 目录就复制）；检测 Excel 桌面端与 LibreOffice（LibreOffice 只提示不默认装，xlsx 的 recalc.py 需要它）；用 openpyxl 冒烟生成/重读带公式、数据验证和图表的小工作簿。不默认安装 excel-mcp-server；不做业务表格内容。用户手动调用（/set-excel）。换新电脑跑 /learn-kit 之前先跑本技能，或补装/更新 xlsx 技能与 Python Excel 库时用。"
disable-model-invocation: true
---

# Set Excel（新机器先把 Excel 能力备齐）

给新电脑准备 `learn-kit`（学习包生成器）和日常 Excel 任务所需的基础能力。**不默认装 MCP**，只装 Python 库 + 官方 `xlsx` 技能。

## 装什么 / 不装什么

```text
set-excel {
  Python 库: openpyxl / pandas / xlsxwriter / markitdown / pillow
    → 用 python -m pip install --user 安装（已能 import 就跳过）
  官方技能: xlsx（https://github.com/anthropics/skills，路径 skills/xlsx，Apache-2.0）
    → 稀疏 clone → 校验 SKILL.md / scripts/recalc.py / LICENSE.txt
    → 幂等复制到本机各 agent 技能目录；已有旧副本先备份到 %TEMP%\xlsx-skill-backup-<time>
  检测 {
    Excel 桌面端: 注册表 App Paths\excel.exe 或 PATH
    LibreOffice : 只检测并提示（xlsx 的 recalc.py 依赖它；不默认安装）
  }
  不默认装: excel-mcp-server（需要 MCP 直接读写工作簿时再单独装）
  不做: 具体表格内容生成（交给 xlsx 技能或 /learn-kit）
}
```

`xlsx` 技能本身的能力：openpyxl 做公式/格式、pandas 做批量数据、markitdown 做快速概览、双次 `load_workbook` 同时读公式和值、`scripts/recalc.py` 用 LibreOffice 重算并返回错误位置；要求公式不硬编码、不能有公式错误、专业字体、财务模型约定等。

## 新电脑使用顺序

```text
新电脑 {
  1. /set-excel      ← 本技能（Python Excel 库 + xlsx 技能）
  2. /set-mindlm     ← Mindlm MCP（或 /set-markmap 装 markmap 技能，二选一，用于思维导图）
  3. /learn-kit       ← 生成「思维导图 + Excel 学习包」
}
```

## Step 1：运行安装脚本

```powershell
$SET = "$env:USERPROFILE\.agents\skills\set-excel"
powershell -NoProfile -ExecutionPolicy Bypass -File "$SET\scripts\install-excel-env.ps1"
```

参数：

| 参数 | 作用 |
| --- | --- |
| `-ProxyUrl http://127.0.0.1:7897` | GitHub clone 失败时走代理；默认自动读 Windows 系统代理 |
| `-LocalSource <xlsx技能目录>` | 离线/已克隆时直接复制本地 `skills\xlsx` 目录（不联网 clone） |
| `-SkipPython` | 跳过 pip 安装（只检查/装 skill） |
| `-SkipSkill` | 跳过 xlsx 技能安装（只处理 Python 库） |

脚本做的事：检查 Python/git → 按需 `python -m pip install --user openpyxl pandas xlsxwriter markitdown pillow` → 稀疏 clone `https://github.com/anthropics/skills.git` 的 `skills/xlsx` → 备份并复制到下列**已存在**的技能目录：`~/.agents/skills`（不存在则创建）、`~/.claude/skills`、`~/.codex/skills`、`~/.codebuddy/skills`、`~/.workbuddy/skills`、`~/.config/opencode/skills`、`~/.cursor/skills`、`~/.copilot/skills`、`~/.gemini/antigravity/skills` → 检测 Excel / LibreOffice → 跑冒烟。

**完成标准**：输出 `EXCEL_ENV_READY`（LibreOffice 缺失只算提示，不影响退出码）；`xlsx\SKILL.md` 与 `xlsx\scripts\recalc.py` 在目标技能目录存在。

## Step 2：验证（脚本已做，可手工复查）

```powershell
python -c "import openpyxl, pandas, xlsxwriter, markitdown, PIL; print('imports ok')"
Get-ChildItem "$env:USERPROFILE\.agents\skills\xlsx" | Select-Object -ExpandProperty Name
# 应看到 SKILL.md / scripts / LICENSE.txt
python "$env:USERPROFILE\.agents\skills\set-excel\scripts\smoke_excel.py"
# 完成标准: 输出 [ok] EXCEL_SMOKE_PASS
```

装完新开一个 agent 会话，`xlsx` 技能才会出现在技能目录缓存里。

## Step 3：关于 LibreOffice 与重算

- `xlsx` 技能的 `scripts/recalc.py` 用 `soffice`（LibreOffice）重算公式；本技能**不默认安装 LibreOffice**。
- 只有 LibreOffice 存在时，`python <xlsx技能目录>\scripts\recalc.py <文件.xlsx>` 才可用；JSON 里 `status=success` 只证明公式能算，不证明业务上算得对。
- 没有 LibreOffice 时的替代：用本机 Excel 桌面端打开重算（Excel 会重算并保存），或只用 `openpyxl` 写入公式、把「公式校验」放到 Excel 里做；不要让 agent 假装重算成功。
- 需要装 LibreOffice 时可另行 `winget install TheDocumentFoundation.LibreOffice`（按本机 winget 源为准；本技能不代跑）。

## Step 4：与 `learn-kit` 的关系

- `learn-kit` 的 Excel 生成器只硬依赖 `openpyxl`（本技能会装好）；`xlsx` 技能是通用 Excel 任务的规范手册（公式、格式、验证、重算）。
- `learn-kit` 的思维导图部分不依赖 `xlsx`：用 Mindlm MCP（`/set-mindlm`）或 `/set-markmap` 的 markmap 技能生成 HTML；都没有时至少产出 Markdown 提纲。
- `learn-kit` 的 SKILL.md 会写明新机器先 `/set-excel`；缺 openpyxl 时 Python 会直接报 `ModuleNotFoundError`，先跑本技能。

## 排障速查

| 症状 | 原因 | 解法 |
| --- | --- | --- |
| `git clone` TLS handshake / 超时 | GitHub 直连不稳 | 加 `-ProxyUrl http://127.0.0.1:7897`（按本机代理端口），或先手动 clone 后 `-LocalSource <...\skills\xlsx>` |
| `python` 不是可识别命令 | 没装 Python 或不在 PATH | 安装 Python 3.10+ 并勾选 Add to PATH，或把 `python` 换成本机实际路径 |
| `python -m pip install` 失败 | 没 pip / 网络 / 权限 / uv 托管的 Python（externally-managed-environment） | 先 `python -m pip --version`；uv 托管的 Python 用 `uv pip install --python <python.exe> --break-system-packages <pkg>`（脚本已自动 fallback）；普通 Python 用 `--user` 不需要管理员 |
| `markitdown` 命令找不到但可 import | 用户 Scripts 目录不在 PATH | 用 `python -m markitdown` 或把 `%APPDATA%\Python\Python3xx\Scripts` 加进 PATH |
| `recalc.py` 报 `soffice not found` | 没装 LibreOffice | 用 Excel 桌面端打开重算，或安装 LibreOffice（见 Step 3）；不要忽略错误硬发 |
| agent 里没有 `xlsx` 技能 | 技能目录缓存未刷新 | 新开会话；确认目标 agent 的 `skills\xlsx\SKILL.md` 存在 |
| 重复执行会不会覆盖旧版 | 脚本会替换 | 旧副本先移到 `%TEMP%\xlsx-skill-backup-<时间>`，需要可手动回滚 |

## 回滚 / 卸载

- 删除各 agent 技能目录下的 `xlsx`；需要旧版从 `%TEMP%\xlsx-skill-backup-*` 拷回。
- Python 库按需卸载（可能被其他工具使用，先确认）：`python -m pip uninstall -y markitdown` 等；`openpyxl/pandas/xlsxwriter` 通常还有其他依赖，不要盲删。
- 本技能自身不写 MCP 配置、不改 PATH、不改系统设置。

## 来源与实测

- xlsx 技能：https://github.com/anthropics/skills/tree/main/skills/xlsx （Apache-2.0，`skills/xlsx/LICENSE.txt`；53 个文件，约 1.2 MB）
- ai-powered 收录页：https://ai-powered.com/skills/xlsx
- 依赖（来自 xlsx SKILL.md）：openpyxl、pandas、markitdown、LibreOffice（重算）；本技能额外安装 pillow（learn-kit 海报）
- 2026-12-23 本机实测：Python 3.12 + pip 26.1.2；openpyxl/pandas/xlsxwriter 已装，markitdown 由本技能安装；xlsx 技能复制到各 agent 目录；`smoke_excel.py` 通过
