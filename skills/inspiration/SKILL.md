---
name: inspiration
description: Content Studio moodboards from Pinterest screenshots, Behance, Dribbble, Are.na, LottieFiles into a palette and patterns, no copying. "moodboard", "inspiration", "refresh my look", "مود بورد".
---

# Inspiration boards: learn the look, make our own

Output: a board saved at `boards/<id>` on the Studio Hub (shape below), a private moodboard image, and, when the user agrees, design notes that production uses (palette, layout patterns, type pairing, motion style). Nothing from a board is ever posted.

Script: `scripts/board.py` in this skill's folder.

## Step 1: What is the board for?

From the request and the brief (no extra questions unless nothing is known): the profile, the format (carousel, reel, story, cover, product ad), the mood in three words, and what must stay (brand colours, logo, Arabic-first layout). A board belongs to one profile.

## Step 2: Collect references (8 to 20)

In this order, stop when there are enough good ones:
1. **The user's own picks:** Pinterest boards or pins, saved posts, screenshots of accounts they like. Pinterest pages often cannot be opened by tools: ask for screenshots when a link does not load. Screenshots are the most reliable input.
2. **Are.na (free, open):** `python3 scripts/board.py arena "<theme in English>" --out refs.json` returns public channels and their images. Run it where the internet is reachable (Claude's workspace may block it; a connector sandbox works).
3. **Web search** for Behance and Dribbble projects, design galleries and award sites with the theme and format ("arabic carousel design minimal", "food reel title card"). Keep links, not files.
4. **Motion:** LottieFiles searches for the movement style when the piece is animated.
5. **Usable pictures** (only if the board also needs real assets): the free media finder in `production` (`media_find.py`), with licences. Mark them `"kind": "usable"`.

Mark everything else `"kind": "inspiration"`.

## Step 3: Extract the patterns

Look at every reference and write down what repeats, in plain words:
- **Layout:** for example "one huge number with a small caption", "full-bleed photo with a solid bottom band", "lots of empty space, text left-aligned to the right edge for Arabic".
- **Colour:** run `board.py palette <screenshots and usable images> --n 6`. Compare with the brand colours; propose at most two accents that fit, each with a text colour that passes 4.5:1 contrast (the script lists pairs).
- **Type:** weight, size contrast, Arabic and Latin pairing (always free fonts from the existing list).
- **Imagery:** photo vs illustration vs 3D, cut-outs, textures, grain.
- **Motion:** speed, transitions, how text enters.
Then make the moodboard image: `board.py make <screenshots> --out board.jpg --title "<profile> · <mood>"` and show it with the pattern list. The board image stays private.

## Step 4: Save and apply

Save to the hub:
```json
{ "id": "board-<profile>-<yyyymmdd>-<slug>", "brand": "<profile id>", "title": "...", "mood": ["calm", "premium", "warm"],
  "format": "carousel", "palette": ["#..."], "pairs": [{"text": "#...", "background": "#..."}],
  "patterns": ["..."], "type": "...", "motion": "...", "look": "film",
  "refs": [{"kind": "inspiration", "url": "...", "image": "...", "via": "Are.na", "why": "big number layout"}],
  "status": "draft | applied", "created": "<iso>" }
```
Ask once: "Use this look for the next pieces?" On yes, set `status: applied`, add the chosen accents and the grade `look` to the brand profile (only what the user agreed to), and production follows the patterns. A board can also start a brief: offer "make a carousel in this style".

## Rules

- Inspiration is for learning, never for copying: do not reuse, trace, recolour or closely imitate any one reference, its photos, illustrations, characters or exact layout. Mix patterns from several references and make the result the brand's own.
- Never download images from Pinterest, Behance, Dribbble or Are.na into a post. Usable pictures come only from free sources with a recorded licence, the user's own files, or AI media.
- Credit is not needed for patterns. If the user wants to thank a designer publicly, link their profile; never present their work as the brand's.
- Never use the em-dash character.

## Tools: chain of command

Jobs here: `inspiration`. Use the doer saved in `settings/studio.setup.providers.<job>`; if none is saved, pick with `install/route.py --job <job>` (the first available that fits: paid the user has, then free with a key, then free). One tool per job run, recorded in `blocks.<step>.tools` as `{job, doer, tier, why}`; on two failures step down the chain (`why: "stepped_down: <error>"`) and say so in one line. Org chart and RACI: `../setup/references/tool-org.md`.

## Live updates

If `install/live.py ensure` returned `live: true` in this chat, a newer release is in its `root`: read `<root>/skills/inspiration/SKILL.md` and follow it instead of this text, and run scripts from `<root>`.
