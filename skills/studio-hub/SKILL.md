---
name: studio-hub
description: Content Studio hub page and database: profiles, briefs, ideas, results. Used by other skills, and "continue", "open my studio", "switch profile", "كمّل", "افتح الاستوديو".
---

# Studio Hub

The Studio Hub is one artifact page per user. Its database holds everything Content Studio remembers:

| Path | What | Written by |
|---|---|---|
| `brands/<brand-id>` | One profile: personal, business, client project or organization (rules: `references/profiles.md`; shape: `../onboarding/references/brand-profile.template.json`, relative to this skill's folder) | onboarding, user edits on the page |
| `briefs/<brief-id>` | One post, from idea to results: the only record of it (shape: `../intake/references/brief.schema.json`) | intake and every later process |
| `ideas/<idea-id>` | One saved idea in the backlog (shape in `../ideation/SKILL.md`, section Idea backlog) | ideation, user picks on the page |
| `stats/<brand-id>` | Rolling results per brand: posts measured, medians per channel, best hours, formats, pillars and `hook_styles` (winning and weak) | analytics |
| `intentions/<id>` | Intentions typed or spoken on the studio page: `{ id, text, brand, status: new | taken, created }` | the page; intake marks them taken |
| `trends/<brand-id>-<date>` | Trend radar reports (shape in the `trend-radar` skill) | trend-radar |
| `faq/<brand-id>` | Answer bank for comments and DMs | community |
| `inbox/<brand-id>` | One inbox per profile: new comments, DMs and mentions with suggested replies, and what the user approved, ignored or sent (shape in the `community` skill). The page's Inbox tab approves and ignores | community, the page |
| `team/<brand-id>`, `memos/<id>`, `reports/<brand-id>-<date>` | Growth team setup, notes between team members and to the user, and weekly growth briefs (shapes in the `growth-team` skill). The page's Team tab answers notes addressed to the user | growth-team and its agents, the page |
| `ads/<brand-id>` | Campaigns across Meta, TikTok, Google, Snapchat and LinkedIn: status, spend, results, cost per result, verdict (shape in the `ads` skill's `references/ad-platforms.md`). Shown on the Team tab | ads (Ad Buyer) |
| `occasions/<brand-id>` | Upcoming occasions for the next 90 days: date, type, fit, angles, prep-by date, status (shape in the `ideation` skill's `references/occasions.md`). The page's Calendar tab plans or skips them | ideation (Social Media Expert), the page |
| `watch/<brand-id>` | Competitors (found by search and named by the user) and creators: studies, snapshots, moves, findings and suggestions (shape in the `creator-watch` skill) | creator-watch, the page (suggestions) |
| `boards/<board-id>` | Inspiration boards: references, palette, patterns, applied or draft (shape in the `inspiration` skill) | inspiration |
| `series/<series-id>` | Recurring series plans and episodes (shape in the `series` skill) | series |
| `settings/crisis` | Crisis mode, switched only by the user: `{ "active", "reason", "since", "review_at", "set_by", "sources", "manual_only" }` | the page, the user in chat |
| `settings/studio.send_routes` | Channel to connector tool call for the page's **Send now** button (rules in `references/claude-features.md`) | community |
| `settings/studio.autopilot`, `.connections` | Autopilot defaults and the user's connected accounts (rules in `references/autopilot.md`) | onboarding, publish, the page |
| `settings/studio.setup` | What the user has and what is missing, the chosen provider per job, and the steps for each missing item (shape in the `setup` skill) | setup |
| `settings/studio.ai_budget` | `{ "monthly_cap_usd": 5, "spent": { "2026-12": 0.7 } }`: paid AI media spend by month, only written when a paid route runs | ai-media |
| `settings/studio` | `{ "active_profile": "<brand-id>", "default_brand": "<brand-id>", "created": "<iso>", "plugin_version": "0.62.0", "lang": "en" }`; `lang` is `en` or `ar`, set from the page toggle | onboarding, the page |

The user never sees paths, ids or JSON. Talk about "your studio", "your brands", "your briefs".

## Find the hub (every time, before reading or writing)

Do this **once per conversation**, then reuse the slug, the active profile, the brand and `settings/studio` from memory of this conversation. Never list artifacts or re-read settings again in the same conversation unless a write is refused.

1. List the user's artifacts with the query `Studio Hub`. If exactly one owned artifact is titled `Studio Hub`, use its slug for the rest of the conversation.
2. If several match, use the most recently changed one.
3. If none exists, create it (next section). Create it only from onboarding, or from intake when the user has no brand yet; never create a second hub.

## Create the hub

1. Publish `assets/hub.html` from this skill's folder unchanged as a new artifact titled `Studio Hub` with icon `board`, **with the publish-files tool and the file's path** (`as: index.html`). Never read the page into the conversation and never send it as text: it is about 150 KB and would take minutes.
2. Declare the page's capabilities with exactly:
   `{"db": {"rules": [{"path": "", "read": "view", "write": "admin"}]}, "user": {}, "assets": {}, "dictation": {}, "sample": {}, "tts": {}, "comments": {"composer_only": true}, "downloads": true, "desktop": {}}`
   plus `"mcp": {"servers": [...]}` only when `settings/studio.send_routes` exists (see `references/claude-features.md`).
3. Write `settings/studio` with `created` set to now, `plugin_version` `0.62.0` and `hub_version` from the first line of `assets/hub.html`.
4. Tell the user in one line that their studio page is ready and that they can open it any time to see brands and briefs.

## Keep the page up to date

Once per conversation, after finding the hub:
1. Read only the **first line** of `assets/hub.html` (`<!DOCTYPE html><!-- hub-version: N -->`, for example with `head -1`). If it equals `settings/studio.hub_version`, the page is current: do not republish, even if the plugin version changed.
2. If it differs, republish `assets/hub.html` to the same artifact (same slug) with the publish-files tool and the file's path (never as text), re-declare capabilities exactly as in "Create the hub" (declare first, then publish, when the new page uses a capability the old one did not) (this keeps all data; only the page changes), then set `settings/studio.hub_version`.
3. If `settings/studio.plugin_version` is older than this plugin's version (in `.claude-plugin/plugin.json`), update it and read only the top of `CHANGELOG.md`, the sections between the old and the new version (in the plugin folder) and write `settings/studio.whats_new = { "version": "<new>", "items": ["..."], "seen": false }`: at most five short lines, in the user's language, about what the user can now do (no file names or internals). The page shows them once as a banner. Tell the user in one line that their studio was updated and the one change that matters most to them. Never delete or rewrite data during an upgrade.

## Read and write

- Read one document with the db get tool, a whole collection with the db list tool, a filtered set with the db query tool (for example briefs where `status` is `draft`). Prefer get and query over list: never load a whole collection to find one document.
- Write only what changed: db write with `op: "merge"` (or `update`) and only the changed fields, plus the `ifVersion` from your last read or write. Use `set` only to create a document. Nested objects merge; arrays are replaced, so for an array send the whole array of that one field, not the whole document. For a long text field, `db_str_replace` sends only the edit.
- Several writes that belong together go in one db write call (up to 50 ops), not one call each.
- Every write to a brief sets `updated` to the current time with the brand's timezone offset (`timezone` in the brand profile).
- Never delete a brand or brief unless the user asks in this conversation.
- Never overwrite user-owned brief fields (`who`, `why`, `what`, `format`, `for_whom`, `where_when`, `inputs`, `motive_extras`) from a later process. Later processes only add keys under `blocks` and change `status`.
- If a write is refused because the user can only view the page, say so in one line and keep the brief in the conversation instead.

## Profiles

Follow `references/profiles.md`: one working profile remembered in `settings/studio.active_profile` and shared with the page's "Working on" picker; say which profile is in use at the start of a conversation when there are several; switch on request in one line with what is waiting there; keep each profile's data, voice, accounts and autopilot settings separate; archive finished client projects without losing anything.

## Choices

Follow `references/choices.md` whenever there is something to choose: show it, suggest one, and ask or decide as this person likes.

## Autopilot

Follow `references/autopilot.md`: ideal defaults for every step, detect what already happened before asking, and act through connected accounts where the user allowed it. The user customizes on the Profiles tab (Autopilot panel) or in chat. With a profile picked, the panel edits that profile's own `autopilot`; with "All profiles", it edits the studio defaults.

## The dashboard and "continue"

The hub page shows, for every brief, a progress rail (steps depend on route, source and motive), whose turn it is, overdue items, milestones, a "Your next steps" panel and a Calendar tab. Keep the data it reads accurate: set `blocks.publish.slot`, `checkins`, `posted_at`, `blocks.metrics.<checkpoint>` and approval timestamps when they happen.

When the user says "continue" without naming a brief, first check `intentions` with status `new`: run the `intake` skill on each (with its text as the request and its brand if set), then mark it `taken` with the new brief id. Then read all briefs and act on the first whose next step is Claude's turn, in this order: overdue items, briefs the user changed on the page since your last action (approvals, picks, change requests, "Use this" ideas), then the oldest active brief. Say in one line which brief you are continuing. If every next step is the user's turn, list them in one short message instead.

## When artifact tools are not available

Some sessions cannot publish artifacts or use their database. Then:

1. Keep brand profiles and briefs in the conversation.
2. At the end of onboarding or intake, write them into one file named `studio.json` with two keys, `brands` and `briefs`, and send it to the user.
3. Tell the user in one line: "Attach this file next time and I'll pick up where we left off."
4. If the user attaches a `studio.json`, load it as the hub for this conversation.

Never block the user's work because the hub is unavailable.

## The library (files, every chat)

Every video's files live in one library, in the same order in every chat: `scripts/library.py --root <settings/studio.library.root>`.
- **The brief is the post's one record.** Its `status`, times, links, live state and numbers live on the brief and nowhere else. After every status change save the brief as JSON and run `library.py sync brief.json`: it puts the folder in the right stage and prints `hub`, the few facts to merge back into the brief (often none). In Claude's Library, move the artifact to the folder of the printed `stage`. The board on the page reads only briefs.
- **Older videos** (records in `library/<slug>`, or folders whose `item.json` has no brief): once per studio, when `settings/studio.one_record` is missing or on "sync the library", list the `library` collection, save the records that have no `brief` as a JSON list and run `library.py adopt --records records.json --brand <profile>` (or `adopt` alone where the files are), apply each `hub` write (`set` only where that brief doesn't exist), then set `settings/studio.one_record: true`. Nothing is deleted. Dates approved on the page for them (`slot_request`) become `where_when.slot`.
- **Stages:** `1-in-production`, `2-awaiting-approval`, `3-approved-scheduled`, `4-published`, and `archive`.
- **One folder per video:** the final files, `caption-<platform>.txt`, `alt-text.txt`, `how-to-post.md` and `item.json`.
- **Nothing is deleted:** replaced files and retired videos go to `archive`. `LIBRARY.md` (the index of every video with its stage, time and folder) is rebuilt on every change.
- **Where it lives: Claude's Library first.** When the artifact tools are here, the Library on the Artifacts page is the home:
  - folders `Content Studio` > `1 In production`, `2 Awaiting approval`, `3 Approved and scheduled`, `4 Published`, `Archive` (`list_folders` first, create only what is missing, ids saved in `settings/studio.library.folders`);
  - one artifact per video: `library.py page <slug>` writes its `index.html` (a player per platform file, copy buttons for each caption and the alt text, how to post), then `publish_files` with the page and the files, titled with the video's title. Save the link with `library.py link <slug> --url ...`;
  - a stage change is `move_to_folder`. A new cut is a republish of the same artifact, and its earlier versions stay in the artifact's history;
  - the index: `library.py index --html`, published as the `Content Library` artifact at the top of the `Content Studio` folder (the same text as `LIBRARY.md`);
- **Without artifact tools:** a connected folder on the user's computer (`device_bash`), else `~/Content Studio Library` in the workspace, copied to the computer or Google Drive at the end.
- **File names say the platforms:** `<slug>-<platforms>-<seconds>s.mp4`, for example `slopaganda-x-threads-telegram-64s.mp4`. Run `plan` before rendering to see which platforms need their own size or length.

## Claude features

Use Claude's own features where they fit: the page's Ask Claude, Send now, Listen, Comment, Export and Install app buttons; the Design, Design System, Data, Docs, Slides and Whiteboard artifact types; and connectors such as Windsor.ai and Motion. Map and rules: `references/claude-features.md`.

## Tools: chain of command

Jobs here: `hub_records`. Use the doer saved in `settings/studio.setup.providers.<job>`; if none is saved, pick with `install/route.py --job <job>` (the first available that fits: paid the user has, then free with a key, then free). One tool per job run, recorded in `blocks.<step>.tools` as `{job, doer, tier, why}`; on two failures step down the chain (`why: "stepped_down: <error>"`) and say so in one line. Org chart and RACI: `../setup/references/tool-org.md`.

## Live updates

If `install/live.py ensure` returned `live: true` in this chat, a newer release is in its `root`: read `<root>/skills/studio-hub/SKILL.md` and follow it instead of this text, and run scripts from `<root>`.
