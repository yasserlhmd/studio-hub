---
name: source-analysis
description: Content Studio remix: analyses a shared post, video or file, its hook, claims and reuse rights, then plans an adaptation. "make something like this", "remake this", "arabize this", "عرّب هذا البوست".
---

# Source analysis: something to remix to an adaptation plan

Output: `blocks.source_analysis` on the brief, the remix type, a rights verdict, and an adaptation plan the user approves; then the brief becomes `route: defined` and goes to scripting. Never mention fields or JSON to the user.

Reference in this skill's folder: `references/rubric.md` (what to extract, remix types, rights rules).

## Step 1: Get the source

| Source | How |
|---|---|
| Article, blog, official page, press release | Web fetch the URL; keep the title, publisher, date, author |
| YouTube video | A transcript or video-watching skill if one is available; otherwise ask for the key points or a file |
| Instagram, TikTok, X, Threads, Facebook, YouTube post | Run `scripts/fetch_post.py URL --out <work>/source` (yt-dlp, free): caption, creator, date, visible numbers and the video. If it says the post is private or the network is blocked, ask for screenshots (every slide) or the file |
| Video or image file | Read images directly; for video run `../shotlist/scripts/footage_check.py` for contact frames and look at them |
| The user's own old post | Same as above; mark `owner: user` |

If the source cannot be reached, say so in one line and ask for screenshots or a file. Never analyze from the URL text alone.

## Step 2: Analyze (use `references/rubric.md`)

Record:
- `what`: platform, format, length or slide count, language, date, creator or publisher, owner (`user`, `brand_official`, `third_party`).
- `hook`: the first line or first 2 seconds, paraphrased, plus which hook formula it uses (see `../scripting/references/structures.md`).
- `structure`: the beats or slides in order, one line each, paraphrased.
- `style`: visual and pacing notes (text density, colors, music, cuts per second, face or no face).
- `why_it_works`: 2 to 4 reasons tied to what is visible (a sharp promise, a surprising number, a strong visual, a relatable moment). If engagement numbers are visible, note them; never guess them.
- `claims`: every factual claim it makes, to hand to research. Treat them as unverified.
- `fit`: how well it matches the brand's pillars, audience and tone; what would clash.

## Step 3: Rights check

Decide with the rules in `references/rubric.md`: what can be reused as is, what must be rewritten, what must be replaced, and the credit line if any. Default: reuse the idea and structure, never the words, images, music or footage of a third party. Translation of official announcements is allowed only as a credited summary, never a full copy.

## Step 4: Adaptation plan

Choose the remix type (inspired, arabize, respond, update, own repurpose) and write the plan in 5 to 8 lines:
- Keep: the structure or angle that makes it work.
- Change: voice, dialect, local context, examples, visuals in the brand look.
- Add: the brand's own angle, verified facts, a CTA.
- Drop: anything off-brand, unverifiable, or not ours to reuse.
- Credit: the exact line, or "none needed".
- Format: the family and preset this should become (may differ from the source).

Show the user: one line on what the source is and why it works, the rights verdict in plain words, and the plan. Options: Approve plan / Change something / Different angle.

## Step 5: Save and continue

On approval:
- Save `blocks.source_analysis = { "source": { "url_or_file", "title", "publisher", "date", "owner" }, "what", "hook", "structure": [...], "style", "why_it_works": [...], "claims": [...], "fit", "rights": { "verdict": "ok | rewrite | credit | avoid", "reuse": [...], "replace": [...], "credit_line" }, "remix_type", "plan": [...], "approved_at" }`.
- Copy the source's claims into `inputs.facts_to_verify`; put the credit line in `guardrails.must_include` when there is one.
- Set the format fields from the plan if the brief had `auto`, then `route: defined`, `version` + 1.
- Go straight into the `scripting` skill.

If the rights verdict is `avoid` (for example the user wants the exact video re-uploaded), explain in one sentence and offer the closest allowed remix.

## Rules

- Paraphrase everything you record; quote at most one short phrase from a third-party source.
- Never download or re-host a third party's images, footage or music for reuse.
- Never use the em-dash character.

## Tools: chain of command

Jobs here: `web_research`. Use the doer saved in `settings/studio.setup.providers.<job>`; if none is saved, pick with `install/route.py --job <job>` (the first available that fits: paid the user has, then free with a key, then free). One tool per job run, recorded in `blocks.<step>.tools` as `{job, doer, tier, why}`; on two failures step down the chain (`why: "stepped_down: <error>"`) and say so in one line. Org chart and RACI: `../setup/references/tool-org.md`.

## Live updates

If `install/live.py ensure` returned `live: true` in this chat, a newer release is in its `root`: read `<root>/skills/source-analysis/SKILL.md` and follow it instead of this text, and run scripts from `<root>`.
