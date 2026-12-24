# Tool company: org chart, RACI and chain of command

Content Studio runs like a small company. People (the Owner and the growth team) decide; skills do the work; tools are the staff and equipment each skill calls. Many tools can do the same job, so every job has one **chain of command**: who does it first, who steps in next.

## First principles

1. **One job, one doer.** Each run of a job uses one tool. Other capable tools are backups, never doing the same job at the same time.
2. **Most capable available first.** A chain runs from the most capable to the least: **paid** (only when the user already has it or opted in), then **free with a key or account**, then **free with nothing**. The last link always works.
3. **Fit before rank.** A candidate with a `fits` note is used only when that is true (for example Canva only when the user keeps designs in Canva).
4. **Fail down, never sideways.** If the chosen tool fails twice, use the next available link and tell the user in one line. Never retry a paid call that may have run.
5. **Nothing is bought or connected by Claude.** Paid tools come in only through the user's choice (`paid-options.md`, the paid boost advisor); a key or connector the user added is that choice.
6. **Names only.** The inventory lists tool, connector and key names; secret values are never read, stored or shown.

## How it runs

1. Setup takes the inventory: tool name prefixes in the session, connected toolkits, artifact types, Claude skills, key names, paid plans the user said they have, `paid_mode` (`off`, `ask` or `on`), device.
2. `python3 install/route.py --inventory inv.json --all` picks the doer for every job; save `providers` and the backups in `settings/studio.setup.providers` and `settings/studio.setup.chain`.
3. Every skill reads `settings/studio.setup.providers.<job>` before a job and uses that doer. Re-run routing when a connector, key or plan changes, after a doer fails, or every 7 days.
4. Paid with `paid_mode` `ask`: ask once per job with the price (the advisor), then remember the answer.

## Keeping order (strict)

- **Record every doer.** Each job run adds `{ "job", "doer", "tier", "why" }` to `blocks.<step>.tools` in the brief (`why` is empty when the saved doer was used).
- **Only three reasons to differ** from the saved doer: `stepped_down: <error>` (it failed twice), `fits: <reason>` (the saved doer does not fit this piece), `user_asked`. Anything else is out of order.
- **The QA gate checks it** with `python3 install/route.py audit --brief brief.json --providers providers.json` and fails the piece until it is fixed or explained.
- **Roles keep their lanes:** the RACI's R does the job, A answers for it, only the Owner approves public, paid or personal steps; a head never runs another department's job without a memo (`../../growth-team/references/memos.md`).
- **Weekly:** the growth meeting lists step-downs and failures, and the tools desk re-routes.

## Org chart

```
Owner (goals, money, approvals)
  Studio Director (routing, memos, weekly brief)
    Operations: records (Studio Hub), tools desk (inventory, chain of command, schedules), compute (GPU router)
    Strategy (Social Media Expert): research (web, trends, competitors), planning (ideas, boards, inspiration)
    Creative: writing, design, motion, generative, audio, video, character
      Director (every video): treatment, orders to the workers, picture and sound review, lessons
    Distribution (Accounts Manager): publishing, community, partnerships
    Growth (Ad Buyer): analytics, ads
  Quality (independent): QA gate, reports to the Owner
```

RACI: **R** responsible (the skill that does it), **A** accountable (the role that answers for it), **C** consulted, **I** informed. Approvals of anything public, paid or about a real person always sit with the Owner.


## Operations (Studio Director): records, tools desk, compute

