#!/usr/bin/env python3
"""The Director: one owner for the picture and the sound of every video.

  python director.py treatment --brief brief.json [--lessons lessons.json] [--bar hollywood|brand|client] --out direction.json
  python director.py review video.mp4 --direction direction.json [--story story.json] [--speech vo.speech.json]
                                      [--qa qa.json] [--lessons lessons.json] [--round 1]
  python director.py lesson add --lessons lessons.json --kind pronunciation --wrong "..." --right "..." [--respell "..."]
  python director.py lesson add --lessons lessons.json --kind ban --thing "glitch transition" --why "cheap for this brand"
  python director.py lesson list --lessons lessons.json
  python director.py lesson add --lessons lessons.json --kind involve --area style --choice picked|suggested|you_decide|keep_asking
  python director.py involve --lessons lessons.json [--setting ask|decide] [--area style]

treatment: turns the brief into a direction sheet (intent, quality bar, pacing, look, motion, sound plan,
           pronunciations and bans learned before) that every worker follows.
review:    watches and listens to the finished video (scene changes, frozen picture, hook timing, loudness,
           clipping, silent gaps, the speech check, the QA report, the storyboard against the lessons) and
           scores it. Verdict: approve, fix (with the worker who fixes each item), or ask (only for taste
           questions, or after two fix rounds that did not pass). Writes <video>.direction.json for QA.
lesson:    every mistake the user had to point out becomes a rule, so it never comes back.
"""
import argparse
import json
import re
import subprocess
import sys
import time
from itertools import groupby
from pathlib import Path

BARS = {  # the bar the Director holds; "client" follows what the client asked for in the brief
    "hollywood": {"score": 85, "shot_s": (1.2, 4.0), "hook_s": 1.0, "freeze_s": 1.5, "gap_s": 0.8, "lufs": (-16, -12)},
    "brand": {"score": 75, "shot_s": (1.2, 6.0), "hook_s": 1.5, "freeze_s": 2.5, "gap_s": 1.2, "lufs": (-18, -11)},
    "client": {"score": 70, "shot_s": (1.0, 8.0), "hook_s": 2.0, "freeze_s": 3.5, "gap_s": 1.5, "lufs": (-20, -10)},
}
LOOKS = {  # tone -> look, motion and sound vocabulary the workers pick from
    "calm": {"motion": "slow push-ins, soft fades, gentle parallax", "music": "warm ambient, low tempo",
             "sfx": "none or one soft accent", "avoid": "glitch, shake, whooshes on every cut, flashing"},
    "energetic": {"motion": "quick cuts on the beat, kinetic text, punch-ins", "music": "driving beat, 110 to 130 bpm",
                  "sfx": "one accent per section, on the beat", "avoid": "long static shots, slow fades, stock whoosh on every cut"},
    "premium": {"motion": "slow controlled camera, match cuts, generous negative space", "music": "cinematic, sparse",
                "sfx": "subtle risers into reveals only", "avoid": "cartoon sounds, busy backgrounds, more than two fonts"},
    "playful": {"motion": "bouncy pops, character moves, split screens", "music": "light, quirky",
                "sfx": "small pops tied to on-screen actions", "avoid": "random effects not tied to an action, loud sirens"},
    "serious": {"motion": "steady, documentary, clean cuts", "music": "minimal, low",
                "sfx": "none", "avoid": "jokes in sound, cartoon pops, bright flashing"},
}
# Feeling -> picture and sound. Tempo mostly moves arousal; major or minor mostly moves valence (music research).
EMOTION = {
    "awe": {"music": "slow build, wide reverb, major, swelling to a peak", "motion": "slow reveal, scale, wide to close",
            "color": "deep contrast, one warm light", "sfx": "a low riser into the reveal"},
    "amusement": {"music": "bouncy, staccato, major, 100 to 120 bpm", "motion": "snap zooms, timing pauses before the punchline",
                  "color": "bright, saturated", "sfx": "small pops on actions, a beat of silence before the joke lands"},
    "surprise": {"music": "steady groove that drops out at the reveal", "motion": "hold, then a hard cut or whip on the reveal",
                 "color": "neutral then one pop colour", "sfx": "silence for half a second, then a hit"},
    "curiosity": {"music": "pulsing, unresolved, minor-leaning, mid tempo", "motion": "partial reveals, masks, counters",
                  "color": "darker frame, light on the subject", "sfx": "ticks or a soft pulse under the open question"},
    "inspiration": {"music": "rising, major, building drums", "motion": "forward moves, before and after, push-ins",
                    "color": "warm, golden", "sfx": "a lift into the final line"},
    "calm": {"music": "soft, slow, major", "motion": "gentle drift, long holds", "color": "soft, low contrast", "sfx": "none"},
}
ARC = ["hook (0 to 2 s): the promise or the problem, high arousal, nothing answered yet",
       "open loop: say what is coming and what is at stake",
       "turns: a re-hook every 5 to 8 s (a 'but', a reveal, a new image or sound)",
       "one emotional turn: tension before relief, doubt before proof",
       "peak in the last third: the biggest reveal or feeling",
       "end: the payoff plus one easy action, ideally leading back into the first second"]

