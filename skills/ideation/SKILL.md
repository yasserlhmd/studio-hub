---
name: ideation
description: Content Studio ranked ideas and upcoming occasions turned into briefs. Vague briefs, "give me ideas", "upcoming occasions", "plan my week", "عطني أفكار", "المناسبات".
---

# Ideation: vague intention to picked ideas

Speed: follow `../studio-hub/references/speed.md` (read once, hub once, write only what changed, no big files as text, parallel calls).

Output: the user picks one or more ideas; each picked idea becomes a defined brief (`route: defined`, `status: confirmed`); every unpicked idea is kept in the idea backlog. Never mention fields, scores as numbers, or JSON to the user.

References in this skill's folder:
- `references/moments.md`: calendar moments for the Gulf and for common niches.
- `references/occasions.md`: the occasions planner: upcoming national, religious, international and the brand's own dates for the next 90 days, fit, angles, lead times, and prep that starts on time. Use it for "upcoming occasions" requests, monthly, and in the growth meeting.
- `references/scoring.md`: how to score and rank ideas.
Brief structure: `../intake/references/brief.schema.json`. Presets: `../intake/references/formats.md`. Motives: `../intake/references/motives.md`.

## Modes

| Mode | Trigger | Ideas shown | Result |
|---|---|---|---|
| single | a vague brief, or "give me ideas for X" | 5 | user picks 1 or more |
| plan | "plan my week", "5 posts this week", "fill my calendar" | one per slot, spread over the period | a draft calendar of briefs |
| backlog | "use an idea from my backlog", "what ideas do I have" | top 5 from the backlog | user picks |

## Step 1: Load

Follow the `studio-hub` skill. Load:
- The brief (if one triggered this) and its brand profile.
- Briefs for the same brand from the last 60 days (topics, pillars, motives, formats).
- Ideas in the backlog for the same brand with status `new`.
- Any `blocks.metrics` or `blocks.lessons` on past briefs (results and lessons; may be empty in early versions).

If no brief exists yet (user just asked for ideas), run the `intake` skill steps 1 to 4 silently to make a vague brief first, without showing a card.

## Step 2: Gather signals (run these together)

1. **Moments:** use `occasions/<brand-id>` when it is under 30 days old (planned and suggested items in the period); otherwise list moments in the next 21 days (or the plan period) from `references/moments.md` that match the brand's niche or the Gulf calendar. Verify every Hijri-based date with one web search; never state a Hijri date as fixed.
2. **News and trends:** use the brand's latest radar from the `trend-radar` skill (`trends/<brand-id>-<date>` in the hub) when it is under 7 days old, taking its ride and adapt items and respecting its avoid list. If there is none, run the `trend-radar` skill first (or, for a quick request, 2 to 4 web searches about the niche for the last 7 to 14 days, in the brand's language and English).
3. **Pillar gaps:** find which brand pillars had no brief in the last 30 days.
4. **Lessons:** what worked before (from metrics or lessons, if any).
5. **Backlog:** strong unused ideas already saved.

## Step 3: Generate

Write 10 raw ideas for single mode (more for plan mode: about 2 per slot). Each idea has:
- `title`: 3 to 8 words, in the brand's language.
- `hook`: the first line or first 2 seconds, in the brand's dialect. Concrete, no clickbait, no false promise.
- `angle`: one sentence, what makes it different.
- `pillar`, `motive` (primary), `preset` (from formats.md), `source` (real / animated; never "generated" in v1), `effort` (quick / standard / premium).
- `why_now`: the signal it came from (a moment, a news item with its link, a pillar gap, a lesson, or "evergreen").
- `evidence`: links for any fact the idea relies on.
- `claims`: true if it makes a health, nutrition, safety, money or legal claim.

Rules:
- Mix: at most 2 ideas from the same signal, at least 3 different pillars, at least 2 formats.
- Never copy another creator's post. Trends are adapted to the brand, not reproduced.
- Health, nutrition and safety ideas must be supportable by a reputable source found in step 2; otherwise drop them.
- Respect the brand's `must_avoid`.

