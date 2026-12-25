"""Anime-scene dialogue for animate.py: two original characters face each other in a drawn setting,
with cel shading, bold outlines, gestures, a moving camera (wide shot, then cuts to the speaker with a
slow push-in), anime subtitles and small effects. All drawn in SVG; no images, no GPU.

Used by animate.py when a `dialogue` scene has `"view": "scene"`.
"""
import html
import re

HEX = re.compile(r"^#[0-9a-fA-F]{3,8}$")
LINE = "#1B1210"
SETTINGS = ["kitchen", "diwaniya", "studio", "street"]
FX = ["sparkle", "shock", "sweat", "heart", "think"]


def _c(v, d):
    return v if isinstance(v, str) and HEX.match(v) else d


def _t(s):
    return html.escape(str(s or "").replace("\u2014", ","))


def shade(hexc, f):
    h = hexc.lstrip("#")
    if len(h) == 3:
        h = "".join(ch * 2 for ch in h)
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    if f >= 1:
        r, g, b = (int(v + (255 - v) * (f - 1)) for v in (r, g, b))
    else:
        r, g, b = (int(v * f) for v in (r, g, b))
    return "#%02x%02x%02x" % (min(r, 255), min(g, 255), min(b, 255))


def side_character_svg(c, cid):
    """A three-quarter view character facing right (mirror it to face left). Upper body with one gesturing arm.
    Moving parts carry classes the seek script animates: .hd (head), .eyes, .mo/.tg/.th/.lp (mouth), .arm."""
    skin = _c(c.get("skin"), "#EBC29C")
    hair = _c(c.get("hair"), "#22160F")
    shirt = _c(c.get("shirt"), "#FFFFFF")
    iris = _c(c.get("eyes"), "#3A2414")
    hs = c.get("hair_style") or "short"
    sk_s, sh_s, hr_s = shade(skin, 0.8), shade(shirt, 0.82), shade(hair, 0.65)
    o = f'stroke="{LINE}" stroke-width="3.2" stroke-linejoin="round"'
    # torso (thobe or abaya), cel shadow on the far side
    torso = (f'<path d="M44 520 Q46 352 98 306 Q150 286 204 306 Q254 348 258 520 Z" fill="{shirt}" {o}/>'
             f'<path d="M44 520 Q46 352 98 306 Q110 300 122 298 Q98 380 104 520 Z" fill="{sh_s}"/>'
             f'<path d="M136 294 Q152 320 170 294" fill="none" {o}/>')
    neck = (f'<path d="M134 236 L134 292 Q152 306 172 292 L172 236 Z" fill="{skin}" {o}/>'
            f'<path d="M134 236 L172 236 L172 258 Q152 272 134 258 Z" fill="{sk_s}"/>')
    back = ""
    if hs == "hijab":
        back = (f'<path d="M78 166 Q70 52 160 46 Q244 50 246 150 L258 290 Q260 330 214 326 L100 326 Q58 316 62 280 Z" fill="{hair}" {o}/>'
                f'<path d="M80 200 Q76 290 98 340" fill="none" stroke="{hr_s}" stroke-width="5" stroke-linecap="round"/>')
    elif hs == "ghutra":
        back = (f'<path d="M74 160 Q68 46 160 40 Q248 44 250 146 L266 300 Q240 328 196 322 L104 322 Q60 314 56 280 Z" fill="#FBFAF6" {o}/>'
                f'<path d="M84 190 Q80 280 100 334 M236 190 Q246 270 236 334" fill="none" stroke="#D9D3C8" stroke-width="5" stroke-linecap="round"/>')
    elif hs == "long":
        back = f'<path d="M84 150 Q70 300 96 352 L214 352 Q242 300 232 150 Z" fill="{hair}" {o}/>'
    head = (f'<ellipse cx="124" cy="168" rx="13" ry="18" fill="{skin}" {o}/>'
            f'<path d="M98 150 Q96 72 162 68 Q222 70 230 132 Q232 152 242 172 L234 178 Q236 200 226 218 Q210 244 178 250 Q142 252 120 226 Q100 200 98 150 Z" fill="{skin}" {o}/>'
            f'<path d="M104 150 Q112 126 140 118 Q120 140 118 180 Q106 172 104 150 Z" fill="{sk_s}" opacity=".45"/>')
    if hs == "hijab":
        front = (f'<path d="M96 168 Q88 64 162 58 Q240 62 240 140 Q236 104 196 92 Q150 84 118 116 Q104 136 108 200 Q96 196 96 168 Z" fill="{hair}" {o}/>'
                 f'<path d="M120 230 Q130 268 176 262 Q148 280 112 262 Z" fill="{hair}" {o}/>')
    elif hs == "ghutra":
        front = (f'<path d="M92 170 Q84 56 162 50 Q244 54 244 140 Q238 100 196 88 Q148 80 116 112 Q102 134 106 200 Q92 196 92 170 Z" fill="#FBFAF6" {o}/>'
                 f'<path d="M108 64 Q160 40 230 70" fill="none" stroke="#111" stroke-width="9" stroke-linecap="round"/>'
                 f'<path d="M106 78 Q160 54 234 84" fill="none" stroke="#222" stroke-width="8" stroke-linecap="round"/>')
    elif hs == "bald":
        front = ""
    else:
        front = (f'<path d="M96 160 Q86 60 164 58 Q236 60 238 128 Q222 104 204 108 Q206 92 190 88 Q170 112 140 106 Q150 96 146 88 Q120 112 110 150 Q104 168 96 160 Z" fill="{hair}" {o}/>'
                 f'<path d="M150 74 Q186 66 214 82" fill="none" stroke="{shade(hair, 1.6)}" stroke-width="5" stroke-linecap="round"/>')
    # eyes: near (bigger) and far (narrower), both looking right
    eyes = (f'<ellipse cx="170" cy="150" rx="15" ry="19" fill="#fff" {o}/>'
            f'<ellipse cx="176" cy="153" rx="10" ry="14" fill="{iris}"/><ellipse cx="178" cy="154" rx="5" ry="7.5" fill="#0D0806"/>'
            f'<circle cx="181" cy="146" r="4" fill="#fff"/><circle cx="172" cy="161" r="1.8" fill="#fff"/>'
            f'<ellipse cx="216" cy="149" rx="9" ry="17" fill="#fff" {o}/>'
            f'<ellipse cx="219" cy="152" rx="6" ry="12" fill="{iris}"/><ellipse cx="220" cy="153" rx="3.2" ry="6.5" fill="#0D0806"/>'
            f'<circle cx="222" cy="146" r="2.6" fill="#fff"/>'
            f'<path d="M152 138 Q170 126 190 136 M206 136 Q218 128 228 136" fill="none" stroke="{LINE}" stroke-width="5" stroke-linecap="round"/>')
    brow_c = LINE if hs in ("hijab", "ghutra") else hair
    brows = f'<path class="br" d="M150 118 Q170 110 190 116 M206 116 Q218 111 230 117" fill="none" stroke="{brow_c}" stroke-width="5" stroke-linecap="round"/>'
    nose = f'<path d="M236 168 L244 180 L234 182" fill="none" stroke="{LINE}" stroke-width="2.4" stroke-linejoin="round"/>'
    blush = '<ellipse cx="180" cy="190" rx="13" ry="5" fill="#F07C7C" opacity=".45"/>' if not c.get("beard") else ""
    beard = (f'<path d="M126 214 Q140 250 178 252 Q214 248 226 214 Q216 236 196 240 Q176 230 160 238 Q140 236 126 214 Z" fill="{hair}" {o}/>'
             f'<path d="M196 200 Q212 196 226 202" fill="none" stroke="{hair}" stroke-width="5" stroke-linecap="round"/>') if c.get("beard") else ""
    mouth = (f'<g><ellipse class="mo" cx="212" cy="214" rx="9" ry="2" fill="#3E0F0F" stroke="{LINE}" stroke-width="2"/>'
             f'<ellipse class="tg" cx="212" cy="217" rx="5" ry="0" fill="#D96161"/>'
             f'<rect class="th" x="205" y="212" width="14" height="0" rx="2" fill="#FBF7F2"/>'
             f'<path class="lp" d="M203 214 Q212 218 221 213" stroke="{LINE}" stroke-width="2.4" fill="none" stroke-linecap="round"/></g>')
    hand = skin
    arm = (f'<g class="arm"><path d="M196 322 Q222 366 230 414 L208 420 Q200 380 176 344 Z" fill="{shirt}" {o}/>'
           f'<path d="M230 414 Q250 398 262 376 L244 366 Q234 386 208 406 Z" fill="{shirt}" {o}/>'
           f'<circle cx="257" cy="364" r="14" fill="{hand}" {o}/></g>')
    return (f'<svg class="chr side" id="{cid}" data-mx="212" data-my="214" data-ey="150" data-px="160" data-py="300" data-ax="196" data-ay="324" '
            f'viewBox="0 0 300 520" role="img" aria-label="{_t(c.get("name", ""))}">'
            f'{torso}<g class="hd">{back}{neck}{head}{front}{brows}<g class="eyes">{eyes}</g>{nose}{blush}{beard}{mouth}</g>{arm}</svg>')


