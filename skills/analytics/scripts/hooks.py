#!/usr/bin/env python3
"""Content Studio hook memory: which hook styles win for this brand.

Usage:
  python3 hooks.py --history history.json [--tests tests.json]

history.json: [{"brief_id", "hook_style", "format", "ratio"}]   ratio = this post's primary rate / brand median
               (from metrics.py primary.ratio at 7 days, falling back to 24 hours)
tests.json:   [{"test_id", "variants": [{"hook_style", "views", "primary": <rate or count>}]}]
               head-to-head tests (Instagram trial reels, YouTube A/B tests, two X posts a day apart)

Prints JSON: per style {n, median_ratio, wins, losses, verdict}, plus head-to-head results.
verdict: "works for you" (n>=3 and median ratio >= 1.2, or 2+ head-to-head wins), "weak for you"
(n>=3 and median <= 0.8), otherwise "not enough data". A style is never judged on fewer than 3 posts.
"""
import argparse
import json
import statistics
from pathlib import Path

STYLES = ["myth_flip", "mistake", "question", "number", "news", "before_after", "offer", "story"]


def summarise(history, tests=None):
    by = {}
    for h in history:
        s, r = h.get("hook_style"), h.get("ratio")
        if s and isinstance(r, (int, float)):
            by.setdefault(s, []).append(float(r))
    h2h = {}
    for t in tests or []:
        vs = [v for v in t.get("variants", []) if isinstance(v.get("primary"), (int, float))]
        if len(vs) < 2:
            continue
        best = max(vs, key=lambda v: v["primary"])
        second = sorted((v["primary"] for v in vs), reverse=True)[1]
        clear = second == 0 or best["primary"] >= second * 1.15
        for v in vs:
            rec = h2h.setdefault(v["hook_style"], {"wins": 0, "losses": 0, "ties": 0})
            if not clear:
                rec["ties"] += 1
            elif v is best:
                rec["wins"] += 1
            else:
                rec["losses"] += 1
    out = {}
    for s in sorted(set(by) | set(h2h)):
        rs = by.get(s, [])
        med = round(statistics.median(rs), 2) if rs else None
        hh = h2h.get(s, {"wins": 0, "losses": 0, "ties": 0})
        if (len(rs) >= 3 and med >= 1.2) or (hh["wins"] >= 2 and hh["wins"] > hh["losses"]):
            verdict = "works for you"
        elif (len(rs) >= 3 and med <= 0.8) or (hh["losses"] >= 2 and hh["losses"] > hh["wins"]):
            verdict = "weak for you"
        else:
            verdict = "not enough data"
        out[s] = {"n": len(rs), "median_ratio": med, "head_to_head": hh, "verdict": verdict}
    return {"styles": out, "winning": [s for s, v in out.items() if v["verdict"] == "works for you"],
            "weak": [s for s, v in out.items() if v["verdict"] == "weak for you"]}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--history", required=True)
    ap.add_argument("--tests")
    a = ap.parse_args()
    h = json.loads(Path(a.history).read_text())
    t = json.loads(Path(a.tests).read_text()) if a.tests else []
    print(json.dumps(summarise(h, t), ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
