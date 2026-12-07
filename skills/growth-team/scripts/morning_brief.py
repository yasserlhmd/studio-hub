#!/usr/bin/env python3
"""Content Studio morning brief: one short daily summary built from a snapshot of the studio.

  morning_brief.py build --snapshot snap.json [--out brief.json]
  morning_brief.py text --brief brief.json [--lang en|ar] [--short]
  morning_brief.py example --out snap.json

The snapshot is gathered by Claude from the Studio Hub and connected accounts (shape in
`references/morning-brief.md`). The builder only keeps what changed or needs action: at most 3 numbers,
one highlight, one watch-out, one trend, one competitor move, the next occasion, ads spend when ads run,
and one recommended action. A quiet day becomes two lines. Numbers carry their source and date.
"""
import argparse
import json
from datetime import date, datetime
from pathlib import Path

EMDASH = "\u2014"
L = {
    "en": {"hi": "Good morning", "followers": "Followers", "reach": "Reach", "views": "Views", "saves": "Saves",
           "vs": "vs 7-day avg", "best": "Best post", "today": "Today", "posts": "post(s) going out", "reviews": "review(s) due",
           "inbox": "new in inbox", "urgent": "urgent", "decisions": "decision(s) waiting", "high": "Highlight", "watch": "Watch",
           "trend": "Trend", "comp": "Competitor", "occ": "In {n} days", "ads": "Ads yesterday", "spent": "spent", "results": "results",
           "each": "each", "do": "Do one thing today", "quiet": "Quiet day: nothing changed much. One thing worth doing:"},
    "ar": {"hi": "صباح الخير", "followers": "المتابعين", "reach": "الوصول", "views": "المشاهدات", "saves": "الحفظ",
           "vs": "مقارنة بمتوسط ٧ أيام", "best": "أفضل منشور", "today": "اليوم", "posts": "منشور ينزل", "reviews": "مراجعة مطلوبة",
           "inbox": "جديد بالصندوق", "urgent": "عاجل", "decisions": "قرار ينتظرك", "high": "إيجابي", "watch": "انتبه",
           "trend": "ترند", "comp": "منافس", "occ": "بعد {n} يوم", "ads": "الإعلانات أمس", "spent": "صرف", "results": "نتيجة",
           "each": "للنتيجة", "do": "سو شي واحد اليوم", "quiet": "يوم هادي: ما تغير شي كثير. شي واحد يستاهل:"},
}


def _clean(s):
    return str(s or "").replace(EMDASH, ",").strip()


def _avg(xs):
    xs = [float(x) for x in xs if isinstance(x, (int, float))]
    return sum(xs) / len(xs) if xs else None


def metric(name, series, source=None):
    """Yesterday (last value) against the average of the 7 days before it."""
    vals = [v for v in (series or []) if isinstance(v, (int, float))]
    if not vals:
        return None
    y, base = vals[-1], _avg(vals[-8:-1])
    ratio = (y / base) if base else None
    return {"name": name, "value": y, "avg": round(base, 1) if base is not None else None,
            "ratio": round(ratio, 2) if ratio is not None else None, "source": source}


def _days(a, b):
    return (date.fromisoformat(str(b)[:10]) - date.fromisoformat(str(a)[:10])).days


