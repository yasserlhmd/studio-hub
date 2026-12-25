"""Looks: six ways to dress the same storyboard, all drawn by code (no stock pictures, no downloads).

Used by animate.py. A look changes the paper, the frame around the words, the small shapes and the way things move;
the words, colours and font stay the brand's. `LOOKS` holds the plain names people see when they choose.
"""
import math
import random
import re
import urllib.parse

LOOKS = {
    "clean": {"en": "Big words", "ar": "كلام كبير", "say_en": "Words fill the screen and move with the voice.", "say_ar": "الكلام يعبي الشاشة ويتحرك مع الصوت.",
              "fits": "tips, opinions, quick news"},
    "tiles": {"en": "Tiles", "ar": "مربعات", "say_en": "Neat boxes, one idea in each, like a modern app.", "say_ar": "مربعات مرتبة مثل التطبيقات، كل مربع فيه فكرة.",
              "fits": "features, offers, numbers, before and after"},
    "paper": {"en": "Cut paper", "ar": "قص ولصق", "say_en": "Torn paper and tape, moving like stop motion.", "say_ar": "ورق مقصوص ولاصق، ويتحرك مثل أفلام الكرتون القديمة.",
              "fits": "stories, food, kids, memories"},
    "docu": {"en": "Documentary", "ar": "وثائقي", "say_en": "A dark map table, slow camera, a line that travels between places.", "say_ar": "خريطة غامقة وكاميرا هادية وخط يمشي بين الأماكن.",
             "fits": "places, history, journeys, how something reached you"},
    "glass": {"en": "3D glass", "ar": "زجاج ثلاثي الأبعاد", "say_en": "A glass card floating between shiny balls.", "say_ar": "بطاقة زجاج تطفو بين كرات تلمع.",
              "fits": "launches, tech, premium products"},
    "doodle": {"en": "Hand drawn", "ar": "رسم باليد", "say_en": "Pen on a notebook, drawn while you watch.", "say_ar": "رسم بالقلم على دفتر، ينرسم جدامك.",
               "fits": "explaining, lessons, jokes"},
}

SIGNS = {  # words that point to a look; Arabic ones also match with a prefix such as ال or ب
    "tiles": "sale offer price feature features compare numbers app menu discount عرض عروض خصم سعر أسعار ميزة مميزات مقارنة أرقام تطبيق منيو",
    "paper": "food recipe recipes kids story memory memories bake bread family خبز أكل وصفة وصفات طفل أطفال قصة ذكريات مطعم عائلة",
    "docu": "history travel place country journey origin map city culture تاريخ سفر مكان بلد رحلة أصل مدينة تراث خريطة",
    "glass": "launch tech ai premium luxury product new phone إطلاق تقنية ذكاء فخم منتج جديد جهاز",
    "doodle": "explain how why lesson learn science mistake steps شرح ليش شلون كيف درس تعلم علم خطأ أخطاء خطوات",
    "clean": "opinion tip tips news quote رأي نصيحة نصائح خبر أخبار",
}


def suggest(about="", used=()):
    """Every look, best fit first. The last one used never leads, so a profile's videos do not all look the same."""
    words = re.findall(r"\w+", str(about).lower())
    ar = re.compile(r"[\u0600-\u06ff]")
    score = {k: sum(1 for s in v.split() for w in words if w == s or (ar.search(s) and len(s) > 2 and re.fullmatch("[وبلفك]?(ال|لل)?" + s, w))) for k, v in SIGNS.items()}
    usual = ["clean", "tiles", "paper", "doodle", "glass", "docu"]
    out = sorted(usual, key=lambda k: (-score[k], usual.index(k)))
    if used and out[0] == used[0]:
        out[0], out[1] = out[1], out[0]
    return out


def _rgb(h):
    h = h.lstrip("#")
    h = "".join(c * 2 for c in h) if len(h) in (3, 4) else h
    return [int(h[i:i + 2], 16) for i in (0, 2, 4)]


def mix(a, b, p):
    """Colour a with p (0 to 1) of colour b."""
    return "#%02x%02x%02x" % tuple(round(x + (y - x) * p) for x, y in zip(_rgb(a), _rgb(b)))


def _lum(h):
    v = [c / 255 for c in _rgb(h)]
    v = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in v]
    return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]


def contrast(a, b):
    x, y = sorted((_lum(a), _lum(b)), reverse=True)
    return (x + 0.05) / (y + 0.05)


