import re
from types import SimpleNamespace

import captions as c
from conftest import make_video, needs_ffmpeg, words_doc

W = [("كل", 0, .4), ("يوم", .4, .8), ("تقرأ", .8, 1.2), ("الملصق؟", 1.2, 1.8), ("جربت", 2.0, 2.4),
     ("Black", 2.4, 2.8), ("Friday", 2.8, 3.2), ("؟", 3.2, 3.3)]


def test_merge_punct_attaches_lone_marks():
    m = c.merge_punct(c.all_words(words_doc(W)))
    assert [w["word"] for w in m][-1] == "Friday؟" and len(m) == len(W) - 1


def test_chunk_breaks_at_sentence_end_and_keeps_order():
    lines = c.chunk(c.all_words(words_doc(W)), max_words=4, max_chars=30)
    texts = [" ".join(w["word"] for w in ln) for ln in lines]
    assert texts[0] == "كل يوم تقرأ الملصق؟"
    assert texts[1] == "جربت Black Friday؟"


def test_chunk_respects_pause():
    doc = words_doc([("a", 0, .3), ("b", .3, .6), ("c", 2.0, 2.3), ("d", 2.3, 2.6)])
    assert len(c.chunk(c.all_words(doc), max_words=6, max_gap=0.6)) == 2


def test_srt_timestamps():
    assert c.ts_srt(3661.234) == "01:01:01,234"
    srt = c.to_srt(words_doc(W))
    assert srt.startswith("1\n00:00:00,000 --> ")


def test_ass_color_is_bgr():
    assert c.ass_color("#E8A33D") == "&H003DA3E8"
    assert c.ass_color("#fff") == "&H00FFFFFF"


def test_rtl_visual_order_keeps_english_runs():
    raw = ["جربت", "Black", "Friday", "اليوم"]
    out = c.visual_units(raw, raw)
    units = [u.strip(c.LRM + " ") for u in out.split(" " + c.LRM)]
    assert units == ["اليوم", "Black Friday", "جربت"]


def test_ass_escape_blocks_override_injection():
    assert "{" not in c.ass_escape("hi {\\b1}")


def test_karaoke_events_one_per_word():
    ass = c.to_ass(words_doc(W[:4]), style="karaoke", font="X")
    assert len(re.findall(r"^Dialogue:", ass, re.M)) == 4
    assert ass.count("\\c&H") == 4


def test_apply_fixes_whole_word():
    d = words_doc([("مرحبا", 0, .5), ("كلود", .5, 1)])
    assert c.apply_fixes(d, ["كلود=Claude"]) == 1
    assert c.all_words(d)[1]["word"] == "Claude"


def test_transcribe_with_fake_model():
    class FakeModel:
        def __init__(self, *a, **k):
            pass

        def transcribe(self, path, **kw):
            assert kw["word_timestamps"] is True
            w = [SimpleNamespace(start=0.0, end=0.5, word=" مرحبا", probability=0.95),
                 SimpleNamespace(start=0.5, end=1.0, word=" بكم", probability=0.3)]
            return iter([SimpleNamespace(start=0.0, end=1.0, text=" مرحبا بكم", words=w)]), SimpleNamespace(language="ar", duration=1.0)

    d = c.transcribe("x.mp4", "ar", "tiny", _model_cls=FakeModel)
    assert d["language"] == "ar" and [w["word"] for w in c.all_words(d)] == ["مرحبا", "بكم"]
    assert [w["word"] for w in c.low_confidence(d)] == ["بكم"]


@needs_ffmpeg
def test_load_audio_decodes_with_ffmpeg(tmp_path):
    v = make_video(tmp_path / "v.mp4", dur=2)
    a = c.load_audio(v)
    assert getattr(a, "dtype", None) is not None and str(a.dtype) == "float32" and 30000 < len(a) < 34000  # 2 s at 16 kHz
    assert c.load_audio(tmp_path / "missing.mp4") == str(tmp_path / "missing.mp4")


@needs_ffmpeg
def test_burn_end_to_end(tmp_path):
    v = make_video(tmp_path / "v.mp4", dur=2)
    ass = tmp_path / "s.ass"
    ass.write_text(c.to_ass(words_doc(W[:4]), 1080, 1920, "bold", "DejaVu Sans"))
    out = c.burn(v, ass, tmp_path / "o.mp4")
    assert out.exists() and out.stat().st_size > 1000


def test_script_guided_spelling_on_real_levantine_speech():
    """Real faster-whisper output (small model) on a CC BY-SA Levantine Arabic recording, fixed by the script."""
    import json
    from pathlib import Path
    captions = c
    d = json.loads((Path(__file__).parent / "fixtures" / "real_ar_words.json").read_text())
    script = ("مرحبا اسمي ديفيد سامر عرنوق عمري ٢٢ سنة خلقت بولاية نيويورك وهلأ ساكن بتكساس من عمري ٦ سنين "
              "درست علوم الكمبيوتر بجامعة UT Dallas واتخرجت ب٢٠١٦ وبعد ما تخرجت توظفت بشركة هندسة الكمبيوتر")
    rep = captions.align_to_script(d, script)
    text = " ".join(w["word"].strip() for w in captions.all_words(d))
    for good in ("عمري", "نيويورك", "بتكساس", "علوم", "بجامعة", "توظفت", "هندسة"):
        assert good in text
    for bad in ("عمره", "تلومي", "توزضت", "حندسة"):
        assert bad not in text
    assert rep["coverage"] >= 0.95 and not rep["not_said"]
    ts = [w["start"] for w in captions.all_words(d)]
    assert ts == sorted(ts) and captions.all_words(d)[-1]["end"] <= 18.05
    assert any(h["script"] == "علوم" and h["heard"] == "تلومي" for h in rep["heard_as"])
