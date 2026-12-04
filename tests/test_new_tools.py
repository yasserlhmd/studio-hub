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
