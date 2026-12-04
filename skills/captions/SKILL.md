---
name: captions
description: Turns speech in a video into accurate word-timed captions for Content Studio (Arabic, English or mixed), lets the user fix names and misheard words, styles them in the brand look (karaoke highlight, bold box or clean) and burns them in, plus an SRT file for platforms that accept one. Used after a talking-head or interview edit, inside the clipper, and when the user says "add captions", "subtitles", "ترجمة", "كابشن على الفيديو", "حط نص على الفيديو".
---

# Captions: what is said, on screen, in the brand look

Output: `<name>.captioned.mp4` (captions burned in), `<name>.srt`, and `<name>.words.json` (word timings, kept in the brief's `blocks.captions` for later edits). Free and offline after the first run.

Script: `scripts/captions.py` in this skill's folder (run with `--help` for options). Needs ffmpeg and `pip install faster-whisper`. The speech model downloads once (about 500 MB for `small`, 1.5 GB for `medium`); if the download is blocked, say so in one line and offer: run it on the user's computer, or the user sends an SRT from their phone editor.

## Steps

1. **Transcribe.** `captions.py transcribe VIDEO --lang <brand language or auto> --model small --out words.json`. Use `medium` for Arabic dialect or noisy audio when time allows. The result lists low-confidence words.
2. **Check the words.** If the speaker read a script (teleprompter, or the brief's approved script), let the script fix the spelling first: `captions.py script words.json script.txt` (or `--script script.txt` on `all`). It keeps the speech timing and uses the script's spelling; on real dialect speech it fixes most misheard words. Then read the rest against the script (if the brief has one) and the brand's names list. Fix brand names, product names, people's names and misheard words with `captions.py fix words.json --replace "wrong=right" ...`. Ask the user only about words you cannot resolve (tap choices where possible), at most 5.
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
