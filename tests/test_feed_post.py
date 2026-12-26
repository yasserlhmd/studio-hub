"""The two-box post (feed_post.py) and the person in it (toon.py). The food here is drawn by code: neutral sample art."""
import json
import math
import shutil
import subprocess
import wave

import numpy as np
import pytest
from PIL import Image

import feed_post as fp
import toon


@pytest.fixture(scope="module")
def dish(tmp_path_factory):
    d = tmp_path_factory.mktemp("dish")
    ring = lambda x, y, a, b: np.array([[x + a * math.cos(t), y + b * math.sin(t)] for t in np.linspace(0, 2 * math.pi, 60)])  # noqa: E731
    pen = toon.Pen(700, 560, 2)
    pen.shape(ring(350, 320, 300, 200), (222, 160, 94), 0)
    pen.shape(ring(350, 270, 280, 150), (98, 48, 30), 0)
    im = pen.done()
    im.save(d / "cut.png")
    flat = Image.new("RGBA", im.size, (244, 238, 226, 255))
    flat.alpha_composite(im)
    flat.convert("RGB").save(d / "plain.jpg", quality=93)
    rnd = np.random.default_rng(1).integers(0, 255, (56, 70, 3), np.uint8)
    Image.fromarray(rnd).resize((700, 560)).save(d / "busy.jpg")
    return d


def story(dish, idea, **more):
    return fp.prepare({"idea": idea, "food": str(dish / "cut.png"), "handle": "@sample", **more})


def keep(name, im, tmp_path):
    import os
    d = os.environ.get("PICTURES")
    if d:
        os.makedirs(d, exist_ok=True)
        im.save(f"{d}/{name}")


def test_ideas_are_plain_and_fit_the_dish():
    for k, x in fp.IDEAS.items():
        assert x["en"] and x["say_en"] and fp.ARABIC.search(x["ar"]) and fp.ARABIC.search(x["say_ar"]), k
    assert fp.suggest("chocolate donut")[0] == "drip" and fp.suggest("a crispy burger")[0] == "climb"
    assert fp.suggest("كيكة بالشوكولاتة")[0] == "drip" and fp.suggest("ساندويتش فلافل")[0] == "climb"
    assert "\u2014" not in json.dumps([fp.IDEAS, fp.LINES, fp.CAPTION, fp.EXAMPLE], ensure_ascii=False)


def test_ready_arabic_lines_can_be_read_by_a_narrator():
    import narrators
    for pair in fp.LINES["ar"].values():
        for line in pair:
            assert not narrators.check_text(line), line


def test_only_the_photo_is_needed(dish):
    s = fp.prepare({"food": "cut.png", "about": "burger"}, dish)
    assert s["idea"] == "climb" and s["wait"] and s["reaction"] and s["caption"] and s["handle"] == "yourshop"
    assert fp.ARABIC.search(fp.prepare({"food": "cut.png", "caption": "انطر"}, dish)["reaction"])


@pytest.mark.parametrize("bad, says", [({}, "photo"), ({"food": "nope.jpg"}, "no photo"), ({"food": "cut.png", "idea": "fly"}, "idea"),
                                       ({"food": "cut.png", "sauce": "url(x)"}, "sauce"), ({"food": "cut.png", "who": {"hair_style": "blue"}}, "hair_style")])
def test_a_wrong_story_says_what_is_wrong(dish, bad, says):
    with pytest.raises(SystemExit, match=says):
        fp.prepare(bad, dish)


def test_the_food_is_taken_out_of_its_photo(dish, monkeypatch):
    import cutout
    monkeypatch.setattr(cutout, "cut", lambda *a, **k: 1 / 0)
    assert fp.food_image(dish / "cut.png")[1] == "transparent"
    im, how = fp.food_image(dish / "plain.jpg")
    assert how == "plain background removed" and abs(im.width - 600) < 12 and im.getpixel((2, 2))[3] == 0 and im.getpixel((300, 200))[3] == 255
    assert fp.food_image(dish / "busy.jpg")[1] == "none"
    assert fp.Scene(story(dish, "drip", food=str(dish / "busy.jpg"))).frame(150).size == (1080, 1920)      # the drip still works
    with pytest.raises(SystemExit, match="plain background"):
        fp.Scene(story(dish, "climb", food=str(dish / "busy.jpg")))


