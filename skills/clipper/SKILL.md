---
name: clipper
description: Turns a long video (podcast, talk, interview, webinar, live) into ranked vertical short clips for Content Studio, each with a hook, clean cut points, 9:16 reframing that follows the speaker's face, brand captions, loudness levelling and a cover frame. Used when the user sends a long recording and says "make clips", "cut shorts from this", "highlights", "قصّ مقاطع", "طلع ريلز من البودكاست".
---

# Clipper: one long video, many shorts

Output: up to 5 clips (default 3) as 1080x1920 MP4s with captions, an SRT and a cover per clip, a contact sheet, and one brief per approved clip (format `reel`, source `real`, `recycle_of` pointing to the long video's brief if there is one). Free: ffmpeg, faster-whisper, OpenCV.

Script: `scripts/clip.py` in this skill's folder. Captions come from the `captions` skill's script (same folder layout).

## Steps

1. **Intake.** One short brief per long video (the `intake` skill) with route `remix`, `format.family` video, and `inputs.files` the recording. Ask for rights only if the user is not the owner or a guest appears (guests should know clips will be posted).
2. **Transcribe once.** `clip.py plan VIDEO --lang <language> --out work/`. Read `work/transcript.txt`.
3. **Pick moments** with `references/moment-rubric.md`: self-contained, strong first 3 seconds, 20 to 60 seconds, ends on a payoff, fits a brand pillar, no half sentences. Rank by the rubric score. For each pick write `{ "id", "start", "end", "title", "hook", "score", "why" }` to `work/clips.json`. Starts and ends are snapped to word boundaries by the script.
4. **Show the plan** in at most 6 lines: each clip's hook, length and why it works, with options to approve all, drop some, or change times. The user can also approve on the studio page (they appear as extra formats).
5. **Cut.** `clip.py cut VIDEO --clips work/clips.json --words work/transcript.json --out clips/ --mode auto --style karaoke --font <brand font> --accent <brand accent>`. `auto` follows the speaker's face when the source is wide and one face is clear, otherwise it places the full frame on a blurred fill (`fit`). Use `center` for a single centred speaker, `fit` for two people side by side or slides.
6. **Look before showing.** Open the contact sheet and one frame per clip: face in frame, captions readable and in order, no cut-off words. Re-cut any clip that fails.
7. **Hand over.** Upload clips to the hub (assets), add each as an item in `blocks.repurpose.items` of the long video's brief (or as its own brief), write a caption per clip with the `scripting` caption rules, then run `qa` and `publish` as usual. Space clips out: one per day or every other day, best hours from the brand's stats.

## Rules

- Never change what a speaker meant by cutting around a "not" or a condition. If a moment needs context, include it or skip the moment.
- Guests are credited in the caption.
- Never use the em-dash character.
