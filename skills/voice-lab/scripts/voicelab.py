#!/usr/bin/env python3
"""Content Studio voice lab: your dialect, your voice, or another voice with your pronunciation.

Arabic dialects are not handled well by speech models yet, so the voice lab starts from a person reading
the script (teleprompter). The recording is the source of truth for pronunciation and rhythm.

  voicelab.py own      reading.m4a --profile ID --name "Noor" --confirmed-mine
                       set up the person's own voice from one short reading, so it can read any new script
  voicelab.py consent  --profile ID --name "Noor" --relation self|consented|synthetic [--note "..."] [--online yes]
                       --online yes: they agreed that the recording may go to a free online service
  voicelab.py clean    take.m4a --out clean.wav                        studio-clean voice, same voice, nothing generated
  voicelab.py learn    take.m4a --script script.txt --profile ID [--lang ar] [--model small]
                       -> aligned words, a voice sample, and suggested pronunciation notes to confirm
  voicelab.py note     --profile ID --add "قال=گال" ["كذا=چذي" ...] | --remove WORD | --list
  voicelab.py convert  take.m4a --to voice.wav --out new.wav [--consent ID]   another voice, exact same pronunciation
  voicelab.py say      script.txt --out line.wav --profile ID [--voice sample.wav] [--lang ar]
                       your cloned voice saying a new script; dialect words respelled from the notes
  voicelab.py say      script.txt --out line.wav --profile ID --only 2 --take 2     only line 2 again, another reading
  voicelab.py splice   base.wav --at 3.2-4.1 --with patch.wav --out fixed.wav   re-record one word or line
  voicelab.py status

Routes, free first:
  clean            Removes background noise and music (sherpa-onnx, a one-time 11 MB download), then FFmpeg levelling. Unlimited.
  learn            faster-whisper (MIT) in the workspace or on your computer, then script-guided alignment.
  say, convert     Chatterbox (MIT, Arabic, zero-shot cloning, watermarked output) on the machine Claude works on
                   (pip install chatterbox-tts, 3.2 GB once, about 6 seconds of work per second of speech).
                   Free online services (Hugging Face Spaces, Kaggle) only after the person agreed: --online yes.
A voice is cloned only with a consent record: your own voice, someone who agreed in writing, or a synthetic
voice. Every output gets <name>.ai.json (route, model, licence, consent, ai_generated) for the AI label.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "captions" / "scripts"))
import captions  # noqa: E402
sys.path.insert(0, str(HERE.parents[1] / "voiceover" / "scripts"))
import narrators  # noqa: E402
import voiceover  # noqa: E402

STORE = Path(os.environ.get("CS_VOICES", Path.home() / ".content-studio" / "voices"))
ROUTES = {
    "clean": {"model": "DPDFNet noise removal (Apache-2.0) and FFmpeg filters", "licence": "your own recording"},
    "clean-basic": {"model": "FFmpeg filters", "licence": "your own recording"},
    "x-vc": {"space": "hugging-apps/x-vc-voice-conversion", "model": "X-VC", "licence": "MIT; Hugging Face Spaces terms", "mcp": True},
    "meanvc2": {"space": "hugging-apps/meanvc2-voice-conversion", "model": "MeanVC2", "licence": "Apache-2.0; Hugging Face Spaces terms", "mcp": True},
    "seed-vc": {"space": "Plachta/Seed-VC", "model": "Seed-VC", "licence": "Seed-VC code GPL-3.0; Hugging Face Spaces terms", "mcp": False},
    "lahgtna-space": {"space": "oddadmix/lahgtna-chatterbox-demo", "model": "Lahgtna Arabic dialect Chatterbox", "licence": "MIT; Hugging Face Spaces terms", "mcp": False},
    "chatterbox-vc": {"model": "Chatterbox VC (Resemble AI)", "licence": "MIT, output watermarked"},
    "chatterbox-space": {"space": "ResembleAI/Chatterbox-Multilingual-TTS", "model": "Chatterbox Multilingual",
                         "licence": "MIT, output watermarked; Hugging Face Spaces terms", "mcp": False},
    "chatterbox-local": {"model": "Chatterbox Multilingual (Resemble AI)", "licence": "MIT, output watermarked"},
    "seed-vc-kaggle": {"model": "Seed-VC on your free Kaggle GPU", "licence": "Seed-VC code GPL-3.0"},
    "chatterbox-kaggle": {"model": "Chatterbox Multilingual on your free Kaggle GPU", "licence": "MIT, output watermarked"},
    "fish": {"model": "Fish Audio with your own cloned voice (free developer model or your paid plan)",
             "licence": "Fish Audio terms; the free plan is personal use only with attribution, brand or client posts need a paid plan"},
    "elevenlabs": {"model": "ElevenLabs Multilingual v2 with your own cloned voice (paid, opt-in)",
                   "licence": "ElevenLabs terms; commercial use from the Starter plan"},
}
RELATIONS = ("self", "consented", "synthetic")


class Unavailable(Exception):
    """This route is not set up or is over its free allowance: try the next one."""


class NoConsent(Exception):
    """No consent record for this voice."""


# ---------------------------------------------------------------- helpers
def ff(*args):
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, args)], capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(r.stderr.strip()[-400:])


def duration(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                       capture_output=True, text=True)
    return float(r.stdout.strip() or 0)


def record(path, **kw):
    rec = {"ai_generated": kw.pop("ai_generated", True), "made": time.strftime("%Y-%m-%dT%H:%M:%S"), **kw}
    Path(str(path) + ".ai.json").write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
    return rec


def profile_dir(profile):
    d = STORE / re.sub(r"[^\w.-]", "_", profile or "default")
    d.mkdir(parents=True, exist_ok=True)
    return d


# ---------------------------------------------------------------- consent
def set_consent(profile, name, relation, note="", online=False):
    if relation not in RELATIONS:
        raise ValueError(f"relation must be one of {RELATIONS}")
    if relation == "consented" and not note.strip():
        raise ValueError("for someone else's voice, note where their written consent is (for example 'signed form, 2026-12-05')")
    rec = {"profile": profile, "name": name, "relation": relation, "note": note, "online": bool(online),
           "date": time.strftime("%Y-%m-%d"), "uses": "this profile's content only; AI label on every post"}
    (profile_dir(profile) / "consent.json").write_text(json.dumps(rec, ensure_ascii=False, indent=1))
    return rec


def get_consent(profile):
    p = profile_dir(profile) / "consent.json"
    if not p.exists():
        raise NoConsent(f"no voice consent for profile '{profile}'. Run: voicelab.py consent --profile {profile} --name ... --relation self")
    return json.loads(p.read_text())


ASK_ONLINE = ("the recording stays on this machine unless its owner agrees to a free online service: ask them, "
              "then run consent again with --online yes")


def may_go_online(consent):
    return bool(consent and (consent.get("online") or consent.get("relation") == "synthetic"))


# ---------------------------------------------------------------- own (one short reading, then any script)
SAMPLE_SECONDS = 10.0


def own(src, profile, name, confirmed_mine=False):
    """The person's own voice, ready to read new scripts. One confirmation, one reading, one file kept on this machine."""
    if not confirmed_mine:
        raise NoConsent("ask first, in plain words: is this your own voice, and may I use it to read your scripts? "
                        "Run again with --confirmed-mine only after they said yes")
    d = profile_dir(profile)
    tmp = Path(tempfile.mkdtemp())
    try:
        ff("-i", src, "-vn", "-ac", "1", "-ar", "48000", tmp / "raw.wav")
        try:
            narrators.denoise(tmp / "raw.wav", tmp / "voice.wav")
        except narrators.Unavailable:
            shutil.copy(tmp / "raw.wav", tmp / "voice.wav")
        start, speech, clear = _speech_window(tmp / "voice.wav", SAMPLE_SECONDS)
        if speech < 6:
            raise ValueError("too little speech in the recording: ask for 15 to 30 seconds, read without long stops")
        if clear is not None and clear < 20:
            raise ValueError("the room is too loud in this recording: ask for one more take in a quiet room, phone 20 cm away")
        out = d / "voice.wav"
        ff("-ss", start, "-t", SAMPLE_SECONDS, "-i", tmp / "voice.wav", "-af", "loudnorm=I=-18:TP=-2", "-ar", "24000", out)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    old = json.loads((d / "consent.json").read_text()) if (d / "consent.json").exists() else {}
    set_consent(profile, name, "self", "confirmed in the chat", online=old.get("relation") == "self" and old.get("online"))
    return {"voice": str(out), "seconds": round(duration(out), 1), "kept": "on this machine only"}


