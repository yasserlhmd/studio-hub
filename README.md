<p align="center">
  <img src="docs/images/hero.png" alt="Content Studio: one sentence in, posted content out. A chat, the Studio Hub and a finished carousel on three phones." width="100%">
</p>

<p align="center">
  <a href="https://github.com/yasserlhmd/studio-hub/releases"><img alt="Latest release" src="https://img.shields.io/github/v/release/yasserlhmd/studio-hub?color=D4651F&label=release&style=flat-square"></a>
  <img alt="MIT licence" src="https://img.shields.io/badge/licence-MIT-123A2C?style=flat-square">
  <img alt="Free and open source" src="https://img.shields.io/badge/cost-free-3E7A5C?style=flat-square">
  <img alt="Arabic first" src="https://img.shields.io/badge/%D8%B9%D8%B1%D8%A8%D9%8A-first-EDB44A?style=flat-square">
  <img alt="Phone first" src="https://img.shields.io/badge/phone-first-1E5A45?style=flat-square">
</p>

<p align="center"><b>A free, open-source content studio that lives inside Claude, built Arabic-first and phone-first.</b><br>
<a href="#install-in-5-minutes-from-your-phone">Install</a> · <a href="#see-it">See it</a> · <a href="#everything-it-can-do">Features</a> · <a href="docs/tutorials/01-first-carousel.md">Tutorials</a> · <a href="docs/ar/README.md">بالعربي</a></p>

You write one sentence, for example "a reel about our Ramadan offer" or «كاروسيل عن ٣ أخطاء في قراءة الملصق». Content Studio turns it into a finished, on-brand post: researched and fact-checked script, designed slides or an edited video with captions, a quality check, and your approval. Then it posts, or reminds you to post, reads the results after a day and a week, drafts replies to comments, and suggests what to make next.

It is a Claude plugin: 30 skills, a set of free tools, and a private dashboard page (the **Studio Hub**). It works from the Claude phone app; a computer is optional.

<p align="center"><img src="docs/images/how-it-works.png" alt="How it works: you say it, brief, script, make, check, approve, post, learn, in a loop" width="100%"></p>

> **Status: public beta** (the release badge above shows the current version). Covered by more than 180 automated tests. In real use since December 2026, from idea to posting on several platforms. Known weak spots from that use: TikTok posts wait as drafts, and Threads posting is unreliable. See [CHANGELOG.md](CHANGELOG.md) and the [release checklist](docs/release-checklist.md).

## Contents

