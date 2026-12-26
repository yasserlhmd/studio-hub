#!/usr/bin/env python3
"""The two-box post: two feed posts, one above the other. A real food photo sits in the top box, a cartoon person in the
box below, and something crosses between them. Free, drawn by code, no browser and no account needed.

  feed_post.py ideas [--about "burger with melted cheese"]     the ideas in plain words, best fit first
  feed_post.py example --out story.json                        a story to start from
  feed_post.py sheet story.json --out sheet.jpg                eight moments on one picture, in seconds: look before you render
  feed_post.py render story.json --out post.mp4 [--draft]      the finished video, with music, sounds and the voice

story.json: {"idea": "drip|climb", "food": "photo.jpg", "handle": "yourshop", "avatar": "picture.png", "caption": "Wait for it",
 "wait": "Wait for it...", "reaction": "Mmm. That is so good.", "voice": {"voice": "woman", "speed": 1}, "sauce": "auto|chocolate|...|#hex",
 "colors": {"accent": "#C8363B", "top": "#FFF6DC"}, "who": {"hair_style": "long", "apron": "#E2727C"}}
Only `food` is a must. `wait` and `reaction` are lines to speak: words, or {"say": "...", "audio": "my-reading.wav"}.
The build-up is slow and the payoff lands just before the reaction is spoken; the times follow the length of the lines.
It is an ordinary post on purpose: no price, no offer, no logo at the end.
"""
import argparse
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, features

sys.path.insert(0, str(Path(__file__).resolve().parent))
import toon  # noqa: E402
from toon import curve, mix, rgb, v  # noqa: E402

W, H, FPS = 1080, 1920, 30
BAR0, BAR1, FLOOR, OFF = 800, 1062, 1768, 260        # the top picture ends, the lower one starts, its floor, the scroll at the start
SR = 44100
ARABIC = re.compile(r"[\u0600-\u06ff]")
IDEAS = {
    "drip": {"en": "The drip", "ar": "التقطير", "say_en": "The sauce melts down the food, leaves the photo and lands in the mouth of the person below.",
             "say_ar": "الصوص يسيح على الأكل، ويطلع من الصورة، وينزل بحلج اللي تحت.", "fits": "anything with a sauce: chocolate, cheese, caramel, honey, tahini",
             "words": "chocolate sauce cheese melted caramel honey syrup tahini cream glaze icing cake donut donuts pancake pancakes waffle kunafa ice drip شوكولاتة شوكولا صوص جبن جبنة كراميل عسل دبس طحينة كيك كيكة دونات كنافة وافل حلا حلى"},
    "climb": {"en": "The climb", "ar": "التسلق", "say_en": "The person jumps, misses, climbs up into the photo and takes a bite.",
              "say_ar": "الشخص ينط وما يوصل، بعدين يتسلق للصورة وياخذ عضة.", "fits": "food you hold and bite: burger, sandwich, pizza, falafel, cookie, bread",
              "words": "burger sandwich wrap pizza falafel cookie cookies bread toast taco shawarma pretzel apple bite برغر برجر ساندويتش سندويش راب بيتزا فلافل كوكيز خبز شاورما بريتزل عضة"},
}
SAUCES = {"chocolate": "#5A2A18", "caramel": "#C0701E", "honey": "#E39A1C", "cheese": "#F6B52E", "tahini": "#DDBB88", "cream": "#F3E6CF",
          "berry": "#B0213F", "pistachio": "#9DB25A", "tomato": "#C8321F"}
LINES = {"en": {"drip": ("Wait for it.", "Mmm. That is so good."), "climb": ("Almost... almost...", "Oh yes. Worth the climb.")},
         "ar": {"drip": ("اِنْطِر شْوَي.", "يا سَلام! شَحَلاتَه."), "climb": ("شْوَي بَعَد، شْوَي.", "إِي وَالله، يِسْتاهِل.")}}
CAPTION = {"en": "wait for it", "ar": "انطر شوي"}


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def back(x, k=1.7):
    x = min(1.0, max(0.0, x)) - 1
    return x * x * ((k + 1) * x + k) + 1


def part(t, a, b):
    return min(1.0, max(0.0, (t - a) / (b - a)))


def damp(t, t0, f, k):
    return 0.0 if t < t0 else math.sin((t - t0) * f) * math.exp(-(t - t0) * k)


def suggest(about=""):
    """The ideas, best fit first."""
    words = re.findall(r"\w+", str(about).lower())
    hit = lambda s: sum(1 for w in words if w == s or (ARABIC.search(s) and re.fullmatch("[وبلفك]?(ال|لل)?" + s, w)))     # noqa: E731
    return sorted(IDEAS, key=lambda k: -sum(hit(s) for s in IDEAS[k]["words"].split()))


# ---------- the food ----------
def food_image(path):
    """The food cut out of its photo: (picture, how). A transparent PNG is used as it is; then rembg; then a plain background is removed."""
    im = Image.open(path)
    im = im.convert("RGBA")
    if im.getchannel("A").getextrema()[0] < 40:
        how = "transparent"
    else:
        im.thumbnail((1600, 1600), Image.LANCZOS)
        try:
            import cutout
            from rembg import new_session
            im, how = cutout.cut(im, new_session("isnet-general-use")), "cut out"
        except Exception:  # not installed, or its model can't be downloaded here
            im, how = _plain_background(im)
    box = im.getchannel("A").point(lambda a: 255 if a > 24 else 0).getbbox()
    if not box or how == "none":
        return im, "none"
    im = im.crop(box)
    share = np.asarray(im.getchannel("A")).mean() / 255
    return im, how if share > 0.2 else "none"


def _plain_background(im):
    """Remove an even background, starting from the edges of the photo. A busy one is left alone."""
    a = np.asarray(im.convert("RGB")).astype(np.int16)
    edge = np.concatenate([a[:6].reshape(-1, 3), a[-6:].reshape(-1, 3), a[:, :6].reshape(-1, 3), a[:, -6:].reshape(-1, 3)])
    mid = np.median(edge, 0)
    if (np.abs(edge - mid).sum(1) < 48).mean() < 0.9:
        return im, "none"
    near = Image.fromarray(((np.abs(a - mid).sum(2) < 60) * 255).astype(np.uint8))
    near = near.filter(ImageFilter.MedianFilter(5))
    pad = Image.new("L", (near.width + 2, near.height + 2), 255)
    pad.paste(near, (1, 1))
    ImageDraw.floodfill(pad, (0, 0), 128)
    mask = pad.crop((1, 1, near.width + 1, near.height + 1)).point(lambda p: 0 if p == 128 else 255)
    im = im.copy()
    im.putalpha(mask.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.2)))
    return im, "plain background removed"


