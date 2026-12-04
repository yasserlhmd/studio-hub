#!/usr/bin/env python3
"""Content Studio clipper: long video (podcast, talk, interview) to vertical short clips.

  plan VIDEO --lang ar|en|auto [--model small] --out work/
       Transcribes once and writes work/transcript.json (word timings) and work/transcript.txt
       (one numbered line per segment with times) for Claude to read and pick moments.
  cut VIDEO --clips clips.json --words work/transcript.json --out out/ [--mode auto|face|center|fit]
       [--style karaoke|bold|clean|none] [brand caption options]
       clips.json: [{"id","start","end","title","hook"}]  (seconds). Each clip is snapped to word
       boundaries, cut, reframed to 9:16, captioned, loudness-normalised, with a cover frame.
  sheet out/ : contact sheet of all clip covers (out/clips-sheet.jpg)

Free: ffmpeg, faster-whisper (MIT), OpenCV (Apache-2.0) face detection that ships with OpenCV.
"""
import argparse
import json
import statistics
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "captions" / "scripts"))
import captions as cap  # noqa: E402

OUT_W, OUT_H = 1080, 1920


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(" ".join(map(str, cmd[:6])) + " ... failed: " + r.stderr[-600:])
    return r.stdout


def probe(video):
    out = json.loads(run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height:format=duration", "-of", "json", str(video)]))
    v = next((s for s in out["streams"] if s.get("codec_type") == "video"), {})
    has_audio = any(s.get("codec_type") == "audio" for s in out["streams"])
    return int(v.get("width", 0)), int(v.get("height", 0)), float(out["format"].get("duration", 0)), has_audio


# ---------------- plan ----------------
def transcript_text(data):
    lines = []
    for i, s in enumerate(data["segments"], 1):
        lines.append(f"[{i}] {fmt(s['start'])}-{fmt(s['end'])}  {s['text']}")
    return "\n".join(lines)


def fmt(t):
    m, s = divmod(t, 60)
    return f"{int(m):02}:{s:05.2f}"


# ---------------- snapping ----------------
def snap(start, end, words, min_len=8.0, max_len=90.0):
    """Move start to the first word that starts at or after (start - 0.3) and end to the end of the
    last word that ends at or before (end + 0.5). Keeps a small lead-in and tail."""
    ws = [w for w in words if w["start"] >= start - 0.3 and w["start"] < end and w["end"] <= end + 0.5]
    # never open on the tail of the previous sentence, or close on the head of the next one
    while len(ws) > 3 and ws[0]["word"].strip()[-1:] in ".?!؟" and ws[0]["start"] < start + 0.4:
        ws = ws[1:]
    while len(ws) > 3 and ws[-2]["word"].strip()[-1:] in ".?!؟" and ws[-1]["start"] > end - 0.4:
        ws = ws[:-1]
    if not ws:
        return max(0, start), end, []
    s = max(0, ws[0]["start"] - 0.15)
    e = ws[-1]["end"] + 0.25
    if e - s > max_len:
        ws = [w for w in ws if w["end"] <= s + max_len]
        e = ws[-1]["end"] + 0.25
    if e - s < min_len:
        print(f"note: clip {s:.1f}-{e:.1f} is under {min_len}s", file=sys.stderr)
    return round(s, 3), round(e, 3), ws


def shift_words(ws, offset):
    return {"segments": [{"start": 0, "end": 0, "text": "", "words": [{**w, "start": round(w["start"] - offset, 3), "end": round(w["end"] - offset, 3)} for w in ws]}]}


# ---------------- reframing ----------------
CASCADE_URL = "https://raw.githubusercontent.com/opencv/opencv/4.x/data/haarcascades/haarcascade_frontalface_default.xml"


def cascade_path():
    """OpenCV 4 ships the face cascade; OpenCV 5 does not. Download it once (BSD/Apache, OpenCV)."""
    import cv2
    local = Path(getattr(getattr(cv2, "data", None), "haarcascades", "") or "") / "haarcascade_frontalface_default.xml"
    if local.is_file():
        return str(local)
    cache = Path.home() / ".cache" / "content-studio" / "models" / "haarcascade_frontalface_default.xml"
    if not cache.exists():
        import urllib.request
        cache.parent.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(CASCADE_URL, timeout=60) as r:
            cache.write_bytes(r.read())
    return str(cache)


YUNET_URL = ("https://media.githubusercontent.com/media/opencv/opencv_zoo/main/models/face_detection_yunet/"
             "face_detection_yunet_2023mar.onnx")


def _cached(url, name):
    cache = Path.home() / ".cache" / "content-studio" / "models" / name
    if not cache.exists():
        import urllib.request
        cache.parent.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(url, timeout=60) as r:
            cache.write_bytes(r.read())
    return str(cache)


def face_detector():
    """A face finder that works on OpenCV 4 and 5: YuNet (MIT, OpenCV Zoo) first, the Haar cascade as a fallback.

    Returns detect(gray_or_bgr_image) -> list of (x, y, w, h).
    """
    import cv2
    if hasattr(cv2, "FaceDetectorYN"):
        try:
            det = cv2.FaceDetectorYN.create(_cached(YUNET_URL, "face_detection_yunet_2023mar.onnx"), "", (320, 320), 0.7)

            def yunet(img):
                if img.ndim == 2:
                    img = cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)
                det.setInputSize((img.shape[1], img.shape[0]))
                _, faces = det.detect(img)
                return [tuple(int(v) for v in f[:4]) for f in (faces if faces is not None else [])]
            return yunet
        except Exception as e:  # model download blocked: try the cascade
            print(f"note: YuNet face model unavailable ({e}); trying the cascade", file=sys.stderr)
    if hasattr(cv2, "CascadeClassifier"):
        casc = cv2.CascadeClassifier(cascade_path())
        if not casc.empty():
            def haar(img):
                if img.ndim == 3:
                    img = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
                return [tuple(f) for f in casc.detectMultiScale(img, 1.1, 5, minSize=(40, 40))]
            return haar
    raise RuntimeError("no face detector in this OpenCV build")


