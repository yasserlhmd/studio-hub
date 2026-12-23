# What each job needs

Checked December 2026. "Fallback" always works with nothing installed.

| Job | Needed? | Options, in order of preference | Fallback |
|---|---|---|---|
| Automatic updates of Content Studio | Recommended | Installed from the marketplace `yasserlhmd/studio-hub` with "Sync automatically" on > organization sync | Upload each new `.plugin` file by hand; the Studio Hub still upgrades itself |
| Studio Hub page | Yes | Claude's artifact tools (built in on claude.ai) | Briefs kept in the conversation and as files; tell the user the page needs a Claude plan with artifacts |
| Scripts, research, designs, PDFs, decks | Yes | Claude's code workspace, with Playwright and Chromium (installed automatically) | Text-only drafts |
| Reminders at posting time | Recommended | Phone tools in the Claude app (calendar event) > scheduled tasks | The post pack shows the time |
| Automatic posting | Optional | A connector platform with publishing tools for the channel (for example Composio) | Post pack + reminder; the user taps post |
| Reading results and comments | Optional | The same connector that posts > a read-only analytics connector (for example Windsor.ai) | Insight screenshots |
| Editable designs, brand kits, dashboards, docs, decks, boards | Recommended | Claude artifact types (Design, Design System, Data, Docs, Slides, Whiteboard), listed with the artifact tool; nothing to install | Rendered files and the hub |
| Ad creative analysis | Optional | Motion Creative Analytics connector (Meta ads) | Ad manager numbers only |
| Animated videos from code (kinetic text, counters, charts, drawings) | Built in | `production/scripts/animate.py`: Playwright Chromium and FFmpeg, already used for rendering | Slideshow MP4 |
| Talking cartoon or anime presenters and podcasts | Built in | `animate.py` presenter and dialogue scenes; draft voices from espeak-ng with MBROLA (`apt-get install espeak-ng mbrola mbrola-ar1 mbrola-ar2 mbrola-en1`, free; also used for phoneme-based lip sync) when no better voice is set | Captions only |
| Realistic talking characters (paid, optional) | Optional | Hedra connector or `HEDRA_API_KEY` (`paid_hedra.py`), `FAL_KEY` for Kling AI Avatar and Veo 3.1 (`paid_fal.py avatar`, `scene`), HeyGen; voices from ElevenLabs. Keys only as environment variables or connector forms | `animate.py` talking characters |
| Fish Audio voice (free key, optional) | Optional | `FISH_API_KEY` and `FISH_VOICE_ID` as environment variables (your own clone from a 10 second sample); `FISH_PLAN=paid` once on a paid plan, since free output is personal use only | Piper, Spaces, your own reading |
| App hand-off routes | Optional | A Google account for Google Flow (free, 50 credits a day); ChatGPT or Higgsfield plans if you have them | Free Spaces and moving stills |
| last30days and Diagram Design skills (optional) | Optional | Install from their GitHub marketplaces (`mvanhorn/last30days-skill`, `cathrynlavery/diagram-design`); last30days works without keys for Reddit, and TikTok or Instagram need the user's own ScrapeCreators key | Trend radar web search; render.py |
| Cloud video projects | Optional | HyperFrames by HeyGen connector, Descript connector | Local render scripts |
| Designs kept in a design tool | Optional | Canva or Figma connector | Rendered files |
| Hub buttons: Send now, New version, Listen, Comment, Export, Install app | Automatic | Built into the hub page (Claude page features); Send now needs a connector that posts | Do it in chat |
| Weekly trend radar and results check-ins | Optional | Scheduled tasks (built in) | Run on request ("check trends") |
| Free AI images and video | Optional | Custom Hugging Face connector (`https://huggingface.co/mcp?login`, guide 7) > `ai_media.py` in a workspace or computer with internet | Free media finder, vector art, motion from stills |
| Paid AI media | Never required | Connector platform's paid image and video tools | Free routes |
| Captions from speech | Optional | Groq in a connector (large Whisper, free key, guide 9) > `GROQ_API_KEY` on a computer > local Whisper in Claude's workspace with `huggingface.co` allowed (guide 8) | Captions typed from the script |
| Clipper and narrator voice models | Optional | Claude's workspace with `huggingface.co` allowed (guide 8) > the user's computer (`install/check.py --models`) | The user's own voice; cut by hand |
| Voice lab: another voice or a cloned voice | Optional | Hugging Face connector: Arabic narrator (Bayan) then X-VC voice change > Kaggle in a connector or on a computer (Chatterbox) > `HF_TOKEN` script route (Chatterbox, Lahgtna Gulf) | The user's own cleaned reading (always free) |
| Character lab: new images and talking videos | Optional | Hugging Face connector (FLUX.2 klein edit, LeapTalk, LatentSync, Wan 2.2) > Kaggle (FLUX.2 klein, LatentSync) | A moving still with the voice; filming for real |
| Heavy GPU jobs (long voice scripts, batches) | Optional | Kaggle in a connector (phone, `gpu_kaggle.py emit`) > Kaggle tool on a computer (`gpu_kaggle.py`) | Hugging Face Spaces, a few runs a day |
| Photo cutouts | Optional | Workspace or computer with GitHub reachable (model downloads once) | Photos used as they are |
| The user's own files and footage | Optional | Attach in chat > the desktop app's connected folders | Attach in chat |

## Channel notes for automatic posting