| Job | R | A | C | I | Chain of command (first available that fits) |
|---|---|---|---|---|---|
| Studio Hub records and dashboard (`hub_records`) | `studio-hub` | Studio Director |  | Owner | Studio Hub artifact with its database (Free) > Briefs kept in chat and as files (Free) |
| Content library: stage folders, platform file names, archive, LIBRARY.md (`library`) | `studio-hub` | Studio Director | Production, Publish | Owner | Claude's Library: stage folders, one artifact per video, index page (Free (key)) > library.py in a connected folder on the user's computer (Free (key)) > library.py in the workspace, copied to Google Drive (Free (key)) > library.py in the workspace, files sent in the chat (Free) |
| Morning brief (daily summary) (`daily_brief`) | `growth-team` | Studio Director | Social Media Expert, Ad Buyer, Accounts Manager | Owner | Private Telegram message from the user's bot (extra channel) (Free (key)) *if the user chose Telegram and pressed Start on the bot* > Scheduled task with push, saved on the hub (Free) |
| Tool inventory and chain of command (`tool_routing`) | `setup` | Studio Director | `qa` | Owner | install/route.py with the setup inventory (Free) |
| Newest release in every chat, without a new chat (`version_check`) | `intake` | Studio Director | `setup` | Owner | install/live.py: newest release used for the rest of the chat (Free) > Read the newest skills from GitHub with web fetch (phone chat) (Free) |
| Reminders and scheduled runs (`scheduling`) | `publish` | Accounts Manager |  | Owner | Phone calendar tools in the Claude app (Free) > Claude scheduled tasks (Free) > Time written in the post pack (Free) |
| GPU time for open models (`gpu`) | `ai-media` | Studio Director |  | Owner | Hugging Face PRO or Modal (Paid) > Kaggle GPU (about 30 h a week) (Free (key)) > Hugging Face Spaces (free account minutes) (Free (key)) > CPU in Claude's workspace or the user's computer (Free) |
| The user's own files and footage (`files_in`) | `intake` | Accounts Manager |  | Owner | Google Drive connector (Free (key)) > Desktop app connected folders (Free) > Attach in chat (Free) |

## Strategy (Social Media Expert): research, planning

| Job | R | A | C | I | Chain of command (first available that fits) |
|---|---|---|---|---|---|
| Live web research and facts (`web_research`) | `scripting` | Social Media Expert | `qa` | Owner | Bright Data (scrape, search, datasets) (Paid) > Composio web and news search (wallet, fractions of a cent) (Paid) > Consensus, PubMed, Elicit, SciSpace for studies (Free (key)) *if health, nutrition, science claims* > Claude web search and fetch (Free) |
| Trends and niche news (`trend_signals`) | `trend-radar` | Social Media Expert |  | Owner | Composio news and social search (Paid) > last30days skill: engagement-ranked trends from Reddit, YouTube, X, TikTok and more (Free (key)) > Claude web search (Free) > The user's screenshots of trend pages (Free) |
| Competitor study and ads (`competitors`) | `creator-watch` | Social Media Expert | Ad Buyer | Owner | Bright Data social and ad scrapers (Paid) > Motion Creative Analytics (competitor ad library) (Free (key)) > last30days skill: what the watched accounts and their topics did in the last 30 days (Free (key)) > Public pages, Meta Ad Library, web search (Free) > The user's screenshots (Free) |
| Brainstorms, pillars, series and campaign plans (`ideas_boards`) | `ideation` | Social Media Expert | Studio Director | Owner | Whiteboard artifact type (Free) > Ideas tab on the hub (Free) |
| Moodboards and references (`inspiration`) | `inspiration` | Social Media Expert |  | Owner | Figma connector (the user's files) (Free (key)) > Canva connector (the user's designs) (Free (key)) > Are.na, Behance, Dribbble, LottieFiles, screenshots (Free) |

## Creative: writing, design, motion, generative, audio, video, character

