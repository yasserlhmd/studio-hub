# Tutorial 11: AI images and video, free first

![The free-first ladder for AI media and motion from a still](../images/tut-11.jpg)

Use this when a post needs a picture or a scene you don't have: a mood shot for a quote, an illustration for an idea, a background for a story, a short moving scene for a reel.

## Steps

1. **Ask in one sentence:** "make a picture of a calm desk at sunrise for slide 1", «سو صورة لطبق عدس ملون على طاولة رملية», or just "continue" when the script needs one.
2. **Claude picks a free route for you.** You don't choose anything:
   - Hugging Face (free shared GPUs, no account needed)
   - Cloudflare's free tier, if you set it up (the most free images per day)
   - Pollinations (always there, draft size)
3. **Claude looks at every image before you do.** It regenerates odd hands, faces or food, and leaves space for your headline. Text is never drawn by the AI: your words go on top in your brand font, so Arabic always comes out right.
4. **Want it to move?**
   - Free and unlimited: a slow zoom or pan from the still.
   - Free AI video: a 3 to 5 second clip from the still ("steam rises, slow push in"), a few per day.
5. **Approve as usual.** The post pack reminds you to turn on the platform's AI label.

## When the free allowance runs out

What happens depends on the "AI images and video" setting on the Brands tab:

| Setting | What happens |
|---|---|
| Free only | Claude waits for tomorrow's free allowance or uses the free zoom and pan |
| Free, then ask (default) | Claude shows you the paid option and its price, for example "about $0.03 for this image" or "about $0.70 for a 10-second 720p clip", and waits for your yes |
| Paid allowed | Claude uses paid tools without asking, up to your monthly cap (default $5). The month's spend shows under the setting |

Paid tools run through a connector you already use in Claude (for example Composio). Nothing is charged without your setting or your yes.

## Optional: more free images per day

- **Cloudflare (about 150 images a day):** make a free Cloudflare account, create an API token with Workers AI permission, then on your computer set `CF_ACCOUNT_ID` and `CF_API_TOKEN`.
- **Hugging Face (more GPU time):** make a free account and set `HF_TOKEN`. Inside Claude, turn on Spaces in your Hugging Face MCP settings.
- **Pollinations (full size, no wait):** free sign-up, then set `POLLINATIONS_TOKEN`.

## Good to know

- Real photos of your real product, dish, place or results always come from you. AI images are for ideas, moods and scenes, never to pass off as the real thing.
- No real people, public figures, logos or famous characters.
- The default models (FLUX.1 schnell, Qwen-Image, Wan 2.2) allow commercial use. The quality check blocks non-commercial models in business posts.
