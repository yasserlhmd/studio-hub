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
