#!/usr/bin/env python3
"""Content Studio voiceover: free offline narration for faceless and animated videos.

  voices                                   the narrators to choose from, then the older voices
  say  --lines lines.json|--text "..." --out vo.wav [--voice man|man-deep|woman|woman-quick] [--speed 1.0] [--gap 0.35] [--as-is]
       lines.json: ["line 1", "line 2", ...] or [{"text": "...", "say": "...", "pause": 0.5}]
       `text` is what the captions show. `say` is what the voice reads: for Arabic, the same words with their
       short vowels (references/arabic-lines.md). Arabic without them is refused; --as-is makes a rough draft.
       Writes vo.wav (loudness -16 LUFS) and vo.timings.json (start/end per line, plus words.json
       for captions with evenly spread word timings inside each line).
  slides --frames f1.png f2.png ... --timings vo.timings.json --audio vo.wav --out reel.mp4 [--music bed.mp3]
       One frame per line, each shown for its line's duration, narration on top, optional music ducked.
  mux  --video in.mp4 --audio vo.wav --out out.mp4 [--music bed.mp3]   (narration over an existing video)

Voices, best first: a narrator from narrators.py (sherpa-onnx, business use allowed); then Piper (piper-tts,
GPL-3.0 since v1.3, installed separately), whose voices do not clearly allow commercial use (see each MODEL_CARD);
then espeak-ng (GPL-3.0, robotic, drafts only). Every synthetic voice gets vo.wav.ai.json for the AI label.
"""
import argparse
import json
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
import wave
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import narrators  # noqa: E402

VOICES_DIR = Path.home() / ".cache" / "content-studio" / "voices"
HF = "https://huggingface.co/rhasspy/piper-voices/resolve/main/{lang}/{loc}/{name}/{q}/{voice}.onnx"
KNOWN = {
    "ar_JO-kareem-medium": "Arabic (Jordan), male",
    "ar_JO-kareem-low": "Arabic (Jordan), male, smaller",
    "en_US-lessac-medium": "English (US), neutral",
    "en_US-ryan-medium": "English (US), male",
    "en_GB-alba-medium": "English (UK), female",
}


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"{cmd[0]} failed: {r.stderr[-600:]}")
    return r.stdout


def voice_files(voice):
    return VOICES_DIR / f"{voice}.onnx", VOICES_DIR / f"{voice}.onnx.json"


def ensure_voice(voice):
    onnx, cfg = voice_files(voice)
    if onnx.exists() and cfg.exists():
        return onnx
    loc, name, q = voice.split("-", 2)
    url = HF.format(lang=loc.split("_")[0], loc=loc, name=name, q=q, voice=voice)
    VOICES_DIR.mkdir(parents=True, exist_ok=True)
    try:
        for u, dst in ((url, onnx), (url + ".json", cfg)):
            with urllib.request.urlopen(u, timeout=120) as r:
                dst.write_bytes(r.read())
    except Exception as first:  # Hugging Face unreachable: same voice from the sherpa-onnx GitHub mirror
        try:
            mirror_voice(voice, onnx, cfg)
        except Exception as second:
            raise RuntimeError(f"voice download failed: {str(first)[:80]}; mirror: {str(second)[:80]}")
    return onnx


MIRROR = "https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/vits-piper-{voice}.tar.bz2"


def mirror_voice(voice, onnx, cfg):
    """Fetch a Piper voice from the sherpa-onnx GitHub release (same model files, mirrored)."""
    import io
    import tarfile
    with urllib.request.urlopen(MIRROR.format(voice=voice), timeout=300) as r:
        data = r.read()
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:bz2") as tf:
        for m in tf.getmembers():
            base = m.name.rsplit("/", 1)[-1]
            if base in (onnx.name, cfg.name) and m.isfile():
                f = tf.extractfile(m)
                (onnx if base == onnx.name else cfg).write_bytes(f.read())
    if not (onnx.exists() and cfg.exists()):
        raise RuntimeError("voice files not found in the mirror archive")


_VOICES = {}


def _piper_module():
    """piper-tts 1.9+ is imported as piper_tts; older releases as piper."""
    try:
        import piper_tts as mod
        if hasattr(mod, "PiperVoice"):
            return mod
    except ImportError:
        pass
    import piper as mod
    return mod


def synth_piper(text, voice, out_wav, speed=1.0):
    onnx = ensure_voice(voice)
    try:
        mod = _piper_module()
        PiperVoice = mod.PiperVoice
        SynthesisConfig = getattr(mod, "SynthesisConfig", None)
        cfg = SynthesisConfig(length_scale=1.0 / speed) if SynthesisConfig else None
        v = _VOICES.get(str(onnx))
        if v is None:  # load once per run, not once per line
            v = _VOICES[str(onnx)] = PiperVoice.load(str(onnx))
        with wave.open(str(out_wav), "wb") as wf:
            if hasattr(v, "synthesize_wav"):
                v.synthesize_wav(text, wf, syn_config=cfg) if cfg else v.synthesize_wav(text, wf)
            else:
                v.synthesize(text, wf, length_scale=1.0 / speed)
    except ImportError:
        exe = shutil.which("piper")
        if not exe:
            raise RuntimeError("piper is not installed (pip install piper-tts)")
        subprocess.run([exe, "-m", str(onnx), "-f", str(out_wav), "--length_scale", str(1.0 / speed)], input=text, text=True, check=True, capture_output=True)


