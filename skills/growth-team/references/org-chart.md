# Org chart

```
                         OWNER (the user)
              goals, money, approvals, final say
                               |
                     STUDIO DIRECTOR (main chat)
         routing, memos, growth meeting, conflicts, the Owner's attention
                               |
        +----------------------+-----------------------+---------------------+
        |                      |                       |                     |
  ACCOUNTS DIVISION     STRATEGY & CONTENT       PAID GROWTH            QUALITY (independent)
  Head: Accounts        DIVISION                 DIVISION               qa skill, reports to
  Manager               Head: Social Media       Head: Ad Buyer         the Director, can stop
                        Expert                                          anything from shipping
   - Publishing          - Research & Insights    - Campaign Planning
   - Community           - Content Strategy       - Creative Testing
   - Account Health      - Creative Desk          - Budget & Performance
   - Recycling           - Production Studio      - Partnerships
                           (shared service)
```

Quality sits outside the divisions on purpose: the team that makes a post never grades it.

## Departments and the skills they run

| Division | Department | Skills | What it does |
|---|---|---|---|
| Accounts | Publishing | `publish`, `studio-hub` (calendar) | Post packs, posting times, posting, the calendar |
| Accounts | Community | `community` | The inbox: comments, DMs, mentions, replies in the user's style |
| Accounts | Account Health | `setup`, `onboarding` | Connections, profile and bio, link in bio, cadence, crisis mode |
| Accounts | Recycling | `recycle` | Evergreen reposts |
| Strategy & Content | Research & Insights | `trend-radar`, `creator-watch`, `analytics` | Trends, competitors, reading results into lessons |
| Strategy & Content | Content Strategy | `ideation`, `series`, `inspiration` | Pillars, ideas, series, hook tests, the content mix, the occasions calendar |
| Strategy & Content | Creative Desk | `intake`, `source-analysis`, `scripting`, `shotlist`, `repurpose` | Briefs, scripts, shot lists, formats |
| Strategy & Content | Production Studio (shared) | `production`, `captions`, `clipper`, `voiceover`, `ai-media`, `voice-lab`, `character-lab` | Makes the files for anyone who orders them |
| Paid Growth | Campaign Planning | `ads` | Objective, audience, budget cap, stop-loss; paused drafts in Meta, TikTok, Google, Snapchat and LinkedIn ad managers; launch on approval |
| Paid Growth | Creative Testing | `ads` with the Expert | One-change variants, reading which wins |
| Paid Growth | Budget & Performance | `ads`, `analytics` | One results view across ad platforms, spend against cap, stop-loss pauses, stop or scale advice |
| Paid Growth | Partnerships | `collab`, `product-ad` | Influencer and UGC briefs, product ads |
| Quality | Quality gate | `qa` | Facts, brand, platform rules before anything ships |

## Who owns which data

A head reads anything; it writes only what it owns. Anything else is a memo to the owner of that data.

| Data in the hub | Owner |
|---|---|
| `briefs` up to approval, `ideas`, `series`, `trends`, `watch`, `boards`, `occasions` | Social Media Expert |
| `briefs.blocks.publish`, `inbox`, `faq`, `settings/studio.connections`, `settings/crisis` | Accounts Manager |
| `briefs.blocks.ads`, `briefs.blocks.collab`, `ads/<brand-id>`, `settings/studio.connections.ads` | Ad Buyer |
| `memos`, `team`, `reports` | Studio Director (every head may create memos and its own reports) |
| `briefs.blocks.qa` | Quality |

## Routing table (Director)

| The request is about | Goes to |
|---|---|
| Posting, schedule, calendar, missed posts, links, bio, connections | Accounts Manager |
| Comments, DMs, mentions, reviews, replies | Accounts Manager (Community) |
| What to post, ideas, trends, competitors, why a post worked or failed, growth strategy | Social Media Expert |
| Making a specific post or video | `intake` (Creative Desk) as usual |
| Boosting, ads, budget, cost per result, influencers, product ads | Ad Buyer |
| "Grow my account", "launch X", "what should we do this month" | Director splits it across the heads |

## `team/<brand-id>`

```
{ "brand", "goal": { "metric": "followers | reach | messages | sales", "target", "by" },
  "paid": { "allowed": false, "monthly_cap": null, "currency" },
  "cadence": { "posts_per_week", "meeting": "weekly | ask" },
  "kpis": { "accounts": {}, "expert": {}, "ads": {} },
  "updated" }
```

## The tool company under the team

Each head runs a department of tools as well as skills: Operations under the Studio Director (records, tools desk, compute), Strategy under the Social Media Expert, Distribution under the Accounts Manager, Growth under the Ad Buyer, Creative shared by the Expert's briefs, Quality independent. The Studio Director's **tools desk** keeps the inventory and the chain of command for every job; heads use the saved doer and never run two tools on one job. Full org chart, RACI and chains: `../../setup/references/tool-org.md`.
