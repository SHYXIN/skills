> 本文件是 learn-kit 的 **速通包（sprint）模式**详细指南。
> 文中的 `scripts/`、`references/`、`examples/` 均相对 learn-kit skill 根目录。

# Learn Kit（主题 → 思维导图 + Excel 学习包 + 真实附件）

把任意主题或一份资料做成一套**先测再学、有图有链接、带真实附件**的学习包。目标是回答“我不知道自己不知道什么”：前测找盲区，学习路线补齐，练习和图表帮助理解，后测验证，链接和附件延伸。

```text
learn-kit 产物 {
  交互学习主页 HTML（自动：与 xlsx 同名 .html；单文件离线，含诊断/练习/rubric/复习/本地存储）
  思维导图 HTML（单文件离线，可折叠）
  Excel 学习包（无海报 14 表 = 13 可见 + 1 隐藏；有海报多「一页看懂」= 15 表） {
    一页看懂（可选：Sheet 设计导出的 PNG 海报，嵌入图片）
    00 开始 / 01 学习路线 / 02 诊断自测 / 03 盲区地图 / 04 公式速查
    05 实战练习 / 06 图表实验室 / 07 概念图解 / 08 资源链接
    附件目录（本地离线附件 + 来源 URL，可点击）
    09 后测 / 10 复盘 / 11 仪表盘 / _答案(隐藏)
  }
  Word 学习手册.docx（可选：6 模块导读 + 前测/后测留白 + 实战 + 概念 + 速查 + 答案 + 间隔复习）
  PPT 学习汇报.pptx（可选：OfficeCLI 原生形状/图表与课堂小测页）
  一页看懂.png（可选：Sheet 导出视觉总览海报）
  附件/（真实资料的离线快照；仅在线条目只留 URL）
  使用说明.md …（可选）思维导图提纲.md、学习包配置.json、附件计划.json
}
```

## 新电脑先决条件

```text
新电脑按顺序 {
  1. /set-officecli  OfficeCLI（build_pack.py / verify_pack.py 生成与校验 xlsx 的唯一 Excel 引擎）
  2. /set-mindlm     （导出思维导图 HTML）
  3. /set-excel      （可选：附件抓取的 bs4/markdownify、海报素材与 xlsx 技能）
  4. /learn-kit      生成 学习包配置.json / 附件计划.json / xlsx / 交互 HTML / 导图 / 使用说明
}
```

本机若 `officecli --version` 可用且 Mindlm MCP 可用，可跳过对应步骤。`build_pack.py` / `verify_pack.py` 依赖 OfficeCLI 二进制；`fetch_attachments.py` 需要 `beautifulsoup4` + `markdownify`（`markitdown` 会带上，缺失时默认 `md` 会保存失败并退回仅在线；需显式改用 `kind: "url"` 或 `"pdf_snapshot"`）。

## 工作流

### Step 0 — 确认主题、素材与体量

- 默认**轻量速通版**：6 个模块、15 题前测、15 题后测、1 个实战数据集（6 个任务）、5 种图表、1 套概念图解、1 个资源链接表、**1 个附件目录（每模块约 1–2 条真实资料，共 8–12 条）**，约 1.5–2 小时。
- 用户提供资料时先读并提炼；事实、公式、函数写法不确定就查官方文档，不凭记忆编造。
- 目标：不知道的点被前测暴露 → 盲区地图排序 → 学习路线补齐 → 图表/示意图帮助理解 → 资源与附件延伸。

### Step 1 — 产出 `学习包配置.json` 与 `思维导图提纲.md`

