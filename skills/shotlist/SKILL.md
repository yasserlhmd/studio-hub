---
name: shotlist
description: Content Studio shot list, teleprompter and setup checklist for filming, then checks the clips sent. Real footage briefs, "what should I film", "here are the clips", "شنو أصور", "صورت".
---

# Shot list and capture: approved script to usable footage

Output: `blocks.shotlist` on the brief (shots, teleprompter, checklist), then, after the user films, `blocks.footage` with every clip or photo checked and matched to a shot. The user is not a videographer: write for a phone, one person, no extra gear.

In this skill's folder:
- `references/filming-guide.md`: phone settings, light, sound, framing, by shot type.
- `scripts/footage_check.py`: checks received files and makes contact frames to look at.

## Part A: Shot list

1. Load the brief (follow `studio-hub`), require `blocks.script.approved = true` and `format.source` of `real` or `mixed`.
2. For every beat (video) or slide (carousel with photos) that needs real footage, write one or more shots:
   `{ "n", "beat", "type": "talking_head | broll | product | hands | location | screen | photo", "what", "framing": "close | medium | wide | top_down", "angle", "duration_s", "orientation": "vertical | horizontal", "light", "audio": "voice | ambient | none", "tip" }`
   - Shoot each shot 2 to 3 seconds longer than needed at both ends.
   - Talking head: one shot per beat, or one continuous take of the whole script (say which is easier for this script).
   - Product and food: at least one hero shot, one detail close-up, one in-use or hands shot.
   - Add 2 to 3 spare B-roll shots so editing has options.
   - Animated parts of a mixed piece are not in the shot list; note them as "made by Claude".
3. Teleprompter: the voiceover or talking-head lines from the script, split into short lines (about 6 words), one beat per paragraph, in the brand dialect exactly as approved.
4. Setup checklist (5 to 8 lines) from `references/filming-guide.md` for this piece: phone settings, light, sound, background, what to wear or avoid, what to clear from the frame.
5. Save `blocks.shotlist = { "shots": [...], "teleprompter": "...", "checklist": [...], "total_shots": n, "estimated_minutes": n, "written_at" }`. Set status `producing` (waiting on footage).
6. Show the user: total shots and time estimate, the shot list as a short numbered list (shot, framing, seconds), then the checklist. Tell them it is also on their studio page, and to send the clips here in this chat when done, in any order.

## Filming fallback (no clips yet)

If the clips have not arrived the profile's `autopilot.filming_fallback_days` (else `settings/studio.autopilot.filming_fallback_days`) days (default 5) after the shot list, prepare a no-filming version of the same approved script without waiting to be asked: the quote card or carousel derivative if the script has one, otherwise an animated reel with captions (or narration if the user said a synthetic voice is fine). Offer it in one line: "Post this version instead, or keep waiting for your clips?" The filmed version stays open.

## Part B: Capture check (when files arrive)

1. Save the received files into a work folder. Run:
   `python3 scripts/footage_check.py --in <folder> --out <folder>/check`
   It reports per file: type, duration, resolution, orientation, frame rate, audio present, loudness, and writes 3 contact frames per video.
2. Look at the contact frames. Match each file to a shot by content. For each: usable / usable with a fix / reshoot, with one plain reason (too dark, shaky, horizontal when vertical was asked, audio too quiet or clipped, subject cut off, wrong item).
3. Fixable in editing (crop, brighten, level audio): accept and note the fix. Only ask for a reshoot when editing cannot save it, and say exactly what to change.
4. Save `blocks.footage = { "files": [ { "name", "shot", "verdict", "fix", "duration_s", "w", "h" } ], "missing_shots": [...], "checked_at" }`.
5. All required shots usable: go to the `production` skill (real-footage path). Otherwise ask only for the missing or reshoot shots, in one message.

## Rules

- Never ask the user to film other people without their consent, or children, or inside places where filming is not allowed.
- Product prices and offers shown on screen come from the approved script only.
- Never use the em-dash character.

## Tools: chain of command

Jobs here: `writing`. Use the doer saved in `settings/studio.setup.providers.<job>`; if none is saved, pick with `install/route.py --job <job>` (the first available that fits: paid the user has, then free with a key, then free). One tool per job run, recorded in `blocks.<step>.tools` as `{job, doer, tier, why}`; on two failures step down the chain (`why: "stepped_down: <error>"`) and say so in one line. Org chart and RACI: `../setup/references/tool-org.md`.

## Live updates

If `install/live.py ensure` returned `live: true` in this chat, a newer release is in its `root`: read `<root>/skills/shotlist/SKILL.md` and follow it instead of this text, and run scripts from `<root>`.
