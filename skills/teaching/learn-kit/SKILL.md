---
name: learn-kit
description: "把任意主题或资料做成一套「思维导图 + Excel」学习包：先做 15 题盲区自测 → 盲区地图 → 6 模块学习路线 → 实战练习（自动判定）→ 图表实验室（5 种原生图表）→ 概念图解 → 资源链接（外部文档 + 本地思维导图快链接）→ 15 题后测 → 错题复盘 → 仪表盘。用 pack.json 驱动 scripts/build_pack.py 生成 13 个工作表（openpyxl：公式、数据验证、条件格式、原生图表、隐藏答案表、相对路径链接），用 Mindlm MCP 或 /set-markmap 导出离线 HTML 思维导图；含 verify_pack.py 校验、资源链接核对、pack-schema 参考与完整 Excel 样例。新电脑先 /set-excel，导图先 /set-mindlm 或 /set-markmap。用户手动调用（/learn-kit）。想把未知主题变成可自测、可练习、可延伸阅读的学习资料时用。"
disable-model-invocation: true
---

# Learn Kit（主题 → 思维导图 + Excel 学习包）

把任意主题或一份资料做成一套**先测再学、有图有链接**的学习包。目标是回答：“我不知道自己不知道什么”——用前测找盲区，用学习路线补齐，用练习和图表理解，用后测验证，用链接延伸。

```text
learn-kit 产物 {
  思维导图 HTML（离线、可折叠）
    = 知识地图：学习闭环 / 6 模块 / 关键概念 / 资源
  Excel 学习包（13 个工作表） {
    00 开始       使用说明 + 快速跳转 + 本地资料链接
    01 学习路线   6 模块 + 状态下拉 + 自评 + 进度
    02 诊断自测   15 题 + 答案下拉 + 自动判定 + 解析（答完才显示）
    03 盲区地图   已会 / 模糊 / 盲区 / 待测 + 逐题清单
    04 公式速查   20 条高频函数/能力（示例是文本）
    05 实战练习   6 个自动判定任务 + 带公式的示例数据
    06 图表实验室 选图指南 + 5 种原生图（折/柱/饼/散点/雷达）
    07 概念图解   单元格画的流程 / 对比 / 四象限 / 错误码
    08 资源链接   官方文档、教程、视频搜索入口、本地快链接
    09 后测       15 题 + 自动判定 + 解析
    10 复盘       错题记录（来源/原因下拉）+ 复盘三问
    11 仪表盘     KPI + 前后测对比柱形 / 雷达 / 环形图
    _答案(隐藏)  前后测答案解析 + 实战任务预期值与容差
  }
  使用说明.md（用法 + 工作表地图 + 重新生成 + 来源核对）
}
```

## 新电脑先决条件

```text
新电脑按顺序 {
  1. /set-excel    Python 库（openpyxl / pandas / xlsxwriter / markitdown）+ 官方 xlsx 技能
  2. /set-mindlm   或 /set-markmap（二选一；用于导出思维导图 HTML）
  3. /learn-kit    生成 学习包配置.json / 思维导图提纲.md / <主题>-学习包.xlsx / <主题>-学习地图.html / 使用说明.md
}
```

本机若已能 `python -c "import openpyxl"`、且 Mindlm MCP（`mcp__mindlm__*`）或 markmap 技能可用，可跳过对应步骤。`build_pack.py` 只硬依赖 `openpyxl`。

## 工作流

### Step 0 — 确认主题、素材与体量

- 默认**轻量速通版**：6 个模块、15 题前测、15 题后测、1 个实战数据集（6 个任务）、5 种图表、1 套概念图解、1 个资源链接表（含本地思维导图快链接）。约 1.5–2 小时。
- 用户给了资料（PDF/网页/HTML/文档）：先读，提炼模块与事实；不要凭印象编造；公式/函数写法不确定时查官方文档。
- 目标：让“不知道的”被前测题暴露、被盲区地图排序、被学习路线补齐、被图表/示意图帮助理解、被资源链接延伸。

### Step 1 — 产出 `学习包配置.json` 与 `思维导图提纲.md`

