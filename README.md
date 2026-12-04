# Content Studio

**A free, open-source content studio for Claude, built Arabic-first.** Start with one sentence ("a reel about our Ramadan offer"). Content Studio takes it all the way to a ready-to-post piece, reminds you to post, reads your results, and suggests what to make next.

- **Free:** MIT licensed, and every tool inside is free and open. No subscriptions, no API keys.
- **Arabic first:** dialect-aware writing, correct right-to-left text in images, videos, captions and decks, and an Arabic interface for the studio page.
- **Covers the whole loop:** brief, trends, ideas, fact-checked script, filming, design, video, captions, quality check, approval, posting reminder, replies, results, recycling.
- **Autopilot:** every step has a sensible default. With your accounts connected, Content Studio posts at the approved time, reads the results, collects comments and drafts replies by itself, after one yes from you.
- **You stay in control:** nothing posts without your approval and your one-time yes, and nothing ever spends money.

> Status: v0.14, pre-release. Built and tested piece by piece; the first full real loop is in progress. See [CHANGELOG.md](CHANGELOG.md).

## Get started in 3 steps

1. **Install the plugin in Claude.** Download `content-studio.plugin` from the latest release, open it in Claude and accept. See [docs/installation.md](docs/installation.md) (it also covers the optional tools for your own computer).
2. **Say "set up my brand".** There are three short rounds of questions, about two minutes. Claude then creates your private **Studio Hub** page.
3. **Say what you want to make,** in one sentence, in Arabic or English. Then follow "Your turn" on the Studio Hub, or just say **"continue"**.

Nothing installed yet? That's fine: Content Studio checks what your Claude already has, installs the free pieces itself and guides you through the rest. See [Tutorial 12](docs/tutorials/12-connect-your-accounts.md).

New to it? Start with [Tutorial 1: your first carousel](docs/tutorials/01-first-carousel.md).

## What you can make

| You want | Content Studio gives you |
|---|---|
| Instagram or LinkedIn carousel | Branded slides with your colours and fonts, captions per channel, alt text, sources |
| Reel or TikTok from your own clips | Shot list, teleprompter, a check on each clip you film, an edited vertical video with text overlays and captions |
| Shorts from a podcast or talk | Ranked 9:16 clips with face-following crop, captions and covers |
| Faceless or animated explainer | Slides or frames timed to a narration, with music under the voice |
| Product or dish post | Background removed, product placed on your brand colour with a soft shadow |
| PDF guide, report or deck | Print-ready PDF and an editable right-to-left PowerPoint |
| Stories, threads, square and landscape versions | Repurposed from the same piece |
| Replies to comments and DMs | Drafts in your voice, with sensitive messages flagged |
| Ad drafts | Variants, audience, budget split and stop-loss rules (you launch and control the spend) |
| A collab or customer video | A one-page partner brief, a ready message, consent text and a checklist |
| Several identities | Separate profiles for your personal account, your business and client projects, each with its own look, voice, accounts and results; switch with one sentence |
| An ad from a product page | Features in the page's order, the real price, the product's media where rights allow |
| A photo you don't have | Openly licensed photos and sounds with the credit line ready |
| A picture or scene nobody can photograph | Free AI images and short AI clips, labelled as AI, with paid options only if you choose |

## How it works

You are the main stakeholder. Claude and the free tools do the work. The Studio Hub page shows every piece, whose turn it is, and what comes next.

```
Intention -> Brief -> Ideas / Remix plan -> Fact-checked script -> (Film) -> Design / Video
  -> Captions / Voiceover -> Extra formats -> Quality check -> Your approval -> Reminder
  -> You post -> 24 h and 7 d results -> Lessons -> Next ideas
```

The full process map (BPMN) and how the pieces fit are in [docs/architecture.md](docs/architecture.md).

## The skills (25)

