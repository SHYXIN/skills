# learn-kit 学习包配置.json schema

`build_pack.py` 读取一个 JSON spec（产物里命名 `学习包配置.json`），通过 OfficeCLI（`officecli batch`）生成固定布局的 14 表学习包（13 可见 + 1 隐藏答案表）；`verify_pack.py` 同样通过 OfficeCLI 读回校验。回归夹具/功能展示样例：`examples/excel-pack.json`（主题仅作夹具，不是学习模板）；通用非 Excel 示例：`examples/git-pack.json`；导图提纲样例：`examples/excel-outline.md`；附件计划样例：`examples/excel-attachments-plan.json`。

## 顶层字段

| 字段 | 必填 | 说明 |
| --- | --- | --- |
| `slug` | 是 | 主题短名，如 `excel` |
| `title` | 是 | 封面标题 |
| `subtitle` | 是 | 副标题 |
| `duration` | 否 | 建议时长（显示在封面） |
| `description` | 是 | 封面说明 |
| `version` / `generated` | 否 | 版本、生成日期 |
| `outputs` | 否 | 多格式输出文件名：`{"xlsx":"…","docx":"…","pptx":"…","mindmap":"…"}`；未填时回退到旧字段或默认名 |
| `output_name` | 否 | 旧字段：默认输出 xlsx 文件名（`outputs.xlsx` 优先） |
| `mindmap_file` | 否 | 旧字段：同目录思维导图文件名（`outputs.mindmap` 优先） |
| `quickref_title` | 否 | 第 4 表名，默认「公式速查」 |
| `resources_note` | 否 | 资源表底部说明 |
| `nav` | 否 | 封面快速跳转 `[sheet_name, desc]` 数组；省略用默认 12 项（含「附件目录」） |
| `local_links` | 是 | `[label, target, desc]` 或 `{label,target,desc}`；target 用相对路径 |
| `modules` | 是 | 6 个模块，见下 |
| `pretest` / `posttest` | 是 | 各 15 题，见下 |
| `formulas` | 是 | 速查表行 |
| `practice` | 是 | 真实练手数据集 + 任务 |
| `chart_lab` | 是 | 选图指南 + 图表 |
| `concept_diagrams` | 是 | 单元格绘制图解 |
| `resources` | 是 | 外链 + 本地链接 |
| `attachments` | 否 | 真实附件列表（由 `fetch_attachments.py` 写入；也可手写），见下 |
| `poster` | 否 | 可选 Sheet 海报：`{"file":"一页看懂.png","title":"一页看懂","caption":"…","display_width":1100}`；文件存在时新增「一页看懂」表并嵌入 PNG，缺失则跳过 |

## modules

```json
{"id": "M1", "name": "模块全名", "goal": "学完能做到什么",
 "topics": ["要点1", "要点2"], "practice": "动手任务", "minutes": 15}
```

`name` 必须与题目里的 `module` 完全一致（盲区地图按它做 COUNTIFS）。

## pretest / posttest

```json
{"id": "Q1", "module": "模块全名", "question": "题干",
 "options": {"A": "…", "B": "…", "C": "…", "D": "…"},
 "answer": "B", "explain": "解析（答完后显示）"}
```

- 选项/题目文本即使以 `=` 开头也会被写为文本，不会变成公式。
- 答案已被隐藏表 `_答案` 保存；题目表用 `IF(答案为空,"",…)` 实现「答完才显示判定/答案/解析」。

## formulas（速查表）

```json
{"name": "SUM", "usage": "数值求和", "syntax": "=SUM(区域)",
 "example": "=SUM(F2:F19)", "tip": "只对数值生效"}
```

`syntax/example` 以 `=` 开头但按**文本**写入（演示用，不参与计算）；需要现场示例请放在 `practice` 的公式列或 `_答案` 预期值里。

## practice

```json
{"title": "任务清单标题", "dataset_name": "销售明细", "table_name": "SalesData",
 "columns": [{"key": "qty", "name": "数量", "width": 8, "format": "0"},
             {"key": "amount", "name": "销售额", "width": 12, "format": "#,##0",
              "formula": "=F{r}*G{r}"}],
 "rows": [{"qty": 4, "price": 6800, "…": "…"}],
 "tasks": [{"id": "T1", "task": "总销售额", "hint": "用 SUM",
            "type": "number", "expected": 398860, "tolerance": 0.01,
            "number_format": "#,##0"}]}
```

- `columns[].formula` 中的 `{r}` 会替换成行号；`rows` 用 `key` 取值。
- `tasks[].type`：`number` 用 `ABS(答案-expected)<=tolerance` 判定；`text` 用 `EXACT(TRIM(答案),expected)`。
- 任务判定依赖 `_答案` 表：任务预期值从第 34 行起写入（题目各 15 题 → 第 2–31 行；第 33 行任务表头；第 34 行起任务）。若改动题目数量，需同步调整 `build_pack.py` 中的 `ans_task_start = 34` 与 `sheet_answers` 的布局断言。
- 建议 18–20 行数据、6 个任务；至少包含 1 个文本任务或 1 个百分比任务增加练习面。

## chart_lab

```json
{"guide": [{"type": "柱形图", "fit": "比较大小", "avoid": "趋势", "example": "各地区销售额"}],
 "charts": [
   {"kind": "line", "label": "折线图 · 月度趋势", "title": "月度销售额趋势",
    "headers": ["月份", "销售额"], "rows": [["1月", 120], ["2月", 135]],
    "note": "怎么读 / 怎么改", "x_title": "月份", "y_title": "销售额"},
   {"kind": "radar", "headers": ["维度","产品 A","产品 B"],
    "rows": [["性能",4.5,4.0]], "max_value": 5}
 ]}
```

