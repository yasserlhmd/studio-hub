"""Branded illustrations for the README, docs and tutorials.

Needs: python3 assets/src/demo.py (demo media) and python3 assets/src/screens.py (Studio Hub screenshots).
Run:   python3 assets/src/visuals.py [name ...]   -> docs/images/*.png|jpg
"""
import sys
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
IMG = ROOT / "docs" / "images"
BRAND = ROOT / "assets" / "brand"
D = Path("/tmp/cs-demo")


def u(p):
    return Path(p).resolve().as_uri()


def svg(name):
    return (BRAND / name).read_text()


MARK = svg("mark.svg").replace('width="512" height="512"', 'width="100%" height="100%"').replace('cardclip', 'markclip')
LOGO_D = svg("logo-en-dark.svg")
LOGO_L = svg("logo-en-light.svg")
LOGO_AR_D = svg("logo-ar-dark.svg")


import itertools
import re
_ids = itertools.count()


def sized(svgtext, h):
    """Set the root height of an inline SVG (width follows the viewBox) and make its ids unique."""
    n = next(_ids)
    svgtext = re.sub(r'id="([^"]+)"', lambda m: f'id="{m.group(1)}-{n}"', svgtext)
    svgtext = re.sub(r'url\(#([^)]+)\)', lambda m: f'url(#{m.group(1)}-{n})', svgtext)
    return re.sub(r'^<svg([^>]*?) width="[^"]*" height="[^"]*"', lambda m: f'<svg{m.group(1)} height="{h}" style="height:{h}px;width:auto"', svgtext.strip(), count=1)


def spark(size=40, color="var(--gold)", style=""):
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 100 100" style="{style}"><path d="M50 0 L61 39 L100 50 L61 61 L50 100 L39 61 L0 50 L39 39 Z" fill="{color}"/></svg>')


BASE = f"""<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="{u(HERE / 'brand.css')}"><style>
body{{width:var(--w);height:var(--h);overflow:hidden;position:relative}}
.dark{{background:radial-gradient(110% 120% at 10% 0%,#1E5A45 0%,#123A2C 48%,#0C281E 100%);color:var(--cream)}}
.light{{background:var(--paper);color:var(--ink)}}
.cream{{background:var(--cream);color:var(--ink)}}
.phone{{background:#0E1512;border-radius:54px;padding:12px;box-shadow:0 40px 80px -20px #0008,0 0 0 2px #2a3a33 inset;position:relative}}
.phone .scr{{border-radius:43px;overflow:hidden;background:#fff;height:100%;position:relative}}
.phone .scr>img{{width:100%;display:block}}
.phone::before{{content:"";position:absolute;top:22px;left:50%;transform:translateX(-50%);width:96px;height:26px;border-radius:20px;background:#0E1512;z-index:3}}
.kick{{font-size:22px;letter-spacing:.14em;text-transform:uppercase;font-weight:600;color:var(--flame)}}
.light .kick,.cream .kick{{color:var(--ember)}}
h1{{font-weight:700;letter-spacing:-.02em;line-height:1.02}}
.tag{{display:inline-flex;align-items:center;gap:8px;padding:8px 16px;border-radius:999px;font-size:20px;font-weight:500}}
.dark .tag{{background:#ffffff14;border:1px solid #ffffff26}}
.light .tag,.cream .tag{{background:#fff;border:1px solid #E4D9C3}}
.card{{border-radius:22px;background:#fff;box-shadow:0 18px 40px -18px #14231d55}}
.num{{display:inline-grid;place-items:center;width:44px;height:44px;border-radius:50%;background:var(--saffron);color:#fff;font-weight:700;font-size:22px}}
.foot{{position:absolute;left:56px;bottom:34px;display:flex;align-items:center;gap:14px;font-size:18px;opacity:.85}}
.foot svg{{height:38px;width:auto}}
.shot{{border-radius:18px;box-shadow:0 30px 60px -24px #0007;display:block}}
.lbl{{font-size:19px;font-weight:600;margin-top:12px;text-align:center}}
.sub{{font-size:17px;opacity:.7;text-align:center}}
</style></head>"""


def page_html(w, h, cls, body):
    return BASE + f'<body class="{cls}" style="--w:{w}px;--h:{h}px">{body}</body></html>'


def footer(dark=True, text="Free and open source · Arabic first · Works from your phone"):
    return f'<div class="foot">{sized(LOGO_D if dark else LOGO_L, 38)}<span>{text}</span></div>'


def tut_head(n, title, sub, dark=False):
    return f'''<div style="position:absolute;left:64px;top:56px;right:64px">
      <div class="kick">Tutorial {n:02d}</div>
      <h1 style="font-size:64px;margin-top:10px">{title}</h1>
      <p style="font-size:26px;margin-top:12px;opacity:.75;max-width:1100px">{sub}</p></div>'''


def phone(src, w=330, h=714, style="", inner="", top="#123A2C"):
    bar = f'<div style="height:46px;background:{top}"></div>' if top else ""
    img = "" if inner else f'<img src="{u(src)}">' if top else f'<img src="{u(src)}" style="height:100%;object-fit:cover">'
    content = inner or f'{bar}{img}'
    return f'<div class="phone" style="width:{w}px;height:{h}px;{style}"><div class="scr">{content}</div></div>'


