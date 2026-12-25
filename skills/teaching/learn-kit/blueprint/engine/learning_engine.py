#!/usr/bin/env python3
"""Headless learning engine for learn-kit-blueprint Learning Blueprints.

Pure Python, no UI/server. Covers grading, per-node mastery/diagnosis,
prerequisite-aware learning path, and spaced review queue.
"""
from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass, field
from datetime import date, timedelta
from pathlib import Path
from typing import Any


@dataclass
class GradeResult:
    item_id: str
    node: str
    kind: str
    phase: str
    score: float
    correct: bool | None
    feedback: str
    points: float = 1.0
    rubric: dict | None = None
    errors: list[str] = field(default_factory=list)

    def as_dict(self) -> dict:
        return asdict(self)


def _norm_text(value: Any) -> str:
    s = str(value or "").strip().casefold()
    s = re.sub(r"[^\w\u4e00-\u9fff\s]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def _choice_set(response: Any) -> set[str]:
    if isinstance(response, (list, tuple, set)):
        return {str(x).strip().upper() for x in response if str(x).strip()}
    parts = re.split(r"[,;\s，；]+", str(response or "").strip().upper())
    return {p for p in parts if p}


_MISSING = object()


def _get_path(data: Any, path: str) -> Any:
    """Read a small dot/bracket path from JSON data (e.g. steps[0].name)."""
    if not path:
        return data
    cur = data
    for name, idx in re.findall(r"([^.\[\]]+)|\[(\d+)\]", str(path)):
        try:
            if name:
                if isinstance(cur, list):
                    cur = cur[int(name)]
                else:
                    cur = cur[name]
            elif idx:
                cur = cur[int(idx)]
        except (KeyError, IndexError, TypeError, ValueError):
            return _MISSING
    return cur


def score_rubric(item: dict, criterion_scores: dict[str, float]) -> tuple[float, dict]:
    rubrics = item.get("rubric") or []
    total_weight = sum(float(r.get("weight", 1.0)) for r in rubrics) or 1.0
    weighted = 0.0
    details = []
    for r in rubrics:
        name = r.get("criterion", "")
        levels = r.get("levels") or []
        max_score = max([float(l.get("score", 0)) for l in levels] + [1.0]) or 1.0
        raw = float(criterion_scores.get(name, 0.0))
        raw = max(0.0, min(raw, max_score))
        weight = float(r.get("weight", 1.0))
        weighted += (raw / max_score) * weight
        details.append({"criterion": name, "raw": raw, "max": max_score, "weight": weight})
    score = weighted / total_weight
    return score, {"criteria": details}


def grade_item(item: dict, response: Any = None, *, rubric_score: float | None = None,
               rubric_scores: dict[str, float] | None = None,
               code_runner=None) -> GradeResult:
    item_id = item.get("id", "")
    node = item.get("node", "")
    kind = item.get("kind", "")
    phase = item.get("phase", "")
    points = float(item.get("points", 1.0) or 1.0)
    explain = str(item.get("explain", "")).strip()
    errors: list[str] = []

    if kind == "rubric_task":
        if rubric_scores is not None:
            score, detail = score_rubric(item, rubric_scores)
            return GradeResult(item_id, node, kind, phase, score, None,
                               f"Rubric 评分：{score:.0%}", points, detail)
        if rubric_score is not None:
            score = max(0.0, min(1.0, float(rubric_score)))
            return GradeResult(item_id, node, kind, phase, score, None,
                               f"Rubric 评分：{score:.0%}", points, {"given": score})
        raise ValueError(f"rubric_task {item_id} requires rubric_score or rubric_scores")

    if response is None or (isinstance(response, str) and not response.strip()):
        return GradeResult(item_id, node, kind, phase, 0.0, False,
                           "未作答。" + (f"参考：{item.get('answer')}" if item.get("answer") is not None else ""),
                           points, errors=["empty_response"])

    if kind == "single_choice":
        expected = str(item.get("answer", "")).strip().upper()
        given = str(response).strip().upper()
        if given and given[0] in (item.get("options") or {}):
            given = given[0]
        correct = given == expected
        return GradeResult(item_id, node, kind, phase, 1.0 if correct else 0.0, correct,
                           f"{'回答正确' if correct else '回答错误'}；正确答案：{expected}。{explain}".strip(),
                           points)

    if kind == "multi_choice":
        expected = {str(x).strip().upper() for x in (item.get("answer") or [])}
        given = _choice_set(response)
        correct = bool(given) and given == expected
        return GradeResult(item_id, node, kind, phase, 1.0 if correct else 0.0, correct,
                           f"{'回答正确' if correct else '回答错误'}；正确答案：{'、'.join(sorted(expected))}。{explain}".strip(),
                           points)

    if kind == "numeric":
        expected = float(item.get("answer"))
        tolerance = float(item.get("tolerance", 0) or 0)
        try:
            given = float(str(response).replace(",", "").strip())
        except (TypeError, ValueError):
            return GradeResult(item_id, node, kind, phase, 0.0, False,
                               f"无法解析为数字；预期 {expected:g} ± {tolerance:g}。{explain}".strip(),
                               points, errors=["invalid_number"])
        correct = abs(given - expected) <= tolerance
        return GradeResult(item_id, node, kind, phase, 1.0 if correct else 0.0, correct,
                           f"{'回答正确' if correct else '回答错误'}；预期 {expected:g} ± {tolerance:g}，你的答案 {given:g}。{explain}".strip(),
                           points)

    if kind == "short_answer":
        expected = _norm_text(item.get("answer"))
        given = _norm_text(response)
        keywords = [_norm_text(k) for k in (item.get("keywords") or []) if _norm_text(k)]
        if expected and given and (expected == given or expected in given):
            score = 1.0
        elif keywords:
            score = sum(1 for k in keywords if k in given) / len(keywords)
        else:
            score = 0.0
        correct = score >= 0.8
        return GradeResult(item_id, node, kind, phase, score, correct,
                           f"{'回答正确' if correct else '部分正确/待改进'}；参考：{item.get('answer')}。{explain}".strip(),
                           points)

    if kind == "structured":
        checks = item.get("checks") or []
        if not checks:
            return GradeResult(item_id, node, kind, phase, 0.0, False,
                               "结构化题缺少 checks 配置。", points, errors=["checks_required"])
        data = response
        if isinstance(response, str):
            try:
                data = json.loads(response)
            except json.JSONDecodeError as exc:
                return GradeResult(item_id, node, kind, phase, 0.0, False,
                                   f"结构化输出不是合法 JSON：{exc}", points, errors=["invalid_json"])
        passed_w = total_w = 0.0
        failed: list[str] = []
        for chk in checks:
            weight = float(chk.get("weight", 1.0) or 1.0)
            total_w += weight
            actual = _get_path(data, chk.get("path", ""))
            expected = chk.get("value")
            ctype = chk.get("type", "equals")
            if ctype == "equals":
                ok = actual is not _MISSING and actual == expected
            elif ctype == "contains":
                if actual is _MISSING or actual is None:
                    ok = False
                elif isinstance(actual, (list, tuple, set)):
                    ok = expected in actual
                else:
                    ok = str(expected) in str(actual)
            elif ctype == "regex":
                ok = actual is not _MISSING and re.search(str(expected), str(actual)) is not None
            else:
                ok = False
            if ok:
                passed_w += weight
            else:
                failed.append(f"{chk.get('path') or 'response'}: {ctype} {expected!r}")
        score = passed_w / total_w if total_w else 0.0
        correct = score >= 0.999
        msg = "结构化输出通过全部检查。" if correct else "结构化输出未通过检查：" + "；".join(failed)
        return GradeResult(item_id, node, kind, phase, score, correct, msg, points, errors=failed)

    if kind == "code":
        tests = item.get("tests") or []
        if not tests:
            return GradeResult(item_id, node, kind, phase, 0.0, False,
                               "代码题缺少 tests 配置。", points, errors=["tests_required"])
        if code_runner is None:
            return GradeResult(item_id, node, kind, phase, 0.0, False,
                               "代码题需要注入 code_runner(item, response) 执行测试。", points,
                               errors=["code_runner_required"])
        try:
            outcome = code_runner(item, response)
        except Exception as exc:  # noqa: BLE001
            return GradeResult(item_id, node, kind, phase, 0.0, False,
                               f"代码测试执行失败：{exc}", points, errors=["code_runner_error"])
        if not isinstance(outcome, dict):
            return GradeResult(item_id, node, kind, phase, 0.0, False,
                               "code_runner 必须返回 {passed,total,errors}。", points,
                               errors=["code_runner_invalid"])
        test_errors = [str(x) for x in (outcome.get("errors") or [])]
        passed = int(outcome.get("passed", 0))
        total = int(outcome.get("total", len(tests)) or len(tests))
        score = max(0.0, min(1.0, passed / total)) if total else 0.0
        correct = total > 0 and passed >= total
        msg = f"{'全部测试通过' if correct else '测试未全部通过'}：{passed}/{total}。{explain}".strip()
        return GradeResult(item_id, node, kind, phase, score, correct, msg, points, errors=test_errors)

    raise ValueError(f"unsupported item kind: {kind}")


class LearningEngine:
    """Stateful but headless engine; state is a plain JSON-serializable dict."""

    def __init__(self, blueprint: dict, state: dict | None = None):
        self.blueprint = blueprint
        self.nodes = {n["id"]: n for n in blueprint.get("nodes", [])}
        self.node_order = [n["id"] for n in blueprint.get("nodes", [])]
        self.items = {i["id"]: i for i in blueprint.get("items", [])}
        policy = blueprint.get("review_policy") or {}
        self.threshold = float(policy.get("mastery_threshold", 0.8))
        self.intervals = [int(x) for x in policy.get("intervals_days", [1, 3, 7, 14])]
        self.state = state or {"responses": {}, "reviews": {}, "activities": {}}
        self.state.setdefault("responses", {})
        self.state.setdefault("reviews", {})
        self.state.setdefault("activities", {})

    @classmethod
    def from_file(cls, path: str | Path, state: dict | None = None) -> "LearningEngine":
        return cls(json.loads(Path(path).read_text(encoding="utf-8")), state=state)

    @staticmethod
    def _date_str(when: date | str | None) -> str:
        if when is None:
            return date.today().isoformat()
        if isinstance(when, date):
            return when.isoformat()
        return str(when)

    def items_for_phase(self, phase: str) -> list[dict]:
        return [item for item in self.items.values() if item.get("phase") == phase]

    def diagnostic_items(self) -> list[dict]:
        return self.items_for_phase("diagnostic")

    def record_response(self, item_id: str, response: Any = None, *,
                        rubric_score: float | None = None,
                        rubric_scores: dict[str, float] | None = None,
                        code_runner=None, when: date | str | None = None) -> GradeResult:
        item = self.items[item_id]
        result = grade_item(item, response, rubric_score=rubric_score, rubric_scores=rubric_scores,
                            code_runner=code_runner)
        when_s = self._date_str(when)
        self.state["responses"][item_id] = {
            "response": response,
            "score": result.score,
            "correct": result.correct,
            "when": when_s,
            "kind": result.kind,
            "phase": result.phase,
            "node": result.node,
        }
        mastery = self.mastery()
        node = result.node
        if mastery.get(node, {}).get("mastered") and node not in self.state["reviews"]:
            self.state["reviews"][node] = {
                "stage": 0, "learned_on": when_s, "last_on": when_s, "history": [],
            }
        return result

    def mastery(self, phases: set[str] | None = None) -> dict[str, dict]:
        report: dict[str, dict] = {}
        for nid in self.node_order:
            node = self.nodes[nid]
            evidence: list[tuple[float, float, str]] = []
            for qid, rec in self.state["responses"].items():
                item = self.items.get(qid, {})
                if rec.get("node") != nid or rec.get("score") is None:
                    continue
                if phases is not None and item.get("phase") not in phases:
                    continue
                weight = float(item.get("points", 1.0) or 1.0)
                evidence.append((float(rec.get("score", 0.0)), weight, qid))
            if evidence:
                total_w = sum(w for _, w, _ in evidence) or 1.0
                value = sum(score * w for score, w, _ in evidence) / total_w
                status = "mastered" if value >= self.threshold else "learning"
            else:
                value = None
                status = "unassessed"
            report[nid] = {
                "node_id": nid,
                "title": node.get("title", ""),
                "mastery": None if value is None else round(value, 4),
                "mastered": status == "mastered",
                "status": status,
                "evidence_count": len(evidence),
                "item_ids": [qid for _, _, qid in evidence],
                "threshold": self.threshold,
            }
        return report

    def diagnose(self) -> dict:
        nodes = self.mastery(phases={"diagnostic"})
        blind = [nid for nid, info in nodes.items() if not info["mastered"]]
        unassessed = [nid for nid, info in nodes.items() if info["status"] == "unassessed"]
        return {
            "blueprint_id": self.blueprint.get("id"),
            "primary_pattern": self.blueprint.get("primary_pattern"),
            "threshold": self.threshold,
            "nodes": nodes,
            "blind_spots": blind,
            "unassessed": unassessed,
        }

    def path(self, limit: int | None = None) -> list[dict]:
        mastery = self.mastery()
        unmastered = [nid for nid in self.node_order if not mastery[nid]["mastered"]]
        indeg = {nid: 0 for nid in unmastered}
        children: dict[str, list[str]] = {nid: [] for nid in unmastered}
        for nid in unmastered:
            for pre in self.nodes[nid].get("prerequisites", []) or []:
                if pre in unmastered:
                    indeg[nid] += 1
                    children[pre].append(nid)
        ready = [nid for nid in unmastered if indeg[nid] == 0]

        def sort_key(nid: str):
            value = mastery[nid]["mastery"]
            return (0.0 if value is None else value, self.node_order.index(nid))

        order: list[str] = []
        while ready:
            ready.sort(key=sort_key)
            nid = ready.pop(0)
            order.append(nid)
            for child in children[nid]:
                indeg[child] -= 1
                if indeg[child] == 0:
                    ready.append(child)
        for nid in unmastered:
            if nid not in order:
                order.append(nid)

        out: list[dict] = []
        for idx, nid in enumerate(order):
            if limit is not None and idx >= limit:
                break
            node = self.nodes[nid]
            info = mastery[nid]
            blocked = [p for p in (node.get("prerequisites", []) or []) if not mastery[p]["mastered"]]
            reason = "尚未评估，先诊断或学习" if info["status"] == "unassessed" else (
                f"掌握度 {info['mastery']:.0%} 低于 {self.threshold:.0%}" if info["mastery"] is not None else "")
            if blocked:
                reason = (reason + "；" if reason else "") + "先完成前置：" + "、".join(blocked)
            rec_items = [qid for qid, it in self.items.items()
                         if it.get("node") == nid and qid not in self.state["responses"]][:3]
            out.append({
                "node_id": nid,
                "title": node.get("title", ""),
                "mastery": info["mastery"],
                "status": info["status"],
                "blocked_by": blocked,
                "reason": reason,
                "recommended_item_ids": rec_items,
            })
        return out

    def review_queue(self, today: date | str | None = None, include_future: bool = False) -> list[dict]:
        today_d = today if isinstance(today, date) else date.fromisoformat(str(today or date.today().isoformat()))
        queue: list[dict] = []
        for nid, rev in self.state["reviews"].items():
            stage = int(rev.get("stage", 0))
            if stage >= len(self.intervals):
                continue
            base_s = rev.get("learned_on") if stage == 0 else rev.get("last_on")
            base = date.fromisoformat(base_s)
            due = base + timedelta(days=self.intervals[stage])
            if due <= today_d or include_future:
                queue.append({
                    "node_id": nid,
                    "title": self.nodes.get(nid, {}).get("title", ""),
                    "stage": stage,
                    "due_on": due.isoformat(),
                    "days_until": (due - today_d).days,
                    "mastery": self.mastery().get(nid, {}).get("mastery"),
                })
        queue.sort(key=lambda x: (x["due_on"], self.node_order.index(x["node_id"]) if x["node_id"] in self.node_order else 999))
        return queue

    def record_review(self, node_id: str, passed: bool = True, when: date | str | None = None) -> dict:
        if node_id not in self.state["reviews"]:
            raise KeyError(f"node {node_id} is not in review queue")
        when_s = self._date_str(when)
        rev = self.state["reviews"][node_id]
        stage = int(rev.get("stage", 0))
        rev.setdefault("history", []).append({"on": when_s, "passed": bool(passed), "stage_before": stage})
        stage = stage + 1 if passed else 0
        rev["stage"] = stage
        rev["last_on"] = when_s
        return {
            "node_id": node_id, "stage": stage, "last_on": when_s,
            "passed": bool(passed), "completed": stage >= len(self.intervals),
        }

    def state_dict(self) -> dict:
        return json.loads(json.dumps(self.state, ensure_ascii=False))

    def toggle_activity(self, aid: str) -> bool:
        self.state.setdefault("activities", {})
        self.state["activities"][aid] = not bool(self.state["activities"].get(aid))
        return bool(self.state["activities"][aid])
