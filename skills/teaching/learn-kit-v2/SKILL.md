---
name: learn-kit-v2
description: "把任意知识/技能做成可学会的学习包：先写 Learning Blueprint（能力节点、前置、盲区、掌握证据、测验/rubric、活动、来源、复习策略），用来源流水线抓取真实资料并做引用/快照/答案质量质检；再用同一份蓝图生成单文件离线 HTML 交互学习主页（诊断、掌握度、学习路线、即时判分、rubric 自评、间隔复习、进度导出/导入）以及 Word 手册、PPT 讲课 deck、Excel 工作簿。支持概念/程序/语言/问题解决/项目等策略包、旧 learn-kit 学习包迁移（保留原 Excel/Word/PPT 资产并以附录保存原内容）、真实学习者试点工具。用户手动调用（/learn-kit-v2）。想把未知主题变成可诊断、可练习、可迁移、可跟踪学习效果的学习资料时用。"
disable-model-invocation: true
---

# Learn Kit v2（Learning Blueprint → 可交互学习包）

与旧 `learn-kit`（固定 6 模块 + 15 题 + Excel/Word/PPT 模板）不同：v2 的核心是 **Learning Blueprint（学习蓝图）**，输出格式只是 renderer。任何知识类型都走同一套：先测盲区 → 掌握度/路径 → 练习与反馈 → 迁移/后测 → 间隔复习。

```text
$KIT = "$env:USERPROFILE\.agents\skills\learn-kit-v2"   # 其他 agent 安装目录请替换为实际路径
```

## 何时使用

- 想把一个主题/资料做成真正能学会的学习包，而不是资料合集或固定模板。
- 需要诊断盲区、掌握度、前置依赖路径、即时判分、rubric 自评、间隔复习。
- 想给一个知识主题生成可离线打开的交互式学习主页，并配套 Word/PPT/Excel。
- 想把旧 learn-kit 学习包迁移到新模型，同时保留原有内容与资产。
- 想按教学设计流程做来源核实、题目质量检查与真实学习者试点。

不适用：只要一份纯资料摘要/思维导图（直接用普通文档或旧 `/learn-kit`）；或任务只需生成一个 Office 文件、不需要学习闭环。

## 前置依赖

```text
Python 3.10+（引擎 / HTML 构建为纯标准库）
  - 来源流水线：jsonschema、requests、beautifulsoup4、markdownify
  - 旧包适配测试：jsonschema
OfficeCLI（Word / PPT / Excel renderer 必需；/set-officecli）
Node + Edge/Chrome（仅前端测试 web/e2e_check.py 需要，可选）
不再使用 openpyxl
```

不联网时可直接使用随 skill 附带的 `sources/` 快照与 `grounded/` 蓝图；重新抓取时才需要 `fetch`。

## 文件地图

| 路径 | 作用 |
| --- | --- |
| `learning-blueprint.schema.json` | 蓝图 schema：goals/nodes/items/activities/sources/review_policy/appendices |
| `blueprints/` | 3 份真实试点蓝图（GPU 概念 / Git 程序 / 英语写作） |
| `authoring/pipeline.py` | 来源抓取快照 + QA 门槛 + 发布到 `grounded/`、`reports/` |
| `authoring/source_packs/` | 来源清单（URL/本地文件、许可、使用说明） |
| `build_html.py` + `web/` | 单文件交互式 HTML 学习主页 |
| `engine/` | 无头学习引擎（判分、掌握度、诊断、路径、复习、策略包）与测试 |
| `renderers/` | `render_word.py` / `render_ppt.py` / `render_xlsx.py` |
| `adapters/` | 旧 `学习包配置.json` → v2 蓝图适配器与测试 |
| `examples/legacy/` | 旧版 Excel / GPU 学习包配置样例 |
| `dist/` | 示例产物：3 个 HTML + Word/PPT/Excel |
| `adapted/` | 旧包迁移后的蓝图与 HTML |
| `grounded/`、`reports/` | 通过质检的蓝图、QA 报告、引用抽查、来源快照 manifest |
| `sources/` | 真实来源快照（带来源、日期、许可、hash） |
| `pilot/` | 学习者试点计划、分析工具、自动演练报告与迭代记录 |

## 工作流

### Step 1 — 定义 Learning Blueprint

读 `learning-blueprint.schema.json` 和 `examples/legacy/`，在 `blueprints/<id>.json` 写蓝图：

- `nodes`：能力节点；每个节点有可观察 `objective`、`evidence`、`prerequisites`、`misconceptions`、`source_ids`。
- `items`：诊断/练习/迁移/后测题；支持 `single_choice / multi_choice / numeric / short_answer / structured / code / rubric_task`；每个节点至少一个诊断题和一个正式后测/迁移题（QA 硬门槛）。
- `activities`：至少覆盖每个节点；pattern 可选 worked_example / guided_practice / explain_back / error_analysis / performance_task / project 等。
- `sources`：真实来源；`source_ids` 处处引用。`review_policy` 默认 1/3/7/14 天、阈值 0.8。
- 不把旧 `学习包配置.json` 的 6 模块/15 题/Excel 布局字段写进蓝图；`appendices` 只用于保留旧包/补充内容。
- 题目要带答案/解析；rubric 任务至少 2 个维度、每维度至少 2 级描述与权重。

### Step 2 — 来源抓取与质检

在 `authoring/source_packs/<pack>.json` 维护来源（`id` 对齐蓝图 `source_ids`；每个来源带 `license` 与 `usage_note`），然后运行：

```powershell
python "$KIT\authoring\pipeline.py" fetch --all --refetch
python "$KIT\authoring\pipeline.py" run --all
```