def synth_espeak(text, voice, out_wav, speed=1.0):
    exe = shutil.which("espeak-ng") or shutil.which("espeak")
    if not exe:
        raise RuntimeError("No voice engine: install sherpa-onnx (pip), piper-tts (pip) or espeak-ng")
    lang = "ar" if voice.startswith("ar") else "en"
    run([exe, "-v", lang, "-s", str(int(150 * speed)), text, "-w", str(out_wav)])


def duration(path):
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)]).strip())


FALLBACK = {"ar": "ar_JO-kareem-medium", "en": "en_US-lessac-medium"}
RECORDS = {  # what goes in vo.wav.ai.json: QA asks for the AI label, and keeps unclear licences out of selling posts
    "narrator": {"model": "Supertonic 3", "licence": narrators.LICENCE, "commercial_ok": True},
    "piper": {"model": "Piper voice", "licence": "varies by voice, business use not clearly allowed: see its MODEL_CARD", "commercial_ok": False},
    "espeak": {"model": "espeak-ng", "licence": "GPL-3.0, draft voice, never for posting", "commercial_ok": False},
}


def speak_lines(texts, voice, lang, files, speed=1.0, engine="auto"):
    """The whole narration in one voice: when a voice fails on any line, all lines are made again with the next one.
    Returns (engine, voice) actually used."""
    chosen = voice if voice in narrators.NARRATORS else None
    piper = FALLBACK.get(lang, FALLBACK["en"]) if chosen else voice
    chain = {"auto": (["narrator"] if chosen else []) + ["piper", "espeak"]}.get(engine, [engine])
    names = {"narrator": chosen or narrators.DEFAULT, "piper": piper, "espeak": piper}
    make = {"narrator": narrators.synth, "piper": synth_piper, "espeak": synth_espeak}
    for i, e in enumerate(chain):
        try:
            for text, f in zip(texts, files):
                make[e](text, names[e], f, speed)
            return e, names[e]
        except Exception as err:
            if i == len(chain) - 1:
                raise
            print(f"note: {e} voice unavailable ({str(err)[:120]}); trying {chain[i + 1]}", file=sys.stderr)


def not_ready(lines):
    """Lines a voice would misread, with what to change in each one's `say`."""
    out = []
    for i, ln in enumerate(lines):
        todo = narrators.check_text(said(ln))
        if todo:
            out.append({"line": i + 1, "say": said(ln), "fix": todo})
    return out


def said(ln):
    return str((ln.get("say") or ln["text"]) if isinstance(ln, dict) else ln)