# --------------------------------------------------------------------------------------------
def hero():
    w, h = 1600, 860
    slides = "".join(f'<img src="{u(D / "cafe" / f"carousel-0{i}.png")}" style="width:100%;display:block">' for i in (1,))
    chat = f'''<div style="background:#F7F5F0;height:100%;padding:72px 18px 18px;font-size:15px;color:#1b1b1b;display:flex;flex-direction:column;gap:12px">
      <div style="align-self:flex-end;background:#E9E3D6;border-radius:18px 18px 4px 18px;padding:12px 14px;max-width:84%">a carousel about cold brew for the café, 5 slides</div>
      <div style="background:#fff;border:1px solid #e6e0d4;border-radius:16px;padding:14px">
        <div style="font-weight:700;margin-bottom:6px">Brief ready</div>
        <div style="color:#555">Bloom Café · Instagram carousel · teach</div>
        <div style="margin-top:10px;display:grid;grid-template-columns:repeat(5,1fr);gap:4px">{''.join(f'<img src="{u(D / "cafe" / f"carousel-0{i}.png")}" style="width:100%;border-radius:4px">' for i in range(1, 6))}</div>
        <div style="margin-top:10px;display:flex;gap:6px;flex-wrap:wrap"><span style="background:#123A2C;color:#fff;border-radius:999px;padding:5px 10px;font-size:13px">Checks passed</span><span style="background:#F6EFE1;border-radius:999px;padding:5px 10px;font-size:13px">Post Tue 7:40 PM</span></div>
      </div>
      <div style="align-self:flex-end;background:#E9E3D6;border-radius:18px 18px 4px 18px;padding:12px 14px">approve and post</div>
      <div style="background:#fff;border:1px solid #e6e0d4;border-radius:16px;padding:12px 14px">Scheduled. I'll read the results tomorrow and next week.</div></div>'''
    body = f'''
    <div style="position:absolute;left:84px;top:86px;width:700px">
      <div style="height:84px">{sized(LOGO_D, 84)}</div>
      <h1 style="font-size:74px;margin-top:44px;width:780px">One sentence in.<br><span style="color:var(--flame)">Posted content</span> out.</h1>
      <p style="font-size:38px;margin-top:18px;color:var(--mint)" dir="rtl" lang="ar">جملة وحدة، وبوستك جاهز.</p>
      <p style="font-size:26px;margin-top:22px;opacity:.85;line-height:1.45">A free content studio inside Claude: research, scripts, designs, edited video, captions, checks, posting and results.</p>
      <div style="display:flex;gap:12px;flex-wrap:wrap;margin-top:30px"><span class="tag">{spark(18)} Free and open source</span><span class="tag">Arabic first</span><span class="tag">Works from your phone</span></div>
    </div>
    {spark(70, style="position:absolute;left:1500px;top:70px")}{spark(34, "var(--flame)", "position:absolute;left:880px;top:120px;opacity:.8")}
    {phone(None, 300, 650, "position:absolute;left:860px;top:150px;transform:rotate(-7deg)", chat)}
    {phone(IMG / "hub-phone.png", 300, 650, "position:absolute;left:1070px;top:100px;z-index:2")}
    {phone(None, 300, 650, "position:absolute;left:1262px;top:170px;transform:rotate(6deg)", f'<div style="background:#fff;height:100%;padding-top:64px"><div style="display:flex;align-items:center;gap:10px;padding:10px 14px;font-size:14px;font-weight:600;color:#222"><span style="width:30px;height:30px;border-radius:50%;background:#6B3E26"></span>bloom.cafe</div>{slides}<div style="padding:12px 14px;font-size:14px;color:#222;line-height:1.4"><b>bloom.cafe</b> Cold brew at home, no machine needed. Save it for the weekend.</div></div>')}
    '''
    return w, h, "dark", body


def social():
    w, h = 1280, 640
    body = f'''
    <div style="position:absolute;left:72px;top:70px;width:640px">
      <div style="height:76px">{sized(LOGO_D, 76)}</div>
      <h1 style="font-size:62px;margin-top:40px;width:660px">One sentence in.<br><span style="color:var(--flame)">Posted content</span> out.</h1>
      <p style="font-size:24px;margin-top:22px;opacity:.85">The free, Arabic-first content studio inside Claude.</p>
      <div style="display:flex;gap:10px;margin-top:26px"><span class="tag">Free and open source</span><span class="tag">Phone first</span></div>
    </div>
    {spark(56, style="position:absolute;left:1190px;top:40px")}
    {phone(IMG / "hub-phone.png", 260, 560, "position:absolute;left:760px;top:70px;transform:rotate(-6deg)")}
    {phone(None, 260, 560, "position:absolute;left:960px;top:40px;transform:rotate(5deg)", f'<img src="{u(D / "label" / "carousel-01.png")}" style="width:100%;height:100%;object-fit:cover">')}
    '''
    return w, h, "dark", body


def loop():
    w, h = 1600, 820
    steps = [("You say it", "One sentence, voice or a link", "💬"), ("Brief", "Profile, goal, format, channel", "📝"),
             ("Script", "Researched, fact-checked, 3 hooks", "✍️"), ("Make", "Slides, video, captions, grade", "🎬"),
             ("Check", "Sizes, Arabic, contrast, licences", "✅"), ("Approve", "One tap, in chat or the hub", "👍"),
             ("Post", "Your connector or a post pack", "🚀"), ("Learn", "Results at 24 h and 7 days", "📈")]
    import math
    cx, cy, r = 800, 470, 290
    cards = ""
    for i, (t, s, e) in enumerate(steps):
        a = -math.pi / 2 + i * 2 * math.pi / len(steps)
        x, y = cx + r * 1.62 * math.cos(a), cy + r * math.sin(a)
        cards += f'''<div style="position:absolute;left:{x - 135:.0f}px;top:{y - 52:.0f}px;width:270px;padding:16px 18px;border-radius:20px;background:#ffffff12;border:1px solid #ffffff26;backdrop-filter:blur(4px)">
          <div style="display:flex;align-items:center;gap:10px"><span class="num" style="width:36px;height:36px;font-size:18px">{i + 1}</span><b style="font-size:24px">{t}</b></div>
          <div style="font-size:17px;opacity:.78;margin-top:6px">{s}</div></div>'''
    ring = f'''<svg width="{w}" height="{h}" style="position:absolute;left:0;top:0"><ellipse cx="{cx}" cy="{cy}" rx="{r * 1.62}" ry="{r}" fill="none" stroke="#EDB44A" stroke-opacity=".45" stroke-width="3" stroke-dasharray="2 12" stroke-linecap="round"/></svg>'''
    body = f'''{ring}
    <div style="position:absolute;left:{cx - 210}px;top:{cy - 120}px;width:420px;text-align:center">
      <div style="width:120px;height:120px;margin:0 auto">{MARK}</div>
      <h1 style="font-size:46px;margin-top:6px">How it works</h1>
      <p style="font-size:20px;opacity:.8;margin-top:8px">Your job: one sentence and two taps.<br>Claude does the rest, and learns what works.</p></div>{cards}'''
    return w, h, "dark", body


