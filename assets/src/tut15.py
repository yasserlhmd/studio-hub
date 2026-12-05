"""Rebuild docs/images/tut-15.jpg: real screenshots of the approver page (English and Arabic) with sample data.
Run from the repository root:  python3 assets/src/tut15.py"""
import json
import re
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
PAGE = ROOT / "skills/publish/assets/approval.html"
MOCK = (ROOT / "tests/hub/mock_db.js").read_text()
SEED = {"requests": {
    "r1": {"brand": "Sample Bakery", "title": "Date cake is back", "caption": "كيكة التمر رجعت 🌴\nOrder by Thursday for the weekend.",
           "slot": "2026-12-08T17:00:00Z", "channels": ["instagram", "x"], "images": ["https://example.com/s0.png", "https://example.com/s1.png"]},
    "r2": {"brand": "Sample Bakery", "title": "Weekend hours", "caption": "Open until midnight Friday and Saturday.", "slot": "2026-12-09T09:00:00Z"}},
    "decisions": {"r2": {"decision": "approved", "note": "", "by": "u1", "at": "2026-12-05T10:00:00Z"}}}
USER = "window.__USER__={id:async()=>'u1',can:async()=>true,profiles:async ids=>Object.fromEntries(ids.map(i=>[i,{name:'Dana'}]))};"


def slide(pw, bg, text, out):
    b = pw.chromium.launch()
    pg = b.new_page(viewport={"width": 540, "height": 675})
    pg.set_content(f'<body style="margin:0;background:{bg};display:grid;place-items:center;height:100vh;font:700 54px system-ui;color:#FFFBF3">{text}</body>')
    pg.screenshot(path=out)
    b.close()


def main(tmp=Path("/tmp")):
    shots = []
    with sync_playwright() as pw:
        slide(pw, "#b45f16", "كيكة التمر", str(tmp / "s0.png"))
        slide(pw, "#123A2C", "Order by Thursday", str(tmp / "s1.png"))
        b = pw.chromium.launch()
        for lang in ("en", "ar"):
            ctx = b.new_context(viewport={"width": 390, "height": 760}, device_scale_factor=2)
            ctx.route(re.compile(r"https://fonts\..*"), lambda r: r.fulfill(status=200, body=""))
            ctx.route(re.compile(r"https://example\.com/s\d\.png"),
                      lambda r: r.fulfill(status=200, body=(tmp / r.request.url.rsplit("/", 1)[1]).read_bytes(), content_type="image/png"))
            ctx.add_init_script("window.__SEED__=" + json.dumps(SEED, ensure_ascii=False) + ";" + USER + MOCK
                                + f"try{{localStorage.setItem('cs-approval-lang','{lang}')}}catch(e){{}}")
            pg = ctx.new_page()
            pg.goto(PAGE.as_uri())
            pg.wait_for_timeout(700)
            out = tmp / f"ap-{lang}.png"
            pg.screenshot(path=str(out))
            shots.append(out)
            ctx.close()
        b.close()
    W, H = 2000, 1175
    canvas = Image.new("RGB", (W, H), "#123A2C")
    for i, sh in enumerate(shots):
        im = Image.open(sh)
        r = (H - 120) / im.height
        im = im.resize((int(im.width * r), H - 120))
        canvas.paste(im, (W // 2 - im.width - 40 if i == 0 else W // 2 + 40, 60))
    canvas.save(ROOT / "docs/images/tut-15.jpg", quality=85)


if __name__ == "__main__":
    main()
