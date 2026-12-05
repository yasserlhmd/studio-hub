#!/usr/bin/env python3
"""Content Studio captions: speech to word-timed captions, styled and burned into video.

Subcommands
  transcribe VIDEO|AUDIO --lang ar|en|auto [--model small] [--engine auto|groq|local|scribe] --out words.json
  import response.json --out words.json                     (a transcript from a connector, e.g. Groq on a phone)
  fix words.json --replace "wrong=right" [...]            (brand names, misheard words)
  srt words.json --out subs.srt [--max-words 6]
  ass words.json --video VIDEO --style clean|bold|karaoke --out subs.ass [brand options]
  burn VIDEO subs.ass --out out.mp4
  all VIDEO --lang ar --style karaoke --out out.mp4 [brand options]   (does everything)

Free and offline after the first run: faster-whisper (MIT) downloads its model once.
Better for Arabic dialects, still free: set GROQ_API_KEY (console.groq.com, no card) and the large
Whisper model runs on Groq (8 hours of audio a day on the free plan). Without the key, the local model is used.
Paid and opt-in only: --engine scribe uses ElevenLabs Scribe v2 (ELEVENLABS_API_KEY, about $0.20 an hour).
words.json: {"language","duration","segments":[{"start","end","text","words":[{"start","end","word","p"}]}]}
"""
import argparse
import json
import math
import os
import re
import time
import urllib.error
import urllib.request
import uuid
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "production" / "scripts"))

PUNCT_END = re.compile(r"[.!?؟،,؛;:…]$")
AR = re.compile(r"[؀-ۿ]")


