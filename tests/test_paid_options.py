"""Paid boosts: optional, suggested only on triggers, never spent without a yes or the cap."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills" / "production" / "scripts"))
sys.path.insert(0, str(ROOT / "skills" / "captions" / "scripts"))
sys.path.insert(0, str(ROOT / "skills" / "voice-lab" / "scripts"))

import advisor as A  # noqa: E402
import captions as C  # noqa: E402
import paid_fal as F  # noqa: E402


def test_catalog_is_complete():
    cat = A.catalog()
    ids = {p["id"] for p in cat["processes"]}
    assert {"captions", "voice", "talking_character", "ai_image", "ai_video", "clipper", "posting",
            "analytics", "music", "stock", "design", "gpu", "translation"} <= ids
    for p in cat["processes"]:
        assert p["free"] and p["why"] and p["triggers"]
        assert p["paid"]["source"].startswith("https://") and p["paid"]["price"]
        assert chr(0x2014) not in json.dumps(p, ensure_ascii=False)


def test_suggest_only_on_trigger(monkeypatch):
    monkeypatch.setenv("CS_PAID", "ask")
    assert A.suggest("captions", ["unrelated"]) is None
    s = A.suggest("captions", ["no_script_and_dialect_errors"])
    assert s["suggest"].startswith("ElevenLabs") and "$" in s["ask"] and s["free_now"]
    assert A.suggest("captions", ["no_script_and_dialect_errors"], declined=["captions"]) is None
    monkeypatch.setenv("CS_PAID", "off")
    assert A.suggest("captions", ["no_script_and_dialect_errors"]) is None


def test_cap_and_ledger(tmp_path, monkeypatch):
    led = tmp_path / "spend.json"
    monkeypatch.setenv("CS_MONTHLY_CAP", "1")
    monkeypatch.setenv("CS_PAID", "on")
    assert A.allowed(0.5, led)["run_without_asking"]
    A.add_spend(0.8, "test", "bakery", led)
    st = A.allowed(0.5, led)
    assert not st["run_without_asking"] and st["ask_first"] and st["left"] == 0.2
    monkeypatch.setenv("CS_PAID", "ask")
    assert A.allowed(0.01, led)["ask_first"]


def test_fal_quote_without_yes_spends_nothing(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("CS_HOME", str(tmp_path))
    ref = tmp_path / "r.png"
    ref.write_bytes(b"png")
    monkeypatch.setattr(sys, "argv", ["paid_fal.py", "image", "--ref", str(ref), "--prompt", "cafe", "--out", str(tmp_path / "o")])
    F.main()
    out = json.loads(capsys.readouterr().out)
    assert out["status"].startswith("quote only") and out["estimated_usd"] == 0.04
    assert not (tmp_path / "o").exists()


def test_fal_queue_flow():
    calls = []

    def http(url, key, body=None, method="GET"):
        calls.append((method, url))
        if method == "POST":
            return {"status_url": "s", "response_url": "r"}
        if url == "s":
            return {"status": "COMPLETED"} if len(calls) > 2 else {"status": "IN_QUEUE"}
        return {"images": [{"url": "https://fal.media/x.png"}]}
    res = F.run("fal-ai/nano-banana/edit", {"prompt": "p"}, "k", http=http, sleep=lambda s: None)
    assert F.first_url(res) == "https://fal.media/x.png"
    assert calls[0] == ("POST", "https://queue.fal.run/fal-ai/nano-banana/edit")


def test_scribe_words_and_cost(tmp_path):
    a = tmp_path / "a.m4a"
    a.write_bytes(b"a")
    resp = {"language_code": "ara", "words": [
        {"text": "هلا", "start": 0.1, "end": 0.4, "type": "word"}, {"text": " ", "start": 0.4, "end": 0.5, "type": "spacing"},
        {"text": "والله.", "start": 0.5, "end": 1.0, "type": "word", "logprob": -0.1},
        {"text": "قهوة", "start": 1.2, "end": 1.6, "type": "word"}]}
    sent = {}

    def post(body, ctype):
        sent["body"] = body
        return resp
    d = C.transcribe_scribe("x", "ar", ["قهوة"], _post=post, _audio=lambda p, n: [(a, 0)])
    assert d["engine"] == "scribe" and len(d["segments"]) == 2
    assert [w["word"] for w in C.all_words(d)] == ["هلا", "والله.", "قهوة"]
    assert b"scribe_v2" in sent["body"] and "قهوة".encode() in sent["body"]
    assert d["cost_usd"] < 0.01


def test_paid_voice_route_records_name(tmp_path, monkeypatch):
    import voicelab as V
    monkeypatch.setattr(V, "get_consent", lambda p: {"name": "Me", "relation": "self", "date": "2026-12-05"})
    monkeypatch.setattr(V, "load_notes", lambda p: {})
    got = {}
    monkeypatch.setattr(V, "record", lambda out, **k: got.update(k))

    def fake(text, voice, lang, out):
        V.ff("-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono", "-t", "0.3", out)
        return "elevenlabs"
    fake.__name__ = "say_elevenlabs"
    monkeypatch.setattr(V, "say_elevenlabs", fake)
    res = V.say("جملة.", tmp_path / "v.wav", tmp_path / "o.wav", "me", routes=(V.say_elevenlabs,))
    assert res["route"] == "elevenlabs" and got["route"] == "elevenlabs"


def test_every_option_states_device_and_reach():
    cat = A.catalog()
    assert set(cat["device_notes"]) == set(A.DEVICES)
    for p in cat["processes"]:
        assert set(p["devices"]) == set(A.DEVICES) and all(p["devices"].values()), p["id"]
        assert p["reach"], p["id"]


def test_matrix_and_device_aware_suggestion(monkeypatch):
    monkeypatch.setenv("CS_PAID", "ask")
    m = A.matrix("phone")
    assert m["note"] and len(m["rows"]) == len(A.catalog()["processes"])
    assert all(isinstance(r["adds_on_device"], str) for r in m["rows"]) and "optional" in m["decide"]
    s = A.suggest("talking_character", ["more_than_3_clips_a_week"], device="phone")
    assert "phone" in s["adds_on_device"].lower() and s["reach"]


def test_avatar_and_scene_quotes(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("CS_HOME", str(tmp_path))
    img = tmp_path / "f.png"
    img.write_bytes(b"png")
    monkeypatch.setattr(F, "duration", lambda p: 10.0)
    aud = tmp_path / "a.wav"
    aud.write_bytes(b"wav")
    monkeypatch.setattr(sys, "argv", ["paid_fal.py", "avatar", "--image", str(img), "--audio", str(aud), "--out", str(tmp_path / "o")])
    F.main()
    q = json.loads(capsys.readouterr().out)
    assert q["status"].startswith("quote only") and q["model"].endswith("ai-avatar/v2/standard") and q["estimated_usd"] == 0.56
    monkeypatch.setattr(sys, "argv", ["paid_fal.py", "avatar", "--image", str(img), "--audio", str(aud), "--pro", "--out", str(tmp_path / "o")])
    F.main()
    assert json.loads(capsys.readouterr().out)["model"].endswith("/v2/pro")
    payload, secs = F.build("scene", type("X", (), {"prompt": "p", "image": str(img), "seconds": 20})())
    assert secs == 8 and payload["generate_audio"] and payload["duration"] == "8s"
    assert not (tmp_path / "o").exists()


def test_hedra_quote_payload_and_flow(tmp_path, monkeypatch, capsys):
    import paid_hedra as H
    monkeypatch.setenv("CS_HOME", str(tmp_path))
    img = tmp_path / "f.png"
    img.write_bytes(b"png")
    aud = tmp_path / "a.wav"
    aud.write_bytes(b"wav")
    monkeypatch.setattr(H, "duration", lambda p: 20.0)
    monkeypatch.setattr(sys, "argv", ["paid_hedra.py", "talk", "--image", str(img), "--audio", str(aud), "--out", str(tmp_path / "o")])
    H.main()
    q = json.loads(capsys.readouterr().out)
    assert q["status"].startswith("quote only") and q["estimated_usd"] == 1.0
    ref = {"source": "url", "url": "u"}
    two = H.payload(ref, [ref, ref], [[0.3, 0.4], [0.7, 0.4]], "", "9:16", "720p")
    assert isinstance(two["input"]["audio"], list) and len(two["input"]["bounding_box_target"]) == 2
    try:
        H.payload(ref, [ref, ref], [], "", "9:16", "720p")
        assert False
    except ValueError:
        pass
    calls = []

    def http(url, key, body=None, method="GET", raw=None, ctype=None):
        calls.append(url)
        if method == "POST" and url.endswith("/files"):
            return {"url": "https://h/file"}
        if method == "POST":
            return {"job_id": "j1", "status_url": "s", "result_url": "r"}
        if url == "s":
            return {"status": "COMPLETED"}
        return {"outputs": [{"url": "https://h/out.mp4"}]}
    assert H.upload(img, "k", http=http) == {"source": "url", "url": "https://h/file"}
    assert H.run({"input": {}}, "k", http=http, sleep=lambda s: None) == "https://h/out.mp4"
    assert calls[1] == "https://api.hedra.com/v3/models/hedra-character-3"


def test_talking_chain_has_paid_options_first():
    sys.path.insert(0, str(ROOT / "install"))
    import route as R
    job = next(j for j in R.load()["jobs"] if j["id"] == "talking_character")
    ids = [c["id"] for c in job["chain"]]
    assert ids[:6] == ["hedra_connector", "hedra", "kling_avatar", "higgsfield", "heygen", "veo_scene"]
    inv = R.inventory({"env": []})
    inv["env"] = []
    assert R.route(job, inv)["use"]["id"] in ("code_puppet", "moving_still")
    inv["env"] = ["FAL_KEY"]
    assert R.route(job, inv)["use"]["id"] == "kling_avatar"


def test_fish_route_and_licence(tmp_path, monkeypatch):
    sys.path.insert(0, str(ROOT / "skills" / "voice-lab" / "scripts"))
    import voicelab as V
    monkeypatch.delenv("FISH_API_KEY", raising=False)
    try:
        V.say_fish("هلا", None, "ar", tmp_path / "x.wav")
        assert False
    except V.Unavailable as e:
        assert "FISH_API_KEY" in str(e)
    sent = {}
    monkeypatch.setattr(V, "ff", lambda *a: Path(a[-1]).write_bytes(b"wav"))

    def post(b):
        sent.update(json.loads(b))
        return b"mp3"
    assert V.say_fish("هلا والله", None, "ar", tmp_path / "x.wav", _post=post) == "fish"
    assert sent["text"] == "هلا والله" and sent["format"] == "mp3"
    monkeypatch.delenv("FISH_PLAN", raising=False)
    assert V.fish_commercial() is False
    monkeypatch.setenv("FISH_PLAN", "paid")
    assert V.fish_commercial() is True


def test_handoff_pack_and_record(tmp_path):
    sys.path.insert(0, str(ROOT / "skills" / "ai-media" / "scripts"))
    import handoff as HO
    p = HO.pack("flow", "video", "a calm kitchen at dawn", "9:16", 8)
    assert p["model"] == "Veo 3.1" and p["tier"] == "free_key" and any("8 seconds" in s for s in p["steps"])
    try:
        HO.pack("chatgpt", "video", "x")
        assert False
    except ValueError:
        pass
    f = tmp_path / "clip.mp4"
    f.write_bytes(b"v")
    r = HO.record(f, "higgsfield", "video", "x")
    assert r["ai_generated"] and r["commercial_ok"] is False and (tmp_path / "clip.mp4.ai.json").exists()
    assert HO.record(f, "flow", "video", "x")["commercial_ok"] is True
    assert chr(0x2014) not in json.dumps(HO.APPS, ensure_ascii=False)


def test_new_routes_in_chain():
    sys.path.insert(0, str(ROOT / "install"))
    import route as R
    jobs = {j["id"]: j for j in R.load()["jobs"]}
    inv = R.inventory({})
    inv["env"], inv["accounts"] = [], ["google_flow"]
    assert R.route(jobs["ai_video"], inv)["use"]["id"] == "google_flow"
    inv["env"] = ["FISH_API_KEY"]
    assert R.route(jobs["voiceover"], inv)["use"]["id"] == "fish"
    assert R.route(jobs["voice_clone"], inv)["use"]["id"] != "fish"
    inv["env"] = ["FISH_API_KEY", "FISH_VOICE_ID"]
    assert R.route(jobs["voice_clone"], inv)["use"]["id"] == "fish"
