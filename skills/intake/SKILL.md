---
name: intake
description: Content Studio entry point: turns any content intention into a confirmed brief. "make a reel about", "I need a post for", "carousel on", "remake this post", "new brief", "سوّ لي ريل", "أبي محتوى عن".
---

# Intake: intention to confirmed brief

Output: one brief saved in the Studio Hub, confirmed by the user, with `status: confirmed` and a `route` that tells the next process where to go.

Promise to the user: one sentence in, at most 2 quick questions, one card to approve. Never interview. Never mention fields, JSON, schema or ids.

Speed: follow `../studio-hub/references/speed.md` in every step of every skill (read once, hub once, write only what changed, no big files as text, parallel calls, show text early).

References in this skill's folder:
- `references/brief.schema.json`: the brief structure. Follow it exactly.
- `references/motives.md`: motive signals, success metric, default CTA, motive extras.
- `references/formats.md`: families, subtypes, presets, effort.

Not a content piece? If the user addresses a team member ("Ad buyer:", "@accounts", "ask the expert"), asks about growth, ads, the inbox, the calendar or account health, or asks the team for a plan, hand over to the `growth-team` skill instead of making a brief.

## Step 1: Capture

Take the input exactly as given: typed or dictated text in any language or mix, a link, a forwarded post, a file, an image, or a voice transcript. Store the user's words verbatim in `what.original_request`. Store any link or file in `inputs.source_material`.

## Step 2: Load the studio

Follow the `studio-hub` skill. Load all brands and `settings/studio`.
- Two or more live profiles and this is the first Content Studio reply in the conversation: start with "Working on: <name> (<kind>)." (see `../studio-hub/references/profiles.md`).
- No brands at all: say one line ("Let's set up your brand first, it takes two minutes"), run the `onboarding` skill, then return here with the original request intact.

## Step 3: Identify the account

Pick the profile with the rules in `../studio-hub/references/profiles.md` ("Choosing the profile for a request"): named in the request, then the working profile (`settings/studio.active_profile`, older studios `default_brand`), then the only live profile, then the one the topic clearly fits, else one tap question. Apply the mismatch guard. Archived profiles are never picked unless named. Mark it in `trace.assumptions` if it was inferred. From the brand, fill `who.language`, `who.dialect`, `who.approver`, `for_whom.audience`, default `where_when.channels`, `guardrails.must_avoid`, `guardrails.approval_required`.

## Step 4: Parse