def nearest_sauce(food):
    """The ready sauce closest to the colour on top of the food."""
    a = np.asarray(food).astype(float)
    top = a[:max(4, a.shape[0] // 3)].reshape(-1, 4)
    top = top[top[:, 3] > 200][:, :3]
    if not len(top):
        return "chocolate"
    lab = lambda c: np.array([c.sum() / 3 * 0.8, c[0] - c[1], c[1] - c[2]])      # noqa: E731
    c = lab(np.median(top, 0))
    return min(SAUCES, key=lambda s: np.abs(lab(np.array(rgb(SAUCES[s]), float)) - c).sum())


# ---------- the feed around the two pictures ----------
def font(size, weight=600):
    for p in (Path(__file__).resolve().parents[3] / "assets" / "src" / "ReadexPro-VF.ttf", Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")):
        try:
            f = ImageFont.truetype(str(p), size)
        except OSError:
            continue
        try:
            axes = [weight if b"eight" in a["name"] else a["default"] for a in f.get_variation_axes()]
            f.set_variation_by_axes(axes)
        except (OSError, NotImplementedError):
            pass
        return f
    return ImageFont.load_default(size)


def heart(x, y, s):
    t = np.linspace(0, 2 * math.pi, 70)
    return np.stack([x + s * 16 * np.sin(t) ** 3 / 17, y - s * (13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)) / 17], 1)


INK = (25, 25, 28)


def _icons(pen, y, with_heart):
    if with_heart:
        pen.line(np.vstack([heart(72, y, 27)] * 2)[:72], 5.6, INK)
    a = np.linspace(math.radians(70), math.radians(385), 40)
    pen.line(np.stack([164 + 27 * np.cos(a), y + 27 * np.sin(a)], 1), 5.6, INK)
    pen.line([(188, y + 13), (191, y + 27), (174, y + 25)], 5.6, INK)
    pen.line([(236, y - 24), (294, y - 24), (264, y + 27), (254, y), (236, y - 24)], 5.6, INK)
    pen.line([(254, y), (292, y - 23)], 5.6, INK)
    pen.line([(988, y - 27), (1026, y - 27), (1026, y + 28), (1007, y + 9), (988, y + 28), (988, y - 27)], 5.6, INK)


def _avatar(size, story, accent):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((0, 0, size - 1, size - 1), fill=accent + (255,))
    e = size // 12
    pic = story.get("avatar")
    if pic and Path(pic).exists():
        p = Image.open(pic).convert("RGBA")
        s = min(p.size)
        p = p.crop(((p.width - s) // 2, (p.height - s) // 2, (p.width + s) // 2, (p.height + s) // 2)).resize((size - 2 * e, size - 2 * e), Image.LANCZOS)
        m = Image.new("L", p.size, 0)
        ImageDraw.Draw(m).ellipse((0, 0, p.width - 1, p.height - 1), fill=255)
        face = Image.new("RGBA", p.size, (255, 255, 255, 255))
        face.alpha_composite(p)
        im.paste(face, (e, e), m)
    else:
        letter = (str(story.get("handle") or "a").strip("@ ") or "a")[0].upper()
        d.text((size / 2, size / 2), letter, font=font(int(size * 0.5), 700), fill=(255, 255, 255, 255), anchor="mm")
    return im


def feed(story, accent, top, climb):
    """Everything that stands still, a little taller than the screen so the feed can scroll in at the start."""
    hh = H + OFF
    im = Image.new("RGB", (W, hh), (255, 255, 255))
    yy, xx = np.mgrid[0:BAR0, 0:W]
    r = np.clip(np.hypot((xx - 560) / 800, (yy - 380) / 640), 0, 1)[..., None] ** 1.6
    c0, c1 = np.array(mix(top, (255, 255, 255), 0.45), float), np.array(mix(top, accent, 0.10), float) * np.array([1, 0.97, 0.88])
    im.paste(Image.fromarray((c0 + (c1 - c0) * r).astype(np.uint8)), (0, OFF))
    wall, floor = mix(accent, (255, 255, 255), 0.76), mix(accent, (255, 255, 255), 0.56)
    d = ImageDraw.Draw(im)
    y1 = OFF + BAR1
    d.rectangle((0, y1, W, hh), fill=wall)
    for i in range(0, 12, 2):
        d.rectangle((i * 98, y1, i * 98 + 97, hh), fill=mix(wall, (255, 255, 255), 0.28))
    fy = OFF + FLOOR
    d.rectangle((0, fy, W, hh), fill=floor)
    d.rectangle((0, fy - 12, W, fy), fill=mix(floor, (255, 255, 255), 0.35))
    pen = toon.Pen(W, hh, 2)
    if climb:
        _room(pen, accent, wall, floor)
    _icons(pen, 60, True)
    _icons(pen, OFF + BAR0 + 54, False)
    lay = pen.done()
    im.paste(lay, (0, 0), lay)
    d = ImageDraw.Draw(im)
    f, handle = font(34), str(story.get("handle") or "yourshop").lstrip("@")
    for y in (OFF - 55, OFF + BAR0 + 211):
        a = _avatar(76, story, accent)
        im.paste(a, (30, y - 38), a)
        d.text((122, y), handle, font=f, fill=INK, anchor="lm")
        for i in range(3):
            d.ellipse((974 + i * 18, y - 4, 982 + i * 18, y + 4), fill=INK)
    y = OFF + BAR0 + 118
    d.text((44, y), handle, font=f, fill=INK, anchor="lm")
    cap = str(story.get("caption") or "")
    if cap:
        x, g = 44 + d.textlength(handle + " ", font=f) + 12, font(34, 400)
        if ARABIC.search(cap) and features.check("raqm"):
            d.text((x, y), cap, font=g, fill=INK, anchor="lm", direction="rtl", language="ar")
        elif not ARABIC.search(cap):
            d.text((x, y), cap, font=g, fill=INK, anchor="lm")
        else:
            print("note: Arabic text can't be drawn here (Pillow has no Raqm), so the caption line is left out", flush=True)
    d.line((0, OFF + BAR0 + 160, W, OFF + BAR0 + 160), fill=(232, 232, 235), width=2)
    return im


def _room(pen, accent, wall, floor):
    """The kitchen behind the climber: a counter, two stools, a lamp and a tiled floor."""
    deep, pale = mix(accent, (60, 20, 30), 0.25), mix(wall, (255, 255, 255), 0.62)
    fy, cy = OFF + FLOOR, OFF + 1400
    rows = [0, 34, 82, 152]
    for r in range(3):
        a, b = rows[r], rows[r + 1]
        ka, kb = 0.62 + a / 300, 0.62 + b / 300
        for i in range(-9, 10):
            if (i + r) % 2 == 0:
                x0, x1 = i * 150, (i + 1) * 150
                pen.shape(np.array([(540 + x0 * ka, fy + a), (540 + x1 * ka, fy + a), (540 + x1 * kb, fy + b), (540 + x0 * kb, fy + b)]), mix(floor, (255, 255, 255), 0.45), 0)
    box = lambda x0, y0, x1, y1, c: pen.shape(np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]), c, 0)      # noqa: E731
    box(480, cy, W, fy, pale)
    for i in range(9):
        box(504 + i * 68, cy + 60, 548 + i * 68, fy - 26, mix(pale, wall, 0.45))
    pen.line([(466, cy - 6), (W + 40, cy - 6)], 34, deep)
    pen.line([(470, cy - 12), (W + 40, cy - 12)], 6, mix(deep, (255, 255, 255), 0.4))
    for x in (640, 850):
        pen.line([(x, OFF + 1560), (x, OFF + 1796)], 16, (186, 190, 200))
        pen.tube(np.array([(x - 46, OFF + 1802), (x + 46, OFF + 1802)], float), [20, 20], (206, 210, 220), 0)
        pen.tube(np.array([(x - 62, OFF + 1546), (x + 62, OFF + 1546)], float), [44, 44], mix(accent, (255, 255, 255), 0.12), 0)
        pen.line([(x - 60, OFF + 1536), (x + 40, OFF + 1536)], 7, mix(accent, (255, 255, 255), 0.45))
    for x, y in ((700, 1190), (930, 1190)):
        pen.line([(x, OFF + BAR1), (x, OFF + y)], 5, deep)
        pen.shape(curve([(x - 58, OFF + y + 44), (x - 40, OFF + y + 6), (x, OFF + y - 14), (x + 40, OFF + y + 6), (x + 58, OFF + y + 44)]), mix(accent, (255, 255, 255), 0.22), 0)
        pen.tube(np.array([(x - 16, OFF + y + 48), (x + 16, OFF + y + 48)], float), [18, 18], (255, 240, 190), 0)


# ---------- the sauce ----------
class Sauce:
    """Thick, shiny liquid. Each run is a line down the screen with a width at every row; together they make one surface."""
    L1, L2 = (v3 / np.linalg.norm(v3) for v3 in (np.array([-0.45, -0.62, 0.64]), np.array([0.72, -0.25, 0.45])))

    def __init__(self, colour):
        c = np.array(rgb(colour), float)
        self.light = c.mean() > 120
        self.dark = c * (0.62 if self.light else 0.42)
        self.span = c * (0.62 if self.light else 0.78) + (8 if self.light else 4)
        self.glow = np.array([1, 0.95, 0.9]) if self.light else 0.45 + 0.55 * c / c.max()

    def start(self):
        self.h, self.tops = np.zeros((H, W), np.float32), []
        self.y0, self.y1, self.x0, self.x1 = H, 0, W, 0

    def run(self, ys, xs, ws):
        """One run: rows ys (whole numbers, next to each other), its middle xs and half width ws at each."""
        ys = np.asarray(ys, int)
        ok = (ys >= 0) & (ys < H)
        ys, xs, ws = ys[ok], np.asarray(xs, float)[ok], np.asarray(ws, float)[ok]
        if not len(ys):
            return
        lo, hi = max(0, int((xs - ws).min()) - 2), min(W, int((xs + ws).max()) + 3)
        if hi <= lo:
            return
        x = np.arange(lo, hi)[None]
        h = np.sqrt(np.clip(ws[:, None] ** 2 - (x - xs[:, None]) ** 2, 0, None))
        self.h[ys[0]:ys[-1] + 1, lo:hi] = np.maximum(self.h[ys[0]:ys[-1] + 1, lo:hi], h)
        self.y0, self.y1, self.x0, self.x1 = min(self.y0, ys[0]), max(self.y1, ys[-1]), min(self.x0, lo), max(self.x1, hi)

    def paint(self, im):
        if self.y1 <= self.y0:
            return
        g = 26
        y0, y1, x0, x1 = max(0, self.y0 - g), min(H, self.y1 + g), max(0, self.x0 - g), min(W, self.x1 + g)
        h = self.h[y0:y1, x0:x1]
        for ax in (0, 1):                    # soften the ridge where two runs meet
            p = np.pad(h, [(2, 2) if i == ax else (0, 0) for i in (0, 1)], mode="edge")
            h = sum(np.take(p, range(i, i + h.shape[ax]), ax) * k for i, k in enumerate((0.1, 0.24, 0.32, 0.24, 0.1)))
        cover = np.clip((h - 2.2) / 2.6, 0, 1)
        for x, y, n in self.tops:                    # a run comes out of the food: it has no hard upper end
            a, b, c, d = max(0, int(y) - 4 - y0), int(y) + n - y0, max(0, int(x) - 24 - x0), int(x) + 25 - x0
            if b > a:
                cover[a:b, c:d] *= (np.linspace(0, 1, b - a) ** 0.8)[:len(cover[a:b]), None]
        gy, gx = np.gradient(h)
        n = 1 / np.sqrt(gx * gx + gy * gy + 1)
        nx, ny = -gx * n, -gy * n
        lit = lambda L, p: np.clip(nx * L[0] + ny * L[1] + n * L[2], 0, 1) ** p       # noqa: E731
        mid = lambda L: (L + np.array([0, 0, 1])) / np.linalg.norm(L + np.array([0, 0, 1]))      # noqa: E731
        shine = 0.55 if self.light else 1.0
        c = self.dark + ((n ** 1.5) * 0.6 + lit(self.L1, 1) * 0.42)[..., None] * self.span
        c = c + lit(mid(self.L1), 80)[..., None] * np.array([215, 204, 196]) + (lit(mid(self.L1), 14) * 52 + lit(mid(self.L2), 50) * 90)[..., None] * shine * self.glow
        shade = Image.fromarray((cover * 60).astype(np.uint8)).filter(ImageFilter.GaussianBlur(8))
        im.paste((40, 16, 14), (x0 + 9, y0 + 11), shade)
        im.paste(Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)), (x0, y0), Image.fromarray((cover * 255).astype(np.uint8)))


