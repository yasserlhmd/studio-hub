---
name: voice-lab
description: Content Studio dialect narration from one teleprompter read: the user's voice, another voice with the same pronunciation, or a clone. "use my voice", "clone my voice", "اقرأ بصوتي".
---

# Voice lab: your dialect, your voice, or another voice with your pronunciation

Arabic dialects aren't handled well by speech and voice models yet. So the voice lab starts from a person: the user reads the approved script once (teleprompter), and that recording is the source of truth for pronunciation, rhythm and feeling. Everything else is built from it.

Script: `scripts/voicelab.py` in this skill's folder (it uses `../captions/scripts/captions.py`). Voices, notes and consent live in `~/.content-studio/voices/<profile>/`; keep a copy of the voice sample as a Studio Hub asset and the confirmed pronunciation notes in the profile (`voice.notes`), so they survive a new session.

## Their own voice, reading any new script

The user reads once for half a minute; after that a copy of their voice reads every new script. Free, business use allowed, and the recording stays where Claude works.

1. **Ask, one tap:** "Is this your own voice, and may I use a copy of it to read your scripts? Your recording stays private." Buttons: "Yes, it's my voice" / "Use a ready voice instead". No yes, no copy: use a narrator (`voiceover` step 1). Only the user's own voice goes this way; anyone else's needs step 0.
2. **One reading, 20 to 30 seconds.** Give them the text in their dialect, on the teleprompter or in the chat: phone 20 cm away, a quiet room, their normal talking voice. It opens with their yes in their own words, then everyday lines with the letters voices get wrong. Gulf example, reword it for their dialect and topic: «أنا [الاسم]، وهذا صوتي، وموافق إنه يقرأ نصوصي. هلا والله، شلونكم اليوم؟ باچر من الصبح نفتح، والگهوة علينا. تعالوا ذوگوا، وإذا عجبكم الطعم خذوا معاكم للبيت. ناطرينكم من الساعة خمس لي عشر بالليل.» If the voice doesn't open with that yes, or sounds like someone else, a recording of a recording or a famous person, stop and ask.
3. **Set it up:** `voicelab.py own reading.m4a --profile ID --name "..." --confirmed-mine`. It cleans the recording and keeps the clearest 10 seconds. If it says the room is loud or the reading is short, ask for one more take. Save `voice.choice: "cloned"`, the consent, and the sample as a private Studio Hub asset, so a later chat has it. Never put it on a public page, in a repository or in a post.
4. **Read a script:** `voicelab.py say lines.json --out vo.wav --profile ID` (the same `lines.json` as `voiceover`, or a text file). It writes `vo.timings.json` and `vo.words.json` too. Say before it starts that half a minute of narration takes about 3 minutes, plus a one-time 3.2 GB download.
5. **Listen, then fix only what is wrong.** This voice reads plain text well, so leave the vowels out and mark only a word it misreads (گبلا became right as گَبْلا). Save that word with `note --add "گبلا=گَبْلا"`, then make only its line again: `--only 2`. Right words but an odd reading: `--only 2 --take 2`. Then the speech check in step 3.
6. **If it can't run here** (under 6 GB of memory, or the download is blocked), say so in one line and offer: a ready narrator now, their own reading, or a free online service. Online means their recording is uploaded, so ask first, name the service, and only after a yes run `consent ... --relation self --online yes`. The script refuses otherwise.
7. **"Delete my voice":** remove `~/.content-studio/voices/<profile>/` and the Studio Hub asset, clear `voice.consent` and `voice.choice`, and confirm in one line.

## Step 0: consent, once per voice

Before anything is cloned or converted, record whose voice it is:
- `consent --profile ID --name "..." --relation self` for the user's own voice.
- `--relation consented --note "where the written consent is"` for someone else, such as a team member or a client. Ask for that consent to be in writing; never accept "they won't mind".
- `--relation synthetic` for a built-in or generated voice.
Never clone a public figure, a celebrity, a voice actor's work, or anyone who hasn't agreed, even as a joke or a parody. If the request is to sound like a famous person, offer an original voice instead.

## Step 1: the reading

