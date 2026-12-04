#!/usr/bin/env python3
"""Content Studio product page reader: facts and media from a product page, in page order.

  product_page.py URL_or_file.html --out product.json [--download DIR] [--max-media 12]

Reads JSON-LD Product data (name, brand, description, price, images), Open Graph tags, headings and
feature lists in page order, and image and video files (largest first per source, page order kept).
--download saves the media and writes DIR/SOURCES.txt (page URL per file) for the rights record.
Standard library only.
"""
import argparse
import html
import json
import re
import sys
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

UA = "Mozilla/5.0 (ContentStudio product reader)"


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.meta, self.ld, self.blocks, self.media = {}, [], [], []
        self._stack, self._buf, self._in_ld = [], [], False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "meta" and (a.get("property") or a.get("name")):
            self.meta[(a.get("property") or a.get("name")).lower()] = a.get("content", "")
        elif tag == "script" and a.get("type") == "application/ld+json":
            self._in_ld, self._buf = True, []
        elif tag in ("h1", "h2", "h3", "li", "p"):
            self._stack.append(tag)
            self._buf = []
        elif tag == "img":
            src = a.get("src") or a.get("data-src") or ""
            if a.get("srcset"):
                cands = [c.strip().split(" ") for c in a["srcset"].split(",") if c.strip()]
                def width(c):
                    m = re.match(r"(\d+)w", c[1]) if len(c) > 1 else None
                    return int(m.group(1)) if m else 0
                src = max(cands, key=width)[0]
            if src and not re.search(r"(sprite|icon|logo|pixel|tracking|\.svg)", src, re.I):
                self.media.append({"kind": "image", "src": src, "alt": a.get("alt", "")})
        elif tag in ("video", "source"):
            src = a.get("src", "")
            if src and re.search(r"\.(mp4|webm|mov)(\?|$)", src, re.I):
                self.media.append({"kind": "video", "src": src, "alt": ""})
            if tag == "video" and a.get("poster"):
                self.media.append({"kind": "image", "src": a["poster"], "alt": "video poster"})

    def handle_endtag(self, tag):
        if tag == "script" and self._in_ld:
            self._in_ld = False
            try:
                self.ld.append(json.loads("".join(self._buf)))
            except Exception:
                pass
        elif self._stack and tag == self._stack[-1]:
            self._stack.pop()
            text = re.sub(r"\s+", " ", "".join(self._buf)).strip()
            if 3 <= len(text) <= 400:
                self.blocks.append({"tag": tag, "text": text})
            self._buf = []

    def handle_data(self, d):
        if self._in_ld or self._stack:
            self._buf.append(d)


def find_product(ld):
    items = []
    def walk(x):
        if isinstance(x, list):
            for i in x:
                walk(i)
        elif isinstance(x, dict):
            t = x.get("@type")
            if t == "Product" or (isinstance(t, list) and "Product" in t):
                items.append(x)
            for v in x.values():
                if isinstance(v, (list, dict)):
                    walk(v)
    walk(ld)
    return items[0] if items else {}


def read(src):
    if re.match(r"https?://", src):
        req = urllib.request.Request(src, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.read().decode(r.headers.get_content_charset() or "utf-8", "replace"), src
    return Path(src).read_text(encoding="utf-8", errors="replace"), Path(src).resolve().as_uri()


def extract(page_html, base):
    p = Page()
    p.feed(page_html)
    prod = find_product(p.ld)
    offers = prod.get("offers") or {}
    if isinstance(offers, list):
        offers = offers[0] if offers else {}
    imgs = prod.get("image") or []
    imgs = [imgs] if isinstance(imgs, str) else [i if isinstance(i, str) else i.get("url", "") for i in imgs]
    media, seen = [], set()
    for m in [{"kind": "image", "src": u, "alt": "product image"} for u in imgs] + \
             ([{"kind": "image", "src": p.meta["og:image"], "alt": "share image"}] if p.meta.get("og:image") else []) + p.media:
        u = urllib.parse.urljoin(base, html.unescape(m["src"]))
        if u not in seen and not u.startswith("data:"):
            seen.add(u)
            media.append({**m, "src": u, "n": len(media) + 1})
    brand = prod.get("brand")
    return {
        "page": base,
        "name": prod.get("name") or p.meta.get("og:title") or next((b["text"] for b in p.blocks if b["tag"] == "h1"), ""),
        "brand": brand.get("name") if isinstance(brand, dict) else brand,
        "description": prod.get("description") or p.meta.get("og:description") or p.meta.get("description", ""),
        "price": {"amount": offers.get("price"), "currency": offers.get("priceCurrency")} if offers.get("price") else None,
        "sections": [b for b in p.blocks if b["tag"] in ("h1", "h2", "h3", "li")][:80],
        "media": media,
        "note": "Facts here are the maker's claims: label them as such, verify health or performance claims before use.",
    }


def download(data, out_dir, max_media=12):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    lines = []
    for m in data["media"][:max_media]:
        ext = Path(urllib.parse.urlparse(m["src"]).path).suffix.lower() or (".mp4" if m["kind"] == "video" else ".jpg")
        name = f"{m['kind']}-{m['n']:02d}{ext}"
        try:
            if m["src"].startswith("file:"):
                (out / name).write_bytes(Path(urllib.request.url2pathname(urllib.parse.urlparse(m["src"]).path)).read_bytes())
            else:
                req = urllib.request.Request(m["src"], headers={"User-Agent": UA})
                with urllib.request.urlopen(req, timeout=60) as r:
                    (out / name).write_bytes(r.read())
            m["file"] = name
            lines.append(f"{name}: {m['src']} (from {data['page']})")
        except Exception as e:
            m["error"] = str(e)[:100]
    (out / "SOURCES.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return data


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src")
    ap.add_argument("--out", required=True)
    ap.add_argument("--download")
    ap.add_argument("--max-media", type=int, default=12)
    a = ap.parse_args()
    try:
        text, base = read(a.src)
    except Exception as e:
        sys.exit(f"could not read the page: {e}")
    data = extract(text, base)
    if a.download:
        download(data, a.download, a.max_media)
    Path(a.out).write_text(json.dumps(data, ensure_ascii=False, indent=1))
    print(json.dumps({"name": data["name"], "price": data["price"], "sections": len(data["sections"]), "media": len(data["media"])}, ensure_ascii=False))


if __name__ == "__main__":
    main()