WORKER = {"picture": "production", "motion": "production", "sound": "voiceover", "voice": "voice-lab",
          "text": "production", "story": "scripting", "brand": "production", "lessons": "production"}


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


# ---------------- lessons ----------------
def load_lessons(path):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8")) if path else []
    except (OSError, ValueError):
        return []


def add_lesson(path, lesson):
    items = load_lessons(path)
    key = (lesson.get("kind"), (lesson.get("wrong") or lesson.get("thing") or "").strip().lower())
    if lesson.get("kind") not in ("taste", "involve"):  # these answers add up over time; the others replace an older copy
        items = [x for x in items if (x.get("kind"), (x.get("wrong") or x.get("thing") or "").strip().lower()) != key]
    items.append(dict(lesson, added=time.strftime("%Y-%m-%d")))
    Path(path).write_text(json.dumps(items, ensure_ascii=False, indent=1), encoding="utf-8")
    return items


# ---------------- treatment ----------------
def pick_tone(brief):
    text = json.dumps(brief, ensure_ascii=False).lower()
    for tone, words in (("serious", ("safety", "grief", "health", "سلامة", "عزاء", "صحة")),
                        ("premium", ("luxury", "premium", "فخم", "راقي")),
                        ("energetic", ("hype", "launch", "sale", "عرض", "إطلاق", "حماس")),
                        ("playful", ("fun", "kids", "meme", "ضحك", "طفل"))):
        if any(w in text for w in words):
            return tone
    return "calm"