def showcase():
    w, h = 1600, 1000
    L = D / "looks"
    body = f'''
    <div style="position:absolute;left:64px;top:52px"><div class="kick">Made with Content Studio</div>
      <h1 style="font-size:58px;margin-top:8px">Real output, from the plugin's own free tools</h1></div>
    <div style="position:absolute;left:64px;top:200px;display:flex;gap:14px">
      {''.join(f'<img class="shot" src="{u(D / "cafe" / f"carousel-0{i}.png")}" style="width:176px">' for i in range(1, 6))}</div>
    <div style="position:absolute;left:64px;top:440px;display:flex;gap:14px;direction:rtl">
      {''.join(f'<img class="shot" src="{u(D / "label" / f"carousel-0{i}.png")}" style="width:176px">' for i in range(1, 6))}</div>
    <div class="lbl" style="position:absolute;left:64px;top:680px;width:940px;text-align:left">Carousels in your colours and fonts, English and right-to-left Arabic</div>
    {phone(D / "launch-karaoke.jpg", 250, 520, "position:absolute;left:1020px;top:190px", top=None)}
    {phone(D / "launch-ar.jpg", 250, 520, "position:absolute;left:1290px;top:220px;transform:rotate(3deg)", top=None)}
    <div class="lbl" style="position:absolute;left:1020px;top:760px;width:520px">Word-timed captions, Arabic too</div>
    <div style="position:absolute;left:64px;top:740px;display:flex;gap:10px">
      {''.join(f'<div><img class="shot" src="{u(L / f"coffee-{k}.jpg")}" style="width:150px;height:100px;object-fit:cover"><div class="sub" style="margin-top:4px">{k.replace("_", " ")}</div></div>' for k in ("clean", "film", "golden", "moody", "vintage", "bw"))}</div>
    <div class="lbl" style="position:absolute;left:64px;top:900px;width:940px;text-align:left">11 cinema looks, grain, letterbox, LUT export</div>
    '''
    return w, h, "cream", body


# ---- tutorials --------------------------------------------------------------------------------
def t01():
    w, h = 1600, 900
    body = tut_head(1, "Your first carousel", "Say one sentence. Approve the script. Get finished slides in your brand, ready to post.")
    body += f'''<div style="position:absolute;left:64px;top:300px;display:flex;gap:18px">{''.join(f'<img class="shot" src="{u(D / "cafe" / f"carousel-0{i}.png")}" style="width:278px">' for i in range(1, 6))}</div>
    <div style="position:absolute;left:64px;top:690px;display:flex;gap:12px;flex-wrap:wrap"><span class="tag">1080 x 1350</span><span class="tag">Your colours and fonts</span><span class="tag">Alt text and caption included</span><span class="tag">Checked before you see it</span></div>'''
    return w, h, "cream", body + footer(False)


def t02():
    w, h = 1600, 900
    frames = "".join(f'<div><img class="shot" src="{u(D / f"kb-{i}.jpg")}" style="width:170px;height:302px;object-fit:cover"><div class="sub" style="margin-top:6px">{t}</div></div>' for i, t in enumerate(("0.0 s", "1.2 s", "2.4 s", "3.6 s")))
    shots = "".join(f'<div style="display:flex;gap:12px;padding:12px 0;border-bottom:1px solid #eee"><b style="color:var(--ember);width:42px">{n}</b><span>{t}</span></div>' for n, t in (("01", "Close-up: coffee hits the cold water"), ("02", "Top shot: stir, slow"), ("03", "Jar into the fridge, 12 h text"), ("04", "Pour over ice, hold 2 s")))
    body = tut_head(2, "A reel from your clips", "Claude writes a shot list, checks every clip you send, then cuts, grades and captions the reel.")
    body += f'''<div class="card" style="position:absolute;left:64px;top:300px;width:470px;padding:26px 28px;font-size:19px">
      <div class="kick" style="font-size:16px">Shot list</div>{shots}
      <div style="margin-top:14px;font-size:16px;opacity:.7">Each clip checked: resolution, sound level, clipping</div></div>
    <div style="position:absolute;left:580px;top:300px;display:flex;gap:14px">{frames}</div>
    {phone(D / "en-karaoke.jpg", 230, 498, "position:absolute;left:1320px;top:290px", top=None)}'''
    return w, h, "cream", body + footer(False)


def t03():
    w, h = 1600, 900
    items = (("launch-karaoke", "Karaoke"), ("launch-bold", "Bold box"), ("launch-clean", "Clean"), ("launch-ar", "Arabic, right to left"))
    body = tut_head(3, "Captions from speech", "Word-timed captions in your brand style, with correct word order when Arabic and English mix.", True)
    body += f'''<div style="position:absolute;left:64px;top:300px;display:flex;gap:46px">{''.join(f'<div>{phone(D / f"{k}.jpg", 300, 520, "", top=None)}<div class="lbl">{t}</div></div>' for k, t in items)}</div>'''
    return w, h, "dark", body + ""


