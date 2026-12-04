"""Unit tests: the security audit and the token budget catch what they claim to catch."""
import importlib.util
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "install" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


audit = load("audit")
validate = load("validate_plugin")


def mini_repo(tmp_path):
    for p in ("skills", "install", ".claude-plugin", "docs", "CHANGELOG.md"):
        src = ROOT / p
        (shutil.copytree if src.is_dir() else shutil.copy)(src, tmp_path / p)
    return tmp_path


def test_repo_is_clean():
    assert audit.audit() == []


def test_audit_flags_secret_risky_code_and_piped_installer(tmp_path):
    r = mini_repo(tmp_path)
    fake_key = "hf_" + "A" * 34
    (r / "skills/qa/bad.py").write_text(f'TOKEN = "{fake_key}"\nimport subprocess\nsubprocess.run("ls", shell=True)\n')
    (r / "skills/qa/bad.sh").write_text("curl -fsSL https://example.com/x.sh | sh\n")
    (r / "skills/qa/dl.py").write_text('from urllib.request import urlopen\nurlopen("http://example.com/model.bin")\n')
    found = "\n".join(audit.audit(r))
    for needle in ("Hugging Face token", "shell=True", "piped installer", "plain http"):
        assert needle in found, needle


def test_audit_flags_undocumented_licence(tmp_path):
    r = mini_repo(tmp_path)
    with open(r / "install/requirements.txt", "a") as f:
        f.write("mystery-lib>=1\n")
    assert any("mystery-lib" in p for p in audit.audit(r))


def descriptions():
    out = {}
    for f in sorted((ROOT / "skills").glob("*/SKILL.md")):
        m = re.search(r"^description: (.*)$", f.read_text(encoding="utf-8"), re.M)
        out[f.parent.name] = m.group(1)
    return out


def test_token_budget_holds():
    d = descriptions()
    assert all(len(v) <= validate.MAX_DESC for v in d.values()), {k: len(v) for k, v in d.items() if len(v) > validate.MAX_DESC}
    assert sum(map(len, d.values())) <= validate.MAX_DESC_TOTAL
    pj = json.loads((ROOT / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))
    assert len(pj["description"]) <= validate.MAX_PLUGIN_DESC


def test_every_skill_still_triggers_in_both_languages():
    # Short descriptions must still name the plugin and carry an Arabic trigger phrase.
    for name, v in descriptions().items():
        assert "Content Studio" in v, name
        assert re.search(r"[؀-ۿ]", v), f"{name}: no Arabic trigger"
        assert v.count('"') >= 4, f"{name}: needs at least two quoted trigger phrases"


def test_continue_routes_to_studio_hub():
    assert "continue" in descriptions()["studio-hub"]


def test_validator_rejects_a_bloated_description(tmp_path):
    r = mini_repo(tmp_path)
    sk = r / "skills/qa/SKILL.md"
    s = sk.read_text(encoding="utf-8")
    sk.write_text(re.sub(r"^description: .*$", "description: " + "word " * 80, s, count=1, flags=re.M), encoding="utf-8")
    errors, _, _ = validate.check(root=r)
    assert any("qa: description is" in e for e in errors)


def test_package_leaves_out_dev_files(tmp_path):
    import subprocess
    import zipfile
    yml = (ROOT / ".github/workflows/release.yml").read_text(encoding="utf-8")
    cmd = re.search(r"(zip -qr content-studio\.plugin \. -x [^\n]+)", yml).group(1)
    out = tmp_path / "content-studio.plugin"
    subprocess.run(cmd.replace("content-studio.plugin", str(out), 1), shell=True, cwd=ROOT, check=True)  # noqa: S602 (test only, fixed command)
    names = zipfile.ZipFile(out).namelist()
    assert ".claude-plugin/plugin.json" in names and "skills/studio-hub/assets/hub.html" in names
    for bad in (".claude/", "CLAUDE.md", "tests/", ".github/", ".git/"):
        assert not any(n == bad or n.startswith(bad) for n in names), bad
    assert not any(n.startswith("bin/") for n in names)
