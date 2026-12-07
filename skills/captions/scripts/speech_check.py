#!/usr/bin/env python3
"""Speech check: listen to every sentence and compare it with the script BEFORE it goes on the video.

  python speech_check.py check voice.wav --timings voice.timings.json        (narration made line by line)
  python speech_check.py check take.mp4 --script script.txt                  (a recorded read, one file)
  python speech_check.py check ep.mp4 --lines lines.json                     ([{"text": ..., "audio": "l1.wav"}] per line)
  python speech_check.py accept voice.speech.json --lines 3 5                (the user listened and the line is fine)

Each sentence is transcribed (Whisper: Groq large model when GROQ_API_KEY is set, else the local model) and
compared word by word with the script. Each line gets a status:
  ok        every word heard as written
  listen    only spelling-level differences (often Whisper's spelling of dialect): listen once
  mismatch  a word heard differently, missing, or the wrong word: fix before it reaches the video
The report is saved as <media>.speech.json (QA reads it). Exit code 3 when any line is a mismatch.
Fix a mismatch by re-recording that line, or regenerating it with a respelling (voice lab pronunciation notes),
then run the check again. Whisper can mishear dialect too, so a mismatch means "listen and decide", not proof.
"""
import argparse
import json
import re
import subprocess
import sys
import tempfile
from difflib import SequenceMatcher
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import captions as C  # noqa: E402

FILLERS = {"ام", "اه", "يعني", "uh", "um", "erm", "hmm", "اممم", "ااه"}
SENT_END = re.compile(r"(?<=[.!?؟\n])\s+|\n+")


def words_of(text):
    return [t for t in re.split(r"\s+", text.strip()) if t.strip(C._PUNCT)]


def compare(script_text, heard_text):
    """Word-by-word comparison of one sentence. Returns (status, issues)."""
    s, h = words_of(script_text), words_of(heard_text)
    a, b = [C.norm_word(w) for w in s], [C.norm_word(w) for w in h]
    issues = []
    for tag, i1, i2, j1, j2 in SequenceMatcher(a=a, b=b, autojunk=False).get_opcodes():
        if tag == "equal":
            continue
        if tag == "replace":
            sw, hw = s[i1:i2], h[j1:j2]
            if len(sw) == len(hw):
                for x, y in zip(sw, hw):
                    r = SequenceMatcher(a=C.norm_word(x), b=C.norm_word(y)).ratio()
                    issues.append({"script": x, "heard": y, "kind": "spelling" if r >= 0.75 else "wrong_word"})
            else:
                joined = SequenceMatcher(a="".join(a[i1:i2]), b="".join(b[j1:j2])).ratio()
                issues.append({"script": " ".join(sw), "heard": " ".join(hw), "kind": "spelling" if joined >= 0.85 else "wrong_word"})
        elif tag == "insert":
            extra = [w for w in h[j1:j2] if C.norm_word(w) not in FILLERS]
            if extra:
                issues.append({"script": "", "heard": " ".join(extra), "kind": "extra"})
        elif tag == "delete":
            issues.append({"script": " ".join(s[i1:i2]), "heard": "", "kind": "missing"})
    if any(i["kind"] in ("wrong_word", "missing") for i in issues):
        return "mismatch", issues
    return ("listen" if issues else "ok"), issues


def heard_text(data):
    return " ".join(w["word"].strip() for w in C.all_words(data))


def cut(media, start, end, out):
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{max(0, start - 0.15):.3f}", "-to", f"{end + 0.2:.3f}",
                    "-i", str(media), "-ac", "1", "-ar", "16000", str(out)], check=True)
    return out


def check_timed(media, timings, transcribe):
    """Narration built line by line: cut each line from the final audio and transcribe it alone."""
    lines, tmp = [], Path(tempfile.mkdtemp())
    for i, ln in enumerate(timings["lines"]):
        seg = cut(media, ln["start"], ln["end"], tmp / f"{i:03}.wav")
        heard = heard_text(transcribe(seg))
        status, issues = compare(ln["text"], heard)
        lines.append({"n": ln.get("n", i + 1), "text": ln["text"], "heard": heard, "start": ln["start"], "end": ln["end"],
                      "status": status, "issues": issues})
    return lines


def check_files(items, transcribe):
    lines = []
    for i, it in enumerate(items):
        heard = heard_text(transcribe(Path(it["audio"])))
        status, issues = compare(it["text"], heard)
        lines.append({"n": i + 1, "text": it["text"], "heard": heard, "audio": it["audio"], "status": status, "issues": issues})
    return lines


def split_sentences(script):
    return [s.strip() for s in SENT_END.split(script.strip()) if words_of(s)]