def t04():
    w, h = 1600, 900
    a = u(D / "looks" / "rocket-teal_orange.jpg")
    marks = "".join(f'<div style="position:absolute;left:{x}%;width:{wd}%;top:0;bottom:0;background:#EDB44A55;border:2px solid #EDB44A;border-radius:8px"></div>' for x, wd in ((8, 9), (41, 7), (73, 10)))
    clips = "".join(f'''<div style="text-align:center"><div style="width:190px;height:338px;border-radius:18px;overflow:hidden;background:url({a}) {pos} / cover;box-shadow:0 20px 40px -18px #0009;position:relative">
        <div style="position:absolute;left:12px;right:12px;bottom:40px;color:#fff;font-weight:700;font-size:17px;text-shadow:0 2px 6px #000">{cap}</div></div>
        <div class="lbl">Score {sc}</div></div>''' for pos, cap, sc in (("50% 50%", "The last 10 seconds", "92"), ("44% 40%", "Why launches go at night", "88"), ("56% 60%", "The sound you never hear", "81")))
    body = tut_head(4, "Long video to shorts", "Claude reads the transcript, ranks the best moments, and cuts vertical clips that keep the subject in frame, following faces.", True)
    body += f'''<div style="position:absolute;left:64px;top:310px;width:700px">
      <div style="display:flex;gap:16px;align-items:center"><img src="{a}" style="width:300px;height:170px;object-fit:cover;border-radius:14px"><div style="font-size:20px;opacity:.85">Launch livestream · 48 min<br><span style="opacity:.7">Transcript, then moments picked</span></div></div>
      <div style="position:relative;height:56px;margin-top:28px;border-radius:10px;background:repeating-linear-gradient(90deg,#ffffff22 0 3px,transparent 3px 9px)">{marks}</div>
      <div style="display:flex;justify-content:space-between;font-size:16px;opacity:.7;margin-top:8px"><span>0:00</span><span>24:00</span><span>48:00</span></div></div>
    <div style="position:absolute;left:820px;top:290px;display:flex;gap:26px">{clips}</div>'''
    return w, h, "dark", body


def t05():
    w, h = 1600, 900
    import random
    random.seed(4)
    bars = "".join(f'<i style="display:inline-block;width:4px;margin-right:3px;height:{random.randint(8, 62)}px;background:var(--saffron);border-radius:2px;vertical-align:middle"></i>' for _ in range(150))
    lines = (("0.0", "Cold brew in three easy steps."), ("2.1", "Step one: coarse grind, one to eight."), ("5.4", "Step two: twelve hours in the fridge."), ("9.0", "Step three: strain, pour, enjoy."))
    body = tut_head(5, "A narrated reel", "A free voice reads your script. Each slide stays on screen exactly as long as its line, with music lowered under the voice.")
    body += f'''<div style="position:absolute;left:64px;top:300px;display:flex;gap:14px">{''.join(f'<img class="shot" src="{u(D / "cafe" / f"carousel-0{i}.png")}" style="width:200px">' for i in (1, 2, 4, 5))}</div>
    <div class="card" style="position:absolute;left:940px;top:300px;width:596px;padding:24px 26px">
      <div class="kick" style="font-size:16px">Narration timing</div>
      {''.join(f'<div style="display:flex;gap:14px;padding:10px 0;border-bottom:1px solid #eee;font-size:19px"><b style="color:var(--ember);width:52px">{t}s</b><span>{s}</span></div>' for t, s in lines)}</div>
    <div style="position:absolute;left:64px;top:590px;width:1472px;height:90px;overflow:hidden;white-space:nowrap;padding-top:14px">{bars}</div>
    <div style="position:absolute;left:64px;top:690px;display:flex;gap:12px"><span class="tag">Free offline voice</span><span class="tag">Music ducking</span><span class="tag">Captions added after</span></div>'''
    return w, h, "cream", body + footer(False)


def t06():
    w, h = 1600, 900
    body = tut_head(6, "Clean product photos", "Send a phone photo. Claude removes the background and places it on your brand colour with a soft shadow.")
    body += f'''<div style="position:absolute;left:64px;top:300px;display:flex;gap:40px;align-items:center">
      <div><img class="shot" src="{u(D / "coffee.jpg")}" style="width:600px;height:400px;object-fit:cover"><div class="lbl">Your photo</div></div>
      <div style="font-size:64px;color:var(--saffron)">&#8594;</div>
      <div><img class="shot" src="{u(D / "cut" / "coffee.placed.png")}" style="height:400px"><div class="lbl">On your brand colour</div></div>
      <div><div class="shot" style="width:320px;height:400px;background:radial-gradient(circle at 50% 40%,#1E5A45,#123A2C);display:grid;place-items:center"><img src="{u(D / "cut" / "coffee.cutout.png")}" style="width:250px;filter:drop-shadow(0 24px 22px #0008)"></div><div class="lbl">Any background</div></div></div>'''
    return w, h, "cream", body + footer(False)


def t07():
    w, h = 1600, 900
    body = tut_head(7, "Trends, ideas and series", "A weekly radar for your niche, an idea backlog ranked for you, and recurring series with a fixed look.", True)
    body += f'''<img class="shot" src="{u(IMG / "hub-trends.png")}" style="position:absolute;left:64px;top:290px;width:860px">
    {phone(IMG / "hub-phone-boards.png", 300, 560, "position:absolute;left:1000px;top:280px", top="#FFFBF3")}
    <div style="position:absolute;left:1340px;top:330px;width:220px;font-size:20px;line-height:1.5;opacity:.9">{spark(30)}<br>Ride it or skip it, with risk and stage.<br><br>Tap <b>Use this</b>, then say "continue".</div>'''
    return w, h, "dark", body


def t08():
    w, h = 1600, 900
    body = tut_head(8, "Results that teach you", "After 24 hours and 7 days, Claude reads your numbers, compares them with your usual results, and learns.")
    body += f'''<img class="shot" src="{u(IMG / "hub-card-results.png")}" style="position:absolute;left:64px;top:270px;height:520px">
    <div style="position:absolute;left:520px;top:300px;display:grid;grid-template-columns:repeat(3,320px);gap:20px">
      {''.join(f'<div class="card" style="padding:24px"><div style="font-size:18px;opacity:.7">{k}</div><div style="font-size:54px;font-weight:700;color:{c}">{v}</div><div style="font-size:17px;opacity:.75">{s}</div></div>' for k, v, s, c in (("Saves", "+38%", "vs your median", "var(--leaf)"), ("Reach", "4.2k", "best this month", "var(--green)"), ("Hook style", "Myth flip", "wins 3 of 4", "var(--ember)")))}
      <div class="card" style="grid-column:1/-1;padding:24px 26px;font-size:21px;line-height:1.5"><b>Next week:</b> two more myth-flip carousels, one reel. The "offer" hook goes on pause.</div></div>'''
    return w, h, "cream", body + footer(False)


