"""Make the demo media used in the docs with Content Studio's own tools.

Photos come from scikit-image's bundled samples (coffee: CC0; rocket: NASA, public domain). No photos of people are used,
so no account, key or network is needed apart from the free fonts and the cutout model.
Run: python3 assets/src/demo.py  -> /tmp/cs-demo
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

import skimage.data as sd
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
S = ROOT / "skills"
D = Path("/tmp/cs-demo")
PY = sys.executable


def run(*a):
    r = subprocess.run([PY, *map(str, a)], capture_output=True, text=True)
    if r.returncode:
        print("failed:", a[:2], r.stderr[-400:])
    return r


def photos():
    for n, f, size in (("coffee", sd.coffee, (1200, 800)), ("rocket", sd.rocket, (1200, 800))):
        Image.fromarray(f()).resize(size, Image.LANCZOS).save(D / f"{n}.jpg", quality=95)


CAFE = {"zip_name": "bloom-cold-brew", "brand": {"handle": "@bloom.cafe", "dir": "ltr", "lang": "en", "swipe_text": "Swipe",
        "colors": {"primary": "#6B3E26", "secondary": "#2B1810", "accent": "#E9A23B", "background": "#FBF6EE", "text": "#2B1810", "good": "#4E7D4F", "bad": "#C2502E"},
        "fonts": {"arabic": "Readex Pro", "latin": "Poppins"}},
        "sets": [{"name": "carousel", "kind": "carousel", "canvas": {"w": 1080, "h": 1350}, "items": [
            {"layout": "cover", "kicker": "Home barista", "headline": "Cold brew in\n3 easy steps", "body": "No machine. Just a jar and 12 hours.", "photo": str(D / "coffee-warm.jpg"), "photo_source": "user"},
            {"layout": "statement", "tone": "brand", "kicker": "Step 1", "headline": "Coarse grind,\n1 to 8", "body": "80 g of coarse coffee for every 640 ml of cold water. Fine grounds turn it bitter.", "art": "arrows"},
            {"layout": "chips", "tone": "good", "headline": "You need", "items": ["A big jar", "Coarse coffee", "Cold water", "A sieve", "12 hours"]},
            {"layout": "stat", "tone": "brand", "kicker": "Step 2", "stat_value": "12 h", "stat_label": "in the fridge", "body": "Steep it cold and slow. Less acid, more chocolate notes."},
            {"layout": "cta", "kicker": "Step 3", "headline": "Strain, pour,\nsave this post", "body": "Mix 1 to 1 with milk or water. Tag us when you try it.", "art": "save"}]}]}

LABEL = {"zip_name": "label-mistakes", "brand": {"handle": "@noor.eats", "dir": "rtl", "lang": "ar", "swipe_text": "اسحب",
         "colors": {"primary": "#0F6E5C", "secondary": "#0A3D33", "accent": "#F2B544", "background": "#FFFFFF", "text": "#10231F", "good": "#1F8A5B", "bad": "#D9532B"},
         "fonts": {"arabic": "Readex Pro", "latin": "Readex Pro"}},
         "sets": [{"name": "carousel", "kind": "carousel", "canvas": {"w": 1080, "h": 1350}, "items": [
             {"layout": "cover", "kicker": "اقرا الملصق صح", "headline": "٣ أخطاء\nفي قراءة الملصق", "body": "الثالث يسويه أغلب الناس", "art": "label"},
             {"layout": "statement", "tone": "bad", "kicker": "الخطأ الأول", "headline": "تشوف السعرات\nوتنسى الحصة", "body": "الأرقام مكتوبة لحصة وحدة، والكيس فيه ٣ حصص أحياناً."},
             {"layout": "chips", "tone": "bad", "headline": "أسماء ثانية للسكر", "items": ["شراب الذرة", "دكستروز", "مالتوز", "عسل", "دبس"]},
             {"layout": "stat", "tone": "good", "kicker": "القاعدة", "stat_value": "٥ مكونات", "stat_label": "أو أقل، كلها تعرفها", "body": "كل ما قصرت القائمة، كان الأكل أقرب للطبيعي."},
             {"layout": "cta", "headline": "احفظ البوست\nللمرة الجاية", "body": "وأرسله لأحد يتسوق معك.", "art": "save"}]}]}


def words(lang, toks, t0=0.3, step=0.42):
    ws, t = [], t0
    for w in toks:
        ws.append({"start": round(t, 2), "end": round(t + step - 0.04, 2), "word": " " + w, "p": 0.99})
        t += step
    return {"language": lang, "duration": 4.0, "segments": [{"start": ws[0]["start"], "end": ws[-1]["end"], "text": " ".join(toks), "words": ws}]}


def main():
    D.mkdir(exist_ok=True)
    photos()
    g = S / "production/scripts/grade.py"
    (D / "looks").mkdir(exist_ok=True)
    for img in ("coffee", "rocket"):
        for look in ("clean", "film", "teal_orange", "warm", "golden", "cool", "moody", "vintage", "matte", "bw", "bright"):
            run(g, "grade", D / f"{img}.jpg", "--look", look, "--out", D / "looks" / f"{img}-{look}.jpg")
    shutil.copy(D / "looks/coffee-warm.jpg", D / "coffee-warm.jpg")
    run(g, "grade", D / "rocket.jpg", "--look", "teal_orange", "--grain", "0.35", "--vignette", "0.4", "--letterbox", "2.39", "--out", D / "rocket-cine.jpg")
    for name, spec in (("cafe", CAFE), ("label", LABEL)):
        (D / f"{name}.json").write_text(json.dumps(spec, ensure_ascii=False))
        run(S / "production/scripts/render.py", "--spec", D / f"{name}.json", "--out", D / name)
    # a vertical clip from a still, then captions in three styles plus Arabic
    run(S / "ai-media/scripts/ai_media.py", "animate", D / "coffee-warm.jpg", "--out", D / "kb.mp4", "--dur", "4", "--move", "in")
    (D / "w_en.json").write_text(json.dumps(words("en", "Cold brew at home in three easy steps".split())))
    (D / "w_ar.json").write_text(json.dumps(words("ar", "القهوة الباردة في البيت بثلاث خطوات".split()), ensure_ascii=False))
    cap = S / "captions/scripts/captions.py"
    for tag, w, style in (("en-karaoke", "w_en", "karaoke"), ("en-bold", "w_en", "bold"), ("en-clean", "w_en", "clean"), ("ar-karaoke", "w_ar", "karaoke")):
        run(cap, "ass", D / f"{w}.json", "--video", D / "kb.mp4", "--style", style, "--accent", "#E9A23B", "--out", D / f"{tag}.ass")
        run(cap, "burn", D / "kb.mp4", D / f"{tag}.ass", "--out", D / f"{tag}.mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "1.9", "-i", D / f"{tag}.mp4", "-frames:v", "1", "-q:v", "2", D / f"{tag}.jpg"])
    # a launch clip for caption and shorts demos
    run(S / "ai-media/scripts/ai_media.py", "animate", D / "looks/rocket-teal_orange.jpg", "--out", D / "kb-launch.mp4", "--dur", "4", "--move", "up")
    (D / "f_en.json").write_text(json.dumps(words("en", "Three two one and we have liftoff".split())))
    (D / "f_ar.json").write_text(json.dumps(words("ar", "ثلاثة اثنين واحد والصاروخ انطلق".split()), ensure_ascii=False))
    for tag, w, style in (("launch-karaoke", "f_en", "karaoke"), ("launch-bold", "f_en", "bold"), ("launch-clean", "f_en", "clean"), ("launch-ar", "f_ar", "karaoke")):
        run(cap, "ass", D / f"{w}.json", "--video", D / "kb-launch.mp4", "--style", style, "--accent", "#EDB44A", "--out", D / f"{tag}.ass")
        run(cap, "burn", D / "kb-launch.mp4", D / f"{tag}.ass", "--out", D / f"{tag}.mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "1.5", "-i", D / f"{tag}.mp4", "-frames:v", "1", "-q:v", "2", D / f"{tag}.jpg"])
    for i, t in enumerate((0.2, 1.4, 2.6, 3.8)):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", D / "kb.mp4", "-frames:v", "1", "-q:v", "2", D / f"kb-{i}.jpg"])
    # motion graphics
    cup = D / "cup.svg"
    cup.write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M4 9h13v5a5 5 0 0 1-5 5H9a5 5 0 0 1-5-5V9z"/><path d="M17 11h1.5a2.5 2.5 0 0 1 0 5H17"/><path d="M8 3c0 1.5 1.5 1.5 1.5 3M12 3c0 1.5 1.5 1.5 1.5 3"/></svg>')
    m = S / "production/scripts/motion.py"
    run(m, "icon", cup, "--preset", "draw", "--label", "Step 1: grind", "--bg", "#FBF6EE", "--color", "#6B3E26", "--size", "540x540", "--seconds", "2", "--out", D / "icon-draw.mp4")
    run(m, "icon", cup, "--preset", "pop", "--label", "Brew", "--bg", "#123A2C", "--color", "#EDB44A", "--size", "540x540", "--seconds", "2", "--out", D / "icon-pop.mp4")
    for n in (2, 10, 20, 45):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", D / "icon-draw.mp4", "-vf", f"select=eq(n\\,{n})", "-frames:v", "1", D / f"icon-{n}.png"])
    # moodboard and cutout
    L = D / "looks"
    run(S / "inspiration/scripts/board.py", "make", L / "coffee-warm.jpg", D / "cafe/carousel-01.png", L / "coffee-vintage.jpg", D / "cafe/carousel-04.png",
        L / "coffee-golden.jpg", D / "cafe/carousel-05.png", "--title", "Warm, slow mornings", "--out", D / "moodboard.jpg")
    run(S / "production/scripts/cutout.py", D / "coffee.jpg", "--model", "isnet-general-use", "--out", D / "cut", "--bg", "#F6EFE1", "--shadow", "--size", "1080x1350")
    print("demo media in", D)


if __name__ == "__main__":
    main()
