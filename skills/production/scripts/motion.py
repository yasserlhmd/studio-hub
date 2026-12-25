#!/usr/bin/env python3
"""Content Studio motion graphics: Lottie animations and animated icons to video, frame-exact. Free.

  motion.py lottie anim.json --out clip.mp4 [--size 1080x1920] [--bg "#f4ecdc"] [--scale 0.7] [--loops 1]
                 [--fps 30] [--alpha]                    (--alpha writes a transparent .webm for overlays)
  motion.py icon icon.svg --out clip.mp4 [--preset pop|float|pulse|spin|draw|bounce] [--seconds 3]
                 [--size 1080x1080] [--bg "#1f3d2f"] [--color "#e9b44c"] [--label "text"]
  motion.py presets

Lottie files: LottieFiles public animations (Lottie Simple License) or your own exports from After Effects
(Bodymovin), Figma or Rive. Icons: any SVG, for example from `media_find.py --kind icon` (Iconify).
Uses Playwright with Chromium and lottie-web (MIT, downloaded once from npm). Every frame is set exactly,
so the video never stutters, whatever the speed of the computer.
"""
import argparse
import html
import re
import json
import shutil
import subprocess
import tempfile
import urllib.request
from pathlib import Path

CACHE = Path.home() / ".cache" / "content-studio" / "lottie"
PRESETS = {
    "pop": "Scales up with a soft overshoot, then rests.",
    "float": "Drifts gently up and down.",
    "pulse": "Breathes bigger and smaller.",
    "spin": "Turns once, smoothly.",
    "draw": "Strokes draw themselves in (line icons).",
    "bounce": "Drops in and bounces.",
}
CSS = {
    "pop": "@keyframes a{0%{transform:scale(0);opacity:0}55%{transform:scale(1.12);opacity:1}75%{transform:scale(.96)}100%{transform:scale(1)}}"
           "#ic{animation:a 1s cubic-bezier(.2,.8,.2,1) both}",
    "float": "@keyframes a{0%,100%{transform:translateY(0)}50%{transform:translateY(-6%)}}#ic{animation:a 2.4s ease-in-out infinite}",
    "pulse": "@keyframes a{0%,100%{transform:scale(1)}50%{transform:scale(1.1)}}#ic{animation:a 1.6s ease-in-out infinite}",
    "spin": "@keyframes a{from{transform:rotate(0)}to{transform:rotate(360deg)}}#ic{animation:a 1.4s cubic-bezier(.6,0,.4,1) both}",
    "draw": "@keyframes a{from{stroke-dashoffset:var(--len)}to{stroke-dashoffset:0}}"
            "#ic *{stroke-dasharray:var(--len);animation:a 1.6s ease-out both}",
    "bounce": "@keyframes a{0%{transform:translateY(-60%);opacity:0}40%{transform:translateY(0);opacity:1}60%{transform:translateY(-12%)}"
              "80%{transform:translateY(0)}90%{transform:translateY(-3%)}100%{transform:translateY(0)}}#ic{animation:a 1.2s ease-out both}",
}


def size_of(s):
    w, h = (int(x) for x in str(s).lower().split("x"))
    return w, h


def lottie_js():
    """lottie-web from npm, cached (MIT licence)."""
    js = CACHE / "lottie.min.js"
    if js.exists():
        return js.read_text(encoding="utf-8")
    CACHE.mkdir(parents=True, exist_ok=True)
    meta = json.loads(urllib.request.urlopen("https://registry.npmjs.org/lottie-web/latest", timeout=60).read())
    tgz = CACHE / "lottie.tgz"
    tgz.write_bytes(urllib.request.urlopen(meta["dist"]["tarball"], timeout=120).read())
    import tarfile
    with tarfile.open(tgz) as tf:
        member = tf.extractfile("package/build/player/lottie.min.js")
        js.write_bytes(member.read())
    return js.read_text(encoding="utf-8")


def _encode(frames_dir, fps, out, alpha=False):
    out = Path(out)
    if alpha or out.suffix.lower() == ".webm":
        cmd = ["ffmpeg", "-y", "-v", "error", "-framerate", str(fps), "-i", str(Path(frames_dir) / "f%05d.png"),
               "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "0", "-crf", "30", "-auto-alt-ref", "0", str(out.with_suffix(".webm"))]
        out = out.with_suffix(".webm")
    else:
        cmd = ["ffmpeg", "-y", "-v", "error", "-framerate", str(fps), "-i", str(Path(frames_dir) / "f%05d.png"),
               "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-shortest",
               "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", str(out)]
    subprocess.run(cmd, check=True)
    return out


def _capture(page_html, w, h, frames, fps, set_frame_js, out_dir, transparent=False):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": w, "height": h})
        pg.set_content(page_html)
        pg.wait_for_function("window.__ready === true", timeout=20000)
        for i in range(frames):
            pg.evaluate(set_frame_js, {"i": i, "t": i / fps})
            pg.screenshot(path=str(Path(out_dir) / f"f{i:05d}.png"), omit_background=transparent)
        b.close()


def lottie(src, out, size="1080x1920", bg="#ffffff", scale=0.7, loops=1, fps=30, alpha=False, _js=None):
    data = json.loads(Path(src).read_text(encoding="utf-8"))
    w, h = size_of(size)
    lf = float(data.get("fr", 30)) or 30.0
    n_src = int(round(float(data.get("op", 60)) - float(data.get("ip", 0))))
    dur = n_src / lf * max(1, loops)
    frames = max(1, int(round(dur * fps)))
    box = int(min(w, h) * scale)
    page = f"""<!doctype html><html><head><style>html,body{{margin:0;width:{w}px;height:{h}px;overflow:hidden;
      background:{'transparent' if alpha else html.escape(bg)}}}#a{{position:absolute;left:{(w - box) // 2}px;top:{(h - box) // 2}px;width:{box}px;height:{box}px}}</style>
      <script>{_js if _js is not None else lottie_js()}</script></head><body><div id="a"></div><script>
      window.__anim = lottie.loadAnimation({{container: document.getElementById('a'), renderer: 'svg', loop: false, autoplay: false,
        animationData: {json.dumps(data)}}});
      window.__anim.addEventListener('DOMLoaded', () => window.__ready = true);
      </script></body></html>"""
    with tempfile.TemporaryDirectory() as tmp:
        set_js = f"""({{i}}) => {{ const total = {n_src}; const f = (i * {lf} / {fps}) % total; window.__anim.goToAndStop(f, true); }}"""
        _capture(page, w, h, frames, fps, set_js, tmp, transparent=alpha)
        res = _encode(tmp, fps, out, alpha)
    return {"out": str(res), "frames": frames, "seconds": round(frames / fps, 2), "source_fps": lf}


def _ink_for(bg):
    """Dark or light label text, whichever reads on the background colour."""
    m = re.fullmatch(r"#?([0-9a-fA-F]{6})", bg.strip())
    if not m:
        return "#ffffff"
    r, g, b = (int(m.group(1)[i:i + 2], 16) / 255 for i in (0, 2, 4))
    lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in (r, g, b)]
    lum = 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]
    return "#14231d" if lum > 0.4 else "#ffffff"


