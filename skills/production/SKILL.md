---
name: production
description: Turns an approved Content Studio script into finished files (carousel slides, story frames, single posts, quote cards, simple slideshow videos) in the brand's colors and fonts, with a preview sheet and a ready-to-post pack. Used after a script is approved, and when the user says "make the slides", "render it", "design it", "produce it", "continue", "صمم السلايدات", "سوّ التصميم", "كمّل".
---

# Production: approved script to finished files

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
- Animated video: `short_video/kinetic_text` as a slideshow MP4 (`render.py --video`).
- `text/*` as text files.
- Documents: `document/pdf_guide`, `pdf_report`, `one_pager` and `deck` with `scripts/render_doc.py` (see Step 2c).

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

## Step 2d: Narrated and faceless video

For animated or slide-based reels with narration: render the frames (Step 3, kind `reel`), then follow the `voiceover` skill to time each frame to its line and add music. Frames that already carry the message as text need no captions.

## Step 2g: No photo or footage? Generate it

When a slide, cover or scene needs a picture the user does not have and the free media finder has nothing fitting, follow the `ai-media` skill: free routes first, paid only when the user's setting allows it. Generated images go into the design spec with `photo_source: "ai"`; generated clips go into the edit spec like footage. Real product, dish and result shots always come from the user.

## Step 2e: Product and dish photos

When the user sends product or food photos for a sell or inform post, cut out the subject for clean brand layouts:
`python3 scripts/cutout.py photo1.jpg photo2.jpg --out cut --bg <brand background> --shadow --size 1080x1350`
It writes a transparent `.cutout.png` and a `.placed.png` on the brand colour, plus a report; any image with a warning gets a look and, if the edge is poor, the original photo is used instead. Use the cutouts as `photo` backgrounds or layers in the design spec, and record `photo_source: user`. The first run downloads the model (about 180 MB; `--model u2netp` is 5 MB and faster but rougher). Never cut out people from photos they did not agree to post.

## Step 2c: Documents (PDF guide, report, deck)

Write a doc spec (shape in the `render_doc.py` docstring) from the approved outline: one section per outline item, the script's exact words, points of up to about 12 words, a callout for the one line readers must remember, speaker notes for decks, and the sources list. Run:
`python3 scripts/render_doc.py --spec doc.json --out out`
It writes a PDF (A4 for guides and reports, 16:9 for decks), an editable `.pptx` for decks (right-to-left for Arabic), and a preview sheet. Look at the preview; fix any `WARNING overflow` by splitting sections or lowering `per_page`. Tell the user that the `.pptx` shows the brand font only if it is installed on their computer (Fontsource fonts are free; IBM Plex Sans Arabic and Tajawal are on Google Fonts), and that the PDF always looks exact.

## Step 2f: Free stock photos and sounds

When the brief needs a picture or sound the user does not have (and their own photo is not practical), search openly licensed media:
`python3 scripts/media_find.py search "<what, in English>" --kind image --min-width 1080 --out found.json`
Show the user up to 6 thumbnails with their creator and licence, then `media_find.py get found.json --pick 2,5 --dir media/`. Use a picked image as a `photo` with `photo_source` (`openverse` or `wikimedia`), `photo_license` and `photo_credit` (the CREDITS.txt line); put the credit in the sources line or caption unless the licence is CC0 or Public Domain. Only CC0, Public Domain, CC BY and CC BY-SA are used by default; non-commercial licences only for personal accounts with `--allow-nc`. If the sources cannot be reached from where Claude runs, say so in one line and offer the user search links (openverse.org, commons.wikimedia.org) to pick from and send.
Music: prefer the platform's own library at posting time; `--kind audio` finds CC0 or CC BY sounds for edits.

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

## Rules

- Keep the brand look consistent across all sets of one brief.
- Never use the em-dash character in any rendered text or file.
- Never put a real person's photo, a logo of another company, or copyrighted artwork in a design.
- Stock photos are not used in this version; designs are typographic with simple vector art.
