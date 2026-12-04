#!/usr/bin/env python3
"""Content Studio free media finder: openly licensed photos and sounds, with credits. No API keys.

  media_find.py search "lentils bowl" [--kind image|audio] [--source openverse,wikimedia] [--n 12]
                [--allow-nc] [--min-width 1080] --out found.json
  media_find.py get found.json --pick 1,4 --dir media/      downloads picks, writes media/CREDITS.txt

Sources: Openverse (WordPress, CC-licensed media index) and Wikimedia Commons.
By default only licences that allow commercial use and changes are kept: CC0, Public Domain Mark,
CC BY, CC BY-SA (share-alike noted). --allow-nc adds non-commercial licences for personal accounts only.
Every pick carries its creator, licence and source page; credits go in the caption or last slide.
"""
import argparse
import html
import json
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

UA = "ContentStudio/0.15 (free and open plugin for Claude)"
OK = {"cc0", "pdm", "by", "by-sa"}
NC = {"by-nc", "by-nc-sa"}


def _get(url, opener=None):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with (opener or urllib.request.urlopen)(req, timeout=30) as r:
        return r.read()


def norm_license(s):
    s = (s or "").lower().strip()
    s = s.replace("cc-", "").replace("cc ", "").replace("public domain mark", "pdm").replace("public domain", "pdm")
    s = re.sub(r"\s*\d(\.\d)?\s*$", "", s).replace(" ", "-")
    return {"zero": "cc0", "cc-zero": "cc0", "cc0-1.0": "cc0"}.get(s, s)


def allowed(lic, allow_nc=False):
    return lic in OK or (allow_nc and lic in NC)


def openverse(q, kind="image", n=12, allow_nc=False, opener=None):
    lt = "commercial,modification" if not allow_nc else "all"
    url = f"https://api.openverse.org/v1/{'images' if kind == 'image' else 'audio'}/?" + urllib.parse.urlencode(
        {"q": q, "page_size": min(n * 2, 40), "license_type": lt, "mature": "false"})
    data = json.loads(_get(url, opener))
    out = []
    for r in data.get("results", []):
        lic = norm_license(r.get("license"))
        if not allowed(lic, allow_nc):
            continue
        out.append({"source": "openverse", "title": r.get("title") or "", "url": r.get("url"), "thumb": r.get("thumbnail"),
                    "page": r.get("foreign_landing_url"), "creator": r.get("creator") or "unknown", "license": lic,
                    "license_version": r.get("license_version"), "license_url": r.get("license_url"),
                    "w": r.get("width"), "h": r.get("height"), "duration_ms": r.get("duration")})
    return out


def wikimedia(q, n=12, allow_nc=False, opener=None):
    url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode({
        "action": "query", "format": "json", "generator": "search", "gsrsearch": f"filetype:bitmap {q}", "gsrnamespace": 6,
        "gsrlimit": min(n * 2, 40), "prop": "imageinfo", "iiprop": "url|size|extmetadata", "iiurlwidth": 640})
    data = json.loads(_get(url, opener))
    out = []
    for p in (data.get("query", {}).get("pages", {}) or {}).values():
        ii = (p.get("imageinfo") or [{}])[0]
        md = ii.get("extmetadata", {})
        lic = norm_license((md.get("LicenseShortName") or {}).get("value"))
        if not allowed(lic, allow_nc):
            continue
        artist = re.sub(r"<[^>]+>", "", html.unescape((md.get("Artist") or {}).get("value", ""))).strip() or "unknown"
        out.append({"source": "wikimedia", "title": p.get("title", "").replace("File:", ""), "url": ii.get("url"), "thumb": ii.get("thumburl"),
                    "page": ii.get("descriptionurl"), "creator": artist, "license": lic, "license_version": None,
                    "license_url": (md.get("LicenseUrl") or {}).get("value"), "w": ii.get("width"), "h": ii.get("height")})
    return out


def credit_line(it):
    name = {"cc0": "CC0", "pdm": "Public Domain", "by": "CC BY", "by-sa": "CC BY-SA", "by-nc": "CC BY-NC", "by-nc-sa": "CC BY-NC-SA"}.get(it["license"], it["license"].upper())
    v = f" {it['license_version']}" if it.get("license_version") else ""
    return f"\"{it['title'] or 'Untitled'}\" by {it['creator']}, {name}{v}, via {'Openverse' if it['source'] == 'openverse' else 'Wikimedia Commons'}: {it.get('page') or it['url']}"


def search(q, kind="image", sources=("openverse", "wikimedia"), n=12, allow_nc=False, min_width=0, opener=None):
    found, errors = [], []
    for s in sources:
        try:
            if s == "openverse":
                found += openverse(q, kind, n, allow_nc, opener)
            elif s == "wikimedia" and kind == "image":
                found += wikimedia(q, n, allow_nc, opener)
        except Exception as e:
            errors.append(f"{s}: {str(e)[:120]}")
    if min_width and kind == "image":
        found = [f for f in found if (f.get("w") or 0) >= min_width]
    seen, uniq = set(), []
    for f in found:
        if f["url"] and f["url"] not in seen:
            seen.add(f["url"])
            uniq.append({**f, "n": len(uniq) + 1, "credit": credit_line(f), "share_alike": f["license"].endswith("-sa"),
                         "personal_only": f["license"] in NC})
    return {"query": q, "kind": kind, "results": uniq[:n], "errors": errors}


def get(found_path, picks, out_dir, opener=None):
    data = json.loads(Path(found_path).read_text())
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    credits, saved = [], []
    for it in data["results"]:
        if it["n"] not in picks:
            continue
        ext = Path(urllib.parse.urlparse(it["url"]).path).suffix.lower() or (".mp3" if data["kind"] == "audio" else ".jpg")
        name = f"{data['kind']}-{it['n']:02d}{ext}"
        (out / name).write_bytes(_get(it["url"], opener))
        credits.append(f"{name}: {it['credit']}")
        saved.append({"file": name, "license": it["license"], "credit": it["credit"], "page": it.get("page")})
    (out / "CREDITS.txt").write_text("\n".join(credits) + "\n", encoding="utf-8")
    return saved


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("search"); s.add_argument("query"); s.add_argument("--kind", default="image", choices=["image", "audio"])
    s.add_argument("--source", default="openverse,wikimedia"); s.add_argument("--n", type=int, default=12)
    s.add_argument("--allow-nc", action="store_true"); s.add_argument("--min-width", type=int, default=0); s.add_argument("--out", required=True)
    g = sub.add_parser("get"); g.add_argument("found"); g.add_argument("--pick", required=True); g.add_argument("--dir", required=True)
    a = ap.parse_args()
    if a.cmd == "search":
        r = search(a.query, a.kind, a.source.split(","), a.n, a.allow_nc, a.min_width)
        Path(a.out).write_text(json.dumps(r, ensure_ascii=False, indent=1))
        print(json.dumps({"found": len(r["results"]), "errors": r["errors"]}))
        if not r["results"] and r["errors"]:
            sys.exit(2)
    else:
        print(json.dumps(get(a.found, {int(x) for x in a.pick.split(",")}, a.dir), ensure_ascii=False))


if __name__ == "__main__":
    main()
