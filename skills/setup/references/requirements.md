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
| Weekly trend radar and results check-ins | Optional | Scheduled tasks (built in) | Run on request ("check trends") |
| Free AI images and video | Optional | Hugging Face connector with Spaces switched on > `ai_media.py` in a workspace or computer with internet | Free media finder, vector art, motion from stills |
| Paid AI media | Never required | Connector platform's paid image and video tools | Free routes |
| Captions, clipper, voiceover models | Optional | Claude's workspace with `huggingface.co` allowed > the user's computer (`install/check.py --models`) | Captions typed from the script; the user's own voice |
| Voice lab: another voice or a cloned voice | Optional | Free Hugging Face Spaces (Seed-VC, Chatterbox Multilingual) > Chatterbox on the user's computer | The user's own cleaned reading (always free) |
| Character lab: new images and talking videos | Optional | Free Hugging Face Spaces (Qwen-Image-Edit, LeapTalk, Wan 2.2) | A moving still with the voice; filming for real |
| Photo cutouts | Optional | Workspace or computer with GitHub reachable (model downloads once) | Photos used as they are |
| The user's own files and footage | Optional | Attach in chat > the desktop app's connected folders | Attach in chat |

## Channel notes for automatic posting

| Channel | What the account must be | Limits to tell the user |
|---|---|---|
| Instagram | A professional account (Creator or Business). Some connection methods also need it linked to a Facebook Page. | Stories can be published through the API only by Business accounts; Stories with stickers (polls, links) always stay in the post pack. |
| Facebook | A Page the user manages (admin or full control). Personal profiles cannot be posted to. | None for normal posts. |
| LinkedIn | A personal profile works; a company page needs the user to be a page admin. | Carousels are posted as PDF documents. |
| YouTube | A channel; a verified account (phone check) for videos over 15 minutes and custom thumbnails. | Shorts are vertical videos up to 3 minutes. |
| TikTok | Any account. Unaudited apps can only direct-post privately. | Send the video to the TikTok inbox as a draft (upload, publish off) and give the caption in the post pack; the user posts it publicly from the TikTok notification. Direct posting only when the connector says public posting is allowed. |
| X | Posting through the API is paid per post (about $0.015, or $0.20 with a link, in 2026). | Default to the post pack; post automatically only if the user turns it on knowing the price. |
| Threads, Snapchat | Not covered by the usual connectors. | Post pack. |

## No duplicates

- One provider per job, saved in `settings/studio.setup.providers`.
- A second connector that can do the same job is left connected but unused for that job (it may serve another job).
- Never suggest installing Content Studio again; if two versions are installed, tell the user which one to remove (keep the newer).
- Built-in Claude skills (Word, PowerPoint, Excel, PDF) are used for exports when present; nothing to install.
