"""Buffer route: what may go out, with which arguments, and what Buffer's answers mean."""
import importlib.util
import json
from datetime import datetime, timezone
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("buffer_post", ROOT / "skills/publish/scripts/buffer_post.py")
bp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bp)
NOW = datetime(2026, 12, 24, 12, 0, tzinfo=timezone.utc)
ALL = ["tiktok", "instagram", "youtube", "pinterest", "x", "threads", "linkedin", "facebook"]


def pack(channels, **k):
    base = {"brief_id": "b1", "approved": True, "slot": "2026-12-27T20:30:00+03:00", "channels": channels,
            "accounts": {c: "id-" + c for c in ALL}, "assets": {"r.mp4": "a1", "s1.png": "a2", "s2.png": "a3"},
            "buffer_channels": [{"id": "id-" + c, "service": "twitter" if c == "x" else c, "name": "@shop"} for c in ALL]}
    base.update(k)
    return base


def one(channel, c, **k):
    out = bp.plan(pack({channel: c}, **k), NOW)
    return out["calls"][0]["create_post"] if out["calls"] else out["skipped"][0]["why"]


REEL = {"caption": "كيكة التمر 🍰", "files": ["r.mp4"]}


def test_tiktok_video_goes_out_by_itself_with_the_ai_label():
    call = one("tiktok", REEL, ai_generated=True)
    assert call == {"channelId": "id-tiktok", "schedulingType": "automatic", "mode": "customScheduled",
                    "dueAt": "2026-12-27T20:30:00+03:00", "text": "كيكة التمر 🍰",
                    "assets": [{"video": {"id": "a1"}}], "metadata": {"tiktok": {"isAiGenerated": True}}}


@pytest.mark.parametrize("change,why", [
    ({"approved": False}, "not approved"), ({"approved": "yes"}, "not approved"), ({"on_hold": "crisis"}, "on hold"),
    ({"slot": None}, "no posting time"), ({"slot": "2026-12-27T20:30:00"}, "UTC offset"),
    ({"slot": "2026-12-24T14:59:00+03:00"}, "has passed"), ({"slot": "tomorrow"}, "not a date")])
def test_nothing_goes_out_without_approval_and_a_future_time(change, why):
    with pytest.raises(bp.BufferPlanError, match=why):
        bp.plan(pack({"tiktok": REEL}, **change), NOW)


def test_only_this_profiles_own_connected_account():
    assert "linked to this profile" in one("tiktok", REEL, accounts={})
    assert "not found" in one("tiktok", REEL, accounts={"tiktok": "someone-else"})
    assert "not tiktok" in one("tiktok", REEL, accounts={"tiktok": "id-youtube"})
    off = [{"id": "id-tiktok", "service": "tiktok", "isDisconnected": True}]
    assert "disconnected" in one("tiktok", REEL, buffer_channels=off)


def test_never_twice():
    old = {"id": "p9", "channelId": "id-tiktok", "status": "sent", "text": "كيكة  التمر 🍰\n"}
    assert "already in Buffer" in one("tiktok", REEL, buffer_posts=[old])
    assert isinstance(one("tiktok", REEL, buffer_posts=[{**old, "status": "error"}]), dict)
    assert isinstance(one("tiktok", REEL, buffer_posts=[{**old, "channelId": "id-x"}]), dict)
    assert one("tiktok", REEL, links={"tiktok": "https://t.example/1"}) == "already published"


def test_free_plan_queue_limit():
    full = [{"id": str(i), "channelId": "id-tiktok", "status": "scheduled", "text": str(i)} for i in range(10)]
    assert "10 waiting posts" in one("tiktok", REEL, buffer_posts=full)
    assert isinstance(one("tiktok", REEL, buffer_posts=full[:9]), dict)
    assert bp.plan(pack({"tiktok": REEL}, buffer_posts=full), NOW, queue_limit=0)["calls"]


def test_files_are_uploaded_first():
    out = bp.plan(pack({"tiktok": REEL, "x": {"caption": "hi"}}, assets={}), NOW)
    assert out["uploads"] == ["r.mp4"] and not out["ready"]
    assert [c["channel"] for c in out["calls"]] == ["x"]


