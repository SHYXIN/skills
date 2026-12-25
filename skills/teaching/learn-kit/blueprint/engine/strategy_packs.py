#!/usr/bin/env python3
"""Knowledge-type strategy packs for learn-kit-blueprint.

A strategy pack is a pattern-specific teaching sequence: which activity
patterns to use, which assessment phases belong to each stage, and where the
spaced-review queue sits. The same engine runs all packs; only the sequence
of learning experiences changes by primary_pattern.
"""
from __future__ import annotations

from typing import Any

STRATEGY_PACKS: dict[str, dict[str, Any]] = {
    "concept": {
        "name": "概念理解：诊断 → 示例建模 → 解释/提取 → 迁移 → 复习",
        "stages": [
            {"id": "diagnose", "title": "诊断盲区", "purpose": "先暴露对概念的错误直觉",
             "item_phases": ["diagnostic"], "activity_patterns": []},
            {"id": "model", "title": "示例建模", "purpose": "用 worked example 建立正确心智模型",
             "item_phases": [], "activity_patterns": ["worked_example"]},
            {"id": "explain", "title": "解释与提取", "purpose": "通过解释/检索巩固理解",
             "item_phases": ["practice"], "activity_patterns": ["explain_back", "retrieval_practice"]},
            {"id": "transfer", "title": "迁移应用", "purpose": "在新情境中应用并暴露剩余误解",
             "item_phases": ["transfer", "posttest"], "activity_patterns": ["performance_task", "project"]},
            {"id": "review", "title": "间隔复习", "purpose": "按 1/3/7/14 天队列回访", "review": True},
        ],
    },
    "procedure": {
        "name": "程序操作：诊断 → 引导练习 → 独立练习 → 错误分析 → 表现任务 → 复习",
        "stages": [
            {"id": "diagnose", "title": "诊断已有经验", "purpose": "找出步骤与术语缺口",
             "item_phases": ["diagnostic"], "activity_patterns": []},
            {"id": "guided", "title": "引导练习", "purpose": "在示范与提示下走通操作步骤",
             "item_phases": ["practice"], "activity_patterns": ["worked_example", "guided_practice"]},
            {"id": "independent", "title": "独立练习", "purpose": "脱离提示完成操作并检查结果",
             "item_phases": ["posttest"], "activity_patterns": ["independent_practice"]},
            {"id": "error", "title": "错误分析", "purpose": "区分命令/步骤的适用场景与风险",
             "item_phases": [], "activity_patterns": ["error_analysis"]},
            {"id": "performance", "title": "表现任务", "purpose": "完成一个真实的小任务",
             "item_phases": ["transfer"], "activity_patterns": ["performance_task", "project"]},
            {"id": "review", "title": "间隔复习", "purpose": "按 1/3/7/14 天队列回访", "review": True},
        ],
    },
    "language": {
        "name": "语言表达：诊断 → 范例 → 引导练习 → 输出任务 → 自评/反思 → 复习",
        "stages": [
            {"id": "diagnose", "title": "诊断语言意识", "purpose": "暴露表达与结构上的盲点",
             "item_phases": ["diagnostic"], "activity_patterns": []},
            {"id": "model", "title": "范例拆解", "purpose": "分析好例子的结构与用词",
             "item_phases": [], "activity_patterns": ["worked_example"]},
            {"id": "guided", "title": "引导练习", "purpose": "在支架下完成局部表达",
             "item_phases": ["practice"], "activity_patterns": ["guided_practice"]},
            {"id": "performance", "title": "输出任务", "purpose": "完成真实表达并接受 rubric 反馈",
             "item_phases": ["transfer"], "activity_patterns": ["performance_task", "project"]},
            {"id": "reflect", "title": "自评与反思", "purpose": "用 rubric 找优点、问题与改写",
             "item_phases": ["posttest"], "activity_patterns": ["reflection", "error_analysis"]},
            {"id": "review", "title": "间隔复习", "purpose": "按 1/3/7/14 天队列回访", "review": True},
        ],
    },
    "problem_solving": {
        "name": "问题解决：诊断 → 例题 → 引导 → 独立练习 → 迁移 → 复习",
        "stages": [
            {"id": "diagnose", "title": "诊断", "purpose": "找出题型与推理断点",
             "item_phases": ["diagnostic"], "activity_patterns": []},
            {"id": "worked_example", "title": "例题", "purpose": "观察专家如何拆题与检查",
             "item_phases": [], "activity_patterns": ["worked_example"]},
            {"id": "guided", "title": "引导练习", "purpose": "用提示阶梯完成变式",
             "item_phases": ["practice"], "activity_patterns": ["guided_practice"]},
            {"id": "independent", "title": "独立练习", "purpose": "独立选择方法并验证",
             "item_phases": ["posttest"], "activity_patterns": ["independent_practice"]},
            {"id": "transfer", "title": "迁移与错因分析", "purpose": "跨情境迁移并分析错误",
             "item_phases": ["transfer"], "activity_patterns": ["performance_task", "error_analysis"]},
            {"id": "review", "title": "间隔复习", "purpose": "按 1/3/7/14 天队列回访", "review": True},
        ],
    },
    "project": {
        "name": "项目实践：诊断 → 案例 → 项目里程碑 → 复盘 → 复习",
        "stages": [
            {"id": "diagnose", "title": "诊断", "purpose": "明确起点与资源缺口",
             "item_phases": ["diagnostic"], "activity_patterns": []},
            {"id": "example", "title": "案例拆解", "purpose": "看一个可迁移的完整案例",
             "item_phases": [], "activity_patterns": ["worked_example"]},
            {"id": "project", "title": "项目实践", "purpose": "在真实任务中整合知识",
             "item_phases": ["practice"], "activity_patterns": ["project", "performance_task"]},
            {"id": "reflect", "title": "复盘", "purpose": "基于 rubric 复盘与改进",
             "item_phases": ["posttest", "transfer"], "activity_patterns": ["reflection", "error_analysis"]},
            {"id": "review", "title": "间隔复习", "purpose": "按 1/3/7/14 天队列回访", "review": True},
        ],
    },
    "mixed": {
        "name": "混合策略：诊断 → 示例 → 练习 → 迁移 → 复习",
        "stages": [
            {"id": "diagnose", "title": "诊断", "purpose": "暴露盲区",
             "item_phases": ["diagnostic"], "activity_patterns": []},
            {"id": "model", "title": "示例", "purpose": "建立模型",
             "item_phases": [], "activity_patterns": ["worked_example"]},
            {"id": "practice", "title": "练习", "purpose": "在支架下练习",
             "item_phases": ["practice"], "activity_patterns": ["guided_practice", "independent_practice", "retrieval_practice", "explain_back"]},
            {"id": "transfer", "title": "迁移", "purpose": "在新任务中应用",
             "item_phases": ["transfer", "posttest"], "activity_patterns": ["performance_task", "error_analysis", "project"]},
            {"id": "review", "title": "间隔复习", "purpose": "按 1/3/7/14 天队列回访", "review": True},
        ],
    },
}


