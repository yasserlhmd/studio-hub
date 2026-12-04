"""Fetch open (OFL) fonts as static TTF files for tools that need real font files
(ffmpeg/libass captions). Source: the google/fonts repository on GitHub.
Cache: ~/.cache/content-studio/fonts. Variable fonts are pinned to the asked weight."""
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

CACHE = Path.home() / ".cache" / "content-studio" / "fonts"
RAW = "https://raw.githubusercontent.com/google/fonts/main/{lic}/{dir}/{file}"


def _get(url):
    with urllib.request.urlopen(url, timeout=60) as r:
        return r.read()


def _dirname(family):
    return re.sub(r"[^a-z0-9]", "", family.lower())


def ttf(family, weight=700):
    """Return the path to a static TTF for `family` at `weight`, and its internal family name."""
    CACHE.mkdir(parents=True, exist_ok=True)
    out = CACHE / f"{_dirname(family)}-{weight}.ttf"
    if out.exists():
        return out, family
    d = _dirname(family)
    meta, lic = None, None
    for lic in ("ofl", "apache", "ufl"):
        try:
            meta = _get(RAW.format(lic=lic, dir=d, file="METADATA.pb")).decode()
            break
        except Exception:
            continue
    if not meta:
        raise RuntimeError(f"Font '{family}' not found in google/fonts")
    files = re.findall(r'filename:\s*"([^"]+)"', meta)
    names = {700: ["Bold"], 500: ["Medium"], 400: ["Regular"], 800: ["ExtraBold"], 900: ["Black"]}.get(weight, ["Regular"])
    static = [f for f in files if "[" not in f and any(f.endswith(f"-{n}.ttf") for n in names)]
    if static:
        out.write_bytes(_get(RAW.format(lic=lic, dir=d, file=urllib.parse.quote(static[0]))))
        return out, family
    var = [f for f in files if "[" in f and "Italic" not in f]
    if not var:
        raise RuntimeError(f"No usable file for '{family}'")
    src = CACHE / var[0].replace("[", "_").replace("]", "_").replace(",", "_")
    if not src.exists():
        src.write_bytes(_get(RAW.format(lic=lic, dir=d, file=urllib.parse.quote(var[0]))))
    try:
        from fontTools.ttLib import TTFont
        from fontTools.varLib import instancer
        f = TTFont(str(src))
        axes = {a.axisTag: a for a in f["fvar"].axes}
        loc = {}
        for tag, a in axes.items():
            loc[tag] = max(a.minValue, min(a.maxValue, weight)) if tag == "wght" else a.defaultValue
        static_font = instancer.instantiateVariableFont(f, loc)
        static_font.save(str(out))
    except Exception as e:  # fontTools missing or font odd: use the variable file as is
        print(f"note: could not pin weight ({e}); using variable font default", file=sys.stderr)
        out.write_bytes(src.read_bytes())
    return out, family


if __name__ == "__main__":
    p, n = ttf(sys.argv[1] if len(sys.argv) > 1 else "Readex Pro", int(sys.argv[2]) if len(sys.argv) > 2 else 700)
    print(p, n)
