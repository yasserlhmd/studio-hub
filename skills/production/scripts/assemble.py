#!/usr/bin/env python3
"""Content Studio video assembly from real footage.

Usage: python3 assemble.py --edit edit.json --out OUTDIR

edit.json:
{
  "name": "date-cake-reel",
  "brand": { same as the design spec brand },
  "canvas": {"w": 1080, "h": 1920}, "fps": 30,
  "clips": [ {"file": "/abs/clip.mp4", "in": 0.4, "out": 3.9, "fit": "cover|contain", "brighten": 0.0, "mute": false} ],
  "silence_trim": false,
  "overlays": [ {"text": "...", "start": 0.0, "end": 2.5, "style": "hook|caption|price|cta|label", "position": "top|center|lower"} ],
  "end_card": {"item": { a frame.html item, e.g. layout cta }, "seconds": 2.5},
  "audio": {"music": "/abs/music.mp3 or null", "music_db": -20, "target_lufs": -14}
}
Free and open tools only: FFmpeg, Chromium via Playwright, Fontsource fonts, auto-editor (optional).
"""
import argparse, json, shutil, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from render import font_css, launch  # noqa: E402

OVERLAY_TPL = HERE.parent / "templates" / "overlay.html"
FRAME_TPL = HERE.parent / "templates" / "frame.html"


def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode != 0:
        sys.stderr.write(r.stderr[-3000:])
        raise SystemExit(f"command failed: {' '.join(map(str, cmd[:6]))} ...")
    return r


