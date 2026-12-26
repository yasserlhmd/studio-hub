# Changelog

## 0.63.0: one food photo becomes a post people stop for

- The two-box post: your real food photo in the top post, a cartoon person in the post below, and something crosses between them. The sauce drips out of the photo into their mouth, or they climb up and take a bite.
- Send one photo and say "make a two-box post". Claude cuts the food out, picks the idea that suits the dish and shows you eight moments on one picture before the video is made.
- The person is drawn for you: hair, hijab, beard, skin, clothes and apron, in your brand colours. No drawing service and no credits.
- Music, sounds and a voice are always in, in Arabic or English, or in your own voice. The build-up is slow and the best moment lands just before the reaction is spoken.
- It looks like an ordinary post on purpose: no price, no offer, no logo at the end.

## 0.62.0: see it, fix it, then make the video

- Animated videos now open on a page you can play on your phone before anything is made. Change a word, make a part longer, move it, remove it, or write what you want in your own words. Only then is the video made, once.
- Six styles, shown on your own words so you never need their names: big words, tiles, cut paper, documentary, 3D glass and hand drawn. All free, in your colours, in Arabic and English.
- Two new kinds of scene: tiles, and a line that travels between places on a map.
- "Ask me" or "do it all for me": tell Claude how you like to work, for everything or just for covers, voices or styles. If you don't say, it learns from what you pick. Choices are shown, not named, with one suggestion that fits the post. Posting and spending always wait for you.

## 0.61.0: narrate in your own voice, from one short reading

- Read a short text once, about half a minute, and a copy of your voice reads every new script in your accent. Free, and shops may use it. Claude asks first whether the voice is yours and whether you agree.
- Your recording stays private. It is no longer sent to free online services by default; that happens only if you say yes.
- One wrong word no longer means a whole new narration: Claude remakes only that line and remembers the word.
- The copied voice says چ and گ, no longer gets stuck on a line, and comes with line timings, so captions and slides follow it like any other voice.
- Prefer not to record? The four ready voices are still there.

## 0.60.0: one record for every post

- A post now has one record from idea to results. The board, the files and the brief used to be three lists that could disagree; now the files and the board follow the brief.
- The board shows all your posts, carousels included, and marks each platform: live, waiting for you, or did not go out. A TikTok draft you still have to publish stays under your next steps until it is really out.
- Approving dates on the board sets them on the posts right away.
- Older videos join by themselves, with their dates and numbers. Nothing is deleted.

## 0.59.0: better voices, and voices without the noise

- Four new free narrators, two men and two women, for Arabic and English. They read Gulf words much more clearly than the old voice, shops may use them, and they load in a phone chat because nothing comes from Hugging Face. The Arabic accent is neutral.
- Arabic is now written for the voice before it is read: Claude adds every short vowel in your dialect and spells out numbers, while your captions stay as you wrote them. In our listening test this halved the misread vowels, and چ گ ڤ پ are now said as themselves. A line without its vowels is stopped before it reaches the voice.
- One place to choose the voice: your own, a narrator (you hear four samples), another voice with your pronunciation, or your clone. Claude remembers it until you say "change the voice".
- Voice cleanup now removes background noise and music instead of softening them, no longer muffles the voice, leaves a clean recording alone, and says when the background was so loud that a word may be lost.
- Every synthetic voice carries its record, so the quality check asks for the AI label and keeps voices with unclear licences out of selling posts.
- A release now waits for every test to pass.

## 0.57.1: posted means seen live, and honest help pages

- After posting, Claude now reads each post back: it must be public, finished processing and carry its caption. A YouTube upload that never finished, or a TikTok draft nobody published, is no longer counted as posted; you hear which channel needs you.
- The help pages say what to do when a new version does not reach you (check for updates, then remove and add the marketplace again).
- Buffer is listed with its free plan (3 channels, 10 queued posts each), which can post to TikTok, X and Pinterest. Not tested with Content Studio yet.
- Crisis mode is described as it works: only you switch it on or off.
- Old rules that contradicted the current steps are gone (stock photos, screenshots only, never posting for you).

## 0.57.0: the board follows the library

- The Studio Hub board now reads the video library: every stage change in any chat updates it.
- New on the board: Today and tomorrow (what posts, when, on which platform, and a check once it is out), a reserve counter (videos approved or scheduled but not yet out, against a target of 10), the four stages with each video's platforms and its numbers, and a date plan for videos without a date with one tap to approve.
- `library.py time`, `results` and `export`: per-platform times, per-platform numbers and the hub records. Say "sync the library" once to fill the board.

## 0.56.0: built to be watched, sent and saved

- Research pass across platform ranking signals (Instagram, TikTok), hook data, emotion and virality (Berger and Milkman), curiosity (Loewenstein), the peak-end rule, editing and attention (Smith, Cutting), music and emotion, sound on TikTok, faces and gaze, carousels and habit design. The summary lives in `director/references/viral-science.md`.
- New `director/scripts/viral.py` scorecard on the script's beat map. It checks:
  - the hook: opener, length, "you" or something concrete, speech and a face in the first 3 seconds;
  - re-hooks every 8 seconds, a high-arousal target feeling, at least one emotional turn, and the peak in the last third;
  - a looping end, a named share reason (who would send it and why), a reason to save, the carousel slide count and slide 1, a specific comment question, and captions or a sound plan by platform.
- The Director's treatment now carries the target feeling with a music, motion, colour and sound palette, the six-step arc, a varied rhythm and the cover gaze rule. Its review warns on an even cutting beat and fails a weak scorecard.
- Scripting writes the beat map and passes the scorecard before showing a script. Series build an honest habit loop: fixed slot, a varied surprise, and the audience shaping the next episode. Publishing plans the first hour (pinned specific question, quick replies for approval) and suggests trial reels for risky experiments.

## 0.55.0: the Director studies references and learns taste

