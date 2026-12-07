---
name: production
description: Content Studio files from an approved script: slides, stories, posts, animations, videos, PDFs and decks in brand style. "make the slides", "design it", "render it", "صمم السلايدات", "كمّل".
---

# Production: approved script to finished files

Speed: follow `../studio-hub/references/speed.md` (read once, hub once, write only what changed, no big files as text, parallel calls).

Output: PNG (and optionally MP4) files in the brand look, a preview sheet, a zip pack with captions and posting steps, the files attached to the brief on the Studio Hub, and `blocks.assets` saved. Everything used is free and open: Chromium through Playwright, Fontsource fonts (SIL OFL), Pillow, FFmpeg.

In this skill's folder:
- `scripts/render.py`: the renderer. Run with Python 3.
- `templates/frame.html`: the layout template (do not edit per job; pass data through the design spec).
- `references/design-spec.md`: how to write the design spec, layouts, art, sizes.
- `references/example-design.json`: a complete working example (a 7-slide Arabic carousel plus 2 story frames).

## Step 1: Load and check

Follow the `studio-hub` skill. Load the brief and brand. Require `blocks.script.approved = true`; if not approved, send the user back to the script approval in one line.

If `format.source` is `real` or `mixed`, require `blocks.footage` with every required shot usable; if missing, run the `shotlist` skill first.

Supported in this version:
- Designed stills: `multi_image/carousel`, `story/*`, `image/*` (single post, quote card, cover, product shot). The user's photos can be slide backgrounds (`photo` in the design spec).
- Video from the user's footage: `short_video/*` (talking head, voiceover with B-roll, product ad, how-to, before/after) with `scripts/assemble.py`.
- Animated video: `short_video/kinetic_text` and animated explainers with `scripts/animate.py` (Step 2e); `render.py --video` only for a plain slideshow of finished slides.
- `text/*` as text files.
- Documents: `document/pdf_guide`, `pdf_report`, `one_pager` and `deck` with `scripts/render_doc.py` (see Step 2h).

## Step 2: Write the design spec

Translate the approved script into a design spec JSON following `references/design-spec.md`:
- One set per output (hero, then each visual derivative), with the right canvas size.
- One item per slide or frame. Use the script's exact words. Do not rewrite copy here; if text is too long for a layout, shorten only with the user's OK.
- Pick layouts and art that match each slide's role and `visual` note. Never draw Arabic text inside art.
- Brand: handle, colors, fonts, direction from the brand profile. Add `good` and `bad` colors only when the content contrasts two sides.
- `texts`: one file per channel caption, one for each text derivative (threads, posts), `alt-text.txt`, and `how-to-post.txt` with numbered steps for each channel (include where to add stickers, links, alt text).

## Step 2b: Video from footage (real or mixed)

Write an edit spec (`assemble.py` docstring has the shape):
- One clip per beat in script order, using the shot matched in `blocks.footage`; `in` and `out` trim to the beat, starting on movement or the first word.
- `fit: cover` for vertical delivery (crops horizontal clips to the center; check the subject stays in frame), `contain` when cropping would cut the subject.
- `brighten` 0.03 to 0.08 for clips QA'd as dark; `mute: true` for B-roll whose sound would distract.
- `silence_trim: true` for talking heads (removes pauses with auto-editor, free, installed with `pip install auto-editor` when needed).
- Overlays from the beats' `on_screen` text, timed to the beat: `hook` for beat 1 (top), `caption` for points (lower), `price` for offers (lower, exactly as user-supplied), `cta` at the end.
- `end_card`: a `cta` item with the brand CTA, 2 to 3 seconds.
- Music: only a track the user supplies or one with a clear free license (record it in `notes`); otherwise none.

Run `python3 scripts/assemble.py --edit edit.json --out out`. Look at every check frame it writes before moving on: overlays readable, subject not cropped out, no black bars unless intended. Fix and re-run.

When the video has speech, run the `captions` skill on the assembled file (most viewers watch muted). Keep overlays out of the caption band. A long recording that should become several shorts goes to the `clipper` skill instead.

## Step 2c: Narrated and faceless video

For animated or slide-based reels with narration: render the frames (Step 3, kind `reel`), then follow the `voiceover` skill to time each frame to its line and add music. Frames that already carry the message as text need no captions.

**Speech check first:** before any speech goes on a video, run `../captions/scripts/speech_check.py check` (see the voiceover skill) and fix every FIX line; QA fails the post (SPK-1) otherwise.

## Step 2d: Cinema finish (colour grade and effects)

