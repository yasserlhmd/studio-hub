# AI media routes: free and paid

Checked December 2026. Free allowances change; when a route fails with a quota message, move to the next one and tell the user in one line.

## Free

| Route | Makes | Free allowance | Setup | Notes |
|---|---|---|---|---|
| Hugging Face connector (inside Claude) | Images (FLUX.1 schnell, Qwen-Image, FLUX Krea), image editing, background removal, image to video (Wan 2.2) | Shared free GPU time per day (a few minutes: several images and 1 to 3 clips) | Add the custom Hugging Face connector and its Spaces list (setup guide 7) | Nothing to install. Best route for people who only use Claude. |
| Hugging Face Spaces (`ai_media.py --provider hf`, `video`) | Images, image to video | Same daily GPU time; no account needed, a free account and `HF_TOKEN` give more | `pip install gradio_client` | Tested: image in about 8 s, a 3 s clip in about 50 s. |
| Cloudflare Workers AI (`--provider cloudflare`) | Images (FLUX.1 schnell) | 10,000 neurons a day, about 150 images | Free Cloudflare account: `CF_ACCOUNT_ID`, API token with Workers AI permission in `CF_API_TOKEN` | Most images per day for free. Square output, cropped to size. |
| Pollinations.ai (`--provider pollinations`) | Images (FLUX) | No account: one image every 15 s at draft size | None; free sign-up gives `POLLINATIONS_TOKEN` for full size | Always available fallback. Without a token the image is about 700 px wide and upscaled: fine for backgrounds, soft for full-screen photos. |
| Motion from a still (`ai_media.py animate`) | Slow zoom or pan clips | Unlimited, offline | FFmpeg | Not AI; works on any photo. |

## Paid (only with the user's setting or a yes)

Run through the user's connector platform (for example Composio instant tools, billed to its wallet). Prices seen December 2026:

| Tool | Price | Use for |
|---|---|---|
| MiniMax image-01 | $0.35 per 100 images | Cheapest paid stills, many variations |
| Gemini image (Nano Banana) | about $0.03 per image | Higher quality, text-aware |
| Gemini video (Omni Flash) | $0.023 per second at 360p, $0.07 at 720p, $0.104 at 1080p (3 to 15 s) | Text to video; a 10 s 720p clip is about $0.70 |
| Hugging Face PRO | $9 a month | About 8 times the free GPU time, priority queue |
| Cloudflare Workers Paid | $0.011 per 1,000 neurons over the free 10,000 a day | Large batches of images |

Default monthly cap when paid is allowed: $5. Record every paid run (`cost_usd`) and the month's total in `settings/studio.ai_budget`.

## Licences of the default models

- FLUX.1 schnell: Apache-2.0, commercial use allowed.
- Qwen-Image: Apache-2.0.
- Wan 2.2: Apache-2.0.
- FLUX.1 dev and FLUX Krea dev: non-commercial licence. Use only for personal accounts, never for business brands or paid posts.
- Paid tools: the provider's terms; outputs may be used commercially under their terms. Keep the AI label rules either way.
