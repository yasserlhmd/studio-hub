#!/usr/bin/env python3
"""Content Studio grading and cinema finish: looks, LUTs, film grain, vignette, letterbox,
stabilizing, transitions and speed changes. Free: FFmpeg only; the looks are generated here (MIT),
so no third-party LUT licence is involved.

  grade.py looks                                              list the built-in looks
  grade.py grade in.mp4 --out out.mp4 [--look film] [--strength 0.8] [--auto]
                 [--grain 0.3] [--vignette 0.4] [--letterbox 2.39] [--sharpen 0.3]
                 [--stabilize] [--lut my.cube] [--fps 24]
  grade.py preview in.mp4 --out looks.jpg [--looks film,teal_orange,moody,bw] [--at 2.0]
  grade.py lut --look film --out film.cube [--size 33]      for CapCut, Premiere, Resolve, LumaFusion
  grade.py transition a.mp4 b.mp4 --out ab.mp4 [--type fade] [--dur 0.5]
  grade.py speed in.mp4 --out out.mp4 --factor 0.5 [--smooth]   (0.5 = half speed slow motion)

Works on photos too (grade/preview accept .jpg/.png and write an image when --out is an image).
"""
import argparse
import colorsys
import json
import math
import shutil
import subprocess
import tempfile
from pathlib import Path

IMG = {".jpg", ".jpeg", ".png", ".webp"}
TRANSITIONS = ["fade", "dissolve", "wipeleft", "wiperight", "slideup", "slidedown", "slideleft", "circleopen",
               "circleclose", "radial", "smoothleft", "zoomin", "fadeblack", "fadewhite", "pixelize", "hblur"]


def clamp(x):
    return 0.0 if x < 0 else 1.0 if x > 1 else x


def luma(r, g, b):
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def scurve(x, k=0.25):
    """Gentle S-curve; k=0 is identity."""
    return clamp(x + k * (x - 0.5) * (1 - abs(2 * x - 1)) * 2)


def sat(r, g, b, s):
    y = luma(r, g, b)
    return y + (r - y) * s, y + (g - y) * s, y + (b - y) * s


def split_tone(r, g, b, shadow, highlight, amount):
    y = luma(r, g, b)
    w_s, w_h = (1 - y) ** 2, y ** 2
    return (r + amount * (shadow[0] * w_s + highlight[0] * w_h),
            g + amount * (shadow[1] * w_s + highlight[1] * w_h),
            b + amount * (shadow[2] * w_s + highlight[2] * w_h))


def lift(x, black=0.0, white=1.0):
    return black + x * (white - black)


def look_clean(r, g, b):
    r, g, b = (scurve(c, 0.12) for c in (r, g, b))
    return sat(r, g, b, 1.06)


def look_film(r, g, b):
    r, g, b = (scurve(c, 0.22) for c in (r, g, b))
    r, g, b = split_tone(r, g, b, (-0.02, 0.01, 0.03), (0.05, 0.02, -0.03), 1.0)
    r, g, b = sat(r, g, b, 1.05)
    return tuple(lift(c, 0.03, 0.98) for c in (r, g, b))


def look_teal_orange(r, g, b):
    """Teal shadows and cool tones, warm skin and warm highlights; blues and greens lean teal."""
    r, g, b = (scurve(c, 0.2) for c in (r, g, b))
    h, l, s = colorsys.rgb_to_hls(clamp(r), clamp(g), clamp(b))
    warm = h <= 0.14 or h >= 0.95          # reds, oranges, skin
    if warm:
        r, g, b = colorsys.hls_to_rgb(h, l, min(1.0, s * 1.08))
        return split_tone(r, g, b, (0.0, 0.0, 0.0), (0.04, 0.015, -0.03), 1.0)
    if 0.2 <= h <= 0.75 and s > 0.08:       # greens, cyans and blues move toward teal
        h = h + (0.5 - h) * 0.35
        r, g, b = colorsys.hls_to_rgb(h, l, min(1.0, s * 1.05))
    return split_tone(r, g, b, (-0.05, 0.02, 0.06), (0.0, 0.0, 0.0), 1.0)


def look_warm(r, g, b):
    return sat(*(scurve(c, 0.1) for c in (r * 1.06, g * 1.01, b * 0.92)), 1.04)


def look_golden(r, g, b):
    r, g, b = look_warm(r, g, b)
    return split_tone(r, g, b, (0.02, 0.0, -0.02), (0.06, 0.03, -0.05), 1.0)


