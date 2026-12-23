#!/usr/bin/env python3
"""The content library: one tidy place for every video, the same in every chat.

  library.py --root LIB init [--lang ar]
  library.py --root LIB add SLUG --title "..." [--brief ID]
  library.py --root LIB plan SLUG --duration 64 --platforms instagram,tiktok,x,threads,telegram,snapchat,whatsapp
  library.py --root LIB put SLUG final.mp4 --platforms x,threads,telegram         (video: named for its platforms)
  library.py --root LIB put SLUG caption.txt --caption instagram                    (caption-instagram.txt)
  library.py --root LIB put SLUG alt.txt --alt          |   put SLUG steps.md --howto
  library.py --root LIB move SLUG --to approval|scheduled|published|production [--when 2026-12-08T07:30+03:00]
                                            (only for a video with no brief; a post with a brief moves with `sync`)
  library.py --root LIB archive SLUG
  library.py --root LIB index
  library.py --root LIB page SLUG          (index.html for the video's page in Claude's Library)
  library.py --root LIB index --html       (also LIBRARY.html, the library's own index page)
  library.py --root LIB sync brief.json    (the brief is the post's one record: files follow its status, times and results)
  library.py --root LIB adopt [SLUG] [--records hub.json] [--brand ID]   (give older videos their one record, once)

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
import html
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
# The brief's status decides the stage. Nothing else does, so the board, the folders and the brief can't disagree.
STAGE_OF = {"draft": "production", "confirmed": "production", "ideating": "production", "scripting": "production",
            "producing": "production", "in_qa": "production", "awaiting_approval": "approval", "scheduled": "scheduled",
            "published": "published", "measured": "published", "delivered": "published", "cancelled": ARCHIVE}
STATUS_OF = {"production": "producing", "approval": "awaiting_approval", "scheduled": "scheduled", "published": "published"}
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
        m.setdefault("brand", None)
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
                if str(m.get("artifact_url", "")).startswith("https://"):
                    title = f"[{title}]({m['artifact_url']})"
                lines.append(f"| {title} | {when} | {cell} | `{d}/{p.name}/` |")
            lines.append("")
        out = self.root / "LIBRARY.md"
        self.root.mkdir(parents=True, exist_ok=True)
        out.write_text("\n".join(lines), encoding="utf-8")
        return out


PAGE_CSS = ("body{margin:0;font:16px/1.5 system-ui,sans-serif;background:#FFFBF3;color:#14231D}main{max-width:720px;margin:0 auto;padding:20px}"
            "h1{font-size:26px;margin:0 0 4px}.st{display:inline-block;padding:2px 10px;border-radius:999px;background:#123A2C;color:#fff;font-size:13px}"
            ".card{background:#F6EFE1;border-radius:14px;padding:14px;margin:14px 0}video{width:100%;max-height:70vh;border-radius:10px;background:#000}"
            "pre{white-space:pre-wrap;font:inherit;margin:8px 0}button{border:0;border-radius:8px;padding:6px 12px;background:#D4651F;color:#fff}"
            "table{width:100%;border-collapse:collapse}td,th{padding:8px;border-bottom:1px solid #E4D9C3;text-align:start}"
            "@media (prefers-color-scheme:dark){body{background:#0D1A15;color:#EAF1EC}.card{background:#15281F}}")
COPY_JS = ("<script>document.querySelectorAll('[data-copy]').forEach(b=>b.onclick=()=>{const t=document.getElementById(b.dataset.copy).innerText;"
           "try{navigator.clipboard.writeText(t);b.textContent='\u2713'}catch(e){}})</script>")


def _e(s):
    return html.escape(str(s or ""), quote=True)


def page(lib, slug):
    """The video's own page: every platform file with a player, each caption and the alt text with a copy button, how to post."""
    stage, folder = lib.find(slug)
    if not folder:
        raise SystemExit(f"no video {slug} in the library")
    lab = LABELS.get(lib.cfg.get("lang"), LABELS["en"])
    m = lib.meta(folder)
    rtl = lib.cfg.get("lang") == "ar"
    parts = [f'<!DOCTYPE html><html lang="{"ar" if rtl else "en"}" dir="{"rtl" if rtl else "ltr"}"><head><meta charset="utf-8">'
             f'<meta name="viewport" content="width=device-width,initial-scale=1"><title>{_e(m.get("title") or slug)}</title>'
             f'<style>{PAGE_CSS}</style></head><body><main><h1>{_e(m.get("title") or slug)}</h1><span class="st">{_e(lab[stage])}</span>']
    when = m.get("posted") or m.get("scheduled")
    if when:
        parts.append(f"<p>{_e(when)}</p>")
    for i, f in enumerate(m.get("files", [])):
        name, kind = f.get("name", ""), f.get("kind")
        if kind == "video":
            parts.append(f'<div class="card"><b>{_e(", ".join(f.get("platforms", [])))}</b><video controls preload="metadata" src="{_e(name)}"></video>'
                         f'<p><a href="{_e(name)}" download>{_e(name)}</a></p></div>')
        elif kind in ("caption", "alt", "howto"):
            txt = (folder / name).read_text(encoding="utf-8") if (folder / name).exists() else ""
            head = {"caption": " ".join(f.get("platforms", [])) or "caption", "alt": "alt text", "howto": "how to post"}[kind]
            parts.append(f'<div class="card"><b>{_e(head)}</b> <button data-copy="t{i}">copy</button><pre id="t{i}">{_e(txt)}</pre></div>')
    parts.append(f"</main>{COPY_JS}</body></html>")
    out = folder / "index.html"
    out.write_text("".join(parts), encoding="utf-8")
    return out


