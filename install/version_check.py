#!/usr/bin/env python3
"""Is this chat running the latest Content Studio?

  python3 install/version_check.py            one JSON line: {"installed", "latest", "status", "say"}
  python3 install/version_check.py --say      only the line to tell the user ("" when up to date or unknown)

A chat loads the plugin once, when it starts. New versions reach new chats only, after the marketplace
syncs. This compares the copy this chat loaded with the latest version on GitHub (cached for 6 hours,
3 second timeout). Offline or blocked: status "unknown" and nothing to say. Never blocks the user's work.
"""
import argparse
import json
import os
import re
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LATEST_URL = "https://raw.githubusercontent.com/yasserlhmd/studio-hub/main/.claude-plugin/plugin.json"
CACHE = Path(os.environ.get("CS_HOME", Path.home() / ".cache" / "content-studio")) / "latest_version.json"
TTL = 6 * 3600

SAY = {
    "en": "Content Studio {latest} is out (installed: {installed}). Open chats switch to it by themselves (live updates). "
          "To install it for new chats sooner: Customize, Plugins, Check for updates on the Content Studio marketplace.",
    "ar": "صدرت نسخة جديدة من Content Studio ({latest})، والمثبتة {installed}. المحادثات المفتوحة تتحول لها تلقائياً. "
          "وعشان تتثبت للمحادثات الجديدة أسرع: Customize ثم Plugins ثم Check for updates على متجر Content Studio.",
}


def parse(v):
    return tuple(int(x) for x in re.findall(r"\d+", str(v))[:3]) or (0,)


def installed():
    return json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))["version"]


def latest(fetch=None, now=None):
    now = now or time.time()
    try:
        c = json.loads(CACHE.read_text())
        if now - c["at"] < TTL:
            return c["version"]
    except (OSError, ValueError, KeyError):
        pass

    def get():
        with urllib.request.urlopen(LATEST_URL, timeout=3) as r:
            return json.loads(r.read().decode())["version"]
    try:
        v = (fetch or get)()
    except Exception:
        return None
    try:
        CACHE.parent.mkdir(parents=True, exist_ok=True)
        CACHE.write_text(json.dumps({"at": now, "version": v}))
    except OSError:
        pass
    return v


def check(lang="en", fetch=None):
    inst, new = installed(), latest(fetch)
    if not new:
        return {"installed": inst, "latest": None, "status": "unknown", "say": ""}
    if parse(new) > parse(inst):
        return {"installed": inst, "latest": new, "status": "update",
                "say": SAY.get(lang, SAY["en"]).format(latest=new, installed=inst)}
    return {"installed": inst, "latest": new, "status": "current", "say": ""}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--lang", default="en", choices=sorted(SAY))
    ap.add_argument("--say", action="store_true")
    a = ap.parse_args(argv)
    r = check(a.lang)
    print(r["say"] if a.say else json.dumps(r, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