def strand(top, bottom, x, wide, thin, tip, t, sway=5.0, tail=True, joined=False):
    """A run hanging from `top` to `bottom`: wide at the top, thin, then a drop at its end. `joined`: it carries on from a run above it."""
    ys = np.arange(int(top), int(bottom) + 1)
    if len(ys) < 3:
        return ys, np.full(len(ys), x), np.full(len(ys), 0.1)
    u = (ys - top) / max(1, bottom - top)
    w = thin + (wide - thin) * np.exp(-np.clip(ys - top - (0 if joined else 20), 0, None) / 34.0)
    if not joined:
        w = w * np.sqrt(np.clip((ys - top + 1) / 20, 0, 1))
    w = w * (1 + 0.05 * np.sin(ys / 47 - t * 9) * np.clip((ys - top) / 40, 0, 1))
    if tail:
        d = bottom - ys
        flow = np.clip((ys - top) / 36, 0, 1) if joined else 1.0         # no step where the two runs meet
        w = w + flow * (tip - thin) * np.exp(-((d - tip) / (tip * 1.15)) ** 2)
        w = np.where(d < tip, np.minimum(w, np.sqrt(np.clip(tip ** 2 - (tip - d) ** 2, 0, None))), w)
    return ys, x + sway * np.sin(u * 3 + t * 3.1) * u, w


