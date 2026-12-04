#!/usr/bin/env python3
"""Content Studio renderer: design spec JSON -> PNG frames, preview sheet, optional MP4, zip.

Usage:
  python3 render.py --spec design.json --out OUTDIR [--video] [--seconds 3]

Everything used here is free and open: Chromium via Playwright (Apache-2.0),
fonts from Fontsource (SIL OFL 1.1), Pillow (HPND), FFmpeg (LGPL/GPL).
"""
import argparse, base64, json, os, subprocess, sys, tempfile, zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
TEMPLATE = HERE.parent / "templates" / "frame.html"
CACHE = Path(os.environ.get("CS_CACHE", Path.home() / ".cache" / "content-studio"))

# family name -> (fontsource package, css family alias)
FONT_PKGS = {
    "IBM Plex Sans Arabic": "ibm-plex-sans-arabic",
    "IBM Plex Sans": "ibm-plex-sans",
    "Tajawal": "tajawal",
    "Noto Naskh Arabic": "noto-naskh-arabic",
    "Noto Serif": "noto-serif",
    "Poppins": "poppins",
    "Cairo": "cairo",
    "Noto Sans Arabic": "noto-sans-arabic",
    "Readex Pro": "readex-pro",
    "Rubik": "rubik",
}


def ensure_font(family):
    pkg = FONT_PKGS.get(family)
    if not pkg:
        print(f"note: font '{family}' not in the free font list, falling back to IBM Plex Sans Arabic", file=sys.stderr)
        pkg = "ibm-plex-sans-arabic"
    dest = CACHE / "fonts" / pkg
    files = dest / "package" / "files"
    if not files.exists():
        dest.mkdir(parents=True, exist_ok=True)
        try:
            subprocess.run(["npm", "pack", f"@fontsource/{pkg}", "--silent"], cwd=dest, check=True, capture_output=True)
            tgz = next(dest.glob("*.tgz"))
        except (FileNotFoundError, subprocess.CalledProcessError, StopIteration):
            # no npm on this computer: fetch the same package straight from the npm registry
            import urllib.request
            meta = json.loads(urllib.request.urlopen(f"https://registry.npmjs.org/@fontsource/{pkg}/latest", timeout=60).read())
            tgz = dest / f"{pkg}.tgz"
            tgz.write_bytes(urllib.request.urlopen(meta["dist"]["tarball"], timeout=120).read())
        import tarfile
        with tarfile.open(dest / Path(tgz).name) as tf:
            tf.extractall(dest, filter="data") if hasattr(tarfile, "data_filter") else tf.extractall(dest)
    return files, pkg


def font_css(alias, family):
    files, pkg = ensure_font(family)
    css = []
    for weight in (400, 500, 700):
        for subset in ("arabic", "latin", "latin-ext"):
            f = files / f"{pkg}-{subset}-{weight}-normal.woff2"
            if not f.exists():
                continue
            data = base64.b64encode(f.read_bytes()).decode()
            css.append(
                f'@font-face{{font-family:"{alias}";font-weight:{weight};src:url(data:font/woff2;base64,{data}) format("woff2");}}'
            )
    return "\n".join(css)


FIT_JS = """(() => {
  const m = document.querySelector('.frame');
  const over = () => m.scrollHeight > m.clientHeight + 1 || m.scrollWidth > m.clientWidth + 1;
  if (!over()) return false;
  const els = [...m.querySelectorAll('h1, .body, .chip, .stat, .label')];
  for (let i = 0; i < 4 && over(); i++) {
    for (const el of els) {
      const fs = parseFloat(getComputedStyle(el).fontSize);
      const min = el.matches('h1, .stat') ? 40 : 24;
      el.style.fontSize = Math.max(min, fs * 0.92) + 'px';
    }
  }
  return over();
})()"""