def _font_face():
    """@font-face for the free Readex Pro font (a cached copy, else the one in the plugin), so Arabic looks the same everywhere."""
    import os
    cache = Path(os.environ.get("CS_CACHE", Path.home() / ".cache" / "content-studio")) / "fonts"
    shipped = Path(__file__).resolve().parents[3] / "assets" / "src" / "ReadexPro-VF.ttf"
    for f in ((sorted(cache.glob("ReadexPro*.ttf")) + sorted(cache.glob("readexpro*.ttf"))) if cache.exists() else []) + ([shipped] if shipped.exists() else []):
        import base64
        data = base64.b64encode(f.read_bytes()).decode()
        return f"@font-face{{font-family:'Readex Pro';font-weight:160 700;src:url(data:font/ttf;base64,{data})}}"
    return ""


def icon(src, out, preset="pop", seconds=3.0, size="1080x1080", bg="#1f3d2f", color="#e9b44c", label=None, fps=30):
    if preset not in CSS:
        raise SystemExit(f"unknown preset {preset}; choose from {', '.join(PRESETS)}")
    w, h = size_of(size)
    svg = Path(src).read_text(encoding="utf-8")
    box = int(min(w, h) * 0.42)
    lab = f'<div id="lb">{html.escape(label)}</div>' if label else ""
    page = f"""<!doctype html><html><head><style>{_font_face()}html,body{{margin:0;width:{w}px;height:{h}px;overflow:hidden;background:{html.escape(bg)};
      display:flex;flex-direction:column;align-items:center;justify-content:center;font-family:'Readex Pro','IBM Plex Sans Arabic','Noto Sans Arabic',sans-serif}}
      #ic{{width:{box}px;height:{box}px;color:{html.escape(color)};transform-origin:50% 50%}}#ic svg{{width:100%;height:100%}}
      #lb{{color:{_ink_for(bg)};font-weight:600;font-size:{int(min(w, h) * 0.07)}px;margin-top:{int(h * 0.04)}px;text-align:center;max-width:86%}}
      {CSS[preset]}</style></head><body dir="auto"><div id="ic">{svg}</div>{lab}<script>
      document.querySelectorAll('#ic svg *').forEach(e => {{ try {{ const l = e.getTotalLength ? e.getTotalLength() : 0;
        if (l) e.style.setProperty('--len', l); }} catch (_) {{}} }});
      document.getAnimations().forEach(a => a.pause()); window.__ready = true;
      </script></body></html>"""
    frames = int(round(seconds * fps))
    with tempfile.TemporaryDirectory() as tmp:
        set_js = "({t}) => { document.getAnimations().forEach(a => { a.pause(); a.currentTime = t * 1000; }); }"
        _capture(page, w, h, frames, fps, set_js, tmp)
        res = _encode(tmp, fps, out)
    return {"out": str(res), "preset": preset, "seconds": seconds}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("presets")
    lo = sub.add_parser("lottie")
    lo.add_argument("src")
    lo.add_argument("--out", required=True)
    lo.add_argument("--size", default="1080x1920")
    lo.add_argument("--bg", default="#ffffff")
    lo.add_argument("--scale", type=float, default=0.7)
    lo.add_argument("--loops", type=int, default=1)
    lo.add_argument("--fps", type=int, default=30)
    lo.add_argument("--alpha", action="store_true")
    ic = sub.add_parser("icon")
    ic.add_argument("src")
    ic.add_argument("--out", required=True)
    ic.add_argument("--preset", default="pop", choices=list(PRESETS))
    ic.add_argument("--seconds", type=float, default=3.0)
    ic.add_argument("--size", default="1080x1080")
    ic.add_argument("--bg", default="#1f3d2f")
    ic.add_argument("--color", default="#e9b44c")
    ic.add_argument("--label")
    a = ap.parse_args(argv)
    if not shutil.which("ffmpeg") and a.cmd != "presets":
        raise SystemExit("FFmpeg is needed: see install/check.py")
    if a.cmd == "presets":
        res = PRESETS
    elif a.cmd == "lottie":
        res = lottie(a.src, a.out, a.size, a.bg, a.scale, a.loops, a.fps, a.alpha)
    else:
        res = icon(a.src, a.out, a.preset, a.seconds, a.size, a.bg, a.color, a.label)
    print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
