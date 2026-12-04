"""Motion graphics: Lottie to video and animated icons, frame-exact."""
import subprocess
from pathlib import Path

import pytest
from PIL import Image

import motion as mo
from conftest import needs_ffmpeg

FX = Path(__file__).parent / "fixtures"
pytest.importorskip("playwright")


def frame(video, t, out):
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(t), "-i", str(video), "-frames:v", "1", str(out)], check=True)
    return Image.open(out).convert("RGB")


def orange_box(im):
    xs = [x for x in range(0, im.width, 2) for y in range(0, im.height, 8) if im.getpixel((x, y))[0] > 150 and im.getpixel((x, y))[2] < 60]
    return (min(xs), max(xs)) if xs else None


@needs_ffmpeg
def test_lottie_renders_every_frame_and_moves(tmp_path):
    try:
        js = mo.lottie_js()
    except Exception as e:  # no network for the one-time download
        pytest.skip(f"lottie-web not available: {e}")
    r = mo.lottie(FX / "dot.lottie.json", tmp_path / "d.mp4", size="360x640", bg="#f4ecdc", _js=js)
    assert r["frames"] == 60 and r["seconds"] == 2.0
    a, b = orange_box(frame(tmp_path / "d.mp4", 0.05, tmp_path / "a.png")), orange_box(frame(tmp_path / "d.mp4", 1.9, tmp_path / "b.png"))
    assert a and b and b[0] > a[0] and (b[1] - b[0]) > (a[1] - a[0])   # moved right and grew


@needs_ffmpeg
def test_icon_presets_animate(tmp_path):
    r = mo.icon(FX / "star.svg", tmp_path / "s.mp4", preset="pop", seconds=1.5, size="400x400", bg="#1f3d2f", color="#e9b44c", label="Step 1")
    assert r["preset"] == "pop"
    early = frame(tmp_path / "s.mp4", 0.02, tmp_path / "e.png")
    late = frame(tmp_path / "s.mp4", 1.4, tmp_path / "l.png")
    gold = lambda im: sum(1 for x in range(0, 400, 4) for y in range(0, 300, 4) if im.getpixel((x, y))[0] > 180 and im.getpixel((x, y))[1] > 140)
    assert gold(late) > gold(early) + 20                 # popped in
    with pytest.raises(SystemExit):
        mo.icon(FX / "star.svg", tmp_path / "x.mp4", preset="nope")


def test_presets_listed():
    assert {"pop", "draw", "float"} <= set(mo.PRESETS) and set(mo.PRESETS) == set(mo.CSS)


def test_label_ink_reads_on_light_and_dark():
    import motion
    assert motion._ink_for("#FBF6EE") == "#14231d"
    assert motion._ink_for("#123A2C") == "#ffffff"
    assert motion._ink_for("transparent") == "#ffffff"