def get_strategy_pack(primary_pattern: str | None) -> dict[str, Any]:
    return STRATEGY_PACKS.get(str(primary_pattern or "mixed"), STRATEGY_PACKS["mixed"])


def build_learning_flow(blueprint: dict, engine=None) -> dict:
    """Instantiate a strategy pack against a blueprint's actual items/activities."""
    pattern = blueprint.get("primary_pattern", "mixed")
    pack = get_strategy_pack(pattern)
    items = blueprint.get("items") or []
    activities = blueprint.get("activities") or []
    stages = []
    for spec in pack["stages"]:
        if spec.get("review"):
            stage = {
                "id": spec["id"], "title": spec["title"], "purpose": spec["purpose"],
                "item_ids": [], "activity_ids": [], "review": True,
            }
        else:
            phases = set(spec.get("item_phases") or [])
            patterns = set(spec.get("activity_patterns") or [])
            stage = {
                "id": spec["id"], "title": spec["title"], "purpose": spec["purpose"],
                "item_ids": [i.get("id") for i in items if i.get("phase") in phases],
                "activity_ids": [a.get("id") for a in activities if a.get("pattern") in patterns],
                "review": False,
            }
        stage["empty"] = not stage["item_ids"] and not stage["activity_ids"]
        stages.append(stage)
    flow = {
        "blueprint_id": blueprint.get("id"),
        "primary_pattern": pattern,
        "pack_name": pack["name"],
        "stages": stages,
    }
    if engine is not None:
        flow["review_queue"] = engine.review_queue()
    return flow
