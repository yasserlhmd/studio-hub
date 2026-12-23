#!/usr/bin/env python3
"""Plan and check posts that go out through the user's Buffer account (its Claude connector).

This script never talks to Buffer and never needs a key. It turns an approved post pack into the exact
create_post arguments, refuses what must not go out, and reads back what Buffer says afterwards.
Claude makes the connector calls.

  buffer_post.py plan PACK.json [--now ISO] [--queue-limit 10]
  buffer_post.py verify POST.json [--caption TEXT]

PACK.json
  {"brief_id": "b1", "approved": true, "slot": "2026-12-27T20:30:00+03:00", "ai_generated": false,
   "accounts": {"tiktok": "<Buffer channel id linked to this profile>"},
   "channels": {"tiktok": {"caption": "...", "files": ["reel.mp4"], "alt": [], "title": "", "thread": [],
                           "first_comment": "", "story": false, "board_id": "", "link": "", "category_id": ""}},
   "assets": {"reel.mp4": "<Buffer asset id, once uploaded and ready>"},
   "links": {},                       channels already published for this brief
   "buffer_channels": [{"id", "service", "name"}],                from list_channels
   "buffer_posts": [{"id", "channelId", "status", "text"}]}       from list_posts: drafts, scheduled, sending, last 7 days sent
"""
import argparse
import json
import re
import sys
import unicodedata
from datetime import datetime, timezone
from pathlib import Path

# Buffer's published limits (developers.buffer.com, December 2026).
LIMITS = {"facebook": 5000, "instagram": 2200, "x": 280, "linkedin": 3000, "pinterest": 500, "threads": 500,
          "bluesky": 300, "youtube": 5000, "tiktok": 4000, "mastodon": 500}
TIKTOK_VIDEO_LIMIT = 2200
TITLE_LIMITS = {"youtube": 100, "pinterest": 100, "tiktok": 90}
SERVICE = {"x": {"x", "twitter"}}
VIDEO = {".mp4", ".mov", ".m4v", ".avi", ".webm"}
IMAGE = {".jpg", ".jpeg", ".jfif", ".png", ".webp", ".heic", ".heif", ".hif", ".avif", ".gif"}
NEEDS_MEDIA = {"tiktok", "instagram", "youtube", "pinterest"}
THREADS = {"x", "threads", "bluesky", "mastodon"}
WAITING = {"scheduled", "sending"}


class BufferPlanError(Exception):
    """The whole pack must not go out."""


def kind(name):
    ext = Path(str(name)).suffix.lower()
    return "video" if ext in VIDEO else "image" if ext in IMAGE else "document" if ext == ".pdf" else None


def _x_length(text):
    text = re.sub(r"https?://\S+", "u" * 23, text)
    n, joined = 0, False
    for ch in text:
        c = ord(ch)
        if c == 0x200D:
            joined = True
        elif c in (0xFE0E, 0xFE0F) or 0x1F3FB <= c <= 0x1F3FF:
            continue
        elif joined:
            joined = False
        else:
            light = c <= 4351 or 8192 <= c <= 8205 or 8208 <= c <= 8223 or 8242 <= c <= 8247
            n += 1 if light else 2
    return n


def length(text, channel):
    """Count a caption the way Buffer counts it for that network."""
    if channel == "x":
        return _x_length(text)
    if channel == "threads":
        return len(text)
    if channel == "bluesky":
        return sum(1 for c in text if not unicodedata.combining(c) and ord(c) not in (0x200D, 0xFE0F))
    if channel == "linkedin":
        text = re.sub(r"https?://\S+", "u" * 24, text)
    n = len(text.encode("utf-16-le")) // 2
    return n + text.count("\n") if channel == "instagram" else n


def same(a, b):
    def norm(t):
        return re.sub(r"\s+", " ", unicodedata.normalize("NFC", t or "")).strip()
    return norm(a) == norm(b)


def when(value):
    try:
        t = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        raise BufferPlanError(f"the posting time is not a date: {value}")
    if t.tzinfo is None:
        raise BufferPlanError("the posting time needs its UTC offset, for example +03:00")
    return t