def _median(xs):
    xs = sorted(x for x in xs if isinstance(x, (int, float)))
    return xs[len(xs) // 2] if xs else None


def _mode(xs):
    xs = [str(x).strip().lower() for x in xs if x]
    return max(set(xs), key=xs.count) if xs else None


def conventions(refs):
    """What most comparable videos do: the expected result for this kind of request."""
    refs = [r for r in refs or [] if isinstance(r, dict)]
    if not refs:
        return None
    return {"from": len(refs), "duration_s": _median([r.get("duration") for r in refs]),
            "shot_length_s": _median([r.get("avg_shot") for r in refs]), "hook": _mode([r.get("hook") for r in refs]),
            "look": _mode([r.get("look") for r in refs]), "music": _mode([r.get("music") for r in refs]),
            "structure": _mode([r.get("structure") for r in refs]),
            "examples": [{k: r.get(k) for k in ("title", "url", "source") if r.get(k)} for r in refs[:5]]}


def appetite(lessons):
    """How much creativity this user wants, learned from their answers: expected (default), balanced or bold."""
    t = [x for x in lessons if x.get("kind") == "taste"]
    bold = sum(1 for x in t if x.get("choice") == "creative")
    usual = sum(1 for x in t if x.get("choice") == "usual")
    if bold >= 3 and bold >= 2 * usual:
        return "bold"
    if bold >= 2 and bold >= usual:
        return "balanced"
    return "expected"


AREAS = ("style", "cover", "voice", "music", "colours", "script")


def involvement(lessons, setting=None, area=None):
    """How much this user wants to be asked. Their own words (setting) win: "ask", "decide", or a dict per area.
    Without them it is learned from what they did with earlier choices: three times in a row "you decide" or our
    suggestion means we may offer to stop asking; one pick of their own means keep asking."""
    if area is None:
        return {a: involvement(lessons, setting, a) for a in AREAS}
    said = (setting.get(area) or setting.get("all")) if isinstance(setting, dict) else setting
    if said in ("ask", "decide"):
        return {"mode": said, "why": "they said so", "offer_to_stop_asking": False}
    seen = [x.get("choice") for x in lessons or [] if x.get("kind") == "involve" and x.get("area") == area]
    last = seen[-3:]
    easy = len(last) == 3 and all(x in ("suggested", "you_decide") for x in last)
    asked = "keep_asking" in seen
    return {"mode": "ask", "why": "learned" if seen else "not known yet", "offer_to_stop_asking": easy and not asked}


def setting(text):
    """The profile's `involve` value from the command line: a word or a JSON object."""
    if not text or not text.strip().startswith("{"):
        return text or None
    return json.loads(text)


def deviations(brief_dir, conv, look, tone):
    """Where this plan differs from what most people expect. Big ones need the user's yes before production."""
    if not conv:
        return []
    out = []
    # only what the brief asks for counts; where it asks nothing, the plan follows the conventions
    want = {k: brief_dir.get(k) for k in ("look", "music", "structure", "hook")}
    for k, mine in want.items():
        usual = conv.get(k)
        if mine and usual and usual not in str(mine).lower() and str(mine).lower() not in usual:
            out.append({"area": k, "usual": usual, "plan": mine, "big": k in ("structure", "look", "hook")})
    return out


def treatment(brief, lessons=(), bar=None, refs=None, involve=None):
    d = brief.get("direction") or {}
    tone = d.get("tone") or pick_tone(brief)
    bar = bar or d.get("bar") or ("client" if brief.get("profile_kind") == "client" else "hollywood")
    look = LOOKS.get(tone, LOOKS["calm"])
    b = BARS.get(bar, BARS["hollywood"])
    bans = [x["thing"] for x in lessons if x.get("kind") == "ban"]
    prefs = [x["thing"] for x in lessons if x.get("kind") == "prefer"]
    prons = [{k: x.get(k) for k in ("wrong", "right", "respell") if x.get(k)} for x in lessons if x.get("kind") == "pronunciation"]
    why = brief.get("why") or {}
    conv = conventions(refs)
    app = appetite(lessons)
    devs = deviations(d, conv, look, tone)
    inv = involvement(lessons, involve)
    hands_off = inv["style"]["mode"] == "decide"
    ask = [x for x in devs if x["big"] and app != "bold" and not hands_off]
    experiment = d.get("experiment") or ("none: this user prefers the expected result" if app == "expected" and not d.get("experiment")
                                         else "one small new touch in a safe place (an opening line style or a transition), never the core")
    out = {
        "made": time.strftime("%Y-%m-%dT%H:%M:%S"), "bar": bar, "tone": tone,
        "intent": why.get("goal") or why.get("motive_primary") or brief.get("idea") or "",
        "audience": (brief.get("audience") or {}).get("who") if isinstance(brief.get("audience"), dict) else brief.get("audience"),
        "pacing": {"hook_within_s": b["hook_s"], "shot_length_s": list(b["shot_s"]), "max_static_s": b["freeze_s"],
                   "rule": "something changes in the first second; vary scene types; end on one clear action"},
        "look": {"motion": look["motion"], "style": d.get("look") or (conv or {}).get("look") or "", "avoid": look["avoid"],
                 "backgrounds": "change the background or framing at least every 2 scenes"},
        "structure": d.get("structure") or (conv or {}).get("structure") or "",
        "sound": {"music": d.get("music") or (conv or {}).get("music") or look["music"], "sfx": look["sfx"], "voice": "voice first: music ducks under speech by about 12 dB",
                  "loudness_lufs": list(b["lufs"]), "true_peak_max": -1.0, "max_silent_gap_s": b["gap_s"],
                  "rule": "every effect is tied to something on screen; no effect twice in a row"},
        "pronunciations": prons, "bans": bans + [a.strip() for a in look["avoid"].split(",")], "prefer": prefs,
        "emotion": {"target": d.get("emotion") or ("awe" if tone == "premium" else "amusement" if tone == "playful" else
                                                   "inspiration" if tone == "energetic" else "calm" if tone == "serious" else "curiosity"),
                    "palette": EMOTION.get(d.get("emotion") or "", None)},
        "arc": ARC,
        "rhythm": "vary shot lengths (long, short, short, long) instead of an even beat; cut on movement and on the beat",
        "cover": "a face looking toward the headline or product guides the eye to it; looking at the camera holds the eye on the face",
        "conventions": conv, "appetite": app, "deviations": devs, "involvement": inv,
        "approved_deviations": [x["area"] for x in devs] if hands_off else [],
        "ask_before_production": [f"Most videos like this use {x['usual']} for the {x['area']}; the plan is {x['plan']}. Keep the usual, or try it?" for x in ask],
        "experiment": experiment,
        "checks": ["speech check passed", "QA passed", "director review approved"],
        "ask_user_only_for": ["taste choices the brief leaves open", "anything still failing after two fix rounds"],
    }
    out["emotion"]["palette"] = out["emotion"]["palette"] or EMOTION.get(out["emotion"]["target"])
    return out


# ---------------- review: measure ----------------
def probe(video):
    pr = json.loads(run(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", str(video)]).stdout or "{}")
    dur = float(pr.get("format", {}).get("duration", 0) or 0)
    has_a = any(s.get("codec_type") == "audio" for s in pr.get("streams", []))
    return dur, has_a


def scene_cuts(video, threshold=0.3):
    r = run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(video), "-vf", f"select='gt(scene,{threshold})',showinfo", "-an", "-f", "null", "-"])
    return [float(t) for t in re.findall(r"pts_time:([\d.]+)", r.stderr)]


def freezes(video, min_s, dur=None):
    """Seconds of frozen picture per freeze; a freeze that runs to the end has no end mark, so close it at the end."""
    r = run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(video), "-vf", f"freezedetect=n=-55dB:d={min_s}", "-an", "-f", "null", "-"])
    starts = [float(x) for x in re.findall(r"freeze_start:\s*([\d.]+)", r.stderr)]
    ends = [float(x) for x in re.findall(r"freeze_end:\s*([\d.]+)", r.stderr)]
    out = [round(e - st, 2) for st, e in zip(starts, ends)]
    if len(starts) > len(ends) and dur:
        out.append(round(dur - starts[-1], 2))
    return out


