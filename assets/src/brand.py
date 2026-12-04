"""Content Studio brand: palette, logo mark, outlined wordmarks (English and Arabic).

Run: python3 assets/src/brand.py   (writes assets/brand/*.svg and PNG renders)
"""
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "brand"
FONT = HERE / "ReadexPro-VF.ttf"

# ---- palette -------------------------------------------------------------
C = {
    "green": "#123A2C",   # Studio Green: primary dark, backgrounds, text on light
    "pine": "#1E5A45",    # surfaces on dark, secondary
    "leaf": "#3E7A5C",    # supporting green
    "mint": "#A9D8BE",    # light green for text on dark
    "cream": "#F6EFE1",   # light ground
    "paper": "#FFFBF3",   # lightest ground
    "saffron": "#D4651F", # signature accent (large text, shapes)
    "ember": "#B4501A",   # accent for small text and buttons on light (AA)
    "flame": "#F08A3C",   # accent on dark
    "gold": "#EDB44A",    # spark, highlights
    "ink": "#14231D",     # body text on light
}

_font = TTFont(FONT)
_blob = hb.Blob.from_file_path(str(FONT))
_face = hb.Face(_blob)


def text_path(text, size, weight=700, x=0.0, y=0.0, fill="#000", rtl=None, letter=0.0):
    """Shape text with HarfBuzz and return (svg <path>, advance width)."""
    hbf = hb.Font(_face)
    hbf.set_variations({"wght": weight})
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(hbf, buf, {"kern": True, "liga": True})
    upem = _face.upem
    scale = size / upem
    gs = _font.getGlyphSet(location={"wght": weight})
    order = _font.getGlyphOrder()
    pen = SVGPathPen(gs)
    cx = 0.0
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        name = order[info.codepoint]
        t = TransformPen(pen, (scale, 0, 0, -scale, x + (cx + pos.x_offset) * scale, y - pos.y_offset * scale))
        gs[name].draw(t)
        cx += pos.x_advance + letter * upem
    return f'<path fill="{fill}" d="{pen.getCommands()}"/>', cx * scale


def spark(cx, cy, r, fill, stroke=None, sw=0):
    k = r * 0.30
    pts = [(cx, cy - r), (cx + k, cy - k), (cx + r, cy), (cx + k, cy + k), (cx, cy + r), (cx - k, cy + k), (cx - r, cy), (cx - k, cy - k)]
    d = "M" + " L".join(f"{a:.1f},{b:.1f}" for a, b in pts) + " Z"
    st = f' stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round" paint-order="stroke"' if stroke else ""
    return f'<path d="{d}" fill="{fill}"{st}/>'


def mark_body(on_dark=False, outline=None):
    """The Spark Card: a post card (saffron header, three slides, one playing) with a gold spark."""
    cream = C["cream"]
    return f'''
  <defs><clipPath id="cardclip"><rect x="88" y="150" width="336" height="262" rx="44"/></clipPath></defs>
  <rect x="88" y="150" width="336" height="262" rx="44" fill="{cream}"/>
  <rect x="88" y="150" width="336" height="64" fill="{C['saffron']}" clip-path="url(#cardclip)"/>
  <circle cx="132" cy="182" r="9" fill="{cream}" opacity=".9"/><circle cx="160" cy="182" r="9" fill="{cream}" opacity=".6"/>
  <rect x="124" y="244" width="72" height="132" rx="18" fill="{C['leaf']}"/>
  <rect x="220" y="232" width="72" height="156" rx="18" fill="{C['gold']}"/>
  <path d="M245 287 L271 310 L245 333 Z" fill="{C['green']}"/>
  <rect x="316" y="244" width="72" height="132" rx="18" fill="{C['ember']}"/>
  {spark(396, 146, 70, C['gold'], outline, 14 if outline else 0)}'''


def mark_svg(bg=True, size=512):
    body = mark_body(outline=C["green"] if bg else None)
    back = ""
    if bg:
        back = f'''<defs><radialGradient id="glow" cx="30%" cy="20%" r="90%"><stop offset="0" stop-color="{C['pine']}"/><stop offset="1" stop-color="{C['green']}"/></radialGradient></defs>
  <rect width="512" height="512" rx="112" fill="url(#glow)"/>'''
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 512 512">{back}{body}\n</svg>\n'


def lockup(lang="en", dark=False):
    """Mark plus wordmark, horizontal. Text is outlined so it renders anywhere."""
    t1, t2 = (C["cream"], C["flame"]) if dark else (C["green"], C["saffron"])
    mark = f'<g transform="translate(0,0) scale(0.25)">{mark_body(outline=C["green"] if dark else None)}</g>'
    if lang == "en":
        p1, w1 = text_path("Content", 76, 500, 150, 96, t1, letter=-0.01)
        p2, w2 = text_path("Studio", 76, 700, 150 + w1 + 18, 96, t2, letter=-0.01)
        w = 150 + w1 + 18 + w2 + 8
    else:
        # RTL lockup: Arabic name to the left of the mark, read right to left
        p1, w1 = text_path("المحتوى", 70, 500, 0, 92, t1)
        p2, w2 = text_path("استوديو", 70, 700, w1 + 20, 92, t2)
        w = w1 + 20 + w2
        mark = f'<g transform="translate({w + 14},0) scale(0.25)">{mark_body(outline=C["green"] if dark else None)}</g>'
        w = w + 14 + 128
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w + 16:.0f}" height="128" viewBox="-8 0 {w + 16:.0f} 128">{mark}{p1}{p2}</svg>\n'


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "mark.svg").write_text(mark_svg(bg=False))
    (OUT / "app-icon.svg").write_text(mark_svg(bg=True))
    for lang in ("en", "ar"):
        for dark in (False, True):
            (OUT / f"logo-{lang}-{'dark' if dark else 'light'}.svg").write_text(lockup(lang, dark))
    print("wrote", sorted(p.name for p in OUT.glob("*.svg")))


if __name__ == "__main__":
    main()
