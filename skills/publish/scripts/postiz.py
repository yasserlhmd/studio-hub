#!/usr/bin/env python3
"""Optional: put approved Content Studio posts on a Postiz calendar (free, open source, self-hosted).

Postiz is never needed for posting; it is for people who want a team calendar view.
Settings come from the environment, never from files in the plugin:
  POSTIZ_URL      the public API base, for example https://postiz.example.com/api/public/v1
                  (Postiz Cloud: https://api.postiz.com/public/v1)
  POSTIZ_API_KEY  from Postiz > Settings > Public API

Commands:
  postiz.py integrations                       list connected channels (id, platform, name)
  postiz.py push PACK.json [--dry-run]         schedule one approved post pack

PACK.json: {"brief_id": "...", "approved": true, "slot": "<iso>",
            "channels": {"instagram": {"caption": "...", "files": ["slide1.png", ...]}, ...}}
Only standard library; https only (http allowed for localhost).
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

MAX_FILES = 10


class PostizError(Exception):
    pass


def base_url():
    url = os.environ.get("POSTIZ_URL", "").rstrip("/")
    if not url:
        raise PostizError("POSTIZ_URL is not set (your instance's public API base, ending in /public/v1)")
    local = url.startswith(("http://localhost", "http://127.0.0.1"))
    if not (url.startswith("https://") or local):
        raise PostizError("POSTIZ_URL must use https (http only for localhost)")
    return url


def key():
    k = os.environ.get("POSTIZ_API_KEY", "").strip()
    if not k:
        raise PostizError("POSTIZ_API_KEY is not set (Postiz > Settings > Public API)")
    return k


def call(method, path, body=None, headers=None, retries=1):
    req = urllib.request.Request(base_url() + path, data=body, method=method)
    req.add_header("Authorization", key())  # Postiz expects the bare key, no "Bearer"
    for h, v in (headers or {}).items():
        req.add_header(h, v)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            raw = r.read()
            return json.loads(raw) if raw else {}
    except urllib.error.HTTPError as e:
        if e.code == 429:
            raise PostizError("Postiz rate limit reached (about 90 posts per hour on self-hosted). Try again later; nothing was retried.")
        if e.code in (401, 403):
            raise PostizError("Postiz refused the API key. Check POSTIZ_API_KEY.")
        if e.code >= 500 and retries > 0:
            time.sleep(2)
            return call(method, path, body, headers, retries - 1)
        raise PostizError(f"Postiz answered {e.code}: {e.read()[:300].decode('utf-8', 'replace')}")
    except urllib.error.URLError as e:
        raise PostizError(f"Cannot reach Postiz at {base_url()}: {e.reason}")


def integrations():
    data = call("GET", "/integrations")
    items = data if isinstance(data, list) else data.get("integrations", [])
    return [{"id": i.get("id"), "platform": i.get("identifier") or i.get("providerIdentifier") or i.get("type"),
             "name": i.get("name"), "disabled": bool(i.get("disabled"))} for i in items]


def upload(path):
    p = Path(path)
    if not p.is_file():
        raise PostizError(f"file not found: {path}")
    boundary = uuid.uuid4().hex
    ctype = mimetypes.guess_type(p.name)[0] or "application/octet-stream"
    body = (f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"{p.name}\"\r\n"
            f"Content-Type: {ctype}\r\n\r\n").encode() + p.read_bytes() + f"\r\n--{boundary}--\r\n".encode()
    res = call("POST", "/upload", body, {"Content-Type": f"multipart/form-data; boundary={boundary}"})
    if not res.get("id") or not res.get("path"):
        raise PostizError(f"upload of {p.name} returned no id/path")
    return {"id": res["id"], "path": res["path"]}


def build(pack, chans, uploader=upload):
    """Return the Postiz create-post body for an approved pack. chans: platform -> integration."""
    if pack.get("approved") is not True:
        raise PostizError("this post is not approved yet; approve it in Content Studio first")
    if not pack.get("slot"):
        raise PostizError("the post pack has no posting time (slot)")
    posts, missing = [], []
    for platform, c in (pack.get("channels") or {}).items():
        integ = chans.get(platform)
        if not integ:
            missing.append(platform)
            continue
        files = list(c.get("files") or [])[:MAX_FILES]
        posts.append({"integration": {"id": integ["id"]},
                      "value": [{"content": c.get("caption", ""), "image": [uploader(f) for f in files]}],
                      "settings": {"__type": integ["platform"]}})
    if not posts:
        raise PostizError("none of this post's channels are connected in Postiz: " + ", ".join(missing))
    return {"type": "schedule", "date": pack["slot"], "shortLink": False, "tags": [], "posts": posts}, missing


def push(pack_path, dry_run=False):
    pack = json.loads(Path(pack_path).read_text(encoding="utf-8"))
    base = Path(pack_path).parent
    for c in (pack.get("channels") or {}).values():
        c["files"] = [str((base / f) if not Path(f).is_absolute() else Path(f)) for f in c.get("files") or []]
    chans = {i["platform"]: i for i in integrations() if not i["disabled"] and i["platform"]}
    up = (lambda f: {"id": "dry-run", "path": f}) if dry_run else upload
    body, missing = build(pack, chans, up)
    if dry_run:
        return {"dry_run": True, "body": body, "skipped_channels": missing}
    res = call("POST", "/posts", json.dumps(body).encode(), {"Content-Type": "application/json"})
    return {"scheduled": True, "postiz": res, "skipped_channels": missing}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("integrations")
    p = sub.add_parser("push")
    p.add_argument("pack")
    p.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    try:
        out = integrations() if a.cmd == "integrations" else push(a.pack, a.dry_run)
    except PostizError as e:
        print(json.dumps({"error": str(e)}, ensure_ascii=False))
        return 1
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
