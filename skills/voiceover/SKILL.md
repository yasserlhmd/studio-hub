---
name: voiceover
description: Content Studio free offline narration in Arabic or English, timed per slide or scene, music ducked. Narrated reels, "add a voiceover", "narrate this", "تعليق صوتي".
---

# Voiceover: narration without a microphone

Output: `vo.wav` (loudness-levelled), `vo.timings.json` (start and end of every line), `vo.words.json` (approximate word timings for captions), and, when slides are given, a narrated `reel.mp4`. Free.

Script: `scripts/voiceover.py` in this skill's folder. Engine: Piper (`pip install piper-tts`, GPL-3.0, installed separately, never bundled), with voices downloaded once from the rhasspy/piper-voices collection. Default Arabic voice `ar_JO-kareem-medium`, default English `en_US-lessac-medium` (run `voiceover.py voices`). Fallback: espeak-ng, which sounds robotic; its output is marked `draft_voice: true` and is for timing drafts only, never for posting.

## Steps

1. **Ask once: whose voice?** The user's own recorded voice is always better for trust and reach. Offer: record it (send a voice note per line or one take; the teleprompter on the studio page helps), or use a synthetic voice. If the brand's audience is local and dialect matters, say that the free Arabic voices speak a neutral, non-Gulf Arabic, and offer the **voice lab** (`../voice-lab/SKILL.md`): the user reads once, then keeps their cleaned voice, switches to another voice with the same pronunciation, or uses their cloned voice for new scripts.
2. **Write lines.** From the approved script: one line per slide or scene, short sentences (under 14 words), numbers written as words where the voice stumbles. Add diacritics only where a word is ambiguous. Save as `lines.json`.
3. **Generate.** `voiceover.py say --lines lines.json --voice <voice> --out vo.wav`. If the result says `draft_voice: true`, tell the user in one line that the real voice could not be loaded here, and that the final file should be made on their computer or with their own recording.
3b. **Speech check (every post, before the video):** `../captions/scripts/speech_check.py check vo.wav --timings vo.timings.json`. It transcribes each line and compares it with the script. Show the user every `FIX` line (what was written, what was heard, the time) and every `LISTEN` line; fix by regenerating that line with a respelling or re-recording it, then run the check again. A line the user listened to and approves: `speech_check.py accept vo.speech.json --lines N`. Never build the video while a line says FIX.
4. **Build the video.**
   - Slides or frames from production: `voiceover.py slides --frames f1.png ... --timings vo.timings.json --audio vo.wav --out reel.mp4 [--music bed.mp3]`.
   - An existing video: `voiceover.py mux --video in.mp4 --audio vo.wav --out out.mp4 [--music bed.mp3]`.
   Music must be free to use (the user's own, platform library added at posting time, or a CC0 or similar licence noted in `blocks.assets.licenses`).
5. **Captions** only when the frames carry little text (see the `captions` skill; feed it `vo.words.json` with `--words`).
6. **Listen check.** Read back `vo.timings.json`: no line longer than its slide can show, total length fits the format (reels 15 to 60 s). Then hand over to `qa`.

## Rules

- Disclose a synthetic voice when the platform or the brand's audience expects it (for example a label in the caption "AI voice"), and never imitate a real person's voice.
- Voice licences: the default voices' model cards point to their training datasets (Kareem: "see URL"; Lessac: a research dataset licence) and do not clearly allow commercial use. For business brands (shops, restaurants, companies, paid promotions) recommend the user's own voice; use synthetic voices for personal accounts and drafts, and record the voice and its model card in `blocks.assets.licenses`.
- Never use the em-dash character.

## Tools: chain of command

Jobs here: `music`, `voiceover`. Use the doer saved in `settings/studio.setup.providers.<job>`; if none is saved, pick with `install/route.py --job <job>` (the first available that fits: paid the user has, then free with a key, then free). One tool per job run, recorded in `blocks.<step>.tools` as `{job, doer, tier, why}`; on two failures step down the chain (`why: "stepped_down: <error>"`) and say so in one line. Org chart and RACI: `../setup/references/tool-org.md`.

## Live updates

If `install/live.py ensure` returned `live: true` in this chat, a newer release is in its `root`: read `<root>/skills/voiceover/SKILL.md` and follow it instead of this text, and run scripts from `<root>`.
