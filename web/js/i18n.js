/* Tiny i18n: English + Arabic (RTL). Strings live in window.GH_STRINGS (web/js/strings.js).
   The choice is remembered in localStorage ("gh-lang") and can be forced with ?lang=ar / ?lang=en. */
(function () {
  const KEY = "gh-lang";
  function store(k, v) { try { if (v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v); } catch (e) { return null; } }
  function initial() {
    const q = new URLSearchParams(location.search).get("lang");
    if (q === "ar" || q === "en") { store(KEY, q); return q; }
    const s = store(KEY);
    return s === "ar" || s === "en" ? s : "en";
  }
  let lang = initial();
  const listeners = [];
  function t(key, vars) {
    const S = window.GH_STRINGS || {};
    let s = (S[lang] && S[lang][key]) ?? (S.en && S.en[key]) ?? key;
    if (vars) for (const k in vars) s = s.split("{" + k + "}").join(vars[k]);
    return s;
  }
  function apply(root) {
    root = root || document;
    document.documentElement.lang = lang;
    document.documentElement.dir = lang === "ar" ? "rtl" : "ltr";
    // English text written in the HTML is the default; strings.js only has to supply it when the HTML has none
    const pick = (key, orig) => { const S = window.GH_STRINGS || {}; return (S[lang] && S[lang][key]) ?? (S.en && S.en[key]) ?? orig ?? key; };
    root.querySelectorAll("[data-i18n]").forEach(el => {
      if (el.dataset.i18nEn === undefined) el.dataset.i18nEn = el.textContent.trim();
      el.textContent = pick(el.dataset.i18n, el.dataset.i18nEn || undefined);
    });
    root.querySelectorAll("[data-i18n-html]").forEach(el => {
      if (el.dataset.i18nEn === undefined) el.dataset.i18nEn = el.innerHTML.trim();
      el.innerHTML = pick(el.dataset.i18nHtml, el.dataset.i18nEn || undefined);
    });
    root.querySelectorAll("[data-i18n-attr]").forEach(el => {
      el.dataset.i18nAttr.split(";").forEach(pair => { const [a, k] = pair.split(":"); if (a && k) el.setAttribute(a.trim(), t(k.trim())); });
    });
    const tt = document.querySelector("title[data-i18n]"); if (tt) document.title = tt.textContent;
    document.querySelectorAll(".lang-btn").forEach(b => { b.textContent = lang === "ar" ? "English" : "العربية"; b.setAttribute("aria-label", lang === "ar" ? "Switch to English" : "التبديل إلى العربية"); });
  }
  function set(l) {
    lang = l; store(KEY, l); apply();
    listeners.forEach(f => { try { f(l); } catch (e) { console.error(e); } });
    // keep embedded product screens in the same language
    document.querySelectorAll("iframe").forEach(f => { try { f.contentWindow && f.contentWindow.GH && f.contentWindow.GH.i18n.set(l); } catch (e) { /* cross-origin: ignore */ } });
  }
  window.GH = window.GH || {};
  window.GH.i18n = { t, apply, set, get lang() { return lang; }, onChange(f) { listeners.push(f); }, toggle() { set(lang === "ar" ? "en" : "ar"); } };
  document.addEventListener("click", e => { const b = e.target.closest(".lang-btn"); if (b) window.GH.i18n.toggle(); });
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", () => apply()); else apply();
})();
