"""Pages and skills must agree with the plugin as it is."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = sorted(p.name for p in (ROOT / "skills").iterdir() if (p / "SKILL.md").exists())


def text(rel):
    return (ROOT / rel).read_text(encoding="utf-8")


def test_readme_lists_every_skill_once():
    readme = text("README.md")
    counts = {int(n) for n in re.findall(r"(\d+) skills", readme)}
    assert counts == {len(SKILLS)}
    table = readme.split(f"## The {len(SKILLS)} skills", 1)[1].split("\n## ", 1)[0]
    rows = re.findall(r"^\| ([a-z-]+) \|", table, re.M)
    assert sorted(rows) == SKILLS


def test_crisis_mode_is_only_the_users_switch():
    for rel in ("README.md", "docs/faq.md", "docs/studio-hub.md"):
        assert not re.search(r"radar (can )?switch(es)? (it|crisis mode) on", text(rel)), rel


def test_publish_checks_that_a_post_is_live():
    s = text("skills/publish/SKILL.md")
    assert "Posted means seen live" in s and "blocks.publish.live" in s
    assert "in this tier" not in s


def test_no_rule_forbids_what_a_step_does():
    assert "Stock photos are not used" not in text("skills/production/SKILL.md")
    assert "never stock photos or AI images in this version" not in text("skills/production/references/design-spec.md")