# ---------- the scenes ----------
class Scene:
    def __init__(self, story, env=None, wait=1.2, reaction=1.6):
        self.story, self.env = story, env if env is not None else []
        col = story.get("colors") or {}
        self.accent, self.top = rgb(col.get("accent") or "#C8363B"), rgb(col.get("top") or "#FFF3D6")
        self.idea = story["idea"]
        who = dict(story.get("who") or {})
        who.setdefault("trim", "#%02x%02x%02x" % self.accent)
        self.who = {**({"hair_style": "long", "sleeves": "long", "apron": "#%02x%02x%02x" % mix(self.accent, (255, 255, 255), 0.35), "trousers": "#%02x%02x%02x" % mix(self.accent, (30, 10, 30), 0.55)}
                      if self.idea == "drip" else {"hair_style": "short", "beard": True}), **who}
        self.bg = feed(story, self.accent, self.top, self.idea == "climb")
        self.food, self.how = food_image(story["food"])
        getattr(self, "_plan_" + self.idea)(wait, reaction)

    def _place(self, box, stand):
        """Fit the food in box (x0, y0, x1, y1), standing on its lower edge."""
        x0, y0, x1, y1 = box
        s = min((x1 - x0) / self.food.width, (y1 - y0) / self.food.height)
        self.food = self.food.resize((max(8, round(self.food.width * s)), max(8, round(self.food.height * s))), Image.LANCZOS)
        self.fx, self.fy = round(x0 + (x1 - x0 - self.food.width) * stand), round(y1 - self.food.height)
        a = np.asarray(self.food.getchannel("A")) > 128
        self.solid = a
        self.has = a.any(0)
        self.first = np.where(self.has, a.argmax(0), 0) + self.fy
        self.last = np.where(self.has, a.shape[0] - 1 - a[::-1].argmax(0), 0) + self.fy
        sh = Image.new("L", (W, 120), 0)
        ImageDraw.Draw(sh).ellipse((self.fx + self.food.width * 0.06, 44, self.fx + self.food.width * 0.94, 76), fill=90)
        self.shadow, self.shadow_at = sh.filter(ImageFilter.GaussianBlur(13)), y1 - 66

    # ---- the drip
    def _plan_drip(self, wait, reaction):
        self.land = max(5.6, 0.6 + wait + 1.4)
        self.leave, self.gather = self.land * 0.49, self.land * 0.33
        self.off, self.chew, self.happy = self.land + 0.7, self.land + 0.87, self.land + 1.45
        self.speak = self.happy
        self.wait_at = 0.55
        self.end = self.happy + max(2.2, reaction + 0.7)
        if self.how == "none":                       # no cut-out: the whole photo fills the box and melts over its lower edge
            s = max(W / self.food.width, BAR0 / self.food.height)
            p = self.food.convert("RGB").resize((math.ceil(self.food.width * s), math.ceil(self.food.height * s)), Image.LANCZOS)
            x, y = (p.width - W) // 2, (p.height - BAR0) // 2
            self.bg.paste(p.crop((x, y, x + W, y + BAR0)), (0, OFF))
            self.food = None
            self.first, self.last, self.fx, self.has = np.full(W, int(BAR0 * 0.62)), np.full(W, BAR0 - 2), 0, np.ones(W, bool)
        else:
            self._place((120, 46, 960, 744), 0.5)
        name = str(self.story.get("sauce") or "auto")
        self.sauce_name = name if name in SAUCES or name.startswith("#") else nearest_sauce(self.food) if self.food else "chocolate"
        self.sauce = Sauce(SAUCES.get(self.sauce_name, self.sauce_name))
        n = len(self.has)
        lo, hi = int(max(0, 330 - self.fx)), int(min(n - 1, 780 - self.fx))
        cols = [c for c in range(lo, max(lo + 1, hi)) if self.has[c]] or [n // 2]
        mid = n / 2
        c = max(cols, key=lambda i: self.last[i] - abs(i - mid) * 0.12)
        self.dx, self.dtop, self.dbot = float(self.fx + c), self._from(c), float(self.last[c])
        self.runs = []
        rnd = np.random.default_rng(6)
        spots = [s for s in np.linspace(0.07, 0.93, 7) * n if abs(s - c) > n * 0.08]
        for i, s in enumerate(spots):
            s = int(np.clip(s + rnd.uniform(-0.02, 0.02) * n, 2, n - 3))
            if self.has[s] and self.last[s] - self.first[s] > 60:
                order = (i * 3) % len(spots) / len(spots)
                self.runs.append({"x": float(self.fx + s), "top": self._from(s), "bot": float(self.last[s]), "t0": 0.05 + 0.4 * order, "t1": (0.31 + 0.5 * order) * self.land,
                                  "w": rnd.uniform(12.5, 15), "sp": rnd.uniform(3.8, 5), "ln": (rnd.uniform(90, 175)) * (0.65 + 0.7 * abs((i % 2) - 0.2)), "tip": rnd.uniform(17, 21), "ph": rnd.uniform(0, 6)})
        k = 1.48
        self.sit = dict(k=k, sit=True, feet={})
        self.neck = v(np.clip(self.dx + 6, 330, 750), 1452)
        self.pelvis = self.neck + v(-4, 172) * k

    def _from(self, c):
        lo, hi = max(0, c - 9), c + 10
        top = float(np.median(self.first[lo:hi]))
        frac = self.story.get("from")
        depth = float(self.last[c]) - top
        return top + depth * (float(frac) if frac is not None else 0.09)

    def _over(self, r, t, head):
        """The part of a run that lies on the food."""
        ys = np.arange(int(r["top"]), int(r["top"] + head) + 1)
        u = ys - r["top"]
        d = head - u
        w = r["w"] + 1.0 * np.sin(u / 19 + r["ph"]) + 2.2 * np.sin(u / 30 - t * r["sp"] + r["ph"])
        full = head >= r["bot"] - r["top"] - 1
        if not full:
            w = np.where(d < 44, np.maximum(w * np.clip((d + 6) / 20, 0, 1), (r["w"] + 6) * np.sqrt(np.clip(1 - ((d - 18) / 20) ** 2, 0, 1))), w)
        w = w * np.sqrt(np.clip((u + 3) / 17, 0, 1)) + 7 * np.exp(-u / 12) * np.sqrt(np.clip((u + 3) / 17, 0, 1))
        return ys, r["x"] + 5 * np.sin(u / 74 + r["ph"]) * np.clip((r["bot"] - ys) / 40, 0, 1), np.maximum(w, 0.5)

    def _drip(self, t, mouth):
        s = self.sauce
        s.start()
        for r in self.runs:
            whole = r["bot"] - r["top"]
            on = self._over(r, t, whole * part(t, r["t0"], r["t1"]))
            s.run(*on)
            s.tops.append((on[1][0], r["top"], int(min(40, len(on[0]) * 0.6))))
            if t > r["t1"]:
                a = t - r["t1"]
                y = r["bot"] + 16 + (r["ln"] - 16) * (1 - math.exp(-a / 3.0))
                s.run(*strand(on[0][-1], y, on[1][-1], on[2][-1], r["w"] - 3.2 * ease(a / 3), r["tip"] * (0.75 + 0.25 * (1 - math.exp(-a / 0.5))), t + r["ph"], 3, joined=True))
        main = {"x": self.dx, "top": self.dtop, "bot": self.dbot, "w": 15, "sp": 8.5, "ph": 0.0}
        on = self._over(main, t, (self.dbot - self.dtop) * part(t, 0.05, self.land * 0.32))
        s.run(*on)
        s.tops.append((self.dx, self.dtop, int(min(40, len(on[0]) * 0.6))))
        if t < self.gather:
            return
        x, b, my = self.dx, self.dbot, mouth[1]
        top, wide, same = on[0][-1], on[2][-1], dict(joined=True)
        if t < self.leave:
            g = ease(part(t, self.gather, self.leave))
            s.run(*strand(top, b + 6 + 46 * g, x, wide, 13 + 3 * g, 14 + 10 * g, t, 2, **same))
        elif t < self.land:
            u = part(t, self.leave, self.land)
            s.run(*strand(top, b + 52 + (my - b - 52) * (0.55 * u + 0.45 * u ** 2.6), x, wide, 17 - 3 * u, 25 + 2 * math.sin(t * 3.1), t, 5 * (1 - u), **same))
        elif t < self.off:
            thin = 1 - 0.45 * ease(part(t, self.off - 0.35, self.off))
            s.run(*strand(top, my + 10, x, wide, (15 + 2.5 * math.sin(t * 11)) * thin, 12, t, 0, tail=False, **same))
        else:
            u = part(t, self.off, self.off + 0.55)
            y = b + 26 + (1 - back(u, 2.6)) * 300 if u < 1 else b + 26 + 4 * math.sin((t - self.off) * 14) * math.exp(-(t - self.off) * 4)
            y += 58 * ease(part(t, self.off + 1.05, self.end + 0.6))
            s.run(*strand(top, y, x, wide, 12.5, 19, t, 4, **same))
            if t < self.off + 0.2:
                s.run(*strand(my - 190 * (1 - part(t, self.off, self.off + 0.2)), my + 10, x, 8, 11, 12, t, 2))

    def _talk(self, t):
        i = int(t * FPS)
        return float(self.env[i]) if 0 <= i < len(self.env) else 0.0

    def _frame_drip(self, im, t):
        k, N, Q = self.sit["k"], self.neck.copy(), self.pelvis
        rest = {"L": dict(at=Q + v(-160, -34) * k, bend=1, way=118), "R": dict(at=Q + v(160, -34) * k, bend=-1, way=62)}
        breath = 0.6 * math.sin(t * 3)
        if t < self.chew:
            lift = ease(part(t, 0.25, 0.9))
            tilt = -12 - 46 * lift + breath
            gulp = math.sin((t - self.land) * 4 * math.pi) if self.land < t < self.off else 0
            face = dict(mouth="smile" if lift < 0.35 else "wide", jaw=lift * (0.75 + 0.12 * math.sin(t * 2.4)) + 0.1 * gulp, eyes="open" if t < self.land else "shut", look=(0.35, -0.75), brow=0.4 + 0.6 * lift)
            N = N + v(-10 * lift, 6 * lift - 4 * gulp - 3 * math.sin(t * 1.9))
            aim = toon.head_point(N, tilt, v(toon.MOUTH[0], toon.MOUTH[1] + 6), k)
            N = N + v(self.dx - aim[0], 0) * lift           # the open mouth waits right under the drop
            mouth = toon.head_point(N, tilt, v(toon.MOUTH[0], toon.MOUTH[1] + 4), k)
            pose = dict(neck=N, tilt=tilt, face=face, hands=rest)
        elif t < self.happy:
            pop, c = back(part(t, self.chew, self.chew + 0.22), 3), math.sin((t - self.chew) * 2 * math.pi * 2.9)
            face = dict(mouth="closed", chew=0.55 + 0.45 * c, eyes="open" if t < self.happy - 0.18 else "shut", look=(0.35, 0.1), brow=0.8)
            pose = dict(neck=N + v(0, 14 * (1 - pop) + 3 * c), tilt=2 + 2 * c, face=face, hands=rest)
            mouth = None
        else:
            a = t - self.happy
            pop, sway = back(part(t, self.happy, self.happy + 0.28), 3), math.sin(a * 5.2)
            n = N + v(5 * sway, 12 * (1 - pop) - 3 * abs(math.sin(a * 5)))
            hands = {"L": dict(at=n + v(-62, -18 + 40 * (1 - pop)) * k, bend=-1, way=-62, layer=2), "R": dict(at=n + v(86, -18 + 40 * (1 - pop)) * k, bend=1, way=-118, layer=2)}
            pose = dict(neck=n, tilt=5 * sway, face=dict(mouth="smile", eyes="happy", jaw=0.25 + 0.9 * self._talk(t), brow=0.6), hands=hands)
            mouth = None
        self._ground(im, Q[0], 1852, 330)
        self._person(im, {**self.sit, "pelvis": Q, **pose}, 1066, 1920)
        self._drip(t, mouth if mouth is not None else (self.dx, 1300))
        if mouth is not None and t > self.land:       # it gathers in the open mouth
            f = ease(part(t, self.land, self.land + 0.4))
            ys = np.arange(int(mouth[1] - 10 * f - 2), int(mouth[1] + 21 * f + 2))
            self.sauce.run(ys, np.full(len(ys), mouth[0]), 24 * f * np.sqrt(np.clip(1 - ((ys - mouth[1] - 6 * f) / (17 * f + 1)) ** 2, 0, 1)) + 0.1)
        self.sauce.paint(im)
        if t > self.chew:
            self._smudge(im, pose, k, t)
        self._hearts(im, t, self.happy, [(0.15, 300, 1230, 30, 0), (0.42, 365, 1140, 42, 1), (0.72, 445, 1190, 24, 2), (0.98, 385, 1260, 34, 3), (1.22, 280, 1180, 28, 4)], self.neck[0])

    def _smudge(self, im, pose, k, t):
        s = self.sauce
        s.start()
        for x, y, r in ((18, 60, 7.5), (57, 58, 8.5)):
            c = toon.head_point(pose["neck"], pose["tilt"], v(x, y), k)
            ys = np.arange(int(c[1] - r), int(c[1] + r) + 1)
            s.run(ys, np.full(len(ys), c[0]), np.sqrt(np.clip(r * r - (ys - c[1]) ** 2, 0, None)) + 0.1)
        s.paint(im)

    # ---- the climb
    def _plan_climb(self, wait, reaction):
        if self.how == "none":
            raise SystemExit("the climb needs the food without its background: use a photo on a plain background, a transparent PNG, or pip install rembg. The drip works with any photo.")
        self._place((288, 70, 1050, 770), 0.0 if self.food.width / self.food.height > 1 else 0.3)
        self.hold = max(0.0, wait - 1.35)                # hangs on the edge for as long as the line lasts
        self.wait_at = 3.0
        self.bite, self.speak = 6.24 + self.hold, 7.42 + self.hold
        self.end = self.speak + max(2.0, reaction + 0.7)
        a, h = self.solid, self.food.height
        rows = range(int(h * 0.18), int(h * 0.62))
        left = {y: int(a[y].argmax()) for y in rows if a[y].any()}
        want = [y for y in left if 380 <= y + self.fy <= 640] or list(left)
        y = min(want, key=lambda q: left[q] + 0.35 * abs(q + self.fy - 500))
        self.at = v(self.fx + left[y] + 24, self.fy + y)
        self.eaten = self._bitten(left[y] - 6, y, float(np.clip(h * 0.19, 62, 112)))
        rnd = np.random.default_rng(11)
        inside = np.asarray(self.food)[max(0, y - 60):y + 60, left[y] + 10:left[y] + 130]
        pick = inside[inside[..., 3] > 200][:, :3]
        self.crumbs = []
        for _ in range(34):
            an, sp = math.radians(rnd.uniform(-150, -10)), rnd.uniform(260, 880)
            c = pick[rnd.integers(len(pick))] if len(pick) else (200, 140, 70)
            self.crumbs.append((self.at + v(rnd.uniform(-30, 40), rnd.uniform(-60, 60)), v(math.cos(an) * sp * 0.8, math.sin(an) * sp), rnd.uniform(4, 10), tuple(int(q) for q in c), rnd.uniform(0, 0.05)))

    def _bitten(self, cx, cy, r):
        a = np.asarray(self.food).astype(float)
        yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
        d = np.hypot(xx - cx, (yy - cy) / 0.93) - r
        for an in range(-84, 90, 24):
            q = math.radians(an)
            d = np.minimum(d, np.hypot(xx - cx - (r - 4) * math.cos(q), yy - cy - (r - 4) * 0.93 * math.sin(q)) - r * 0.23)
        rnd = np.random.default_rng(5)
        noise = np.asarray(Image.fromarray(rnd.integers(0, 255, a.shape[:2], np.uint8)).filter(ImageFilter.GaussianBlur(1.6))).astype(float)
        noise = (noise - noise.mean()) / (noise.std() + 1e-6)
        wide = 15 + 2.4 * noise
        rim = np.clip((wide - d) / 3, 0, 1) * (d > 0)
        soft = np.asarray(self.food.convert("RGB").filter(ImageFilter.GaussianBlur(14))).astype(float)
        crumb = soft * 0.45 + np.array([240, 212, 160]) * 0.55 + noise[..., None] * 8        # the soft inside
        crumb *= (1.04 - 0.34 * np.clip(1 - d / 8, 0, 1))[..., None]
        a[..., :3] = a[..., :3] * (1 - rim[..., None]) + crumb * rim[..., None]
        a[..., 3] *= np.clip(d + 0.5, 0, 1)
        return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")

    def _climber(self, t):
        """The person at every moment of the climb. Times are of the climb without its extra hold."""
        J1, A1, LD, J2, GR, H1, SL, H2, KN, WU, LU, CH, PB, HP = 1.02, 1.27, 1.52, 2.50, 2.80, 3.45, 4.15, 4.42, 5.10, 5.62, 6.10, 6.24, 6.52, 7.38
        gnd, tr = FLOOR - 4, _keys
        reach = self.at - toon.head_point(v(0, 0), 8, v(toon.MOUTH[0] + 6, toon.MOUTH[1] + 8), 1.0)     # where the neck goes to bite
        hip = v(np.clip(reach[0] - 116, 120, 330), 672)
        lean = reach - hip
        kneel = v(np.clip(hip[0] - 74, 96, 200), 690)
        pel = tr(t, [(0, (262, 1594)), (0.62, (262, 1594), "io"), (0.92, (252, 1690), "io"), (J1, (252, 1690), "lin"), (J1 + 0.07, (250, 1575), "in"), (A1, (236, 1345), "out"), (LD, (240, 1590), "in"),
                     (LD + 0.10, (244, 1694), "out"), (LD + 0.42, (248, 1590), "io"), (1.98, (248, 1590), "lin"), (2.28, (238, 1706), "io"), (J2, (238, 1710), "lin"), (J2 + 0.07, (232, 1560), "in"),
                     (GR, (182, 1150), "out"), (GR + 0.12, (176, 1200), "out"), (H1, (176, 1196), "io"), (H1 + 0.30, (174, 1040), "bk"), (SL - 0.02, (174, 1046), "lin"), (SL + 0.10, (176, 1098), "out"),
                     (H2 - 0.02, (176, 1090), "io"), (H2 + 0.26, (172, 868), "bk"), (4.80, (168, 862), "lin"), (KN, kneel, "io"), (WU, kneel, "lin"), (WU + 0.30, kneel + v(-16, 2), "io"), (LU, kneel + v(-18, 2), "lin"),
                     (CH - 0.03, hip + v(-6, 0), "in"), (CH + 0.06, hip, "out"), (PB, kneel, "bk"), (HP, kneel, "lin"), (HP + 0.14, kneel + v(0, -14), "out"), (HP + 0.30, kneel, "in")])
        nk = tr(t, [(0, (4, -160)), (0.62, (4, -160), "io"), (0.92, (52, -140), "io"), (J1, (52, -140), "lin"), (J1 + 0.10, (8, -176), "out"), (A1, (4, -166), "out"), (LD, (4, -162), "in"),
                    (LD + 0.10, (40, -132), "out"), (LD + 0.42, (4, -160), "io"), (1.98, (4, -160), "lin"), (2.28, (56, -134), "io"), (J2, (58, -132), "lin"), (J2 + 0.10, (6, -182), "out"), (GR, (2, -172), "out"),
                    (H1, (2, -166), "io"), (4.80, (10, -160), "io"), (KN, (16, -156), "io"), (WU, (16, -156), "lin"), (WU + 0.30, (-6, -158), "io"), (LU, (-8, -158), "lin"), (CH - 0.03, lean, "in"), (CH + 0.06, lean + v(4, 4), "out"),
                    (PB, (6, -156), "bk"), (HP, (8, -156), "lin"), (HP + 0.14, (6, -164), "out"), (HP + 0.30, (8, -155), "in")])
        tilt = float(tr(t, [(0, 0), (0.35, -9, "io"), (0.62, -9, "lin"), (0.92, -14, "io"), (A1, -12, "io"), (LD, -2, "io"), (LD + 0.10, 12, "out"), (LD + 0.42, 2, "io"), (1.98, -10, "io"), (J2, -16, "io"), (GR, -12, "io"),
                            (H1, -8, "io"), (H1 + 0.30, 4, "io"), (SL, 4, "lin"), (SL + 0.10, -10, "out"), (H2 + 0.26, 2, "io"), (KN, 6, "io"), (WU, 6, "lin"), (WU + 0.30, -16, "io"), (LU, -18, "lin"), (CH - 0.03, 8, "in"),
                            (CH + 0.06, 11, "out"), (PB, 4, "io"), (HP, 4, "lin"), (HP + 0.2, -8, "io")]))
        sway = 0.0
        if t < 0.62:
            pel = pel + v(0, -8 * abs(math.sin(t * 9.5)) * ease(part(t, 0.0, 0.2)))
        if 2.28 < t < J2:
            pel = pel + v(2.4 * math.sin(t * 62), 0)
        if GR < t < H1 + 0.3:
            sway = 34 * math.cos((t - GR) * 7.2) * math.exp(-(t - GR) * 1.2) * (1 - ease(part(t, H1, H1 + 0.3)))
            pel = pel + v(sway * 0.55, 0)
        if H1 + 0.3 < t < SL:
            pel = pel + v(0, 3 * math.sin(t * 24))
        c = math.sin((t - PB) * 2 * math.pi * 3.4) if PB < t < HP else 0.0
        if t > HP + 0.3:
            nk = nk + v(3 * math.sin((t - HP) * 5), 0)
            tilt += 3 * math.sin((t - HP) * 5)
        Q, N = pel, pel + nk + v(0, 3 * abs(c))
        hands, edge = {}, BAR0 + 2
        for i, k in enumerate("LR"):
            g, s = -1 if k == "L" else 1, N + v(-54 if k == "L" else 54, 24)
            hold = v((82, 268)[i], edge + 12)
            crouch = s + (v(-150, 78) if k == "L" else v(-120, 96))
            if t < GR:
                at = tr(t, [(0, s + v(g * 34, 60)), (0.62, s + v(g * 36, 58), "lin"), (0.92, crouch, "io"), (J1, crouch, "lin"), (A1 - 0.06, s + v(-70, 50) if k == "L" else v(258, 992), "out"),
                            (A1 + 0.06, s + v(-80, 20) if k == "L" else v(258, 1000), "lin"), (LD, s + v(g * 92, -30), "io"), (LD + 0.10, s + v(g * 72, 92), "out"), (LD + 0.42, s + v(g * 24, 134), "io"),
                            (1.98, s + v(g * 22, 132), "lin"), (2.28, crouch, "io"), (J2, crouch + v(-6, -10), "lin"), (GR, hold, "out")])
                fist = t <= 0.62
                h = dict(at=at, kind="fist" if fist else "open" if t < LD + 0.2 or t > 1.98 else "rest", bend=1 if k == "L" else -1, layer=1 if k == "L" and not A1 - 0.2 < t < A1 + 0.15 else 0)
                if fist:
                    h.update(way=-90, layer=1)
                if t > J2 + 0.05:
                    h.update(layer=0, bend=-1 if k == "L" else 1)
                elif k == "R" and J1 + 0.05 < t < LD - 0.05:
                    h.update(bend=1)
            elif t < 4.80:
                u = ease(part(t, H2 + 0.02, H2 + 0.26))
                side = (1 if k == "L" else -1) * (1 if N[1] < 1000 else -1)
                h = dict(at=hold + v(u * (8 if k == "L" else -14), -u * 42), kind="rest" if u > 0.5 else "fist", way=(180 if k == "L" else 0) if u > 0.5 else -90, bend=side, layer=1 if N[1] < 900 else 0)
            else:
                rest, behind = v(kneel[0] + (-38 if k == "L" else 64), 716), s + (v(-122, 52) if k == "L" else v(-150, 30))
                cheer = N + v(-36, 84) if k == "L" else rest
                at = tr(t, [(4.80, hold + v(8 if k == "L" else -14, -42)), (KN, rest, "io"), (WU, rest, "lin"), (WU + 0.28, behind, "io"), (CH + 0.06, behind + v(-10, -24), "lin"), (PB, rest, "io"), (HP - 0.02, rest, "lin"), (HP + 0.18, cheer, "bk")])
                h = dict(at=at, kind="rest", bend=1 if k == "L" else -1, layer=1 if k == "L" else 0)
                if 4.95 < t < WU or PB <= t:
                    h["way"] = 90
                if WU + 0.05 < t < PB - 0.08:
                    h.update(kind="open", bend=1, way=None)
                if k == "L" and t > HP + 0.03:
                    h.update(kind="thumb", way=0, layer=2)
            hands[k] = h
        feet = {}
        for i, k in enumerate("LR"):
            x = (226, 296)[i]
            if t < J1 or LD - 0.02 <= t < J2:
                at, way = v(x, gnd), 0.0
            elif t < LD:
                u = part(t, J1, LD)
                at, way = v(x - 10, min(gnd, Q[1] + 178 + 12 * i - 18 * math.sin(math.pi * u))), 38 * math.sin(math.pi * u)
            elif t < GR + 0.02:
                u = part(t, J2, GR)
                at, way = v(Q[0] + (34 if i else -30) - 30 * u, min(gnd, Q[1] + 182 - 26 * i * u)), 46 * ease(u * 3)
            else:
                kick = math.sin((t - H1) * 15 + (0 if i == 0 else math.pi))
                f = ease(part(t, H1 - 0.1, H1 + 0.1)) * (1 - ease(part(t, H1 + 0.35, H1 + 0.6))) + ease(part(t, SL, SL + 0.1)) * (1 - ease(part(t, H2 + 0.3, H2 + 0.45)))
                at, way = v(Q[0] + (26 if i else -26) + sway * 1.1 + kick * 20 * f, Q[1] + 180 - 14 * i - max(0, kick) * 46 * f), 44 - 18 * kick * f
                t0, t1 = (4.62, 5.04) if i else (4.80, KN + 0.06)
                if t > t0:
                    u = ease(part(t, t0, t1))
                    at, way = at * (1 - u) + v(kneel[0] - (42 if i else 80), 706) * u + v(-26, -22) * math.sin(math.pi * u), way * (1 - u) + 82 * u
            feet[k] = dict(at=at, way=way, bend=-1)
        up = (0.6, -0.9)
        if t < LD:
            face = dict(mouth="smile", look=up) if t < 0.62 or J1 < t < A1 + 0.04 else dict(mouth="grit", look=up) if t < J1 else dict(mouth="o", look=(0.4, -0.2))
        elif t < GR:
            face = dict(mouth="closed", eyes="shut") if t < LD + 0.24 else dict(mouth="closed", look=up) if t < 1.98 else dict(mouth="grit", look=up)
        elif t < SL:
            face = dict(mouth="smile", look=up) if t < H1 else dict(mouth="grit", look=up)
        elif t < 4.80:
            face = dict(mouth="grit", look=(0.7, -0.4)) if t > SL + 0.16 else dict(mouth="o", look=(0.3, 0.6))
        elif t < WU:
            face = dict(mouth="smile", look=(0.9, 0.1), eyes="shut" if 5.34 < t < 5.42 else "open")
        elif t < CH:
            face = dict(mouth="bite", jaw=0.12 + 0.88 * ease(part(t, WU + 0.02, WU + 0.30)), look=(0.9, 0.1))
        elif t < HP:
            face = dict(mouth="closed", chew=0.72 + 0.28 * c, eyes="shut" if t < PB else "open" if t < 6.98 else "happy", look=(0.2, 0))
        else:
            face = dict(mouth="smile", eyes="happy")
        return dict(neck=N, pelvis=Q, tilt=tilt, hands=hands, feet=feet, face=face, k=1.0)

    def _clock(self, t):
        """Real time to climb time: the hang is as long as the line spoken there."""
        a, b = 3.0, 3.45
        return t if t < a else a + (t - a) * (b - a) / (b - a + self.hold) if t < b + self.hold else t - self.hold

    def _frame_climb(self, im, t):
        c, CH = self._clock(t), 6.24
        pose = self._climber(c)
        talk = self._talk(t)
        if talk > 0.1 and (c < 4.5 or c > 7.38):
            pose["face"] = {**pose["face"], "mouth": "smile", "jaw": 0.8 * talk}
        elif pose["face"]["mouth"] == "smile":
            pose["face"]["jaw"] = 0.15
        lift = max(0, 1594 - pose["pelvis"][1])
        if c < 3.1:
            self._ground(im, 262, 1808, 190 / (1 + lift / 220))
        for t0, n in ((1.02, 4), (1.52, 6), (2.50, 6)):
            self._puff(im, 255, 1806, part(c, t0, t0 + 0.4), n)
        d = ImageDraw.Draw(im)
        for at, vel, r, col, late in self.crumbs:
            u = c - CH - late
            if 0 < u < 1.5:
                p = at + vel * u + v(0, 1050 * u * u)
                d.ellipse((p[0] - r, p[1] - r * 0.7, p[0] + r, p[1] + r * 0.7), fill=col)
        self._person(im, pose, 0, H)
        mouth = pose["face"]
        if 6.10 < c < CH and mouth["mouth"] == "bite":       # the edge of the food goes in between the teeth
            m = toon.head_point(pose["neck"], pose["tilt"], v(toon.MOUTH[0] + 5, toon.MOUTH[1] + 12), 1.0)
            hole = Image.new("L", (W, H), 0)
            ImageDraw.Draw(hole).ellipse((m[0] - 30, m[1] - 24, m[0] + 34, m[1] + 24), fill=255)
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            lay.paste(self.food, (self.fx, self.fy))
            lay.putalpha(Image.fromarray(np.minimum(np.asarray(hole), np.asarray(lay.getchannel("A")))))
            im.paste(lay, (0, 0), lay)
        d = ImageDraw.Draw(im)
        if CH + 0.02 < c < CH + 0.22:
            u = part(c, CH + 0.02, CH + 0.22)
            for an in (-150, -118, -86, -54, -22):
                q = v(math.cos(math.radians(an)), math.sin(math.radians(an)))
                a, b = self.at + q * (120 + 90 * u), self.at + q * (165 + 110 * u - 60 * u * u)
                d.line((*a, *b), fill=self.accent, width=int(9 * (1 - u)) + 2)
        x = max(60, pose["neck"][0] - 40)
        self._hearts(im, t, self.speak, [(0.10, x - 40, 330, 20, 0), (0.34, x + 60, 260, 28, 1), (0.62, x, 200, 17, 2), (0.9, x + 100, 340, 22, 3)], None, 80)

    # ---- shared
    def _person(self, im, pose, y0, y1):
        xs = [pose["neck"][0], pose["pelvis"][0]]
        ys = [pose["neck"][1] - 240 * pose["k"], pose["pelvis"][1] + (120 if pose.get("sit") else 40) * pose["k"]]
        for q in [*pose["hands"].values(), *pose["feet"].values()]:
            xs.append(q["at"][0])
            ys += [q["at"][1] - 60, q["at"][1] + 80]
        x0, x1 = int(max(0, min(xs) - 260)), int(min(W, max(xs) + 260))
        y0, y1 = int(max(y0 - 40, min(ys), 0)), int(min(H, max(ys)))
        o = v(-x0, -y0)
        move = lambda d: {s: {**q, "at": q["at"] + o} for s, q in d.items()}      # noqa: E731
        lay = toon.draw((x1 - x0, y1 - y0), {**pose, "neck": pose["neck"] + o, "pelvis": pose["pelvis"] + o, "hands": move(pose["hands"]), "feet": move(pose["feet"])}, self.who)
        im.paste(lay, (x0, y0), lay)

    def _ground(self, im, x, y, wide):
        lay = Image.new("L", (int(wide * 2 + 60), 80), 0)
        ImageDraw.Draw(lay).ellipse((30, 24, lay.width - 30, 56), fill=95)
        im.paste(mix(self.accent, (40, 10, 20), 0.5), (int(x - lay.width / 2), int(y - 40)), lay.filter(ImageFilter.GaussianBlur(7)))

    def _puff(self, im, x, y, u, n):
        if 0 < u < 1:
            d = ImageDraw.Draw(im, "RGBA")
            for i in range(n):
                for s in (-1, 1):
                    q, r = x + s * (40 + i * 16 + 70 * (1 - (1 - u) ** 2) * (0.5 + i * 0.16)), (9 + 4 * (i % 3)) * (1 - u)
                    d.ellipse((q - r, y - 14 * u * (i % 3) - r, q + r, y - 14 * u * (i % 3) + r), fill=(255, 255, 255, int(210 * (1 - u))))

    def _hearts(self, im, t, t0, rows, person=None, rise=120):
        for late, x, y, r, ph in rows:
            u = (t - t0 - late) / 1.5
            if 0 < u < 1:
                if person is not None:                  # on the free side of the person
                    x = x if person > 520 else 1090 - x
                s = r * back(part(u, 0, 0.22), 3) * (1 - ease(part(u, 0.78, 1)))
                if s > 1:
                    pen = toon.Pen(120, 120, 3)
                    pen.shape(heart(60, 60, s), (220, 40, 56), 0)
                    lay = pen.done()
                    im.paste(lay, (int(x + 14 * math.sin(u * 5 + ph) - 60), int(y - rise * ease(u) - 60)), lay)

    def frame(self, i):
        t = i / FPS
        off = int(round(OFF * (1 - ease(part(t, 0, 0.42))) ** 1.4)) if t < 0.42 else 0
        im = self.bg.crop((0, OFF, W, OFF + H))
        climb = self.idea == "climb"
        c = self._clock(t) if climb else t
        if self.food is not None:
            dip = 11 * damp(c, 2.80, 20, 5) + 6 * damp(c, 3.45, 22, 6) + 6 * damp(c, 4.42, 22, 6) if climb else 0
            rock = (2.6 * damp(c, 2.80, 17, 3.6) + 3.6 * damp(c, 6.24, 20, 4.2) if climb else 0) + 1.4 * damp(c, 0.12, 13, 3)
            im.paste((96, 48, 20), (0, int(self.shadow_at + dip)), self.shadow)
            f = self.eaten if climb and c >= 6.24 else self.food
            if abs(rock) > 0.04:
                pad = Image.new("RGBA", (f.width + 80, f.height + 40), (0, 0, 0, 0))
                pad.paste(f, (40, 40))
                f = pad.rotate(-rock, Image.BICUBIC, center=(pad.width / 2, pad.height))
                im.paste(f, (self.fx - 40, int(self.fy - 40 + dip)), f)
            else:
                im.paste(f, (self.fx, int(self.fy + dip)), f)
        getattr(self, "_frame_" + self.idea)(im, t)
        pay = self.bite if climb else self.land
        u = part(t, pay + 0.10, pay + 0.42)              # the heart under the top post fills when it lands
        pen = toon.Pen(120, 120, 3)
        p = heart(60, 60, 27 * (1 + 0.85 * math.sin(math.pi * u) * (1 - u)))
        if t > pay + 0.12:
            pen.shape(p, (222, 40, 60), 0)
        else:
            pen.line(np.vstack([p, p[:2]]), 5.6, INK)
        lay = pen.done()
        im.paste(lay, (12, BAR0 + 54 - 60), lay)
        if off:
            up = Image.new("RGB", (W, H))
            up.paste(self.bg.crop((0, OFF - off, W, OFF)), (0, 0))
            up.paste(im, (0, off))
            im = up
        return im


def _keys(t, keys):
    """The value at t between (time, value, how) marks. how: io soft, in speeds up, out slows down, bk overshoots, lin steady."""
    if t <= keys[0][0]:
        return np.array(keys[0][1], float)
    for a, b in zip(keys, keys[1:]):
        if t <= b[0]:
            u = (t - a[0]) / (b[0] - a[0])
            u = {"io": ease(u), "in": u * u, "out": 1 - (1 - u) ** 2, "lin": u, "bk": back(u, 2.2)}[b[2]]
            x, y = np.array(a[1], float), np.array(b[1], float)
            return x + (y - x) * u
    return np.array(keys[-1][1], float)


# ---------- sound: every note and noise is made here, nothing is downloaded ----------
class Sound:
    def __init__(self, seconds):
        self.n = int(seconds * SR)
        self.music, self.fx, self.voice = np.zeros((self.n, 2)), np.zeros((self.n, 2)), np.zeros(self.n)
        self.rnd = np.random.default_rng(3)

    def add(self, bus, x, at, gain=1.0, pan=0.0):
        i = int(at * SR)
        if i < 0 or i >= self.n:
            return
        x = x[:self.n - i] * gain
        bus[i:i + len(x), 0] += x * math.sqrt(1 - pan)
        bus[i:i + len(x), 1] += x * math.sqrt(1 + pan)

    def noise(self, d, lo, hi):
        x = self.rnd.standard_normal(int(d * SR))
        f = np.fft.rfft(x)
        w = np.fft.rfftfreq(len(x), 1 / SR)
        f *= 1 / (1 + (lo / np.maximum(w, 1)) ** 4) / (1 + (w / hi) ** 4)
        x = np.fft.irfft(f, len(x))
        return x / (np.abs(x).max() + 1e-9)

    def swish(self, d, lo, hi):
        t = _tt(d)
        return self.noise(d, lo, hi) * np.sin(np.pi * t / d) ** 2

    def crunch(self, d, many):
        x = np.zeros(int(d * SR))
        for _ in range(many):
            m = int(self.rnd.uniform(0.004, 0.022) * SR)
            i = int(self.rnd.beta(1.0, 2.6) * max(1, len(x) - m - 1))
            x[i:i + m] += self.noise((m + 1) / SR, self.rnd.uniform(700, 1800), self.rnd.uniform(3500, 9000))[:m] * np.exp(-np.arange(m) / (m * 0.28)) * self.rnd.uniform(0.4, 1)
        return x


def _tt(d):
    return np.arange(int(d * SR)) / SR


def _soft(x, a=0.004, b=0.02):
    x = np.array(x, float)
    i, j = max(1, int(a * SR)), max(1, int(b * SR))
    x[:i] *= np.linspace(0, 1, i)
    x[-j:] *= np.linspace(1, 0, j)
    return x


def _sweep(f):
    return np.sin(2 * np.pi * np.cumsum(f) / SR)


def _hz(m):
    return 440 * 2 ** ((m - 69) / 12)


def _bell(m, d=0.55):
    t, f = _tt(d), _hz(m)
    return _soft(np.sin(2 * np.pi * f * t) * np.exp(-t * 9) + 0.35 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t * 26))


