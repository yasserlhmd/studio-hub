---
name: creator-watch
description: Keeps a watch list of up to 5 creators or competitors per brand, reads their recent public posts (from screenshots the user shares or public pages), finds what is working for them and why, and turns it into own-angle ideas for Content Studio without copying. Used before ideation, inside the weekly radar, and when the user says "watch this account", "what is working for @x", "competitor analysis", "track my competitors", "راقب هالحساب", "شنو ناجح عند المنافسين".
---

# Creator watch: learn from others, never copy

Output: a watch report at `watch/<brand-id>` in the Studio Hub (the list, plus the latest findings per account), up to 3 own-angle ideas in the backlog, and a short message. Free: public pages and the user's screenshots only. No scraping services, no logins, no paid tools.

Reference in this skill's folder: `references/watch-rubric.md` (what to record per post, outlier rule, pattern types, ethics).

## Step 1: The list

Follow the `studio-hub` skill and read `watch/<brand-id>`. If the user names an account, add it (max 5 per brand; if full, ask which one to drop). For each account keep `{ "handle", "platform", "why" (one line: same niche, same city, style to learn from, direct competitor), "added" }`. If the list is empty and the user asked for a watch, suggest 3 to 5 accounts from the brand's niche and region, found by search, and ask which to keep (tap choices where possible).

## Step 2: Gather recent posts

For each account, in this order of trust:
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

## Step 4: Turn it into the brand's own ideas

For the strongest 3 findings, write one idea each in the brand's voice: the pattern, the brand's own angle and hook, the format preset, and why it should work for this audience. Write them to the idea backlog (shape in the `ideation` skill) with `why_now` "watch: <pattern>" and `inspired_by` set to the post links. Never reuse another creator's script, footage, music outside the platform library, or exact title.

## Step 5: Save and tell

Save `watch/<brand-id>` = `{ "brand", "accounts": [ ... ], "ran_at", "posts": { "<handle>": [ ... ] }, "findings": [ { "pattern", "evidence": [links], "accounts": [handles], "why_it_works" } ], "gaps": [ ... ], "not_enough_data": [handles] }`.
Tell the user in at most 6 lines: the top 3 patterns with one example link each, the 3 ideas, and which accounts need screenshots next time.

## Rules

- Learn patterns, not content: inspiration, never imitation. Credit a creator when an idea is a direct response to their post.
- Public information only. Never track private accounts or individuals who are not public creators or businesses.
- Label every number with its source and date; screenshots beat secondhand numbers.
- Never use the em-dash character.
