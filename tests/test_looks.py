"""Looks (looks.py), the preview page and the changes it hands back (preview.py)."""
import json
import os
import re
from pathlib import Path

import pytest

import animate as an
import looks
import preview

STORY = {"title": "Bread from scratch", "size": "1080x1920", "theme": {"bg": "#123A2C", "accent": "#EDB44A", "accent2": "#D4651F"}, "scenes": [
    {"type": "kinetic", "seconds": 2.6, "text": "وين البروتين؟ في كل مكان", "emphasis": ["مكان"], "voice": "وين البروتين؟"},
    {"type": "tiles", "seconds": 3, "title": "Why bake at home", "tiles": [{"value": "4", "label": "things in it"}, {"value": "20", "label": "minutes of work"}, {"value": "0", "label": "sugar"}]},
    {"type": "route", "seconds": 3.5, "title": "How wheat travelled", "points": [{"label": "Kuwait", "lat": 29.37, "lon": 47.97}, {"label": "Baghdad", "lat": 33.3, "lon": 44.4}, {"label": "Istanbul", "lat": 41.0, "lon": 28.97}]},
    {"type": "list", "seconds": 3, "title": "Three steps", "items": ["Mix it", "Leave it", "Bake it"]},
    {"type": "counter", "seconds": 2.4, "to": 18, "suffix": "g", "label": "protein in a cup of lentils"},
    {"type": "quote", "seconds": 3, "text": "Good bread needs time, not tricks", "highlight": "time", "by": "A baker"},
    {"type": "split", "seconds": 2.6, "before": "Shop loaf", "after": "Your loaf"},
    {"type": "cta", "seconds": 2.4, "text": "احفظها لوقت الخبز", "button": "احفظ"}]}


def test_every_look_has_plain_names_in_both_languages():
    for k, v in looks.LOOKS.items():
        assert v["en"] and v["say_en"] and v["fits"] and an.ARABIC.search(v["ar"]) and an.ARABIC.search(v["say_ar"]), k
        assert "\u2014" not in json.dumps(v, ensure_ascii=False)


@pytest.mark.parametrize("bg", ["#123A2C", "#ffffff", "#f4e9d5", "#101010", "#d4651f", "#3355ff"])
def test_text_and_accents_can_be_read_on_every_brand(bg):
    th = {"bg": bg, "ink": an._ink_for(bg), "accent": "#EDB44A", "accent2": "#D4651F"}
    for k in looks.LOOKS:
        p = looks.palette(k, th)
        if k != "clean":
            assert looks.contrast(p["ink"], p["face"]) >= 4.5, (k, bg)
        assert looks.contrast(p["accent"], p["face"]) >= 3.2, (k, bg)


def test_a_look_changes_the_dress_not_the_words():
    pages = {k: an.build({**json.loads(json.dumps(STORY)), "look": k})[0] for k in looks.LOOKS}
    assert len(set(pages.values())) == len(looks.LOOKS)
    for k, p in pages.items():
        assert f'class="cv look-{k}"' in p and "things in it" in p and p.count("data-at=") == len(STORY["scenes"])
    assert an.build({"look": "nope", "scenes": [{"text": "hi"}]})[0].count("look-clean") >= 1


def test_people_scenes_keep_their_own_picture():
    html = an.scene_html({"type": "kinetic", "text": "a"}, 0, 0, 2, 540, 960, {"font": "x"}, look="paper")
    assert '<div class="lk"' in html and 'class="dx a"' in html
    assert '<div class="lk"' not in an.scene_html({"type": "kinetic", "text": "a"}, 0, 0, 2, 540, 960, {"font": "x"})


def test_scene_clock_starts_at_zero_so_scenes_can_move():
    page = an.build({"scenes": [{"text": "one", "seconds": 2}, {"text": "two", "seconds": 2}]})[0]
    assert re.findall(r'data-at="([\d.]+)"', page) == ["0.000", "2.000"]
    assert page.count("animation-delay:0.150s") == 2


def test_route_needs_real_points_and_stays_in_frame():
    with pytest.raises(SystemExit):
        an.build({"scenes": [{"type": "route", "points": [{"label": "a"}]}]})
    for pts in ([{"lat": 29, "lon": 48}, {"lat": 41, "lon": 29}, {"lat": -33, "lon": 151}], [{"x": 0, "y": 0}, {"x": 100, "y": 100}]):
        for tall in (120, 56):
            assert all(5 <= x <= 95 and 0.05 * tall <= y <= 0.95 * tall for x, y in an._places(pts, tall))


