#!/usr/bin/env python3
"""Content Studio free media finder: free photos, videos, sounds and icons, with licences and credits.

  media_find.py search "lentils bowl" [--kind image|video|audio|icon] [--source auto|openverse,wikimedia,...]
                [--n 12] [--allow-nc] [--min-width 1080] --out found.json
  media_find.py get found.json --pick 1,4 --dir media/      downloads picks, writes media/CREDITS.txt
  media_find.py sources                                     which sources are ready and what they cover

No key needed: Openverse (images, audio), Wikimedia Commons (images, video, audio), NASA (images, video),
  the Art Institute of Chicago and the Cleveland Museum of Art (public-domain art, CC0), Iconify (275k open-source icons).
Free key, optional (environment variables): PIXABAY_KEY (photos, videos), PEXELS_KEY (photos, videos),
  FREESOUND_KEY (sound effects).
Only licences that allow commercial use and changes are kept by default: CC0, Public Domain, CC BY, CC BY-SA,
the Pixabay and Pexels licences, NASA media, and permissive icon licences. --allow-nc adds non-commercial
licences for personal accounts only. Every pick carries its creator, licence and source page.
"""
import os
import argparse
import html
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

UA = "ContentStudio/0.24 (https://github.com/yasserlhmd/studio-hub; free and open plugin for Claude)"
OK = {"cc0", "pdm", "by", "by-sa", "pixabay", "pexels", "nasa", "mit", "apache-2.0", "isc", "ofl-1.1", "cc-by-4.0", "cc-by-3.0", "cc0-1.0", "bsd-3-clause", "unlicense"}
NC = {"by-nc", "by-nc-sa"}


def _get(url, opener=None, tries=4, _sleep=None):
    """Download with a polite retry when the site says 'too many requests' (429) or is briefly busy (503)."""
    import time
    sleep = _sleep or time.sleep
    for i in range(tries):
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        try:
            with (opener or urllib.request.urlopen)(req, timeout=60) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code not in (429, 503) or i == tries - 1:
                raise
            wait = e.headers.get("Retry-After") if e.headers else None
            sleep(min(30, int(wait) if wait and str(wait).isdigit() else 3 * (i + 1) ** 2))


def norm_license(s):
    s = (s or "").lower().strip()
    if s.replace(" ", "").replace("-", "").startswith(("cc0", "cczero")) or s in ("zero", "cc-zero"):
        return "cc0"  # before the version strip below, which would turn "cc0" into "cc"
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


SOURCE_NAME = {"openverse": "Openverse", "wikimedia": "Wikimedia Commons", "nasa": "NASA", "cleveland": "Cleveland Museum of Art",
               "artic": "Art Institute of Chicago", "iconify": "Iconify", "pixabay": "Pixabay", "pexels": "Pexels",
               "freesound": "Freesound"}
LICENSE_NAME = {"cc0": "CC0", "pdm": "Public Domain", "by": "CC BY", "by-sa": "CC BY-SA", "by-nc": "CC BY-NC",
                "by-nc-sa": "CC BY-NC-SA", "pixabay": "Pixabay Content License", "pexels": "Pexels License",
                "nasa": "NASA media (public domain, no endorsement)"}
NO_CREDIT_NEEDED = {"cc0", "pdm", "pixabay", "pexels", "nasa", "cc0-1.0", "unlicense", "mit", "isc", "apache-2.0", "bsd-3-clause", "ofl-1.1"}


def credit_line(it):
    name = LICENSE_NAME.get(it["license"], it["license"].upper())
    v = f" {it['license_version']}" if it.get("license_version") else ""
    return f"\"{it['title'] or 'Untitled'}\" by {it['creator']}, {name}{v}, via {SOURCE_NAME.get(it['source'], it['source'])}: {it.get('page') or it['url']}"


def _j(url, opener=None, headers=None):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "AIC-User-Agent": "ContentStudio (github.com/yasserlhmd/studio-hub)", **(headers or {})})
    with (opener or urllib.request.urlopen)(req, timeout=30) as r:
        return json.loads(r.read())


def wikimedia_media(q, kind, n=12, allow_nc=False, opener=None):
    """Wikimedia Commons video or audio."""
    ft = {"video": "filetype:video", "audio": "filetype:audio"}[kind]
    url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode({
        "action": "query", "format": "json", "generator": "search", "gsrsearch": f"{ft} {q}", "gsrnamespace": 6,
        "gsrlimit": min(n * 2, 40), "prop": "imageinfo", "iiprop": "url|size|extmetadata|mediatype"})
    data = _j(url, opener)
    out = []
    for p in (data.get("query", {}).get("pages", {}) or {}).values():
        ii = (p.get("imageinfo") or [{}])[0]
        md = ii.get("extmetadata", {})
        lic = norm_license((md.get("LicenseShortName") or {}).get("value"))
        if not allowed(lic, allow_nc):
            continue
        artist = re.sub(r"<[^>]+>", "", html.unescape((md.get("Artist") or {}).get("value", ""))).strip() or "unknown"
        out.append({"source": "wikimedia", "title": p.get("title", "").replace("File:", ""), "url": ii.get("url"), "thumb": None,
                    "page": ii.get("descriptionurl"), "creator": artist, "license": lic, "license_version": None,
                    "w": ii.get("width"), "h": ii.get("height"), "duration_s": ii.get("duration")})
    return out


