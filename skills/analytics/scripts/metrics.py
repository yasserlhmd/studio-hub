#!/usr/bin/env python3
"""Content Studio metrics: rates, baselines and verdicts from read-off numbers.

Usage:
  python3 metrics.py --post post.json --history history.json

post.json:    {"brief_id", "motive", "checkpoint": "24h|7d", "channels": {"instagram": {"views":..,"reach":..,"likes":..}, ...}}
history.json: [{"brief_id", "checkpoint", "posted_at", "channels": {...}}]   earlier measured posts of the same brand
Prints JSON: per channel rates, the motive's primary and secondary rate, baseline medians, ratios and verdicts.
"""
import argparse, json, statistics
from pathlib import Path

PRIMARY = {
    "teach": ("save_rate", "share_rate"),
    "sell": ("click_rate", "profile_visit_rate"),
    "inform": ("reach", "share_rate"),
    "inspire": ("share_rate", "follow_rate"),
    "engage": ("comment_rate", "engagement_rate"),
    "advocate": ("share_rate", "reach"),
    "present": (None, None),
}


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def rates(m):
    den = num(m.get("reach")) or num(m.get("views"))
    out = {"reach": num(m.get("reach")) or num(m.get("views")), "denominator": "reach" if num(m.get("reach")) else ("views" if num(m.get("views")) else None)}
    if not den:
        return out
    g = lambda k: num(m.get(k))
    eng = [g(k) for k in ("likes", "comments", "shares", "saves") if g(k) is not None]
    out["engagement_rate"] = sum(eng) / den if eng else None
    for k, name in (("saves", "save_rate"), ("shares", "share_rate"), ("comments", "comment_rate"),
                    ("follows", "follow_rate"), ("link_clicks", "click_rate"), ("profile_visits", "profile_visit_rate")):
        out[name] = g(k) / den if g(k) is not None else None
    return out


def verdict(ratio):
    if ratio is None:
        return None
    return "above your usual" if ratio >= 1.3 else ("about your usual" if ratio >= 0.77 else "below your usual")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--post", required=True)
    ap.add_argument("--history", default=None)
    a = ap.parse_args()
    post = json.loads(Path(a.post).read_text(encoding="utf-8"))
    hist = json.loads(Path(a.history).read_text(encoding="utf-8")) if a.history else []
    cp = post.get("checkpoint", "7d")
    hist = [h for h in hist if h.get("checkpoint", "7d") == cp and h.get("brief_id") != post.get("brief_id")]
    p_key, s_key = PRIMARY.get(post.get("motive", "teach"), ("engagement_rate", None))
    result = {"brief_id": post.get("brief_id"), "checkpoint": cp, "primary": p_key, "secondary": s_key, "channels": {}}
    for ch, m in post.get("channels", {}).items():
        r = rates(m)
        past = [rates(h["channels"][ch]) for h in hist if ch in h.get("channels", {})]
        entry = {"rates": {k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()}, "history_n": len(past)}
        for key, label in ((p_key, "primary"), (s_key, "secondary")):
            if not key:
                continue
            vals = [x.get(key) for x in past if x.get(key) is not None]
            this = r.get(key)
            if len(vals) >= 3 and this is not None:
                base = statistics.median(vals)
                ratio = (this / base) if base else None
                entry[label] = {"metric": key, "value": this, "baseline": base, "ratio": round(ratio, 2) if ratio else None,
                                "verdict": verdict(ratio), "confidence": "solid" if len(vals) >= 10 else "early signal"}
            else:
                entry[label] = {"metric": key, "value": this, "baseline": None, "ratio": None,
                                "verdict": None, "note": "This post sets your starting point" if len(vals) < 3 else "metric not visible"}
        result["channels"][ch] = entry
    print(json.dumps(result, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