def check_script(data, script):
    """One recording of the whole script: align all heard words to the script, then judge sentence by sentence."""
    sents = split_sentences(script)
    owner, sw = [], []
    for k, s in enumerate(sents):
        for w in words_of(s):
            owner.append(k)
            sw.append(w)
    hw = C.all_words(data)
    a, b = [C.norm_word(w) for w in sw], [C.norm_word(w["word"]) for w in hw]
    got = [[] for _ in sents]
    for tag, i1, i2, j1, j2 in SequenceMatcher(a=a, b=b, autojunk=False).get_opcodes():
        if tag in ("equal", "replace"):
            for j in range(j1, j2):
                k = owner[min(i1 + (j - j1) * max(1, i2 - i1) // max(1, j2 - j1), i2 - 1)]
                got[k].append(hw[j])
        elif tag == "insert":
            k = owner[i1 - 1] if i1 > 0 else 0
            got[k].extend(hw[j1:j2])
    lines = []
    for k, s in enumerate(sents):
        heard = " ".join(w["word"].strip() for w in got[k])
        status, issues = compare(s, heard)
        line = {"n": k + 1, "text": s, "heard": heard, "status": status, "issues": issues}
        if got[k]:
            line.update(start=round(got[k][0]["start"], 2), end=round(got[k][-1]["end"], 2))
        lines.append(line)
    return lines


def summarize(lines):
    open_ = [ln for ln in lines if ln["status"] == "mismatch" and not ln.get("accepted")]
    listen = [ln for ln in lines if ln["status"] == "listen" and not ln.get("accepted")]
    return {"lines": len(lines), "ok": sum(ln["status"] == "ok" for ln in lines), "listen": len(listen),
            "mismatch": len(open_), "accepted": sum(bool(ln.get("accepted")) for ln in lines),
            "status": "needs_fix" if open_ else ("listen" if listen else "ok")}


def report_path(media):
    m = Path(media)
    return m.with_name(m.stem + ".speech.json")


def show(rep):
    out = []
    for ln in rep["lines"]:
        if ln["status"] == "ok" or ln.get("accepted"):
            continue
        tag = "FIX" if ln["status"] == "mismatch" else "LISTEN"
        when = f" [{ln['start']}s to {ln['end']}s]" if "start" in ln else ""
        out.append(f"{tag} line {ln['n']}{when}: " + "; ".join(
            f"wrote '{i['script']}' heard '{i['heard']}'" if i["script"] and i["heard"] else
            (f"missing '{i['script']}'" if i["script"] else f"extra '{i['heard']}'") for i in ln["issues"]))
    s = rep["summary"]
    out.append(f"{s['lines']} lines: {s['ok']} ok, {s['listen']} to listen, {s['mismatch']} to fix, {s['accepted']} accepted")
    return "\n".join(out)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check")
    c.add_argument("media")
    g = c.add_mutually_exclusive_group(required=True)
    g.add_argument("--timings", help="the .timings.json the voiceover or voice lab wrote")
    g.add_argument("--script", help="script text file for one recorded read")
    g.add_argument("--lines", help='JSON list [{"text": ..., "audio": ...}] with one audio per line')
    c.add_argument("--lang", default="auto")
    c.add_argument("--model", default="small")
    c.add_argument("--engine", default="auto", choices=["auto", "groq", "local", "scribe"])
    c.add_argument("--out")
    a2 = sub.add_parser("accept")
    a2.add_argument("report")
    a2.add_argument("--lines", type=int, nargs="+", required=True)
    a = ap.parse_args(argv)
    if a.cmd == "accept":
        rep = json.loads(Path(a.report).read_text(encoding="utf-8"))
        for ln in rep["lines"]:
            if ln["n"] in a.lines:
                ln["accepted"] = True
        rep["summary"] = summarize(rep["lines"])
        Path(a.report).write_text(json.dumps(rep, ensure_ascii=False, indent=1), encoding="utf-8")
        print(show(rep))
        return 3 if rep["summary"]["status"] == "needs_fix" else 0

    def transcribe(p):
        return C.transcribe_any(p, a.lang, a.model, a.engine)
    if a.timings:
        lines, src = check_timed(a.media, json.loads(Path(a.timings).read_text(encoding="utf-8")), transcribe), "timings"
    elif a.lines:
        lines, src = check_files(json.loads(Path(a.lines).read_text(encoding="utf-8")), transcribe), "lines"
    else:
        lines, src = check_script(transcribe(a.media), Path(a.script).read_text(encoding="utf-8")), "script"
    rep = {"media": str(a.media), "by": src, "engine": a.engine, "lines": lines, "summary": summarize(lines)}
    out = Path(a.out) if a.out else report_path(a.media)
    out.write_text(json.dumps(rep, ensure_ascii=False, indent=1), encoding="utf-8")
    print(show(rep))
    print(f"report: {out}")
    return 3 if rep["summary"]["status"] == "needs_fix" else 0


if __name__ == "__main__":
    sys.exit(main())