def look_cool(r, g, b):
    return sat(*(scurve(c, 0.1) for c in (r * 0.94, g * 1.0, b * 1.07)), 0.98)


def look_moody(r, g, b):
    r, g, b = (scurve(c * 0.92, 0.25) for c in (r, g, b))
    r, g, b = split_tone(r, g, b, (-0.03, 0.02, 0.05), (0.02, 0.01, -0.01), 1.0)
    r, g, b = sat(r, g, b, 0.82)
    return tuple(lift(c, 0.05, 0.95) for c in (r, g, b))


def look_vintage(r, g, b):
    r, g, b = split_tone(r, g, b, (-0.01, 0.04, 0.02), (0.07, 0.04, -0.04), 1.0)
    r, g, b = sat(r, g, b, 0.78)
    return tuple(lift(scurve(c, 0.1), 0.08, 0.93) for c in (r, g, b))


def look_matte(r, g, b):
    r, g, b = sat(r, g, b, 0.92)
    return tuple(lift(c, 0.07, 0.96) for c in (r, g, b))


def look_bw(r, g, b):
    y = scurve(luma(r, g, b), 0.22)
    return y, y, y


def look_bright(r, g, b):
    r, g, b = (clamp(c * 1.06 + 0.02) for c in (r, g, b))
    return sat(r, g, b, 1.1)


LOOKS = {
    "clean": (look_clean, "Natural, slightly crisper. Safe for faces, food and products."),
    "film": (look_film, "Soft film contrast, warm highlights, gentle faded blacks."),
    "teal_orange": (look_teal_orange, "The classic cinema look: teal shadows, warm highlights, skin kept natural."),
    "warm": (look_warm, "Warmer and cosy. Food, cafes, lifestyle."),
    "golden": (look_golden, "Golden hour glow. Outdoor, travel, portraits."),
    "cool": (look_cool, "Cooler and clean. Tech, offices, winter."),
    "moody": (look_moody, "Darker, low saturation, cinematic. Stories, emotional pieces."),
    "vintage": (look_vintage, "Faded, warm, low contrast. Throwbacks and nostalgia."),
    "matte": (look_matte, "Lifted blacks, calm colours. Minimal brands."),
    "bw": (look_bw, "Black and white with punchy contrast."),
    "bright": (look_bright, "Bright and vivid. Social-first, playful brands."),
}


def apply_look(name, rgb, strength=1.0):
    f = LOOKS[name][0]
    out = f(*rgb)
    return tuple(clamp(o * strength + i * (1 - strength)) for o, i in zip(out, rgb))


def write_cube(name, path, size=33, strength=1.0):
    lines = [f'TITLE "Content Studio {name}"', f"LUT_3D_SIZE {size}", "DOMAIN_MIN 0.0 0.0 0.0", "DOMAIN_MAX 1.0 1.0 1.0"]
    n = size - 1
    for bi in range(size):          # .cube order: red changes fastest
        for gi in range(size):
            for ri in range(size):
                r, g, b = apply_look(name, (ri / n, gi / n, bi / n), strength)
                lines.append(f"{r:.6f} {g:.6f} {b:.6f}")
    Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def has_filter(name):
    if not shutil.which("ffmpeg"):
        return False
    out = subprocess.run(["ffmpeg", "-hide_banner", "-filters"], capture_output=True, text=True).stdout
    return any(line.split()[1:2] == [name] for line in out.splitlines() if len(line.split()) > 1)


def probe(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", str(path)],
                       capture_output=True, text=True)
    d = json.loads(r.stdout or "{}")
    v = next((s for s in d.get("streams", []) if s.get("codec_type") == "video"), {})
    a = any(s.get("codec_type") == "audio" for s in d.get("streams", []))
    return {"w": int(v.get("width", 0) or 0), "h": int(v.get("height", 0) or 0), "audio": a,
            "dur": float(d.get("format", {}).get("duration", 0) or 0)}


