#!/usr/bin/env python3
"""Release checks for Content Studio. Run from the repository root:  python3 install/validate_plugin.py [--base <git-ref>]

Checks
  - plugin.json and marketplace.json parse, names match, the marketplace lists this plugin at "./"
  - the version is semantic (X.Y.Z) and has a CHANGELOG section; studio-hub's plugin_version matches
  - every skill folder has SKILL.md with name and description frontmatter; names match folders
  - no top-level bin/ (claude.ai refuses plugins with one); no em-dash characters in text files
  - token budget: skill and plugin descriptions load into every chat turn, so they stay short
  - with --base: if anything users receive changed since that ref, the version must be higher
    (so every change reaches users who installed from the marketplace)
Exit code 0 when all checks pass.
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SHIPPED = ("skills/", "agents/", ".claude-plugin/", "install/", "README.md", "LICENSE")
TEXT = {".md", ".json", ".py", ".html", ".txt", ".yml", ".yaml", ".js", ".css"}
EMDASH = chr(0x2014)
# Token budget (characters; about 4 characters per token). Descriptions are loaded on every
# turn of every chat for everyone who installs the plugin; bodies only when a skill runs.
MAX_DESC = 240
MAX_DESC_TOTAL = 5400
MAX_PLUGIN_DESC = 320
MAX_BODY = 16000


def semver(v):
    m = re.fullmatch(r"(\d+)\.(\d+)\.(\d+)", v or "")
    return tuple(int(x) for x in m.groups()) if m else None


def frontmatter(text):
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m:
        return {}
    out = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            out[k.strip()] = v.strip()
    return out


def check(root=ROOT, base=None):
    errors, notes = [], []
    pj = json.loads((root / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))
    version = pj.get("version")
    if not semver(version):
        errors.append(f"plugin.json version '{version}' is not X.Y.Z")
    mp_path = root / ".claude-plugin/marketplace.json"
    if mp_path.exists():
        mp = json.loads(mp_path.read_text(encoding="utf-8"))
        entry = next((p for p in mp.get("plugins", []) if p.get("name") == pj.get("name")), None)
        if not entry:
            errors.append("marketplace.json does not list this plugin")
        elif entry.get("source") not in ("./", "."):
            errors.append("marketplace.json entry source should be './' (the plugin lives at the repository root)")
        if entry and entry.get("version"):
            errors.append("leave version out of the marketplace entry; plugin.json is the single source of the version")
    else:
        errors.append("no .claude-plugin/marketplace.json: users cannot get automatic updates")
    cl = (root / "CHANGELOG.md").read_text(encoding="utf-8") if (root / "CHANGELOG.md").exists() else ""
    if version and f"## {version}" not in cl:
        errors.append(f"CHANGELOG.md has no '## {version}' section")
    hub = (root / "skills/studio-hub/SKILL.md").read_text(encoding="utf-8")
    first = (root / "skills/studio-hub/assets/hub.html").read_text(encoding="utf-8").split("\n", 1)[0]
    if not re.match(r"^<!DOCTYPE html><!-- hub-version: \d+ -->$", first):
        errors.append("hub.html must start with '<!DOCTYPE html><!-- hub-version: N -->' (raise N whenever hub.html changes)")
    pv = set(re.findall(r'"plugin_version": "([0-9.]+)"', hub)) | set(re.findall(r"`plugin_version` `([0-9.]+)`", hub))
    if pv and pv != {version}:
        errors.append(f"studio-hub SKILL.md plugin_version {sorted(pv)} does not match {version}")
    if len(pj.get("description", "")) > MAX_PLUGIN_DESC:
        errors.append(f"plugin.json description is over {MAX_PLUGIN_DESC} characters")
    desc_total = 0
    if (root / "bin").exists():
        errors.append("top-level bin/ directory: claude.ai refuses plugins that have one")
    for d in sorted((root / "skills").iterdir()):
        if not d.is_dir():
            continue
        sk = d / "SKILL.md"
        if not sk.exists():
            errors.append(f"{d.name}: missing SKILL.md")
            continue
        fm = frontmatter(sk.read_text(encoding="utf-8"))
        if fm.get("name") != d.name:
            errors.append(f"{d.name}: frontmatter name is '{fm.get('name')}'")
        desc = fm.get("description", "")
        if len(desc) < 40:
            errors.append(f"{d.name}: description missing or too short")
        if len(desc) > MAX_DESC:
            errors.append(f"{d.name}: description is {len(desc)} characters (max {MAX_DESC}); move detail into the body")
        desc_total += len(desc)
        if len(sk.read_text(encoding="utf-8")) > MAX_BODY:
            errors.append(f"{d.name}: SKILL.md is over {MAX_BODY} characters; move detail into references/")
    if desc_total > MAX_DESC_TOTAL:
        errors.append(f"skill descriptions total {desc_total} characters (max {MAX_DESC_TOTAL}, about {MAX_DESC_TOTAL // 4} tokens per chat turn)")
    for f in root.rglob("*"):
        if f.is_file() and f.suffix in TEXT and ".git" not in f.parts and "node_modules" not in f.parts:
            try:
                if EMDASH in f.read_text(encoding="utf-8"):
                    errors.append(f"em-dash in {f.relative_to(root)}")
            except UnicodeDecodeError:
                pass
    if base:
        try:
            changed = subprocess.run(["git", "diff", "--name-only", base, "HEAD"], cwd=root, capture_output=True, text=True, check=True).stdout.split()
            old = json.loads(subprocess.run(["git", "show", f"{base}:.claude-plugin/plugin.json"], cwd=root, capture_output=True, text=True, check=True).stdout).get("version")
        except (subprocess.CalledProcessError, ValueError) as e:
            notes.append(f"version check skipped: {e}")
        else:
            shipped = [c for c in changed if c.startswith(SHIPPED)]
            if shipped and not (semver(version) and semver(old) and semver(version) > semver(old)):
                errors.append(f"{len(shipped)} shipped files changed since {base} but the version is still {version}: bump it so users get the update")
    return errors, notes, version


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base", help="git ref to compare with (for example origin/main or the last tag)")
    a = ap.parse_args()
    errors, notes, version = check(base=a.base)
    for n in notes:
        print("note:", n)
    for e in errors:
        print("FAIL:", e)
    print(f"Content Studio {version}: " + ("all release checks passed" if not errors else f"{len(errors)} problem(s)"))
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