Every video and photo set from the user's camera gets a finish before QA, with `scripts/grade.py` (FFmpeg only; the looks are generated by the plugin, so there is no licence question):
- **Pick the look without asking**, from the brand profile's `look` if set, else by mood: food, cafes, lifestyle `warm`; travel, outdoor `golden`; tech, business `cool` or `clean`; stories and emotional pieces `moody` or `film`; throwbacks `vintage`; products and faces when unsure `clean`. Strength 0.6 to 0.8. Real product colours (a brand's packaging, a dish) must stay true: use `clean` or strength 0.4 or less for sell posts.
- **First time for a brand:** render `grade.py preview <clip> --out looks.jpg` and show it once ("Pick a look for your videos, or keep mine"); save the choice as the brand's `look`.
- **Effects, only when they serve the piece:** `--auto` for clips with uneven light; `--stabilize` for handheld walking shots (QA or the footage check flags shake); `--grain` 0.2 to 0.4 and `--vignette` 0.3 for `film` and `vintage`; `--letterbox 2.39` for landscape cinematic pieces (vertical videos get slim bars); `--sharpen` 0.2 for soft phone footage.
- **Between clips:** `grade.py transition a.mp4 b.mp4 --type fade|dissolve|slideup|circleopen|zoomin --dur 0.4` (one style per video, cuts are the default); `grade.py speed --factor 0.5 --smooth` for a slow-motion moment.
- **Same look everywhere:** grade the AI images and stock clips used in the same piece with the same look so everything matches. Export the look for the user's own editor on request: `grade.py lut --look <name> --out <name>.cube` (CapCut, LumaFusion, Premiere, Resolve).

## Step 2e: Motion graphics

For animated explainers, faceless reels and story stickers, add motion with `scripts/motion.py` (free; every frame is set exactly, so nothing stutters):
- **Animated icons:** find an icon with `media_find.py --kind icon`, then `motion.py icon icon.svg --out step1.mp4 --preset pop|draw|float|pulse|spin|bounce --bg <brand background> --color <brand accent> --label "<short text>"`. Use `draw` for line icons and `pop` for filled ones. One preset per video.
- **Lottie animations:** a LottieFiles public animation (Lottie Simple License) or the user's own export: `motion.py lottie anim.json --out clip.mp4 --size 1080x1920 --bg <brand background>`; `--alpha` writes a transparent overlay to place over footage with `assemble.py`.
- **Animated video from code** (no camera, no AI, free): turn the approved script into a storyboard and run `animate.py render story.json --out reel.mp4 --html reel.html`. Scene types include `kinetic`, `typewriter`, `counter`, `bars`, `draw`, `quote`, `split`, `cta`, and talking `presenter` and `dialogue` (see `character-lab`). Take colours and font from the profile (or its brand kit). Arabic shapes and runs right to left correctly. `animate.py scenes` lists everything; `animate.py example` writes a starter.
  - One beat per scene, 2 to 3.5 seconds, the hook readable within the first second; at most 6 words per kinetic line.
  - Preview first with `--draft` (half size, fast) or a single frame with `--still <seconds> --out cover.png` (also the cover).
  - Sound: videos get narration or music before posting. Make the narration with `voiceover` (one line per scene), then `--audio vo.wav --timings vo.timings.json` sets each scene to its line. Without audio the render is a silent preview only.
  - `--html` saves the composition as one page: publish it as an artifact for a live preview, or hand it to HyperFrames if the user wants a cloud project.
- Keep motion short (1 to 3 seconds per element), and never animate the main headline so much that it cannot be read in the first second.

## Step 2f: No photo or footage? Generate it

When a slide, cover or scene needs a picture the user does not have and the free media finder has nothing fitting, follow the `ai-media` skill: free routes first, paid only when the user's setting allows it. Generated images go into the design spec with `photo_source: "ai"`; generated clips go into the edit spec like footage. Real product, dish and result shots always come from the user.

## Step 2g: Product and dish photos

When the user sends product or food photos for a sell or inform post, cut out the subject for clean brand layouts:
`python3 scripts/cutout.py photo1.jpg photo2.jpg --out cut --bg <brand background> --shadow --size 1080x1350`
It writes a transparent `.cutout.png` and a `.placed.png` on the brand colour, plus a report; any image with a warning gets a look and, if the edge is poor, the original photo is used instead. Use the cutouts as `photo` backgrounds or layers in the design spec, and record `photo_source: user`. The first run downloads the model (about 180 MB; `--model u2netp` is 5 MB and faster but rougher). Never cut out people from photos they did not agree to post.

## Step 2h: Documents (PDF guide, report, deck)

Write a doc spec (shape in the `render_doc.py` docstring) from the approved outline: one section per outline item, the script's exact words, points of up to about 12 words, a callout for the one line readers must remember, speaker notes for decks, and the sources list. Run:
`python3 scripts/render_doc.py --spec doc.json --out out`
It writes a PDF (A4 for guides and reports, 16:9 for decks), an editable `.pptx` for decks (right-to-left for Arabic), and a preview sheet. Look at the preview; fix any `WARNING overflow` by splitting sections or lowering `per_page`. Tell the user that the `.pptx` shows the brand font only if it is installed on their computer (Fontsource fonts are free; IBM Plex Sans Arabic and Tajawal are on Google Fonts), and that the PDF always looks exact.

