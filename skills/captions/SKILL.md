---
name: captions
description: Content Studio word-timed captions from speech (Arabic, English, mixed), brand-styled and burned in, plus SRT. "add captions", "subtitles", "كابشن على الفيديو", "ترجمة".
---

# Captions: what is said, on screen, in the brand look

Output: `<name>.captioned.mp4` (captions burned in), `<name>.srt`, and `<name>.words.json` (word timings, kept in the brief's `blocks.captions` for later edits). Free and offline after the first run.

Script: `scripts/captions.py` in this skill's folder (run with `--help` for options). Needs ffmpeg and `pip install faster-whisper`. If `GROQ_API_KEY` is set, the large Whisper model runs free on Groq (much better Arabic); otherwise the local model. For big jobs, `production/scripts/gpu_kaggle.py asr` runs on a free Kaggle GPU (see docs/limits.md). The speech model downloads once (about 500 MB for `small`, 1.5 GB for `medium`); if the download is blocked, say so in one line and offer: run it on the user's computer, or the user sends an SRT from their phone editor.

## Steps

1. **Transcribe.** `captions.py transcribe VIDEO --lang <brand language or auto> --model small --out words.json`. Use `medium` for Arabic dialect or noisy audio when time allows. The result lists low-confidence words.
2. **Check the words.** For scripted speech, run the speech check first (`scripts/speech_check.py check <media> --script script.txt`): it reports, sentence by sentence, words said differently from the script so they are fixed in the audio, not hidden by the captions. Then: If the speaker read a script (teleprompter, or the brief's approved script), let the script fix the spelling first: `captions.py script words.json script.txt` (or `--script script.txt` on `all`). It keeps the speech timing and uses the script's spelling; on real dialect speech it fixes most misheard words. Then read the rest against the script (if the brief has one) and the brand's names list. Fix brand names, product names, people's names and misheard words with `captions.py fix words.json --replace "wrong=right" ...`. Ask the user only about words you cannot resolve (tap choices where possible), at most 5.
3. **Style from the brand.** Pick per format:
   - Reels and Shorts with one speaker: `karaoke` (brand text colour, active word in the brand accent).
   - Busy footage or a brand that wants calm: `bold` (text on a brand-colour box).
   - Long videos and LinkedIn: `clean`.
   Font: the brand's Arabic font when the speech is Arabic, its Latin font otherwise (any Google Fonts family works). Position `lower` by default; `middle` when the lower third has on-screen text; never cover faces or the platform's own buttons (bottom 20 percent of a 9:16 frame).
4. **Burn.** `captions.py all VIDEO --words words.json --style ... --font ... --accent ... --out NAME.captioned.mp4`. It writes the SRT and ASS next to it.
5. **Look before showing.** Grab 3 frames (start, middle, end) and check: words in the right order (Arabic reads right to left, mixed lines keep English phrases intact), nothing cut at the edges, readable on a phone, not covering faces. Fix and re-burn if needed.
6. **Save** `blocks.captions = { "words_file", "srt_file", "style", "language", "fixed": [ ... ], "low_confidence_left": [ ... ] }` and continue with the calling skill (production, clipper or QA).

## Rules

- Captions say what was said. Do not rewrite meaning; trimming filler words ("يعني", "um") is fine.
- Narrated slides that already carry text usually do not need captions; if used, keep a clear band in the design for them.
- Text slides with no speech need no captions; their text is already the message.
- Never use the em-dash character.

## Paid boost (optional)

Free routes first. Suggest the paid option only on a real trigger, with the price and why, and run it only after a yes: see `../setup/references/paid-options.md` (`../production/scripts/advisor.py suggest captions`).

## Phone route (no computer, no key on a machine)

If the user connected Groq in a connector (for example Composio's groqcloud), transcribe there: upload the audio, call the transcription tool with model `whisper-large-v3`, `response_format` verbose_json and word plus segment timestamps, save the response as a file, then `scripts/captions.py import response.json --out words.json` and continue as usual (script step, ass, burn). Free, large model, no download.

## Tools: chain of command

Jobs here: `captions`. Use the doer saved in `settings/studio.setup.providers.<job>`; if none is saved, pick with `install/route.py --job <job>` (the first available that fits: paid the user has, then free with a key, then free). One tool per job run, recorded in `blocks.<step>.tools` as `{job, doer, tier, why}`; on two failures step down the chain (`why: "stepped_down: <error>"`) and say so in one line. Org chart and RACI: `../setup/references/tool-org.md`.

## Live updates

If `install/live.py ensure` returned `live: true` in this chat, a newer release is in its `root`: read `<root>/skills/captions/SKILL.md` and follow it instead of this text, and run scripts from `<root>`.
