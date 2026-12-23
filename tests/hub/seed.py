"""Seed data covering every brief state the hub renders."""
from datetime import datetime, timedelta, timezone


def iso(dt):
    return dt.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def seed(now=None):
    now = now or datetime.now(timezone.utc)
    d = lambda **k: iso(now + timedelta(**k))
    brand = {"id": "creator", "name": "Sample Creator", "handle": "@sample.creator", "niche": "plant-based, tech", "language": "ar", "dialect": "kuwaiti",
             "tone": ["friendly"], "channels": ["instagram", "x"], "pillars": ["nutrition", "tech", "productivity"], "posting_goal_per_week": 3,
             "colors": {"primary": "#1e4fa3", "secondary": "#0f2a56", "accent": "#e8a33d", "background": "#ffffff", "text": "#13232a"}, "approval": {"required": False},
             "voice": {"choice": "cloned", "consent": {"name": "Sample Creator", "relation": "self", "date": "2026-12-05"}, "notes": {"قال": "گال", "كذا": "چذي"}},
             "characters": [{"id": "mira", "name": "Mira", "relation": "original", "consent_note": "drawn by the creator"}]}
    bakery = {"id": "bakery", "name": "Sample Bakery", "handle": "@sample.bakery", "language": "ar", "pillars": ["products", "behind the scenes"],
              "colors": {"primary": "#b45f16"}, "posting_goal_per_week": 2}
    def m(v, metric="save_rate"):
        return {"computed": {"channels": {"instagram": {"rates": {"reach": 4000}, "primary": {"metric": metric, "value": v, "verdict": "about your usual"}}}}}
    briefs = {
        "b-draft": {"id": "b-draft", "status": "draft", "created": d(hours=-2), "who": {"account": "creator"}, "why": {"motive_primary": "teach"},
                    "what": {"topic": "ثلاث أخطاء في قراءة الملصق", "pillar": "nutrition"}, "format": {"family": "carousel", "source": "animated"}, "route": "defined"},
        "b-script": {"id": "b-script", "status": "scripting", "created": d(hours=-5), "who": {"account": "creator"}, "why": {"motive_primary": "teach"},
                     "what": {"topic": "AI shopping agents", "pillar": "tech"}, "format": {"family": "video", "source": "animated"},
                     "blocks": {"script": {"approved": False, "hooks": ["هل وكيل الذكاء يشتري عنك؟", "١٪ بس اشتروا بالذكاء"], "hero": {"beats": [{"t": "0-3", "on_screen": "هوك"}]}},
                                "research": {"claims": [{"claim": "less than 1%", "status": "verified"}]}}},
        "b-sched-sell": {"id": "b-sched-sell", "status": "scheduled", "created": d(days=-1), "who": {"account": "bakery"}, "why": {"motive_primary": "sell"},
                         "what": {"topic": "كيكة التمر", "pillar": "products"}, "format": {"family": "carousel", "source": "real"},
                         "where_when": {"channels": ["instagram"], "slot": d(hours=3)},
                         "blocks": {"script": {"approved": True}, "assets": {"ready": True}, "qa": {"result": "pass", "checks": []}, "approval": {"approved": True, "at": d(hours=-1)},
                                    "footage": {"files": [], "missing_shots": []}, "shotlist": {"shots": []},
                                    "publish": {"slot": d(hours=3), "channels": [{"channel": "instagram", "label": "Instagram", "caption": "كيكة التمر وصلت", "files": [], "steps": ["افتح انستقرام"]}]}}},
        "b-sched-teach": {"id": "b-sched-teach", "status": "scheduled", "created": d(days=-1), "who": {"account": "creator"}, "why": {"motive_primary": "teach"},
                          "what": {"topic": "مو كل نباتي صحي", "pillar": "nutrition"}, "format": {"family": "carousel", "source": "animated"},
                          "where_when": {"channels": ["instagram", "x"], "slot": d(hours=-3)},
                          "blocks": {"script": {"approved": True}, "assets": {"ready": True}, "qa": {"result": "pass", "checks": []}, "approval": {"approved": True},
                                     "publish": {"slot": d(hours=-3), "channels": [{"channel": "instagram", "caption": "x"}, {"channel": "x", "caption": "y", "extras": ["1", "2"]}]}}},
    }
    briefs["b-collab"] = {"id": "b-collab", "status": "producing", "created": d(hours=-8), "who": {"account": "bakery"}, "why": {"motive_primary": "sell"},
                          "what": {"topic": "فيديو زبون عن كيكة التمر", "pillar": "products"}, "format": {"family": "video", "source": "real"},
                          "blocks": {"script": {"approved": True}, "collab": {"type": "ugc", "partner": {"handle": "@customer"}, "pay": {"kind": "gifted"},
                                     "rights": {"organic_months": 12, "ads": False}, "checklist": {"brief_sent": True}}}}
    briefs["b-half"] = {"id": "b-half", "status": "published", "created": d(days=-2), "who": {"account": "creator"}, "why": {"motive_primary": "teach"},
                        "what": {"topic": "Half out"}, "format": {"family": "short_video", "source": "animated"}, "where_when": {"channels": ["instagram", "tiktok"]},
                        "blocks": {"script": {"approved": True}, "assets": {"ready": True}, "qa": {"result": "pass"}, "approval": {"approved": True},
                                   "publish": {"posted_at": d(hours=-5), "live": {"instagram": {"state": "live", "at": d(hours=-5)}, "tiktok": "waiting_user"}}}}
    for i, v in enumerate([0.012, 0.02, 0.009, 0.031]):
        briefs[f"b-meas{i}"] = {"id": f"b-meas{i}", "status": "measured", "created": d(days=-20 + i * 4), "who": {"account": "creator"}, "why": {"motive_primary": "teach"},
                                "what": {"topic": f"منشور {i+1}", "pillar": "nutrition"}, "format": {"family": "carousel", "source": "animated"},
                                "blocks": {"script": {"approved": True}, "assets": {"ready": True}, "qa": {"result": "pass"}, "approval": {"approved": True},
                                           "publish": {"posted_at": d(days=-19 + i * 4)}, "metrics": {"24h": m(v * .6), "7d": m(v)}}}
    return {
        "brands": {"creator": brand, "bakery": bakery},
        "briefs": briefs,
        "ideas": {"idea-1": {"id": "idea-1", "brand": "creator", "title": "قراءة الملصق في ٣٠ ثانية", "status": "new", "score": {"total": 88}, "motive": "teach", "expires": None}},
        "trends": {"creator-20261204": {"id": "creator-20261204", "brand": "creator", "ran_at": d(hours=-6), "scope": {"region": "Kuwait", "window": "14 days"},
                                       "items": [{"id": "t1", "title": "AI shopping agents", "type": "news", "stage": "rising", "verdict": "ride", "risk": "low",
                                                  "suggestion": {"hook": "وكيل يشتري عنك؟", "preset": "explainer_reel", "deadline": "2026-12-11"},
                                                  "evidence": [{"title": "src", "url": "https://example.com/a"}, {"title": "bad", "url": "javascript:alert(1)"}]}],
                                       "avoid": [{"topic": "security news", "reason": "tragedy"}]}},
        "watch": {"creator": {"brand": "creator", "ran_at": d(days=-1), "accounts": [{"handle": "@a", "type": "direct", "source": "found", "platform": "instagram"}, {"handle": "@b"}],
                             "profiles": {"@a": {"positioning": "Cheap vegan snacks in Salmiya", "weaknesses": ["slow replies", "<script>x</script>"]}},
                             "snapshots": {"@a": [{"at": d(days=-31), "followers": 10000}, {"at": d(days=-1), "followers": 11500, "posts_30d": 14, "ads": "running"}]},
                             "moves": [{"at": d(days=-2), "handle": "@a", "what": "Started a 20% offer <img src=x onerror=alert(1)>", "evidence": "javascript:alert(1)"}],
                             "suggestions": [{"id": "s1", "kind": "differentiate", "text": "Answer DMs within an hour: their reviews complain about slow replies", "status": "new"},
                                             {"id": "s2", "kind": "respond", "text": "old", "status": "used"}],
                             "findings": [{"pattern": "Myth vs truth carousels", "why_it_works": "saves", "evidence": ["https://example.com/p1", "javascript:x"]}],
                             "gaps": ["label reading in Arabic"], "not_enough_data": ["@b"]}},
        "boards": {"board-creator-1": {"id": "board-creator-1", "brand": "creator", "title": "Calm premium carousel", "mood": ["calm", "premium"],
                                       "palette": ["#1f3d2f", "#e9b44c", "#f4ecdc"], "patterns": ["one big number, small caption"], "refs": [{"kind": "inspiration"}],
                                       "status": "applied", "created": d(hours=-3)}},
        "series": {"series-myth": {"id": "series-myth", "brand": "creator", "name": "خرافة الإثنين", "status": "active", "preset": "carousel_myth",
                                   "cadence": {"weekday": "monday", "time": "20:00"}, "episodes": [{"n": 1, "status": "posted"}, {"n": 2, "topic": "البروتين", "status": "planned"}]}},
        "library": {
            "slopaganda": {"title": "Slopaganda", "brand": "creator", "stage": "published", "posted": d(hours=-30), "platforms": ["instagram", "youtube"],
                           "results": {"instagram": {"views": 12400, "likes": 380, "shares": 95, "saves": 210}, "youtube": {"views": 2100}}, "artifact_url": "javascript:alert(1)"},
            "hungry-audience": {"title": "<img src=x onerror=alert(1)>Hungry audience", "brand": "creator", "stage": "scheduled", "platforms": ["instagram", "tiktok"],
                                "times": {"instagram": d(hours=20), "tiktok": d(hours=24)}},
            "kuwait-spots": {"title": "Kuwait spots", "brand": "creator", "stage": "approval", "platforms": ["instagram"]},
            "twin": {"title": "Has a brief", "brand": "creator", "stage": "production", "brief": "b-half"},
            "machboos": {"title": "Machboos ep1", "brand": "creator", "stage": "production"},
            "date-cake": {"title": "Date cake", "brand": "bakery", "stage": "approval"}},
        "settings": {"studio": {"plugin_version": "0.14.0", "library": {"reserve_target": 10, "per_week": 3, "times": ["07:30"], "avoid_days": [5]}}, "crisis": {"active": True, "reason": "Paused from the studio page", "since": d(hours=-1)}},
        "stats": {"creator": {"posts_measured": 4, "best_formats": ["carousel"], "hook_styles": {"winning": ["myth_flip", "question"], "weak": ["offer"]}}},
        "inbox": {"creator": {"brand": "creator", "checked_at": d(hours=-1), "channels_checked": ["instagram", "threads"],
                              "not_reachable": [{"channel": "tiktok", "reason": "no comment access"}],
                              "items": [
                                  {"id": "ig_c1", "channel": "instagram", "kind": "comment", "from": "@sara", "text": "وين ألقى هالمنتج؟", "at": d(hours=-2), "priority": "today",
                                   "category": "question", "reply": "حياج سارة، الرابط بالبايو", "alts": ["موجود بالرابط اللي بالبايو", "أرسلت لج التفاصيل بالخاص"], "url": "https://www.instagram.com/p/x", "status": "new"},
                                  {"id": "ig_d1", "channel": "instagram", "kind": "dm", "from": "<img src=x onerror=alert(1)>", "text": "<script>alert(1)</script> كم السعر؟", "at": d(hours=-3),
                                   "priority": "now", "reply": "هلا، السعر ٣ دنانير", "url": "javascript:alert(1)", "status": "new"},
                                  {"id": "th_m1", "channel": "threads", "kind": "mention", "from": "@x", "text": "something worrying", "flag": "sensitive, move to a private message", "status": "new"},
                                  {"id": "tt_c1", "channel": "tiktok", "kind": "comment", "from": "@t", "text": "حلو", "reply": "شكراً", "can_send": False, "status": "new"},
                                  {"id": "ig_c0", "channel": "instagram", "kind": "comment", "from": "@old", "text": "قديم", "reply": "شكراً", "reply_final": "شكراً", "status": "sent", "sent_at": d(days=-1)}]}},
        "team": {"creator": {"brand": "creator", "goal": {"metric": "followers", "target": 10000, "by": "2027-03-01"}, "paid": {"allowed": True, "monthly_cap": 30, "currency": "KWD"}}},
        "memos": {"m1": {"id": "m1", "brand": "creator", "from": "ads", "to": "owner", "kind": "decision", "subject": "Test the label reel for 3 days at 15 KWD?",
                         "body": "Saved 2.4x the median in 24 h. Stop if a follow costs over 0.300 KWD.", "priority": "today", "options": ["Yes, run the test", "Make it 10 KWD", "Not now"], "status": "open", "created": d(hours=-1)},
                  "m2": {"id": "m2", "brand": "creator", "from": "accounts", "to": "expert", "kind": "request", "subject": "<b>Delivery</b> asked 5 times", "status": "open", "created": d(hours=-5)},
                  "m3": {"id": "m3", "brand": "creator", "from": "expert", "to": "owner", "kind": "decision", "subject": "<script>x</script>New pillar?", "options": ["<img src=x onerror=alert(1)>"],
                         "links": {"post_url": "javascript:alert(1)"}, "priority": "now", "status": "open", "created": d(hours=-2)},
                  "m4": {"id": "m4", "brand": "bakery", "from": "ads", "to": "owner", "subject": "other profile", "status": "open"}},
        "reports": {"daily-creator-today": {"kind": "daily", "brand": "creator", "date": d()[:10], "account": "@sample", "numbers": [{"name": "followers", "value": 38, "ratio": 2.2}, {"name": "reach", "value": 4920, "ratio": 0.6}],
                                         "best": {"title": "<img src=x onerror=alert(1)> Lentil reel", "saves": 312, "url": "javascript:alert(1)"}, "today": {"posts": 1, "post_times": ["7:30 pm"], "inbox_new": 6, "inbox_urgent": 1},
                                         "highlight": "Followers 2.2x", "watch": "1 urgent message", "outside": {"trend": "<script>x</script>day in my life", "competitor": "A rival started ads", "occasion": {"name": "Arabic Language Day", "in_days": 12}},
                                         "ads": {"spend": 4.5, "currency": "KWD", "results": 18, "cost_each": 0.25, "flag": ""}, "action": {"text": "Answer the urgent message"}, "sources": ["Instagram insights"]},
                "creator-2026-11-30": {"brand": "creator", "week_of": "2026-11-30", "goal": {"metric": "followers", "now": 8200, "target": 10000, "status": "on track"},
                                           "wins": "Label reel saved 2.4x", "lines": {"accounts": "3/3 posted, inbox under 4 h", "expert": "Myth flips win", "ads": "No spend"}}},
        "ads": {"creator": {"brand": "creator", "checked_at": d(hours=-2), "currency": "KWD", "month_spend": {"2026-12": 12.5},
                            "campaigns": [{"platform": "metaads", "id": "c1", "name": "Label reel test", "status": "active", "spend": 9.2, "cap": 15, "results": 41, "result_type": "follows",
                                           "cost_per_result": 0.224, "target_cost": 0.3, "verdict": "keep", "updated": d(hours=-2)},
                                          {"platform": "tiktok_ads", "id": "c2", "name": "<img src=x onerror=alert(1)>", "status": "paused", "spend": 3.3, "results": 4, "cost_per_result": 0.825,
                                           "target_cost": 0.3, "verdict": "stop", "updated": d(hours=-3)}]}},
        "occasions": {"creator": {"brand": "creator", "built_at": d(days=-1), "items": [
            {"id": "o1", "name": "World Arabic Language Day", "date": (now + timedelta(days=13)).date().isoformat(), "date_status": "fixed", "type": "international", "fit": 90,
             "why_fit": "Arabic-first account", "angles": [{"title": "٥ كلمات عربية نستخدمها غلط", "format": "carousel"}], "lead_days": 7, "prep_by": (now + timedelta(days=6)).date().isoformat(), "status": "suggested"},
            {"id": "o2", "name": "<script>x</script>National Day", "date": (now + timedelta(days=40)).date().isoformat(), "date_status": "fixed", "type": "national", "fit": 80,
             "angles": [{"title": "<img src=x onerror=alert(1)>", "format": "reel"}], "prep_by": (now + timedelta(days=-1)).date().isoformat(), "status": "planned", "source": "javascript:alert(1)"},
            {"id": "o3", "name": "Old day", "date": (now + timedelta(days=-5)).date().isoformat(), "status": "done"}]}},
        "intentions": {},
    }
