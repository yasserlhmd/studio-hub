#!/usr/bin/env python3
"""Content Studio narrators and voice cleanup: one small free engine for both, on any machine.

  narrators.py list                                       the narrators, in plain words
  narrators.py preview --out previews/ [--text "..."]     one short MP3 per narrator, to listen and pick
  narrators.py denoise noisy.wav --out clean.wav          remove background noise and music, keep the voice

Engine: sherpa-onnx (pip install sherpa-onnx, Apache-2.0), on the processor only, no account, no key.
Models download once from its GitHub releases, so this also works in a cloud chat that can't reach Hugging Face:
  Supertonic 3 (129 MB): the narrators, Arabic, English and 29 more languages. Licence OpenRAIL-M: business use
  is allowed; the post must say the voice is machine-made; no impersonation, no medical advice.
  DPDFNet (11 MB, Apache-2.0): noise and music removal.
The Arabic is neutral, with no Gulf accent, and is read right only with its short vowels written:
see ../references/arabic-lines.md. For a real local accent use a person's reading (voice lab).
"""
import argparse
import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys
import tarfile
import tempfile
import urllib.request
import wave
from pathlib import Path

CACHE = Path(os.environ.get("CS_MODELS", Path.home() / ".cache" / "content-studio" / "models"))
BASE = "https://github.com/k2-fsa/sherpa-onnx/releases/download/"
TTS = "sherpa-onnx-supertonic-3-tts-int8-2026-05-11"
MODELS = {
    "tts": (BASE + f"tts-models/{TTS}.tar.bz2", "82fa96f91c4ef8abaae3a14a3f4153facf88bed821d1f7331cec2700f432c427"),
    "denoise": (BASE + "speech-enhancement-models/dpdfnet2_48khz_hr.onnx", "0b399f8a58dc4d70d8cd97541f5c39869406145193b957d00a03b66070944928"),
}
DEFAULT = "man"
NARRATORS = {  # id: (speaker number, plain description)
    "man": (9, "man, clear"),
    "man-deep": (6, "man, deeper"),
    "woman": (4, "woman, warm"),
    "woman-quick": (3, "woman, quicker"),
}
LICENCE = "Supertonic 3, OpenRAIL-M: business use allowed, say the voice is AI"
SAMPLE = {"ar": "حَيّاكُم! اليوم عِنْدَنا شَي جِدِيد. تَعالَوا جَرِّبُوه، وگُولُوا لَنا رايْكُم.",
          "en": "Welcome! We have something new today. Come and try it, and tell us what you think."}
# Letters the model reads as another sound. Measured with an Arabic phoneme model on all four voices (Dec 2026):
# a Latin č, g, v or p inside the Arabic word is said right.
# The caption keeps the script's spelling; only the voice sees these.
SPOKEN = {"چ": "č", "گ": "g", "ڤ": "v", "پ": "p", "ژ": "ج"}
MARKS = "\u064b-\u0652\u0670"
SUN = re.compile(rf"((?:^|[^\u0621-\u064a{MARKS}])(?:[وفبك][{MARKS}]?)?[اٱ][{MARKS}]?ل)([تثدذرزسشصضطظن])[{MARKS}]+")
LONG = re.compile(r"[\u0628-\u064a][يو][\u0628-\u0647]")  # بيت، يوم: long e or o, written with no mark on purpose
MARK = re.compile(rf"[{MARKS}]")
ARABIC = re.compile(r"[\u0600-\u06ff]")
_ENGINE = {}


class Unavailable(RuntimeError):
    """The engine or its model can't be loaded here: use the next voice in the chain."""


def _sherpa():
    try:
        if not importlib.util.find_spec("numpy"):
            raise ImportError
        import sherpa_onnx
    except ImportError:
        raise Unavailable("sherpa-onnx is not installed (pip install sherpa-onnx numpy)")
    if not hasattr(sherpa_onnx, "OfflineTtsSupertonicModelConfig"):
        raise Unavailable("sherpa-onnx is too old (pip install -U sherpa-onnx)")
    return sherpa_onnx