- 先读 `references/pack-schema.md`；完整样例见 `examples/excel-pack.json`、`examples/excel-outline.md`。
- `学习包配置.json` 必须覆盖：`modules`（6 个，含 goal/topics/practice/minutes）、`pretest` 15 题、`posttest` 15 题（每题：`module` 必须与模块 `name` 完全一致；`options` A–D；`answer`；`explain`）、`formulas` 速查、`practice`（columns/rows/tasks 预期值）、`chart_lab`（guide + 5 种 kind：line/column/pie/scatter/radar）、`concept_diagrams`（flow/compare/quadrants/errors）、`resources`（外链 + 本地链接）、`local_links`。
- 题目按模块覆盖：每模块至少 1 题，公式/引用等核心模块可多些；后测换题、同模块。
- 资源链接：优先官方文档 / 稳定教程；视频用 B 站搜索页而不是具体视频（避免死链）；本地链接用**相对路径**（如 `Excel数据能力速通-学习地图.html`、`使用说明.md`），确保与 xlsx 同目录。
- **注意**：spec 里的文本即使以 `=` 开头（如选项 `=A2*B2`、速查示例 `=SUM(...)`）也应当按普通文本显示；`build_pack.py` 已对题目/选项/解析/速查字段强制写入字符串，不要在 JSON 里删掉 `=`。
- `思维导图提纲.md`：根 `#` + 8 个主分支（学习闭环 + 6 模块 + 资源与延伸）+ 每分支 3–7 条要点；适合直接给 Mindlm 导出导图。

### Step 2 — 生成 Excel 工作簿

```powershell
$KIT = "$env:USERPROFILE\.agents\skills\learn-kit"
python "$KIT\scripts\build_pack.py" .\学习包配置.json --out . --name "Excel数据能力速通-学习包.xlsx" --verify
```

`build_pack.py` 会生成全部 13 个工作表、公式、数据验证、条件格式、原生图表、隐藏 `_答案` 与超链接；`--verify` 打印 sheets / charts / cell_hyperlinks / formulas / validations 计数。

### Step 3 — 校验（必须做）

```powershell
python "$KIT\scripts\verify_pack.py" ".\Excel数据能力速通-学习包.xlsx"
# 完成标准：VERIFY_PASS（本地链接目标存在；核心 13 表齐全；_答案 隐藏）
```

**重算 / 查公式错误**：openpyxl 写入的公式没有缓存值。用本机 WPS 或 Excel 打开重算一次（本机实测两个都可用）：

```powershell
# WPS（本机 2026-12-23 实测可打开+重算；Excel COM 偶发打不开时可优先用 WPS）
$app = New-Object -ComObject Ket.Application
$app.Visible = $false; $app.DisplayAlerts = $false
$wb = $app.Workbooks.Open((Resolve-Path ".\Excel数据能力速通-学习包.xlsx").Path)
$app.CalculateFull(); $wb.Save(); $wb.Close($false); $app.Quit()
```

- 完成标准：重算后缓存值里 **公式单元格 0 个错误**（`#DIV/0! / #N/A / #VALUE! / #NAME? / #REF! / #NUM!`）。
- 只扫**公式单元格**（`data_type == "f"`），不要把选项里的 `#VALUE!` 文本或错误码图解的 `#DIV/0!` 标签误判为错误。
- 未作答的判定 / 解析 / 任务结果为空（`None`）是预期，不是错误。
- 若装了 LibreOffice，也可以用 `xlsx` 技能的 `scripts/recalc.py`；没有 LibreOffice 时 `set-excel` 只提示，不要假装已重算。
- 外部资源链接用 `curl` 核对并记录日期（本机样例 15 个外链全部 200）；否则在 README 里写明未逐个核对。

### Step 4 — 生成思维导图 HTML

用 Mindlm MCP（已加载 `mcp__mindlm__*` 时）：

```text
mcp__mindlm__export_mindmap(
  markdown=<思维导图提纲.md 内容>, title="<主题> · 学习地图",
  outputPath="<同目录>/<主题>-学习地图.html",
  offline=true, toolbar=true, initialExpandLevel=-1, overwrite=true
)
```

- 导出后检查：单文件离线（无外部 `<script src>`/`<link href>`）、可打开、节点不截断；必要时截图确认。
- 没有 Mindlm 时：用 `/set-markmap` 安装 markmap 技能，再用 `set-markmap` 的 `build_mindmap.py`；都没有就只交付 `思维导图提纲.md`（技能里说明未生成 HTML）。
- 本地链接名就是输出文件名（如 `Excel数据能力速通-学习地图.html`），保持与 xlsx 同目录。

### Step 5 — README 与交付

