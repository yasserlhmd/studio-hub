#!/usr/bin/env python3
"""Content Studio animate: storyboard JSON to an animated video made from code. Free, frame-exact.

  animate.py render story.json --out reel.mp4 [--html reel.html] [--audio vo.wav] [--timings vo.timings.json] [--beat 100]
                               [--still 1.5 --out cover.png] [--fps 30] [--draft]
  animate.py looks --about "<topic>" [--used paper]   the looks that fit this content, best first
  animate.py preview story.json --out preview.html [--audio vo.wav]   play and edit it on any phone, nothing rendered
  animate.py apply story.json changes.txt --out story.json           put the edits from that page into the story
  animate.py scenes                      list scene types, styles, backgrounds and transitions
  animate.py example --out story.json    write a starter storyboard

Text, numbers, charts, lists and SVG drawings move with CSS keyframes and a seekable clock: every frame is
set exactly in headless Chromium (Playwright), then FFmpeg encodes it. Arabic shapes and runs right to left
correctly because the browser lays out the text. `--html` also saves the composition as one self-contained
page: open it in a browser to preview, publish it as a page, or render it again later. No paid service,
no account, no Node build step.

Storyboard: {"size": "1080x1920", "fps": 30, "theme": {"bg", "ink", "accent", "accent2", "font"},
             "look": "clean|tiles|paper|docu|glass|doodle",
             "background": "solid|drift|grid|dots|grain", "transition": "fade|slide|wipe|zoom|none",
             "scenes": [{"type": "...", "seconds": 3, ...}]}
"""
import argparse
import html
import json
import re
import shutil
import subprocess
import tempfile
from importlib import import_module as _im
from pathlib import Path

try:
    import anime_scene
    import looks
except ImportError:
    anime_scene = _im("skills.production.scripts.anime_scene")
    looks = _im("skills.production.scripts.looks")
try:
    from motion import _font_face, _ink_for, size_of
except ImportError:  # imported as a module from elsewhere
    from importlib import import_module
    _m = import_module("skills.production.scripts.motion")
    _font_face, _ink_for, size_of = _m._font_face, _m._ink_for, _m.size_of

SCENES = {
    "kinetic": "Words arrive one by one. Fields: text, style (pop|rise|mask|blur|stamp), emphasis (words to colour).",
    "typewriter": "Text types itself with a blinking cursor. Fields: text, cps (characters per second).",
    "scramble": "Letters decode from noise into the text (Latin and digits; Arabic falls back to mask). Fields: text.",
    "counter": "A big number counts up. Fields: to, from, prefix, suffix, label, digits (latin|arabic).",
    "bars": "A bar chart grows with values. Fields: title, items [{label, value}], unit.",
    "draw": "An SVG drawing draws itself in, with a label. Fields: svg (file path or inline <svg>), shape (check|arrow|heart|star|circle|spark), label.",
    "list": "Points tick in one after another. Fields: title, items [text].",
    "quote": "A quote with a highlighter sweep behind a phrase. Fields: text, highlight, by.",
    "split": "Before and after panels with a sliding wipe. Fields: before, after, before_label, after_label.",
    "logo": "Circle burst reveals a name and a line. Fields: name, line.",
    "tiles": "Boxes that arrive one by one, the first one wide. Fields: title, tiles [{value, label}] (up to 5).",
    "route": "A line travels between places on a drawn map (positions only, no country borders). Fields: title, points [{label, lat, lon}] or [{label, x, y}] with x and y from 0 to 100.",
    "ticker": "A moving band of repeated words over a headline. Fields: band, text.",
    "cta": "Call to action with a pulsing button and a nudging arrow. Fields: text, button.",
    "presenter": "A cartoon or anime presenter from the cast speaks to camera with lip sync, name tag and captions. Fields: speaker, text, audio (wav) or say (spoken text), title.",
    "dialogue": "Two cast members talk like a podcast or chat, lip-synced, active speaker highlighted, captions with names. Fields: lines [{speaker, text, audio or say}], title.",
}
CAST_STYLES = ["cartoon", "anime"]
HAIR = ["short", "long", "curly", "bald", "hijab", "ghutra"]
STYLES = ["pop", "rise", "mask", "blur", "stamp"]
BACKGROUNDS = ["solid", "drift", "grid", "dots", "grain"]
TRANSITIONS = ["fade", "slide", "wipe", "zoom", "none"]
SHAPES = {
    "check": '<svg viewBox="0 0 100 100"><circle cx="50" cy="50" r="44"/><path d="M28 52 L44 67 L73 35"/></svg>',
    "arrow": '<svg viewBox="0 0 100 100"><path d="M14 50 H82"/><path d="M60 28 L84 50 L60 72"/></svg>',
    "heart": '<svg viewBox="0 0 100 100"><path d="M50 84 C20 62 10 46 14 32 C18 18 38 14 50 30 C62 14 82 18 86 32 C90 46 80 62 50 84 Z"/></svg>',
    "star": '<svg viewBox="0 0 100 100"><path d="M50 10 L61 38 L91 39 L67 58 L76 88 L50 70 L24 88 L33 58 L9 39 L39 38 Z"/></svg>',
    "circle": '<svg viewBox="0 0 100 100"><circle cx="50" cy="50" r="40"/><circle cx="50" cy="50" r="24"/></svg>',
    "spark": '<svg viewBox="0 0 100 100"><path d="M50 8 V30 M50 70 V92 M8 50 H30 M70 50 H92 M20 20 L35 35 M65 65 L80 80 M80 20 L65 35 M35 65 L20 80"/></svg>',
}
HEX = re.compile(r"^#[0-9a-fA-F]{3,8}$")
ARABIC = re.compile(r"[؀-ۿݐ-ݿﭐ-﷿ﹰ-﻿]")
EMDASH = "\u2014"


def _c(v, default):
    return v if isinstance(v, str) and HEX.match(v) else default


def _t(s):
    """Escape outside text and drop the em-dash character."""
    return html.escape(str(s or "").replace(EMDASH, ","))


def _dir(s):
    return "rtl" if ARABIC.search(str(s or "")) else "ltr"


def _words(text, emphasis, base_delay, step, cls):
    emph = {w.strip().lower() for w in (emphasis or [])}
    out = []
    for i, w in enumerate(str(text or "").split()):
        e = " em" if w.strip(".,!?؟،").lower() in emph else ""
        out.append(f'<span class="w {cls}{e}" style="animation-delay:{base_delay + i * step:.3f}s">{_t(w)}</span>')
    return " ".join(out)


def _shade(hexc, f):
    """Lighten (f > 1) or darken (f < 1) a hex colour."""
    h = hexc.lstrip("#")
    if len(h) == 3:
        h = "".join(ch * 2 for ch in h)
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    if f >= 1:
        r, g, b = (int(v + (255 - v) * (f - 1)) for v in (r, g, b))
    else:
        r, g, b = (int(v * f) for v in (r, g, b))
    return "#%02x%02x%02x" % (min(r, 255), min(g, 255), min(b, 255))


def _mouth(lip):
    return (f'<g class="mth"><ellipse class="mo" cx="100" cy="143" rx="11" ry="2" fill="#4A1414"/>'
            f'<ellipse class="tg" cx="100" cy="146" rx="6" ry="0" fill="#D96B6B"/>'
            f'<rect class="th" x="91" y="141" width="18" height="0" rx="2" fill="#FBF7F2"/>'
            f'<path class="lp" d="M89 143 Q100 147 111 143" stroke="{lip}" stroke-width="2" fill="none" stroke-linecap="round"/></g>')


