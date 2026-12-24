# Paid boosts: optional, for maximum results

Content Studio runs every process on free tools. Each process also has one paid option that does the job better or faster. Claude suggests it only when it would really help (for example, the free daily limit ran out, you make several talking videos a week, or the video is client work), tells you the price and why, and waits for your yes. Your free route always stays.

Prices were checked on 2026-12-05; they change, so Claude shows the current price before any paid run.

| Process | Free route (default) | Paid option | Why it helps | Source |
|---|---|---|---|---|
| Captions from speech | Groq large Whisper (free key), local Whisper, script-guided spelling | ElevenLabs Scribe v2: $0.20 per hour of audio (API) | Most accurate speech model with word timings and up to 100 key terms (names, brands), so fewer manual fixes when there is no script to spell from. | [price page](https://elevenlabs.io/pricing/api) |
| Voiceover and cloned voice | Four narrators (business use allowed); a copy of your own voice made where Claude works (Chatterbox, business use allowed); voice change with X-VC | ElevenLabs Starter (instant voice clone, commercial use): $6 a month; Creator $22 adds a professional clone | Studio-quality Arabic in seconds instead of a few minutes on Kaggle, and a commercial licence for client work. | [price page](https://www.elevenlabs.io/pricing) |
| Talking character and lip sync | LeapTalk Space (free account), LatentSync on a free Kaggle GPU, moving still | HeyGen API lip sync (your own audio): about $0.84 a minute (Speed) or $1.74 (Precision) | Sharper mouths and teeth than the free models, and minutes instead of a queue, for videos that carry a brand's face. | [price page](https://magichour.ai/blog/heygen-pricing) |
| AI images and character pictures | Hugging Face Spaces, Cloudflare Workers AI (about 150 a day), Pollinations, FLUX.2 klein on Kaggle | Nano Banana (Gemini image) on fal: about $0.04 an image; Pro about $0.15 | Keeps a product or face consistent across edits and writes text in the image more reliably. | [price page](https://markaicode.com/pricing/fal-ai-pricing/) |
| AI video clips | Moving stills (unlimited), Wan on a Space | Kling on fal (or Veo 3.1 Lite on Google): about $0.07 to $0.14 a second on fal; Veo 3.1 Lite about $0.05 a second at 720p | Real motion for a hero shot or an ad when there is no footage and a moving still is not enough. | [price page](https://fal.ai/pricing) |
| Long video to shorts | Built-in clipper with face following (on your computer or in the cloud) | OpusClip Starter: $15 a month for 150 source minutes; Pro $29 | Handles several long podcasts a month on the phone with its own virality scoring. | [price page](https://www.enrichlabs.ai/blog/opus-clip-pricing) |
| Posting and scheduling | Your connected accounts through the connector, post packs, TikTok inbox drafts | Buffer (free plan first, then Essentials; Metricool for many brands): free plan for 3 channels with 10 queued posts each; Essentials from $5 a channel a month billed yearly; Metricool prices per brand | Posts to X without the per-post API fee and gives one calendar for a team. | [price page](https://buffer.com/pricing) |
| Results and analytics | Connector reads where available, otherwise insight screenshots at 24 hours and 7 days | Metricool: free plan for 1 brand; paid per brand (Advanced about $53 a month for 15 brands) | Results arrive by themselves for every platform, with competitor tracking and client reports. | [price page](https://metricool.com/compare-metricool/) |
| Music and sound | Freesound, YouTube Audio Library style free tracks, Openverse | Epidemic Sound Creator (Pro for client ads): $9.99 a month yearly or $17.99 monthly; Pro $16.99 yearly | Clears your channels before Content ID claims and licenses music for monetized videos. | [price page](https://photutorial.com/best-epidemic-sound-alternatives/) |
| Stock footage, templates, fonts | Openverse, Wikimedia, Pixabay, NASA, museums, Iconify | Envato (Core): about $16.50 a month yearly | One subscription for footage, music, templates and fonts, with client use included. | [price page](https://www.soundstripe.com/blogs/artlist-alternatives) |
| Design editing by a team | Built-in renderer with your brand kit; editable decks | Canva Pro: $15 a month yearly ($18 monthly) | Lets people who do not use Claude change the design themselves, with many brand kits. | [price page](https://piktochart.com/blog/canva-pricing-2026-costs-raised/) |
| GPU time for open models | Hugging Face free account (5 GPU minutes a day), Kaggle (about 30 GPU hours a week) | Hugging Face PRO, or Modal pay per second: PRO $9 a month (40 GPU minutes a day); Modal T4 about $0.54 an hour, with $30 of compute a month included | No queue and no weekly cap for the same open models. | [price page](https://huggingface.co/docs/hub/spaces-zerogpu.md) |
| Translated version with lip sync | Translate the script, then your cloned voice on Kaggle and LatentSync | HeyGen video translation: about $0.81 a minute (Speed) or $1.50 (Precision) | One step from an Arabic video to an English one in your own voice with matching lips. | [price page](https://magichour.ai/blog/heygen-pricing) |

## Do paid options add new abilities? Yes, and it depends on your device

Paid options do more than speed things up. On some devices they make possible what the free routes can't do there, and on some platforms they reach places the free routes can't post to.

- **Phone only:** Phone only, no computer: free heavy routes (Kaggle, local models) need a computer or allowed domains, so paid routes through Claude connectors add the most here.
- **Computer with the tools:** Computer with the tools installed: most work is already free; paid mainly saves time and adds licences.
- **Claude in a browser or app, without your computer:** Claude in the browser or app without your computer: the workspace blocks many download sites; API and connector routes keep working.

### What each paid option adds, by device

| Process | Cost | Phone only | Computer | Cloud chat |
|---|---|---|---|---|
| Captions from speech | $0.20 per hour of audio (API) | Large-model captions with no computer: runs through the API instead of a local model download, which a cloud chat may block | No model download or GPU needed; faster than local Whisper | Works even when huggingface.co is not on the allowed list |
| Voiceover and cloned voice | $6 a month; Creator $22 adds a professional clone | Your cloned voice from the phone through the ElevenLabs connector; the free clone needs Kaggle set up on a computer | Seconds instead of a Kaggle run of a few minutes | No GPU or Kaggle access needed |
| Talking character and lip sync | about $0.84 a minute (Speed) or $1.74 (Precision) | Lip-synced presenter videos from the phone through the HeyGen connector; free lip sync needs Kaggle on a computer | No queue; minutes per video | No GPU needed |
| AI images and character pictures | about $0.04 an image; Pro about $0.15 | Consistent product and character images without Kaggle | No GPU needed | Runs through one API key or connector |
| AI video clips | about $0.07 to $0.14 a second on fal; Veo 3.1 Lite about $0.05 a second at 720p | Real AI motion from the phone | No GPU needed; free routes can only animate stills | Runs through one API |
| Long video to shorts | $15 a month for 150 source minutes; Pro $29 | Long video to shorts entirely on the phone in the OpusClip app | Not needed; the free clipper already runs here | Long uploads that are too big for a chat |
| Posting and scheduling | free plan for 3 channels with 10 queued posts each; Essentials from $5 a channel a month billed yearly; Metricool prices per brand | One app to schedule every platform, with reminders | Same | Same, through the connector |
| Results and analytics | free plan for 1 brand; paid per brand (Advanced about $53 a month for 15 brands) | Results arrive by themselves; no insight screenshots | Same | Same, through the connector |
| Music and sound | $9.99 a month yearly or $17.99 monthly; Pro $16.99 yearly | Licensed tracks in the Epidemic app | Plugins for editors | Tracks downloaded into the project |
| Stock footage, templates, fonts | about $16.50 a month yearly | One library for footage, music, templates and fonts | Same | Same |
| Design editing by a team | $15 a month yearly ($18 monthly) | Edit designs yourself in the Canva app | Same | Designs made through the Canva connector |
| GPU time for open models | PRO $9 a month (40 GPU minutes a day); Modal T4 about $0.54 an hour, with $30 of compute a month included | Not used directly; makes the free open-model routes faster when they run | No queue and no weekly cap | No weekly cap on Hugging Face Spaces |
| Translated version with lip sync | about $0.81 a minute (Speed) or $1.50 (Precision) | Arabic to English version from the phone through the HeyGen connector | One step instead of several free ones | No GPU needed |

### What each paid option adds, by platform and audience

| Process | Extra reach | Cost |
|---|---|---|
| Captions from speech | All platforms: cleaner burned captions and SRT files for YouTube, LinkedIn and Facebook | $0.20 per hour of audio (API) |
| Voiceover and cloned voice | Podcasts and YouTube narration at studio quality; Commercial licence for client and ad content | $6 a month; Creator $22 adds a professional clone |
| Talking character and lip sync | Reels, Shorts and TikTok with a talking presenter; Client-facing and ad videos | about $0.84 a minute (Speed) or $1.74 (Precision) |
| AI images and character pictures | Ads and carousels with an exact product; Images with readable text | about $0.04 an image; Pro about $0.15 |
| AI video clips | Hero shots for Reels, Shorts and ads when there is no footage | about $0.07 to $0.14 a second on fal; Veo 3.1 Lite about $0.05 a second at 720p |
| Long video to shorts | Shorts, Reels and TikTok from podcasts, with auto-posting from OpusClip | $15 a month for 150 source minutes; Pro $29 |
| Posting and scheduling | X posting without the per-post API fee; TikTok posted publicly by an approved partner app instead of inbox drafts; Pinterest pins and LinkedIn company pages; Team approvals on one calendar | free plan for 3 channels with 10 queued posts each; Essentials from $5 a channel a month billed yearly; Metricool prices per brand |
| Results and analytics | Instagram, TikTok, YouTube, LinkedIn, X and Pinterest results in one place; Competitor tracking and client reports | free plan for 1 brand; paid per brand (Advanced about $53 a month for 15 brands) |
| Music and sound | YouTube monetization without music claims; Client ads with music (Pro plan) | $9.99 a month yearly or $17.99 monthly; Pro $16.99 yearly |
| Stock footage, templates, fonts | Higher-end footage for ads and YouTube; Client use included | about $16.50 a month yearly |
| Design editing by a team | Team and client edits without Claude; Many brand kits for agencies | $15 a month yearly ($18 monthly) |
| GPU time for open models | Same outputs, made faster | PRO $9 a month (40 GPU minutes a day); Modal T4 about $0.54 an hour, with $30 of compute a month included |
| Translated version with lip sync | An English (or other language) audience for the same video; LinkedIn and YouTube reach beyond Arabic speakers | about $0.81 a minute (Speed) or $1.50 (Precision) |

To see this for your own setup, ask Claude "what would paid add on my phone?" (it runs `advisor.py matrix --device phone`). Every option stays optional: weigh the benefit against the cost and decide.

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
