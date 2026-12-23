import json
import sys
from pathlib import Path

import pytest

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


def brief(**k):
    b = {"id": "b-1", "status": "producing", "who": {"account": "creator"}, "what": {"topic": "Tips"}, "where_when": {"channels": ["instagram"]}, "blocks": {}}
    b.update(k)
    return b


def test_files_follow_the_brief_and_the_brief_gets_only_what_changed(tmp_path):
    lib = L.Library(tmp_path / "lib")
    r = L.sync(lib, brief())
    assert r["slug"] == "tips" and r["stage"] == "production" and r["hub"][0]["path"] == "briefs/b-1"
    v = tmp_path / "v.mp4"
    v.write_bytes(b"v")
    lib.put("tips", v, "instagram", seconds=30)
    facts = L.sync(lib, brief())["hub"][0]["data"]["blocks"]["library"]
    assert facts["files"] == ["tips-instagram-30s.mp4"]
    pub = {"slot": "2026-12-30T07:30+03:00", "times": {"tiktok": "2026-12-30T09:00+03:00"}}
    r = L.sync(lib, brief(status="scheduled", blocks={"library": facts, "publish": pub}))
    assert r["moved"] and r["hub"] == [] and "3-approved-scheduled" in r["folder"]
    done = brief(status="measured", blocks={"library": facts, "publish": dict(pub, posted_at="2026-12-30T07:31+03:00"),
                                            "metrics": {"24h": {"channels": {"instagram": {"views": 5}}}, "7d": {"channels": {"instagram": {"views": 9}}}}})
    L.sync(lib, done)
    rec = L.export(lib, "tips")[0]
    assert rec["stage"] == "published" and rec["results"]["instagram"]["views"] == 9 and rec["posted"].endswith("07:31+03:00")
    assert not L.sync(lib, done)["moved"]


def test_a_second_status_cannot_be_written(tmp_path):
    root = str(tmp_path / "lib")
    L.sync(L.Library(tmp_path / "lib"), brief())
    for cmd in (["move", "tips", "--to", "published"], ["time", "tips", "--platform", "x", "--at", "2026-12-30T07:30+03:00"]):
        with pytest.raises(SystemExit, match="one record"):
            L.main(["--root", root, *cmd])


def test_same_title_is_another_post_and_a_cancelled_post_can_come_back(tmp_path):
    lib = L.Library(tmp_path / "lib")
    L.sync(lib, brief())
    other = L.sync(lib, brief(id="b-2"))
    assert other["slug"] == "tips-b-2"
    (lib.find("tips")[1] / "keep.txt").write_text("x")
    known = {"library": {"slug": "tips"}}
    assert L.sync(lib, brief(status="cancelled", blocks=known))["stage"] == "archive" and lib.find("tips") == (None, None)
    back = L.sync(lib, brief(status="awaiting_approval", blocks=known))
    assert back["stage"] == "approval" and (Path(back["folder"]) / "keep.txt").exists()


def test_adopt_gives_older_videos_one_record(tmp_path, capsys):
    root = str(tmp_path / "lib")
    lib = L.Library(tmp_path / "lib")
    lib.add("old", "Old one")
    lib.move("old", "published", when="2026-11-01T07:30+03:00")
    L.main(["--root", root, "adopt", "--brand", "creator"])
    ops = json.loads(capsys.readouterr().out)["hub"]
    b = ops[0]["data"]
    assert ops[0]["op"] == "set" and b["id"] == "lib-old" and b["status"] == "published" and b["who"]["account"] == "creator"
    assert "qa" not in b["blocks"] and b["blocks"]["publish"]["posted_at"].startswith("2026-11-01")  # a check that never ran is not claimed
    assert ops[1] == {"op": "merge", "path": "library/old", "data": {"brief": "lib-old"}}
    L.main(["--root", root, "adopt"])
    assert json.loads(capsys.readouterr().out)["hub"] == []
    assert not L.sync(lib, b)["moved"]
    recs = tmp_path / "r.json"
    recs.write_text(json.dumps([{"id": "x", "data": {"title": "X", "stage": "approval", "brief": "b-9", "times": {"x": "t"}}}]))
    L.main(["--root", root, "adopt", "--records", str(recs)])
    op = json.loads(capsys.readouterr().out)["hub"][0]
    assert op["op"] == "merge" and op["path"] == "briefs/b-9" and "status" not in op["data"]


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
