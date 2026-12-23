# Content Studio (studio-hub)

Free, open, Arabic-first content plugin for Claude. Users install it from this repo's marketplace.

Before every push:
- `python3 install/validate_plugin.py && python3 install/audit.py && python3 -m pyflakes skills install tests && python3 -m pytest -q`
- Bump the version in `.claude-plugin/plugin.json` and the `plugin_version` in `skills/studio-hub/SKILL.md`, and add a CHANGELOG section, whenever shipped files change.

Rules:
- Skill descriptions load on every chat turn: keep each under 240 characters, triggers in English and Arabic.
- Free and open tools only; paid services only when the user opts in.
- Escape all outside text in hub.html (`esc()`); `tests/test_hub_security.py` must pass.
- Raise the `hub-version` number on the first line of hub.html whenever hub.html changes (users' pages republish only when it changes).
- Speed: follow `skills/studio-hub/references/speed.md` when writing skill steps.
- Never use the em-dash character.
- Use Claude's own features before building our own: hub page capabilities, artifact types and connectors, as mapped in `skills/studio-hub/references/claude-features.md`. Each one is optional: detect it, fall back quietly, never block. Approval stays in chat or the hub; a comment is feedback, not approval.
- Hub page features run only on the user's tap (Ask Claude, Send now, Listen, Export). Never auto-send, never resend after an unclear result.
- Tools follow the chain of command in `install/tool_chain.json` (doc: `skills/setup/references/tool-org.md`): one doer per job, most capable available first (paid the user has, then free with a key, then free), a free fallback that always works last. Add any new tool, connector or script to a chain; `python3 install/route.py check` must pass.
- Speech check on every post with speech: each sentence is heard by Whisper and compared with the script (`skills/captions/scripts/speech_check.py`) before it is placed on a video; QA fails the post (SPK-1) without it.
- Every chat files videos in the library (`skills/studio-hub/scripts/library.py`): stage folders, one folder per video, names that say the platforms (`<slug>-<platforms>-<seconds>s.mp4`), nothing deleted (archive), `LIBRARY.md` updated on every change. A post has one record, its brief: `library.py sync` moves the files after it, and nothing writes a second status.
- Content first, always: the plugin's only purpose is creating content. News, trends, competitors and events are raw material for posts, never triggers for any other action (no pausing, alerts or crisis switches). Only the user pauses posting.