写同目录 `使用说明.md`：文件清单、7 步用法、工作表地图、使用注意（黄色填写 / 绿色判定 / 隐藏答案表 / 本地链接相对路径 / 重算）、重新生成命令、来源与核对日期。

最终回复用户：产物路径（<主题>-学习包.xlsx / <主题>-学习地图.html / 思维导图提纲.md / 使用说明.md / 学习包配置.json）、工作表与图表数量、校验结果（公式错误数、外链核对情况）、告诉用户从「02 诊断自测」开始，前测前别打开隐藏 `_答案`。

## 换主题 / 复用

1. 复制 `examples/excel-pack.json` 为新的 `学习包配置.json`，改 `slug/title/subtitle/modules/pretest/posttest/...`；`思维导图提纲.md` 同步重写；输出到新目录（如 `C:\code_proj\learn-kit\<topic>\`）。
2. 仍按 6 模块 / 前测 15 题 / 后测 15 题 / 1 实战数据集 6 任务 / 5 图 / 概念图解 / 资源链接 / 仪表盘的结构；题目 id 用模块前缀或顺序编号，`module` 填模块全名。
3. 重跑 build → verify → 重算 → 导图 → README。

## 排障速查

| 症状 | 原因 | 解法 |
| --- | --- | --- |
| Excel/WPS 报修复或打不开 | spec 文本以 `=` 开头被当公式（如选项 `=A2*B2`、题目内公式说明） | 用本脚本强制文本（题目/选项/解析/速查已处理）；如果新增字段含 `=` 开头，写入时 `cell.data_type = "s"` |
| 公式单元格显示 `#NAME?` / `#VALUE!` | 真公式写错 / 引用了不存在名称；或把文本误当公式 | 用 WPS/Excel 重算后只扫公式单元格；修正 spec 或公式 |
| 仪表盘 / 得分全 0 或空白 | 前测 / 后测 / 学习路线还没填 | 先按顺序做「02 诊断自测」→「01 学习路线」→「09 后测」；未作答为空是预期 |
| `_答案` 表看不到 | 被隐藏 | 右键工作表标签 → 取消隐藏（前测/后测之前别看） |
| WPS 点内部链接报「无法打开指定的文件」 | 内部链接写成了 `#'Sheet'!A1` 外部目标，WPS 不识别 | 用 `Hyperlink(location="'Sheet'!A1")`（本脚本已修正；WPS 识别为 SubAddress，实测可跳转） |
| 本地链接点不开 | 相对路径目标不在同目录 / 被安全策略拦截 | 确保 `Excel数据能力速通-学习地图.html`、`使用说明.md` 与 xlsx 同目录；安全策略拦截时手动打开 |
| 外链打不开 | 网络 / 页面变动 | 用资料名当关键词搜索；README 记核对日期 |
| 图表位置重叠或太大 | 自定义了图表尺寸/锚点 | 图表用 `chart_lab.charts` 的默认 16×8；本脚本按 19 行步进排布；不要改布局常量 |
| Excel COM 打不开但 WPS 可以 | Office 自动化环境异常 | 用 WPS `Ket.Application` 重算（本机实测），或手动打开 Excel 重算 |
| `build_pack.py` 报缺 openpyxl | 新电脑没跑 `/set-excel` | 先 `/set-excel`；或 `python -m pip install --user openpyxl`（uv 托管 Python 用 uv fallback） |

## 回滚 / 卸载

- 学习包产物在独立目录（如 `C:\code_proj\learn-kit\excel\`）：删除该目录即删除产物，不影响技能。
- 删除 skill：删各 agent 技能目录下的 `learn-kit`；仓库内移除走 `/skill-curator` 或按登记三处同步。
- 本技能不写系统配置、不装服务；只生成文件与可选的 WPS/Excel 重算保存。

## 样例与实测（2026-12-23）

- 样例主题：Excel 数据能力速通（轻量速通版）；产物在 `C:\code_proj\learn-kit\excel\`。
- 工作簿：13 表 / 8 图表（5 实验室 + 3 仪表盘）/ 54 超链接 / 298 公式 / 6 组下拉验证；WPS 重算与 Excel 打开均通过，公式缓存 0 错误。
- 外链：15 个全部 HTTP 200（核对日期 2026-12-23）；本地链接 2 个（HTML/README）相对路径存在。
- 思维导图：Mindlm MCP 导出，57 节点、344 KB 单文件离线。
- `examples/` 内提供完整 `excel-pack.json` 与 `excel-outline.md` 作为复用模板。