def setting_svg(name, th):
    """A drawn anime background, 1080x1920 design units, scaled to cover."""
    acc = th.get("accent", "#EDB44A")
    o = f'stroke="{LINE}" stroke-width="5" stroke-linejoin="round"'
    if name == "diwaniya":
        art = ('<rect width="1080" height="1920" fill="#E9D7B5"/>'
               f'<path d="M300 300 Q540 120 780 300 L780 900 L300 900 Z" fill="#9FD3F0" {o}/><path d="M540 160 L540 900 M300 600 L780 600" stroke="{LINE}" stroke-width="5"/>'
               f'<rect x="0" y="1230" width="1080" height="690" fill="#8E2F2A" {o}/>'
               + "".join(f'<path d="M{x} 1300 l60 60 l-60 60 l-60 -60 Z" fill="none" stroke="#E7B65A" stroke-width="5"/>' for x in range(90, 1080, 180))
               + f'<rect x="-10" y="1060" width="1100" height="190" rx="40" fill="#3D6B4F" {o}/>'
               + "".join(f'<rect x="{x}" y="1000" width="150" height="110" rx="34" fill="{c}" {o}/>' for x, c in ((60, acc), (270, "#D4651F"), (660, "#D4651F"), (870, acc))))
    elif name == "studio":
        art = ('<rect width="1080" height="1920" fill="#22303C"/>'
               f'<circle cx="540" cy="700" r="380" fill="{acc}" opacity=".85" {o}/>'
               '<rect x="0" y="1250" width="1080" height="670" fill="#16212B"/>'
               f'<rect x="140" y="1180" width="800" height="90" rx="20" fill="#5B4636" {o}/>'
               f'<path d="M300 1180 L300 1000 M780 1180 L780 1000" stroke="{LINE}" stroke-width="10"/><circle cx="300" cy="980" r="34" fill="#444" {o}/><circle cx="780" cy="980" r="34" fill="#444" {o}/>')
    elif name == "street":
        art = ('<rect width="1080" height="1920" fill="#FBD9A8"/><rect width="1080" height="900" fill="#8FD0F2"/>'
               + "".join(f'<rect x="{x}" y="{y}" width="200" height="{900 - y + 300}" fill="{c}" {o}/>' for x, y, c in ((-20, 380, "#E7C9A0"), (200, 260, "#F3E2C4"), (440, 420, "#D9B48A"), (680, 300, "#EED7B0"), (900, 460, "#E2C29A")))
               + f'<rect x="0" y="1200" width="1080" height="720" fill="#A99A86" {o}/>'
               f'<circle cx="880" cy="200" r="90" fill="#FFF3B0" {o}/>')
    else:  # kitchen
        art = ('<rect width="1080" height="1920" fill="#F6E8CC"/>'
               + "".join(f'<rect x="{x}" y="820" width="90" height="90" fill="none" stroke="#E2CDA6" stroke-width="4"/>' for x in range(0, 1080, 90))
               + f'<rect x="300" y="240" width="480" height="420" rx="16" fill="#A8DCF5" {o}/><path d="M540 240 L540 660 M300 450 L780 450" stroke="{LINE}" stroke-width="5"/>'
               f'<rect x="60" y="300" width="180" height="16" fill="#8A5A3A" {o}/><rect x="840" y="300" width="180" height="16" fill="#8A5A3A" {o}/>'
               + "".join(f'<rect x="{x}" y="230" width="44" height="70" rx="10" fill="{c}" {o}/>' for x, c in ((80, acc), (140, "#D4651F"), (870, "#3D6B4F"), (930, acc)))
               + f'<path d="M150 0 L150 120" stroke="{LINE}" stroke-width="4"/><circle cx="150" cy="150" r="46" fill="#3D6B4F" {o}/>'
               f'<rect x="-10" y="1180" width="1100" height="760" fill="#B88355" {o}/><rect x="-10" y="1180" width="1100" height="60" fill="#D7A274" {o}/>'
               f'<ellipse cx="540" cy="1215" rx="120" ry="26" fill="#F4F0E8" {o}/><path d="M470 1205 Q540 1150 610 1205" fill="#D4651F" {o}/>')
    return f'<svg class="bgset" viewBox="0 0 1080 1920" preserveAspectRatio="xMidYMid slice" aria-hidden="true">{art}</svg>'