def _speech_window(path, seconds):
    """Where the stretch with the most speech starts (right after a pause), how much speech it holds, and how clear it is."""
    import numpy as np
    x = narrators._read(path)
    n = 960  # 20 ms
    k = len(x) // n
    if k < 50:
        return 0.0, 0.0, None
    e = np.sqrt((x[: k * n].reshape(k, n) ** 2).mean(1)) + 1e-6
    on = e > np.percentile(e, 90) * 0.06
    total = np.concatenate([[0], np.cumsum(on)])
    size = int(seconds * 50)
    starts = [i for i in range(k) if on[i] and not on[max(0, i - 8):i].any()] or [0]
    best = max(starts, key=lambda i: total[min(k, i + size)] - total[i])
    return max(0.0, best / 50 - 0.1), float(total[min(k, best + size)] - total[best]) / 50, narrators.background(x)


# ---------------------------------------------------------------- clean
def clean(src, out, lufs=-16):
    """Same voice, cleaner: background noise and music removed, rumble cut, softer s sounds, even loudness for phones.
    Without the noise model here, a light FFmpeg noise filter does what it can, and the result says so."""
    tmp = Path(tempfile.mkdtemp())
    info = {}
    try:
        info = narrators.denoise(src, tmp / "voice.wav")
        route, first = "clean", tmp / "voice.wav"
    except narrators.Unavailable as e:
        route, first = "clean-basic", src
        info = {"changed": True, "note": f"noise and music removal unavailable here ({e}); light filter only"}
    chain = ("highpass=f=70," + ("afftdn=nr=10:nf=-35," if route == "clean-basic" else "")
             + "deesser=i=0.2,acompressor=threshold=-20dB:ratio=2.5:attack=10:release=120:makeup=2,"
             + f"loudnorm=I={lufs}:TP=-1.5:LRA=9")
    ff("-i", first, "-vn", "-af", chain, "-ar", "48000", "-ac", "1", out)
    shutil.rmtree(tmp, ignore_errors=True)
    record(out, ai_generated=False, route=route, source=str(src), cleanup=info, **ROUTES[route])
    return out