def t09():
    w, h = 1600, 900
    rows = (("Partner", "@customer · gifted"), ("Disclosure", "Paid partnership label, required"), ("Consent", "Signed, faces and voice"), ("Rights", "Organic use, 12 months"), ("Files", "3 clips received, 1 reshoot"))
    body = tut_head(9, "Collabs and product ads", "Briefs for partners and customers with disclosure and consent built in, and ads made from a product page.", True)
    body += f'''<div class="card" style="position:absolute;left:64px;top:300px;width:620px;padding:28px;color:var(--ink)">
      <div class="kick" style="font-size:16px;color:var(--ember)">Collab brief · Bloom Café</div>
      {''.join(f'<div style="display:flex;gap:16px;padding:12px 0;border-bottom:1px solid #eee;font-size:20px"><b style="width:150px">{a}</b><span>{b}</span>{"<span style=margin-left:auto;color:#1F7A5A>&#10003;</span>" if i != 4 else ""}</div>' for i, (a, b) in enumerate(rows))}</div>
    <div style="position:absolute;left:760px;top:290px;display:flex;gap:16px">{''.join(f'<img class="shot" src="{u(D / "cafe" / f"carousel-0{i}.png")}" style="width:250px">' for i in (1, 3, 4))}</div>
    <div class="lbl" style="position:absolute;left:760px;top:640px;width:780px">Product page to a feature-by-feature carousel, in page order</div>'''
    return w, h, "dark", body


def t10():
    w, h = 1600, 900
    styles = (("Myth flip", 82), ("Question", 71), ("Number", 58), ("Story", 44), ("Offer", 21))
    body = tut_head(10, "Hooks that work for you", "Every script carries three hook styles. Results show which ones your audience stops for.")
    body += f'''<img class="shot" src="{u(IMG / "hub-card-hooks.png")}" style="position:absolute;left:64px;top:270px;height:520px">
    <div class="card" style="position:absolute;left:560px;top:300px;width:976px;padding:30px 34px">
      <div class="kick" style="font-size:16px">Hook memory · Noor Eats</div>
      {''.join(f'<div style="display:grid;grid-template-columns:180px 1fr 70px;align-items:center;gap:18px;margin-top:20px;font-size:22px"><b>{n}</b><div style="height:18px;border-radius:9px;background:#F1E9D8"><div style="height:100%;width:{v}%;border-radius:9px;background:{"var(--leaf)" if v > 50 else "var(--saffron)"}"></div></div><span>{v}</span></div>' for n, v in styles)}
      <p style="font-size:18px;opacity:.7;margin-top:22px">Tested with Instagram trial reels and YouTube A/B thumbnails when available.</p></div>'''
    return w, h, "cream", body + footer(False)


def t11():
    w, h = 1600, 900
    ladder = (("1", "Your own photos", "Always first", "var(--leaf)"), ("2", "Free stock", "Licences recorded", "var(--leaf)"),
              ("3", "Free AI images", "Hugging Face, Cloudflare, Pollinations", "var(--gold)"), ("4", "Motion from a still", "Free, unlimited", "var(--gold)"),
              ("5", "Paid tools", "Only with your yes, price first, monthly cap", "var(--saffron)"))
    body = tut_head(11, "AI images and video, free first", "When there is no photo or footage, Claude climbs a free-first ladder. Paid tools only with your setting or your yes.", True)
    body += f'''<div style="position:absolute;left:64px;top:300px;display:grid;gap:12px;width:640px">
      {''.join(f'<div style="display:flex;align-items:center;gap:16px;padding:14px 18px;border-radius:16px;background:#ffffff10;border:1px solid #ffffff22;margin-left:{i * 18}px"><span class="num" style="background:{c}">{n}</span><div><b style="font-size:22px">{t}</b><div style="font-size:17px;opacity:.75">{s}</div></div></div>' for i, (n, t, s, c) in enumerate(ladder))}</div>
    <div style="position:absolute;left:780px;top:300px;display:flex;gap:14px">{''.join(f'<img class="shot" src="{u(D / f"kb-{i}.jpg")}" style="width:176px;height:313px;object-fit:cover">' for i in range(4))}</div>
    <div class="lbl" style="position:absolute;left:780px;top:640px;width:746px">One still, gentle camera motion, ready for a reel. Every AI picture gets the AI label.</div>'''
    return w, h, "dark", body


def t12():
    w, h = 1600, 900
    body = tut_head(12, "Connect your accounts", "Claude checks what you already have, adds only what is missing, and walks you through the hard parts.")
    body += f'''{phone(IMG / "hub-phone-setup.png", 300, 520, "position:absolute;left:84px;top:270px", top="#FFFBF3")}
    <div style="position:absolute;left:470px;top:300px;display:grid;grid-template-columns:repeat(2,520px);gap:18px">
      {''.join(f'<div class="card" style="padding:22px 24px"><div style="display:flex;justify-content:space-between;align-items:center"><b style="font-size:23px">{a}</b><span class="tag" style="font-size:15px;padding:4px 12px;background:{bg};color:{fg};border:0">{st}</span></div><div style="font-size:18px;opacity:.75;margin-top:8px">{b}</div></div>' for a, b, st, bg, fg in (
        ("Instagram", "Professional account, linked to a Facebook Page", "Ready", "#E3F2EA", "#1F7A5A"),
        ("Facebook, LinkedIn, YouTube", "Through your connector, one per profile", "Optional", "#F1E9D8", "#5A675F"),
        ("Free AI images", "Turn on Spaces in Hugging Face", "To do", "#B4501A", "#fff"),
        ("Captions from speech", "Allow huggingface.co once", "Limited", "#FBE7D3", "#B4501A"),
        ("TikTok and X", "Honest limits, post pack by default", "Post pack", "#F1E9D8", "#5A675F"),
        ("Phone reminders", "Calendar events with the post pack", "Ready", "#E3F2EA", "#1F7A5A")))}</div>'''
    return w, h, "cream", body + footer(False)