def nasa(q, kind="image", n=12, opener=None):
    data = _j("https://images-api.nasa.gov/search?" + urllib.parse.urlencode({"q": q, "media_type": kind, "page_size": min(n * 2, 50)}), opener)
    out = []
    for it in data.get("collection", {}).get("items", []):
        d = (it.get("data") or [{}])[0]
        links = it.get("links") or []
        thumb = next((x.get("href") for x in links if x.get("rel") == "preview"), None)
        nid = d.get("nasa_id")
        media = thumb.replace("~thumb", "~orig") if (kind == "image" and thumb) else (it.get("href") if kind == "video" else None)
        who = d.get("photographer") or d.get("secondary_creator") or d.get("center") or "NASA"
        third_party = not re.search(r"nasa|jpl|esa|^[A-Z]{2,4}$", who, re.I)  # footage by a company or agency partner
        out.append({"source": "nasa", "title": d.get("title", ""), "url": media, "thumb": thumb,
                    "page": f"https://images.nasa.gov/details/{nid}" if nid else None, "creator": who,
                    "license": "nasa", "license_version": None, "w": None, "h": None,
                    "manifest": it.get("href") if kind == "video" else None,
                    "rights_note": f"made by {who}: may be copyrighted, check the page before commercial use" if third_party else None})
    return out


def cleveland(q, n=12, opener=None):
    """Cleveland Museum of Art open access: CC0 artworks."""
    data = _j("https://openaccess-api.clevelandart.org/api/artworks/?" + urllib.parse.urlencode(
        {"q": q, "has_image": 1, "cc0": 1, "limit": min(n * 2, 40)}), opener)
    out = []
    for a in data.get("data", []):
        web = ((a.get("images") or {}).get("web") or {})
        if not web.get("url"):
            continue
        creators = a.get("creators") or [{}]
        out.append({"source": "cleveland", "title": a.get("title", ""), "url": ((a.get("images") or {}).get("print") or web).get("url"),
                    "thumb": web.get("url"), "page": a.get("url"), "creator": (creators[0] or {}).get("description") or "unknown artist",
                    "license": "cc0", "license_version": None, "w": int(web.get("width") or 0) or None, "h": int(web.get("height") or 0) or None})
    return out


def artic(q, n=12, opener=None):
    data = _j("https://api.artic.edu/api/v1/artworks/search?" + urllib.parse.urlencode(
        {"q": q, "limit": min(n * 2, 40), "fields": "id,title,image_id,is_public_domain,artist_title,thumbnail"}), opener)
    out = []
    for a in data.get("data", []):
        if not a.get("is_public_domain") or not a.get("image_id"):
            continue
        base = f"https://www.artic.edu/iiif/2/{a['image_id']}"
        tw = (a.get("thumbnail") or {})
        out.append({"source": "artic", "title": a.get("title", ""), "url": f"{base}/full/1686,/0/default.jpg", "thumb": f"{base}/full/400,/0/default.jpg",
                    "page": f"https://www.artic.edu/artworks/{a['id']}", "creator": a.get("artist_title") or "unknown artist", "license": "cc0",
                    "license_version": None, "w": tw.get("width"), "h": tw.get("height")})
    return out


def iconify(q, n=24, opener=None):
    data = _j("https://api.iconify.design/search?" + urllib.parse.urlencode({"query": q, "limit": max(32, n)}), opener)
    icons = data.get("icons", [])[: n * 2]
    prefixes = sorted({i.split(":")[0] for i in icons})
    cols = _j("https://api.iconify.design/collections?" + urllib.parse.urlencode({"prefixes": ",".join(prefixes)}), opener) if prefixes else {}
    out = []
    for ic in icons:
        pre, name = ic.split(":", 1)
        info = cols.get(pre, {}) if isinstance(cols, dict) else {}
        lic = ((info.get("license") or {}).get("spdx") or "unknown").lower()
        out.append({"source": "iconify", "title": f"{info.get('name', pre)}: {name}", "url": f"https://api.iconify.design/{pre}/{name}.svg",
                    "thumb": f"https://api.iconify.design/{pre}/{name}.svg", "page": f"https://icon-sets.iconify.design/{pre}/{name}/",
                    "creator": (info.get("author") or {}).get("name") or pre, "license": lic, "license_version": None, "w": None, "h": None})
    return out