def best_sample(words, src, out, target=(10.0, 20.0)):
    """Pick the cleanest continuous stretch (high confidence, few gaps) of 10 to 20 s as the voice sample."""
    ws = [w for w in words if w.get("end", 0) > w.get("start", 0)]
    best, best_score = None, -1
    for i in range(len(ws)):
        for j in range(i, len(ws)):
            dur = ws[j]["end"] - ws[i]["start"]
            if dur > target[1]:
                break
            if dur < target[0]:
                continue
            seg = ws[i:j + 1]
            gaps = sum(max(0, b["start"] - a["end"]) for a, b in zip(seg, seg[1:]))
            conf = sum(w.get("p", 0.8) for w in seg) / len(seg)
            score = conf - gaps / dur
            if score > best_score:
                best, best_score = (ws[i]["start"], ws[j]["end"]), score
    if not best and ws:
        best = (ws[0]["start"], min(ws[-1]["end"], ws[0]["start"] + target[1]))
    if not best:
        raise ValueError("no speech found")
    st, en = max(0, best[0] - 0.15), best[1] + 0.25
    ff("-ss", f"{st:.2f}", "-to", f"{en:.2f}", "-i", src, "-vn", "-af", "highpass=f=80,loudnorm=I=-18:TP=-2", "-ar", "24000", "-ac", "1", out)
    return {"start": round(st, 2), "end": round(en, 2), "score": round(best_score, 3)}


def merge_notes(old, heard_as):
    """Pronunciation notes: script spelling -> how this speaker really says it. Newer readings win."""
    notes = dict(old)
    for h in heard_as:
        s, hd = h["script"].strip(), h["heard"].strip()
        if not s or not hd or captions.norm_word(s) == captions.norm_word(hd):
            continue
        if " " in s or " " in hd:
            if len(s.split()) != len(hd.split()):
                continue
        notes[s] = hd
    return notes


def learn(src, script_path, profile, lang="ar", model="small", out_dir=None, _words=None):
    d = Path(out_dir) if out_dir else profile_dir(profile)
    d.mkdir(parents=True, exist_ok=True)
    data = _words if _words is not None else captions.transcribe(str(src), lang, model)
    script = Path(script_path).read_text(encoding="utf-8")
    rep = captions.align_to_script(data, script)
    (d / "aligned.words.json").write_text(json.dumps(data, ensure_ascii=False, indent=1))
    # what the speech model heard differs from the script: sometimes a real dialect pronunciation, often just
    # a recognition mistake. These are only suggestions; the person confirms each one (note --add).
    suggestions = merge_notes({}, rep["heard_as"])
    (d / "suggested-notes.json").write_text(json.dumps(suggestions, ensure_ascii=False, indent=1))
    sample = best_sample(captions.all_words(data), src, d / "voice-sample.wav")
    return {"coverage": rep["coverage"], "not_said": rep["not_said"], "extra_said": rep["extra_said"][:20],
            "suggested_notes": dict(list(suggestions.items())[:20]), "notes_confirmed": len(load_notes(profile)),
            "sample": str(d / "voice-sample.wav"), "sample_span": sample, "words": str(d / "aligned.words.json")}


def load_notes(profile):
    p = profile_dir(profile) / "pronunciation.json"
    return json.loads(p.read_text()) if p.exists() else {}


def edit_notes(profile, add=(), remove=()):
    """Confirmed pronunciation notes: script spelling = how to write it so the voice says it right."""
    notes = load_notes(profile)
    for pair in add:
        if "=" not in pair:
            raise ValueError(f"use WORD=SPOKEN, got {pair!r}")
        k, v = (x.strip() for x in pair.split("=", 1))
        if k and v:
            notes[k] = v
    for k in remove:
        notes.pop(k.strip(), None)
    (profile_dir(profile) / "pronunciation.json").write_text(json.dumps(notes, ensure_ascii=False, indent=1))
    return notes


# ---------------------------------------------------------------- respell for TTS
def respell(text, notes):
    """Write each word the way this speaker says it, so a voice model reads it in the dialect."""
    if not notes:
        return text
    look = {captions.norm_word(k): v for k, v in notes.items() if " " not in k}
    phrases = sorted(((k, v) for k, v in notes.items() if " " in k), key=lambda kv: -len(kv[0]))
    for k, v in phrases:
        text = text.replace(k, v)

    def sub(m):
        w = m.group(0)
        core = w.strip(captions._PUNCT)
        rep = look.get(captions.norm_word(core))
        return w.replace(core, rep) if rep else w
    return re.sub(r"\S+", sub, text)


