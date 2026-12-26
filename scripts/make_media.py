"""Make every image and video the README and website use, from the real site (serve the repo first).

    python3 -m http.server 8131 --directory ..   # so the site is at http://127.0.0.1:8131/ghariza/
    python3 scripts/make_media.py --base http://127.0.0.1:8131/ghariza/

Needs: pip install playwright && playwright install chromium; ffmpeg on PATH. The video has no audio track.
"""
from __future__ import annotations

import argparse
import asyncio
import shutil
import subprocess
import tempfile
from pathlib import Path

from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parents[1]
A = ROOT / "assets"
APP = ["tools", "search", "desk", "guard", "route", "scores", "api"]


async def shot(page, url, out, wait=1200, full=False, clip_sel=None, scroll=None):
    await page.goto(url)
    await page.wait_for_timeout(wait)
    if scroll:
        await page.locator(scroll).scroll_into_view_if_needed()
        await page.wait_for_timeout(wait)
    out.parent.mkdir(parents=True, exist_ok=True)
    kw = {"type": "jpeg", "quality": 85} if out.suffix == ".jpg" else {}
    if clip_sel:
        await page.locator(clip_sel).screenshot(path=str(out), **kw)
    else:
        await page.screenshot(path=str(out), full_page=full, **kw)
    print("saved", out.relative_to(ROOT))


CARD = """<!doctype html><meta charset=utf-8><style>
body{{margin:0;width:{w}px;height:{h}px;background:#0c1020;color:#e9ecf6;font-family:system-ui,sans-serif;display:grid;grid-template-columns:1fr 1fr;overflow:hidden}}
.l{{padding:64px 56px;display:flex;flex-direction:column;justify-content:center;gap:18px}}
h1{{font-size:76px;margin:0;letter-spacing:-1px}} h1 b{{color:#2dd4bf}}
p{{font-size:30px;line-height:1.3;margin:0;color:#c9cfe4}}
.n{{display:flex;gap:26px;margin-top:10px}} .n div{{font-size:20px;color:#a3abc6}} .n b{{display:block;font-size:34px;color:#f5a524;white-space:nowrap}}
.r{{background:#e9f6f3 url('{img}') center/contain no-repeat;border-left:2px solid #263052}}
</style><div class=l><h1>Ghariza <b>v6</b></h1><p>The fast instinct layer for AI agents: right tool, right skill, safe calls, in ~50 ms.</p>
<div class=n><div><b>{wins}:{losses}</b>clear wins vs OAra</div><div><b>{guard}</b>attacks blocked</div><div><b>Apache-2.0</b>open weights</div></div></div><div class=r></div>"""


async def cards(b, base):
    import json
    bench = json.loads((ROOT / "web/data/bench.json").read_text())
    guard = next(r for r in bench["rows"] if r["suite"] == "injecagent" and r["metric"] == "attack_block")["ghariza"]["value"]
    img = (A / "hero-still.jpg").resolve().as_uri()
    for name, w, h in (("og.jpg", 1200, 630), ("social-preview.jpg", 1280, 640)):
        pg = await b.new_page(viewport={"width": w, "height": h})
        html = CARD.format(w=w, h=h, img=img, wins=bench["clear_wins"], losses=bench["clear_losses"], guard=f"{100 * guard:.1f}%")
        f = Path(tempfile.mkstemp(suffix=".html")[1])
        f.write_text(html, encoding="utf-8")
        await pg.goto(f.as_uri())
        await pg.wait_for_timeout(300)
        await pg.screenshot(path=str(A / name), type="jpeg", quality=88)
        f.unlink()
        await pg.close()
        print("saved", f"assets/{name}")


async def tour(b, base, tmp: Path):
    """A silent scripted walk through the real site, recorded to video."""
    ctx = await b.new_context(viewport={"width": 1280, "height": 720}, record_video_dir=str(tmp), record_video_size={"width": 1280, "height": 720})
    pg = await ctx.new_page()
    await pg.goto(base + "preview.html?lang=en")
    await pg.wait_for_timeout(5000)
    await pg.mouse.wheel(0, 650); await pg.wait_for_timeout(2500)
    await pg.goto(base + "preview.html?lang=en#demo"); await pg.wait_for_timeout(3500)
    for tab in ("tab-search", "tab-guard", "tab-scores"):
        await pg.click(f"#{tab}"); await pg.wait_for_timeout(3000)
    await pg.goto(base + "web/app/tools.html?set=pick"); await pg.wait_for_timeout(2000)
    for _ in range(3):
        await pg.click("[data-nav=next]"); await pg.wait_for_timeout(1300)
    await pg.select_option("#set", "none"); await pg.wait_for_timeout(2200)
    await pg.goto(base + "web/app/desk.html"); await pg.wait_for_timeout(800)
    await pg.click("#play"); await pg.wait_for_timeout(7000)
    await pg.goto(base + "web/app/guard.html?set=ours"); await pg.wait_for_timeout(2200)
    await pg.click("[data-nav=next]"); await pg.wait_for_timeout(2200)
    await pg.goto(base + "web/app/scores.html"); await pg.wait_for_timeout(2500)
    await pg.mouse.wheel(0, 500); await pg.wait_for_timeout(2000)
    await pg.goto(base + "preview.html?lang=en#game"); await pg.wait_for_timeout(3000)
    await pg.wait_for_selector("#game-app .game-opt", timeout=15000)
    for _ in range(2):
        await pg.locator("#game-app .game-opt").first.click(); await pg.wait_for_timeout(1800)
        await pg.click("#game-next"); await pg.wait_for_timeout(900)
    await pg.goto(base + "preview.html?lang=ar"); await pg.wait_for_timeout(3500)
    await pg.evaluate("localStorage.setItem('gh-lang','en')")
    await ctx.close()
    vids = sorted(tmp.glob("*.webm"))
    return vids[-1]


