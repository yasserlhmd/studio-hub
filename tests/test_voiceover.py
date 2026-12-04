import json
import shutil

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