1. Put the approved script on the teleprompter (Studio Hub, the brief's Teleprompter button, or `blocks.shotlist.teleprompter`). Lines of about 6 words, in the brand dialect exactly as approved.
2. Ask the user to record it on their phone (voice memo, or a video if they're on camera): quiet room, phone 20 cm away, one take is fine, small mistakes are fine. Stopping and repeating a line is fine too; the alignment keeps the last good take.
3. They send the file in the chat.

## Step 2: learn from it

`voicelab.py learn take.m4a --script script.txt --profile ID --lang ar`
- The speech is transcribed, then aligned to the script: the script gives the spelling, the audio gives the timing (`aligned.words.json`, also used for captions with `captions.py all ... --script`).
- A clean 10 to 20 second voice sample is cut from the best stretch.
- Words the speech model heard differently are listed as **suggestions**. Many are recognition mistakes, not pronunciation. Show the user at most 8, in a short table (script word / heard), and add only the ones they confirm: `note --profile ID --add "قال=گال"`. Confirmed notes are written into future scripts so a voice model says them the dialect way.
- `coverage` under 0.9 means lines were skipped: list `not_said` and ask for those lines only, then `splice` them in.

## Step 3: use the voice they chose

The choice itself is asked once, in `voiceover` step 1, and saved as `voice.choice`. If it is missing, ask there. Commands:

Whatever the route, every generated or recorded voice gets the speech check before it goes on a video: `../captions/scripts/speech_check.py check vo.wav --script new-script.txt`. Wrong words go back into the pronunciation notes as respellings, and the line is made again.


| Option | Command | When |
|---|---|---|
| **Keep my voice** (recommended for dialect) | `clean take.m4a --out vo.wav` | Best pronunciation; nothing is generated, so no AI label for the voice |
| **Another voice, my pronunciation** | `convert take.m4a --to other-voice.wav --out vo.wav --consent ID` | A narrator voice, a character, or privacy; keeps exact words, timing and feeling |
| **A copy of my voice, a new script** | `say lines.json --out vo.wav --profile ID` | No time to record; keeps their accent (section above) |

If a word still sounds wrong after a note, record just that word and `splice base.wav --at 3.2-3.9 --with patch.wav`.

Then hand the audio to `voiceover` (slide timing, music ducking) or to production as the narration track, and to `captions` with `--script`.

## Free routes and limits

- `clean`: removes background noise and music (DPDFNet, Apache-2.0, `pip install sherpa-onnx numpy` and one 11 MB download from GitHub), then levels the voice; unlimited, nothing generated. A clean recording is left alone. The result gives `voice_over_background_db` before and after; if it has `advice`, the background was loud: caption from the original, listen for lost words, and offer a new take of those lines. With `note`, only a light filter ran: say so.
- For a video, clean its sound and put it back: `clean clip.mp4 --out vo.wav`, then `../voiceover/scripts/voiceover.py mux --video clip.mp4 --audio vo.wav --out clean.mp4`.
- `convert`: Chatterbox VC (MIT) where Claude works. With `--online yes`: X-VC (MIT), then MeanVC2 (Apache-2.0) on free Hugging Face Spaces, then Seed-VC (GPL-3.0 code), then Kaggle, before it.
- `say`: Chatterbox Multilingual (MIT for the code and the model, so shops may use it; every output carries an inaudible watermark) where Claude works: `pip install chatterbox-tts "setuptools<81"`, about 6 GB of memory. With `--online yes`, free Spaces and then Kaggle are the backup.
- Free Spaces share a small daily GPU allowance. When it runs out, the script says so: offer to try later, to use the user's computer, or to keep the user's own cleaned voice. A free Hugging Face token (set on their computer, never pasted in chat) gives more.

## Rules

- No consent record, no cloning or converting. The script refuses, and so do you.
- Every generated voice gets a record (`<file>.ai.json`) with the consent; `qa` checks it (AI-5) and the post pack includes the platform's AI label step.
- Use a cloned voice only for the profile it belongs to, never to put words in someone's mouth they didn't approve, and never for ads that pretend to be a real customer.
- A teleprompter reading is for content; never use it to make the user sound like they said something else.
- Never use the em-dash character.

## Fish Audio (free key, optional)

When `FISH_API_KEY` is set, Fish Audio comes first for `say`: the user clones their own voice in their Fish Audio account from about 10 seconds of the teleprompter reading (consent record first), sets `FISH_VOICE_ID`, and runs `voicelab.py say ... --route fish`. The default model is Fish Audio's free developer model. Free output is personal use only: `qa` blocks it on brand, sales or client posts (AI-3) unless the user has a paid Fish plan and set `FISH_PLAN=paid`. Test one Kuwaiti line before a whole script.

## Paid boost (optional)

Free routes first. Suggest the paid option only on a real trigger, with the price and why, and run it only after a yes: see `../setup/references/paid-options.md` (`../production/scripts/advisor.py suggest voice`).

## Free Spaces through the Hugging Face connector

If a Hugging Face connector can run Spaces (its dynamic_space tool with invoke allowed), use it before anything else: it runs on the user's own free account allowance with no token on a machine, also from a phone. If a call says invoke is disabled ("gradio=none"), the user has the gallery connector: give setup guide 7 once (add the custom connector `https://huggingface.co/mcp?login`).

Connector tips (tested live): call Spaces through the connector's general Space tool (dynamic_space invoke) and pass files as public URLs, including URLs that an earlier Space returned; the per-Space tools reject file inputs. Image Spaces return the picture inline as base64, so ask for modest sizes (about 768 px) and save the result to a file. Chatterbox and Lahgtna voice Spaces fail through the connector; use the script route for them. A voice sample goes to a Space or a public link only after the user said yes to that upload.

Phone route for a cloned Arabic voice (tested live 5 December 2026): 1) the connector's Space tool on `anwar-dev/bayan-arabic-tts` turns the script into Arabic speech (a fixed narrator voice; model licence: NVIDIA open model terms, see its card); 2) `hugging-apps/x-vc-voice-conversion` with that audio as source and the user's own consented voice sample (a public link) as reference gives the same words in the user's voice. Short lines work best (under 20 seconds each). Check the result by ear before use; label it as an AI voice.

## Tools: chain of command

Jobs here: `voice_clone`. Use the doer saved in `settings/studio.setup.providers.<job>`; if none is saved, pick with `install/route.py --job <job>` (the first available that fits: paid the user has, then free with a key, then free). Exception: a copy of the user's own voice starts with `own_copy`, whatever is connected (`why: "fits: the recording stays here"`). One tool per job run, recorded in `blocks.<step>.tools` as `{job, doer, tier, why}`; on two failures step down the chain (`why: "stepped_down: <error>"`) and say so in one line. Org chart and RACI: `../setup/references/tool-org.md`.

## Live updates

If `install/live.py ensure` returned `live: true` in this chat, a newer release is in its `root`: read `<root>/skills/voice-lab/SKILL.md` and follow it instead of this text, and run scripts from `<root>`.