def character_svg(c, cid):
    """An original character drawn in SVG (flat cartoon, or shaded anime). Mouth, eyes and head move from the audio."""
    skin, hair, shirt = _c(c.get("skin"), "#E0B48A"), _c(c.get("hair"), "#2B1D14"), _c(c.get("shirt"), "#3E7A5C")
    style = c.get("style") if c.get("style") in CAST_STYLES else "cartoon"
    hs = c.get("hair_style") if c.get("hair_style") in HAIR else "short"
    if style == "anime":
        return _anime_svg(c, cid, skin, hair, shirt, hs)
    back = {"long": f'<path d="M48 92 Q40 180 60 200 L140 200 Q160 180 152 92 Z" fill="{hair}"/>',
            "hijab": f'<path d="M38 104 Q36 40 100 34 Q164 40 162 104 L168 210 Q100 236 32 210 Z" fill="{hair}"/>',
            "ghutra": '<path d="M36 100 Q40 36 100 32 Q160 36 164 100 L172 214 Q100 226 28 214 Z" fill="#F4F1EA"/>'}.get(hs, "")
    front = {"short": f'<path d="M56 84 Q58 42 100 40 Q142 42 144 84 Q128 62 100 64 Q74 62 56 84 Z" fill="{hair}"/>',
             "long": f'<path d="M54 92 Q54 40 100 38 Q146 40 146 92 Q132 60 100 62 Q70 60 54 92 Z" fill="{hair}"/>',
             "curly": "".join(f'<circle cx="{x}" cy="{y}" r="15" fill="{hair}"/>' for x, y in ((62, 66), (80, 50), (100, 45), (120, 50), (138, 66))),
             "bald": "",
             "hijab": f'<path d="M50 96 Q52 44 100 42 Q148 44 150 96 Q140 66 100 64 Q60 66 50 96 Z" fill="{hair}"/>',
             "ghutra": '<path d="M46 96 Q50 40 100 38 Q150 40 154 96 Q140 62 100 60 Q60 62 46 96 Z" fill="#F4F1EA"/><rect x="58" y="52" width="84" height="9" rx="4" fill="#1d1d1d"/>'}[hs]
    eyes = "".join(f'<ellipse cx="{x}" cy="104" rx="5.5" ry="6.5" fill="#1d1d1d"/><circle cx="{x + 2}" cy="102" r="1.6" fill="#fff"/>' for x in (82, 118))
    beard = '<path d="M68 122 Q100 168 132 122 Q130 150 100 156 Q70 150 68 122 Z" fill="%s" opacity=".9"/>' % hair if c.get("beard") else ""
    return (f'<svg class="chr" id="{cid}" viewBox="0 0 200 260" role="img" aria-label="{_t(c.get("name", ""))}">'
            f'<g class="hd">{back}<path d="M30 260 Q34 206 100 200 Q166 206 170 260 Z" fill="{shirt}"/><rect x="88" y="168" width="24" height="30" rx="8" fill="{skin}"/>'
            f'<ellipse cx="100" cy="108" rx="48" ry="56" fill="{skin}"/>{front}'
            f'<path d="M70 86 Q80 80 90 86 M110 86 Q120 80 130 86" stroke="{hair if hs not in ("hijab", "ghutra") else "#2B1D14"}" stroke-width="4" fill="none" stroke-linecap="round"/>'
            f'<g class="eyes">{eyes}</g>{beard}{_mouth("#7A3B3B")}</g></svg>')


def _anime_svg(c, cid, skin, hair, shirt, hs):
    """Shaded anime look: gradients, layered hair with shine, detailed eyes with lashes and two highlights."""
    k = re.sub(r"\W", "", cid)
    iris = _c(c.get("eyes"), "#3B2A6E")
    sk_d, sk_l, hr_d, hr_l = _shade(skin, 0.82), _shade(skin, 1.08), _shade(hair, 0.7), _shade(hair, 1.35)
    sh_d = _shade(shirt, 0.8)
    line = "#3A2420"
    defs = (f'<defs><radialGradient id="sk{k}" cx="45%" cy="38%" r="70%"><stop offset="0" stop-color="{sk_l}"/><stop offset="1" stop-color="{skin}"/></radialGradient>'
            f'<linearGradient id="hr{k}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{hr_l}"/><stop offset=".45" stop-color="{hair}"/><stop offset="1" stop-color="{hr_d}"/></linearGradient>'
            f'<linearGradient id="ir{k}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{_shade(iris, 0.55)}"/><stop offset=".6" stop-color="{iris}"/><stop offset="1" stop-color="{_shade(iris, 1.6)}"/></linearGradient>'
            f'<linearGradient id="sh{k}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{shirt}"/><stop offset="1" stop-color="{sh_d}"/></linearGradient>'
            f'<linearGradient id="gt{k}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FFFFFF"/><stop offset="1" stop-color="#DCD6CC"/></linearGradient></defs>')
    body = (f'<path d="M24 260 Q28 204 100 196 Q172 204 176 260 Z" fill="url(#sh{k})" stroke="{line}" stroke-width="1.2"/>'
            f'<path d="M84 162 L84 196 Q100 206 116 196 L116 162 Z" fill="{sk_d}"/>')
    back = {"long": f'<path d="M44 96 Q30 190 58 214 L142 214 Q170 190 156 96 Z" fill="url(#hr{k})"/>',
            "hijab": f'<path d="M34 104 Q30 30 100 26 Q170 30 166 104 L176 220 Q100 248 24 220 Z" fill="url(#hr{k})" stroke="{line}" stroke-width="1.2"/>'
                     f'<path d="M50 190 Q70 205 64 232 M150 190 Q130 205 136 232" stroke="{hr_d}" stroke-width="2" fill="none" opacity=".6"/>',
            "ghutra": f'<path d="M30 102 Q34 28 100 24 Q166 28 170 102 L182 226 Q100 238 18 226 Z" fill="url(#gt{k})" stroke="#B9B2A6" stroke-width="1.2"/>'
                      f'<path d="M46 150 Q56 200 40 226 M154 150 Q144 200 160 226" stroke="#CFC8BC" stroke-width="2" fill="none"/>'}.get(hs, "")
    face = (f'<path d="M54 100 Q54 52 100 50 Q146 52 146 100 Q146 140 122 160 Q108 170 100 170 Q92 170 78 160 Q54 140 54 100 Z" fill="url(#sk{k})" stroke="{line}" stroke-width="1.3"/>'
            f'<path d="M58 118 Q60 132 66 138" stroke="{sk_d}" stroke-width="3" fill="none" opacity=".5"/>')
    front = {"short": f'<path d="M50 104 Q44 44 100 38 Q156 44 150 104 Q146 76 132 70 Q120 86 96 80 Q110 72 108 64 Q88 84 66 78 Q56 88 50 104 Z" fill="url(#hr{k})" stroke="{line}" stroke-width="1.2"/>'
                      f'<path d="M78 52 Q96 46 118 52" stroke="{hr_l}" stroke-width="4" fill="none" opacity=".8" stroke-linecap="round"/>',
             "long": f'<path d="M48 108 Q42 42 100 36 Q158 42 152 108 Q148 74 128 66 Q112 84 90 78 Q102 70 100 62 Q80 84 62 80 Q52 92 48 108 Z" fill="url(#hr{k})" stroke="{line}" stroke-width="1.2"/>'
                     f'<path d="M76 50 Q96 43 120 50" stroke="{hr_l}" stroke-width="4" fill="none" opacity=".8" stroke-linecap="round"/>',
             "curly": "".join(f'<circle cx="{x}" cy="{y}" r="16" fill="url(#hr{k})" stroke="{line}" stroke-width="1"/>' for x, y in ((60, 74), (76, 54), (100, 46), (124, 54), (140, 74))),
             "bald": "",
             "hijab": f'<path d="M48 104 Q46 40 100 38 Q154 40 152 104 Q146 66 100 62 Q54 66 48 104 Z" fill="url(#hr{k})" stroke="{line}" stroke-width="1.2"/>'
                      f'<path d="M62 60 Q100 44 138 60" stroke="{hr_l}" stroke-width="3" fill="none" opacity=".7"/>',
             "ghutra": f'<path d="M44 104 Q46 36 100 34 Q154 36 156 104 Q148 64 100 60 Q52 64 44 104 Z" fill="url(#gt{k})" stroke="#B9B2A6" stroke-width="1.2"/>'
                       f'<rect x="56" y="46" width="88" height="7" rx="3.5" fill="#151515"/><rect x="58" y="55" width="84" height="6" rx="3" fill="#232323"/>'}[hs]
    brow = line if hs in ("hijab", "ghutra") else hr_d
    eye = ""
    for x, sgn in ((80, -1), (120, 1)):
        eye += (f'<ellipse cx="{x}" cy="106" rx="12" ry="14" fill="#FFFFFF"/>'
                f'<ellipse cx="{x}" cy="108" rx="9" ry="12" fill="url(#ir{k})"/><ellipse cx="{x}" cy="109" rx="4.2" ry="6" fill="#120B1E"/>'
                f'<circle cx="{x + 3.5 * sgn}" cy="102" r="3.4" fill="#fff"/><circle cx="{x - 3 * sgn}" cy="114" r="1.6" fill="#fff" opacity=".85"/>'
                f'<path d="M{x - 14} 101 Q{x} 88 {x + 14} 100" stroke="{line}" stroke-width="3.2" fill="none" stroke-linecap="round"/>'
                f'<path d="M{x + 12 * sgn} 100 l{4 * sgn} -3" stroke="{line}" stroke-width="2.2" stroke-linecap="round"/>'
                f'<path d="M{x - 8} 121 Q{x} 123 {x + 8} 121" stroke="{line}" stroke-width="1" fill="none" opacity=".6"/>')
    brows = f'<path d="M66 86 Q78 80 92 85 M108 85 Q122 80 134 86" stroke="{brow}" stroke-width="3" fill="none" stroke-linecap="round"/>'
    nose = f'<path d="M101 122 Q103 128 99 130" stroke="{sk_d}" stroke-width="1.6" fill="none" stroke-linecap="round"/>'
    blush = '<ellipse cx="70" cy="128" rx="8" ry="3.6" fill="#F28C8C" opacity=".45"/><ellipse cx="130" cy="128" rx="8" ry="3.6" fill="#F28C8C" opacity=".45"/>'
    beard = (f'<path d="M64 128 Q66 156 86 166 Q100 172 114 166 Q134 156 136 128 Q132 150 116 156 Q100 160 84 156 Q68 150 64 128 Z" fill="{hair}" opacity=".92"/>'
             f'<path d="M88 138 Q100 134 112 138" stroke="{hair}" stroke-width="3" fill="none"/>') if c.get("beard") else ""
    return (f'<svg class="chr" id="{cid}" viewBox="0 0 200 260" role="img" aria-label="{_t(c.get("name", ""))}">{defs}'
            f'<g class="hd">{back}{body}{face}{front}{brows}<g class="eyes">{eye}</g>{nose}{blush if not c.get("beard") else ""}{beard}{_mouth(_shade(skin, 0.6))}</g></svg>')


