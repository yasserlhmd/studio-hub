#!/usr/bin/env python3
"""Viral scorecard: is this piece built to be watched to the end, replayed, saved and sent?

  python viral.py beats.json [--platform instagram|tiktok|youtube|facebook|linkedin|x] [--format reel|carousel|post]
  python viral.py --demo

beats.json: {"share": {"who": "a friend who skips breakfast", "why": "practical"},
             "save": "checklist" | null, "comment": "Which one do you eat most?",
             "emotion": "awe|amusement|surprise|curiosity|inspiration|anger|anxiety|calm|sadness",
             "beats": [{"t": 0.0, "text": "...", "valence": -2..2, "arousal": 0..3, "interrupt": true,
                        "face": true, "speech": true, "loop": false}, ...]}
For a carousel, each beat is a slide (no "t").

Built from the research in ../references/viral-science.md:
- the hook decides most of the result: speech and a face in the first seconds, "you" not "I",
  no throat-clearing opener, a promise the viewer must keep watching to collect;
- sends weigh most for reaching new people, so every piece names who it is for and why they would send it;
- high-arousal emotions (awe, amusement, surprise, curiosity) travel; low-arousal ones (sadness) do not;
- re-hooks keep attention, emotional flips raise engagement, the strongest peak goes near the end
  (peak-end rule), and an ending that leads back into the start earns replays;
- carousels live or die on slide 1 and do best at 8 to 10 slides with a reason to save.
It scores and explains; it never makes the piece misleading. A hook must be paid off.
"""
import argparse
import json
import re
import sys
from pathlib import Path

FILLER = re.compile(r"^\s*(so[, ]+)?(today|in this video|hey (guys|everyone)|hi (guys|everyone)|welcome( back)?|"
                    r"i'?m going to show|let me show|اليوم (راح|بـ?|ح)|في هذا الفيديو|هلا (والله|فيكم)|مرحبا|السلام عليكم)", re.I)
SECOND_PERSON = re.compile(r"\b(you|your|you're)\b|(?<!\w)(انت|إنت|انتي|إنتي|تبي|تبين|عندك|لك|حقك|خلك|جرب|لا ت)", re.I)
FIRST_PERSON_OPEN = re.compile(r"^\s*(i|i'm|i've|my|me)\b|^\s*(أنا|انا)(?!\w)", re.I)
CONCRETE = re.compile(r"\d|[٠-٩]")
LOOP_WORDS = re.compile(r"\b(again|back to|start|loop)\b|(?<!\w)(من جديد|ارجع|البداية|مرة ثانية)", re.I)
GENERIC_Q = re.compile(r"what do you think|thoughts\?|agree\?|شرايكم\??$|ايش رايكم\??$|رأيكم\??$", re.I)
HIGH_AROUSAL = {"awe", "amusement", "surprise", "curiosity", "inspiration", "excitement", "anger", "anxiety"}
SHARE_WHY = {"practical", "identity", "emotion", "social_currency", "story", "public", "trigger"}  # STEPPS-style reasons


def words(s):
    return [w for w in re.split(r"\s+", str(s or "").strip()) if w]


