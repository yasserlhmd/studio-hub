"""The preview page: watch an animation on any phone and fix it before anything is rendered.

`make` writes one self-contained page that plays the storyboard live. There people can change words, seconds, order and look,
remove a scene, or leave a note in their own words. The page hands back a short text; `apply` puts it into the storyboard.
Used through animate.py (preview, apply). Nothing leaves the page unless the person presses the button.
"""
import base64
import html
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

try:
    import animate
    import looks
except ImportError:
    from importlib import import_module as _im
    animate, looks = _im("skills.production.scripts.animate"), _im("skills.production.scripts.looks")

FIELDS = {"kinetic": ["text"], "typewriter": ["text"], "scramble": ["text"], "counter": ["to", "label"], "bars": ["title", "items.*.label"],
          "draw": ["label"], "list": ["title", "items.*"], "quote": ["text", "by"], "split": ["before", "after"], "logo": ["name", "line"],
          "tiles": ["title", "tiles.*.value", "tiles.*.label"], "route": ["title", "points.*.label"], "ticker": ["band", "text"], "cta": ["text", "button"]}
MAX_TEXT, SECONDS = 400, (0.8, 30.0)

NAMES = {  # what each box is called on the page
    "en": {"text": "Words", "title": "Title", "label": "Label", "to": "Number", "items": "Line", "by": "Who said it", "before": "Before", "after": "After", "name": "Name",
           "line": "Line under it", "tiles": "Box", "points": "Place", "band": "Moving band", "button": "Button", "voice": "What the voice says"},
    "ar": {"text": "الكلام", "title": "العنوان", "label": "الوصف", "to": "الرقم", "items": "سطر", "by": "منو قالها", "before": "قبل", "after": "بعد", "name": "الاسم",
           "line": "السطر اللي تحته", "tiles": "مربع", "points": "مكان", "band": "الشريط المتحرك", "button": "الزر", "voice": "شنو يقول الصوت"},
}
UI = {
    "en": {"play": "Play", "pause": "Pause", "style": "Style", "scene": "Scene", "seconds": "Seconds", "earlier": "Move earlier", "later": "Move later", "remove": "Remove", "restore": "Bring back",
           "note": "Anything else to change here? Say it your way", "send": "Send my changes to Claude", "copy": "Copy my changes", "copied": "Copied. Paste it in your chat with Claude.",
           "hold": "Press and hold the text below to copy it.", "ok": "I like it as it is", "none": "No changes yet", "changes": "Changes", "count": "Changed so far:", "sent": "Check the channel.", "unsure": "This may not have reached Claude. Use the copy button.",
           "mute": "The voice comes back in time once Claude puts your changes in.", "fits": "Fits this video", "reset": "Start over", "last": "A video needs at least one scene.", "talk": "Two people talk here. Write what to change below."},
    "ar": {"play": "شغّل", "pause": "وقّف", "style": "الستايل", "scene": "المشهد", "seconds": "الثواني", "earlier": "قدّمه", "later": "أخّره", "remove": "شيله", "restore": "رجّعه",
           "note": "تبي تغيّر شي ثاني هني؟ اكتبه بكلامك", "send": "أرسل تعديلاتي لكلود", "copy": "انسخ تعديلاتي", "copied": "انتسخ. الصقه في محادثتك مع كلود.",
           "hold": "اضغط مطولاً على النص اللي تحت وانسخه.", "ok": "عاجبني مثل ما هو", "none": "ما غيّرت شي للحين", "changes": "التعديلات", "count": "عدد تعديلاتك:", "sent": "شوف المحادثة.", "unsure": "يمكن ما وصل لكلود. استخدم زر النسخ.",
           "mute": "الصوت يرجع يضبط مع الصورة لما كلود يركّب تعديلاتك.", "fits": "يناسب هالفيديو", "reset": "ابدأ من جديد", "last": "الفيديو لازم فيه مشهد واحد على الأقل.", "talk": "هني شخصين يسولفون. اكتب تحت شنو تبي تغيّر."},
}


def _get(sc, path):
    cur = sc
    for k in path.split("."):
        cur = cur[int(k)] if isinstance(cur, list) else cur[k]
    return cur