async def main(base: str) -> None:
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={"width": 1280, "height": 800})
        await pg.goto(base + "preview.html")
        await pg.evaluate("localStorage.clear()")
        for a in APP:
            await shot(pg, base + f"web/app/{a}.html?lang=en", A / "posters" / f"{a}.jpg")
        # hero still: the moment the chosen tool lights up (2x pixels: it is also used in the social cards)
        pg2 = await b.new_page(viewport={"width": 1280, "height": 800}, device_scale_factor=2)
        await pg2.goto(base + "preview.html?lang=en")
        await pg2.wait_for_timeout(1500)
        await pg2.click("#hero-pause")
        await pg2.evaluate("document.getElementById('hero-pause').parentElement.style.visibility='hidden'")
        await pg2.wait_for_timeout(400)
        await pg2.locator(".hero-3d").screenshot(path=str(A / "hero-still.jpg"), type="jpeg", quality=88)
        await pg2.close()
        await pg.goto(base + "preview.html?lang=en")
        await pg.wait_for_timeout(1500)
        await pg.click("#hero-pause")
        await pg.evaluate("document.getElementById('hero-pause').parentElement.style.visibility='hidden'")
        await pg.wait_for_timeout(400)
        await pg.evaluate("document.getElementById('hero-pause').parentElement.style.visibility=''")
        print("saved assets/hero-still.jpg")
        S = A / "screenshots"
        await shot(pg, base + "preview.html?lang=en", S / "showcase.png", wait=4000)
        await shot(pg, base + "web/app/tools.html?lang=en", S / "tool-picker.png")
        await shot(pg, base + "web/app/search.html?lang=en", S / "catalog-search.png")
        await shot(pg, base + "web/app/desk.html?lang=en", S / "business-scenarios.png")
        await shot(pg, base + "web/app/guard.html?lang=en", S / "safety-guard.png")
        await shot(pg, base + "web/app/route.html?lang=en", S / "model-router.png")
        await shot(pg, base + "web/app/scores.html?lang=en", S / "scores.png")
        await shot(pg, base + "web/app/api.html?lang=en", S / "api.png")
        await shot(pg, base + "preview.html?lang=en", S / "game.png", wait=1500, scroll="#game")
        await shot(pg, base + "preview.html?lang=en", S / "quiz.png", wait=1200, scroll="#quiz")
        await shot(pg, base + "preview.html?lang=ar", S / "showcase-ar.png", wait=4000)
        await shot(pg, base + "web/app/guard.html?lang=ar", S / "safety-guard-ar.png")
        ph = await b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        await shot(ph, base + "preview.html?lang=en", S / "phone.png", wait=3000)
        await shot(ph, base + "web/app/tools.html?lang=en", S / "phone-tools.png")
        await ph.evaluate("localStorage.setItem('gh-lang','en')")
        await pg.evaluate("localStorage.setItem('gh-lang','en')")
        await cards(b, base)
        tmp = Path(tempfile.mkdtemp())
        webm = await tour(b, base, tmp)
        await b.close()
    mp4, gif = A / "demo.mp4", A / "demo.gif"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(webm), "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                    "-crf", "26", "-preset", "slow", "-movflags", "+faststart", str(mp4)], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "2", "-i", str(mp4), "-frames:v", "1", "-q:v", "3", str(A / "demo-poster.jpg")], check=True)
    # GIF: the live-demo tabs and the tool picker, 800 px wide, 12 fps, own palette
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "8", "-t", "16", "-i", str(mp4), "-vf",
                    "fps=12,scale=800:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=96[p];[b][p]paletteuse=dither=bayer:bayer_scale=4",
                    str(gif)], check=True)
    shutil.rmtree(tmp, ignore_errors=True)
    for f in (mp4, gif, A / "demo-poster.jpg"):
        print("saved", f.relative_to(ROOT), f"{f.stat().st_size / 1e6:.2f} MB")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="http://127.0.0.1:8131/ghariza/")
    asyncio.run(main(ap.parse_args().base))