## Step 2i: Free stock photos, video, sounds and icons

When the brief needs a picture, clip, sound or icon the user does not have (and filming or their own photo is not practical), search free sources (all of them and their licences: `references/free-sources.md`):
`python3 scripts/media_find.py search "<what, in English>" --kind image|video|audio|icon --source auto --min-width 1080 --out found.json`
- No key needed: Openverse, Wikimedia Commons, NASA, the Art Institute of Chicago and Cleveland Museum of Art (public-domain art), Iconify (open-source icons). Pixabay, Pexels and Freesound join automatically when the user has set a free key (`media_find.py sources` shows which are ready).
- Show the user up to 6 options with creator and licence, then `media_find.py get found.json --pick 2,5 --dir media/` (writes CREDITS.txt). In the design spec set `photo_source` (the source name), `photo_license` and `photo_credit`; put the credit in the caption or sources line when `credit_required` is true. A pick with a `rights_note` (for example NASA footage made by a company) is not used in sell posts.
- Hand-picked sources without an API (Mixkit, Coverr, LottieFiles, Kenney): give the user the site link and the search words; when they send the file, record its source and licence the same way.
- Only CC0, public domain, CC BY, CC BY-SA, the Pixabay and Pexels licences, NASA media and permissive icon licences are used by default; non-commercial licences only for personal accounts with `--allow-nc`.
- If the sources cannot be reached from where Claude runs, say so in one line and run the search in a connector sandbox with internet, or give the user the search links.
- Music: prefer the platform's own library at posting time; `--kind audio` finds CC0 or CC BY sounds for edits.
- Grade stock clips and photos with the piece's look (Step 2d) so they match the user's own footage.

## Step 2j: Editable copies (Claude artifact types)

When the session lists the **Design** type, also lay the finished slides, cover or ad out as one Design artifact (one artboard per frame, platform size, the profile's Design System as default) so the user can fix a word or colour themselves; still render the PNGs below for posting. Decks and PDF guides go to the **Slides** type the same way. If the user edits the artifact, re-render from their edit. Map and fallbacks: `../studio-hub/references/claude-features.md`.

## Step 3: Render

```
python3 scripts/render.py --spec design.json --out out
```
Add `--video --seconds 3` for a slideshow MP4 of each set. First run downloads fonts with npm and may install Chromium; that is normal and free.

If the script prints `WARNING overflow`, fix that item (lower `headline_size` or `body_size`, or ask the user to shorten) and render again.

## Step 4: Look before showing

Open the preview sheet(s) and at least the densest slide at full size. Check: Arabic letters joined and not reversed; line breaks where intended; nothing cut off or overlapping; numbers consistent; contrast readable; the handle present; nothing generic or off-brand. Fix and re-render until clean. Never show the user a render you have not looked at.

## Step 5: Attach and deliver

1. Upload the PNGs and MP4s to the Studio Hub as assets, 10 files per call. If the hub does not support assets yet, re-declare its capabilities with `assets` added (keep `db` and `user` exactly as they are), then upload.
2. Save `blocks.assets = { "rendered_at", "engine", "ready": true, "files": [ { "name", "set", "w", "h", "asset_id" } ], "pack", "notes" }` and set `status` to `producing`.
3. Send the user the preview sheet and the zip pack as files.
4. Say in two lines: what is in the pack, and that the files are also on their studio page. Then, if the brief has derivatives in other formats that this run did not render (for example a reel from a carousel), run the `repurpose` skill; then go into the `qa` skill. Keep the production folder (design spec, renders, text files) for both.

## Paid boosts

When a free route hits a limit or the job is client work, run `scripts/advisor.py suggest <process> --signal <trigger>` and follow `../setup/references/paid-options.md` (ask with the price first; `scripts/paid_fal.py` prints a quote until the user says yes).

## Rules

- Keep the brand look consistent across all sets of one brief.
- Never use the em-dash character in any rendered text or file.
- Never put a real person's photo, a logo of another company, or copyrighted artwork in a design.
- Stock photos are not used in this version; designs are typographic with simple vector art.

## Tools: chain of command

Jobs here: `stills`, `editable_design`, `motion`, `stock_media`, `video_edit`. Use the doer saved in `settings/studio.setup.providers.<job>`; if none is saved, pick with `install/route.py --job <job>` (the first available that fits: paid the user has, then free with a key, then free). One tool per job run, recorded in `blocks.<step>.tools` as `{job, doer, tier, why}`; on two failures step down the chain (`why: "stepped_down: <error>"`) and say so in one line. Org chart and RACI: `../setup/references/tool-org.md`.

## Live updates

If `install/live.py ensure` returned `live: true` in this chat, a newer release is in its `root`: read `<root>/skills/production/SKILL.md` and follow it instead of this text, and run scripts from `<root>`.