def fields(sc):
    """[(path, value)] of the words a person may change in this scene."""
    out = []
    for f in FIELDS.get(sc.get("type", "kinetic"), []) + ["voice"]:
        paths = [f]
        if "*" in f:
            head = f.split(".")[0]
            paths = [f.replace("*", str(i)) for i in range(len(sc.get(head) or []))]
        for p in paths:
            try:
                v = _get(sc, p)
            except (KeyError, IndexError, TypeError, ValueError):
                continue
            if isinstance(v, (str, int, float)) and not isinstance(v, bool):
                out.append((p, v))
    return out


def _js(v):
    """JSON that is safe inside a script tag."""
    return json.dumps(v, ensure_ascii=False).replace("<", "\\u003c").replace("\u2028", " ").replace("\u2029", " ")


def _sound(path):
    """The narration as a small file inside the page."""
    path = Path(path)
    with tempfile.TemporaryDirectory() as tmp:
        small = Path(tmp) / "v.mp3"
        if shutil.which("ffmpeg"):
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(path), "-vn", "-ac", "1", "-c:a", "libmp3lame", "-b:a", "64k", str(small)], check=True)
            path = small
        kind = {".m4a": "audio/mp4", ".mp3": "audio/mpeg", ".wav": "audio/wav", ".ogg": "audio/ogg"}.get(path.suffix.lower(), "audio/mpeg")
        return f"data:{kind};base64,{base64.b64encode(path.read_bytes()).decode()}"


def make(story, audio=None, timings=None, lang=None, used=()):
    """The preview page as HTML."""
    _, seconds, (W, H) = animate.build(story, timings, live=True)
    p = animate.build.parts
    if not audio and animate.build.audio_items and shutil.which("ffmpeg"):
        with tempfile.TemporaryDirectory() as tmp:
            sound = _sound(animate.mix_audio(animate.build.audio_items, seconds, Path(tmp) / "voices.wav"))
    else:
        sound = _sound(audio) if audio else ""
    words = " ".join(str(v) for s in p["scenes"] for _, v in fields(s)) + str(story.get("title", ""))
    lang = lang or ("ar" if animate.ARABIC.search(words) else "en")
    top = re.findall(r"@(?:font-face|property)[^{]*\{[^}]*\}", p["css"])  # these only work outside a shadow root
    scenes = [{"seconds": round(float(max(0.8, s.get("seconds", 3))), 2), "talk": s.get("type") in ("presenter", "dialogue"),
               "fields": [{"p": a, "n": NAMES[lang][a.split(".")[0]] + (f" {int(a.split('.')[1]) + 1}" if "." in a else ""), "v": b,
                           "num": not isinstance(b, str)} for a, b in fields(s)]} for s in p["scenes"]]
    data = {"title": str(story.get("title", "")), "look": p["look"], "W": W, "H": H, "fps": p["fps"], "scenes": scenes, "ui": UI[lang], "lang": lang, "sound": sound,
            "css": re.sub(r"@font-face\s*\{[^}]*\}", "", p["css"]), "body": p["body"], "filters": looks.FILTERS, "env": p["env"], "talk": p["talk"], "cams": p["cams"],
            "looks": [{"k": k, "n": looks.LOOKS[k][lang], "d": looks.LOOKS[k][f"say_{lang}"], "s": n < 3} for n, k in enumerate(looks.suggest(words, used))]}
    page = Path(__file__).resolve().parents[1] / "assets" / "preview.html"
    out = page.read_text(encoding="utf-8")
    for k, v in {"LANG": lang, "DIR": "rtl" if lang == "ar" else "ltr", "TITLE": html.escape(data["title"] or "Preview"), "TOP": "".join(top),
                 "FILTERS": looks.FILTERS, "SEEK": animate.SEEK_JS, "DATA": _js(data)}.items():
        out = out.replace(f"/*{k}*/" if k in ("TOP", "SEEK", "DATA") else f"%{k}%", v)
    return out.replace("\u2014", ",")


def read_changes(text):
    """The changes object inside whatever was pasted."""
    a, b = text.find("{"), text.rfind("}")
    try:
        ch = json.loads(text[a:b + 1])
    except ValueError:
        raise SystemExit("no changes found in that text: ask for the text from the preview page's copy button")
    if not isinstance(ch, dict) or ch.get("v") != 1:
        raise SystemExit("that is not from the preview page")
    return ch


