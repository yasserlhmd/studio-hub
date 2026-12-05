import io
import json
import subprocess
import sys
from pathlib import Path

import hooks
import media_find as mf
import product_page as pp

ROOT = Path(__file__).resolve().parents[1]
FX = Path(__file__).parent / "fixtures"


# ---------- hook memory ----------
def test_hooks_need_three_posts():
    h = [{"hook_style": "question", "ratio": 1.5}, {"hook_style": "question", "ratio": 1.6}]
    assert hooks.summarise(h)["styles"]["question"]["verdict"] == "not enough data"


def test_hooks_win_and_weak():
    h = [{"hook_style": "myth_flip", "ratio": r} for r in (1.3, 1.5, 1.2)] + [{"hook_style": "offer", "ratio": r} for r in (0.6, 0.7, 0.9)]
    s = hooks.summarise(h)
    assert s["winning"] == ["myth_flip"] and s["weak"] == ["offer"]


def test_hooks_head_to_head_and_ties():
    t = [{"variants": [{"hook_style": "number", "primary": 900}, {"hook_style": "story", "primary": 500}]},
         {"variants": [{"hook_style": "number", "primary": 1200}, {"hook_style": "story", "primary": 700}]},
         {"variants": [{"hook_style": "number", "primary": 1000}, {"hook_style": "story", "primary": 950}]}]
    s = hooks.summarise([], t)["styles"]
    assert s["number"]["head_to_head"] == {"wins": 2, "losses": 0, "ties": 1} and s["number"]["verdict"] == "works for you"


# ---------- media finder (recorded responses) ----------
OV = {"results": [
    {"title": "Lentils", "url": "https://x/l.jpg", "thumbnail": "https://x/t.jpg", "foreign_landing_url": "https://flickr/1", "creator": "Ana", "license": "by", "license_version": "4.0", "width": 2000, "height": 1500},
    {"title": "NC", "url": "https://x/nc.jpg", "creator": "Bo", "license": "by-nc", "width": 2000},
    {"title": "Small", "url": "https://x/s.jpg", "creator": "Cy", "license": "cc0", "width": 300}]}
WM = {"query": {"pages": {"1": {"title": "File:Beans.jpg", "imageinfo": [{"url": "https://w/b.jpg", "thumburl": "https://w/bt.jpg", "descriptionurl": "https://commons/b", "width": 3000, "height": 2000,
      "extmetadata": {"LicenseShortName": {"value": "CC BY-SA 4.0"}, "Artist": {"value": "<a href='x'>Dee</a>"}, "LicenseUrl": {"value": "https://cc/by-sa"}}}]}}}}