def finish_chain(look=None, strength=0.8, lut=None, auto=False, grain=0.0, vignette=0.0, letterbox=None,
                 sharpen=0.0, w=1080, h=1920, tmp=None):
    """Return the FFmpeg filter chain for the finish, in a sensible order."""
    vf = []
    if auto and has_filter("normalize"):
        vf.append("normalize=blackpt=black:whitept=white:smoothing=30:independence=0.5:strength=0.6")
    if look:
        cube = write_cube(look, Path(tmp) / f"{look}.cube", 33, strength)
        vf.append(f"lut3d=file='{cube}'")
    if lut:
        vf.append(f"lut3d=file='{lut}'")
    if sharpen > 0:
        vf.append(f"unsharp=5:5:{0.4 + sharpen:.2f}:5:5:0")
    if vignette > 0:
        vf.append(f"vignette=angle={math.pi / 5 + vignette * math.pi / 6:.3f}")
    if grain > 0:
        vf.append(f"noise=c0s={int(4 + grain * 18)}:c0f=t+u")
    if letterbox:
        if h > w:  # vertical video: a 2.39 crop would leave a thin strip, so use slim cinema bars instead
            bar = int(h * 0.06)
        else:
            bar = max(0, int(round((h - w / float(letterbox)) / 2)))
        if bar > 0:
            vf.append(f"drawbox=x=0:y=0:w=iw:h={bar}:color=black:t=fill,drawbox=x=0:y=ih-{bar}:w=iw:h={bar}:color=black:t=fill")
    vf.append("format=yuv420p")
    return ",".join(vf)


def grade(src, out, look="film", strength=0.8, lut=None, auto=False, grain=0.0, vignette=0.0, letterbox=None,
          sharpen=0.0, stabilize=False, fps=None):
    src, out = Path(src), Path(out)
    with tempfile.TemporaryDirectory() as tmp:
        if src.suffix.lower() in IMG:
            from PIL import Image
            with Image.open(src) as _im:
                w, h = _im.size
            vf = finish_chain(look, strength, lut, auto, 0.0, vignette, letterbox, sharpen, w, h, tmp)
            vf = vf.replace(",format=yuv420p", "")
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(src), "-vf", vf, "-frames:v", "1", str(out)], check=True)
            return {"out": str(out), "look": look}
        info = probe(src)
        vf = finish_chain(look, strength, lut, auto, grain, vignette, letterbox, sharpen, info["w"], info["h"], tmp)
        pre = []
        if stabilize:
            if has_filter("vidstabdetect"):
                trf = Path(tmp) / "t.trf"
                subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(src), "-vf", f"vidstabdetect=shakiness=6:result='{trf}'",
                                "-f", "null", "-"], check=True)
                pre.append(f"vidstabtransform=input='{trf}':smoothing=18:zoom=3")
            else:
                pre.append("deshake")
        if fps:
            pre.append(f"fps={fps}")
        chain = ",".join(pre + [vf])
        cmd = ["ffmpeg", "-y", "-v", "error", "-i", str(src), "-vf", chain, "-c:v", "libx264", "-preset", "veryfast",
               "-crf", "18", "-movflags", "+faststart"]
        cmd += ["-c:a", "copy"] if info["audio"] else ["-an"]
        subprocess.run(cmd + [str(out)], check=True)
    return {"out": str(out), "look": look, "strength": strength, "grain": grain, "vignette": vignette,
            "letterbox": letterbox, "stabilized": bool(stabilize)}


