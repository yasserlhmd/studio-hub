"""Approver page (publish/assets/approval.html) in a real browser with a mock db."""
import json
import re
from pathlib import Path

import pytest

pw = pytest.importorskip("playwright.sync_api")

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "skills" / "publish" / "assets" / "approval.html"
MOCK = (Path(__file__).parent / "hub" / "mock_db.js").read_text()
XSS = '"><img src=x onerror="window.__xss=1">'

USER = """window.__USER__={id:async()=>'u-approver',can:async n=>%s,isOwner:async()=>false,
profiles:async ids=>Object.fromEntries(ids.map(i=>[i,{name:i==='u-approver'?'Dana':''}]))};"""


def seed():
    return {
        "requests": {
            "r1": {"brand": "Sample Bakery", "title": "Date cake launch" + XSS, "caption": "كيكة التمر وصلت\nNew today" + XSS,
                   "slot": "2026-12-08T17:00:00Z", "channels": ["instagram"], "images": ["https://example.com/1.png", "javascript:alert(1)", "/_blob/abc"]},
            "r2": {"brand": "Sample Bakery", "title": "Weekend hours", "caption": "Open late", "slot": "2026-12-09T09:00:00Z"},
            "r3": {"brand": "Sample Bakery", "title": "Old post", "withdrawn": True},
        },
        "decisions": {"r2": {"decision": "changes", "note": "Use the new logo", "by": "u-approver", "at": "2026-12-05T10:00:00Z"}},
    }


def open_page(p, can="true", no_db=False, data=None):
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width": 390, "height": 844})
    ctx.route(re.compile(r"https://(fonts\.(googleapis|gstatic)|example)\.com/.*"), lambda r: r.fulfill(status=200, body=""))
    init = "window.__SEED__=" + json.dumps(data or seed(), ensure_ascii=False) + ";" + (USER % can) + ("window.__NO_DB__=1;" if no_db else "") + MOCK
    ctx.add_init_script(init)
    pg = ctx.new_page()
    errors = []
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.goto(PAGE.as_uri())
    pg.wait_for_timeout(400)
    pg.errors = errors
    return b, pg


def test_pending_first_withdrawn_hidden_and_safe():
    with pw.sync_playwright() as p:
        b, pg = open_page(p)
        cards = pg.locator("article.req")
        assert cards.count() == 2 and "Date cake launch" in cards.nth(0).inner_text()
        assert "Old post" not in pg.inner_text("main")
        assert "Changes requested by Dana" in cards.nth(1).inner_text() and "Use the new logo" in cards.nth(1).inner_text()
        srcs = pg.eval_on_selector_all("article[data-rid=r1] img", "els=>els.map(e=>e.getAttribute('src'))")
        assert srcs == ["https://example.com/1.png", "/_blob/abc"]
        assert pg.evaluate("window.__xss") is None and pg.errors == []
        b.close()


def test_approve_writes_decision_with_viewer_id():
    with pw.sync_playwright() as p:
        b, pg = open_page(p)
        pg.click("article[data-rid=r1] [data-a=approve]")
        pg.wait_for_timeout(100)
        w = pg.evaluate("window.__writes")[-1]
        assert w["path"] == "decisions/r1" and w["d"]["decision"] == "approved" and w["d"]["by"] == "u-approver"
        assert "Approved by Dana" in pg.inner_text("article[data-rid=r1]")
        b.close()


def test_changes_need_a_note():
    with pw.sync_playwright() as p:
        b, pg = open_page(p)
        pg.click("article[data-rid=r1] [data-a=changes]")
        pg.click("form.chgf button[type=submit]")
        assert "write what should change" in pg.inner_text("article[data-rid=r1]")
        assert pg.evaluate("window.__writes") == []
        pg.fill("form.chgf textarea", "Price should be 3 KD")
        pg.click("form.chgf button[type=submit]")
        pg.wait_for_timeout(100)
        w = pg.evaluate("window.__writes")[-1]
        assert w["d"] == {**w["d"], "decision": "changes", "note": "Price should be 3 KD"}
        b.close()


def test_viewer_without_write_access_sees_no_buttons():
    with pw.sync_playwright() as p:
        b, pg = open_page(p, can="false")
        assert pg.locator("[data-a=approve]").count() == 0
        assert "Contributor" in pg.inner_text("article[data-rid=r1]")
        b.close()


def test_signed_out_and_empty_and_arabic():
    with pw.sync_playwright() as p:
        b, pg = open_page(p, no_db=True)
        assert "signed in to Claude" in pg.inner_text("main")
        b.close()
        b, pg = open_page(p, data={"requests": {}, "decisions": {}})
        assert "Nothing is waiting" in pg.inner_text("main")
        pg.click("#lang")
        assert pg.evaluate("document.documentElement.dir") == "rtl" and "الاعتمادات" in pg.inner_text("h1")
        b.close()


def test_hub_rail_shows_approver_status():
    from hub.seed import seed as hub_seed
    data = hub_seed()
    b = data["briefs"]["b-sched-sell"]
    b["blocks"]["approval"]["external"] = "changes_requested"
    hub = ROOT / "skills" / "studio-hub" / "assets" / "hub.html"
    with pw.sync_playwright() as p:
        br = p.chromium.launch()
        ctx = br.new_context(viewport={"width": 1280, "height": 900})
        ctx.route(re.compile(r"https://fonts\.(googleapis|gstatic)\.com/.*"), lambda r: r.fulfill(status=200, body=""))
        ctx.add_init_script("window.__SEED__=" + json.dumps(data, ensure_ascii=False) + ";" + MOCK)
        pg = ctx.new_page()
        errors = []
        pg.on("pageerror", lambda e: errors.append(str(e)))
        pg.goto(hub.as_uri())
        pg.wait_for_timeout(500)
        pg.click("[data-f=all]")
        assert "Approver asked for changes" in pg.inner_text("article[data-bid=b-sched-sell]")
        assert errors == []
        br.close()


def test_mixed_caption_lines_keep_their_own_direction():
    with pw.sync_playwright() as p:
        b, pg = open_page(p)
        dirs = pg.eval_on_selector_all("article[data-rid=r1] .cap > div", "els=>els.map(e=>getComputedStyle(e).direction)")
        assert dirs == ["rtl", "ltr"]
        b.close()