def face_center(video, start, end, w, h, samples=12):
    """Median horizontal centre of the largest face across sampled frames, or None."""
    try:
        import cv2
        detect = face_detector()
    except Exception as e:
        hint = (" (the desktop OpenCV build is installed: pip uninstall -y opencv-python && pip install opencv-python-headless)"
                if "libGL" in str(e) else "")
        print(f"note: face detection unavailable ({e}){hint}; using a blurred-fill frame", file=sys.stderr)
        return None
    cap_ = cv2.VideoCapture(str(video))
    xs = []
    for i in range(samples):
        t = start + (end - start) * (i + 0.5) / samples
        cap_.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
        ok, frame = cap_.read()
        if not ok:
            continue
        small = cv2.resize(frame, (640, int(640 * frame.shape[0] / frame.shape[1])))
        try:
            faces = detect(small)
        except Exception:
            faces = []
        if len(faces):
            x, y, fw, fh = max(faces, key=lambda f: f[2] * f[3])
            xs.append((x + fw / 2) / small.shape[1] * w)
    cap_.release()
    if len(xs) < max(2, samples // 4):
        return None
    return statistics.median(xs)


def reframe_filter(mode, w, h, cx=None):
    """ffmpeg filter that turns the source into 1080x1920."""
    if w and h and h >= w:  # already vertical
        return f"scale={OUT_W}:{OUT_H}:force_original_aspect_ratio=increase,crop={OUT_W}:{OUT_H}"
    if mode == "fit":
        return (f"split[a][b];[a]scale={OUT_W}:{OUT_H}:force_original_aspect_ratio=increase,crop={OUT_W}:{OUT_H},boxblur=20:2,eq=brightness=-0.08[bg];"
                f"[b]scale={OUT_W}:-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2")
    crop_w = int(h * 9 / 16) // 2 * 2
    if cx is None:
        cx = w / 2
    x = int(min(max(cx - crop_w / 2, 0), w - crop_w))
    return f"crop={crop_w}:{h}:{x}:0,scale={OUT_W}:{OUT_H}"


def cut_clip(video, clip, words, out_dir, mode="auto", style="karaoke", brand=None):
    brand = brand or {}
    w, h, dur, has_audio = probe(video)
    s, e, ws = snap(float(clip["start"]), float(clip["end"]), words)
    cid = str(clip.get("id") or f"clip-{int(s)}")
    cx, used = None, mode
    if mode in ("auto", "face") and w > h:
        cx = face_center(video, s, e, w, h)
        used = "face" if cx is not None else ("center" if mode == "face" else "fit")
    elif mode == "auto":
        used = "center"
    vf = reframe_filter(used, w, h, cx)
    raw = out_dir / f"{cid}.raw.mp4"
    cmd = ["ffmpeg", "-y", "-v", "error", "-ss", f"{s}", "-to", f"{e}", "-i", str(video)]
    if used == "fit" and w > h:
        cmd += ["-filter_complex", f"[0:v]{vf}[v]", "-map", "[v]"] + (["-map", "0:a"] if has_audio else [])
    else:
        cmd += ["-vf", vf]
    cmd += ["-r", "30", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p"]
    if has_audio:
        cmd += ["-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "160k", "-ar", "48000"]
    cmd += ["-movflags", "+faststart", str(raw)]
    run(cmd)
    final = out_dir / f"{cid}.mp4"
    if style != "none" and ws:
        fd, fam = cap.prepare_font(brand.get("font", "Readex Pro"))
        ass = out_dir / f"{cid}.ass"
        sw = shift_words(ws, s)
        ass.write_text(cap.to_ass(sw, OUT_W, OUT_H, style, fam, brand.get("text_color", "#FFFFFF"), brand.get("accent", "#FFD400"),
                                  brand.get("outline", "#000000"), brand.get("box", "#000000"), brand.get("position", "lower")))
        (out_dir / f"{cid}.srt").write_text(cap.to_srt(sw))
        cap.burn(raw, ass, final, fd)
        raw.unlink()
    else:
        raw.rename(final)
    cover = out_dir / f"{cid}.cover.jpg"
    run(["ffmpeg", "-y", "-v", "error", "-ss", "0.8", "-i", str(final), "-frames:v", "1", "-q:v", "3", str(cover)])
    return {"id": cid, "file": final.name, "cover": cover.name, "start": s, "end": e, "duration": round(e - s, 2),
            "reframe": used, "title": clip.get("title", ""), "hook": clip.get("hook", ""),
            "text": " ".join(x["word"] for x in ws)}


def sheet(out_dir):
    from PIL import Image, ImageDraw
    covers = sorted(out_dir.glob("*.cover.jpg"))
    if not covers:
        return None
    th = [Image.open(c).convert("RGB").resize((270, 480)) for c in covers]
    cols = min(4, len(th))
    rows = (len(th) + cols - 1) // cols
    s = Image.new("RGB", (cols * 280 + 10, rows * 520 + 10), "white")
    d = ImageDraw.Draw(s)
    for i, (im, c) in enumerate(zip(th, covers)):
        x, y = 10 + (i % cols) * 280, 10 + (i // cols) * 520
        s.paste(im, (x, y))
        d.text((x, y + 486), c.name.replace(".cover.jpg", ""), fill="black")
    p = out_dir / "clips-sheet.jpg"
    s.save(p, quality=85)
    return p


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("plan"); p.add_argument("video"); p.add_argument("--lang", default="auto"); p.add_argument("--model", default="small"); p.add_argument("--out", required=True)
    c = sub.add_parser("cut"); c.add_argument("video"); c.add_argument("--clips", required=True); c.add_argument("--words", required=True); c.add_argument("--out", required=True)
    c.add_argument("--mode", default="auto", choices=["auto", "face", "center", "fit"]); c.add_argument("--style", default="karaoke", choices=["karaoke", "bold", "clean", "none"])
    for k, d in (("font", "Readex Pro"), ("accent", "#FFD400"), ("text-color", "#FFFFFF"), ("box", "#000000"), ("position", "lower")):
        c.add_argument("--" + k, default=d)
    s = sub.add_parser("sheet"); s.add_argument("out")
    x = ap.parse_args()
    if x.cmd == "plan":
        out = Path(x.out); out.mkdir(parents=True, exist_ok=True)
        d = cap.transcribe(x.video, x.lang, x.model)
        (out / "transcript.json").write_text(json.dumps(d, ensure_ascii=False, indent=1))
        (out / "transcript.txt").write_text(transcript_text(d))
        print(json.dumps({"segments": len(d["segments"]), "duration": d.get("duration"), "language": d.get("language")}))
    elif x.cmd == "cut":
        out = Path(x.out); out.mkdir(parents=True, exist_ok=True)
        clips = json.loads(Path(x.clips).read_text())
        words = cap.all_words(json.loads(Path(x.words).read_text()))
        brand = {"font": x.font, "accent": x.accent, "text_color": x.text_color, "box": x.box, "position": x.position}
        res = [cut_clip(x.video, cl, words, out, x.mode, x.style, brand) for cl in clips]
        (out / "clips.result.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
        sh = sheet(out)
        print(json.dumps({"clips": [{"id": r["id"], "duration": r["duration"], "reframe": r["reframe"]} for r in res], "sheet": str(sh) if sh else None}, ensure_ascii=False))
    elif x.cmd == "sheet":
        print(sheet(Path(x.out)))


if __name__ == "__main__":
    main()