def index_html(lib):
    lab = LABELS.get(lib.cfg.get("lang"), LABELS["en"])
    rtl = lib.cfg.get("lang") == "ar"
    rows = [f'<!DOCTYPE html><html lang="{"ar" if rtl else "en"}" dir="{"rtl" if rtl else "ltr"}"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1"><title>{_e(lab["title"])}</title><style>{PAGE_CSS}</style></head>'
            f'<body><main><h1>{_e(lab["title"])}</h1><p>{_e(lab["updated"])}: {time.strftime("%Y-%m-%d %H:%M")}</p>']
    for stage, d in STAGES.items():
        items = sorted(p for p in (lib.root / d).glob("*") if p.is_dir()) if (lib.root / d).exists() else []
        rows.append(f"<h2>{_e(lab[stage])} ({len(items)})</h2>")
        if not items:
            rows.append(f"<p>{_e(lab['none'])}</p>")
            continue
        rows.append("<table><tr>" + "".join(f"<th>{_e(c)}</th>" for c in lab["cols"][:3]) + "</tr>")
        for p in items:
            m = lib.meta(p)
            title = _e(m.get("title") or p.name)
            link = f'<a href="{_e(m["artifact_url"])}">{title}</a>' if str(m.get("artifact_url", "")).startswith("https://") else title
            vids = "<br>".join(_e(f["name"]) for f in m.get("files", []) if f.get("kind") == "video") or "-"
            rows.append(f"<tr><td>{link}</td><td>{_e(m.get('posted') or m.get('scheduled') or '')}</td><td>{vids}</td></tr>")
        rows.append("</table>")
    rows.append("</main></body></html>")
    out = lib.root / "LIBRARY.html"
    out.write_text("".join(rows), encoding="utf-8")
    return out


def export(lib, slug=None):
    """What the library itself knows about each video: stage, dates, platforms, per-platform times, results, page link."""
    out = []
    for stage, d in STAGES.items():
        for p in sorted((lib.root / d).glob("*")) if (lib.root / d).exists() else []:
            if not p.is_dir() or (slug and p.name != slugify(slug)):
                continue
            m = lib.meta(p)
            plats = []
            for f in m.get("files", []):
                for x in f.get("platforms", []):
                    if x not in plats and f.get("kind") == "video":
                        plats.append(x)
            out.append({"id": p.name, "slug": p.name, "title": m.get("title") or p.name, "stage": stage,
                        "brand": m.get("brand"), "scheduled": m.get("scheduled"), "posted": m.get("posted"),
                        "platforms": platforms(",".join(plats)), "times": m.get("times") or {}, "results": m.get("results") or {},
                        "files": [f.get("name") for f in m.get("files", []) if f.get("kind") == "video"],
                        "artifact_url": m.get("artifact_url"), "brief": m.get("brief"), "updated": m.get("updated")})
    return out


def latest_results(brief):
    """Numbers per platform from the newest checkpoint that has any."""
    m = (brief.get("blocks") or {}).get("metrics") or {}
    for k in ("7d", "24h", "latest"):
        ch = (m.get(k) or {}).get("channels")
        if ch:
            return ch
    return {}


