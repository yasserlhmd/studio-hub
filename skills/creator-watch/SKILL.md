---
name: creator-watch
description: Content Studio competitor watch: finds competitors itself, studies and tracks them, suggests ideas and moves, no copying. "find my competitors", "competitors", "راقب المنافسين".
---

# Creator watch: learn from others, never copy

Output: a watch report at `watch/<brand-id>` in the Studio Hub (the list, plus the latest findings per account), up to 3 own-angle ideas in the backlog, and a short message. Free: public pages and the user's screenshots only. No scraping services, no logins, no paid tools.

References in this skill's folder: `references/watch-rubric.md` (what to record per post, outlier rule, pattern types, ethics) and `references/competitor-study.md` (finding competitors by search, the study, tracking over time, moves, and suggestions).

This is the Social Media Expert's Research & Insights desk (`growth-team`). Triggers: "competitor analysis", "find my competitors", "what are my competitors doing", "watch this account", "راقب المنافسين", "مين منافسيني". Runs monthly for a full study and in the weekly growth meeting for a light check.

## Step 1: The list

Follow the `studio-hub` skill and read `watch/<brand-id>`. If the user names an account, add it (max 10 per brand, about 5 competitors and 5 creators; if full, ask which one to replace). For each account keep `{ "handle", "platform", "why" (one line: same niche, same city, style to learn from, direct competitor), "added" }`. Always search for competitors too, not only the user's list: follow section 1 of `references/competitor-study.md` (direct, indirect, aspirational and rising accounts), propose the best 3 to 6 new ones with a one-line reason each, and let the user keep or drop them (tap choices). Do this at setup, when asked, and monthly.

## Step 2: Gather recent posts

For each account, in this order of trust:
0. If the `last30days` skill is installed, ask it about each watched account and its topics for the last 30 days, and use the ranked posts it returns with their links.
1. Screenshots the user shares of the profile grid, a post's insights-visible counts, or the Reels tab (read them first; ask for them when a platform page cannot be read).
2. The public profile or post pages, when they can be fetched.
3. Search results that link to specific recent posts.
Record per post (last 30 days, up to 12): date, format, topic, hook (first line or first on-screen text), visible counts (views, likes, comments) with where the number came from, and the link. Never guess a count; leave it empty.

## Step 3: Find what is working

With `references/watch-rubric.md`:
1. Baseline: the median visible count per account. An outlier is a post at 2 times the median or more (needs at least 5 posts with counts; otherwise say "not enough data").
2. For each outlier, name the pattern: hook type, format, topic angle, length, posting time, series, collaboration.
3. Across accounts, keep patterns seen in 2 or more outliers. These are the findings.
4. Note gaps: topics the audience clearly wants (repeated questions in visible comments) that nobody covers well.

## Step 3b: Study and track competitors

For accounts of type `direct`, `indirect` or `rising`: write or refresh the study (section 2 of `references/competitor-study.md`) monthly, save a snapshot every run, and log moves against the last snapshot (section 3).

## Step 4: Turn it into the brand's own ideas and suggestions

For the strongest 3 findings, write one idea each in the brand's voice: the pattern, the brand's own angle and hook, the format preset, and why it should work for this audience. Write them to the idea backlog (shape in the `ideation` skill) with `why_now` "watch: <pattern>" and `inspired_by` set to the post links. Never reuse another creator's script, footage, music outside the platform library, or exact title.

Then add the differentiate and respond suggestions (section 4 of `references/competitor-study.md`); send ad-related moves to the Ad Buyer and profile or response gaps to the Accounts Manager as memos.

When the Motion Creative Analytics connector is connected, use its competitor ad library for brands the user tracks, and offer a **Whiteboard** competitor map when the type is listed (`../studio-hub/references/claude-features.md`).

## Step 5: Save and tell

Save `watch/<brand-id>` = `{ "brand", "accounts": [ ... ], "ran_at", "posts": { "<handle>": [ ... ] }, "findings": [ { "pattern", "evidence": [links], "accounts": [handles], "why_it_works" } ], "gaps": [ ... ], "not_enough_data": [handles] }`.
Save the competitor fields from section 5 of `references/competitor-study.md` too. Tell the user in at most 8 lines: new competitors found (to keep or drop), the biggest moves since last time, the top 3 patterns with one example link each, the suggestions, and which accounts need screenshots next time.

## Rules

- Learn patterns, not content: inspiration, never imitation. Credit a creator when an idea is a direct response to their post.
- Public information only. Never track private accounts or individuals who are not public creators or businesses.
- Label every number with its source and date; screenshots beat secondhand numbers.
- Never use the em-dash character.

## Tools: chain of command

Jobs here: `competitors`. Use the doer saved in `settings/studio.setup.providers.<job>`; if none is saved, pick with `install/route.py --job <job>` (the first available that fits: paid the user has, then free with a key, then free). One tool per job run, recorded in `blocks.<step>.tools` as `{job, doer, tier, why}`; on two failures step down the chain (`why: "stepped_down: <error>"`) and say so in one line. Org chart and RACI: `../setup/references/tool-org.md`.

## Live updates

If `install/live.py ensure` returned `live: true` in this chat, a newer release is in its `root`: read `<root>/skills/creator-watch/SKILL.md` and follow it instead of this text, and run scripts from `<root>`.
