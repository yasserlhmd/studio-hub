"""Free routes that replace the tight limits: Groq Whisper, Kaggle GPU, Arabic caption fixes."""
import json
import sys
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills" / "captions" / "scripts"))
sys.path.insert(0, str(ROOT / "skills" / "production" / "scripts"))

import captions as C  # noqa: E402
import gpu_kaggle as K  # noqa: E402


# ---------------------------------------------------------------- Arabic caption layout
def test_rtl_punct_moves_marks_to_reading_side():
    assert C.rtl_punct("الهيل.") == ".الهيل"
    assert C.rtl_punct("شي:") == ":شي"
    assert C.rtl_punct("صح؟") == "؟صح"
    assert C.rtl_punct("قهوة") == "قهوة"
    assert C.rtl_punct("(قهوة)") == "(قهوة)"


def test_karaoke_arabic_line_has_punct_on_left_and_words_reversed():
    data = {"segments": [{"start": 0, "end": 2, "text": "", "words": [
        {"start": 0.0, "end": 0.5, "word": "قهوة", "p": 1},
        {"start": 0.5, "end": 1.0, "word": "مع", "p": 1},
        {"start": 1.0, "end": 1.6, "word": "الهيل.", "p": 1}]}]}
    ass = C.to_ass(data, style="karaoke")
    line = [ln for ln in ass.splitlines() if ln.startswith("Dialogue")][0]
    text = line.rsplit(",,", 1)[1]
    plain = text.replace(C.LRM, "")
    first = plain.find(".الهيل")
    assert first != -1, plain
    assert first < plain.find("مع") < plain.find("قهوة")  # drawn left to right: last word first


def test_english_untouched():
    assert C.to_ass({"segments": [{"start": 0, "end": 1, "text": "", "words": [
        {"start": 0, "end": 1, "word": "Hello.", "p": 1}]}]}, style="clean").count("Hello.") == 1


# ---------------------------------------------------------------- Groq Whisper
def _fake_groq(calls):
    def post(body, ctype):
        calls.append((body, ctype))
        n = len(calls) - 1
        return {"language": "arabic", "duration": 4.0,
                "segments": [{"start": 0.0, "end": 4.0, "text": "هلا والله"}],
                "words": [{"word": "هلا", "start": 0.2, "end": 0.6}, {"word": " والله", "start": 0.7, "end": 1.1 + n}]}
    return post


def test_groq_transcribe_offsets_parts_and_sends_fields(tmp_path):
    a, b = tmp_path / "p0.m4a", tmp_path / "p1.m4a"
    a.write_bytes(b"x" * 10)
    b.write_bytes(b"y" * 10)
    calls = []
    out = C.transcribe_groq("talk.mp4", "ar", prompt="قهوة عربية", _post=_fake_groq(calls),
                            _chunks=lambda p: [(a, 0), (b, 600)])
    assert out["engine"] == "groq" and len(calls) == 2
    words = C.all_words(out)
    assert [w["word"] for w in words] == ["هلا", "والله", "هلا", "والله"]
    assert words[2]["start"] == 600.2
    body = calls[0][0]
    assert b'name="timestamp_granularities[]"\r\n\r\nword' in body
    assert b'name="language"\r\n\r\nar' in body
    assert "قهوة".encode() in body
    assert calls[0][1].startswith("multipart/form-data; boundary=")


def test_groq_rejects_large_part(tmp_path):
    big = tmp_path / "big.m4a"
    big.write_bytes(b"0" * (C.GROQ_MAX_BYTES + 1))
    try:
        C.transcribe_groq("x", _post=lambda *a: {}, _chunks=lambda p: [(big, 0)])
    except C.Unavailable:
        return
    raise AssertionError("expected Unavailable")