def t13():
    w, h = 1600, 1000
    L = D / "looks"
    looks = ("clean", "film", "teal_orange", "warm", "golden", "cool", "moody", "vintage", "matte", "bw", "bright")
    grid = "".join(f'<div><img class="shot" src="{u(L / f"coffee-{k}.jpg")}" style="width:228px;height:152px;object-fit:cover;border-radius:12px"><div class="sub" style="margin-top:6px;opacity:.85">{k.replace("_", " ")}</div></div>' for k in looks)
    body = tut_head(13, "Cinema finish and motion", "Pick a look once per profile. Every video gets it, with stabilizing, grain, letterbox, transitions and slow motion.", True)
    body += f'''<div style="position:absolute;left:64px;top:290px;display:grid;grid-template-columns:repeat(4,228px);gap:18px 16px">{grid}
      <div style="display:grid;place-items:center;border:2px dashed #ffffff44;border-radius:12px;height:152px;font-size:18px;text-align:center;padding:10px">Export as a <b>.cube</b> LUT for CapCut or LumaFusion</div></div>
    <div style="position:absolute;left:1060px;top:290px;width:480px">
      <img class="shot" src="{u(D / "rocket.jpg")}" style="width:480px;height:220px;object-fit:cover;border-radius:12px"><div class="sub" style="margin:6px 0 14px;opacity:.85">Before</div>
      <img class="shot" src="{u(D / "rocket-cine.jpg")}" style="width:480px;height:220px;object-fit:cover;border-radius:12px"><div class="sub" style="margin-top:6px;opacity:.85">Teal and orange, grain, vignette, 2.39 letterbox</div>
      <div style="display:flex;gap:8px;margin-top:16px">{''.join(f'<img src="{u(D / f"icon-{n}.png")}" style="width:114px;border-radius:10px">' for n in (2, 10, 20, 45))}</div>
      <div class="sub" style="margin-top:6px;opacity:.85">Animated icon, drawing itself</div></div>'''
    return w, h, "dark", body


def t14():
    w, h = 1600, 940
    pal = ("#6B3E26", "#FBF6EE", "#E9A23B", "#2B1810", "#9D2A11")
    refs = (("ONE BIG NUMBER", "12 h", "#FBF6EE", "#2B1810"), ("BOTTOM BAND", "", "#6B3E26", "#fff"), ("QUIET SPACE", "less", "#F3EADB", "#6B3E26"))
    tiles = "".join(f'<div style="width:200px;height:250px;border-radius:14px;background:{bg};color:{fg};padding:18px;position:relative;box-shadow:0 18px 30px -16px #0006"><div style="font-size:12px;letter-spacing:.12em;opacity:.7">{k}</div><div style="font-size:64px;font-weight:700;margin-top:30px">{v}</div>{"<div style=position:absolute;left:0;right:0;bottom:0;height:70px;background:#E9A23B;border-radius:0_0_14px_14px></div>" if k == "BOTTOM BAND" else ""}</div>' for k, v, bg, fg in refs)
    body = tut_head(14, "Inspiration boards and free stock", "Send screenshots you like. Claude finds the patterns and palette, never copies, and finds free media with licences.")
    body += f'''<img class="shot" src="{u(D / "moodboard.jpg")}" style="position:absolute;left:64px;top:280px;width:480px;height:auto">
    <div style="position:absolute;left:600px;top:290px"><div class="kick" style="font-size:16px">Patterns found</div><div style="display:flex;gap:16px;margin-top:12px">{tiles}</div>
      <div class="kick" style="font-size:16px;margin-top:28px">Palette</div><div style="display:flex;gap:10px;margin-top:12px">{''.join(f'<div><div style="width:110px;height:64px;border-radius:12px;background:{c};box-shadow:inset 0 0 0 1px #0001"></div><div class="sub" style="text-align:left;margin-top:4px">{c}</div></div>' for c in pal)}</div></div>
    <div class="card" style="position:absolute;left:600px;top:730px;width:936px;padding:20px 24px;font-size:19px;line-height:1.55">
      <b>Free stock, no key:</b> Openverse · Wikimedia Commons · NASA · Art Institute of Chicago · Cleveland Museum of Art · Iconify<br>
      <b>Free key:</b> Pixabay · Freesound · Pexels (existing keys) &nbsp; <b>By hand:</b> Mixkit · Coverr · LottieFiles · Kenney</div>'''
    return w, h, "cream", body


def install():
    w, h = 1600, 900
    steps = (("Open claude.ai", "in your phone's browser"), ("Customize, Plugins", "desktop-site view if needed"), ("Add marketplace", "yasserlhmd/studio-hub"),
             ("Install, sync on", "updates arrive by themselves"), ("Two settings", "code execution, artifacts"), ('"Set up my brand"', "in the Claude app"))
    def scr(i, t):
        inner = {
            0: '<div style="margin:120px 18px 0;padding:12px 14px;border-radius:12px;background:#f1efe9;font-size:14px;color:#555">claude.ai</div>',
            1: '<div style="margin:110px 18px 0;font-size:15px;color:#222"><div style="padding:10px 0;border-bottom:1px solid #eee">Projects</div><div style="padding:10px 0;border-bottom:1px solid #eee;font-weight:700;color:#B4501A">Customize</div><div style="padding:10px 12px;margin-top:8px;border-radius:10px;background:#F6EFE1;font-weight:700">Plugins</div></div>',
            2: '<div style="margin:110px 16px 0;padding:14px;border-radius:14px;border:1px solid #ddd;font-size:14px;color:#222"><b>Add marketplace</b><div style="margin-top:10px;padding:10px;border-radius:8px;background:#f5f5f5;font-family:monospace;font-size:13px">yasserlhmd/studio-hub</div></div>',
            3: f'<div style="margin:110px 16px 0;padding:14px;border-radius:14px;border:1px solid #ddd;font-size:14px;color:#222;display:flex;gap:10px;align-items:center"><div style="width:44px;height:44px;flex:none">{MARK}</div><div><b>Content Studio</b><div style="color:#1F7A5A;font-size:13px">Installed · Sync on</div></div></div>',
            4: '<div style="margin:110px 16px 0;font-size:14px;color:#222">' + "".join(f'<div style="display:flex;justify-content:space-between;align-items:center;padding:12px 0;border-bottom:1px solid #eee">{t}<span style="width:40px;height:24px;border-radius:12px;background:#1F7A5A;position:relative"><i style="position:absolute;right:3px;top:3px;width:18px;height:18px;border-radius:50%;background:#fff"></i></span></div>' for t in ("Code execution", "Artifacts")) + '</div>',
            5: '<div style="margin:110px 14px 0;font-size:14px;color:#222"><div style="margin-left:auto;width:max-content;background:#E9E3D6;border-radius:16px 16px 4px 16px;padding:10px 12px">set up my brand</div><div style="margin-top:10px;background:#fff;border:1px solid #e6e0d4;border-radius:14px;padding:10px 12px">Checking your setup first…</div></div>',
        }[i]
        return f'<div style="text-align:center"><div class="phone" style="width:210px;height:400px;padding:9px;border-radius:38px"><div class="scr" style="border-radius:30px;background:#fff">{inner}</div></div><div style="margin-top:16px"><span class="num" style="width:38px;height:38px;font-size:18px">{i + 1}</span></div><div class="lbl" style="margin-top:8px">{t[0]}</div><div class="sub">{t[1]}</div></div>'
    body = f'''<div style="position:absolute;left:64px;top:56px"><div class="kick">Install from your phone</div><h1 style="font-size:64px;margin-top:10px">Five minutes, no computer</h1>
      <p style="font-size:26px;margin-top:12px;opacity:.8">Install once in your phone's browser, then use Content Studio every day in the Claude app.</p></div>
    <div style="position:absolute;left:64px;top:290px;display:flex;gap:40px">{''.join(scr(i, t) for i, t in enumerate(steps))}</div>'''
    return w, h, "dark", body


