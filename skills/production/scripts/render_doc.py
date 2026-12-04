#!/usr/bin/env python3
"""Content Studio documents: PDF guides and decks from a doc spec.

Usage: python3 render_doc.py --spec doc.json --out OUTDIR

doc.json:
{
  "kind": "pdf_guide | deck",
  "name": "file-name-without-extension",
  "brand": { same as the design spec brand },
  "kicker": "small line above the title (guide)", "title": "...", "subtitle": "...",
  "sections": [ {"title": "...", "body": "...", "points": ["..."], "callout": "...", "notes": "speaker notes (deck)"} ],
  "sources": ["Publication, year, title"], "sources_title": "المصادر",
  "per_page": 2
}
Outputs: <name>.pdf (both kinds), <name>.pptx (deck, editable, right-to-left for Arabic), <name>-preview.jpg.
Free tools only: Chromium via Playwright, python-pptx (MIT), Pillow, Fontsource fonts (SIL OFL).
"""
import argparse, json, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from render import font_css, launch  # noqa: E402

TPL = HERE.parent / "templates" / "doc.html"


def rgb(hexc):
    from pptx.dml.color import RGBColor
    h = hexc.lstrip("#")
    return RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def set_rtl(paragraph, rtl):
    if rtl:
        pPr = paragraph._p.get_or_add_pPr()
        pPr.set("rtl", "1")
        pPr.set("algn", "r")


def make_pptx(spec, path):
    from pptx import Presentation
    from pptx.util import Inches, Pt
    brand = spec["brand"]
    c = brand.get("colors", {})
    rtl = brand.get("dir", "rtl") == "rtl"
    font = (brand.get("fonts") or {}).get("arabic" if rtl else "latin", "IBM Plex Sans Arabic")
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
    blank = prs.slide_layouts[6]

    def box(slide, x, y, w, h, text, size, color, bold=False):
        tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
        tf = tb.text_frame
        tf.word_wrap = True
        lines = text if isinstance(text, list) else [text]
        for i, line in enumerate(lines):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            run = p.add_run()
            run.text = line
            run.font.size = Pt(size)
            run.font.bold = bold
            run.font.name = font
            run.font.color.rgb = rgb(color)
            set_rtl(p, rtl)
            p.space_after = Pt(size * 0.5)
        return tb

    def bg(slide, color):
        f = slide.background.fill
        f.solid()
        f.fore_color.rgb = rgb(color)

    def band(slide):
        sh = slide.shapes.add_shape(1, 0, 0, prs.slide_width, Inches(0.15))
        sh.fill.solid()
        sh.fill.fore_color.rgb = rgb(c.get("accent", "#3fa9f5"))
        sh.line.fill.background()

    s = prs.slides.add_slide(blank)
    bg(s, c.get("secondary", "#0f2a52"))
    band(s)
    box(s, 0.9, 2.3, 11.5, 1.8, spec["title"], 44, "#ffffff", True)
    if spec.get("subtitle"):
        box(s, 0.9, 4.2, 11.5, 1.0, spec["subtitle"], 22, "#dfe6f5")
    for sec in spec.get("sections", []):
        s = prs.slides.add_slide(blank)
        bg(s, c.get("background", "#ffffff"))
        band(s)
        box(s, 0.9, 0.7, 11.5, 1.1, sec["title"], 34, c.get("primary", "#1f4e9c"), True)
        lines = ([sec["body"]] if sec.get("body") else []) + ["• " + p for p in sec.get("points", [])]
        if lines:
            box(s, 0.9, 2.0, 11.5, 3.8, lines, 22 if len(" ".join(lines)) < 260 else 18, c.get("text", "#0f1b2d"))
        if sec.get("callout"):
            box(s, 0.9, 5.9, 11.5, 1.0, sec["callout"], 18, c.get("primary", "#1f4e9c"))
        if sec.get("notes"):
            s.notes_slide.notes_text_frame.text = sec["notes"]
    if spec.get("sources"):
        s = prs.slides.add_slide(blank)
        band(s)
        box(s, 0.9, 0.7, 11.5, 1.1, spec.get("sources_title", "المصادر"), 30, c.get("primary", "#1f4e9c"), True)
        box(s, 0.9, 2.0, 11.5, 4.5, spec["sources"], 16, c.get("text", "#0f1b2d"))
    prs.save(path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    spec = json.loads(Path(a.spec).read_text(encoding="utf-8"))
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    name = spec.get("name", "document")
    brand = spec["brand"]
    fonts = brand.get("fonts", {})
    css = font_css("Brand Arabic", fonts.get("arabic", "IBM Plex Sans Arabic")) + "\n" + font_css("Brand Latin", fonts.get("latin", "IBM Plex Sans"))
    html = TPL.read_text(encoding="utf-8").replace("/*__FONTS__*/", css).replace(
        "/*__SPEC__*/null", json.dumps(spec, ensure_ascii=False).replace("<", "\\u003c"))
    deck = spec.get("kind") == "deck"
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        browser = launch(pw)
        page = browser.new_page(viewport={"width": 1280, "height": 720} if deck else {"width": 794, "height": 1123})
        with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as tf:
            tf.write(html)
        page.goto(Path(tf.name).as_uri())
        page.evaluate("document.fonts.ready")
        pdf = out / f"{name}.pdf"
        if deck:
            page.pdf(path=str(pdf), width="1280px", height="720px", print_background=True, margin={"top": "0", "bottom": "0", "left": "0", "right": "0"})
        else:
            page.pdf(path=str(pdf), format="A4", print_background=True, margin={"top": "0", "bottom": "0", "left": "0", "right": "0"})
        # preview: screenshot of first 3 pages
        sel = ".d-slide" if deck else ".g-page"
        n = min(3, page.locator(sel).count())
        shots = []
        for i in range(n):
            f = out / f".prev{i}.png"
            page.locator(sel).nth(i).screenshot(path=str(f))
            shots.append(f)
        overflow = page.evaluate(f"[...document.querySelectorAll('{sel}')].filter(e=>e.scrollHeight>e.clientHeight+2).length")
        browser.close()
    from PIL import Image
    ims = [Image.open(f).convert("RGB") for f in shots]
    tw = 420
    ths = [int(im.height * tw / im.width) for im in ims]
    sheet = Image.new("RGB", (len(ims) * (tw + 20) + 20, max(ths) + 40), "#e9edf0")
    for i, im in enumerate(ims):
        sheet.paste(im.resize((tw, ths[i])), (20 + i * (tw + 20), 20))
        shots[i].unlink()
    sheet.save(out / f"{name}-preview.jpg", quality=88)
    files = [pdf.name, f"{name}-preview.jpg"]
    if deck:
        make_pptx(spec, out / f"{name}.pptx")
        files.append(f"{name}.pptx")
    if overflow:
        print(f"WARNING overflow: {overflow} page(s) have content that does not fit; shorten or split sections", file=sys.stderr)
    print(json.dumps({"out": str(out), "files": files}, ensure_ascii=False))


if __name__ == "__main__":
    main()
