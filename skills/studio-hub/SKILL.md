---
name: studio-hub
description: Content Studio hub page and database: profiles, briefs, ideas, results; switches profile. Used by other skills, and "continue", "open my studio", "show my briefs", "switch profile", "كمّل", "افتح الاستوديو".
---

# Studio Hub

The Studio Hub is one artifact page per user. Its database holds everything Content Studio remembers:

| Path | What | Written by |
|---|---|---|
| `brands/<brand-id>` | One profile: personal, business, client project or organization (rules: `references/profiles.md`; shape: `../onboarding/references/brand-profile.template.json`, relative to this skill's folder) | onboarding, user edits on the page |
| `briefs/<brief-id>` | One brief (shape: `../intake/references/brief.schema.json`) | intake and every later process |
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
| `settings/crisis` | Crisis mode: `{ "active", "reason", "since", "review_at", "set_by", "sources" }` | trend-radar, the page |
| `settings/studio.autopilot`, `.connections` | Autopilot defaults and the user's connected accounts (rules in `references/autopilot.md`) | onboarding, publish, the page |
| `settings/studio.setup` | What the user has and what is missing, the chosen provider per job, and the steps for each missing item (shape in the `setup` skill) | setup |
| `settings/studio.ai_budget` | `{ "monthly_cap_usd": 5, "spent": { "2026-12": 0.7 } }`: paid AI media spend by month, only written when a paid route runs | ai-media |
| `settings/studio` | `{ "active_profile": "<brand-id>", "default_brand": "<brand-id>", "created": "<iso>", "plugin_version": "0.36.1", "lang": "en" }`; `lang` is `en` or `ar`, set from the page toggle | onboarding, the page |

The user never sees paths, ids or JSON. Talk about "your studio", "your brands", "your briefs".

## Find the hub (every time, before reading or writing)

1. List the user's artifacts with the query `Studio Hub`. If exactly one owned artifact is titled `Studio Hub`, use its slug for the rest of the conversation.
2. If several match, use the most recently changed one.
3. If none exists, create it (next section). Create it only from onboarding, or from intake when the user has no brand yet; never create a second hub.

## Create the hub

1. Read `assets/hub.html` in this skill's folder. Publish it unchanged as a new artifact titled `Studio Hub` with icon `board`.
2. Declare the page's capabilities with exactly:
   `{"db": {"rules": [{"path": "", "read": "view", "write": "admin"}]}, "user": {}, "assets": {}, "dictation": {}}`
3. Write `settings/studio` with `created` set to now and `plugin_version` `0.36.1`.
4. Tell the user in one line that their studio page is ready and that they can open it any time to see brands and briefs.

## Keep the page up to date

After finding the hub, compare `settings/studio.plugin_version` with this plugin's version (in `.claude-plugin/plugin.json`). If the plugin is newer, republish `assets/hub.html` to the same artifact (same slug), re-declare capabilities exactly as in "Create the hub" (this keeps all data; only the page changes), then update `settings/studio.plugin_version`. Read the `CHANGELOG.md` sections between the old and the new version (in the plugin folder) and write `settings/studio.whats_new = { "version": "<new>", "items": ["..."], "seen": false }`: at most five short lines, in the user's language, about what the user can now do (no file names or internals). The page shows them once as a banner. Tell the user in one line that their studio was updated and the one change that matters most to them. Never delete or rewrite data during an upgrade.

## Read and write

- Read one document with the db get tool, a whole collection with the db list tool, a filtered set with the db query tool (for example briefs where `status` is `draft`).
- Write a whole document with the db write tool. Always write the complete object: read it first, change it, write it back.
- Every write to a brief sets `updated` to the current time with the brand's timezone offset (`timezone` in the brand profile).
- Never delete a brand or brief unless the user asks in this conversation.
- Never overwrite user-owned brief fields (`who`, `why`, `what`, `format`, `for_whom`, `where_when`, `inputs`, `motive_extras`) from a later process. Later processes only add keys under `blocks` and change `status`.
- If a write is refused because the user can only view the page, say so in one line and keep the brief in the conversation instead.

## Profiles

Follow `references/profiles.md`: one working profile remembered in `settings/studio.active_profile` and shared with the page's "Working on" picker; say which profile is in use at the start of a conversation when there are several; switch on request in one line with what is waiting there; keep each profile's data, voice, accounts and autopilot settings separate; archive finished client projects without losing anything.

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
