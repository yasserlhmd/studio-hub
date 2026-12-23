import hashlib
import io
import json
import shutil
import sys
import tarfile
import types

import narrators as nr
import pytest
import voiceover as vo
from conftest import needs_ffmpeg

espeak = pytest.mark.skipif(not (shutil.which("espeak-ng") or shutil.which("espeak")), reason="espeak-ng not installed")


def test_mix_args_without_music():
    assert vo.audio_mix_args(None, 1, 2) == ["-map", "1:a"]


def test_mix_args_with_music_ducks():
    a = vo.audio_mix_args("bed.mp3", 1, 2)
    assert "sidechaincompress" in a[1] and a[-1] == "[a]"


@needs_ffmpeg
@espeak
def test_say_timings_and_words(tmp_path):
    meta = vo.say(["مرحبا بكم", "هذا اختبار"], "ar_JO-kareem-medium", tmp_path / "vo.wav", engine="espeak")
    assert meta["draft_voice"] is True and len(meta["lines"]) == 2
    l1, l2 = meta["lines"]
    assert l1["start"] == 0 and l2["start"] >= l1["end"]
    words = json.loads((tmp_path / "vo.words.json").read_text())["segments"][0]["words"]
    assert len(words) == 4 and words[-1]["end"] <= meta["duration"]


class FakeSherpa(types.ModuleType):
    """Stands in for sherpa-onnx: records what each narrator was asked to read."""
    def __init__(self):
        super().__init__("sherpa_onnx")
        self.read, self.fail_on = [], None
        for n in ("OfflineTtsConfig", "OfflineTtsModelConfig", "OfflineTtsSupertonicModelConfig", "OfflineSpeechDenoiserConfig",
                  "OfflineSpeechDenoiserModelConfig", "OfflineSpeechDenoiserDpdfNetModelConfig"):
            setattr(self, n, lambda **k: types.SimpleNamespace(**k))
        self.GenerationConfig = lambda: types.SimpleNamespace(extra={})
        fake = self

        class Tts:
            def __init__(self, cfg):
                pass

            def generate(self, text, g):
                import numpy as np
                if fake.fail_on and fake.fail_on in text:
                    raise RuntimeError("engine stopped")
                fake.read.append((g.sid, g.extra["lang"], text))
                return types.SimpleNamespace(samples=0.3 * np.sin(np.arange(22050) * 0.05), sample_rate=22050)

        class Denoiser:
            def __init__(self, cfg):
                pass

            def run(self, x, rate):
                return types.SimpleNamespace(samples=[v if abs(v) > 0.2 else v * 0.05 for v in x], sample_rate=rate)
        self.OfflineTts, self.OfflineSpeechDenoiser = Tts, Denoiser


@pytest.fixture
def sherpa(monkeypatch, tmp_path):
    fake = FakeSherpa()
    monkeypatch.setitem(sys.modules, "sherpa_onnx", fake)
    monkeypatch.setattr(nr, "ensure", lambda kind: tmp_path)
    nr._ENGINE.clear()
    yield fake
    nr._ENGINE.clear()


@needs_ffmpeg
def test_narrator_reads_respelled_letters_and_captions_keep_the_script(sherpa, tmp_path):
    meta = vo.say([{"text": "باچر نفتح", "say": "باچِر نِفْتَح"}, "تعالوا"], "woman", tmp_path / "vo.wav")
    assert meta["engine"] == "narrator" and meta["voice"] == "woman" and meta["draft_voice"] is False
    assert sherpa.read[0] == (nr.NARRATORS["woman"][0], "ar", "باčِر نِفْتَح")
    words = json.loads((tmp_path / "vo.words.json").read_text())
    assert words["language"] == "ar" and words["segments"][0]["words"][0]["word"] == "باچر"
    rec = json.loads((tmp_path / "vo.wav.ai.json").read_text())
    assert rec["ai_generated"] is True and rec["commercial_ok"] is True and rec["file"] == "vo.wav"


def test_the_voice_gets_letters_it_can_say():
    assert nr.spoken("گَهْوَة وڤِيديو") == "gَهْوَة وvِيديو"
    assert nr.spoken("مِن السَّاعَة، وِالدُّونات والقَهْوَة") == "مِن الساعَة، وِالدونات والقَهْوَة"
    assert nr.spoken("ألسِنَة") == "ألسِنَة" and nr.spoken("sale") == "sale"


