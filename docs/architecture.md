# Architecture (for contributors)

## Shape

Content Studio is a Claude plugin: a folder of skills (`skills/<name>/SKILL.md`) with references and small scripts. There is no server.

- **Brain:** Claude, following the skills.
- **Memory:** the Studio Hub, an artifact page with a small database.
- **Hands:** free command-line tools (Playwright, FFmpeg, faster-whisper, rembg, sherpa-onnx).

## Process map (BPMN summary)

Pools:
- **Owner:** the user, the main stakeholder and final say.
- **Growth team:** Studio Director (main chat) with the Accounts Manager, Social Media Expert and Ad Buyer as agents; Quality independent.
- **Studio Hub:** the dashboard and database (Team, Inbox, Calendar, Trends tabs), with Claude page features: Ask Claude (New version, More hooks), Send now through the owner's connector, Listen, Comment, Export, Install app.
- **Claude artifacts:** Design, Design System, Data, Docs, Slides and Whiteboard, for outputs the owner keeps and edits.
- **Content engine:** the skills.
- **Tool company:** every job has one chain of command (`install/tool_chain.json`): the most capable available tool first (paid the user has, then free with a key, then free), one doer per run, step down on failure. The Studio Director's tools desk keeps the inventory and routes (`install/route.py`).
- **Platforms and tools:** social apps, ad managers, trend sources, free engines.

```
0 Setup (inventory of names, route every job by its chain of command, save doers and backups; re-route on change, failure or weekly) -> 0b Profile (pick or create)
-> 0b2 Brand kit (Design System artifact per profile, if the type is listed)
-> 0c Growth team setup (goal, ads cap, weekly meeting)
Owner intention -> 1 Intake -> Route?
   team / growth / ads / inbox / calendar -> Studio Director routes to a head (direct "Ad buyer: ..." or indirect split)
   vague  -> 2 Ideation (fed by 16 Trend radar, 17 Competitor watch, 18 Series, 26 Inspiration, 35 Occasions) -> owner picks
   remix  -> 3 Source analysis + rights -> owner approves plan
   defined
-> 4 Research + scripting (long scripts also as a Docs artifact for comments) -> owner approves -> Real footage?
   yes -> 5 Shot list + footage check -> owner films (long recordings -> 20 Clipper)
-> 6 Production (+ talking cartoon or anime presenters and two-host podcasts with lip sync; animate.py motion from code: kinetic text, counters, charts, drawings; cutouts, 23 free stock, 24 AI media; editable Design / Slides artifact beside the rendered files) -> 6d Cinema finish -> 6e Motion graphics
   -> speech? 19 Captions | narrated? 21 Voiceover (32 Voice lab) -> 19 | on screen? Director (treatment, orders, picture and sound review, lessons) then 33 Character lab (consent; optional paid animators: Hedra, Kling Avatar, Veo 3.1, HeyGen, Higgsfield, only when the user connects them; Google Flow, ChatGPT and Higgsfield as app hand-offs; Fish Audio voice)
-> 7 Repurpose -> 8 QA gate (fix loop to 6)
-> 9 Review ahead of time (final version to the owner >= review lead before the slot, default 24 h; feedback loop; not approved 1 h before -> move slot)
-> Crisis mode on? yes: hold | no -> 10 Publish (connected channel, 1 h heads-up "hold") or post pack -> posted
-> 24 h / 7 d results (Windsor.ai if connected, else screenshots) -> 12 Analytics + lessons (Data artifact) -> 14 Recycle | boost candidate -> 13 Ad Buyer
13 Ads: plan -> paused drafts in Meta / TikTok / Google / Snapchat (LinkedIn, X after approval) -> owner approves exact amount -> launch
   -> results across platforms -> stop-loss (auto-pause only if owner chose) | scale (owner approves new budget)
11 Inbox: comments, DMs, mentions -> drafts in the owner's style (hub: New version) -> owner approves / ignores -> send approved (chat, or hub Send now through the owner's connector) -> learn from edits
35 Occasions: 90-day list -> owner plans / skips -> prep-by date -> brief (back to 1)
17 Competitors: search + owner list -> monthly study -> snapshots -> moves -> suggestions (idea / stand apart / respond)
Memos: heads <-> heads; to owner only for money, going public, risk, real choices, owner-only facts, goal off track
Daily 7:50 morning brief (scheduled) -> snapshot from hub + connectors -> 3 numbers, today, highlight / watch, trend, competitor, occasion, ads spend, one action -> hub card + push + private Telegram (reads only)
Weekly growth meeting -> reports from each head -> growth brief (Data or Slides artifact) -> owner decisions -> heads act
Brainstorms, pillars, series and campaign plans -> Whiteboard artifact (optional) -> picks to ideas/
Any job -> read saved doer -> run -> fails twice? step down the chain, tell the owner, re-route
Release -> version guard -> GitHub -> marketplace sync -> hub republishes only if hub-version changed -> "What's new"
```