def wav_env(path, fps):
    """Per video frame: mouth openness (0 to 1) and shape (-1 round "o/u" to 1 wide "e/i/s"), from a WAV file."""
    import wave
    import numpy as np
    with wave.open(str(path), "rb") as w:
        sr, ch, sw, n = w.getframerate(), w.getnchannels(), w.getsampwidth(), w.getnframes()
        raw = w.readframes(n)
    dt = {1: np.uint8, 2: np.int16, 4: np.int32}[sw]
    a = np.frombuffer(raw, dtype=dt).astype(np.float32)
    if sw == 1:
        a -= 128
    if ch > 1:
        a = a.reshape(-1, ch).mean(axis=1)
    hop = max(1, int(sr / fps))
    frames = max(1, len(a) // hop)
    rms, cen = np.zeros(frames), np.zeros(frames)
    freqs = np.fft.rfftfreq(hop, 1 / sr)
    for i in range(frames):
        seg = a[i * hop:(i + 1) * hop]
        rms[i] = np.sqrt(np.mean(seg ** 2))
        mag = np.abs(np.fft.rfft(seg * np.hanning(len(seg))))
        cen[i] = float((freqs * mag).sum() / (mag.sum() + 1e-9))
    ref = np.percentile(rms, 95) or 1.0
    env = np.clip(rms / ref, 0, 1)
    env = np.convolve(env, [0.25, 0.5, 0.25], mode="same")
    env[env < 0.12] = 0
    voiced = cen[env > 0]
    mid = float(np.median(voiced)) if len(voiced) else 1500.0
    shape = np.clip((cen - mid) / (mid + 1e-9) * 2.5, -1, 1) * (env > 0)
    shape = np.convolve(shape, [0.25, 0.5, 0.25], mode="same")
    return [[round(float(x), 2), round(float(y), 2)] for x, y in zip(env, shape)], len(a) / sr


VISEME = {"rest": (10, 1.5, 0, 0), "M": (9, 0.8, 0, 0), "F": (10, 3, 1, 0), "O": (6.5, 8, 0, 0.2), "E": (13, 4.5, 1, 0),
          "A": (11, 12, 0.6, 1), "L": (10, 5, 0.8, 1), "mid": (10, 4.5, 0.5, 0.3)}
_PH = [("M", ("p", "b", "m")), ("F", ("f", "v")), ("O", ("O", "u", "U", "w", "Q", "o", "@U", "aU")),
       ("E", ("i", "I", "e", "E", "j", "s", "z", "S", "Z", "T", "D", "tS", "dZ")), ("A", ("A", "a", "{", "V", "@", "3")),
       ("L", ("l", "r", "t", "d", "n"))]


def _viseme(ph):
    if ph in ("_", ""):
        return "rest"
    for v, keys in _PH:
        if ph.startswith(keys):
            return v
    return "mid"


def phonemes(text):
    """Phonemes with durations (ms) from espeak-ng with an MBROLA voice, for mouth shapes. Empty when unavailable."""
    exe = shutil.which("espeak-ng")
    if not exe:
        return []
    voice = "mb-ar1" if ARABIC.search(str(text)) else "mb-en1"
    try:
        r = subprocess.run([exe, "-v", voice, "-q", "--pho", str(text)], capture_output=True, text=True, timeout=30)
    except Exception:
        return []
    out = []
    for ln in r.stdout.splitlines():
        parts = ln.split()
        if len(parts) >= 2 and parts[1].isdigit():
            out.append((parts[0], int(parts[1])))
    return out


def mouth_track(env, secs, fps, text):
    """Per frame [rx, ry, teeth, tongue, nod, arm, brow]: phoneme-based mouth shapes timed to the voiced part of the audio,
    opened by loudness and blended between shapes, plus head nods, hand beats and brow lifts on stressed syllables."""
    import numpy as np
    n = len(env)
    e = np.array([f[0] for f in env], dtype=float)
    sh = np.array([f[1] for f in env], dtype=float)
    voiced = np.nonzero(e > 0)[0]
    phs = phonemes(text)
    vis = ["rest"] * n
    if len(voiced) and phs:
        a, b = voiced[0], voiced[-1] + 1
        while phs and phs[0][0] == "_":
            phs = phs[1:]
        while phs and phs[-1][0] == "_":
            phs = phs[:-1]
        total = sum(d for _, d in phs) or 1
        acc = 0.0
        for ph, d in phs:
            f0 = a + int(round(acc / total * (b - a)))
            acc += d
            f1 = a + int(round(acc / total * (b - a)))
            for i in range(f0, max(f0 + 1, f1)):
                if i < n:
                    vis[i] = _viseme(ph)
    else:  # no phonemes: shape from the sound itself
        for i in range(n):
            vis[i] = "rest" if e[i] == 0 else ("E" if sh[i] > 0.35 else ("O" if sh[i] < -0.35 else "A"))
    p = np.array([VISEME[v] for v in vis], dtype=float)
    open_ = 0.45 + 0.75 * e
    p[:, 1] = np.where(np.array([v in ("M", "rest") for v in vis]), p[:, 1], p[:, 1] * open_)
    k = np.array([0.15, 0.2, 0.3, 0.2, 0.15])
    for j in range(4):
        p[:, j] = np.convolve(np.pad(p[:, j], 2, mode="edge"), k, mode="valid")
    onset = np.maximum(0, e - np.concatenate([[0, 0], e[:-2]]))
    nod = np.zeros(n)
    arm = np.zeros(n)
    brow = np.zeros(n)
    last_beat = -99
    for i in range(n):
        nod[i] = (nod[i - 1] * 0.82 if i else 0) + onset[i] * 7
        brow[i] = (brow[i - 1] * 0.88 if i else 0) + (onset[i] * 2.2 if onset[i] > 0.3 else 0)
        if onset[i] > 0.35 and i - last_beat > 0.7 * fps:
            last_beat = i
        dt = (i - last_beat) / fps
        arm[i] = -8 - (26 * min(1, dt / 0.15) if dt < 0.15 else 26 * max(0, 1 - (dt - 0.15) / 0.6))
    if str(text).strip().endswith(("?", "؟")):
        ramp = np.clip((np.arange(n) - 0.6 * n) / (0.4 * n + 1e-9), 0, 1)
        brow = brow + ramp * 3.5
    return [[round(float(x), 1) for x in (p[i, 0], p[i, 1], p[i, 2], p[i, 3], nod[i], arm[i], min(brow[i], 6))] for i in range(n)]


def speak(text, voice, out):
    """A line's audio from a free voice. voice = {"voice": "man|man-deep|woman|woman-quick", "pitch": 1.0, "speed": 1.0}.
    A narrator (voiceover/scripts/narrators.py) first, then Piper, then the espeak-ng draft voice. "engine": "piper|espeak" skips ahead.
    `pitch` above 1 raises the voice (a second host from the same model); for espeak, pitch is 0 to 99."""
    v = dict(voice or {})
    out = Path(out)
    engine = v.get("engine") or ("espeak" if str(v.get("voice", "")).startswith("mb-") else "auto")
    if engine != "espeak":
        try:
            import sys
            sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "voiceover" / "scripts"))
            import voiceover
            raw = out.with_suffix(".raw.wav")
            todo = voiceover.narrators.check_text(str(text))
            if todo:
                print(f"note: this line will be misread, give it a `say`: {'; '.join(todo)}", flush=True)
            name = v.get("voice") or (voiceover.narrators.DEFAULT if engine != "piper" else "ar_JO-kareem-medium")
            lang = "ar" if ARABIC.search(str(text)) else "en"
            errors = []
            for kind in ([engine] if engine != "auto" else ["narrator", "piper"] if name in voiceover.narrators.NARRATORS else ["piper"]):
                try:
                    voiceover.speak_lines([str(text)], name, lang, [raw], float(v.get("speed", 1.0)), kind)
                    break
                except Exception as e:
                    errors.append(str(e)[:80])
            else:
                raise RuntimeError("; ".join(errors))
            f = float(v.get("pitch", 1.0) or 1.0)
            if abs(f - 1.0) > 0.01:
                filt = f"rubberband=pitch={f:.3f}:formant=shifted" if _has_filter("rubberband") else f"aresample=44100,asetrate=44100*{f:.3f},aresample=44100,atempo={1 / f:.3f}"
                subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(raw), "-af", filt, str(out)], check=True)
            else:
                raw.replace(out)
            return out
        except Exception as e:  # fall back to the draft voice, and say so
            print(f"note: natural voice unavailable ({str(e)[:100]}); using the espeak-ng draft voice", flush=True)
            v = {"voice": "mb-ar1" if ARABIC.search(str(text)) else "en", "pitch": 50, "speed": 150}
    exe = shutil.which("espeak-ng") or shutil.which("espeak")
    if not exe:
        raise SystemExit("no voice engine: give each line an audio file, or install sherpa-onnx, piper-tts or espeak-ng")
    p = v.get("pitch", 50)
    p = int(p * 50) if isinstance(p, float) and p < 3 else int(p)
    cmd = [exe, "-v", str(v.get("voice", "ar")), "-s", str(int(v.get("speed", 150) if v.get("speed", 150) > 3 else 150)), "-p", str(p), "-w", str(out), str(text)]
    subprocess.run(cmd, check=True, capture_output=True)
    return out


