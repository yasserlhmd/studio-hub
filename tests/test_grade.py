"""Cinema finish: looks, LUT files, grade, preview, transitions, speed."""
import json
import subprocess

import pytest
from PIL import Image

import grade as gr
from conftest import make_video, needs_ffmpeg


def test_looks_are_valid_and_strength_zero_is_identity():
    for name in gr.LOOKS:
        for rgb in [(0, 0, 0), (1, 1, 1), (0.8, 0.5, 0.4), (0.2, 0.4, 0.8)]:
            out = gr.apply_look(name, rgb, 1.0)
            assert all(0 <= c <= 1 for c in out)
            assert gr.apply_look(name, rgb, 0.0) == pytest.approx(rgb)


def test_teal_orange_keeps_skin_warm_and_turns_blue_teal():
    skin = gr.apply_look("teal_orange", (0.84, 0.63, 0.51))
    assert skin[0] > skin[2]                          # still warm
    sky = gr.apply_look("teal_orange", (0.45, 0.65, 0.85))
    assert sky[2] > sky[0] and sky[1] > sky[0]        # still cool, leaning teal


def test_cube_file(tmp_path):
    p = gr.write_cube("film", tmp_path / "f.cube", size=9)
    lines = p.read_text().splitlines()
    assert "LUT_3D_SIZE 9" in lines and len([x for x in lines if x[:1].isdigit()]) == 9 ** 3


@needs_ffmpeg
def test_grade_video_with_effects_keeps_size_and_audio(tmp_path):
    v = make_video(tmp_path / "v.mp4", 1080, 1920, dur=2)
    out = tmp_path / "g.mp4"
    gr.grade(v, out, look="moody", grain=0.3, vignette=0.4, letterbox=2.39, sharpen=0.2, auto=True)
    info = gr.probe(out)
    assert (info["w"], info["h"]) == (1080, 1920) and info["audio"]
    f = tmp_path / "f.png"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", "1", "-i", str(out), "-frames:v", "1", str(f)], check=True)
    im = Image.open(f).convert("RGB")
    assert im.getpixel((540, 20)) == pytest.approx((0, 0, 0), abs=12)   # slim cinema bar on vertical video
    assert sum(im.getpixel((540, 960))) > 40                            # picture in the middle


@needs_ffmpeg
def test_grade_photo_and_preview_sheet(tmp_path):
    p = tmp_path / "p.jpg"
    Image.new("RGB", (400, 500), (200, 150, 120)).save(p)
    gr.grade(p, tmp_path / "g.jpg", look="warm")
    assert Image.open(tmp_path / "g.jpg").size == (400, 500)
    r = gr.preview(p, tmp_path / "sheet.jpg", looks=["clean", "bw"], width=200)
    assert Image.open(r["out"]).width >= 3 * 200 and r["looks"] == ["clean", "bw"]


@needs_ffmpeg
def test_transition_and_speed(tmp_path):
    a = make_video(tmp_path / "a.mp4", 720, 1280, dur=2)
    b = make_video(tmp_path / "b.mp4", 720, 1280, dur=2)
    t = gr.transition(a, b, tmp_path / "t.mp4", "dissolve", 0.5)
    assert gr.probe(tmp_path / "t.mp4")["dur"] == pytest.approx(3.5, abs=0.25) and t["transition"] == "dissolve"
    gr.speed(a, tmp_path / "s.mp4", 0.5)
    assert gr.probe(tmp_path / "s.mp4")["dur"] == pytest.approx(4.0, abs=0.3)


def test_cli_lists_looks(capsys):
    gr.main(["looks"])
    assert "teal_orange" in json.loads(capsys.readouterr().out)