| Skill | What it does |
|---|---|
| setup | Checks what you already have, adds only what's missing (no duplicates), and walks you through the hard parts like a professional Instagram account or connector sign-in |
| onboarding | Brand profile: language, dialect, tone, audience, channels, pillars, colours, fonts, approval, weekly goal |
| studio-hub | Your Studio Hub page: briefs, calendar, trends, ideas, series, brands, results charts, English and Arabic interface |
| intake | Turns any request into a brief with at most two quick questions |
| trend-radar | What is trending in your niche and region, judged for stage, fit and risk; turns crisis mode on when needed |
| creator-watch | Learns what works for up to 5 accounts you admire, and turns it into your own ideas |
| series | Recurring series with a fixed name, look, structure and numbering |
| ideation | Ranked ideas from trends, moments, pillar gaps and your results; weekly plans; an idea backlog |
| source-analysis | For remixes: why a post works, what may legally be reused, and an adaptation plan |
| scripting | Fact-checks every claim, then writes the script, captions, alt text and sources in your dialect |
| shotlist | Phone-friendly shot list, teleprompter and checklist; checks every clip you send |
| production | Carousels, stories, posts, videos from your clips, photo cutouts, PDF guides and decks |
| captions | Speech to word-timed captions in your brand look (Arabic, English or mixed), plus SRT |
| clipper | Long video to ranked short clips |
| voiceover | Free offline narration timed to your slides |
| repurpose | One piece into more formats |
| qa | Specs, caption limits, Arabic direction, contrast, alt text, claims, sources, brand rules, licences, visual review |
| publish | Approval, post pack with copy buttons, reminder, "mark as posted", crisis-mode hold |
| community | Reply drafts for comments and DMs, answer bank, sensitive flags |
| analytics | Reads your insight screenshots, compares each post with your own past posts, and learns which hook styles win for you |
| recycle | Refreshes evergreen winners; optional weekly digest |
| ads | Ad drafts with budget and stop-loss rules; never spends money |
| collab | Briefs for creator collabs, customer and staff videos and guests, with disclosure, consent, rights and a tracking checklist |
| product-ad | A product page into a feature-by-feature carousel or reel, with rights checks and the maker's claims labelled |
| ai-media | AI images and short AI video, free first (Hugging Face, Cloudflare free tier, Pollinations), unlimited free motion from stills, paid tools only with your OK |

## Free tools inside

Chromium via Playwright, Fontsource and Google Fonts (SIL OFL), Pillow, FFmpeg, faster-whisper, Piper, rembg, OpenCV, auto-editor, python-pptx, pypdf and gradio_client. Free AI image and video models (FLUX.1 schnell, Qwen-Image, Wan 2.2, all Apache-2.0) run on free shared services, so no GPU is needed. They run in Claude's workspace or on your own computer, and the speech, voice and cutout models download once. Full list with licences: [docs/tools-and-licenses.md](docs/tools-and-licenses.md).

## What is not free, and how the plugin handles it

- **Auto-posting:** works through a connector you already use in Claude (for example Composio with Instagram, Facebook, LinkedIn, YouTube), after a one-time yes. No connector: a post pack and a reminder, and you tap post. No server to run.
- **Paid ads:** drafted for you; the spend and the launch are yours.
- **AI images and video:** free routes first, each with a daily allowance. When they run out, Content Studio either waits for tomorrow, uses unlimited free motion from a still, or (only if you allow it) a paid tool with the price shown first and a monthly cap. See [Tutorial 11](docs/tutorials/11-ai-images-and-video.md).

## Documentation

- [Installation and setup](docs/installation.md)
- [Getting started](docs/getting-started.md)
- [The Studio Hub page](docs/studio-hub.md)
- Tutorials:
  1. [First carousel](docs/tutorials/01-first-carousel.md)
  2. [Reel from your clips](docs/tutorials/02-reel-from-your-clips.md)
  3. [Captions](docs/tutorials/03-captions.md)
  4. [Podcast to shorts](docs/tutorials/04-podcast-to-shorts.md)
  5. [Narrated reel](docs/tutorials/05-narrated-reel.md)
  6. [Product photos](docs/tutorials/06-product-photos.md)
  7. [Trends, ideas and series](docs/tutorials/07-trends-ideas-series.md)
  8. [Results and recycling](docs/tutorials/08-results.md)
  9. [Collabs, customer videos and product ads](docs/tutorials/09-collabs-and-product-ads.md)
  10. [Learn which hooks work for you](docs/tutorials/10-hook-tests.md)
  11. [AI images and video, free first](docs/tutorials/11-ai-images-and-video.md)
  12. [Connect your accounts (the hard parts, step by step)](docs/tutorials/12-connect-your-accounts.md)
- [FAQ](docs/faq.md) and [Troubleshooting](docs/troubleshooting.md)
- [دليل البداية بالعربي](docs/ar/README.md)
- For contributors: [Architecture](docs/architecture.md) and [CONTRIBUTING.md](CONTRIBUTING.md)

## Privacy

Your brands, briefs and results are stored in your own private Studio Hub page inside your Claude account. Nothing is sent to third-party services. Watching other creators uses public pages and screenshots you choose to share.

## License

MIT. See [LICENSE](LICENSE). The third-party tools and models keep their own licences, listed in [docs/tools-and-licenses.md](docs/tools-and-licenses.md).