def test_transcribe_any_without_key_uses_local(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    monkeypatch.setattr(C, "transcribe", lambda *a, **k: {"segments": []})
    assert C.transcribe_any("x.mp4")["engine"] == "local"


def test_transcribe_any_falls_back_when_groq_fails(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "test-not-a-key")

    def boom(*a, **k):
        raise C.Unavailable("down")
    monkeypatch.setattr(C, "transcribe_groq", boom)
    monkeypatch.setattr(C, "transcribe", lambda *a, **k: {"segments": []})
    assert C.transcribe_any("x.mp4", engine="auto")["engine"] == "local"


def test_groq_words_without_segments():
    segs = C.groq_to_words({"text": "hi there", "words": [{"word": "hi", "start": 0, "end": 0.3}]})
    assert segs[0]["words"][0]["word"] == "hi"


# ---------------------------------------------------------------- Kaggle GPU runner
def test_kaggle_build_writes_private_gpu_notebook(tmp_path):
    src = tmp_path / "talk.MP4"
    src.write_bytes(b"v")
    data, code, kid = K.build("asr", {"input": src}, {"lang": "ar"}, "someone", tmp_path / "w")
    meta = json.loads((code / "kernel-metadata.json").read_text())
    assert kid == "someone/content-studio-asr"
    assert meta["is_private"] and meta["enable_gpu"] and meta["enable_internet"]
    assert meta["dataset_sources"] == ["someone/content-studio-inputs"]
    job = json.loads((data / "job.json").read_text())
    assert job["input"] == "input.mp4" and job["lang"] == "ar"
    assert (data / "input.mp4").exists()
    ds = json.loads((data / "dataset-metadata.json").read_text())
    assert ds["id"] == "someone/content-studio-inputs"
    run = (code / "run.py").read_text()
    compile(run, "run.py", "exec")
    assert "large-v3" in run


def test_every_job_script_compiles(tmp_path):
    for job in K.JOBS:
        compile(K.COMMON + K.JOBS[job], job, "exec")
        assert job in K.LICENCE


def test_kaggle_run_job_flow(tmp_path, monkeypatch):
    monkeypatch.setenv("KAGGLE_USERNAME", "someone")
    src = tmp_path / "a.wav"
    src.write_bytes(b"a")
    seen = []
    status = iter(["running", "running", "complete"])

    def runner(cmd, capture_output, text):
        seen.append(cmd[1:3])
        out = ""
        if cmd[1:3] == ["datasets", "version"]:
            return SimpleNamespace(returncode=1, stdout="", stderr="not found")
        if cmd[1:3] == ["datasets", "status"]:
            out = "ready"
        if cmd[1:3] == ["kernels", "status"]:
            out = f'someone/content-studio-convert has status "{next(status)}"'
        if cmd[1:3] == ["kernels", "output"]:
            o = Path(cmd[cmd.index("-p") + 1])
            o.mkdir(parents=True, exist_ok=True)
            (o / "result.json").write_text(json.dumps({"status": "ok"}))
        return SimpleNamespace(returncode=0, stdout=out, stderr="")

    info = K.run_job("convert", {"input": src, "voice": src}, {}, tmp_path / "out", runner=runner, sleep=lambda s: None)
    assert info["status"] == "ok" and "GPL" in info["licence"]
    assert ["datasets", "create"] in seen and ["kernels", "push"] in seen
    assert seen.index(["kernels", "push"]) < seen.index(["kernels", "output"])


def test_kaggle_error_status_is_reported():
    def runner(cmd, capture_output, text):
        return SimpleNamespace(returncode=0, stdout='status "error"', stderr="")
    try:
        K.wait("u/k", runner, sleep=lambda s: None)
    except K.Unavailable as e:
        assert "kaggle.com/code/u/k" in str(e)
        return
    raise AssertionError


def test_kaggle_not_ready_without_account(monkeypatch, tmp_path):
    monkeypatch.delenv("KAGGLE_USERNAME", raising=False)
    monkeypatch.setenv("KAGGLE_CONFIG_DIR", str(tmp_path))
    ok, why = K.ready()
    assert not ok


def test_split_lines_keeps_sentences():
    parts = K.split_lines("جملة أولى. " * 40, limit=100)
    assert all(len(p) <= 100 for p in parts) and len(parts) > 3


def test_voicelab_falls_back_to_kaggle_for_whole_script(tmp_path, monkeypatch):
    sys.path.insert(0, str(ROOT / "skills" / "voice-lab" / "scripts"))
    import voicelab as V
    monkeypatch.setattr(V, "get_consent", lambda p: {"name": "Me", "relation": "self", "date": "2026-12-05", "online": True})
    (tmp_path / "v.wav").write_bytes(b"wav")
    monkeypatch.setattr(V, "load_notes", lambda p: {})

    def nope(*a):
        raise V.Unavailable("quota")
    got = {}

    def fake_kaggle(lines, voice, lang, out):
        got["lines"] = lines
        Path(out).write_bytes(b"wav")
        return "chatterbox-kaggle"
    monkeypatch.setattr(V, "say_space", nope)
    monkeypatch.setattr(V, "say_dialect", nope)
    monkeypatch.setattr(V, "say_local", nope)
    monkeypatch.setattr(V, "say_kaggle", fake_kaggle)
    monkeypatch.setattr(V, "record", lambda *a, **k: None)
    res = V.say("سطر أول. سطر ثاني.", tmp_path / "v.wav", tmp_path / "o.wav", "me")
    assert res["route"] == "chatterbox-kaggle" and got["lines"]


# ---------------------------------------------------------------- post fetcher, character Kaggle routes
def _fetch_mod():
    sys.path.insert(0, str(ROOT / "skills" / "source-analysis" / "scripts"))
    import fetch_post
    return fetch_post


def test_fetch_post_summary_and_video(tmp_path, monkeypatch):
    F = _fetch_mod()
    monkeypatch.setattr(F, "ytdlp_cmd", lambda: ["yt-dlp"])
    info = {"id": "1", "description": "قهوة", "uploader": "someone", "upload_date": "20261201",
            "like_count": 120, "extractor_key": "InstagramIE", "secret": "x"}

    def runner(cmd, capture_output, text):
        if "--dump-single-json" in cmd:
            return SimpleNamespace(returncode=0, stdout=json.dumps(info), stderr="")
        (tmp_path / "video.mp4").write_bytes(b"v")
        return SimpleNamespace(returncode=0, stdout="", stderr="")
    r = F.fetch("https://instagram.com/p/x", tmp_path, runner=runner)
    assert r["ok"] and r["platform"] == "instagram" and r["upload_date"] == "2026-12-01"
    assert r["like_count"] == 120 and "secret" not in r and r["video"].endswith("video.mp4")


def test_fetch_post_login_wall_asks_for_screenshots(tmp_path, monkeypatch):
    F = _fetch_mod()
    monkeypatch.setattr(F, "ytdlp_cmd", lambda: ["yt-dlp"])
    r = F.fetch("u", tmp_path, runner=lambda *a, **k: SimpleNamespace(returncode=1, stdout="", stderr="ERROR: login required, use cookies"))
    assert not r["ok"] and "login" in r["reason"] and "screenshots" in r["ask"]


def test_character_routes_include_kaggle():
    sys.path.insert(0, str(ROOT / "skills" / "character-lab" / "scripts"))
    import character as CH
    import inspect
    assert "talk_kaggle" in inspect.getsource(CH.talk)
    assert "image_kaggle" in inspect.getsource(CH.image)
    assert {"flux-klein-kaggle", "latentsync-kaggle"} <= set(CH.ROUTES)


def test_character_image_falls_back_to_kaggle(tmp_path, monkeypatch):
    sys.path.insert(0, str(ROOT / "skills" / "character-lab" / "scripts"))
    import character as CH
    monkeypatch.setattr(CH, "get_consent", lambda c: {"name": "Mira", "relation": "original"})
    monkeypatch.setattr(CH, "ref_path", lambda c, r: str(tmp_path / "ref.png"))
    monkeypatch.setattr(CH, "load", lambda c: {})
    monkeypatch.setattr(CH, "record", lambda *a, **k: None)

    def space(*a):
        raise CH.Unavailable("quota")

    def kag(src, full, out):
        Path(out).write_bytes(b"png")
        return "flux-klein-kaggle"
    out = CH.image("mira", "at a cafe", tmp_path / "o", routes=(space, kag))
    assert Path(out).exists()


def test_import_connector_transcript_nested(tmp_path):
    resp = {"successful": True, "data": {"response_data": {"language": "arabic", "duration": 2.0, "text": "هلا والله",
            "segments": [{"start": 0, "end": 2, "text": "هلا والله"}],
            "words": [{"word": "هلا", "start": 0.1, "end": 0.5}, {"word": "والله", "start": 0.6, "end": 1.0}]}}}
    d = C.import_response(resp)
    assert d["engine"] == "groq" and [w["word"] for w in C.all_words(d)] == ["هلا", "والله"]
    sc = C.import_response({"data": {"language_code": "ara", "words": [{"text": "قهوة", "start": 0, "end": 0.4, "type": "word"}]}})
    assert sc["engine"] == "scribe"


def test_space_list_matches_code_and_check_logic():
    sys.path.insert(0, str(ROOT / "install"))
    import check_spaces as S
    sys.path.insert(0, str(ROOT / "skills" / "voice-lab" / "scripts"))
    sys.path.insert(0, str(ROOT / "skills" / "character-lab" / "scripts"))
    import voicelab as V
    import character as CH
    listed = {s for s, _, _ in S.SPACES}
    used = {r["space"] for r in list(V.ROUTES.values()) + list(CH.ROUTES.values()) if r.get("space")}
    assert used <= listed, used - listed
    for routes in (V.ROUTES, CH.ROUTES):
        for r in routes.values():
            if r.get("mcp"):
                assert dict((s, m) for s, _, m in S.SPACES)[r["space"]], r["space"]
    data = {"a": {"runtime": {"stage": "RUNNING"}, "tags": ["mcp-server"]}, "b": {"runtime": {"stage": "RUNNING"}, "tags": []}}
    assert S.info("x/a", lambda u: data["a"])["mcp"] and not S.info("x/b", lambda u: data["b"])["mcp"]
    assert "Qwen/Qwen-Image-Edit" not in listed


def test_segment_only_transcript_gets_estimated_word_times():
    d = C.import_response({"data": {"language": "Arabic", "duration": 4.0, "text": "هلا والله يا جماعة",
                                    "segments": [{"start": 0.0, "end": 2.0, "text": "هلا والله"}, {"start": 2.0, "end": 4.0, "text": "يا جماعة"}]}})
    ws = C.all_words(d)
    assert [w["word"] for w in ws] == ["هلا", "والله", "يا", "جماعة"]
    assert ws[0]["start"] == 0.0 and abs(ws[1]["end"] - 2.0) < 0.01 and ws[2]["start"] == 2.0
    assert all(w.get("estimated") for w in ws)


def test_kaggle_connector_route_code_compiles_and_fetches_urls():
    for job, urls in (("asr", {"input": "https://x.hf.space/a.wav"}), ("talk", {"input": "https://x/f.mp4", "audio": "https://x/a.wav"}),
                      ("say", {"voice": "https://x/v.wav"}), ("convert", {"input": "https://x/s.wav", "voice": "https://x/v.wav"}),
                      ("image", {"input": "https://x/p.png"})):
        code, meta = K.kernel_from_urls(job, urls, {"lang": "ar", "lines": ["سطر"], "prompt": "p"}, "someone")
        compile(code, job, "exec")
        assert meta["slug"] == f"someone/content-studio-{job}" and meta["enableGpu"] and meta["isPrivate"]
        assert "urlopen" in code and urls[next(iter(urls))] in code
    try:
        K.kernel_from_urls("asr", {"input": "file:///etc/passwd"}, {})
    except ValueError:
        return
    raise AssertionError("non-https input accepted")


def test_kaggle_ready_with_new_token(monkeypatch, tmp_path):
    monkeypatch.setattr(K.shutil, "which", lambda n: "/usr/bin/kaggle")
    monkeypatch.setenv("KAGGLE_CONFIG_DIR", str(tmp_path))
    monkeypatch.delenv("KAGGLE_USERNAME", raising=False)
    monkeypatch.setenv("KAGGLE_API_TOKEN", "x")
    ok, why = K.ready()
    assert not ok and "KAGGLE_USERNAME" in why
    monkeypatch.setenv("KAGGLE_USERNAME", "someone")
    assert K.ready() == (True, "ok")
