---
name: learn-kit
description: "学习包生成器（一个 skill，两种模式，默认速通包）：**速通包（sprint，默认）**把任意主题做成固定 6 模块 + 15 前测/15 后测的 Excel 学习包，并自动补一份单文件交互式学习主页 HTML（另可选 Word 手册、PPT 汇报、思维导图、海报、真实附件与 zip）；**学习蓝图（blueprint）**用 Learning Blueprint 定义能力节点/诊断/练习/掌握证据/来源，生成单文件交互 HTML、Word/PPT/Excel，支持来源质检、旧包迁移与真实学习者试点。用户手动调用（/learn-kit）；未指定时走速通包，明确需要蓝图能力时切学习蓝图。想把主题做成可自测、可练习、可复习、可追溯的学习资料时用。"
disable-model-invocation: true
---

# Learn Kit（速通包 + 学习蓝图）

这个 skill 内部分两种模式，**一次只走一种**，不要混用两套内容模型：

| 模式 | 适合 | 指南 | 代码/资产位置 |
| --- | --- | --- | --- |
| **速通包（sprint，默认）** | 固定 6 模块 + 15 前测 + 15 后测的 Excel 学习包；自动附单文件交互 HTML；想保留旧模板的思维导图、海报、真实附件抓取、zip、公式练习工作表 | `sprint/GUIDE.md` | 根目录：`scripts/`、`references/`、`examples/` |
| **学习蓝图（blueprint）** | 学任何知识/技能；Learning Blueprint、诊断/掌握度/路径/复习、单文件 HTML、Word/PPT/Excel、来源质检、旧包迁移、试点 | `blueprint/GUIDE.md` | `blueprint/` 子目录（引擎/HTML/渲染/流水线/pilot 等） |

```text
$KIT = "$env:USERPROFILE\.agents\skills\learn-kit"   # 其他 agent 安装目录请替换
$SPRINT = "$KIT"                                      # 速通包：scripts/、examples/、references/、sprint/GUIDE.md
$BLUEPRINT = "$KIT\blueprint"                        # 学习蓝图：独立的一套引擎/HTML/渲染/流水线
```

## Step 0 — 先选模式

- 用户说“学习任何知识 / 学一个主题 / 生成学习包 / 经典 Excel 学习包”，且未指定模式 → **默认速通包（sprint）**，直接读 `sprint/GUIDE.md` 执行；不先问模式。产出 Excel + 自动交互 HTML。
- 用户明确说“Learning Blueprint / 诊断-掌握度-路径-复习引擎 / 来源 QA 门槛 / 学习者试点 / 蓝图渲染 / 旧包迁移为蓝图” → **学习蓝图（blueprint）**，读 `blueprint/GUIDE.md` 后执行。
- 用户明确要思维导图 / 海报 / 真实附件 / 6 模块固定模板 → 速通包。
- 不要把速通包的 `学习包配置.json` 塞进学习蓝图，也不要把学习蓝图的渲染逻辑套进速通包；速通包生成时自动用 `blueprint/adapters/legacy_pack.py` + `blueprint/build_html.py` 补交互 HTML，两套仅在迁移/兼容层单向衔接。

## 前置依赖

- 两种模式都依赖 **OfficeCLI**（`/set-officecli`）：
  - 速通包：`scripts/build_pack.py`（Excel，OfficeCLI batch）、`build_word.py`、`build_ppt.py`；不再 import openpyxl。自动交互 HTML 复用随包的 `blueprint/adapters/legacy_pack.py` + `blueprint/build_html.py`（纯 Python 标准库）。
  - 学习蓝图：`blueprint/renderers/*.py`（Word/PPT/Excel）。
- 速通包还依赖：`/set-mindlm`（思维导图 HTML）；`/set-excel`（附件抓取的 bs4/markdownify、海报素材/Pillow、xlsx 技能）。
- 学习蓝图还依赖：Python 3.10+；`jsonschema`、`requests`、`beautifulsoup4`、`markdownify`（来源流水线/测试）；HTML/引擎为纯标准库；Node + Edge/Chrome 仅 `blueprint/web/e2e_check.py` 需要（可用 `LK_BROWSER` 指定浏览器）。
- 本机若 `officecli --version`、`python`、`node` 可用，可跳过对应安装步骤。

## 速通包快速入口（详见 `sprint/GUIDE.md`）