def space_client(space):
    """A gradio client for a free Space; uses HF_TOKEN when set (bigger free allowance). Works across client versions."""
    gc = __import__("gradio_client")
    tok = os.environ.get("HF_TOKEN")
    if not tok:
        return gc.Client(space, verbose=False)
    for kw in ("token", "hf_token"):
        try:
            return gc.Client(space, verbose=False, **{kw: tok})
        except TypeError:
            continue
    return gc.Client(space, verbose=False)


# ---------------------------------------------------------------- convert (new voice, same pronunciation)
def convert_seed_vc(src, target, out, _client=None):
    try:
        gc = __import__("gradio_client")
    except ImportError:
        raise Unavailable("gradio_client not installed (pip install gradio_client)")
    try:
        cl = _client or space_client(ROUTES["seed-vc"]["space"])
        res = cl.predict(gc.handle_file(str(src)), gc.handle_file(str(target)), 25, 1.0, 0.0, 0.7, 0.9, 1.0, 1.0, False, False,
                         api_name="/predict")
    except Exception as e:  # quota, queue or a changed Space
        raise Unavailable(f"Seed-VC Space: {str(e)[:160]}")
    try:
        ff("-i", _pick_audio(res), "-ar", "48000", "-ac", "1", out)
    except RuntimeError as e:
        raise Unavailable(f"Seed-VC returned unreadable audio: {e}")
    return "seed-vc"


def _convert_space(key, endpoint, extra):
    def run(src, target, out, _client=None):
        try:
            gc = __import__("gradio_client")
        except ImportError:
            raise Unavailable("gradio_client not installed (pip install gradio_client)")
        try:
            cl = _client or space_client(ROUTES[key]["space"])
            res = cl.predict(gc.handle_file(str(src)), gc.handle_file(str(target)), *extra, api_name=endpoint)
        except Exception as e:
            raise Unavailable(f"{ROUTES[key]['model']} Space: {str(e)[:160]}")
        try:
            ff("-i", _pick_audio(res), "-ar", "48000", "-ac", "1", out)
        except RuntimeError as e:
            raise Unavailable(f"{ROUTES[key]['model']} returned unreadable audio: {e}")
        return key
    run.__name__ = f"convert_{key.replace('-', '_')}"
    return run


convert_x_vc = _convert_space("x-vc", "/convert", ("Offline (highest quality)", 2400, 120, 100, 20))
convert_meanvc2 = _convert_space("meanvc2", "/convert", ("120 ms chunk + 40 ms lookahead (best quality)", 3, 0))


def _plain_downloads():
    """Straight from huggingface.co: the newer transfer servers are blocked in Claude's cloud workspace and hang."""
    for name in ("HF_HUB_DISABLE_XET", "HF_HUB_DISABLE_PROGRESS_BARS", "TQDM_DISABLE"):
        os.environ.setdefault(name, "1")


def convert_chatterbox_local(src, target, out):
    if not enough_memory():
        raise Unavailable(f"this computer has under {MIN_RAM_GB} GB of memory, so a local voice model would take hours")
    _plain_downloads()
    try:
        from chatterbox.vc import ChatterboxVC
        import torchaudio
    except ImportError:
        raise Unavailable("chatterbox-tts not installed on this computer")
    m = ChatterboxVC.from_pretrained(device=os.environ.get("CS_DEVICE", "cpu"))
    wav = m.generate(str(src), target_voice_path=str(target))
    torchaudio.save(str(out), wav, m.sr)
    return "chatterbox-vc"


