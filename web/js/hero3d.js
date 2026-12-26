/* Hero: real recorded support-desk turns flow through Ghariza in 3D.
   request -> Qwen3-1.7B + LoRA layers -> tool head -> the chosen tool lights up (or "no tool" in the middle). */
(function () {
  const canvas = document.getElementById("hero3d");
  if (!canvas || !canvas.getContext) return;
  const cap = document.getElementById("hero-cap"), btn = document.getElementById("hero-pause");
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const S = Mini3D.Scene(canvas), css = Mini3D.css;
  const layers = [-2.6, -1.6, -0.6].map(x => { const a = []; for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) a.push([x, (i - 1) * 0.75, (j - 1) * 0.75]); return a; });
  const heads = [["tool", 1.15], ["skill", 0.38], ["guard", -0.38], ["route", -1.15]].map(([n, y]) => ({ n, p: [0.9, y, 0] }));
  const input = [-4.1, 0, 0];
  let turns = [], ring = [], idx = 0, t0 = performance.now(), paused = reduce, still = 0.92;
  const DUR = 4200;
  function setup(d) {
    const s = d.support;
    turns = s.turns;
    const names = Object.keys(s.options);
    ring = names.map((n, i) => { const a = (i / names.length) * Math.PI * 2; return { n, p: [3.4, Math.sin(a) * 1.9, Math.cos(a) * 1.9] }; });
    ring.push({ n: "__none__", p: [3.4, 0, 0] });
  }
  const lerp = (a, b, k) => a.map((v, i) => v + (b[i] - v) * k);
  function frame(now) {
    if (!turns.length) return;
    const k = paused ? still : ((now - t0) % DUR) / DUR;
    if (!paused && now - t0 > DUR) { t0 = now; idx = (idx + 1) % turns.length; caption(); }
    if (!paused && !S.userMoved) S.yaw = 0.55 + Math.sin(now / 6000) * 0.35;
    const turn = turns[idx], ink2 = css("--ink2"), brand = css("--brand"), accent = css("--accent"), line = css("--line");
    S.clear();
    // edges
    for (const a of layers[0]) S.line(input, a, line, 1, 0.5);
    for (let l = 0; l < layers.length - 1; l++) for (const a of layers[l]) for (const b of layers[l + 1]) S.line(a, b, line, 0.7, 0.35);
    for (const a of layers[2]) for (const h of heads) S.line(a, h.p, line, 0.7, 0.35);
    for (const r of ring) S.line(heads[0].p, r.p, line, 0.8, 0.4);
    // pulse path
    const target = ring.find(r => r.n === turn.choice) || ring[ring.length - 1];
    const path = [input, [-2.6, 0, 0], [-1.6, 0, 0], [-0.6, 0, 0], heads[0].p, target.p];
    const seg = Math.min(path.length - 2, Math.floor(k / 0.17));
    const pk = Math.min(1, (k - seg * 0.17) / 0.17);
    const pulse = lerp(path[seg], path[seg + 1], pk);
    for (let i = 0; i < seg; i++) S.line(path[i], path[i + 1], brand, 2.2, 0.85);
    S.line(path[seg], pulse, brand, 2.2, 0.85);
    const arrived = k >= 0.85;
    const nodes = [{ p: input, r: 0.16, color: accent, glow: 1, label: GH.i18n.t("hero.req"), bold: true }];
    layers.forEach((L, li) => L.forEach(p => nodes.push({ p, r: 0.07, color: ink2, alpha: 0.75, glow: seg > li && Math.abs(p[1]) + Math.abs(p[2]) < 0.8 ? 0.6 : 0 })));
    nodes.push({ p: [-1.6, 1.25, 0], r: 0.001, color: "transparent", label: "Qwen3-1.7B + LoRA", labelColor: ink2 });
    heads.forEach(h => nodes.push({ p: h.p, r: 0.12, color: h.n === "tool" ? brand : ink2, glow: h.n === "tool" && seg >= 4 ? 1 : 0, label: h.n }));
    ring.forEach(r => {
      const on = arrived && r === target;
      nodes.push({ p: r.p, r: r.n === "__none__" ? 0.14 : 0.1, color: on ? (turn.ok ? brand : css("--bad")) : (r.n === "__none__" ? accent : ink2), glow: on ? 1.4 : 0, alpha: on ? 1 : 0.8,
        label: r.n === "__none__" ? GH.i18n.t("none.short") : r.n, bold: on });
    });
    nodes.push({ p: pulse, r: 0.11, color: accent, glow: 1.2 });
    S.nodes(nodes);
  }
  function caption() {
    if (!cap || !turns.length) return;
    const x = turns[idx], ch = x.choice === "__none__" ? GH.i18n.t("none.direct") : x.choice;
    cap.innerHTML = `<span class="en-data" dir="auto">“${GH.esc(x.request)}”</span> → <b class="mono">${GH.esc(ch)}</b> <span class="chip ${x.ok ? "ok" : "bad"}">${GH.i18n.t(x.ok ? "ok" : "miss")}</span> <span class="muted small">${x.ms.toFixed(0)} ms · ${GH.i18n.t("hero.recorded")}</span>`;
  }
  function loop(now) { if (!document.hidden && visible) frame(now); requestAnimationFrame(loop); }
  let visible = true;
  new IntersectionObserver(es => { visible = es[0].isIntersecting; }).observe(canvas);
  addEventListener("resize", () => { S.resize(); if (paused) frame(performance.now()); });
  if (btn) {
    const label = () => { btn.textContent = GH.i18n.t(paused ? "hero.play" : "hero.pause"); btn.setAttribute("aria-pressed", String(paused)); };
    btn.addEventListener("click", () => { paused = !paused; t0 = performance.now() - still * DUR; label(); });
    GH.i18n.onChange(() => { label(); caption(); });
    label();
  }
  const next = document.getElementById("hero-next");
  if (next) next.addEventListener("click", () => { idx = (idx + 1) % turns.length; t0 = performance.now(); caption(); frame(performance.now()); });
  fetch("web/data/scenarios.json").then(r => r.json()).then(d => {
    setup(d); caption();
    canvas.closest(".hero-3d").classList.add("ready");
    frame(performance.now());
    requestAnimationFrame(loop);
  }).catch(e => console.error(e));
})();