def legible(c, bg, want=4.5):
    """The brand colour, moved only as far as it needs to be read on this background."""
    to = "#000000" if _lum(bg) > 0.18 else "#ffffff"
    for i in range(21):
        out = mix(c, to, i / 20)
        if contrast(out, bg) >= want:
            return out
    return to


def palette(look, th):
    """Background, ink and readable accents for a look, from the brand's own colours."""
    bg, ink = th["bg"][:7], th["ink"][:7]
    if look == "tiles":
        bg = mix(bg, "#000000" if _lum(ink) > _lum(bg) else "#ffffff", 0.35)
    elif look == "paper":
        bg, ink = mix("#e9dcc3", th["bg"][:7], 0.10), "#2a231b"
    elif look == "docu":
        bg, ink = mix(th["bg"][:7], "#0c0f10", 0.80 if _lum(bg) > 0.18 else 0.60), "#f3ecdc"
    elif look == "glass":
        bg = mix(bg, "#05070c", 0.45) if _lum(bg) < 0.18 else mix(bg, "#1b1f2a", 0.86)
        ink = "#ffffff"
    elif look == "doodle":
        bg, ink = "#fbf9f2", (th["bg"][:7] if _lum(th["bg"]) < 0.10 else "#23201c")
    face = {"tiles": mix(bg, ink, 0.09), "paper": "#fffdf7", "glass": mix(bg, "#ffffff", 0.18)}.get(look, bg)
    ink = legible(ink, face, 7)
    return {"bg": bg, "ink": ink, "face": face, "accent": legible(th["accent"][:7], face, 3.2), "accent2": legible(th["accent2"][:7], face, 3.2)}


def _torn(seed, n=26, rough=1.6):
    """A polygon with torn edges, in percent."""
    r = random.Random(seed)
    j = lambda: r.uniform(0, rough)  # noqa: E731
    pts = [(i * 100 / n, j()) for i in range(n + 1)] + [(100 - j() * 0.6, i * 100 / n) for i in range(1, n)]
    pts += [(100 - i * 100 / n, 100 - j()) for i in range(n + 1)] + [(j() * 0.6, 100 - i * 100 / n) for i in range(1, n)]
    return "polygon(" + ",".join(f"{x:.1f}% {y:.1f}%" for x, y in pts) + ")"


def _svg_url(svg):
    return "url(\"data:image/svg+xml," + urllib.parse.quote(svg, safe="/:=' <>") + "\")"


def _contours(w, h, ink):
    """Height lines around a few invented hills: a map feeling that claims to be no real place."""
    r = random.Random(11)
    out = []
    for cx, cy, size, rings in ((w * 0.22, h * 0.24, w * 0.55, 9), (w * 0.86, h * 0.47, w * 0.60, 10), (w * 0.30, h * 0.84, w * 0.62, 10)):
        ph = [r.uniform(0, 6.28) for _ in range(4)]
        for k in range(1, rings + 1):
            rad, pts = size * k / rings, []
            for s in range(0, 72):
                a = s * math.pi / 36
                wob = 1 + 0.16 * math.sin(2 * a + ph[0]) + 0.09 * math.sin(3 * a + ph[1] + k * 0.12) + 0.05 * math.sin(5 * a + ph[2] + k * 0.2)
                pts.append(f"{cx + rad * wob * math.cos(a):.0f} {cy + rad * wob * math.sin(a) * 1.15:.0f}")
            out.append(f"<path d='M{' L'.join(pts)} Z' stroke-width='{3 if k % 4 == 0 else 1.4}'/>")
    return f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {w} {h}'><g fill='none' stroke='{ink}' stroke-opacity='.16'>{''.join(out)}</g></svg>"


def _pen(d, box="0 0 100 100"):
    return f'<svg viewBox="{box}" aria-hidden="true">' + "".join(f'<path pathLength="1" d="{x}"/>' for x in d) + "</svg>"