def test_each_channel_gets_its_own_settings():
    slides = {"caption": "c", "files": ["s1.png", "s2.png"], "alt": ["first slide"]}
    ig = one("instagram", {**slides, "first_comment": "؟"})
    assert ig["assets"] == [{"image": {"id": "a2", "metadata": {"altText": "first slide"}}}, {"image": {"id": "a3"}}]
    assert ig["metadata"]["instagram"] == {"type": "post", "shouldShareToFeed": True, "isAiGenerated": False, "firstComment": "؟"}
    assert one("instagram", REEL)["metadata"]["instagram"]["type"] == "reel"
    assert one("instagram", {**REEL, "story": True})["metadata"]["instagram"]["shouldShareToFeed"] is False
    yt = one("youtube", {**REEL, "title": "T"})["metadata"]["youtube"]
    assert yt["title"] == "T" and yt["privacy"] == "public" and yt["type"] == "short" and yt["categoryId"] == "22"
    pin = one("pinterest", {"caption": "c", "files": ["s1.png"], "board_id": "bd", "link": "https://e.example"})
    assert pin["metadata"]["pinterest"] == {"boardServiceId": "bd", "url": "https://e.example"}
    x = one("x", {"caption": "one", "thread": ["two"], "files": ["s1.png"]})
    assert x["metadata"]["twitter"]["thread"] == [{"text": "one", "assets": [{"image": {"id": "a2"}}]}, {"text": "two", "assets": []}]
    assert one("facebook", {**REEL, "first_comment": "c"})["metadata"]["facebook"] == {"type": "reel", "annotations": []}
    assert one("facebook", {"caption": "c", "first_comment": "d"})["metadata"]["facebook"]["firstComment"] == "d"
    assert "metadata" not in one("linkedin", {"caption": "c"})


@pytest.mark.parametrize("channel,c,why", [
    ("tiktok", {"caption": "c"}, "picture or a video"), ("youtube", REEL, "needs a title"),
    ("youtube", {**REEL, "title": "a<b"}, "< or >"), ("youtube", {**REEL, "title": "t" * 101}, "longer than 100"),
    ("youtube", {"caption": "c", "title": "t", "files": ["s1.png"]}, "exactly one video"),
    ("pinterest", {"caption": "c", "files": ["s1.png"]}, "needs a board"),
    ("tiktok", {"caption": "c", "files": ["r.mp4", "s1.png"]}, "one video, or pictures"),
    ("instagram", {"caption": "c", "files": ["a.pdf"]}, "LinkedIn only"), ("x", {"caption": " "}, "nothing to post"),
    ("x", {"caption": "c", "files": ["a.psd"]}, "file type"), ("x", {"caption": "ok", "thread": ["ب" * 281]}, "281 characters"),
    ("tiktok", {"caption": "ب" * 2201, "files": ["r.mp4"]}, "limit is 2200"),
    ("facebook", {"caption": "c", "thread": ["d"]}, "threads are not possible")])
def test_posts_that_would_fail_are_stopped_with_a_reason(channel, c, why):
    assert why in one(channel, c)


def test_snapchat_stays_in_the_post_pack():
    out = bp.plan(pack({"snapchat": REEL}), NOW)
    assert not out["calls"] and "post pack" in out["skipped"][0]["why"]


def test_lengths_are_counted_like_buffer():
    assert bp.length("🍰", "tiktok") == 2 and bp.length("🍰", "threads") == 1 and bp.length("🍰", "x") == 2
    assert bp.length("👩‍🍳", "x") == 2 and bp.length("سلام", "x") == 4
    assert bp.length("https://example.com/" + "a" * 90, "x") == 23
    assert bp.length("a\nb", "instagram") == 4 and bp.length("a\nb", "facebook") == 3


def test_sent_is_not_live():
    sent = {"id": "p", "status": "sent", "text": "كيكة", "externalLink": "https://t.example/1", "schedulingType": "automatic"}
    v = bp.verify(sent, "كيكة")
    assert v["live"] is None and "open the link" in v["why"] and v["caption_ok"] is True
    assert bp.verify({**sent, "text": ""}, "كيكة")["caption_ok"] is False
    assert "no link" in bp.verify({**sent, "externalLink": None})["why"]
    assert bp.verify({**sent, "schedulingType": "notification"})["live"] == "waiting_user"
    assert bp.verify({"status": "draft"})["live"] == "waiting_user"
    assert bp.verify({"status": "scheduled"})["live"] is None
    failed = bp.verify({"status": "error", "error": {"message": "Reconnect TikTok"}})
    assert failed["live"] == "failed" and failed["why"] == "Reconnect TikTok"


def test_cli(tmp_path, capsys):
    p = tmp_path / "pack.json"
    p.write_text(json.dumps(pack({"tiktok": REEL}, approved=False)), encoding="utf-8")
    assert bp.main(["plan", str(p), "--now", "2026-12-24T12:00:00Z"]) == 1
    assert "not approved" in json.loads(capsys.readouterr().out)["error"]
    p.write_text(json.dumps(pack({"tiktok": REEL})), encoding="utf-8")
    assert bp.main(["plan", str(p), "--now", "2026-12-24T12:00:00Z"]) == 0
    assert json.loads(capsys.readouterr().out)["ready"] is True
