"""Morning brief: short, only what changed, one action, numbers against the 7-day average."""
import copy

import morning_brief as mb

S = mb.EXAMPLE


def test_example_brief_shape():
    b = mb.build(copy.deepcopy(S))
    assert b["kind"] == "daily" and len(b["numbers"]) <= 3
    assert b["numbers"][0]["name"] == "followers" and b["numbers"][0]["ratio"] > 2
    assert b["action"]["text"].startswith("Answer the urgent")
    assert b["ads"]["cost_each"] == 0.25 and b["ads"]["flag"] == ""
    assert b["outside"]["occasion"]["in_days"] == 12 and not b["quiet"]


def test_short_text_is_three_lines_in_both_languages():
    b = mb.build(copy.deepcopy(S))
    assert len(mb.text(b, "en", short=True).splitlines()) == 3
    ar = mb.text(b, "ar", short=True)
    assert len(ar.splitlines()) == 3 and "رد على الرسائل العاجلة" in ar
    full = mb.text(b, "en")
    assert "Ads yesterday" in full and "\u2014" not in full


def test_quiet_day_is_two_lines():
    s = {"date": "2026-12-06", "metrics": {"followers": [10] * 8}}
    b = mb.build(s)
    assert b["quiet"] and len(mb.text(b, "en").splitlines()) == 2
    assert len(mb.text(b, "en", short=True).splitlines()) == 2


def test_priorities_and_flags():
    s = copy.deepcopy(S)
    s["inbox"]["urgent"] = 0
    s["ads"].update(spend_yesterday=9, results_yesterday=10, month_spend=27)
    b = mb.build(s)
    assert "cost per result above target" in b["ads"]["flag"] and "80%" in b["ads"]["flag"]
    assert b["action"]["text"].startswith("Check the ads")
    s["ads"]["active"] = False
    b = mb.build(s)
    assert b["ads"] is None and b["action"]["text"].startswith("Review the post")


def test_old_competitor_moves_and_far_occasions_dropped():
    s = copy.deepcopy(S)
    s["competitor_moves"] = [{"text": "old", "at": "2026-11-20"}]
    s["occasions"] = [{"name": "far", "date": "2027-03-01"}]
    b = mb.build(s)
    assert b["outside"]["competitor"] == "" and b["outside"]["occasion"] is None


def test_watch_from_drop_and_unsafe_url():
    s = {"date": "2026-12-06", "metrics": {"reach": [1000] * 7 + [400]},
         "posts_yesterday": [{"title": "x", "saves": 5, "url": "javascript:alert(1)"}]}
    b = mb.build(s)
    assert "below the 7-day average" in b["watch"] and b["best"]["url"] is None


def test_failed_tasks_and_expired_connections_are_the_watch():
    snap = copy.deepcopy(mb.EXAMPLE)
    snap["failed_tasks"] = ["Daily reply drafts"]
    b = mb.build(snap)
    assert b["watch"].startswith("Scheduled task not working") and "مهمة مجدولة" in mb.ar(b["watch"])
    snap.pop("failed_tasks")
    snap["expired_connections"] = ["Instagram"]
    snap.setdefault("crisis", {})["active"] = False
    assert mb.build(snap)["watch"].startswith("Reconnect before")
