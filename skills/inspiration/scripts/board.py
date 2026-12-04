#!/usr/bin/env python3
"""Content Studio inspiration boards: references, palettes and a moodboard image. Free, no keys.

  board.py arena "arabic typography poster" --out refs.json [--channels 3] [--per 12]
        public Are.na channels and their image blocks (for looking, never for reuse)
  board.py palette img1.jpg img2.png ... [--n 6]           main colours, with text-contrast pairs
  board.py make img1.jpg img2.jpg ... --out board.jpg [--title "..."] [--n 6]
        a private moodboard: the pictures in a grid with the extracted palette under them

Pinterest, Behance and Dribbble have no free open search API: use web search for links, or the
user's screenshots and board links, then run `palette` and `make` on the screenshots.
"""
import argparse
import json
import os
import math
import urllib.parse
import urllib.request
from pathlib import Path

UA = "ContentStudio/0.20 (free and open plugin for Claude)"


def _j(url, opener=None):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with (opener or urllib.request.urlopen)(req, timeout=30) as r:
        return json.loads(r.read())


def arena(q, channels=3, per=12, opener=None):
    """Public Are.na channels for a query, with their image blocks."""
    found = _j("https://api.are.na/v2/search/channels?" + urllib.parse.urlencode({"q": q, "per": max(channels * 2, 6)}), opener)
    chans = [c for c in found.get("channels", []) if c.get("status") != "private" and (c.get("length") or 0) > 0][:channels]
    out = {"query": q, "channels": [], "refs": []}
    for c in chans:
        slug = c.get("slug")
        owner = (c.get("user") or {}).get("slug")
        out["channels"].append({"title": c.get("title"), "url": f"https://www.are.na/{owner}/{slug}" if owner else f"https://www.are.na/channel/{slug}",
                                "blocks": c.get("length")})
        contents = _j(f"https://api.are.na/v2/channels/{slug}/contents?" + urllib.parse.urlencode({"per": per}), opener).get("contents", [])
        for b in contents:
            img = (b.get("image") or {})
            src = ((img.get("display") or img.get("large") or img.get("original") or {}).get("url"))
            if not src:
                continue
            out["refs"].append({"kind": "inspiration", "image": src, "title": b.get("title") or b.get("generated_title") or "",
                                "source_url": (b.get("source") or {}).get("url") or f"https://www.are.na/block/{b.get('id')}",
                                "channel": c.get("title"), "via": "Are.na"})
    return out


def _rgb_hex(c):
    return "#%02x%02x%02x" % tuple(int(x) for x in c[:3])


def lum(hexc):
    h = hexc.lstrip("#")
    ch = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    ch = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in ch]
    return 0.2126 * ch[0] + 0.7152 * ch[1] + 0.0722 * ch[2]


def contrast(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return round((la + 0.05) / (lb + 0.05), 2)


def palette(paths, n=6):
    from PIL import Image
    pixels = []
    for p in paths:
        im = Image.open(p).convert("RGB")
        im.thumbnail((160, 160))
        raw = im.tobytes()
        pixels.extend(zip(raw[0::3], raw[1::3], raw[2::3]))
    if not pixels:
        return {"colors": [], "pairs": []}
    side = int(math.ceil(math.sqrt(len(pixels))))
    canvas = Image.new("RGB", (side, side))
    canvas.putdata(pixels + [pixels[-1]] * (side * side - len(pixels)))
    q = canvas.quantize(colors=max(2, n), method=Image.Quantize.MEDIANCUT)
    pal = q.getpalette()[: max(2, n) * 3]
    counts = sorted(q.getcolors(), reverse=True)
    colors = []
    for count, idx in counts:
        hx = _rgb_hex(pal[idx * 3: idx * 3 + 3])
        if hx not in [c["hex"] for c in colors]:
            colors.append({"hex": hx, "share": round(count / (side * side), 3)})
    colors = colors[:n]
    pairs = []
    for i, a in enumerate(colors):
        for b in colors[i + 1:]:
            r = contrast(a["hex"], b["hex"])
            if r >= 4.5:
                pairs.append({"text": a["hex"] if lum(a["hex"]) < lum(b["hex"]) else b["hex"],
                              "background": b["hex"] if lum(a["hex"]) < lum(b["hex"]) else a["hex"], "contrast": r})
    pairs.sort(key=lambda p: -p["contrast"])
    return {"colors": colors, "pairs": pairs[:4]}


def _font(size):
    """A cached free brand font if one is there, else Pillow's default."""
    from PIL import ImageFont
    cache = Path(os.environ.get("CS_CACHE", Path.home() / ".cache" / "content-studio")) / "fonts"
    for pat in ("readex*.ttf", "ReadexPro*.ttf", "*.ttf"):
        for f in sorted(cache.glob(pat)) if cache.exists() else []:
            try:
                return ImageFont.truetype(str(f), size)
            except OSError:
                continue
    try:
        return ImageFont.load_default(size)
    except TypeError:
        return ImageFont.load_default()


def make(paths, out, title="", n=6, width=1080):
    from PIL import Image, ImageDraw
    pal = palette(paths, n)
    cols = 3 if len(paths) > 4 else 2
    cell = (width - (cols + 1) * 16) // cols
    rows = math.ceil(len(paths) / cols)
    top = 90 if title else 16
    height = top + rows * (cell + 16) + 140
    board = Image.new("RGB", (width, height), "#f4ecdc")
    d = ImageDraw.Draw(board)
    if title:
        d.text((16, 22), title, fill="#1f1a14", font=_font(40))
    for i, p in enumerate(paths):
        im = Image.open(p).convert("RGB")
        s = min(im.width, im.height)
        im = im.crop(((im.width - s) // 2, (im.height - s) // 2, (im.width + s) // 2, (im.height + s) // 2)).resize((cell, cell))
        board.paste(im, (16 + (i % cols) * (cell + 16), top + (i // cols) * (cell + 16)))
    y = top + rows * (cell + 16) + 10
    sw = (width - 32) // max(1, len(pal["colors"]))
    for i, c in enumerate(pal["colors"]):
        d.rectangle((16 + i * sw, y, 16 + (i + 1) * sw - 6, y + 80), fill=c["hex"])
        d.text((20 + i * sw, y + 88), c["hex"].upper(), fill="#1f1a14", font=_font(20))
    board.save(out, quality=90)
    return {"out": str(out), "palette": pal}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("arena")
    a.add_argument("query")
    a.add_argument("--out", required=True)
    a.add_argument("--channels", type=int, default=3)
    a.add_argument("--per", type=int, default=12)
    p = sub.add_parser("palette")
    p.add_argument("images", nargs="+")
    p.add_argument("--n", type=int, default=6)
    m = sub.add_parser("make")
    m.add_argument("images", nargs="+")
    m.add_argument("--out", required=True)
    m.add_argument("--title", default="")
    m.add_argument("--n", type=int, default=6)
    x = ap.parse_args(argv)
    if x.cmd == "arena":
        r = arena(x.query, x.channels, x.per)
        Path(x.out).write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
        print(json.dumps({"channels": len(r["channels"]), "refs": len(r["refs"])}))
    elif x.cmd == "palette":
        print(json.dumps(palette(x.images, x.n), indent=1))
    else:
        print(json.dumps(make(x.images, x.out, x.title, x.n), ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
