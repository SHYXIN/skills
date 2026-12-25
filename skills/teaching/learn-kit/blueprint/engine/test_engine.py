#!/usr/bin/env python3
"""Tests for learn-kit-blueprint headless engine across all three pilot blueprints."""
from __future__ import annotations

import json
import sys
import unittest
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from engine.learning_engine import LearningEngine, grade_item  # noqa: E402
from engine.strategy_packs import STRATEGY_PACKS, build_learning_flow  # noqa: E402

BP_DIR = ROOT / "blueprints"
FILES = sorted(BP_DIR.glob("*.json"))


def answer_for(item: dict):
    kind = item["kind"]
    if kind == "rubric_task":
        return {"rubric_score": 1.0}
    if kind == "multi_choice":
        return list(item["answer"])
    return item["answer"]


def record(engine: LearningEngine, item: dict, when=None):
    payload = answer_for(item)
    if isinstance(payload, dict):
        return engine.record_response(item["id"], rubric_score=payload["rubric_score"], when=when)
    return engine.record_response(item["id"], payload, when=when)


class EngineTests(unittest.TestCase):
    def test_pilot_blueprints_present_and_loadable(self):
        self.assertEqual(len(FILES), 3)
        for path in FILES:
            bp = json.loads(path.read_text(encoding="utf-8"))
            engine = LearningEngine(bp)
            self.assertGreaterEqual(len(engine.diagnostic_items()), 1, path.name)
            self.assertEqual(len(engine.nodes), 4)
            self.assertEqual({m["status"] for m in engine.mastery().values()}, {"unassessed"})

    def test_all_blueprints_complete_with_correct_answers(self):
        for path in FILES:
            with self.subTest(blueprint=path.name):
                engine = LearningEngine.from_file(path)
                for item in engine.items.values():
                    result = record(engine, item, when="2026-01-01")
                    self.assertIsNotNone(result)
                mastery = engine.mastery()
                for nid, info in mastery.items():
                    self.assertTrue(info["mastered"], f"{path.name} {nid}: {info}")
                    self.assertEqual(info["mastery"], 1.0)
                self.assertEqual(engine.path(), [])
                self.assertEqual(set(engine.state["reviews"]), set(engine.nodes))
                self.assertIsInstance(engine.state_dict(), dict)

    def test_grade_single_choice_numeric_short_answer(self):
        gpu = LearningEngine.from_file(BP_DIR / "01-gpu-memory.json")
        self.assertTrue(grade_item(gpu.items["Q1"], "A").correct)
        self.assertFalse(grade_item(gpu.items["Q1"], "C").correct)
        self.assertEqual(grade_item(gpu.items["Q1"], None).errors, ["empty_response"])
        self.assertTrue(grade_item(gpu.items["Q2"], "26").correct)
        self.assertTrue(grade_item(gpu.items["Q2"], "26.4").correct)
        self.assertFalse(grade_item(gpu.items["Q2"], "30").correct)
        self.assertIn("invalid_number", grade_item(gpu.items["Q2"], "abc").errors)

        git = LearningEngine.from_file(BP_DIR / "02-git-branching.json")
        self.assertTrue(grade_item(git.items["Q4"], "git switch feature/quiz && git status").correct)
        partial = grade_item(git.items["Q4"], "git status")
        self.assertAlmostEqual(partial.score, 0.5)
        self.assertFalse(partial.correct)
        self.assertEqual(grade_item(git.items["Q4"], "git log").score, 0.0)

    def test_multi_choice_and_rubric(self):
        item = {
            "id": "Qx", "node": "N1", "kind": "multi_choice", "phase": "practice",
            "prompt": "choose", "options": {"A": "a", "B": "b", "C": "c"},
            "answer": ["A", "C"], "difficulty": 1,
        }
        self.assertTrue(grade_item(item, "A,C").correct)
        self.assertTrue(grade_item(item, ["C", "A"]).correct)
        self.assertFalse(grade_item(item, "A").correct)

        gpu = LearningEngine.from_file(BP_DIR / "01-gpu-memory.json")
        full = grade_item(gpu.items["Q6"], rubric_scores={"显存估算": 2, "瓶颈判断": 2, "表达清晰": 2})
        self.assertAlmostEqual(full.score, 1.0)
        self.assertIsNone(full.correct)
        zero = grade_item(gpu.items["Q6"], rubric_scores={"显存估算": 0, "瓶颈判断": 0, "表达清晰": 0})
        self.assertEqual(zero.score, 0.0)
        self.assertEqual(grade_item(gpu.items["Q6"], rubric_score=0.75).score, 0.75)

    def test_diagnosis_and_mastery(self):
        gpu = LearningEngine.from_file(BP_DIR / "01-gpu-memory.json")
        gpu.record_response("Q1", "A", when="2026-01-01")   # N1 correct
        gpu.record_response("Q3", "C", when="2026-01-01")   # N2 wrong
        mastery = gpu.mastery()
        self.assertEqual(mastery["N1"]["mastery"], 1.0)
        self.assertTrue(mastery["N1"]["mastered"])
        self.assertEqual(mastery["N2"]["mastery"], 0.0)
        self.assertFalse(mastery["N2"]["mastered"])
        self.assertEqual(mastery["N3"]["status"], "unassessed")
        diag = gpu.diagnose()
        self.assertIn("N2", diag["blind_spots"])
        self.assertIn("N3", diag["blind_spots"])

        gpu.record_response("Q2", "26", when="2026-01-01")  # N1 second correct
        self.assertEqual(gpu.mastery()["N1"]["mastery"], 1.0)
        gpu.record_response("Q2", "10", when="2026-01-01")
        self.assertLess(gpu.mastery()["N1"]["mastery"], 1.0)

    def test_path_respects_prerequisites(self):
        git = LearningEngine.from_file(BP_DIR / "02-git-branching.json")
        order = [step["node_id"] for step in git.path()]
        self.assertEqual(order[:2], ["N1", "N2"])
        self.assertLess(order.index("N2"), order.index("N3"))
        self.assertLess(order.index("N2"), order.index("N4"))

        gpu = LearningEngine.from_file(BP_DIR / "01-gpu-memory.json")
        gpu.record_response("Q1", "A", when="2026-01-01")
        steps = gpu.path()
        order = [x["node_id"] for x in steps]
        self.assertEqual(order[0], "N2")
        self.assertEqual(steps[0]["blocked_by"], [])
        self.assertLess(order.index("N2"), order.index("N4"))
        self.assertLess(order.index("N3"), order.index("N4"))
        n4 = next(x for x in steps if x["node_id"] == "N4")
        self.assertEqual(set(n4["blocked_by"]), {"N2", "N3"})

    def test_spaced_review_schedule(self):
        gpu = LearningEngine.from_file(BP_DIR / "01-gpu-memory.json")
        gpu.record_response("Q1", "A", when="2026-01-01")
        gpu.record_response("Q2", "26", when="2026-01-01")
        self.assertTrue(gpu.mastery()["N1"]["mastered"])
        self.assertNotIn("N1", [x["node_id"] for x in gpu.review_queue("2026-01-01")])
        self.assertIn("N1", [x["node_id"] for x in gpu.review_queue("2026-01-02")])
        self.assertEqual(gpu.review_queue("2026-01-02")[0]["stage"], 0)
        r = gpu.record_review("N1", passed=True, when="2026-01-02")
        self.assertEqual(r["stage"], 1)
        self.assertNotIn("N1", [x["node_id"] for x in gpu.review_queue("2026-01-04")])
        self.assertIn("N1", [x["node_id"] for x in gpu.review_queue("2026-01-05")])
        gpu.record_review("N1", passed=False, when="2026-01-05")
        self.assertEqual(gpu.state["reviews"]["N1"]["stage"], 0)
        self.assertIn("N1", [x["node_id"] for x in gpu.review_queue("2026-01-06")])

    def test_state_roundtrip(self):
        git = LearningEngine.from_file(BP_DIR / "02-git-branching.json")
        git.record_response("Q1", "A", when="2026-01-01")
        state = json.loads(json.dumps(git.state_dict(), ensure_ascii=False))
        clone = LearningEngine.from_file(BP_DIR / "02-git-branching.json", state=state)
        self.assertEqual(git.mastery(), clone.mastery())
        self.assertEqual(git.path(), clone.path())
        self.assertEqual(git.state["responses"].keys(), clone.state["responses"].keys())

    def test_structured_output_protocol(self):
        item = {
            "id": "Qx", "node": "N1", "kind": "structured", "phase": "practice",
            "prompt": "return a plan", "difficulty": 2,
            "checks": [
                {"type": "equals", "path": "command", "value": "git switch -c feature"},
                {"type": "contains", "path": "steps", "value": "commit"},
                {"type": "regex", "path": "note", "value": "^after"},
            ],
        }
        good = '{"command":"git switch -c feature","steps":["add","commit"],"note":"after merging"}'
        self.assertTrue(grade_item(item, good).correct)
        self.assertAlmostEqual(grade_item(item, good).score, 1.0)
        partial = '{"command":"git switch -c feature","steps":["add"],"note":"after merging"}'
        r = grade_item(item, partial)
        self.assertAlmostEqual(r.score, 2 / 3)
        self.assertFalse(r.correct)
        self.assertIn("invalid_json", grade_item(item, "not json").errors)

    def test_code_test_protocol_and_engine_record(self):
        bp = json.loads((BP_DIR / "02-git-branching.json").read_text(encoding="utf-8"))
        bp["items"].append({
            "id": "Qcode", "node": "N1", "kind": "code", "phase": "practice",
            "prompt": "write a function", "difficulty": 2, "points": 1,
            "tests": [{"input": "1", "expected": "2"}, {"input": "2", "expected": "4"}],
        })
        engine = LearningEngine(bp)
        code_item = engine.items["Qcode"]

        def good_runner(item, response):
            return {"passed": 2, "total": 2, "errors": []}

        def half_runner(item, response):
            return {"passed": 1, "total": 2, "errors": ["test 2 failed"]}

        good = grade_item(code_item, "def f(x): return x*2", code_runner=good_runner)
        self.assertTrue(good.correct)
        self.assertAlmostEqual(good.score, 1.0)
        half = grade_item(code_item, "wrong", code_runner=half_runner)
        self.assertFalse(half.correct)
        self.assertAlmostEqual(half.score, 0.5)
        self.assertEqual(grade_item(code_item, "x").errors, ["code_runner_required"])
        rec = engine.record_response("Qcode", "def f(x): return x*2", code_runner=good_runner,
                                     when="2026-01-01")
        self.assertTrue(rec.correct)
        self.assertIn("Qcode", engine.state["responses"])

    def test_strategy_packs_are_distinct_and_cover_content(self):
        self.assertTrue({"concept", "procedure", "language", "problem_solving", "project"} <= set(STRATEGY_PACKS))
        flows = {}
        for path in FILES:
            bp = json.loads(path.read_text(encoding="utf-8"))
            engine = LearningEngine(bp)
            flow = build_learning_flow(bp, engine=engine)
            flows[bp["primary_pattern"]] = flow
            self.assertEqual(flow["primary_pattern"], bp["primary_pattern"])
            self.assertIn("review_queue", flow)
            stage_ids = [s["id"] for s in flow["stages"]]
            self.assertEqual(stage_ids[-1], "review")
            covered_items = {i for s in flow["stages"] for i in s["item_ids"]}
            covered_acts = {a for s in flow["stages"] for a in s["activity_ids"]}
            self.assertEqual(covered_items, {i["id"] for i in bp["items"]},
                             f"{path.name}: uncovered items")
            self.assertEqual(covered_acts, {a["id"] for a in bp["activities"]},
                             f"{path.name}: uncovered activities")
        self.assertEqual(len({tuple(s["id"] for s in f["stages"]) for f in flows.values()}), 3)
        self.assertIn("explain", [s["id"] for s in flows["concept"]["stages"]])
        self.assertIn("error", [s["id"] for s in flows["procedure"]["stages"]])
        self.assertIn("reflect", [s["id"] for s in flows["language"]["stages"]])
        self.assertIn("概念理解", flows["concept"]["pack_name"])
        self.assertIn("程序操作", flows["procedure"]["pack_name"])
        self.assertIn("语言表达", flows["language"]["pack_name"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
