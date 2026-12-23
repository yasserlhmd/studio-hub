"""Chain of command: one doer per job, most capable available first, a free fallback always."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "install"))
import route as rt  # noqa: E402

DATA = rt.load()


def inv(**k):
    base = {"tools": [], "toolkits": [], "env": [], "types": [], "skills": [], "paid": [], "paid_mode": "ask"}
    base.update(k)
    i = rt.inventory(base)
    i["env"] = list(k.get("env", []))  # ignore the test machine's environment
    return i


def pick(job, i):
    return rt.route(next(j for j in DATA["jobs"] if j["id"] == job), i)["use"]["id"]


def test_catalog_is_valid():
    assert rt.check(DATA) == []
    assert len(DATA["jobs"]) >= 35


def test_nothing_connected_falls_to_free_that_always_works():
    i = inv()
    for j in DATA["jobs"]:
        r = rt.route(j, i)
        assert r["use"] is not None, j["id"]
        assert r["use"]["tier"] == "free"


def test_free_key_beats_free_and_paid_beats_both():
    assert pick("captions", inv()) == "whisper_local"
    assert pick("captions", inv(toolkits=["groqcloud"])) == "groq"
    assert pick("captions", inv(toolkits=["groqcloud"], env=["ELEVENLABS_API_KEY"])) == "scribe"


def test_paid_off_skips_paid():
    assert pick("captions", inv(toolkits=["groqcloud"], env=["ELEVENLABS_API_KEY"], paid_mode="off")) == "groq"


def test_need_groups_and_fits():
    i = inv(tools=["mcp__Canva__create-design"])
    assert pick("stills", i) == "render_py"  # Canva connected but no paid plan said
    i = inv(tools=["mcp__Canva__create-design"], paid=["canva"])
    r = rt.route(next(j for j in DATA["jobs"] if j["id"] == "stills"), i)
    assert r["use"]["id"] == "canva_pro" and "fits" in r["use"] and r["then"][-1]["id"] == "render_py"


def test_artifact_types_and_hub_send_now():
    assert pick("decks", inv(types=["Slides"])) == "slides_type"
    assert pick("inbox_send", inv(toolkits=["instagram"])) == "chat_connector"
    assert pick("inbox_send", inv(toolkits=["instagram"], tools=["mcp__claude-artifacts__db_get"])) == "hub_send_now"


def test_cli_all_lists_providers(capsys, tmp_path):
    f = tmp_path / "inv.json"
    f.write_text(json.dumps({"toolkits": ["kaggle"]}))
    rt.main(["--inventory", str(f), "--all"])
    out = json.loads(capsys.readouterr().out)
    assert out["providers"]["gpu"] == "kaggle" and set(out["providers"]) == {j["id"] for j in DATA["jobs"]}


def test_every_skill_points_to_the_chain():
    for p in (ROOT / "skills").glob("*/SKILL.md"):
        assert "tool-org.md" in p.read_text(encoding="utf-8"), p.parent.name


def test_tool_org_doc_lists_every_job():
    doc = (ROOT / "skills/setup/references/tool-org.md").read_text(encoding="utf-8")
    for j in DATA["jobs"]:
        assert f"`{j['id']}`" in doc


def test_audit_catches_out_of_order_tools():
    prov = {"captions": "groq", "stills": "render_py"}
    ok = {"blocks": {"captions": {"tools": [{"job": "captions", "doer": "groq", "tier": "free_key"}]},
                     "production": {"tools": [{"job": "stills", "doer": "canva_pro", "why": "fits: the user asked for Canva files"}]}}}
    assert rt.audit(ok, prov, DATA) == []
    bad = {"blocks": {"captions": {"tools": [{"job": "captions", "doer": "whisper_local"}]},
                      "x": {"tools": [{"job": "nope", "doer": "a"}, {"job": "stills", "doer": "photoshop"}]}}}
    errs = rt.audit(bad, prov, DATA)
    assert len(errs) == 3 and any("no reason" in e for e in errs)


def test_buffer_free_plan_is_a_free_route_and_never_a_lookalike():
    buffer = inv(tools=["mcp__Buffer__create_post"])
    assert pick("posting", buffer) == "buffer_free"
    assert pick("posting", inv(tools=["mcp__Mapbox__buffer_tool"])) == "post_pack"
    both = inv(tools=["mcp__Buffer__create_post"], toolkits=["instagram"])
    r = rt.route(next(j for j in DATA["jobs"] if j["id"] == "posting"), both)
    assert r["use"]["id"] == "composio_channels" and r["then"][0]["id"] == "buffer_free" and "TikTok" in r["then"][0]["fits"]
    assert pick("posting", inv(tools=["mcp__Buffer__create_post"], paid=["buffer"])) == "buffer"