def sync(lib, brief):
    """Bring the files in line with the post's brief, and return the few facts the brief needs back (one hub write)."""
    b = brief.get("blocks") or {}
    pub, known = b.get("publish") or {}, b.get("library") or {}
    status = brief.get("status")
    if not brief.get("id") or status not in STAGE_OF:
        raise SystemExit(f"this is not a brief with a known status: {status!r}")
    title = (brief.get("what") or {}).get("topic") or brief["id"]
    slug = known.get("slug") or next((r["slug"] for r in export(lib) if r["brief"] == brief["id"]), None)
    if not slug:
        slug = slugify(title)
        if lib.find(slug)[1] or (lib.root / ARCHIVE / slug).exists():  # the same title, another post
            slug = f"{slug}-{slugify(brief['id'])[-8:].strip('-')}"
    stage, before = STAGE_OF[status], lib.find(slug)[0]
    if stage == ARCHIVE:
        return {"slug": slug, "stage": ARCHIVE, "moved": before is not None, "folder": str(lib.archive(slug)) if before else None, "hub": []}
    if not before:
        retired = sorted((lib.root / ARCHIVE / slug).glob("retired-*"))
        if retired and known.get("slug"):  # a cancelled post that came back brings its files back
            before = json.loads((retired[-1] / "item.json").read_text(encoding="utf-8"))["history"][-1]["stage"]
            shutil.move(str(retired[-1]), str(lib.root / STAGES[before] / slug))
    folder = lib.find(slug)[1] or lib.add(slug, title, brief["id"])
    if folder.parent.name != STAGES[stage]:
        folder = lib.move(slug, stage)
    m = lib.meta(folder)
    slot = pub.get("slot") or (brief.get("where_when") or {}).get("slot")
    m.update({"title": title, "brief": brief["id"], "brand": (brief.get("who") or {}).get("account"), "scheduled": slot,
              "posted": pub.get("posted_at"), "times": pub.get("times") or {}, "results": latest_results(brief)})
    lib.save_meta(folder, m)
    lib.index()
    facts = {"slug": slug, "files": [f["name"] for f in m.get("files", []) if f.get("kind") == "video"], "artifact_url": m.get("artifact_url")}
    same = all(known.get(k) == v for k, v in facts.items())
    return {"slug": slug, "stage": stage, "moved": before != stage, "folder": str(folder),
            "hub": [] if same else [{"op": "merge", "path": f"briefs/{brief['id']}", "data": {"blocks": {"library": facts}}}]}


def adopt_record(rec, brand=None):
    """Hub writes that turn an older library record into the post's one record. Nothing is invented: a check that
    never ran stays open, and numbers keep the date they were read."""
    slug, now = rec.get("slug") or rec["id"], time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    facts = {"slug": slug, "files": rec.get("files") or [], "artifact_url": rec.get("artifact_url")}
    pub = {k: v for k, v in {"slot": rec.get("scheduled"), "times": rec.get("times"), "posted_at": rec.get("posted")}.items() if v}
    blocks = {"library": facts}
    if rec.get("results"):
        blocks["metrics"] = {"latest": {"channels": rec["results"], "source": "library"}}
    bid = rec.get("brief") or f"lib-{slug}"
    if rec.get("brief"):  # it has a brief already: only add what the brief didn't hold
        if rec.get("times"):
            blocks["publish"] = {"times": rec["times"]}
        op = {"op": "merge", "path": f"briefs/{bid}", "data": {"blocks": blocks}}
    else:
        stage = rec.get("stage") if rec.get("stage") in STATUS_OF else "production"
        blocks["script"] = {"approved": True, "from": "library"}
        blocks["assets"] = {"ready": bool(facts["files"]), "from": "library"}
        if stage in ("scheduled", "published"):
            blocks["approval"] = {"approved": True, "from": "library"}
        if pub and stage != "production":  # in production there is no post pack yet, only a date
            blocks["publish"] = pub
        op = {"op": "set", "path": f"briefs/{bid}", "data": {
            "id": bid, "version": 1, "status": STATUS_OF[stage], "route": "defined", "created": now, "updated": now,
            "who": {"account": rec.get("brand") or brand}, "why": {"motive_primary": "teach"},
            "what": {"topic": rec.get("title") or slug}, "format": {"family": "short_video", "source": "auto"},
            "where_when": {"channels": rec.get("platforms") or [], "slot": rec.get("scheduled")},
            "trace": {"from": "library"}, "blocks": blocks}}
    return bid, [op, {"op": "merge", "path": f"library/{slug}", "data": {"brief": bid}}]