PEN = [  # small drawings in our own hand: arrow, star, spring, sun, box, wave
    ["M8 78 C22 30 58 18 88 26", "M70 12 L90 26 L72 44"],
    ["M50 8 L60 40 L94 40 L66 58 L78 92 L50 70 L22 92 L34 58 L6 40 L40 40 Z"],
    ["M6 60 C10 20 34 20 32 52 C30 84 10 72 22 46 C34 18 60 22 56 54 C52 86 32 72 46 46 C58 20 86 26 94 60"],
    ["M50 30 C64 30 70 42 70 50 C70 62 60 70 50 70 C38 70 30 60 30 50 C30 40 38 30 50 30 Z", "M50 6 V20 M50 80 V94 M6 50 H20 M80 50 H94 M19 19 L29 29 M71 71 L81 81 M81 19 L71 29 M29 71 L19 81"],
    ["M12 20 C40 14 64 16 88 18 C90 42 88 64 86 86 C60 88 36 86 14 84 C12 60 10 42 12 20 Z", "M28 52 L44 68 L74 34"],
    ["M4 40 C14 22 24 22 34 40 C44 58 54 58 64 40 C74 22 84 22 96 40", "M4 66 C14 48 24 48 34 66 C44 84 54 84 64 66 C74 48 84 48 96 66"],
]


def extras(i, n, title, every=False, look="clean"):
    """The small shapes around a scene. With every=True all looks' shapes are there, so a page can switch looks live."""
    art = PEN[i % len(PEN)] if every or look in ("doodle", "tiles") else []
    second = PEN[(i + 2) % len(PEN)] if every or look == "doodle" else []
    return (f'<div class="dx a">{_pen(art) if art else ""}</div><div class="dx b">{_pen(second) if second else ""}</div>'
            f'<div class="dx c"><span dir="auto">{title}</span><i style="--p:{(i + 1) / max(1, n) * 100:.0f}%"></i></div>')


def base_css():
    return ".lk{display:contents}.dx{display:none}"


FILTERS = ("<svg width='0' height='0' style='position:absolute' aria-hidden='true'>" + "".join(
    f"<filter id='boil{k}'><feTurbulence type='fractalNoise' baseFrequency='.012' numOctaves='2' seed='{k * 7}'/>"
    "<feDisplacementMap in='SourceGraphic' scale='6'/></filter>" for k in (1, 2, 3)) + "</svg>")


