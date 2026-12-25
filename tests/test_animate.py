"""Animate: storyboard JSON to video made from code (kinetic text, counters, charts, drawings)."""
import json
import subprocess

import pytest
from PIL import Image, ImageChops

import animate as an
from conftest import needs_ffmpeg

pytest.importorskip("playwright")

ALL = {"size": "540x960", "fps": 12, "background": "drift", "transition": "slide",
       "scenes": [{"type": k, "seconds": 1.2, "text": "Hello motion", "to": 42, "items": [{"label": "A", "value": 3}, {"label": "B", "value": 5}],
                   "name": "Brand", "before": "x", "after": "y", "band": "NEW", "button": "Go", "highlight": "motion",
                   "tiles": [{"value": "9", "label": "A"}], "points": [{"label": "A", "x": 10, "y": 10}, {"label": "B", "x": 90, "y": 80}]} for k in an.SCENES if k not in ("presenter", "dialogue")]}


def test_every_scene_type_builds_and_escapes():
    st = json.loads(json.dumps(ALL))
    st["scenes"][0]["text"] = "<img src=x onerror=alert(1)> safe \u2014 text"
    page, dur, (w, h) = an.build(st)
    assert (w, h) == (540, 960) and abs(dur - 1.2 * (len(an.SCENES) - 2)) < 0.01
    assert "<img src=x" not in page and "&lt;img" in page and "\u2014" not in page
    assert page.count('class="sc"') == len(an.SCENES) - 2


def test_arabic_scramble_falls_back_and_sets_rtl():
    page, _, _ = an.build({"scenes": [{"type": "scramble", "text": "هلا والله"}]})
    assert 'class="scr"' not in page and 'dir="rtl"' in page and "mask" in page


def test_bad_values_are_ignored():
    page, _, _ = an.build({"theme": {"bg": "red;}</style><script>", "accent": "#zzz"}, "background": "lava", "transition": "x",
                           "scenes": [{"type": "kinetic", "text": "hi"}]})
    assert "<script>alert" not in page and "#123A2C" in page and "#EDB44A" in page


def test_timings_set_scene_lengths():
    _, dur, _ = an.build({"scenes": [{"type": "kinetic", "text": "a"}, {"type": "kinetic", "text": "b"}]},
                         timings=[{"start": 0, "end": 2.0}, {"start": 2.0, "end": 5.0}])
    assert abs(dur - (2.3 + 3.3)) < 0.01


def test_unknown_scene_stops():
    with pytest.raises(SystemExit):
        an.build({"scenes": [{"type": "nope"}]})


def test_still_shows_counter_progress(tmp_path):
    st = {"size": "540x960", "background": "solid", "transition": "none", "theme": {"bg": "#ffffff", "accent": "#b4501a"},
          "scenes": [{"type": "counter", "seconds": 4, "from": 0, "to": 100}]}
    a, b = tmp_path / "a.png", tmp_path / "b.png"
    an.render(st, a, still=0.4)
    an.render(st, b, still=3.5)
    diff = ImageChops.difference(Image.open(a).convert("RGB"), Image.open(b).convert("RGB")).getbbox()
    assert diff is not None


@needs_ffmpeg
def test_video_renders_moves_and_has_audio_track(tmp_path):
    st = {"size": "360x640", "fps": 10, "scenes": [{"type": "kinetic", "seconds": 1.5, "text": "One two three", "style": "stamp"},
                                                    {"type": "bars", "seconds": 1.5, "items": [{"label": "A", "value": 1}, {"label": "B", "value": 2}]}]}
    out = tmp_path / "v.mp4"
    res = an.render(st, out, html_out=tmp_path / "v.html")
    assert res["frames"] == 30 and out.stat().st_size > 5000 and (tmp_path / "v.html").exists()
    probe = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type", "-of", "csv=p=0", str(out)], capture_output=True, text=True).stdout
    assert "video" in probe and "audio" in probe
    f = []
    for t in (0.3, 2.4):
        p = tmp_path / f"f{t}.png"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(t), "-i", str(out), "-frames:v", "1", str(p)], check=True)
        f.append(Image.open(p).convert("RGB"))
    assert ImageChops.difference(*f).getbbox() is not None


def test_cli_lists_scenes(capsys):
    an.main(["scenes"])
    out = json.loads(capsys.readouterr().out)
    assert set(out["scenes"]) == set(an.SCENES) and "drift" in out["backgrounds"]