def audio_stats(video, gap_s):
    r = run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(video), "-af", f"ebur128=peak=true,silencedetect=n=-45dB:d={gap_s}", "-f", "null", "-"])
    lufs = re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)
    peak = re.findall(r"Peak:\s+(-?[\d.]+|-inf) dBFS", r.stderr)
    starts = [float(x) for x in re.findall(r"silence_start:\s*(-?[\d.]+)", r.stderr)]
    ends = [float(x) for x in re.findall(r"silence_end:\s*([\d.]+)", r.stderr)]
    return {"lufs": float(lufs[-1]) if lufs else None,
            "peak": float(peak[-1]) if peak and peak[-1] != "-inf" else None,
            "silences": list(zip(starts, ends + [None] * (len(starts) - len(ends))))}


def measure(video, bar):
    dur, has_a = probe(video)
    m = {"duration": dur, "has_audio": has_a, "cuts": scene_cuts(video), "freezes": freezes(video, bar["freeze_s"], dur)}
    m["audio"] = audio_stats(video, bar["gap_s"]) if has_a else {"lufs": None, "peak": None, "silences": []}
    return m


# ---------------- review: judge ----------------
def judge(m, direction, story=None, speech=None, qa=None, lessons=(), viral=None):
    bar = BARS.get(direction.get("bar"), BARS["hollywood"])
    issues = []

    def add(area, sev, what, fix):
        issues.append({"area": area, "severity": sev, "what": what, "fix": fix, "worker": WORKER.get(area, "production")})
    dur = m["duration"] or 0.001
    cuts = m["cuts"]
    changes = len(cuts) + 1  # shots measured from the picture itself
    avg_shot = dur / changes
    lo, hi = bar["shot_s"]
    first = cuts[0] if cuts else dur
    if story and story.get("scenes"):
        first = min(first, 0.0 if story["scenes"][0].get("type") in ("kinetic", "typewriter", "counter", "presenter", "dialogue") else first)
    if first > bar["hook_s"] + 0.5:
        add("story", "fail", f"nothing changes until {first:.1f}s; the hook must land within {bar['hook_s']}s",
            "open on the strongest line or image with motion in the first second")
    if avg_shot > hi:
        add("motion", "fail" if avg_shot > hi * 1.6 else "warn", f"average shot {avg_shot:.1f}s is slow for this bar ({lo} to {hi}s)",
            "add cuts, punch-ins or a new scene type every few seconds")
    elif avg_shot < lo * 0.6:
        add("motion", "warn", f"average shot {avg_shot:.1f}s is frantic", "hold key shots longer; cut on the beat, not on every word")
    if len(cuts) >= 5:
        shots = [b - a for a, b in zip([0.0] + cuts, cuts + [dur])]
        mean = sum(shots) / len(shots)
        cv = (sum((x - mean) ** 2 for x in shots) / len(shots)) ** 0.5 / mean if mean else 0
        if cv < 0.2:
            add("motion", "warn", f"every shot is about the same length ({mean:.1f}s); an even beat lulls",
                "vary the rhythm: hold the key shot, quicken the build, then a long final shot")
    if m["freezes"]:
        add("picture", "fail" if max(m["freezes"]) > bar["freeze_s"] * 1.5 else "warn",
            f"picture frozen for {max(m['freezes']):.1f}s", "add slow motion (push-in, parallax, moving background) to still parts")
    if story:
        types = [s.get("type") for s in story.get("scenes", [])]
        runs = max((len(list(g)) for _, g in groupby(types)), default=0)
        if runs >= 3:
            add("motion", "warn", f"the same scene type {runs} times in a row", "alternate scene types (kinetic, split, counter, draw, quote)")
        if story.get("background") in (None, "solid") and len(types) > 4:
            add("picture", "warn", "one flat background for the whole video", "use a moving background (drift, grain) or change it between sections")
        sfx = [s for s in story.get("scenes", []) if s.get("sfx")]
        if dur and len(sfx) / (dur / 10) > 3:
            add("sound", "fail", f"{len(sfx)} sound effects in {dur:.0f}s is noisy", "keep one effect per section, each tied to an action")
        blob = json.dumps(story, ensure_ascii=False).lower()
        for ban in direction.get("bans", []):
            b = ban.strip().lower()
            if b and len(b) > 3 and b.split()[0] in blob:
                add("lessons", "fail", f"uses '{ban}', which is on the avoid list", "replace it; this was flagged before or does not fit the tone")
    a = m["audio"]
    lo_l, hi_l = bar["lufs"]
    if not m["has_audio"] or a["lufs"] is None or a["lufs"] < -60:
        add("sound", "fail", "the video has no audible sound", "add the narration and a music bed")
    else:
        if a["peak"] is not None and a["peak"] > -1.0:
            add("sound", "fail", f"peaks at {a['peak']:.1f} dBTP (distortion risk)", "limit to -1 dBTP (assemble.py loudnorm)")
        if not lo_l - 2 <= a["lufs"] <= hi_l + 2:
            add("sound", "warn", f"loudness {a['lufs']:.1f} LUFS, aim {lo_l} to {hi_l}", "normalise the mix")
        gaps = [(s, e) for s, e in a["silences"] if s > 0.5 and (e is None or e < dur - 0.5)]
        if gaps:
            add("sound", "warn", f"{len(gaps)} silent gap(s) mid-video, first at {gaps[0][0]:.1f}s", "fill with music or tighten the edit")
    if speech is None and (story or {}).get("voice") is not False:
        add("voice", "warn", "no speech check report given", "run captions/scripts/speech_check.py before the video")
    elif speech:
        bad = [ln for ln in speech.get("lines", []) if ln.get("status") == "mismatch" and not ln.get("accepted")]
        if bad:
            add("voice", "fail", f"{len(bad)} line(s) still differ from the script", "respell or re-record those lines")
        heard = " ".join(ln.get("heard", "") for ln in speech.get("lines", []))
        for p in direction.get("pronunciations", []):
            if p.get("wrong") and p["wrong"] in heard:
                add("lessons", "fail", f"repeats an old pronunciation mistake: '{p['wrong']}' for '{p.get('right')}'",
                    f"use the respelling '{p.get('respell') or p.get('right')}'")
    conv = direction.get("conventions") or {}
    approved = set(direction.get("approved_deviations") or [])
    if conv.get("duration_s") and "duration" not in approved:
        ratio = dur / conv["duration_s"]
        if ratio > 1.6 or ratio < 0.5:
            add("story", "warn", f"{dur:.0f}s where comparable videos run about {conv['duration_s']:.0f}s",
                "match the usual length, or confirm the user wants it different")
    if conv.get("shot_length_s") and "pacing" not in approved:
        ratio = avg_shot / conv["shot_length_s"]
        if ratio > 1.8 or ratio < 0.45:
            add("motion", "warn", f"pace ({avg_shot:.1f}s shots) differs from comparable videos ({conv['shot_length_s']:.1f}s)",
                "move toward the usual pace unless the user asked for something different")
    for x in direction.get("deviations") or []:
        if x.get("big") and x["area"] not in approved and direction.get("appetite") != "bold":
            add("story", "fail", f"the {x['area']} departs from what most people expect ({x['usual']}) and the user has not agreed",
                "ask the user once, or switch to the usual")
    if viral:
        if viral.get("score", 100) < 60:
            add("story", "fail", f"viral scorecard {viral.get('score')}/100: " + "; ".join(f["fix"] for f in viral.get("fixes", [])[:3]),
                "fix the script's hook, share reason and arc (viral.py) before the edit")
        elif viral.get("score", 100) < 80:
            add("story", "warn", f"viral scorecard {viral.get('score')}/100", "; ".join(f["fix"] for f in viral.get("fixes", [])[:2]) or "tighten the script")
    if qa:
        fails = [c for c in qa.get("checks", []) if c.get("status") == "fail" and c.get("id") != "DIR-1"]
        if fails:
            add("brand", "fail", f"{len(fails)} QA check(s) failing: " + ", ".join(c["id"] for c in fails[:6]), "fix the QA items first")
    return issues


