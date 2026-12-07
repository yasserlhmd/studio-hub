#!/usr/bin/env python3
"""Live updates inside an open chat: use the newest released Content Studio without starting a new chat.

  python3 install/live.py ensure           newest release folder for this chat, as JSON {"root", "version", "live"}
  python3 install/live.py path skills/qa/scripts/qa.py      the file to use (newest release if newer, else installed)
  python3 install/live.py run skills/qa/scripts/qa.py --help  run a script from the newest release

Why: a chat loads the plugin once, when it starts. Projects keep long chats open, so a new version would not
reach them. This fetches the newest *release* (a vX.Y.Z tag, made only after the release checks passed on
GitHub) into ~/.cache/content-studio/releases/<version>, checks its plugin.json matches the tag, and points the
rest of the chat at it. Only tags from the official repository are used, never an unreleased branch.
Offline, blocked, or turned off (CS_LIVE=0, or settings/studio.live_updates false): the installed copy is used.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = "https://github.com/yasserlhmd/studio-hub"
TARBALL = "https://codeload.github.com/yasserlhmd/studio-hub/tar.gz/refs/tags/{tag}"
HOME = Path(os.environ.get("CS_HOME", Path.home() / ".cache" / "content-studio")) / "releases"
TAG = re.compile(r"refs/tags/v(\d+)\.(\d+)\.(\d+)$")


def parse(v):
    return tuple(int(x) for x in re.findall(r"\d+", str(v))[:3]) or (0,)


def installed():
    return json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))["version"]


def newest_tag(ls=None):
    """Highest vX.Y.Z tag on the official repository (git over https, no account needed)."""
    out = ls() if ls else subprocess.run(["git", "ls-remote", "--tags", REPO], capture_output=True, text=True,
                                         timeout=15, check=True).stdout
    tags = [tuple(int(x) for x in m.groups()) for m in (TAG.search(line) for line in out.splitlines()) if m]
    return ".".join(map(str, max(tags))) if tags else None


def fetch(version, dest, clone=None):
    tag = f"v{version}"
    tmp = Path(tempfile.mkdtemp(prefix="cs-live-"))
    try:
        if clone:
            clone(tag, tmp / "src")
        else:
            try:
                subprocess.run(["git", "clone", "-q", "--depth", "1", "--branch", tag, REPO, str(tmp / "src")],
                               check=True, timeout=120, capture_output=True)
            except (OSError, subprocess.SubprocessError):
                tgz = tmp / "src.tgz"
                urllib.request.urlretrieve(TARBALL.format(tag=tag), tgz)
                with tarfile.open(tgz) as t:
                    t.extractall(tmp / "x", filter="data")
                shutil.move(str(next((tmp / "x").iterdir())), str(tmp / "src"))
        got = json.loads((tmp / "src" / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))["version"]
        if got != version:
            raise RuntimeError(f"release {tag} says version {got}")
        shutil.rmtree(tmp / "src" / ".git", ignore_errors=True)
        dest.parent.mkdir(parents=True, exist_ok=True)
        if dest.exists():
            shutil.rmtree(dest)
        shutil.move(str(tmp / "src"), str(dest))
        return dest
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def enabled():
    return os.environ.get("CS_LIVE", "1").lower() not in ("0", "false", "off", "no")


def ensure(ls=None, clone=None):
    inst = installed()
    base = {"root": str(ROOT), "version": inst, "live": False}
    if not enabled():
        return dict(base, note="live updates are off")
    try:
        new = newest_tag(ls)
    except Exception as e:
        return dict(base, note=f"could not reach GitHub: {str(e)[:80]}")
    if not new or parse(new) <= parse(inst):
        return base
    dest = HOME / new
    if not (dest / ".claude-plugin" / "plugin.json").exists():
        try:
            fetch(new, dest, clone)
        except Exception as e:
            return dict(base, note=f"could not fetch v{new}: {str(e)[:80]}")
    for old in HOME.glob("*"):  # keep the cache small: only the newest release
        if old != dest and old.is_dir():
            shutil.rmtree(old, ignore_errors=True)
    return {"root": str(dest), "version": new, "live": True, "installed": inst,
            "note": f"using released v{new} for this chat; read skills and run scripts from root"}


def resolve(rel, state=None):
    state = state or ensure()
    p = Path(state["root"]) / rel
    return p if p.exists() else ROOT / rel


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] not in ("ensure", "path", "run"):
        print(__doc__)
        return 2
    cmd, rest = argv[0], argv[1:]
    if cmd == "ensure":
        print(json.dumps(ensure(), ensure_ascii=False))
        return 0
    if not rest:
        print("give a file path relative to the plugin folder")
        return 2
    target = resolve(rest[0])
    if cmd == "path":
        print(target)
        return 0
    return subprocess.run([sys.executable, str(target), *rest[1:]]).returncode


if __name__ == "__main__":
    sys.exit(main())