- 先读 `references/pack-schema.md`；回归夹具/功能展示样例：`examples/excel-pack.json`、`examples/excel-outline.md`、`examples/excel-attachments-plan.json`（主题是 Excel，仅作夹具，不要照搬主题）；通用非 Excel 示例：`examples/git-pack.json`。
- `学习包配置.json` 覆盖：`modules`（6 个，含 goal/topics/practice/minutes）、`pretest` 15 题、`posttest` 15 题（`module` 必须等于模块 `name`；`options` A–D；`answer`；`explain`）、`formulas` 速查、`practice`（columns/rows/tasks 预期值）、`chart_lab`（guide + 5 种 kind：line/column/pie/scatter/radar）、`concept_diagrams`（flow/compare/quadrants/errors）、`resources`（外链 + 本地链接）、`local_links`、`attachments`（由 Step 2 收集后写入）。
- 资源链接：优先官方文档 / 稳定教程；视频用搜索页而非单个视频；本地链接用**相对路径**（如 `Excel数据能力速通-学习地图.html`、`使用说明.md`），与 xlsx 同目录。
- spec 里以 `=` 开头的文本（选项 `=A2*B2`、速查示例 `=SUM(...)`、题干中的公式）会被生成器强制写成文本；不要删掉 `=`。
- `思维导图提纲.md`：根 `#` + 8 个主分支（学习闭环 + 6 模块 + 资源与延伸），每分支 3–7 条要点。

### Step 2 — 让 agent 主动探索并收集真实附件

按模块去找**公开、真实、可核对**的资料（官方文档 / 权威教程 / 公开 PDF / 数据文件，每模块约 1–2 条）。找到后写成 `附件计划.json`（字段：`id / module / title / url / use / kind / filename`；`kind`：`md` 网页存 Markdown 快照、`auto` 自动判断、`pdf` 真实 PDF 直下、`pdf_snapshot` 网页打印 PDF、`url` 仅在线；用户本地源文件用 `source_file`）。

```powershell
$KIT = "$env:USERPROFILE\.agents\skills\learn-kit"
python "$KIT\scripts\fetch_attachments.py" .\附件计划.json --out-dir . --spec .\学习包配置.json --proxy http://127.0.0.1:7897
```

