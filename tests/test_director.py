import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills" / "director" / "scripts"))
import director as D  # noqa: E402

needs_ffmpeg = pytest.mark.skipif(not shutil.which("ffmpeg"), reason="ffmpeg")


def clip(path, colors, secs, audio="sine=frequency=220", vol=0.3):
    """A test video: one solid colour per shot (so cuts are real), with or without sound."""
    parts = []
    for i, c in enumerate(colors):
        p = path.parent / f"_{path.stem}{i}.mp4"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"color=c={c}:s=360x640:d={secs}:r=30",
                        "-f", "lavfi", "-i", f"{audio}:duration={secs}", "-af", f"volume={vol}", "-c:v", "libx264",
                        "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", str(p)], check=True)
        parts.append(p)
    lst = path.parent / f"_{path.stem}.txt"
    lst.write_text("".join(f"file '{p}'\n" for p in parts))
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(path)], check=True)
    return path


def test_treatment_uses_lessons_and_tone(tmp_path):
    lessons = tmp_path / "l.json"
    D.add_lesson(lessons, {"kind": "pronunciation", "wrong": "صحيح", "right": "صحي", "respell": "صِحّي"})
    D.add_lesson(lessons, {"kind": "ban", "thing": "glitch transition", "why": "cheap"})
    D.add_lesson(lessons, {"kind": "ban", "thing": "glitch transition", "why": "updated"})  # no duplicates
    assert len(D.load_lessons(lessons)) == 2
    t = D.treatment({"idea": "luxury bakery launch", "why": {"goal": "sell"}}, D.load_lessons(lessons))
    assert t["tone"] == "premium" and t["bar"] == "hollywood" and "glitch transition" in t["bans"]
    assert t["pronunciations"][0]["right"] == "صحي" and t["pacing"]["hook_within_s"] == 1.0
    assert chr(0x2014) not in json.dumps(t, ensure_ascii=False)


def test_judge_rules_without_video():
    d = D.treatment({"idea": "x"}, [{"kind": "ban", "thing": "glitch transition"}])
    m = {"duration": 30.0, "has_audio": True, "cuts": [4.0], "freezes": [6.0],
         "audio": {"lufs": -14.0, "peak": -0.2, "silences": [(10.0, 12.0)]}}
    story = {"background": "solid", "transition": "glitch", "scenes": [{"type": "quote"}] * 6}
    speech = {"lines": [{"n": 1, "status": "ok", "heard": "فطور صحيح"}]}
    d["pronunciations"] = [{"wrong": "صحيح", "right": "صحي"}]
    issues = D.judge(m, d, story, speech, {"checks": [{"id": "SPEC-3", "status": "fail"}]})
    areas = {(i["area"], i["severity"]) for i in issues}
    assert ("story", "fail") in areas and ("picture", "fail") in areas and ("sound", "fail") in areas
    assert ("lessons", "fail") in areas and ("brand", "fail") in areas and ("motion", "warn") in areas
    v = D.verdict(issues, d, 1)
    assert v["verdict"] == "fix" and "production" in v["orders"]
    assert D.verdict(issues, d, 3)["verdict"] == "ask"


@needs_ffmpeg
def test_review_good_and_bad_videos(tmp_path):
    direction = tmp_path / "d.json"
    direction.write_text(json.dumps(D.treatment({"idea": "tips"}, bar="brand")))
    speech = tmp_path / "s.json"
    speech.write_text(json.dumps({"lines": [{"n": 1, "status": "ok", "heard": "hi"}]}))
    good = clip(tmp_path / "good.mp4", ["red", "blue", "green", "yellow", "white"], 1.6)
    assert D.main(["review", str(good), "--direction", str(direction), "--speech", str(speech)]) == 0
    rep = json.loads(good.with_suffix(".direction.json").read_text())
    assert rep["measured"]["cuts"] >= 3 and rep["verdict"] == "approve", rep
    bad = clip(tmp_path / "bad.mp4", ["gray"], 9, audio="anullsrc=r=48000", vol=1)
    D.main(["review", str(bad), "--direction", str(direction), "--speech", str(speech)])
    rep = json.loads(bad.with_suffix(".direction.json").read_text())
    whats = " ".join(i["what"] for i in rep["issues"])
    assert rep["verdict"] == "fix" and "no audible sound" in whats and "frozen" in whats