## Step 4: Score and rank

Score each idea with `references/scoring.md`. Keep the top 5 (single mode). In plan mode, pick the best idea per slot while keeping the mix rules across the whole period.

## Step 5: Present

Show 5 numbered idea cards in ONE message, in the user's language, each 3 lines:

```
1. <title>  · <format>
   "<hook>"
   Why now: <short why_now> · <effort>
```

Then options (tap where possible): pick one or more numbers / "More like #n" / "Different ideas" / "Save all for later".

- Pick: go to step 6.
- More like #n: generate 5 new ideas sharing #n's angle or pillar, present again.
- Different ideas: generate 5 from signals not yet used, present again.
- After 2 rounds with no pick: save all to the backlog, keep the brief as `draft`, tell the user in one line that the ideas are on their studio page.
- No reply: save all to the backlog; brief stays `draft`.

In plan mode, show the calendar instead: one line per slot (`day, time: title · format`), then options Approve plan / Swap one / Change days.

## Step 6: Turn picks into briefs

- The FIRST picked idea updates the triggering brief: set `what.topic`, `what.key_message` (from the angle), `format.family`, `subtype`, `source`, `preset`, `effort`, `derivatives` (from the preset), `why.motive_primary` if the idea's motive differs, `route: defined`, `status: confirmed`, `version` + 1, `updated`. Add `blocks.ideation` = `{ "ideas": [all presented ideas with scores], "picked": [idea ids], "signals": [titles and links used], "ran_at": "<iso>" }`. Do not change `what.original_request`.
- Each EXTRA picked idea becomes a new brief copied from the triggering brief's `who`, `for_whom`, `where_when.channels`, `guardrails`, with the idea's fields, `route: defined`, `status: confirmed`, and `trace.assumptions: ["created from idea <id>"]`.
- In plan mode, set each brief's `where_when.slot` from the plan.
- Every presented idea that was NOT picked goes to the backlog (next section).
- Close with one line saying how many briefs are ready, then go straight into the `scripting` skill with the first picked brief. Other picked briefs wait as `confirmed` on the studio page.

For a big brainstorm, a pillars map or a campaign plan, offer a **Whiteboard** artifact with one block per idea grouped by pillar, when the type is listed; picks still go to `ideas/` (`../studio-hub/references/claude-features.md`).

## Idea backlog

Store each idea at `ideas/<idea-id>` in the hub:
`{ "id", "brand", "title", "hook", "angle", "pillar", "motive", "preset", "source", "effort", "why_now", "evidence": [], "claims", "score": { ... }, "status": "new | picked | dismissed", "from_brief", "from_trend", "inspired_by": [], "series", "created", "expires" }`
- `from_trend` (trend radar), `inspired_by` (creator-watch post links) and `series` (`{ "id", "episode" }`) are optional and only set by those skills.
- `idea-id`: `idea-YYYYMMDD-<short ascii slug>`.
- `expires`: the moment's date for timely ideas; null for evergreen ones.
- When an idea becomes a brief, set its status to `picked` and record `brief_id`.
- In backlog mode, skip ideas whose `expires` is in the past, and re-check that news-based ideas are still current.
- The user can mark ideas "Use this" on the studio page; that sets status `picked_on_page`. When the user next says "continue" or asks for ideas, turn those into briefs first.

## Language

Cards follow the user's language; hooks follow the brand's language and dialect. Never use the em-dash character.

## Tools: chain of command

Jobs here: `ideas_boards`. Use the doer saved in `settings/studio.setup.providers.<job>`; if none is saved, pick with `install/route.py --job <job>` (the first available that fits: paid the user has, then free with a key, then free). One tool per job run, recorded in `blocks.<step>.tools` as `{job, doer, tier, why}`; on two failures step down the chain (`why: "stepped_down: <error>"`) and say so in one line. Org chart and RACI: `../setup/references/tool-org.md`.

## Live updates

If `install/live.py ensure` returned `live: true` in this chat, a newer release is in its `root`: read `<root>/skills/ideation/SKILL.md` and follow it instead of this text, and run scripts from `<root>`.