`fetch_attachments.py` 做的事：校验 URL → 下载/快照到 `<out-dir>\附件\` → 记录 `file/url/status/date` 并合并进 spec 的 `attachments`（按 `id` 合并，支持单条重试）。**真实性规则**：

- 网页默认保存为**清洗后的 Markdown 快照**（`<main>`/`<article>` 正文转 Markdown，附标题、来源 URL、获取日期）；**不必转 PDF**。只有真实 PDF 才存 `.pdf`；确实需要网页 PDF 才用 `kind: "pdf_snapshot"`。
- 抓取失败 / 登录墙 / 付费墙 / 版权不明：只保留真实 URL，状态写「仅在线（原因）」，**绝不伪造离线文件或标题**。
- 每份本地附件必须实际存在、非空；Markdown/PDF 内容要与标题/用途对得上（下载后抽查标题/关键词）。外链要 HTTP 可达并记录核对日期。
- 本地文件写入 `附件/`；Excel 本地链接用相对路径 `附件/...`；`附件目录` 表逐条列出本地文件点击打开、来源 URL 点击打开。

### Step 2.5 —（可选）用 Sheet 做「一页看懂」视觉海报

有 Sheet MCP（`mcp__sheet__*` + `sheet-design-guide`）时，用 Sheet 新建 design / 1400×1000 frame，写一页总览（学习闭环 + 6 模块要点 + 关键数字 + 从这里开始），`preview: final` 检查后 `exportDesign`（format png，rootId=frameId）导出 `一页看懂.png` 到学习包目录；在 spec 加：

```json
"poster": {"file": "一页看懂.png", "title": "一页看懂", "caption": "一页看懂：视觉总览海报", "display_width": 1100}
```

没有 Sheet / 导出失败：跳过海报，不阻塞 xlsx、导图与附件；builder 找不到海报文件会自动跳过「一页看懂」表。

### Step 3 — 生成 Excel 工作簿（OfficeCLI）

```powershell
python "$KIT\scripts\build_pack.py" .\学习包配置.json --out . --name "<主题>-学习包.xlsx" --verify
```

内部把工作簿操作批量交给 `officecli batch`：生成 14 表、公式（OfficeCLI 自动求值）、数据验证、条件格式、8 张原生图表、隐藏 `_答案`、内部/外部/本地超链接与「附件目录」。

同目录还会**自动生成同名 `.html` 交互学习主页**（如 `主题-学习包.xlsx` → `主题-学习包.html`）：由 `blueprint/adapters/legacy_pack.py` 转成 Learning Blueprint，再用 `blueprint/build_html.py` 渲染；不需要时给 `build_pack.py` 加 `--no-html`。转换失败只会打印 `[warn] interactive HTML skipped`，不影响已生成的 xlsx。

### Step 3.5 —（可选）生成 Word 学习手册

同一份 `学习包配置.json` 还可生成可打印的 Word 学习手册（独立于 Excel，不依赖 openpyxl）：

```powershell
python "$KIT\scripts\build_word.py" .\学习包配置.json --out . --name "<主题>-学习手册.docx"
```

内容包括：封面与使用说明、6 模块学习路线表、前测 15 题（留答题线）、实战任务与数据表、图表实验室数据、概念图解、速查、资源链接、附件目录、后测 15 题、错题复盘表、间隔复习打卡表、全部答案解析。由 OfficeCLI `docx` Markdown 导入生成原生可编辑 Word 段落/标题/表格；完成后可用 `officecli validate` 检查。

### Step 3.6 —（可选）生成 PPT 学习汇报

用同一份 spec 生成 20 页可编辑 PPT 学习汇报（原生形状与 OfficeCLI 图表）：

```powershell
python "$KIT\scripts\build_ppt.py" .\学习包配置.json --out . --name "<主题>-汇报.pptx"
```

页面包括封面、学习闭环、学习路线、6 个模块逐页精讲、2 页概念图解、柱形图/饼图、实战任务、速查、资源链接、2 页共 6 题课堂小测、间隔复习计划与收尾页；内容来自 `modules / concept_diagrams / chart_lab / practice / formulas / resources / pretest`。生成后跑 `officecli validate` / `view issues`，目标 0 issue。

### Step 3.7 — 交互式学习主页 HTML（自动生成，可单独重跑）

`build_pack.py` 默认已在 xlsx 同目录生成 `<同名>.html`。若需要换文件名、只重跑 HTML（例如改了 spec 没重建 xlsx），执行：

```powershell
python "$KIT\scripts\build_interactive_html.py" .\学习包配置.json --out . --name "<主题>-交互学习.html"
```

- 单文件离线，无外部 script/link；支持诊断、练习/rubric 自评、复习、进度 localStorage 与导出/导入。
- 内容经 `legacy_pack.py` 适配：模块/前后测→节点/题目，公式、数据集、图表实验室、概念图解、附件目录、本地链接保留在 HTML「附录」视图；经典 xlsx 仍是公式/图表/附件的原始载体。
- 依赖只有随包 Python 标准库（复用 `blueprint/build_html.py` 与 `adapters/legacy_pack.py`），不需要额外安装。

### Step 4 — 校验（必须）

```powershell
python "$KIT\scripts\verify_pack.py" ".\<主题>-学习包.xlsx"
```

完成标准：`VERIFY_PASS`；核心 14 表齐全（有海报时另有「一页看懂」表，`poster_sheet=yes images=1`）；`_答案` 隐藏；本地链接目标存在；`attachments=总数 (local_offline=离线数, url_only=仅在线数)`；离线附件文件非空。`verify_pack.py` 通过 OfficeCLI 读回并检查结构、图表、验证、超链接、附件与 `officecli validate`。

**公式与版式检查**：OfficeCLI 写入时会计算公式并自动求值；交稿前跑 `officecli validate <xlsx>` 与 `officecli view <xlsx> issues`，应为 0 errors / 0 issues。若本机 WPS/Excel 打开后公式显示为空，按 F9 / Ctrl+Alt+F9 重算；需要缓存值落盘时仍可用 WPS COM 重算一次：

```powershell
$app = New-Object -ComObject Ket.Application
$app.Visible = $false; $app.DisplayAlerts = $false
$wb = $app.Workbooks.Open((Resolve-Path ".\<主题>-学习包.xlsx").Path)
$app.CalculateFull(); $wb.Save(); $wb.Close($false); $app.Quit()
```

- 未作答的判定 / 解析 / 任务结果为空是预期；选项/图解里的 `#VALUE!`、`#DIV/0!` 是普通文本，不算公式错误。
- 有 LibreOffice 时可用 xlsx 技能的 `scripts/recalc.py`；没有就只提示。
- 外链另用 `curl` 核对并记录日期；附件条目中的 URL 也算外链，同一 URL 可复用资源表的核对结果。

