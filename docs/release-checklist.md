# Release checklist (for maintainers)

1. `python -m pytest -q` and `python -m pyflakes skills install tests` are clean.
2. Version bumped in `.claude-plugin/plugin.json` and `skills/studio-hub/SKILL.md` (plugin_version lines); CHANGELOG updated.
3. Package: from the repository root, `zip -r content-studio.plugin . -x ".git/*" "tests/*" ".github/*" "*__pycache__*"`.
4. Install the package in Claude on a test account; say "set up my brand" and make one carousel to the approval step.
5. Create a GitHub release named `vX.Y.Z`, attach `content-studio.plugin`, paste the CHANGELOG section.