def pixabay(q, kind="image", n=12, opener=None, env=os.environ):
    key = env.get("PIXABAY_KEY")
    if not key:
        raise RuntimeError("no PIXABAY_KEY")
    path = "https://pixabay.com/api/videos/" if kind == "video" else "https://pixabay.com/api/"
    data = _j(path + "?" + urllib.parse.urlencode({"key": key, "q": q, "per_page": max(3, min(n * 2, 60)), "safesearch": "true"}), opener)
    out = []
    for h in data.get("hits", []):
        if kind == "video":
            v = (h.get("videos") or {})
            best = v.get("large") or v.get("medium") or v.get("small") or {}
            url, w, hh, thumb = best.get("url"), best.get("width"), best.get("height"), best.get("thumbnail")
        else:
            url, w, hh, thumb = h.get("largeImageURL"), h.get("imageWidth"), h.get("imageHeight"), h.get("previewURL")
        out.append({"source": "pixabay", "title": h.get("tags", ""), "url": url, "thumb": thumb, "page": h.get("pageURL"),
                    "creator": h.get("user") or "unknown", "license": "pixabay", "license_version": None, "w": w, "h": hh,
                    "duration_s": h.get("duration")})
    return out


def pexels(q, kind="image", n=12, opener=None, env=os.environ):
    key = env.get("PEXELS_KEY")
    if not key:
        raise RuntimeError("no PEXELS_KEY")
    hdr = {"Authorization": key}
    if kind == "video":
        data = _j("https://api.pexels.com/videos/search?" + urllib.parse.urlencode({"query": q, "per_page": min(n * 2, 40)}), opener, hdr)
        out = []
        for v in data.get("videos", []):
            files = sorted([f for f in v.get("video_files", []) if f.get("link")], key=lambda f: -(f.get("height") or 0))
            f = next((x for x in files if (x.get("height") or 0) <= 1920), files[0] if files else {})
            out.append({"source": "pexels", "title": v.get("url", "").rstrip("/").split("/")[-1], "url": f.get("link"), "thumb": v.get("image"),
                        "page": v.get("url"), "creator": (v.get("user") or {}).get("name", "unknown"), "license": "pexels",
                        "license_version": None, "w": f.get("width"), "h": f.get("height"), "duration_s": v.get("duration")})
        return out
    data = _j("https://api.pexels.com/v1/search?" + urllib.parse.urlencode({"query": q, "per_page": min(n * 2, 40)}), opener, hdr)
    return [{"source": "pexels", "title": p.get("alt") or "", "url": (p.get("src") or {}).get("original"), "thumb": (p.get("src") or {}).get("medium"),
             "page": p.get("url"), "creator": p.get("photographer", "unknown"), "license": "pexels", "license_version": None,
             "w": p.get("width"), "h": p.get("height")} for p in data.get("photos", [])]


def freesound(q, n=12, allow_nc=False, opener=None, env=os.environ):
    key = env.get("FREESOUND_KEY")
    if not key:
        raise RuntimeError("no FREESOUND_KEY")
    data = _j("https://freesound.org/apiv2/search/text/?" + urllib.parse.urlencode(
        {"query": q, "page_size": min(n * 2, 50), "fields": "id,name,username,license,previews,duration,url", "token": key}), opener)
    out = []
    for r in data.get("results", []):
        lu = r.get("license", "")
        lic = "cc0" if "zero" in lu or "publicdomain" in lu else "by-nc" if "by-nc" in lu else "by" if "/by/" in lu else norm_license(lu)
        if not allowed(lic, allow_nc):
            continue
        out.append({"source": "freesound", "title": r.get("name", ""), "url": (r.get("previews") or {}).get("preview-hq-mp3"),
                    "thumb": None, "page": r.get("url"), "creator": r.get("username", "unknown"), "license": lic,
                    "license_version": None, "license_url": lu, "w": None, "h": None, "duration_s": r.get("duration")})
    return out


AUTO = {  # free sources tried for each kind, best first
    "image": ["openverse", "wikimedia", "pixabay", "pexels", "nasa", "artic", "cleveland"],
    "video": ["pixabay", "pexels", "wikimedia", "nasa"],
    "audio": ["freesound", "openverse", "wikimedia"],
    "icon": ["iconify"],
}


def sources_status(env=os.environ):
    return {"openverse": "ready (images, audio)", "wikimedia": "ready (images, video, audio)", "nasa": "ready (images, video)",
            "cleveland": "ready (public-domain art, CC0)", "artic": "ready (public-domain art)", "iconify": "ready (open-source icons)",
            "pixabay": "ready" if env.get("PIXABAY_KEY") else "needs a free PIXABAY_KEY (photos, videos)",
            "pexels": "ready" if env.get("PEXELS_KEY") else "needs a PEXELS_KEY (new keys may be paused)",
            "freesound": "ready" if env.get("FREESOUND_KEY") else "needs a free FREESOUND_KEY (sound effects)"}


