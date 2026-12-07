---
name: recycle
description: Content Studio evergreen reposts refreshed with new facts, hook and format, plus the weekly digest. "what can I repost", "recycle my best posts", "شنو أعيد نشره".
---

# Recycle and weekly digest

Output: new briefs (route `defined`, `recycle_of` set) for posts worth refreshing, and, if the user wants it, a weekly scheduled digest. Nothing is reposted as an identical copy.

Reference in this skill's folder: `references/recycle-rules.md`.

## Recycle

1. Follow `studio-hub`. Load published or measured briefs per brand, `stats/<brand-id>`, and the idea backlog.
2. Candidates (all must hold):
   - Published at least 30 days ago (14 for stories).
   - Evergreen: no expired moment, not tied to dated news (check `blocks.ideation` signals and the topic).
   - Did well: primary success rate at or above the brand's median, or in the brand's top 20%, or the user says so. With fewer than 3 measured posts, ask the user which posts did well instead of guessing.
   - Not already recycled in the last 90 days on the same channel.
3. For each candidate (at most 3 per run), propose one refresh in one line each: new hook, new format (via the repurpose matrix), new channel if useful, and any fact that needs re-checking.
4. On the user's pick: create a new brief copied from the original's `who`, `why`, `for_whom`, `guardrails`, with `recycle_of` set, the new format, `route: defined`, `status: confirmed`. Re-run research on every claim (sources may have changed) before scripting. Then continue into `scripting`.

## Weekly digest (optional, off by default)

When the user asks for it, create a weekly scheduled task (Saturday about 9:40 am in the brand's timezone unless they pick another time) whose prompt is self-contained:
"Open the user's Studio Hub (artifact titled Studio Hub). For the past 7 days list: posts published per brand against the brand's posting_goal_per_week, any results check-ins still missing, the top post by its success rate, 3 lessons from blocks.lessons, pillars with no post in 30 days, ideas expiring in the next 14 days, and up to 3 recycle candidates. Send it as one short message with the studio page link. Do not create or change anything."
Tell the user which approval setting the task got.

## Rules

- Never repost identical content; always a new hook or format.
- Re-verify facts older than 6 months.
- Never use the em-dash character.

## Tools: chain of command

Jobs here: `motion`, `stills`. Use the doer saved in `settings/studio.setup.providers.<job>`; if none is saved, pick with `install/route.py --job <job>` (the first available that fits: paid the user has, then free with a key, then free). One tool per job run, recorded in `blocks.<step>.tools` as `{job, doer, tier, why}`; on two failures step down the chain (`why: "stepped_down: <error>"`) and say so in one line. Org chart and RACI: `../setup/references/tool-org.md`.

## Live updates

If `install/live.py ensure` returned `live: true` in this chat, a newer release is in its `root`: read `<root>/skills/recycle/SKILL.md` and follow it instead of this text, and run scripts from `<root>`.