def launch(pw):
    for kwargs in ({"channel": "chrome"}, {}):
        try:
            return pw.chromium.launch(**kwargs)
        except Exception:
            continue
    subprocess.run([sys.executable, "-m", "playwright", "install", "chromium"], check=True)
    return pw.chromium.launch()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--video", action="store_true", help="also make an MP4 slideshow per set")
    ap.add_argument("--seconds", type=float, default=3.0)
    a = ap.parse_args()

    spec = json.loads(Path(a.spec).read_text(encoding="utf-8"))
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    brand = spec["brand"]
    fonts = brand.get("fonts", {})
    css = font_css("Brand Arabic", fonts.get("arabic", "IBM Plex Sans Arabic")) + "\n" + font_css(
        "Brand Latin", fonts.get("latin", "IBM Plex Sans")
    )
    tpl = TEMPLATE.read_text(encoding="utf-8").replace("/*__FONTS__*/", css)

    from playwright.sync_api import sync_playwright

    made = []
    with sync_playwright() as pw:
        browser = launch(pw)
        for s in spec["sets"]:
            w, h = s["canvas"]["w"], s["canvas"]["h"]
            page = browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
            set_files = []
            for i, item in enumerate(s["items"], 1):
                item.setdefault("n", i)
                ph = item.get("photo")
                if ph and not str(ph).startswith("data:"):
                    from PIL import Image as _I
                    import io
                    with _I.open(ph) as im:
                        im = im.convert("RGB")
                        im.thumbnail((w * 2, h * 2))
                        buf = io.BytesIO()
                        im.save(buf, "JPEG", quality=88)
                    item = dict(item, photo="data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode())
                payload = {"brand": brand, "canvas": s["canvas"], "kind": s.get("kind", "carousel"), "total": len(s["items"]), "item": item}
                html = tpl.replace("/*__SPEC__*/null", json.dumps(payload, ensure_ascii=False).replace("<", "\\u003c"))
                with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as tf:
                    tf.write(html)
                page.goto(Path(tf.name).as_uri())
                page.evaluate("document.fonts.ready")
                # auto-fit: if the text does not fit, step headline and body sizes down (up to 4 times, 8% each)
                overflow = page.evaluate(FIT_JS)
                name = f"{s['name']}-{i:02d}.png"
                page.screenshot(path=str(out / name), full_page=False)
                os.unlink(tf.name)
                set_files.append(name)
                if overflow:
                    print(f"WARNING overflow: {name} text does not fit; shorten it or lower headline_size/body_size", file=sys.stderr)
            page.close()
            made.append((s, set_files))
        browser.close()

    # preview sheet
    from PIL import Image

    for s, files in made:
        thumbs = [Image.open(out / f).convert("RGB") for f in files]
        tw = 360
        th = int(thumbs[0].height * tw / thumbs[0].width)
        cols = min(4, len(thumbs))
        rows = (len(thumbs) + cols - 1) // cols
        gap = 24
        sheet = Image.new("RGB", (cols * tw + (cols + 1) * gap, rows * th + (rows + 1) * gap), "#e9edf0")
        for k, im in enumerate(thumbs):
            im = im.resize((tw, th))
            r, c = divmod(k, cols)
            x = gap + (cols - 1 - c) * (tw + gap) if brand.get("dir", "rtl") == "rtl" else gap + c * (tw + gap)
            sheet.paste(im, (x, gap + r * (th + gap)))
        sheet.save(out / f"{s['name']}-preview.jpg", quality=88)

        if a.video:
            lst = out / f"{s['name']}-list.txt"
            lst.write_text("".join(f"file '{f}'\nduration {a.seconds}\n" for f in files) + f"file '{files[-1]}'\n")
            subprocess.run(
                ["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst.name,
                 "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",  # silent track: some apps reject videos with no audio
                 "-map", "0:v", "-map", "1:a", "-shortest",
                 "-vf", "fps=30,format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                 "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", f"{s['name']}.mp4"],
                cwd=out, check=True,
            )
            lst.unlink()

    for fname, text in (spec.get("texts") or {}).items():
        (out / Path(fname).name).write_text(text, encoding="utf-8")

    zname = spec.get("zip_name", "content-pack") + ".zip"
    with zipfile.ZipFile(out / zname, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(out.iterdir()):
            if p.name != zname and not p.name.endswith("-preview.jpg"):
                z.write(p, p.name)
    print(json.dumps({"out": str(out), "zip": zname, "files": sorted(p.name for p in out.iterdir())}, ensure_ascii=False))


if __name__ == "__main__":
    main()