def test_sauce_colour_comes_from_the_food(dish):
    assert fp.nearest_sauce(Image.open(dish / "cut.png")) == "chocolate"
    assert fp.nearest_sauce(Image.new("RGBA", (50, 50), (246, 178, 40, 255))) == "cheese"


@pytest.mark.parametrize("idea", ["drip", "climb"])
def test_the_payoff_lands_just_before_the_reaction(dish, idea):
    for wait in (0.8, 3.5, 6.0):
        sc = fp.Scene(story(dish, idea), None, wait, 2.0)
        pay = sc.bite if idea == "climb" else sc.land
        assert 0.8 < sc.speak - pay < 1.6
        assert sc.wait_at + wait < pay and pay > 5          # the line is over first, and the build-up is slow
        assert sc.end >= sc.speak + 2.0


@pytest.mark.parametrize("idea", ["drip", "climb"])
def test_it_moves_at_once_and_crosses_between_the_boxes(dish, idea, tmp_path):
    sc = fp.Scene(story(dish, idea))
    a, b = (np.asarray(sc.frame(i)).astype(int) for i in (3, 13))
    assert (np.abs(a - b).sum(2) > 60).mean() > 0.05        # the first half second
    empty = np.asarray(sc.bg.crop((0, fp.OFF, fp.W, fp.OFF + fp.H))).astype(int)
    mid = sc.land - 0.2 if idea == "drip" else 3.2
    now = np.asarray(sc.frame(int(mid * 30))).astype(int)
    strip = np.abs(now - empty)[fp.BAR0 + 120:fp.BAR1 - 60].sum(2) > 90
    assert strip.any(1).all()                               # something spans the white bar between the two posts
    pay = sc.bite if idea == "climb" else sc.land
    red = lambda t: tuple(sc.frame(int(t * 30)).getpixel((72, fp.BAR0 + 54)))      # noqa: E731
    assert red(pay - 0.3)[1] > 200 and red(pay + 0.8)[0] > 200 > 90 > red(pay + 0.8)[1]     # the heart fills when it lands
    big = Image.new("RGB", (1080, 480))
    for n, t in enumerate((0.9, mid, pay + 0.3, sc.speak + 0.8)):
        big.paste(sc.frame(int(t * 30)).resize((270, 480)), (n * 270, 0))
    keep(f"feed-post-{idea}.jpg", big, tmp_path)


def test_the_drop_meets_the_open_mouth_wherever_the_food_ends(dish, tmp_path):
    im = Image.open(dish / "cut.png")
    side = Image.new("RGBA", im.size, (0, 0, 0, 0))
    side.paste(im.crop((0, 0, 700, 300)), (0, 0))
    side.paste((98, 48, 30, 255), (500, 100, 560, 540))     # its lowest point is far to the right
    side.save(tmp_path / "side.png")
    sc = fp.Scene(story(dish, "drip", food=str(tmp_path / "side.png")))
    assert sc.dx > 600
    seen = []
    sc._drip = lambda t, mouth, real=sc._drip: (seen.append(mouth), real(t, mouth))
    sc.frame(int((sc.land - 0.1) * 30))
    assert abs(seen[0][0] - sc.dx) < 6


def test_the_bite_takes_food_away(dish):
    sc = fp.Scene(story(dish, "climb"))
    before, after = (np.asarray(x.getchannel("A")).astype(int).sum() for x in (sc.food, sc.eaten))
    assert 0.80 < after / before < 0.99