def build(snap):
    today = str(snap.get("date") or date.today().isoformat())[:10]
    m = snap.get("metrics") or {}
    src = snap.get("metrics_source")
    nums = [x for x in (metric(k, m.get(k), src) for k in ("followers", "reach", "views", "saves")) if x]
    nums.sort(key=lambda x: -abs((x["ratio"] or 1) - 1))
    nums = nums[:3]
    posts = [p for p in snap.get("posts_yesterday", []) if isinstance(p, dict)]
    best = max(posts, key=lambda p: (p.get("saves") or 0) * 3 + (p.get("shares") or 0) * 2 + (p.get("reach") or 0) / 100, default=None)

    t = snap.get("today") or {}
    inbox = snap.get("inbox") or {}
    todo = {"posts": int(t.get("posts", 0) or 0), "post_times": t.get("post_times") or [], "reviews": int(t.get("reviews", 0) or 0),
            "inbox_new": int(inbox.get("new", 0) or 0), "inbox_urgent": int(inbox.get("urgent", 0) or 0),
            "decisions": int(snap.get("decisions", 0) or 0)}

    up = [x for x in nums if x["ratio"] and x["ratio"] >= 1.3]
    down = [x for x in nums if x["ratio"] is not None and x["ratio"] <= 0.7]
    highlight = _clean(snap.get("highlight")) or (f"{up[0]['name']} {up[0]['ratio']}x the 7-day average" if up else "")
    watch = ""
    if (snap.get("crisis") or {}).get("active"):
        watch = "Crisis mode is on: light posts are on hold"
    elif snap.get("failed_tasks"):
        ft = [str(t) for t in snap["failed_tasks"]][:2]
        watch = "Scheduled task not working: " + ", ".join(ft)
    elif snap.get("expired_connections"):
        watch = "Reconnect before the next post: " + ", ".join(str(c) for c in snap["expired_connections"][:3])
    elif todo["inbox_urgent"]:
        watch = f"{todo['inbox_urgent']} urgent message(s) waiting"
    elif down:
        watch = f"{down[0]['name']} {int(round((1 - down[0]['ratio']) * 100))}% below the 7-day average"
    else:
        gaps = [(c, d) for c, d in (snap.get("days_since_post") or {}).items() if isinstance(d, (int, float)) and d >= 3]
        if gaps:
            c, d = max(gaps, key=lambda g: g[1])
            watch = f"No post for {int(d)} days on {c}"

    trends = sorted([x for x in snap.get("trends", []) if isinstance(x, dict) and x.get("fit", "high") != "low"],
                    key=lambda x: {"rising": 0, "peak": 1, "early": 2}.get(x.get("stage"), 3))
    moves = [x for x in snap.get("competitor_moves", []) if isinstance(x, dict) and (not x.get("at") or _days(x["at"], today) <= 2)]
    occ = sorted([x for x in snap.get("occasions", []) if isinstance(x, dict) and x.get("status") != "skipped"
                  and 0 <= _days(today, x.get("date", today)) <= 21], key=lambda x: x["date"])
    outside = {"trend": _clean(trends[0].get("title")) if trends else "",
               "competitor": _clean(moves[0].get("text")) if moves else "",
               "occasion": ({"name": _clean(occ[0].get("name")), "in_days": _days(today, occ[0]["date"]),
                             "prep_by": occ[0].get("prep_by")} if occ else None)}

    ads = None
    a = snap.get("ads") or {}
    if a.get("active"):
        spend = float(a.get("spend_yesterday", 0) or 0)
        res = a.get("results_yesterday")
        ads = {"spend": round(spend, 3), "currency": a.get("currency", ""), "results": res,
               "cost_each": round(spend / res, 3) if res else None, "target_cost": a.get("target_cost"),
               "month_spend": a.get("month_spend"), "cap": a.get("monthly_cap"), "flag": ""}
        if ads["cost_each"] and ads["target_cost"] and ads["cost_each"] > float(ads["target_cost"]) * 1.2:
            ads["flag"] = "cost per result above target"
        if ads["cap"] and ads["month_spend"] and float(ads["month_spend"]) >= 0.8 * float(ads["cap"]):
            ads["flag"] = (ads["flag"] + "; " if ads["flag"] else "") + "80% of the monthly cap used"

    action = _action(todo, best, outside, ads, watch, snap)
    quiet = not up and not down and not todo["posts"] and not todo["reviews"] and not todo["inbox_urgent"] and not outside["competitor"] and not ads
    return {"kind": "daily", "brand": snap.get("brand"), "date": today, "created": snap.get("now") or datetime.now().isoformat(timespec="minutes"),
            "account": snap.get("account"), "numbers": nums, "best": ({"title": _clean(best.get("title")), "saves": best.get("saves"),
            "reach": best.get("reach"), "url": best.get("url") if str(best.get("url", "")).startswith("https://") else None} if best else None),
            "today": todo, "highlight": highlight, "watch": watch, "outside": outside, "ads": ads, "action": action, "quiet": quiet,
            "sources": sorted({x for x in [src, a.get("source") if a else None] if x})}


