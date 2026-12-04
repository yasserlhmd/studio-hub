#!/usr/bin/env python3
"""Content Studio repurpose: re-render a design spec into other formats.

Usage:
  python3 repurpose.py --design design.json --from carousel --targets reel_video,square,landscape,pdf --out OUTDIR [--seconds 2.5] [--music FILE]

Targets (all re-rendered from the design spec, never cropped):
  reel_frames  9:16 frames with app safe zones (1080x1920)
  reel_video   reel_frames joined into an MP4 slideshow (silent unless --music is given)
  square       1:1 frames (1080x1080) for X and Facebook
  landscape    16:9 frames (1200x675) for X, LinkedIn and YouTube community posts
  pdf          the source set as one PDF (LinkedIn document posts)
Writes repurpose-design.json (the spec it rendered) and prints a JSON summary.
"""
import argparse, copy, json, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RENDER = HERE.parent.parent / "production" / "scripts" / "render.py"

TARGETS = {
    "reel_frames": {"kind": "reel", "canvas": {"w": 1080, "h": 1920}},
    "reel_video": {"kind": "reel", "canvas": {"w": 1080, "h": 1920}},
    "square": {"kind": "carousel", "canvas": {"w": 1080, "h": 1080}},
    "landscape": {"kind": "carousel", "canvas": {"w": 1200, "h": 675}},
}
# text scale per target so dense slides still fit
SCALE = {"square": 0.82, "landscape": 0.62, "reel_frames": 1.0, "reel_video": 1.0}
DEFAULT_SIZES = {"headline_size": 104, "body_size": 44}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--design", required=True)
    ap.add_argument("--from", dest="src", required=True, help="name of the set to repurpose")
    ap.add_argument("--targets", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--seconds", type=float, default=2.5)
    ap.add_argument("--music")
    a = ap.parse_args()
    d = json.loads(Path(a.design).read_text(encoding="utf-8"))
    src = next((s for s in d["sets"] if s["name"] == a.src), None)
    if not src:
        sys.exit(f"set '{a.src}' not found")
    targets = [t.strip() for t in a.targets.split(",") if t.strip()]
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)

    new = {"zip_name": d.get("zip_name", "pack") + "-repurposed", "brand": d["brand"], "sets": [], "texts": {}}
    video_sets = []
    for t in targets:
        if t == "pdf":
            continue
        if t not in TARGETS:
            sys.exit(f"unknown target {t}")
        if t == "reel_video" and "reel_frames" in targets:
            video_sets.append(f"{a.src}-reel_frames")
            continue
        s = {"name": f"{a.src}-{t}", "kind": TARGETS[t]["kind"], "canvas": TARGETS[t]["canvas"], "items": []}
        for it in src["items"]:
            it2 = copy.deepcopy(it)
            k = SCALE[t]
            if k != 1.0:
                for key, base in DEFAULT_SIZES.items():
                    it2[key] = int((it.get(key) or (128 if key == "headline_size" and it.get("layout") == "cover" else base)) * k)
                    if key == "body_size":
                        it2[key] = max(it2[key], 32)  # stays readable on a phone
                if t == "landscape":
                    it2.pop("art", None)  # art is drawn for tall frames and spills out of 16:9
            s["items"].append(it2)
        new["sets"].append(s)
        if t == "reel_video":
            video_sets.append(s["name"])

    pdf_tmp = []
    if "pdf" in targets:
        srcdir = Path(a.design).resolve().parent
        if not any(sorted(c.glob(f"{a.src}-[0-9][0-9].png")) for c in (srcdir / "out", srcdir, out)):
            new["sets"].append(copy.deepcopy(src))  # render the source set so the PDF can be built
            pdf_tmp = [f"{a.src}-{i:02d}.png" for i in range(1, len(src["items"]) + 1)] + [f"{a.src}-preview.jpg"]

    files = []
    if new["sets"]:
        spec_path = out / "repurpose-design.json"
        spec_path.write_text(json.dumps(new, ensure_ascii=False, indent=1), encoding="utf-8")
        cmd = [sys.executable, str(RENDER), "--spec", str(spec_path), "--out", str(out)]
        r = subprocess.run(cmd, capture_output=True, text=True)
        sys.stderr.write(r.stderr)
        if r.returncode:
            sys.exit("render failed")

    for vs in video_sets:
        frames = sorted(out.glob(f"{vs}-[0-9][0-9].png"))
        lst = out / f"{vs}-list.txt"
        lst.write_text("".join(f"file '{f.name}'\nduration {a.seconds}\n" for f in frames) + f"file '{frames[-1].name}'\n")
        mp4 = f"{a.src}-reel.mp4"
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst.name]
        if a.music:
            cmd += ["-stream_loop", "-1", "-i", str(Path(a.music).resolve()), "-filter_complex", "[1:a]volume=-6dB,loudnorm=I=-14:TP=-1.5[a]",
                    "-map", "0:v", "-map", "[a]", "-shortest", "-c:a", "aac", "-b:a", "160k"]
        else:
            cmd += ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-map", "0:v", "-map", "1:a", "-shortest", "-c:a", "aac"]
        cmd += ["-vf", "fps=30,format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-movflags", "+faststart", mp4]
        subprocess.run(cmd, cwd=out, check=True)
        lst.unlink()
        if "reel_frames" not in targets:
            for f in frames:
                f.unlink()
            pv = out / f"{vs}-preview.jpg"
            if pv.exists():
                pv.unlink()
        files.append(mp4)

    if "pdf" in targets:
        from PIL import Image
        srcdir = Path(a.design).resolve().parent
        cands = [srcdir / "out", srcdir, out]
        frames = []
        for c in cands:
            frames = sorted(c.glob(f"{a.src}-[0-9][0-9].png"))
            if frames:
                break
        if frames:
            ims = [Image.open(f).convert("RGB") for f in frames]
            pdf = out / f"{a.src}.pdf"
            ims[0].save(pdf, save_all=True, append_images=ims[1:], resolution=150)
            files.append(pdf.name)
            for n in pdf_tmp:
                (out / n).unlink(missing_ok=True)
        else:
            print(f"note: no rendered {a.src} frames found for the PDF; render the source set first", file=sys.stderr)

    files += sorted(p.name for p in out.glob("*.png"))
    print(json.dumps({"out": str(out), "files": files}, ensure_ascii=False))


if __name__ == "__main__":
    main()
