# Competitor tracking and study

Owner: the Social Media Expert, Research & Insights (`growth-team`). Builds on the watch list: finds competitors on its own as well as taking the user's, studies them, tracks changes over time, and turns it into suggestions.

## 1. Find competitors (always, in addition to the user's list)

At setup, on "find my competitors", and monthly, search for accounts in four groups, in the brand's language and English, using its niche, products, city and country:

| Type | What it means | Example search |
|---|---|---|
| `direct` | Same offer, same market | "<product> <city> instagram", "best <product> in <city>" |
| `indirect` | Different offer, same customer need or budget | "<customer need> <city>" |
| `aspirational` | Bigger or best-in-class accounts in the niche, any region | "<niche> top creators", "<niche> brand instagram" |
| `rising` | Small or new accounts growing fast or getting press now | "new <product> <city> 2026", local news, listicles |

Use web search, the platform's public pages, maps and review listings for local businesses, and press. For each candidate record `handle`, `platform`, `type`, one line `why`, and the link where it was found. Propose the best 3 to 6 that are not on the list, as tap choices; the user keeps or drops them. Never add an account the user rejected before (`rejected` list).

List size: up to 10 per brand (about 5 competitors and 5 creators to learn from). Full list: ask which to replace.

## 2. Study each competitor (first time, then monthly)

One short profile per account, from public pages, its last 30 days of posts, reviews, and the user's screenshots:
- **Positioning:** who it speaks to and what it promises, in one line.
- **Pillars and tone:** 3 to 5 recurring topics; formal, friendly, funny.
- **Offer:** visible products, prices, offers, delivery, booking. Quote only what is shown, with the date.
- **Rhythm and formats:** posts per week, format mix (reels, carousels, images, stories if visible), best days and hours.
- **What works:** outliers and patterns (`watch-rubric.md`).
- **Paid ads:** whether ads are running, read from public ad libraries when they can be fetched (Meta Ad Library, TikTok Creative Center top ads, Google Ads Transparency Center). Note count, formats and main message; never guess spend.
- **Audience signal:** repeated questions, complaints and praise in public comments and reviews.
- **Strengths and weaknesses** compared with the user's brand, plainly.

## 3. Track over time (every run)

Save a snapshot per account: date, visible followers, posts in the last 30 days, format mix, median visible views or likes, number of outliers, ads running (yes, no, unknown). Compare with the previous snapshot and log **moves** that matter:
- follower jump of 10% or more in a month, a post at 5 times its median, a new series or format, a price or offer change, a new product or branch, ads started or stopped, a collab with a known creator, a crisis in their comments.

## 4. Suggestions (always end with these)

Three kinds, at most 5 in total, each tied to evidence:
- **Ideas** (to the backlog, shape in the `ideation` skill, `why_now` "competitor: <pattern>"): the brand's own angle on a pattern that works.
- **Differentiate:** where the brand can stand apart: a gap nobody covers, a weakness customers complain about, a tone nobody uses.
- **Respond:** an answer to a move: an offer worth matching or not, a counter-campaign idea, a format to test. Moves that touch ads go to the Ad Buyer as a memo; profile or response-time gaps go to the Accounts Manager.

Never suggest copying, attacking or naming a competitor in public content. Compare ideas, never people.

## 5. Shape (`watch/<brand-id>`, added to the existing fields)

```
accounts: [ { "handle", "platform", "type": "direct | indirect | aspirational | rising | creator", "why", "source": "user | found", "found_at_url", "added" } ],
rejected: [ "<handle>" ],
profiles: { "<handle>": { "positioning", "pillars": [], "tone", "offer", "rhythm", "formats", "ads": "running | none | unknown", "audience_signal", "strengths": [], "weaknesses": [], "studied_at" } },
snapshots: { "<handle>": [ { "at", "followers", "posts_30d", "formats": {}, "median", "outliers", "ads" } ] },
moves: [ { "at", "handle", "what", "evidence": "<https link>", "response": "<suggestion id or null>" } ],
suggestions: [ { "id", "kind": "idea | differentiate | respond", "text", "evidence": [], "to": "expert | accounts | ads", "status": "new | used | dismissed" } ]
```

Every number carries its source and date. Missing stays empty, never zero.
