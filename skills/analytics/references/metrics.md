# Metrics: what to read and how to compare

## Read from screenshots (easy tier)

Ask for screenshots of each post's insights page. Read only numbers that are visible; never estimate a missing number. Record the platform's own labels in `raw` and map them to the fields below. Abbreviations: 1.2K = 1200, 3.4M = 3400000; Arabic-Indic digits convert to Western.

| Field | Instagram (post insights) | TikTok (post analytics) | X (post analytics) | Threads | YouTube Shorts |
|---|---|---|---|---|---|
| views | Views | Video views / Post views | Impressions | Views | Views |
| reach | Accounts reached | Reached audience | (not shown) | (not shown) | Unique viewers |
| likes | Likes | Likes | Likes | Likes | Likes |
| comments | Comments | Comments | Replies | Replies | Comments |
| shares | Shares | Shares | Reposts + Quotes | Reposts + Quotes | Shares |
| saves | Saves | Favorites / Saves | Bookmarks | (not shown) | (not shown) |
| profile_visits | Profile activity, Profile visits | Profile views | Profile visits | (not shown) | (not shown) |
| follows | Follows | Followers gained (if shown) | New follows | (not shown) | Subscribers |
| link_clicks | Link clicks / External link taps | (not shown) | Link clicks | (not shown) | (not shown) |
| watch_time_avg_s | (reels only) Average watch time | Average watch time | (not shown) | (not shown) | Average view duration |
| completion_rate | (reels only) | Watched full video % | (not shown) | (not shown) | (not shown) |
| non_follower_pct | Non-followers % of reach | (not shown) | (not shown) | (not shown) | (not shown) |

Platforms rename these often; map by meaning, and note any label you were unsure of in `notes`.

## Derived rates (computed by `scripts/metrics.py`)

Denominator is `reach` when present, else `views`.
- engagement_rate = (likes + comments + shares + saves) / denominator
- save_rate = saves / denominator
- share_rate = shares / denominator
- comment_rate = comments / denominator
- follow_rate = follows / denominator
- click_rate = link_clicks / denominator

## Success metric by motive

| Motive | Primary rate | Secondary |
|---|---|---|
| teach | save_rate | share_rate |
| sell | click_rate (or DMs/orders the user reports) | profile_visits |
| inform | reach (or views) | share_rate |
| inspire | share_rate | follow_rate |
| engage | comment_rate | engagement_rate |
| advocate | share_rate | reach |

## Baseline and verdict

- Baseline = median of the same rate across the brand's measured posts on the same channel, excluding this post, from the last 90 days.
- Fewer than 3 earlier measured posts: no baseline. Say "This post sets your starting point" and give no verdict. Never invent industry benchmarks.
- 3 or more: ratio = this / baseline. 1.3 or more "above your usual", 0.77 to 1.3 "about your usual", under 0.77 "below your usual". Confidence: 3 to 9 posts "early signal", 10 or more "solid".

## Checkpoints

- 24 hours: early read; reach still growing. Compare only to other 24-hour reads.
- 7 days: final read for the post. Set status `measured`.
Store each checkpoint separately; compare like with like.
