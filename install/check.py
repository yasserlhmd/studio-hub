#!/usr/bin/env python3
"""Content Studio setup check. Run on your computer:  python3 install/check.py [--install] [--models]

  (no flags)  report what is installed and what is missing
  --install   install the missing Python packages and the Chromium browser for Playwright
  --models    pre-download the speech model (small), the cutout model and the default voices,
              so later steps work offline
  --json      print the result as JSON (used by the setup skill), including which download hosts are reachable
Nothing here is required to use Content Studio inside Claude; it makes the video, caption,
voice and cutout tools available on your own machine too.
"""
import argparse
import importlib.util
import platform
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKGS = [  # (import name, pip name, what for, required)
    ("playwright", "playwright", "slides, stories, PDFs", True),
    ("PIL", "pillow", "images and previews", True),
    ("pptx", "python-pptx", "editable decks", True),
    ("pypdf", "pypdf", "PDF checks", True),
    ("fontTools", "fonttools", "fonts for captions", True),
    ("faster_whisper", "faster-whisper", "captions from speech", False),
    ("rembg", "rembg[cpu]", "photo cutouts", False),
    ("cv2", "opencv-python-headless", "face-following crops", False),
    ("sherpa_onnx", "sherpa-onnx", "narrator voices, noise and music removal", False),
    ("piper", "piper-tts", "backup offline voiceover", False),
    ("gradio_client", "gradio_client", "free AI images and video", False),
    ("yt_dlp", "yt-dlp", "read public social posts to remix", False),
    ("kaggle", "kaggle", "free Kaggle GPU for voice clone, lip sync, images", False),
]
FREE_KEYS = {  # environment variable: (what it unlocks, where to get it free)
    "HF_TOKEN": ("your own Hugging Face GPU minutes (5 a day instead of 2 shared)", "huggingface.co > Settings > Access Tokens"),
    "GROQ_API_KEY": ("large Whisper for Arabic captions, 8 hours of audio a day", "console.groq.com > API Keys"),
    "KAGGLE_USERNAME": ("free GPU about 30 hours a week (with KAGGLE_API_TOKEN, or legacy KAGGLE_KEY)", "kaggle.com > Settings > API Tokens"),
    "CF_API_TOKEN": ("about 150 AI images a day (also needs CF_ACCOUNT_ID)", "dash.cloudflare.com > AI > Workers AI"),
}
FFMPEG_HINT = {
    "Linux": "Arch/CachyOS: sudo pacman -S ffmpeg   Debian/Ubuntu: sudo apt install ffmpeg   Fedora: sudo dnf install ffmpeg",
    "Darwin": "brew install ffmpeg   (Homebrew: https://brew.sh)",
    "Windows": "winget install Gyan.FFmpeg   then open a new terminal",
}


def has(mod):
    return importlib.util.find_spec(mod) is not None


def report():
    ok = True
    print(f"Python {platform.python_version()} on {platform.system()}")
    if sys.version_info < (3, 10):
        print("  ! Python 3.10 or newer is needed"); ok = False
    for tool in ("ffmpeg", "ffprobe"):
        p = shutil.which(tool)
        print(f"  {'ok ' if p else 'MISSING'} {tool}{'' if p else '   -> ' + FFMPEG_HINT.get(platform.system(), 'install FFmpeg')}")
        ok &= bool(p)
    for mod, pipname, why, req in PKGS:
        h = has(mod)
        tag = "ok " if h else ("MISSING" if req else "optional, not installed")
        print(f"  {tag} {pipname:24} {why}")
        if req and not h:
            ok = False
    import os
    for var, (what, where) in FREE_KEYS.items():
        print(f"  {'ok ' if os.environ.get(var) else 'optional, not set'} {var:24} {what}{'' if os.environ.get(var) else '   -> ' + where}")
    return ok


HOSTS = {  # host: what needs it
    "huggingface.co": "speech model, free voices, AI media",
    "github.com": "cutout model, face model, fonts",
    "registry.npmjs.org": "fonts",
    "pypi.org": "Python packages",
    "api.groq.com": "large-model captions (with a free key)",
    "www.kaggle.com": "free GPU runs (with a free account)",
    "commons.wikimedia.org": "free stock photos and video",
}


def reachable(host, timeout=6):
    import urllib.error
    import urllib.request
    try:
        urllib.request.urlopen(urllib.request.Request(f"https://{host}/", method="HEAD", headers={"User-Agent": "ContentStudio-check"}), timeout=timeout)
        return True
    except urllib.error.HTTPError:
        return True  # the host answered
    except Exception:
        return False


MARKETPLACE = "content-studio"
REPO = "yasserlhmd/studio-hub"