def _download(url, sha, dst):
    """Whole file or nothing: checked against its fingerprint before it gets its final name."""
    dst.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=dst.parent, suffix=".part")
    h = hashlib.sha256()
    try:
        with os.fdopen(fd, "wb") as f, urllib.request.urlopen(url, timeout=120) as r:
            for block in iter(lambda: r.read(1 << 20), b""):
                h.update(block)
                f.write(block)
        if h.hexdigest() != sha:
            raise Unavailable(f"download of {url.rsplit('/', 1)[-1]} is damaged or changed")
        os.replace(tmp, dst)
    except OSError as e:
        raise Unavailable(f"download failed: {str(e)[:100]}")
    finally:
        Path(tmp).unlink(missing_ok=True)
    return dst


def ensure(kind):
    """Path of a model, downloaded once."""
    url, sha = MODELS[kind]
    if kind == "denoise":
        p = CACHE / url.rsplit("/", 1)[-1]
        return p if p.exists() else _download(url, sha, p)
    folder = CACHE / TTS
    if (folder / "voice.bin").exists():
        return folder
    pack = _download(url, sha, CACHE / (TTS + ".tar.bz2"))
    with tempfile.TemporaryDirectory(dir=CACHE) as t, tarfile.open(pack, "r:bz2") as tf:
        stage = Path(t) / "m"
        stage.mkdir()
        for m in tf.getmembers():  # plain files by name only, so nothing can land outside the folder
            if m.isfile():
                (stage / Path(m.name).name).write_bytes(tf.extractfile(m).read())
        if not folder.exists():
            stage.rename(folder)
    pack.unlink(missing_ok=True)
    return folder


def installed(kind="tts"):
    return (CACHE / TTS / "voice.bin").exists() if kind == "tts" else (CACHE / MODELS["denoise"][0].rsplit("/", 1)[-1]).exists()


def language(text):
    return "ar" if ARABIC.search(text) else "en"


def spoken(text):
    """What the voice reads: same words, spelled the way it says them best."""
    text = SUN.sub(r"\1\2", text)  # السَّاعة: the voice doubles a sun letter by itself, and marks on it undo that
    return "".join(SPOKEN.get(c, c) for c in text)


def check_text(text):
    """What would make the voice guess, in plain words. Empty when the line is ready to be read."""
    if not ARABIC.search(text):
        return []
    out = []
    words = [w for w in re.findall(rf"[\u0621-\u064a{MARKS}\u0671-\u06d3]+", text) if len(MARK.sub("", w)) > 2 and not LONG.search(w)]
    bare = [w for w in words if not MARK.search(w)]
    if len(bare) * 4 > len(words):  # a few familiar words may go without, a plain line may not
        out.append("add the short vowels (tashkeel) as the words are said, for example on: " + "، ".join(bare[:6]))
    if re.search(r"[0-9\u0660-\u0669]", text):
        out.append("write numbers as words")
    if re.search(r"[A-Za-z]", text):
        out.append("write Latin words in Arabic letters, the way they are said")
    return out


def _write_wav(path, samples, rate):
    import numpy as np
    x = (np.clip(np.asarray(samples, dtype="float32"), -1, 1) * 32767).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(int(rate))
        w.writeframes(x.tobytes())


def synth(text, narrator, out_wav, speed=1.0, lang=None):
    """One line in a narrator's voice, as a WAV file."""
    if narrator not in NARRATORS:
        raise ValueError(f"unknown narrator '{narrator}': choose {', '.join(NARRATORS)}")
    so = _sherpa()
    if "tts" not in _ENGINE:  # load once per run, not once per line
        d = ensure("tts")
        m = so.OfflineTtsSupertonicModelConfig(
            duration_predictor=str(d / "duration_predictor.int8.onnx"), text_encoder=str(d / "text_encoder.int8.onnx"),
            vector_estimator=str(d / "vector_estimator.int8.onnx"), vocoder=str(d / "vocoder.int8.onnx"),
            tts_json=str(d / "tts.json"), unicode_indexer=str(d / "unicode_indexer.bin"), voice_style=str(d / "voice.bin"))
        _ENGINE["tts"] = so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(num_threads=min(4, os.cpu_count() or 2), supertonic=m)))
    g = so.GenerationConfig()
    g.sid, g.num_steps, g.speed = NARRATORS[narrator][0], 8, float(speed)
    g.extra["lang"] = lang or language(text)
    a = _ENGINE["tts"].generate(spoken(text), g)
    if not len(a.samples):
        raise Unavailable("the narrator returned no sound for this line")
    _write_wav(out_wav, a.samples, a.sample_rate)
    return out_wav


