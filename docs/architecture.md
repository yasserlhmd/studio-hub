# Architecture (for contributors)

## Shape

Content Studio is a Claude plugin: a folder of skills (`skills/<name>/SKILL.md`) with references and small scripts. There is no server.

- **Brain:** Claude, following the skills.
- **Memory:** the Studio Hub, an artifact page with a small database.
- **Hands:** free command-line tools (Playwright, FFmpeg, faster-whisper, rembg, Piper).

## Process map (BPMN summary)

Pools:
- **Creator:** the user, the main stakeholder.
- **Studio Hub:** the dashboard and database.
- **Content engine:** the skills.
- **Platforms and tools:** social apps, trend sources, free engines.

```
0 Setup (inventory, one provider per job) -> 0b Profile (pick or create) ->
Creator intention -> 1 Intake -> Route?
   vague  -> 2 Ideation (fed by 16 Trend radar, 17 Creator watch, 18 Series, 26 Inspiration boards) -> creator picks
   remix  -> 3 Source analysis + rights -> creator approves plan
   defined
-> 4 Research + scripting -> creator approves -> Real footage?
   yes -> 5 Shot list + footage check -> creator films (long recordings -> 20 Clipper)
-> 6 Production (+ photo cutouts, 23 free stock, 24 AI media) -> 6d Cinema finish -> 6e Motion graphics
   -> speech? 19 Captions (34 script-guided) | narrated? 21 Voiceover (32 Voice lab: teleprompter read) -> 19
   -> on screen? 33 Character lab (consent, images, talking video)
-> 7 Repurpose -> 8 QA gate (fix loop to 6) -> 9 Approval (external approver optional)
-> Crisis mode on? yes: hold light posts | no -> 10 Post pack + reminder -> creator posts
-> 24 h / 7 d timers -> creator sends screenshots -> 12 Analytics + lessons
   -> 14 Recycle -> 2 Ideation ; 13 Ads drafts ; lessons -> 2
Comments -> 11 Community replies
Release -> version guard -> GitHub release -> marketplace sync -> Studio Hub upgrade + "What's new"
```

The rendered BPMN with build status per process lives on the roadmap page.

## Data model (Studio Hub database)

| Path | Shape defined in |
|---|---|
| `brands/<id>` | `skills/onboarding/references/brand-profile.template.json` |
| `briefs/<id>` | `skills/intake/references/brief.schema.json`. User-owned fields stay fixed; later processes only add `blocks.*` and change `status` |
| `ideas/<id>` | `skills/ideation/SKILL.md` (Idea backlog) |
| `trends/<brand>-<date>` | `skills/trend-radar/SKILL.md` |
| `watch/<brand>` | `skills/creator-watch/SKILL.md` |
| `series/<id>` | `skills/series/SKILL.md` |
| `stats/<brand>`, `faq/<brand>`, `intentions/<id>` | `skills/studio-hub/SKILL.md` |
| `settings/studio`, `settings/crisis` | `skills/studio-hub/SKILL.md` (also `active_profile`, `setup`, `ai_budget`, `whats_new`) |
| `boards/<id>` | `skills/inspiration/SKILL.md` |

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
