#!/usr/bin/env python3
"""Fetch a public social post for analysis: caption, creator, date, visible numbers, and the video.

Uses yt-dlp (free, Unlicense), which reads public Instagram, TikTok, X, YouTube, Facebook and
Threads posts without an account. Works best on the user's own computer; cloud workspaces often
block these sites. When a post can't be read (private, login wall, blocked network), the script
says so and the user sends screenshots or the file instead.

  python fetch_post.py URL --out work/source [--no-video]
Prints a JSON summary; writes post.json and, unless --no-video, the video (max 720p) and a few frames.
"""
import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

KEEP = ("id", "title", "description", "uploader", "uploader_id", "channel", "upload_date", "timestamp",
        "duration", "view_count", "like_count", "comment_count", "repost_count", "webpage_url",
        "extractor_key", "tags", "license")


def ytdlp_cmd():
    exe = shutil.which("yt-dlp")
    if exe:
        return [exe]
    import importlib.util
    return [sys.executable, "-m", "yt_dlp"] if importlib.util.find_spec("yt_dlp") else None


def summarize(info):
    """Only the fields the analysis needs. Numbers are kept only when the platform gave them."""
    out = {k: info.get(k) for k in KEEP if info.get(k) not in (None, "", [])}
    d = out.get("upload_date")
    if d and len(d) == 8:
        out["upload_date"] = f"{d[:4]}-{d[4:6]}-{d[6:]}"
    out["platform"] = (info.get("extractor_key") or "").replace("IE", "").lower() or None
    out["is_carousel"] = info.get("_type") == "playlist"
    if out["is_carousel"]:
        out["slides"] = len(info.get("entries") or [])
    return out


def fetch(url, out_dir, video=True, runner=subprocess.run):
    cmd = ytdlp_cmd()
    if not cmd:
        return {"ok": False, "reason": "yt-dlp is not installed (pip install yt-dlp)", "ask": "screenshots or the file"}
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    r = runner(cmd + ["--dump-single-json", "--no-warnings", "--skip-download", url], capture_output=True, text=True)
    if r.returncode != 0:
        err = (r.stderr or "").strip().splitlines()[-1:] or ["unknown error"]
        reason = err[0][-200:]
        low = reason.lower()
        if "login" in low or "private" in low or "cookies" in low:
            reason = "this post needs a login or is private"
        elif "unable to download" in low or "connection" in low or "403" in low:
            reason = "this network can't reach the site (common in cloud workspaces)"
        return {"ok": False, "reason": reason, "ask": "screenshots of every slide, or the video file"}
    info = json.loads(r.stdout)
    data = summarize(info)
    (out / "post.json").write_text(json.dumps(data, ensure_ascii=False, indent=1))
    if video and not data["is_carousel"]:
        runner(cmd + ["-f", "bv*[height<=720]+ba/b[height<=720]/b", "--merge-output-format", "mp4",
                      "-o", str(out / "video.%(ext)s"), "--no-warnings", url], capture_output=True, text=True)
        vid = next(iter(sorted(out.glob("video.*"))), None)
        data["video"] = str(vid) if vid else None
    return {"ok": True, **data}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("url")
    ap.add_argument("--out", required=True)
    ap.add_argument("--no-video", action="store_true")
    x = ap.parse_args()
    print(json.dumps(fetch(x.url, x.out, not x.no_video), ensure_ascii=False))


if __name__ == "__main__":
    main()