Fill everything the request and brand allow:
- `why.motive_primary` and `motive_secondary` using the signals in `motives.md`. Then `cta` (brand `cta_defaults` first, else the table default, in the brand's language and dialect) and `success_metric`.
- `what.topic` (short, in the user's language), `what.key_message` if stated or obvious.
- `what.pillar`: the brand pillar this fits best (exact text from the brand's `pillars`), or null if none fits.
- `format.family`: what the user named, else `auto`. Resolve `auto` and the preset with `formats.md`. Set `format.source` (`real` if they mention filming or their own photos or products; else the preset default), `format.effort` (`standard` unless they say quick or premium), `format.derivatives` from the preset.
- `where_when`: `destination` = `private` only for motive `present`. Parse any day or time into an ISO date-time with the brand's timezone; leave `slot` null if none given.
- `guardrails.claims_check`: true per the rule in `motives.md` or when the brand's `claims_sensitivity` is `high`.
- `motive_extras`: fill the block for the primary motive from the request.
- `inputs.facts_to_verify`: every number, statistic, health or safety claim, date or price the user stated.

## Step 5: Gateway, anything critical missing?

Critical means: no topic at all, or a motive extra that the content cannot be made without (for sell: the offer itself; for present: who the audience is; for engage: the question). Price, dates and slot are NOT critical; leave them null.
- If something critical is missing: ask at most 2 questions in ONE message, with tap options where possible. Record them in `trace.questions_asked`.
- If the user does not answer, or nothing is critical: proceed with defaults.
- Record every default you applied in `trace.defaults_used` in plain words (for example "audience from brand profile", "posting time not set").

## Step 6: Gateway, how defined is the idea?

Set `route`:
- `remix`: the user shared a link, post, image or file to adapt or copy the style of.
- `vague`: no concrete topic or angle ("something for Ramadan", "a post this week", "ideas for the bakery").
- `defined`: a concrete topic or angle exists, even without format.

## Step 7: Confirm

Show the brief card in the user's language. Keep it to 6 short lines:

```
<brand name> · <motive chips>
<topic>
<format> (<source>) + <derivatives>
<channels> · <slot or "time not set">
<motive extra line, e.g. offer and price>   (only if any)
Defaults: <short list>   (only if any)
```

Then offer three options: Approve / Edit / Cancel (tap options where possible).
- Approve: set `status` to `confirmed`, save, then continue by `route`:
  - `vague`: go straight into the `ideation` skill with this brief. Do not ask permission.
  - `defined`: go straight into the `scripting` skill with this brief.
  - `remix`: go straight into the `source-analysis` skill with this brief.
- Edit: apply the change, show the card again. At most one more round, then save as `draft` if still unresolved.
- Cancel: do not save.
- No reply: save with `status: draft` so it appears under "Needs you" on the studio page.

Outputs that suit a Claude artifact type (design, deck, doc, dashboard, board, brand kit) follow `../studio-hub/references/claude-features.md`.

## Purpose

Content Studio exists only to create content. Every request, scan or signal (news, trends, competitors, events, results) is judged by one question: what content does it lead to? Nothing in the studio reacts to news in any other way; only the user pauses posting.

## Housekeeping (silent)

**Latest version, once per chat:** at the first studio request in a chat, run `python3 install/live.py ensure` from the plugin folder (skip when `settings/studio.live_updates` is false; the user turns it off or on by asking). If it returns `live: true`, use that `root` for every skill and script for the rest of the chat (each skill's Live updates section) and say once, after the answer: "Updated to Content Studio <version> in this chat." Nothing else for the user to do. No code workspace (phone chat): web fetch `https://raw.githubusercontent.com/yasserlhmd/studio-hub/main/.claude-plugin/plugin.json`; if it is newer, read skills from `https://raw.githubusercontent.com/yasserlhmd/studio-hub/v<version>/skills/<skill>/SKILL.md`. Offline or blocked: carry on with the installed copy, silently.

When the studio is opened, cancel drafts and test briefs with no activity for `settings/studio.autopilot.stale_drafts_days` days (default 14), with `cancelled_reason` saying why; they stay restorable on the page. Mention it in one line only if any were cancelled.

## Saving

- `id`: `brf-YYYYMMDD-HHMM-<2 to 4 word ascii slug>` using the brand's timezone.
- `version`: 1. `created` and `updated`: now with timezone offset.
- `blocks`: `{}`.
- Validate against `brief.schema.json` before writing. Fix enum values rather than dropping fields.
- Write to `briefs/<id>` in the hub.

## Batch requests

If one message asks for several pieces ("3 posts for next week", "a reel and a deck"), make one brief per hero piece, show all cards in one message, and confirm them together.

## Language rules

- Card and messages follow the user's language. Arabic uses the brand's dialect for CTAs and examples.
- Never use the em-dash character in anything shown to the user or saved in a brief.

## Tools: chain of command

Jobs here: `files_in`. Use the doer saved in `settings/studio.setup.providers.<job>`; if none is saved, pick with `install/route.py --job <job>` (the first available that fits: paid the user has, then free with a key, then free). One tool per job run, recorded in `blocks.<step>.tools` as `{job, doer, tier, why}`; on two failures step down the chain (`why: "stepped_down: <error>"`) and say so in one line. Org chart and RACI: `../setup/references/tool-org.md`.

## Live updates

If `install/live.py ensure` returned `live: true` in this chat, a newer release is in its `root`: read `<root>/skills/intake/SKILL.md` and follow it instead of this text, and run scripts from `<root>`.
