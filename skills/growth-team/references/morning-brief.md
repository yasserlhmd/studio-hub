# Morning brief (daily, owned by the Studio Director)

A 60-second read every morning: what changed, what is due, one thing to do. Never a dashboard dump.

## Schedule and delivery

- A scheduled task runs daily at the time in `settings/studio.brief.time` (default 07:50, the profile's time zone). Push notification on.
- Delivery, from `settings/studio.brief.channels`:
  - `hub`: always. Saved as `reports/daily-<brand-id>-<YYYY-MM-DD>` and shown at the top of the Briefs tab.
  - `push`: the scheduled run's notification carries the short text (3 lines).
  - `telegram`: a private message from the user's bot to `settings/studio.brief.telegram_chat` (the user's own chat id, found after they press Start on their bot). Never to a public channel.
- Language: `settings/studio.lang`.

## Steps (one run, about 2 minutes)

1. Find the hub, read `settings/studio`, the active profile and today's date in its time zone. Several profiles: one brief per profile that has posted or has something due, in one run.
2. Gather the snapshot in parallel (only what the chain of command's doers can reach; skip silently what is not connected):
   - metrics: last 8 days of followers, reach, views, saves (the `analytics` doer: Windsor.ai, the channel connector, or the latest screenshots); `metrics_source` with the time read
   - `posts_yesterday`: title, saves, shares, reach, url
   - `today`: posts scheduled today and their times, reviews due today (hub briefs)
   - `inbox`: new and urgent counts (`inbox/<brand>`); `decisions`: open memos to the Owner
   - `days_since_post` per connected channel; `crisis` (settings/crisis)
   - `trends` (latest `trends/<brand>`), `competitor_moves` (last 48 hours from `watch/<brand>`), `occasions` (next 21 days)
   - `failed_tasks`: names of this studio's scheduled tasks whose last run failed or did not run when due (list them with the scheduling tools); `expired_connections`: channels whose connector needs a new sign-in
   - `ads`: when any campaign is active, yesterday's spend, results, target cost, month spend and cap (`ads/<brand>`, read from the ad managers)
3. Save it to a temp file and run `python3 scripts/morning_brief.py build --snapshot snap.json --out brief.json` (this skill's folder).
4. Check: no number without a source, nothing invented, no em-dash. Write the brief to `reports/daily-<brand>-<date>` (set, then never rewritten that day).
5. Send: `morning_brief.py text --brief brief.json --short --lang <lang>` as the run's final message (push) and, when chosen, the same text by Telegram privately. The full text stays on the hub.

## Rules

- At most 3 numbers, each against the 7-day average; one highlight, one watch-out, one trend, one competitor move, the next occasion, ads spend only when ads run, and exactly one action.
- Quiet day: two lines. Never pad.
- The action follows a fixed priority: urgent messages, ads over target or near the cap, reviews due, occasion prep due, repurposing a strong post, a fitting trend, a quiet channel, then tomorrow's post.
- Reads only. The brief never posts, replies, launches or spends; its buttons start a chat or open the hub.
- Missing data is left out, not estimated. If nothing at all can be read, the brief says what to connect, once a week at most.
- Record the doers used in `tools` on the report, like a brief.
