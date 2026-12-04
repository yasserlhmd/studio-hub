#!/usr/bin/env python3
"""Content Studio cutout: remove photo backgrounds (products, dishes, people) for free, offline.

  cutout.py IMG [IMG ...] --out DIR [--model isnet-general-use|u2netp|u2net_human_seg|birefnet-general]
            [--bg "#F4EFE6"|transparent] [--size 1080x1350] [--pad 0.10] [--shadow] [--alpha-matting]

For each image writes DIR/<name>.cutout.png (transparent, trimmed) and, unless --bg transparent,
DIR/<name>.placed.png: the subject centred on a brand-colour canvas with an optional soft shadow.
Also prints a coverage score per image (share of pixels kept) so odd results can be flagged.
Engine: rembg (MIT). Models download once from the rembg GitHub releases into ~/.u2net.
"""
import argparse
import json
import sys
from pathlib import Path


def hex_rgb(h):
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def cut(img, session, alpha_matting=False):
    from rembg import remove
    out = remove(img, session=session, alpha_matting=alpha_matting, post_process_mask=True)
    return out.convert("RGBA")


def trim(rgba, thresh=8):
    a = rgba.split()[-1].point(lambda v: 255 if v > thresh else 0)
    box = a.getbbox()
    return rgba.crop(box) if box else rgba


def place(subject, size, bg, pad=0.10, shadow=True):
    from PIL import Image, ImageFilter
    W, H = size
    canvas = Image.new("RGBA", (W, H), hex_rgb(bg) + (255,))
    maxw, maxh = int(W * (1 - 2 * pad)), int(H * (1 - 2 * pad))
    s = min(maxw / subject.width, maxh / subject.height)
    subj = subject.resize((max(1, int(subject.width * s)), max(1, int(subject.height * s))), Image.LANCZOS)
    x, y = (W - subj.width) // 2, (H - subj.height) // 2
    if shadow:
        a = subj.split()[-1]
        sh = Image.new("RGBA", subj.size, (0, 0, 0, 0))
        sh.putalpha(a.point(lambda v: int(v * 0.35)))
        sh = sh.resize((subj.width, max(1, int(subj.height * 0.18))))
        blur = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        blur.alpha_composite(sh, (x, y + subj.height - sh.height // 2))
        blur = blur.filter(ImageFilter.GaussianBlur(radius=max(6, W // 80)))
        canvas.alpha_composite(blur)
    canvas.alpha_composite(subj, (x, y))
    return canvas.convert("RGB")


def coverage(rgba):
    a = rgba.split()[-1]
    hist = a.histogram()
    kept = sum(hist[128:])
    return kept / max(1, rgba.width * rgba.height)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("images", nargs="+")
    ap.add_argument("--out", required=True)
    ap.add_argument("--model", default="isnet-general-use")
    ap.add_argument("--bg", default="#FFFFFF")
    ap.add_argument("--size", default="1080x1350")
    ap.add_argument("--pad", type=float, default=0.10)
    ap.add_argument("--shadow", action="store_true")
    ap.add_argument("--alpha-matting", action="store_true", help="finer hair and fur edges, slower")
    x = ap.parse_args()
    try:
        from PIL import Image, ImageOps
        from rembg import new_session
    except ImportError:
        sys.exit('rembg is not installed. Run: pip install "rembg[cpu]"')
    out = Path(x.out)
    out.mkdir(parents=True, exist_ok=True)
    session = new_session(x.model)
    W, H = (int(v) for v in x.size.lower().split("x"))
    report = []
    for p in x.images:
        p = Path(p)
        img = ImageOps.exif_transpose(Image.open(p)).convert("RGB")
        rgba = cut(img, session, x.alpha_matting)
        cov = coverage(rgba)
        t = trim(rgba)
        cp = out / f"{p.stem}.cutout.png"
        t.save(cp)
        row = {"image": p.name, "cutout": cp.name, "kept": round(cov, 3)}
        if cov < 0.03:
            row["warning"] = "almost nothing kept: the subject may not have been found"
        elif cov > 0.92:
            row["warning"] = "almost everything kept: the background may not have been removed"
        if x.bg != "transparent":
            pp = out / f"{p.stem}.placed.png"
            place(t, (W, H), x.bg, x.pad, x.shadow).save(pp)
            row["placed"] = pp.name
        report.append(row)
    (out / "cutout.report.json").write_text(json.dumps(report, ensure_ascii=False, indent=1))
    print(json.dumps(report, ensure_ascii=False))


if __name__ == "__main__":
    main()
