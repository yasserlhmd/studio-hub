#!/usr/bin/env python3
"""Content Studio AI media: generated images and motion, free first.

  ai_media.py status                                        which free routes are ready on this computer
  ai_media.py image --prompt "..." --size 1080x1350 --out dir [--provider auto|cloudflare|hf|pollinations]
                    [--n 1] [--seed 7] [--style photo|illustration|flat]
  ai_media.py animate still.png --out clip.mp4 [--dur 6] [--size 1080x1920] [--move in|out|left|right|up|down]
  ai_media.py video still.png --prompt "steam rises" --out clip.mp4 [--dur 3.5]      (Hugging Face, free quota)

Free routes, tried in this order by --provider auto:
  cloudflare   Cloudflare Workers AI, FLUX.1 schnell. Free daily allowance (10,000 neurons, about 150 images).
               Needs a free account: CF_ACCOUNT_ID and CF_API_TOKEN.
  hf           Hugging Face Spaces on shared free GPUs, no account needed. Small daily allowance.
               Optional free HF_TOKEN for more. Also the free AI video route (Wan 2.2, image to clip).
  pollinations Pollinations.ai, no account at all. Draft size without a token (about 700 px wide, upscaled),
               one image every 15 s. POLLINATIONS_TOKEN (free sign-up) gives full size and no limit.
'animate' needs nothing but FFmpeg: unlimited, free, works offline (slow zoom and pan on a still).

Paid routes (Gemini, MiniMax through the user's connector) are run by Claude, never by this script.
Every output gets a record next to it (<name>.ai.json): provider, model, licence, prompt, seed, cost,
and ai_generated = true, used by the quality check for the AI label.
"""
import argparse
import base64
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

UA = "ContentStudio/0.17 (free and open plugin for Claude)"

MODELS = {
    "cloudflare": {"model": "@cf/black-forest-labs/flux-1-schnell", "licence": "FLUX.1 schnell, Apache-2.0",
                   "terms": "Cloudflare Workers AI terms"},
    "hf": {"model": "black-forest-labs/FLUX.1-schnell", "licence": "FLUX.1 schnell, Apache-2.0",
           "terms": "Hugging Face Spaces terms"},
    "pollinations": {"model": "flux", "licence": "FLUX.1 schnell, Apache-2.0", "terms": "Pollinations.ai terms"},
    "animate": {"model": "ffmpeg zoompan", "licence": "user's own still", "terms": "none"},
    "hf-video": {"model": "Wan 2.2 I2V (Apache-2.0)", "licence": "Wan 2.2, Apache-2.0", "terms": "Hugging Face Spaces terms"},
}

STYLE = {
    "photo": "realistic photograph, natural light, sharp focus, no text, no letters, no logos, no watermark",
    "illustration": "clean editorial illustration, soft shapes, no text, no letters, no logos",
    "flat": "flat vector style, simple shapes, solid colours, no text, no letters, no logos",
}


def _hf_client(Client, space, token=None):
    """gradio_client renamed hf_token to token; accept both."""
    if not token:
        return Client(space)
    for kw in ("token", "hf_token"):
        try:
            return Client(space, **{kw: token})
        except TypeError:
            continue
    return Client(space)


class Unavailable(Exception):
    """This route is not set up or is over its free allowance: try the next one."""


def size_of(s):
    w, h = (int(x) for x in str(s).lower().split("x"))
    return w, h


def full_prompt(prompt, style):
    extra = STYLE.get(style or "photo", "")
    return f"{prompt.strip().rstrip('.')}. {extra}" if extra else prompt


def _req(url, data=None, headers=None, opener=None, timeout=120):
    h = {"User-Agent": UA, **(headers or {})}
    req = urllib.request.Request(url, data=data, headers=h, method="POST" if data is not None else "GET")
    try:
        with (opener or urllib.request.urlopen)(req, timeout=timeout) as r:
            return r.read()
    except urllib.error.HTTPError as e:
        raise Unavailable(f"HTTP {e.code}")
    except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
        raise Unavailable(f"cannot reach the service ({str(getattr(e, 'reason', e))[:120]})")


# ---------------- providers ----------------

def gen_cloudflare(prompt, w, h, seed, opener=None, env=os.environ):
    acct, tok = env.get("CF_ACCOUNT_ID"), env.get("CF_API_TOKEN")
    if not (acct and tok):
        raise Unavailable("CF_ACCOUNT_ID and CF_API_TOKEN not set")
    url = f"https://api.cloudflare.com/client/v4/accounts/{acct}/ai/run/{MODELS['cloudflare']['model']}"
    body = json.dumps({"prompt": prompt[:2048], "steps": 4, **({"seed": seed} if seed is not None else {})}).encode()
    data = json.loads(_req(url, body, {"Authorization": f"Bearer {tok}", "Content-Type": "application/json"}, opener))
    if not data.get("success", True) or not (data.get("result") or {}).get("image"):
        raise Unavailable("no image returned: " + json.dumps(data.get("errors", ""))[:200])
    return base64.b64decode(data["result"]["image"])


