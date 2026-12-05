#!/usr/bin/env python3
"""Content Studio character lab: you, a person who agreed, or an original character, in new images and videos.

  character.py consent  --id noor --name "Noor" --relation self|consented|original [--note "..."]
  character.py register --id noor photo1.jpg photo2.jpg clip.mp4 [--describe "short hair, green scarf"]
                        -> reference stills (sharpest frames, face found when there is one)
  character.py image    --id noor --prompt "in a bright cafe, holding a cup" --out dir [--ref 1]
                        a new image with the same person or character
  character.py talk     --id noor --audio line.wav --out talk.mp4 [--ref 1] [--size 1080x1920]
                        the character saying the audio (lip-synced on a free Space, else a moving still)
  character.py scene    --id noor --image new.png --prompt "she turns and smiles" --out clip.mp4
                        a short clip from a new image (Wan 2.2, Apache-2.0, free Space)
  character.py list

Routes, free first:
  image  Qwen-Image-Edit (Apache-2.0) on a free Hugging Face Space.
  talk   LeapTalk talking-head Space (about 9 s per call; longer audio is done in parts and joined),
         else the reference still with slow camera motion and the audio (marked: not lip-synced).
  scene  ai-media's Wan 2.2 image-to-video route.
Nothing runs without a consent record. Public figures and characters owned by others are never cloned.
Every output gets <name>.ai.json (route, model, licence, consent, ai_generated) for the AI label.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
SK = HERE.parents[1]
sys.path.insert(0, str(SK / "ai-media" / "scripts"))
sys.path.insert(0, str(SK / "clipper" / "scripts"))

STORE = Path(os.environ.get("CS_CHARACTERS", Path.home() / ".content-studio" / "characters"))
RELATIONS = ("self", "consented", "original")
ROUTES = {
    "klein-edit": {"space": "prithivMLmods/Flux.2-Klein-Edit-Ultra-Fast", "model": "FLUX.2 klein 4B edit",
                   "licence": "Apache-2.0; Hugging Face Spaces terms", "mcp": True},
    "qwen-edit": {"space": "akhaliq/Qwen-Image-Edit-2511-LoRAs-Fast", "model": "Qwen-Image-Edit-2511 (new angle)",
                  "licence": "Apache-2.0; Hugging Face Spaces terms", "mcp": True},
    "latentsync-space": {"space": "fffiloni/LatentSync", "model": "LatentSync", "licence": "LatentSync code Apache-2.0, weights OpenRAIL++; Hugging Face Spaces terms", "mcp": True},
    "leaptalk": {"space": "hugging-apps/leaptalk-talking-head", "model": "LeapTalk", "licence": "Apache-2.0; Hugging Face Spaces terms", "mcp": True},
    "still-motion": {"model": "FFmpeg zoompan on the reference still", "licence": "the user's own image"},
    "wan": {"model": "Wan 2.2 I2V", "licence": "Apache-2.0; Hugging Face Spaces terms"},
    "flux-klein-kaggle": {"model": "FLUX.2 klein 4B on your free Kaggle GPU", "licence": "Apache-2.0"},
    "latentsync-kaggle": {"model": "LatentSync 1.5 on your free Kaggle GPU", "licence": "Apache-2.0"},
}


class Unavailable(Exception):
    """This route is not set up or is over its free allowance: try the next one."""


class NoConsent(Exception):
    pass


def ff(*args):
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, args)], capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(r.stderr.strip()[-400:])


def duration(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)], capture_output=True, text=True)
    return float(r.stdout.strip() or 0)


def cdir(cid):
    d = STORE / re.sub(r"[^\w.-]", "_", cid)
    d.mkdir(parents=True, exist_ok=True)
    return d


def record(path, **kw):
    rec = {"ai_generated": True, "made": time.strftime("%Y-%m-%dT%H:%M:%S"), **kw}
    Path(str(path) + ".ai.json").write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
    return rec


# ---------------------------------------------------------------- consent and registry
def set_consent(cid, name, relation, note=""):
    if relation not in RELATIONS:
        raise ValueError(f"relation must be one of {RELATIONS}")
    if relation == "consented" and not note.strip():
        raise ValueError("for another person, note where their written consent is kept")
    if relation == "original" and not note.strip():
        raise ValueError("for an original character, note who created it (it must not be someone else's character)")
    rec = {"id": cid, "name": name, "relation": relation, "note": note, "date": time.strftime("%Y-%m-%d"),
           "uses": "this profile's content only; AI label on every post; never to impersonate"}
    (cdir(cid) / "consent.json").write_text(json.dumps(rec, ensure_ascii=False, indent=1))
    return rec


def get_consent(cid):
    p = cdir(cid) / "consent.json"
    if not p.exists():
        raise NoConsent(f"no consent record for character '{cid}'. Run: character.py consent --id {cid} --name ... --relation self")
    return json.loads(p.read_text())


def load(cid):
    p = cdir(cid) / "character.json"
    return json.loads(p.read_text()) if p.exists() else {"id": cid, "refs": [], "describe": ""}


def save(cid, data):
    (cdir(cid) / "character.json").write_text(json.dumps(data, ensure_ascii=False, indent=1))


def sharpness(path):
    """Variance of the Laplacian: higher is sharper. Falls back to file size without OpenCV."""
    try:
        import cv2
        img = cv2.imread(str(path), cv2.IMREAD_GRAYSCALE)
        return float(cv2.Laplacian(img, cv2.CV_64F).var()) if img is not None else 0.0
    except ImportError:
        return float(Path(path).stat().st_size)


def face_box(path):
    try:
        import cv2
        import clip
        img = cv2.imread(str(path))
        faces = clip.face_detector()(img) if img is not None else []
        return max(faces, key=lambda f: f[2] * f[3]) if faces else None
    except Exception:
        return None


def register(cid, sources, describe="", per_video=6, keep=4):
    get_consent(cid)
    d = cdir(cid) / "refs"
    d.mkdir(exist_ok=True)
    cands = []
    tmp = Path(tempfile.mkdtemp())
    for src in sources:
        src = Path(src)
        if src.suffix.lower() in (".mp4", ".mov", ".m4v", ".webm", ".mkv"):
            dur = duration(src)
            for i in range(per_video):
                t = dur * (i + 0.5) / per_video
                out = tmp / f"{src.stem}-{i}.jpg"
                ff("-ss", f"{t:.2f}", "-i", src, "-frames:v", "1", "-q:v", "2", out)
                cands.append(out)
        else:
            cands.append(src)
    scored = []
    for c in cands:
        box = face_box(c)
        scored.append((1 if box else 0, sharpness(c), c, box))
    scored.sort(key=lambda x: (x[0], x[1]), reverse=True)
    data = load(cid)
    data["describe"] = describe or data.get("describe", "")
    for _, sharp, c, box in scored[:keep]:
        n = len(data["refs"]) + 1
        dst = d / f"ref-{n:02d}{c.suffix.lower() if c.suffix.lower() in ('.jpg', '.jpeg', '.png', '.webp') else '.jpg'}"
        shutil.copy(c, dst)
        data["refs"].append({"file": str(dst), "face": [int(v) for v in box] if box else None, "sharpness": round(sharp, 1)})
    save(cid, data)
    return {"id": cid, "refs": [r["file"] for r in data["refs"]], "faces_found": sum(1 for r in data["refs"] if r["face"])}


def ref_path(cid, ref=1):
    refs = load(cid)["refs"]
    if not refs:
        raise ValueError(f"character '{cid}' has no reference images yet; run register first")
    return refs[min(max(ref, 1), len(refs)) - 1]["file"]


# ---------------------------------------------------------------- spaces
def space_client(space):
    gc = __import__("gradio_client")
    tok = os.environ.get("HF_TOKEN")
    if tok:
        for kw in ("token", "hf_token"):
            try:
                return gc.Client(space, verbose=False, **{kw: tok})
            except TypeError:
                continue
    return gc.Client(space, verbose=False)


def _file_from(res, exts):
    items = res if isinstance(res, (list, tuple)) else [res]
    for x in items:
        if isinstance(x, dict):
            x = x.get("path") or x.get("video") or x.get("value")
            if isinstance(x, dict):
                x = x.get("path")
        if isinstance(x, str) and Path(x).is_file() and x.lower().endswith(exts):
            return x
    raise Unavailable("the Space returned no file")


# ---------------------------------------------------------------- image
def _kaggle():
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "production" / "scripts"))
    try:
        import gpu_kaggle
    except ImportError:
        raise Unavailable("Kaggle runner missing")
    ok, why = gpu_kaggle.ready()
    if not ok:
        raise Unavailable(f"Kaggle GPU: {why}")
    return gpu_kaggle


def image_kaggle(src, full, out):
    k = _kaggle()
    work = Path(tempfile.mkdtemp())
    try:
        k.run_job("image", {"input": src}, {"prompt": full}, work)
    except k.Unavailable as e:
        raise Unavailable(str(e))
    ff("-i", work / "image0.png", out)
    return "flux-klein-kaggle"


def image(cid, prompt, out_dir, ref=1, _client=None, seed=None, routes=None):
    consent = get_consent(cid)
    src = ref_path(cid, ref)
    desc = load(cid).get("describe", "")
    full = (f"Keep the same person exactly: same face, hair and features{', ' + desc if desc else ''}. {prompt}. "
            "Natural photo, no text, no logos.")
    Path(out_dir).mkdir(parents=True, exist_ok=True)
    out = Path(out_dir) / f"{cid}-{time.strftime('%H%M%S')}.png"
    errors = []
    for fn in routes or (image_space, image_qwen_angle, image_kaggle):
        try:
            route = fn(src, full, out, _client, seed) if fn in (image_space, image_qwen_angle) else fn(src, full, out)
            break
        except Unavailable as e:
            errors.append(str(e))
    else:
        raise Unavailable("; ".join(errors))
    record(out, route=route, prompt=prompt, reference=src, consent={k: consent[k] for k in ("name", "relation")}, **ROUTES[route])
    return str(out)


def _b64_image(res):
    """These Spaces return {"image": <base64 PNG or data URL>}; also accept a file path."""
    import base64
    if isinstance(res, (list, tuple)) and res:
        res = res[0]
    val = (res.get("image") or res.get("path")) if isinstance(res, dict) else res
    if isinstance(val, dict):
        val = val.get("path") or val.get("url")
    if isinstance(val, (list, tuple)) and val:
        val = val[0]
    if isinstance(val, str) and len(val) < 1024 and not val.startswith("data:") and Path(val).is_file():
        return Path(val).read_bytes()
    if isinstance(val, str) and len(val) > 100:
        return base64.b64decode(val.split(",", 1)[1] if val.startswith("data:") else val)
    raise Unavailable("the Space returned no image")


def _ref_b64(src):
    import base64
    tmp = Path(tempfile.mkdtemp()) / "ref.png"
    ff("-i", src, "-vf", "scale='min(1024,iw)':-2", tmp)
    return json.dumps([base64.b64encode(tmp.read_bytes()).decode()])


def _edit_space(key, args):
    def run(src, full, out, _client=None, seed=None):
        try:
            cl = _client or space_client(ROUTES[key]["space"])
            res = cl.predict(_ref_b64(src), full, *args(seed), api_name="/infer" if key == "klein-edit" else "/edit_image")
        except ImportError:
            raise Unavailable("gradio_client not installed (pip install gradio_client)")
        except Exception as e:
            raise Unavailable(f"{ROUTES[key]['model']} Space: {str(e)[:160]}")
        tmp = Path(tempfile.mkdtemp()) / "edit.png"
        tmp.write_bytes(_b64_image(res))
        ff("-i", tmp, out)
        return key
    run.__name__ = f"image_{key.replace('-', '_')}"
    return run


image_space = _edit_space("klein-edit", lambda seed: (seed or 0, seed is None, 768, 1344, 4, 1.0))
image_qwen_angle = _edit_space("qwen-edit", lambda seed: ("Multiple-Angles", seed or 0, seed is None, 1.0, 4))


def talk_latentsync_space(portrait, audio, out, _client=None):
    """Free lip sync on the LatentSync Space: a gently moving video of the still, then the mouth follows the audio."""
    try:
        gc = __import__("gradio_client")
    except ImportError:
        raise Unavailable("gradio_client not installed (pip install gradio_client)")
    tmp = Path(tempfile.mkdtemp())
    face = tmp / "face.mp4"
    talk_still(portrait, audio, face, "720x1280")
    try:
        cl = _client or space_client(ROUTES["latentsync-space"]["space"])
        res = cl.predict(gc.handle_file(str(face)), gc.handle_file(str(audio)), api_name="/generate_lip_sync_video")
    except Exception as e:
        raise Unavailable(f"LatentSync Space: {str(e)[:160]}")
    ff("-i", _file_from(res, (".mp4", ".webm", ".mov")), "-i", audio, "-map", "0:v", "-map", "1:a", "-shortest",
       "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", out)
    return "latentsync-space"


# ---------------------------------------------------------------- talk
def split_audio(audio, part=8.0, tmp=None):
    tmp = Path(tmp or tempfile.mkdtemp())
    tmp.mkdir(parents=True, exist_ok=True)
    dur = duration(audio)
    n = max(1, int(-(-dur // part)))
    parts = []
    for i in range(n):
        p = tmp / f"a{i:02d}.wav"
        ff("-ss", f"{i * part:.3f}", "-t", f"{part:.3f}", "-i", audio, "-ar", "16000", "-ac", "1", p)
        parts.append(p)
    return parts


def talk_leaptalk(portrait, audio, out, _client=None):
    try:
        handle = (lambda p: p) if _client else __import__("gradio_client").handle_file
    except ImportError:
        raise Unavailable("gradio_client not installed (pip install gradio_client)")
    tmp = Path(tempfile.mkdtemp())
    cl = None
    vids = []
    for i, a in enumerate(split_audio(audio, 8.0, tmp)):
        try:
            cl = cl or _client or space_client(ROUTES["leaptalk"]["space"])
            res = cl.predict(handle(str(portrait)), handle(str(a)), 9, 1, 1.0, 42, True, api_name="/generate")
        except Exception as e:
            raise Unavailable(f"LeapTalk Space: {str(e)[:160]}")
        v = tmp / f"v{i:02d}.mp4"
        ff("-i", _file_from(res, (".mp4", ".webm", ".mov")), "-i", a, "-map", "0:v", "-map", "1:a", "-shortest",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", v)
        vids.append(v)
    lst = tmp / "l.txt"
    lst.write_text("".join(f"file '{v}'\n" for v in vids))
    ff("-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", out)
    return "leaptalk"


def talk_kaggle(portrait, audio, out):
    """Lip sync on a free Kaggle GPU: a gently moving video of the still, then LatentSync moves the mouth."""
    k = _kaggle()
    tmp = Path(tempfile.mkdtemp())
    face = tmp / "face.mp4"
    talk_still(portrait, audio, face, "720x1280")
    work = tmp / "out"
    try:
        k.run_job("talk", {"input": face, "audio": audio}, {}, work)
    except k.Unavailable as e:
        raise Unavailable(str(e))
    ff("-i", work / "talk.mp4", "-i", audio, "-map", "0:v", "-map", "1:a", "-shortest", "-c:v", "copy", "-c:a", "aac", out)
    return "latentsync-kaggle"


def talk_still(portrait, audio, out, size="1080x1920"):
    import ai_media
    tmp = Path(tempfile.mkdtemp())
    clip_ = tmp / "still.mp4"
    ai_media.animate(portrait, clip_, dur=max(1.0, duration(audio)), size=size, move="in")
    ff("-i", clip_, "-i", audio, "-map", "0:v", "-map", "1:a", "-shortest", "-c:v", "copy", "-c:a", "aac", out)
    return "still-motion"


def finish_vertical(src, out, size="1080x1920"):
    w, h = (int(x) for x in size.split("x"))
    ff("-i", src, "-vf", f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},fps=30,format=yuv420p",
       "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-c:a", "aac", out)


def talk(cid, audio, out, ref=1, size="1080x1920", routes=None):
    consent = get_consent(cid)
    portrait = ref_path(cid, ref)
    tmp = Path(tempfile.mkdtemp()) / "raw.mp4"
    errors = []
    for fn in routes or (talk_leaptalk, talk_latentsync_space, talk_kaggle, talk_still):
        try:
            route = fn(portrait, audio, tmp) if fn is not talk_still else fn(portrait, audio, tmp, size)
            break
        except Unavailable as e:
            errors.append(str(e))
    else:
        raise Unavailable("; ".join(errors))
    finish_vertical(tmp, out, size)
    record(out, route=route, audio=str(audio), reference=portrait, lip_synced=route != "still-motion",
           consent={k: consent[k] for k in ("name", "relation")}, **ROUTES.get(route, {}))
    return {"out": str(out), "route": route, "lip_synced": route != "still-motion", "notes": errors}


# ---------------------------------------------------------------- scene
def scene(cid, image_path, prompt, out, dur=3.5, size="1080x1920"):
    consent = get_consent(cid)
    import ai_media
    try:
        ai_media.video(image_path, prompt, out, dur=dur, size=size)
    except ai_media.Unavailable as e:
        raise Unavailable(str(e))
    record(out, route="wan", prompt=prompt, image=str(image_path), consent={k: consent[k] for k in ("name", "relation")}, **ROUTES["wan"])
    return str(out)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("consent"); c.add_argument("--id", required=True); c.add_argument("--name", required=True)
    c.add_argument("--relation", required=True, choices=RELATIONS); c.add_argument("--note", default="")
    r = sub.add_parser("register"); r.add_argument("--id", required=True); r.add_argument("sources", nargs="+"); r.add_argument("--describe", default="")
    i = sub.add_parser("image"); i.add_argument("--id", required=True); i.add_argument("--prompt", required=True); i.add_argument("--out", required=True); i.add_argument("--ref", type=int, default=1)
    t = sub.add_parser("talk"); t.add_argument("--id", required=True); t.add_argument("--audio", required=True); t.add_argument("--out", required=True)
    t.add_argument("--ref", type=int, default=1); t.add_argument("--size", default="1080x1920")
    s = sub.add_parser("scene"); s.add_argument("--id", required=True); s.add_argument("--image", required=True); s.add_argument("--prompt", required=True); s.add_argument("--out", required=True)
    sub.add_parser("list")
    a = ap.parse_args(argv)
    try:
        if a.cmd == "consent":
            res = set_consent(a.id, a.name, a.relation, a.note)
        elif a.cmd == "register":
            res = register(a.id, a.sources, a.describe)
        elif a.cmd == "image":
            res = {"out": image(a.id, a.prompt, a.out, a.ref)}
        elif a.cmd == "talk":
            res = talk(a.id, a.audio, a.out, a.ref, a.size)
        elif a.cmd == "scene":
            res = {"out": scene(a.id, a.image, a.prompt, a.out)}
        else:
            res = [load(p.name) | {"consent": (json.loads((p / "consent.json").read_text()) if (p / "consent.json").exists() else None)}
                   for p in sorted(STORE.glob("*")) if p.is_dir()]
    except (Unavailable, NoConsent, ValueError) as e:
        print(json.dumps({"error": str(e), "kind": type(e).__name__}, ensure_ascii=False))
        return 2
    print(json.dumps(res, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
