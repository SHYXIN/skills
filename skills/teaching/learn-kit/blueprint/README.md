# learn-kit 学习蓝图 · 蓝图模式开发说明

本文件是 learn-kit skill 内部 **学习蓝图（blueprint）模式**的开发/验证说明；统一运行规则见上一级 ../SKILL.md，blueprint 详细用法见 GUIDE.md。

```powershell
$BLUEPRINT = "$env:USERPROFILE\.agents\skills\learn-kit\blueprint"
```

## Development notes

A fresh, domain-agnostic learning core for learn-kit. It deliberately does **not**
inherit the current Excel/Word/PPT fixed layout or the "6 modules + 15 questions"
template. Formats will be renderers; this folder defines the shared learning model.

## Files

- `learning-blueprint.schema.json` — JSON Schema Draft 2020-12: goals, capability
  nodes (type, prerequisites, misconceptions, evidence), assessment items
  (choice / numeric / short answer / code / rubric task), learning activities,
  sources and review policy.
- `blueprints/01-gpu-memory.json` — concept/principle pilot: GPU memory capacity,
  bandwidth, quantization, Prefill/Decode.
- `blueprints/02-git-branching.json` — procedure pilot: commits, branches,
  merge/conflict handling and safe undo.
- `blueprints/03-english-topic-sentence.json` — language/expression pilot:
  topic sentences, supporting details, rubric-based revision.
- `validate_blueprints.py` — schema validation plus cross-reference checks:
  prerequisite DAG, item/activity coverage, source references and answer keys.

## Validate

```powershell
python $BLUEPRINT\validate_blueprints.py
```

Expected: `BLUEPRINTS_PASS`.

## Headless learning engine (step 2)

- `engine/learning_engine.py` — pure-Python, UI-free engine:
  `grade_item()` (single/multi choice, numeric, short answer/keywords, rubric),
  per-node mastery, diagnostic blind spots, prerequisite-aware `path()`,
  1/3/7/14-day `review_queue()` and review pass/fail rescheduling; state is
  plain JSON.
- `engine/test_engine.py` — 11 tests across all three pilot blueprints.

```powershell
python $BLUEPRINT\engine\test_engine.py
```

Expected: `Ran 11 tests ... OK`.

## Protocols + strategy packs (step 3)

- **Assessment protocols**: auto (`single_choice`, `multi_choice`, `numeric`,
  `short_answer`), semi-auto (`structured` with equals/contains/regex checks on
  JSON output; `code` with injected `code_runner`) and `rubric_task`
  (criteria/levels, caller/AI/self/peer scores).
- **Activity patterns**: worked example, guided/independent/retrieval practice,
  explain-back, error analysis, performance task, reflection, project.
- `engine/strategy_packs.py` — `STRATEGY_PACKS` for `concept`, `procedure`,
  `language`, `problem_solving`, `project`, `mixed`; `build_learning_flow()`
  maps a blueprint's actual items/activities into a distinct stage sequence:
  - concept: diagnose → model → explain → transfer → review
  - procedure: diagnose → guided → independent → error → performance → review
  - language: diagnose → model → guided → performance → reflect → review
- Tests also cover structured checks, code runner protocol and distinct
  strategy-pack flows over all three pilot blueprints.

## Single-file interactive HTML homepage (step 4)

- `build_html.py --all` inlines blueprint JSON + CSS + JS core + UI into three
  standalone files under `dist/`:
  - `dist/gpu-vram-bandwidth.html`
  - `dist/git-branch-merge.html`
  - `dist/english-topic-sentence.html`
- Each file works via `file://` with no network or server: sidebar navigation,
  overview progress/pre-post comparison, roadmap, module activities with
  checklist persistence, diagnostic/practice/posttest with instant feedback,
  rubric self-scoring, spaced review actions and sources. State lives in
  `localStorage` (`learnkit-blueprint:<blueprint id>`); theme is light/dark with
  `prefers-color-scheme` and a manual toggle.
- Frontend core is `web/engine_core.js` (mirrors the Python engine) tested with
  Node; `web/e2e_check.py` drives Edge headless via CDP through a full GPU
  learning flow, persistence, review and mobile overflow checks.

```powershell
python $BLUEPRINT\build_html.py --all
node $BLUEPRINT\web\test_engine_core.js
python $BLUEPRINT\web\e2e_check.py
```

Expected: `JS_CORE_TESTS_PASS` and `HTML_E2E_PASS`.

## Trusted source → blueprint pipeline (step 5)

- `authoring/source_packs/*.json`: source manifests for the three pilots with
  URL or local snapshot path, license and usage note.
