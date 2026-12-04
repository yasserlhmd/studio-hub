---
name: recycle
description: Finds Content Studio posts worth running again (evergreen topics that did well), refreshes them with re-checked facts, a new hook and a new format, and sets up the optional weekly digest. Used monthly, from the weekly digest, and when the user says "what can I repost", "recycle my best posts", "weekly report", "شنو أعيد نشره", "تقرير الأسبوع".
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
