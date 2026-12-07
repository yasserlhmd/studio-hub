import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills" / "studio-hub" / "scripts"))
import library as L  # noqa: E402


def test_names_and_plan_match_the_examples():
    assert L.video_name("Slopaganda", ["telegram", "x", "threads"], 64.2) == "slopaganda-x-threads-telegram-64s.mp4"
    plan = {tuple(g["platforms"]): g for g in L.plan("slopaganda", 64, ["x", "threads", "telegram", "snapchat", "whatsapp"])}
    assert plan[("x", "threads", "telegram")]["file"] == "slopaganda-x-threads-telegram-64s.mp4"
    assert plan[("snapchat", "whatsapp")]["file"] == "slopaganda-snapchat-whatsapp-59s.mp4" and plan[("snapchat", "whatsapp")]["cut"]
    assert L.platforms("IG, twitter wa") == ["instagram", "x", "whatsapp"]


def test_stages_files_archive_and_index(tmp_path):
    lib = L.Library(tmp_path / "lib", "ar")
    lib.add("slopaganda", "سلوباغاندا")
    v = tmp_path / "cut.mp4"
    v.write_bytes(b"v1")
    r = lib.put("slopaganda", v, "x,threads,telegram", seconds=64)
    assert r["file"].endswith("1-in-production/slopaganda/slopaganda-x-threads-telegram-64s.mp4") and r["archived"] is None
    v.write_bytes(b"v2")
    r = lib.put("slopaganda", v, "x,threads,telegram", seconds=61)  # a new cut replaces the old length
    assert r["archived"] and Path(r["archived"]).read_bytes() == b"v1" and "archive/slopaganda" in r["archived"]
    c = tmp_path / "c.txt"
    c.write_text("caption")
    lib.put("slopaganda", c, caption="ig")
    lib.put("slopaganda", c, alt=True)
    lib.move("slopaganda", "approval")
    lib.move("slopaganda", "scheduled", when="2026-12-08T07:30+03:00")
    stage, folder = lib.find("slopaganda")
    assert stage == "scheduled" and (folder / "caption-instagram.txt").exists() and (folder / "alt-text.txt").exists()
    md = (tmp_path / "lib" / "LIBRARY.md").read_text(encoding="utf-8")
    assert "معتمد ومجدول (1)" in md and "2026-12-08T07:30+03:00" in md and "slopaganda-x-threads-telegram-61s.mp4" in md
    assert "slopaganda-x-threads-telegram-64s.mp4" not in md
    lib.move("slopaganda", "published", when="2026-12-08T07:31+03:00")
    lib.archive("slopaganda")
    assert lib.find("slopaganda") == (None, None)
    assert any((tmp_path / "lib" / "archive" / "slopaganda").glob("retired-*/item.json"))  # nothing deleted
    assert chr(0x2014) not in md


def test_cli(tmp_path, capsys):
    root = str(tmp_path / "lib")
    assert L.main(["--root", root, "init"]) == 0
    L.main(["--root", root, "plan", "tips", "--duration", "95", "--platforms", "instagram,facebook,tiktok"])
    out = json.loads(capsys.readouterr().out.split("\n}\n", 1)[-1] or "[]")
    assert {g["file"] for g in out} == {"tips-instagram-tiktok-95s.mp4", "tips-facebook-89s.mp4"}


def test_page_and_index_html_escape_and_link(tmp_path):
    lib = L.Library(tmp_path / "lib", "ar")
    lib.add("tips", "<script>x</script> نصايح")
    v = tmp_path / "v.mp4"
    v.write_bytes(b"v")
    lib.put("tips", v, "instagram,tiktok", seconds=30)
    c = tmp_path / "c.txt"
    c.write_text("كابشن <b>")
    lib.put("tips", c, caption="instagram")
    page = L.page(lib, "tips").read_text(encoding="utf-8")
    assert 'dir="rtl"' in page and "tips-instagram-tiktok-30s.mp4" in page and "<script>x</script>" not in page
    assert "&lt;b&gt;" in page and 'data-copy="t1"' in page
    L.main(["--root", str(tmp_path / "lib"), "link", "tips", "--url", "https://claude.ai/artifact/abc"])
    L.main(["--root", str(tmp_path / "lib"), "index", "--html"])
    idx = (tmp_path / "lib" / "LIBRARY.html").read_text(encoding="utf-8")
    assert 'href="https://claude.ai/artifact/abc"' in idx and "قيد الإنتاج (1)" in idx
    assert "(https://claude.ai/artifact/abc)" in (tmp_path / "lib" / "LIBRARY.md").read_text(encoding="utf-8")
    assert chr(0x2014) not in page + idx


def test_time_results_export(tmp_path, capsys):
    root = str(tmp_path / "lib")
    lib = L.Library(tmp_path / "lib", "en")
    lib.add("tips", "Tips")
    v = tmp_path / "cut.mp4"
    v.write_bytes(b"v")
    lib.put("tips", v, "instagram,tiktok", seconds=45)
    capsys.readouterr()
    assert L.main(["--root", root, "time", "tips", "--platform", "instagram", "--at", "2026-12-09T07:30+03:00"]) == 0
    assert L.main(["--root", root, "results", "tips", "--platform", "instagram", "--views", "1200", "--saves", "30"]) == 0
    capsys.readouterr()
    L.main(["--root", root, "export", "tips", "--brand", "creator"])
    rec = json.loads(capsys.readouterr().out)[0]
    assert rec["id"] == "tips" and rec["stage"] == "production" and rec["brand"] == "creator"
    assert rec["times"]["instagram"].startswith("2026-12-09") and rec["results"]["instagram"]["views"] == 1200
    assert set(rec["platforms"]) == {"instagram", "tiktok"}
