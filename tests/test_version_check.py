import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "install"))
import version_check as V  # noqa: E402


def test_statuses(tmp_path, monkeypatch):
    monkeypatch.setattr(V, "CACHE", tmp_path / "c.json")
    inst = V.installed()
    major, minor, patch = V.parse(inst)
    newer = f"{major}.{minor + 1}.0"
    r = V.check("ar", fetch=lambda: newer)
    assert r["status"] == "update" and newer in r["say"] and inst in r["say"] and "Check for updates" in r["say"]
    assert chr(0x2014) not in r["say"]
    (tmp_path / "c.json").unlink()
    assert V.check(fetch=lambda: inst)["status"] == "current"


def test_offline_and_cache(tmp_path, monkeypatch):
    monkeypatch.setattr(V, "CACHE", tmp_path / "c.json")

    def boom():
        raise OSError("blocked")
    r = V.check(fetch=boom)
    assert r["status"] == "unknown" and r["say"] == ""
    V.latest(fetch=lambda: "9.9.9", now=1000)
    assert V.latest(fetch=boom, now=1000 + 60) == "9.9.9"  # cached
    assert V.latest(fetch=boom, now=1000 + V.TTL + 1) is None  # stale cache, fetch fails
    assert json.loads((tmp_path / "c.json").read_text())["version"] == "9.9.9"


def test_parse_orders_versions():
    assert V.parse("0.10.0") > V.parse("0.9.9") and V.parse("v1.2.3") == (1, 2, 3)