def _bass(m, d=0.45):
    t, f = _tt(d), _hz(m)
    return _soft(sum(np.sin(2 * np.pi * f * k * t) * np.exp(-t * (6 + 3 * k)) / k for k in range(1, 7)), 0.002)


def _pop(f=500, d=0.09):
    t = _tt(d)
    return _soft(_sweep(f * (1 + 1.6 * t / d)) * np.exp(-t * 26), 0.002)


def _thud():
    t = _tt(0.22)
    return _soft(_sweep(62 + 70 * np.exp(-t * 45)) * np.exp(-t * 16), 0.002)


def _boing(k=1.0, d=0.4):
    t = _tt(d)
    return _soft(_sweep((150 + 260 * t / d) * k * (1 + 0.2 * np.sin(2 * np.pi * 17 * t) * np.exp(-t * 4))) * np.exp(-t * 5.5), 0.003, 0.05)


def _slide(a, b, d):
    t = _tt(d)
    return _soft(_sweep((a + (b - a) * t / d) * (1 + 0.02 * np.sin(2 * np.pi * 7 * t))), 0.04, 0.05)


CHORDS = [(41, (57, 60, 65)), (38, (57, 62, 65)), (43, (58, 62, 67)), (36, (58, 60, 64))]
TUNE = [77, 0, 76, 77, 81, 0, 77, 0, 74, 0, 77, 74, 69, 0, 72, 0, 74, 0, 76, 77, 79, 0, 74, 0, 72, 0, 74, 76, 72, 0, 0, 0]


