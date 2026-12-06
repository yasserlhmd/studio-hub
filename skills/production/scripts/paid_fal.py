#!/usr/bin/env python3
"""Paid AI media through fal (one key for many top models), used only after the free routes.

Nothing is spent without a yes: without --yes the script prints a quote (model, estimated cost,
what you get) for Claude to show the user. With --yes it checks the monthly cap (advisor.py),
runs, downloads the result and records the spend.

  python paid_fal.py image  --ref me.png --prompt "the same person at a cafe" --out work/paid [--yes]
  python paid_fal.py video  --image shot.png --prompt "slow push in" --seconds 5 --out work/paid [--yes]
  python paid_fal.py lipsync --video face.mp4 --audio speech.wav --out work/paid [--yes]
  python paid_fal.py avatar --image face.png --audio line.wav --out work/paid [--pro] [--yes]
  python paid_fal.py scene --image still.png --prompt "two people talk: ..." --seconds 8 --out work/paid [--yes]

avatar: Kling AI Avatar v2 turns one portrait (real, anime or cartoon) and a voice into a talking clip.
scene: Veo 3.1 Lite animates a still into a short scene with its own sound and speech (8 seconds at most).

Setup: a fal account with credit, and FAL_KEY set on your computer (never in the chat).
Models can be swapped with --model when fal adds better ones; prices are estimates, fal bills the exact amount.
"""
import argparse
import base64
import json
import mimetypes
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import advisor  # noqa: E402

PRESETS = {
    "image": {"model": "fal-ai/nano-banana/edit", "usd": 0.04, "unit": "image",
              "what": "Nano Banana keeps the person or product consistent and writes text well"},
    "video": {"model": "fal-ai/kling-video/v2.5-turbo/pro/image-to-video", "usd": 0.07, "unit": "second",
              "what": "Kling turns a still into a real moving shot"},
    "lipsync": {"model": "fal-ai/sync-lipsync", "usd": 0.05, "unit": "second",
                "what": "Sync moves the mouth to your audio with sharp lips and teeth"},
    "avatar": {"model": "fal-ai/kling-video/ai-avatar/v2/standard", "usd": 0.0562, "unit": "second",
               "pro": "fal-ai/kling-video/ai-avatar/v2/pro", "pro_usd": 0.115,
               "what": "Kling Avatar makes one portrait (real, anime or cartoon) talk with your voice, head and face moving"},
    "scene": {"model": "fal-ai/veo3.1/lite/image-to-video", "usd": 0.05, "unit": "second",
              "what": "Veo 3.1 animates a still into a scene with its own camera, sound and spoken lines"},
}
QUEUE = "https://queue.fal.run"


class Unavailable(RuntimeError):
    pass


def data_uri(path):
    mime = mimetypes.guess_type(str(path))[0] or "application/octet-stream"
    return f"data:{mime};base64," + base64.b64encode(Path(path).read_bytes()).decode()


def _req(url, key, body=None, method="GET"):
    req = urllib.request.Request(url, method=method, data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Authorization": f"Key {key}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.loads(r.read().decode() or "{}")
    except urllib.error.HTTPError as e:
        raise Unavailable(f"fal said {e.code}: {e.read()[:300].decode(errors='ignore')}")
    except urllib.error.URLError as e:
        raise Unavailable(f"fal unreachable: {e.reason}")


def run(model, payload, key, http=_req, sleep=time.sleep, timeout=900):
    sub = http(f"{QUEUE}/{model}", key, payload, "POST")
    status_url, result_url = sub.get("status_url"), sub.get("response_url")
    if not status_url:
        raise Unavailable(f"fal did not queue the job: {str(sub)[:200]}")
    t0 = time.time()
    while True:
        st = http(status_url, key)
        s = st.get("status")
        if s == "COMPLETED":
            return http(result_url, key)
        if s in ("FAILED", "ERROR", "CANCELLED"):
            raise Unavailable(f"fal job {s.lower()}")
        if time.time() - t0 > timeout:
            raise Unavailable("fal job took too long")
        sleep(3)


def first_url(res, kinds=("video", "image", "images")):
    for k in kinds:
        v = res.get(k)
        if isinstance(v, list) and v:
            v = v[0]
        if isinstance(v, dict) and v.get("url"):
            return v["url"]
        if isinstance(v, str) and v.startswith("http"):
            return v
    raise Unavailable("fal returned no file")


def duration(path):
    try:
        out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                             capture_output=True, text=True, check=True).stdout
        return float(out.strip())
    except Exception:
        return 0.0