def fx_svg(kind, i):
    """A small anime effect placed near the speaker's head for one line."""
    o = f'stroke="{LINE}" stroke-width="4" stroke-linejoin="round"'
    art = {
        "sparkle": "".join(f'<path d="M{x} {y} l8 22 l22 8 l-22 8 l-8 22 l-8 -22 l-22 -8 l22 -8 Z" fill="#FFE27A" {o}/>' for x, y in ((40, 30), (150, 10), (110, 110))),
        "shock": "".join(f'<path d="M100 100 L{100 + 90 * dx} {100 + 90 * dy}" stroke="{LINE}" stroke-width="7" stroke-linecap="round"/>' for dx, dy in ((-1, -0.3), (-0.6, -1), (0, -1.1), (0.6, -1), (1, -0.3))),
        "sweat": f'<path d="M120 20 Q150 70 120 90 Q90 70 120 20 Z" fill="#9FD8FF" {o}/>',
        "heart": f'<path d="M100 150 C40 110 40 50 80 50 C95 50 100 62 100 70 C100 62 105 50 120 50 C160 50 160 110 100 150 Z" fill="#FF7A90" {o}/>',
        "think": f'<circle cx="60" cy="140" r="12" fill="#fff" {o}/><circle cx="90" cy="100" r="18" fill="#fff" {o}/><ellipse cx="150" cy="50" rx="56" ry="38" fill="#fff" {o}/>',
    }.get(kind, "")
    return f'<svg class="fx" viewBox="0 0 200 200" aria-hidden="true">{art}</svg>' if art else ""