def apply(story, changes):
    """Put the page's changes into the storyboard. Only known words, seconds, order and look can change; the rest is ignored."""
    st = json.loads(json.dumps(story))
    scenes, done, skipped, notes, voice = [s for s in st.get("scenes", []) if isinstance(s, dict)], [], [], [], []
    if changes.get("look") is not None:
        if changes["look"] in looks.LOOKS:
            st["look"] = changes["look"]
            done.append(f"look: {changes['look']}")
        else:
            skipped.append("look")
    edits = changes.get("scenes") if isinstance(changes.get("scenes"), dict) else {}
    for key, ed in edits.items():
        if not str(key).isdigit() or int(key) >= len(scenes) or not isinstance(ed, dict):
            skipped.append(f"scene {key}")
            continue
        i, sc = int(key), scenes[int(key)]
        known = dict(fields(sc))
        for path, val in ed.items():
            if path == "seconds":
                try:
                    sc["seconds"] = round(min(SECONDS[1], max(SECONDS[0], float(val))), 2)
                    done.append(f"scene {i + 1}: {sc['seconds']} seconds")
                except (TypeError, ValueError):
                    skipped.append(f"scene {i + 1}: seconds")
            elif path == "note":
                notes.append({"scene": i + 1, "note": str(val)[:MAX_TEXT]})
            elif path in known and isinstance(val, (str, int, float)):
                old, new = known[path], str(val).replace("\u2014", ",").strip()[:MAX_TEXT]
                if not isinstance(old, str):
                    try:
                        new = type(old)(float(new.translate(str.maketrans("٠١٢٣٤٥٦٧٨٩٫", "0123456789."))))
                    except ValueError:
                        skipped.append(f"scene {i + 1}: {path} must be a number")
                        continue
                *head, last = path.split(".")
                box = _get(sc, ".".join(head)) if head else sc
                box[int(last) if isinstance(box, list) else last] = new
                done.append(f"scene {i + 1}: {path}")
                if path == "voice":
                    voice.append(i)
            else:
                skipped.append(f"scene {i + 1}: {path}")
    order = changes.get("order")
    if order is not None:
        ok = isinstance(order, list) and order and all(isinstance(x, int) and 0 <= x < len(scenes) for x in order) and len(set(order)) == len(order)
        if ok:
            done += [f"scene {i + 1} removed" for i in range(len(scenes)) if i not in order]
            if order != sorted(order):
                done.append("new order: " + " ".join(str(x + 1) for x in order))
        else:
            skipped.append("order")
            order = None
    keep = order if order is not None else list(range(len(scenes)))
    st["scenes"] = [scenes[i] for i in keep]
    if changes.get("note"):
        notes.append({"scene": None, "note": str(changes["note"])[:MAX_TEXT]})
    return st, {"approved": bool(changes.get("ok")) and not done and not notes, "done": done, "skipped": skipped, "notes": notes,
                "voice_lines_to_remake": [{"was": i + 1, "now": keep.index(i) + 1} for i in voice if i in keep], "voice_needs_new_timing": keep != list(range(len(scenes))) or any("seconds" in d for d in done)}


def command(a):
    story = json.loads(Path(a.story).read_text(encoding="utf-8"))
    if a.cmd == "apply":
        text = sys.stdin.read() if a.changes == "-" else Path(a.changes).read_text(encoding="utf-8")
        st, rep = apply(story, read_changes(text))
        Path(a.out).write_text(json.dumps(st, ensure_ascii=False, indent=1), encoding="utf-8")
        return {"out": a.out, **rep}
    tm = json.loads(Path(a.timings).read_text(encoding="utf-8")) if a.timings else None
    if isinstance(tm, dict):
        tm = tm.get("lines") or tm.get("timings")
    page = make(story, a.audio, tm, a.lang, a.used)
    Path(a.out).write_text(page, encoding="utf-8")
    return {"out": a.out, "bytes": len(page.encode()), "looks": list(looks.LOOKS), "scenes": len(story["scenes"])}