def has_brief(lib, slug):
    folder = lib.find(slug)[1]
    return lib.meta(folder).get("brief") if folder else None


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", required=True, help="the library folder (settings/studio.library.root)")
    ap.add_argument("--lang", choices=sorted(LABELS))
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("init")
    ix = sub.add_parser("index")
    ix.add_argument("--html", action="store_true")
    tm = sub.add_parser("time")
    tm.add_argument("slug")
    tm.add_argument("--platform", required=True)
    tm.add_argument("--at", required=True)
    rs = sub.add_parser("results")
    rs.add_argument("slug")
    rs.add_argument("--platform", required=True)
    for k in ("views", "likes", "comments", "shares", "saves"):
        rs.add_argument(f"--{k}", type=int)
    sy = sub.add_parser("sync")
    sy.add_argument("brief", help="the brief as a JSON file")
    ad = sub.add_parser("adopt")
    ad.add_argument("slug", nargs="?")
    ad.add_argument("--records", help="the hub's library records as a JSON list, when the files are in another chat")
    ad.add_argument("--brand", help="the profile for videos that name none")
    ex = sub.add_parser("export")
    ex.add_argument("slug", nargs="?")
    ex.add_argument("--brand")
    pg = sub.add_parser("page")
    pg.add_argument("slug")
    lk = sub.add_parser("link", help="save the video's Claude Library page")
    lk.add_argument("slug")
    lk.add_argument("--url", required=True)
    lk.add_argument("--artifact")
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
    if a.cmd in ("move", "time", "results") and has_brief(lib, a.slug):
        raise SystemExit(f"{a.slug} has one record, its brief ({has_brief(lib, a.slug)}): change the brief, then run sync")
    if a.cmd == "sync":
        out = sync(lib, json.loads(Path(a.brief).read_text(encoding="utf-8")))
    elif a.cmd == "adopt":
        out = {"hub": []}
        recs = json.loads(Path(a.records).read_text(encoding="utf-8")) if a.records else export(lib, a.slug)
        for r in recs:
            r = {**(r.get("data") or {}), **r}
            r.setdefault("id", r.get("slug"))
            if a.slug and r["id"] != slugify(a.slug) or r.get("stage") == "archived" or not a.records and r.get("brief"):
                continue
            bid, ops = adopt_record(r, a.brand)
            out["hub"] += ops
            folder = lib.find(r.get("slug") or r["id"])[1]
            if folder:
                lib.save_meta(folder, dict(lib.meta(folder), brief=bid))
    elif a.cmd == "init":
        out = {"index": str(lib.init())}
    elif a.cmd == "index":
        out = {"index": str(lib.index())}
        if a.html:
            out["html"] = str(index_html(lib))
    elif a.cmd in ("time", "results"):
        stage, folder = lib.find(a.slug)
        if not folder:
            raise SystemExit(f"no video {a.slug} in the library")
        m = lib.meta(folder)
        p = platforms(a.platform)[0]
        if a.cmd == "time":
            m.setdefault("times", {})[p] = a.at
        else:
            r = {k: getattr(a, k) for k in ("views", "likes", "comments", "shares", "saves") if getattr(a, k) is not None}
            m.setdefault("results", {})[p] = dict(m.get("results", {}).get(p, {}), **r, at=time.strftime("%Y-%m-%dT%H:%M:%S"))
        lib.save_meta(folder, m)
        lib.index()
        out = {"saved": a.cmd, "platform": p}
    elif a.cmd == "export":
        out = export(lib, a.slug)
        if a.brand:
            for o in out:
                o["brand"] = o.get("brand") or a.brand
    elif a.cmd == "page":
        out = {"page": str(page(lib, a.slug))}
    elif a.cmd == "link":
        stage, folder = lib.find(a.slug)
        if not folder:
            raise SystemExit(f"no video {a.slug} in the library")
        m = lib.meta(folder)
        m.update({"artifact_url": a.url, "artifact": a.artifact or m.get("artifact")})
        lib.save_meta(folder, m)
        lib.index()
        out = {"linked": a.url}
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