def test_arabic_without_its_vowels_is_refused_before_any_voice(sherpa, tmp_path, monkeypatch, capsys):
    assert nr.check_text("Come and try it, 5 KD") == [] and nr.check_text(nr.SAMPLE["ar"]) == []
    assert len(nr.check_text("الساعة 5 AI")) == 3
    assert nr.check_text("تَعالَوا ذُوگُوا الدونات اليوم") == [] and nr.check_text("تعالوا ذوقوا الدونات")
    f = tmp_path / "lines.json"
    f.write_text(json.dumps([{"text": "ذوقوا الكيكة", "say": "ذُوقُوا الكِيكَة"}, "تعالوا باچر"], ensure_ascii=False), encoding="utf-8")
    monkeypatch.setattr(sys, "argv", ["voiceover.py", "say", "--lines", str(f), "--out", str(tmp_path / "vo.wav")])
    assert vo.main() == 2 and not sherpa.read
    out = json.loads(capsys.readouterr().out)
    assert [x["line"] for x in out["lines"]] == [2] and "تعالوا" in out["lines"][0]["fix"][0]
    with pytest.raises(ValueError):
        nr.preview(tmp_path / "p", "تعالوا باچر")


@needs_ffmpeg
@espeak
def test_one_voice_for_the_whole_narration_when_the_narrator_stops(sherpa, tmp_path, monkeypatch):
    sherpa.fail_on = "two"
    monkeypatch.setattr(vo, "synth_piper", lambda *a: (_ for _ in ()).throw(RuntimeError("no piper")))
    made = []
    real = vo.synth_espeak
    monkeypatch.setattr(vo, "synth_espeak", lambda t, *a: (made.append(t), real(t, *a)))
    meta = vo.say(["one", "two"], "man", tmp_path / "vo.wav")
    assert meta["draft_voice"] is True and made == ["one", "two"]
    assert json.loads((tmp_path / "vo.wav.ai.json").read_text())["commercial_ok"] is False


def test_fallback_voice_is_marked_as_not_for_selling_posts():
    assert vo.RECORDS["piper"]["commercial_ok"] is False and vo.RECORDS["narrator"]["commercial_ok"] is True
    assert nr.DEFAULT in nr.NARRATORS


def test_model_download_is_checked_and_stays_in_its_folder(tmp_path, monkeypatch):
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:bz2") as tf:
        for name in ("pack/voice.bin", "../../outside.txt"):
            ti = tarfile.TarInfo(name)
            ti.size = 1
            tf.addfile(ti, io.BytesIO(b"x"))
    data = buf.getvalue()
    monkeypatch.setattr(nr, "CACHE", tmp_path / "models")
    monkeypatch.setattr(nr.urllib.request, "urlopen", lambda url, timeout=0: io.BytesIO(data))
    monkeypatch.setitem(nr.MODELS, "tts", ("https://x/a.tar.bz2", "0" * 64))
    with pytest.raises(nr.Unavailable):
        nr.ensure("tts")
    assert not nr.installed() and not list((tmp_path / "models").glob("*.part"))
    monkeypatch.setitem(nr.MODELS, "tts", ("https://x/a.tar.bz2", hashlib.sha256(data).hexdigest()))
    folder = nr.ensure("tts")
    assert (folder / "voice.bin").exists() and not (tmp_path / "outside.txt").exists() and not (tmp_path.parent / "outside.txt").exists()


def _take(path, noise):
    import numpy as np
    n = 48000 * 2
    t = np.arange(n)
    x = 0.5 * np.sin(t * 0.03) * ((t // 12000) % 2) + noise * np.random.default_rng(1).normal(size=n)
    nr._write_wav(path, x, 48000)
    return path


@needs_ffmpeg
def test_denoise_lifts_the_voice_and_leaves_a_clean_take_alone(sherpa, tmp_path):
    res = nr.denoise(_take(tmp_path / "n.wav", 0.05), tmp_path / "o.wav")
    before, after = res["voice_over_background_db"]
    assert res["changed"] is True and after > before + 10
    clean = nr.denoise(_take(tmp_path / "c.wav", 0.0), tmp_path / "c2.wav")
    assert clean["changed"] is False
    loud = nr.denoise(_take(tmp_path / "l.wav", 0.15), tmp_path / "l2.wav")
    assert "caption from the original" in loud["advice"]