def quote(kind, units, model=None, pro=False):
    p = PRESETS[kind]
    rate = p["pro_usd"] if pro and p.get("pro") else p["usd"]
    usd = round(rate * max(1, units), 2)
    m = model or (p["pro"] if pro and p.get("pro") else p["model"])
    return {"paid": True, "kind": kind, "model": m, "estimated_usd": usd,
            "unit": f"about ${rate} per {p['unit']}", "what": p["what"], "budget": advisor.allowed(usd)}


def build(kind, x):
    if kind == "image":
        return {"prompt": x.prompt, "image_urls": [data_uri(x.ref)], "num_images": 1}, 1
    if kind == "video":
        return {"prompt": x.prompt, "image_url": data_uri(x.image), "duration": str(x.seconds)}, x.seconds
    if kind == "avatar":
        secs = duration(x.audio) or 10
        return {"image_url": data_uri(x.image), "audio_url": data_uri(x.audio), "prompt": x.prompt or "."}, secs
    if kind == "scene":
        secs = max(4, min(8, x.seconds))
        return {"prompt": x.prompt, "image_url": data_uri(x.image), "duration": f"{secs}s",
                "generate_audio": True, "resolution": "720p"}, secs
    secs = duration(x.audio) or 10
    return {"video_url": data_uri(x.video), "audio_url": data_uri(x.audio)}, secs


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    i = sub.add_parser("image"); i.add_argument("--ref", required=True); i.add_argument("--prompt", required=True)
    v = sub.add_parser("video"); v.add_argument("--image", required=True); v.add_argument("--prompt", required=True)
    v.add_argument("--seconds", type=int, default=5)
    s = sub.add_parser("lipsync"); s.add_argument("--video", required=True); s.add_argument("--audio", required=True)
    a = sub.add_parser("avatar"); a.add_argument("--image", required=True); a.add_argument("--audio", required=True)
    a.add_argument("--prompt", default=""); a.add_argument("--pro", action="store_true")
    c = sub.add_parser("scene"); c.add_argument("--image", required=True); c.add_argument("--prompt", required=True)
    c.add_argument("--seconds", type=int, default=8)
    for p in (i, v, s, a, c):
        p.add_argument("--out", required=True); p.add_argument("--model"); p.add_argument("--yes", action="store_true")
        p.add_argument("--profile")
    x = ap.parse_args()
    payload, units = build(x.cmd, x)
    q = quote(x.cmd, units, x.model, getattr(x, "pro", False))
    if not x.yes or q["budget"]["blocked"]:
        print(json.dumps(dict(q, status="quote only: show the price and ask the user"), ensure_ascii=False))
        return
    if q["budget"]["left"] < q["estimated_usd"]:
        sys.exit(json.dumps(dict(q, status="over the monthly cap: ask the user to raise it or skip")))
    key = os.environ.get("FAL_KEY")
    if not key:
        sys.exit("FAL_KEY is not set. Create a key at fal.ai and set it on your computer.")
    try:
        res = run(q["model"], payload, key)
        url = first_url(res)
    except Unavailable as e:
        sys.exit(f"paid route failed, nothing more charged: {e}")
    out = Path(x.out)
    out.mkdir(parents=True, exist_ok=True)
    dest = out / f"{x.cmd}-{time.strftime('%H%M%S')}{Path(url.split('?')[0]).suffix or '.bin'}"
    urllib.request.urlretrieve(url, dest)
    total = advisor.add_spend(q["estimated_usd"], f"fal {x.cmd} {q['model']}", x.profile)
    meta = dict(q, status="done", file=str(dest), spent_this_month=total, ai_label=True)
    Path(str(dest) + ".ai.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1))
    print(json.dumps(meta, ensure_ascii=False))


if __name__ == "__main__":
    main()
