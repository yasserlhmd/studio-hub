# Paid boosts: optional, for maximum results

Content Studio runs every process on free tools. Each process also has one paid option that does the job better or faster. Claude suggests it only when it would really help (for example, the free daily limit ran out, you make several talking videos a week, or the video is client work), tells you the price and why, and waits for your yes. Your free route always stays.

Prices were checked on 2026-12-05; they change, so Claude shows the current price before any paid run.

| Process | Free route (default) | Paid option | Why it helps | Source |
|---|---|---|---|---|
| Captions from speech | Groq large Whisper (free key), local Whisper, script-guided spelling | ElevenLabs Scribe v2: $0.20 per hour of audio (API) | Most accurate speech model with word timings and up to 100 key terms (names, brands), so fewer manual fixes when there is no script to spell from. | [price page](https://elevenlabs.io/pricing/api) |
| Voiceover and cloned voice | Piper voices; your cloned voice on a free Kaggle GPU (Chatterbox); voice change with Seed-VC | ElevenLabs Starter (instant voice clone, commercial use): $6 a month; Creator $22 adds a professional clone | Studio-quality Arabic in seconds instead of a few minutes on Kaggle, and a commercial licence for client work. | [price page](https://www.elevenlabs.io/pricing) |
| Talking character and lip sync | LeapTalk Space (free account), LatentSync on a free Kaggle GPU, moving still | HeyGen API lip sync (your own audio): about $0.84 a minute (Speed) or $1.74 (Precision) | Sharper mouths and teeth than the free models, and minutes instead of a queue, for videos that carry a brand's face. | [price page](https://magichour.ai/blog/heygen-pricing) |
| AI images and character pictures | Hugging Face Spaces, Cloudflare Workers AI (about 150 a day), Pollinations, FLUX.2 klein on Kaggle | Nano Banana (Gemini image) on fal: about $0.04 an image; Pro about $0.15 | Keeps a product or face consistent across edits and writes text in the image more reliably. | [price page](https://markaicode.com/pricing/fal-ai-pricing/) |
| AI video clips | Moving stills (unlimited), Wan on a Space | Kling on fal (or Veo 3.1 Lite on Google): about $0.07 to $0.14 a second on fal; Veo 3.1 Lite about $0.05 a second at 720p | Real motion for a hero shot or an ad when there is no footage and a moving still is not enough. | [price page](https://fal.ai/pricing) |
| Long video to shorts | Built-in clipper with face following (on your computer or in the cloud) | OpusClip Starter: $15 a month for 150 source minutes; Pro $29 | Handles several long podcasts a month on the phone with its own virality scoring. | [price page](https://www.enrichlabs.ai/blog/opus-clip-pricing) |
| Posting and scheduling | Your connected accounts through the connector, post packs, TikTok inbox drafts | Buffer Essentials (or Metricool for many brands): $6 a channel a month; Metricool prices per brand | Posts to X without the per-post API fee and gives one calendar for a team. | [price page](https://buffer.com/resources/buffer-vs-metricool/) |
| Results and analytics | Connector reads where available, otherwise insight screenshots at 24 hours and 7 days | Metricool: free plan for 1 brand; paid per brand (Advanced about $53 a month for 15 brands) | Results arrive by themselves for every platform, with competitor tracking and client reports. | [price page](https://metricool.com/compare-metricool/) |
| Music and sound | Freesound, YouTube Audio Library style free tracks, Openverse | Epidemic Sound Creator (Pro for client ads): $9.99 a month yearly or $17.99 monthly; Pro $16.99 yearly | Clears your channels before Content ID claims and licenses music for monetized videos. | [price page](https://photutorial.com/best-epidemic-sound-alternatives/) |
| Stock footage, templates, fonts | Openverse, Wikimedia, Pixabay, NASA, museums, Iconify | Envato (Core): about $16.50 a month yearly | One subscription for footage, music, templates and fonts, with client use included. | [price page](https://www.soundstripe.com/blogs/artlist-alternatives) |
| Design editing by a team | Built-in renderer with your brand kit; editable decks | Canva Pro: $15 a month yearly ($18 monthly) | Lets people who do not use Claude change the design themselves, with many brand kits. | [price page](https://piktochart.com/blog/canva-pricing-2026-costs-raised/) |
| GPU time for open models | Hugging Face free account (5 GPU minutes a day), Kaggle (about 30 GPU hours a week) | Hugging Face PRO, or Modal pay per second: PRO $9 a month (40 GPU minutes a day); Modal T4 about $0.59 an hour | No queue and no weekly cap for the same open models. | [price page](https://huggingface.co/docs/hub/spaces-zerogpu.md) |
| Translated version with lip sync | Translate the script, then your cloned voice on Kaggle and LatentSync | HeyGen video translation: about $0.81 a minute (Speed) or $1.50 (Precision) | One step from an Arabic video to an English one in your own voice with matching lips. | [price page](https://magichour.ai/blog/heygen-pricing) |

## How spending works

- Mode: off (never suggest), ask (default: suggest, then ask before each paid run), or on (run without asking while under your monthly cap). Change it on the Studio Hub or in chat.
- One monthly cap for all paid tools, 5 US dollars by default.
- Every paid run shows its price first, is recorded per profile (so client work can be billed), and falls back to the free route if it fails.
- Keys go in environment variables on your computer, never in the chat. Tools with a Claude connector (Canva, Buffer, Metricool, HeyGen) are connected in Claude instead.

## Choosing is up to you

Nothing is added by default. Each person picks what fits their work, or nothing at all. A quick guide by need:

| If your work needs... | Look at |
|---|---|
| Narration most weeks, or a voice ready in seconds | Voice (ElevenLabs); the same key also covers captions |
| Captions with many names and no script to read from | Captions (ElevenLabs Scribe) |
| A presenter or character talking in many videos | Talking character (HeyGen or fal lip sync) |
| Monetized YouTube videos with music | Music (Epidemic Sound) |
| X posting or one calendar for a team | Posting (Buffer or Metricool) |
| An occasional hero shot or exact product image | Pay per use on fal, no monthly plan |

Claude explains the trade-off when a trigger happens and asks; the choice and the budget stay with the user.