| Channel | What the account must be | Limits to tell the user |
|---|---|---|
| Instagram | A professional account (Creator or Business). Some connection methods also need it linked to a Facebook Page. | Stories can be published through the API only by Business accounts; Stories with stickers (polls, links) always stay in the post pack. |
| Facebook | A Page the user manages (admin or full control). Personal profiles cannot be posted to. | None for normal posts. |
| LinkedIn | A personal profile works; a company page needs the user to be a page admin. | Carousels are posted as PDF documents. |
| YouTube | A channel; a verified account (phone check) for videos over 15 minutes and custom thumbnails. | Shorts are vertical videos up to 3 minutes. |
| TikTok | Any account. On Composio, needs the user's own TikTok developer app (guide 6). Unaudited apps can only direct-post privately. | Send the video to the TikTok inbox as a draft (upload, publish off) and give the caption in the post pack; the user posts it publicly from the TikTok notification. Direct posting only when the connector says public posting is allowed, or through Buffer (guide 13). |
| X | Posting through the API is paid per post (about $0.015, or $0.20 with a link, in 2026). | Default to the post pack; post automatically only if the user turns it on knowing the price, or through Buffer's free plan (guide 13). |
| Pinterest | Any account with at least one board. | Through Buffer's free plan (guide 13); post pack until then. |
| Threads | Composio covers it, with the user's own Meta developer app (tested). | Automatic posting after the guide 6 setup; post pack until then. |
| Snapchat | Stories and Spotlight are not covered by connectors. | Post pack (Snapchat's own Profile Manager can schedule up to 30 days ahead). |
| Telegram | A channel the user owns, plus a bot made with @BotFather and added as a channel admin with Post Messages; public link (for example t.me/name) is simplest. Composio `telegram`, the bot token pasted in the connect form (tested). | Free and official. Photos must be at a public https link: render in the Composio workbench and use `upload_local_file`'s link, or a link a connector returned. Stories stay manual. |
| WhatsApp | Status and Channels have no official posting API; Business messaging is paid per message. | Post pack, using WhatsApp's own channel scheduling. Never use unofficial QR-linking services (risk of a ban). Click-to-WhatsApp ads run through Meta Ads. |

### Ad managers (optional, for the Ad Buyer)

| Platform | Needs | Connect |
|---|---|---|
| Meta Ads (Facebook, Instagram) | An active ad account with a payment method the user set up in Meta; at sign-in choose "current Businesses only" and tick the ad accounts | Composio `metaads` (tested) |
| TikTok Ads | A TikTok Ads Manager advertiser account | Composio `tiktok_ads` (tested) |
| Google Ads | A Google Ads account that is not cancelled; the connect form asks for its 10-digit Customer ID (top right in Google Ads); a manager account works too | Composio `googleads` (tested) |
| Snapchat Ads | A Snapchat Ads Manager ad account with a business address and payment method, plus the user's own OAuth app (Business Details > OAuth Apps, redirect `https://backend.composio.dev/api/v1/auth-apps/add`); check the ad account time zone | Composio `snapchat` after adding the app's keys in the Composio dashboard (tested) |
| X Ads | An ads.x.com account, an X developer app (pay-per-use, set a spending limit) and approved Ads API access | No Composio toolkit: after approval, the user's own X app in Composio `twitter` and the proxy to X's ads API |
| LinkedIn Ads | A LinkedIn Campaign Manager ad account, plus the user's own LinkedIn developer app (needs a LinkedIn Page) with Advertising API access, which LinkedIn reviews (can take days or weeks) | Composio `linkedin_ads` after adding the app's keys in the Composio dashboard |

Without them the Ad Buyer still plans and gives manual steps. With them it drafts paused campaigns and reads results; launches and budget raises always wait for the Owner's approval of the exact amount (`../../ads/references/ad-platforms.md`). Claude never touches billing.

## Order and dependencies (a new paid account)

Set up in this order; each step only needs the ones before it. Nothing after step 2 is required.

| # | Step | Needs first | Where | Phone? |
|---|---|---|---|---|
| 1 | Capabilities: code execution and file creation, artifacts, web search | A paid plan | claude.ai > Settings > Capabilities | Yes (browser) |
| 2 | Install Content Studio from the marketplace, Sync automatically on | 1 | claude.ai > Customize > Plugins (guide 12) | Yes (browser) |
| 3 | First run: "set up my brand" (Studio Hub and first profile) | 2 | Any chat | Yes (app) |
| 4 | Social accounts ready: Instagram professional, Facebook Page admin, YouTube channel verified | none | Each app (guides 2, 3, 5) | Yes (apps) |
| 5 | Connector platform (Composio) and each channel | 4 | Registry card or Settings > Connectors (guide 1) | Yes |
| 6 | Hugging Face: custom connector, then the Spaces list, then a new chat | A free Hugging Face account | claude.ai > Plugins > Add > custom connector (guide 7) | Yes (browser) |
| 7 | Groq key, entered in the connector's form | 5, a free Groq account | console.groq.com, then the connector link (guide 9) | Yes |
| 8 | Kaggle: phone verification, then the token in the connector's form | 5, a Kaggle account | kaggle.com > Settings (guide 9) | Yes |
| 9 | Allowed domains (only for local models in Claude's workspace) | 1 | Settings > Capabilities (guide 8) | Yes (browser) |
| 10 | Paid boosts, only when one pays off | 5 | See `paid-options.md` | Yes |

A computer is optional at every step: it adds heavy local video work and environment variables for the scripts (guide 10).

## No duplicates

- One provider per job, chosen by the chain of command (`tool-org.md`, `install/route.py`) and saved in `settings/studio.setup.providers`.
- A second connector that can do the same job is left connected but unused for that job (it may serve another job).
- Never suggest installing Content Studio again; if two versions are installed, tell the user which one to remove (keep the newer).
- Built-in Claude skills (Word, PowerPoint, Excel, PDF) are used for exports when present; nothing to install.
