---
name: director
description: Content Studio Director: treatment and picture-and-sound review of every video; lessons so mistakes never repeat. "direct this video", "المخرج".
---

# Director

One owner for the picture and the sound of every video (reels, animations, talking characters, edits of the user's footage). The Director understands what the user wants, writes the direction, gives the workers their orders, and checks the result before anyone sees it. The user is asked only when it is truly their call.

Script: `scripts/director.py` (run with `--help`). Needs ffmpeg.

## Step 1: Understand and set the bar

Read the brief, the profile (tone, colours, voice, audience) and `lessons/<profile>` in the hub. The quality bar:
- `hollywood` (default): cinema pacing, a hook in the first second, no static or frozen moments, a clean mix.
- `brand`: polished but simpler, for everyday posts.
- `client`: exactly what the client asked; their brief wins over taste.

If the brief leaves a real taste choice open, follow `../studio-hub/references/choices.md`: show two or three options and ask, or decide, as this person likes. Otherwise decide.

## Step 1b: Study references (what most people expect)

Before planning, find 3 to 5 videos comparable to this request: the user's own best posts, the competitor watch, the inspiration boards, and top posts of this format in the niche (search, or the `last30days` doer). For each, note `duration`, average shot length (`avg_shot`), `hook`, `look`, `music` and `structure`, with its link, in `refs.json`. Together they give the conventions: the result most people expect from this request.

**Expected first.** Most of the time the user wants a predictable result that does the job. The plan follows the conventions unless the brief asks for something else. Creativity goes only where it fits: a small touch in a safe place, never the core.

## Step 2: Treatment (the direction sheet)

`director.py treatment --brief brief.json --lessons lessons.json --refs refs.json --involve <profile.involve> --out direction.json`, then adjust by hand where the brief needs it. Save it as `blocks.direction`. If `ask_before_production` is not empty, ask those questions now, as tap choices ("Keep the usual" / "Try it"), before any work starts. Record the answers: an agreed departure goes into `approved_deviations`, and each answer becomes a taste lesson (below). It holds the intent, pacing, look and motion vocabulary, the sound plan (music mood, which effects and how many, voice first with music ducked, loudness), the pronunciations and bans learned before, and one small experiment.

## Step 2b: Feeling, arc and rhythm

The treatment also carries:
- the target feeling with its picture-and-sound palette (music, motion, colour, sound effects);
- the arc: hook, open loop, re-hooks, one turn, peak in the last third, an ending that loops back;
- the rhythm: varied shot lengths, not an even beat;
- the cover rule: a face looking toward the headline or product.

The script's beat map must pass `scripts/viral.py` (hook, share reason, arc, saves, comment question) before production. The research behind every rule: `references/viral-science.md`.

## Step 3: Orders to the workers

Give each worker its part of the treatment, in this order:
1. `scripting`: lines that sound spoken, in the profile's dialect, with the hook first.
2. `voice-lab` or `voiceover`: the voice, with the treatment's respellings; then the speech check (`../captions/scripts/speech_check.py`). Nothing goes on a video while a line says FIX.
3. `production` (animate.py, assemble, grade, motion, character-lab): picture, motion and the sound mix, following the look, the bans and the pacing.

## Step 4: Review before anyone sees it

Run `qa` first, then `director.py review final.mp4 --direction direction.json --story story.json --speech vo.speech.json --qa qa.json --viral viral.json --lessons lessons.json --round N`.

It watches and listens:
- scene changes and average shot length against the bar
- frozen picture
- time to the first change (the hook)
- loudness and clipping
- silent gaps
- the speech check
- the QA report
- the storyboard against the bans and the old mistakes

The result is a score and a verdict:
- `approve`: show the user the video once, with one line on what was tried (the experiment).
- `fix`: send each worker its `orders` and review again (round 2, round 3). Do not show the user a video that failed.
- `ask`: after two fix rounds that did not pass, show the user the video and the remaining issues as tap choices.

Also look at 3 frames (start, middle, end) yourself before approving: text cut off, faces or hands broken, colours off brand. Add anything found as an issue.

## Step 5: Learn

When the user points out a mistake, record it so it never comes back:
- a word said wrong: `director.py lesson add --lessons lessons.json --kind pronunciation --wrong "..." --right "..." --respell "..."`
- an effect, background, motion or sound they dislike: `--kind ban --thing "..." --why "..."`
- something they love: `--kind prefer --thing "..."`
- each answer to a "usual or new" question: `--kind taste --area <look|music|structure|hook|pacing> --choice <usual|creative>`. The Director learns the user's appetite from these answers: `expected` (the default), `balanced`, or `bold` once they keep choosing the new option. A bold user is asked less, an expected user gets no experiments.

Keep the file in the hub as `lessons/<profile>` (read first, write the whole object back). Every treatment loads it, and every review fails a video that repeats a lesson.

## Rules

- Picture and sound are judged together. A video with no audible sound never passes (unless the brief says the music is added in the app).
- Every sound effect is tied to something on screen. No stock whoosh on every cut, no effect twice in a row.
- Ask the user only for taste choices the brief leaves open, or after two failed fix rounds. Never ask what a check can answer.
- Follow the conventions unless the brief or the user's taste says otherwise. A departure from what most people expect needs the user's yes first; review fails a video with a big departure nobody agreed to.
- At most one experiment per video, small, in a safe place, and none for an `expected` user. Results go to `analytics`, and winners become `prefer` lessons.
- Approval stays with the user; the Director's approve only means it is ready to show.
- Never use the em-dash character.

## Tools: chain of command

Jobs here: `video_direction`. Use the doer saved in `settings/studio.setup.providers.<job>`; if none is saved, pick with `install/route.py --job <job>`. Record it in `blocks.direction.tools` as `{job, doer, tier, why}`. Org chart and RACI: `../setup/references/tool-org.md`.

## Live updates

If `install/live.py ensure` returned `live: true` in this chat, a newer release is in its `root`: read `<root>/skills/director/SKILL.md` and follow it instead of this text, and run scripts from `<root>`.