- Before planning, the Director gathers 3 to 5 comparable videos (the user's best posts, competitors, inspiration boards, top posts of the format) and works out the conventions: the usual length, pace, hook, look, music and structure (`director.py treatment --refs`).
- Expected first: the plan follows the conventions unless the brief asks otherwise. Any big departure (look, structure, hook) becomes one "keep the usual or try it?" tap question before production. The review fails a video with a departure nobody agreed to, and warns when length or pace is far from comparable videos.
- Taste learning: each answer is saved as a taste lesson, and the Director learns the user's appetite (expected by default, balanced, or bold). An expected user gets no experiments, and a bold user is asked less.

## 0.54.0: natural writing, last30days and diagrams

- New `qa/scripts/natural.py`: a natural-writing check in Arabic and English. It flags stock phrases, empty openers and closers, essay connectors, the "not just X, it's Y" frame, hype words and emoji-bullet lists, plus formal Arabic in a dialect profile (Gulf, Levant, Egypt). Scripting runs it before showing a script, and QA adds TXT-4 for every caption and script. The approach is adapted from the open-source Humanizer skill (MIT) and widened for Arabic.
- last30days (optional, MIT): when the skill is installed, the trend radar and the competitor watch use it first for engagement-ranked results from the last 30 days across Reddit, YouTube, X, TikTok and more. Without it, nothing changes.
- Diagram Design (optional, MIT): a new `diagram` job for process, comparison and framework slides. It uses the skill when installed (brand colours, PNG export), otherwise render.py.
- Reviewed and not added: REA, Ponytail, Onyx (outside content), Hallmark and UI UX Pro Max (Claude Design covers them), Impeccable (web UI only), and Scrapling (its anti-bot features break our public-pages-only rule).

## 0.53.0: the library lives in Claude's Library

- When the artifact tools are present, the content library uses Claude's own Library on the Artifacts page:
  - folders: Content Studio, then 1 In production, 2 Awaiting approval, 3 Approved and scheduled, 4 Published, Archive;
  - one artifact per video, with a player for each platform file and copy buttons for each caption and the alt text;
  - a stage change moves the artifact to the next folder, and a new cut republishes it, keeping earlier versions in its history;
  - a Content Library index page.
- `library.py page`, `index --html` and `link` build those pages. The hub mirrors each video's record as `library/<slug>` so every chat sees the same library.
- Without artifact tools, the folder library on the computer or in the workspace works as before.

## 0.52.0: the content library

- New `studio-hub/scripts/library.py`: every chat files videos the same way.
  - Stage folders: in production, awaiting approval, approved and scheduled, published.
  - One folder per video, holding the final files, captions per platform, alt text, how to post and `item.json`.
  - Nothing is deleted: replaced files and retired videos move to `archive`.
  - `LIBRARY.md` lists every video with its stage, time and folder, and is rebuilt on every change (English or Arabic headings).
- File names say the platforms each file is made for: `<slug>-<platforms>-<seconds>s.mp4`, for example `slopaganda-x-threads-telegram-64s.mp4` and `slopaganda-snapchat-whatsapp-59s.mp4`. `library.py plan` lists which platforms need their own size or length.
- Production files finals in the library, and publish moves them through the stages at approval, scheduling and posting. The library lives in a connected folder on the user's computer when linked, otherwise in the workspace and is copied to Drive or the computer.

## 0.51.0: the Director, and fewer silent mistakes

- New `director` skill: one owner for the picture and sound of every video. It turns the brief into a treatment (intent, quality bar, pacing, look, motion and sound plan, pronunciations and bans learned before, one small experiment), gives the workers their orders, and reviews the finished video before the user sees it.
  - `director.py review` checks scene changes and shot length, frozen picture, time to the hook, loudness, clipping, silent gaps, the speech check, the QA report and the storyboard against the bans.
  - Verdict: approve, fix (orders per worker, up to two rounds), or ask the user only after that.
  - Quality bars: hollywood (default), brand, client.
- Lessons: every mistake the user points out (a word said wrong, an effect or background they dislike) becomes a rule in `lessons/<profile>`. Every treatment loads it, and every review fails a video that repeats one.
- QA:
  - Every video needs a Director review (DIR-1).
  - A silent video now fails unless the brief says music is added in the app (`format.sound: in_app`).
  - New checks for loudness and clipping (AUD-1), broken or cut video files (SPEC-7) and broken links in captions (CAP-5).
- Publishing:
  - Connections are tested a day before the slot, so an expired sign-in is fixed early.
  - A double-post guard checks the account before posting or retrying.
- The morning brief warns about scheduled tasks that stopped working and connections that need a new sign-in.

## 0.50.0: live updates inside open chats

- New `install/live.py`: at the first studio request in a chat, Content Studio looks for a newer release on GitHub and, if there is one, uses it for the rest of that chat. Skills are read and scripts run from the new release, so long project chats stay current without starting a new chat. One line tells the user: "Updated to Content Studio X in this chat."
- Only official release tags are used (made after all release checks passed), and the release's version must match its tag. Only the newest release is kept in the cache.
- Phone chats without a code workspace read the newest skills from GitHub directly. Offline or blocked: the installed copy, silently.
- On by default; the user can turn it off ("turn off live updates", saved as `settings/studio.live_updates`).
- Every skill has a short Live updates section; guides (English and Arabic) and tutorial 12 explain it.

## 0.49.0: know when a newer version is out

- New `install/version_check.py`: at the first studio request in a chat, Content Studio compares its version with the latest on GitHub (cached 6 hours, 3 second timeout). If a newer one is out, it adds one line after the answer: Check for updates on the Content Studio marketplace, then open a new chat. Offline or blocked: silent.
- Setup lists "Update Content Studio" when the chat runs an older version.
- Installation guide (English and Arabic), updates page and tutorial 12 now explain that an open chat keeps the version it started with, how to pull a release right away, and how to ask which version a chat runs.

## 0.48.0: speech check on every post

- New `captions/scripts/speech_check.py`: after recording or generating a voice, Whisper hears every sentence and compares it word by word with the script before it goes on the video. Each line is ok, listen (spelling-level, often Whisper's own dialect spelling) or fix (a word said differently, missing or wrong), with what was written, what was heard and the time.
- Works for narration made line by line (`--timings`), one recorded read (`--script`) and per-line audio such as dialogues (`--lines`). The user can accept a line after listening.
- QA gate SPK-1: a post with scripted speech fails without the check, or while a line still needs a fix.
- Voiceover, production, voice lab, character lab and captions now run it before building the video. New job in the chain of command (Quality): Groq large Whisper, then local Whisper, then the user listening line by line.

## 0.47.0: Fish Audio, Google Flow and app hand-offs

- Fish Audio voice (free key, optional): the user's own clone from about 10 seconds of audio, on Fish Audio's free developer model (`voicelab.py say --route fish`). It is first for narration and cloned voices when `FISH_API_KEY` is set. Free output is personal use only, so QA blocks it on brand, sales or client posts unless the user is on a paid Fish plan (`FISH_PLAN=paid`).
- App hand-off routes for AI apps with no API (`ai-media/scripts/handoff.py`): Claude writes the prompt pack and steps, the user makes the file in the app, and Claude records it for the AI label and rights check.
  - Google Flow, free with a Google account (50 credits a day, Veo 3.1 video with sound, Nano Banana Pro images). It comes before the shared free Spaces.
  - ChatGPT images and Higgsfield (video, images, lip-synced dialogue) on the user's own plans, optional.
- Setup asks once which of these apps the user has.
- Not added, after review: Genspark (a single video can use about 1,000 credits against 100 free a day), Synthesia (overlaps HeyGen), and the HeyGen free plan (watermarked).

## 0.46.0: optional paid talking characters

- Paid animators built in, all off until the user connects one (keys only as environment variables or connector forms):
  - Hedra Character-3: `paid_hedra.py talk`, or the Hedra connector. One portrait plus the voice, up to 10 minutes and up to 4 speakers in one shot (for podcasts where the hosts face each other).
  - Kling AI Avatar v2 on fal: `paid_fal.py avatar` (`--pro` for higher quality).
  - Veo 3.1 Lite on fal: `paid_fal.py scene` makes a scene of up to 8 seconds with its own speech.
- Talking character chain of command: Hedra connector, Hedra API, Kling Avatar, HeyGen, Veo scene (only for short AI-voiced scenes), then the free routes as before.
- Every paid run prints a price quote first and only runs with a yes, inside the monthly cap.
- The paid catalog now lists Hedra, Kling Avatar and HeyGen for talking characters. The advisor accepts any one of several keys.

## 0.45.0: more natural lip sync and movement

- Lip sync from phonemes: each line's sounds (from espeak-ng with MBROLA voices) are timed to the voice and turned into mouth shapes: lips closed on m/b/p, teeth on f/v, round on o/u/w, wide on e/i/s, open on a. Shapes blend into each other and open with loudness.
- Body language from the voice: the head nods on stressed syllables, the hand moves on beats instead of swinging all the time, brows lift on emphasis and rise at the end of questions; listeners drift, nod now and then and blink.
- Falls back to sound-based shapes when phonemes are unavailable.

## 0.44.1: characters of different ages

- Cast members can be sized (`"scale": 0.8` for a child) so a father and son, or any pair of different heights, stand naturally in an anime scene. Grey hair and beards come from the cast colours.

## 0.44.0: real anime scenes, not puppets

- New `"view": "scene"` for dialogue: the two characters face each other in a drawn setting (kitchen, diwaniya, studio or street), in three-quarter view with bold outlines and cel shading, upper bodies, and a gesturing arm while they speak. The listener nods.
- Anime camera: a wide shot to open, then cuts to whoever is speaking (over the other's shoulder) with a slow push-in, and a medium two-shot every third line. Shots can be set per line.
- Anime subtitles with the speaker's name, and small effects per line: sparkle, shock, sweat, heart, think.
- Original characters and settings only; no copying of any series' characters or designs.

## 0.43.0: anime hosts that look the part

- New shaded anime style for talking characters: soft gradients on skin, hair and clothes, layered hair with shine, detailed eyes (iris gradient, pupils, two highlights, lashes), nose and blush, and draped hijab and ghutra with agal. The flat cartoon style stays.
- Fuller mouths: teeth, tongue and lips appear and change with the sound.
- Script rule for talking characters: write each line in the profile's own dialect (for Kuwait: everyday Kuwaiti words such as وايد، شكثر، إي والله، طرشه), not formal Arabic; the voice reads what is written.

## 0.42.0: natural voices without Hugging Face, better mouths

- Free natural voices even where Hugging Face is blocked: Piper voices now download from the sherpa-onnx GitHub mirror when huggingface.co is unreachable (same model files). Arabic Kareem, plus the English voices, run offline on CPU.
- Talking characters use the natural voice by default and fall back to the draft voice with a note. A second host can share one voice model at a higher pitch (`"pitch": 1.3`).
- Mouth shapes now follow the sound, not just the loudness: round for "o/u", wide for "e/i/s", open for loud vowels.
- Hosts keep their seats across scenes (cast order).

## 0.41.0: talking characters, presenters and podcasts

- Cartoon and anime characters that speak: `presenter` (one host to camera) and `dialogue` (two hosts talking like a podcast or chat) scenes in `animate.py`. Original characters drawn in code (hair styles include hijab and ghutra), with lip sync from each line's audio, blinking, a slight head move, the active speaker highlighted, and captions with names. Mix them with kinetic text, counters, charts and lists. Free, no GPU, no account.
- Voices per character from the voiceover chain: the user's own or cloned voice (consent), a free narrator, or the offline draft voice (espeak-ng with MBROLA). A quiet music bed can sit under the voices.
- Real or photoreal AI people still go through character-lab's GPU routes (talking photo, lip sync); two real people can be lip-synced line by line and cut together.
- Chain of command: `talking_character` gains the free cartoon route. Tutorial 24.

## 0.40.1: the radar serves your content, and crisis mode is yours

- Trend radar now focuses on your world: your own results, competitors, niche trends, upcoming occasions and events, and questions from your comments. General news appears only as an **idea spark** when it gives your pillars a helpful angle (for example practical tips or a calm mindset), never as a headline list.
- New `spark` verdict with care rules: help, never exploit; no humour, sales, blame, politics or fear around serious news.
- Content first, always: the studio's only purpose is content. News is only material for posts; nothing reacts to it in any other way. Crisis mode is only your switch: the radar never turns it on, holds posts or asks about the news.

## 0.40.0: morning brief

- New daily morning brief (Studio Director, `growth-team` `references/morning-brief.md`, `scripts/morning_brief.py`): yesterday's top 3 numbers against your 7-day average, your best post, today's posts, reviews, inbox and decisions, one highlight and one watch-out, a trend, a competitor move, the next occasion, ads spend when ads run, and one recommended action. A quiet day is two lines. Every number has its source.
- Runs as a scheduled task at your chosen time (default 7:50 am) with a 3-line phone notification, an optional private Telegram message from your own bot, and a card at the top of the Studio Hub's Briefs tab (Hide for the day). English or Arabic. It only reads: never posts, replies or spends.
- New job in the chain of command: `daily_brief`.

## 0.39.1: keeping order

- Every job run records its doer in the brief (`blocks.<step>.tools`: job, doer, tier, why). Only three reasons may change the doer: it failed twice, it does not fit this piece, or the user asked.
- The QA gate checks it (`install/route.py audit`) and fails the piece until it is fixed or explained, along with RACI owners and the Owner's approvals.
- Animated videos time each scene to its narration line, pauses included.

## 0.39.0: a tool company and animation from code

- Chain of command for tools: 37 jobs in 7 departments (Operations, Strategy, Creative, Distribution, Growth, Quality, under the Owner), each with a RACI and one ordered chain. The most capable tool you already have goes first: a paid plan you have or opted into, then a free tool with a key or account, then a free tool with nothing, which always works. One tool per job run; on failure it steps down the chain and tells you.
- Setup routes every job once (`install/route.py`) and saves the doer and backups in the hub; every skill uses the saved doer. Re-routes when a connector, key or plan changes, after a failure, or weekly. Names only, never secret values.
- New: animated videos from code (`production/scripts/animate.py`). 12 scene types (kinetic words, typewriter, decode, counter with Arabic digits, bar chart, self-drawing SVG, checklist, highlighter quote, before and after wipe, logo burst, ticker band, call to action), 5 moving backgrounds, 4 transitions, brand colours and fonts, correct Arabic right to left. Fast draft preview, cover frame, a self-contained HTML page, and scene lengths timed to narration. A soft procedural beat when there is no narration yet.
- Org chart, RACI and chains: `setup/references/tool-org.md`. Tutorial 23 (English and Arabic).

## 0.38.0: more of Claude, built in

- Studio Hub buttons that use Claude's own page features: **New version** redrafts an inbox reply in your style, **More hooks** writes fresh hooks for a script, **Listen** reads a reply or the teleprompter aloud, **Comment** on any brief, **Export** saves a full backup, **Install app** puts the hub on your desktop (Claude desktop app).
- **Send now:** once a channel has sent a reply from chat, approved replies get a Send now button that posts through your own connector. Your tap is the approval; failures say how to fix them, and an unclear result never resends by itself.
- Claude artifact types for outputs you keep and edit: **Design** (editable carousels, covers, ads), **Design System** (one brand kit per profile), **Data** (results and ads dashboards), **Docs** (scripts, briefs and reports you comment on), **Slides** (media kits, decks) and **Whiteboard** (brainstorms, pillars, series and campaign plans). Rendered files for posting stay as before.
- Connectors used when you have them: Windsor.ai for real insights instead of screenshots, Motion for winning Meta ad creatives and competitor ads, HyperFrames and Descript for video projects, Canva and Figma for designs, Gmail drafts for collab outreach (never sent without approval).
- New guide: `studio-hub/references/claude-features.md`. Tutorial 22 (English and Arabic).

## 0.37.1

- Process map (BPMN summary) and data model updated for the growth team, inbox, ads across platforms, occasions, competitors and review ahead of time.
- Setup and limits: Telegram channel posting (tested, free, official bot), WhatsApp Status and Channels (post pack; no official API), Snapchat Ads (tested), X Ads and LinkedIn Ads requirements.
- Publish: files for connectors that need a public link go through the connector's workbench upload, never as text.
- Studio Hub guide: Team and Inbox tabs, occasions and competitors. Tutorial 12: Telegram and ad manager steps.

## 0.37.0: faster

- The Studio Hub page is published from its file path, never sent through the chat as text (about 150 KB that took minutes each time).
- The page republishes only when the page itself changes (`hub-version` on its first line), not on every plugin version.
- The hub, profile, brand and settings are found once per conversation and reused.
- Writes send only the changed fields (`merge` with `ifVersion`), grouped in one call, instead of rewriting whole briefs.
- Setup skips the full inventory when it ran in the last 7 days, and checks the workspace only when a render or video step is next.
- New speed rules for every skill (`studio-hub/references/speed.md`): read once, parallel calls, one script call per job, text first and files after, background research, search budgets. Quality checks, consent and review before posting are unchanged.

## 0.36.1

- Setup: ad manager connections tested live for Meta, TikTok and Google Ads; Snapchat and LinkedIn Ads need the user's own developer app (LinkedIn also reviews Advertising API access). Google Ads needs a non-cancelled account's Customer ID.

## 0.36.0

- New: occasions planner (`ideation` skill, `references/occasions.md`). A 90-day list of national, religious, international, commercial, industry and the brand's own dates, judged for fit and respect, with angles, lead times and a prep-by date; planned occasions start their brief on time. Hijri dates are checked and marked expected until announced. The moments calendar gains a table of international days.
- Studio Hub Calendar: Upcoming occasions with countdowns, prep status, ideas, Plan it and Skip; occasions and prep dates in the agenda.
- Competitor tracking (`creator-watch`, `references/competitor-study.md`): finds direct, indirect, aspirational and rising competitors by search in addition to the user's list, studies each one monthly (positioning, pillars, offer, rhythm, formats, public ads, audience signal, strengths and weak spots), saves snapshots, logs moves, and suggests ideas, ways to stand apart and responses. Watch list up to 10.
- Studio Hub Trends: competitor cards with type, growth since last check, ads, weak spots, recent moves, and suggestions with Use this and Dismiss.
- Review ahead of time: every post goes to the user for feedback and approval of its final version at least `review.lead_hours` before the slot (default 24); unapproved posts never go out and move to a later slot; automatic posts get a one-hour heads-up with "hold". Calendar shows "Review by".
- Tutorials 20 and 21 (English and Arabic).

## 0.35.0

- Ads across five ad managers: Meta (Facebook, Instagram), TikTok, Google, Snapchat and LinkedIn, through the user's connector (`ads` skill, `references/ad-platforms.md`).
- The Ad Buyer drafts campaigns as paused in each connected ad manager, launches, resumes, raises budgets or extends dates only after the Owner approves that exact action and amount, never over the monthly cap, and never opens billing or payment details.
- One results view across platforms in `ads/<brand-id>`: spend, results, cost per result and a verdict (learning, keep, scale, stop). Optional automatic pause at the stop-loss, only when the Owner turned it on at launch.
- Studio Hub Team tab: an "Ads across platforms" table with spend against the monthly cap. English and Arabic.
- Setup lists what each ad manager needs.

## 0.34.0

- New: growth team. The `growth-team` skill runs Content Studio like a small company: the user as Owner, Claude as Studio Director, and three division heads with job descriptions, KPIs, routines and clear lanes: Accounts Manager (publishing, community, account health, recycling), Social Media Expert (research, content strategy, creative desk, production orders) and Ad Buyer (campaign planning, creative testing, budget and performance, partnerships). Quality stays independent.
- The three heads ship as plugin agents (`accounts-manager`, `social-media-expert`, `ad-buyer`) so they can work on their own.
- Memos: team members call each other and the Owner through `memos/<id>`, with attention rules so the Owner is asked only about money, going public, risk, real choices, facts only they have, or a goal off track.
- Weekly growth meeting and one-page growth brief (`reports/<brand-id>-<date>`).
- Studio Hub: new Team tab with the org chart, open work per head, Needs you decisions with tap options, Later, and the latest growth brief. English and Arabic.
- Intake hands team, growth, ads, inbox and calendar requests to the growth team.
- Tutorial 19 and `docs/team.md`.

## 0.33.0

- New: one inbox. The community skill collects comments, DMs and mentions from every connected channel into `inbox/<brand-id>`, drafts a reply plus up to two other versions in the user's own style, and posts only replies the user approved.
- Studio Hub: new Inbox tab with a count badge, editable replies, other versions, Approve reply, Ignore, bulk select, a waiting-to-send list, Not sent with Try again, and copy-only items for channels that cannot send. English and Arabic.
- Reply style learned from the user's own past replies and from their edits (`references/reply-style.md`); channel limits and fallbacks in `references/channels.md`.
- Tutorial 18 (English and Arabic).

## 0.32.7

- Installation guide (English and Arabic): how to make sure Content Studio answers in a new chat, with the `Content Studio:` prefix or `/content-studio:intake`.

## 0.32.6

- Removed the `icon` field from plugin.json: the marketplace sync flagged it as an unknown key. The icon file stays in `.claude-plugin/` for listings.
- Tutorial 12 (English and Arabic) now covers TikTok drafts, Threads, the custom Hugging Face connector, free Groq and Kaggle keys, and common setup errors, in general terms for any new user.

## 0.32.5

- Threads posting connected and tested from a phone. The setup guide has the exact Meta steps, the tester invite, and fixes for the tiny secret box and the login loop.

## 0.32.4

- TikTok inbox drafts tested live from a phone. The setup guide now has the exact sandbox steps, the six scopes Composio needs, and what each TikTok error means.
- Privacy policy and terms pages added (`docs/privacy.md`, `docs/terms.md`) for platform developer apps.

## 0.32.3

- Brand setup shows palette options as colour swatches with a sample post, not codes only.
- Setup guide is honest about TikTok and Threads on Composio: each needs the user's own developer app; the post pack stays the free default. Threads automatic posting documented.

## 0.32.2

- Kaggle from a phone tested live: the connector takes the new `KGAT_` token in its single field; a free T4 GPU run finished in about a minute.

## 0.32.1

- Kaggle's new API tokens (`KGAT_...`, `KAGGLE_API_TOKEN`) are supported; the setup guide says when to use the legacy key instead.

## 0.32.0

- Setup for a new account is one ordered checklist (installation guide, Arabic guide and the setup skill), with what each step needs first. Every step works from a phone browser.
- Hugging Face setup now uses the custom connector (`https://huggingface.co/mcp?login`); the gallery connector has Spaces switched off. The old duplicate Hugging Face guides are merged into one.
- Groq and Kaggle keys can be entered from a phone in the connector platform's secure form; the computer environment variables stay as an alternative.
- Kaggle GPU from a phone: `gpu_kaggle.py emit` builds a notebook that fetches its inputs from public links, ready to push through a Kaggle connector.
- Setup check now looks for Groq and Kaggle connections and spots the Spaces-off Hugging Face connector.
- Requirements table, tools and licences, and skill notes updated to the tested Spaces (FLUX.2 klein, X-VC, Bayan, LatentSync, LeapTalk).

## 0.31.4

- Captions from a connector transcript that has sentence timings but no word timings now work: word times are estimated within each sentence (tested live with Groq on an 18-minute Kuwaiti talk).

## 0.31.3

- Cloned Arabic voice from a phone: Bayan Arabic narrator plus X-VC voice change, both through the Hugging Face connector (tested live).

## 0.31.2

- Live tests through the Hugging Face connector: quick image, character picture edit, voice change, talking photo and lip sync all work from a phone. Voice cloning Spaces fail through the connector and use the script route instead. Connector tips added to the skills.

## 0.31.1

- Setup guide: how to run Hugging Face Spaces from Claude when the gallery connector has them switched off (add the custom connector address instead; works from a phone browser).

## 0.31.0

Hugging Face Spaces audit (two Spaces stopped working as MCP tools):
- Voice change now uses X-VC (MIT) and MeanVC2 (Apache-2.0), both MCP-ready; Seed-VC stays as a script backup.
- Character pictures use FLUX.2 klein edit, and new angles use Qwen-Image-Edit-2511; the old Qwen-Image-Edit Space is gone.
- New: lip sync on the free LatentSync Space, before the Kaggle route.
- New: Arabic dialect voice (Lahgtna, MIT) with a Gulf setting, tried first for Arabic scripts.
- New `install/check_spaces.py` checks that every Space is running and MCP-ready, and prints the list to add in Hugging Face settings.

## 0.30.0

Phone-first live routes, found while preparing the live tests:
- Captions on a phone: when Groq is connected in a connector, the large Whisper model runs there and the transcript is imported straight into captions (no computer, no key on a machine).
- Free Hugging Face Spaces through the Hugging Face connector use your own free allowance from a phone; Claude tells you the one setting that turns them on.
- When every voice route is unavailable, the message now lists each reason, not only the last one.

## 0.29.0

- Paid boosts now say what they add on your device and where they reach, not only the price. On a phone with no computer, paid connectors make possible what the free routes need a computer for (your cloned voice, lip sync, consistent product images). On platforms, they add X posting, public TikTok posts through an approved app, Pinterest, LinkedIn pages, an English version of a video, and claim-free YouTube music.
- Ask "what would paid add on my phone?" for a table of benefits and costs; every option stays optional.

## 0.28.1

- Paid boosts guide: replaced recommended picks with a neutral "choose by your need" table. Nothing paid is added by default; the choice stays with each user.

## 0.28.0

Paid boosts, optional and free first (docs/paid-options.md).
- Every process now has one researched paid option (price, why, setup). Claude suggests it only when it would really help, asks once with the price, and remembers a "no".
- Built-in paid routes: captions with ElevenLabs Scribe, narration in your own ElevenLabs voice, and AI image, video and lip sync through fal. Each shows a quote first and runs only after a yes.
- One monthly cap for all paid tools (default 5 US dollars), spend recorded per profile for client billing, free route if a paid run fails.

## 0.27.0

Second limits pass: the remaining tight free limits now have free routes (docs/limits.md lists every limit and its status).
- Talking characters can be lip-synced on your free Kaggle GPU (LatentSync, open) when the Hugging Face allowance runs out, instead of a moving still.
- New pictures of a character can be made on your free Kaggle GPU (FLUX.2 klein 4B, open).
- Remix a public Instagram, TikTok, X, Facebook or YouTube post from its link: caption, creator, date, numbers and the video are read for you (screenshots only when the post is private).
- TikTok: videos go to your TikTok inbox as drafts, ready to post publicly in one tap, instead of coming out private.
- The setup check lists every free key, what it unlocks and where to get it, and which download sites your network blocks.

## 0.26.0

Limits audit: every tight free limit now has a free way around it (see docs/limits.md).
- Hugging Face is free without PRO: a free account gets its own 5 GPU minutes a day instead of 2 shared ones. The setup guide shows how.
- New: free Kaggle GPU runner (about 30 GPU hours a week). Cloned voice and voice change fall back to it when the Hugging Face allowance is used up, and the whole script runs in one go.
- New: Arabic captions with the large Whisper model on Groq (free key, no card, 8 hours of audio a day). Used automatically when the key is set.
- New: dialect text from Cohere Transcribe Arabic (open, Apache-2.0) on Kaggle, timed by Whisper.
- Fixed: Arabic burned captions put full stops, colons and question marks on the wrong side.

## 0.25.0

Found by testing on real, free media (a first reel from start to finish, and real Kuwaiti speech):
- Free stock downloads retry politely when Wikimedia says "too many requests", and keep going if one file fails (listed in FAILED.json). Credits now add up across downloads into the same folder.
- The quality check knows Readex Pro and Rubik are free fonts (it wrongly failed them).
- The voice lab no longer tries a local voice model on computers with under 6 GB of memory (it would take hours); it says so and offers the other routes.
- Arabic tutorials have Arabic picture descriptions.
- Tested end to end: free clips, free Arabic voice, golden grade, captions spelled from the script (100% coverage), quality check passed, posted privately to YouTube. Script-guided captions on a real Kuwaiti speaker: 99% of the script matched, every misheard word fixed.

## 0.24.0

- **Approver page.** Brands with a client, manager or committee approver can get their own small page: the approver sees each waiting post (slides, caption, time, channels) in English or Arabic and taps Approve or Request changes. It holds only that brand's waiting posts, never the Studio Hub. The answer reaches Claude on "continue", and the Studio Hub shows "Waiting for approver", "Approver said yes" or "Approver asked for changes" on the brief. Tutorial 15.
- **Postiz team calendar (optional).** Approved posts can also go on a self-hosted Postiz calendar through its public API (`skills/publish/scripts/postiz.py`, standard library only). The API key is never saved; a dry run comes first; disabled or missing channels are named and skipped; rate limits are explained, not retried.
- Mixed Arabic and English captions on the approver page keep each line's own direction.
- Tests: approver page end to end (approve, changes need a note, view-only viewers, signed out, Arabic, injection strings, unsafe image links), hub approver step, Postiz against a local fake server.
- Tutorial 17 (approvals and a team calendar) in English and Arabic.
- The repository no longer carries developer token-kit settings.

## 0.23.0

- **Lighter on your Claude usage.** Content Studio's skill descriptions load into every chat, even when you are not making content. They are now 58% shorter (about 1,650 fewer tokens per message), with the same English and Arabic trigger phrases, so your plan limits last longer. The plugin description is shorter too.
- **Token budget guard.** Release checks fail if a skill description grows past 240 characters or all of them past 5,400, so they stay short.
- **Security audit.** A new `install/audit.py` checks every shipped file for secrets, risky code, piped installers and plain-http downloads, and that every tool's licence is documented. It runs in CI and before every release, with a weekly dependency vulnerability scan (pip-audit).
- **Studio Hub injection test.** Every text field is filled with attack strings and every tab is opened in a real browser; nothing may run. Verified by breaking the escaping on purpose (the test fails).
- Fixed: the licence list now names the `opencv-python-headless` package.
- The new voice-lab and character-lab skills follow the same short-description budget.

## 0.22.0

- **Voice lab** (new skill): read the script once on the teleprompter and that reading sets the pronunciation, even in dialect. Keep your own voice (cleaned), switch to another voice with the same pronunciation (Seed-VC on a free Space), or let your cloned voice read new scripts (Chatterbox Multilingual, MIT, Arabic). Pronunciation notes are suggested from your reading and saved only when you confirm them. Re-record one word and splice it in. Consent record required for every voice.
- **Character lab** (new skill): you, someone who agreed in writing, or an original character in new images (Qwen-Image-Edit), talking videos from a voice track (LeapTalk on a free Space, joined in parts; a clearly marked moving still when the free allowance is out) and short clips (Wan 2.2). Consent record required; public figures and characters owned by others are never cloned.
- **Script-guided captions:** when a script was read, captions use the script's spelling and keep the speech timing (`captions.py script`, or `--script` on `all`). Tested on real Levantine Arabic speech: every misspelt dialect word fixed.
- Quality check: AI-5 fails a cloned voice or character without a consent record; AI-6 warns when a talking video is not lip-synced.
- Real-media test bench: real Arabic captions and a real 5-minute video cut into shorts in a cloud workspace. Fixes from it:
  - face following now works on OpenCV 5 (YuNet face model, MIT, with the old cascade as a fallback) and explains the headless OpenCV fix;
  - clips no longer open on the last word of the previous sentence or end on the first word of the next one;
  - Hugging Face tokens work with newer gradio clients (AI media and the labs).
- Profiles can hold a voice (consent, sample, confirmed notes) and characters.
- Tutorials 15 (voice lab) and 16 (character lab) in English and Arabic, with pictures.

## 0.21.1

- Setup now checks how Content Studio itself was installed. From the marketplace: nothing to do except confirm "Sync automatically". From an uploaded file: Claude offers, once and after your first piece, to switch to the marketplace so every new version reaches you (new guide, also in Tutorial 12).
- `install/check.py --json` reports the install source.

## 0.21.0

- **A brand of its own.** Content Studio now has a logo (the Spark Card), English and Arabic wordmarks, a colour palette and a brand guide ([docs/brand.md](docs/brand.md)). New plugin icon.
- Studio Hub restyled in Content Studio colours: Studio Green header with the logo and an illustration, cream ground, ember accent, dark mode tuned for contrast, a favicon, and a warmer "New in Content Studio" note.
- Pictures everywhere: a README hero, a "how it works" loop, a gallery of real output, Studio Hub screenshots (phone, computer, dark, Arabic), a phone install guide, and a picture for every tutorial in English and Arabic. All made with the plugin's own tools; scripts in `assets/src` rebuild them.
- Fixed: animated icon labels were white on light backgrounds (invisible); they now pick dark or light text automatically and use the brand font when it is cached.
- Fixed: the results chart's median label could sit on top of a bar; it now sits above the chart.
- Moodboards use a real font for the title and colour codes.
- Free fonts: Readex Pro and Rubik added to the slide renderer's list.
- The `.plugin` file no longer includes docs pictures or brand sources, so it stays small.

## 0.20.0

- **Updates reach every user:** the repository is now a plugin marketplace (`yasserlhmd/studio-hub`). Install once with "Sync automatically" and every new version arrives by itself. A version guard fails the checks when shipped files change without a new version, and each version is published as a GitHub release with the `.plugin` file and notes.
- Studio Hub: a one-time "New in Content Studio" note after each update.
- New: **cinema finish** (`grade.py`): 11 colour looks, auto exposure, stabilizing, grain, vignette, letterbox, sharpening, a looks preview sheet, 16 transitions, slow motion, and `.cube` LUT export for CapCut, LumaFusion, Premiere and Resolve.
- New: **motion graphics** (`motion.py`): animated icons (pop, draw, float, pulse, spin, bounce) and Lottie animations rendered frame by frame, also as transparent overlays.
- New: **inspiration** skill: Pinterest-style boards from your screenshots, Are.na, Behance, Dribbble and LottieFiles, with a palette and patterns; shown on the Studio Hub Ideas tab. Never copies.
- Free stock library expanded: video, sound and icons; NASA, Art Institute of Chicago, Cleveland Museum of Art and Iconify with no key; Pixabay, Pexels and Freesound with free keys. The Met was removed (its API is gone).
- Fixed: CC0 media was wrongly treated as needing credit and could be filtered out.
- Captions: audio is decoded with FFmpeg first, which fixes a crash with newer PyAV. Voiceover: loads each voice once per run and supports the renamed `piper_tts` package.
- Docs: README and installation guide rewritten, phone-only install path, "what works where" table, updates guide, tutorials 13 and 14 in English and Arabic.
- New plugin icon.

## 0.19.0

- New: **setup** skill. Works for a user who starts with nothing:
  - Silent inventory of Claude features, connectors, plugins and tools before onboarding; free workspace packages installed automatically.
  - One provider per job (posting, results, reminders, AI media), saved in the studio; a second connector for the same job is never added or used twice; Content Studio is never installed twice.
  - At most three missing items shown, each with one tap (connector card) or a step-by-step guide.
  - Guides for the hard parts: connector sign-in, professional Instagram account, Facebook Page, LinkedIn and YouTube requirements, honest TikTok and X limits, Hugging Face Spaces, allowed domains, Cloudflare and Hugging Face tokens, local tools, removing duplicates.
  - Rechecks weekly and whenever a connection fails or expires.
- `install/check.py --json`: packages, FFmpeg and download-host reachability for the setup skill.
- Studio Hub: "Your setup" card on the Profiles tab (missing first, steps for each) and a setup line under "Your next steps".
- Docs: tutorial 12 (connect your accounts) in English and Arabic; installation guide explains starting with nothing connected.

## 0.18.0

- New: **profiles**. Personal, business, client project and organization profiles in one studio.
  - A working profile, remembered and shared between chat and the Studio Hub ("Working on" picker); Claude says which profile it is on and switches with one sentence ("switch to …", «حوّل على …»).
  - Request routing: named profile, then the working profile, with a mismatch guard before using the wrong one.
  - Each profile keeps its own look, voice, ideas, trends, hook memory, accounts and autopilot settings; posting and results use only that profile's linked accounts, otherwise a post pack.
  - Client projects: client name and end date, client as approver, safe defaults (posting asks, replies drafted, AI media free), paid spend recorded per profile.
  - Archive finished projects and restore them; data is kept.
- Studio Hub: profile picker in the header, counts and calendar follow it, Profiles tab with type badges, "Posts from", per-profile autopilot, archive and restore.
- Onboarding asks the profile type and links only matching accounts; a new profile becomes the working one.

## 0.17.0

- New: **ai-media** skill and `ai_media.py`: AI images and short AI video, free first.
  - Free image routes, tried in order: Cloudflare Workers AI free tier (about 150 images a day), Hugging Face Spaces (no account needed), Pollinations (no account, always available).
  - Inside Claude: the Hugging Face connector when its Spaces tools are on.
  - Free AI video: Wan 2.2 image to clip on Hugging Face, fitted to 1080x1920 with a silent track.
  - Unlimited free motion from any still (slow zoom and pan), offline.
  - Paid tools (Gemini, MiniMax through the user's connector) only when allowed, price shown first, monthly cap (default $5), spend tracked.
  - Every output carries a record: provider, model, licence, prompt, seed, cost.
- Autopilot: new `ai_media` setting (free only / free, then ask / paid allowed), default "free, then ask"; Studio Hub shows it with this month's AI spend.
- QA: AI label instruction required for AI media (AI-1), soft upscaled drafts flagged (AI-2), non-commercial models blocked in commercial posts (AI-3), paid spend listed (AI-4).
- Production: Step 2g sends missing pictures and scenes to ai-media; design spec accepts `photo_source: "ai"`.
- Auto-posting needs no self-hosting: README updated; Postiz stays an optional idea for people who want a calendar app.
- Docs: tutorial 11 in English and Arabic.

## 0.16.0

- Generic for every user: sample brand in tests and examples; timezone, region, posting times, moments and local advertising rules follow the user's region (no built-in location).

- New: **Autopilot**. Ideal defaults for every step, saved in the studio settings and editable on the Brands tab:
  - posting through connected accounts after a one-time yes
  - results and comments read automatically at 24 hours and 7 days
  - extra formats approved together with their post
  - stale drafts cleaned up after 14 days
  - a no-filming fallback after 5 days without clips
  - an optional weekly trend radar
- Claude checks what already happened (for example a post that is already live) before asking the user.
- Publishing guide for connector sandboxes: rebuild the files from the design spec, then check every slide against the approved files before posting.
- Renderer downloads fonts without npm.
- Studio Hub:
  - Autopilot panel
  - "Claude posts it for you" and "Claude reads the results" steps
  - post links on cards
  - skip or undo for extra formats

## 0.15.0

- New: **collab** skill for creator collabs, customer and staff videos and guests: partner brief, consent text, disclosure, usage rights, local advertising law notes by region, tracking checklist on the hub.
- New: **product-ad** skill and `product_page.py`: product facts and media in page order, rights guide, maker's claims labelled.
- New: **hook memory** (`hooks.py`): hook styles saved with every script, winners learned from results and head-to-head tests (Instagram trial reels, YouTube A/B tests); used in scripting and idea scores; shown on brand cards.
- New: **free media finder** (`media_find.py`): Openverse and Wikimedia Commons, business-safe licences by default, credits recorded.
- QA: ad disclosure check (GRD-3), credits for open images (LIC-2), non-commercial images blocked in commercial posts (LIC-4).
- Docs: tutorials 9 and 10; all 10 tutorials and the install guide in Arabic; allowed-domains tip.

## 0.14.0

- New: **captions** from speech (faster-whisper), in karaoke, bold and clean styles. Arabic and mixed lines keep the correct word order. SRT export.
- New: **clipper**, long video to ranked 9:16 shorts with face-following crop, captions, loudness levelling and covers.
- New: **voiceover**, offline narration (Piper, espeak-ng draft fallback), line timings, slides-to-reel, music ducking.
- New: **photo cutouts** (rembg) placed on the brand background with a soft shadow.
- New: **creator watch**, patterns from up to 5 watched accounts per brand, turned into your own ideas.
- New: **series planner**, recurring series with a fixed look, structure and numbering.
- New: **crisis mode**, posting holds for light posts, set by the trend radar or from the page; only you turn it off.
- Studio Hub: Arabic interface toggle, results-over-time chart per brand, series and watch panels, crisis banner, Pause posting.
- QA: caption check for speech videos (ACC-4); draft voices blocked from posting (LIC-3).
- Docs: README, getting started, Studio Hub tour, 8 tutorials, FAQ, troubleshooting, licences, architecture, Arabic quick start.

## 0.13.0

- Trend radar with stage, fit, risk and verdicts; Trends tab; ideation reads the radar.

## 0.12.0 and earlier

- Onboarding, Studio Hub, intake, ideation, source analysis, scripting with fact checks, shot list and footage check, production (slides, stories, video from clips, documents), repurpose, QA gate, publish with post packs and reminders, community replies, analytics from screenshots, recycle, ads drafts.
