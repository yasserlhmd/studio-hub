#!/usr/bin/env python3
"""Check every Hugging Face Space the plugin uses: running, and usable as an MCP tool.

Spaces change: some stop running, some stop offering MCP (the Hugging Face connector then
disables them). Run this before a release or when a route fails:  python3 install/check_spaces.py
Exit code 1 if a Space listed for the connector is down or no longer MCP-ready.
"""
import json
import sys
import urllib.request

# (space, job, needs MCP for the connector route)
SPACES = [
    ("ResembleAI/Chatterbox-Multilingual-TTS", "cloned voice (script route; MCP call fails as of 2026-12-05)", False),
    ("oddadmix/lahgtna-chatterbox-demo", "Arabic dialect voice (script route; MCP call fails as of 2026-12-05)", False),
    ("anwar-dev/bayan-arabic-tts", "Arabic narrator voice (chain with X-VC for your own voice)", True),
    ("hugging-apps/x-vc-voice-conversion", "voice change, same words", True),
    ("hugging-apps/meanvc2-voice-conversion", "voice change, second option", True),
    ("hugging-apps/leaptalk-talking-head", "talking photo with lip sync", True),
    ("fffiloni/LatentSync", "lip sync on a video", True),
    ("prithivMLmods/Flux.2-Klein-Edit-Ultra-Fast", "character in new pictures", True),
    ("akhaliq/Qwen-Image-Edit-2511-LoRAs-Fast", "character from new angles", True),
    ("zerogpu-aoti/wan2-2-fp8da-aoti-faster", "short video from a picture", True),
    ("evalstate/flux1_schnell", "quick AI images", True),
    ("Plachta/Seed-VC", "voice change (script route only, not MCP)", False),
    ("black-forest-labs/FLUX.1-schnell", "AI images (script route only, not MCP)", False),
]


def info(space, fetch=None):
    fetch = fetch or (lambda u: json.loads(urllib.request.urlopen(urllib.request.Request(
        u, headers={"User-Agent": "content-studio-check"}), timeout=20).read()))
    try:
        d = fetch(f"https://huggingface.co/api/spaces/{space}")
    except Exception as e:
        return {"space": space, "running": False, "mcp": False, "error": str(e)[:80]}
    return {"space": space, "running": (d.get("runtime") or {}).get("stage") == "RUNNING",
            "mcp": "mcp-server" in (d.get("tags") or [])}


def check(fetch=None):
    rows, bad = [], []
    for space, job, need_mcp in SPACES:
        r = dict(info(space, fetch), job=job, connector=need_mcp)
        r["ok"] = r["running"] and (r["mcp"] or not need_mcp)
        rows.append(r)
        if not r["ok"]:
            bad.append(space)
    return rows, bad


def main():
    rows, bad = check()
    for r in rows:
        print(f"{'ok ' if r['ok'] else 'BAD'} {r['space']:45} running={r['running']} mcp={r['mcp']}  {r['job']}")
    print("\nAdd these on huggingface.co/settings/mcp (Spaces tools):")
    for r in rows:
        if r["connector"] and r["ok"]:
            print("  " + r["space"])
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
