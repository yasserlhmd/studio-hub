import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "install"))
import live as L  # noqa: E402

LS = "aaa\trefs/tags/v0.9.0\nbbb\trefs/tags/v0.10.2\nccc\trefs/tags/v0.10.2^{}\nddd\trefs/tags/notes\n"


def fake_clone(version):
    def clone(tag, dest):
        (dest / ".claude-plugin").mkdir(parents=True)
        (dest / ".claude-plugin" / "plugin.json").write_text(json.dumps({"version": version}))
        (dest / "skills" / "qa").mkdir(parents=True)
        (dest / "skills" / "qa" / "SKILL.md").write_text("new qa")
    return clone


def test_newest_tag():
    assert L.newest_tag(lambda: LS) == "0.10.2"
    assert L.newest_tag(lambda: "") is None


def test_switches_to_newer_release(tmp_path, monkeypatch):
    monkeypatch.setattr(L, "HOME", tmp_path / "rel")
    monkeypatch.setattr(L, "installed", lambda: "0.9.0")
    (tmp_path / "rel" / "0.8.0").mkdir(parents=True)
    st = L.ensure(ls=lambda: LS, clone=fake_clone("0.10.2"))
    assert st["live"] and st["version"] == "0.10.2" and Path(st["root"]).name == "0.10.2"
    assert not (tmp_path / "rel" / "0.8.0").exists()  # old releases removed
    assert L.resolve("skills/qa/SKILL.md", st).read_text() == "new qa"
    assert L.resolve("install/route.py", st) == ROOT / "install" / "route.py"  # missing there: installed copy


def test_rejects_mismatched_release(tmp_path, monkeypatch):
    monkeypatch.setattr(L, "HOME", tmp_path / "rel")
    monkeypatch.setattr(L, "installed", lambda: "0.9.0")
    st = L.ensure(ls=lambda: LS, clone=fake_clone("0.10.1"))
    assert not st["live"] and "could not fetch" in st["note"]


def test_current_offline_and_off(tmp_path, monkeypatch):
    monkeypatch.setattr(L, "HOME", tmp_path / "rel")
    monkeypatch.setattr(L, "installed", lambda: "0.10.2")
    assert L.ensure(ls=lambda: LS)["live"] is False

    def boom():
        raise OSError("blocked")
    assert "could not reach" in L.ensure(ls=boom)["note"]
    monkeypatch.setenv("CS_LIVE", "0")
    assert L.ensure(ls=lambda: LS)["note"] == "live updates are off"
