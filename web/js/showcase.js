/* Showcase page: key numbers from web/data/bench.json, the live-demo tabs, and the all-pages grid. */
(function () {
  const t = (k, v) => GH.i18n.t(k, v), esc = GH.esc, pct = GH.pct;
  const LIVE = "m0-ar.github.io/ghariza/";

  // ---------- 3. key numbers (read from the real result files)
  let bench = null;
  function nums() {
    const el = document.getElementById("nums"); if (!el || !bench) return;
    const row = (s, m) => bench.rows.find(r => r.suite === s && r.metric === m);
    const lat = bench.latency_p50_ms;
    const cards = [
      [`${bench.clear_wins} : ${bench.clear_losses}`, t("n.wins"), t("n.winsvs")],
      [pct(row("bfcl_live_multiple", "with_none_r@1").ghariza.value), t("n.tool"), t("n.vs", { v: pct(row("bfcl_live_multiple", "with_none_r@1").oara.value) })],
      [pct(row("injecagent", "attack_block").ghariza.value), t("n.guard"), t("n.vs", { v: pct(row("injecagent", "attack_block").oara.value) })],
      [pct(row("skillrouter_hard", "r@1").ghariza.value), t("n.skill"), t("n.vs", { v: pct(row("skillrouter_hard", "r@1").oara.value) })],
      [row("toolret", "micro.ndcg@10").ghariza.value.toFixed(3), t("n.search"), t("n.vs", { v: row("toolret", "micro.ndcg@10").oara.value.toFixed(3) })],
      [`${Math.round(lat.bfcl_live_multiple)} ms`, t("n.ms"), t("n.msvs")],
    ];
    el.innerHTML = cards.map(([v, l, s]) => `<div class="num"><div class="v">${v}</div><div><b>${esc(l)}</b></div><div class="vs">${esc(s)}</div></div>`).join("");
  }
  fetch("web/data/bench.json").then(r => r.json()).then(d => { bench = d; nums(); }).catch(e => console.error(e));

  // ---------- 5. live demo: ARIA tabs, manual activation (panels load an iframe, so not instant)
  const tabsEl = document.getElementById("demo-tabs"), panelsEl = document.getElementById("demo-panels");
  const urlEl = document.getElementById("demo-url"), fullEl = document.getElementById("demo-full"), capEl = document.getElementById("demo-caption");
  const pages = GH.PAGES.map(([href, key]) => ({ id: href.replace(".html", ""), href: "web/app/" + href, key }));
  let active = 0, inView = false;
  const small = () => matchMedia("(max-width: 700px)").matches;
  function buildTabs() {
    tabsEl.innerHTML = pages.map((p, i) => `<button type="button" role="tab" id="tab-${p.id}" aria-controls="panel-${p.id}" aria-selected="${i === active}" tabindex="${i === active ? 0 : -1}">${esc(t(p.key))}</button>`).join("");
    panelsEl.innerHTML = pages.map((p, i) => `<div role="tabpanel" id="panel-${p.id}" aria-labelledby="tab-${p.id}" tabindex="0" class="frame" ${i === active ? "" : "hidden"}>
      <div class="poster"><img src="assets/posters/${p.id}.jpg" alt="" loading="lazy" width="1280" height="800"><a class="btn primary" href="${p.href}" data-launch="${i}">${esc(t("demo.launch"))}</a></div></div>`).join("");
  }
  function load(i) {
    // only one iframe at a time: remove every other one
    panelsEl.querySelectorAll("iframe").forEach(f => { if (f.dataset.i !== String(i)) f.remove(); });
    const panel = panelsEl.children[i];
    if (panel.querySelector("iframe")) return;
    const f = document.createElement("iframe");
    f.src = pages[i].href; f.title = t(pages[i].key); f.dataset.i = i; f.loading = "lazy";
    f.addEventListener("load", () => { const p = panel.querySelector(".poster"); if (p) p.hidden = true; });
    panel.appendChild(f);
  }
  function select(i, focus) {
    active = (i + pages.length) % pages.length;
    tabsEl.querySelectorAll("[role=tab]").forEach((b, j) => { b.setAttribute("aria-selected", j === active); b.tabIndex = j === active ? 0 : -1; });
    [...panelsEl.children].forEach((p, j) => { p.hidden = j !== active; const po = p.querySelector(".poster"); if (po && !p.querySelector("iframe")) po.hidden = false; });
    const p = pages[active];
    urlEl.textContent = LIVE + p.href; fullEl.href = p.href; capEl.textContent = t("cap." + p.id);
    if (focus) tabsEl.children[active].focus();
    if (inView && !small()) load(active); else panelsEl.querySelectorAll("iframe").forEach(f => f.remove());
  }
  tabsEl.addEventListener("click", e => { const b = e.target.closest("[role=tab]"); if (b) select([...tabsEl.children].indexOf(b)); });
  tabsEl.addEventListener("keydown", e => {
    const i = [...tabsEl.children].indexOf(document.activeElement); if (i < 0) return;
    const rtl = document.dir === "rtl";
    const go = j => { e.preventDefault(); tabsEl.children[(j + pages.length) % pages.length].focus(); };
    if (e.key === "ArrowRight") go(rtl ? i - 1 : i + 1);
    else if (e.key === "ArrowLeft") go(rtl ? i + 1 : i - 1);
    else if (e.key === "Home") go(0);
    else if (e.key === "End") go(pages.length - 1);
    else if (e.key === "Enter" || e.key === " ") { e.preventDefault(); select(i, true); }
  });
  panelsEl.addEventListener("click", e => { const a = e.target.closest("[data-launch]"); if (a) { e.preventDefault(); load(+a.dataset.launch); } });
  buildTabs();
  // deep link: preview.html?tab=guard#demo
  const want = new URLSearchParams(location.search).get("tab");
  const wi = pages.findIndex(p => p.id === want);
  new IntersectionObserver(es => { if (es[0].isIntersecting && !inView) { inView = true; select(active); } }, { rootMargin: "200px" }).observe(panelsEl);
  select(wi >= 0 ? wi : 0);

  // ---------- 12. all pages
  function pagesGrid() {
    const g = document.getElementById("pages-grid"); if (!g) return;
    g.innerHTML = pages.map(p => `<a class="card" href="${p.href}" style="text-decoration:none;color:inherit"><b>${esc(t(p.key))}</b><p class="muted small">${esc(t(p.key + ".d"))}</p><span class="small" style="color:var(--brand)">${esc(t("all.open"))} →</span></a>`).join("")
      + `<a class="card" href="web/app/index.html" style="text-decoration:none;color:inherit"><b>${esc(t("nav.all"))}</b><p class="muted small">${esc(t("all.lead"))}</p></a>`;
  }
  pagesGrid();
  GH.i18n.onChange(() => { nums(); const cur = active; buildTabs(); select(cur); pagesGrid(); });
})();
