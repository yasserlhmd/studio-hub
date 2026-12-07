#!/usr/bin/env python3
"""The content library: one tidy place for every video, the same in every chat.

  library.py --root LIB init [--lang ar]
  library.py --root LIB add SLUG --title "..." [--brief ID]
  library.py --root LIB plan SLUG --duration 64 --platforms instagram,tiktok,x,threads,telegram,snapchat,whatsapp
  library.py --root LIB put SLUG final.mp4 --platforms x,threads,telegram         (video: named for its platforms)
  library.py --root LIB put SLUG caption.txt --caption instagram                    (caption-instagram.txt)
  library.py --root LIB put SLUG alt.txt --alt          |   put SLUG steps.md --howto
  library.py --root LIB move SLUG --to approval|scheduled|published|production [--when 2026-12-08T07:30+03:00]
  library.py --root LIB archive SLUG
  library.py --root LIB index

Layout under LIB:
  1-in-production/  2-awaiting-approval/  3-approved-scheduled/  4-published/  archive/  LIBRARY.md
Each video has one folder (moves with its stage) holding the final files, captions, alt text, how to post,
and item.json. Nothing is ever deleted: a replaced file and a retired video go to archive/. LIBRARY.md is
rebuilt after every change.

File names say which platforms a file is made for: <slug>-<platforms>-<seconds>s.mp4, for example
slopaganda-x-threads-telegram-64s.mp4 and slopaganda-snapchat-whatsapp-59s.mp4. Platforms that need a
different size or length get their own file (`plan` lists them).
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

STAGES = {"production": "1-in-production", "approval": "2-awaiting-approval",
          "scheduled": "3-approved-scheduled", "published": "4-published"}
ARCHIVE = "archive"
LABELS = {
    "en": {"production": "In production", "approval": "Awaiting your approval", "scheduled": "Approved and scheduled",
           "published": "Published", "title": "Content library", "cols": ["Video", "When", "Files", "Folder"],
           "none": "Nothing here yet.", "updated": "Updated"},
    "ar": {"production": "قيد الإنتاج", "approval": "بانتظار اعتمادك", "scheduled": "معتمد ومجدول",
           "published": "منشور", "title": "مكتبة المحتوى", "cols": ["الفيديو", "الموعد", "الملفات", "المجلد"],
           "none": "لا شيء هنا بعد.", "updated": "آخر تحديث"},
}
# Vertical video per platform: canvas and the longest clip worth posting there (seconds).
VIDEO = {
    "instagram": ("1080x1920", 180), "facebook": ("1080x1920", 90), "tiktok": ("1080x1920", 600),
    "youtube": ("1080x1920", 180), "x": ("1080x1920", 140), "threads": ("1080x1920", 300),
    "linkedin": ("1080x1920", 600), "telegram": ("1080x1920", 3600), "snapchat": ("1080x1920", 60),
    "whatsapp": ("1080x1920", 60),
}
ORDER = list(VIDEO)
ALIAS = {"ig": "instagram", "fb": "facebook", "yt": "youtube", "shorts": "youtube", "twitter": "x", "wa": "whatsapp",
         "snap": "snapchat", "tg": "telegram", "li": "linkedin"}


def slugify(s):
    s = re.sub(r"[^\w]+", "-", str(s).strip().lower(), flags=re.U).strip("-")
    return s or "video"


def platforms(arg):
    out = []
    for p in re.split(r"[,\s]+", arg or ""):
        p = ALIAS.get(p.strip().lower(), p.strip().lower())
        if p and p not in out:
            out.append(p)
    return sorted(out, key=lambda p: ORDER.index(p) if p in ORDER else len(ORDER))


def video_name(slug, plats, seconds, ext="mp4"):
    return f"{slugify(slug)}-{'-'.join(platforms(','.join(plats)))}-{int(round(seconds))}s.{ext.lstrip('.')}"


def plan(slug, duration, plats):
    """Which files to make: platforms with the same canvas and length share one file."""
    groups = {}
    for p in platforms(",".join(plats)):
        size, cap = VIDEO.get(p, ("1080x1920", duration))
        secs = int(min(duration, cap - 1 if duration >= cap else duration))
        groups.setdefault((size, secs), []).append(p)
    return [{"file": video_name(slug, ps, secs), "platforms": ps, "size": size, "seconds": secs,
             "cut": secs < int(round(duration))} for (size, secs), ps in groups.items()]


def duration_of(path):
    try:
        out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                             capture_output=True, text=True, timeout=30).stdout.strip()
        return float(out)
    except (OSError, ValueError, subprocess.SubprocessError):
        return None


class Library:
    def __init__(self, root, lang=None):
        self.root = Path(root).expanduser()
        cfg = self.root / ".library.json"
        self.cfg = json.loads(cfg.read_text(encoding="utf-8")) if cfg.exists() else {"lang": lang or "en"}
        if lang:
            self.cfg["lang"] = lang

    def init(self):
        for d in list(STAGES.values()) + [ARCHIVE]:
            (self.root / d).mkdir(parents=True, exist_ok=True)
        (self.root / ".library.json").write_text(json.dumps(self.cfg, ensure_ascii=False), encoding="utf-8")
        return self.index()

    def find(self, slug):
        for stage, d in STAGES.items():
            p = self.root / d / slugify(slug)
            if p.is_dir():
                return stage, p
        return None, None

    def meta(self, folder):
        f = folder / "item.json"
        return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}

    def save_meta(self, folder, m):
        m["updated"] = time.strftime("%Y-%m-%dT%H:%M:%S")
        (folder / "item.json").write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")

    def add(self, slug, title=None, brief=None):
        self.init()
        stage, folder = self.find(slug)
        if not folder:
            folder = self.root / STAGES["production"] / slugify(slug)
            folder.mkdir(parents=True)
        m = self.meta(folder)
        m.update({k: v for k, v in {"slug": slugify(slug), "title": title or m.get("title") or slug, "brief": brief}.items() if v})
        m.setdefault("created", time.strftime("%Y-%m-%dT%H:%M:%S"))
        m.setdefault("history", []).append({"at": time.strftime("%Y-%m-%dT%H:%M:%S"), "stage": stage or "production"})
        self.save_meta(folder, m)
        self.index()
        return folder

    def _archive_file(self, slug, f):
        dest = self.root / ARCHIVE / slugify(slug) / f"{time.strftime('%Y%m%d-%H%M%S')}-{f.name}"
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(f), str(dest))
        return dest

    def put(self, slug, src, plats=None, caption=None, alt=False, howto=False, seconds=None):
        stage, folder = self.find(slug)
        if not folder:
            folder = self.add(slug)
        src = Path(src)
        if caption:
            name = f"caption-{platforms(caption)[0] if platforms(caption) else slugify(caption)}.txt"
        elif alt:
            name = "alt-text.txt"
        elif howto:
            name = "how-to-post.md"
        elif plats:
            secs = seconds or duration_of(src)
            if secs is None:
                raise SystemExit("could not read the video length; pass --seconds")
            name = video_name(slug, platforms(plats), secs, src.suffix or ".mp4")
        else:
            name = src.name
        dest = folder / name
        replaced = None
        if dest.exists() and dest.resolve() != src.resolve():
            replaced = self._archive_file(slug, dest)
        # an older cut for the same platforms under another length is replaced too
        if plats:
            stem = f"{slugify(slug)}-{'-'.join(platforms(plats))}-"
            for old in folder.glob(stem + "*s" + (src.suffix or ".mp4")):
                if old.name != name and re.fullmatch(re.escape(stem) + r"\d+s" + re.escape(src.suffix or ".mp4"), old.name):
                    replaced = self._archive_file(slug, old)
        shutil.copy2(str(src), str(dest))
        m = self.meta(folder)
        files = [f for f in m.get("files", []) if f.get("name") != name and (folder / f.get("name", "")).exists()]
        files.append({"name": name, "platforms": platforms(plats) if plats else ([platforms(caption)[0]] if caption and platforms(caption) else []),
                      "kind": "caption" if caption else "alt" if alt else "howto" if howto else "video" if plats else "file"})
        m["files"] = files
        self.save_meta(folder, m)
        self.index()
        return {"file": str(dest), "archived": str(replaced) if replaced else None}

    def move(self, slug, to, when=None):
        if to not in STAGES:
            raise SystemExit(f"stage must be one of {', '.join(STAGES)}")
        stage, folder = self.find(slug)
        if not folder:
            raise SystemExit(f"no video {slug} in the library")
        dest = self.root / STAGES[to] / folder.name
        if folder != dest:
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(folder), str(dest))
        m = self.meta(dest)
        if when:
            m["scheduled" if to in ("scheduled", "approval") else "posted" if to == "published" else "when"] = when
        m.setdefault("history", []).append({"at": time.strftime("%Y-%m-%dT%H:%M:%S"), "stage": to})
        self.save_meta(dest, m)
        self.index()
        return dest

    def archive(self, slug):
        stage, folder = self.find(slug)
        if not folder:
            raise SystemExit(f"no video {slug} in the library")
        dest = self.root / ARCHIVE / slugify(slug) / f"retired-{time.strftime('%Y%m%d-%H%M%S')}"
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(folder), str(dest))
        self.index()
        return dest

    def index(self):
        lab = LABELS.get(self.cfg.get("lang"), LABELS["en"])
        lines = [f"# {lab['title']}", "", f"{lab['updated']}: {time.strftime('%Y-%m-%d %H:%M')}", ""]
        for stage, d in STAGES.items():
            items = sorted((p for p in (self.root / d).glob("*") if p.is_dir()), key=lambda p: p.name) if (self.root / d).exists() else []
            lines += [f"## {lab[stage]} ({len(items)})", ""]
            if not items:
                lines += [lab["none"], ""]
                continue
            lines += ["| " + " | ".join(lab["cols"]) + " |", "|---|---|---|---|"]
            for p in items:
                m = self.meta(p)
                when = m.get("posted") or m.get("scheduled") or ""
                vids = [f["name"] for f in m.get("files", []) if f.get("kind") == "video"]
                cell = "<br>".join(vids) if vids else "-"
                title = str(m.get("title") or p.name).replace("|", "/")
                lines.append(f"| {title} | {when} | {cell} | `{d}/{p.name}/` |")
            lines.append("")
        out = self.root / "LIBRARY.md"
        self.root.mkdir(parents=True, exist_ok=True)
        out.write_text("\n".join(lines), encoding="utf-8")
        return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", required=True, help="the library folder (settings/studio.library.root)")
    ap.add_argument("--lang", choices=sorted(LABELS))
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("init")
    sub.add_parser("index")
    a1 = sub.add_parser("add")
    a1.add_argument("slug")
    a1.add_argument("--title")
    a1.add_argument("--brief")
    pl = sub.add_parser("plan")
    pl.add_argument("slug")
    pl.add_argument("--duration", type=float, required=True)
    pl.add_argument("--platforms", required=True)
    pu = sub.add_parser("put")
    pu.add_argument("slug")
    pu.add_argument("file")
    g = pu.add_mutually_exclusive_group()
    g.add_argument("--platforms")
    g.add_argument("--caption", metavar="PLATFORM")
    g.add_argument("--alt", action="store_true")
    g.add_argument("--howto", action="store_true")
    pu.add_argument("--seconds", type=float)
    mv = sub.add_parser("move")
    mv.add_argument("slug")
    mv.add_argument("--to", required=True, choices=sorted(STAGES))
    mv.add_argument("--when")
    ar = sub.add_parser("archive")
    ar.add_argument("slug")
    a = ap.parse_args(argv)
    lib = Library(a.root, a.lang)
    if a.cmd == "init":
        out = {"index": str(lib.init())}
    elif a.cmd == "index":
        out = {"index": str(lib.index())}
    elif a.cmd == "add":
        out = {"folder": str(lib.add(a.slug, a.title, a.brief))}
    elif a.cmd == "plan":
        out = plan(a.slug, a.duration, platforms(a.platforms))
    elif a.cmd == "put":
        out = lib.put(a.slug, a.file, a.platforms, a.caption, a.alt, a.howto, a.seconds)
    elif a.cmd == "move":
        out = {"folder": str(lib.move(a.slug, a.to, a.when))}
    else:
        out = {"archived": str(lib.archive(a.slug))}
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