def metadata(channel, c, kinds, ai, media=()):
    video, title = "video" in kinds, c.get("title") or ""
    if channel == "tiktok":
        m = {"isAiGenerated": ai}
        if title and not video:
            m["title"] = title
        return {"tiktok": m}
    if channel == "instagram":
        story = bool(c.get("story"))
        m = {"type": "story" if story else "reel" if video and len(kinds) == 1 else "post",
             "shouldShareToFeed": not story, "isAiGenerated": ai}
        if c.get("first_comment") and not story:
            m["firstComment"] = c["first_comment"]
        return {"instagram": m}
    if channel == "youtube":
        return {"youtube": {"title": title, "categoryId": str(c.get("category_id") or "22"),
                            "type": "regularVideo" if c.get("long") else "short",
                            "privacy": "public", "madeForKids": bool(c.get("made_for_kids")), "isAiGenerated": ai}}
    if channel == "pinterest":
        m = {"boardServiceId": c["board_id"]}
        m.update({k: v for k, v in (("title", title), ("url", c.get("link"))) if v})
        return {"pinterest": m}
    if channel == "facebook":
        m = {"type": "story" if c.get("story") else "reel" if video else "post", "annotations": []}
        if c.get("first_comment") and m["type"] == "post":  # Buffer rejects it on reels and stories
            m["firstComment"] = c["first_comment"]
        return {"facebook": m}
    if channel == "linkedin":
        return {"linkedin": {"firstComment": c["first_comment"]}} if c.get("first_comment") else {}
    if channel in THREADS:
        m = {"isAiGenerated": ai} if channel == "x" else {}
        if c.get("thread"):
            # the thread list is what gets published, so its first item repeats the caption and carries the media
            m["thread"] = [{"text": c.get("caption", ""), "assets": list(media)}] + [
                {"text": t, "assets": []} for t in c["thread"]]
        return {"twitter" if channel == "x" else channel: m} if m else {}
    return {}


def problem(channel, c, kinds, files):
    """Why this channel's post would fail or look wrong, in plain words; None when it is fine."""
    unknown = [f for f, k in zip(files, kinds) if k is None]
    if unknown:
        return f"Buffer does not take this file type: {unknown[0]}"
    if channel in NEEDS_MEDIA and not files:
        return "needs a picture or a video"
    if "document" in kinds and channel != "linkedin":
        return "PDF posts are for LinkedIn only"
    if channel == "youtube" and kinds != ["video"]:
        return "needs exactly one video"
    if channel == "tiktok" and "video" in kinds and len(kinds) != 1:
        return "one video, or pictures only"
    if channel == "youtube" and not c.get("title"):
        return "needs a title"
    if channel == "pinterest" and not c.get("board_id"):
        return "needs a board"
    title = c.get("title") or ""
    if channel in TITLE_LIMITS and length(title, channel) > TITLE_LIMITS[channel]:
        return f"the title is longer than {TITLE_LIMITS[channel]} characters"
    if channel == "youtube" and re.search(r"[<>]", title + (c.get("caption") or "")):
        return "YouTube does not accept < or > in the title or description"
    cap = TIKTOK_VIDEO_LIMIT if channel == "tiktok" and "video" in kinds else LIMITS[channel]
    for text in [c.get("caption") or ""] + list(c.get("thread") or []):
        n = length(text, channel)
        if n > cap:
            return f"the caption is {n} characters; the limit is {cap}"
    if not files and not (c.get("caption") or "").strip():
        return "there is nothing to post"
    if c.get("thread") and channel not in THREADS:
        return "threads are not possible on this channel"
    return None


