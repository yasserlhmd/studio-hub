# Release checklist (for maintainers)

1. All checks are clean: `python3 install/validate_plugin.py && python3 install/audit.py && python -m pyflakes skills install tests && python -m pytest -q`. CI runs the same, plus a dependency vulnerability scan (pip-audit) on every push and weekly.
2. Version bumped in `.claude-plugin/plugin.json` and `skills/studio-hub/SKILL.md` (plugin_version lines); CHANGELOG updated.
3. Push to `main`. The release workflow builds `content-studio.plugin` (without `.claude/`, `CLAUDE.md`, tests, CI files and source images) and publishes the GitHub release; marketplace users get it automatically.
4. Install the release on a test account; say "set up my brand" and make one carousel to the approval step.

Token budget: skill descriptions load on every chat turn for every user. The validator fails a release if one is over 240 characters or all of them together are over 5,400.
