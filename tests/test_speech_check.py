import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills" / "captions" / "scripts"))
import speech_check as S  # noqa: E402


def words(text, t0=0.0):
    ws = [{"start": t0 + i * 0.4, "end": t0 + i * 0.4 + 0.3, "word": " " + w, "p": 0.9} for i, w in enumerate(text.split())]
    return {"segments": [{"start": t0, "end": t0 + len(ws) * 0.4, "text": text, "words": ws}]}


def test_compare_statuses():
    assert S.compare("هلا والله بالربع", "هلا والله بالربع")[0] == "ok"
    assert S.compare("إن شاء الله", "ان شاء الله")[0] == "ok"  # letter variants are not errors
    st, iss = S.compare("نبي نسوي فطور صحي", "نبي نسوي فطور صحيح")
    assert st == "listen" and iss[0]["kind"] == "spelling"
    st, iss = S.compare("نبي نسوي فطور صحي", "نبي نشتري غدا صحي")
    assert st == "mismatch" and any(i["kind"] == "wrong_word" for i in iss)
    st, iss = S.compare("the best plant based breakfast", "the best breakfast")
    assert st == "mismatch" and iss[0]["kind"] == "missing"
    assert S.compare("hello there", "um hello there")[0] == "ok"


def test_check_script_per_sentence():
    script = "Today we cook lentils. They are cheap and filling. Try it tonight."
    data = words("today we cook lentils they are sheep and filling try it tonight")
    lines = S.check_script(data, script)
    assert [ln["status"] for ln in lines] == ["ok", "mismatch", "ok"]
    assert lines[1]["issues"][0]["script"] == "cheap" and lines[1]["issues"][0]["heard"] == "sheep"
    assert "start" in lines[1]


def test_check_files_report_and_accept(tmp_path):
    items = [{"text": "one two three", "audio": "a.wav"}, {"text": "four five", "audio": "b.wav"}]
    heard = {"a.wav": "one two three", "b.wav": "for five"}
    lines = S.check_files(items, lambda p: words(heard[Path(p).name]))
    rep = {"lines": lines, "summary": S.summarize(lines)}
    assert rep["summary"]["status"] in ("listen", "needs_fix")
    lines[1]["status"] = "mismatch"
    rep["summary"] = S.summarize(lines)
    assert rep["summary"]["status"] == "needs_fix"
    f = tmp_path / "v.speech.json"
    f.write_text(json.dumps(rep), encoding="utf-8")
    assert S.main(["accept", str(f), "--lines", "2"]) == 0
    assert json.loads(f.read_text())["summary"]["status"] == "ok"
    assert "FIX" not in S.show(json.loads(f.read_text()))


def test_check_timed_cuts_each_line(tmp_path, monkeypatch):
    cuts = []
    monkeypatch.setattr(S, "cut", lambda m, a, b, out: cuts.append((a, b)) or out)
    t = {"lines": [{"n": 1, "text": "hi there", "start": 0.0, "end": 1.0}, {"n": 2, "text": "good bye", "start": 1.3, "end": 2.2}]}
    seq = iter(["hi there", "good pie"])
    lines = S.check_timed("v.wav", t, lambda p: words(next(seq)))
    assert cuts == [(0.0, 1.0), (1.3, 2.2)] and lines[0]["status"] == "ok" and lines[1]["status"] != "ok"


def test_report_path():
    assert S.report_path("work/voice.wav").name == "voice.speech.json"
