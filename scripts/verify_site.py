"""Check the website in a real browser: every page, link and asset, both languages, phone width, keyboard,
the game, the quiz, reduced motion and the redirect. Prints PASS/FAIL per check; exit code 1 if anything fails.

    python3 scripts/verify_site.py --base http://127.0.0.1:8131/ghariza/       # local mirror
    python3 scripts/verify_site.py --base https://m0-ar.github.io/ghariza/      # live site
"""
from __future__ import annotations

import argparse
import asyncio
import re
import sys
import urllib.request
from pathlib import Path
from urllib.parse import urljoin, urlparse

from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parents[1]
PAGES = ["preview.html", "web/app/index.html", "web/app/tools.html", "web/app/search.html", "web/app/desk.html",
         "web/app/guard.html", "web/app/route.html", "web/app/scores.html", "web/app/api.html"]
results: list[tuple[str, bool, str]] = []


def check(name: str, ok: bool, detail: str = "") -> None:
    results.append((name, ok, detail))
    print(f"{'PASS' if ok else 'FAIL'}  {name}{('  -- ' + detail) if detail and not ok else ''}", flush=True)


def status(url: str, tries: int = 3) -> int:
    for _ in range(tries):
        code = _status(url)
        if code == 200:
            return code
    return code


def _status(url: str) -> int:
    try:
        req = urllib.request.Request(url, method="GET", headers={"User-Agent": "site-check"})
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code
    except Exception:
        return 0


async def open_page(ctx, url, wait=1500):
    pg = await ctx.new_page()
    pg.set_default_navigation_timeout(120000)
    errs, bad = [], []
    pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: errs.append("pageerror: " + str(e)))
    pg.on("response", lambda r: bad.append(f"{r.status} {r.url}") if r.status >= 400 else None)
    await pg.goto(url)
    await pg.wait_for_timeout(wait)
    return pg, errs, bad


