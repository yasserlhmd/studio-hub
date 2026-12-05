import json
import shutil
from pathlib import Path

import pytest
from PIL import Image, ImageDraw

import character as ch

needs_ffmpeg = pytest.mark.skipif(not shutil.which("ffmpeg"), reason="ffmpeg missing")


@pytest.fixture(autouse=True)
def store(tmp_path, monkeypatch):
    monkeypatch.setattr(ch, "STORE", tmp_path / "chars")


def portrait(path, sharp=True):
    im = Image.new("RGB", (720, 960), "#d9c7b0")
    d = ImageDraw.Draw(im)
    d.ellipse((220, 200, 500, 560), fill="#c99d7a")
    if sharp:
        for x in range(0, 720, 12):
            d.line((x, 800, x + 6, 960), fill="#123A2C", width=3)
    im.save(path)
    return path


def tone(path, secs=3.0):
    ch.ff("-f", "lavfi", "-i", f"sine=frequency=200:duration={secs}", "-ar", "16000", path)
    return path


def test_consent_required_and_validated():
    with pytest.raises(ch.NoConsent):
        ch.get_consent("noor")
    for rel, note in (("consented", ""), ("original", "")):
        with pytest.raises(ValueError):
            ch.set_consent("x", "X", rel, note)
    assert ch.set_consent("noor", "Noor", "self")["relation"] == "self"


def test_register_needs_consent(tmp_path):
    with pytest.raises(ch.NoConsent):
        ch.register("nobody", [portrait(tmp_path / "a.png")])


@needs_ffmpeg
def test_register_ranks_sharp_images_and_video_frames(tmp_path):
    ch.set_consent("noor", "Noor", "self")
    a = portrait(tmp_path / "sharp.png", True)
    b = portrait(tmp_path / "soft.png", False)
    vid = tmp_path / "clip.mp4"
    ch.ff("-loop", "1", "-i", a, "-t", "2", "-vf", "scale=720:960,format=yuv420p", "-c:v", "libx264", "-preset", "ultrafast", vid)
    res = ch.register("noor", [b, a, vid], describe="green scarf", per_video=2, keep=3)
    assert len(res["refs"]) == 3 and all(Path(p).exists() for p in res["refs"])
    assert ch.load("noor")["describe"] == "green scarf"
    assert ch.ref_path("noor", 99) == res["refs"][-1]


@needs_ffmpeg
def test_talk_falls_back_to_moving_still(tmp_path):
    ch.set_consent("noor", "Noor", "self")
    ch.register("noor", [portrait(tmp_path / "p.png")], keep=1)
    audio = tone(tmp_path / "line.wav", 2.5)

    def down(*a, **k):
        raise ch.Unavailable("quota")
    res = ch.talk("noor", audio, tmp_path / "talk.mp4", size="540x960", routes=(down, ch.talk_still))
    assert res["route"] == "still-motion" and res["lip_synced"] is False and res["notes"] == ["quota"]
    assert ch.duration(res["out"]) == pytest.approx(2.5, abs=0.4)
    rec = json.loads(Path(res["out"] + ".ai.json").read_text())
    assert rec["ai_generated"] and rec["consent"]["relation"] == "self" and rec["lip_synced"] is False


@needs_ffmpeg
def test_split_audio_parts(tmp_path):
    parts = ch.split_audio(tone(tmp_path / "long.wav", 17), 8.0, tmp_path / "parts")
    assert len(parts) == 3 and ch.duration(parts[-1]) == pytest.approx(1.0, abs=0.2)


@needs_ffmpeg
def test_image_with_fake_space(tmp_path, monkeypatch):
    ch.set_consent("noor", "Noor", "self")
    ch.register("noor", [portrait(tmp_path / "p.png")], keep=1)
    made = portrait(tmp_path / "made.png")

    class Fake:
        def predict(self, img, prompt, *a, **k):
            assert "same person" in prompt and "cafe" in prompt
            json.loads(img)  # a JSON list of base64 images, as the MCP-ready Spaces expect
            import base64
            return {"image": "data:image/png;base64," + base64.b64encode(made.read_bytes()).decode(), "seed": 7}
    out = ch.image("noor", "in a cafe", tmp_path / "out", _client=Fake())
    assert Path(out).exists() and json.loads(Path(out + ".ai.json").read_text())["route"] == "klein-edit"


@needs_ffmpeg
def test_talk_leaptalk_parts_joined_with_fake_space(tmp_path):
    ch.set_consent("noor", "Noor", "self")
    ch.register("noor", [portrait(tmp_path / "p.png")], keep=1)
    audio = tone(tmp_path / "line.wav", 12)
    calls = []

    class Fake:
        def predict(self, img, aud, *a, **k):
            calls.append(aud)
            v = tmp_path / f"fake{len(calls)}.mp4"
            ch.ff("-f", "lavfi", "-i", "color=c=gray:s=512x512:d=8", "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", v)
            return (str(v), "ok")
    out = tmp_path / "t.mp4"
    assert ch.talk_leaptalk(ch.ref_path("noor"), audio, out, _client=Fake()) == "leaptalk"
    assert len(calls) == 2 and ch.duration(out) == pytest.approx(12, abs=0.6)