def gen_hf(prompt, w, h, seed, opener=None, env=os.environ, _client=None):
    try:
        Client = _client or __import__("gradio_client").Client
    except ImportError:
        raise Unavailable("gradio_client not installed (pip install gradio_client)")
    space = env.get("CS_HF_IMAGE_SPACE", "black-forest-labs/FLUX.1-schnell")
    try:
        c = _hf_client(Client, space, env.get("HF_TOKEN"))
        k = min(1.0, 1024 / max(w, h))
        res = c.predict(prompt=prompt, seed=seed or 0, randomize_seed=seed is None,
                        width=int(w * k) // 32 * 32, height=int(h * k) // 32 * 32,
                        num_inference_steps=4, api_name="/infer")
    except Exception as e:  # quota, queue, space asleep
        raise Unavailable(f"Hugging Face: {str(e)[:160]}")
    path = res[0] if isinstance(res, (list, tuple)) else res
    path = path.get("path") if isinstance(path, dict) else path
    return Path(path).read_bytes()


def gen_pollinations(prompt, w, h, seed, opener=None, env=os.environ):
    q = urllib.parse.quote(prompt[:900])
    params = {"width": w, "height": h, "model": "flux", "nologo": "true", "safe": "true"}
    if seed is not None:
        params["seed"] = seed
    tok = env.get("POLLINATIONS_TOKEN")
    if tok:
        url = f"https://gen.pollinations.ai/image/{q}?" + urllib.parse.urlencode({**params, "key": tok})
    else:
        url = f"https://image.pollinations.ai/prompt/{q}?" + urllib.parse.urlencode(params)
    data = _req(url, opener=opener, timeout=180)
    if data[:3] != b"\xff\xd8\xff" and data[:8] != b"\x89PNG\r\n\x1a\n":
        raise Unavailable("not an image")
    return data


PROVIDERS = {"cloudflare": gen_cloudflare, "hf": gen_hf, "pollinations": gen_pollinations}
ORDER = ["cloudflare", "hf", "pollinations"]


def status(env=os.environ):
    hf_ok = True
    try:
        __import__("gradio_client")
    except ImportError:
        hf_ok = False
    return {
        "cloudflare": {"ready": bool(env.get("CF_ACCOUNT_ID") and env.get("CF_API_TOKEN")), "free": "about 150 images a day",
                       "setup": "free Cloudflare account, then CF_ACCOUNT_ID and a Workers AI token in CF_API_TOKEN"},
        "hf": {"ready": hf_ok, "token": bool(env.get("HF_TOKEN")), "free": "a few images and 1 to 3 short AI clips a day, no account needed",
               "setup": "pip install gradio_client; optional free HF_TOKEN for a bigger allowance"},
        "pollinations": {"ready": True, "token": bool(env.get("POLLINATIONS_TOKEN")),
                         "free": "no account; one image every 15 seconds", "setup": "nothing"},
        "animate": {"ready": bool(shutil.which("ffmpeg")), "free": "unlimited, offline", "setup": "FFmpeg"},
    }


# ---------------- finishing ----------------

def fit_cover(data, w, h, out_png):
    from PIL import Image
    import io
    im = Image.open(io.BytesIO(data)).convert("RGB")
    sw, sh = im.size
    scale = max(w / sw, h / sh)
    nw, nh = max(w, round(sw * scale)), max(h, round(sh * scale))
    im = im.resize((nw, nh), Image.LANCZOS)
    l, t = (nw - w) // 2, (nh - h) // 2
    im.crop((l, t, l + w, t + h)).save(out_png, "PNG")
    return (sw, sh)


def record(path, **kw):
    rec = {"ai_generated": True, "created": time.strftime("%Y-%m-%dT%H:%M:%S"), "cost_usd": 0, **kw}
    Path(str(path) + ".ai.json").write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
    return rec


def make_images(prompt, size, out, provider="auto", n=1, seed=None, style="photo", opener=None, env=os.environ, providers=None):
    providers = providers or PROVIDERS
    w, h = size_of(size)
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    order = ORDER if provider == "auto" else [provider]
    fp = full_prompt(prompt, style)
    made, tried = [], []
    for i in range(n):
        s = None if seed is None else seed + i
        for p in order:
            try:
                data = providers[p](fp, w, h, s, opener=opener, env=env)
            except Unavailable as e:
                tried.append(f"{p}: {e}")
                continue
            dest = out / f"ai-{i + 1:02d}.png"
            src = fit_cover(data, w, h, dest)
            made.append(record(dest, file=dest.name, provider=p, prompt=prompt, full_prompt=fp, style=style, seed=s,
                               size=f"{w}x{h}", source_size=f"{src[0]}x{src[1]}",
                               upscale=round(max(w / src[0], h / src[1]), 2), **MODELS[p]))
            break
        else:
            break
    return {"made": made, "skipped": tried, "free_exhausted": not made or len(made) < n}


