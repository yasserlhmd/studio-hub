# Occasions planner

Owner: the Social Media Expert (`growth-team`). Turns the calendar into planned, prepared content instead of last-minute greetings.

Triggers: "upcoming occasions", "what's coming up", "plan for National Day", "international days this month", "المناسبات الجاية", "شنو المناسبات". Also run it on the first ideation of a month, in the weekly growth meeting (next 30 days), and when the brand is set up.

## Step 1: Build the list (next 90 days)

Collect, for the brand's country and niche:
1. **Fixed dates** from `moments.md` (national, international days, commercial).
2. **Hijri-based dates** (Ramadan, Eids, Islamic New Year, Gergean): one web search each, official or reputable sources; `date_status: "expected"` until announced, then `"confirmed"`.
3. **Public holidays and observances** in the brand's country from official sources, when the brand is outside the example regions or a date is unclear.
4. **Industry events** for the niche (launch events, expos, seasons), marked "verify" in `moments.md`: one search each.
5. **The user's own dates**: `brands/<brand-id>.occasions_own = [ { "name", "date": "MM-DD or YYYY-MM-DD", "type": "anniversary | launch | campaign | personal" } ]` (store opening, product launch, account anniversary). Ask once at setup: "Any dates that matter to your brand (anniversary, launches, yearly offers)?"

## Step 2: Judge fit

For each occasion give `fit` 0 to 100 and keep those at 50 or more, plus every national or major religious occasion in the brand's country (they can still be "skip" for some brands):
- Does the audience care? Does it connect naturally to a pillar? Can the brand say something true and useful, not just "happy X day"?
- **Respect:** religious and national days get sincere, on-brand tone; no sales push on solemn days; no jokes on remembrance or tragedy days. Days of mourning or sensitive conflicts: `fit` 0, or a quiet acknowledgment only if the brand normally does that.
- **Culture:** skip or reframe occasions the audience may find inappropriate in their region (for example some commercial Western holidays); say so in `why_fit`.
- No forced tie-ins: "World Emoji Day" for a law firm is a skip.

## Step 3: Angles and lead time

For each kept occasion write 2 or 3 `angles` (title plus format, in the brand's language) from the brand's pillars, and set `lead_days` by the planned format:

| Content | Start prep before the date |
|---|---|
| Story or single greeting image | 3 days |
| Carousel | 7 days |
| Reel or video | 10 to 14 days |
| Series or campaign (Ramadan, National Day, White Friday) | 21 to 30 days |
| With paid ads | add 7 days (Ad Buyer needs review time) |
| With a collab or customer videos | add 14 days |

`prep_by` = date minus `lead_days`. The lead times already leave room for the user's review, which must happen ahead of the post (`publish` skill, review lead, default 24 hours); for occasions also aim to have the final version in front of the user 2 days before the date.

## Step 4: Save and show

```
occasions/<brand-id> = { "brand", "region", "built_at", "horizon_days": 90,
  "items": [ { "id", "name", "date": "YYYY-MM-DD", "date_status": "fixed | expected | confirmed", "type": "national | religious | international | commercial | industry | own",
               "fit", "why_fit", "angles": [ { "title", "format" } ], "lead_days", "prep_by", "status": "suggested | planned | skipped | done",
               "brief": null, "source": "<https link or null>" } ] }
```

Keep past items for one year (they help next year's plan). Show the user the next 30 days in one short list: date, name, days left, prep-by date, one angle. Ask nothing; the user picks on the page (**Plan it** or **Skip** under Calendar) or in chat ("plan National Day and Arabic Language Day").

## Step 5: Prepare

- **Planned items:** when today reaches `prep_by` (check at every check-in), make a brief with `where_when.deadline` = the date and `where_when.slot` = the best time on the day or the evening before (`publish` best times), run it like any brief, and set `brief`. Tell the user in one line: "Prep for <name> starts today: <angle>."
- **Big occasions** (series or campaign lead time): the Expert writes a memo to Accounts (calendar slots) and, if paid ads are allowed, to the Ad Buyer (budget window), at `prep_by`.
- **Suggested items** still undecided 2 days before `prep_by`: one reminder line at the next check-in, then leave it.
- After the date: `status: "done"`; results feed next year's `why_fit`.

Never state a Hijri date as fixed, never invent an international day, and link `source` for anything not in `moments.md`.