def _tune(s, t0, t1, hush=None):
    """A light tune with bass, at 120 beats a minute. It holds its breath between the two times in `hush`."""
    b, t = 0, t0
    while t < t1 - 0.55:
        if not (hush and hush[0] <= t < hush[1]):
            low, chord = CHORDS[(b // 4) % 4]
            s.add(s.music, _bass(low + (7 if b % 2 else 0)), t, 0.42)
            for j, m in enumerate(chord):
                s.add(s.music, _bell(m), t + 0.25, 0.13, (-0.4, 0, 0.4)[j])
            hat = s.noise(0.07, 5000, 12000) * np.exp(-_tt(0.07) * 60)
            s.add(s.music, hat, t + 0.25, 0.10, 0.3)
            if b % 2:
                s.add(s.music, s.noise(0.12, 1300, 4200) * np.exp(-_tt(0.12) * 55), t, 0.16)
            for q in (0, 1):
                m = TUNE[(b * 2 + q) % 32]
                if m:
                    s.add(s.music, _bell(m, 0.6), t + q * 0.25, 0.24, 0.15)
        b, t = b + 1, t + 0.5
    for m in (41, 57, 60, 65, 69):
        s.add(s.music, _bass(m, 0.7) if m == 41 else _bell(m, 0.8), t, 0.24)


def _sounds(sc, s):
    fx = lambda x, at, g, pan=0.0: s.add(s.fx, x, at, g, pan)       # noqa: E731
    fx(s.swish(0.40, 700, 3000), 0, 0.12)
    fx(_pop(420), 0.40, 0.32)
    if sc.idea == "drip":
        _tune(s, 0.4, sc.end - 0.1)
        fall = sc.land - sc.leave - 0.1
        t = _tt(fall)
        fx(_soft(_sweep((860 - 600 * (t / fall) ** 1.3) * (1 + 0.018 * np.sin(2 * np.pi * 5 * t))) * (0.25 + 0.75 * t / fall), 0.25, 0.05), sc.leave + 0.1, 0.09)
        for k, at in enumerate((sc.land, sc.land + 0.26, sc.land + 0.53)):
            g = _tt(0.17)
            fx(_soft(_sweep((150 + 330 * (g / 0.17) ** 2) * (1.5 - 0.12 * k)) * np.sin(np.pi * g / 0.17) ** 0.7), at, 0.46)
        fx(_boing(1.2, 0.3), sc.off, 0.26)
        for k in range(2):
            fx(s.noise(0.13, 900, 3800) * np.exp(-_tt(0.13) * 30), sc.chew + 0.16 + k * 0.2, 0.22)
        for k, m in enumerate((89, 93, 96)):
            fx(_bell(m), sc.happy + k * 0.05, 0.18)
        for k, a in enumerate((0.15, 0.42, 0.72, 0.98, 1.22)):
            fx(_pop(620 + 60 * (k % 3), 0.08), sc.happy + a, 0.11, 0.3)
        return
    at = lambda c: c if c < 3.0 else c + sc.hold          # noqa: E731
    _tune(s, 0.4, sc.end - 0.1, (sc.bite - 0.75, sc.bite + 0.2))
    fx(_boing(1.0, 0.34), 1.02, 0.40)
    fx(_slide(620, 240, 0.24), 1.31, 0.10)
    fx(_thud(), 1.52, 0.8)
    fx(_boing(1.35), 2.50, 0.46)
    slap = s.noise(0.09, 700, 5000) * np.exp(-_tt(0.09) * 55)
    fx(slap, 2.80, 0.6, -0.2)
    fx(slap, 2.83, 0.5, 0.1)
    fx(_slide(280, 620, 0.30), at(3.45), 0.14)
    fx(_slide(560, 300, 0.13), at(4.13), 0.14)
    fx(_slide(300, 820, 0.32), at(4.42), 0.16)
    fx(_thud(), at(5.0), 0.5)
    fx(_bell(89), at(5.28), 0.10)
    t = _tt(0.6)
    fx(_soft(s.noise(0.6, 60, 420) * (0.25 + 0.75 * t / 0.6) * (0.55 + 0.45 * np.sin(2 * np.pi * 19 * t)), 0.05, 0.01), at(5.62), 0.34)
    fx(s.crunch(0.34, 42), at(6.24), 0.85)
    fx(_thud(), at(6.24), 0.6)
    fx(_pop(640), at(6.38), 0.32, -0.4)
    for k in range(5):
        fx(s.crunch(0.13, 10), at(6.57 + k * 0.147), 0.26 - 0.02 * k)
    for k, m in enumerate((81, 84, 89)):
        fx(_bell(m), at(7.38) + k * 0.05, 0.14)


def read_wav(path, tmp):
    """Any recording as one channel at 44.1 kHz, without the silence at its two ends."""
    out = Path(tmp) / f"in{abs(hash(str(path))) % 10 ** 8}.wav"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(SR), "-c:a", "pcm_s16le", str(out)], check=True)
    with wave.open(str(out)) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768.0
    loud = np.flatnonzero(np.abs(x) > max(0.012, 0.06 * np.abs(x).max())) if len(x) else []
    if not len(loud):
        return np.zeros(int(0.1 * SR))
    x = _soft(x[max(0, loud[0] - 900):loud[-1] + 2600], 0.01, 0.04)
    x = x * 0.16 / (np.sqrt((x[np.abs(x) > 0.02] ** 2).mean()) + 1e-6)
    return np.tanh(x * 1.1)


