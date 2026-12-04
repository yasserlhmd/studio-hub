#!/usr/bin/env python3
"""Check received clips and photos: type, duration, size, orientation, fps, audio, loudness; write contact frames.

Usage: python3 footage_check.py --in FOLDER --out FOLDER/check
Prints JSON. Uses only ffprobe/ffmpeg (LGPL/GPL) and Pillow.
"""
import argparse, json, re, subprocess
from pathlib import Path

VIDEO = {".mp4", ".mov", ".m4v", ".webm", ".mkv", ".3gp"}
PHOTO = {".jpg", ".jpeg", ".png", ".heic", ".heif", ".webp"}


def probe(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", str(p)],
                       capture_output=True, text=True)
    return json.loads(r.stdout or "{}")


def rotation(vs):
    rot = 0
    for sd in vs.get("side_data_list", []) or []:
        if "rotation" in sd:
            rot = int(sd["rotation"])
    if "rotate" in (vs.get("tags") or {}):
        rot = int(vs["tags"]["rotate"])
    return abs(rot) % 180 == 90


def loudness(p):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(p), "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True)
    i = re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)
    pk = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r.stderr)
    return (float(i[-1]) if i else None), (float(pk[-1]) if pk else None)


def brightness(p, dur):
    """Average luma (0-255) over about 10 sampled frames, via FFmpeg signalstats."""
    fps = max(0.2, min(5.0, 10.0 / dur)) if dur else 1.0
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(p), "-vf", f"fps={fps:.3f},scale=160:-2,signalstats,metadata=print:key=lavfi.signalstats.YAVG",
                        "-an", "-f", "null", "-"], capture_output=True, text=True)
    vals = [float(v) for v in re.findall(r"lavfi\.signalstats\.YAVG=([\d.]+)", r.stderr + r.stdout)]
    return round(sum(vals) / len(vals)) if vals else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="inp", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    report = []
    for p in sorted(Path(a.inp).iterdir()):
        ext = p.suffix.lower()
        if ext not in VIDEO | PHOTO:
            continue
        info = probe(p)
        vs = next((s for s in info.get("streams", []) if s.get("codec_type") == "video"), {})
        aus = [s for s in info.get("streams", []) if s.get("codec_type") == "audio"]
        w, h = int(vs.get("width", 0) or 0), int(vs.get("height", 0) or 0)
        if rotation(vs):
            w, h = h, w
        item = {"name": p.name, "kind": "video" if ext in VIDEO else "photo", "w": w, "h": h,
                "orientation": "vertical" if h > w else ("horizontal" if w > h else "square"), "issues": []}
        if min(w, h) < 1080 and item["kind"] == "video":
            item["issues"].append(f"low resolution {w}x{h} (1080 wide or more preferred)")
        if item["kind"] == "photo" and min(w, h) < 1080:
            item["issues"].append(f"small photo {w}x{h}")
        if item["kind"] == "video":
            dur = float(info.get("format", {}).get("duration", 0) or 0)
            fr = vs.get("avg_frame_rate", "0/1")
            n, d = (fr.split("/") + ["1"])[:2]
            fps = round(float(n) / float(d), 2) if float(d or 0) else None
            item.update({"duration_s": round(dur, 2), "fps": fps, "audio": bool(aus)})
            if aus:
                lufs, peak = loudness(p)
                item.update({"lufs": lufs, "peak_dbfs": peak})
                if lufs is not None and lufs < -35:
                    item["issues"].append(f"audio very quiet ({lufs} LUFS)")
                if peak is not None and peak > -0.5:
                    item["issues"].append(f"audio may be clipped (peak {peak} dBFS)")
            luma = brightness(p, dur)
            if luma is not None:
                item["brightness"] = luma
                if luma < 45:
                    item["issues"].append(f"very dark (average brightness {luma} of 255); film near a window or add light")
                elif luma > 225:
                    item["issues"].append(f"overexposed (average brightness {luma} of 255)")
            frames = []
            for k, t in enumerate((0.15, 0.5, 0.85), 1):
                f = out / f"{p.stem}-frame{k}.jpg"
                subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(max(0, dur * t)), "-i", str(p),
                                "-frames:v", "1", "-vf", "scale='min(540,iw)':-2", str(f)], check=False)
                if f.exists():
                    frames.append(f.name)
            item["contact_frames"] = frames
        else:
            f = out / f"{p.stem}-thumb.jpg"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(p), "-vf", "scale='min(540,iw)':-2", str(f)], check=False)
            item["contact_frames"] = [f.name] if f.exists() else []
        report.append(item)
    (out / "footage-report.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