def _has_filter(name):
    try:
        r = subprocess.run(["ffmpeg", "-hide_banner", "-filters"], capture_output=True, text=True, timeout=20)
        return f" {name} " in r.stdout
    except Exception:
        return False


def talk_html(sc, start, W, H, th, cast):
    """Presenter or dialogue scene. Lines carry _t0, _t1 and _env (index into window.__env) set by build()."""
    lines = sc["_lines"]
    order = list(cast)
    who = sorted({ln["speaker"] for ln in lines}, key=lambda k: order.index(k) if k in order else 99)[:2]
    if sc.get("type") == "dialogue" and sc.get("view") == "scene" and len(who) == 2:
        world, subs, keys = anime_scene.scene_markup(sc, start, W, H, th, cast, who, [f"c{sc['_idx']}_0", f"c{sc['_idx']}_1"])
        sc["_cam"] = keys
        world = world.replace('<div class="world">', f'<div class="world" id="w{sc["_idx"]}">', 1)
        return f'<div class="cam">{world}</div>{subs}', who
    chars = []
    for j, sp in enumerate(who):
        c = cast.get(sp, {})
        cls = "solo" if len(who) == 1 else ("left" if j == 0 else "right")
        chars.append(f'<div class="seat {cls}">{character_svg(c, f"c{sc["_idx"]}_{j}")}<span class="tag" style="background:{_c(c.get("color"), th["accent"])}">{_t(c.get("name", sp))}</span></div>')
    caps = "".join(
        f'<div class="cap" style="animation-delay:{ln["_t0"]:.3f}s;animation-duration:{max(0.1, ln["_t1"] - ln["_t0"]):.3f}s" dir="{_dir(ln.get("text"))}">'
        + (f'<b style="color:{_c(cast.get(ln["speaker"], {}).get("color"), th["accent"])}">{_t(cast.get(ln["speaker"], {}).get("name", ln["speaker"]))}</b>' if len(who) > 1 else "")
        + f'{_t(ln.get("text", ""))}</div>' for ln in lines)
    title = f'<h2 class="ttl rise" style="animation-delay:{start + 0.1:.2f}s" dir="{_dir(sc.get("title"))}">{_t(sc.get("title", ""))}</h2>' if sc.get("title") else ""
    return f'{title}<div class="caps">{caps}</div><div class="stage">{"".join(chars)}</div>', who


def scene_html(sc, i, start, dur, W, H, th, n=1, title="", look="clean", every=False):
    """One scene. Every animation counts from the start of the scene; data-at says when the scene itself starts,
    so a scene can be moved or made longer without touching what is inside it."""
    k = sc.get("type", "kinetic")
    d0 = 0.15
    big = int(W * 0.11)
    if k == "kinetic":
        style = sc.get("style", "pop") if sc.get("style") in STYLES else "pop"
        step = min(0.35, max(0.12, (dur * 0.6) / max(1, len(str(sc.get("text", "")).split()))))
        body = f'<h1 data-f="text" dir="{_dir(sc.get("text"))}" class="kin" style="font-size:{big}px">{_words(sc.get("text"), sc.get("emphasis"), d0, step, style)}</h1>'
    elif k == "typewriter":
        txt = str(sc.get("text", ""))
        cps = float(sc.get("cps", 18))
        tdur = max(0.3, len(txt) / cps)
        body = (f'<div class="twr" dir="{_dir(txt)}"><h1 class="tw" data-f="text" style="font-size:{int(big * 0.8)}px;--n:{len(txt)};animation:tw {tdur:.2f}s steps({max(1, len(txt))}) {d0:.2f}s both">'
                f'{_t(txt)}</h1><i class="cur" style="animation-delay:{d0:.2f}s"></i></div>')
    elif k == "scramble":
        txt = str(sc.get("text", ""))
        if ARABIC.search(txt):
            return scene_html({**sc, "type": "kinetic", "style": "mask"}, i, start, dur, W, H, th, n, title, look, every)
        body = (f'<h1 class="scr" data-f="text" style="font-size:{big}px" data-text="{_t(txt)}" data-start="{d0:.3f}" data-dur="{min(1.6, dur * 0.6):.3f}">'
                f'{_t(txt)}</h1>')
    elif k == "counter":
        to, fr = int(sc.get("to", 100)), int(sc.get("from", 0))
        style = "arabic-indic" if sc.get("digits") == "arabic" else "decimal"
        body = (f'<div class="cnt" style="font-size:{int(W * 0.22)}px"><span>{_t(sc.get("prefix", ""))}</span>'
                f'<b data-f="to" style="--a:{fr};--b:{to};--st:{style};animation:cnt {min(2.2, dur * 0.7):.2f}s cubic-bezier(.2,.7,.2,1) {d0:.2f}s both"></b>'
                f'<span>{_t(sc.get("suffix", ""))}</span></div>'
                f'<p class="lab rise" data-f="label" style="animation-delay:{d0 + 0.3:.2f}s" dir="{_dir(sc.get("label"))}">{_t(sc.get("label", ""))}</p>')
    elif k == "bars":
        items = [x for x in sc.get("items", []) if isinstance(x, dict)][:6]
        mx = max([float(x.get("value", 0) or 0) for x in items] + [1])
        rows = "".join(
            f'<div class="bar"><span data-f="items.{j}.label" dir="{_dir(x.get("label"))}">{_t(x.get("label", ""))}</span><i><u style="--w:{float(x.get("value", 0) or 0) / mx * 100:.1f}%;'
            f'animation-delay:{d0 + 0.3 + j * 0.18:.2f}s"></u></i><b class="rise" style="animation-delay:{d0 + 0.8 + j * 0.18:.2f}s">'
            f'{_t(x.get("value", ""))}{_t(sc.get("unit", ""))}</b></div>' for j, x in enumerate(items))
        body = f'<h2 class="rise" data-f="title" style="animation-delay:{d0:.2f}s" dir="{_dir(sc.get("title"))}">{_t(sc.get("title", ""))}</h2><div class="bars">{rows}</div>'
    elif k == "draw":
        svg = sc.get("svg") or SHAPES.get(sc.get("shape", "check"), SHAPES["check"])
        if not str(svg).lstrip().startswith("<") and Path(str(svg)).exists():
            svg = Path(str(svg)).read_text(encoding="utf-8")
        svg = re.sub(r"<script.*?</script>", "", str(svg), flags=re.S | re.I)
        body = (f'<div class="drw" style="width:{int(W * 0.5)}px;height:{int(W * 0.5)}px;--d0:{d0:.2f}s">{svg}</div>'
                f'<p class="lab rise" data-f="label" style="animation-delay:{d0 + 1.1:.2f}s" dir="{_dir(sc.get("label"))}">{_t(sc.get("label", ""))}</p>')
    elif k == "list":
        items = [str(x) for x in sc.get("items", [])][:6]
        step = min(0.6, max(0.25, (dur * 0.6) / max(1, len(items))))
        rows = "".join(f'<li class="rise" style="animation-delay:{d0 + 0.4 + j * step:.2f}s" dir="{_dir(x)}"><i class="tick" style="animation-delay:{d0 + 0.55 + j * step:.2f}s"></i><span data-f="items.{j}">{_t(x)}</span></li>'
                       for j, x in enumerate(items))
        body = f'<h2 class="rise" data-f="title" style="animation-delay:{d0:.2f}s" dir="{_dir(sc.get("title"))}">{_t(sc.get("title", ""))}</h2><ul class="lst">{rows}</ul>'
    elif k == "quote":
        txt, hl = str(sc.get("text", "")), str(sc.get("highlight", ""))
        q = _t(txt)
        if hl and hl in txt:
            q = q.replace(_t(hl), f'<mark style="animation-delay:{d0 + 0.7:.2f}s">{_t(hl)}</mark>', 1)
        body = (f'<blockquote class="rise" data-f="text" style="animation-delay:{d0:.2f}s;font-size:{int(big * 0.7)}px" dir="{_dir(txt)}">{q}</blockquote>'
                f'<p class="lab rise" data-f="by" style="animation-delay:{d0 + 1.2:.2f}s">{_t(sc.get("by", ""))}</p>')
    elif k == "split":
        body = (f'<div class="spl"><div class="pa"><small>{_t(sc.get("before_label", "Before"))}</small><p data-f="before" dir="{_dir(sc.get("before"))}">{_t(sc.get("before", ""))}</p></div>'
                f'<div class="pb" style="animation-delay:{d0 + 0.6:.2f}s"><small>{_t(sc.get("after_label", "After"))}</small><p data-f="after" dir="{_dir(sc.get("after"))}">{_t(sc.get("after", ""))}</p></div></div>')
    elif k == "logo":
        body = (f'<div class="burst" style="animation-delay:{d0:.2f}s"></div><h1 class="logo" data-f="name" style="font-size:{int(big * 1.1)}px;animation-delay:{d0 + 0.35:.2f}s" dir="{_dir(sc.get("name"))}">{_t(sc.get("name", ""))}</h1>'
                f'<p class="lab rise" data-f="line" style="animation-delay:{d0 + 0.8:.2f}s" dir="{_dir(sc.get("line"))}">{_t(sc.get("line", ""))}</p>')
    elif k == "tiles":
        tiles = [x for x in sc.get("tiles", []) if isinstance(x, dict)][:5]
        step = min(0.45, max(0.18, dur * 0.5 / max(1, len(tiles))))
        cells = "".join(f'<div class="tl rise" style="animation-delay:{d0 + 0.3 + j * step:.2f}s" dir="{_dir(str(x.get("value", "")) + str(x.get("label", "")))}">'
                        f'<b data-f="tiles.{j}.value">{_t(x.get("value", ""))}</b><span data-f="tiles.{j}.label">{_t(x.get("label", ""))}</span></div>' for j, x in enumerate(tiles))
        body = f'<h2 class="rise" data-f="title" style="animation-delay:{d0:.2f}s" dir="{_dir(sc.get("title"))}">{_t(sc.get("title", ""))}</h2><div class="tls n{len(tiles)}">{cells}</div>'
    elif k == "route":
        body = route_html(sc, d0, dur, W, H)
    elif k == "ticker":
        band = (" " + _t(sc.get("band", "")) + " ✦") * 8
        body = (f'<div class="tk"><div class="tkin" data-f="band" style="animation-duration:{max(4.0, dur * 1.6):.2f}s;animation-delay:0s">{band}{band}</div></div>'
                f'<h1 class="kin" data-f="text" style="font-size:{big}px" dir="{_dir(sc.get("text"))}">{_words(sc.get("text"), [], d0 + 0.2, 0.18, "rise")}</h1>')
    elif k == "cta":
        body = (f'<h1 class="kin" data-f="text" style="font-size:{int(big * 0.85)}px" dir="{_dir(sc.get("text"))}">{_words(sc.get("text"), [], d0, 0.16, "rise")}</h1>'
                f'<div class="btn" style="animation-delay:{d0 + 0.6:.2f}s,{d0 + 1.2:.2f}s" dir="{_dir(sc.get("button"))}"><span data-f="button">{_t(sc.get("button", ""))}</span><span class="arw">→</span></div>')
    elif k in ("presenter", "dialogue"):
        body, _ = talk_html(sc, 0.0, W, H, th, sc.get("_cast") or {})
    else:
        raise SystemExit(f"unknown scene type {k}; choose from {', '.join(SCENES)}")
    plain = k in ("presenter", "dialogue")  # people and settings fill the frame: a look would cover them
    if not plain and (every or look != "clean"):
        main = next((sc[x] for x in ("text", "title", "label", "name", "after") if sc.get(x)), "")
        body = f'<div class="lk" dir="{_dir(main)}">{body}</div>{looks.extras(i, n, _t(title), every, look)}'
    return f'<section class="sc{" plain" if plain else ""}" data-i="{i}" data-at="{start:.3f}" data-dur="{dur:.3f}" style="animation-duration:{dur:.3f}s">{body}</section>'


