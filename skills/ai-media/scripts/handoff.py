#!/usr/bin/env python3
"""App hand-off routes: AI apps with no API Claude can call (Google Flow, ChatGPT, Higgsfield).

  python handoff.py prompt --app flow --kind video --prompt "..." [--aspect 9:16] [--seconds 8] [--ref still.png]
  python handoff.py import made.mp4 --app flow --kind video --prompt "..." [--model "Veo 3.1"] [--commercial]

prompt: prints a ready-to-paste prompt pack with the steps for that app, for the user to run on the phone.
import: records the file the user sent back (an .ai.json next to it) so QA adds the AI label and checks rights.
Claude never signs in to these apps for the user and never spends their credits.
"""
import argparse
import json
import time
from pathlib import Path

APPS = {
    "flow": {"name": "Google Flow", "url": "https://labs.google/flow", "tier": "free_key",
             "models": {"video": "Veo 3.1", "image": "Nano Banana Pro"},
             "plan": "free with a Google account: 50 credits a day",
             "licence": "Google terms; invisible SynthID watermark; label as AI",
             "steps": ["Open labs.google/flow and sign in with Google.", "New project, pick {mode}.",
                       "Paste the prompt; add the reference image if there is one.", "Set {aspect}{secs}; generate 2 takes.",
                       "Download the best take and send it here."]},
    "chatgpt": {"name": "ChatGPT images", "url": "https://chatgpt.com", "tier": "paid",
                "models": {"image": "ChatGPT image model"}, "plan": "the user's own ChatGPT plan",
                "licence": "OpenAI terms; label as AI",
                "steps": ["Open ChatGPT and start a new chat.", "Attach the reference image if there is one.",
                          "Paste the prompt and ask for {aspect}.", "Download the image and send it here."]},
    "higgsfield": {"name": "Higgsfield", "url": "https://higgsfield.ai", "tier": "paid",
                   "models": {"video": "Higgsfield (model chosen in the app)", "image": "Higgsfield (model chosen in the app)",
                              "talking": "Higgsfield lip-synced dialogue"},
                   "plan": "the user's own Higgsfield plan (credits)",
                   "licence": "Higgsfield terms; commercial rights depend on the plan; label as AI",
                   "steps": ["Open higgsfield.ai and sign in.", "Pick {mode} and the model shown in the prompt pack.",
                             "Paste the prompt; add the reference image or voice if there is one.",
                             "Set {aspect}{secs}; check the credit cost before you generate.", "Download and send it here."]},
}
KINDS = ("video", "image", "talking")


def pack(app, kind, prompt, aspect="9:16", seconds=None, ref=None):
    a = APPS[app]
    if kind not in a["models"]:
        raise ValueError(f"{a['name']} is not used for {kind}")
    mode = {"video": "video (frames or text to video)", "image": "image", "talking": "talking character"}[kind]
    secs = f", {seconds} seconds" if seconds and kind != "image" else ""
    steps = [s.format(mode=mode, aspect=aspect, secs=secs) for s in a["steps"]]
    return {"app": a["name"], "url": a["url"], "tier": a["tier"], "plan": a["plan"], "model": a["models"][kind],
            "kind": kind, "prompt": prompt.strip(), "aspect": aspect, "seconds": seconds, "reference": ref, "steps": steps,
            "note": "No sign-in or spending by Claude: the user runs it and sends the file back."}


def record(path, app, kind, prompt, model=None, commercial=False):
    a = APPS[app]
    rec = {"ai_generated": True, "made": time.strftime("%Y-%m-%dT%H:%M:%S"), "route": f"app:{app}", "file": Path(path).name,
           "kind": kind, "model": model or a["models"].get(kind, a["name"]), "prompt": prompt, "licence": a["licence"],
           "commercial_ok": True if app != "higgsfield" else bool(commercial)}
    Path(str(path) + ".ai.json").write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
    return rec


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("prompt")
    i = sub.add_parser("import")
    i.add_argument("file")
    for x in (p, i):
        x.add_argument("--app", required=True, choices=sorted(APPS))
        x.add_argument("--kind", required=True, choices=KINDS)
        x.add_argument("--prompt", required=True)
    p.add_argument("--aspect", default="9:16")
    p.add_argument("--seconds", type=int)
    p.add_argument("--ref")
    i.add_argument("--model")
    i.add_argument("--commercial", action="store_true", help="Higgsfield: the user's plan includes commercial rights")
    a = ap.parse_args(argv)
    if a.cmd == "prompt":
        out = pack(a.app, a.kind, a.prompt, a.aspect, a.seconds, a.ref)
    else:
        if not Path(a.file).exists():
            raise SystemExit(f"no such file: {a.file}")
        out = record(a.file, a.app, a.kind, a.prompt, a.model, a.commercial)
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