### Step 5 — 生成思维导图 HTML

```text
mcp__mindlm__export_mindmap(
  markdown=<思维导图提纲.md 内容>, title="<主题> · 学习地图",
  outputPath="<同目录>/<主题>-学习地图.html",
  offline=true, toolbar=true, initialExpandLevel=-1, overwrite=true
)
```

检查：单文件离线（无外部 `<script src>`/`<link href>`）、可打开、节点不截断。没有 Mindlm 时就只交付提纲并说明。

### Step 6 — 使用说明与交付

写同目录 `使用说明.md`：文件清单（含 `附件/`、交互学习 HTML）、7 步用法、工作表地图（含 `附件目录`）、附件真实性与核对说明、使用注意（黄色填写 / 绿色判定 / 隐藏答案表 / WPS 内部链接可正常跳转 / 本地相对链接 / 重算）、重新生成命令（含 fetch/build/verify/build_interactive_html）、来源与核对日期。

最终回复：产物路径（xlsx、交互 HTML、导图等）、表/图表/附件/链接数量、校验结果、先做「02 诊断自测」、前测前别看 `_答案`。

### Step 7 —（可选）最后打包 zip

用户要打包/分享时，在所有产物与文档完成后执行（先问用户或用户已要求）：

```powershell
python "$KIT\scripts\package_zip.py" . --folder-name "<主题>-学习包"
```

完成标准：`ZIP_PASS`；zip 内含顶层文件夹 `<主题>-学习包/`（xlsx / 交互 HTML / 导图 HTML / 海报 PNG / 附件 / 说明 / spec），已自动排除 `~$*.xlsx` 临时锁文件、旧 zip、`__pycache__`、`.bak`。

## 回归测试（改生成器/校验器后必跑）

```powershell
$KIT = "$env:USERPROFILE\.agents\skills\learn-kit"
python "$KIT\scripts\regression.py"
```

- 基础分支（无海报）：临时目录用回归夹具 `examples/excel-pack.json` 构建、补两个本地链接占位文件、跑 `verify_pack.py`，断言 14 表、8 图表、298 公式、69 超链接（38 内部 / 15 外链 / 4 本地）、6 组数据验证、12 条附件（全 URL）、`_答案` 隐藏、`poster_sheet=no`；同时断言自动生成的 `regression.html` 存在且为单文件（无 `__BLUEPRINT__` 占位、无外部 `script src`/`link`）。
- 海报分支：临时生成最小 PNG 作为 `poster.file` 再构建，断言 15 表、71 超链接（40 内部 / 15 外链 / 4 本地）、`poster_sheet=yes images=1`；随后跑 `package_zip.py` 断言 `ZIP_PASS` 且 zip 内含 xlsx 与海报。
- 负例：删掉基础分支的本地链接占位文件后重跑 `verify_pack.py`，必须失败（`PROBLEMS` / `local link target missing`）。
- 不联网、不依赖 WPS/Excel，不覆盖附件抓取与 WPS/Excel COM 重算；输出 `LEARNKIT_REGRESSION_PASS` 才算通过。
- 如果改动是有意改变基线，先确认新结果，再更新 `scripts/regression.py` 的 `GOLDEN_BASE` / `GOLDEN_POSTER` 指标。

## 换主题 / 复用

1. 从 `examples/git-pack.json` 复制一个非 Excel 主题（或复制回归夹具 `examples/excel-pack.json` 并把主题/内容全部换掉）→ `学习包配置.json`；提纲参考 `examples/excel-outline.md`，附件计划参考 `examples/excel-attachments-plan.json`。
2. 改 `slug/title/subtitle/modules/pretest/posttest/...` 与提纲；模块 `name` 与题目 `module` 保持一致。
3. 按上述流程：收集附件 → build（OfficeCLI）→ verify → `officecli validate/view issues`（必要时 WPS/Excel 重算）→ 导图 → 使用说明。