def _places(points, tall=120):
    """Where each point sits in a box 100 wide and `tall` high: from latitude and longitude, or from x and y."""
    out = []
    for p in points:
        try:
            out.append((float(p["lon"]), -float(p["lat"])) if "lat" in p else (float(p["x"]), float(p["y"])))
        except (KeyError, TypeError, ValueError):
            raise SystemExit("route points need a label with lat and lon, or x and y")
    if "lat" not in points[0]:
        return [(12 + max(0, min(100, x)) * 0.76, tall * (0.12 + max(0, min(100, y)) * 0.0076)) for x, y in out]
    xs, ys = [x for x, _ in out], [y for _, y in out]
    span = max(max(xs) - min(xs), (max(ys) - min(ys)) / (tall / 100), 1e-6)
    cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    return [(50 + (x - cx) / span * 72, tall / 2 + (y - cy) / span * 72) for x, y in out]


def route_html(sc, d0, dur, W, H):
    pts = [p for p in sc.get("points", []) if isinstance(p, dict)][:6]
    if len(pts) < 2:
        raise SystemExit("a route scene needs at least two points")
    tall = 120 if H > W else 56
    pos = _places(pts, tall)
    legs, d = [], f"M{pos[0][0]:.1f} {pos[0][1]:.1f}"
    for (x0, y0), (x1, y1) in zip(pos, pos[1:]):
        length = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5
        legs.append(length * 1.03 + 0.01)
        d += f" Q{(x0 + x1) / 2 - (y1 - y0) * 0.16:.1f} {(y0 + y1) / 2 + (x1 - x0) * 0.16:.1f} {x1:.1f} {y1:.1f}"
    mw = int(min(W * 0.72, H * 0.38) if H > W else H * 0.86)
    travel, dots, gone = max(0.8, dur * 0.62), "", 0.0
    for j, (p, (x, y)) in enumerate(zip(pts, pos)):
        at = d0 + 0.3 + travel * gone / sum(legs)
        gone += legs[j] if j < len(legs) else 0
        side = "end" if x > 60 else "start"
        dots += (f'<div class="pin {side}" style="left:{x:.1f}%;top:{y / tall * 100:.1f}%;animation-delay:{at:.2f}s"><i></i>'
                 f'<b data-f="points.{j}.label" dir="{_dir(p.get("label"))}">{_t(p.get("label", ""))}</b></div>')
    return (f'<h2 class="rise" data-f="title" style="animation-delay:{d0:.2f}s" dir="{_dir(sc.get("title"))}">{_t(sc.get("title", ""))}</h2>'
            f'<div class="map" style="width:{mw}px;height:{int(mw * tall / 100)}px"><svg viewBox="0 0 100 {tall}"><path class="way" d="{d}"/><path class="go" pathLength="1" d="{d}" '
            f'style="animation:draw {travel:.2f}s cubic-bezier(.45,0,.3,1) {d0 + 0.3:.2f}s both"/></svg>{dots}</div>')