async def main(base: str) -> int:
    origin = "{0.scheme}://{0.netloc}".format(urlparse(base))
    async with async_playwright() as p:
        b = await p.chromium.launch()

        # 1-3. every page in both languages: no console errors, no failed requests, no raw string keys
        links: set[str] = set()
        for lang in ("en", "ar"):
            ctx = await b.new_context(viewport={"width": 1280, "height": 900})
            for path in PAGES:
                pg, errs, bad = await open_page(ctx, base + path + f"?lang={lang}")
                if path == "preview.html":
                    for sel in ("#demo", "#video", "#game", "#quiz", "#pages", "#faq"):
                        await pg.locator(sel).scroll_into_view_if_needed()
                        await pg.wait_for_timeout(600)
                raw = await pg.evaluate("""() => [...document.querySelectorAll('[data-i18n],[data-i18n-html]')]
                    .map(e => e.textContent.trim()).filter(t => /^[a-z0-9_]+(\\.[A-Za-z0-9_@:-]+)+$/.test(t))""")
                d = await pg.evaluate("document.documentElement.dir")
                check(f"[{lang}] {path}: no console errors", not errs, "; ".join(errs[:3]))
                check(f"[{lang}] {path}: every request OK", not bad, "; ".join(bad[:3]))
                check(f"[{lang}] {path}: no untranslated keys", not raw, ", ".join(raw[:5]))
                check(f"[{lang}] {path}: direction {'rtl' if lang == 'ar' else 'ltr'}", d == ("rtl" if lang == "ar" else "ltr"), d)
                if lang == "en":
                    hrefs = await pg.evaluate("[...document.querySelectorAll('a[href]')].map(a => a.href)")
                    links.update(h.split("#")[0] for h in hrefs if h.startswith(origin))
                    srcs = await pg.evaluate("[...document.querySelectorAll('img[src],video[poster],source[src],link[href],script[src]')].map(e => e.src || e.poster || e.href)")
                    links.update(s for s in srcs if s.startswith(origin))
                await pg.close()
            await ctx.close()

        # 4. every same-site link and asset answers 200
        codes = {u: status(u) for u in sorted(links)}
        broken = [f"{c} {u}" for u, c in codes.items() if c != 200]
        check(f"all {len(links)} same-site links and assets return 200", not broken, "; ".join(broken[:5]))
        for a in ("assets/og.jpg", "assets/social-preview.jpg", "assets/demo.mp4", "assets/demo.gif", "assets/demo-poster.jpg",
                  "web/data/tools.json", "web/data/bench.json", ".nojekyll"):
            check(f"asset {a} returns 200", status(base + a) == 200)

        # 5. phone width: no horizontal overflow, both languages
        for lang in ("en", "ar"):
            ctx = await b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
            over = []
            for path in PAGES:
                pg, _, _ = await open_page(ctx, base + path + f"?lang={lang}", 1200)
                if path == "preview.html":
                    for sel in ("#demo", "#game", "#quiz"):
                        await pg.locator(sel).scroll_into_view_if_needed(); await pg.wait_for_timeout(500)
                if await pg.evaluate("document.documentElement.scrollWidth > innerWidth + 1"):
                    w = await pg.evaluate("document.documentElement.scrollWidth")
                    over.append(f"{path} ({w}px)")
                await pg.close()
            check(f"[{lang}] phone 390x844: no horizontal overflow on {len(PAGES)} pages", not over, ", ".join(over))
            await ctx.close()

        ctx = await b.new_context(viewport={"width": 1280, "height": 900})
        # 6. live demo: ARIA tabs, keyboard, one iframe at a time
        pg, errs, _ = await open_page(ctx, base + "preview.html?lang=en#demo", 2500)
        tabs = pg.locator("#demo-tabs [role=tab]")
        n = await tabs.count()
        check("demo: 7 tabs with role=tab", n == 7, str(n))
        await tabs.nth(0).focus()
        await pg.keyboard.press("ArrowRight")
        foc = await pg.evaluate("document.activeElement.id")
        sel0 = await tabs.nth(0).get_attribute("aria-selected")
        check("demo: ArrowRight moves focus, selection waits for Enter (manual activation)", foc == "tab-search" and sel0 == "true", f"{foc} {sel0}")
        await pg.keyboard.press("Enter"); await pg.wait_for_timeout(2500)
        check("demo: Enter selects the tab", await tabs.nth(1).get_attribute("aria-selected") == "true")
        vis = await pg.evaluate("[...document.querySelectorAll('#demo-panels [role=tabpanel]')].filter(p => !p.hidden).map(p => p.id)")
        check("demo: exactly one visible panel, the selected one", vis == ["panel-search"], str(vis))
        nif = await pg.evaluate("document.querySelectorAll('#demo-panels iframe').length")
        src = await pg.evaluate("(document.querySelector('#demo-panels iframe')||{}).src || ''")
        check("demo: only one iframe loaded, the active screen", nif == 1 and src.endswith("search.html"), f"{nif} {src}")
        await pg.keyboard.press("End"); await pg.keyboard.press("Enter"); await pg.wait_for_timeout(1500)
        check("demo: End + Enter selects the last tab", await tabs.nth(6).get_attribute("aria-selected") == "true")
        await pg.keyboard.press("Home"); await pg.keyboard.press("Enter"); await pg.wait_for_timeout(1500)
        nif = await pg.evaluate("document.querySelectorAll('#demo-panels iframe').length")
        check("demo: Home + Enter selects the first tab, still one iframe", await tabs.nth(0).get_attribute("aria-selected") == "true" and nif == 1, str(nif))
        url = await pg.inner_text("#demo-url"); full = await pg.get_attribute("#demo-full", "href")
        check("demo: fake URL bar and full-screen link point at the screen", "web/app/tools.html" in url and full.endswith("tools.html"), f"{url} {full}")
        await pg.close()

        # 7. game: play to the end, check the final comparison, persistence and undo
        pg, errs, _ = await open_page(ctx, base + "preview.html?lang=en#game", 2500)
        await pg.evaluate("localStorage.removeItem('gh-game-v1')")
        await pg.reload(); await pg.wait_for_timeout(1500)
        await pg.locator("#game").scroll_into_view_if_needed(); await pg.wait_for_selector("#game-app .game-opt", timeout=15000)
        steps = 0
        while steps < 60 and not await pg.locator("#game-restart").count():
            opt = pg.locator("#game-app .game-opt:not([disabled])").first
            await opt.click()
            if await pg.locator("#game-submit").count():
                await pg.click("#game-submit")
            await pg.click("#game-next")
            steps += 1
        check("game: completes all missions and shows the final comparison", await pg.locator("#game-restart").count() == 1, f"{steps} steps")
        rows = await pg.locator("#game-panel tbody tr").count()
        check("game: final table has 6 missions + total", rows == 7, str(rows))
        saved = await pg.evaluate("JSON.parse(localStorage.getItem('gh-game-v1')).a.length")
        await pg.reload(); await pg.wait_for_timeout(1500); await pg.locator("#game").scroll_into_view_if_needed(); await pg.wait_for_timeout(1500)
        check("game: progress saved across reload", saved == steps and await pg.locator("#game-restart").count() == 1, f"{saved} vs {steps}")
        await pg.click("#game-undo"); await pg.wait_for_timeout(300)
        check("game: undo goes back to the last case", await pg.locator("#game-app .game-opt").count() > 0)
        check("game: no console errors", not errs, "; ".join(errs[:3]))
        await pg.close()

        # 8. quiz: pass level 1, level 2 unlocks, progress persists; review deck fills on a wrong answer
        pg, errs, _ = await open_page(ctx, base + "preview.html?lang=en#quiz", 2000)
        await pg.evaluate("localStorage.removeItem('gh-quiz-v1')"); await pg.reload(); await pg.wait_for_timeout(1200)
        await pg.locator("#quiz").scroll_into_view_if_needed()
        locked = await pg.locator("#quiz-app [data-start]").count()
        check("quiz: only level 1 open at first", locked == 1, str(locked))
        await pg.click("#quiz-app [data-start='0']")
        answers = await pg.evaluate("GH.quizQuestions[0].map(q => q.a)")
        for i, a in enumerate(answers):
            j = a if i else (a + 1) % 4  # get the first one wrong on purpose
            await pg.click(f"#quiz-app .quiz-o[data-j='{j}']"); await pg.click("#quiz-app [data-check]"); await pg.click("#quiz-app [data-check]")
        txt = await pg.inner_text("#quiz-app")
        check("quiz: 7/8 passes level 1", "7/8" in txt and "Passed" in txt, txt[:80])
        await pg.click("#quiz-app [data-home]"); await pg.wait_for_timeout(200)
        check("quiz: level 2 unlocked", await pg.locator("#quiz-app [data-start='1']").count() == 1)
        check("quiz: review deck holds the missed question", "(1)" in await pg.inner_text("#quiz-app [data-review]"))
        await pg.reload(); await pg.wait_for_timeout(1200)
        check("quiz: progress persists after reload", await pg.locator("#quiz-app [data-start='1']").count() == 1)
        n_q = await pg.evaluate("GH.quizQuestions.map(l => l.length).join(',')")
        check("quiz: 4 levels x 8 questions", n_q == "8,8,8,8", n_q)
        check("quiz: no console errors", not errs, "; ".join(errs[:3]))
        await pg.close()

        # 9. product screens: deep link + keyboard next
        pg, errs, _ = await open_page(ctx, base + "web/app/guard.html?set=attack", 1500)
        first = await pg.evaluate("location.hash")
        await pg.keyboard.press("j"); await pg.wait_for_timeout(300)
        check("screens: deep link ?set= opens the set, j moves to the next item", first and first != await pg.evaluate("location.hash"))
        h = await pg.evaluate("location.hash")
        pg2, _, _ = await open_page(ctx, base + "web/app/guard.html?set=attack" + h, 1500)
        check("screens: #item deep link reopens the same item", await pg2.evaluate("location.hash") == h)
        await pg.close(); await pg2.close()
        await ctx.close()

        # 10. reduced motion: hero starts paused (still frame)
        ctx = await b.new_context(viewport={"width": 1280, "height": 900}, reduced_motion="reduce")
        pg, errs, _ = await open_page(ctx, base + "preview.html?lang=en", 2000)
        check("reduced motion: hero shows a still frame (paused)", await pg.get_attribute("#hero-pause", "aria-pressed") == "true")
        await pg.close(); await ctx.close()

        # 11. redirect keeps query and hash
        ctx = await b.new_context()
        pg = await ctx.new_page(); pg.set_default_navigation_timeout(120000); await pg.goto(base + "index.html?lang=ar&x=1#demo"); await pg.wait_for_timeout(1500)
        check("redirect: index.html keeps ?query and #hash", pg.url.endswith("preview.html?lang=ar&x=1#demo"), pg.url)
        await pg.goto(base); await pg.wait_for_timeout(1500)
        check("redirect: site root opens the showcase", pg.url.endswith("preview.html"), pg.url)
        # 12. social tags
        await pg.goto(base + "preview.html")
        og = await pg.get_attribute("meta[property='og:image']", "content")
        tw = await pg.get_attribute("meta[name='twitter:card']", "content")
        ld = await pg.evaluate("JSON.parse(document.querySelector('script[type=\"application/ld+json\"]').textContent)['@type']")
        check("head: absolute og:image, large twitter card, JSON-LD SoftwareApplication",
              og.startswith("https://") and tw == "summary_large_image" and ld == "SoftwareApplication", f"{og} {tw} {ld}")
        await ctx.close()

        # 13. every FEATURES.md live link opens without errors
        feats = re.findall(r"\((https://m0-ar\.github\.io/ghariza/[^)]+)\)", (ROOT / "docs/FEATURES.md").read_text())
        ctx = await b.new_context(viewport={"width": 1280, "height": 900})
        badf = []
        for u in sorted(set(feats)):
            local = base + u.split("m0-ar.github.io/ghariza/", 1)[1]
            pg, errs, bad = await open_page(ctx, local, 1200)
            if errs or bad:
                badf.append(f"{local}: {(errs + bad)[:2]}")
            await pg.close()
        check(f"all {len(set(feats))} FEATURES.md links open with no errors", not badf, "; ".join(badf[:3]))
        await ctx.close()
        await b.close()
    fails = [r for r in results if not r[1]]
    print(f"\n{len(results) - len(fails)} passed, {len(fails)} failed")
    return 1 if fails else 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="http://127.0.0.1:8131/ghariza/")
    sys.exit(asyncio.run(main(ap.parse_args().base)))