def install_source(root=None, home=None):
    """How this copy of Content Studio was installed, and whether new versions arrive by themselves.

    source: marketplace (added from yasserlhmd/studio-hub, can sync automatically), org (synced by an
    organization owner), file (uploaded .plugin or another catalog: no automatic updates), clone (a
    developer's checkout), or unknown. Claude can't see the "Sync automatically" switch itself.
    """
    import json
    import os
    root = Path(root or os.environ.get("CLAUDE_PLUGIN_ROOT") or Path(__file__).resolve().parents[1])
    home = Path(home or Path.home())
    res = {"source": "unknown", "marketplace": None, "auto_updates": None, "root": str(root)}
    meta = root.parent / f"{root.name}.meta.json"
    if meta.exists():  # claude.ai and the desktop app keep one per installed plugin
        try:
            m = json.loads(meta.read_text())
        except (OSError, ValueError):
            m = {}
        name, kind = m.get("marketplace_name"), str(m.get("marketplace_kind") or "")
        res["marketplace"] = name
        if name == MARKETPLACE:
            res.update(source="marketplace", auto_updates="if_sync_on")
        elif "org" in kind:
            res.update(source="org", auto_updates="org_sync")
        else:
            res.update(source="file", auto_updates=False)
        return res
    parts = root.parts
    if "cache" in parts and ".claude" in parts:  # Claude Code: ~/.claude/plugins/cache/<marketplace>/<plugin>/<version>
        i = parts.index("cache")
        name = parts[i + 1] if len(parts) > i + 1 else None
        res["marketplace"] = name
        known = home / ".claude" / "plugins" / "known_marketplaces.json"
        repo = None
        try:
            repo = json.loads(known.read_text()).get(name, {}).get("source", {}).get("repo")
        except (OSError, ValueError, AttributeError):
            pass
        if name == MARKETPLACE or repo == REPO:
            res.update(source="marketplace", auto_updates="if_sync_on")
        else:
            res.update(source="file", auto_updates=False)
        return res
    if (root / ".git").exists():
        res.update(source="clone", auto_updates=False)
    return res


def as_json(net=True):
    import json
    out = {"python": platform.python_version(), "system": platform.system(),
           "python_ok": sys.version_info >= (3, 10),
           "tools": {t: bool(shutil.which(t)) for t in ("ffmpeg", "ffprobe")},
           "packages": {pip: {"installed": has(mod), "required": req, "for": why} for mod, pip, why, req in PKGS},
           "keys": {k: bool(__import__("os").environ.get(k)) for k in FREE_KEYS},
           "hosts": {h: {"reachable": reachable(h) if net else None, "for": why} for h, why in HOSTS.items()}}
    out["install"] = install_source()
    out["ready"] = out["python_ok"] and all(out["tools"].values()) and all(v["installed"] for v in out["packages"].values() if v["required"])
    return json.dumps(out, indent=1)


def install():
    missing = [p for m, p, _, _ in PKGS if not has(m)]
    if missing:
        cmd = [sys.executable, "-m", "pip", "install", *missing]
        if platform.system() == "Linux" and not (sys.prefix != sys.base_prefix):
            print("note: not in a virtual environment; using --user. A venv is cleaner: python3 -m venv ~/.content-studio && source ~/.content-studio/bin/activate")
            cmd.insert(4, "--user")
        print("installing:", " ".join(missing))
        r = subprocess.run(cmd)
        if r.returncode != 0 and platform.system() == "Linux":
            print("retrying with --break-system-packages (Arch, CachyOS and Debian block system-wide pip)")
            subprocess.run(cmd + ["--break-system-packages"])
    subprocess.run([sys.executable, "-m", "playwright", "install", "chromium"])


def models():
    if has("faster_whisper"):
        print("speech model (small, about 500 MB)...")
        from faster_whisper import WhisperModel
        WhisperModel("small", device="cpu", compute_type="int8")
    if has("rembg"):
        print("cutout model (isnet-general-use, about 180 MB)...")
        from rembg import new_session
        new_session("isnet-general-use")
    if has("sherpa_onnx"):
        sys.path.insert(0, str(ROOT / "skills" / "voiceover" / "scripts"))
        import narrators
        for kind, what in (("tts", "narrator voices, 129 MB"), ("denoise", "noise and music removal, 11 MB")):
            print(f"{what}...")
            narrators.ensure(kind)
    if has("piper"):
        sys.path.insert(0, str(ROOT / "skills" / "voiceover" / "scripts"))
        import voiceover
        for v in ("ar_JO-kareem-medium", "en_US-lessac-medium"):
            print(f"voice {v}...")
            voiceover.ensure_voice(v)
    sys.path.insert(0, str(ROOT / "skills" / "production" / "scripts"))
    try:
        from fonts_ttf import ttf
        for f in ("Readex Pro", "IBM Plex Sans Arabic"):
            ttf(f, 700)
        print("caption fonts ready")
    except Exception as e:
        print("fonts skipped:", e)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--install", action="store_true")
    ap.add_argument("--models", action="store_true")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--no-network", action="store_true", help="with --json: skip the host checks")
    a = ap.parse_args()
    if a.install:
        install()
    if a.models:
        models()
    if a.json:
        print(as_json(net=not a.no_network))
        return
    ok = report()
    print("\nReady." if ok else "\nSome required pieces are missing (see above). Run with --install, and install FFmpeg.")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