| Job | R | A | C | I | Chain of command (first available that fits) |
|---|---|---|---|---|---|
| Scripts, captions, replies in the user's style (`writing`) | `scripting` | Social Media Expert | `qa` | Owner | Claude itself, with the profile voice and reply style (Free) |
| Posts, carousels, covers, stories for posting (`stills`) | `production` | Social Media Expert | `qa` | Owner | Canva Pro with the user's brand kit (Paid) *if the user keeps designs in Canva* > Figma connector (Free (key)) *if the user keeps templates in Figma* > Built-in renderer (render.py) with the brand kit (Free) |
| Diagrams and infographics for carousels (`diagram`) | `production` | Social Media Expert | `qa` | Owner | Diagram Design skill (brand-styled HTML and SVG, PNG export) (Free) > render.py and animate.py draw scenes (Free) |
| Editable copy of a design for the user (`editable_design`) | `production` | Social Media Expert |  | Owner | Canva design in the user's account (Paid) > Figma file (Free (key)) *if the user keeps designs in Figma* > Design artifact type (Free) > Rendered PNGs only (Free) |
| Brand kit per profile (`brand_kit`) | `onboarding` | Studio Director |  | Owner | Canva brand kit (Paid) > Design System artifact type (Free) > Colours and fonts in brands/<id> (Free) |
| Animated video from code, motion graphics (`motion`) | `production` | Social Media Expert | `qa` | Owner | HyperFrames by HeyGen (cloud HTML video project) (Free (key)) *if the user wants a shareable cloud project* > animate.py (kinetic text, counters, charts, drawings) (Free) > motion.py (Lottie, animated icons) (Free) |
| AI images and character pictures (`ai_image`) | `ai-media` | Social Media Expert | `qa` | Owner | Nano Banana or FLUX on fal (Paid) > Composio image generation (wallet) (Paid) > ChatGPT images on the user's plan (hand-off: handoff.py prompt --app chatgpt) (Paid) > Higgsfield app images (hand-off) (Paid) > Google Flow, Nano Banana Pro (hand-off: handoff.py prompt --app flow) (Free (key)) > Hugging Face Spaces (FLUX) (Free (key)) > Cloudflare Workers AI (about 150 a day) (Free (key)) > FLUX.2 klein on Kaggle (Free (key)) > Pollinations (no key) (Free) > Free stock and vector art (Free) |
| AI video clips (`ai_video`) | `ai-media` | Social Media Expert | `qa` | Owner | Kling or Veo on fal (Paid) > Higgsfield app (hand-off: handoff.py prompt --app higgsfield) (Paid) > Google Flow, Veo 3.1 with sound (hand-off: handoff.py prompt --app flow) (Free (key)) > Wan on a Hugging Face Space (Free (key)) > Moving stills and animate.py (Free) |
| Stock photos, video, icons (`stock_media`) | `production` | Social Media Expert |  | Owner | Envato (Paid) > Pexels and Pixabay (free keys) (Free (key)) > Openverse, Wikimedia, NASA, museums, Iconify (Free) |
| Music and sound under the video (`music`) | `voiceover` | Social Media Expert |  | Owner | Epidemic Sound (Paid) > Freesound (free key) (Free (key)) > Openverse audio, Wikimedia (Free) > animate.py procedural beat (Free) |
| Narration (`voiceover`) | `voiceover` | Social Media Expert | `qa` | Owner | ElevenLabs (Paid) > Fish Audio voice (voicelab.py say --route fish; free model is personal use only) (Free (key)) > Arabic narrator on Hugging Face (Bayan) then X-VC (Free (key)) > Narrator voices (narrators.py, business use allowed) (Free) > Piper voices offline (from Hugging Face or its GitHub mirror) (Free) > The user's own reading (Free) |
| The user's cloned or changed voice (consent) (`voice_clone`) | `voice-lab` | Studio Director | `qa` | Owner | ElevenLabs instant clone (Paid) > Fish Audio clone from a 10 second sample (voicelab.py say --route fish; free model is personal use only) (Free (key)) > X-VC voice change on Hugging Face (Free (key)) > Chatterbox on Kaggle (Free (key)) > A copy of the user's own voice, made where Claude works (voicelab.py own, then say; nothing uploaded) (Free) > The user's own cleaned reading (Free) |
| Captions from speech (`captions`) | `captions` | Social Media Expert | `qa` | Owner | ElevenLabs Scribe (Paid) > Groq large Whisper (Free (key)) > Local Whisper (Free) > Captions typed from the script (Free) |
| Talking character, presenter or podcast (consent for real people) (`talking_character`) | `character-lab` | Studio Director | `qa` | Owner | Hedra Character-3 through the Hedra connector (the user's subscription) (Paid) > Hedra Character-3 API (paid_hedra.py, up to 4 speakers) (Paid) > Kling AI Avatar v2 on fal (paid_fal.py avatar) (Paid) > Higgsfield lip-synced dialogue (hand-off) (Paid) > HeyGen lip sync (Paid) > Veo 3.1 scene with its own speech on fal (paid_fal.py scene) (Paid) *if a short scene of 8 seconds or less where the AI also makes the voices* > LeapTalk and LatentSync on Hugging Face (Free (key)) > LatentSync on Kaggle (Free (key)) > animate.py cartoon or anime presenter and dialogue with lip sync (Free) *if an original cartoon or anime character* > Moving still with the voice (Free) |
| Long video to shorts (`clipper`) | `clipper` | Social Media Expert |  | Owner | OpusClip (Paid) > Descript social clips (Paid) > Built-in clipper with face following (Free) |
| Edit, assemble and finish video (`video_edit`) | `production` | Social Media Expert | `qa` | Owner | Descript (edit by text) (Paid) > assemble.py and grade.py (FFmpeg) (Free) |
| Docs, reports, briefs to comment on (`documents`) | `scripting` | Social Media Expert |  | Owner | Docs artifact type (Free) > Word file (docx skill) (Free) > render_doc.py PDF (Free) |
| Decks and media kits (`decks`) | `collab` | Social Media Expert |  | Owner | Slides artifact type (Free) > PowerPoint file (pptx skill) (Free) > render_doc.py deck (Free) |
| Translated version (`translation`) | `repurpose` | Social Media Expert |  | Owner | HeyGen video translation (Paid) > Cloned voice on Kaggle plus LatentSync (Free (key)) > Translated captions (Free) |

## Distribution (Accounts Manager): publishing, community, partnerships

| Job | R | A | C | I | Chain of command (first available that fits) |
|---|---|---|---|---|---|
| Posting and scheduling (`posting`) | `publish` | Accounts Manager | `qa` | Owner | Buffer or Metricool (Paid) > Connected channels through Composio (Free (key)) > Postiz (self-hosted) (Free (key)) > Post pack and reminder (Free) |
| Read comments, DMs, mentions (`inbox_read`) | `community` | Accounts Manager |  | Owner | Connected channels through Composio (Free (key)) > Windsor.ai social media (read only) (Free (key)) > The user's screenshots (Free) |
| Send approved replies (`inbox_send`) | `community` | Accounts Manager |  | Owner | Hub Send now through the user's connector (Free (key)) > Claude sends through the connector in chat (Free (key)) > Copy reply and post in the app (Free) |
| Collab outreach drafts (`outreach`) | `collab` | Ad Buyer |  | Owner | Gmail drafts (never sent without approval) (Free (key)) > Message text in chat (Free) |

## Growth (Ad Buyer): analytics, ads

| Job | R | A | C | I | Chain of command (first available that fits) |
|---|---|---|---|---|---|
| Results and insights (`analytics`) | `analytics` | Social Media Expert | Ad Buyer | Owner | Metricool (Paid) > Windsor.ai social media (Free (key)) > Insights through connected channels (Free (key)) > Insight screenshots (Free) |
| Dashboards and reports (`dashboards`) | `analytics` | Social Media Expert |  | Owner | Data artifact type (Free) > Hub Team tab and growth brief (Free) |
| Ad drafts, launch on approval, results (`ads_manage`) | `ads` | Ad Buyer | `qa` | Owner | Meta, TikTok, Google, Snapchat, LinkedIn ad managers through Composio (Free (key)) > Plan and step-by-step setup for the user (Free) |
| Which ad creatives win (`ad_creatives`) | `ads` | Ad Buyer |  | Owner | Motion Creative Analytics (Free (key)) > Ad manager numbers (Free) |

## Quality (independent): QA gate

| Job | R | A | C | I | Chain of command (first available that fits) |
|---|---|---|---|---|---|
| Quality gate before posting (`quality`) | `qa` | Quality | Social Media Expert | Owner | QA skill with visual checks (Free) |
| Video direction: treatment, orders, picture and sound review, lessons (`video_direction`) | `director` | Owner | Production, Voice lab, `qa` | Owner | director.py treatment and review with ffmpeg, viral.py scorecard (Free) > The Director looks at frames and listens with the checklist (Free) |
| Speech check: every sentence heard and compared with the script before it goes on the video (`speech_check`) | `captions` | Quality | Voice lab, Production | Owner | Groq large Whisper (speech_check.py) (Free (key)) > Local Whisper (speech_check.py) (Free) > The user listens line by line with the script (Free) |

Source of truth: `install/tool_chain.json` (`route.py check` validates the order and the free fallback). Keep this page in step when a chain changes.
