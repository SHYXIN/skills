(function () {
  "use strict";
  const BP = window.BLUEPRINT;
  const LK = window.LK;
  const STORAGE_KEY = "learnkit-blueprint:" + BP.id;
  const THEME_KEY = "learnkit-blueprint-theme";
  const VIEWS = ["overview", "roadmap", "module", "diagnose", "practice", "posttest", "review", "sources", "appendices"];
  const PHASE = { diagnostic: "诊断", practice: "练习", posttest: "后测", transfer: "迁移" };
  const PATTERNS = {
    concept: "概念理解", procedure: "程序操作", language: "语言表达",
    problem_solving: "问题解决", project: "项目实践", mixed: "混合策略",
  };
  const ACT_PATTERNS = {
    worked_example: "示例建模", guided_practice: "引导练习", independent_practice: "独立练习",
    retrieval_practice: "提取练习", explain_back: "讲给别人", error_analysis: "错误分析",
    performance_task: "表现任务", reflection: "自省复盘", project: "项目实践",
  };
  const KIND_LABEL = {
    single_choice: "单选", multi_choice: "多选", numeric: "数值", short_answer: "简答",
    structured: "结构化", code: "代码", rubric_task: "Rubric 任务",
  };
  const SIDE_NAV = [
    ["overview", "总览"], ["roadmap", "学习路线"], ["diagnose", "诊断"], ["practice", "练习"],
    ["posttest", "后测 / 迁移"], ["review", "复习"], ["sources", "来源"],
  ];
  const app = document.getElementById("app");
  let engine;
  let savedOK = true;
  let notice = "";

  function esc(v) {
    return String(v == null ? "" : v).replace(/[&<>"']/g, ch => ({
      "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
    }[ch]));
  }
  function pct(v) { return v == null ? "—" : Math.round(Number(v) * 100) + "%"; }
  function fmtNum(v) { return v == null ? "—" : Number(v).toFixed(2).replace(/\.00$/, ""); }
  function today() { return LK.dateISO(); }
  function statusLabel(s) { return s === "mastered" ? "已掌握" : s === "learning" ? "学习中" : "未评估"; }
  function phaseLabel(p) { return PHASE[p] || p; }
  function patternLabel(p) { return PATTERNS[p] || p; }
  function kindLabel(k) { return KIND_LABEL[k] || k; }

  function loadState() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      const parsed = raw ? JSON.parse(raw) : {};
      return parsed && typeof parsed === "object" ? parsed : {};
    } catch (e) { return {}; }
  }
  function saveState() {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(engine.stateJSON()));
      savedOK = true;
    } catch (e) { savedOK = false; }
  }
  function exportState() {
    const payload = {
      blueprint_id: BP.id, exported_at: new Date().toISOString(),
      state: engine.stateJSON(),
    };
    const blob = new Blob([JSON.stringify(payload, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `learnkit-blueprint-${BP.id}-progress.json`;
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
    notice = "进度已导出为 JSON";
    render();
  }
  function importStateFile(file) {
    const reader = new FileReader();
    reader.onload = () => {
      try {
        const parsed = JSON.parse(String(reader.result || ""));
        const raw = parsed && typeof parsed === "object" && parsed.state && typeof parsed.state === "object"
          ? parsed.state : parsed;
        if (!raw || typeof raw !== "object" || Array.isArray(raw)) throw new Error("JSON 顶层必须是对象");
        for (const key of ["responses", "reviews", "activities"]) {
          if (raw[key] != null && (typeof raw[key] !== "object" || Array.isArray(raw[key]))) {
            throw new Error(`字段 ${key} 必须是对象`);
          }
        }
        engine = new LK.LearningEngine(BP, {
          responses: raw.responses || {}, reviews: raw.reviews || {}, activities: raw.activities || {},
        });
        notice = "进度已导入并保存到本机";
        saveState();
        render();
      } catch (err) {
        notice = "导入失败：" + err.message;
        render();
      }
    };
    reader.onerror = () => { notice = "导入失败：无法读取文件"; render(); };
    reader.readAsText(file);
  }
  function initTheme() {
    let saved = null;
    try { saved = localStorage.getItem(THEME_KEY); } catch (e) {}
    if (saved === "dark" || saved === "light") document.documentElement.dataset.theme = saved;
    else document.documentElement.removeAttribute("data-theme");
  }
  function effectiveTheme() {
    const attr = document.documentElement.dataset.theme;
    if (attr) return attr;
    return window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
  }
  function toggleTheme() {
    const next = effectiveTheme() === "dark" ? "light" : "dark";
    document.documentElement.dataset.theme = next;
    try { localStorage.setItem(THEME_KEY, next); } catch (e) {}
    render();
  }
  function resetProgress() {
    if (!window.confirm("清空本机保存的诊断、练习与复习进度？此操作不能撤销。")) return;
    try { localStorage.removeItem(STORAGE_KEY); } catch (e) {}
    engine = new LK.LearningEngine(BP, {});
    go("overview");
    render();
  }

  function route() {
    const raw = (location.hash || "").replace(/^#/, "");
    if (!raw) return { view: "overview", node: null };
    const [view, node] = raw.split("/");
    return { view: VIEWS.includes(view) ? view : "overview", node: node || null };
  }
  function go(view, node) {
    const hash = "#" + view + (node ? "/" + node : "");
    if (location.hash === hash) { render(); window.scrollTo(0, 0); }
    else location.hash = hash;
  }
  function rerenderKeepScroll() {
    const y = window.scrollY;
    render();
    window.scrollTo(0, y);
  }

  function itemStatuses(phases) {
    const items = engine.itemsForPhases(phases);
    const answered = items.filter(it => engine.state.responses[it.id]).length;
    return { total: items.length, answered };
  }
  function masteredStats() {
    const all = engine.mastery();
    const values = Object.values(all);
    return {
      all,
      mastered: values.filter(v => v.mastered).length,
      total: values.length,
      percent: values.length ? Math.round(values.filter(v => v.mastered).length / values.length * 100) : 0,
    };
  }

  function renderShell(routeState, selectedNode) {
    const stats = masteredStats();
    const diag = itemStatuses(["diagnostic"]);
    const due = engine.reviewQueue(today()).length;
    const navCounts = {
      roadmap: `${stats.mastered}/${stats.total}`,
      diagnose: `${diag.answered}/${diag.total}`,
      practice: (() => { const x = itemStatuses(["practice"]); return `${x.answered}/${x.total}`; })(),
      posttest: (() => { const x = itemStatuses(["posttest", "transfer"]); return `${x.answered}/${x.total}`; })(),
      review: due > 0 ? `${due} 到期` : "",
    };
    const activeView = routeState.view === "module" ? "roadmap" : routeState.view;
    const navItems = SIDE_NAV.concat((BP.appendices && BP.appendices.length) ? [["appendices", "附录"]] : []);
    const nav = navItems.map(([view, label], i) => {
      const active = view === activeView;
      const count = navCounts[view] || "";
      return `<button type="button" class="nav-btn${active ? " active" : ""}" data-view="${view}" ${active ? 'aria-current="page"' : ""}>
        <span class="nav-label"><span class="nav-idx">${String(i + 1).padStart(2, "0")}</span>${esc(label)}</span>
        ${count ? `<span class="nav-count">${esc(count)}</span>` : ""}
      </button>`;
    }).join("");
    const viewHtml = renderView(routeState, selectedNode);
    const themeLabel = effectiveTheme() === "dark" ? "切到浅色" : "切到深色";
    return `<div class="shell">
      <aside class="sidebar">
        <div class="brand">
          <span class="brand-mark">LK</span>
          <span><strong>LEARN KIT</strong><small>学习蓝图 · learning blueprint</small></span>
        </div>
        <div class="side-title">
          <h2>${esc(BP.title)}</h2>
          <p>${esc(BP.summary || "")}</p>
        </div>
        <div class="side-progress">
          <div class="progress-ring" style="--p:${stats.percent}" role="img" aria-label="已掌握 ${stats.percent}%"><span>${stats.percent}%</span></div>
          <div>
            <strong>${stats.mastered} / ${stats.total} 节点掌握</strong>
            <small>凭当前证据加权，阈值 ${Math.round((engine.threshold || 0.8) * 100)}%</small>
          </div>
        </div>
        <nav class="nav" aria-label="学习导航">${nav}</nav>
        <div class="side-actions">
          <button type="button" class="side-btn" data-action="theme-toggle">${themeLabel}</button>
          <button type="button" class="side-btn" data-action="export-state">导出进度</button>
          <button type="button" class="side-btn" data-action="import-state">导入进度</button>
          <input type="file" id="import-state-file" accept=".json,application/json" hidden>
          <button type="button" class="side-btn" data-action="reset">重置进度</button>
          <div class="side-note">${savedOK ? esc(notice || "进度已保存到本机") : "本机保存不可用，仅本次会话生效"}</div>
        </div>
      </aside>
      <main class="main">
        <header class="topbar">
          <p class="eyebrow">LEARN KIT · 学习蓝图 / ${esc(BP.id)}</p>
          <span class="pattern-chip">${esc(patternLabel(BP.primary_pattern))} · ${esc(BP.language)}${BP.target_language ? " → " + esc(BP.target_language) : ""}</span>
        </header>
        <div class="view" id="view">${viewHtml}</div>
        <footer class="page-foot">
          <span>${esc(BP.title)} · 学习蓝图 ${esc(BP.version || "0.1")}</span>
          <span>单文件离线 · 进度保存在 localStorage</span>
        </footer>
      </main>
    </div>`;
  }

  function renderView(r, selectedNode) {
    if (r.view === "roadmap") return viewRoadmap();
    if (r.view === "module") return viewModule(selectedNode);
    if (r.view === "diagnose") return viewQuestionSet("diagnose");
    if (r.view === "practice") return viewQuestionSet("practice");
    if (r.view === "posttest") return viewQuestionSet("posttest");
    if (r.view === "review") return viewReview();
    if (r.view === "sources") return viewSources();
    if (r.view === "appendices") return viewAppendices();
    return viewOverview();
  }

  function nextStep() {
    const d = itemStatuses(["diagnostic"]);
    if (d.total && d.answered < d.total) {
      return { kicker: "下一步", title: "先做诊断，找到盲区", text: "诊断会按能力节点给出证据；不会的题直接提交也可进入下一题。", button: "开始诊断", view: "diagnose" };
    }
    const path = engine.path(1);
    if (path.length) {
      return { kicker: "下一步", title: "学习：" + path[0].title, text: path[0].reason || "按学习路线补齐当前短板。", button: "进入模块", view: "module", node: path[0].node_id };
    }
    const p = itemStatuses(["posttest", "transfer"]);
    if (p.total && p.answered < p.total) {
      return { kicker: "下一步", title: "完成后测 / 迁移", text: "用后测与迁移任务检验学习是否真正发生。", button: "去做后测", view: "posttest" };
    }
    const due = engine.reviewQueue(today()).length;
    if (due) return { kicker: "下一步", title: `${due} 个节点到期复习`, text: "用主动回忆回访；记住的推进下一轮，忘记的重置复习节奏。", button: "去复习", view: "review" };
    return { kicker: "下一步", title: "保持节奏", text: "当前没有待完成的主线任务；可以回看学习路线或等待复习到期。", button: "查看学习路线", view: "roadmap" };
  }

  function viewOverview() {
    const stats = masteredStats();
    const diag = engine.mastery(["diagnostic"]);
    const post = engine.mastery(["practice", "posttest", "transfer"]);
    const diagItems = itemStatuses(["diagnostic"]);
    const postItems = itemStatuses(["practice", "posttest", "transfer"]);
    const blind = Object.keys(diag).filter(nid => !diag[nid].mastered);
    const assessedDiag = Object.values(diag).filter(x => x.mastery != null);
    const diagAvg = assessedDiag.length ? assessedDiag.reduce((a, x) => a + x.mastery, 0) / assessedDiag.length : null;
    const assessedPost = Object.values(post).filter(x => x.mastery != null);
    const postAvg = assessedPost.length ? assessedPost.reduce((a, x) => a + x.mastery, 0) / assessedPost.length : null;
    const activities = BP.activities || [];
    const doneActs = activities.filter(a => engine.state.activities[a.id]).length;
    const next = nextStep();
    const nextBtn = `<button type="button" class="btn btn-primary" data-view="${next.view}" ${next.node ? `data-node="${esc(next.node)}"` : ""}>${esc(next.button)}</button>`;
    const blindHtml = blind.length ? `<ul class="evidence-list">${blind.map(nid => {
      const m = diag[nid], node = engine.nodes[nid];
      const status = m.status === "unassessed" ? "待诊断" : `诊断 ${pct(m.mastery)}`;
      return `<li class="item-status"><span><strong>${esc(node.title)}</strong> <span class="small">· ${esc(status)}</span></span><button type="button" class="btn-link" data-view="module" data-node="${esc(nid)}">去学习</button></li>`;
    }).join("")}</ul>` : `<div class="empty"><strong>${diagItems.answered ? "诊断过关" : "尚未诊断"}</strong>${diagItems.answered ? "所有诊断节点达到掌握阈值。" : "完成『诊断』后，这里会列出需要优先补齐的能力节点。"}</div>`;
    const compareRows = BP.nodes.map(node => {
      const pre = diag[node.id].mastery, after = post[node.id].mastery;
      const preW = pre == null ? 0 : Math.round(pre * 100);
      const postW = after == null ? 0 : Math.round(after * 100);
      return `<div class="compare-row">
        <div class="compare-title">${esc(node.title)}</div>
        <div class="compare-bars">
          <div class="compare-bar"><span class="bar-label">前测</span><span class="bar-track"><span class="bar-fill pre" style="width:${preW}%"></span></span><span class="compare-val">${pct(pre)}</span></div>
          <div class="compare-bar"><span class="bar-label">学后</span><span class="bar-track"><span class="bar-fill post" style="width:${postW}%"></span></span><span class="compare-val">${pct(after)}</span></div>        </div>
      </div>`;
    }).join("");
    const compareNote = postItems.answered === 0 ? "完成『练习 / 后测 / 迁移』后，这里会显示每个节点的前测 → 学后对比与提升。" : "对比前测（诊断）与学后证据（练习 + 后测 + 迁移）；重点看盲区是否缩小、哪些节点仍需要复习。";
    return `<section class="hero">
        <div class="hero-copy">
          <p class="eyebrow">${esc(patternLabel(BP.primary_pattern))} · 学习蓝图</p>
          <h1 class="hero-title">${esc(BP.title)}</h1>
          <p class="lede">${esc(BP.summary || "")}</p>
          <div class="hero-actions">${nextBtn}<button type="button" class="btn btn-ghost" data-view="roadmap">查看学习路线</button></div>
        </div>
        <div class="hero-outcome"><span>学完能做到</span><p>${esc(BP.outcome || "")}</p></div>
      </section>
      <div class="metric-strip">
        <div class="metric"><span>已掌握节点</span><strong>${stats.mastered} / ${stats.total}</strong><small>按证据加权</small></div>
        <div class="metric"><span>诊断盲区</span><strong>${blind.length}</strong><small>${diagItems.answered}/${diagItems.total} 题已答</small></div>
        <div class="metric"><span>学习活动完成</span><strong>${doneActs} / ${activities.length}</strong><small>动手与解释</small></div>
        <div class="metric"><span>学后证据平均</span><strong>${postAvg == null ? "—" : pct(postAvg)}</strong><small>前测 ${diagAvg == null ? "—" : pct(diagAvg)} · 练习/后测/迁移</small></div>
      </div>
      <div class="grid-two">
        <section class="panel">
          <div class="panel-head"><div><span class="section-kicker">${esc(next.kicker)}</span><h2>${esc(next.title)}</h2></div></div>
          <p class="muted">${esc(next.text)}</p>
          <div class="hero-actions" style="margin-top:14px">${nextBtn}</div>
          <p class="rule-note">${diagItems.answered === diagItems.total && diagItems.total ? "诊断已完成。盲区会随着练习与后测更新。" : "规则：诊断 → 学习路线 → 练习 → 后测 / 迁移 → 复习。"}</p>
        </section>
        <section class="panel">
          <div class="panel-head"><div><span class="section-kicker">Blind spots</span><h2>诊断盲区</h2></div></div>
          ${blindHtml}
        </section>
      </div>
      <section class="panel">
        <div class="panel-head"><div><span class="section-kicker">Pre → Post</span><h2>看见提升</h2></div></div>
        <p class="small" style="margin-bottom:14px">${compareNote}</p>
        <div class="compare-list">${compareRows}</div>
      </section>`;
  }

  function viewRoadmap() {
    const path = engine.path();
    const mastery = engine.mastery();
    const nextId = path.length ? path[0].node_id : null;
    const banner = path.length
      ? `<div class="path-banner"><div><strong>下一站：${esc(path[0].title)}</strong><p>${esc(path[0].reason || "")}</p></div><button type="button" class="btn btn-primary btn-small" data-view="module" data-node="${esc(path[0].node_id)}">进入模块</button></div>`
      : `<div class="path-banner"><div><strong>主线已清空</strong><p>所有节点达到掌握阈值；接下来用后测与间隔复习保持。</p></div><button type="button" class="btn btn-small" data-view="posttest">去做后测</button></div>`;
    const pathSteps = path.slice(0, 4).map((step, i) => `<div class="path-step">
        <span class="step-num">${String(i + 1).padStart(2, "0")}</span>
        <div><p class="step-title">${esc(step.title)}</p><p class="step-reason">${esc(step.reason || "可以开始学习")}</p></div>
      </div>`).join("");
    const pathHtml = path.length ? `<section class="panel" style="padding-top:0;border-bottom:0"><div class="panel-head"><div><span class="section-kicker">Next steps</span><h2>优先顺序</h2></div></div><div>${pathSteps}</div></section>` : "";
    const allNodes = BP.nodes.map((node, i) => {
      const info = mastery[node.id];
      const isNext = node.id === nextId;
      const prereqTitles = (node.prerequisites || []).map(pid => engine.nodes[pid]?.title || pid);
      const linkedItems = engine.itemsForPhases(["diagnostic", "practice", "posttest", "transfer"]).filter(it => it.node === node.id);
      const answered = linkedItems.filter(it => engine.state.responses[it.id]).length;
      const bar = info.mastery == null ? 0 : Math.round(info.mastery * 100);
      return `<div class="node-row">
        <div class="node-index">${String(i + 1).padStart(2, "0")}</div>
        <div>
          <h3 class="node-title">${esc(node.title)} ${isNext ? '<span class="tag tag-teal">下一步</span>' : ""}</h3>
          <p class="node-meta">${esc(node.objective || "")}</p>
          <div class="mastery-line"><span class="bar-track"><span class="bar-fill ${info.mastered ? "good" : ""}" style="width:${bar}%"></span></span><span class="mastery-value">${info.mastery == null ? "—" : pct(info.mastery)}</span></div>
          ${prereqTitles.length ? `<p class="prereq">前置：${esc(prereqTitles.join("、"))} · ${answered}/${linkedItems.length} 题已作答</p>` : `<p class="prereq">${answered}/${linkedItems.length} 题已作答</p>`}
        </div>
        <div class="node-action">
          <span class="status-badge ${info.status}">${statusLabel(info.status)}</span>
          <button type="button" class="btn btn-small" data-view="module" data-node="${esc(node.id)}">学习模块</button>
        </div>
      </div>`;
    }).join("");
    return `<div class="view-head"><p class="eyebrow">ROADMAP / 学习路线</p><h1>按前置关系，补齐真正缺的节点</h1><p class="lede">节点不是固定章节目录：先做诊断，再按依赖与掌握度动态排序。每个节点都要有可观察的掌握证据。</p></div>
      ${banner}${pathHtml}
      <section class="panel" style="${path.length ? "" : "padding-top:0"}"><div class="panel-head"><div><span class="section-kicker">All nodes</span><h2>${BP.nodes.length} 个能力节点</h2></div></div><div class="node-list">${allNodes}</div></section>`;
  }

  function viewModule(nodeId) {
    const node = engine.nodes[nodeId];
    if (!node) return `<div class="empty"><strong>找不到这个模块</strong>请回到学习路线重新选择。</div>`;
    const index = BP.nodes.findIndex(n => n.id === nodeId);
    const info = engine.mastery()[nodeId];
    const activities = (BP.activities || []).filter(a => (a.nodes || []).includes(nodeId));
    const items = (BP.items || []).filter(it => it.node === nodeId);
    const sourceMap = Object.fromEntries((BP.sources || []).map(s => [s.id, s]));
    const sources = (node.source_ids || []).map(sid => sourceMap[sid]).filter(Boolean);
    const actHtml = activities.length ? activities.map(a => `<article class="activity-card">
        <label class="activity-check">
          <input type="checkbox" data-action="activity-toggle" data-aid="${esc(a.id)}" ${engine.state.activities[a.id] ? "checked" : ""}>
          <span class="activity-title">${esc(a.title)}</span>
        </label>
        <div class="activity-meta"><span class="tag tag-teal">${esc(ACT_PATTERNS[a.pattern] || a.pattern)}</span><span class="tag">${esc(a.duration_min)} 分钟</span><span class="tag">${esc(a.id)}</span></div>
        <p class="activity-body">${esc(a.instructions)}</p>
        ${a.feedback ? `<p class="activity-feedback">反馈检查：${esc(a.feedback)}</p>` : ""}
      </article>`).join("") : `<div class="empty"><strong>这个节点暂无活动</strong>可以先用练习与来源自学。</div>`;
    const itemRows = items.length ? items.map(it => {
      const rec = engine.state.responses[it.id];
      const target = it.phase === "diagnostic" ? "diagnose" : it.phase === "practice" ? "practice" : "posttest";
      return `<li class="item-status"><span><span class="tag">${esc(phaseLabel(it.phase))}</span> ${esc(it.id)} · ${esc(kindLabel(it.kind))} ${rec ? `· ${pct(rec.score)}` : ""}</span><button type="button" class="btn-link" data-view="${target}">去${it.phase === "diagnostic" ? "诊断" : it.phase === "practice" ? "练习" : "后测"}</button></li>`;
    }).join("") : `<li class="small">暂无关联题目</li>`;
    const srcHtml = sources.length ? sources.map(s => {
      const title = s.url
        ? `<a href="${esc(s.url)}" target="_blank" rel="noopener">${esc(s.title)}</a>`
        : `<span>${esc(s.title)}</span>`;
      return `<li>${title}<br><span class="source-locator">${esc(s.kind)}${s.locator ? " · " + esc(s.locator) : ""}</span></li>`;
    }).join("") : `<li class="small">未引用外部来源</li>`;
    const nextNode = BP.nodes[index + 1];
    return `<button type="button" class="back-link" data-view="roadmap">← 返回学习路线</button>
      <div class="view-head"><p class="eyebrow">MODULE ${String(index + 1).padStart(2, "0")} / ${esc(node.type)}</p><h1>${esc(node.title)}</h1><p class="lede">${esc(node.objective || "")}</p></div>
      <div class="module-layout">
        <div>
          <section class="panel" style="padding-top:0"><div class="panel-head"><div><span class="section-kicker">Learning activities</span><h2>动手学</h2></div></div><div class="activity-list">${actHtml}</div></section>
          ${nextNode ? `<div class="callout" style="margin-top:20px"><strong>下一节点：${esc(nextNode.title)}</strong><p>${esc(nextNode.objective || "")}</p><div class="hero-actions" style="margin-top:12px"><button type="button" class="btn btn-small" data-view="module" data-node="${esc(nextNode.id)}">前往下一节点</button></div></div>` : ""}
        </div>
        <aside class="module-aside">
          <div class="aside-block"><h3>掌握状态</h3><span class="status-badge ${info.status}">${statusLabel(info.status)} ${info.mastery == null ? "" : "· " + pct(info.mastery)}</span><div class="mastery-line"><span class="bar-track"><span class="bar-fill ${info.mastered ? "good" : ""}" style="width:${info.mastery == null ? 0 : Math.round(info.mastery * 100)}%"></span></span></div></div>
          <div class="aside-block"><h3>学完的证据</h3><ul class="evidence-list">${(node.evidence || []).map(x => `<li>${esc(x)}</li>`).join("")}</ul></div>
          <div class="aside-block"><h3>常见误解</h3><ul class="misconception-list">${(node.misconceptions || []).map(x => `<li>${esc(x)}</li>`).join("")}</ul></div>
          <div class="aside-block"><h3>关联题目</h3><ul class="side-list">${itemRows}</ul></div>
          <div class="aside-block"><h3>来源</h3><ul class="side-list">${srcHtml}</ul></div>
        </aside>
      </div>`;
  }

  function renderQuestion(item) {
    const rec = engine.state.responses[item.id];
    const answered = Boolean(rec);
    const disabled = answered ? "disabled" : "";
    let body = "";
    if (item.kind === "single_choice") {
      const opts = Object.entries(item.options || {}).sort(([a], [b]) => a.localeCompare(b));
      body = `<div class="choice-list">${opts.map(([k, v]) => {
        let cls = "choice";
        if (answered) {
          if (k === item.answer) cls += " correct";
          else if (rec.response === k) cls += " wrong";
        }
        return `<button type="button" class="${cls}" data-action="choice" data-qid="${esc(item.id)}" data-choice="${esc(k)}" ${disabled}><span class="choice-key">${esc(k)}</span><span>${esc(v)}</span></button>`;
      }).join("")}</div>`;
    } else if (item.kind === "multi_choice") {
      const chosen = new Set(Array.isArray(rec && rec.response) ? rec.response : []);
      const opts = Object.entries(item.options || {}).sort(([a], [b]) => a.localeCompare(b));
      body = `<form class="q-form" data-qid="${esc(item.id)}" data-kind="multi_choice"><div class="choice-list">${opts.map(([k, v]) => `<label class="check-row"><input type="checkbox" name="choice" value="${esc(k)}" ${chosen.has(k) ? "checked" : ""} ${disabled}><span><strong>${esc(k)}.</strong> ${esc(v)}</span></label>`).join("")}</div>${answered ? "" : '<button type="submit" class="btn btn-primary btn-small">提交答案</button>'}</form>`;
    } else if (item.kind === "numeric" || item.kind === "short_answer") {
      const val = rec ? rec.response : "";
      body = `<form class="q-form" data-qid="${esc(item.id)}" data-kind="${item.kind}"><div class="input-row"><input class="text-input" name="answer" type="${item.kind === "numeric" ? "text" : "text"}" inputmode="${item.kind === "numeric" ? "decimal" : "text"}" value="${esc(val)}" placeholder="${item.kind === "numeric" ? "输入数字" : "输入你的答案"}" ${answered ? "readonly" : "required"} ${disabled}>${answered ? "" : '<button type="submit" class="btn btn-primary btn-small">检查</button>'}</div></form>`;
    } else if (item.kind === "rubric_task") {
      const saved = rec && rec.response && rec.response.scores ? rec.response.scores : {};
      const rows = (item.rubric || []).map((r, idx) => {
        const levels = r.levels || [];
        const options = levels.map((lv, li) => {
          const value = lv.score != null ? lv.score : li;
          return `<option value="${esc(value)}" ${String(saved[r.criterion]) === String(value) ? "selected" : ""}>${esc(lv.label)} — ${esc(lv.descriptor)}</option>`;
        }).join("");
        return `<div class="rubric-row"><label class="rubric-criterion" for="rub-${esc(item.id)}-${idx}">${esc(r.criterion)}<span class="rubric-weight">权重 ${Math.round((r.weight ?? 1) * 100)}%</span></label><select class="rubric-select" id="rub-${esc(item.id)}-${idx}" name="rubric" data-criterion="${esc(r.criterion)}" ${disabled} ${answered ? "" : "required"}><option value="">选择水平…</option>${options}</select></div>`;
      }).join("");
      body = `<form class="q-form" data-qid="${esc(item.id)}" data-kind="rubric_task">${rows}${answered ? "" : '<button type="submit" class="btn btn-primary btn-small">提交自评</button>'}</form>`;
    } else if (item.kind === "structured") {
      const val = rec && typeof rec.response === "string" ? rec.response : (rec ? JSON.stringify(rec.response) : "");
      body = `<form class="q-form" data-qid="${esc(item.id)}" data-kind="structured"><textarea class="textarea" name="answer" placeholder='{"field":"value"}' ${answered ? "readonly" : "required"} ${disabled}>${esc(val)}</textarea>${answered ? "" : '<button type="submit" class="btn btn-primary btn-small" style="margin-top:9px">提交检查</button>'}</form>`;
    } else if (item.kind === "code") {
      body = `<div class="feedback neutral">代码题需要本地测试执行器；当前单文件学习主页不执行代码，请在本地运行测试后再记录。</div>`;
    }
    const feedback = answered && rec.feedback ? `<div class="feedback ${rec.correct === true ? "ok" : rec.correct === false ? "bad" : "neutral"}">${esc(rec.feedback)}</div>` : "";
    const actions = answered ? `<div class="q-actions"><span class="q-score">${esc(kindLabel(item.kind))} · 得分 ${pct(rec.score)}</span><button type="button" class="btn-link" data-action="retry" data-qid="${esc(item.id)}">再试一次</button></div>` : "";
    return `<article class="question${answered ? " answered" : ""}" id="q-${esc(item.id)}" data-qid="${esc(item.id)}">
      <div class="q-head"><span class="q-id">${esc(item.id)}</span><span class="phase-tag">${esc(phaseLabel(item.phase))}</span><span class="q-node">${esc(item.node)} · ${esc(kindLabel(item.kind))}</span></div>
      <h3 class="q-prompt">${esc(item.prompt)}</h3>
      ${body}${feedback}${actions}
    </article>`;
  }

  function viewQuestionSet(kind) {
    const map = {
      diagnose: { phases: ["diagnostic"], eyebrow: "DIAGNOSE / 诊断", title: "先测，再学", lede: "凭直觉作答，不会就留空提交；提交后会立即看到结果与解析。诊断结果会生成每个节点的盲区图。", next: "practice" },
      practice: { phases: ["practice"], eyebrow: "PRACTICE / 练习", title: "在练习里试错", lede: "这里按能力节点练习；提交后立即反馈，答错可以看解析再试一次。", next: "posttest" },
      posttest: { phases: ["posttest", "transfer"], eyebrow: "POSTTEST / 后测与迁移", title: "检验能否迁移", lede: "后测与迁移任务用来检验学习是否真正发生；完成后回总览看前测到后测的变化。", next: "overview" },
    }[kind];
    const items = engine.itemsForPhases(map.phases);
    const done = items.filter(it => engine.state.responses[it.id]).length;
    const allDone = items.length && done === items.length;
    const list = items.length ? items.map(renderQuestion).join("") : `<div class="empty"><strong>这一类还没有题目</strong>继续学习路线或查看其他视图。</div>`;
    let banner = "";
    if (allDone) {
      const diag = engine.diagnose();
      if (kind === "diagnose") {
        const blind = diag.blind_spots.map(nid => engine.nodes[nid]?.title || nid);
        banner = `<div class="complete-banner"><div><strong>诊断完成</strong><p>${blind.length ? "当前盲区：" + esc(blind.slice(0, 4).join("、")) + (blind.length > 4 ? " 等" : "") : "所有节点达到诊断掌握阈值。"}</p></div><div class="step-actions"><button type="button" class="btn btn-primary btn-small" data-view="roadmap">看学习路线</button><button type="button" class="btn btn-small" data-view="overview">回总览</button></div></div>`;
      } else if (kind === "practice") {
        banner = `<div class="complete-banner"><div><strong>练习完成</strong><p>下一步可以进入后测 / 迁移，或回学习路线继续未掌握节点。</p></div><div class="step-actions"><button type="button" class="btn btn-primary btn-small" data-view="posttest">去做后测</button><button type="button" class="btn btn-small" data-view="overview">回总览</button></div></div>`;
      } else {
        banner = `<div class="complete-banner"><div><strong>后测完成</strong><p>去总览看每个节点的前测 → 后测变化，再把到期节点交给复习队列。</p></div><div class="step-actions"><button type="button" class="btn btn-primary btn-small" data-view="overview">看提升</button><button type="button" class="btn btn-small" data-view="review">看复习队列</button></div></div>`;
      }
    }
    return `<div class="view-head"><p class="eyebrow">${map.eyebrow}</p><h1>${map.title}</h1><p class="lede">${map.lede}</p><p class="small" style="margin-top:10px">${done} / ${items.length} 题已作答</p></div>
      <div class="question-list">${list}</div>${banner}`;
  }

  function viewReview() {
    const due = engine.reviewQueue(today());
    const upcoming = engine.reviewQueue(today(), true).filter(x => x.days_until > 0);
    const reviews = engine.state.reviews || {};
    const dueHtml = due.length ? `<div class="review-list">${due.map(x => `<article class="review-card">
        <div><h3>${esc(x.title)}</h3><p class="review-meta">第 ${x.stage + 1} / ${engine.intervals.length} 轮 · 到期 ${esc(x.due_on)} · 掌握度 ${pct(x.mastery)}</p></div>
        <div class="review-actions"><button type="button" class="btn btn-primary btn-small" data-action="review-pass" data-node="${esc(x.node_id)}">记住了</button><button type="button" class="btn btn-small" data-action="review-fail" data-node="${esc(x.node_id)}">又忘了</button></div>
      </article>`).join("")}</div>` : `<div class="empty"><strong>今天没有到期复习</strong>${upcoming.length ? "下一轮会在下方日期到期；先继续学习或完成诊断。" : "节点达到掌握阈值后，会进入 1 / 3 / 7 / 14 天复习队列。"}</div>`;
    const upcomingHtml = upcoming.length ? `<section class="panel"><div class="panel-head"><div><span class="section-kicker">Scheduled</span><h2>接下来</h2></div></div><div class="review-list">${upcoming.map(x => `<article class="review-card"><div><h3>${esc(x.title)}</h3><p class="review-meta">第 ${x.stage + 1} 轮 · ${esc(x.due_on)} 到期 · 还有 ${x.days_until} 天</p></div><span class="status-badge">待到期</span></article>`).join("")}</div></section>` : "";
    const allCount = Object.keys(reviews).length;
    return `<div class="view-head"><p class="eyebrow">REVIEW / 间隔复习</p><h1>把看懂变成记住</h1><p class="lede">节点掌握后进入 1 / 3 / 7 / 14 天队列。到期时先主动回忆，再回来点「记住了」或「又忘了」。</p><p class="small" style="margin-top:10px">${allCount} 个节点已进入复习队列 · 今天 ${due.length} 个到期</p></div>
      ${dueHtml}${upcomingHtml}
      <section class="panel"><div class="panel-head"><div><span class="section-kicker">Intervals</span><h2>复习节奏</h2></div></div><p class="muted">${engine.intervals.join(" / ")} 天；每次通过推进一轮，忘记则回到第 1 轮。所有记录只保存在本机浏览器。</p></section>`;
  }

  function viewSources() {
    const sources = BP.sources || [];
    const list = sources.length ? sources.map(s => `<article class="source-item">
        <div class="source-item-head"><span class="source-kind">${esc(s.kind)}</span><span class="source-locator">${esc(s.id)}${s.accessed ? " · 查阅 " + esc(s.accessed) : ""}</span></div>
        <h3 class="source-title">${esc(s.title)}</h3>
        ${s.url ? `<a class="source-url" href="${esc(s.url)}" target="_blank" rel="noopener">${esc(s.url)}</a>` : ""}
        ${s.locator ? `<p class="source-locator">位置：${esc(s.locator)}</p>` : ""}
        ${s.notes ? `<p class="source-note">${esc(s.notes)}</p>` : ""}
      </article>`).join("") : `<div class="empty"><strong>暂无来源</strong>这份蓝图还没有引用外部资料。</div>`;
    return `<div class="view-head"><p class="eyebrow">SOURCES / 来源</p><h1>每个判断，都能回到材料</h1><p class="lede">来源是蓝图的一部分：能力节点与题目通过 source_ids 引用它们；链接在离线文件中只作为原始出处地址。</p></div><div class="source-list">${list}</div>`;
  }

  function viewAppendices() {
    const items = BP.appendices || [];
    const list = items.length ? items.map(a => `<article class="appendix">
        <div class="source-item-head"><span class="source-kind">${esc(a.kind || "appendix")}</span><span class="source-locator">${esc(a.id)}</span></div>
        <h2 class="section-title">${esc(a.title)}</h2>
        <div class="appendix-body">${esc(a.body)}</div>
      </article>`).join("") : `<div class="empty"><strong>暂无附录</strong>这份蓝图没有额外附录。</div>`;
    return `<div class="view-head"><p class="eyebrow">APPENDICES / 附录</p><h1>迁移保留的补充内容</h1><p class="lede">来自旧学习包或蓝图作者的速查、数据集、图表说明、概念图解与附件目录；便于在单个页面内完整查阅。</p></div><div class="appendix-list">${list}</div>`;
  }

  function render() {
    const r = route();
    let selectedNode = r.node;
    if (r.view === "module") {
      if (!selectedNode || !engine.nodes[selectedNode]) {
        const p = engine.path(1);
        selectedNode = p.length ? p[0].node_id : (BP.nodes[0] && BP.nodes[0].id);
      }
    }
    app.innerHTML = renderShell(r, selectedNode);
    document.title = `${BP.title} · Learn Kit`;
  }

  function answer(qid, response, opts) {
    try {
      engine.recordResponse(qid, response, opts || {});
      saveState();
      rerenderKeepScroll();
    } catch (err) {
      console.error(err);
      window.alert("记录答案失败：" + err.message);
    }
  }

  document.addEventListener("click", ev => {
    const nav = ev.target.closest("[data-view]");
    if (nav) {
      ev.preventDefault();
      go(nav.dataset.view, nav.dataset.node || null);
      return;
    }
    const target = ev.target.closest("[data-action]");
    if (!target) return;
    const action = target.dataset.action;
    if (action === "theme-toggle") { toggleTheme(); return; }
    if (action === "export-state") { exportState(); return; }
    if (action === "import-state") {
      const input = document.getElementById("import-state-file");
      if (input) input.click();
      return;
    }
    if (action === "reset") {
      try { localStorage.removeItem(STORAGE_KEY); } catch (e) {}
      engine = new LK.LearningEngine(BP, {});
      notice = "进度已重置";
      saveState();
      go("overview");
      render();
      return;
    }
    if (action === "choice") {
      if (target.disabled) return;
      answer(target.dataset.qid, target.dataset.choice);
      return;
    }
    if (action === "retry") {
      const qid = target.dataset.qid;
      delete engine.state.responses[qid];
      saveState();
      rerenderKeepScroll();
      return;
    }
    if (action === "activity-toggle") {
      engine.toggleActivity(target.dataset.aid);
      saveState();
      rerenderKeepScroll();
      return;
    }
    if (action === "review-pass" || action === "review-fail") {
      engine.recordReview(target.dataset.node, action === "review-pass");
      saveState();
      rerenderKeepScroll();
    }
  });

  document.addEventListener("change", ev => {
    if (ev.target && ev.target.id === "import-state-file" && ev.target.files && ev.target.files[0]) {
      importStateFile(ev.target.files[0]);
      ev.target.value = "";
    }
  });

  document.addEventListener("submit", ev => {
    const form = ev.target.closest("form.q-form");
    if (!form) return;
    ev.preventDefault();
    const qid = form.dataset.qid;
    const kind = form.dataset.kind;
    const item = engine.items[qid];
    if (!item) return;
    if (kind === "multi_choice") {
      const vals = [...form.querySelectorAll('input[name="choice"]:checked')].map(x => x.value);
      answer(qid, vals);
    } else if (kind === "numeric" || kind === "short_answer") {
      const input = form.querySelector('[name="answer"]');
      answer(qid, input ? input.value : "");
    } else if (kind === "structured") {
      const input = form.querySelector('[name="answer"]');
      answer(qid, input ? input.value : "");
    } else if (kind === "rubric_task") {
      const scores = {};
      for (const sel of form.querySelectorAll("select[data-criterion]")) {
        if (sel.value === "") { sel.reportValidity(); return; }
        scores[sel.dataset.criterion] = Number(sel.value);
      }
      answer(qid, { scores }, { rubricScores: scores });
    }
  });

  window.addEventListener("hashchange", () => { render(); window.scrollTo(0, 0); });

  initTheme();
  engine = new LK.LearningEngine(BP, loadState());
  render();
})();