def search(q, kind="image", sources=("openverse", "wikimedia"), n=12, allow_nc=False, min_width=0, opener=None, env=os.environ):
    found, errors = [], []
    if list(sources) in (["auto"], ("auto",)):
        sources = AUTO.get(kind, [])
    for s in sources:
        try:
            if s == "openverse" and kind in ("image", "audio"):
                found += openverse(q, kind, n, allow_nc, opener)
            elif s == "wikimedia" and kind == "image":
                found += wikimedia(q, n, allow_nc, opener)
            elif s == "wikimedia" and kind in ("video", "audio"):
                found += wikimedia_media(q, kind, n, allow_nc, opener)
            elif s == "nasa" and kind in ("image", "video"):
                found += nasa(q, kind, n, opener)
            elif s == "cleveland" and kind == "image":
                found += cleveland(q, n, opener)
            elif s == "artic" and kind == "image":
                found += artic(q, n, opener)
            elif s == "iconify" and kind == "icon":
                found += iconify(q, n, opener)
            elif s == "pixabay" and kind in ("image", "video"):
                found += pixabay(q, kind, n, opener, env)
            elif s == "pexels" and kind in ("image", "video"):
                found += pexels(q, kind, n, opener, env)
            elif s == "freesound" and kind == "audio":
                found += freesound(q, n, allow_nc, opener, env)
        except Exception as e:
            errors.append(f"{s}: {str(e)[:120]}")
    found = [f for f in found if allowed(f["license"], allow_nc) or f["source"] == "iconify" and f["license"] in OK]
    if min_width and kind == "image":
        found = [f for f in found if (f.get("w") or 0) >= min_width]
    seen, uniq = set(), []
    for f in found:
        if f["url"] and f["url"] not in seen:
            seen.add(f["url"])
            uniq.append({**f, "n": len(uniq) + 1, "credit": credit_line(f), "share_alike": f["license"].endswith("-sa"),
                         "personal_only": f["license"] in NC,
                         "credit_required": f["license"] not in NO_CREDIT_NEEDED or bool(f.get("rights_note"))})
    return {"query": q, "kind": kind, "results": uniq[:n], "errors": errors}


def get(found_path, picks, out_dir, opener=None):
    data = json.loads(Path(found_path).read_text())
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    credits, saved, failed = [], [], []
    for it in data["results"]:
        if it["n"] not in picks:
            continue
        ext = Path(urllib.parse.urlparse(it["url"]).path).suffix.lower() or {"audio": ".mp3", "video": ".mp4", "icon": ".svg"}.get(data["kind"], ".jpg")
        if it.get("source") == "nasa" and data["kind"] == "video" and it.get("manifest"):
            files = json.loads(_get(it["manifest"], opener))
            it = {**it, "url": next((f for f in files if f.endswith("~mobile.mp4")), next((f for f in files if f.endswith(".mp4")), it["url"]))}
            ext = ".mp4"
        name = f"{data['kind']}-{it['n']:02d}{ext}"
        try:
            (out / name).write_bytes(_get(it["url"], opener))
        except (urllib.error.URLError, OSError) as e:
            failed.append({"n": it["n"], "title": it.get("title"), "error": str(e)[:120]})
            continue
        credits.append(f"{name}: {it['credit']}")
        saved.append({"file": name, "license": it["license"], "credit": it["credit"], "page": it.get("page"),
                      "source": it.get("source"), "credit_required": it.get("credit_required", True)})
    # keep credits from earlier downloads into the same folder; one line per file
    prev = (out / "CREDITS.txt").read_text(encoding="utf-8").splitlines() if (out / "CREDITS.txt").exists() else []
    lines = {ln.split(":", 1)[0]: ln for ln in prev + credits if ln.strip()}
    (out / "CREDITS.txt").write_text("\n".join(lines.values()) + "\n", encoding="utf-8")
    if failed:
        (out / "FAILED.json").write_text(json.dumps(failed, ensure_ascii=False, indent=1), encoding="utf-8")
    return saved


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("sources")
    s = sub.add_parser("search"); s.add_argument("query"); s.add_argument("--kind", default="image", choices=["image", "video", "audio", "icon"])
    s.add_argument("--source", default="auto"); s.add_argument("--n", type=int, default=12)
    s.add_argument("--allow-nc", action="store_true"); s.add_argument("--min-width", type=int, default=0); s.add_argument("--out", required=True)
    g = sub.add_parser("get"); g.add_argument("found"); g.add_argument("--pick", required=True); g.add_argument("--dir", required=True)
    a = ap.parse_args()
    if a.cmd == "sources":
        print(json.dumps(sources_status(), indent=1))
        return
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