def score(doc, platform="instagram", fmt="reel"):
    beats = doc.get("beats") or []
    items = []

    def add(area, ok, weight, why, fix=None):
        items.append({"area": area, "ok": bool(ok), "weight": weight, "why": why, "fix": None if ok else fix})

    hook = str(beats[0].get("text", "")) if beats else ""
    hw = words(hook)
    add("hook", hook and not FILLER.search(hook), 12, "opens on the point, not on a greeting or 'today I'll show you'",
        "cut the opener; start with the verb, the claim or the image of the result")
    add("hook", 0 < len(hw) <= (10 if re.search(r"[؀-ۿ]", hook) else 12), 8, f"hook is {len(hw)} words",
        "say the hook in 12 words or fewer (10 in Arabic)")
    add("hook", SECOND_PERSON.search(hook) or CONCRETE.search(hook), 6, "hook speaks to 'you' or names something concrete",
        "turn it toward the viewer ('you') or add a specific number or object")
    add("hook", not FIRST_PERSON_OPEN.search(hook), 4, "does not open like a diary ('I...')", "lead with the viewer's problem or the result")
    if fmt != "carousel":
        first3 = [b for b in beats if float(b.get("t", 99)) <= 3.0]
        if any("speech" in b for b in beats):
            add("hook", any(b.get("speech") for b in first3), 6, "someone speaks within 3 seconds", "start the voice in the first 3 seconds")
        if any("face" in b for b in beats):
            add("hook", any(b.get("face") for b in first3), 4, "a face or person is on screen early", "show the person or the character in the first shot")
        # re-hooks: something new at least every 8 seconds
        ts = [float(b.get("t", 0)) for b in beats if b.get("interrupt") or b is beats[0]]
        gaps = [b - a for a, b in zip(ts, ts[1:])] + ([float(beats[-1].get("t", 0)) - ts[-1]] if ts else [])
        add("retention", beats and max(gaps or [0]) <= 8, 8, "a re-hook or pattern interrupt at least every 8 seconds",
            "add a turn ('but', a reveal, a new visual or sound) where the gap is longer")
    # emotion and arc
    emo = str(doc.get("emotion") or "").lower()
    add("emotion", emo in HIGH_AROUSAL, 8, f"target emotion: {emo or 'none'}",
        "aim for a high-arousal feeling (awe, amusement, surprise, curiosity, inspiration); calm or sad pieces travel less")
    vals = [b.get("valence") for b in beats if isinstance(b.get("valence"), (int, float))]
    flips = sum(1 for a, b in zip(vals, vals[1:]) if a * b < 0)
    add("emotion", flips >= 1 or len(vals) < 3, 6, f"{flips} emotional turn(s)", "add one turn: a problem before the relief, a doubt before the proof")
    ar = [b.get("arousal") for b in beats if isinstance(b.get("arousal"), (int, float))]
    if len(ar) >= 3:
        peak = ar.index(max(ar)) / (len(ar) - 1)
        add("emotion", peak >= 0.6, 6, f"the strongest moment sits at {int(peak * 100)}% of the piece",
            "move the biggest reveal or feeling into the last third (people remember the peak and the end)")
    # ending
    last = str(beats[-1].get("text", "")) if beats else ""
    looped = bool(beats and (beats[-1].get("loop") or LOOP_WORDS.search(last) or
                             (hw and len(set(map(str.lower, hw)) & set(map(str.lower, words(last)))) >= 2)))
    if fmt != "carousel":
        add("replay", looped, 6, "the ending leads back into the start (replays)", "end on a line that makes the first second make sense again")
    # share, save, comment
    sh = doc.get("share") or {}
    add("share", sh.get("who") and sh.get("why") in SHARE_WHY, 12, f"made to be sent: to {sh.get('who') or '?'} ({sh.get('why') or '?'})",
        "name the person a viewer would send this to, and why (useful, says something about them, strong feeling, a story)")
    if fmt == "carousel":
        add("save", doc.get("save"), 8, f"reason to save: {doc.get('save') or 'none'}", "add something to keep: a checklist, a template, numbers or steps")
        n = len(beats)
        add("format", n <= 3 or 8 <= n <= 10, 6, f"{n} slides", "go for 8 to 10 slides (or 3 or fewer); engagement dips in between")
        add("format", bool(beats) and len(words(beats[0].get("text"))) <= 12, 6, "slide 1 can be read in a glance", "cut slide 1 to one bold line")
    q = str(doc.get("comment") or "")
    add("comment", q and not GENERIC_Q.search(q.strip()), 4, f"comment prompt: {q or 'none'}",
        "ask something specific and easy to answer ('Which one do you eat most?'), not 'thoughts?'")
    if platform in ("instagram", "facebook", "linkedin"):
        add("sound", doc.get("captions", True), 4, "captions on (many watch muted here)", "burn in captions")
    elif platform in ("tiktok", "youtube"):
        add("sound", doc.get("sound_plan", True), 4, "a sound plan (most watch with sound here)", "pick music and sound that carry the feeling")
    total = sum(i["weight"] for i in items)
    got = sum(i["weight"] for i in items if i["ok"])
    pct = round(100 * got / total) if total else 0
    return {"score": pct, "grade": "strong" if pct >= 80 else "ok" if pct >= 60 else "weak",
            "fixes": [{"area": i["area"], "fix": i["fix"], "why": i["why"]} for i in items if not i["ok"]],
            "checks": items}


DEMO = {"share": {"who": "a friend who skips breakfast", "why": "practical"}, "emotion": "surprise",
        "comment": "Which of the three do you eat most?",
        "beats": [{"t": 0, "text": "You're eating the slowest breakfast in Kuwait", "speech": True, "face": True, "valence": -1, "arousal": 2},
                  {"t": 4, "text": "Three swaps, same taste", "interrupt": True, "valence": 1, "arousal": 1},
                  {"t": 10, "text": "But the third one surprised me", "interrupt": True, "valence": 1, "arousal": 2},
                  {"t": 17, "text": "Ready in 4 minutes. Now watch the first one again.", "interrupt": True, "valence": 2, "arousal": 3, "loop": True}]}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("beats", nargs="?")
    ap.add_argument("--platform", default="instagram")
    ap.add_argument("--format", default="reel", choices=["reel", "carousel", "post"])
    ap.add_argument("--demo", action="store_true")
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    doc = DEMO if a.demo or not a.beats else json.loads(Path(a.beats).read_text(encoding="utf-8"))
    r = score(doc, a.platform, a.format)
    if a.out:
        Path(a.out).write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: r[k] for k in ("score", "grade", "fixes")}, ensure_ascii=False, indent=1))
    return 0 if r["grade"] != "weak" else 3


if __name__ == "__main__":
    sys.exit(main())