def _line(story, key, tmp):
    """The recording of a line: the person's own file, or a free voice. Empty text means no line."""
    d = story.get(key)
    d = d if isinstance(d, dict) else {"say": d}
    if d.get("audio"):
        return read_wav(d["audio"], tmp), "recording"
    if not str(d.get("say") or "").strip():
        return np.zeros(0), None
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "voiceover" / "scripts"))
    import voiceover
    vo, out = story.get("voice") or {}, Path(tmp) / f"{key}.wav"
    text, name = str(d["say"]), vo.get("voice") or ("woman" if story["idea"] == "drip" else "man")
    todo = voiceover.narrators.check_text(text)
    if todo:
        print(f"note: this line will be misread: {'; '.join(todo)}", flush=True)
    used, name = voiceover.speak_lines([text], name, "ar" if ARABIC.search(text) else "en", [out], float(vo.get("speed", 1.0)))
    return read_wav(out, tmp), {"route": used, "voice": name, **voiceover.RECORDS[used]}


def mix_down(sc, wait, reaction, out):
    s = Sound(sc.end)
    for x, at in ((wait, sc.wait_at), (reaction, sc.speak)):
        i = int(at * SR)
        x = x[:max(0, s.n - i)]
        s.voice[i:i + len(x)] += x
    _sounds(sc, s)
    k = int(0.12 * SR)
    env = np.sqrt(np.clip(_smooth(s.voice ** 2, k), 0, None))
    duck = _smooth(1 - 0.62 * np.clip(env / 0.05, 0, 1), k)[:, None]
    music = s.music * 0.055 / (np.sqrt((s.music ** 2).mean()) + 1e-9)
    y = music * duck + s.fx * 0.42 * (1 - (1 - duck) * 0.7) + s.voice[:, None] * 1.25
    j = int(0.25 * SR)
    y[-j:] *= np.linspace(1, 0, j)[:, None]
    y = np.tanh(y * 1.1)
    y *= 0.89 / np.abs(y).max()
    with wave.open(str(out), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((y * 32767).astype("<i2").tobytes())
    n = int(math.ceil(sc.end * FPS))
    e = env[np.minimum((np.arange(n) * SR / FPS).astype(int), s.n - 1)]
    return e / max(0.02, e.max())


def _smooth(x, k):
    c = np.cumsum(np.pad(x, (k // 2 + 1, k - k // 2), mode="edge"))
    return ((c[k:] - c[:-k]) / k)[:len(x)]


# ---------- make it ----------
def prepare(story, base="."):
    """The story with everything filled in, or a plain message about what is missing."""
    s = dict(story)
    if not s.get("food"):
        raise SystemExit("give the photo of the food: \"food\": \"photo.jpg\"")
    for k in ("food", "avatar"):
        if s.get(k):
            p = Path(s[k])
            s[k] = str(p if p.is_absolute() or p.exists() else Path(base) / p)
    if not Path(s["food"]).exists():
        raise SystemExit(f"no photo at {s['food']}")
    if s.get("idea") not in IDEAS:
        if s.get("idea"):
            raise SystemExit(f"idea must be one of: {', '.join(IDEAS)}")
        s["idea"] = suggest(s.get("about", ""))[0]
    hair = (s.get("who") or {}).get("hair_style")
    if hair and hair not in toon.HAIR:
        raise SystemExit(f"hair_style must be one of: {', '.join(toon.HAIR)}")
    sauce = str(s.get("sauce") or "auto")
    if sauce != "auto" and sauce not in SAUCES and not re.fullmatch(r"#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})", sauce):
        raise SystemExit(f"sauce must be auto, a colour like #5A2A18, or one of: {', '.join(SAUCES)}")
    text = " ".join(str(s.get(k)) for k in ("caption", "wait", "reaction", "about") if s.get(k))
    lang = s.get("lang") or ("ar" if ARABIC.search(text) else "en")
    s.setdefault("caption", CAPTION[lang])
    s["handle"] = str(s.get("handle") or "yourshop").lstrip("@")
    for k, d in zip(("wait", "reaction"), LINES[lang][s["idea"]]):
        s.setdefault(k, d)
    return s


_SCENE = None


def _load(args):
    global _SCENE
    _SCENE = Scene(*args)


def _paint(job):
    i, size = job
    im = _SCENE.frame(i)
    return (im.resize(size, Image.LANCZOS) if size else im).tobytes()


def sheet(story, out, moments=8):
    """Moments of the post on one picture, quickly and without sound."""
    sc = Scene(story)
    pay = sc.bite if sc.idea == "climb" else sc.land
    times = sorted({0.1, 0.9, pay * 0.38, pay * 0.62, pay * 0.85, pay - 0.05, pay + 0.35, sc.speak + 0.9})[:moments]
    ims = [sc.frame(int(t * FPS)).resize((270, 480), Image.LANCZOS) for t in times]
    big = Image.new("RGB", (4 * 276 - 6, 2 * 486 - 6), (255, 255, 255))
    for n, im in enumerate(ims):
        big.paste(im, (n % 4 * 276, n // 4 * 486))
    big.save(out, quality=92)
    return {"out": str(out), "seconds": round(sc.end, 2), "moments": [round(t, 2) for t in times], "food": sc.how, "sauce": getattr(sc, "sauce_name", None)}


def render(story, out, draft=False):
    from concurrent.futures import ProcessPoolExecutor
    with tempfile.TemporaryDirectory() as tmp:
        (wait, a), (reaction, b) = (_line(story, k, tmp) for k in ("wait", "reaction"))
        lens = len(wait) / SR, len(reaction) / SR
        sc = Scene(story, None, *lens)
        env = mix_down(sc, wait, reaction, Path(tmp) / "mix.wav")
        n = int(round(sc.end * FPS))
        size = (W // 2, H // 2) if draft else None
        w, h = size or (W, H)
        cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-", "-i", str(Path(tmp) / "mix.wav"),
               "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast" if draft else "medium", "-crf", "24" if draft else "18", "-pix_fmt", "yuv420p",
               "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", str(SR), "-c:a", "aac", "-b:a", "192k", "-t", f"{sc.end:.3f}", "-movflags", "+faststart", str(out)]
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        with ProcessPoolExecutor(max(1, min(8, os.cpu_count() or 1)), initializer=_load, initargs=((story, env, *lens),)) as pool:
            for buf in pool.map(_paint, [(i, size) for i in range(n)], chunksize=6):
                p.stdin.write(buf)
        p.stdin.close()
        if p.wait():
            raise SystemExit("FFmpeg could not write the video")
    res = {"out": str(out), "seconds": round(sc.end, 2), "size": f"{w}x{h}", "idea": sc.idea, "food": sc.how, "sauce": getattr(sc, "sauce_name", None),
           "payoff_at": round(sc.bite if sc.idea == "climb" else sc.land, 2), "reaction_at": round(sc.speak, 2)}
    made = [x for x in (a, b) if isinstance(x, dict)]
    if made:                                         # a machine voice: QA asks for the AI label
        rec = {"ai_generated": True, "file": Path(out).name, **made[-1]}
        Path(str(out) + ".ai.json").write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
        res["ai_voice"] = made[-1]["route"]
    return res


EXAMPLE = {"idea": "drip", "food": "photo.jpg", "handle": "yourshop", "caption": "wait for it", "wait": "Wait for it.", "reaction": "Mmm. That is so good.",
           "voice": {"voice": "woman"}, "sauce": "auto", "colors": {"accent": "#C8363B", "top": "#FFF3D6"}, "who": {"hair_style": "long"}}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    i = sub.add_parser("ideas")
    i.add_argument("--about", default="", help="the dish, in a few words")
    e = sub.add_parser("example")
    e.add_argument("--out", required=True)
    for name in ("sheet", "render"):
        s = sub.add_parser(name)
        s.add_argument("story")
        s.add_argument("--out", required=True)
        if name == "render":
            s.add_argument("--draft", action="store_true", help="half size, faster")
    a = ap.parse_args(argv)
    if a.cmd == "ideas":
        res = [{"idea": k, **{x: IDEAS[k][x] for x in ("en", "ar", "say_en", "say_ar", "fits")}} for k in suggest(a.about)]
    elif a.cmd == "example":
        Path(a.out).write_text(json.dumps(EXAMPLE, ensure_ascii=False, indent=1), encoding="utf-8")
        res = {"out": a.out}
    else:
        story = prepare(json.loads(Path(a.story).read_text(encoding="utf-8")), Path(a.story).parent)
        if a.cmd == "sheet":
            res = sheet(story, a.out)
        elif not shutil.which("ffmpeg"):
            raise SystemExit("FFmpeg is needed: see install/check.py")
        else:
            res = render(story, a.out, a.draft)
    print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
