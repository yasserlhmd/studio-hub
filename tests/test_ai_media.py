"""AI media: free-first routing, fallbacks, records, motion, and the QA AI label checks."""
import base64
import io
import json
import subprocess
import sys
from pathlib import Path

import pytest
from PIL import Image

import ai_media as am
from conftest import needs_ffmpeg

ROOT = Path(__file__).resolve().parents[1]
S = ROOT / "skills"
FX = Path(__file__).parent / "fixtures"


def png(w=1024, h=1024, color=(180, 95, 22)):
    b = io.BytesIO()
    Image.new("RGB", (w, h), color).save(b, "PNG")
    return b.getvalue()


class FakeResp(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def test_auto_falls_through_to_next_free_route(tmp_path):
    calls = []

    def down(p, w, h, s, opener=None, env=None):
        calls.append("cloudflare")
        raise am.Unavailable("over the free allowance")

    def ok(p, w, h, s, opener=None, env=None):
        calls.append("hf")
        assert "no text" in p and "no logos" in p  # style guard added to every prompt
        return png(832, 1024)

    res = am.make_images("lentil bowl", "1080x1350", tmp_path, providers={"cloudflare": down, "hf": ok, "pollinations": down}, seed=7)
    assert calls == ["cloudflare", "hf"] and len(res["made"]) == 1 and not res["free_exhausted"]
    rec = json.loads((tmp_path / "ai-01.png.ai.json").read_text())
    assert rec["provider"] == "hf" and rec["ai_generated"] and rec["cost_usd"] == 0 and "Apache-2.0" in rec["licence"]
    assert Image.open(tmp_path / "ai-01.png").size == (1080, 1350)
    assert rec["upscale"] == pytest.approx(1.32, abs=0.01)


def test_all_free_routes_down_reports_exhausted(tmp_path):
    def down(*a, **k):
        raise am.Unavailable("quota")
    res = am.make_images("x", "1080x1080", tmp_path, providers={k: down for k in am.ORDER})
    assert res["made"] == [] and res["free_exhausted"] and len(res["skipped"]) == 3


def test_cloudflare_needs_keys_and_parses_base64():
    with pytest.raises(am.Unavailable):
        am.gen_cloudflare("x", 1080, 1350, None, env={})
    sent = {}

    def opener(req, timeout=0):
        sent["url"], sent["auth"], sent["body"] = req.full_url, req.headers.get("Authorization"), json.loads(req.data)
        return FakeResp(json.dumps({"success": True, "result": {"image": base64.b64encode(png()).decode()}}).encode())

    data = am.gen_cloudflare("bowl", 1080, 1350, 3, opener=opener, env={"CF_ACCOUNT_ID": "acc", "CF_API_TOKEN": "tok"})
    assert data[:8] == b"\x89PNG\r\n\x1a\n"
    assert "/accounts/acc/ai/run/@cf/black-forest-labs/flux-1-schnell" in sent["url"] and sent["auth"] == "Bearer tok"
    assert sent["body"]["steps"] == 4 and sent["body"]["seed"] == 3


def test_pollinations_no_key_and_token_urls():
    seen = []

    def opener(req, timeout=0):
        seen.append(req.full_url)
        return FakeResp(png())

    am.gen_pollinations("a bowl", 1080, 1350, 5, opener=opener, env={})
    am.gen_pollinations("a bowl", 1080, 1350, 5, opener=opener, env={"POLLINATIONS_TOKEN": "k"})
    assert seen[0].startswith("https://image.pollinations.ai/prompt/a%20bowl?") and "seed=5" in seen[0] and "key=" not in seen[0]
    assert seen[1].startswith("https://gen.pollinations.ai/image/") and "key=k" in seen[1]

    def html(req, timeout=0):
        return FakeResp(b"<html>busy</html>")
    with pytest.raises(am.Unavailable):
        am.gen_pollinations("x", 512, 512, None, opener=html, env={})


def test_network_errors_become_unavailable():
    import urllib.error

    def boom(req, timeout=0):
        raise urllib.error.URLError("proxy refused")
    with pytest.raises(am.Unavailable):
        am.gen_pollinations("x", 512, 512, None, opener=boom, env={})


def test_hf_route_uses_space_and_reads_file(tmp_path):
    out = tmp_path / "gen.webp"
    Image.new("RGB", (832, 1024), "white").save(out, "WEBP")
    got = {}

    class FakeClient:
        def __init__(self, space, **kw):
            got["space"] = space

        def predict(self, **kw):
            got.update(kw)
            return (str(out), 1)

    data = am.gen_hf("bowl", 1080, 1350, None, env={}, _client=FakeClient)
    assert data[:4] == b"RIFF" and got["space"] == "black-forest-labs/FLUX.1-schnell" and got["api_name"] == "/infer"
    assert got["width"] % 32 == 0 and got["height"] % 32 == 0 and max(got["width"], got["height"]) <= 1024 and got["randomize_seed"]


def test_status_lists_free_routes():
    st = am.status(env={})
    assert set(st) == {"cloudflare", "hf", "pollinations", "animate"} and st["pollinations"]["ready"] and not st["cloudflare"]["ready"]


@needs_ffmpeg
def test_animate_makes_vertical_clip_with_audio(tmp_path):
    still = tmp_path / "s.png"
    Image.new("RGB", (1080, 1350), (61, 107, 79)).save(still)
    (tmp_path / "s.png.ai.json").write_text(json.dumps({"provider": "hf", "prompt": "bowl", "ai_generated": True}))
    rec = am.animate(still, tmp_path / "c.mp4", dur=2, size="1080x1920", move="in")
    pr = json.loads(subprocess.run(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", str(tmp_path / "c.mp4")], capture_output=True, text=True).stdout)
    v = next(s for s in pr["streams"] if s["codec_type"] == "video")
    assert (v["width"], v["height"]) == (1080, 1920) and any(s["codec_type"] == "audio" for s in pr["streams"])
    assert rec["ai_generated"] and rec["still_provider"] == "hf"
    plain = am.animate(_plain(tmp_path), tmp_path / "p.mp4", dur=1)
    assert plain["ai_generated"] is False  # the user's own photo in motion is not AI media


def _plain(tmp_path):
    p = tmp_path / "own.png"
    Image.new("RGB", (800, 800), "white").save(p)
    return p


@needs_ffmpeg
def test_hf_video_is_fitted_to_delivery_size(tmp_path):
    raw = tmp_path / "raw.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "color=c=#b45f16:s=672x832:d=2:r=16", "-c:v", "libx264", "-pix_fmt", "yuv420p", str(raw)], check=True)

    class FakeClient:
        def __init__(self, space, **kw):
            assert space == "zerogpu-aoti/wan2-2-fp8da-aoti-faster"

        def predict(self, **kw):
            assert kw["api_name"] == "/generate_video" and kw["prompt"] == "steam rises"
            return (str(raw), 42)

    still = tmp_path / "s.png"
    Image.new("RGB", (832, 1024), "white").save(still)
    rec = am.video(still, "steam rises", tmp_path / "clip.mp4", dur=2, size="1080x1920", env={}, _client=FakeClient)
    pr = json.loads(subprocess.run(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", str(tmp_path / "clip.mp4")], capture_output=True, text=True).stdout)
    v = next(s for s in pr["streams"] if s["codec_type"] == "video")
    assert (v["width"], v["height"]) == (1080, 1920) and v["r_frame_rate"] == "30/1" and rec["provider"] == "hf-video"


# ---------- QA ----------
@pytest.fixture(scope="module")
def pack(tmp_path_factory):
    pytest.importorskip("playwright")
    out = tmp_path_factory.mktemp("aipack")
    subprocess.run([sys.executable, S / "production/scripts/render.py", "--spec", FX / "design.json", "--out", out], check=True, capture_output=True)
    return out


def _qa(tmp_path, pack, design, brief):
    (tmp_path / "d.json").write_text(json.dumps(design, ensure_ascii=False))
    (tmp_path / "b.json").write_text(json.dumps(brief, ensure_ascii=False))
    rep = tmp_path / "r.json"
    subprocess.run([sys.executable, S / "qa/scripts/qa.py", "--design", tmp_path / "d.json", "--brief", tmp_path / "b.json", "--pack", pack, "--report", rep], capture_output=True)
    return {c["id"]: c["status"] for c in json.loads(rep.read_text())["checks"]}


@needs_ffmpeg
def test_qa_ai_label_soft_draft_and_noncommercial(pack, tmp_path):
    d = json.loads((FX / "design.json").read_text())
    b = json.loads((FX / "brief.json").read_text())
    s0 = _qa(tmp_path, pack, d, b)
    assert "AI-1" not in s0  # no AI media, no AI checks
    d["sets"][0]["items"][1].update({"photo": "ai/ai-01.png", "photo_source": "ai", "photo_license": "FLUX.1 schnell, Apache-2.0", "photo_credit": "AI image, FLUX.1 schnell"})
    (pack / "ai").mkdir(exist_ok=True)
    (pack / "ai" / "ai-01.png.ai.json").write_text(json.dumps({"ai_generated": True, "file": "ai-01.png", "upscale": 1.6, "licence": "FLUX.1 schnell, Apache-2.0", "model": "flux", "cost_usd": 0}))
    s = _qa(tmp_path, pack, d, b)
    assert s["AI-1"] == "fail" and s["AI-2"] == "warn" and s["LIC-2"] == "pass" and "AI-3" not in s
    d["texts"]["how-to-post.txt"] = d["texts"].get("how-to-post.txt", "") + "\n5. Turn on the AI label (Advanced settings, AI info)."
    b.setdefault("why", {})["motive_primary"] = "sell"
    (pack / "ai" / "ai-02.png.ai.json").write_text(json.dumps({"ai_generated": True, "file": "ai-02.png", "licence": "FLUX.1 dev, non-commercial", "model": "FLUX.1-Krea-dev", "cost_usd": 0.03}))
    s = _qa(tmp_path, pack, d, b)
    assert s["AI-1"] == "pass" and s["AI-3"] == "fail" and s["AI-4"] == "pass"
    for f in (pack / "ai").iterdir():
        f.unlink()
    (pack / "ai").rmdir()


@needs_ffmpeg
def test_qa_cloned_voice_and_character_need_consent(pack, tmp_path):
    d = json.loads((FX / "design.json").read_text())
    b = json.loads((FX / "brief.json").read_text())
    d["texts"]["how-to-post.txt"] = d["texts"].get("how-to-post.txt", "") + "\n5. Turn on the AI label (AI voice and video)."
    (pack / "vo").mkdir(exist_ok=True)
    (pack / "vo" / "say.wav.ai.json").write_text(json.dumps({"ai_generated": True, "route": "chatterbox-space", "voice_sample": "s.wav"}))
    s = _qa(tmp_path, pack, d, b)
    assert s["AI-5"] == "fail" and s["AI-1"] == "pass"
    (pack / "vo" / "say.wav.ai.json").write_text(json.dumps({"ai_generated": True, "route": "chatterbox-space", "voice_sample": "s.wav", "consent": {"name": "Noor", "relation": "self"}}))
    (pack / "vo" / "talk.mp4.ai.json").write_text(json.dumps({"ai_generated": True, "route": "still-motion", "reference": "r.png", "lip_synced": False, "consent": {"name": "Noor", "relation": "self"}}))
    s = _qa(tmp_path, pack, d, b)
    assert s["AI-5"] == "pass" and s["AI-6"] == "warn"
    for f in (pack / "vo").iterdir():
        f.unlink()
    (pack / "vo").rmdir()


@needs_ffmpeg
def test_qa_speech_check_gate(pack, tmp_path):
    d = json.loads((FX / "design.json").read_text())
    b = json.loads((FX / "brief.json").read_text())
    b.setdefault("blocks", {})["voiceover"] = {"engine": "piper"}
    (pack / "vo.wav").write_bytes(b"RIFF")
    assert _qa(tmp_path, pack, d, b)["SPK-1"] == "fail"  # narration with no check
    rep = {"lines": [{"n": 1, "status": "ok"}, {"n": 2, "status": "mismatch"}]}
    (pack / "vo.speech.json").write_text(json.dumps(rep))
    assert _qa(tmp_path, pack, d, b)["SPK-1"] == "fail"
    rep["lines"][1]["accepted"] = True
    (pack / "vo.speech.json").write_text(json.dumps(rep))
    assert _qa(tmp_path, pack, d, b)["SPK-1"] == "pass"
    (pack / "vo.wav").unlink()
    (pack / "vo.speech.json").unlink()


@needs_ffmpeg
def test_qa_audio_loudness_silence_and_broken_file(pack, tmp_path):
    d = json.loads((FX / "design.json").read_text())
    b = json.loads((FX / "brief.json").read_text())
    b.setdefault("format", {}).pop("sound", None)
    loud = pack / "loud-reel.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "color=c=black:s=1080x1920:d=2", "-f", "lavfi", "-i",
                    "sine=frequency=440:duration=2", "-af", "volume=12", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac",
                    "-shortest", str(loud)], check=True)
    s = _qa(tmp_path, pack, d, b)
    assert s["AUD-1"] == "fail"  # clipping
    mute = pack / "mute-reel.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "color=c=black:s=1080x1920:d=2", "-c:v", "libx264",
                    "-pix_fmt", "yuv420p", str(mute)], check=True)
    loud.unlink()
    assert _qa(tmp_path, pack, d, b)["SPEC-5"] == "fail"
    b["format"]["sound"] = "in_app"
    assert _qa(tmp_path, pack, d, b)["SPEC-5"] == "warn"
    data = mute.read_bytes()
    mute.write_bytes(data[: len(data) // 2])
    assert _qa(tmp_path, pack, d, b)["SPEC-7"] == "fail"
    mute.unlink()
