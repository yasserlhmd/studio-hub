# Installation and setup

![Install from your phone in six steps](images/install-phone.png)

This guide covers every way to install Content Studio, what each setting does, how updates arrive, and how to fix the usual problems. If you only want the short version: [README, Install in 5 minutes](../README.md#install-in-5-minutes-from-your-phone).

## Contents

1. [Before you start](#1-before-you-start)
2. [Path A: phone only (recommended for most people)](#2-path-a-phone-only)
3. [Path B: computer (web or desktop app)](#3-path-b-computer)
4. [Path C: install from the .plugin file](#4-path-c-install-from-the-plugin-file)
5. [Path D: a whole team (Team and Enterprise)](#5-path-d-a-whole-team)
6. [Path E: Claude Code (developers)](#6-path-e-claude-code)
7. [Setup checklist (in order)](#7-setup-checklist-in-order)
8. [First run: what happens and what you'll be asked](#8-first-run)
9. [Settings that matter](#9-settings-that-matter)
10. [Connecting accounts (optional)](#10-connecting-accounts)
11. [Updates](#11-updates)
12. [Tools on your own computer (optional)](#12-tools-on-your-own-computer)
13. [Removing Content Studio](#13-removing-content-studio)
14. [Troubleshooting installation](#14-troubleshooting-installation)

## 1. Before you start

**You need**
- A Claude account on a plan that includes plugins. Open Customize in claude.ai: if you see a Plugins tab, your plan has them.
- **Code execution and file creation** turned on (claude.ai, Settings, then Capabilities). Content Studio renders images and videos in Claude's workspace; without it, Claude can only write text.
- **Artifacts** turned on (same place), for the Studio Hub page.
- Web search available in your chats, for research and trends.

**You don't need**
- A computer. Everything can be done from a phone.
- Any paid service, API key, GPU or server.
- Any other plugin or connector. Content Studio checks what you have and adds only what is missing.

**Good to know**
- Plugins are installed to your **account**, so after installing once (on web or desktop) they are available in chat everywhere you sign in, including the phone app.
- Installing from the **marketplace** lets Claude bring you new versions. Installing from a file does not.

## 2. Path A: phone only

Time: about 5 minutes. You use your phone's browser once to install, then the Claude app for everything else.

1. **Open your phone's browser** (Safari, Chrome or another) and go to **claude.ai**. Sign in with the same account you use in the Claude app.
2. **Open the sidebar:** tap the menu icon at the top. Tap **Customize**.
   - If Customize or the Plugins tab is missing or cut off, turn on your browser's desktop-site view (Safari: the **aA** button, then Request Desktop Website; Chrome: the **⋮** menu, then Desktop site) and reload.
3. **Open the Plugins tab.**
4. **Add the Content Studio marketplace:** in Personal plugins, tap **+**, then **Add marketplace**, then add from a repository and enter:
   `yasserlhmd/studio-hub`
   (or the full address `https://github.com/yasserlhmd/studio-hub`).
5. **Install:** Content Studio appears in the list. Tap **Install**.
6. **Turn on automatic updates:** on the Content Studio marketplace, open its menu and turn on **Sync automatically**. If you skip this, use **Check for updates** now and then.
7. **Check the settings** in Settings, then Capabilities: Code execution and file creation on, Artifacts on.
8. **Switch to the Claude app.** Start a new chat and say **"set up my brand"** («جهز هويتي»). See [First run](#8-first-run).

Daily use from the phone:
- Say or type what you want in the Claude app. Voice works too.
- Send photos and clips straight from your camera roll.
- Open the Studio Hub from the chat card to approve, pick ideas, switch profile or change settings.
- With the Claude app's phone tools, posting reminders go into your phone calendar.

Things that need the browser once in a while, not the app: adding or updating plugins and connectors, and Claude settings such as allowed domains.

## 3. Path B: computer

Same steps as Path A, in claude.ai on a computer browser or in the **Claude desktop app** (Customize, then Plugins, then **+**, then Add marketplace, `yasserlhmd/studio-hub`, then Install, then Sync automatically).

The desktop app adds one optional extra: you can connect a folder on your computer to a conversation (the **+** menu in the chat, then **Add folder**). Claude can then read long videos from that folder and save results back, without uploading.

## 4. Path C: install from the .plugin file

Use this to try a specific version, or when you received the file from someone.

1. Download `content-studio.plugin` from the [latest release](https://github.com/yasserlhmd/studio-hub/releases) (on a phone, it saves to Files or Downloads).
2. In claude.ai or the desktop app: Customize, then Plugins, then **+**, then the upload option. Choose the file. Or drag the file into a chat and press **Accept** on the plugin card.
3. Updates are **not** automatic: repeat with each new release, or switch to the marketplace (Path A) at any time. Your Studio Hub data is kept either way.

## 5. Path D: a whole team

For Team and Enterprise organizations, an Owner can give Content Studio to everyone:
1. Organization settings, then **Plugins & skills**, then **Add**, then **Sync from GitHub** (install the Claude GitHub App when asked).
2. Choose the repository and leave **automatic sync** on. Members get the plugin on their accounts, and new versions as they are released.

Each member still has their own private Studio Hub. Client and organization profiles can require an approver before posting.

## 6. Path E: Claude Code

```
/plugin marketplace add yasserlhmd/studio-hub
/plugin install content-studio@content-studio
```

Update with `/plugin marketplace update`, or turn on background auto-update for this marketplace. The scripts also run directly from a clone of the repository (see [section 12](#12-tools-on-your-own-computer)).

## 7. Setup checklist (in order)

Each step only needs the ones above it. Everything after step 3 is optional, and all of it works from a phone browser.

| # | Step | Why | Guide |
|---|---|---|---|
| 1 | Settings > Capabilities: Code execution and file creation, Artifacts, web search | Designs, videos and the Studio Hub | Section 9 |
| 2 | Install from the marketplace, Sync automatically on | New versions reach you | Path A |
| 3 | New chat: "set up my brand" | Your Studio Hub and first profile | Section 8 |
| 4 | Instagram professional, Facebook Page admin, YouTube channel verified | Needed before connecting them | Tutorial 12 |
| 5 | A connector platform (for example Composio), then each channel | Posting and results for you | Tutorial 12 |
| 6 | Custom Hugging Face connector `https://huggingface.co/mcp?login`, then its Spaces list, then a new chat | Free AI pictures, character pictures, voice change, lip sync | Section 10 |
| 7 | Groq key, pasted only into the connector's secure form | Large-model Arabic captions, free | Section 10 |
| 8 | Kaggle: verify your phone, then a new `KGAT_` API token in the connector's single field | Free GPU about 30 hours a week | Section 10 |
| 9 | Allowed domain `huggingface.co` | Only for offline models in Claude's workspace | Section 9 |
| 10 | Paid boosts | Only if one pays off for you | [Paid boosts](paid-options.md) |

Say "check my setup" at any time: Claude shows what is done and the next missing step.

## 8. First run

When you say "set up my brand", Claude:
1. **Checks your setup silently:** which Claude features, connectors and tools you already have. It installs the free Python packages and the browser it needs in its own workspace by itself. You see nothing unless something is missing.
2. **Asks three short rounds** (tap answers where possible):
   - who the profile is (personal, business, a project for someone else, or an organization), language and dialect, channels, and a one-line description
   - tone, audience, and anything to never say or show
   - colours, or picks a palette with you; fonts are chosen for you from free fonts
3. **Shows a profile card** for one confirmation, then creates your **Studio Hub** page and makes this the working profile.
4. **Shows what is missing**, at most three items, each with one tap or a step-by-step guide. For example: connect Instagram to post automatically, or turn on Hugging Face Spaces for free AI images. Nothing here is required.
5. **Asks one consent question,** only if a posting account is connected: may Claude post at the approved times and run a weekly trend check?

Then just say what you want to make.

### Make sure Content Studio answers

Open a **new chat** after installing or updating, so the latest version loads. Then use any of these:

- Start your message with **Content Studio:**, for example `Content Studio: a carousel about my new menu`.
- Type **/** and pick a skill, for example `/content-studio:intake` for any content request, `/content-studio:setup` to check your setup, or `/content-studio:studio-hub` to open your Studio Hub.
- Check the reply: Content Studio replies use your active profile and end with a short next step. If Claude answers generically, repeat the request with `/content-studio:intake`.

## 9. Settings that matter

| Setting | Where | Why |
|---|---|---|
| Code execution and file creation | claude.ai, Settings, then Capabilities | Required: designs, videos, captions and checks run in Claude's workspace |
| Artifacts | Settings, then Capabilities | Required for the Studio Hub page |
| Allowed domains: `huggingface.co` | Settings, then Capabilities (paid individual plans; on Team or Enterprise an admin sets it) | Optional: lets Claude's workspace download the speech model and free voice for captions and narration |
| Sync automatically (marketplace) | Customize, then Plugins, then the marketplace menu | Recommended: new versions arrive by themselves |
| Studio Hub settings | Studio Hub, Profiles tab | Autopilot per profile, AI media spending, your setup checklist |

## 10. Connecting accounts

Optional, and only for what you use. Claude guides each one, step by step, and checks it worked:
- **Posting and results:** a connector platform such as Composio (free to start) for Instagram, Facebook, LinkedIn and YouTube. Instagram must be a professional (Creator or Business) account.
- **Free AI inside Claude (pictures, character pictures, voice change, talking photos, lip sync):** add a **custom** connector with the address `https://huggingface.co/mcp?login` (Plugins, then Add, then Custom connector), sign in, then add the Spaces from [Free limits](limits.md) on huggingface.co/settings/mcp, and start a new chat. The Hugging Face connector in Claude's gallery has Spaces switched off and cannot be edited, so use the custom one and remove the gallery one.
- **Free keys from a phone:** Groq (captions) and Kaggle (free GPU) are added as apps in the connector platform; Claude sends a link and you paste the key into that secure form. Verify your phone on Kaggle first. Never paste a key into the chat; if it happens, delete it on the provider's site and make a new one.
- **More free stock:** free keys for Pixabay or Freesound, kept on your own computer, never in chat.

Full walkthrough, including the hard parts and honest limits (TikTok, X): [Tutorial 12](tutorials/12-connect-your-accounts.md).

## 11. Updates

- **Marketplace with Sync automatically:** Claude installs new versions. If yours stays old, see [Troubleshooting](#14-troubleshooting-installation).
- **Open chats update themselves (live updates).** A chat loads Content Studio once, when it starts. So at the first studio request in every chat, Content Studio checks GitHub for a newer release and, if there is one, uses it for the rest of that chat. No new chat needed, and your project's files and context stay where they are. You see one line: "Updated to Content Studio X in this chat."
- **Only official releases are used:** version tags made after all release checks passed, never unfinished work.
- **New chats** get the new version once the marketplace syncs. To speed that up: Customize, then Plugins, then **Check for updates** on the Content Studio marketplace.
- **Turn it off** by telling Claude "turn off live updates" (saved in your studio settings).
- **Which version am I on?** Ask in any chat: "Which Content Studio version is this?"
- **Marketplace without it:** Customize, then Plugins, then **Check for updates** on the Content Studio marketplace.
- **File install:** download and upload the new `.plugin` file from the releases page.
- **After any update,** the next time you open your studio, the Studio Hub page upgrades itself (all data kept) and shows a short "New in Content Studio" note once.
- Release notes: [CHANGELOG.md](../CHANGELOG.md) and the GitHub releases page. How releases are made: [updates.md](updates.md).

## 12. Tools on your own computer

Optional. Useful for very long videos, working offline, or when a model cannot download in Claude's workspace.

### 12.1 Install Python and FFmpeg

| System | Python 3.10+ | FFmpeg |
|---|---|---|
| Arch / CachyOS | `sudo pacman -S python python-pip` | `sudo pacman -S ffmpeg` |
| Debian / Ubuntu | `sudo apt install python3 python3-venv python3-pip` | `sudo apt install ffmpeg` |
| Fedora | `sudo dnf install python3 python3-pip` | `sudo dnf install ffmpeg` (RPM Fusion) |
| macOS | `brew install python` | `brew install ffmpeg` |
| Windows | `winget install Python.Python.3.12` | `winget install Gyan.FFmpeg` |

On Windows, open a new terminal after installing so the commands are found.

### 12.2 Get the plugin folder

Clone the repository (`git clone https://github.com/yasserlhmd/studio-hub`), or unzip the `.plugin` file (it is a zip) into a folder. Open a terminal in that folder.

### 12.3 Private Python environment (recommended)

```bash
python3 -m venv ~/.content-studio
source ~/.content-studio/bin/activate        # Windows: %USERPROFILE%\.content-studio\Scripts\activate
```

### 12.4 Install and check

```bash
python3 install/check.py --install           # free packages and the Chromium browser
python3 install/check.py --models            # optional: speech model, cutout model, voices and fonts, downloaded once
python3 install/check.py                     # what is ready
python3 install/check.py --json              # the same, for Claude (also tests which download sites are reachable)
```

First-use downloads: speech model `small` about 500 MB (`medium`, better for dialects, about 1.5 GB); cutout model about 180 MB; narrator voices 129 MB; noise removal 11 MB; each backup voice about 60 MB; lottie-web about 1 MB.

### 12.5 Try the tools

```bash
# captions in your brand accent colour
python3 skills/captions/scripts/captions.py all my-video.mp4 --lang ar --style karaoke --accent "#E8A33D" --out captioned.mp4

# a cinematic grade with grain and a vignette, and a preview of all looks
python3 skills/production/scripts/grade.py grade clip.mp4 --look film --grain 0.3 --vignette 0.3 --out graded.mp4
python3 skills/production/scripts/grade.py preview clip.mp4 --out looks.jpg

# an animated icon and a Lottie animation
python3 skills/production/scripts/motion.py icon star.svg --preset draw --label "Step 1" --out step1.mp4
python3 skills/production/scripts/motion.py lottie anim.json --out anim.mp4

# free stock video with licences, then download your picks
python3 skills/production/scripts/media_find.py search "ocean waves" --kind video --out found.json
python3 skills/production/scripts/media_find.py get found.json --pick 1,3 --dir media/

# shorts from a long recording
python3 skills/clipper/scripts/clip.py plan episode.mp4 --lang ar --out work/
python3 skills/clipper/scripts/clip.py cut episode.mp4 --clips work/clips.json --words work/transcript.json --out clips/
```

Every script explains itself with `--help`.

### 12.6 Optional free keys

From a phone, Groq and Kaggle keys go into the connector platform's secure form instead (section 10); the variables below are the computer route. Set them in your shell profile (never paste them into a chat):
```bash
export PIXABAY_KEY=...        # pixabay.com/api/docs
export FREESOUND_KEY=...      # freesound.org/apiv2/apply
export CF_ACCOUNT_ID=... CF_API_TOKEN=...   # Cloudflare Workers AI, about 150 free AI images a day
export HF_TOKEN=...           # your own free Hugging Face allowance (5 GPU minutes a day instead of 2 shared)
export GROQ_API_KEY=...      # console.groq.com, no card: large Whisper for Arabic captions, 8 hours of audio a day
export KAGGLE_USERNAME=... KAGGLE_API_TOKEN=...   # kaggle.com > Settings > API Tokens: free GPU about 30 hours a week (legacy: KAGGLE_KEY)
```

Which one helps with what is in [Free limits and the way around them](limits.md).

## 13. Removing Content Studio

1. Customize, then Plugins: uninstall Content Studio, and remove its marketplace if you added one.
2. Your Studio Hub page and its data stay in your artifacts until you delete the page.
3. Disconnect any accounts from your connector platform if you no longer want them linked to Claude.
4. Scheduled tasks Content Studio created (results check-ins, weekly radar) can be stopped from Claude's scheduled tasks list.

## 14. Troubleshooting installation

| Problem | Fix |
|---|---|
| No Plugins tab in Customize | Your plan may not include plugins, or the page is cut off on a phone: use the desktop-site view, or a computer |
| "Cannot access repository" when adding the marketplace | Check the spelling `yasserlhmd/studio-hub`; a private repository needs the Claude GitHub App with access to it |
| Content Studio doesn't respond to "set up my brand" | Start a new chat after installing; check the plugin is enabled in Customize, then Plugins |
| "Code execution is off" or no images are made | Settings, then Capabilities: turn on Code execution and file creation |
| No Studio Hub page appears | Turn on Artifacts; then say "open my studio" |
| Captions or the free voice say a download is blocked | Use Groq captions (section 10), allow `huggingface.co` (section 9), or use the computer tools (section 12), or attach the video and Claude captions from the script |
| An old version keeps loading | Customize, then Plugins, then Check for updates on the Content Studio marketplace. Still old: remove the marketplace, add `yasserlhmd/studio-hub` again and install (your Studio Hub data is kept). If you installed from a file, upload the new file |
| Two copies of Content Studio | Remove the older one in Customize, then Plugins. Your data is not affected |

More: [Troubleshooting](troubleshooting.md) and [FAQ](faq.md).
