# Speed rules (every skill)

Content Studio should feel quick without lowering quality. Most waiting comes from text passing through the chat, repeated reads, and steps done one after another that could run together.

1. **Read once.** Read each SKILL.md and reference once per conversation. Read a reference only when the step that needs it runs, and only the part you need (`head`, `grep`, or the section).
2. **Hub once.** Find the Studio Hub, the active profile, the brand and `settings/studio` once per conversation (`studio-hub` skill), then work from what you read.
3. **Write only what changed.** `merge` with the changed fields and `ifVersion`; group related writes in one call; never rewrite a whole brief to change one field.
4. **Never send big files as text.** Publish pages with the publish-files tool and a path; send files with the send-file tool; pass file paths to scripts. Never paste HTML, images, base64 or long JSON into the chat.
5. **Run independent calls together.** Searches, db reads, connector reads and renders that do not depend on each other go out in the same turn.
6. **One script call per job.** Render all slides in one `render.py` run, assemble a reel in one `assemble.py` run, caption in one `captions.py` run. Do not loop slide by slide from the chat.
7. **Install lazily.** Run `install/check.py` only when a workspace step is about to need a tool, install only what is missing, and only Chromium when rendering is next. Trust `settings/studio.setup` if it was checked within 7 days; do not repeat the full setup inventory on every request.
8. **Show early.** Show the text (hooks, script, captions) as soon as it is ready and render files after, so the user can react while files are made. Send a draft as soon as it is useful.
9. **Long research in the background.** Trend radar, competitor studies and growth-meeting reports can run as background agents while the chat goes on; say so in one line and share results when they land.
10. **Search with a budget.** Quick requests: 2 to 4 searches, in parallel. Full studies: up to 12. Stop when every claim is backed.
11. **Short messages.** Tell the user only what changed and what is needed from them; no step-by-step narration.

Never trade quality checks for speed: QA, fact checks, consent and the user's review before posting always run.
