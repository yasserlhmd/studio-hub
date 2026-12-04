import clip
from conftest import make_video, needs_ffmpeg, words_doc

WS = words_doc([("one", 1.0, 1.4), ("two", 1.4, 1.8), ("three", 1.8, 2.3), ("four", 5.0, 5.5)])["segments"][0]["words"]


def test_snap_to_word_boundaries():
    s, e, ws = clip.snap(1.2, 2.0, WS, min_len=0)
    assert [w["word"] for w in ws] == ["one", "two", "three"]
    assert s == round(1.0 - 0.15, 3) and e == round(2.3 + 0.25, 3)


def test_snap_caps_length():
    s, e, ws = clip.snap(0, 10, WS, min_len=0, max_len=2)
    assert e - s <= 2.5


def test_shift_words_offsets():
    d = clip.shift_words(WS[:2], 1.0)
    assert d["segments"][0]["words"][0]["start"] == 0.0


def test_reframe_filters():
    assert "crop=606:1080" in clip.reframe_filter("center", 1920, 1080)
    assert "boxblur" in clip.reframe_filter("fit", 1920, 1080)
    f = clip.reframe_filter("face", 1920, 1080, cx=1900)
    assert "crop=606:1080:1314:0" in f  # clamped to the right edge
    assert clip.reframe_filter("center", 1080, 1920).startswith("scale=1080:1920")


@needs_ffmpeg
def test_cut_clip_end_to_end(tmp_path):
    v = make_video(tmp_path / "long.mp4", 1920, 1080, dur=8)
    words = words_doc([("مرحبا", 1.0, 1.5), ("بكم", 1.5, 2.0), ("اليوم", 2.0, 2.6), ("نتكلم", 2.6, 3.2)])["segments"][0]["words"]
    r = clip.cut_clip(v, {"id": "c1", "start": 1, "end": 3.2}, words, tmp_path, mode="center", style="bold", brand={"font": "DejaVu Sans"})
    w, h, d, a = clip.probe(tmp_path / r["file"])
    assert (w, h) == (1080, 1920) and a and 2 < d < 3.5
    assert (tmp_path / "c1.srt").exists() and (tmp_path / r["cover"]).exists()


def test_snap_skips_tail_of_previous_sentence():
    """Real case from a 5-minute documentary: the clip opened on 'infrastructure.' from the sentence before."""
    ws = words_doc([("infrastructure.", 144.40, 144.95), ("Family", 145.05, 145.4), ("is", 145.4, 145.5), ("stable", 145.5, 145.9),
                    ("here.", 145.9, 146.3), ("If", 146.8, 146.9), ("you", 146.9, 147.0), ("don't", 147.0, 147.3), ("Babu", 161.3, 161.6)])["segments"][0]["words"]
    s, e, got = clip.snap(144.9, 161.2, ws, min_len=0)
    assert got[0]["word"] == "Family" and got[-1]["word"] == "don't"
