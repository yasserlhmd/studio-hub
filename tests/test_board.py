"""Inspiration boards: Are.na references, palette with contrast pairs, moodboard image."""
import io
import json
from pathlib import Path

from PIL import Image

import board as bd

FAKE = {
    "search/channels": {"channels": [{"title": "Arabic type", "slug": "arabic-type", "length": 3, "status": "public", "user": {"slug": "sara"}},
                                     {"title": "Empty", "slug": "empty", "length": 0, "status": "public"}]},
    "channels/arabic-type/contents": {"contents": [{"id": 7, "title": "Poster", "image": {"display": {"url": "https://a/p.jpg"}}, "source": {"url": "https://src/1"}},
                                                   {"id": 8, "title": "Text only"}]},
}


def opener(req, timeout=0):
    for k, v in FAKE.items():
        if k in req.full_url:
            return io.BytesIO(json.dumps(v).encode())
    raise AssertionError(req.full_url)


def test_arena_refs_are_inspiration_only():
    r = bd.arena("arabic typography", channels=2, opener=opener)
    assert r["channels"][0]["url"] == "https://www.are.na/sara/arabic-type"
    assert r["refs"] == [{"kind": "inspiration", "image": "https://a/p.jpg", "title": "Poster", "source_url": "https://src/1",
                          "channel": "Arabic type", "via": "Are.na"}]


def _img(path, colors):
    im = Image.new("RGB", (120, 120), colors[0])
    for i, c in enumerate(colors[1:], 1):
        im.paste(Image.new("RGB", (120, 120 // len(colors)), c), (0, i * 120 // len(colors)))
    im.save(path)
    return path


def test_palette_and_contrast_pairs(tmp_path):
    a = _img(tmp_path / "a.png", ["#1f3d2f", "#f4ecdc"])
    b = _img(tmp_path / "b.png", ["#f4ecdc", "#e9b44c"])
    p = bd.palette([a, b], n=4)
    hexes = [c["hex"] for c in p["colors"]]
    assert len(hexes) >= 3 and p["pairs"] and all(x["contrast"] >= 4.5 for x in p["pairs"])
    assert bd.contrast("#000000", "#ffffff") == 21.0


def test_moodboard_image(tmp_path):
    imgs = [_img(tmp_path / f"{i}.png", ["#b45f16", "#3d6b4f"]) for i in range(5)]
    r = bd.make(imgs, tmp_path / "board.jpg", title="Calm", n=4)
    im = Image.open(Path(r["out"]))
    assert im.width == 1080 and im.height > 400 and r["palette"]["colors"]
