#!/usr/bin/env python3
"""Paid, optional: Hedra Character-3 talking characters (one speaker, or a podcast with up to 4).

  python paid_hedra.py talk --image face.png --audio line.wav --out work/paid [--yes]
  python paid_hedra.py talk --image two.png --audio a.wav --audio b.wav --box 0.3,0.4 --box 0.7,0.4 --out work/paid [--yes]

One portrait (real with a consent record, anime or cartoon) plus the voice track gives a lip-synced video
up to 10 minutes. For a two-person scene, pass one audio per speaker and one --box (x,y from 0 to 1,
top-left) pointing at each speaker's face in the image.

Never runs without --yes: first it prints a price quote to show the user. Respects the monthly cap
(advisor.py). Setup: a Hedra API key (developer console, API wallet funded), set as HEDRA_API_KEY on
the computer, never in the chat. In Claude, the Hedra connector (sign-in, no key) can be used instead.
Prices are estimates; with a key, Hedra's own estimate is used before spending.
"""
import argparse
import json
import mimetypes
import os
import sys
import time
import urllib.error
import urllib.request
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import advisor  # noqa: E402
from paid_fal import duration  # noqa: E402

API = "https://api.hedra.com/v3"
MODEL = "hedra-character-3"
USD_PER_SECOND = 0.05  # offline estimate only; Hedra's /estimate is used when a key is set
ASPECTS = ("9:16", "16:9", "1:1", "4:3", "3:4")


class Unavailable(RuntimeError):
    pass


def _req(url, key, body=None, method="GET", raw=None, ctype="application/json"):
    data = raw if raw is not None else (json.dumps(body).encode() if body is not None else None)
    req = urllib.request.Request(url, method=method, data=data,
                                 headers={"Authorization": f"Key {key}", "Content-Type": ctype})
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            return json.loads(r.read().decode() or "{}")
    except urllib.error.HTTPError as e:
        raise Unavailable(f"Hedra said {e.code}: {e.read()[:300].decode(errors='ignore')}")
    except urllib.error.URLError as e:
        raise Unavailable(f"Hedra unreachable: {e.reason}")


def upload(path, key, http=_req):
    """POST /v3/files (multipart). Returns the file reference Hedra expects in inputs."""
    b = uuid.uuid4().hex
    mime = mimetypes.guess_type(str(path))[0] or "application/octet-stream"
    body = (f"--{b}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"{Path(path).name}\"\r\n"
            f"Content-Type: {mime}\r\n\r\n").encode() + Path(path).read_bytes() + f"\r\n--{b}--\r\n".encode()
    res = http(f"{API}/files", key, method="POST", raw=body, ctype=f"multipart/form-data; boundary={b}")
    if res.get("url"):
        return {"source": "url", "url": res["url"]}
    if res.get("asset_id") or res.get("id"):
        return {"source": "asset", "asset_id": res.get("asset_id") or res["id"]}
    raise Unavailable(f"Hedra upload gave no file reference: {str(res)[:200]}")


def payload(image_ref, audio_refs, boxes, prompt, aspect, resolution):
    inp = {"prompt": prompt or "natural talking, small head moves, blinking", "aspect_ratio": aspect,
           "resolution": resolution, "start_image": image_ref,
           "audio": audio_refs[0] if len(audio_refs) == 1 else audio_refs}
    if len(audio_refs) > 1:
        if len(boxes) != len(audio_refs):
            raise ValueError("give one --box per audio so each voice goes to the right face")
        inp["bounding_box_target"] = boxes
    return {"input": inp}


def quote(seconds, speakers=1):
    usd = round(USD_PER_SECOND * max(1.0, seconds), 2)
    return {"paid": True, "kind": "talk", "model": MODEL, "speakers": speakers, "estimated_usd": usd,
            "unit": f"about ${USD_PER_SECOND} per second (estimate)",
            "what": "Hedra Character-3 animates a portrait to the voice: lips, face, head and blinks; up to 4 speakers",
            "budget": advisor.allowed(usd)}


def run(body, key, http=_req, sleep=time.sleep, timeout=1800):
    sub = http(f"{API}/models/{MODEL}", key, body, "POST")
    job = sub.get("job_id")
    if not job:
        raise Unavailable(f"Hedra did not queue the job: {str(sub)[:200]}")
    t0 = time.time()
    while True:
        st = http(sub.get("status_url") or f"{API}/jobs/{job}/status", key)
        s = str(st.get("status", "")).upper()
        if s == "COMPLETED":
            res = http(sub.get("result_url") or f"{API}/jobs/{job}", key)
            for o in res.get("outputs") or []:
                if isinstance(o, dict) and o.get("url"):
                    return o["url"]
            raise Unavailable("Hedra returned no file")
        if s == "FAILED":
            raise Unavailable("Hedra job failed")
        if time.time() - t0 > timeout:
            raise Unavailable("Hedra job took too long")
        sleep(5)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    t = sub.add_parser("talk")
    t.add_argument("--image", required=True)
    t.add_argument("--audio", action="append", required=True)
    t.add_argument("--box", action="append", default=[], help="x,y of each speaker's face (0 to 1)")
    t.add_argument("--prompt", default="")
    t.add_argument("--aspect", default="9:16", choices=ASPECTS)
    t.add_argument("--resolution", default="720p", choices=("540p", "720p", "1080p"))
    t.add_argument("--out", required=True)
    t.add_argument("--profile")
    t.add_argument("--yes", action="store_true")
    x = ap.parse_args()
    if len(x.audio) > 4:
        sys.exit("Hedra takes up to 4 speakers")
    boxes = [[float(v) for v in b.split(",")] for b in x.box]
    secs = max(duration(a) or 10 for a in x.audio)
    q = quote(secs, len(x.audio))
    if not x.yes or q["budget"]["blocked"]:
        print(json.dumps(dict(q, status="quote only: show the price and ask the user"), ensure_ascii=False))
        return
    if q["budget"]["left"] < q["estimated_usd"]:
        sys.exit(json.dumps(dict(q, status="over the monthly cap: ask the user to raise it or skip")))
    key = os.environ.get("HEDRA_API_KEY")
    if not key:
        sys.exit("HEDRA_API_KEY is not set. Create a key in Hedra's developer console and set it on your computer, "
                 "or use the Hedra connector in Claude.")
    try:
        img = upload(x.image, key)
        auds = [upload(a, key) for a in x.audio]
        url = run(payload(img, auds, boxes, x.prompt, x.aspect, x.resolution), key)
    except (Unavailable, ValueError) as e:
        sys.exit(f"paid route failed, nothing more charged: {e}")
    out = Path(x.out)
    out.mkdir(parents=True, exist_ok=True)
    dest = out / f"hedra-{time.strftime('%H%M%S')}.mp4"
    urllib.request.urlretrieve(url, dest)
    total = advisor.add_spend(q["estimated_usd"], f"hedra {MODEL}", x.profile)
    meta = dict(q, status="done", file=str(dest), spent_this_month=total, ai_label=True)
    Path(str(dest) + ".ai.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1))
    print(json.dumps(meta, ensure_ascii=False))


if __name__ == "__main__":
    main()