## 附件目录（生成器固定布局）

列：编号 / 模块 / 标题 / 类型 / 本地文件（点击打开）/ 来源 URL（点击打开）/ 用途 / 获取日期 / 大小 / 状态。状态：`离线可用` / `仅在线` / `文件缺失`。表底统计共 N 条、离线可用、仅在线、文件缺失；`00 开始` 有「附件目录」跳转。

## 排障速查

| 症状 | 原因 | 解法 |
| --- | --- | --- |
| WPS 点内部链接报「无法打开指定的文件」 | 内部链接写成外部地址 | 用 `#'Sheet'!A1` 形式（生成器已处理；WPS 识别为内部锚点并可跳转） |
| Excel/WPS 报修复或打不开 | spec 文本以 `=` 开头被当公式 | 生成器对文本字段使用 `type=string`；新增文本字段也要强制文本 |
| 公式单元格 `#NAME?` / `#VALUE!` | 真公式写错或误把文本当公式 | 用 `verify_pack.py` / `officecli view <xlsx> issues` 查；修 spec 或公式 |
| 仪表盘 / 得分全 0 或空白 | 前测/后测/学习路线未填 | 先做「02 诊断自测」→「01 学习路线」→「09 后测」 |
| 网页附件变成空/很短 | 页面是 JS 渲染 / 反爬 / 抽取失败 | 换官方可读页面；或用 `kind: "pdf_snapshot"` 浏览器打印；再不行只留真实 URL，不伪造 |
| 附件脚本抓取失败 | TLS 抖动 / 超时 | URL 探测与网页抓取自动重试 3 次；单条失败可只保留该条计划重跑（按 id 合并回 spec）；必要时 `--proxy` |
| 某附件只有 URL | 登录墙 / 费用 / 版权 / 抓取失败 | 状态标「仅在线（原因）」；可改用其它公开来源 |
| 没有「一页看懂」表 | 没放 `一页看懂.png`、spec 没有 `poster` | 把导出的 PNG 放到 xlsx 同目录并写 `poster.file`；生成器可直接嵌入 PNG |
| zip 里混入临时文件 | 打包时未过滤 | 用 `package_zip.py`（自动排除 `~$*`、旧 zip、`__pycache__`、`.bak`） |
| 本地附件点不开 | 相对路径目标不存在 / 被策略拦截 | 整个文件夹一起移动；`verify_pack.py` 会检查本地文件存在；安全策略拦截时手动打开 |
| `fetch_attachments.py` 报缺 bs4/markdownify | 没跑 `/set-excel` 或 markitdown 缺失 | 先 `/set-excel`；或临时只用 `kind: "url"` / `pdf_snapshot` |
| `officecli` 找不到 / 版式检查报 error | 没装 OfficeCLI 或不是 OfficeCLI 生成 | 先 `/set-officecli`；重跑 build/verify；`officecli validate` 与 `view issues` 应为 0 |

## 回滚 / 卸载

- 学习包产物独立目录（如 `<产物目录>`）：删目录即删产物。
- `附件/` 可单独删除；删除后 `附件目录` 状态会变「文件缺失」，重跑 verify 会报告。
- 删除 skill：删各 agent 技能目录下的 `learn-kit`；仓库登记走 `/skill-curator` 同步三处。

## 来源与样例基线

- 回归夹具：`examples/excel-pack.json`（Excel 主题，仅作夹具）；通用非 Excel 示例：`examples/git-pack.json`。
- OfficeCLI 基线：基础 14 表 / 69 超链接（38 内部 / 15 外链 / 4 本地）/ 298 公式 / 6 组验证 / 12 附件；海报分支 15 表 / 71 超链接 / `poster_sheet=yes images=1`；8 图表；基础与海报 `officecli validate` 通过、`view issues` 0 issue、`regression.py` PASS。
- 样例文件：`examples/excel-pack.json`、`examples/excel-outline.md`、`examples/excel-attachments-plan.json`、`examples/excel-README.md`、`examples/git-pack.json`。