def animate(still, out, dur=6.0, size="1080x1920", move="in", fps=30):
    if not shutil.which("ffmpeg"):
        raise SystemExit("FFmpeg is needed: see install/check.py")
    w, h = size_of(size)
    frames = int(dur * fps)
    big = f"scale={w * 2}:{h * 2}:force_original_aspect_ratio=increase,crop={w * 2}:{h * 2}"
    z = {"in": "1+0.12*on/{f}", "out": "1.12-0.12*on/{f}"}.get(move, "1.08").format(f=frames)
    cx, cy = "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"
    if move == "left":
        cx = "(iw-iw/zoom)*(1-on/{f})".format(f=frames)
    elif move == "right":
        cx = "(iw-iw/zoom)*on/{f}".format(f=frames)
    elif move == "up":
        cy = "(ih-ih/zoom)*(1-on/{f})".format(f=frames)
    elif move == "down":
        cy = "(ih-ih/zoom)*on/{f}".format(f=frames)
    vf = f"{big},zoompan=z='{z}':x='{cx}':y='{cy}':d={frames}:s={w}x{h}:fps={fps},format=yuv420p"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", str(still),
           "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-vf", vf, "-t", str(dur),
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-c:a", "aac", "-shortest", str(out)]
    subprocess.run(cmd, check=True)
    src = Path(str(still) + ".ai.json")
    base = json.loads(src.read_text(encoding="utf-8")) if src.exists() else {}
    return record(out, file=Path(out).name, from_still=Path(still).name, move=move, duration=dur, size=f"{w}x{h}",
                  provider="animate", **MODELS["animate"],
                  **({"still_provider": base.get("provider"), "prompt": base.get("prompt")} if base else {}),
                  **({} if base else {"ai_generated": False}))


def finish_clip(src, out, size, fps=30):
    """Fit a generated clip to the delivery size (cover crop), 30 fps, with a silent track if it has none."""
    w, h = size_of(size)
    vf = f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},fps={fps},format=yuv420p"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
                    "-map", "0:v", "-map", "1:a", "-vf", vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                    "-c:a", "aac", "-shortest", str(out)], check=True)


def video(still, prompt, out, dur=3.5, size="1080x1920", env=os.environ, _client=None):
    try:
        Client = _client or __import__("gradio_client").Client
        handle_file = __import__("gradio_client").handle_file if not _client else (lambda p: p)
    except ImportError:
        raise Unavailable("gradio_client not installed (pip install gradio_client)")
    space = env.get("CS_HF_VIDEO_SPACE", "zerogpu-aoti/wan2-2-fp8da-aoti-faster")
    try:
        c = _hf_client(Client, space, env.get("HF_TOKEN"))
        res = c.predict(input_image=handle_file(str(still)), prompt=prompt, duration_seconds=dur, steps=6,
                        randomize_seed=True, api_name="/generate_video")
    except Exception as e:
        raise Unavailable(f"Hugging Face video: {str(e)[:160]}")
    path = res[0] if isinstance(res, (list, tuple)) else res
    path = (path.get("video") or path.get("path")) if isinstance(path, dict) else path
    if shutil.which("ffmpeg"):
        finish_clip(path, out, size)
    else:
        shutil.copy(path, out)
    return record(out, file=Path(out).name, from_still=Path(still).name, prompt=prompt, duration=dur, size=size,
                  provider="hf-video", **MODELS["hf-video"])


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("status")
    p = sub.add_parser("image")
    p.add_argument("--prompt", required=True)
    p.add_argument("--size", default="1080x1350")
    p.add_argument("--out", default="ai")
    p.add_argument("--provider", default="auto", choices=["auto", *PROVIDERS])
    p.add_argument("--n", type=int, default=1)
    p.add_argument("--seed", type=int)
    p.add_argument("--style", default="photo", choices=list(STYLE) + ["none"])
    a2 = sub.add_parser("animate")
    a2.add_argument("still")
    a2.add_argument("--out", required=True)
    a2.add_argument("--dur", type=float, default=6)
    a2.add_argument("--size", default="1080x1920")
    a2.add_argument("--move", default="in", choices=["in", "out", "left", "right", "up", "down"])
    v = sub.add_parser("video")
    v.add_argument("still")
    v.add_argument("--prompt", required=True)
    v.add_argument("--out", required=True)
    v.add_argument("--dur", type=float, default=3.5)
    v.add_argument("--size", default="1080x1920")
    a = ap.parse_args(argv)
    if a.cmd == "status":
        print(json.dumps(status(), indent=1))
    elif a.cmd == "image":
        res = make_images(a.prompt, a.size, a.out, a.provider, a.n, a.seed, None if a.style == "none" else a.style)
        print(json.dumps(res, ensure_ascii=False, indent=1))
        if not res["made"]:
            sys.exit(2)
    elif a.cmd == "animate":
        print(json.dumps(animate(a.still, a.out, a.dur, a.size, a.move), ensure_ascii=False))
    elif a.cmd == "video":
        try:
            print(json.dumps(video(a.still, a.prompt, a.out, a.dur, a.size), ensure_ascii=False))
        except Unavailable as e:
            print(json.dumps({"made": None, "skipped": str(e), "fallback": "use animate (free, unlimited) or a paid route"}))
            sys.exit(2)


if __name__ == "__main__":
    main()
