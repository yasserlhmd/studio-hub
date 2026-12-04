"""Security audit of the Studio Hub: text from outside (pasted comments, trend titles from the web,
brand names, captions) must never run as code or break out of its attribute. Every free-text value in
the seed gets an injection payload; every tab and filter is opened; nothing may execute."""
import json
import re
from pathlib import Path

import pytest

pw = pytest.importorskip("playwright.sync_api")
from hub.seed import seed  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
HUB = ROOT / "skills" / "studio-hub" / "assets" / "hub.html"
MOCK = (Path(__file__).parent / "hub" / "mock_db.js").read_text()

PAYLOADS = [
    '"\'><img src=x onerror="window.__xss=(window.__xss||0)+1">',
    "<script>window.__xss=(window.__xss||0)+1</script>",
    "javascript:window.__xss=1",
    "red;background:url(javascript:window.__xss=1)",
]
# Structural values the hub matches on; mutating them only hides cards instead of testing escaping.
KEEP = {"id", "brand", "account", "status", "verdict", "kind", "route", "destination", "source", "motive_primary",
        "metric", "family", "result", "approved", "slot", "at", "since", "created", "updated", "due", "t", "path"}
ISO = re.compile(r"^\d{4}-\d{2}-\d{2}")


def poison(v, key="", i=[0]):
    if isinstance(v, dict):
        return {k: (v[k] if k in KEEP and not isinstance(v[k], (dict, list)) else poison(v[k], k)) for k in v}
    if isinstance(v, list):
        return [poison(x, key) for x in v]
    if isinstance(v, str) and not ISO.match(v) and key not in KEEP:
        i[0] += 1
        return v + PAYLOADS[i[0] % len(PAYLOADS)]
    return v


def test_no_injected_code_runs_anywhere():
    data = poison(seed())
    assert "onerror" in json.dumps(data)
    with pw.sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={"width": 1280, "height": 900})
        ctx.route(re.compile(r"https://fonts\.(googleapis|gstatic)\.com/.*"), lambda r: r.fulfill(status=200, body=""))
        ctx.add_init_script("window.__SEED__=" + json.dumps(data, ensure_ascii=False) + ";" + MOCK)
        pg = ctx.new_page()
        pg.goto(HUB.as_uri())
        pg.wait_for_timeout(600)
        tabs = pg.eval_on_selector_all("nav a[href^='#']", "els=>els.map(e=>e.getAttribute('href'))")
        assert len(tabs) >= 4
        for href in tabs:
            pg.click(f"nav a[href='{href}']")
            pg.wait_for_timeout(120)
            for f in pg.eval_on_selector_all("[data-f]", "els=>els.map(e=>e.dataset.f)"):
                loc = pg.locator(f"[data-f='{f}']").first
                if loc.is_visible():
                    loc.click()
                    pg.wait_for_timeout(60)
            for lang in pg.locator("button.lang").all()[:1]:
                lang.click()
                pg.wait_for_timeout(120)
                lang.click()
        assert pg.evaluate("window.__xss") is None, "an injected payload executed"
        injected = pg.evaluate("[...document.querySelectorAll('img[src=x], script')].filter(s=>/__xss/.test(s.outerHTML)).length")
        assert injected == 0, "a payload became a real element"
        bad_href = pg.evaluate("[...document.querySelectorAll('a[href]')].filter(a=>/^javascript:/i.test(a.getAttribute('href'))).length")
        assert bad_href == 0, "a javascript: link was rendered"
        b.close()
