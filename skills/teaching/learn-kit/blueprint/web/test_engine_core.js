const assert = require("assert");
const fs = require("fs");
const path = require("path");
const LK = require("./engine_core.js");

const ROOT = path.resolve(__dirname, "..");
const BP_DIR = path.join(ROOT, "blueprints");
const files = fs.readdirSync(BP_DIR).filter(f => f.endsWith(".json")).sort();

function answerFor(item) {
  if (item.kind === "rubric_task") return { opts: { rubricScore: 1 } };
  if (item.kind === "multi_choice") return { answer: [...item.answer] };
  return { answer: item.answer };
}

for (const file of files) {
  const bp = JSON.parse(fs.readFileSync(path.join(BP_DIR, file), "utf8"));
  const engine = new LK.LearningEngine(bp);
  assert.strictEqual(engine.diagnosticItems ? true : engine.itemsForPhases(["diagnostic"]).length >= 1, true);
  assert.deepStrictEqual(Object.values(engine.mastery()).map(m => m.status), ["unassessed", "unassessed", "unassessed", "unassessed"]);
  for (const item of Object.values(engine.items)) {
    const a = answerFor(item);
    engine.recordResponse(item.id, a.answer, { ...(a.opts || {}), when: "2026-01-01" });
  }
  for (const [nid, info] of Object.entries(engine.mastery())) {
    assert.strictEqual(info.mastered, true, `${file} ${nid}`);
    assert.strictEqual(info.mastery, 1);
  }
  assert.deepStrictEqual(engine.path(), []);
  assert.strictEqual(Object.keys(engine.state.reviews).length, 4);
}

const gpu = new LK.LearningEngine(JSON.parse(fs.readFileSync(path.join(BP_DIR, "01-gpu-memory.json"), "utf8")));
assert.strictEqual(LK.gradeItem(gpu.items.Q1, "A").correct, true);
assert.strictEqual(LK.gradeItem(gpu.items.Q1, "C").correct, false);
assert.strictEqual(LK.gradeItem(gpu.items.Q2, "26.4").correct, true);
assert.strictEqual(LK.gradeItem(gpu.items.Q2, "30").correct, false);
assert.strictEqual(LK.gradeItem(gpu.items.Q2, "abc").errors[0], "invalid_number");
const r = LK.gradeItem(gpu.items.Q6, null, { rubricScores: { "显存估算": 2, "瓶颈判断": 2, "表达清晰": 2 } });
assert.strictEqual(r.score, 1);
assert.strictEqual(r.correct, null);

const git = new LK.LearningEngine(JSON.parse(fs.readFileSync(path.join(BP_DIR, "02-git-branching.json"), "utf8")));
assert.strictEqual(LK.gradeItem(git.items.Q4, "git switch feature/quiz && git status").correct, true);
assert.strictEqual(Number(LK.gradeItem(git.items.Q4, "git status").score.toFixed(2)), 0.5);

const structured = {
  id: "Qx", node: "N1", kind: "structured", phase: "practice", prompt: "p", difficulty: 1,
  checks: [
    { type: "equals", path: "command", value: "git switch -c feature" },
    { type: "contains", path: "steps", value: "commit" },
    { type: "regex", path: "note", value: "^after" },
  ],
};
const good = '{"command":"git switch -c feature","steps":["add","commit"],"note":"after merging"}';
assert.strictEqual(LK.gradeItem(structured, good).correct, true);
assert.strictEqual(LK.gradeItem(structured, '{"command":"x"}').correct, false);
assert.strictEqual(LK.gradeItem(structured, "bad json").errors[0], "invalid_json");

const codeItem = {
  id: "Qcode", node: "N1", kind: "code", phase: "practice", prompt: "p", difficulty: 1,
  tests: [{ input: "1", expected: "2" }, { input: "2", expected: "4" }],
};
const codeRes = LK.gradeItem(codeItem, "def f(x): return x*2", { codeRunner: () => ({ passed: 2, total: 2, errors: [] }) });
assert.strictEqual(codeRes.correct, true);
assert.strictEqual(LK.gradeItem(codeItem, "x").errors[0], "code_runner_required");

// review scheduling
const g2 = new LK.LearningEngine(JSON.parse(fs.readFileSync(path.join(BP_DIR, "01-gpu-memory.json"), "utf8")));
g2.recordResponse("Q1", "A", { when: "2026-01-01" });
g2.recordResponse("Q2", "26", { when: "2026-01-01" });
assert.strictEqual(g2.reviewQueue("2026-01-01").length, 0);
assert.strictEqual(g2.reviewQueue("2026-01-02")[0].node_id, "N1");
g2.recordReview("N1", true, "2026-01-02");
assert.strictEqual(g2.reviewQueue("2026-01-04").length, 0);
assert.strictEqual(g2.reviewQueue("2026-01-05")[0].stage, 1);
g2.recordReview("N1", false, "2026-01-05");
assert.strictEqual(g2.state.reviews.N1.stage, 0);

console.log("JS_CORE_TESTS_PASS");