def scene_markup(sc, start, W, H, th, cast, who, char_ids):
    """Markup for the camera world (setting + two facing characters + effects) and the subtitles.
    Returns (world_html, subs_html, camera_keys) where camera_keys = [[t0, t1, scale, fx, fy], ...] in px."""
    setting = sc.get("setting") if sc.get("setting") in SETTINGS else "kitchen"
    chars = []
    for j, sp in enumerate(who):
        c = cast.get(sp, {})
        side = "L" if j == 0 else "R"
        sc_ = max(0.6, min(1.2, float(c.get("scale", 1) or 1)))
        chars.append(f'<div class="act act{side}" style="width:{int(W * 0.52 * sc_)}px">{side_character_svg(c, char_ids[j])}</div>')
    fxs = []
    for ln in sc["_lines"]:
        k = ln.get("fx")
        if k in FX:
            j = who.index(ln["speaker"]) if ln["speaker"] in who else 0
            fxs.append(f'<div class="fxw fx{"L" if j == 0 else "R"}" style="animation-delay:{ln["_t0"]:.3f}s;animation-duration:{max(0.1, ln["_t1"] - ln["_t0"]):.3f}s">{fx_svg(k, j)}</div>')
    subs = "".join(
        f'<div class="asub" style="animation-delay:{ln["_t0"]:.3f}s;animation-duration:{max(0.1, ln["_t1"] - ln["_t0"]):.3f}s" dir="auto">'
        f'<b style="color:{_c(cast.get(ln["speaker"], {}).get("color"), th.get("accent", "#EDB44A"))}">{_t(cast.get(ln["speaker"], {}).get("name", ln["speaker"]))}</b>'
        f'<span>{_t(ln.get("text", ""))}</span></div>' for ln in sc["_lines"])
    # camera: wide first, then cut to the speaker (close), every third line a medium two-shot
    head_y = H * 0.50
    xs = {0: W * 0.27, 1: W * 0.73}
    keys = []
    for n, ln in enumerate(sc["_lines"]):
        j = who.index(ln["speaker"]) if ln["speaker"] in who else 0
        shot = sc.get("shots", [None] * 99)[n] if isinstance(sc.get("shots"), list) and n < len(sc["shots"]) else None
        if shot not in ("wide", "medium", "close"):
            shot = "wide" if n == 0 else ("medium" if n % 3 == 2 else "close")
        s, fx, fy = {"wide": (1.0, W / 2, H / 2), "medium": (1.3, W / 2, head_y + H * 0.06), "close": (1.85, xs[j] + (W * 0.05 if j == 0 else -W * 0.05), head_y)}[shot]
        keys.append([round(ln["_t0"] - (0.45 if n == 0 else 0.0), 3), round(ln["_t1"] + float(ln.get("pause", 0.35)), 3), s, round(fx, 1), round(fy, 1)])
    title = f'<h2 class="atitle rise" style="animation-delay:{start + 0.1:.2f}s" dir="auto">{_t(sc.get("title", ""))}</h2>' if sc.get("title") else ""
    world = f'<div class="world">{setting_svg(setting, th)}{"".join(chars)}{"".join(fxs)}</div>'
    return world, title + f'<div class="asubs">{subs}</div>', keys