AR = {
    "Answer the urgent message(s) in your inbox": "رد على الرسائل العاجلة بالصندوق",
    "Review the post waiting for your OK": "راجع المنشور اللي ينتظر موافقتك",
    "Post something small on the quiet channel": "انشر شي بسيط بالمنصة الهادية",
    "Pick tomorrow's post": "اختار منشور باجر",
    "Crisis mode is on: light posts are on hold": "وضع الأزمة شغال: المنشورات الخفيفة موقفة",
}
AR_PREFIX = [("Scheduled task not working: ", "مهمة مجدولة ما اشتغلت: "), ("Reconnect before the next post: ", "أعد الربط قبل المنشور الجاي: "), ("Check the ads: ", "شيك الإعلانات: "), ("Start the prep for ", "ابدأ التحضير لـ "), ("Make your own take on: ", "سو نسختك من: ")]


def ar(s):
    s = str(s or "")
    if s in AR:
        return AR[s]
    for en, a in AR_PREFIX:
        if s.startswith(en):
            return a + s[len(en):]
    if s.startswith("Turn \""):
        return "حوّل «" + s[6:].split('" into')[0] + "» لكاروسيل"
    return s


def _action(todo, best, outside, ads, watch, snap):
    """The single most useful next step, by fixed priority."""
    if todo["inbox_urgent"]:
        return {"text": "Answer the urgent message(s) in your inbox", "prompt": "Content Studio: open my inbox"}
    if ads and ads.get("flag"):
        return {"text": "Check the ads: " + ads["flag"], "prompt": "Content Studio: Ad buyer, review yesterday's ads"}
    if todo["reviews"]:
        return {"text": "Review the post waiting for your OK", "prompt": "Content Studio: show what needs my review"}
    occ = outside.get("occasion")
    if occ and occ.get("prep_by") and str(occ["prep_by"]) <= str(snap.get("date") or date.today().isoformat()):
        return {"text": f"Start the prep for {occ['name']}", "prompt": f"Content Studio: start the brief for {occ['name']}"}
    if best and (best.get("saves") or 0) >= 100:
        return {"text": f"Turn \"{_clean(best.get('title'))}\" into a carousel", "prompt": f"Content Studio: repurpose {_clean(best.get('title'))} into a carousel"}
    if outside.get("trend"):
        return {"text": f"Make your own take on: {outside['trend']}", "prompt": f"Content Studio: idea from the trend {outside['trend']}"}
    if watch.startswith("No post"):
        return {"text": "Post something small on the quiet channel", "prompt": "Content Studio: a quick post for the quiet channel"}
    return {"text": "Pick tomorrow's post", "prompt": "Content Studio: what should I post next?"}


def _fmt(v):
    return f"{v:,.0f}" if isinstance(v, (int, float)) and float(v).is_integer() else (f"{v:,.2f}" if isinstance(v, float) else str(v))