QA 会检查：schema、引用、前置依赖图、每个节点的诊断/正式后测覆盖、题目选项/答案/容差/关键词、rubric 完整性、活动质量、来源快照存在与 hash/URL/许可匹配。通过后发布到 `grounded/`，报告写入 `reports/<id>-qa.md`。
也可只跑单个：`qa --blueprint blueprints/x.json --pack authoring/source_packs/x.json`。若来源无法联网，保留已有 `sources/` 快照即可（QA 离线可跑）。

### Step 3 — 生成单文件 HTML 学习主页

```powershell
python "$KIT\build_html.py" --all
# 或 python "$KIT\build_html.py" blueprints\x.json --out dist --name x.html
```

产物是 `dist/<id>.html`：单文件离线、无外部依赖；含总览/学习路线/诊断/练习/后测/复习/来源/附录视图，逐题即时判分、rubric 自评、活动 checklist、localStorage 进度，以及侧栏「导出进度 / 导入进度」（试点采集用）。`file://` 直接打开；移动端适配、浅色/深色主题。

### Step 4 — 生成 Word / PPT / Excel

```powershell
python "$KIT\renderers\render_word.py" blueprints\01-gpu-memory.json --out dist --name gpu.docx
python "$KIT\renderers\render_ppt.py" blueprints\01-gpu-memory.json --out dist --name gpu.pptx
python "$KIT\renderers\render_xlsx.py" blueprints\01-gpu-memory.json --out dist --name gpu.xlsx
```

三者均由 OfficeCLI 生成，尊重蓝图作为唯一内容源；用 `officecli validate` / `officecli view ... issues` 检查。当前示例产物在 `dist/`。

### Step 5 — 迁移旧学习包

```powershell
python "$KIT\adapters\legacy_pack.py" ".\学习包配置.json" --out "$KIT\adapted\legacy-xxx.json"
python "$KIT\build_html.py" "$KIT\adapted\legacy-xxx.json" --out "$KIT\adapted"
```

映射：模块→nodes、前后测→items、模块任务/实战任务→activities/items、资源→sources；公式速查、数据集与任务、图表实验室、概念图解、附件目录、本地链接→`appendices`（HTML「附录」视图显示）。旧包原有 Excel/Word/PPT 资产无需改动。

### Step 6 — 真实学习者试点

1. 阅读 `pilot/PILOT-PLAN.md`，找 5–10 位学习者按 30–60 分钟流程执行。
2. 学习者用 HTML 侧栏「导出进度」提交 JSON；`pilot/pilot.py` 直接分析（支持导出包装 JSON 或原始 state）：
   ```powershell
   python "$KIT\pilot\pilot.py" --blueprint "$KIT\blueprints\01-gpu-memory.json" --state .\learner01.json --label learner01
   ```
3. 看报告中的诊断节点覆盖、前测/学后/正式后测掌握度、盲区闭合、完成度、复习队列；按 `pilot/PILOT-PLAN.md` 的规则迭代内容/复习节奏/rubric。
4. 自动演练（非真人数据）：`python "$KIT\pilot\run_dry_pilot.py"`；报告在 `pilot/reports/pilot-dry-run-*.md`，迭代记录见 `pilot/ITERATION-01.md`、`ITERATION-02.md`。

## 验证清单

```powershell
python "$KIT\validate_blueprints.py"                         # 蓝图 schema/引用/覆盖
python "$KIT\authoring\pipeline.py" run --all                # 来源 QA 门槛
python "$KIT\engine\test_engine.py"                          # Python 引擎测试
node "$KIT\web\test_engine_core.js"                           # JS 引擎测试
python "$KIT\web\e2e_check.py"                               # Edge/Chrome CDP 交互测试
python "$KIT\adapters\test_legacy.py"                        # 旧包适配测试
```

`pilot/pilot.py` 可对任意导出的学习者 JSON 生成 `pilot/reports/pilot-<label>-<id>.md`。

## 硬规则 / 常见坑

- **单一内容源**：内容只在蓝图；不要为 Word/PPT/Excel 复制学习内容；renderer 只负责展示。
- **诊断与正式后测覆盖**：每个节点至少 1 个诊断题 + 1 个正式后测/迁移题；否则 QA 失败，盲区图/前后测会残缺。
- **来源可追溯**：每个节点/题目/活动都要 `source_ids`；来源必须有真实 URL/快照、许可与使用说明；不要编造引用或把摘要当全文。
- **开放任务别伪装自动判分**：rubric 任务要提供标准/级别/权重，并说明分数来自自评/互评/教师；不要只出选择题。
- **本地优先**：HTML 不联网、不收集个人信息；进度仅 localStorage；导出需学习者主动操作。
- **自动演练 ≠ 真人证据**：试点结论必须来自真实学习者；dry-run 只用于冒烟与发现覆盖缺口。
- **不要覆盖旧 learn-kit**：v2 是新 skill；旧 `/learn-kit` 的 Excel/Word/PPT 资产保持可用；迁移用 adapter。

## 当前状态与边界

- 已有 3 份来源落地并通过 QA 的试点蓝图（GPU 概念 / Git 程序 / 英语语言）与单文件 HTML、Word、PPT、Excel 示例；2 份旧学习包已迁移并可打开 HTML。
- 真实 5–10 人学习者试点尚未进行（需要人）；试点工具、导出/导入、分析脚本已就绪。
- Word 的 `view issues` 可能仍有首行缩进/中英文标点等风格提示；`validate` 通过。
- `dist/`、`adapted/`、`sources/` 是随 skill 的示例/离线资料；自定义主题时请在副本或自己的目录中工作，避免覆盖示例。
