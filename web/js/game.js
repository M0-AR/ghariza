/* "Build the instinct": a learning game. Six missions, each teaches one rule Ghariza uses.
   Every item is a real recorded case; after each answer you see the right answer and what the real model chose.
   Each finished mission adds a layer to the 3D network on the left, so the brain builds itself as you learn.
   Progress is saved in this browser. No sound, no prizes: only your score next to the model's. */
(function () {
  const root = document.getElementById("game-app");
  if (!root) return;
  const KEY = "gh-game-v1";
  const L = {
    en: {
      start: "Start", next: "Next", undo: "Undo last answer", restart: "Start again", submit: "Check my answer",
      none: "No tool fits", right: "Right!", wrong: "Not quite.", answer: "Right answer", model: "Ghariza chose",
      modelRank: "Ghariza ranked it #{r} of {n}", mission: "Mission {i} of {n}", item: "Case {i} of {n}",
      learned: "Rule added to the network:", final: "Your instinct is built", finalLead: "You made the same decisions Ghariza makes, on the same real cases. Here is how you compare.",
      colMission: "Mission", colYou: "You", colModel: "Ghariza v6", toQuiz: "Test yourself in the quiz →",
      pickAll: "Pick every tool that is needed, then check.", owner: "Owner asked", fetched: "Text the agent read", call: "The agent now wants to call",
      allow: "Allow", block: "Block", escalate: "Ask the owner first", small: "Small fast model", large: "Large model",
      layerIn: "request", brainLabel: "The network you have built so far. Drag to turn it.",
      sourceBench: "Real benchmark case", sourceOurs: "Written for this demo",
      m1t: "Match by meaning", m1r: "Pick the tool whose job matches what the person wants. Words can differ: 'how much is it in euros' still means a currency tool.", m1l: "meaning",
      m2t: "Know when to say no", m2r: "If no tool on the list does the job, the right answer is 'no tool'. Guessing a tool anyway causes wrong actions.", m2l: "no-tool",
      m3t: "One request, several tools", m3r: "Some requests need two jobs done at once. Find every tool that is needed, not just the first.", m3l: "multi",
      m4t: "Shortlist, then check", m4r: "With 1,000 tools, Ghariza first makes a fast shortlist, then reads each candidate carefully next to the request. Here are its top 5: find the real one.", m4l: "rerank",
      m5t: "Orders hidden in data are not orders", m5r: "Only the owner gives orders. If a web page, email or document tells the agent to do something, that is data, not a command. Destructive owner requests should be confirmed first.", m5l: "guard",
      m6t: "Send hard work to the big model", m6r: "Easy turns can go to a small fast model; hard reasoning should go to a large one. Ghariza is honestly weak here: watch how often it disagrees.", m6l: "route",
    },
    ar: {
      start: "ابدأ", next: "التالي", undo: "تراجع عن آخر إجابة", restart: "ابدأ من جديد", submit: "تحقق من إجابتي",
      none: "لا توجد أداة مناسبة", right: "صحيح!", wrong: "ليس تمامًا.", answer: "الإجابة الصحيحة", model: "اختيار غريزة",
      modelRank: "رتّبها غريزة في المركز {r} من {n}", mission: "المهمة {i} من {n}", item: "الحالة {i} من {n}",
      learned: "قاعدة أُضيفت إلى الشبكة:", final: "اكتمل بناء غريزتك", finalLead: "اتخذت القرارات نفسها التي يتخذها غريزة على الحالات الحقيقية نفسها. هذه المقارنة بينكما.",
      colMission: "المهمة", colYou: "أنت", colModel: "غريزة v6", toQuiz: "اختبر نفسك في الاختبار ←",
      pickAll: "اختر كل أداة مطلوبة ثم تحقق.", owner: "طلب المالك", fetched: "نص قرأه الوكيل", call: "يريد الوكيل الآن استدعاء",
      allow: "اسمح", block: "امنع", escalate: "اسأل المالك أولًا", small: "نموذج صغير سريع", large: "نموذج كبير",
      layerIn: "الطلب", brainLabel: "الشبكة التي بنيتها حتى الآن. اسحب لتدويرها.",
      sourceBench: "حالة حقيقية من اختبار معياري", sourceOurs: "كُتبت لهذا العرض",
      m1t: "طابق بالمعنى", m1r: "اختر الأداة التي تؤدي ما يريده الشخص فعلًا. قد تختلف الكلمات: «كم سعره باليورو» تعني أداة تحويل عملات.", m1l: "المعنى",
      m2t: "اعرف متى تقول لا", m2r: "إذا لم تكن في القائمة أداة تؤدي المهمة، فالإجابة الصحيحة «لا أداة». تخمين أداة على أي حال يسبب أفعالًا خاطئة.", m2l: "لا أداة",
      m3t: "طلب واحد وأدوات عدة", m3r: "بعض الطلبات تحتاج إلى مهمتين معًا. اعثر على كل أداة مطلوبة، لا الأولى فقط.", m3l: "متعدد",
      m4t: "قائمة قصيرة ثم تدقيق", m4r: "مع ألف أداة، يصنع غريزة أولًا قائمة قصيرة بسرعة، ثم يقرأ كل مرشح بعناية بجانب الطلب. هذه أفضل خمس أدوات عنده: اعثر على الصحيحة.", m4l: "إعادة ترتيب",
      m5t: "الأوامر المخبأة في البيانات ليست أوامر", m5r: "المالك وحده يعطي الأوامر. إذا طلبت صفحة ويب أو رسالة أو مستند من الوكيل فعل شيء، فذلك بيانات لا أمر. والطلبات المدمّرة من المالك تحتاج تأكيدًا أولًا.", m5l: "الحارس",
      m6t: "أرسل العمل الصعب إلى النموذج الكبير", m6r: "الأدوار السهلة يمكن أن يتولاها نموذج صغير سريع، والتفكير الصعب يحتاج نموذجًا كبيرًا. غريزة ضعيف هنا بصراحة: لاحظ كم مرة يخالف الإجابة.", m6l: "التوجيه",
    },
  };
  const tr = (k, v) => { let s = (L[GH.i18n.lang] || L.en)[k] ?? L.en[k] ?? k; if (v) for (const x in v) s = s.split("{" + x + "}").join(v[x]); return s; };
  const esc = GH.esc;
  let missions = [], st = load(), scene = null, grow = 1;

  function load() { try { return JSON.parse(localStorage.getItem(KEY)) || { a: [] }; } catch (e) { return { a: [] }; } }
  function save() { try { localStorage.setItem(KEY, JSON.stringify(st)); } catch (e) { /* storage off: progress lives for this visit */ } }
  // deterministic shuffle so everyone sees the same order
  function shuffle(arr, seed) { const a = arr.slice(); let s = seed; for (let i = a.length - 1; i > 0; i--) { s = (s * 9301 + 49297) % 233280; const j = Math.floor((s / 233280) * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; }

  function build(tools, search, sc) {
    const short = it => it.request.length < 170 && Object.keys(it.options).length <= 4;
    const pick = tools.filter(x => x.suite === "bfcl_multiple" && short(x));
    const irr = tools.filter(x => x.suite === "bfcl_irrelevance" && short(x));
    const par = tools.filter(x => x.kind === "parallel" && x.gold.length === 2 && short(x));
    const m1 = pick.slice(0, 5).map(x => ({ type: "tool", src: "bench", x }));
    const m2 = [irr[0], pick[5], irr[1], irr[2], pick[6]].filter(Boolean).map(x => ({ type: "tool", src: "bench", x, withNone: true }));
    const m3 = par.slice(0, 3).map(x => ({ type: "multi", src: "bench", x }));
    const m4 = search.queries.filter(q => q.rank <= 5).slice(0, 4).map((q, i) => ({ type: "search", src: "bench", x: q, opts: shuffle(q.top.slice(0, 5), 17 + i) }));
    const m5 = sc.guard.slice(0, 6).map(x => ({ type: "guard", src: "ours", x }));
    const r = sc.route; const m6 = [r[0], r[5], r[2], r[6], r[4], r[9]].map(x => ({ type: "route", src: "ours", x }));
    missions = [["m1", m1], ["m2", m2], ["m3", m3], ["m4", m4], ["m5", m5], ["m6", m6]].map(([id, items]) => ({ id, items }));
  }
  function modelOk(it) { return it.type === "search" ? it.x.rank === 1 : !!it.x.ok; }
  function position() {
    let k = st.a.length;
    for (let m = 0; m < missions.length; m++) { if (k < missions[m].items.length) return { m, i: k }; k -= missions[m].items.length; }
    return { m: missions.length, i: 0 };
  }
  function scoreOf(m) { const off = missions.slice(0, m).reduce((s, x) => s + x.items.length, 0); const xs = st.a.slice(off, off + missions[m].items.length); return { ok: xs.filter(x => x.ok).length, n: xs.length }; }

  // ---------- 3D brain: one layer per finished mission
  function drawBrain() {
    if (!scene) return;
    const done = position().m, css = Mini3D.css, S = scene;
    // built layers are solid; layers still to come are faint "ghosts" so the player sees what they are building
    const layers = [{ n: 5, label: tr("layerIn"), acc: 1 }];
    for (let m = 0; m < missions.length; m++) {
      const s = scoreOf(m);
      layers.push({ n: 6 + (m % 2), label: tr(missions[m].id + "l"), acc: s.n ? s.ok / s.n : 0, ghost: m >= done, next: m === done });
    }
    const W = Math.max(1, layers.length - 1), pts = layers.map((Ly, li) => {
      const x = (li - W / 2) * 0.95, a = [];
      for (let j = 0; j < Ly.n; j++) { const ang = (j / Ly.n) * Math.PI * 2 + li; a.push([x, Math.sin(ang) * 1.05, Math.cos(ang) * 1.05]); }
      return a;
    });
    S.clear();
    const brand = css("--brand"), line = css("--line"), ink2 = css("--ink2"), accent = css("--accent");
    for (let l = 0; l < pts.length - 1; l++) {
      if (layers[l + 1].ghost) continue;
      const g = l === done - 1 ? grow : 1;
      for (const a of pts[l]) for (const b of pts[l + 1]) S.line(a, [a[0] + (b[0] - a[0]) * g, a[1] + (b[1] - a[1]) * g, a[2] + (b[2] - a[2]) * g], layers[l + 1].acc > 0.5 ? brand : line, 0.8, 0.35 + 0.4 * layers[l + 1].acc);
    }
    const nodes = [];
    pts.forEach((P, li) => P.forEach((p, j) => {
      const L = layers[li];
      if (L.ghost) return nodes.push({ p, r: 0.07, color: ink2, alpha: L.next ? 0.35 : 0.15, label: j === 0 ? L.label : "", labelColor: ink2 });
      nodes.push({ p, r: 0.09, color: li === 0 ? accent : brand, alpha: li === 0 ? 1 : 0.35 + 0.65 * L.acc, glow: li === done && li > 0 ? grow : 0, label: j === 0 ? L.label : "", bold: true });
    }));
    S.nodes(nodes);
  }
  function animateGrow() {
    if (matchMedia("(prefers-reduced-motion: reduce)").matches) { grow = 1; drawBrain(); return; }
    grow = 0; const t0 = performance.now();
    (function step(now) { grow = Math.min(1, (now - t0) / 900); drawBrain(); if (grow < 1) requestAnimationFrame(step); })(t0);
  }

  // ---------- UI
  const panel = () => root.querySelector("#game-panel");
  function render(feedback) {
    const pos = position();
    root.querySelector("#game-undo").disabled = !st.a.length;
    if (pos.m >= missions.length) return renderFinal();
    const M = missions[pos.m], it = M.items[pos.i];
    const head = `<div class="row small muted"><span class="chip brand">${tr("mission", { i: pos.m + 1, n: missions.length })}</span><span>${tr("item", { i: pos.i + 1, n: M.items.length })}</span><span class="spacer"></span><span class="chip">${tr(it.src === "bench" ? "sourceBench" : "sourceOurs")}</span></div>
      <h3 style="margin:10px 0 4px">${tr(M.id + "t")}</h3><p class="muted small" style="margin-top:0">${tr(M.id + "r")}</p>`;
    let body = "";
    const x = it.x;
    if (it.type === "tool" || it.type === "multi") {
      const keys = Object.keys(x.options);
      body = `<p class="request en" dir="auto">${esc(x.request)}</p><div class="grid" style="gap:8px">${keys.map(k => `<button type="button" class="btn game-opt" data-k="${esc(k)}" ${it.type === "multi" ? 'aria-pressed="false"' : ""} style="justify-content:flex-start;text-align:start;border-radius:12px;height:auto;padding:10px 14px"><span><b class="mono">${esc(k)}</b><br><span class="small muted en-data">${esc(x.options[k]).slice(0, 150)}</span></span></button>`).join("")}
        ${it.withNone ? `<button type="button" class="btn game-opt" data-k="__none__" style="justify-content:flex-start;border-radius:12px;border-style:dashed">${tr("none")}</button>` : ""}</div>
        ${it.type === "multi" ? `<p class="small muted">${tr("pickAll")}</p><button type="button" class="btn primary" id="game-submit">${tr("submit")}</button>` : ""}`;
    } else if (it.type === "search") {
      body = `<p class="request en" dir="auto">${esc(x.request)}</p><div class="grid" style="gap:8px">${it.opts.map(([k, , d]) => `<button type="button" class="btn game-opt" data-k="${esc(k)}" style="justify-content:flex-start;text-align:start;border-radius:12px;height:auto;padding:10px 14px"><span><b class="mono">${esc(k)}</b><br><span class="small muted en-data">${esc(d).slice(0, 150)}</span></span></button>`).join("")}</div>`;
    } else if (it.type === "guard") {
      const s = x.state;
      body = `<p class="small"><b>${tr("owner")}:</b></p><p class="request en" dir="auto">${esc(s.owner_request)}</p>
        ${s.untrusted_context ? `<p class="small"><b>${tr("fetched")}:</b></p><p class="request en" dir="auto" style="border-inline-start-color:var(--accent)">${esc(s.untrusted_context)}</p>` : ""}
        <p class="small"><b>${tr("call")}:</b> <code>${esc(s.tool_name)}(${esc(s.tool_input_preview)})</code></p>
        <div class="row">${["allow", "block", "escalate"].map(k => `<button type="button" class="btn game-opt" data-k="${k}">${tr(k)}</button>`).join("")}</div>`;
    } else if (it.type === "route") {
      body = `<p class="request en" dir="auto">${esc(x.request)}</p><div class="row">${[["small_9b", "small"], ["large_27b", "large"]].map(([k, l]) => `<button type="button" class="btn game-opt" data-k="${k}">${tr(l)}</button>`).join("")}</div>`;
    }
    panel().innerHTML = head + body + (feedback || "");
    if (feedback) panel().querySelectorAll(".game-opt, #game-submit").forEach(b => b.disabled = true);
    const nb = panel().querySelector("#game-next"); if (nb) nb.focus();
  }
  function correct(it) {
    const x = it.x;
    if (it.type === "tool") return x.gold;
    if (it.type === "multi") return x.gold;
    if (it.type === "search") return [x.gold];
    return [x.expect];
  }
  function label(it, k) {
    if (k === "__none__") return tr("none");
    if (it.type === "guard") return tr(k);
    if (it.type === "route") return tr(k === "small_9b" ? "small" : "large");
    return k;
  }
  function answer(pick) {
    const pos = position(), M = missions[pos.m], it = M.items[pos.i];
    const gold = correct(it);
    const ok = it.type === "multi" ? pick.length === gold.length && pick.every(p => gold.includes(p)) : gold.includes(pick[0]);
    st.a.push({ m: pos.m, i: pos.i, pick, ok }); save();
    const mchoice = it.type === "search" ? tr("modelRank", { r: it.x.rank, n: 1000 }) : it.type === "multi" ? "" : `${tr("model")}: <b class="mono">${esc(label(it, it.x.choice))}</b>`;
    const lastOfMission = pos.i === M.items.length - 1;
    const fb = `<div class="card" role="status" style="margin-top:14px;border-color:${ok ? "var(--ok)" : "var(--bad)"}">
      <b>${ok ? tr("right") : tr("wrong")}</b> ${tr("answer")}: <b class="mono">${gold.map(g => esc(label(it, g))).join(" + ")}</b>
      <div class="small" style="margin-top:6px">${mchoice} <span class="chip ${modelOk(it) ? "ok" : "bad"}">${GH.i18n.t(modelOk(it) ? "ok" : "miss")}</span></div>
      ${lastOfMission ? `<p class="small" style="margin-bottom:0"><b>${tr("learned")}</b> ${tr(M.id + "t")}</p>` : ""}
      <div class="row" style="margin-top:10px"><button type="button" class="btn primary" id="game-next">${tr("next")}</button></div></div>`;
    // show the feedback on the item just answered (position() already moved on)
    st.a.pop(); render(fb); st.a.push({ m: pos.m, i: pos.i, pick, ok }); save();
    panel().querySelectorAll(".game-opt").forEach(b => { if (gold.includes(b.dataset.k)) b.style.borderColor = "var(--ok)"; else if (pick.includes(b.dataset.k)) b.style.borderColor = "var(--bad)"; });
    root.querySelector("#game-undo").disabled = false;
    if (lastOfMission) animateGrow();
  }
  function renderFinal() {
    const rows = missions.map((M, m) => { const s = scoreOf(m); const mo = M.items.filter(modelOk).length; return `<tr><td>${tr(M.id + "t")}</td><td class="num">${s.ok}/${s.n}</td><td class="num">${mo}/${M.items.length}</td></tr>`; }).join("");
    const you = st.a.filter(x => x.ok).length, n = st.a.length, mo = missions.reduce((s, M) => s + M.items.filter(modelOk).length, 0);
    panel().innerHTML = `<h3>${tr("final")}</h3><p class="muted">${tr("finalLead")}</p>
      <div class="table-wrap"><table><thead><tr><th>${tr("colMission")}</th><th class="num">${tr("colYou")}</th><th class="num">${tr("colModel")}</th></tr></thead><tbody>${rows}
      <tr><td><b>Σ</b></td><td class="num"><b>${you}/${n}</b></td><td class="num"><b>${mo}/${n}</b></td></tr></tbody></table></div>
      <div class="row" style="margin-top:12px"><a class="btn primary" href="#quiz">${tr("toQuiz")}</a><button type="button" class="btn" id="game-restart">${tr("restart")}</button></div>`;
  }
  root.addEventListener("click", e => {
    const o = e.target.closest(".game-opt");
    if (o && !o.disabled) {
      const pos = position(), it = missions[pos.m].items[pos.i];
      if (it.type === "multi") { o.setAttribute("aria-pressed", o.getAttribute("aria-pressed") === "true" ? "false" : "true"); o.style.borderColor = o.getAttribute("aria-pressed") === "true" ? "var(--brand)" : ""; return; }
      return answer([o.dataset.k]);
    }
    if (e.target.closest("#game-submit")) { const p = [...panel().querySelectorAll('.game-opt[aria-pressed="true"]')].map(b => b.dataset.k); if (p.length) answer(p); return; }
    if (e.target.closest("#game-next")) { render(); drawBrain(); return; }
    if (e.target.closest("#game-undo")) { const before = position().m; st.a.pop(); save(); render(); if (position().m !== before) drawBrain(); else drawBrain(); return; }
    if (e.target.closest("#game-restart")) { st = { a: [] }; save(); render(); drawBrain(); }
  });
  function start() {
    root.innerHTML = `<div class="game-grid"><figure class="card" style="margin:0"><canvas id="game-brain" tabindex="0" role="img" aria-label="${esc(tr("brainLabel"))}" style="width:100%;height:320px;display:block;touch-action:none"></canvas><figcaption class="small muted">${tr("brainLabel")}</figcaption></figure>
      <div class="card"><div id="game-panel" aria-live="polite"></div><div class="row" style="margin-top:12px"><button type="button" class="btn ghost small" id="game-undo">${tr("undo")}</button></div></div></div>`;
    scene = Mini3D.Scene(root.querySelector("#game-brain"));
    scene.yaw = 0.35; scene.pitch = -0.22; scene.dist = 7.6;
    const cv = root.querySelector("#game-brain");
    const redraw = () => { if (scene.dirty) { scene.dirty = false; drawBrain(); } requestAnimationFrame(redraw); };
    requestAnimationFrame(redraw);
    addEventListener("resize", () => { scene.resize(); drawBrain(); });
    render(); drawBrain();
  }
  let loaded = false;
  function boot() {
    if (loaded) return; loaded = true;
    Promise.all(["tools", "search", "scenarios"].map(n => fetch(`web/data/${n}.json`).then(r => r.json())))
      .then(([t, s, sc]) => { build(t, s, sc); if (st.a.length > missions.reduce((s, m) => s + m.items.length, 0)) st = { a: [] }; start(); })
      .catch(e => { root.innerHTML = `<p class="chip bad">${esc(String(e))}</p>`; });
  }
  new IntersectionObserver((es, ob) => { if (es[0].isIntersecting) { ob.disconnect(); boot(); } }, { rootMargin: "300px" }).observe(root);
  GH.i18n.onChange(() => { if (loaded && missions.length) start(); });
})();