# ---------------- transcription ----------------
def load_audio(path, sr=16000):
    """Decode any audio or video to 16 kHz mono float32 with FFmpeg.

    faster-whisper's own decoder depends on PyAV, whose newer releases break it
    (open() got an unexpected keyword argument 'metadata_errors'). FFmpeg is needed
    for the rest of the studio anyway, so decode with it. Falls back to the path
    (faster-whisper decodes) when FFmpeg or numpy is missing.
    """
    ff = shutil.which("ffmpeg")
    try:
        import numpy as np
    except ImportError:
        return str(path)
    if not ff or not Path(path).exists():
        return str(path)
    r = subprocess.run([ff, "-nostdin", "-v", "error", "-i", str(path), "-vn", "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                       capture_output=True)
    if r.returncode != 0 or not r.stdout:
        return str(path)
    return np.frombuffer(r.stdout, dtype=np.float32).copy()


GROQ_URL = "https://api.groq.com/openai/v1/audio/transcriptions"
GROQ_MAX_BYTES = 24 * 1024 * 1024
GROQ_CHUNK_SEC = 600


class Unavailable(RuntimeError):
    pass


def _multipart(fields, file_field, filename, data, mime="audio/mp4"):
    bnd = "cs" + uuid.uuid4().hex
    out = []
    for k, v in fields:
        out.append(f'--{bnd}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode())
    out.append(f'--{bnd}\r\nContent-Disposition: form-data; name="{file_field}"; filename="{filename}"\r\n'
               f"Content-Type: {mime}\r\n\r\n".encode() + data + b"\r\n")
    out.append(f"--{bnd}--\r\n".encode())
    return b"".join(out), f"multipart/form-data; boundary={bnd}"


def _groq_post(body, ctype, key, tries=4):
    for i in range(tries):
        req = urllib.request.Request(GROQ_URL, data=body, method="POST",
                                     headers={"Authorization": f"Bearer {key}", "Content-Type": ctype,
                                              "User-Agent": "content-studio (github.com/yasserlhmd/studio-hub)"})
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                return json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            if e.code in (429, 503) and i + 1 < tries:
                time.sleep(min(60, float(e.headers.get("Retry-After") or 5 * (i + 1))))
                continue
            raise Unavailable(f"Groq said {e.code}: {e.read()[:300].decode(errors='ignore')}")
        except urllib.error.URLError as e:
            raise Unavailable(f"Groq unreachable: {e.reason}")


def _audio_chunks(path, chunk_sec=GROQ_CHUNK_SEC):
    """Small mono AAC parts (16 kHz, 48 kbps: about 3.6 MB per 10 minutes), each under Groq's free 25 MB limit."""
    import tempfile
    tmp = Path(tempfile.mkdtemp(prefix="cs-groq-"))
    pat = tmp / "part%03d.m4a"
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(path), "-vn", "-ac", "1", "-ar", "16000",
                    "-c:a", "aac", "-b:a", "48k", "-f", "segment", "-segment_time", str(chunk_sec),
                    "-reset_timestamps", "1", str(pat)], check=True)
    parts = sorted(tmp.glob("part*.m4a"))
    return [(p, i * chunk_sec) for i, p in enumerate(parts)]


def groq_to_words(resp, offset=0.0):
    """Turn Groq verbose_json (segments plus a flat word list) into our segment/word shape."""
    words = [{"start": round(w["start"] + offset, 3), "end": round(w["end"] + offset, 3),
              "word": str(w.get("word", "")).strip(), "p": 1.0} for w in resp.get("words") or [] if str(w.get("word", "")).strip()]
    segs = [{"start": round(s["start"] + offset, 3), "end": round(s["end"] + offset, 3),
             "text": str(s.get("text", "")).strip(), "words": []} for s in resp.get("segments") or []]
    if not words and segs:
        # Some connectors return sentence timings only: spread each sentence's time over its words
        # by length (good enough for 3-word caption chunks; the script step can refine the spelling).
        for sg in segs:
            toks = sg["text"].split()
            total = sum(len(t) for t in toks) or 1
            t = sg["start"]
            for tok in toks:
                d = (sg["end"] - sg["start"]) * len(tok) / total
                sg["words"].append({"start": round(t, 3), "end": round(t + d, 3), "word": tok, "p": 0.9, "estimated": True})
                t += d
        return [sg for sg in segs if sg["words"]]
    if not segs:
        segs = [{"start": words[0]["start"] if words else offset, "end": words[-1]["end"] if words else offset,
                 "text": resp.get("text", ""), "words": []}]
    for w in words:
        seg = next((s for s in segs if w["start"] < s["end"]), segs[-1])
        seg["words"].append(w)
    return [s for s in segs if s["words"]]


def transcribe_groq(path, lang="auto", model="whisper-large-v3", prompt=None, _post=None, _chunks=None):
    """Free, fast, large Whisper on Groq (needs GROQ_API_KEY from console.groq.com, no card).
    Much better than the small local model for Arabic dialects; the free plan allows 8 hours of audio a day."""
    key = os.environ.get("GROQ_API_KEY")
    if not key and _post is None:
        raise Unavailable("GROQ_API_KEY is not set")
    post = _post or (lambda body, ctype: _groq_post(body, ctype, key))
    parts = (_chunks or _audio_chunks)(path)
    out = {"language": lang, "duration": None, "model": f"groq:{model}", "engine": "groq", "segments": []}
    for p, off in parts:
        data = Path(p).read_bytes()
        if len(data) > GROQ_MAX_BYTES:
            raise Unavailable("audio part is over the free 25 MB limit")
        fields = [("model", model), ("response_format", "verbose_json"), ("temperature", "0"),
                  ("timestamp_granularities[]", "word"), ("timestamp_granularities[]", "segment")]
        if lang not in (None, "", "auto"):
            fields.append(("language", lang))
        if prompt:
            fields.append(("prompt", prompt[:800]))
        body, ctype = _multipart(fields, "file", Path(p).name, data)
        resp = post(body, ctype)
        if resp.get("language") and out["language"] in (None, "", "auto"):
            out["language"] = resp["language"]
        out["segments"].extend(groq_to_words(resp, off))
        if resp.get("duration"):
            out["duration"] = round(off + float(resp["duration"]), 3)
    return out


SCRIBE_URL = "https://api.elevenlabs.io/v1/speech-to-text"
SCRIBE_USD_PER_HOUR = 0.20


def scribe_to_words(resp):
    """ElevenLabs Scribe (word list with spacing entries) into our segment/word shape, split at sentence ends."""
    words = [{"start": round(float(w["start"]), 3), "end": round(float(w["end"]), 3), "word": w["text"].strip(),
              "p": round(min(1.0, math.exp(float(w["logprob"]))) if w.get("logprob") is not None else 1.0, 3)}
             for w in resp.get("words") or [] if w.get("type", "word") == "word" and str(w.get("text", "")).strip()]
    segs, cur = [], []
    for w in words:
        cur.append(w)
        if PUNCT_END.search(w["word"]) or len(cur) >= 14:
            segs.append(cur); cur = []
    if cur:
        segs.append(cur)
    return [{"start": c[0]["start"], "end": c[-1]["end"], "text": " ".join(w["word"] for w in c), "words": c} for c in segs]


def transcribe_scribe(path, lang="auto", keyterms=None, _post=None, _audio=None):
    """Paid, opt-in: ElevenLabs Scribe v2 (about $0.20 an hour of audio). Needs ELEVENLABS_API_KEY."""
    key = os.environ.get("ELEVENLABS_API_KEY")
    if not key and _post is None:
        raise Unavailable("ELEVENLABS_API_KEY is not set")
    p, _ = ((_audio or _audio_chunks)(path, 10 ** 6))[0]
    fields = [("model_id", "scribe_v2"), ("timestamps_granularity", "word"), ("tag_audio_events", "false")]
    if lang not in (None, "", "auto"):
        fields.append(("language_code", lang))
    for k in (keyterms or [])[:100]:
        fields.append(("keyterms", k))
    body, ctype = _multipart(fields, "file", Path(p).name, Path(p).read_bytes())

    def post(b, c):
        req = urllib.request.Request(SCRIBE_URL, data=b, method="POST", headers={"xi-api-key": key, "Content-Type": c})
        try:
            with urllib.request.urlopen(req, timeout=600) as r:
                return json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            raise Unavailable(f"Scribe said {e.code}: {e.read()[:200].decode(errors='ignore')}")
    resp = (_post or post)(body, ctype)
    segs = scribe_to_words(resp)
    dur = segs[-1]["end"] if segs else 0
    return {"language": resp.get("language_code", lang), "duration": dur, "model": "elevenlabs:scribe_v2",
            "engine": "scribe", "segments": segs, "cost_usd": round(dur / 3600 * SCRIBE_USD_PER_HOUR, 4)}


def import_response(resp):
    """A transcript from a connector call (for example Groq through Composio on a phone): find the
    payload wherever the connector nested it, then convert Groq or ElevenLabs Scribe word lists."""
    seen = 0
    while isinstance(resp, dict) and seen < 5 and not resp.get("words") and not resp.get("segments"):
        inner = resp.get("data") or resp.get("response_data") or resp.get("result")
        if not isinstance(inner, dict):
            break
        resp, seen = inner, seen + 1
    words = resp.get("words") or []
    if words and ("text" in words[0] and "word" not in words[0]):
        segs, engine = scribe_to_words(resp), "scribe"
    else:
        segs, engine = groq_to_words(resp), "groq"
    if not segs:
        raise SystemExit("no word timings in this response; ask the connector for verbose_json with word timestamps")
    return {"language": resp.get("language") or resp.get("language_code"), "duration": resp.get("duration"),
            "model": f"connector:{engine}", "engine": engine, "segments": segs}


def transcribe_any(path, lang="auto", model="small", engine="auto", prompt=None):
    """engine: auto (Groq when GROQ_API_KEY is set, else local), groq, local, or scribe (paid, opt-in)."""
    if engine == "scribe":
        try:
            terms = [t for t in re.split(r"[\s,،]+", prompt or "") if len(t) > 2][:100]
            d = transcribe_scribe(path, lang, terms)
            try:
                sys.path.insert(0, str(HERE.parents[1] / "production" / "scripts"))
                import advisor
                advisor.add_spend(d["cost_usd"], "ElevenLabs Scribe captions")
            except Exception:
                pass
            return d
        except Unavailable as e:
            print(f"note: paid captions unavailable ({e}); using the free route", file=sys.stderr)
            engine = "auto"
    if engine in ("auto", "groq") and os.environ.get("GROQ_API_KEY"):
        try:
            return transcribe_groq(path, lang, prompt=prompt)
        except Unavailable as e:
            if engine == "groq":
                sys.exit(str(e))
            print(f"note: {e}; using the local model", file=sys.stderr)
    elif engine == "groq":
        sys.exit("GROQ_API_KEY is not set. Get a free key at console.groq.com and set it on your computer.")
    d = transcribe(path, lang, model)
    d["engine"] = "local"
    return d


def transcribe(path, lang="auto", model="small", _model_cls=None):
    """Run faster-whisper with word timestamps. `_model_cls` lets tests inject a fake model."""
    if _model_cls is None:
        try:
            from faster_whisper import WhisperModel as _model_cls
        except ImportError:
            sys.exit("faster-whisper is not installed. Run: pip install faster-whisper")
    m = _model_cls(model, device="cpu", compute_type="int8")
    segs, info = m.transcribe(
        load_audio(path),
        language=None if lang in (None, "", "auto") else lang,
        word_timestamps=True,
        vad_filter=True,
        beam_size=5,
    )
    out = {"language": getattr(info, "language", lang), "duration": getattr(info, "duration", None), "model": model, "segments": []}
    for s in segs:
        words = [
            {"start": round(w.start, 3), "end": round(w.end, 3), "word": w.word.strip(), "p": round(getattr(w, "probability", 1.0), 3)}
            for w in (s.words or [])
            if w.word.strip()
        ]
        out["segments"].append({"start": round(s.start, 3), "end": round(s.end, 3), "text": s.text.strip(), "words": words})
    return out


def all_words(data):
    return [w for s in data.get("segments", []) for w in s.get("words", [])]


def low_confidence(data, threshold=0.5):
    return [w for w in all_words(data) if w.get("p", 1) < threshold]


def apply_fixes(data, pairs):
    """pairs: list of 'wrong=right'. Matches whole words (case-insensitive for Latin)."""
    rules = []
    for p in pairs:
        if "=" not in p:
            continue
        a, b = p.split("=", 1)
        rules.append((a.strip(), b.strip()))
    n = 0
    for s in data.get("segments", []):
        for w in s.get("words", []):
            core = w["word"].strip(".,!?؟،")
            for a, b in rules:
                if core.lower() == a.lower():
                    w["word"] = w["word"].replace(core, b)
                    n += 1
        s["text"] = " ".join(w["word"] for w in s.get("words", [])) or s.get("text", "")
    return n


# ---------------- script-guided spelling ----------------
_AR_DIAC = re.compile(r"[\u064B-\u0652\u0670\u0640]")
_PUNCT = ".,!?؟،؛:;\"'«»()[]-"


def norm_word(w):
    """Loose form of a word for matching: no diacritics or punctuation, common Arabic letter variants unified."""
    w = _AR_DIAC.sub("", w.strip().strip(_PUNCT)).lower()
    w = w.translate(str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789"))
    for a, b in (("أ", "ا"), ("إ", "ا"), ("آ", "ا"), ("ى", "ي"), ("ة", "ه"), ("ؤ", "و"), ("ئ", "ي"), ("گ", "ق"), ("چ", "ك")):
        w = w.replace(a, b)
    return w


def align_to_script(data, script_text):
    """Use the script's spelling for the words the speaker actually said, keeping speech timing.

    Speech models misspell dialect and names; when there is a script (a teleprompter read), the script is
    right about spelling and the audio is right about timing. Returns a report that also lists how each
    script word was really pronounced (heard), which the voice lab keeps as the profile's pronunciation notes.
    """
    from difflib import SequenceMatcher
    words = all_words(data)
    script = [t for t in re.split(r"\s+", script_text.strip()) if t.strip(_PUNCT)]
    a = [norm_word(w["word"]) for w in words]
    b = [norm_word(t) for t in script]
    sm = SequenceMatcher(a=a, b=b, autojunk=False)
    rep = {"script_words": len(script), "heard_words": len(words), "kept": 0, "respelled": 0,
           "not_said": [], "extra_said": [], "heard_as": []}
    new = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            for w, t in zip(words[i1:i2], script[j1:j2]):
                new.append(dict(w, word=" " + t))
                rep["kept"] += 1
        elif tag == "replace":
            heard, wanted = words[i1:i2], script[j1:j2]
            if len(heard) == len(wanted):
                pairs = [(w, t, w["start"], w["end"]) for w, t in zip(heard, wanted)]
            else:  # spread the script words over the heard time span, by length
                t0, t1 = heard[0]["start"], heard[-1]["end"]
                total = sum(len(t) for t in wanted) or 1
                pairs, cur = [], t0
                for t in wanted:
                    d = (t1 - t0) * len(t) / total
                    pairs.append((heard[0], t, cur, cur + d))
                    cur += d
            for w, t, st, en in pairs:
                new.append({"start": round(st, 3), "end": round(en, 3), "word": " " + t, "p": 1.0, "heard": w["word"].strip()})
                rep["respelled"] += 1
            if len(heard) == len(wanted):
                rep["heard_as"].extend({"script": t, "heard": w["word"].strip()} for w, t in zip(heard, wanted))
            else:
                rep["heard_as"].append({"script": " ".join(wanted), "heard": " ".join(w["word"].strip() for w in heard)})
        elif tag == "delete":
            for w in words[i1:i2]:
                new.append(dict(w, extra=True))
                rep["extra_said"].append(w["word"].strip())
        elif tag == "insert":
            rep["not_said"].extend(script[j1:j2])
    rep["coverage"] = round((rep["kept"] + rep["respelled"]) / max(1, len(script)), 3)
    # rebuild segments: keep the original segment boundaries by time
    segs = data.get("segments", [])
    for s in segs:
        s["words"] = []
    for w in new:
        seg = next((s for s in segs if w["start"] < s["end"]), segs[-1] if segs else None)
        if seg is not None:
            seg["words"].append(w)
    for s in segs:
        s["text"] = " ".join(w["word"].strip() for w in s["words"])
    data["segments"] = [s for s in segs if s["words"]]
    data["script_aligned"] = True
    return rep


# ---------------- grouping ----------------
def merge_punct(words):
    """Attach stand-alone punctuation tokens (Whisper sometimes emits them) to the previous word."""
    out = []
    for w in words:
        if out and re.fullmatch(r"[\.!?؟،,؛;:…\"'»«)]+", w["word"]):
            out[-1] = {**out[-1], "word": out[-1]["word"] + w["word"], "end": w["end"]}
        else:
            out.append(dict(w))
    return out


def chunk(words, max_words=4, max_chars=26, max_gap=0.6, max_dur=3.2):
    """Group words into caption lines. A sentence end always closes a line; pauses, length and
    duration also break. A lone last word joins the line before it when that stays readable."""
    words = merge_punct(words)
    lines, cur = [], []
    for w in words:
        if cur:
            gap = w["start"] - cur[-1]["end"]
            text_len = len(" ".join(x["word"] for x in cur + [w]))
            if gap > max_gap or len(cur) >= max_words or text_len > max_chars or w["end"] - cur[0]["start"] > max_dur:
                lines.append(cur)
                cur = []
        cur.append(w)
        if PUNCT_END.search(w["word"]):
            lines.append(cur)
            cur = []
    if cur:
        lines.append(cur)
    merged = []
    for ln in lines:
        prev = merged[-1] if merged else None
        if (len(ln) == 1 and prev and not PUNCT_END.search(prev[-1]["word"]) and len(prev) < max_words + 1
                and ln[0]["start"] - prev[-1]["end"] <= max_gap
                and len(" ".join(x["word"] for x in prev + ln)) <= max_chars + 6):
            prev.extend(ln)
        else:
            merged.append(list(ln))
    for a, b in zip(merged, merged[1:]):
        if b[0]["start"] - a[-1]["end"] < 0.25:
            a[-1] = {**a[-1], "end": b[0]["start"]}
    return merged


# ---------------- SRT ----------------
def ts_srt(t):
    t = max(0, t)
    h, r = divmod(int(round(t * 1000)), 3600000)
    m, r = divmod(r, 60000)
    s, ms = divmod(r, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def to_srt(data, max_words=7):
    lines = chunk(all_words(data), max_words=max_words, max_chars=42, max_dur=5)
    out = []
    for i, ln in enumerate(lines, 1):
        out.append(f"{i}\n{ts_srt(ln[0]['start'])} --> {ts_srt(ln[-1]['end'])}\n{' '.join(w['word'] for w in ln)}\n")
    return "\n".join(out)


# ---------------- ASS ----------------
def ts_ass(t):
    t = max(0, t)
    cs = int(round(t * 100))
    h, r = divmod(cs, 360000)
    m, r = divmod(r, 6000)
    s, c = divmod(r, 100)
    return f"{h}:{m:02}:{s:02}.{c:02}"


def ass_color(hexstr, alpha=0):
    h = (hexstr or "#FFFFFF").lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    r, g, b = h[0:2], h[2:4], h[4:6]
    return f"&H{alpha:02X}{b}{g}{r}".upper()


def ass_escape(s):
    return s.replace("\\", "⧵").replace("{", "｛").replace("}", "｝")


LRM = "\u200e"


def is_rtl(words):
    text = "".join(words)
    ar = len(AR.findall(text))
    lat = len(re.findall(r"[A-Za-z]", text))
    return ar > lat


_TRAIL = ".,!?؟،؛:…\"»)]"
_LEAD = "«([\""


def rtl_punct(word):
    """Each Arabic word is drawn left to right inside the line, so its punctuation would land on the
    wrong side ("الهيل." shows the full stop on the right). Move it to where an Arabic reader expects it."""
    core = word.strip()
    tail = ""
    while core and core[-1] in _TRAIL:
        tail = core[-1] + tail
        core = core[:-1]
    head = ""
    while core and core[0] in _LEAD:
        head += core[0]
        core = core[1:]
    mirror = str.maketrans("()[]«»", ")(][»«")
    return tail[::-1].translate(mirror) + core + head[::-1].translate(mirror)


def visual_units(tokens, words_text):
    """libass reorders Arabic badly when colour tags split a line. For RTL lines we lay out the
    words ourselves: group runs of non-Arabic words (kept in reading order), reverse the units,
    and pin the line left-to-right with LRM marks. Each word is still shaped by libass."""
    units, cur = [], []
    for tok, raw in zip(tokens, words_text):
        if AR.search(raw):
            if cur:
                units.append(" ".join(cur)); cur = []
            units.append(tok)
        else:
            cur.append(tok)
    if cur:
        units.append(" ".join(cur))
    return LRM + (" " + LRM).join(reversed(units)) + LRM


def probe_size(video):
    try:
        out = subprocess.run(
            ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0:s=x", str(video)],
            capture_output=True, text=True, check=True,
        ).stdout.strip()
        w, h = out.split("x")[:2]
        return int(w), int(h)
    except Exception:
        return 1080, 1920


def to_ass(data, width=1080, height=1920, style="karaoke", font="Readex Pro", text_color="#FFFFFF",
           accent="#FFD400", outline="#000000", box="#000000", position="lower", max_words=None, uppercase=False):
    vertical = height > width
    base = min(width, height)
    size = int(base * (0.088 if style != "clean" else 0.062))
    mv = int(height * (0.26 if vertical else 0.08)) if position == "lower" else int(height * 0.45) if position == "middle" else int(height * 0.12)
    align = 2 if position != "top" else 8
    mw = max_words or (3 if style in ("bold", "karaoke") else 6)
    if style == "bold":  # opaque box behind text
        st = f"Style: Main,{font},{size},{ass_color(text_color)},{ass_color(accent)},{ass_color(box)},{ass_color(box, 0x30)},-1,0,0,0,100,100,0,0,3,{int(size*0.18)},0,{align},60,60,{mv},1"
    elif style == "clean":
        st = f"Style: Main,{font},{size},{ass_color(text_color)},{ass_color(accent)},{ass_color(outline)},{ass_color('#000000', 0x80)},-1,0,0,0,100,100,0,0,1,{max(2,int(size*0.07))},{max(1,int(size*0.04))},{align},60,60,{mv},1"
    else:  # karaoke: outlined, active word in accent
        st = f"Style: Main,{font},{size},{ass_color(text_color)},{ass_color(accent)},{ass_color(outline)},{ass_color('#000000', 0x60)},-1,0,0,0,100,100,0,0,1,{max(3,int(size*0.09))},{max(1,int(size*0.05))},{align},60,60,{mv},1"
    head = (
        "[Script Info]\nScriptType: v4.00+\nWrapStyle: 0\nScaledBorderAndShadow: yes\n"
        f"PlayResX: {width}\nPlayResY: {height}\nYCbCr Matrix: TV.709\n\n"
        "[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
        f"{st}\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    )
    ev = []
    for ln in chunk(all_words(data), max_words=mw, max_chars=22 if vertical else 36):
        raw = [w["word"] for w in ln]
        rtl = is_rtl(raw)
        words = [ass_escape(rtl_punct(r) if rtl and AR.search(r) else (r.upper() if uppercase and not AR.search(r) else r)) for r in raw]
        join = (lambda toks: visual_units(toks, raw)) if rtl else (lambda toks: " ".join(toks))
        if style == "karaoke":
            for i, w in enumerate(ln):
                end = ln[i + 1]["start"] if i + 1 < len(ln) else w["end"]
                parts = [f"{{\\c{ass_color(accent)}\\fscx106\\fscy106}}{t}{{\\r}}" if j == i else t for j, t in enumerate(words)]
                ev.append(f"Dialogue: 0,{ts_ass(w['start'])},{ts_ass(max(end, w['start'] + 0.05))},Main,,0,0,0,,{join(parts)}")
        else:
            ev.append(f"Dialogue: 0,{ts_ass(ln[0]['start'])},{ts_ass(ln[-1]['end'])},Main,,0,0,0,,{{\\fad(60,40)}}{join(words)}")
    return head + "\n".join(ev) + "\n"


# ---------------- burn ----------------
def burn(video, ass_path, out, fonts_dir=None, crf=20):
    vf_path = str(Path(ass_path).resolve()).replace("\\", "/").replace(":", r"\:").replace("'", r"\'")
    vf = f"ass='{vf_path}'"
    if fonts_dir:
        fd = str(Path(fonts_dir).resolve()).replace(":", r"\:").replace("'", r"\'")
        vf += f":fontsdir='{fd}'"
    cmd = ["ffmpeg", "-y", "-v", "error", "-i", str(video), "-vf", vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", str(crf),
           "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", str(out)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:  # audio codec may not copy into mp4: re-encode audio
        cmd[cmd.index("-c:a") + 1] = "aac"
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode != 0:
            sys.exit("ffmpeg failed: " + r.stderr[-800:])
    return out


def prepare_font(font, weight=700):
    try:
        from fonts_ttf import ttf
        path, name = ttf(font, weight)
        return path.parent, name
    except Exception as e:
        print(f"note: font '{font}' unavailable ({e}); using a system font", file=sys.stderr)
        return None, font


def brand_args(p):
    p.add_argument("--style", default="karaoke", choices=["karaoke", "bold", "clean"])
    p.add_argument("--font", default="Readex Pro")
    p.add_argument("--text-color", default="#FFFFFF")
    p.add_argument("--accent", default="#FFD400")
    p.add_argument("--outline", default="#000000")
    p.add_argument("--box", default="#000000")
    p.add_argument("--position", default="lower", choices=["lower", "middle", "top"])
    p.add_argument("--max-words", type=int)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    t = sub.add_parser("transcribe"); t.add_argument("media"); t.add_argument("--lang", default="auto"); t.add_argument("--model", default="small"); t.add_argument("--out", required=True); t.add_argument("--engine", default="auto", choices=["auto", "groq", "local", "scribe"]); t.add_argument("--prompt", help="names and spellings to expect")
    f = sub.add_parser("fix"); f.add_argument("words"); f.add_argument("--replace", nargs="+", required=True)
    s = sub.add_parser("srt"); s.add_argument("words"); s.add_argument("--out", required=True); s.add_argument("--max-words", type=int, default=7)
    a = sub.add_parser("ass"); a.add_argument("words"); a.add_argument("--video"); a.add_argument("--out", required=True); brand_args(a)
    b = sub.add_parser("burn"); b.add_argument("video"); b.add_argument("ass"); b.add_argument("--out", required=True); b.add_argument("--font", default="Readex Pro")
    al = sub.add_parser("all"); al.add_argument("video"); al.add_argument("--lang", default="auto"); al.add_argument("--model", default="small"); al.add_argument("--out", required=True); al.add_argument("--engine", default="auto", choices=["auto", "groq", "local", "scribe"])
    al.add_argument("--words", help="reuse an existing words.json instead of transcribing"); al.add_argument("--replace", nargs="*", default=[]); brand_args(al)
    al.add_argument("--script", help="the script that was read (teleprompter): its spelling is used, the speech timing is kept")
    ig = sub.add_parser("import", help="turn a transcript saved from a connector (Groq or Scribe JSON) into words.json")
    ig.add_argument("response"); ig.add_argument("--out", required=True)
    sc = sub.add_parser("script", help="respell words.json from the script that was read"); sc.add_argument("words"); sc.add_argument("script"); sc.add_argument("--out")
    x = ap.parse_args()
    if not shutil.which("ffmpeg") and x.cmd in ("burn", "all"):
        sys.exit("ffmpeg is required")

    if x.cmd == "transcribe":
        d = transcribe_any(x.media, x.lang, x.model, x.engine, x.prompt)
        Path(x.out).write_text(json.dumps(d, ensure_ascii=False, indent=1))
        lc = low_confidence(d)
        print(json.dumps({"words": len(all_words(d)), "language": d["language"], "low_confidence": [w["word"] for w in lc][:30]}, ensure_ascii=False))
    elif x.cmd == "fix":
        d = json.loads(Path(x.words).read_text())
        n = apply_fixes(d, x.replace)
        Path(x.words).write_text(json.dumps(d, ensure_ascii=False, indent=1))
        print(f"fixed {n} words")
    elif x.cmd == "import":
        d = import_response(json.loads(Path(x.response).read_text()))
        Path(x.out).write_text(json.dumps(d, ensure_ascii=False, indent=1))
        print(json.dumps({"words": len(all_words(d)), "engine": d["engine"]}, ensure_ascii=False))
    elif x.cmd == "script":
        d = json.loads(Path(x.words).read_text())
        rep = align_to_script(d, Path(x.script).read_text())
        Path(x.out or x.words).write_text(json.dumps(d, ensure_ascii=False, indent=1))
        print(json.dumps(rep, ensure_ascii=False))
    elif x.cmd == "srt":
        Path(x.out).write_text(to_srt(json.loads(Path(x.words).read_text()), x.max_words))
    elif x.cmd == "ass":
        w, h = probe_size(x.video) if x.video else (1080, 1920)
        _, fam = prepare_font(x.font)
        Path(x.out).write_text(to_ass(json.loads(Path(x.words).read_text()), w, h, x.style, fam, x.text_color, x.accent, x.outline, x.box, x.position, x.max_words))
    elif x.cmd == "burn":
        fd, _ = prepare_font(x.font)
        burn(x.video, x.ass, x.out, fd)
    elif x.cmd == "all":
        out = Path(x.out)
        stem = out.with_suffix("")
        if x.words:
            d = json.loads(Path(x.words).read_text())
        else:
            d = transcribe_any(x.video, x.lang, x.model, x.engine,
                               Path(x.script).read_text()[:800] if x.script else None)
        rep = None
        if x.script:
            rep = align_to_script(d, Path(x.script).read_text())
        if x.replace:
            apply_fixes(d, x.replace)
        Path(f"{stem}.words.json").write_text(json.dumps(d, ensure_ascii=False, indent=1))
        Path(f"{stem}.srt").write_text(to_srt(d))
        w, h = probe_size(x.video)
        fd, fam = prepare_font(x.font)
        ass = Path(f"{stem}.ass")
        ass.write_text(to_ass(d, w, h, x.style, fam, x.text_color, x.accent, x.outline, x.box, x.position, x.max_words))
        burn(x.video, ass, out, fd)
        print(json.dumps({"video": str(out), "srt": f"{stem}.srt", "words": len(all_words(d)),
                          "low_confidence": [w["word"] for w in low_confidence(d)][:30],
                          "script": {k: rep[k] for k in ("coverage", "respelled", "not_said")} if rep else None}, ensure_ascii=False))


if __name__ == "__main__":
    main()
