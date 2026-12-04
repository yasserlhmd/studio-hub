"""Screenshots of the Studio Hub for the docs, from demo data (no real accounts).

Run: python3 assets/src/screens.py  -> docs/images/hub-*.png
"""
import copy
import json
import re
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tests"))
from hub.seed import seed  # noqa: E402

HUB = ROOT / "skills" / "studio-hub" / "assets" / "hub.html"
MOCK = (ROOT / "tests" / "hub" / "mock_db.js").read_text()
FONT = (Path(__file__).parent / "ReadexPro-VF.ttf").read_bytes()
OUT = ROOT / "docs" / "images"


def demo():
    s = copy.deepcopy(seed())
    b = s["brands"]
    b["creator"].update(name="Noor Eats", handle="@noor.eats", niche="healthy food, label reading", kind="personal",
                        colors={"primary": "#0F6E5C", "secondary": "#0A3D33", "accent": "#F2B544", "background": "#FFFFFF", "text": "#10231F"})
    b["bakery"].update(name="Bloom Café", handle="@bloom.cafe", kind="business", language="en",
                       colors={"primary": "#6B3E26", "secondary": "#2B1810", "accent": "#E9A23B"})
    b["client"] = {"id": "client", "name": "Harbor Dental", "handle": "@harbor.dental", "kind": "client", "status": "active",
                   "language": "en", "client": {"name": "Harbor Dental Clinic", "ends": "2027-03-31"},
                   "pillars": ["tips", "team", "offers"], "colors": {"primary": "#1D5C96"}, "posting_goal_per_week": 2,
                   "approval": {"required": True}}
    s["settings"]["crisis"] = {"active": False}
    s["settings"]["studio"] = {
        "plugin_version": "0.21.0", "active_profile": "creator", "default_brand": "creator", "lang": "en",
        "whats_new": {"version": "0.21.0", "seen": False, "items": [
            "A new look for your studio, in Content Studio colours",
            "Colour grades and film effects for every video",
            "Animated icons and Lottie motion",
            "Inspiration boards from your screenshots"]},
        "setup": {"checked_at": "2026-12-04T09:00:00Z", "providers": {"posting": "composio", "reminders": "phone calendar"}, "items": [
            {"id": "posting", "label": "Automatic posting", "status": "ok", "note": "Instagram connected for Noor Eats"},
            {"id": "ai", "label": "Free AI images", "status": "missing", "note": "Turn on Hugging Face Spaces",
             "how": ["Open huggingface.co/settings/mcp", "Turn on Spaces", "Come back and say: check my setup"]},
            {"id": "domains", "label": "Captions from speech", "status": "limited", "note": "Allow huggingface.co once",
             "how": ["Settings, then Capabilities", "Add huggingface.co to allowed domains"]},
            {"id": "keys", "label": "More free stock", "status": "optional", "note": "Free Pixabay key on your computer"}]},
    }
    return s


def shoot(pg, name, full=False, clip_h=None):
    path = OUT / f"{name}.png"
    if clip_h:
        pg.screenshot(path=str(path), clip={"x": 0, "y": 0, "width": pg.viewport_size["width"], "height": clip_h})
    else:
        pg.screenshot(path=str(path), full_page=full)
    print("wrote", path.name)


def page(p, w, h, scale=2, dark=False, data=None, hide_banner=True):
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=scale, color_scheme="dark" if dark else "light")
    ctx.route(re.compile(r"https://fonts\.gstatic\.com/.*"), lambda r: r.fulfill(status=200, body=FONT, content_type="font/ttf"))
    ctx.route(re.compile(r"https://fonts\.googleapis\.com/.*"), lambda r: r.fulfill(
        status=200, content_type="text/css",
        body="@font-face{font-family:'Readex Pro';font-weight:160 700;src:url(https://fonts.gstatic.com/readex.ttf) format('truetype')}"))
    d = data or demo()
    if hide_banner:
        d["settings"]["studio"]["whats_new"]["seen"] = True
    ctx.add_init_script("window.__SEED__=" + json.dumps(d, ensure_ascii=False) + ";" + MOCK)
    pg = ctx.new_page()
    pg.goto(HUB.as_uri())
    pg.wait_for_function("document.querySelector('#sBrands').textContent==='3'")
    pg.evaluate("document.fonts.ready")
    pg.wait_for_timeout(400)
    return b, pg


def tab(pg, href):
    pg.click(f'nav a[href="#{href}"]')
    pg.wait_for_timeout(300)
    pg.evaluate("window.scrollTo(0,0)")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        b, pg = page(p, 1440, 1000, scale=1.5)
        shoot(pg, "hub-desktop", clip_h=1000)
        for t in ("calendar", "trends", "ideas", "brands"):
            tab(pg, t)
            pg.evaluate("document.querySelector('main').scrollIntoView()")
            pg.wait_for_timeout(150)
            shoot(pg, f"hub-desktop-{t}")
        b.close()

        b, pg = page(p, 900, 1000, scale=2)
        pg.click("[data-f=all]") if pg.locator("[data-f=all]").count() else None
        pg.wait_for_timeout(200)
        for sel, name in (("article[data-bid=b-collab]", "hub-card-collab"), ("article:has(.hooks)", "hub-card-hooks")):
            el = pg.locator(sel).first
            if el.count():
                el.scroll_into_view_if_needed(); el.screenshot(path=str(OUT / f"{name}.png")); print("wrote", name)
        tab(pg, "brands")
        ch = pg.locator("svg.chart").first
        if ch.count():
            card = ch.locator("xpath=ancestor::article[1]")
            (card if card.count() else ch).screenshot(path=str(OUT / "hub-card-results.png")); print("wrote hub-card-results")
        tab(pg, "trends")
        el = pg.locator("main .wrap").first
        el.screenshot(path=str(OUT / "hub-trends.png")); print("wrote hub-trends")
        b.close()

        b, pg = page(p, 1440, 1000, scale=1.5, hide_banner=False)
        shoot(pg, "hub-whats-new", clip_h=760)
        b.close()

        b, pg = page(p, 1440, 1000, scale=1.5, dark=True)
        shoot(pg, "hub-desktop-dark", clip_h=1000)
        b.close()

        b, pg = page(p, 390, 844, scale=3)
        shoot(pg, "hub-phone")
        pg.evaluate("document.querySelector('main').scrollIntoView()")
        pg.wait_for_timeout(150)
        shoot(pg, "hub-phone-briefs")
        tab(pg, "brands")
        pg.evaluate("document.querySelector('#setup')?.scrollIntoView()")
        pg.wait_for_timeout(150)
        shoot(pg, "hub-phone-setup")
        tab(pg, "ideas")
        pg.evaluate("document.querySelector('#boardList')?.scrollIntoView()")
        pg.wait_for_timeout(150)
        shoot(pg, "hub-phone-boards")
        tab(pg, "calendar")
        pg.evaluate("document.querySelector('main').scrollIntoView()")
        shoot(pg, "hub-phone-calendar")
        tab(pg, "briefs")
        pg.click("#langBtn")
        pg.wait_for_timeout(300)
        pg.evaluate("window.scrollTo(0,0)")
        shoot(pg, "hub-phone-ar")
        b.close()


if __name__ == "__main__":
    main()