def test_page_is_safe_and_speaks_the_language_of_the_video():
    st = json.loads(json.dumps(STORY))
    st["title"] = "</script><img src=x onerror=alert(1)> \u2014"
    page = preview.make(st)
    assert "</script><img" not in page and "<img src=x" not in page and "\u2014" not in page
    assert '<html lang="ar" dir="rtl">' in page and "شنو يقول الصوت" in page
    assert '<html lang="en" dir="ltr">' in preview.make({"title": "x", "scenes": [{"text": "hello"}]})
    assert "http://" not in re.sub(r"http://www\.w3\.org/\S+", "", page) and "https://" not in page


def test_suggestions_fit_the_content_and_do_not_repeat():
    assert looks.suggest("قصة الخبز في بيتنا")[0] == "paper" and looks.suggest("Why does bread rise? Explain it")[0] == "doodle"
    assert looks.suggest("عرض وخصم على المنيو")[0] == "tiles" and looks.suggest("our new product launch")[0] == "glass"
    assert looks.suggest("قصة الخبز", used=["paper"])[0] != "paper" and sorted(looks.suggest("")) == sorted(looks.LOOKS)
    assert looks.suggest("showing a map of old trade, history")[0] == "docu"


def test_apply_takes_known_changes_and_reports_the_rest():
    ch = {"v": 1, "look": "glass", "order": [1, 0, 3], "scenes": {
        "0": {"text": "Hi \u2014 you", "voice": "new words", "note": "slower"}, "1": {"tiles.0.value": "5", "seconds": 99, "tiles.9.value": "x", "type": "draw"},
        "4": {"to": "٢٠"}, "77": {"text": "x"}}}
    st, rep = preview.apply(STORY, ch)
    assert st["look"] == "glass" and len(st["scenes"]) == 3 and st["scenes"][1]["text"] == "Hi , you" and st["scenes"][0]["seconds"] == 30
    assert st["scenes"][0]["tiles"][0]["value"] == "5" and st["scenes"][0]["type"] == "tiles"
    assert rep["voice_lines_to_remake"] == [{"was": 1, "now": 2}] and rep["voice_needs_new_timing"] and rep["notes"] == [{"scene": 1, "note": "slower"}]
    assert {"scene 2: tiles.9.value", "scene 2: type", "scene 77"} <= set(rep["skipped"]) and not rep["approved"]
    assert STORY["scenes"][0]["text"].startswith("وين")
    assert preview.apply(STORY, {"v": 1, "scenes": {"4": {"to": "٢٠"}}})[0]["scenes"][4]["to"] == 20
    assert preview.apply(STORY, {"v": 1, "order": [0, 0]})[1]["skipped"] == ["order"]
    assert preview.apply(STORY, {"v": 1, "ok": True})[1]["approved"]


def test_apply_from_a_pasted_message(tmp_path, capsys):
    s, c, o = tmp_path / "s.json", tmp_path / "c.txt", tmp_path / "o.json"
    s.write_text(json.dumps(STORY), encoding="utf-8")
    c.write_text('Here you go\nChanges (Bread)\n{"v":1,"look":"paper"}\nthanks', encoding="utf-8")
    an.main(["apply", str(s), str(c), "--out", str(o)])
    assert json.loads(o.read_text())["look"] == "paper" and json.loads(capsys.readouterr().out)["done"] == ["look: paper"]
    for bad in ("nothing here", '{"v":2}'):
        with pytest.raises(SystemExit):
            preview.read_changes(bad)


# In a real browser ---------------------------------------------------------------------------------------------------

def _pictures(tmp_path):
    out = Path(os.environ.get("PICTURES") or tmp_path)
    out.mkdir(parents=True, exist_ok=True)
    return out


def _page(p, html, tmp_path, w=390, h=844):
    f = tmp_path / "p.html"
    f.write_text(html, encoding="utf-8")
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=2 if w < 800 else 1)
    pg.errors = []
    pg.on("pageerror", lambda e: pg.errors.append(str(e)))
    pg.goto(f.as_uri())
    pg.wait_for_function("window.__ready === true")
    return b, pg


def _changes(pg):
    return preview.read_changes(pg.input_value("#out"))


