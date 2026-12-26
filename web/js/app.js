/* Shared code for the product screens in web/app/. Everything shown is replayed from web/data/*.json,
   which holds the exact answers the real Ghariza v6 server returned (see scripts/record_demo.py). */
(function () {
  const PAGES = [
    ["tools.html", "nav.tools"], ["search.html", "nav.search"], ["desk.html", "nav.desk"],
    ["guard.html", "nav.guard"], ["route.html", "nav.route"], ["scores.html", "nav.scores"], ["api.html", "nav.api"],
  ];
  const t = (k, v) => window.GH.i18n.t(k, v);
  const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const pct = (x, d = 1) => (x == null || isNaN(x)) ? "–" : (100 * x).toFixed(d) + "%";
  const cache = {};
  async function data(name) {
    if (!cache[name]) cache[name] = fetch(`../data/${name}.json`).then(r => { if (!r.ok) throw new Error(name + " " + r.status); return r.json(); });
    return cache[name];
  }
  function shell() {
    const here = location.pathname.split("/").pop() || "index.html";
    const bar = document.getElementById("appbar");
    if (!bar) return;
    bar.className = "appbar";
    bar.innerHTML = `<a class="skip" href="#main" data-i18n="a11y.skip"></a>
      <a class="logo" href="../../preview.html" target="_top"><svg width="22" height="22" viewBox="0 0 32 32" aria-hidden="true"><circle cx="16" cy="16" r="15" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="16" cy="16" r="5" fill="var(--brand)"/><path d="M16 1v8M16 23v8M1 16h8M23 16h8" stroke="var(--brand)" stroke-width="2"/></svg><span>Ghariza <b>v6</b></span></a>
      <nav aria-label="Product screens">${PAGES.map(([h, k]) => `<a href="${h}"${h === here ? ' aria-current="page"' : ""} data-i18n="${k}"></a>`).join("")}</nav>
      <span class="spacer"></span>
      <a class="btn ghost small" href="index.html" data-i18n="nav.all"></a>
      <button class="btn ghost lang-btn" type="button"></button>`;
    window.GH.i18n.apply();
  }
  function recordedNote(extraKey) {
    return `<div class="recorded" role="note"><span aria-hidden="true">●</span><span><b data-i18n="rec.title"></b> <span data-i18n="rec.body"></span>${extraKey ? ` <span data-i18n="${extraKey}"></span>` : ""}</span></div>`;
  }
  /** scores: [[key, p], ...] sorted; opts: {choice, gold:[...], desc:{key:text}, max} */
  function bars(scores, opts = {}) {
    const gold = new Set(opts.gold || []);
    const top = scores.slice(0, opts.max || 12);
    const hi = Math.max(...top.map(s => s[1]), 1e-9);
    return `<div class="bars" role="list">${top.map(([k, p]) => {
      const cls = ["bar", k === opts.choice ? "choice" : "", gold.has(k) ? "gold" : "", k === "__none__" ? "none" : ""].join(" ");
      const label = k === "__none__" ? t("none.label") : k;
      const title = opts.desc && opts.desc[k] ? ` title="${esc(opts.desc[k])}"` : "";
      return `<div class="${cls}" role="listitem"><span class="name"${title}>${esc(label)}</span><span class="track"><span class="fill" style="width:${(100 * p / hi).toFixed(1)}%"></span></span><span class="v">${pct(p)}</span></div>`;
    }).join("")}</div>
    <div class="legend small" aria-hidden="true"><span><i style="background:var(--brand)"></i><span data-i18n="legend.choice"></span></span><span>★ <span data-i18n="legend.gold"></span></span></div>`;
  }
  /** list + detail browser with deep links (#id) and keyboard: ←/→ or j/k = previous/next */
  function browser({ listEl, detailEl, items, label, render, filterEl, filter }) {
    let shown = items, cur = 0;
    function draw() {
      shown = filter ? items.filter(filter) : items;
      listEl.innerHTML = shown.map((it, i) => `<button type="button" data-i="${i}" aria-current="${i === cur}"><span class="chip ${it.ok ? "ok" : "bad"}" aria-label="${it.ok ? t("ok") : t("miss")}">${it.ok ? "✓" : "✗"}</span><span class="t en-data">${esc(label(it))}</span></button>`).join("") || `<p class="muted" data-i18n="empty"></p>`;
      show(Math.min(cur, shown.length - 1));
      window.GH.i18n.apply(listEl);
    }
    function show(i) {
      if (!shown.length) { detailEl.innerHTML = ""; return; }
      cur = Math.max(0, Math.min(shown.length - 1, i));
      listEl.querySelectorAll("button").forEach((b, j) => b.setAttribute("aria-current", j === cur));
      const it = shown[cur];
      detailEl.innerHTML = render(it, cur, shown.length);
      history.replaceState(null, "", location.pathname + location.search + "#" + encodeURIComponent(it.id));
      window.GH.i18n.apply(detailEl);
      // scroll only the list (scrollIntoView would also scroll the showcase page that embeds this screen)
      const b = listEl.querySelector(`button[data-i="${cur}"]`);
      if (b) {
        const top = b.offsetTop;
        if (top < listEl.scrollTop) listEl.scrollTop = top;
        else if (top + b.offsetHeight > listEl.scrollTop + listEl.clientHeight) listEl.scrollTop = top + b.offsetHeight - listEl.clientHeight;
      }
    }
    listEl.addEventListener("click", e => { const b = e.target.closest("button[data-i]"); if (b) show(+b.dataset.i); });
    detailEl.addEventListener("click", e => {
      const b = e.target.closest("[data-nav]"); if (!b) return;
      const d = b.dataset.nav; show(d === "next" ? cur + 1 : d === "prev" ? cur - 1 : Math.floor(Math.random() * shown.length));
    });
    document.addEventListener("keydown", e => {
      if (e.target.closest("input, select, textarea")) return;
      if (e.key === "j" || (e.key === "ArrowRight" && !e.target.closest("[role=tab]"))) show(cur + (document.dir === "rtl" && e.key === "ArrowRight" ? -1 : 1));
      if (e.key === "k" || (e.key === "ArrowLeft" && !e.target.closest("[role=tab]"))) show(cur + (document.dir === "rtl" && e.key === "ArrowLeft" ? 1 : -1));
    });
    if (filterEl) filterEl.addEventListener("change", () => { cur = 0; draw(); });
    const want = decodeURIComponent(location.hash.slice(1));
    draw();
    if (want) { const j = shown.findIndex(x => String(x.id) === want); if (j >= 0) show(j); }
    window.GH.i18n.onChange(() => show(cur));
    return { redraw: draw };
  }
  function navButtons(i, n) {
    return `<div class="row" style="margin-top:14px"><button class="btn" data-nav="prev" type="button" ${i === 0 ? "disabled" : ""} data-i18n="btn.prev"></button>
      <span class="muted small">${i + 1} / ${n}</span>
      <button class="btn" data-nav="next" type="button" ${i === n - 1 ? "disabled" : ""} data-i18n="btn.next"></button>
      <button class="btn ghost" data-nav="random" type="button" data-i18n="btn.random"></button>
      <span class="muted small"><span class="kbd">←</span> <span class="kbd">→</span> <span data-i18n="kbd.hint"></span></span></div>`;
  }
  function fail(el, err) { el.innerHTML = `<p class="chip bad">${esc(String(err))}</p>`; console.error(err); }
  window.GH = window.GH || {};
  Object.assign(window.GH, { PAGES, esc, pct, data, shell, recordedNote, bars, browser, navButtons, fail, t });
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", shell); else shell();
})();
