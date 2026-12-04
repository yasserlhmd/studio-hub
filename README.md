# Content Studio

**A free, open-source content studio that lives inside Claude, built Arabic-first and phone-first.**

You write one sentence, for example "a reel about our Ramadan offer" or «كاروسيل عن ٣ أخطاء في قراءة الملصق». Content Studio turns it into a finished, on-brand post: researched and fact-checked script, designed slides or an edited video with captions, a quality check, and your approval. Then it posts, or reminds you to post, reads the results after a day and a week, drafts replies to comments, and suggests what to make next.

It is a Claude plugin: 26 skills, a set of free tools, and a private dashboard page (the **Studio Hub**). It works from the Claude phone app; a computer is optional.

> **Status: v0.20, public beta.** All features are built and covered by 90+ automated tests. Real-world use so far: one carousel taken from intention to automatic posting. See [CHANGELOG.md](CHANGELOG.md) and the [release checklist](docs/release-checklist.md).

## Contents

1. [Who it is for](#who-it-is-for)
2. [Install in 5 minutes, from your phone](#install-in-5-minutes-from-your-phone)
3. [Other ways to install](#other-ways-to-install)
4. [What works where](#what-works-where)
5. [Your first piece, step by step](#your-first-piece-step-by-step)
6. [Everything it can do](#everything-it-can-do)
7. [What is free, what has limits, what can cost money](#what-is-free-what-has-limits-what-can-cost-money)
8. [Profiles, autopilot and setup](#profiles-autopilot-and-setup)
9. [How updates reach you](#how-updates-reach-you)
10. [Privacy and your data](#privacy-and-your-data)
11. [The 26 skills](#the-26-skills)
12. [Documentation](#documentation)
13. [Contributing and licence](#contributing-and-licence)

## Who it is for

- **Creators** who post several times a week and want a studio, not five apps.
- **Small businesses** (cafes, bakeries, shops, clinics, trainers) that need a steady stream of good posts without an agency.
- **People who make content for others** (freelancers, social media managers, a friend's project), with a separate profile per client.
- **Organizations** that need approvals, fact-checking and consistent branding.

Arabic is first-class: dialects (MSA, Gulf, Egyptian, Levantine, Maghrebi), right-to-left layouts, correct word order in captions that mix Arabic and English, and an Arabic interface on the Studio Hub. English works the same way.

## Install in 5 minutes, from your phone

Everything below can be done on a phone. You need a Claude plan that includes plugins, with **Code execution** turned on.

1. **Open claude.ai in your phone's browser** (Safari or Chrome), signed in to your Claude account. Plugin management lives on the web and in the desktop app. After installing, you use Content Studio in the normal Claude phone app.
2. **Open Customize, then Plugins.** Tap the menu to open the sidebar, then Customize, then the Plugins tab. If you don't see it, switch your browser to its desktop-site view and reload.
3. **Add the marketplace.** In Personal plugins, tap **+**, then **Add marketplace**, and enter `yasserlhmd/studio-hub`.
4. **Install Content Studio** from the list. Turn on **Sync automatically** for this marketplace so every new version reaches you by itself.
5. **Check the two settings.** In Settings, then Capabilities: **Code execution and file creation** must be on. Artifacts should be on too, for the Studio Hub page.
6. **Open the Claude app and say: "set up my brand"** («جهز هويتي»). Before the questions, Claude checks what you already have and quietly installs the free pieces. It then asks three short rounds about you, your audience and your look, and creates your Studio Hub.

That's it. Say what you want to make, in one sentence. The full guide, with screenshots-in-words for each tap and fixes for common problems, is in [docs/installation.md](docs/installation.md).

## Other ways to install

| Way | Best for | Updates |
|---|---|---|
| Marketplace (above), on phone or computer | Everyone | Automatic with "Sync automatically" |
| Upload the `.plugin` file from the [latest release](https://github.com/yasserlhmd/studio-hub/releases): Customize, then Plugins, then upload | Trying one version, offline sharing | Manual: upload each new version |
| Organization sync (Team and Enterprise owners): Organization settings, then Plugins & skills, then Sync from GitHub | Rolling out to a whole team | Automatic for every member |
| Claude Code: `/plugin marketplace add yasserlhmd/studio-hub` then `/plugin install content-studio@content-studio` | Developers, heavy video work on a computer | `/plugin marketplace update` or background auto-update |

## What works where

| | Phone app | Phone browser | Desktop app | Claude Code |
|---|---|---|---|---|
| Install and update the plugin | | Yes | Yes | Yes |
| Chat, briefs, scripts, designs, videos, captions | Yes | Yes | Yes | Yes |
| Studio Hub page (approve, pick ideas, switch profile) | Yes | Yes | Yes | Opens in a browser |
| Voice: say what you want, dictate on the Studio Hub | Yes | Yes | Yes | |
| Posting reminders in your phone calendar | Yes | | | |
| Connect accounts (Composio, Hugging Face) | Sign-in links open in the browser | Yes | Yes | Yes |
| Use files and folders on your computer directly | | | Yes (Add folder) | Yes |
| Heavy local tools (long videos, offline models) | | | Optional | Optional |

**Fully mobile is supported:** install once from the phone browser, then do everything in the phone app. Send clips and photos straight from your camera roll; Claude edits them in its own workspace.

## Your first piece, step by step

1. **"Set up my brand."** Three short rounds of questions (about two minutes). Skip anything you like: every answer has a sensible default. You can add more profiles later: "add my business", "I'm doing content for a client".
2. **Say what you want:** "a carousel on 5 meal-prep mistakes for beginners". Claude asks at most two quick questions, then shows a brief card.
3. **Script:** Claude researches, checks every claim, and writes the script with three hook options in your dialect. Approve it in chat or on the Studio Hub, or change any line.
4. **Production:** slides in your colours and fonts, or a video from your clips. Video gets a colour grade, captions, and music only from free sources. Missing a picture? Claude finds a free one with its licence, or makes an AI image for free.
5. **Quality check:** sizes, caption limits, Arabic direction, contrast, alt text, facts and sources, licences, ad and AI labels.
6. **Approve:** one tap. With an account connected and your one-time yes, Claude posts at the best time. Without one, you get a post pack (files, captions, steps) and a reminder.
7. **Results:** after 24 hours and 7 days, Claude reads the numbers (or your screenshots), compares them with your usual results, drafts replies, and learns which hooks work for your audience.

From then on, your job is one sentence and two taps. When you're not sure what to post, say **"what should I post this week?"**.

## Everything it can do

**Plan**
- Briefs from one sentence; weekly plans; an idea backlog scored by trends, your pillars and your results.
- A trend radar for your niche and region, with a crisis mode that pauses light or sales posts when something serious happens.
- Watch up to five creators you admire and learn their patterns, never copy them.
- Recurring series with a fixed look and numbering.
- **Inspiration boards** (Pinterest-style): references from Pinterest links and screenshots, Are.na, Behance, Dribbble and LottieFiles, turned into a palette and layout patterns for your brand.

**Write**
- Fact-checked scripts with sources, three hook styles, captions per platform, alt text, and threads.
- Your voice and dialect; brand rules and words to avoid.

**Make**
- Carousels, stories, single posts, quote cards, covers, PDF guides, one-pagers and editable right-to-left decks.
- Videos from your own clips: shot list, teleprompter, a check on every clip, cuts, overlays, captions.
- **Cinema finish:** 11 colour grades (film, teal and orange, golden, moody, vintage, black and white and more), auto exposure, stabilizing, film grain, vignette, letterbox, 16 transitions, slow motion. Export the look as a `.cube` file for CapCut or LumaFusion.
- **Motion graphics:** animated icons (pop, draw, float and more) and Lottie animations rendered frame by frame.
- Shorts from long videos with a face-following crop; narration with a free voice; product photos with the background removed.
- **Free stock library:** photos, video, sound and icons from Openverse, Wikimedia Commons, NASA, two art museums and Iconify with no key; Pixabay, Pexels and Freesound with a free key. Licences and credits are recorded for you.
- **AI images and video**, free first, paid only if you allow it.

**Publish and learn**
- Approval with a post pack; automatic posting through a connector you choose; reminders in your phone calendar.
- Comment and DM reply drafts, with sensitive messages flagged.
- Results from your connected account or screenshots, charts on the Studio Hub, and hook memory.
- Collab and customer-video briefs with disclosure and consent; ads from a product page; ad drafts (you run the ads yourself).

## What is free, what has limits, what can cost money

| Part | Cost | Limits to know |
|---|---|---|
| The plugin and all its tools | Free (MIT) | Needs a Claude plan with plugins and code execution |
| Designs, videos, captions, grading, motion | Free | Long videos are faster on a computer |
| Free stock library | Free | Pexels has paused new API keys; Pixabay and Freesound keys are free |
| AI images and video | Free routes first | Daily free allowances; paid tools only with your setting or your yes, price shown first, monthly cap (default $5) |
| Automatic posting and results | Free plugin side | Uses a connector (for example Composio, free to start); TikTok posts from unaudited apps come out private; X charges per post through its API, so X stays on the post pack by default |
| Captions from speech, free voice | Free | Models download from huggingface.co, which you may need to allow in Claude's settings; the free Arabic voices are not Gulf dialect |
| Ads | Drafts only | You launch and pay the platform yourself |

## Profiles, autopilot and setup

- **Profiles:** personal, business, client project or organization, each with its own look, voice, accounts, ideas and results. Claude remembers which one you're working on and switches with one sentence: "switch to the bakery" («حوّل على …»). A client's content is never posted from your account.
- **Autopilot:** sensible defaults for everything, per profile. Posting, results, replies, extra formats, trend radar and AI media spend all have a setting, and you change them on the Studio Hub or in chat.
- **Setup:** Claude checks what your Claude already has, adds only what is missing, never installs a second tool for the same job, and walks you through the hard parts: a professional Instagram account, connecting a Facebook Page, Hugging Face Spaces, allowed domains. See [Tutorial 12](docs/tutorials/12-connect-your-accounts.md).

## How updates reach you

- Install from the marketplace and turn on **Sync automatically**: every new version arrives by itself. Without it, open Customize, then Plugins, and tap **Check for updates**.
- Each new version is published as a GitHub release with notes and the `.plugin` file, so file installers can see what changed.
- The first time you open your studio after an update, the Studio Hub page upgrades itself (your data stays) and shows a short "New in Content Studio" note once.
- For maintainers: every change to shipped files must raise the version, or the checks fail. See [docs/updates.md](docs/updates.md).

## Privacy and your data

- Your profiles, briefs, ideas and results live in your own private Studio Hub page in your Claude account. Nothing is sent to Content Studio's authors.
- Connected accounts are used only through the connector you chose, only for the profile they belong to, and only after your one-time yes for posting.
- Claude never asks for passwords or API keys in chat. Keys you create stay in your connector or your own computer.
- To remove everything: uninstall the plugin, then delete the Studio Hub page from your artifacts.

## The 26 skills

| Skill | What it does |
|---|---|
| setup | Checks what you have, adds only what's missing, guides the hard parts |
| onboarding | Creates a profile: type, language and dialect, tone, audience, channels, pillars, colours, fonts, approval |
| studio-hub | Your dashboard page: briefs, calendar, trends, ideas, boards, profiles, setup, results, English and Arabic |
| intake | Turns any request into a brief, with at most two quick questions and the right profile |
| trend-radar | Trends for your niche and region, judged for stage, fit and risk; crisis mode |
| creator-watch | Patterns from up to 5 accounts you admire |
| series | Recurring series with a fixed name, look and numbering |
| inspiration | Pinterest-style boards: references, palette, patterns, never copying |
| ideation | Ranked ideas, weekly plans and an idea backlog |
| source-analysis | For remixes: why a post works and what may legally be reused |
| scripting | Fact-checked scripts, hooks, captions, alt text and sources in your dialect |
| shotlist | Shot list, teleprompter and a check on every clip |
| production | Slides, stories, posts, videos, documents, cinema finish, motion graphics, free stock, cutouts |
| captions | Speech to word-timed captions in your brand style, plus SRT |
| clipper | Long video to ranked shorts with a face-following crop |
| voiceover | Free narration timed to your slides, with music ducking |
| ai-media | AI images and video, free first, paid only by choice |
| repurpose | One piece into more formats |
| qa | Specs, limits, Arabic direction, contrast, facts, licences, ad and AI labels |
| publish | Approval, post pack, reminders and automatic posting through your connector |
| community | Reply drafts for comments and DMs, with sensitive messages flagged |
| analytics | Results against your own baseline, charts, hook memory and tests |
| recycle | Refreshes evergreen winners |
| ads | Ad drafts with budget and stop-loss rules; never spends money |
| collab | Briefs for collabs, customer and staff videos, with disclosure and consent |
| product-ad | A product page into a feature-by-feature carousel or reel |

## Documentation

- [Installation and setup](docs/installation.md): phone, computer, team and developer paths, updates, removal and troubleshooting
- [Getting started](docs/getting-started.md) and [the Studio Hub page](docs/studio-hub.md)
- Tutorials:
  1. [First carousel](docs/tutorials/01-first-carousel.md)
  2. [Reel from your clips](docs/tutorials/02-reel-from-your-clips.md)
  3. [Captions](docs/tutorials/03-captions.md)
  4. [Podcast to shorts](docs/tutorials/04-podcast-to-shorts.md)
  5. [Narrated reel](docs/tutorials/05-narrated-reel.md)
  6. [Product photos](docs/tutorials/06-product-photos.md)
  7. [Trends, ideas and series](docs/tutorials/07-trends-ideas-series.md)
  8. [Results and recycling](docs/tutorials/08-results.md)
  9. [Collabs and product ads](docs/tutorials/09-collabs-and-product-ads.md)
  10. [Hooks that work for you](docs/tutorials/10-hook-tests.md)
  11. [AI images and video](docs/tutorials/11-ai-images-and-video.md)
  12. [Connect your accounts](docs/tutorials/12-connect-your-accounts.md)
  13. [Cinema finish and motion graphics](docs/tutorials/13-cinema-finish-and-motion.md)
  14. [Inspiration boards and free stock](docs/tutorials/14-inspiration-and-free-stock.md)
- [FAQ](docs/faq.md), [Troubleshooting](docs/troubleshooting.md), [Free tools and licences](docs/tools-and-licenses.md), [How updates work](docs/updates.md)
- [دليل البداية بالعربي](docs/ar/README.md)
- For contributors: [Architecture](docs/architecture.md), [CONTRIBUTING.md](CONTRIBUTING.md)

## Contributing and licence

Contributions are welcome: see [CONTRIBUTING.md](CONTRIBUTING.md). Run `python3 install/validate_plugin.py` and `python3 -m pytest -q` before a pull request.

Content Studio is MIT licensed. The free tools it uses keep their own licences, listed in [docs/tools-and-licenses.md](docs/tools-and-licenses.md).