class FakeResp(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def opener(req, timeout=0):
    u = req.full_url
    if "openverse" in u:
        return FakeResp(json.dumps(OV).encode())
    if "wikimedia" in u:
        return FakeResp(json.dumps(WM).encode())
    return FakeResp(b"\xff\xd8 fake jpeg")


def test_media_finder_filters_licences_and_size(tmp_path):
    r = mf.search("lentils", min_width=1080, opener=opener)
    names = [x["title"] for x in r["results"]]
    assert names == ["Lentils", "Beans.jpg"] and r["errors"] == []
    beans = r["results"][1]
    assert beans["license"] == "by-sa" and beans["share_alike"] and beans["creator"] == "Dee"
    assert 'by Ana, CC BY 4.0' in r["results"][0]["credit"]


def test_media_finder_allow_nc_marks_personal():
    r = mf.search("lentils", sources=["openverse"], allow_nc=True, opener=opener)
    nc = [x for x in r["results"] if x["license"] == "by-nc"][0]
    assert nc["personal_only"] is True


def test_media_finder_get_writes_credits(tmp_path):
    r = mf.search("lentils", opener=opener)
    (tmp_path / "f.json").write_text(json.dumps(r))
    saved = mf.get(tmp_path / "f.json", {1}, tmp_path / "m", opener=opener)
    assert saved[0]["file"] == "image-01.jpg" and "Ana" in (tmp_path / "m/CREDITS.txt").read_text()


def test_media_finder_reports_blocked_sources():
    def boom(req, timeout=0):
        raise OSError("403 blocked")
    r = mf.search("x", opener=boom)
    assert r["results"] == [] and len(r["errors"]) == 2


# ---------- product page ----------
def test_product_page_extracts_in_order():
    text = (FX / "product.html").read_text()
    d = pp.extract(text, "https://shop.example/p/date-cake")
    assert d["name"] == "كيكة التمر" and d["brand"] == "Sample Bakery" and d["price"] == {"amount": "4.500", "currency": "KWD"}
    assert [s["text"] for s in d["sections"]][2:] == ["تمر خلاص", "دقيق شوفان", "بدون سكر مضاف"]
    srcs = [m["src"] for m in d["media"]]
    assert srcs[0] == "https://shop.example/img/cake-1.jpg" and "https://shop.example/img/p-1200.jpg" in srcs
    assert not any("icon.svg" in s for s in srcs) and any(s.endswith("teaser.mp4") for s in srcs)


def test_product_page_cli_on_file(tmp_path):
    r = subprocess.run([sys.executable, ROOT / "skills/product-ad/scripts/product_page.py", FX / "product.html", "--out", tmp_path / "p.json"], capture_output=True, text=True)
    assert r.returncode == 0 and json.loads(r.stdout)["media"] == 6


# ---------- setup check ----------
def test_setup_check_json_offline():
    r = subprocess.run([sys.executable, str(ROOT / "install" / "check.py"), "--json", "--no-network"], capture_output=True, text=True)
    d = json.loads(r.stdout)
    assert {"python_ok", "tools", "packages", "hosts", "ready"} <= set(d)
    assert d["packages"]["playwright"]["required"] is True and "huggingface.co" in d["hosts"]
    assert d["hosts"]["huggingface.co"]["reachable"] is None


# ---------- more free sources (recorded responses) ----------
def test_cc0_licence_name_is_kept():
    assert mf.norm_license("CC0") == "cc0" and mf.norm_license("CC0 1.0") == "cc0" and mf.norm_license("CC BY-SA 4.0") == "by-sa"


ROUTES = {
    "images-api.nasa.gov": {"collection": {"items": [
        {"data": [{"title": "Moon", "nasa_id": "PIA1", "center": "JPL"}], "links": [{"rel": "preview", "href": "https://images-assets.nasa.gov/image/PIA1/PIA1~thumb.jpg"}]},
        {"data": [{"title": "Launch", "nasa_id": "KSC1", "photographer": "Rocket Co"}], "links": [{"rel": "preview", "href": "https://x/KSC1~thumb.jpg"}]}]}},
    "api.artic.edu": {"data": [{"id": 1, "title": "Cat", "image_id": "abc", "is_public_domain": True, "artist_title": "A"},
                               {"id": 2, "title": "Modern", "image_id": "def", "is_public_domain": False}]},
    "openaccess-api.clevelandart.org": {"data": [{"title": "Bowl", "url": "https://clevelandart.org/a/1", "creators": [{"description": "Potter"}],
                                                  "images": {"web": {"url": "https://c/w.jpg", "width": "800", "height": "600"}}}]},
    "api.iconify.design/search": {"icons": ["mdi:coffee", "gpl-set:cup"]},
    "api.iconify.design/collections": {"mdi": {"name": "Material Design Icons", "license": {"spdx": "Apache-2.0"}, "author": {"name": "Pictogrammers"}},
                                       "gpl-set": {"name": "GPL set", "license": {"spdx": "GPL-3.0"}}},
    "pixabay.com/api/videos": {"hits": [{"tags": "sea", "pageURL": "https://pixabay.com/v/1", "user": "u", "duration": 9,
                                         "videos": {"large": {"url": "https://p/v.mp4", "width": 1920, "height": 1080, "thumbnail": "t"}}}]},
    "freesound.org": {"results": [{"name": "rain", "username": "fs", "license": "http://creativecommons.org/publicdomain/zero/1.0/", "url": "https://fs/1",
                                   "previews": {"preview-hq-mp3": "https://fs/1.mp3"}, "duration": 3},
                                  {"name": "nc", "username": "x", "license": "https://creativecommons.org/licenses/by-nc/4.0/", "previews": {"preview-hq-mp3": "https://fs/2.mp3"}}]},
}


def route_opener(req, timeout=0):
    url = req.full_url
    for k in sorted(ROUTES, key=len, reverse=True):
        if k in url:
            return io.BytesIO(json.dumps(ROUTES[k]).encode())
    raise AssertionError("unexpected url " + url)


def test_nasa_flags_third_party_footage():
    r = mf.search("moon", "image", ["nasa"], opener=route_opener)
    moon, launch = r["results"]
    assert moon["url"].endswith("~orig.jpg") and not moon["credit_required"]
    assert launch["rights_note"] and launch["credit_required"]


def test_museums_keep_only_public_domain():
    r = mf.search("cat", "image", ["artic", "cleveland"], opener=route_opener)
    assert [x["source"] for x in r["results"]] == ["artic", "cleveland"] and all(x["license"] == "cc0" for x in r["results"])
    assert "/full/1686,/0/default.jpg" in r["results"][0]["url"]


def test_iconify_keeps_permissive_licences_only():
    r = mf.search("coffee", "icon", ["iconify"], opener=route_opener)
    assert [x["url"] for x in r["results"]] == ["https://api.iconify.design/mdi/coffee.svg"]
    assert r["results"][0]["license"] == "apache-2.0" and not r["results"][0]["credit_required"]


def test_key_sources_need_keys_and_parse():
    r = mf.search("sea", "video", ["pixabay"], opener=route_opener, env={})
    assert r["results"] == [] and "PIXABAY_KEY" in r["errors"][0]
    r = mf.search("sea", "video", ["pixabay"], opener=route_opener, env={"PIXABAY_KEY": "k"})
    assert r["results"][0]["url"] == "https://p/v.mp4" and r["results"][0]["license"] == "pixabay"
    r = mf.search("rain", "audio", ["freesound"], opener=route_opener, env={"FREESOUND_KEY": "k"})
    assert [x["license"] for x in r["results"]] == ["cc0"]          # non-commercial dropped by default


def test_auto_source_order_and_status():
    assert mf.AUTO["video"][0] == "pixabay" and "iconify" in mf.AUTO["icon"]
    st = mf.sources_status(env={})
    assert st["nasa"].startswith("ready") and "PIXABAY_KEY" in st["pixabay"]


def test_install_source_detects_marketplace_file_and_claude_code(tmp_path):
    import importlib.util, json
    spec = importlib.util.spec_from_file_location("check", ROOT / "install" / "check.py")
    check = importlib.util.module_from_spec(spec); spec.loader.exec_module(check)
    synced = tmp_path / "synced"; plug = synced / "abc"; plug.mkdir(parents=True)
    (synced / "abc.meta.json").write_text(json.dumps({"marketplace_name": "content-studio", "marketplace_kind": "account_marketplace"}))
    assert check.install_source(plug)["source"] == "marketplace"
    (synced / "abc.meta.json").write_text(json.dumps({"marketplace_name": "uploads", "marketplace_kind": "account_upload"}))
    r = check.install_source(plug)
    assert r["source"] == "file" and r["auto_updates"] is False
    (synced / "abc.meta.json").write_text(json.dumps({"marketplace_name": "acme", "marketplace_kind": "org_marketplace"}))
    assert check.install_source(plug)["source"] == "org"
    cc = tmp_path / "home" / ".claude" / "plugins" / "cache" / "content-studio" / "content-studio" / "0.21.0"; cc.mkdir(parents=True)
    assert check.install_source(cc, tmp_path / "home")["source"] == "marketplace"


def test_face_detector_works_on_this_opencv():
    import numpy as np
    pytest = __import__("pytest")
    pytest.importorskip("cv2")
    import clip
    try:
        detect = clip.face_detector()
    except Exception as e:  # no network for the model and no cascade
        pytest.skip(str(e))
    assert detect(np.zeros((360, 640, 3), dtype=np.uint8)) == []
    assert detect(np.zeros((360, 640), dtype=np.uint8)) == []


def test_media_find_retries_429_then_keeps_going(tmp_path):
    import io, urllib.error
    import media_find as mf
    calls = {"n": 0}

    def opener(req, timeout=30):
        calls["n"] += 1
        if "busy" in req.full_url and calls["n"] < 3:
            raise urllib.error.HTTPError(req.full_url, 429, "Too many", {"Retry-After": "0"}, None)
        if "dead" in req.full_url:
            raise urllib.error.HTTPError(req.full_url, 404, "gone", {}, None)
        return io.BytesIO(b"data")
    assert mf._get("https://x/busy.webm", opener, _sleep=lambda s: None) == b"data" and calls["n"] == 3
    found = tmp_path / "f.json"
    found.write_text(json.dumps({"kind": "video", "results": [
        {"n": 1, "url": "https://x/dead.webm", "title": "a", "license": "cc0", "credit": "c1"},
        {"n": 2, "url": "https://x/ok.webm", "title": "b", "license": "cc0", "credit": "c2"}]}))
    saved = mf.get(found, {1, 2}, tmp_path / "out", opener)
    assert [s["file"] for s in saved] == ["video-02.webm"] and (tmp_path / "out" / "FAILED.json").exists()


def test_media_find_credits_add_up_across_downloads(tmp_path):
    import io
    import media_find as mf
    found = tmp_path / "f.json"
    found.write_text(json.dumps({"kind": "video", "results": [
        {"n": 1, "url": "https://x/a.webm", "title": "a", "license": "cc0", "credit": "credit A"},
        {"n": 2, "url": "https://x/b.webm", "title": "b", "license": "by", "credit": "credit B"}]}))
    op = lambda req, timeout=30: io.BytesIO(b"x")
    mf.get(found, {1}, tmp_path / "out", op)
    mf.get(found, {2}, tmp_path / "out", op)
    mf.get(found, {2}, tmp_path / "out", op)
    lines = (tmp_path / "out" / "CREDITS.txt").read_text().splitlines()
    assert lines == ["video-01.webm: credit A", "video-02.webm: credit B"]


def test_qa_free_fonts_cover_every_renderer_font():
    import render
    src = (ROOT / "skills" / "qa" / "scripts" / "qa.py").read_text()
    import re as _re
    block = _re.search(r"OFL_FONTS = \{([^}]*)\}", src, _re.S).group(1)
    qa_fonts = set(_re.findall(r'"([^"]+)"', block))
    assert set(render.FONT_PKGS) <= qa_fonts, set(render.FONT_PKGS) - qa_fonts