def preview(src, out, looks=("clean", "film", "teal_orange", "moody", "vintage", "bw"), at=1.0, width=360):
    from PIL import Image, ImageDraw
    src = Path(src)
    with tempfile.TemporaryDirectory() as tmp:
        frame = Path(tmp) / "f.png"
        if src.suffix.lower() in IMG:
            Image.open(src).convert("RGB").save(frame)
        else:
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(at), "-i", str(src), "-frames:v", "1", str(frame)], check=True)
        base = Image.open(frame).convert("RGB")
        base = base.resize((width, int(base.height * width / base.width)))
        base.save(frame)
        tiles = [("original", base)]
        for lk in looks:
            o = Path(tmp) / f"{lk}.png"
            grade(frame, o, look=lk, strength=1.0)
            tiles.append((lk, Image.open(o).convert("RGB")))
        cols = min(4, len(tiles))
        rows = math.ceil(len(tiles) / cols)
        th = base.height + 34
        sheet = Image.new("RGB", (cols * width + (cols + 1) * 10, rows * th + (rows + 1) * 10), "white")
        d = ImageDraw.Draw(sheet)
        for i, (name, im) in enumerate(tiles):
            x, y = 10 + (i % cols) * (width + 10), 10 + (i // cols) * (th + 10)
            sheet.paste(im, (x, y))
            d.text((x + 4, y + base.height + 8), name, fill="black")
        sheet.save(out, quality=90)
    return {"out": str(out), "looks": list(looks)}


def transition(a, b, out, kind="fade", dur=0.5):
    if kind not in TRANSITIONS:
        raise SystemExit(f"unknown transition {kind}; choose from {', '.join(TRANSITIONS)}")
    ia, ib = probe(a), probe(b)
    off = max(0.0, ia["dur"] - dur)
    vf = (f"[0:v]fps=30,format=yuv420p,setsar=1[v0];[1:v]fps=30,format=yuv420p,setsar=1,scale={ia['w']}:{ia['h']}[v1];"
          f"[v0][v1]xfade=transition={kind}:duration={dur}:offset={off:.3f}[v]")
    cmd = ["ffmpeg", "-y", "-v", "error", "-i", str(a), "-i", str(b)]
    if ia["audio"] and ib["audio"]:
        vf += f";[0:a][1:a]acrossfade=d={dur}[a]"
        cmd += ["-filter_complex", vf, "-map", "[v]", "-map", "[a]", "-c:a", "aac"]
    else:
        cmd += ["-filter_complex", vf, "-map", "[v]", "-an"]
    subprocess.run(cmd + ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18", str(out)], check=True)
    return {"out": str(out), "transition": kind, "duration": round(ia["dur"] + ib["dur"] - dur, 2)}


def atempo_chain(f):
    parts = []
    while f < 0.5:
        parts.append("atempo=0.5")
        f /= 0.5
    while f > 2.0:
        parts.append("atempo=2.0")
        f /= 2.0
    parts.append(f"atempo={f:.4f}")
    return ",".join(parts)


def speed(src, out, factor=0.5, smooth=False):
    """factor < 1 slows down (0.5 = half speed), > 1 speeds up. --smooth makes in-between frames."""
    info = probe(src)
    vf = f"setpts={1 / factor:.5f}*PTS"
    if smooth and factor < 1:
        vf += ",minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:vsbmc=1"
    cmd = ["ffmpeg", "-y", "-v", "error", "-i", str(src), "-vf", vf + ",format=yuv420p"]
    cmd += ["-af", atempo_chain(factor)] if info["audio"] else ["-an"]
    subprocess.run(cmd + ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18", str(out)], check=True)
    return {"out": str(out), "factor": factor, "duration": round(info["dur"] / factor, 2)}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("looks")
    g = sub.add_parser("grade")
    g.add_argument("src")
    g.add_argument("--out", required=True)
    g.add_argument("--look", default="film", choices=list(LOOKS) + ["none"])
    g.add_argument("--strength", type=float, default=0.8)
    g.add_argument("--lut")
    g.add_argument("--auto", action="store_true", help="even out exposure and colour first")
    g.add_argument("--grain", type=float, default=0.0)
    g.add_argument("--vignette", type=float, default=0.0)
    g.add_argument("--letterbox", type=float)
    g.add_argument("--sharpen", type=float, default=0.0)
    g.add_argument("--stabilize", action="store_true")
    g.add_argument("--fps", type=float)
    p = sub.add_parser("preview")
    p.add_argument("src")
    p.add_argument("--out", required=True)
    p.add_argument("--looks", default="clean,film,teal_orange,moody,vintage,bw")
    p.add_argument("--at", type=float, default=1.0)
    lt = sub.add_parser("lut")
    lt.add_argument("--look", required=True, choices=list(LOOKS))
    lt.add_argument("--out", required=True)
    lt.add_argument("--size", type=int, default=33)
    lt.add_argument("--strength", type=float, default=1.0)
    t = sub.add_parser("transition")
    t.add_argument("a")
    t.add_argument("b")
    t.add_argument("--out", required=True)
    t.add_argument("--type", default="fade", choices=TRANSITIONS)
    t.add_argument("--dur", type=float, default=0.5)
    s = sub.add_parser("speed")
    s.add_argument("src")
    s.add_argument("--out", required=True)
    s.add_argument("--factor", type=float, default=0.5)
    s.add_argument("--smooth", action="store_true")
    a = ap.parse_args(argv)
    if a.cmd == "looks":
        res = {k: v[1] for k, v in LOOKS.items()}
    elif a.cmd == "grade":
        res = grade(a.src, a.out, None if a.look == "none" else a.look, a.strength, a.lut, a.auto, a.grain, a.vignette,
                    a.letterbox, a.sharpen, a.stabilize, a.fps)
    elif a.cmd == "preview":
        res = preview(a.src, a.out, [x.strip() for x in a.looks.split(",") if x.strip()], a.at)
    elif a.cmd == "lut":
        res = {"out": str(write_cube(a.look, a.out, a.size, a.strength))}
    elif a.cmd == "transition":
        res = transition(a.a, a.b, a.out, a.type, a.dur)
    else:
        res = speed(a.src, a.out, a.factor, a.smooth)
    print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