def brandsheet():
    w, h = 1600, 1000
    sw = (("Studio Green", "#123A2C", "#fff"), ("Pine", "#1E5A45", "#fff"), ("Leaf", "#3E7A5C", "#fff"), ("Cream", "#F6EFE1", "#14231D"), ("Paper", "#FFFBF3", "#14231D"),
          ("Saffron", "#D4651F", "#fff"), ("Ember", "#B4501A", "#fff"), ("Flame", "#F08A3C", "#14231D"), ("Gold", "#EDB44A", "#14231D"), ("Ink", "#14231D", "#fff"))
    body = f'''<div style="position:absolute;left:64px;top:56px"><div class="kick">Brand</div><h1 style="font-size:64px;margin-top:10px">The Content Studio look</h1></div>
    <div style="position:absolute;left:64px;top:200px;width:300px;height:300px">{svg("app-icon.svg").replace('width="512" height="512"', 'width="300" height="300"')}</div>
    <div style="position:absolute;left:420px;top:210px;height:110px">{sized(LOGO_L, 110)}</div>
    <div style="position:absolute;left:420px;top:350px;height:110px;padding:14px 20px;border-radius:18px;background:#123A2C">{sized(LOGO_AR_D, 84)}</div>
    <div style="position:absolute;left:1180px;top:210px;width:356px;font-size:20px;line-height:1.5"><b>The Spark Card.</b> A post card with three slides, one playing, and a gold spark: one sentence becoming finished content.</div>
    <div style="position:absolute;left:64px;top:560px;display:grid;grid-template-columns:repeat(5,1fr);gap:14px;width:1472px">
      {''.join(f'<div style="height:150px;border-radius:18px;background:{c};color:{t};padding:16px 18px;box-shadow:inset 0 0 0 1px #0000000f"><b style="font-size:22px">{n}</b><div style="font-size:17px;opacity:.85;margin-top:4px">{c}</div></div>' for n, c, t in sw)}</div>
    <div style="position:absolute;left:64px;top:910px;font-size:22px"><b>Readex Pro</b> for Arabic and Latin · 700 headlines · 400 body · sentence case · no em-dashes</div>'''
    return w, h, "light", body


def avatar(bg="#F6EFE1", scarf="#1E5A45", mouth="smile", size=220, extra=""):
    """An original flat character (no real person), for the character lab pictures."""
    m = {"smile": '<path d="M88 132 Q100 144 112 132" stroke="#5a3a2a" stroke-width="4" fill="none" stroke-linecap="round"/>',
         "open": '<ellipse cx="100" cy="136" rx="10" ry="8" fill="#5a3a2a"/>'}[mouth]
    return f'''<svg width="{size}" height="{size * 1.2:.0f}" viewBox="0 0 200 240" style="display:block"><rect width="200" height="240" rx="18" fill="{bg}"/>{extra}
      <path d="M30 240 Q30 175 100 168 Q170 175 170 240 Z" fill="{scarf}"/>
      <path d="M52 112 Q52 46 100 44 Q148 46 148 112 Q150 170 100 182 Q50 170 52 112 Z" fill="{scarf}"/>
      <ellipse cx="100" cy="112" rx="36" ry="44" fill="#C99D7A"/>
      <circle cx="86" cy="106" r="4.5" fill="#2b1d16"/><circle cx="114" cy="106" r="4.5" fill="#2b1d16"/>
      <path d="M78 94 Q86 89 94 93 M106 93 Q114 89 122 94" stroke="#2b1d16" stroke-width="3" fill="none" stroke-linecap="round"/>{m}</svg>'''


