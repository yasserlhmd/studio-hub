---
name: trend-radar
description: Content Studio trends in a niche and region judged for stage, fit and risk, turned into on-brand ideas. Weekly, "what's trending", "trends in my niche", "شنو الترند".
---

# Trend radar: what is moving, and what fits this brand

Output: a radar report at `trends/<brand-id>-<YYYYMMDD>` in the Studio Hub, the top suggestions written to the idea backlog with expiry dates, and a short message to the user. Never invent a trend, a number or a source.

References in this skill's folder:
- `references/sources.md`: where to look, by trend type and region, and what each source is good for.
- `references/rubric.md`: lifecycle stages, fit and risk scoring, verdicts, brand-safety rules.

## Step 1: Scope

From the request and the brand profile: brand (or "overall"), region (brand's country, then the wider region, then global), niche (the brand's pillars), languages (brand language and English), and window (default: last 14 days for topics and news, last 7 days for formats and sounds). Read the latest radar for this brand; if it is under 3 days old and the user did not ask for a fresh scan, reuse it.

## Step 2: Scan (search in parallel)

Follow `references/sources.md`. At minimum:
1. Niche news: 2 searches per pillar group, brand language and English, last 7 to 14 days.
2. Formats and sounds: the newest dated weekly roundups of short-video trends; platform trend pages when reachable.
3. Regional conversation: what is being discussed in the brand's country this week (news front pages, regional outlets).
4. Moments: the next 21 days from `../ideation/references/moments.md`.
5. If the user shared screenshots of trend pages (TikTok Creative Center, Instagram trending audio, X trends), read them first; they beat secondhand roundups.
Keep for every finding: title, what it is, source, date, link. Two independent sources, or one primary source, make a trend; a single aggregator mention is a lead to verify, not a trend.

## Step 3: Analyze each trend

With `references/rubric.md`, record:
- `type`: topic, news, format, sound, hashtag, meme, challenge, seasonal.
- `stage`: emerging, rising, peaking, fading (with the evidence for it: dates, counts, how many sources).
- `why_it_matters`: one line for this audience.
- `fit` 1 to 5 against the brand's pillars, audience, tone and language.
- `risk`: none, low, high, or avoid, with the reason (tragedy, conflict, politics, religion, health misinformation, copyrighted audio, rights of people shown, off-brand).
- `effort`: quick, standard, premium.
- `verdict`: ride (fits and is still rising or peaking), adapt (good format or topic but needs the brand's own angle), watch (too early or unclear), avoid (risk or no fit).

## Step 4: Suggest, in the brand's style

For every ride or adapt verdict, write one suggestion: `angle` (the brand's take, not a copy), `hook` in the brand's dialect, `format` and `preset` (from `../intake/references/formats.md`), `deadline` (when it will be stale), and what to verify before scripting. Never suggest copying another creator's video, using copyrighted audio outside the platform's own library, or joking about tragedies.

## Step 5: Save and hand over

1. Save the radar: `{ "id", "brand", "ran_at", "scope": { "region", "niche", "window" }, "items": [ { "id", "title", "type", "stage", "evidence": [ { "title", "url", "date" } ], "why_it_matters", "fit", "risk", "risk_reason", "effort", "verdict", "suggestion": { "angle", "hook", "format", "preset", "deadline", "verify" } } ], "avoid": [ { "topic", "reason" } ], "sources_used": [...] }`.
2. Write the top 3 ride or adapt suggestions to the idea backlog (shape in the `ideation` skill) with `why_now` "trend: <title>", `expires` = the deadline, and the evidence links.
3. Tell the user in at most 6 lines: the top 3 suggestions (hook, format, deadline), one line on what to avoid this week and why, and that the full radar is on the Trends tab.

## Crisis mode

If the scan finds a national tragedy, attack, disaster or period of mourning in the brand's country (two reliable sources, or one official announcement):
1. Read `settings/crisis`. If it is not already active, write `{ "active": true, "reason": "<one line, factual>", "region": "<country>", "since": "<iso>", "review_at": "<iso, 48 hours later>", "set_by": "trend-radar", "sources": [links] }`.
2. List briefs with `status` scheduled or awaiting_approval whose `why.motive_primary` is sell, engage or inspire, or whose tone is playful. Do not change them; tell the user in the first line of the summary that crisis mode is on, which posts are on hold, and that they can resume each one or turn crisis mode off on the studio page.
3. Never turn crisis mode off yourself. At `review_at`, ask the user whether to keep it on.
The user can also turn it on from the studio page or by saying "pause posting" or "وقف النشر".

## Weekly radar (optional)

When the user wants it, set up a weekly scheduled task (Sunday morning in the brand's timezone) whose prompt runs this skill for each brand and sends the 6-line summary. Off by default.

## Rules

- Brand safety beats reach: anything involving death, war, attacks, disasters, crime victims, politics or religion is `avoid` for humor or trend-jacking; at most a respectful, factual post if the brand normally covers it.
- Label every number and claim with its source; aggregator claims are "reported" until verified.
- Never use the em-dash character.

## Tools: chain of command

Jobs here: `trend_signals`. Use the doer saved in `settings/studio.setup.providers.<job>`; if none is saved, pick with `install/route.py --job <job>` (the first available that fits: paid the user has, then free with a key, then free). One tool per job run, recorded in `blocks.<step>.tools` as `{job, doer, tier, why}`; on two failures step down the chain (`why: "stepped_down: <error>"`) and say so in one line. Org chart and RACI: `../setup/references/tool-org.md`.