def _kaggle():
    """The free Kaggle GPU runner (about 30 GPU hours a week) when this computer has it set up."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "production" / "scripts"))
    try:
        import gpu_kaggle
    except ImportError:
        raise Unavailable("Kaggle runner missing")
    ok, why = gpu_kaggle.ready()
    if not ok:
        raise Unavailable(f"Kaggle GPU: {why}")
    return gpu_kaggle


def convert_kaggle(src, target, out):
    k = _kaggle()
    work = Path(tempfile.mkdtemp())
    try:
        k.run_job("convert", {"input": src, "voice": target}, {}, work)
    except k.Unavailable as e:
        raise Unavailable(str(e))
    ff("-i", work / "convert.wav", "-ar", "48000", "-ac", "1", out)
    return "seed-vc-kaggle"


def say_elevenlabs(text, voice, lang, out, _post=None):
    """Paid, opt-in. Uses the voice the user cloned in their own ElevenLabs account (with consent):
    ELEVENLABS_API_KEY and ELEVENLABS_VOICE_ID. About 1 credit per character on their plan."""
    key, vid = os.environ.get("ELEVENLABS_API_KEY"), os.environ.get("ELEVENLABS_VOICE_ID")
    if _post is None and not (key and vid):
        raise Unavailable("ELEVENLABS_API_KEY and ELEVENLABS_VOICE_ID are not set")
    body = json.dumps({"text": text, "model_id": "eleven_multilingual_v2", "language_code": lang,
                       "voice_settings": {"stability": 0.5, "similarity_boost": 0.8}}).encode()

    def post(b):
        import urllib.error
        import urllib.request
        req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{vid}?output_format=mp3_44100_128",
                                     data=b, method="POST", headers={"xi-api-key": key, "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            raise Unavailable(f"ElevenLabs said {e.code}: {e.read()[:200].decode(errors='ignore')}")
        except urllib.error.URLError as e:
            raise Unavailable(f"ElevenLabs unreachable: {e.reason}")
    audio = (_post or post)(body)
    tmp = Path(tempfile.mkdtemp()) / "el.mp3"
    tmp.write_bytes(audio)
    ff("-i", tmp, "-ar", "48000", "-ac", "1", out)
    return "elevenlabs"


FISH_FREE_MODEL = "s3-pro-free"


def say_fish(text, voice, lang, out, _post=None):
    """Fish Audio, with the voice the user cloned in their own Fish Audio account from a 10 second sample
    (with consent): FISH_API_KEY and FISH_VOICE_ID. FISH_MODEL picks the model; the default is the free
    developer model. FISH_PLAN=paid marks output as cleared for brand and client posts."""
    key, vid = os.environ.get("FISH_API_KEY"), os.environ.get("FISH_VOICE_ID")
    if _post is None and not (key and vid):
        raise Unavailable("FISH_API_KEY and FISH_VOICE_ID are not set")
    model = os.environ.get("FISH_MODEL") or FISH_FREE_MODEL
    body = json.dumps({"text": text, "reference_id": vid, "format": "mp3", "language": lang,
                       "normalize": True, "latency": "normal"}).encode()

    def post(b):
        import urllib.error
        import urllib.request
        req = urllib.request.Request("https://api.fish.audio/v1/tts", data=b, method="POST",
                                     headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json", "model": model})
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            raise Unavailable(f"Fish Audio said {e.code}: {e.read()[:200].decode(errors='ignore')}")
        except urllib.error.URLError as e:
            raise Unavailable(f"Fish Audio unreachable: {e.reason}")
    audio = (_post or post)(body)
    tmp = Path(tempfile.mkdtemp()) / "fish.mp3"
    tmp.write_bytes(audio)
    ff("-i", tmp, "-ar", "48000", "-ac", "1", out)
    return "fish"


def fish_commercial():
    """Free Fish Audio output is personal use only; QA blocks it on brand or client posts."""
    return os.environ.get("FISH_PLAN", "").lower() == "paid"


def say_kaggle(lines, voice, lang, out):
    """The whole script in one Kaggle run (a run takes a few minutes to start, so not one per line)."""
    k = _kaggle()
    work = Path(tempfile.mkdtemp())
    try:
        k.run_job("say", {"voice": voice}, {"lang": lang, "lines": lines}, work)
    except k.Unavailable as e:
        raise Unavailable(str(e))
    ff("-i", work / "say.wav", "-af", "loudnorm=I=-16:TP=-1.5", "-ar", "48000", out)
    return "chatterbox-kaggle"


def convert(src, target, out, consent_profile=None, routes=None):
    online = may_go_online(get_consent(consent_profile) if consent_profile else None)
    tmp = Path(tempfile.mkdtemp())
    s, t = tmp / "src.wav", tmp / "tgt.wav"
    ff("-i", src, "-vn", "-ar", "22050", "-ac", "1", s)
    ff("-i", target, "-vn", "-t", "25", "-ar", "22050", "-ac", "1", t)
    errors = []
    for fn in routes or ((convert_x_vc, convert_meanvc2, convert_seed_vc, convert_kaggle) if online else ()) + (convert_chatterbox_local,):
        try:
            route = fn(s, t, out)
            record(out, route=route, source=str(src), target_voice=str(target), consent=consent_profile,
                   keeps="pronunciation, timing and emotion of the source reading", **ROUTES[route])
            return {"out": str(out), "route": route}
        except Unavailable as e:
            errors.append(str(e))
    raise Unavailable("; ".join(errors + ([] if online or routes else [ASK_ONLINE])))


# ---------------------------------------------------------------- say (your cloned voice, new script)
def _pick_audio(res):
    """The finished audio file from a Space result. Some Spaces also return a streaming playlist first."""
    items = res if isinstance(res, (list, tuple)) else [res]
    paths = []
    for x in items:
        if isinstance(x, dict):
            x = x.get("path") or x.get("value") or x.get("name")
        if isinstance(x, str) and Path(x).is_file() and not x.endswith((".m3u8", ".m3u")):
            paths.append(Path(x))
    if not paths:
        raise Unavailable("the Space returned no audio")
    return str(max(paths, key=lambda p: p.stat().st_size))


def split_lines(text, limit=280):
    """Chatterbox takes up to 300 characters at a time: split on sentence ends, then commas."""
    parts, cur = [], ""
    for sent in re.split(r"(?<=[.!?؟\n])\s+", text.strip()):
        if len(cur) + len(sent) + 1 <= limit:
            cur = (cur + " " + sent).strip()
            continue
        if cur:
            parts.append(cur)
        while len(sent) > limit:
            cut = max(sent.rfind("،", 0, limit), sent.rfind(",", 0, limit), sent.rfind(" ", 0, limit))
            cut = cut if cut > 40 else limit
            parts.append(sent[:cut].strip())
            sent = sent[cut:].strip(" ،,")
        cur = sent
    if cur:
        parts.append(cur)
    return [p for p in parts if p.strip()]


def say_space(text, voice, lang, out, _client=None, exaggeration=0.5, cfg=0.5, seed=0):
    try:
        gc = __import__("gradio_client")
    except ImportError:
        raise Unavailable("gradio_client not installed (pip install gradio_client)")
    try:
        cl = _client or space_client(ROUTES["chatterbox-space"]["space"])
        res = cl.predict(text, lang, gc.handle_file(str(voice)), exaggeration, 0.8, seed, cfg, api_name="/generate_tts_audio")
    except Exception as e:
        raise Unavailable(f"Chatterbox Space: {str(e)[:160]}")
    try:
        ff("-i", _pick_audio(res), "-ar", "48000", "-ac", "1", out)
    except RuntimeError as e:
        raise Unavailable(f"Chatterbox returned unreadable audio: {e}")
    return "chatterbox-space"


DIALECTS = {"gulf": "sa", "saudi": "sa", "kuwaiti": "sa", "egyptian": "eg", "levantine": "lb", "syrian": "sy",
            "iraqi": "iq", "moroccan": "mo", "tunisian": "tn", "libyan": "ly", "sudanese": "sd", "palestinian": "ps", "msa": "ar"}


def say_dialect(text, voice, lang, out, _client=None, dialect=None):
    """Lahgtna (MIT): Chatterbox fine-tuned on Arabic dialects, with the user's voice sample as the prompt.
    Closest free option to a Gulf accent: the 'sa' (Saudi/Gulf) setting."""
    if not str(lang).startswith("ar"):
        raise Unavailable("the dialect model is for Arabic only")
    d = DIALECTS.get((dialect or os.environ.get("CS_DIALECT", "gulf")).lower(), "auto")
    try:
        gc = __import__("gradio_client")
    except ImportError:
        raise Unavailable("gradio_client not installed (pip install gradio_client)")
    try:
        cl = _client or space_client(ROUTES["lahgtna-space"]["space"])
        res = cl.predict(text, d, gc.handle_file(str(voice)), 0.5, 0.8, 42, 0.5, 1.75, api_name="/generate_tts_audio")
    except Exception as e:
        raise Unavailable(f"Lahgtna dialect Space: {str(e)[:160]}")
    try:
        ff("-i", _pick_audio(res), "-ar", "48000", "-ac", "1", out)
    except RuntimeError as e:
        raise Unavailable(f"Lahgtna returned unreadable audio: {e}")
    return "lahgtna-space"


_LOCAL = {}
MIN_RAM_GB = 6


def enough_memory(min_gb=None):
    """Chatterbox on a CPU needs real memory; on small machines it swaps and takes hours."""
    if os.environ.get("CS_ALLOW_SLOW") == "1":
        return True
    try:
        return os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / 1e9 >= (min_gb or MIN_RAM_GB)
    except (ValueError, OSError, AttributeError):
        return True


# Letters this model has no sound for, in the spelling it says right (checked with a phoneme model, Dec 2026).
LOCAL_SPOKEN = {"چ": "تش", "گ": "g", "ڤ": "v", "پ": "p"}


def _local_model():
    _plain_downloads()
    try:
        from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    except ImportError:
        raise Unavailable("chatterbox-tts not installed on this computer")
    if "m" not in _LOCAL:
        try:
            m = ChatterboxMultilingualTTS.from_pretrained(device=os.environ.get("CS_DEVICE", "cpu"))
        except Exception as e:  # noqa: BLE001 (no network, no disk, a changed file: the caller offers another voice)
            raise Unavailable(f"the voice model could not be loaded here ({str(e)[:160]})")
        plain = m.t3.inference

        def limited(*a, **k):  # now and then the model never finds the end of a line: stop it instead of waiting minutes
            k["max_new_tokens"] = _LOCAL["limit"]
            return plain(*a, **k)
        m.t3.inference = limited
        _LOCAL["m"] = m
    return _LOCAL["m"]


def say_local(text, voice, lang, out, exaggeration=0.5, cfg=0.5, seed=None):
    if not enough_memory():
        raise Unavailable(f"this computer has under {MIN_RAM_GB} GB of memory, so a local voice model would take hours")
    m = _local_model()
    import torch
    if str(lang).startswith("ar"):
        text = "".join(LOCAL_SPOKEN.get(c, c) for c in text)
    if _LOCAL.get("voice") != str(voice):  # listen to the sample once per run, not once per line
        m.prepare_conditionals(str(voice), exaggeration=exaggeration)
        _LOCAL["voice"] = str(voice)
    letters = len(re.sub(r"[\W_\u064b-\u0652]", "", text))
    _LOCAL["limit"] = int(letters / 5 * 25) + 60  # 25 sound steps a second; nobody reads slower than 5 letters a second
    seed = seed or _LOCAL.get("take", 1)
    for attempt in range(3):
        torch.manual_seed(seed + attempt * 100)
        wav = m.generate(text, language_id=lang, exaggeration=exaggeration, cfg_weight=cfg, temperature=0.6)
        secs = wav.shape[-1] / m.sr
        if letters / 25 <= secs < (_LOCAL["limit"] - 5) / 25:
            break
    else:
        raise Unavailable("the voice model could not finish this line: split it in two or word it differently")
    narrators._write_wav(out, wav[0].cpu().numpy(), m.sr)
    return "chatterbox-local"


def _text_or_file(x):
    """A path to a script file, or the script text itself."""
    x = str(x)
    try:
        if len(x) < 512 and "\n" not in x and Path(x).is_file():
            return Path(x).read_text(encoding="utf-8")
    except OSError:
        pass
    return x


def script_lines(script, limit=280):
    """[{text, say}]: `text` for the captions, `say` for the voice. A lines.json from the voiceover skill, a text file or plain text."""
    raw = _text_or_file(script)
    if raw.lstrip().startswith("["):
        return [{**ln, "text": str(ln["text"]), "say": str(ln.get("say") or ln["text"])} if isinstance(ln, dict) else
                {"text": str(ln), "say": str(ln)} for ln in json.loads(raw)]
    return [{"text": p, "say": p} for row in raw.splitlines() for p in split_lines(row, limit)]


def say(script, voice, out, profile, lang="ar", routes=None, pause=0.3, only=None, take=1):
    """The voice reads a new script, one line at a time. The lines are kept in <out>_lines/, so `only` makes one line
    again (with another `take`) and leaves the rest as they are."""
    consent = get_consent(profile)
    voice = voice or profile_dir(profile) / "voice.wav"
    if routes is None and not Path(voice).exists():
        raise ValueError("no voice sample yet: record one short reading, then run voicelab.py own")
    online = may_go_online(consent)
    notes = load_notes(profile)
    # Free voices: every line of the script is its own breath, and short lines are read more reliably.
    lines = [{**ln, "say": respell(ln["say"], notes)} for ln in script_lines(script, 140 if routes is None else 280)]
    keep = Path(out).parent / (Path(out).stem + "_lines")
    parts = [keep / f"{i:03}.wav" for i in range(1, len(lines) + 1)]
    todo = sorted(set(only)) if only else list(range(1, len(lines) + 1))
    if only and (todo[0] < 1 or todo[-1] > len(lines)):
        raise ValueError(f"this script has {len(lines)} lines")
    missing = [i for i, p in enumerate(parts, 1) if i not in todo and not p.exists()]
    if missing:
        raise ValueError(f"make the whole narration first: line {missing[0]} has no voice yet")
    keep.mkdir(parents=True, exist_ok=True)
    if routes is None:
        letters = sum(len(re.sub(r"[\W_]", "", lines[i - 1]["text"])) for i in todo)
        print(f"{len(todo)} line(s), about {max(1, round(letters / 12 * 6 / 60))} minute(s) on a computer without a graphics card, "
              "plus the one-time download", file=sys.stderr, flush=True)
    _LOCAL["take"] = take
    try:
        route = _say_lines([lines[i - 1]["say"] for i in todo], [parts[i - 1] for i in todo], voice, lang,
                           routes if routes is not None else (say_local,) + ((say_dialect, say_space) if online else ()))
    except Unavailable as first:
        if routes is not None or only:
            raise
        if not online:
            raise Unavailable(f"{first}; {ASK_ONLINE}")
        try:
            route = say_kaggle([ln["say"] for ln in lines], voice, lang, out)
        except Unavailable as e:
            raise Unavailable(f"{first}; {e}")
    if route != "chatterbox-kaggle":  # Kaggle sends back one finished file
        meta = {"engine": route, "voice": "own", "draft_voice": False, **voiceover.join(parts, lines, out, pause, lang)}
        Path(str(Path(out).with_suffix("")) + ".timings.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    text, spoken = "\n".join(ln["text"] for ln in lines), "\n".join(ln["say"] for ln in lines)
    extra = {"commercial_ok": fish_commercial()} if route == "fish" else {}
    record(out, route=route, voice_sample=str(voice), consent={k: consent[k] for k in ("name", "relation", "date")},
           script=text, spoken_text=spoken, respelled=spoken != text, lines=len(lines), **ROUTES.get(route, {}), **extra)
    return {"out": str(out), "route": route, "lines": len(lines), "made": todo,
            "respelled_words": sum(1 for a, b in zip(text.split(), spoken.split()) if a != b)}


def _say_lines(says, files, voice, lang, routes):
    used, errors = None, []
    for line, f in zip(says, files):
        for fn in ([used] if used else []) + [r for r in routes if r is not used]:
            try:
                fn(line, voice, lang, f)
                used = fn
                break
            except Unavailable as e:
                errors.append(str(e))
        else:
            raise Unavailable("; ".join(dict.fromkeys(errors)))
    return {say_space: "chatterbox-space", say_local: "chatterbox-local", say_elevenlabs: "elevenlabs", say_fish: "fish",
            say_dialect: "lahgtna-space"}.get(used, getattr(used, "__name__", "custom"))


# ---------------------------------------------------------------- splice (patch one word or line)
def splice(base, at, patch, out, fade=0.03):
    a, b = (float(x) for x in at.split("-"))
    tmp = Path(tempfile.mkdtemp())
    ff("-i", base, "-t", f"{a}", "-ar", "48000", "-ac", "1", tmp / "a.wav")
    ff("-i", patch, "-af", f"afade=t=in:d={fade},areverse,afade=t=in:d={fade},areverse,loudnorm=I=-16", "-ar", "48000", "-ac", "1", tmp / "p.wav")
    ff("-ss", f"{b}", "-i", base, "-ar", "48000", "-ac", "1", tmp / "b.wav")
    (tmp / "l.txt").write_text("".join(f"file '{tmp / n}'\n" for n in ("a.wav", "p.wav", "b.wav")))
    ff("-f", "concat", "-safe", "0", "-i", tmp / "l.txt", out)
    return out


def status():
    out = {"ffmpeg": bool(shutil.which("ffmpeg"))}
    for mod, key in (("faster_whisper", "learn"), ("gradio_client", "spaces"), ("chatterbox", "chatterbox_local")):
        try:
            __import__(mod)
            out[key] = True
        except ImportError:
            out[key] = False
    out["store"] = str(STORE)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("consent"); c.add_argument("--profile", required=True); c.add_argument("--name", required=True)
    c.add_argument("--relation", required=True, choices=RELATIONS); c.add_argument("--note", default="")
    c.add_argument("--online", choices=["yes", "no"], default="no", help="yes only after the person agreed to a free online service")
    ow = sub.add_parser("own"); ow.add_argument("src"); ow.add_argument("--profile", required=True); ow.add_argument("--name", required=True)
    ow.add_argument("--confirmed-mine", action="store_true", help="the person said in the chat that this is their own voice and Claude may use it")
    cl = sub.add_parser("clean"); cl.add_argument("src"); cl.add_argument("--out", required=True)
    le = sub.add_parser("learn"); le.add_argument("src"); le.add_argument("--script", required=True); le.add_argument("--profile", required=True)
    le.add_argument("--lang", default="ar"); le.add_argument("--model", default="small"); le.add_argument("--words", help="reuse a words.json")
    cv = sub.add_parser("convert"); cv.add_argument("src"); cv.add_argument("--to", required=True); cv.add_argument("--out", required=True)
    cv.add_argument("--consent", help="profile whose consent covers the target voice")
    sy = sub.add_parser("say"); sy.add_argument("script"); sy.add_argument("--voice", help="default: the profile's own voice"); sy.add_argument("--out", required=True)
    sy.add_argument("--profile", required=True); sy.add_argument("--lang", default="ar")
    sy.add_argument("--route", choices=["free", "fish", "elevenlabs"], default="free",
                    help="fish: the user's Fish Audio clone (free model by default); elevenlabs: paid, only after the user said yes")
    sy.add_argument("--only", type=int, nargs="+", metavar="LINE", help="make only these lines again, keep the others")
    sy.add_argument("--take", type=int, default=1, help="another number gives another reading of the same line")
    no = sub.add_parser("note"); no.add_argument("--profile", required=True); no.add_argument("--add", nargs="*", default=[])
    no.add_argument("--remove", nargs="*", default=[]); no.add_argument("--list", action="store_true")
    rs = sub.add_parser("respell"); rs.add_argument("script"); rs.add_argument("--profile", required=True)
    sp = sub.add_parser("splice"); sp.add_argument("base"); sp.add_argument("--at", required=True); sp.add_argument("--with", dest="patch", required=True); sp.add_argument("--out", required=True)
    sub.add_parser("status")
    a = ap.parse_args(argv)
    try:
        if a.cmd == "consent":
            res = set_consent(a.profile, a.name, a.relation, a.note, a.online == "yes")
        elif a.cmd == "own":
            res = own(a.src, a.profile, a.name, a.confirmed_mine)
        elif a.cmd == "clean":
            clean(a.src, a.out)
            res = {"out": a.out, **json.loads(Path(str(a.out) + ".ai.json").read_text(encoding="utf-8"))["cleanup"]}
        elif a.cmd == "learn":
            words = json.loads(Path(a.words).read_text()) if a.words else None
            res = learn(a.src, a.script, a.profile, a.lang, a.model, _words=words)
        elif a.cmd == "convert":
            res = convert(a.src, a.to, a.out, a.consent)
        elif a.cmd == "say":
            res = say(a.script, a.voice, a.out, a.profile, a.lang,
                      routes={"elevenlabs": (say_elevenlabs,), "fish": (say_fish,)}.get(a.route), only=a.only, take=a.take)
        elif a.cmd == "note":
            res = load_notes(a.profile) if a.list else edit_notes(a.profile, a.add, a.remove)
        elif a.cmd == "respell":
            text = _text_or_file(a.script)
            res = {"spoken": respell(text, load_notes(a.profile))}
        elif a.cmd == "splice":
            res = {"out": str(splice(a.base, a.at, a.patch, a.out))}
        else:
            res = status()
    except (Unavailable, NoConsent, ValueError) as e:
        print(json.dumps({"error": str(e), "kind": type(e).__name__}, ensure_ascii=False))
        return 2
    print(json.dumps(res, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