def css(W, H, th, bg_mode, trans, look="clean", every=False):
    ink, acc, acc2, bg = th["ink"], th["accent"], th["accent2"], th["bg"]
    pad = int(W * 0.08)
    lab = int(W * 0.054)
    t_in = {"fade": "opacity:0", "slide": "opacity:0;transform:translateX(12%)", "wipe": "clip-path:inset(0 100% 0 0)",
            "zoom": "opacity:0;transform:scale(1.15)", "none": ""}[trans]
    t_out = {"fade": "opacity:0", "slide": "opacity:0;transform:translateX(-12%)", "wipe": "clip-path:inset(0 0 0 100%)",
             "zoom": "opacity:0;transform:scale(.9)", "none": ""}[trans]
    bgs = {
        "solid": "",
        "drift": f".bg::before,.bg::after{{content:'';position:absolute;width:70%;aspect-ratio:1;border-radius:50%;filter:blur({int(W * 0.08)}px);opacity:.55}}"
                 f".bg::before{{background:{acc};left:-20%;top:-10%;animation:drift 9s ease-in-out infinite alternate}}"
                 f".bg::after{{background:{acc2};right:-25%;bottom:-15%;animation:drift 11s ease-in-out infinite alternate-reverse}}",
        "grid": f".bg{{background-image:linear-gradient({ink}14 1px,transparent 1px),linear-gradient(90deg,{ink}14 1px,transparent 1px);background-size:{int(W / 12)}px {int(W / 12)}px;animation:pan 8s linear infinite}}",
        "dots": f".bg{{background-image:radial-gradient({ink}22 2px,transparent 2.5px);background-size:{int(W / 16)}px {int(W / 16)}px;animation:pan 10s linear infinite}}",
        "grain": ".bg{background-image:url(\"data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='200' height='200'><filter id='n'>"
                 "<feTurbulence baseFrequency='.9' numOctaves='2'/></filter><rect width='100%' height='100%' filter='url(%23n)' opacity='.22'/></svg>\")}",
    }[bg_mode]
    return f"""{_font_face()}
@property --n{{syntax:'<integer>';inherits:false;initial-value:0}}
*{{box-sizing:border-box;margin:0}}
html,body{{overflow:hidden}}.cv{{position:relative;width:{W}px;height:{H}px;overflow:hidden;background:{bg};color:{ink};font-family:{th['font']},'Readex Pro','IBM Plex Sans Arabic','Noto Sans Arabic',system-ui,sans-serif}}
.bg{{position:absolute;inset:-10%;overflow:hidden}}{bgs}
.sc{{position:absolute;inset:0;padding:{pad}px;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center;gap:{int(H * 0.025)}px;
  opacity:0;animation-name:scene;animation-timing-function:linear;animation-fill-mode:both}}
@keyframes scene{{0%{{{t_in}}}8%,92%{{opacity:1;transform:none;clip-path:inset(0)}}100%{{{t_out}}}}}
h1{{font-weight:700;line-height:1.12;letter-spacing:-.01em}}h2{{font-size:{int(W * 0.065)}px;font-weight:700}}
.lab{{font-size:{lab}px;opacity:.85;max-width:90%}}
.w{{display:inline-block;animation-duration:.55s;animation-fill-mode:both;animation-timing-function:cubic-bezier(.2,.8,.2,1)}}
.em{{color:{acc}}}
.pop{{animation-name:pop}}@keyframes pop{{0%{{opacity:0;transform:scale(.3)}}60%{{opacity:1;transform:scale(1.12)}}100%{{transform:scale(1)}}}}
.rise{{animation:rise .6s cubic-bezier(.2,.8,.2,1) both}}@keyframes rise{{from{{opacity:0;transform:translateY(40%)}}to{{opacity:1;transform:none}}}}
.mask{{animation-name:mask}}@keyframes mask{{from{{clip-path:inset(0 0 100% 0);transform:translateY(30%)}}to{{clip-path:inset(0);transform:none}}}}
.blur{{animation-name:blur;animation-duration:.8s}}@keyframes blur{{from{{opacity:0;filter:blur(18px);transform:scale(1.3)}}to{{opacity:1;filter:none;transform:none}}}}
.stamp{{animation-name:stamp;animation-duration:.4s}}@keyframes stamp{{0%{{opacity:0;transform:scale(2.4) rotate(-8deg)}}70%{{opacity:1;transform:scale(.94)}}100%{{transform:none}}}}
.twr{{display:flex;align-items:center;gap:.1em;max-width:100%}}.tw{{overflow:hidden;white-space:nowrap;max-width:100%;display:inline-block;interpolate-size:allow-keywords;width:0}}
@keyframes tw{{from{{width:0}}to{{width:auto}}}}
.cur{{display:inline-block;width:.08em;height:{int(W * 0.08)}px;background:{acc};animation:blink .8s steps(1) infinite}}@keyframes blink{{50%{{opacity:0}}}}
.scr{{font-family:ui-monospace,Menlo,monospace;letter-spacing:.04em}}
.cnt{{font-weight:700;color:{acc};display:flex;align-items:baseline;gap:.05em;line-height:1}}.cnt span{{font-size:.45em;color:{ink}}}.cv:not(.look-clean) .cnt span{{color:inherit}}
.cnt b{{counter-reset:n var(--n)}}.cnt b::after{{content:counter(n,var(--st))}}
@keyframes cnt{{from{{--n:var(--a)}}to{{--n:var(--b)}}}}
.bars{{width:100%;display:grid;gap:{int(H * 0.02)}px}}.bar{{display:grid;grid-template-columns:28% 1fr 18%;align-items:center;gap:12px;font-size:{lab}px;text-align:start}}
.bar i{{height:{int(H * 0.03)}px;background:{ink}18;border-radius:99px;overflow:hidden}}
.bar u{{display:block;height:100%;width:var(--w);background:{acc};border-radius:99px;transform-origin:left;animation:grow 1s cubic-bezier(.2,.8,.2,1) both}}
@keyframes grow{{from{{transform:scaleX(0)}}to{{transform:none}}}}
.drw svg{{width:100%;height:100%;fill:none;stroke:{acc};stroke-width:6;stroke-linecap:round;stroke-linejoin:round}}
.drw svg *{{stroke-dasharray:1;stroke-dashoffset:1;animation:draw 1.3s ease-out var(--d0) both}}
@keyframes draw{{to{{stroke-dashoffset:0}}}}
.lst{{list-style:none;padding:0;display:grid;gap:{int(H * 0.022)}px;font-size:{int(lab * 1.15)}px;text-align:start;width:100%}}
.lst li{{display:flex;align-items:center;gap:.6em}}
.tls{{display:grid;grid-template-columns:1fr 1fr;gap:{int(W * 0.022)}px;width:100%}}.tl{{background:{ink}16;border-radius:{int(W * 0.035)}px;padding:{int(W * 0.045)}px;display:flex;flex-direction:column;gap:.2em;text-align:start;font-size:{int(lab * 0.85)}px;line-height:1.3}}
.cv.look-clean .tls{{zoom:{1 if H >= W else 0.62}}}.tl b{{font-size:1.9em;line-height:1.1;color:{acc}}}.tls.n1 .tl:first-child,.tls.n3 .tl:first-child,.tls.n5 .tl:first-child{{grid-column:1/-1}}.cv:not(.look-clean) .tl b{{color:inherit}}.cv:not(.look-clean) .tl{{background:color-mix(in srgb,currentColor 10%,transparent)}}
.map{{position:relative;flex:none;margin-bottom:{int(W * 0.04)}px}}.map svg{{position:absolute;inset:0;width:100%;height:100%;fill:none;stroke:currentColor;overflow:visible}}.way{{stroke-width:.5;stroke-dasharray:1.4 1.8;opacity:.5}}
.go{{stroke:{acc};stroke-width:1.3;stroke-linecap:round;stroke-dasharray:1;stroke-dashoffset:1}}
.pin{{position:absolute;width:0;height:0;animation:pop .5s cubic-bezier(.2,.8,.2,1) both}}.pin i{{position:absolute;left:{int(-W * 0.014)}px;top:{int(-W * 0.014)}px;width:{int(W * 0.028)}px;height:{int(W * 0.028)}px;border-radius:50%;background:{acc};box-shadow:0 0 0 {int(W * 0.008)}px {acc}44}}
.pin b{{position:absolute;top:{int(W * 0.022)}px;white-space:nowrap;font-size:{int(lab * 0.82)}px}}.pin.start b{{left:{int(-W * 0.014)}px}}.pin.end b{{right:{int(-W * 0.014)}px}}
.tick{{flex:none;width:1.1em;height:1.1em;border-radius:50%;background:{acc};animation:pop .5s cubic-bezier(.2,.8,.2,1) both}}
blockquote{{font-weight:700;line-height:1.3}}
mark{{color:inherit;background:linear-gradient({acc2},{acc2}) no-repeat 0 85%/0% 40%;animation:hl .8s ease-out both}}
[dir=rtl] mark{{background-position:100% 85%}}
@keyframes hl{{to{{background-size:100% 40%}}}}
.spl{{position:relative;width:100%;height:60%;border-radius:{int(W * 0.04)}px;overflow:hidden}}
.spl>div{{position:absolute;inset:0;display:flex;flex-direction:column;justify-content:center;padding:{pad}px;font-size:{int(lab * 1.3)}px;font-weight:600}}
.spl small{{font-size:.6em;opacity:.7;text-transform:uppercase;letter-spacing:.1em}}
.pa{{background:{ink}14}}.pb{{background:{acc};color:{_ink_for(acc)};clip-path:inset(0 100% 0 0);animation:wipe 1s cubic-bezier(.7,0,.2,1) both}}
@keyframes wipe{{to{{clip-path:inset(0)}}}}
.burst{{position:absolute;width:{int(W * 0.7)}px;aspect-ratio:1;border-radius:50%;background:{acc};animation:burst 1.1s cubic-bezier(.2,.8,.2,1) both}}
@keyframes burst{{0%{{transform:scale(0)}}60%{{transform:scale(1);opacity:1}}100%{{transform:scale(1.4);opacity:0}}}}
.logo{{position:relative;animation:stamp .5s both}}
.tk{{position:absolute;top:18%;left:0;right:0;transform:rotate(-6deg);background:{acc};color:{_ink_for(acc)};font-size:{lab}px;font-weight:700;white-space:nowrap;overflow:hidden;padding:.4em 0}}
.tkin{{display:inline-block;animation:tick linear infinite both}}@keyframes tick{{to{{transform:translateX(-50%)}}}}
.btn{{font-size:{int(lab * 1.2)}px;font-weight:700;background:{acc};color:{_ink_for(acc)};padding:.7em 1.4em;border-radius:99px;display:inline-flex;gap:.5em;
  animation:pop .6s cubic-bezier(.2,.8,.2,1) both,pulse 1.2s ease-in-out infinite}}
@keyframes pulse{{50%{{transform:scale(1.06)}}}}.arw{{display:inline-block;animation:nudge 1s ease-in-out infinite}}[dir=rtl] .arw{{transform:scaleX(-1)}}
@keyframes nudge{{50%{{translate:.25em 0}}}}
.sc .stage{{position:absolute;left:0;right:0;bottom:0;height:58%;display:flex;justify-content:center;align-items:flex-end;gap:2%}}
.seat{{position:relative;display:flex;flex-direction:column;align-items:center;transition:none}}.seat.solo{{width:78%}}.seat.left,.seat.right{{width:47%}}
.seat .chr{{width:100%;height:auto;display:block}}.seat.on .chr{{filter:drop-shadow(0 0 {int(W * 0.02)}px {acc}aa)}}
.tag{{position:absolute;bottom:6%;font-size:{int(lab * 0.8)}px;font-weight:700;color:#fff;padding:.2em .7em;border-radius:99px}}
.caps{{position:absolute;top:24%;left:6%;right:6%;min-height:20%;display:flex;align-items:center;justify-content:center}}
.cap{{position:absolute;opacity:0;font-size:{int(lab * 1.15)}px;font-weight:700;line-height:1.35;background:{ink}12;border-radius:{int(W * 0.03)}px;padding:.6em .9em;animation-name:capv;animation-timing-function:linear;animation-fill-mode:none}}
.cap b{{display:block;font-size:.7em;margin-bottom:.2em}}@keyframes capv{{from{{opacity:1}}to{{opacity:1}}}}
.ttl{{position:absolute;top:8%;left:6%;right:6%}}
@keyframes drift{{to{{transform:translate(18%,22%) scale(1.2)}}}}
{anime_scene.css(W, H, lab)}@keyframes pan{{to{{background-position:{int(W / 6)}px {int(W / 6)}px}}}}
{looks.page_css(look, W, H, th, every) if every or look != "clean" else ""}"""