def score(issues):
    s = 100
    for i in issues:
        s -= 15 if i["severity"] == "fail" else 5
    return max(0, s)


def verdict(issues, direction, rnd=1):
    bar = BARS.get(direction.get("bar"), BARS["hollywood"])
    sc = score(issues)
    fails = [i for i in issues if i["severity"] == "fail"]
    if not fails and sc >= bar["score"]:
        v = "approve"
    elif rnd >= 3:
        v = "ask"  # two fix rounds did not get there: now the user decides
    else:
        v = "fix"
    by = {}
    for i in issues:
        by.setdefault(i["worker"], []).append(i["fix"])
    return {"verdict": v, "score": sc, "bar": direction.get("bar"), "needed": bar["score"], "round": rnd, "issues": issues, "orders": by}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    t = sub.add_parser("treatment")
    t.add_argument("--brief", required=True)
    t.add_argument("--lessons")
    t.add_argument("--bar", choices=sorted(BARS))
    t.add_argument("--refs", help="JSON list of comparable videos: title, url, source, duration, avg_shot, hook, look, music, structure")
    t.add_argument("--involve", help="what the profile says: ask, decide, or JSON per area")
    t.add_argument("--out", required=True)
    r = sub.add_parser("review")
    r.add_argument("video")
    r.add_argument("--direction", required=True)
    for k in ("story", "speech", "qa", "lessons", "viral"):
        r.add_argument(f"--{k}")
    r.add_argument("--round", type=int, default=1)
    iv = sub.add_parser("involve", help="ask this user, or decide for them?")
    iv.add_argument("--lessons")
    iv.add_argument("--setting", help='what the profile says: ask, decide, or JSON such as {"all": "decide", "cover": "ask"}')
    iv.add_argument("--area", choices=AREAS)
    le = sub.add_parser("lesson")
    le.add_argument("action", choices=["add", "list"])
    le.add_argument("--lessons", required=True)
    le.add_argument("--kind", choices=["pronunciation", "ban", "prefer", "taste", "involve"])
    for k in ("wrong", "right", "respell", "thing", "why", "area", "choice"):
        le.add_argument(f"--{k}")
    a = ap.parse_args(argv)
    rd = lambda p: json.loads(Path(p).read_text(encoding="utf-8")) if p else None  # noqa: E731
    if a.cmd == "treatment":
        out = treatment(rd(a.brief), load_lessons(a.lessons), a.bar, rd(a.refs), setting(a.involve))
        Path(a.out).write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    elif a.cmd == "involve":
        out = involvement(load_lessons(a.lessons), setting(a.setting), a.area)
    elif a.cmd == "review":
        direction = rd(a.direction)
        lessons = load_lessons(a.lessons)
        direction.setdefault("pronunciations", []).extend(
            {k: x.get(k) for k in ("wrong", "right", "respell")} for x in lessons if x.get("kind") == "pronunciation")
        m = measure(a.video, BARS.get(direction.get("bar"), BARS["hollywood"]))
        out = verdict(judge(m, direction, rd(a.story), rd(a.speech), rd(a.qa), lessons, rd(a.viral)), direction, a.round)
        out["measured"] = {"duration": round(m["duration"], 2), "cuts": len(m["cuts"]), "freezes": m["freezes"],
                           "lufs": m["audio"]["lufs"], "peak": m["audio"]["peak"]}
        Path(a.video).with_suffix(".direction.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    else:
        if a.action == "list":
            out = load_lessons(a.lessons)
        else:
            if not a.kind:
                sys.exit("--kind is required")
            out = add_lesson(a.lessons, {k: v for k, v in {"kind": a.kind, "wrong": a.wrong, "right": a.right, "respell": a.respell,
                                                           "thing": a.thing, "why": a.why, "area": a.area, "choice": a.choice}.items() if v})
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
