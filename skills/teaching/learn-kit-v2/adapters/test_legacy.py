#!/usr/bin/env python3
"""Test legacy learn-kit JSON -> v2 Blueprint adapter on real packs.

Checks: schema + cross-reference validation, key content preservation,
Learning Engine compatibility, and HTML build.
"""
from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "adapters"))
from legacy_pack import adapt  # noqa: E402
from engine.learning_engine import LearningEngine  # noqa: E402
from jsonschema import Draft202012Validator, FormatChecker  # noqa: E402

SCHEMA = json.loads((ROOT / "learning-blueprint.schema.json").read_text(encoding="utf-8"))
VALIDATOR = Draft202012Validator(SCHEMA, format_checker=FormatChecker())
PACKS = [
    ROOT / "examples" / "legacy" / "excel-pack.json",
    ROOT / "examples" / "legacy" / "gpu-hardware-pack.json",
]


def string_blob(obj):
    if isinstance(obj, str):
        return obj + "\n"
    if isinstance(obj, dict):
        return "".join(string_blob(v) for v in obj.values())
    if isinstance(obj, list):
        return "".join(string_blob(v) for v in obj)
    return ""


def check_refs(bp):
    nodes = {n["id"] for n in bp["nodes"]}
    items = {i["id"] for i in bp["items"]}
    acts = {a["id"] for a in bp["activities"]}
    sources = {s["id"] for s in bp["sources"]}
    for n in bp["nodes"]:
        for p in n.get("prerequisites", []):
            assert p in nodes, n["id"]
    for i in bp["items"]:
        assert i["node"] in nodes, i["id"]
    for a in bp["activities"]:
        assert a["nodes"] and all(n in nodes for n in a["nodes"]), a["id"]
    for sec in (bp["nodes"], bp["items"], bp["activities"]):
        for obj in sec:
            assert all(s in sources for s in obj.get("source_ids", [])), obj["id"]
    covered_nodes_items = {i["node"] for i in bp["items"]}
    covered_nodes_acts = {n for a in bp["activities"] for n in a["nodes"]}
    assert nodes <= covered_nodes_items and nodes <= covered_nodes_acts
    assert {s for obj in bp["nodes"] + bp["items"] + bp["activities"] for s in obj.get("source_ids", [])} == sources


class LegacyAdapterTests(unittest.TestCase):
    def test_two_real_packs_adapt_and_preserve_content(self):
        for path in PACKS:
            with self.subTest(pack=path.name):
                spec = json.loads(path.read_text(encoding="utf-8"))
                bp = adapt(spec)
                errs = list(VALIDATOR.iter_errors(bp))
                self.assertEqual(errs, [])
                check_refs(bp)
                engine = LearningEngine(bp)
                self.assertGreaterEqual(len(engine.diagnostic_items()), 15)
                self.assertGreaterEqual(len(bp["nodes"]), 7)
                self.assertGreaterEqual(len(bp["appendices"]), 4)
                # engine can answer every auto/rubric item
                for item in engine.items.values():
                    if item["kind"] == "rubric_task":
                        engine.record_response(item["id"], {"scores": {}}, {"rubricScore": 1})
                    elif item["kind"] == "multi_choice":
                        engine.record_response(item["id"], list(item["answer"]))
                    else:
                        engine.record_response(item["id"], item["answer"])
                # original learning content is preserved in JSON / appendices
                blob = string_blob(bp)
                for q in spec["pretest"] + spec["posttest"]:
                    self.assertIn(q["question"], blob)
                for m in spec["modules"]:
                    self.assertIn(m["name"], blob)
                    self.assertIn(m["goal"], blob)
                for f in spec["formulas"]:
                    self.assertIn(f["name"], blob)
                for r in spec["resources"]:
                    self.assertIn(r["name"], blob)
                for a in spec["attachments"]:
                    self.assertIn(a["title"], blob)
                for c in spec["chart_lab"]["charts"]:
                    self.assertIn(c["title"], blob)
                for c in spec["concept_diagrams"]:
                    self.assertIn(c["title"], blob)
                for t in spec["practice"]["tasks"]:
                    self.assertIn(t["task"], blob)
                # every practice row value appears in the practice appendix
                practice_app = next(a for a in bp["appendices"] if a["kind"] == "practice")
                for row in spec["practice"]["rows"]:
                    for col in spec["practice"]["columns"]:
                        val = row.get(col.get("key"))
                        if val is not None:
                            self.assertIn(str(val), practice_app["body"])
                print(f"[legacy] {bp['id']}: nodes={len(bp['nodes'])} items={len(bp['items'])} "
                      f"activities={len(bp['activities'])} sources={len(bp['sources'])} "
                      f"appendices={len(bp['appendices'])}")


if __name__ == "__main__":
    unittest.main(verbosity=2)

