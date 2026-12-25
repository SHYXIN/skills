# QA Report · Git 分支合并：从提交到安全撤销

- Blueprint: `git-branch-merge`
- Source pack: `git-branching`
- Checked: 2026-12-25
- Result: **PASS**

## Gates

| Gate | Result | Detail |
| --- | --- | --- |
| 结构 / 引用 / 前置 DAG / 覆盖 | PASS | schema + refs + coverage |
| 来源快照 / URL / hash / 许可说明 | PASS | 6 sources verified |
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
| S1 | url | 200 | 14819 | `2e26140bcad9` | CC BY-NC-SA 3.0（Pro Git） |
| S2 | url | 200 | 19946 | `524b805ed873` | GPL-2.0（Git 项目） |
| S3 | url | 200 | 54717 | `29152f949768` | GPL-2.0（Git 项目） |
| S4 | url | 200 | 17663 | `432ca3fc8221` | GPL-2.0（Git 项目） |
| S5 | url | 200 | 15985 | `02b567c83560` | GPL-2.0（Git 项目） |
| S6 | url | 200 | 140197 | `f14d68ea4342` | GPL-2.0（Git 项目） |

## Coverage matrix

| Node | Items | Activities | Sources |
| --- | --- | --- | --- |
| N1 · 提交与三个区域 | Q1, Q2, Q9 | A1 | S1, S2, S6 |
| N2 · 分支创建与切换 | Q3, Q4, Q10 | A1 | S1, S2 |
| N3 · 合并与冲突解决 | Q5, Q7, Q11 | A2 | S1, S3 |
| N4 · 安全撤销：restore / revert / reset | Q6, Q8 | A3 | S1, S4, S5 |

## Errors

- none

## Warnings

- none