def css(look, W, H, th):
    """The rules of one look, all under .look-<name>."""
    if look not in LOOKS or look == "clean":
        return ""
    p, s = palette(look, th), f".look-{look}"
    ink, acc, tall = p["ink"], p["accent"], H > W
    on = lambda c: "#14231d" if _lum(c) > 0.32 else "#ffffff"  # noqa: E731
    pad, m = int(min(W, H) * 0.07), min(W, H)
    frame = (f"{s}{{background:{p['bg']};color:{ink}}}{s} .em{{color:{acc}}}{s} .cnt{{color:{acc}}}{s} .bar u,{s} .tick{{background:{acc}}}"
             f"{s} .drw svg,{s} .go{{stroke:{acc}}}{s} .pin i{{background:{acc}}}{s} .bg::before,{s} .bg::after{{display:none}}"
             f"{s} .sc:not(.plain) .lk{{position:relative;display:flex;flex-direction:column;justify-content:center;align-items:center;gap:{int(H * 0.022)}px;width:100%;min-width:0}}"
             f"{s} .sc:not(.plain) .lk>*{{zoom:{1 if tall else 0.54 if look == 'tiles' else 0.64}}}"
             f"{s} .sc:not(.plain) .dx{{display:block;position:absolute}}{s} .dx.c span,{s} .dx.c i{{display:none}}{s} .spl{{height:{int(H * (0.4 if tall else 0.62))}px;flex:none}}"
             f"{s} .dx svg{{width:100%;height:100%;fill:none;stroke-width:4;stroke-linecap:round;stroke-linejoin:round;overflow:visible}}")
    if look == "tiles":
        areas = "'a b' 1fr 'm m' 2.9fr 'c c' .42fr / 1.35fr 1fr" if tall else "'m a' 1fr 'm b' 1fr 'c c' .34fr / 2.3fr 1fr"
        r = int(m * 0.055)
        return frame + f"""
{s} .bg{{background:none;animation:none}}
{s} .sc:not(.plain){{display:grid;grid-template:{areas};gap:{int(m * 0.024)}px;padding:{pad}px;align-items:stretch}}
{s} .sc:not(.plain) .lk{{grid-area:m;background:{p['face']};border-radius:{r}px;padding:{int(m * 0.05)}px;overflow:hidden;animation:tile .55s cubic-bezier(.2,.9,.25,1) both}}
{s} .sc:not(.plain) .dx{{position:relative;border-radius:{r}px;overflow:hidden;display:flex;align-items:center;justify-content:center;animation:tile .55s cubic-bezier(.2,.9,.25,1) .12s both}}
{s} .dx.a{{grid-area:a;background:{th['accent'][:7]}}}{s} .dx.a svg{{height:62%;width:62%;stroke:{on(th['accent'])};stroke-width:5}}
{s} .dx.a path{{stroke-dasharray:1;stroke-dashoffset:1;animation:penin 1s ease-out .35s both}}
{s} .dx.b{{grid-area:b;background:{th['accent2'][:7]};animation-delay:.22s}}{s} .dx.b svg{{display:none}}
{s} .dx.b::before{{content:'';width:min(56%,{int(m * 0.2)}px);aspect-ratio:1;border-radius:28%;background:{on(th['accent2'])};opacity:.92;animation:turn 5s cubic-bezier(.6,0,.3,1) infinite}}
{s} .dx.c{{grid-area:c;background:{mix(p['bg'], ink, 0.16)};animation-delay:.32s;justify-content:space-between!important;gap:5%;padding:0 5%}}
{s} .dx.c span{{display:block;font-size:{int(m * 0.036)}px;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}
{s} .dx.c i{{display:block;flex:none;width:34%;height:{int(m * 0.016)}px;border-radius:99px;background:linear-gradient({acc},{acc}) no-repeat 0/var(--p) 100%,{ink}26}}
@keyframes tile{{from{{opacity:0;transform:translateY(9%) scale(.92)}}to{{opacity:1;transform:none}}}}
@keyframes turn{{0%{{transform:none}}45%,55%{{transform:rotate(180deg) scale(.74)}}100%{{transform:rotate(360deg)}}}}
{s} .tk{{top:9%}}
"""
    if look == "paper":
        grain = _svg_url("<svg xmlns='http://www.w3.org/2000/svg' width='320' height='320'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.55' numOctaves='3' seed='4'/>"
                         "<feColorMatrix values='0 0 0 0 .35 0 0 0 0 .27 0 0 0 0 .16 0 0 0 .5 -.12'/></filter><rect width='320' height='320' filter='url(#n)' opacity='.5'/></svg>")
        return frame + f"""
{s} .bg{{inset:0;background:{grain};animation:none}}
{s} .sc:not(.plain) .lk{{padding:{int(m * 0.10)}px {int(m * 0.08)}px;min-height:{52 if tall else 68}%;filter:drop-shadow({int(m * .006)}px {int(m * .012)}px {int(m * .012)}px #3a2a1755);animation:drop .6s steps(7) both;z-index:1}}
{s} .sc:nth-of-type(even) .lk{{--r:1.3deg}}
{s} .lk::before{{content:'';position:absolute;inset:0;z-index:-1;background:{p['face']};clip-path:{_torn(3)}}}
{s} .em{{color:{on(th['accent'])};background:{th['accent'][:7]};padding:.1em .2em .14em;clip-path:{_torn(9, 9, 7)}}}
{s} .w,{s} .rise{{animation-timing-function:steps(5)}}
{s} .lk::after{{content:'';position:absolute;top:{int(-m * 0.03)}px;left:50%;width:{int(m * 0.27)}px;height:{int(m * 0.075)}px;margin-left:{int(-m * 0.135)}px;background:{mix(th['accent2'][:7], '#ffffff', .45)}d0;clip-path:{_torn(5, 8, 5)};animation:tape .35s steps(4) .5s both}}{s} .sc .dx.a{{display:none}}
{s} .dx.b{{z-index:0;width:{int(m * 0.44)}px;height:{int(m * 0.44)}px;right:{int(-m * .07)}px;bottom:{9 if tall else 2}%;background:{th['accent'][:7]};border-radius:47% 53% 50% 50%/52% 48% 52% 48%;filter:drop-shadow({int(m * .005)}px {int(m * .01)}px {int(m * .008)}px #3a2a1744);animation:wobble 1s steps(1) infinite}}
{s} .dx.c{{z-index:0;width:{int(m * 0.62)}px;height:{int(m * 0.2)}px;left:{int(-m * .09)}px;top:{10 if tall else 3}%;background:{th['accent2'][:7]};clip-path:{_torn(6, 12, 6)};animation:wobble2 1.2s steps(1) infinite}}
{s} .dx svg{{display:none}}
@keyframes drop{{from{{transform:translateY(-70%) rotate(-14deg)}}70%{{transform:translateY(1%) rotate(2deg)}}to{{transform:rotate(var(--r,-1.3deg))}}}}
@keyframes tape{{from{{opacity:0;transform:scale(1.7) rotate(9deg)}}to{{opacity:1;transform:rotate(-3deg)}}}}
@keyframes wobble{{0%{{transform:none}}33%{{transform:rotate(3deg) translate(1%,-1%)}}66%{{transform:rotate(-2deg)}}}}
@keyframes wobble2{{0%{{transform:rotate(-7deg)}}40%{{transform:rotate(-5.5deg)}}75%{{transform:rotate(-8deg)}}}}
"""
    if look == "docu":
        lines = _svg_url(_contours(W, H, ink))
        return frame + f"""
{s} .bg{{inset:-6%;background:{lines} center/cover;animation:push 24s linear both}}
{s} .bg::after{{display:block;content:'';position:absolute;inset:0;width:auto;aspect-ratio:auto;left:0;right:0;top:0;bottom:0;border-radius:0;opacity:1;animation:none;filter:none;background:radial-gradient(ellipse at 50% 45%,transparent 35%,{mix(p['bg'], '#000000', .6)} 100%)}}
{s} .sc:not(.plain){{justify-content:flex-end;padding-bottom:{int(H * (0.2 if tall else 0.12))}px}}
{s} .sc:not(.plain) .lk{{align-items:flex-start;text-align:start;padding-inline-start:{int(m * 0.05)}px}}
{s} .lk::before{{content:'';position:absolute;inset-block:.4em;inset-inline-start:0;width:{max(4, int(m * 0.008))}px;background:{acc};transform-origin:top;animation:growy .9s cubic-bezier(.6,0,.1,1) both}}
{s} .w,{s} .rise{{animation-name:settle;animation-duration:1.1s}}
{s} .lk h1,{s} .lk blockquote{{font-weight:600}}
{s} .dx.a{{inset:{pad}px;border:0 solid {ink}66;background:linear-gradient({ink}88,{ink}88) 0 0/{int(m * .06)}px 2px,linear-gradient({ink}88,{ink}88) 0 0/2px {int(m * .06)}px,linear-gradient({ink}88,{ink}88) 100% 0/{int(m * .06)}px 2px,linear-gradient({ink}88,{ink}88) 100% 0/2px {int(m * .06)}px,linear-gradient({ink}88,{ink}88) 0 100%/{int(m * .06)}px 2px,linear-gradient({ink}88,{ink}88) 0 100%/2px {int(m * .06)}px,linear-gradient({ink}88,{ink}88) 100% 100%/{int(m * .06)}px 2px,linear-gradient({ink}88,{ink}88) 100% 100%/2px {int(m * .06)}px;background-repeat:no-repeat}}
{s} .dx.b{{inset:0;background:linear-gradient(105deg,transparent 40%,{ink}12 50%,transparent 60%);background-size:300% 100%;animation:sweep 9s linear infinite}}
{s} .dx svg{{display:none}}
@keyframes push{{to{{transform:scale(1.22) translateY(-2%)}}}}@keyframes growy{{from{{transform:scaleY(0)}}}}
@keyframes settle{{from{{opacity:0;transform:translateY(14%);filter:blur(5px)}}to{{opacity:1;transform:none;filter:none}}}}
@keyframes sweep{{from{{background-position:120% 0}}to{{background-position:-60% 0}}}}
"""
    if look == "glass":
        def ball(c):
            return (f"radial-gradient(circle at 34% 27%,#fff 0 3%,{mix(c, '#ffffff', .6)} 9%,{c} 36%,{mix(c, '#000000', .55)} 74%,{mix(c, '#000000', .30)} 96%);"
                    f"box-shadow:inset {int(-m * .02)}px {int(-m * .025)}px {int(m * .05)}px #0007,0 {int(m * .05)}px {int(m * .09)}px #0008")
        a1, a2 = th["accent"][:7], th["accent2"][:7]
        return frame + f"""
{s} .bg{{inset:0;animation:none;background:radial-gradient(circle at 18% 16%,{mix(p['bg'], a1, .55)},transparent 46%),radial-gradient(circle at 88% 86%,{mix(p['bg'], a2, .6)},transparent 50%),{p['bg']}}}
{s} .sc:not(.plain){{perspective:{int(m * 1.5)}px}}
{s} .sc:not(.plain) .lk{{z-index:1;min-height:{46 if tall else 66}%;padding:{int(m * 0.075)}px;border-radius:{int(m * 0.06)}px;border:2px solid #ffffff66;border-bottom-color:#ffffff22;border-right-color:#ffffff22;
 background:linear-gradient(135deg,#ffffff42,#ffffff14 48%,#ffffff24);backdrop-filter:blur({int(m * .022)}px) saturate(1.3);-webkit-backdrop-filter:blur({int(m * .022)}px) saturate(1.3);
 box-shadow:0 {int(m * .04)}px {int(m * .09)}px #0007,inset 0 1px 0 #ffffff88;animation:tilt 7s ease-in-out infinite alternate}}
{s} .lk h1,{s} .lk h2,{s} .lk blockquote{{text-shadow:0 2px 14px #0006}}
{s} .dx.a{{width:{int(m * 0.42)}px;height:{int(m * 0.42)}px;border-radius:50%;left:{int(-m * .05)}px;top:{13 if tall else 2}%;background:{ball(a1)};animation:float1 6s ease-in-out infinite alternate}}
{s} .dx.b{{z-index:2;width:{int(m * 0.23)}px;height:{int(m * 0.23)}px;border-radius:50%;right:{int(m * .03)}px;bottom:{15 if tall else 4}%;background:{ball(a2)};animation:float2 5s ease-in-out infinite alternate}}
{s} .dx.c{{width:{int(m * 0.34)}px;height:{int(m * 0.34)}px;border-radius:50%;right:{int(-m * .04)}px;top:{17 if tall else 4}%;background:conic-gradient(from 210deg,{a2},#fff,{a1},{mix(a1, '#000000', .5)},{a2});-webkit-mask:radial-gradient(circle,transparent 46%,#000 47% 69%,transparent 70%);mask:radial-gradient(circle,transparent 46%,#000 47% 69%,transparent 70%);animation:ring 8s ease-in-out infinite alternate}}
{s} .dx svg{{display:none}}
@keyframes tilt{{from{{transform:rotateY(-10deg) rotateX(5deg)}}to{{transform:rotateY(10deg) rotateX(-4deg)}}}}
@keyframes float1{{from{{transform:translate(0,0)}}to{{transform:translate(14%,-16%)}}}}@keyframes float2{{from{{transform:translate(0,12%)}}to{{transform:translate(-22%,-18%)}}}}
@keyframes ring{{from{{transform:rotateX(62deg) rotateZ(0)}}to{{transform:rotateX(38deg) rotateZ(160deg)}}}}
"""
    # doodle
    return frame + f"""
{s} .bg{{inset:0;animation:none;background:radial-gradient({mix(p['bg'], ink, .22)} 1.6px,transparent 2px) 0 0/{int(m / 22)}px {int(m / 22)}px}}
{s} .sc:not(.plain) .lk{{animation:boil .5s steps(1) infinite;z-index:1}}
{s} .em{{color:{ink};background:linear-gradient({th['accent'][:7]}b0,{th['accent'][:7]}b0) no-repeat 0 78%/100% 42%}}
{s} .bar i,{s} .btn,{s} .spl{{border:{max(3, int(m * .005))}px solid {ink}}}{s} .btn{{background:{th['accent'][:7]};color:{on(th['accent'])}}}
{s} .cnt,{s} .drw svg{{color:{ink};stroke:{ink}}}
{s} .dx.a,{s} .dx.b{{animation:boil .5s steps(1) infinite}}{s} .dx path{{stroke-dasharray:1;stroke-dashoffset:1;animation:penin 1.3s ease-in-out .5s both}}
{s} .dx.a{{width:{int(m * 0.30)}px;height:{int(m * 0.30)}px;left:{int(m * .08)}px;top:{11 if tall else 3}%}}{s} .dx.a svg{{stroke:{legible(th['accent'][:7], p['bg'], 2)}}}
{s} .dx.b{{width:{int(m * 0.25)}px;height:{int(m * 0.25)}px;right:{int(m * .09)}px;bottom:{12 if tall else 3}%}}{s} .dx.b svg{{stroke:{legible(th['accent2'][:7], p['bg'], 2)}}}
{s} .dx.b path{{animation-delay:.9s}}
{s} .dx.c{{left:0;right:0;bottom:0;height:{int(H * .004)}px}}
@keyframes boil{{0%{{filter:url(#boil1)}}33%{{filter:url(#boil2)}}66%{{filter:url(#boil3)}}}}@keyframes penin{{to{{stroke-dashoffset:0}}}}
"""


def page_css(look, W, H, th, every=False):
    """Everything a page needs for one look, or for all of them."""
    out = base_css() + "".join(css(k, W, H, th) for k in (LOOKS if every else [look]))
    if (every or look == "tiles") and "@keyframes penin" not in out:
        out += "@keyframes penin{to{stroke-dashoffset:0}}"
    return out
