# How updates work

## For users

- **Marketplace install with Sync automatically:** Claude brings you each new version. This is the recommended way ([installation, Path A](installation.md#2-path-a-phone-only)).
- **Your version stays old?** Known problem: on some personal accounts Claude does not run this sync by itself. If your version stays old, open the marketplace menu and tap **Check for updates**; if it is still old, remove the marketplace, add `yasserlhmd/studio-hub` again and install. Your Studio Hub data is kept, because it lives in your own page, not in the plugin. Versions before 0.50 cannot update inside an open chat, so they need this step once.
- **Marketplace without automatic sync:** Customize, then Plugins, then **Check for updates** on the Content Studio marketplace.
- **File install:** download the new `content-studio.plugin` from the GitHub releases page and upload it the same way.
- **Open chats update themselves (live updates).** A chat loads Content Studio once, when it starts. So at the first studio request in every chat, Content Studio checks GitHub for a newer release and, if there is one, uses it for the rest of that chat. No new chat needed, and your project's files and context stay where they are. You see one line: "Updated to Content Studio X in this chat."
- **Only official releases are used:** version tags made after all release checks passed, never unfinished work.
- **New chats** get the new version once the marketplace syncs. To speed that up: Customize, then Plugins, then **Check for updates** on the Content Studio marketplace.
- **Turn it off** by telling Claude "turn off live updates" (saved in your studio settings).
- **Which version am I on?** Ask in any chat: "Which Content Studio version is this?"
- **Your data is never touched by an update.** The first time you open your studio after an update, the Studio Hub page republishes itself with the new version and shows a short "New in Content Studio" note once.

## For maintainers: every change reaches users

1. **The repository is the marketplace.** `.claude-plugin/marketplace.json` lists the plugin at the repository root (`"source": "./"`). Users add `yasserlhmd/studio-hub` once. The repository must be public for people outside your organization to add it (Team and Enterprise organizations can sync a private repository through Organization settings).
2. **One version number:** `version` in `.claude-plugin/plugin.json` is the only version. Claude installs a new copy for users when it changes, so **every release raises it** (X.Y.Z). The marketplace entry has no version on purpose.
3. **The guard:** `python3 install/validate_plugin.py --base <previous ref>` fails when shipped files changed but the version did not go up. It also checks that the CHANGELOG has a section for the version, that the Studio Hub's `plugin_version` matches, that every skill has valid frontmatter, that there is no top-level `bin/`, and that no em-dash slipped into text. CI runs it on every push and pull request.
4. **Automatic release:** when a new version lands on `main`, the `release` workflow runs the checks, builds `content-studio.plugin`, tags `vX.Y.Z` and publishes a GitHub release with the CHANGELOG section as notes.
5. **What's new for users:** the `studio-hub` skill reads the CHANGELOG sections between the user's old and new version and writes up to five plain lines to the Studio Hub banner, in the user's language.

### Release steps

```bash
# 1. make the change, then raise the version in .claude-plugin/plugin.json and skills/studio-hub/SKILL.md
# 2. add a "## X.Y.Z" section at the top of CHANGELOG.md
python3 install/validate_plugin.py --base origin/main
python3 -m pytest -q
git commit -am "vX.Y.Z: <what changed>" && git push
# 3. the release workflow tags and publishes; marketplace users receive it
```

Optional extra check with the Claude CLI: `claude plugin validate .` and `claude plugin validate .claude-plugin/marketplace.json`.