def say(lines, voice=narrators.DEFAULT, out="vo.wav", speed=1.0, gap=0.35, engine="auto"):
    out = Path(out)
    texts = [str(ln["text"] if isinstance(ln, dict) else ln) for ln in lines]
    lang = narrators.language(" ".join(texts)) if voice in narrators.NARRATORS else voice[:2]
    tmp = out.parent / (out.stem + "_parts")
    tmp.mkdir(parents=True, exist_ok=True)
    raws = [tmp / f"{i:03}.wav" for i in range(len(texts))]
    used, used_voice = speak_lines([said(ln) for ln in lines], voice, lang, raws, speed, engine)
    meta = {"engine": used, "voice": used_voice, **join(raws, lines, out, gap, lang), "draft_voice": used == "espeak"}
    Path(str(out) + ".ai.json").write_text(json.dumps({"ai_generated": True, "made": time.strftime("%Y-%m-%dT%H:%M:%S"), "file": out.name,
                                                       "route": used, "voice": used_voice, **RECORDS[used]}, ensure_ascii=False, indent=1), encoding="utf-8")
    Path(str(out.with_suffix("")) + ".timings.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1))
    shutil.rmtree(tmp, ignore_errors=True)
    return meta


def join(raws, lines, out, gap=0.35, lang="ar"):
    """One audio file from one recording per line, with the start and end of every line and word. The voice lab uses it too."""
    out = Path(out)
    tmp = Path(tempfile.mkdtemp())
    parts, timings, words, t = [], [], [], 0.0
    for i, (ln, raw) in enumerate(zip(lines, raws)):
        text = str(ln["text"] if isinstance(ln, dict) else ln)
        pause = float(ln.get("pause", gap)) if isinstance(ln, dict) else gap
        norm = tmp / f"{i:03}n.wav"
        run(["ffmpeg", "-y", "-v", "error", "-i", str(raw), "-af", f"silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,apad=pad_dur={pause}",
             "-ar", "48000", "-ac", "1", str(norm)])
        d = duration(norm)
        speech = max(0.1, d - pause)
        timings.append({"n": i + 1, "text": text, "start": round(t, 3), "end": round(t + speech, 3), "slot_end": round(t + d, 3)})
        ws = text.split()
        for j, w in enumerate(ws):
            words.append({"start": round(t + speech * j / len(ws), 3), "end": round(t + speech * (j + 1) / len(ws) - 0.02, 3), "word": w, "p": 1.0})
        parts.append(norm)
        t += d
    lst = tmp / "list.txt"
    lst.write_text("".join(f"file '{p.resolve()}'\n" for p in parts))
    cat = tmp / "cat.wav"
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(cat)])
    run(["ffmpeg", "-y", "-v", "error", "-i", str(cat), "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "48000", str(out)])
    Path(str(out.with_suffix("")) + ".words.json").write_text(json.dumps({"language": lang, "segments": [{"start": 0, "end": t, "text": "", "words": words}]}, ensure_ascii=False, indent=1))
    shutil.rmtree(tmp, ignore_errors=True)
    return {"duration": round(t, 3), "lines": timings}


def audio_mix_args(music, voice_input_index, music_input_index):
    if not music:
        return ["-map", f"{voice_input_index}:a"]
    fc = (f"[{music_input_index}:a]volume=0.35,aloop=loop=-1:size=2e9[m];"
          f"[m][{voice_input_index}:a]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=300[duck];"
          f"[duck][{voice_input_index}:a]amix=inputs=2:duration=shortest:normalize=0,loudnorm=I=-14:TP=-1.5[a]")
    return ["-filter_complex", fc, "-map", "[a]"]


def slides(frames, timings, audio, out, music=None, fps=30):
    meta = json.loads(Path(timings).read_text())
    lines = meta["lines"]
    if len(frames) != len(lines):
        print(f"note: {len(frames)} frames for {len(lines)} lines; extra lines reuse the last frame", file=sys.stderr)
    lst = Path(out).with_suffix(".frames.txt")
    rows = []
    for i, ln in enumerate(lines):
        f = frames[min(i, len(frames) - 1)]
        rows.append(f"file '{Path(f).resolve()}'\nduration {ln['slot_end'] - ln['start']:.3f}\n")
    rows.append(f"file '{Path(frames[min(len(lines), len(frames)) - 1]).resolve()}'\n")
    lst.write_text("".join(rows))
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-i", str(audio)]
    if music:
        cmd += ["-i", str(music)]
    cmd += ["-map", "0:v"] + audio_mix_args(music, 1, 2)[0:] + [
        "-vf", f"fps={fps},scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2,format=yuv420p",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", str(out)]
    run(cmd)
    lst.unlink(missing_ok=True)
    return out


def mux(video, audio, out, music=None):
    cmd = ["ffmpeg", "-y", "-v", "error", "-i", str(video), "-i", str(audio)]
    if music:
        cmd += ["-i", str(music)]
    cmd += ["-map", "0:v"] + audio_mix_args(music, 1, 2) + ["-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", str(out)]
    run(cmd)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("voices")
    s = sub.add_parser("say"); g = s.add_mutually_exclusive_group(required=True); g.add_argument("--lines"); g.add_argument("--text")
    s.add_argument("--voice", default=narrators.DEFAULT); s.add_argument("--out", required=True); s.add_argument("--speed", type=float, default=1.0)
    s.add_argument("--gap", type=float, default=0.35); s.add_argument("--engine", default="auto", choices=["auto", "narrator", "piper", "espeak"])
    s.add_argument("--as-is", action="store_true", help="read Arabic without its short vowels: a rough draft, never for posting")
    sl = sub.add_parser("slides"); sl.add_argument("--frames", nargs="+", required=True); sl.add_argument("--timings", required=True); sl.add_argument("--audio", required=True)
    sl.add_argument("--out", required=True); sl.add_argument("--music")
    m = sub.add_parser("mux"); m.add_argument("--video", required=True); m.add_argument("--audio", required=True); m.add_argument("--out", required=True); m.add_argument("--music")
    x = ap.parse_args()
    if x.cmd == "voices":
        for n, (_, about) in narrators.NARRATORS.items():
            print(f"{n:24} {about + (' (default)' if n == narrators.DEFAULT else ''):32} {'installed' if narrators.installed() else 'downloads on first use'}")
        for v, d in KNOWN.items():
            print(f"{v:24} {d:32} {'installed' if voice_files(v)[0].exists() else 'downloads on first use'}")
    elif x.cmd == "say":
        lines = json.loads(Path(x.lines).read_text(encoding="utf-8")) if x.lines else [l for l in x.text.split("\n") if l.strip()]
        todo = [] if x.as_is else not_ready(lines)
        if todo:
            print(json.dumps({"error": "these lines would be misread: write each one's `say` first (references/arabic-lines.md)", "lines": todo}, ensure_ascii=False, indent=1))
            return 2
        meta = say(lines, x.voice, x.out, x.speed, x.gap, x.engine)
        print(json.dumps({k: meta[k] for k in ("engine", "voice", "duration", "draft_voice")}))
    elif x.cmd == "slides":
        print(slides(x.frames, x.timings, x.audio, x.out, x.music))
    elif x.cmd == "mux":
        print(mux(x.video, x.audio, x.out, x.music))


if __name__ == "__main__":
    sys.exit(main())