@pytest.mark.parametrize("hair", toon.HAIR)
def test_every_person_can_be_drawn_in_every_mood(hair, tmp_path):
    v = toon.v
    out = Image.new("RGB", (1500, 620), (245, 214, 206))
    rest = {"L": dict(at=v(110, 490)), "R": dict(at=v(390, 490), bend=-1)}
    seen = set()
    for i, (tilt, face) in enumerate([(-55, dict(mouth="wide", jaw=1, eyes="shut")), (0, dict(mouth="closed", chew=1)), (5, dict(mouth="smile", eyes="happy"))]):
        im = toon.draw((500, 620), dict(neck=v(250, 330), pelvis=v(250, 510), tilt=tilt, face=face, hands=rest, feet={}, sit=True, k=1.1), {"hair_style": hair, "hair": "#246A5A", "beard": hair == "bald"})
        a = np.asarray(im)
        assert a[..., 3].max() == 255 and a[0].max() <= 38 and 0.15 < (a[..., 3] > 0).mean() < 0.7
        seen.add(a.tobytes())
        out.paste(im, (i * 500, 0), im)
    assert len(seen) == 3
    keep(f"person-{hair}.jpg", out, tmp_path)


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="needs FFmpeg")
@pytest.mark.parametrize("idea", ["drip", "climb"])
def test_the_sound_is_never_empty_and_leaves_room_for_the_voice(dish, idea, tmp_path):
    t = np.arange(int(1.2 * fp.SR)) / fp.SR
    with wave.open(str(tmp_path / "line.wav"), "wb") as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(fp.SR)
        w.writeframes((np.sin(2 * np.pi * 220 * t) * 12000).astype("<i2").tobytes())
    s = story(dish, idea, wait="", reaction={"audio": str(tmp_path / "line.wav")})
    (none, a), (line, b) = (fp._line(s, k, tmp_path) for k in ("wait", "reaction"))
    assert (len(none), a, b) == (0, None, "recording") and abs(len(line) / fp.SR - 1.2) < 0.2
    sc = fp.Scene(s, None, 0, len(line) / fp.SR)
    env = fp.mix_down(sc, none, line, tmp_path / "mix.wav")
    with wave.open(str(tmp_path / "mix.wav")) as w:
        assert w.getnchannels() == 2 and abs(w.getnframes() / fp.SR - sc.end) < 0.01
        y = np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, 2).mean(1) / 32768
    level = lambda p, q: np.sqrt((y[int(p * fp.SR):int(q * fp.SR)] ** 2).mean())       # noqa: E731
    quiet = 0.75 if idea == "climb" else 0
    assert all(level(k / 2, k / 2 + 0.5) > 0.003 for k in range(1, int(sc.end * 2) - 1) if not (quiet and sc.bite - 1.3 < k / 2 < sc.bite))
    assert level(sc.speak + 0.2, sc.speak + 1) > 2 * level(sc.speak - 0.6, sc.speak - 0.1) * 0.6
    assert env[int((sc.speak + 0.6) * 30)] > 0.5 > env[20]     # the mouth follows the voice


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="needs FFmpeg")
def test_a_whole_post_comes_out(dish, tmp_path):
    (tmp_path / "s.json").write_text(json.dumps({"food": str(dish / "cut.png"), "idea": "drip", "wait": "", "reaction": ""}))
    fp.main(["sheet", str(tmp_path / "s.json"), "--out", str(tmp_path / "s.jpg")])
    assert Image.open(tmp_path / "s.jpg").size == (1098, 966)
    out = tmp_path / "p.mp4"
    fp.main(["render", str(tmp_path / "s.json"), "--out", str(out), "--draft"])
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(out)], capture_output=True, text=True).stderr
    assert "540x960" in r and "Audio: aac" in r and "Duration: 00:00:09" in r
    assert not (tmp_path / "p.mp4.ai.json").exists()        # no machine voice, no label needed
