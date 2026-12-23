import json
import shutil
from pathlib import Path

import pytest

import voicelab as vl

FIX = Path(__file__).parent / "fixtures"
needs_ffmpeg = pytest.mark.skipif(not shutil.which("ffmpeg"), reason="ffmpeg missing")


@pytest.fixture(autouse=True)
def store(tmp_path, monkeypatch):
    monkeypatch.setattr(vl, "STORE", tmp_path / "voices")
    return tmp_path


def tone(path, secs=12, freq=220):
    vl.ff("-f", "lavfi", "-i", f"sine=frequency={freq}:duration={secs}", "-af", "volume=0.3", "-ar", "24000", path)
    return path


def test_consent_rules():
    with pytest.raises(vl.NoConsent):
        vl.get_consent("noor")
    with pytest.raises(ValueError):
        vl.set_consent("noor", "Friend", "consented", "")
    rec = vl.set_consent("noor", "Noor", "self")
    assert vl.get_consent("noor")["relation"] == "self" and rec["uses"]


def test_say_refuses_without_consent(tmp_path):
    with pytest.raises(vl.NoConsent):
        vl.say("مرحبا", tmp_path / "v.wav", tmp_path / "o.wav", "nobody", routes=())


def test_notes_and_respell():
    vl.edit_notes("noor", add=["قال=گال", "كذا=چذي", "عشان كذا=علشان چذي"])
    t = vl.respell("قال لي: كذا أحسن، عشان كذا!", vl.load_notes("noor"))
    assert "گال" in t and "علشان چذي" in t and t.endswith("!")
    vl.edit_notes("noor", remove=["قال"])
    assert "قال" not in vl.load_notes("noor")
    with pytest.raises(ValueError):
        vl.edit_notes("noor", add=["no-equals"])


def test_split_lines_respects_limit():
    text = ("جملة قصيرة. " * 40) + ("كلمة " * 120)
    parts = vl.split_lines(text, 280)
    assert all(len(p) <= 280 for p in parts) and "".join(parts).count("جملة") == 40


def test_merge_notes_skips_same_words():
    notes = vl.merge_notes({}, [{"script": "الكتابة", "heard": "الكتابه"}, {"script": "علوم", "heard": "تلومي"}])
    assert notes == {"علوم": "تلومي"}


@needs_ffmpeg
def test_clean_says_when_only_the_light_filter_ran(tmp_path, monkeypatch):
    def gone(*a):
        raise vl.narrators.Unavailable("no model")
    monkeypatch.setattr(vl.narrators, "denoise", gone)
    out = vl.clean(tone(tmp_path / "take.wav"), tmp_path / "clean.wav")
    rec = json.loads(Path(str(out) + ".ai.json").read_text())
    assert rec["route"] == "clean-basic" and "light filter only" in rec["cleanup"]["note"]


@needs_ffmpeg
def test_clean_and_splice(tmp_path):
    src = tone(tmp_path / "take.wav")
    out = vl.clean(src, tmp_path / "clean.wav")
    assert vl.duration(out) == pytest.approx(12, abs=0.3)
    rec = json.loads(Path(str(out) + ".ai.json").read_text())
    assert rec["ai_generated"] is False and rec["route"] in ("clean", "clean-basic")
    patch = tone(tmp_path / "patch.wav", 1.5, 440)
    fixed = vl.splice(out, "3.0-4.0", patch, tmp_path / "fixed.wav")
    assert vl.duration(fixed) == pytest.approx(12.5, abs=0.3)


@needs_ffmpeg
def test_learn_from_real_arabic_words_picks_sample_and_suggestions(tmp_path):
    words = json.loads((FIX / "real_ar_words.json").read_text())
    src = tone(tmp_path / "take.wav", 19)
    script = tmp_path / "script.txt"
    script.write_text("مرحبا اسمي ديفيد سامر عرنوق عمري ٢٢ سنة خلقت بولاية نيويورك وهلأ ساكن بتكساس من عمري ٦ سنين "
                      "درست علوم الكمبيوتر بجامعة UT Dallas واتخرجت ب٢٠١٦ وبعد ما تخرجت توظفت بشركة هندسة الكمبيوتر")
    res = vl.learn(src, script, "test", _words=words, out_dir=tmp_path / "out")
    assert res["coverage"] >= 0.95
    assert 10 <= res["sample_span"]["end"] - res["sample_span"]["start"] <= 21
    assert Path(res["sample"]).exists() and res["suggested_notes"]
    assert res["notes_confirmed"] == 0  # suggestions are never applied without a yes


@needs_ffmpeg
def test_say_and_convert_with_fake_routes(tmp_path):
    vl.set_consent("noor", "Noor", "self")
    voice = tone(tmp_path / "voice.wav")
    seen = []

    def fake_say(text, v, lang, out):
        seen.append(text)
        tone(out, 1.0, 300)
        return "fake"
    res = vl.say("قال كذا. " * 50, voice, tmp_path / "say.wav", "noor", routes=(fake_say,))
    assert res["lines"] == len(seen) >= 2 and Path(res["out"]).exists()
    rec = json.loads(Path(res["out"] + ".ai.json").read_text())
    assert rec["ai_generated"] and rec["consent"]["relation"] == "self"

    def down(*a):
        raise vl.Unavailable("quota")

    def fake_vc(s, t, out):
        tone(out, 2, 330)
        return "seed-vc"
    with pytest.raises(vl.Unavailable):
        vl.convert(voice, voice, tmp_path / "x.wav", routes=(down,))
    r = vl.convert(voice, voice, tmp_path / "vc.wav", "noor", routes=(down, fake_vc))
    assert r["route"] == "seed-vc"


def test_pick_audio_skips_stream_playlist(tmp_path):
    pl = tmp_path / "playlist.m3u8"; pl.write_text("#EXTM3U")
    wav = tmp_path / "audio.wav"; wav.write_bytes(b"RIFF" + b"0" * 2000)
    assert vl._pick_audio((str(pl), str(wav))) == str(wav)
    with pytest.raises(vl.Unavailable):
        vl._pick_audio((str(pl),))


def test_local_voice_model_refuses_small_machines(tmp_path, monkeypatch):
    monkeypatch.delenv("CS_ALLOW_SLOW", raising=False)
    monkeypatch.setattr(vl, "MIN_RAM_GB", 10_000)
    with pytest.raises(vl.Unavailable, match="memory"):
        vl.say_local("مرحبا", tmp_path / "v.wav", "ar", tmp_path / "o.wav")
    with pytest.raises(vl.Unavailable, match="memory"):
        vl.convert_chatterbox_local(tmp_path / "s.wav", tmp_path / "t.wav", tmp_path / "o.wav")
    monkeypatch.setenv("CS_ALLOW_SLOW", "1")
    assert vl.enough_memory()