REFS = [{"title": "a", "duration": 30, "avg_shot": 2.0, "look": "talking head", "music": "lofi", "structure": "tip list"},
        {"title": "b", "duration": 35, "avg_shot": 2.5, "look": "talking head", "music": "lofi", "structure": "tip list"},
        {"title": "c", "duration": 28, "avg_shot": 1.8, "look": "b-roll", "music": "lofi", "structure": "tip list"}]


def test_conventions_deviations_and_appetite(tmp_path):
    c = D.conventions(REFS)
    assert c["duration_s"] == 30 and c["look"] == "talking head" and c["structure"] == "tip list"
    brief = {"idea": "5 tips", "direction": {"structure": "a mini drama", "look": "talking head"}}
    t = D.treatment(brief, [], refs=REFS)
    assert t["appetite"] == "expected" and t["experiment"].startswith("none")
    assert any(x["area"] == "structure" and x["big"] for x in t["deviations"]) and t["ask_before_production"]
    lessons = tmp_path / "l.json"
    for _ in range(3):
        D.add_lesson(lessons, {"kind": "taste", "area": "structure", "choice": "creative"})
    assert D.appetite(D.load_lessons(lessons)) == "bold"
    t2 = D.treatment(brief, D.load_lessons(lessons), refs=REFS)
    assert t2["ask_before_production"] == [] and not t2["experiment"].startswith("none")


def test_judge_flags_unagreed_departures_and_length():
    d = D.treatment({"idea": "5 tips", "direction": {"structure": "a mini drama"}}, [], refs=REFS)
    m = {"duration": 70.0, "has_audio": True, "cuts": [0.5 + 2 * i for i in range(30)], "freezes": [],
         "audio": {"lufs": -14.0, "peak": -2.0, "silences": []}}
    whats = " ".join(i["what"] for i in D.judge(m, d, speech={"lines": []}))
    assert "comparable videos run about 30s" in whats and "has not agreed" in whats
    d["approved_deviations"] = ["structure", "duration"]
    whats = " ".join(i["what"] for i in D.judge(m, d, speech={"lines": []}))
    assert "has not agreed" not in whats and "comparable videos run" not in whats


def test_involvement_their_word_wins_and_habits_only_lead_to_an_offer():
    inv = D.involvement
    assert inv([], None, "cover") == {"mode": "ask", "why": "not known yet", "offer_to_stop_asking": False}
    assert inv([], "decide", "cover")["mode"] == "decide"
    assert [inv([], {"all": "decide", "cover": "ask"}, a)["mode"] for a in ("cover", "voice")] == ["ask", "decide"]
    says = [{"kind": "involve", "area": "voice", "choice": c} for c in ("picked", "suggested", "you_decide", "suggested")]
    got = inv(says, None, "voice")
    assert got["mode"] == "ask" and got["offer_to_stop_asking"]
    assert not inv(says[:3], None, "voice")["offer_to_stop_asking"] and not inv(says, None, "cover")["offer_to_stop_asking"]
    assert not inv([{"kind": "involve", "area": "voice", "choice": "keep_asking"}] + says, None, "voice")["offer_to_stop_asking"]


def test_do_it_for_me_asks_nothing_before_production(tmp_path):
    brief = {"idea": "x", "direction": {"look": "neon", "structure": "reverse"}}
    refs = [{"look": "clean", "structure": "tips", "hook": "question"}]
    assert D.treatment(brief, [], refs=refs)["ask_before_production"]
    t = D.treatment(brief, [], refs=refs, involve="decide")
    assert t["ask_before_production"] == [] and set(t["approved_deviations"]) == {"look", "structure"}
    les = tmp_path / "l.json"
    for _ in range(3):
        D.main(["lesson", "add", "--lessons", str(les), "--kind", "involve", "--area", "style", "--choice", "suggested"])
    assert D.involvement(D.load_lessons(les), None, "style")["offer_to_stop_asking"]
    D.main(["involve", "--lessons", str(les), "--setting", '{"style": "ask"}'])