The rendered BPMN with build status per process lives on the roadmap page.

## Data model (Studio Hub database)

| Path | Shape defined in |
|---|---|
| `brands/<id>` | `skills/onboarding/references/brand-profile.template.json` |
| `briefs/<id>` | `skills/intake/references/brief.schema.json`. User-owned fields stay fixed; later processes only add `blocks.*` and change `status` |
| `ideas/<id>` | `skills/ideation/SKILL.md` (Idea backlog) |
| `trends/<brand>-<date>` | `skills/trend-radar/SKILL.md` |
| `watch/<brand>` | `skills/creator-watch/SKILL.md`, `references/competitor-study.md` |
| `series/<id>` | `skills/series/SKILL.md` |
| `stats/<brand>`, `faq/<brand>`, `intentions/<id>` | `skills/studio-hub/SKILL.md` |
| `settings/studio`, `settings/crisis` | `skills/studio-hub/SKILL.md` (also `active_profile`, `setup`, `ai_budget`, `whats_new`) |
| `boards/<id>` | `skills/inspiration/SKILL.md` |
| `inbox/<brand>` | `skills/community/SKILL.md` |
| `team/<brand>`, `memos/<id>`, `reports/<brand>-<date>` | `skills/growth-team/references/org-chart.md`, `memos.md`, `growth-meeting.md` |
| `ads/<brand>` | `skills/ads/references/ad-platforms.md` |
| `occasions/<brand>` | `skills/ideation/references/occasions.md` |

Brief status flow: `draft -> confirmed -> scripting -> producing -> in_qa -> awaiting_approval -> scheduled -> published -> measured`. Private documents go to `delivered`; any brief can become `cancelled`.

## Scripts

| Script | Purpose |
|---|---|
| `production/scripts/render.py` | HTML templates to PNG sets, preview sheet, optional reel video |
| `production/scripts/assemble.py` | Edit spec to vertical video from clips |
| `production/scripts/render_doc.py` | PDF guides and decks, editable PPTX |
| `production/scripts/cutout.py` | Background removal and brand placement |
| `production/scripts/fonts_ttf.py` | Static TTF from Google Fonts for libass |
| `production/scripts/media_find.py` | Free stock photos, video, sound and icons (Openverse, Wikimedia, NASA, AIC, Cleveland, Iconify; Pixabay, Pexels, Freesound with keys) with credits |
| `production/scripts/grade.py` | Colour looks, LUT export, auto exposure, stabilizing, grain, vignette, letterbox, transitions, speed |
| `production/scripts/motion.py` | Animated icons and Lottie rendering |
| `voice-lab/scripts/voicelab.py` | Consent, clean reading, script alignment and pronunciation notes, voice conversion, cloned voice for new scripts, splice |
| `character-lab/scripts/character.py` | Consent, reference stills from photos or video, new images, talking videos, short clips |
| `inspiration/scripts/board.py` | Are.na references, palette with contrast pairs, moodboard image |
| `install/check.py` | Package, model and download-host checks (`--json` for the setup skill) |
| `install/validate_plugin.py` | Release checks and the version guard |
| `product-ad/scripts/product_page.py` | Product facts and media from a product page, in page order |
| `analytics/scripts/hooks.py` | Hook style memory: which styles win for a brand |
| `captions/scripts/captions.py` | Transcribe, fix, SRT, styled ASS, burn |
| `clipper/scripts/clip.py` | Transcript plan, cut, reframe, caption, sheet |
| `voiceover/scripts/narrators.py` | Narrator voices, previews to pick from, noise and music removal |
| `voiceover/scripts/voiceover.py` | Narration, line timings, slides video, music ducking |
| `ai-media/scripts/ai_media.py` | Free-first AI images (Cloudflare, Hugging Face, Pollinations), motion from stills, AI clips (Wan 2.2), records for QA |
| `shotlist/scripts/footage_check.py` | Clip checks: resolution, loudness, clipping |
| `repurpose/scripts/repurpose.py` | Re-render into other formats |
| `qa/scripts/qa.py` | Automated checks (SPEC, CAP, TXT, ACC, CLM, GRD, BRD, LIC) |
| `analytics/scripts/metrics.py` | Rates, baselines, verdicts |

## Conventions

- Plain language for the user; no paths, ids or JSON in messages.
- Never use the em-dash character in any output.
- Every number has a source; claims are "linked to", never "causes", unless the source says so.
- Free and open tools only; anything paid is an optional add-on and clearly labelled.
- Tests live in `tests/` (`pytest -q`).