1. [Who it is for](#who-it-is-for)
2. [Install in 5 minutes, from your phone](#install-in-5-minutes-from-your-phone)
3. [See it](#see-it)
4. [Other ways to install](#other-ways-to-install)
5. [What works where](#what-works-where)
6. [Your first piece, step by step](#your-first-piece-step-by-step)
7. [Everything it can do](#everything-it-can-do)
8. [What is free, what has limits, what can cost money](#what-is-free-what-has-limits-what-can-cost-money)
9. [Profiles, autopilot and setup](#profiles-autopilot-and-setup)
10. [How updates reach you](#how-updates-reach-you)
11. [Privacy and your data](#privacy-and-your-data)
12. [The 30 skills](#the-30-skills)
13. [Documentation](#documentation)
14. [Contributing and licence](#contributing-and-licence)

## Who it is for

- **Creators** who post several times a week and want a studio, not five apps.
- **Small businesses** (cafes, bakeries, shops, clinics, trainers) that need a steady stream of good posts without an agency.
- **People who make content for others** (freelancers, social media managers, a friend's project), with a separate profile per client.
- **Organizations** that need approvals, fact-checking and consistent branding.

Arabic is first-class: dialects (MSA, Gulf, Egyptian, Levantine, Maghrebi), right-to-left layouts, correct word order in captions that mix Arabic and English, and an Arabic interface on the Studio Hub. English works the same way.

## Install in 5 minutes, from your phone

<p align="center"><img src="docs/images/install-phone.png" alt="Six phone screens showing the install steps" width="100%"></p>

Everything below can be done on a phone. You need a Claude plan that includes plugins, with **Code execution** turned on.

1. **Open claude.ai in your phone's browser** (Safari or Chrome), signed in to your Claude account. Plugin management lives on the web and in the desktop app. After installing, you use Content Studio in the normal Claude phone app.
2. **Open Customize, then Plugins.** Tap the menu to open the sidebar, then Customize, then the Plugins tab. If you don't see it, switch your browser to its desktop-site view and reload.
3. **Add the marketplace.** In Personal plugins, tap **+**, then **Add marketplace**, and enter `yasserlhmd/studio-hub`.
4. **Install Content Studio** from the list. Turn on **Sync automatically** for this marketplace. If new versions don't arrive, see [How updates reach you](#how-updates-reach-you).
5. **Check the two settings.** In Settings, then Capabilities: **Code execution and file creation** must be on. Artifacts should be on too, for the Studio Hub page.
6. **Open the Claude app and say: "set up my brand"** («جهز هويتي»). Before the questions, Claude checks what you already have and quietly installs the free pieces. It then asks three short rounds about you, your audience and your look, and creates your Studio Hub.

That's it. Say what you want to make, in one sentence. The full guide, with screenshots-in-words for each tap and fixes for common problems, is in [docs/installation.md](docs/installation.md).

## See it

### Before and after: one phone video, a few plain requests

<p align="center"><a href="docs/demo/before-after.mp4"><img src="docs/images/before-after.gif" alt="Side by side: on the left a selfie video of an HSE trainer as filmed on a phone; on the right the same take as a vertical reel with word-by-word captions, his name and title, and cards that explain hazard and risk" width="70%"></a><br><sub><a href="docs/demo/before-after.mp4">Watch the full 33 seconds with sound</a></sub></p>

On the left, a trainer's selfie video, straight from his phone. On the right, the same take after Content Studio. No editing app and no timeline, just short requests in a chat, like:

1. "Make this a vertical reel with word-by-word captions."
2. "Put his name and title on screen at the start."
3. "Add a card for each term as he explains it: hazard, risk, and risk = likelihood x severity."

Content Studio does the rest: it writes down every word and times it, checks the captions against what was said, designs the cards in your colours, keeps the sound clear and renders the reel. It shows you each step to approve before anything is posted.

### More real output

<p align="center"><img src="docs/images/showcase.jpg" alt="Real output: English and Arabic carousels, captioned vertical videos and colour looks" width="100%"></p>

<table>
<tr>
<td width="50%"><img src="docs/images/hub-desktop.png" alt="The Studio Hub on a computer: profile picker, counts, tabs and the request box"></td>
<td width="50%"><img src="docs/images/hub-desktop-dark.png" alt="The Studio Hub in dark mode"></td>
</tr>
<tr>
<td align="center"><b>Studio Hub</b>: your private dashboard, light</td>
<td align="center">and dark, in English and Arabic</td>
</tr>
</table>

<p align="center">
  <img src="docs/images/hub-phone-briefs.png" alt="Briefs on a phone" width="19%">
  <img src="docs/images/hub-phone-calendar.png" alt="Calendar on a phone" width="19%">
  <img src="docs/images/hub-phone-boards.png" alt="Inspiration boards on a phone" width="19%">
  <img src="docs/images/hub-phone-setup.png" alt="Setup checklist on a phone" width="19%">
  <img src="docs/images/hub-phone-ar.png" alt="The Studio Hub in Arabic on a phone" width="19%">
</p>

<p align="center">
  <img src="docs/images/captions-demo.gif" alt="Word-by-word karaoke captions on a vertical video" width="24%">
  <img src="docs/images/motion-icon.gif" alt="An animated icon drawing itself with a label" width="30%">
  <img src="docs/images/motion-pop.gif" alt="An animated icon popping in on Studio Green" width="30%">
</p>

Every picture above was made by Content Studio's own free tools from sample photos (coffee: CC0; rocket: NASA, public domain). Rebuild them with `python3 assets/src/demo.py && python3 assets/src/visuals.py`.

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
- A trend radar for your niche, your own results, your competitors and upcoming moments; serious news shows up only as a respectful idea when it fits. You can pause light or sales posts yourself with crisis mode.
- Watch up to five creators you admire and learn their patterns, never copy them.
- Recurring series with a fixed look and numbering.
- **Inspiration boards** (Pinterest-style): references from Pinterest links and screenshots, Are.na, Behance, Dribbble and LottieFiles, turned into a palette and layout patterns for your brand.

**Write**
- Fact-checked scripts with sources, three hook styles, captions per platform, alt text, and threads.
- Captions spelled exactly like your script when you read one, with your speech timing.
- Your voice and dialect; brand rules and words to avoid.

**Make**
- Carousels, stories, single posts, quote cards, covers, PDF guides, one-pagers and editable right-to-left decks.
- Videos from your own clips: shot list, teleprompter, a check on every clip, cuts, overlays, captions.
- **Cinema finish:** 11 colour grades (film, teal and orange, golden, moody, vintage, black and white and more), auto exposure, stabilizing, film grain, vignette, letterbox, 16 transitions, slow motion. Export the look as a `.cube` file for CapCut or LumaFusion.
- **Motion graphics:** animated icons (pop, draw, float and more) and Lottie animations rendered frame by frame.
- **Animated videos you can fix first:** play the video on your phone before it is made, change words, order and length, and try six styles on your own text: big words, tiles, cut paper, documentary, 3D glass and hand drawn.
- **The two-box post:** one real food photo, and a cartoon person in the post below. The sauce drips down to them, or they climb up and take a bite. Free, with music and a voice.
- Shorts from long videos with a face-following crop; narration with a free voice; product photos with the background removed.
- **Voice lab:** read the script once on the teleprompter and your reading sets the pronunciation, even in dialect. Keep your voice (cleaned), switch to another voice with the same pronunciation, or let your cloned voice read new scripts.
- **Character lab:** you, someone who agreed in writing, or an original character in new images, lip-synced talking videos and short clips. Consent first, AI label always.
- **Free stock library:** photos, video, sound and icons from Openverse, Wikimedia Commons, NASA, two art museums and Iconify with no key; Pixabay, Pexels and Freesound with a free key. Licences and credits are recorded for you.
- **AI images and video**, free first, paid only if you allow it.

**Publish and learn**
- Approval with a post pack; automatic posting through a connector you choose; reminders in your phone calendar.
- Comment and DM reply drafts, with sensitive messages flagged.
- Results from your connected account or screenshots, charts on the Studio Hub, and hook memory.
- Collab and customer-video briefs with disclosure and consent; ads from a product page; ad campaigns on Meta, TikTok, Google, Snapchat and LinkedIn drafted as paused, launched only when you approve the amount, with results in one place.

## What is free, what has limits, what can cost money

| Part | Cost | Limits to know |
|---|---|---|
| The plugin and all its tools | Free (MIT) | Needs a Claude plan with plugins and code execution |
| Designs, videos, captions, grading, motion | Free | Long videos are faster on a computer |
| Free stock library | Free | Pexels has paused new API keys; Pixabay and Freesound keys are free |
| AI images and video | Free routes first | Daily free allowances; paid tools only with your setting or your yes, price shown first, monthly cap (default $5) |
| Automatic posting and results | Free plugin side | Uses a connector (for example Composio, free to start); TikTok gets the video as a draft in your TikTok inbox, ready to post publicly in one tap; X charges per post through its API, so X stays on the post pack by default. Buffer's own free plan (3 channels, 10 queued posts each) can post to TikTok and X through its Claude connector; not yet tested with Content Studio |
| Captions from speech, free voice | Free | Models download from huggingface.co, which you may need to allow in Claude's settings; the free Arabic voices are not Gulf dialect. A free Groq key gives large-model Arabic captions |
| Voice clone, voice change, talking character | Free | Hugging Face gives 2 GPU minutes a day without an account, 5 with a free one (PRO not needed). A free Kaggle account gives about 30 GPU hours a week. See [Free limits](docs/limits.md) |
| Ads | Drafts only | You launch and pay the platform yourself |
| Paid boosts | Optional | One paid option per process (ElevenLabs, HeyGen, fal, Epidemic Sound, Buffer and more), suggested only when it pays off, price shown first, monthly cap. On a phone with no computer they add abilities the free routes need a computer for, and some reach more platforms (X, public TikTok posts, Pinterest, an English version). See [Paid boosts](docs/paid-options.md) |

## Profiles, autopilot and setup

- **Profiles:** personal, business, client project or organization, each with its own look, voice, accounts, ideas and results. Claude remembers which one you're working on and switches with one sentence: "switch to the bakery" («حوّل على …»). A client's content is never posted from your account.
- **Autopilot:** sensible defaults for everything, per profile. Posting, results, replies, extra formats, trend radar and AI media spend all have a setting, and you change them on the Studio Hub or in chat.
- **Setup:** Claude checks what your Claude already has, adds only what is missing, never installs a second tool for the same job, and walks you through the hard parts: a professional Instagram account, connecting a Facebook Page, Hugging Face Spaces, allowed domains. See [Tutorial 12](docs/tutorials/12-connect-your-accounts.md).

## How updates reach you

- Install from the marketplace and turn on **Sync automatically**, so Claude can bring you each new version. Known problem: on some personal accounts Claude does not run this sync by itself. If your version stays old, open the marketplace menu and tap **Check for updates**; if it is still old, remove the marketplace, add `yasserlhmd/studio-hub` again and install. Your Studio Hub data is kept, because it lives in your own page, not in the plugin.
- Each new version is published as a GitHub release with notes and the `.plugin` file, so file installers can see what changed.
- The first time you open your studio after an update, the Studio Hub page upgrades itself (your data stays) and shows a short "New in Content Studio" note once.
- For maintainers: every change to shipped files must raise the version, or the checks fail. See [docs/updates.md](docs/updates.md).

## Privacy and your data

- Your profiles, briefs, ideas and results live in your own private Studio Hub page in your Claude account. Nothing is sent to Content Studio's authors.
- Connected accounts are used only through the connector you chose, only for the profile they belong to, and only after your one-time yes for posting.
- Claude never asks for passwords or API keys in chat. Keys you create stay in your connector or your own computer.
- To remove everything: uninstall the plugin, then delete the Studio Hub page from your artifacts.

## The 30 skills

| Skill | What it does |
|---|---|
| setup | Checks what you have, adds only what's missing, guides the hard parts |
| onboarding | Creates a profile: type, language and dialect, tone, audience, channels, pillars, colours, fonts, approval |
| studio-hub | Your dashboard page: briefs, calendar, trends, ideas, boards, profiles, setup, results, English and Arabic |
| intake | Turns any request into a brief, with at most two quick questions and the right profile |
| trend-radar | Trends for your niche and region, judged for stage, fit and risk; news only as idea sparks |
| creator-watch | Patterns from up to 5 accounts you admire |
| series | Recurring series with a fixed name, look and numbering |
| inspiration | Pinterest-style boards: references, palette, patterns, never copying |
| ideation | Ranked ideas, weekly plans and an idea backlog |
| source-analysis | For remixes: why a post works and what may legally be reused |
| scripting | Fact-checked scripts, hooks, captions, alt text and sources in your dialect |
| director | One owner for picture and sound: plans every video, reviews it before you see it, and remembers your corrections |
| shotlist | Shot list, teleprompter and a check on every clip |
| production | Slides, stories, posts, videos, documents, cinema finish, motion graphics, free stock, cutouts |
| captions | Speech to word-timed captions in your brand style, plus SRT |
| clipper | Long video to ranked shorts with a face-following crop |
| voiceover | Free narration timed to your slides, with music ducking |
| voice-lab | Read once on the teleprompter: keep your voice, switch to another voice with your pronunciation, or clone it for new scripts |
| character-lab | You, someone who agreed, or an original character in new images, talking videos and clips, with consent |
| ai-media | AI images and video, free first, paid only by choice |
| repurpose | One piece into more formats |
| qa | Specs, limits, Arabic direction, contrast, facts, licences, ad and AI labels |
| publish | Approval, post pack, reminders and automatic posting through your connector |
| community | One inbox for comments, DMs and mentions, replies in your own style; you approve, Claude sends |
| growth-team | A small company for your growth: Accounts Manager, Social Media Expert and Ad Buyer under a Studio Director, with memos and a weekly growth brief |
| analytics | Results against your own baseline, charts, hook memory and tests |
| recycle | Refreshes evergreen winners |
| ads | Ads on Meta, TikTok, Google, Snapchat and LinkedIn: plans, paused drafts, launch only on your approval of the amount, one results view, stop-loss |
| collab | Briefs for collabs, customer and staff videos, with disclosure and consent |
| product-ad | A product page into a feature-by-feature carousel or reel |

## Documentation

- [Installation and setup](docs/installation.md): phone, computer, team and developer paths, updates, removal and troubleshooting
- [Getting started](docs/getting-started.md) and [the Studio Hub page](docs/studio-hub.md)
- Tutorials, each with a picture of what you get:

<table>
<tr><td width="33%" valign="top"><a href="docs/tutorials/01-first-carousel.md"><img src="docs/images/tut-01.jpg" alt="First carousel"></a><br><b>1. <a href="docs/tutorials/01-first-carousel.md">First carousel</a></b></td><td width="33%" valign="top"><a href="docs/tutorials/02-reel-from-your-clips.md"><img src="docs/images/tut-02.jpg" alt="Reel from your clips"></a><br><b>2. <a href="docs/tutorials/02-reel-from-your-clips.md">Reel from your clips</a></b></td><td width="33%" valign="top"><a href="docs/tutorials/03-captions.md"><img src="docs/images/tut-03.jpg" alt="Captions"></a><br><b>3. <a href="docs/tutorials/03-captions.md">Captions</a></b></td></tr>
<tr><td width="33%" valign="top"><a href="docs/tutorials/04-podcast-to-shorts.md"><img src="docs/images/tut-04.jpg" alt="Podcast to shorts"></a><br><b>4. <a href="docs/tutorials/04-podcast-to-shorts.md">Podcast to shorts</a></b></td><td width="33%" valign="top"><a href="docs/tutorials/05-narrated-reel.md"><img src="docs/images/tut-05.jpg" alt="Narrated reel"></a><br><b>5. <a href="docs/tutorials/05-narrated-reel.md">Narrated reel</a></b></td><td width="33%" valign="top"><a href="docs/tutorials/06-product-photos.md"><img src="docs/images/tut-06.jpg" alt="Product photos"></a><br><b>6. <a href="docs/tutorials/06-product-photos.md">Product photos</a></b></td></tr>
<tr><td width="33%" valign="top"><a href="docs/tutorials/07-trends-ideas-series.md"><img src="docs/images/tut-07.jpg" alt="Trends, ideas and series"></a><br><b>7. <a href="docs/tutorials/07-trends-ideas-series.md">Trends, ideas and series</a></b></td><td width="33%" valign="top"><a href="docs/tutorials/08-results.md"><img src="docs/images/tut-08.jpg" alt="Results and recycling"></a><br><b>8. <a href="docs/tutorials/08-results.md">Results and recycling</a></b></td><td width="33%" valign="top"><a href="docs/tutorials/09-collabs-and-product-ads.md"><img src="docs/images/tut-09.jpg" alt="Collabs and product ads"></a><br><b>9. <a href="docs/tutorials/09-collabs-and-product-ads.md">Collabs and product ads</a></b></td></tr>
<tr><td width="33%" valign="top"><a href="docs/tutorials/10-hook-tests.md"><img src="docs/images/tut-10.jpg" alt="Hooks that work for you"></a><br><b>10. <a href="docs/tutorials/10-hook-tests.md">Hooks that work for you</a></b></td><td width="33%" valign="top"><a href="docs/tutorials/11-ai-images-and-video.md"><img src="docs/images/tut-11.jpg" alt="AI images and video"></a><br><b>11. <a href="docs/tutorials/11-ai-images-and-video.md">AI images and video</a></b></td><td width="33%" valign="top"><a href="docs/tutorials/12-connect-your-accounts.md"><img src="docs/images/tut-12.jpg" alt="Connect your accounts"></a><br><b>12. <a href="docs/tutorials/12-connect-your-accounts.md">Connect your accounts</a></b></td></tr>
<tr><td width="33%" valign="top"><a href="docs/tutorials/13-cinema-finish-and-motion.md"><img src="docs/images/tut-13.jpg" alt="Cinema finish and motion graphics"></a><br><b>13. <a href="docs/tutorials/13-cinema-finish-and-motion.md">Cinema finish and motion graphics</a></b></td><td width="33%" valign="top"><a href="docs/tutorials/14-inspiration-and-free-stock.md"><img src="docs/images/tut-14.jpg" alt="Inspiration boards and free stock"></a><br><b>14. <a href="docs/tutorials/14-inspiration-and-free-stock.md">Inspiration boards and free stock</a></b></td><td width="33%" valign="top"><a href="docs/tutorials/15-voice-lab.md"><img src="docs/images/tut-15.jpg" alt="Voice lab: your dialect, your voice"></a><br><b>15. <a href="docs/tutorials/15-voice-lab.md">Voice lab: your dialect, your voice</a></b></td></tr>
<tr><td width="33%" valign="top"><a href="docs/tutorials/16-character-lab.md"><img src="docs/images/tut-16.jpg" alt="Character lab: you or your character"></a><br><b>16. <a href="docs/tutorials/16-character-lab.md">Character lab: you or your character</a></b></td></tr>
<tr><td width="33%" valign="top"><a href="docs/tutorials/17-approvals-and-team-calendar.md"><img src="docs/images/tut-17.jpg" alt="Approvals and a team calendar"></a><br><b>17. <a href="docs/tutorials/17-approvals-and-team-calendar.md">Approvals and a team calendar</a></b></td><td width="33%" valign="top"><a href="docs/tutorials/18-one-inbox.md"><img src="docs/images/tut-18.jpg" alt="One inbox for comments, messages and mentions"></a><br><b>18. <a href="docs/tutorials/18-one-inbox.md">One inbox for comments and messages</a></b></td><td width="33%" valign="top"><a href="docs/tutorials/19-growth-team.md"><img src="docs/images/tut-19.jpg" alt="Your growth team"></a><br><b>19. <a href="docs/tutorials/19-growth-team.md">Your growth team</a></b></td><td width="33%" valign="top"><a href="docs/tutorials/20-occasions.md"><img src="docs/images/tut-20.jpg" alt="Upcoming occasions"></a><br><b>20. <a href="docs/tutorials/20-occasions.md">Upcoming occasions</a></b></td></tr>
<tr><td width="33%" valign="top"><a href="docs/tutorials/21-competitors.md"><img src="docs/images/tut-21.jpg" alt="Track your competitors"></a><br><b>21. <a href="docs/tutorials/21-competitors.md">Track your competitors</a></b></td><td width="33%" valign="top"><a href="docs/tutorials/22-claude-features.md"><img src="docs/images/tut-22.jpg" alt="More from Claude's own features"></a><br><b>22. <a href="docs/tutorials/22-claude-features.md">More from Claude's own features</a></b></td><td width="33%" valign="top"><a href="docs/tutorials/23-animated-video-from-code.md"><img src="docs/images/tut-23.jpg" alt="Animated videos made from code"></a><br><b>23. <a href="docs/tutorials/23-animated-video-from-code.md">Animated videos made from code</a></b></td></tr>
<tr><td width="33%" valign="top"><a href="docs/tutorials/24-talking-characters.md"><img src="docs/images/tut-24.jpg" alt="Talking characters and podcasts"></a><br><b>24. <a href="docs/tutorials/24-talking-characters.md">Talking characters and podcasts</a></b></td></tr>
</table>

- [FAQ](docs/faq.md), [Troubleshooting](docs/troubleshooting.md), [Free tools and licences](docs/tools-and-licenses.md), [Free limits and the way around them](docs/limits.md), [Paid boosts (optional)](docs/paid-options.md), [How updates work](docs/updates.md)
- [دليل البداية بالعربي](docs/ar/README.md)
- [Brand guide](docs/brand.md): logo, colours, type and how to use them
- For contributors: [Architecture](docs/architecture.md), [CONTRIBUTING.md](CONTRIBUTING.md)

## Contributing and licence

Contributions are welcome: see [CONTRIBUTING.md](CONTRIBUTING.md). Run `python3 install/validate_plugin.py` and `python3 -m pytest -q` before a pull request.

Content Studio is MIT licensed. The free tools it uses keep their own licences, listed in [docs/tools-and-licenses.md](docs/tools-and-licenses.md).