def plan(pack, now=None, queue_limit=10):
    """Return {"calls", "uploads", "skipped", "ready"}. Raises when nothing in the pack may go out."""
    now = now or datetime.now(timezone.utc)
    if pack.get("approved") is not True:
        raise BufferPlanError("this post is not approved yet; approve its final version first")
    if pack.get("on_hold"):
        raise BufferPlanError(f"this post is on hold ({pack['on_hold']})")
    if not pack.get("slot"):
        raise BufferPlanError("the post pack has no posting time (slot)")
    slot = when(pack["slot"])
    if slot <= now:
        raise BufferPlanError("the posting time has passed; choose a new one")
    linked, assets = pack.get("accounts") or {}, pack.get("assets") or {}
    known = {str(b.get("id")): b for b in pack.get("buffer_channels") or []}
    posts = pack.get("buffer_posts") or []
    calls, uploads, skipped = [], [], []

    for channel, c in (pack.get("channels") or {}).items():
        def skip(why, **extra):
            skipped.append({"channel": channel, "why": why, **extra})

        files = list(c.get("files") or [])
        kinds = [kind(f) for f in files]
        cid = str(linked.get(channel) or "")
        box = known.get(cid)
        if (pack.get("links") or {}).get(channel):
            skip("already published")
            continue
        if channel not in LIMITS:
            skip("not a Buffer channel; keep it in the post pack")
            continue
        if not cid:
            skip("no Buffer channel is linked to this profile")
            continue
        if not box:
            skip("the linked Buffer channel was not found; reconnect it in Buffer")
            continue
        if str(box.get("service", "")).lower() not in SERVICE.get(channel, {channel}):
            skip(f"the linked Buffer channel is {box.get('service')}, not {channel}")
            continue
        if box.get("isDisconnected") or box.get("isLocked"):
            skip("the channel is disconnected or locked in Buffer; fix it there first")
            continue
        why = problem(channel, c, kinds, files)
        if why:
            skip(why)
            continue
        mine = [p for p in posts if str(p.get("channelId")) == cid]
        twin = next((p for p in mine if p.get("status") != "error" and same(p.get("text"), c.get("caption"))
                     and (c.get("caption") or "").strip()), None)
        if twin:
            skip("the same caption is already in Buffer", post_id=twin.get("id"), status=twin.get("status"))
            continue
        if queue_limit and sum(p.get("status") in WAITING for p in mine) >= queue_limit:
            skip(f"Buffer already holds {queue_limit} waiting posts for this channel (the free plan's limit)")
            continue
        missing = [f for f in files if f not in assets]
        uploads += [f for f in missing if f not in uploads]
        if missing:
            continue
        alts = list(c.get("alt") or [])
        media = []
        for i, (f, k) in enumerate(zip(files, kinds)):
            item = {"id": assets[f]}
            if k == "image" and i < len(alts) and alts[i]:
                item["metadata"] = {"altText": alts[i]}
            media.append({k: item})
        call = {"channelId": cid, "schedulingType": "automatic", "mode": "customScheduled",
                "dueAt": slot.isoformat(), "text": c.get("caption") or ""}
        if media:
            call["assets"] = media
        meta = metadata(channel, c, kinds, bool(pack.get("ai_generated")), media)
        if meta:
            call["metadata"] = meta
        calls.append({"channel": channel, "account": box.get("name"), "create_post": call})
    return {"ready": bool(calls) and not uploads, "calls": calls, "uploads": uploads, "skipped": skipped}


def verify(post, caption=None):
    """What a get_post answer means. Buffer's "sent" is a claim, so a sent post still needs its link opened."""
    status, link = str(post.get("status") or "").lower(), post.get("externalLink")
    out = {"post_id": post.get("id"), "buffer_status": status, "link": link}
    if caption is not None:
        out["caption_ok"] = same(post.get("text"), caption)
    if status == "error":
        err = post.get("error") or {}
        why = err.get("message") if isinstance(err, dict) else str(err)
        return {**out, "live": "failed", "why": why or "Buffer gave no reason"}
    if status in ("draft", "needs_approval"):
        return {**out, "live": "waiting_user", "why": "it is a draft in Buffer and will not go out by itself"}
    if status in WAITING:
        return {**out, "live": None, "why": "not out yet; check again after the posting time"}
    if status == "sent" and post.get("schedulingType") == "notification":
        return {**out, "live": "waiting_user", "why": "Buffer only sent a reminder; someone has to post it"}
    if status == "sent" and not link:
        return {**out, "live": None, "why": "Buffer says sent but gives no link; look at the account's latest posts"}
    if status == "sent":
        return {**out, "live": None, "why": "open the link: it must be public and show the caption"}
    return {**out, "live": None, "why": f"unknown Buffer status: {status or 'none'}"}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("plan")
    p.add_argument("pack")
    p.add_argument("--now", help="ISO time with offset, for tests")
    p.add_argument("--queue-limit", type=int, default=10, help="waiting posts per channel; 0 for paid plans")
    v = sub.add_parser("verify")
    v.add_argument("post")
    v.add_argument("--caption")
    a = ap.parse_args(argv)
    try:
        data = json.loads(Path(a.pack if a.cmd == "plan" else a.post).read_text(encoding="utf-8"))
        out = plan(data, when(a.now) if a.now else None, a.queue_limit) if a.cmd == "plan" else verify(data, a.caption)
    except (BufferPlanError, OSError, json.JSONDecodeError) as e:
        print(json.dumps({"error": str(e)}, ensure_ascii=False))
        return 1
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