def test_edit_on_a_phone(tmp_path):
    pw = pytest.importorskip("playwright.sync_api")
    with pw.sync_playwright() as p:
        b, pg = _page(p, preview.make(STORY, lang="en"), tmp_path)
        assert _changes(pg) == {"v": 1, "ok": True}
        assert pg.evaluate("document.documentElement.scrollWidth") <= 390
        pg.click(".look[data-look=paper]")
        pg.fill("#edit textarea >> nth=0", "كلام جديد وايد")
        assert pg.evaluate("window.__root.querySelectorAll('.sc')[0].querySelectorAll('.w').length") == 3
        pg.click("#edit button:has-text('Move later')")
        assert pg.evaluate("[...window.__root.querySelectorAll('.sc')].slice(0,2).map(x=>+x.dataset.at)") == [3, 0]
        pg.click("#edit button:has-text('+')")
        pg.click("#line button >> nth=3")
        pg.click("#edit button:has-text('Remove')")
        ch = _changes(pg)
        assert ch["look"] == "paper" and ch["order"] == [1, 0, 2, 4, 5, 6, 7] and ch["scenes"] == {"0": {"text": "كلام جديد وايد", "seconds": 3.1}}
        st, rep = preview.apply(STORY, ch)
        assert len(st["scenes"]) == 7 and not rep["skipped"]
        pg.click("#play")
        pg.wait_for_timeout(500)
        assert float(pg.inner_text("#clock").split("/")[0]) > 0
        pg.click("#reset")
        assert _changes(pg) == {"v": 1, "ok": True} and pg.errors == []
        b.close()


def test_pictures_of_every_look(tmp_path):
    pw = pytest.importorskip("playwright.sync_api")
    from PIL import Image, ImageChops
    out, first, cut = _pictures(tmp_path), [], []
    with pw.sync_playwright() as p:
        b = p.chromium.launch()
        for size, scale in (("1080x1920", 0.25), ("1920x1080", 0.25)):
            for k in looks.LOOKS:
                html, _, (w, h) = an.build({**json.loads(json.dumps(STORY)), "look": k, "size": size})
                pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=scale)
                pg.set_content(html)
                shots, t = [], 0.0
                for i, s in enumerate(STORY["scenes"]):
                    for q in ((0.2, 0.75) if i == 0 else (0.75,)):
                        pg.evaluate("t => window.__seek(t)", t + s["seconds"] * q)
                        f = tmp_path / f"{k}{i}{q}.png"
                        pg.screenshot(path=str(f))
                        shots.append(Image.open(f).convert("RGB"))
                    t += s["seconds"]
                    wide = pg.evaluate("i => { const s = document.querySelectorAll('.sc')[i], l = s.querySelector('.lk') || s; return [l.scrollWidth - l.clientWidth, l.scrollHeight - l.clientHeight] }", i)
                    if k != "clean" and max(wide) > h * 0.02:
                        cut.append((k, size, s["type"], wide))
                sheet = Image.new("RGB", (sum(x.width + 8 for x in shots), shots[0].height), "white")
                for i, x in enumerate(shots):
                    sheet.paste(x, (i * (x.width + 8), 0))
                sheet.save(out / f"{k}-{size}.jpg", quality=88)
                first.append(shots[1])
                pg.close()
        b.close()
        for lang in ("en", "ar"):
            b, pg = _page(p, preview.make(STORY, lang=lang), tmp_path)
            pg.click(".look[data-look=paper]")
            pg.wait_for_timeout(600)
            pg.screenshot(path=str(out / f"page-{lang}.png"), full_page=True)
            b.close()
        ar = {"title": "التوصيل", "look": "docu", "scenes": [{"type": "route", "seconds": 4, "title": "من المحل لي باب البيت", "points": [{"label": "المحل", "x": 88, "y": 12}, {"label": "باب البيت", "x": 12, "y": 82}]},
                                                               {"type": "tiles", "seconds": 3, "title": "بكم؟", "tiles": [{"value": "دينارين", "label": "للحبة"}, {"value": "٦", "label": "حبات بالعلبة"}, {"value": "حار", "label": "من الفرن"}]}]}
        for n in (0, 1):
            b, pg = _page(p, preview.make(ar), tmp_path)
            pg.click(f"#line button >> nth={n}")
            pg.wait_for_timeout(500)
            pg.screenshot(path=str(out / f"page-ar-{n}.png"))
            assert pg.errors == []
            b.close()
        b, pg = _page(p, preview.make(STORY, lang="en"), tmp_path, 1200, 860)
        pg.wait_for_timeout(600)
        pg.screenshot(path=str(out / "page-wide.png"))
        b.close()
    for x, y in zip(first[:5], first[1:6]):
        assert ImageChops.difference(x, y).getbbox() is not None
    assert not cut, cut