```powershell
python "$SPRINT\scripts\build_pack.py" .\学习包配置.json --out . --name "主题-学习包.xlsx" --verify
# 上面的命令会自动生成同目录的 "主题-学习包.html" 交互学习主页；不需要时加 --no-html
# 只单独生成交互 HTML：
python "$SPRINT\scripts\build_interactive_html.py" .\学习包配置.json --out . --name "主题-交互学习.html"
python "$SPRINT\scripts\verify_pack.py" ".\主题-学习包.xlsx"
python "$SPRINT\scripts\build_word.py" .\学习包配置.json --out . --name "主题-学习手册.docx"
python "$SPRINT\scripts\build_ppt.py" .\学习包配置.json --out . --name "主题-汇报.pptx"
python "$SPRINT\scripts\regression.py"
```

包含 Excel 公式/数据验证/条件格式/原生图表/隐藏答案/内部外链、自动交互学习 HTML、Word 手册、PPT、思维导图工作流、附件抓取、海报、zip。旧 `学习包配置.json` 样例在 `$SPRINT/examples/`。

## 学习蓝图快速入口（详见 `blueprint/GUIDE.md`）

```powershell
python "$BLUEPRINT\authoring\pipeline.py" run --all                      # 来源快照 + QA 门槛 → blueprint/grounded/
python "$BLUEPRINT\build_html.py" --all                                  # 单文件交互 HTML → blueprint/dist/
python "$BLUEPRINT\renderers\render_word.py" "$BLUEPRINT\blueprints\01-gpu-memory.json" --out "$BLUEPRINT\dist" --name x.docx
python "$BLUEPRINT\renderers\render_ppt.py"  "$BLUEPRINT\blueprints\01-gpu-memory.json" --out "$BLUEPRINT\dist" --name x.pptx
python "$BLUEPRINT\renderers\render_xlsx.py" "$BLUEPRINT\blueprints\01-gpu-memory.json" --out "$BLUEPRINT\dist" --name x.xlsx
python "$BLUEPRINT\validate_blueprints.py"
python "$BLUEPRINT\engine\test_engine.py"
python "$BLUEPRINT\adapters\legacy_pack.py" .\学习包配置.json --out "$BLUEPRINT\adapted\legacy-xxx.json"
```

蓝图文件地图：`blueprint/learning-blueprint.schema.json`（唯一学习模型）、`blueprint/blueprints/`（试点）、`blueprint/authoring/`（来源抓取/QA）、`blueprint/engine/`、`blueprint/web/` + `blueprint/build_html.py`、`blueprint/renderers/`、`blueprint/adapters/`、`blueprint/pilot/`。旧包迁移会用 `appendices` 保留公式、数据集、图表、概念图、附件目录等内容。

## 共用规则

- 默认走速通包；只有用户明确需要蓝图能力时才切学习蓝图，一个任务只选一种模式。
- 速通包生成时自动补交互 HTML；交互 HTML 是经典内容的衍生（公式/图表/附件在经典 xlsx 与 appendix 中保留），自定义主题时不要覆盖示例。
- 不编造事实/来源/引用；来源必须有 URL 或本地快照、许可与使用说明；题目必须有答案或 rubric。
- 速通包的回归基线见 `scripts/regression.py`；学习蓝图的硬门槛见 `blueprint/authoring/pipeline.py`（诊断节点覆盖、正式后测/迁移覆盖、引用、选项/答案、rubric、活动）。
- 学习蓝图的自动演练不是真实学习者证据；真实试点按 `blueprint/pilot/PILOT-PLAN.md` 找人执行。
- 旧学习包生成物和现有 `examples/` 不动；学习蓝图新主题在自己的目录/副本里工作，避免覆盖 skill 内示例。

## 验证

```powershell
# 速通包（可选，耗时数分钟；脚本在 skill 根）
python "$SPRINT\scripts\regression.py"

# 学习蓝图（快，全部应通过）
python "$BLUEPRINT\validate_blueprints.py"
python "$BLUEPRINT\authoring\pipeline.py" run --all
python "$BLUEPRINT\engine\test_engine.py"
node "$BLUEPRINT\web\test_engine_core.js"
python "$BLUEPRINT\adapters\test_legacy.py"
python "$BLUEPRINT\web\e2e_check.py"
```
