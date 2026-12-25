# QA Report · 显卡显存与带宽：装得下吗，吐得快吗

- Blueprint: `gpu-vram-bandwidth`
- Source pack: `gpu-hardware`
- Checked: 2026-12-25
- Result: **PASS**

## Gates

| Gate | Result | Detail |
| --- | --- | --- |
| 结构 / 引用 / 前置 DAG / 覆盖 | PASS | schema + refs + coverage |
| 来源快照 / URL / hash / 许可说明 | PASS | 5 sources verified |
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
| S1 | url | 200 | 129170 | `d80eeb626e96` | CC BY-SA 4.0 |
| S2 | url | 200 | 6095 | `09ed00b1885a` | 来源网站条款（仅学习摘录） |
| S3 | url | 200 | 28057 | `8de1326ce80e` | 来源网站条款（仅学习摘录） |
| S4 | url | 200 | 86477 | `cf15097ff920` | CC BY-SA 4.0 |
| S5 | url | 200 | 10338 | `5b0d8b865769` | MIT |

## Coverage matrix

| Node | Items | Activities | Sources |
| --- | --- | --- | --- |
| N1 · 显存容量：模型装得下吗 | Q1, Q2, Q9 | A1, A3 | S1, S2, S3 |
| N2 · 显存带宽：生成有多快 | Q3, Q4, Q10 | A2, A3 | S1, S4 |
| N3 · 量化：用精度换容量 | Q5, Q7, Q11 | A1, A3 | S2 |
| N4 · Prefill 与 Decode：两种瓶颈 | Q6, Q8 | A2, A3 | S1, S3, S4 |

## Errors

- none

## Warnings

- none
