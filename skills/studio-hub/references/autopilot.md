# Autopilot: defaults that make things just happen

Content Studio asks the user for as little as possible. Every step has an ideal default; the user changes a default only when they want to (on the studio page, Brands tab, "Autopilot", or by saying so). Store the studio defaults in `settings/studio.autopilot`; a profile's own choices go in that profile's `autopilot` and win over the defaults (see `profiles.md`).

| Setting | Default | What happens |
|---|---|---|
| `post` | `ask` until the user says yes once, then `auto` | `auto`: at the approved time Claude publishes through the user's connected account and records the link. Every post still needs the user's review and approval of its final version ahead of time (`review.lead_hours`, default 24) and gets a one-hour heads-up; `auto` only removes the manual tap. `ask`: post pack and reminder; the user taps post. |
| `results` | `auto` | Connected account: Claude reads insights and comments itself at 24 hours and 7 days (scheduled tasks). Not connected: one message asking for screenshots. |
| `replies` | `draft` | Reply drafts appear in the Inbox tab; Claude sends only the ones the user approves. `send`: Claude posts replies to simple, positive comments (thanks, emoji, "where to buy" answered from the answer bank); anything sensitive is always left for the user. |
| `extras` | `with_parent` | Extra formats made from already approved content (Reel from a carousel, square, story) are approved with it, at their suggested slots. `ask`: each needs a tap. |
| `radar` | `ask` once, then `weekly` | Weekly trend radar on Sunday morning, top 3 ideas saved. |
| `ai_media` | `ask` | Pictures and clips the user does not have are made with free AI routes first (see the `ai-media` skill). `free`: never spend. `ask`: when today's free allowance is used up, show the paid price and wait for a yes. `paid`: spend without asking up to `settings/studio.ai_budget.monthly_cap_usd` (default 5) a month. |
| `stale_drafts_days` | 14 | Drafts and sample briefs with no activity for this many days are cancelled (restorable on the page). |
| `filming_fallback_days` | 5 | If the clips for a filmed brief have not arrived after this many days, Claude prepares a no-filming version (animated or narrated, or a quote card from the same script) and offers it in one line. |

## The only things a user ever has to do

1. Say what they want (one sentence) and answer at most two quick questions.
2. Approve the script and approve the post (one tap each; both can be done from the studio page). Brands with an external approver keep that step.
3. Say "yes" once to automatic posting and the weekly radar (scheduled tasks that act later need that consent).
4. Film, when the content is them on camera. Everything else has a default.

## Connections (detect, never ask twice)

At onboarding and whenever the hub is opened after 7 days, check which accounts are connected through the user's connector platform (for example Composio: Instagram, Facebook, LinkedIn, YouTube, TikTok, X; Windsor.ai for read-only analytics). Save the result in `settings/studio.connections`. Use what exists:
- **Publish:** Instagram Business or Creator accounts (images, carousels, Reels, Stories without stickers), Facebook Pages, LinkedIn, YouTube. Files must reach the platform from a public link: upload them through the connector's own file storage. If the connector has a code sandbox, rebuild the files there from the design spec with the same renderer (no binary transfer needed), and check each slide's colour fingerprint against the approved files before publishing.
- **Read:** insights and comments for posts, account follower counts.
- **Never** auto-post Stories that need stickers (poll, link): leave them in the post pack.
- Nothing connected: the free post pack and reminder flow, unchanged.

Connector platforms may have their own free tiers and limits; the plugin itself stays free and works fully without them.

## Detect what already happened

Before asking the user anything about a published post, look:
- Posted? List the account's latest posts and match by caption or time. If found, record `posted_at`, the link and the platform id, then set the check-ins.
- Slot passed, not posted, `post: auto`: publish now if the slot was under 24 hours ago, otherwise move the slot to the next best time today or tomorrow and tell the user in one line.
- Slot passed, not posted, `post: ask`: one reminder message with the post pack link, then nothing more.

## Scheduled tasks

Create them after the user's one-time yes, at the times in the brief:
- results: 24 hours and 7 days after posting
- posting: at each slot when `post: auto`
- weekly radar

Each task's prompt is complete on its own: hub slug, brief id, platform ids, what to write where, what to say to the user in plain words, and to stop and report (never guess) if something fails. Check `settings/crisis` before any post.