def _read(path, rate=48000):
    import numpy as np
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vn", "-ac", "1", "-ar", str(rate), "-f", "f32le", "-"], capture_output=True)
    if r.returncode:
        raise RuntimeError(r.stderr.decode(errors="replace").strip()[-300:])
    return np.frombuffer(r.stdout, dtype="<f4").copy()


def background(samples, rate=48000):
    """How far the voice stands above what is heard in the pauses, in dB. Under about 25 is audible noise or music."""
    import numpy as np
    n = int(rate * 0.02)
    k = len(samples) // n
    if k < 10:
        return None
    e = np.sqrt((samples[: k * n].reshape(k, n) ** 2).mean(1)) + 1e-6
    return round(float(20 * np.log10(np.percentile(e, 90) / np.percentile(e, 5))), 1)


LOUD = 14  # below this, removing the background can take a word with it
CLEAN_ENOUGH = 45  # a quiet room recorded close: nothing to remove, so nothing is touched


def denoise(src, out, limit_db=24.0):
    """Background noise and music down by up to limit_db. The limit keeps a little room tone, so it doesn't sound cut out."""
    x = _read(src)
    before = background(x)
    if before is not None and before >= CLEAN_ENOUGH:
        _write_wav(out, x, 48000)
        return {"changed": False, "voice_over_background_db": [before, before]}
    so = _sherpa()
    if "denoise" not in _ENGINE:
        m = so.OfflineSpeechDenoiserDpdfNetModelConfig(model=str(ensure("denoise")), attenuation_limit_db=float(limit_db))
        _ENGINE["denoise"] = so.OfflineSpeechDenoiser(so.OfflineSpeechDenoiserConfig(
            model=so.OfflineSpeechDenoiserModelConfig(dpdfnet=m, num_threads=min(4, os.cpu_count() or 2))))
    import numpy as np
    parts, step = [], 48000 * 60  # a minute at a time: long episodes stay light on memory
    for i in range(0, len(x), step):
        a = _ENGINE["denoise"].run(x[i:i + step], 48000)
        y = np.asarray(a.samples, dtype="float32")[: len(x[i:i + step])]
        parts.append(np.pad(y, (0, len(x[i:i + step]) - len(y))))
    y = np.concatenate(parts) if parts else x
    _write_wav(out, y, 48000)
    res = {"changed": True, "voice_over_background_db": [before, background(y)]}
    if before is not None and before < LOUD:
        res["advice"] = "the background was loud: listen for lost words, and caption from the original recording"
    return res


def preview(out_dir, text=None):
    """One MP3 per narrator, levelled the same, so the only difference is the voice."""
    todo = check_text(text or "")
    if todo:
        raise ValueError("the samples would sound worse than the voices are. In the text: " + "; ".join(todo))
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    made = []
    for n, (_, about) in NARRATORS.items():
        raw, mp3 = out / f"{n}.wav", out / f"{n}.mp3"
        synth(text or SAMPLE["ar"], n, raw)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(raw), "-af", "loudnorm=I=-16:TP=-1.5:LRA=9", "-ar", "44100", "-b:a", "96k", str(mp3)], check=True)
        raw.unlink()
        made.append({"narrator": n, "about": about, "file": str(mp3)})
    return made


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list")
    p = sub.add_parser("preview"); p.add_argument("--out", required=True); p.add_argument("--text")
    d = sub.add_parser("denoise"); d.add_argument("src"); d.add_argument("--out", required=True); d.add_argument("--limit", type=float, default=24.0)
    a = ap.parse_args(argv)
    try:
        if a.cmd == "list":
            res = [{"narrator": n, "about": t, "default": n == DEFAULT} for n, (_, t) in NARRATORS.items()]
        elif a.cmd == "preview":
            res = preview(a.out, a.text)
        else:
            res = {"out": a.out, **denoise(a.src, a.out, a.limit)}
    except (Unavailable, ValueError) as e:
        print(json.dumps({"error": str(e), "kind": type(e).__name__}, ensure_ascii=False))
        return 2
    print(json.dumps(res, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
