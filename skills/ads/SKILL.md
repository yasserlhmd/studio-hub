---
name: ads
description: Plans paid promotion for a Content Studio post that already works organically: ad copy and creative variants within each platform's limits, audience, budget cap and stop-loss rules, a test plan, policy checks and step-by-step Ads Manager setup. Never spends money; the user launches and controls any spend. Used when the user says "boost this", "run an ad", "promote this post", "ad plan", "سوّ إعلان ممول", "أبي أروّج البوست".
---

# Ads drafts: free tooling, paid media stays with the user

Output: `blocks.ads` on the brief, a plan the user can copy into Meta Ads Manager or TikTok Ads Manager, and creative variants re-rendered from approved assets. Content Studio never creates live campaigns, enters payment details, or spends.

Reference in this skill's folder: `references/ads-specs.md` (limits, policies, budgets, stop-loss).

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

## Step 4: Hand over

1. Save `blocks.ads = { "objective", "platforms", "budget": { "cap", "currency", "days", "phases" }, "audience", "variants": [ { "id", "creative", "primary_text", "headline", "description", "cta_button" } ], "stop_loss": [...], "tracking", "policy_notes", "status": "draft", "drafted_at" }`.
2. Show the user: the recommendation in one line, the variants (copy-ready), the budget split and stop-loss rules, then numbered setup steps for Ads Manager (create campaign with the objective, set budget and dates, audience, upload the variant files, paste copy, choose the CTA button, set the campaign to paused, review, then publish when ready).
3. Remind them: the money and the launch are theirs; send screenshots of the ad results daily or at the end, and the `analytics` skill will read them.

## Rules

- Never ask for or store card, bank or login details.
- Kuwait: advertising products or services on social media is licensed (Digital Commerce Law, Decree-Law No. 10 of 2026; Media Regulation Law, Decree-Law No. 102 of 2026, expected in force April 2027). Before a paid campaign, remind the user once to check the licence their business needs; not legal advice.
- Never promise results.
- Never use the em-dash character.