def t15():
    w, h = 1600, 900
    lines = ("هلا والله، اليوم", "بعلمكم ثلاث طرق", "تخلون شغلكم أسرع.", "الطريقة الأولى:", "رتبوا مهامكم من الليل.")
    prompter = f'''<div style="background:#0E1512;height:100%;padding:96px 18px 18px;color:#fff;font-size:24px;line-height:1.7;text-align:center;direction:rtl">
      {''.join(f'<div style="opacity:{1 if i == 1 else 0.45}">{t}</div>' for i, t in enumerate(lines))}
      <div style="position:absolute;bottom:40px;left:50%;transform:translateX(-50%);width:66px;height:66px;border-radius:50%;border:4px solid #fff;display:grid;place-items:center"><div style="width:46px;height:46px;border-radius:50%;background:#E5484D"></div></div></div>'''
    import random
    random.seed(7)
    bars = "".join(f'<i style="display:inline-block;width:4px;margin-right:3px;height:{random.randint(6, 54)}px;background:var(--saffron);border-radius:2px;vertical-align:middle"></i>' for _ in range(70))
    pairs = (("علوم", "تلومي"), ("توظفت", "توزضت"), ("هندسة", "حندسة"), ("نيويورك", "نويورك"))
    opts = (("Keep my voice", "Cleaned reading. Best for dialect. Nothing AI-made.", "var(--leaf)"),
            ("Another voice, my pronunciation", "Same words, same way of saying them, a different voice.", "var(--gold)"),
            ("My cloned voice, new script", "No recording next time. Plays for you first.", "var(--saffron)"))
    body = tut_head(15, "Your dialect, your voice", "Read the script once on the teleprompter. Your reading decides how every word sounds.")
    body += f'''{phone(None, 270, 500, "position:absolute;left:84px;top:270px", prompter)}
    <div class="card" style="position:absolute;left:400px;top:290px;width:520px;padding:22px 24px">
      <div class="kick" style="font-size:16px">Script fixes the spelling, your voice keeps the timing</div>
      <div style="height:64px;overflow:hidden;white-space:nowrap;margin:12px 0">{bars}</div>
      {''.join(f'<div style="display:flex;justify-content:space-between;align-items:center;padding:9px 0;border-bottom:1px solid #eee;font-size:21px" dir="rtl"><span><b>{a}</b></span><span style="opacity:.55;text-decoration:line-through">{b}</span></div>' for a, b in pairs)}
      <div style="font-size:16px;opacity:.65;margin-top:10px">Real result on recorded Levantine Arabic speech</div></div>
    <div style="position:absolute;left:960px;top:290px;display:grid;gap:16px;width:576px">
      {''.join(f'<div class="card" style="padding:20px 22px;border-left:8px solid {c}"><b style="font-size:24px">{t}</b><div style="font-size:18px;opacity:.75;margin-top:6px">{d}</div></div>' for t, d, c in opts)}</div>'''
    return w, h, "cream", body + footer(False)


def t16():
    w, h = 1600, 900
    cafe = '<rect x="0" y="150" width="200" height="90" fill="#8B5E3C"/><rect x="18" y="40" width="50" height="70" rx="6" fill="#ffffff55"/><rect x="132" y="40" width="50" height="70" rx="6" fill="#ffffff55"/>'
    body = tut_head(16, "You or your character, anywhere", "Register a face once, with consent. Then new images, talking videos and short clips with the same look.", True)
    body += f'''<div class="card" style="position:absolute;left:64px;top:290px;width:330px;padding:22px;color:var(--ink)">
      <div class="kick" style="font-size:16px;color:var(--ember)">Consent record</div>
      <div style="font-size:20px;margin-top:10px;line-height:1.6"><b>Mira</b><br>Original character<br><span style="opacity:.7">Created by the profile owner</span></div>
      <div style="display:flex;gap:8px;margin-top:16px">{avatar(size=88)}{avatar("#EAD9C3", size=88)}{avatar("#DCE7DF", size=88)}</div>
      <div style="font-size:15px;opacity:.65;margin-top:10px">Reference stills: sharpest frames with a face</div></div>
    <div style="position:absolute;left:440px;top:290px;display:flex;gap:26px">
      <div>{avatar("#D9A066", extra=cafe, size=300)}<div class="lbl">New image: in a cafe</div></div>
      <div>{phone(None, 220, 390, "", '<div style="background:#1E5A45;height:100%;display:grid;place-items:center">' + avatar("#1E5A45", "#123A2C", "open", 196) + '<div style="position:absolute;bottom:70px;left:0;right:0;text-align:center;color:#fff;font-weight:700;font-size:22px;direction:rtl">أهلاً، أنا ميرا</div></div>')}<div class="lbl">Talking video, lip-synced</div></div>
      <div>{avatar("#F2C46D", size=300)}<div class="lbl">Short clip from a new image</div></div></div>
    <div style="position:absolute;left:440px;top:780px;display:flex;gap:12px"><span class="tag">Never public figures</span><span class="tag">AI label on every post</span><span class="tag">One character, one profile</span></div>'''
    return w, h, "dark", body


ALL = {"hero": (hero, "png"), "social-preview": (social, "png"), "how-it-works": (loop, "png"), "showcase": (showcase, "jpg"),
       "install-phone": (install, "png"), "brand-sheet": (brandsheet, "png"),
       "tut-01": (t01, "jpg"), "tut-02": (t02, "jpg"), "tut-03": (t03, "jpg"), "tut-04": (t04, "jpg"), "tut-05": (t05, "jpg"),
       "tut-06": (t06, "jpg"), "tut-07": (t07, "jpg"), "tut-08": (t08, "jpg"), "tut-09": (t09, "jpg"), "tut-10": (t10, "jpg"),
       "tut-11": (t11, "jpg"), "tut-12": (t12, "jpg"), "tut-13": (t13, "jpg"), "tut-14": (t14, "jpg"), "tut-15": (t15, "jpg"), "tut-16": (t16, "jpg")}


def main(names):
    IMG.mkdir(parents=True, exist_ok=True)
    tmp = HERE / "_build.html"
    with sync_playwright() as p:
        b = p.chromium.launch()
        for name in names or ALL:
            fn, ext = ALL[name]
            w, h, cls, body = fn()
            tmp.write_text(page_html(w, h, cls, body), encoding="utf-8")
            pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=1.5 if name in ("hero", "social-preview") else 1.25)
            pg.goto(tmp.as_uri())
            pg.evaluate("document.fonts.ready")
            pg.wait_for_timeout(300)
            raw = IMG / f"{name}.png"
            pg.screenshot(path=str(raw))
            pg.close()
            im = Image.open(raw).convert("RGB")
            if name == "social-preview":
                im = im.resize((1280, 640), Image.LANCZOS)
            if ext == "jpg":
                raw.unlink()
                im.save(IMG / f"{name}.jpg", quality=86, optimize=True, progressive=True)
            else:
                im.save(raw, optimize=True)
            print("wrote", name, ext)
        b.close()
    tmp.unlink(missing_ok=True)


if __name__ == "__main__":
    main(sys.argv[1:])
