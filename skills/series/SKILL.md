---
name: series
description: Content Studio recurring series with fixed name, look, numbering and cadence; queues next episodes. "make a series", "weekly series", "next episode", "سلسلة", "حلقة جديدة".
---

# Series: one idea, many episodes, same look

Output: a series plan at `series/<series-id>` in the Studio Hub, the next 4 episodes in the idea backlog (each tagged with the series and episode number), and a short message. Episodes then run through the normal brief flow. Free.

Reference in this skill's folder: `references/series-formats.md` (proven series shapes, naming rules, cadence guidance).

## Step 1: Shape the series

From the request and the brand profile, settle (ask only what is unclear, tap choices where possible):
- `name` in the brand's language (short, repeatable, 2 to 4 words; see the naming rules) and a numbering style ("#1", "الحلقة 1").
- `pillar`, `motive`, and `preset` (one fixed format from `../intake/references/formats.md`).
- `structure`: the fixed parts every episode repeats (for example: hook, myth, truth, source, call to action).
- `cadence`: day and time (for example weekly on Monday at 20:00); default weekly. It counts toward the brand's weekly posting goal.
- `look`: the fixed design choices (cover layout, a series tag on slide 1 or the first frame, accent color from the brand palette). Production reads these so every episode looks the same.
- `length`: open-ended, or a fixed number of episodes.

**Make it a habit, honestly:** a fixed day and time (the reminder), an episode that is easy to watch, a different surprise in each episode (a new fact, guest, twist or result, so the reward varies), and a small way for the audience to shape the next one (vote, question, challenge), so they come back to see their input. Value first: no fake cliffhangers or withheld answers.

## Step 2: Plan episodes

List 8 episode topics that fit the pillar (use the latest trend radar, the creator watch and past results when present). Order them strongest first. Write the next 4 to the idea backlog with `series: { "id", "episode": n }`, the series name in the title ("Myth Monday #3: ..."), and `expires` null unless the topic is timely.

## Step 3: Save

`series/<series-id>` = `{ "id", "brand", "name", "numbering", "pillar", "motive", "preset", "structure": [...], "cadence": { "weekday", "time" }, "look": { "tag_text", "accent", "cover_layout" }, "length": null | n, "episodes": [ { "n", "topic", "idea_id", "brief_id", "status": "planned | in_progress | posted | skipped", "posted_at" } ], "status": "active | paused | ended", "created" }`.
`series-id`: `series-<short ascii slug>`.

When the type is listed, the season plan may also go on a **Whiteboard** (one column per episode) and the fixed look into the profile's **Design System** (`../studio-hub/references/claude-features.md`).

## Running episodes

- When a brief comes from a series idea, set `what.series = { "id", "episode" }` in intake, and pass `look` and `structure` to scripting and production. Scripting keeps the structure; production adds the series tag.
- When an episode is posted, mark it `posted` with `posted_at`. When fewer than 2 planned episodes remain, plan 4 more (step 2) and tell the user in one line.
- After 4 posted episodes with results, compare them (the `analytics` stats): keep, adjust the structure, or end the series. Suggest, never decide alone.
- If an episode's slot passes without a post, do not renumber; the next one keeps its number.

## Rules

- Same name, same look, same structure every time: that is what makes a series recognizable.
- A series never overrides crisis mode or brand safety (see the `trend-radar` skill).
- Never use the em-dash character.

## Tools: chain of command

Jobs here: `ideas_boards`. Use the doer saved in `settings/studio.setup.providers.<job>`; if none is saved, pick with `install/route.py --job <job>` (the first available that fits: paid the user has, then free with a key, then free). One tool per job run, recorded in `blocks.<step>.tools` as `{job, doer, tier, why}`; on two failures step down the chain (`why: "stepped_down: <error>"`) and say so in one line. Org chart and RACI: `../setup/references/tool-org.md`.

## Live updates

If `install/live.py ensure` returned `live: true` in this chat, a newer release is in its `root`: read `<root>/skills/series/SKILL.md` and follow it instead of this text, and run scripts from `<root>`.