def has_audio(f):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", str(f)],
                       capture_output=True, text=True)
    return bool(r.stdout.strip())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--edit", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    e = json.loads(Path(a.edit).read_text(encoding="utf-8"))
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    work = Path(tempfile.mkdtemp(prefix="cs-asm-"))
    W, H = e["canvas"]["w"], e["canvas"]["h"]
    fps = e.get("fps", 30)
    brand = e["brand"]
    fonts = brand.get("fonts", {})
    css = font_css("Brand Arabic", fonts.get("arabic", "IBM Plex Sans Arabic")) + "\n" + font_css("Brand Latin", fonts.get("latin", "IBM Plex Sans"))

    # 1. normalize each clip into an identical segment
    segs = []
    for i, c in enumerate(e["clips"], 1):
        src = Path(c["file"])
        if e.get("silence_trim") and not c.get("mute") and shutil.which("auto-editor"):
            trimmed = work / f"trim{i}.mp4"
            subprocess.run(["auto-editor", str(src), "--margin", "0.15s", "-o", str(trimmed), "--no-open"], capture_output=True)
            if trimmed.exists():
                src = trimmed
        fit = c.get("fit", "cover")
        vf = (f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}" if fit == "cover"
              else f"scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:black")
        if c.get("brighten"):
            vf += f",eq=brightness={float(c['brighten'])}"
        vf += f",fps={fps},setsar=1,format=yuv420p"
        seg = work / f"seg{i:02d}.mp4"
        cmd = ["ffmpeg", "-y", "-loglevel", "error"]
        if c.get("in") is not None:
            cmd += ["-ss", str(c["in"])]
        if c.get("out") is not None:
            cmd += ["-to", str(c["out"])]
        cmd += ["-i", str(src)]
        use_audio = has_audio(src) and not c.get("mute")
        if not use_audio:
            cmd += ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
        cmd += ["-vf", vf, "-map", "0:v:0", "-map", "0:a:0" if use_audio else "1:a:0", "-shortest",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-c:a", "aac", "-ar", "48000", "-ac", "2", str(seg)]
        run(cmd)
        segs.append(seg)

    from playwright.sync_api import sync_playwright

    with sync_playwright() as pw:
        browser = launch(pw)
        page = browser.new_page(viewport={"width": W, "height": H})
        # 2. optional end card as a still segment
        if e.get("end_card"):
            item = dict(e["end_card"]["item"])
            payload = {"brand": brand, "canvas": {"w": W, "h": H}, "kind": "story", "total": 1, "item": item}
            html = FRAME_TPL.read_text(encoding="utf-8").replace("/*__FONTS__*/", css).replace(
                "/*__SPEC__*/null", json.dumps(payload, ensure_ascii=False).replace("<", "\\u003c"))
            f = work / "end.html"
            f.write_text(html, encoding="utf-8")
            page.goto(f.as_uri())
            page.evaluate("document.fonts.ready")
            page.screenshot(path=str(work / "end.png"))
            seg = work / "seg99.mp4"
            run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-t", str(e["end_card"].get("seconds", 2.5)), "-i", str(work / "end.png"),
                 "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-shortest", "-vf", f"fps={fps},setsar=1,format=yuv420p",
                 "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-c:a", "aac", "-ar", "48000", "-ac", "2", str(seg)])
            segs.append(seg)
        # 3. overlay PNGs with transparent background
        ovs = []
        tpl = OVERLAY_TPL.read_text(encoding="utf-8").replace("/*__FONTS__*/", css)
        for k, o in enumerate(e.get("overlays", []), 1):
            html = tpl.replace("/*__SPEC__*/null", json.dumps({"brand": brand, "canvas": {"w": W, "h": H}, "overlay": o}, ensure_ascii=False).replace("<", "\\u003c"))
            f = work / f"ov{k}.html"
            f.write_text(html, encoding="utf-8")
            page.goto(f.as_uri())
            page.evaluate("document.fonts.ready")
            png = work / f"ov{k}.png"
            page.screenshot(path=str(png), omit_background=True)
            ovs.append((png, float(o["start"]), float(o["end"])))
        browser.close()

    # 4. concat
    lst = work / "list.txt"
    lst.write_text("".join(f"file '{s}'\n" for s in segs))
    body = work / "body.mp4"
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(body)])

    # 5. overlays + audio
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(body)]
    for png, _, _ in ovs:
        cmd += ["-i", str(png)]
    music = (e.get("audio") or {}).get("music")
    if music:
        cmd += ["-stream_loop", "-1", "-i", str(music)]
    chain, last = [], "[0:v]"
    for k, (_, s, t) in enumerate(ovs, 1):
        tag = f"[v{k}]"
        chain.append(f"{last}[{k}:v]overlay=0:0:enable='between(t,{s},{t})'{tag}")
        last = tag
    lufs = (e.get("audio") or {}).get("target_lufs", -14)
    if music:
        mi = len(ovs) + 1
        mdb = (e.get("audio") or {}).get("music_db", -20)
        chain.append(f"[{mi}:a]volume={mdb}dB[m]")
        chain.append(f"[0:a][m]amix=inputs=2:duration=first:dropout_transition=0,loudnorm=I={lufs}:TP=-1.5:LRA=11[a]")
    else:
        chain.append(f"[0:a]loudnorm=I={lufs}:TP=-1.5:LRA=11[a]")
    vout = last if ovs else "[0:v]"
    final = out / f"{e.get('name', 'video')}.mp4"
    cmd += ["-filter_complex", ";".join(chain), "-map", vout, "-map", "[a]",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
            "-ar", "48000", "-movflags", "+faststart", "-shortest", str(final)]
    run(cmd)

    # 6. cover frame and contact frames for the visual check
    cover_t = ovs[0][1] + 0.2 if ovs else 0.5
    run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(cover_t), "-i", str(final), "-frames:v", "1", str(out / f"{e.get('name', 'video')}-cover.jpg")])
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(final)],
                               capture_output=True, text=True).stdout.strip() or 0)
    checks = sorted({round(x, 2) for x in [(s + t) / 2 for _, s, t in ovs] + [dur * 0.5, max(0, dur - 1.0)]})
    frames = []
    for j, t in enumerate(checks, 1):
        f = out / f"{e.get('name', 'video')}-check{j:02d}.jpg"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(t), "-i", str(final), "-frames:v", "1", "-vf", "scale=540:-2", str(f)])
        frames.append(f.name)
    shutil.rmtree(work, ignore_errors=True)
    print(json.dumps({"video": str(final), "duration_s": round(dur, 2), "check_frames": frames}, ensure_ascii=False))


if __name__ == "__main__":
    main()
