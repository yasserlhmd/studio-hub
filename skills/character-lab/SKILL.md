---
name: character-lab
description: Content Studio character clones: the user, a consenting person or an original character in new images, talking videos and clips. "use my face", "video of me saying this", "شخصيتي", "فيديو لي وأنا أتكلم".
---

# Character lab: you or your character, in new images and videos

Script: `scripts/character.py` in this skill's folder. Characters live in `~/.content-studio/characters/<id>/` (consent, reference stills, a short description). Keep the chosen reference stills as Studio Hub assets and the character in the profile (`characters` list) so it survives a new session.

## Step 0: who is it, and consent

Ask once: is this you, someone who agreed in writing, or an original character you own?
- `consent --id ID --name "..." --relation self`
- `--relation consented --note "where the written consent is"` for anyone else (a staff member, a client's spokesperson).
- `--relation original --note "who created it"` for a character the user made or commissioned and owns.
Never make images or videos of a public figure, a celebrity, a politician, a child who isn't the user's own (and even then, ask whether it's wise), or a character owned by someone else (from films, games, cartoons or brands). Never make someone appear to say or endorse something they didn't. If asked, explain in one sentence and offer an original character instead.

## Step 1: register

`character.py register --id ID photo1.jpg photo2.jpg clip.mp4 --describe "short beard, navy shirt"`
- Best from 3 to 6 clear photos (face visible, good light, different angles) or a 10 to 30 second video; the sharpest frames with a visible face are kept.
- Show the chosen reference stills and ask "these ones?" before using them.

## Step 2: make

| Want | Command | Notes |
|---|---|---|
| A new image in a new place | `image --id ID --prompt "in a bright cafe, holding a cup" --out dir` | FLUX.2 klein edit (Apache-2.0), keeps the face and look; Qwen-Image-Edit-2511 for new angles; Kaggle as backup |
| The character saying a voice track | `talk --id ID --audio vo.wav --out talk.mp4` | Lip-synced on a free Space (about 9 s per part, joined); if the free allowance is out, a moving still with the voice, clearly marked not lip-synced |
| A short clip from a new image | `scene --id ID --image new.png --prompt "turns and smiles" --out clip.mp4` | Wan 2.2 (Apache-2.0), 3 to 5 seconds |

Voice for `talk` comes from the voice lab: the user's cleaned reading, another voice with their pronunciation, or their cloned voice.

Look at every result before showing it: the face matches the references, no extra fingers or warped text, the mouth moves with the words (for `talk`). Make it again with a new seed or another reference if not.

## Cartoon and anime presenters, podcasts and chats (free, no GPU)

For an original cartoon or anime host, or two characters talking like a podcast or chat, use `../production/scripts/animate.py` (runs anywhere, no GPU, no account):
1. **Cast** in the storyboard: `"cast": {"<id>": {"name", "style": "cartoon|anime" (anime is shaded, with detailed eyes), "hair_style": "short|long|curly|bald|hijab|ghutra", "hair", "skin", "shirt", "eyes", "beard", "color", "scale" (0.8 for a child), "voice": {...} }}`. Original characters only: never draw a known character, a real person's likeness, or a brand mascot.
2. **Script:** write every line in the profile's dialect as people really speak it (for Kuwait: وايد، شكثر، إي والله، ترى، وياها), short and natural; never formal Arabic unless the profile asks for it. Show the lines to the user before the voices are made.
3. **Scenes:** `presenter` (one host speaks to camera: speaker, text, title) and `dialogue` (two hosts take turns: `lines` of speaker and text). For a real conversation use `dialogue` with `"view": "scene"`: the hosts face each other in a drawn `setting` (kitchen, diwaniya, studio, street) with an anime camera that cuts to the speaker; add `fx` per line (sparkle, shock, sweat, heart, think) and optional `shots` (wide, medium, close). Prefer this for chats and podcasts; the classic view suits a presenter talking to camera. Mix freely with kinetic text, counters, charts and lists for the visuals.
4. **Voices:** each line uses the saved `voiceover` doer: the user's own recording or cloned voice (consent), a free narrator, the offline Piper voice (`voice: {"engine": "piper", "voice": "ar_JO-kareem-medium", "pitch": 1.0}`; a second host can use the same model at `pitch` 1.3), or as a last resort the draft voice (`{"voice": "mb-ar1"}`, espeak-ng with MBROLA). Give a line `audio` to use a finished WAV.
4a. **Director:** follow the `director` treatment (tone, pacing, bans, respellings) and pass its review after the render.
4b. **Speech check before rendering:** list each line's text and audio in `lines.json` and run `../captions/scripts/speech_check.py check ep --lines lines.json --out ep.speech.json`. Fix every FIX line (respell or re-record) before the render.
5. Lip sync, blinking, a slight head move, the active speaker's highlight and captions with names come from each line's audio automatically. `--beat` adds a quiet music bed under the voices.
6. Render a `--draft` or a `--still` for the user's OK on the look, then the full video; QA as usual.

For a **real or photoreal AI person** (the user, a consenting person, or a new AI face), use Step 2 instead: a picture, then a talking photo or lip sync on a GPU route (Hugging Face Spaces, then Kaggle). Two real people in a podcast: lip-sync each line separately, then place them side by side or cut between them with `assemble.py`.

## Rules

- No consent record, nothing is made. The script refuses, and so do you.
- Every output gets `<file>.ai.json` with the consent; `qa` checks it (AI-5, AI-6) and the post pack adds the platform's AI label step. The caption says the video is AI-made when a real person appears to speak words they didn't record.
- A character belongs to one profile. Never reuse a client's character elsewhere.
- Free Spaces share a small daily GPU allowance: when it's out, say so and offer later, the user's computer, or filming for real.
- Never use the em-dash character.

## Paid boost (optional)

Paid options built in, each off until the user connects it: Hedra Character-3 (connector or `HEDRA_API_KEY`, up to 4 speakers facing each other), Kling AI Avatar v2 and Veo 3.1 scenes (`FAL_KEY`), HeyGen. They animate a designed portrait (anime, cartoon or a consenting real person) to the voice track; the script, character design and voices stay ours. Free routes first. Suggest the paid option only on a real trigger, with the price and why, and run it only after a yes: see `../setup/references/paid-options.md` (`../production/scripts/advisor.py suggest talking_character`).

## Free Spaces through the Hugging Face connector

If a Hugging Face connector can run Spaces (its dynamic_space tool with invoke allowed), use it before anything else: it runs on the user's own free account allowance with no token on a machine, also from a phone. If a call says invoke is disabled ("gradio=none"), the user has the gallery connector: give setup guide 7 once (add the custom connector `https://huggingface.co/mcp?login`).

Connector tips (tested live): call Spaces through the connector's general Space tool (dynamic_space invoke) and pass files as public URLs, including URLs that an earlier Space returned; the per-Space tools reject file inputs. Image Spaces return the picture inline as base64, so ask for modest sizes (about 768 px) and save the result to a file. Chatterbox and Lahgtna voice Spaces fail through the connector; use the script route (HF_TOKEN or Kaggle) for them.

## Tools: chain of command

Jobs here: `talking_character`. Use the doer saved in `settings/studio.setup.providers.<job>`; if none is saved, pick with `install/route.py --job <job>` (the first available that fits: paid the user has, then free with a key, then free). One tool per job run, recorded in `blocks.<step>.tools` as `{job, doer, tier, why}`; on two failures step down the chain (`why: "stepped_down: <error>"`) and say so in one line. Org chart and RACI: `../setup/references/tool-org.md`.

## Live updates

If `install/live.py ensure` returned `live: true` in this chat, a newer release is in its `root`: read `<root>/skills/character-lab/SKILL.md` and follow it instead of this text, and run scripts from `<root>`.