- `authoring/pipeline.py fetch --all`: fetches/snapshots sources into
  `sources/<pack>/S*.md` with provenance headers and `manifest.json` (sha256,
  origin, HTTP status, chars, license, usage note).
- `authoring/pipeline.py run --all`: runs the quality gates and, when passing,
  releases blueprints into `grounded/` plus per-blueprint reports in `reports/`.
  Gates cover schema/refs/prerequisite DAG, source snapshot/hash/URL/license,
  citation coverage (nodes/items/activities/explain), choice distractor quality,
  numeric/short-answer checks, rubric completeness and activity quality.
- `reports/spot-check.md`: manual claim-level spot check of the three domains.

```powershell
python $BLUEPRINT\authoring\pipeline.py fetch --all --refetch
python $BLUEPRINT\authoring\pipeline.py run --all
```

Expected: 3 × `[qa] ... PASS` and files under `grounded/` + `reports/`.

## Renderers + legacy adapter (step 6)

- **Word renderer** `renderers/render_word.py`: one blueprint → printable `.docx`
  via OfficeCLI Markdown import (goals, node roadmap, activities, tests, answer
  key, sources, appendices). Example:
  `dist/gpu-vram-bandwidth.docx` (validate passed).
- **PPT renderer** `renderers/render_ppt.py`: blueprint → 10-slide editable
  `.pptx` (cover, roadmap, node slides, assessment preview, activities, sources
  + review, closing); `dist/gpu-vram-bandwidth.pptx` validate + 0 view issues.
- **Excel renderer** `renderers/render_xlsx.py`: blueprint → `.xlsx` with 6
  sheets (概览 / 学习路线 / 题目 / 活动 / 来源 / 附录); `dist/gpu-vram-bandwidth.xlsx`
  validate + 0 view issues.
- **Legacy adapter** `adapters/legacy_pack.py`: old `学习包配置.json` →
  Learning Blueprint. Maps modules→nodes, pre/post→items, module tasks and
  practice tasks→activities/items, resources→sources; keeps formulas, practice
  dataset/tasks, chart lab, concept diagrams, attachments and local links as
  `appendices` (new optional schema field, also rendered in the HTML "附录" view).
- `adapted/legacy-excel.json` and `adapted/legacy-gpu-hardware.json` are migrated
  from the two real legacy packs; `adapters/test_legacy.py` verifies schema,
  references, engine compatibility, original content preservation and dataset
  row coverage. `adapted/legacy-*.html` are single-file builds of them.

```powershell
python $BLUEPRINT\adapters\test_legacy.py
python $BLUEPRINT\renderers\render_word.py $BLUEPRINT\blueprints\01-gpu-memory.json --out $BLUEPRINT\dist --name gpu-vram-bandwidth.docx
python $BLUEPRINT\renderers\render_ppt.py $BLUEPRINT\blueprints\01-gpu-memory.json --out $BLUEPRINT\dist --name gpu-vram-bandwidth.pptx
python $BLUEPRINT\renderers\render_xlsx.py $BLUEPRINT\blueprints\01-gpu-memory.json --out $BLUEPRINT\dist --name gpu-vram-bandwidth.xlsx
```

Expected: `Ran 1 test ... OK`; Word renderer outputs `Validation passed`.

## Learner pilot toolkit (step 7)

- `pilot/PILOT-PLAN.md`: 30–60 minute real-learner protocol for 5–10 people,
  metrics, privacy/export notes and interview prompts. HTML sidebar has
  **导出进度 / 导入进度** JSON buttons; exported files are accepted directly by
  `pilot/pilot.py`.
- `pilot/pilot.py`: analyzes an exported state JSON against a blueprint:
  diagnostic completion/coverage, pre vs post-all and formal post mastery,
  blind-spot closure, item/activity completion, review queue and per-node table.
- `pilot/run_dry_pilot.py`: automated simulated dry-run for all three pilot
  domains (GPU + Git + English) with reports in
  `pilot/reports/pilot-dry-run-*.md` (clearly **not human data**).
- `pilot/ITERATION-01.md`: findings from the dry-run and the first UI change
  (post evidence now includes practice + posttest + transfer; formal-post
  coverage remains reported separately).

```powershell
python $BLUEPRINT\pilot\run_dry_pilot.py
```

Real learners still need to be recruited per `pilot/PILOT-PLAN.md`; the
automated dry-run is only an alpha smoke test.

## Design rules

- Learning model only: no `xlsx/docx/pptx` layout fields, no fixed question count.
- Every node has an observable objective, evidence, assessment and activity.
- Auto-gradable items and rubric tasks coexist; rubric tasks carry criteria/levels.
- Sources are first-class and must be referenced.
- The next step is a headless learning engine (diagnosis → mastery → path →
  spaced review) and then the single-file interactive HTML client.