支持 `kind`: `line` / `column` / `bar` / `pie` / `doughnut` / `scatter` / `radar`。
图表锚点与行距由脚本自动安排（每节 19 行）；`headers` 的列数要与 `rows` 对齐：bar/line/pie 2 列，radar 3 列（1 个维度 + 2 个系列），scatter 2 列（x,y）。

## concept_diagrams

支持四种 `kind`：

- `flow`: `{"title": "...", "steps": [{"title": "前测", "desc": "..."}, ...]}`（竖向流程框 + 向下箭头）
- `compare`: `{"title": "...", "headers": ["写法","向下","向右","用途"], "rows": [["A1","…","…","…"]]}`
- `quadrants`: `{"title": "...", "items": [{"name": "行", "desc": "..."}, ...]}`（四项 2×2 大方块）
- `errors`: `{"title": "...", "items": [{"code": "#N/A", "cause": "...", "fix": "..."}]}`

## resources

```json
{"module": "模块名或 总览", "name": "资料名（可点击）", "type": "官方文档|教程|视频搜索|本地文件",
 "url": "https://… 或相对路径", "use": "什么时候看", "offline": "离线要点"}
```

- 外链要核对（用 `curl`/web_fetch），README 记录核对日期；视频用搜索页（如 Bilibili 搜索 URL）而不是具体视频。
- 本地链接用相对文件名（如 `Excel数据能力速通-学习地图.html`、`使用说明.md`），与 xlsx 同目录；`verify_pack.py` 会检查是否存在。
- `module` 建议填模块全名或「总览」。

## attachments（真实附件 / 离线快照）

`attachments` 是 `附件目录` 表的数据来源，由 agent 探索收集后经 `fetch_attachments.py` 写入（按 `id` 合并，支持单条重试）：

```json
{"id": "A1", "module": "模块名", "title": "资料标题",
 "type": "网页 Markdown 快照|PDF 原始文档|网页 PDF 快照|原始文件|在线页面",
 "file": "附件/A1_资料标题.md", "url": "https://…",
 "use": "什么时候看", "date": "2026-12-23", "status": "离线可用|仅在线"}
```

附件计划（`附件计划.json`，传给 fetch 脚本）：

```json
[{"id":"A1","module":"模块名","title":"资料标题","url":"https://…",
  "use":"什么时候看","kind":"md","filename":"A1_可选文件名"}]
```

- `kind`：`md`（默认网页清洗成 Markdown）、`auto`、`pdf`（真实 PDF 直下）、`pdf_snapshot`（必须时用 Edge/Chrome 打印 PDF）、`url`（仅在线）；用户本地文件用 `source_file`。
- 脚本会抓取/保存到 `附件/` 并校验文件非空；PDF 校验 `%PDF-`；Markdown 必须含清洗后正文。失败时自动重试 3 次，仍失败则保留真实 URL、状态写「仅在线（原因）」，不伪造离线文件。
- 网页**不必**转 PDF；真实 PDF 保留 `.pdf`；Markdown 快照可读可搜，体积小。
- 本地链接用相对路径 `附件/...`；`verify_pack.py` 检查文件存在且非空、`attachments=总数 (local_offline, url_only)`；`附件目录` 表显示本地文件/来源 URL/日期/大小/状态。

## poster（可选：Sheet「一页看懂」海报）

```json
{"file": "一页看懂.png", "title": "一页看懂", "caption": "一页看懂：6 个模块 + 学习闭环 + 关键数字", "display_width": 1100}
```

- 由 agent 用 Sheet MCP 设计并 `exportDesign(format=png, rootId=frameId)` 导出到学习包目录；没有 Sheet 或文件缺失时自动跳过（不生成「一页看懂」表，其他内容不受影响）。
- 生成器可直接嵌入 PNG（无需 Pillow）；`/set-excel` 仍会安装 Pillow 供 Sheet 素材/海报使用。
- 可选最后用 `scripts/package_zip.py <pack_dir> --folder-name "<主题>-学习包"` 打成 zip（自动排除 `~$*`、旧 zip、`__pycache__`、`.bak`）。

## 生成与校验命令

```powershell
# 收集真实附件并合并回 spec（可选）
python "$env:USERPROFILE\.agents\skills\learn-kit\scripts\fetch_attachments.py" .\附件计划.json --out-dir . --spec .\学习包配置.json --proxy http://127.0.0.1:7897
# 生成 + 校验
python "$env:USERPROFILE\.agents\skills\learn-kit\scripts\build_pack.py" .\学习包配置.json --out . --name "<主题>-学习包.xlsx" --verify
python "$env:USERPROFILE\.agents\skills\learn-kit\scripts\verify_pack.py" ".\<主题>-学习包.xlsx"
# 可选最后打包 zip
python "$env:USERPROFILE\.agents\skills\learn-kit\scripts\package_zip.py" . --folder-name "<主题>-学习包"
```

固定表名/结构：`00 开始 / 一页看懂(可选) / 01 学习路线 / 02 诊断自测 / 03 盲区地图 / 04 公式速查 / 05 实战练习 / 06 图表实验室 / 07 概念图解 / 08 资源链接 / 附件目录 / 09 后测 / 10 复盘 / 11 仪表盘 / _答案(hidden)`。改主题时保持这些表名，审计 / 仪表盘公式才不需要重写。