def text(b, lang="en", short=False):
    w = L.get(lang, L["en"])
    lines = []
    n = b.get("numbers") or []
    if n:
        lines.append(" · ".join(f"{w.get(x['name'], x['name'])} {_fmt(x['value'])}" + (f" ({x['ratio']}x)" if x.get("ratio") else "") for x in n))
    if b.get("quiet"):
        out = [f"{w['hi']}. {w['quiet']}", (ar if lang == "ar" else str)(b["action"]["text"])]
        return "\n".join(out[:2] if short else out)
    t = b.get("today") or {}
    bits = []
    if t.get("posts"):
        bits.append(f"{t['posts']} {w['posts']}" + (f" ({', '.join(t['post_times'])})" if t.get("post_times") else ""))
    if t.get("reviews"):
        bits.append(f"{t['reviews']} {w['reviews']}")
    if t.get("inbox_new"):
        bits.append(f"{t['inbox_new']} {w['inbox']}" + (f", {t['inbox_urgent']} {w['urgent']}" if t.get("inbox_urgent") else ""))
    if t.get("decisions"):
        bits.append(f"{t['decisions']} {w['decisions']}")
    tr = ar if lang == "ar" else (lambda x: x)
    top = lines[:1] + ([f"{w['today']}: " + "; ".join(bits)] if bits else []) + [f"{w['do']}: {tr(b['action']['text'])}"]
    if short:
        return "\n".join(top[:3])
    full = [f"{w['hi']}, {b.get('date')}"] + lines
    if b.get("best"):
        full.append(f"{w['best']}: {b['best']['title']}" + (f" ({b['best']['saves']} {w['saves'].lower()})" if b["best"].get("saves") else ""))
    if bits:
        full.append(f"{w['today']}: " + "; ".join(bits))
    if b.get("highlight"):
        full.append(f"{w['high']}: {b['highlight']}")
    if b.get("watch"):
        full.append(f"{w['watch']}: {tr(b['watch'])}")
    o = b.get("outside") or {}
    if o.get("trend"):
        full.append(f"{w['trend']}: {o['trend']}")
    if o.get("competitor"):
        full.append(f"{w['comp']}: {o['competitor']}")
    if o.get("occasion"):
        full.append(w["occ"].format(n=o["occasion"]["in_days"]) + f": {o['occasion']['name']}")
    a = b.get("ads")
    if a:
        full.append(f"{w['ads']}: {w['spent']} {_fmt(a['spend'])} {a['currency']}" + (f", {a['results']} {w['results']}" if a.get("results") is not None else "")
                    + (f", {_fmt(a['cost_each'])} {w['each']}" if a.get("cost_each") else "") + (f" ({a['flag']})" if a.get("flag") else ""))
    full.append(f"{w['do']}: {tr(b['action']['text'])}")
    return "\n".join(x.replace(EMDASH, ",") for x in full)


EXAMPLE = {
    "date": "2026-12-06", "brand": "creator", "account": "@yasserlhmd", "metrics_source": "Instagram insights via connector, read 7:45 am",
    "metrics": {"followers": [12, 20, 15, 18, 22, 14, 19, 38], "reach": [3100, 3500, 3300, 3600, 3200, 3400, 3500, 4920]},
    "posts_yesterday": [{"title": "Lentil protein reel", "saves": 312, "reach": 4100, "url": "https://www.instagram.com/p/x"}],
    "today": {"posts": 1, "post_times": ["7:30 pm"], "reviews": 1}, "inbox": {"new": 6, "urgent": 1}, "decisions": 1,
    "days_since_post": {"Threads": 3}, "trends": [{"title": "what I eat in a day audio", "stage": "rising", "fit": "high"}],
    "competitor_moves": [{"text": "A Kuwait vegan account started ads", "at": "2026-12-05"}],
    "occasions": [{"name": "World Arabic Language Day", "date": "2026-12-18", "prep_by": "2026-12-11"}],
    "ads": {"active": True, "spend_yesterday": 4.5, "results_yesterday": 18, "currency": "KWD", "target_cost": 0.3,
            "month_spend": 12.5, "monthly_cap": 30, "source": "Meta Ads via connector"},
}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("--snapshot", required=True)
    b.add_argument("--out")
    t = sub.add_parser("text")
    t.add_argument("--brief", required=True)
    t.add_argument("--lang", default="en", choices=["en", "ar"])
    t.add_argument("--short", action="store_true")
    e = sub.add_parser("example")
    e.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    if a.cmd == "example":
        Path(a.out).write_text(json.dumps(EXAMPLE, ensure_ascii=False, indent=1), encoding="utf-8")
        print(json.dumps({"out": a.out}))
    elif a.cmd == "build":
        res = build(json.loads(Path(a.snapshot).read_text(encoding="utf-8")))
        s = json.dumps(res, ensure_ascii=False, indent=1)
        if a.out:
            Path(a.out).write_text(s, encoding="utf-8")
        print(s)
    else:
        print(text(json.loads(Path(a.brief).read_text(encoding="utf-8")), a.lang, a.short))


if __name__ == "__main__":
    main()
