"""End-to-end: design spec -> render -> QA; documents; repurpose; footage check; assemble; metrics."""
import json
import subprocess
import sys
from pathlib import Path

import pytest
from conftest import make_video, needs_ffmpeg

ROOT = Path(__file__).resolve().parents[1]
S = ROOT / "skills"
FX = Path(__file__).parent / "fixtures"
pytest.importorskip("playwright")


def run(*args):
    r = subprocess.run([sys.executable, *map(str, args)], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[-1500:]
    return r


@pytest.fixture(scope="module")
def pack(tmp_path_factory):
    out = tmp_path_factory.mktemp("pack")
    run(S / "production/scripts/render.py", "--spec", FX / "design.json", "--out", out, "--video")
    return out


def test_render_makes_all_files(pack):
    d = json.loads((FX / "design.json").read_text())
    for s in d["sets"]:
        assert len(list(pack.glob(f"{s['name']}-[0-9][0-9].png"))) == len(s["items"])
        assert (pack / f"{s['name']}-preview.jpg").exists()
    assert list(pack.glob("*.zip"))


@needs_ffmpeg
def test_qa_passes_on_good_pack(pack, tmp_path):
    rep = tmp_path / "qa.json"
    run(S / "qa/scripts/qa.py", "--design", FX / "design.json", "--brief", FX / "brief.json", "--pack", pack, "--visual", FX / "visual.json", "--report", rep)
    r = json.loads(rep.read_text())
    fails = [c for c in r["checks"] if c["status"] == "fail"]
    assert fails == [], fails


@needs_ffmpeg
def test_qa_catches_planted_problems(pack, tmp_path):
    bad = tmp_path / "bad"
    bad.mkdir()
    for f in pack.iterdir():
        (bad / f.name).write_bytes(f.read_bytes())
    d = json.loads((FX / "design.json").read_text())
    d["texts"] = {k: v + " " + chr(0x2014) + " " + "x" * 2300 if "caption" in k else v for k, v in (d.get("texts") or {}).items()}
    d["sets"][0]["items"][0]["body_size"] = 18
    (tmp_path / "d.json").write_text(json.dumps(d, ensure_ascii=False))
    (bad / "carousel-02.png").unlink()
    make_video(bad / "wrong-reel.mp4", 1280, 720, dur=2)
    rep = tmp_path / "qa.json"
    subprocess.run([sys.executable, S / "qa/scripts/qa.py", "--design", tmp_path / "d.json", "--brief", FX / "brief.json", "--pack", bad, "--report", rep], capture_output=True)
    ids = {c["id"] for c in json.loads(rep.read_text())["checks"] if c["status"] == "fail"}
    assert {"SPEC-0", "SPEC-3", "ACC-3"} <= ids


def test_documents(tmp_path):
    run(S / "production/scripts/render_doc.py", "--spec", FX / "guide.json", "--out", tmp_path)
    run(S / "production/scripts/render_doc.py", "--spec", FX / "deck.json", "--out", tmp_path)
    assert list(tmp_path.glob("*.pdf")) and list(tmp_path.glob("*.pptx"))


@needs_ffmpeg
def test_repurpose_builds_pdf_and_landscape_fits(tmp_path):
    r = run(S / "repurpose/scripts/repurpose.py", "--design", FX / "design.json", "--from", "carousel", "--targets", "reel_video,landscape,pdf", "--out", tmp_path)
    assert "WARNING overflow" not in r.stderr
    assert (tmp_path / "carousel.pdf").exists() and (tmp_path / "carousel-reel.mp4").exists()


@needs_ffmpeg
def test_footage_check_flags_dark_quiet_lowres(tmp_path):
    clips = tmp_path / "clips"
    clips.mkdir()
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "color=c=black:s=640x360:d=2", "-f", "lavfi", "-i", "sine=f=200:d=2",
                    "-af", "volume=0.01", "-shortest", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", str(clips / "dark.mp4")], check=True)
    run(S / "shotlist/scripts/footage_check.py", "--in", clips, "--out", tmp_path / "fc")
    issues = " ".join(json.loads((tmp_path / "fc/footage-report.json").read_text())[0]["issues"])
    assert "dark" in issues and "quiet" in issues and "low resolution" in issues


@needs_ffmpeg
def test_assemble(tmp_path):
    clip = make_video(tmp_path / "c.mp4", dur=3)
    d = json.loads((FX / "design.json").read_text())
    edit = {"name": "t", "brand": d["brand"], "canvas": {"w": 1080, "h": 1920}, "fps": 30,
            "clips": [{"file": str(clip), "in": 0.2, "out": 2.5, "fit": "cover"}],
            "overlays": [{"text": "مو كل نباتي صحي", "start": 0, "end": 2, "style": "hook", "position": "top"}],
            "audio": {"music": None, "target_lufs": -14}}
    (tmp_path / "e.json").write_text(json.dumps(edit, ensure_ascii=False))
    out = json.loads(run(S / "production/scripts/assemble.py", "--edit", tmp_path / "e.json", "--out", tmp_path / "o").stdout.strip().splitlines()[-1])
    assert Path(out["video"]).exists() or (tmp_path / "o" / "t.mp4").exists()


def test_metrics_baseline_and_verdict(tmp_path):
    (tmp_path / "p.json").write_text(json.dumps({"brief_id": "b", "motive": "teach", "checkpoint": "7d", "channels": {"instagram": {"reach": 5000, "saves": 120, "shares": 40, "likes": 300}}}))
    (tmp_path / "h.json").write_text(json.dumps([{"brief_id": f"h{i}", "checkpoint": "7d", "channels": {"instagram": {"reach": 4000, "saves": 40, "shares": 10, "likes": 200}}} for i in range(3)]))
    r = json.loads(run(S / "analytics/scripts/metrics.py", "--post", tmp_path / "p.json", "--history", tmp_path / "h.json").stdout)
    p = r["channels"]["instagram"]["primary"]
    assert p["metric"] == "save_rate" and p["ratio"] > 2 and p["verdict"] == "above your usual"


def _qa(tmp_path, pack, design, brief):
    (tmp_path / "d.json").write_text(json.dumps(design, ensure_ascii=False))
    (tmp_path / "b.json").write_text(json.dumps(brief, ensure_ascii=False))
    rep = tmp_path / "r.json"
    subprocess.run([sys.executable, S / "qa/scripts/qa.py", "--design", tmp_path / "d.json", "--brief", tmp_path / "b.json", "--pack", pack, "--report", rep], capture_output=True)
    return {c["id"]: c["status"] for c in json.loads(rep.read_text())["checks"]}


def test_qa_disclosure_credits_and_voice(pack, tmp_path):
    d = json.loads((FX / "design.json").read_text())
    b = json.loads((FX / "brief.json").read_text())
    b.setdefault("blocks", {})["collab"] = {"pay": {"kind": "gifted"}}
    s = _qa(tmp_path, pack, d, b)
    assert s["GRD-3"] == "fail"
    d["texts"] = {k: ("إعلان | " + v if "caption" in k or "thread" in k else v) for k, v in d["texts"].items()}
    d["sets"][0]["items"][1].update({"photo": str(FX / "product.html"), "photo_source": "openverse", "photo_license": "by", "photo_credit": '"Lentils" by Ana Lopez, CC BY 4.0, via Openverse: https://x'})
    s = _qa(tmp_path, pack, d, b)
    assert s["GRD-3"] == "pass" and s["LIC-2"] == "fail"  # creator not credited yet
    d["texts"]["instagram-caption.txt"] += "\nPhoto: Ana Lopez (CC BY)"
    b["blocks"]["voiceover"] = {"draft_voice": True}
    s = _qa(tmp_path, pack, d, b)
    assert s["LIC-2"] == "pass" and s["LIC-3"] == "fail"