SEEK_JS = """(tt) => {
  const R = window.__root || document;
  const at = el => { const s = el && el.closest && el.closest('.sc'); return s ? +s.dataset.at : 0; };
  for (const a of R.getAnimations()) { a.pause(); a.currentTime = (tt - at(a.effect && a.effect.target)) * 1000; }
  for (const el of R.querySelectorAll('.scr')) {
    const t = tt - at(el);
    const s = +el.dataset.start, d = +el.dataset.dur, txt = el.dataset.text, p = Math.max(0, Math.min(1, (t - s) / d));
    const pool = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789#%&*+';
    let out = '';
    for (let i = 0; i < txt.length; i++) {
      const c = txt[i];
      if (c === ' ' || i < Math.floor(p * txt.length)) { out += c; continue; }
      out += p <= 0 ? ' ' : pool[(i * 7 + Math.floor(t * 30) * 13) % pool.length];
    }
    el.textContent = out;
  }
  R.querySelectorAll('.drw svg *').forEach(e => { if (!e.getAttribute('pathLength')) e.setAttribute('pathLength', '1'); });
  for (const [id, segs] of Object.entries(window.__talk || {})) {
    const el = R.getElementById(id); if (!el) continue;
    const t = tt - at(el);
    let f = null, on = false, fr = 0;
    for (const g of segs) { if (t >= g[0] && t < g[1]) { on = true; const env = window.__env[g[2]] || []; fr = Math.floor((t - g[0]) * window.__fps); f = env[fr] || null; } }
    const mx = +(el.dataset.mx || 100), my = +(el.dataset.my || 143), ey = +(el.dataset.ey || 104);
    const rx = f ? f[0] : 10, ry = f ? f[1] : 1.5, teeth = f ? f[2] : 0, tongue = f ? f[3] : 0;
    const e = f ? Math.min(1, ry / 12) : 0;
    const mo = el.querySelector('.mo'); mo.setAttribute('ry', ry.toFixed(1)); mo.setAttribute('rx', rx.toFixed(1));
    const tg = el.querySelector('.tg'); if (tg) { tg.setAttribute('ry', (tongue * ry * 0.42).toFixed(1)); tg.setAttribute('cy', (my + ry * 0.45).toFixed(1)); tg.setAttribute('rx', (rx * 0.55).toFixed(1)); }
    const th = el.querySelector('.th'); if (th) { const h = ry > 2.5 ? Math.min(3.5, teeth * 3.5) : 0; th.setAttribute('height', h.toFixed(1)); th.setAttribute('y', (my - ry + 0.6).toFixed(1)); th.setAttribute('width', (rx * 1.4).toFixed(1)); th.setAttribute('x', (mx - rx * 0.7).toFixed(1)); }
    const lp = el.querySelector('.lp'); if (lp) lp.setAttribute('opacity', ry > 2.2 ? '0' : '1');
    const br = el.querySelector('.br'); if (br) br.setAttribute('transform', `translate(0,${(-(f ? f[6] : 0)).toFixed(1)})`);
    const seed = id.length * 977 + id.charCodeAt(id.length - 1) * 131;
    const blink = ((t * 1000 + seed) % 3700) < 130;
    el.querySelector('.eyes').setAttribute('transform', blink ? `translate(0,${ey}) scale(1,.1) translate(0,${-ey})` : '');
    const px = +(el.dataset.px || 100), py = +(el.dataset.py || 200);
    const idle = Math.sin(t * 0.8 + seed) * 1.2 + Math.sin(t * 0.37 + seed * 2) * 0.8;
    const listen = on ? 0 : Math.max(0, Math.sin(t * 1.1 + seed)) ** 6 * 4;
    const nod = f ? f[4] : 0;
    el.querySelector('.hd').setAttribute('transform', `translate(0,${(Math.sin(t * 1.3 + seed) * 0.8 + nod * 0.25).toFixed(2)}) rotate(${(idle + nod + listen).toFixed(2)} ${px} ${py})`);
    const arm = el.querySelector('.arm');
    if (arm) { const ang = f ? f[5] : 4 + Math.sin(t * 0.6 + seed) * 2; arm.setAttribute('transform', `rotate(${ang.toFixed(1)} ${el.dataset.ax} ${el.dataset.ay})`); }
    el.parentElement.classList.toggle('on', on);
  }
""" + anime_scene.SEEK_JS + """
}"""


def beat_wav(path, seconds, cuts, bpm=100, sr=22050):
    """A soft procedural beat: kick on every beat, light hat off-beat, a whoosh at each scene change. Free, no files."""
    import math
    import random
    import struct
    import wave
    n = int(seconds * sr)
    buf = [0.0] * n
    rnd = random.Random(7)

    def add(at, length, fn):
        s0 = int(at * sr)
        for i in range(min(int(length * sr), max(0, n - s0))):
            buf[s0 + i] += fn(i / sr)
    step = 60.0 / max(60, min(180, bpm))
    t = 0.0
    while t < seconds:
        add(t, 0.25, lambda x: 0.55 * math.sin(2 * math.pi * (50 + 90 * math.exp(-x * 30)) * x) * math.exp(-x * 14))
        add(t + step / 2, 0.05, lambda x: 0.08 * (rnd.random() * 2 - 1) * math.exp(-x * 90))
        t += step
    for c in cuts:
        add(max(0.0, c - 0.25), 0.4, lambda x: 0.12 * (rnd.random() * 2 - 1) * math.sin(math.pi * x / 0.4))
    peak = max(1e-6, max(abs(v) for v in buf))
    fade = int(0.6 * sr)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(b"".join(struct.pack("<h", int(32000 * 0.8 * v / peak * min(1.0, (n - i) / fade))) for i, v in enumerate(buf)))
    return path


def build(story, timings=None, live=False):
    """The page, its length and its size. live=True carries every look and does not start by itself (preview.py drives it)."""
    W, H = size_of(story.get("size", "1080x1920"))
    t = story.get("theme") or {}
    th = {"bg": _c(t.get("bg"), "#123A2C"), "ink": _c(t.get("ink"), ""), "accent": _c(t.get("accent"), "#EDB44A"),
          "accent2": _c(t.get("accent2"), "#D4651F"), "font": "'" + re.sub(r"[^\w \-]", "", str(t.get("font") or "Readex Pro")) + "'"}
    th["ink"] = th["ink"] or _ink_for(th["bg"])
    bg_mode = story.get("background", "drift") if story.get("background") in BACKGROUNDS else "drift"
    trans = story.get("transition", "fade") if story.get("transition") in TRANSITIONS else "fade"
    look = story.get("look") if story.get("look") in looks.LOOKS else "clean"
    scenes = [s for s in story.get("scenes", []) if isinstance(s, dict)]
    if not scenes:
        raise SystemExit("the storyboard has no scenes")
    if timings and len(timings) == len(scenes):
        for s, tm in zip(scenes, timings):
            end = tm.get("slot_end", float(tm.get("end", 0)) + 0.3)
            s["seconds"] = max(1.0, float(end) - float(tm.get("start", 0)))
    cast = {str(k): v for k, v in (story.get("cast") or {}).items() if isinstance(v, dict)}
    fps = int(story.get("fps", 30))
    envs, talk, audio_items, cams = [], {}, [], []
    tmpdir = Path(tempfile.mkdtemp(prefix="cs_talk_"))
    parts, start = [], 0.0
    for i, s in enumerate(scenes):
        if s.get("type") in ("presenter", "dialogue"):
            lines = [s] if s.get("type") == "presenter" else [x for x in s.get("lines", []) if isinstance(x, dict)]
            if not lines:
                raise SystemExit("a dialogue scene needs lines")
            t = 0.5
            s["_lines"], s["_cast"], s["_idx"] = [], cast, i
            order = list(cast)
            who = sorted({str(x.get("speaker") or next(iter(cast), "host")) for x in lines}, key=lambda k: order.index(k) if k in order else 99)
            for ln in lines:
                sp = str(ln.get("speaker") or next(iter(cast), "host"))
                wav = ln.get("audio")
                if not wav:
                    wav = speak(ln.get("say") or ln.get("text", ""), (cast.get(sp) or {}).get("voice"), tmpdir / f"l{i}_{len(envs)}.wav")
                env, secs = wav_env(wav, fps)
                envs.append(mouth_track(env, secs, fps, ln.get("say") or ln.get("text", "")))
                s["_lines"].append({**ln, "speaker": sp, "_t0": t, "_t1": t + secs, "_env": len(envs) - 1})
                audio_items.append((str(wav), start + t))
                talk.setdefault(f"c{i}_{who.index(sp) if who.index(sp) < 2 else 1}", []).append([round(t, 3), round(t + secs, 3), len(envs) - 1])
                t += secs + float(ln.get("pause", 0.35))
            s["seconds"] = max(float(s.get("seconds", 0) or 0), t + 0.5)
        dur = max(0.8, float(s.get("seconds", 3)))
        parts.append(scene_html(s, i, start, dur, W, H, th, len(scenes), story.get("title", ""), look, live))
        if s.get("_cam"):
            cams.append({"id": f"w{i}", "keys": s["_cam"]})
        start += dur
    page = (f'<!doctype html><html><head><meta charset="utf-8"><title>{_t(story.get("title", "Content Studio animation"))}</title>'
            f'<style>{css(W, H, th, bg_mode, trans, look, live)}</style></head><body style="margin:0">'
            f'{looks.FILTERS if live or look == "doodle" else ""}<div class="cv look-{look}"><div class="bg"></div>{"".join(parts)}</div>'
            f'<script>window.__duration={start:.3f};window.__fps={fps};window.__env={json.dumps(envs)};window.__talk={json.dumps(talk)};window.__cams={json.dumps(cams)};window.__W={W};window.__H={H};window.__seek={SEEK_JS};'
            f'if(!navigator.webdriver&&!{json.dumps(bool(live))}){{const t0=performance.now();(function f(){{window.__seek(((performance.now()-t0)/1000)%window.__duration);requestAnimationFrame(f)}})()}}'
            f'window.__ready=true;</script></body></html>')
    build.audio_items = audio_items
    build.parts = {"css": css(W, H, th, bg_mode, trans, look, live), "look": look, "scenes": scenes, "fps": fps, "theme": th,
                   "body": f'<div class="bg"></div>{"".join(parts)}', "env": envs, "talk": talk, "cams": cams}
    return page, start, (W, H)