def _tone(path, secs=1.0, sr=16000):
    import math
    import struct
    import wave
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(b"".join(struct.pack("<h", int(12000 * math.sin(2 * math.pi * 220 * i / sr) * (0.5 + 0.5 * math.sin(2 * math.pi * 3 * i / sr)))) for i in range(int(secs * sr))))
    return str(path)


def test_dialogue_builds_lipsync_timeline(tmp_path):
    a, b = _tone(tmp_path / "a.wav", 1.0), _tone(tmp_path / "b.wav", 0.6)
    st = {"size": "540x960", "fps": 12, "cast": {"x": {"name": "<b>X</b>", "style": "anime", "hair_style": "hijab"}, "y": {"name": "Y", "hair_style": "ghutra", "beard": True}},
          "scenes": [{"type": "dialogue", "lines": [{"speaker": "x", "text": "hi", "audio": a}, {"speaker": "y", "text": "هلا", "audio": b}]}]}
    page, dur, _ = an.build(st)
    assert dur > 1.6 + 0.35 and len(an.build.audio_items) == 2
    assert 'class="chr"' in page and "&lt;b&gt;X" in page and "<b>X</b>" not in page
    assert '"c0_0"' in page and '"c0_1"' in page and 'dir="rtl"' in page


def test_presenter_still_moves_mouth(tmp_path):
    a = _tone(tmp_path / "a.wav", 1.5)
    st = {"size": "360x640", "fps": 12, "background": "solid", "transition": "none", "cast": {"h": {"name": "H"}},
          "scenes": [{"type": "presenter", "speaker": "h", "text": "hello", "audio": a}]}
    p1, p2 = tmp_path / "1.png", tmp_path / "2.png"
    an.render(st, p1, still=0.2)
    an.render(st, p2, still=1.1)
    assert ImageChops.difference(Image.open(p1).convert("RGB"), Image.open(p2).convert("RGB")).getbbox() is not None


@needs_ffmpeg
def test_presenter_video_has_voice_track(tmp_path):
    a = _tone(tmp_path / "a.wav", 1.0)
    st = {"size": "360x640", "fps": 8, "cast": {"h": {"name": "H"}}, "scenes": [{"type": "presenter", "speaker": "h", "text": "hi", "audio": a}]}
    res = an.render(st, tmp_path / "p.mp4")
    assert res["audio"] == "voices"


def test_piper_voice_falls_back_to_github_mirror(tmp_path, monkeypatch):
    import io
    import tarfile
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills" / "voiceover" / "scripts"))
    import voiceover as vo
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:bz2") as tf:
        for name, data in (("vits-piper-ar_JO-kareem-medium/ar_JO-kareem-medium.onnx", b"onnx"), ("vits-piper-ar_JO-kareem-medium/ar_JO-kareem-medium.onnx.json", b"{}")):
            ti = tarfile.TarInfo(name)
            ti.size = len(data)
            tf.addfile(ti, io.BytesIO(data))
    seen = []

    def fake(url, timeout=0):
        seen.append(url)
        if "huggingface" in url:
            raise OSError("blocked")
        return io.BytesIO(buf.getvalue())
    monkeypatch.setattr(vo, "VOICES_DIR", tmp_path)
    monkeypatch.setattr(vo.urllib.request, "urlopen", fake)
    onnx = vo.ensure_voice("ar_JO-kareem-medium")
    assert onnx.read_bytes() == b"onnx" and any("github.com/k2-fsa" in u for u in seen)


def test_scene_view_dialogue_has_camera_and_facing_characters(tmp_path):
    a, b = _tone(tmp_path / "a.wav", 0.8), _tone(tmp_path / "b.wav", 0.8)
    st = {"size": "540x960", "fps": 12, "cast": {"x": {"name": "X", "style": "anime", "hair_style": "hijab"}, "y": {"name": "Y", "style": "anime", "hair_style": "ghutra", "beard": True}},
          "scenes": [{"type": "dialogue", "view": "scene", "setting": "diwaniya", "lines": [
              {"speaker": "x", "text": "<script>1</script>hi", "audio": a, "fx": "sparkle"}, {"speaker": "y", "text": "yo", "audio": b, "fx": "nope"}]}]}
    page, dur, _ = an.build(st)
    assert 'class="cam"' in page and 'id="w0"' in page and "actR" in page and "chr side" in page
    assert '"keys"' in page and "<script>1</script>" not in page and page.count('class="fxw') == 1
    p1, p2 = tmp_path / "1.png", tmp_path / "2.png"
    an.render(st, p1, still=0.3)
    an.render(st, p2, still=1.5)
    assert ImageChops.difference(Image.open(p1).convert("RGB"), Image.open(p2).convert("RGB")).getbbox() is not None
