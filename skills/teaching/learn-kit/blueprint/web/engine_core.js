/* learn-kit-blueprint core engine (pure JS, no DOM) — mirrors engine/learning_engine.py */
(function (global) {
  "use strict";

  const MISSING = Symbol("missing");

  function normText(value) {
    return String(value == null ? "" : value)
      .trim().toLowerCase()
      .replace(/[^\w\u4e00-\u9fff\s]/g, " ")
      .replace(/\s+/g, " ").trim();
  }

  function choiceSet(value) {
    if (Array.isArray(value)) return new Set(value.map(v => String(v).trim().toUpperCase()).filter(Boolean));
    return new Set(String(value == null ? "" : value).trim().toUpperCase().split(/[,;\s，；]+/).filter(Boolean));
  }

  function getPath(data, path) {
    if (!path) return data;
    let cur = data;
    const tokens = [];
    const re = /([^.\[\]]+)|\[(\d+)\]/g;
    let m;
    while ((m = re.exec(String(path)))) tokens.push(m[1] !== undefined ? m[1] : { index: Number(m[2]) });
    for (const token of tokens) {
      try {
        if (typeof token === "object") {
          if (!Array.isArray(cur)) return MISSING;
          cur = cur[token.index];
        } else if (Array.isArray(cur)) {
          cur = cur[Number(token)];
        } else {
          cur = cur[token];
        }
      } catch (e) { return MISSING; }
      if (cur === undefined) return MISSING;
    }
    return cur;
  }

  function scoreRubric(item, criterionScores) {
    const rubrics = item.rubric || [];
    const totalWeight = rubrics.reduce((a, r) => a + (Number(r.weight ?? 1) || 1), 0) || 1;
    let weighted = 0;
    const details = [];
    for (const r of rubrics) {
      const levels = r.levels || [];
      const maxScore = Math.max(1, ...levels.map(l => Number(l.score ?? 0)));
      let raw = Number((criterionScores || {})[r.criterion] ?? 0);
      raw = Math.max(0, Math.min(raw, maxScore));
      const weight = Number(r.weight ?? 1) || 1;
      weighted += (raw / maxScore) * weight;
      details.push({ criterion: r.criterion, raw, max: maxScore, weight });
    }
    return { score: weighted / totalWeight, details };
  }

  function gradeItem(item, response, opts) {
    opts = opts || {};
    const base = { item_id: item.id, node: item.node, kind: item.kind, phase: item.phase,
                   points: Number(item.points ?? 1) || 1 };
    const explain = String(item.explain || "").trim();
    const errors = [];

    if (item.kind === "rubric_task") {
      if (opts.rubricScores) {
        const r = scoreRubric(item, opts.rubricScores);
        return { ...base, score: r.score, correct: null, feedback: `Rubric 评分：${Math.round(r.score * 100)}%`, rubric: r };
      }
      if (typeof opts.rubricScore === "number") {
        const score = Math.max(0, Math.min(1, opts.rubricScore));
        return { ...base, score, correct: null, feedback: `Rubric 评分：${Math.round(score * 100)}%`, rubric: { given: score } };
      }
      return { ...base, score: 0, correct: null, feedback: "需要 rubric 评分", errors: ["rubric_score_required"] };
    }

    const empty = response === undefined || response === null ||
      (typeof response === "string" && !response.trim());
    if (empty) {
      return { ...base, score: 0, correct: false, feedback: "未作答。" + (item.answer != null ? `参考：${item.answer}` : ""), errors: ["empty_response"] };
    }

    if (item.kind === "single_choice") {
      const expected = String(item.answer || "").trim().toUpperCase();
      let given = String(response).trim().toUpperCase();
      if (given && item.options && given[0] in item.options) given = given[0];
      const correct = given === expected;
      return { ...base, score: correct ? 1 : 0, correct,
               feedback: `${correct ? "回答正确" : "回答错误"}；正确答案：${expected}。${explain}`.trim() };
    }

    if (item.kind === "multi_choice") {
      const expected = new Set((item.answer || []).map(x => String(x).trim().toUpperCase()));
      const given = choiceSet(response);
      const correct = given.size > 0 && given.size === expected.size && [...expected].every(x => given.has(x));
      return { ...base, score: correct ? 1 : 0, correct,
               feedback: `${correct ? "回答正确" : "回答错误"}；正确答案：${[...expected].sort().join("、")}。${explain}`.trim() };
    }

    if (item.kind === "numeric") {
      const expected = Number(item.answer);
      const tolerance = Number(item.tolerance ?? 0) || 0;
      let given = Number(String(response).replace(/,/g, "").trim());
      if (!Number.isFinite(given)) {
        return { ...base, score: 0, correct: false,
                 feedback: `无法解析为数字；预期 ${expected} ± ${tolerance}。${explain}`.trim(), errors: ["invalid_number"] };
      }
      const correct = Math.abs(given - expected) <= tolerance;
      return { ...base, score: correct ? 1 : 0, correct,
               feedback: `${correct ? "回答正确" : "回答错误"}；预期 ${expected} ± ${tolerance}，你的答案 ${given}。${explain}`.trim() };
    }

    if (item.kind === "short_answer") {
      const expected = normText(item.answer);
      const given = normText(response);
      const keywords = (item.keywords || []).map(normText).filter(Boolean);
      let score = 0;
      if (expected && given && (expected === given || given.includes(expected))) score = 1;
      else if (keywords.length) score = keywords.filter(k => given.includes(k)).length / keywords.length;
      const correct = score >= 0.8;
      return { ...base, score, correct,
               feedback: `${correct ? "回答正确" : "部分正确/待改进"}；参考：${item.answer}。${explain}`.trim() };
    }

    if (item.kind === "structured") {
      const checks = item.checks || [];
      if (!checks.length) return { ...base, score: 0, correct: false, feedback: "结构化题缺少 checks。", errors: ["checks_required"] };
      let data = response;
      if (typeof response === "string") {
        try { data = JSON.parse(response); }
        catch (e) { return { ...base, score: 0, correct: false, feedback: `结构化输出不是合法 JSON：${e.message}`, errors: ["invalid_json"] }; }
      }
      let passedW = 0, totalW = 0;
      const failed = [];
      for (const chk of checks) {
        const weight = Number(chk.weight ?? 1) || 1;
        totalW += weight;
        const actual = getPath(data, chk.path || "");
        const expected = chk.value;
        const type = chk.type || "equals";
        let ok = false;
        if (type === "equals") ok = actual !== MISSING && JSON.stringify(actual) === JSON.stringify(expected);
        else if (type === "contains") {
          if (actual !== MISSING && actual !== null) {
            if (Array.isArray(actual)) ok = actual.some(x => JSON.stringify(x) === JSON.stringify(expected));
            else ok = String(actual).includes(String(expected));
          }
        } else if (type === "regex") {
          ok = actual !== MISSING && new RegExp(String(expected)).test(String(actual));
        }
        if (ok) passedW += weight; else failed.push(`${chk.path || "response"}: ${type} ${JSON.stringify(expected)}`);
      }
      const score = totalW ? passedW / totalW : 0;
      const correct = score >= 0.999;
      return { ...base, score, correct,
               feedback: correct ? "结构化输出通过全部检查。" : "结构化输出未通过：" + failed.join("；"), errors: failed };
    }

    if (item.kind === "code") {
      const tests = item.tests || [];
      if (!tests.length) return { ...base, score: 0, correct: false, feedback: "代码题缺少 tests。", errors: ["tests_required"] };
      if (typeof opts.codeRunner !== "function") {
        return { ...base, score: 0, correct: false, feedback: "代码题需要 codeRunner 执行测试。", errors: ["code_runner_required"] };
      }
      let out;
      try { out = opts.codeRunner(item, response); }
      catch (e) { return { ...base, score: 0, correct: false, feedback: `代码测试执行失败：${e.message}`, errors: ["code_runner_error"] }; }
      if (!out || typeof out !== "object") return { ...base, score: 0, correct: false, feedback: "codeRunner 返回格式无效", errors: ["code_runner_invalid"] };
      const passed = Number(out.passed || 0), total = Number(out.total || tests.length) || tests.length;
      const score = total ? Math.max(0, Math.min(1, passed / total)) : 0;
      const correct = total > 0 && passed >= total;
      return { ...base, score, correct,
               feedback: `${correct ? "全部测试通过" : "测试未全部通过"}：${passed}/${total}。${explain}`.trim(),
               errors: (out.errors || []).map(String) };
    }

    throw new Error(`unsupported item kind: ${item.kind}`);
  }

  function dateISO(d) {
    if (d == null) {
      const now = new Date();
      return `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, "0")}-${String(now.getDate()).padStart(2, "0")}`;
    }
    if (typeof d === "string") return d;
    return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
  }

  function addDays(iso, days) {
    const [y, m, d] = iso.split("-").map(Number);
    const dt = new Date(y, m - 1, d + days);
    return dateISO(dt);
  }

  class LearningEngine {
    constructor(blueprint, state) {
      this.blueprint = blueprint;
      this.nodes = Object.fromEntries((blueprint.nodes || []).map(n => [n.id, n]));
      this.nodeOrder = (blueprint.nodes || []).map(n => n.id);
      this.items = Object.fromEntries((blueprint.items || []).map(i => [i.id, i]));
      this.policy = blueprint.review_policy || {};
      this.threshold = Number(this.policy.mastery_threshold ?? 0.8);
      this.intervals = (this.policy.intervals_days || [1, 3, 7, 14]).map(Number);
      this.state = state || {};
      this.state.responses = this.state.responses || {};
      this.state.reviews = this.state.reviews || {};
      this.state.activities = this.state.activities || {};
    }

    itemsForPhases(phases) {
      const set = new Set(phases);
      return Object.values(this.items).filter(it => set.has(it.phase));
    }

    mastery(phases) {
      const phaseSet = phases ? new Set(phases) : null;
      const report = {};
      for (const nid of this.nodeOrder) {
        const node = this.nodes[nid];
        const evidence = [];
        for (const [qid, rec] of Object.entries(this.state.responses)) {
          const item = this.items[qid];
          if (!item || rec.node !== nid || rec.score == null) continue;
          if (phaseSet && !phaseSet.has(item.phase)) continue;
          evidence.push({ score: Number(rec.score) || 0, weight: Number(item.points ?? 1) || 1, qid });
        }
        let value = null, status = "unassessed";
        if (evidence.length) {
          const tw = evidence.reduce((a, e) => a + e.weight, 0) || 1;
          value = evidence.reduce((a, e) => a + e.score * e.weight, 0) / tw;
          status = value >= this.threshold ? "mastered" : "learning";
        }
        report[nid] = {
          node_id: nid, title: node?.title || "", mastery: value == null ? null : Number(value.toFixed(4)),
          mastered: status === "mastered", status, evidence_count: evidence.length,
          item_ids: evidence.map(e => e.qid), threshold: this.threshold,
        };
      }
      return report;
    }

    diagnose() {
      const nodes = this.mastery(["diagnostic"]);
      return {
        blueprint_id: this.blueprint.id, primary_pattern: this.blueprint.primary_pattern,
        threshold: this.threshold, nodes,
        blind_spots: Object.keys(nodes).filter(nid => !nodes[nid].mastered),
        unassessed: Object.keys(nodes).filter(nid => nodes[nid].status === "unassessed"),
      };
    }

    path(limit) {
      const mastery = this.mastery();
      const unmastered = this.nodeOrder.filter(nid => !mastery[nid].mastered);
      const indeg = Object.fromEntries(unmastered.map(nid => [nid, 0]));
      const children = Object.fromEntries(unmastered.map(nid => [nid, []]));
      for (const nid of unmastered) {
        for (const pre of this.nodes[nid].prerequisites || []) {
          if (pre in indeg) { indeg[nid] += 1; children[pre].push(nid); }
        }
      }
      const ready = unmastered.filter(nid => indeg[nid] === 0);
      const key = nid => [mastery[nid].mastery == null ? 0 : mastery[nid].mastery, this.nodeOrder.indexOf(nid)];
      const order = [];
      while (ready.length) {
        ready.sort((a, b) => {
          const ka = key(a), kb = key(b);
          return ka[0] - kb[0] || ka[1] - kb[1];
        });
        const nid = ready.shift();
        order.push(nid);
        for (const child of children[nid]) { indeg[child] -= 1; if (indeg[child] === 0) ready.push(child); }
      }
      for (const nid of unmastered) if (!order.includes(nid)) order.push(nid);
      const out = [];
      for (const [idx, nid] of order.entries()) {
        if (limit != null && idx >= limit) break;
        const node = this.nodes[nid], info = mastery[nid];
        const blocked = (node.prerequisites || []).filter(p => !mastery[p].mastered);
        let reason = info.status === "unassessed" ? "尚未评估，先诊断或学习" :
          (info.mastery != null ? `掌握度 ${Math.round(info.mastery * 100)}% 低于 ${Math.round(this.threshold * 100)}%` : "");
        if (blocked.length) reason = (reason ? reason + "；" : "") + "先完成前置：" + blocked.join("、");
        const recItems = Object.keys(this.items).filter(qid => this.items[qid].node === nid && !(qid in this.state.responses)).slice(0, 3);
        out.push({ node_id: nid, title: node.title || "", mastery: info.mastery, status: info.status,
                   blocked_by: blocked, reason, recommended_item_ids: recItems });
      }
      return out;
    }

    reviewQueue(today, includeFuture) {
      const todayS = dateISO(today || undefined);
      const queue = [];
      for (const [nid, rev] of Object.entries(this.state.reviews)) {
        const stage = Number(rev.stage || 0);
        if (stage >= this.intervals.length) continue;
        const base = stage === 0 ? rev.learned_on : rev.last_on;
        if (!base) continue;
        const due = addDays(base, this.intervals[stage]);
        const days = Math.round((new Date(due) - new Date(todayS)) / 86400000);
        if (includeFuture || due <= todayS) {
          queue.push({ node_id: nid, title: this.nodes[nid]?.title || "", stage,
                       due_on: due, days_until: days, mastery: this.mastery()[nid]?.mastery });
        }
      }
      queue.sort((a, b) => a.due_on.localeCompare(b.due_on) || this.nodeOrder.indexOf(a.node_id) - this.nodeOrder.indexOf(b.node_id));
      return queue;
    }

    recordResponse(itemId, response, opts) {
      opts = opts || {};
      const item = this.items[itemId];
      if (!item) throw new Error(`unknown item ${itemId}`);
      const result = gradeItem(item, response, opts);
      const when = dateISO(opts.when || undefined);
      this.state.responses[itemId] = {
        response, score: result.score, correct: result.correct, when, kind: result.kind,
        phase: result.phase, node: result.node, feedback: result.feedback, rubric: result.rubric || null,
      };
      const mastery = this.mastery();
      if (mastery[result.node]?.mastered && !this.state.reviews[result.node]) {
        this.state.reviews[result.node] = { stage: 0, learned_on: when, last_on: when, history: [] };
      }
      return result;
    }

    recordReview(nodeId, passed, when) {
      if (!this.state.reviews[nodeId]) throw new Error(`node ${nodeId} not in review queue`);
      const whenS = dateISO(when || undefined);
      const rev = this.state.reviews[nodeId];
      const stage = Number(rev.stage || 0);
      (rev.history = rev.history || []).push({ on: whenS, passed: !!passed, stage_before: stage });
      const next = passed ? stage + 1 : 0;
      rev.stage = next;
      rev.last_on = whenS;
      return { node_id: nodeId, stage: next, last_on: whenS, passed: !!passed, completed: next >= this.intervals.length };
    }

    toggleActivity(aid) {
      this.state.activities[aid] = !this.state.activities[aid];
      return !!this.state.activities[aid];
    }

    stateJSON() { return JSON.parse(JSON.stringify(this.state)); }
  }

  const api = { gradeItem, scoreRubric, normText, LearningEngine, dateISO, addDays };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  global.LK = api;
})(typeof window !== "undefined" ? window : globalThis);