def mix_audio(items, seconds, out):
    """Place each line's audio at its start time on one track."""
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-t", f"{seconds:.3f}", "-i", "anullsrc=r=44100:cl=stereo"]
    for p, _ in items:
        cmd += ["-i", p]
    chains = [f"[{k + 1}:a]aresample=44100,aformat=channel_layouts=stereo,adelay={int(t * 1000)}|{int(t * 1000)}[a{k}]" for k, (_, t) in enumerate(items)]
    mix = "".join(f"[a{k}]" for k in range(len(items)))
    cmd += ["-filter_complex", ";".join(chains) + f";[0:a]{mix}amix=inputs={len(items) + 1}:normalize=0:duration=first[m]", "-map", "[m]", str(out)]
    subprocess.run(cmd, check=True)
    return out


def render(story, out, html_out=None, audio=None, timings=None, still=None, fps=None, draft=False, beat=None):
    page, dur, (W, H) = build(story, timings)
    fps = int(fps or story.get("fps", 30))
    if draft:
        fps = min(fps, 15)
    if html_out:
        Path(html_out).write_text(page, encoding="utf-8")
    from playwright.sync_api import sync_playwright
    out = Path(out)
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as p:
        b = p.chromium.launch()
        scale = 0.5 if draft else 1
        pg = b.new_page(viewport={"width": W, "height": H}, device_scale_factor=scale)
        pg.set_content(page)
        pg.wait_for_function("window.__ready === true", timeout=20000)
        pg.evaluate("document.fonts.ready")
        if still is not None:
            pg.evaluate("t => window.__seek(t)", float(still))
            pg.screenshot(path=str(out))
            b.close()
            return {"out": str(out), "still_at": float(still), "seconds": round(dur, 2)}
        n = max(1, int(round(dur * fps)))
        for i in range(n):
            pg.evaluate("t => window.__seek(t)", i / fps)
            pg.screenshot(path=str(Path(tmp) / f"f{i:05d}.jpg"), type="jpeg", quality=93)
        b.close()
        items = getattr(build, "audio_items", [])
        if items and not audio:
            audio = mix_audio(items, dur, Path(tmp) / "voices.wav")
            if beat:
                bw = beat_wav(Path(tmp) / "bed.wav", dur, [], int(beat))
                mixed = Path(tmp) / "voices_beat.wav"
                subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(audio), "-i", str(bw), "-filter_complex",
                                "[1:a]volume=0.18[b];[0:a][b]amix=inputs=2:normalize=0:duration=first", str(mixed)], check=True)
                audio = mixed
        if beat and not audio:
            cuts, acc = [], 0.0
            for sc in [x for x in story.get("scenes", []) if isinstance(x, dict)][:-1]:
                acc += max(0.8, float(sc.get("seconds", 3)))
                cuts.append(acc)
            audio = beat_wav(Path(tmp) / "beat.wav", dur, cuts, int(beat))
        cmd = ["ffmpeg", "-y", "-v", "error", "-framerate", str(fps), "-i", str(Path(tmp) / "f%05d.jpg")]
        cmd += ["-i", str(audio)] if audio else ["-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo"]
        vf = ["-vf", f"scale={W}:{H}:flags=lanczos"] if draft else []
        cmd += vf + ["-map", "0:v", "-map", "1:a", "-shortest", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                     "-pix_fmt", "yuv420p", "-c:a", "aac", "-movflags", "+faststart", str(out)]
        subprocess.run(cmd, check=True)
    return {"out": str(out), "seconds": round(dur, 2), "frames": n, "fps": fps, "size": f"{W}x{H}",
            "scenes": len(story.get("scenes", [])), "audio": Path(str(audio)).stem if audio else False, "html": html_out}


EXAMPLE = {
    "title": "Plant protein in 15 seconds", "size": "1080x1920", "fps": 30,
    "theme": {"bg": "#123A2C", "accent": "#EDB44A", "accent2": "#D4651F", "font": "Readex Pro"},
    "background": "drift", "transition": "slide",
    "scenes": [
        {"type": "kinetic", "seconds": 2.6, "text": "وين البروتين؟ في كل مكان", "style": "pop", "emphasis": ["مكان"]},
        {"type": "counter", "seconds": 2.6, "from": 0, "to": 18, "suffix": "g", "label": "protein in one cup of cooked lentils"},
        {"type": "bars", "seconds": 3, "title": "Protein per 100 g", "unit": "g",
         "items": [{"label": "Lentils", "value": 9}, {"label": "Chickpeas", "value": 9}, {"label": "Tofu", "value": 8}]},
        {"type": "list", "seconds": 3, "title": "Easy wins", "items": ["Lentil soup", "Hummus snack", "Tofu wrap"]},
        {"type": "cta", "seconds": 2.5, "text": "Save this for your next shop", "button": "Save"},
    ],
}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("scenes")
    ex = sub.add_parser("example")
    ex.add_argument("--out", required=True)
    r = sub.add_parser("render")
    r.add_argument("story")
    r.add_argument("--out", required=True)
    r.add_argument("--html")
    r.add_argument("--audio")
    r.add_argument("--timings")
    r.add_argument("--still", type=float)
    r.add_argument("--fps", type=int)
    r.add_argument("--draft", action="store_true", help="half size, 15 fps: a fast preview")
    r.add_argument("--beat", type=int, nargs="?", const=100, help="add a soft procedural beat at this BPM (default 100) when there is no --audio")
    lk = sub.add_parser("looks", help="the looks by their plain names, the ones that fit this content first")
    lk.add_argument("--about", default="", help="the topic or script")
    lk.add_argument("--used", nargs="*", default=[], help="looks of this profile's last videos, newest first")
    pv = sub.add_parser("preview")
    pv.add_argument("--used", nargs="*", default=[], help="looks of this profile's last videos, newest first")
    pv.add_argument("story")
    pv.add_argument("--out", required=True)
    pv.add_argument("--audio", help="the narration, so the page plays with sound")
    pv.add_argument("--timings")
    pv.add_argument("--lang", choices=["en", "ar"], help="language of the buttons (default: the language of the video)")
    ed = sub.add_parser("apply")
    ed.add_argument("story")
    ed.add_argument("changes", help="a file holding what the preview page gave, or - to read it from the input")
    ed.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    if a.cmd == "looks":
        print(json.dumps([{"look": k, **looks.LOOKS[k], "suggested": n < 3} for n, k in enumerate(looks.suggest(a.about, a.used))], ensure_ascii=False, indent=1))
        return
    if a.cmd in ("preview", "apply"):
        try:
            import preview
        except ImportError:
            preview = _im("skills.production.scripts.preview")
        print(json.dumps(preview.command(a), ensure_ascii=False, indent=1))
        return
    if a.cmd == "scenes":
        print(json.dumps({"scenes": SCENES, "styles": STYLES, "backgrounds": BACKGROUNDS, "transitions": TRANSITIONS,
                          "shapes": list(SHAPES), "looks": looks.LOOKS}, ensure_ascii=False, indent=1))
        return
    if a.cmd == "example":
        Path(a.out).write_text(json.dumps(EXAMPLE, ensure_ascii=False, indent=1), encoding="utf-8")
        print(json.dumps({"out": a.out}))
        return
    if a.still is None and not shutil.which("ffmpeg"):
        raise SystemExit("FFmpeg is needed: see install/check.py")
    story = json.loads(Path(a.story).read_text(encoding="utf-8"))
    tm = json.loads(Path(a.timings).read_text(encoding="utf-8")) if a.timings else None
    if isinstance(tm, dict):
        tm = tm.get("lines") or tm.get("timings")
    print(json.dumps(render(story, a.out, a.html, a.audio, tm, a.still, a.fps, a.draft, a.beat), ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
