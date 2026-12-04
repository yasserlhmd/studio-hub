"""Render SVG/HTML files to PNG with Chromium. Usage: render_svg.py in.svg out.png [width] [bg]"""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

def render(src, out, width=None, bg="transparent", scale=1):
    src = Path(src).resolve()
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(device_scale_factor=scale)
        if src.suffix == ".svg":
            svg = src.read_text()
            pg.set_content(f'<html><body style="margin:0;background:{bg}">{svg}</body></html>')
            el = pg.locator("svg").first
            if width:
                pg.evaluate(f"""()=>{{const s=document.querySelector('svg');const r=s.viewBox.baseVal;s.setAttribute('width',{width});s.setAttribute('height',{width}*r.height/r.width)}}""")
            el.screenshot(path=str(out), omit_background=(bg == "transparent"))
        b.close()

if __name__ == "__main__":
    a = sys.argv
    render(a[1], a[2], int(a[3]) if len(a) > 3 else None, a[4] if len(a) > 4 else "transparent")
