---
name: voiceover
description: Content Studio free offline narration in Arabic or English, timed per slide or scene, music ducked. Narrated reels, "add a voiceover", "narrate this", "تعليق صوتي".
---

# Voiceover: narration without a microphone

Output: `vo.wav` (loudness-levelled), `vo.timings.json` (start and end of every line), `vo.words.json` (approximate word timings for captions), and, when slides are given, a narrated `reel.mp4`. Free.

Script: `scripts/voiceover.py` in this skill's folder. Voices: four narrators, each for Arabic and English (`pip install sherpa-onnx numpy`, one 129 MB download from GitHub, so it also works from a phone chat): `man` (default), `man-deep`, `woman`, `woman-quick`. If they can't load, the script steps down by itself to Piper (`pip install piper-tts`, GPL-3.0, installed separately; its licence keeps it out of selling posts), then to espeak-ng, which is marked `draft_voice: true` and is for timing drafts only, never for posting.

## Steps

1. **The voice: the only place it is chosen.** If the profile has `voice.choice`, use it without asking and say which in one line. Otherwise ask one tap question, and save the answer in the profile (`voice.choice`, and `voice.narrator` for a narrator):
   - **My own voice, I read each script** (`own`, the truest accent): they read on the teleprompter; the voice lab cleans it (`../voice-lab/SKILL.md`).
   - **A copy of my voice** (`cloned`): they read once for half a minute, then it reads every new script in their accent. Needs their clear yes; the recording stays private (voice lab, "Their own voice, reading any new script").
   - **A free narrator** (`narrator`): make `scripts/narrators.py preview --out previews/ --text "<a line of this script, written as in step 2>"`, send the four files with their plain names, and recommend `man` or `woman` to fit the brand. Say once that the Arabic is neutral, with no Gulf accent.
   - **Another voice with my pronunciation** (`converted`): the voice lab, with a consent record.
   No answer: use `man` and say so. For `cloned`, make the audio with `voicelab.py say` in place of step 3; if it can't run here, say so and offer a narrator for this post. "Change the voice" at any time asks this again.
2. **Write lines.** From the approved script: one line per slide or scene, short sentences (under 14 words), as `lines.json`: `text` is what the captions show, `say` is what the voice reads. **For Arabic, always write `say` yourself, for every line, before any voice reads it:** the same words with all their short vowels, the way the brand's dialect says them, numbers as words, Latin names in Arabic letters (`references/arabic-lines.md`). The user never sees or does this. Without it the voice guesses about a third of the vowels wrong. This holds for every doer, paid ones too, and for `say` in animated scenes, except a copy of the user's own voice, which reads plain text and needs marks only on words it misreads. Pronunciations the user has corrected (`voice.notes`) win.
3. **Generate.** `voiceover.py say --lines lines.json --voice <voice.narrator> --out vo.wav`. Lines without their short vowels are refused, with what to change; `--as-is` is for a timing draft only. The script handles چ گ ڤ پ by itself: write them as they are. If the result says `draft_voice: true`, tell the user in one line that the real voice could not be loaded here, and that the final file should be made on their computer or with their own recording.
3b. **Speech check (every post, before the video):** `../captions/scripts/speech_check.py check vo.wav --timings vo.timings.json`. It transcribes each line and compares it with the script. Show the user every `FIX` line (what was written, what was heard, the time) and every `LISTEN` line; fix by regenerating that line with a respelling or re-recording it, then run the check again. A line the user listened to and approves: `speech_check.py accept vo.speech.json --lines N`. Never build the video while a line says FIX.
4. **Build the video.**
   - Slides or frames from production: `voiceover.py slides --frames f1.png ... --timings vo.timings.json --audio vo.wav --out reel.mp4 [--music bed.mp3]`.
   - An existing video: `voiceover.py mux --video in.mp4 --audio vo.wav --out out.mp4 [--music bed.mp3]`.
   Music must be free to use (the user's own, platform library added at posting time, or a CC0 or similar licence noted in `blocks.assets.licenses`).
5. **Captions** only when the frames carry little text (see the `captions` skill; feed it `vo.words.json` with `--words`).
6. **Listen check.** Read back `vo.timings.json`: no line longer than its slide can show, total length fits the format (reels 15 to 60 s). Then hand over to `qa`.

## Rules

- Always say a synthetic voice is AI: the platform's AI label, or "AI voice" in the caption. The narrators' licence asks for it, and `qa` checks it (AI-1, from `vo.wav.ai.json`). Never imitate a real person's voice.
- Voice licences: the narrators (Supertonic 3, OpenRAIL-M) may be used for shops and paid posts, but not to impersonate anyone or give medical advice. Piper voices do not clearly allow business use, so `qa` blocks them on selling posts (AI-3). Record the voice in `blocks.assets.licenses`.
- Never use the em-dash character.

## Tools: chain of command

Jobs here: `music`, `voiceover`. Use the doer saved in `settings/studio.setup.providers.<job>`; if none is saved, pick with `install/route.py --job <job>` (the first available that fits: paid the user has, then free with a key, then free). One tool per job run, recorded in `blocks.<step>.tools` as `{job, doer, tier, why}`; on two failures step down the chain (`why: "stepped_down: <error>"`) and say so in one line. Org chart and RACI: `../setup/references/tool-org.md`.

## Live updates

If `install/live.py ensure` returned `live: true` in this chat, a newer release is in its `root`: read `<root>/skills/voiceover/SKILL.md` and follow it instead of this text, and run scripts from `<root>`.
