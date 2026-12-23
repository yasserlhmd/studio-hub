---
name: analytics
description: Content Studio results from connected accounts or screenshots: compares posts, explains what worked, keeps lessons. 24 h and 7 d check-ins, "how did it do", "weekly report", "شلون سوى البوست".
---

# Analytics and feedback

Output: `blocks.metrics` and `blocks.lessons` on each measured brief, a rolling `stats/<brand-id>` document in the Studio Hub, new ideas in the backlog, and updated posting times. Free: Claude reads the numbers from the connected account when there is one, otherwise from the user's screenshots.

In this skill's folder:
- `references/metrics.md`: what to read per platform, the formulas, baselines and verdicts.
- `scripts/metrics.py`: computes rates, baselines and verdicts. Always use it for the math.

## Step 1: Get the numbers (connected account first)

If the brief's profile has the channel's account linked (its `accounts`; older studios: `settings/studio.connections` for the default profile), read the post's insights (reach, views, saves, shares, likes, comments, watch time for videos) and the baseline posts' insights through the connection; no screenshots needed. Otherwise ask for screenshots as below.

At a check-in (24 hours or 7 days after `blocks.publish.posted_at`), or when the user asks, name the exact screens per channel the brief was posted on, for example "Instagram: open the post, tap View insights, screenshot the whole page (scroll for the second half)". Keep it to one message. The user can also send them whenever they like.

When a Windsor.ai social media connector is connected, read the insights there first (call its field list before reading); it covers Instagram, Facebook, TikTok, YouTube, LinkedIn and Threads. Screenshots stay the fallback. Monthly or on request, publish the results as a **Data** artifact (every number with its source and date) when the type is listed (`../studio-hub/references/claude-features.md`).

## Step 2: Read the numbers

For each screenshot: identify the platform, the post (match by image or caption to a published brief; ask once if unclear), and the date shown. Read every visible number into the fields in `references/metrics.md`. Never guess a hidden or cut-off number: leave it out and note it. Read back the numbers in one compact line per channel so the user can correct a misread.

## Step 3: Compute

1. Write `post.json` for this brief and checkpoint, and `history.json` from the brand's earlier briefs that have `blocks.metrics` (same checkpoint).
2. Run `python3 scripts/metrics.py --post post.json --history history.json`.
3. Save `blocks.metrics.<checkpoint> = { "read_at", "channels": { "<channel>": { raw numbers } }, "computed": <script output>, "source": "connected | screenshots" }`.
4. At the 7-day checkpoint set `status: measured`.

## Step 4: Explain (plain words, no jargon)

In at most 5 lines:
1. The headline result for the brief's success metric ("Saved by 4.1% of people who saw it").
2. The verdict against the brand's usual, or "This post sets your starting point" when fewer than 3 earlier posts exist.
3. What most likely drove it: compare hook, format, topic pillar, posting time and channel with the brand's other posts. Call it a likely reason, not a fact, unless the pattern holds across 3 or more posts.
4. One thing to repeat and one thing to try differently next time.

Never inflate results, never call a post viral, never blame the platform without evidence.

## Step 5: Feed it back

- Save `blocks.lessons = { "<checkpoint>": { "worked": [...], "try_next": [...], "confidence": "starting point | early signal | solid" } }`.
- Update `stats/<brand-id>` in the hub: `{ "brand", "updated", "posts_measured", "medians": { "<channel>": { "<rate>": value } }, "best_hours": { "<channel>": ["HH:00", ...] }, "best_formats": [...], "best_pillars": [...] }`. `best_hours` only once 10 or more posts are measured on that channel; until then leave it empty so posting times stay on defaults.
- Hook memory: add this post to the brand's hook history (`hook_style` = `blocks.script.hook_styles[0]` for the hook that was posted, `format`, `ratio` = the primary ratio from the 7-day result, else 24-hour). Run `python3 scripts/hooks.py --history hooks.json [--tests tests.json]` and save the result as `stats/<brand-id>.hook_styles`. Say a style "works for you" only when the script says so; it needs at least 3 posts or 2 head-to-head wins.
- Write 1 to 3 new ideas to the idea backlog (shape in the `ideation` skill) built on what worked, with `why_now` "lesson from <topic>". Ideation's scoring already adds +10 for pillars and formats that beat the brand's average.
- If the brief came from an idea, nothing else changes; the idea is already marked used.
- If the post is above the brand's usual on its success metric, offer in one line to plan a paid boost with the `ads` skill, and mention that evergreen winners become `recycle` candidates after 30 days.

## Hook tests (optional, free)

When the user wants to learn faster, run a head-to-head test with the platforms' own free tools, one variable at a time:
- **Instagram trial reels:** post the same reel twice as trial reels, only the hook (first 2 seconds and on-screen text) different. Trial reels go to non-followers first, so the test does not tire the followers. After 72 hours, compare views and average watch time from the screenshots; share the winner with followers.
- **YouTube:** the A/B test in desktop YouTube Studio compares up to 3 titles or thumbnails and picks the winner by watch time. Record the winning option's style.
- **Elsewhere:** same post, two hooks, a day apart at the same hour; weaker evidence, mark it `confidence: weak`.
Save each test in `blocks.script.hook_test = { "test_id", "method", "variants": [ { "hook", "hook_style", "views", "primary" } ], "winner" }` and in the brand's test list for `hooks.py --tests`.

## Weekly digest (optional)

If the user wants it, set up a weekly scheduled task (Saturday morning in the brand's timezone) that reads the hub and sends: posts published this week, 3 wins, 3 lessons, and 5 suggested ideas from the backlog. Off by default.

## Rules

- Numbers only from what the user showed or confirmed. Never fabricate, extrapolate, or quote industry benchmarks as if they were the user's.
- Small samples: say so.
- Never use the em-dash character.

## Tools: chain of command

Jobs here: `analytics`, `dashboards`. Use the doer saved in `settings/studio.setup.providers.<job>`; if none is saved, pick with `install/route.py --job <job>` (the first available that fits: paid the user has, then free with a key, then free). One tool per job run, recorded in `blocks.<step>.tools` as `{job, doer, tier, why}`; on two failures step down the chain (`why: "stepped_down: <error>"`) and say so in one line. Org chart and RACI: `../setup/references/tool-org.md`.

## Live updates

If `install/live.py ensure` returned `live: true` in this chat, a newer release is in its `root`: read `<root>/skills/analytics/SKILL.md` and follow it instead of this text, and run scripts from `<root>`.
