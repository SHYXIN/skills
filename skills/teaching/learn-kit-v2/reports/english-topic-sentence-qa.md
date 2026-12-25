# QA Report · 英语写作：写出清晰的主题句与支撑段落

- Blueprint: `english-topic-sentence`
- Source pack: `english-topic-sentence`
- Checked: 2026-12-25
- Result: **PASS**

## Gates

| Gate | Result | Detail |
| --- | --- | --- |
| 结构 / 引用 / 前置 DAG / 覆盖 | PASS | schema + refs + coverage |
| 来源快照 / URL / hash / 许可说明 | PASS | 3 sources verified |
| 诊断节点覆盖 | PASS | every node has a diagnostic item |
| 正式后测/迁移节点覆盖 | PASS | every node has a formal posttest/transfer item |
| 引用覆盖 / 可追溯 | PASS | all nodes/items/activities cite sources |
| 选择题干扰项质量 | PASS | options unique/non-empty, key valid |
| 数值 / 简答题答案质量 | PASS | numeric tolerance + short-answer keywords |
| Rubric 完整性 | PASS | criteria/weights/levels/descriptors valid |
| 活动设计质量 | PASS | duration/feedback/nodes present |
| 总质检 | PASS | all gates passed |

## Sources

| ID | Origin | Status | Chars | SHA256 | License |
| --- | --- | --- | --- | --- | --- |
| S1 | url | 200 | 6077 | `01c88ce3f801` | Purdue OWL 使用条款（仅学习摘录） |
| S2 | url | 200 | 4119 | `d852f19bc4a1` | UNC Writing Center 使用条款（仅学习摘录） |
| S3 | url | 200 | 7640 | `f78d230fee94` | CC BY-SA 4.0 |

## Coverage matrix

| Node | Items | Activities | Sources |
| --- | --- | --- | --- |
| N1 · 主题句的作用与位置 | Q1, Q2, Q9 | A1 | S1, S2, S3 |
| N2 · 写出清晰的主题句 | Q3, Q4, Q10 | A1, A2 | S1, S2, S3 |
| N3 · 支撑细节与段落连贯 | Q5, Q6 | A3 | S1, S2 |
| N4 · 修改与自评 | Q7, Q8 | A3 | S2, S3 |

## Errors

- none

## Warnings

- none
