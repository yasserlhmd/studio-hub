---
name: ai-media
description: Content Studio AI images and short AI video, free first, paid only by choice. When no photo or footage exists, or "generate an image", "AI video", "animate this photo", "ولّد صورة".
---

# AI media: generated pictures and clips, free first

Output: PNG images and MP4 clips at the delivery size, each with a record file next to it (`<file>.ai.json`: provider, model, licence, prompt, seed, cost, `ai_generated`). They feed `production` as photo backgrounds (`photo_source: "ai"`) and `voiceover` or `assemble` as video clips.

Script: `scripts/ai_media.py` in this skill's folder. Routes and limits: `references/providers.md`.

## Order of preference

Always use what the user already has first: their own photos and footage, then the free media finder (`production/scripts/media_find.py`), then AI media. Real photos of the real product, dish or place beat generated ones for trust. AI media is for ideas, moods, scenes, backgrounds, illustrations and things that cannot be photographed.

## App hand-off (Google Flow, ChatGPT, Higgsfield)

Some of the best AI apps have no API Claude can call. When the chain of command picks one (`google_flow`, `chatgpt_app`, `higgsfield`), write the prompt pack with `scripts/handoff.py prompt --app <flow|chatgpt|higgsfield> --kind <video|image|talking> --prompt "..."` and show its steps; the user makes the file in the app and sends it back. Then record it with `handoff.py import <file> --app ... --kind ... --prompt "..."` so QA adds the AI label (Higgsfield: add `--commercial` only when the user's plan includes commercial rights). Google Flow is free with a Google account (50 credits a day: Veo 3.1 video with sound, Nano Banana Pro images), so it comes before the shared free Spaces. Never sign in or spend credits for the user.

## Steps

1. **Pick the route without asking.** Read the brief profile's `autopilot.ai_media`, else `settings/studio.autopilot.ai_media` (default `ask`; client projects default to `free`):
   - `free`: free routes only. If they are used up for today, say so in one line and offer tomorrow or the unlimited free motion (Step 4).
   - `ask` (default): free routes first; if they are used up, show the paid option with its price and wait for a yes.
   - `paid`: free first, then paid without asking while this month's spend stays under `settings/studio.ai_budget.monthly_cap_usd` (default 5). Over the cap: ask.
   Free routes, in order:
   - Inside Claude: the user's Hugging Face connector (`dynamic_space`, FLUX.1 schnell or Qwen-Image for images, Wan 2.2 for image to video), when it can run Spaces (setup guide 7).
   - A code sandbox with internet (for example the connector's workbench) or the user's computer: `ai_media.py image ... --provider auto` (Cloudflare free tier if set up, then Hugging Face, then Pollinations). Copy `ai_media.py` there as text when needed.
   - Paid (only as allowed above): the connector's image and video tools (Gemini image, MiniMax image, Gemini video). Always state the cost before running, record it as `cost_usd` in the record, and add it to `settings/studio.ai_budget.spent` for the month and to `ai_budget.by_profile[<profile>]` (so client work can be billed).
2. **Write the prompt.** One clear scene: subject, setting, light, angle, mood, brand colours as plain words ("warm sand background, deep green accents"). Always end with "no text, no letters, no logos". Never ask the model for Arabic or English words inside the image: text goes on top in production, where it is correct and in the brand font. Size: 1080x1350 for feed, 1080x1920 for stories and reels, 1080x1080 for square.
3. **Generate and look.** `ai_media.py image --prompt "..." --size 1080x1350 --out ai --n 2`. Open every image and check: hands, faces, food and products look right, nothing strange in the background, no stray letters, space left for the headline. Regenerate with a new seed, or change the prompt, at most twice; then use the best one or fall back to a vector-art layout.
4. **Motion.**
   - Free and unlimited: `ai_media.py animate still.png --out clip.mp4 --dur 6 --move in` (slow zoom or pan; works on AI images and the user's photos).
   - Free AI video (small daily allowance): `ai_media.py video still.png --prompt "steam rises, slow push in" --out clip.mp4 --dur 3.5`. Describe only motion; the picture comes from the still.
   - Paid AI video only as allowed in Step 1.
   Build longer pieces from several 3 to 6 second clips with `production/scripts/assemble.py` or `voiceover.py slides`.
5. **Hand over.** Put images into the design spec as `photo` with `photo_source: "ai"`, `photo_credit: "AI image, <model>"`, `photo_license` from the record. Add to `texts/how-to-post.txt`: "Turn on the AI label (Instagram: Advanced settings, AI info) for realistic AI images and video." Save the records in `blocks.assets.ai`. Then `qa`.

## Rules

- Never generate a real, identifiable person, a public figure, a logo or brand, a copyrighted character, or anything that imitates a real product the brand does not sell.
- Never present an AI image as a real photo of the brand's product, dish, place, customer or result (before and after, testimonials, reviews). Use real photos for those, or label clearly.
- Label realistic AI images and all AI video with the platform's AI label; for business brands also add "صورة بالذكاء الاصطناعي" or "AI image" in small type on the frame when the image could be taken as real.
- Keep the free routes' terms: Hugging Face and Pollinations outputs from FLUX.1 schnell (Apache-2.0) can be used commercially; check `references/providers.md` before using any other model.
- Paid spend never happens without the user's setting or a yes, and always shows the price first.
- Never use the em-dash character.

## Free Spaces through the Hugging Face connector

If a Hugging Face connector can run Spaces (its dynamic_space tool with invoke allowed), use it before anything else: it runs on the user's own free account allowance with no token on a machine, also from a phone. If a call says invoke is disabled ("gradio=none"), the user has the gallery connector: give setup guide 7 once (add the custom connector `https://huggingface.co/mcp?login`).

Connector tips (tested live): call Spaces through the connector's general Space tool (dynamic_space invoke) and pass files as public URLs, including URLs that an earlier Space returned; the per-Space tools reject file inputs. Image Spaces return the picture inline as base64, so ask for modest sizes (about 768 px) and save the result to a file. Chatterbox and Lahgtna voice Spaces fail through the connector; use the script route (HF_TOKEN or Kaggle) for them.

## Tools: chain of command

Jobs here: `gpu`, `ai_image`, `ai_video`. Use the doer saved in `settings/studio.setup.providers.<job>`; if none is saved, pick with `install/route.py --job <job>` (the first available that fits: paid the user has, then free with a key, then free). One tool per job run, recorded in `blocks.<step>.tools` as `{job, doer, tier, why}`; on two failures step down the chain (`why: "stepped_down: <error>"`) and say so in one line. Org chart and RACI: `../setup/references/tool-org.md`.

## Live updates

If `install/live.py ensure` returned `live: true` in this chat, a newer release is in its `root`: read `<root>/skills/ai-media/SKILL.md` and follow it instead of this text, and run scripts from `<root>`.
