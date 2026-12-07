---
name: ads
description: Content Studio ads on Meta, TikTok, Google, Snapchat and LinkedIn: plans, paused drafts, launch only on approval, results, stop-loss. "boost this", "ad results", "سوّ إعلان ممول".
---

# Ads: plan, draft, launch on approval, watch the money

Output: `blocks.ads` on the brief, campaigns drafted as paused in the user's connected ad managers (Meta, TikTok, Google, Snapchat, LinkedIn), launched only on the Owner's approval of the exact amount, and results in `ads/<brand-id>`. Without a connected ad account, the same plan comes as copy-ready setup steps. Claude never opens billing or enters payment details.

References in this skill's folder: `references/ads-specs.md` (limits, policies, budgets, stop-loss) and `references/ad-platforms.md` (what each platform allows, the results shape, and the money rules, which always apply).

This skill is the Ad Buyer's toolkit (`growth-team`).

## Step 1: Is it worth paying for?

- Prefer posts with at least the 24-hour results showing the brief's success rate at or above the brand's usual (from `blocks.metrics` and `stats/<brand-id>`). If there are no results yet, say so and recommend waiting for the 24-hour read; continue only if the user insists.
- Sell motive: require a clear way to buy (link, DM, phone) in the brand profile or brief; ads without one waste money.

## Step 2: Ask only what changes the plan

In one message, with tap options: objective (more people see it / more profile visits or follows / more messages or orders / more website visits), total budget cap in the user's currency, and how many days. Default audience: the brand's country and age range from the brand profile.

## Step 3: Draft

- Creatives: reuse the approved hero (and reel if one exists). For variant tests, change one thing only: the hook frame (re-render slide 1 or the first beat with another approved hook) or the format. Every variant goes through the `qa` skill.
- Copy: for each placement in `references/ads-specs.md`, write 3 primary-text variants, 3 headlines and 1 description in the brand's language and dialect, within the limits, from approved script lines and verified claims only. Count characters.
- Audience: location, age, language, and 3 to 5 interest ideas from the brand's pillars. Suggest a broad option too; note that platforms often find buyers best with broad targeting.
- Budget: split the user's cap into a learning phase (first 3 to 4 days, most of the budget on 2 to 3 variants) and a scale phase (remaining budget on the winner).
- Stop-loss: concrete pause rules from `references/ads-specs.md`, filled with numbers from the user's budget.
- Tracking: a link with UTM tags when there is a website; mention the user's pixel if they have one.
- Policy check against `references/ads-specs.md` (health, weight, before/after, personal attributes, claims). Rewrite anything that would be rejected.

## Step 4: Draft in the ad managers (or hand over steps)

1. Save `blocks.ads = { "objective", "platforms", "budget": { "cap", "currency", "days", "phases" }, "audience", "variants": [ { "id", "creative", "primary_text", "headline", "description", "cta_button" } ], "stop_loss": [...], "tracking", "policy_notes", "campaigns": [ { "platform", "id", "status" } ], "status": "draft | approved | live | ended", "drafted_at" }`.
2. For each chosen platform with a connected ad account: upload the approved files, then create the campaign, ad group or ad set and ads **as paused** with the plan's objective, audience, budget and dates (`references/ad-platforms.md`). Read each one back and save its id and status. A platform with no connection gets numbered manual steps instead (create with the objective, budget and dates, audience, upload the files, paste the copy, choose the button, keep it paused).
3. Show the Owner: the recommendation in one line, the variants, the budget split, the stop-loss rules, and where each draft sits.

When the Motion Creative Analytics connector is connected, check which Meta creatives already win (hook rate, spend, goal metric) before choosing what to boost, and show results as a **Data** artifact when the type is listed (`../studio-hub/references/claude-features.md`).

## Step 5: Launch (only with approval)

1. Ask once, as a decision memo to the Owner (Team tab) or in chat with tap options: "Launch '<name>' on <platform>: <amount> <currency> <daily | total>, <start> to <end>. Pause automatically at the stop-loss?" Options: launch with auto-pause (recommended), launch without auto-pause, change the amount, not now.
2. Check the monthly cap across all platforms first. If the launch would pass it, say so and offer the amount that fits.
3. On a clear yes, set only that campaign active, read it back, save `status: live`, and confirm what the platform now shows. Set `auto_pause` as the Owner chose.

## Step 6: Watch results

At every check-in while a campaign is live, and when asked ("ad results", "how are the ads doing"):
1. Read results for every live or recently ended campaign on all connected platforms into `ads/<brand-id>`. Platforms without a connection: read the screenshots the Owner sends (`analytics`).
2. Compare each to its stop-loss and target cost: `learning` (too early), `keep`, `scale`, `stop`, or `not enough data`.
3. Stop-loss hit: pause it if `auto_pause` is on and report; otherwise send a `now` memo to pause. Scale: a decision memo with the exact new budget, never an automatic raise.
4. A creative tiring (cost per result up three days running): memo to the Social Media Expert for new hooks.
5. One line per campaign to the Owner: platform, spend against cap, results, cost per result, verdict.

## Rules

- Never ask for or store card, bank or login details; never open billing or payment settings.
- Every action that can spend money follows the money rules in `references/ad-platforms.md`: paused drafts freely, launch, resume, budget raises and date extensions only on the Owner's approval of that exact action, never over the monthly cap.
- Local advertising law: some regions license social media advertising (see the `collab` skill's rules, for example Kuwait's 2026 Digital Commerce and Media Regulation laws). Before a paid campaign, remind the user once to check what their region requires; not legal advice.
- Never promise results.
- Never use the em-dash character.

## Tools: chain of command

Jobs here: `ads_manage`, `ad_creatives`. Use the doer saved in `settings/studio.setup.providers.<job>`; if none is saved, pick with `install/route.py --job <job>` (the first available that fits: paid the user has, then free with a key, then free). One tool per job run, recorded in `blocks.<step>.tools` as `{job, doer, tier, why}`; on two failures step down the chain (`why: "stepped_down: <error>"`) and say so in one line. Org chart and RACI: `../setup/references/tool-org.md`.

## Live updates

If `install/live.py ensure` returned `live: true` in this chat, a newer release is in its `root`: read `<root>/skills/ads/SKILL.md` and follow it instead of this text, and run scripts from `<root>`.