def css(W, H, lab):
    return f"""
.cam{{position:absolute;inset:0;overflow:hidden}}.world{{position:absolute;left:0;top:0;width:{W}px;height:{H}px;transform-origin:0 0}}
.bgset{{position:absolute;inset:0;width:100%;height:100%}}
.act{{position:absolute;bottom:{int(H * 0.17)}px;width:{int(W * 0.52)}px}}.act .chr{{width:100%;height:auto;display:block}}
.actL{{left:{int(-W * 0.07)}px}}.actR{{right:{int(-W * 0.07)}px;transform:scaleX(-1)}}
.fxw{{position:absolute;top:{int(H * 0.30)}px;width:{int(W * 0.16)}px;opacity:0;animation-name:capv;animation-timing-function:linear;animation-fill-mode:none}}
.fxL{{left:{int(W * 0.30)}px}}.fxR{{right:{int(W * 0.30)}px}}.fxw svg{{width:100%;height:auto}}
.asubs{{position:absolute;left:5%;right:5%;bottom:5%;display:flex;justify-content:center}}
.asub{{position:absolute;bottom:0;opacity:0;text-align:center;font-weight:800;font-size:{int(lab * 1.15)}px;line-height:1.3;color:#fff;
  text-shadow:0 0 6px #000,2px 2px 0 #000,-2px 2px 0 #000,2px -2px 0 #000,-2px -2px 0 #000;animation-name:capv;animation-timing-function:linear;animation-fill-mode:none}}
.asub b{{display:block;font-size:.62em;margin-bottom:.15em}}
.atitle{{position:absolute;top:5%;left:6%;right:6%;color:#fff;text-shadow:2px 2px 0 #000,-2px -2px 0 #000,2px -2px 0 #000,-2px 2px 0 #000;z-index:2}}
"""


SEEK_JS = """
  for (const sc of (window.__cams || [])) {
    const w = R.getElementById(sc.id); if (!w) continue;
    const t = tt - at(w);
    let k = null;
    for (const c of sc.keys) { if (t >= c[0] && t < c[1]) { k = c; break; } }
    if (!k) k = t < sc.keys[0][0] ? sc.keys[0] : sc.keys[sc.keys.length - 1];
    const p = Math.max(0, Math.min(1, (t - k[0]) / Math.max(0.1, k[1] - k[0])));
    const s = k[2] * (1 + 0.05 * p);
    let tx = window.__W / 2 - k[3] * s, ty = window.__H / 2 - k[4] * s;
    tx = Math.min(0, Math.max(window.__W - window.__W * s, tx)); ty = Math.min(0, Math.max(window.__H - window.__H * s, ty));
    w.style.transform = `translate(${tx.toFixed(1)}px,${ty.toFixed(1)}px) scale(${s.toFixed(4)})`;
  }
"""
