---
name: scripting
description: Content Studio research, fact-check and script, on-screen text, captions and alt text for a brief, then approval. "write the script", "write the captions", "اكتب السكربت".
---

# Research + Scripting: confirmed brief to approved script

Speed: follow `../studio-hub/references/speed.md` (read once, hub once, write only what changed, no big files as text, parallel calls).

Output: `blocks.research` and `blocks.script` on the brief, approved by the user. Never show JSON or field names. Never invent a fact, number, quote, study or source.

References in this skill's folder:
- `references/research.md`: source tiers, claim statuses, how to handle each.
- `references/structures.md`: hook formulas and the structure for every format subtype.
- `references/captions.md`: per-channel caption rules and limits.
- `references/dialect.md`: writing in Kuwaiti, Gulf and MSA Arabic; bilingual rules.
Brief structure: `../intake/references/brief.schema.json`.

## Step 1: Load

Follow the `studio-hub` skill. Load the brief (status `confirmed`) and its brand. If several briefs are confirmed, take the one the user named, else the oldest. Set the brief's `status` to `scripting`.

If the brief came in as a remix (it has `inputs.source_material` of kind link or file and no approved `blocks.source_analysis`), run the `source-analysis` skill first. When `blocks.source_analysis` exists, follow its plan: keep, change, add and drop exactly as approved, apply its rights verdict, and include its credit line.

## Step 2: Research

1. List every claim the content will need: the brief's `inputs.facts_to_verify`, the idea's evidence, and every fact the outline will state (numbers, study results, dates, prices, names, how-to steps that could cause harm if wrong).
2. Classify each claim with `references/research.md` and verify it: web search, then open the best source and read the relevant part. Prefer the primary source (journal, official body, company page) over news about it.
3. Record each claim as: `{ "claim", "status": "verified | corrected | user_supplied | unverified | dropped", "source_title", "url", "published", "note" }`. `note` is your own paraphrase of what the source supports, never a copied passage.
4. Rules:
   - `unverified` health, nutrition, medical, safety, legal or money claims are dropped or rewritten into something the sources do support. Never soften a dropped claim into a hint.
   - Observational studies support "linked to" or "associated with", never "causes" or "prevents".
   - Prices, offers, dates and product facts from the user are `user_supplied`: keep them, and list them for the user to double-check at approval.
   - Note the date of every source; prefer the last 3 years for anything that changes.
5. Save `blocks.research = { "claims": [...], "ran_at": "<iso>" }`.

## Step 3: Outline

Pick the structure for the brief's `format.subtype` from `references/structures.md`. Write the hook first: 3 options in different styles, ideally including one of the brand's winning hook styles from `stats/<brand-id>.hook_styles.winning` (put it first) and avoiding its `weak` styles unless testing them on purpose. Keep all 3 when effort is `premium` or the user wants a hook test. Then the body beats, then the CTA from `why.cta`. Every factual beat must map to a `verified`, `corrected` or `user_supplied` claim.

## Step 4: Write

Write in the brand's language, dialect and tone, following `references/dialect.md`:
- The hero piece, in the shape for its subtype (slides, beats, frames, posts, or deck/PDF outline; see `structures.md`).
- One short version of each derivative in `format.derivatives`.
- Captions for every channel in `where_when.channels` (and each derivative's channel), following `references/captions.md`.
- Alt text for every image or slide, in the content's language, describing what is shown and any text on it.
- A sources line when any claim is used: on the last slide or frame for carousels and videos, and in the first comment or caption for posts. Short form: publication, year.
- Respect `guardrails.must_include` and `must_avoid`.
- **Built to be watched, sent and saved** (`../director/references/viral-science.md`). Write the piece as a beat map in `beats.json`:
  - the hook: the point or the problem in 12 words or fewer, toward "you", no greeting, nothing answered yet;
  - a re-hook every 5 to 8 seconds;
  - one emotional turn, and the strongest moment in the last third;
  - an ending that leads back to the start.
  - Fill `share` (who a viewer would send it to, and why), `save` for carousels and teaching pieces, a specific `comment` question, and a high-arousal `emotion` (awe, amusement, surprise, curiosity, inspiration).
  - Run `../director/scripts/viral.py beats.json --platform <channel> --format <reel|carousel|post> --out viral.json` and rewrite until it says `strong` or `ok`. Every hook is paid off: no clickbait.
- Never use the em-dash character.

## Step 5: Self-check (silent)

Run `../qa/scripts/natural.py script.txt caption.txt --dialect <profile dialect>` and rewrite every line it flags the way the user talks (stock phrases, essay connectors, "not just X, but Y", formal Arabic in a dialect post). Then check, fix, and continue:
- Every fact traces to a claim with an allowed status.
- Hook is in the first slide, first frame, or first 2 seconds, and makes a promise the body keeps.
- Lengths fit `structures.md` and `captions.md` limits (count characters for X and Threads).
- Dialect is consistent from start to end; numbers use one digit style throughout.
- CTA present and matches the motive.
- Alt text on every visual. Sources line present if any claim is used.

## Step 6: Present for approval

Show a compact preview in the user's language:
1. The hook (and the other 2 options, numbered, if premium).
2. The hero script in a short list (one line per slide, beat or frame).
3. Instagram caption first line plus length; other channels as one line each.
4. Fact check: count of verified claims, plus every `corrected`, `user_supplied` and `dropped` item in plain words.

Then options: Approve / Change the hook / Edit something / Rewrite.
- Approve: set `blocks.script.approved = true`, `approved_at`, keep status `scripting`, increase `version`, save. Then continue: when `format.source` is `real` or `mixed`, go straight into the `shotlist` skill; otherwise go straight into the `production` skill.
- Edit or change: apply, show only what changed, ask again.
- No reply: save the script unapproved; the brief stays in `scripting` and shows on the studio page.

For long scripts, reports or anything the user wants to mark up, also put the script in a **Docs** artifact (through the Claude Docs connector) and link it as `blocks.script.artifact_url`; comments there are feedback, approval still happens in chat or on the hub (`../studio-hub/references/claude-features.md`).

## Saving the script

`blocks.script`:
```
{
  "language": "ar | en | ar+en",
  "hooks": ["chosen hook", "alt 1", "alt 2"],
  "hook_styles": ["myth_flip", "question", "number"],
  "hook_test": null,
  "hero": { "subtype": "...", "duration_s": null, "slides": [], "beats": [], "frames": [], "posts": [], "outline": [] },
  "derivatives": [ { "subtype": "...", "channel": "...", "slides|beats|frames|posts": [] } ],
  "captions": [ { "channel": "...", "text": "...", "hashtags": [], "chars": 0 } ],
  "first_comment": null,
  "sources_line": "...",
  "notes_for_production": "fonts, colors, pacing, music mood, what to film",
  "approved": false,
  "written_at": "<iso>"
}
```
Shapes inside `slides`, `beats`, `frames`, `posts` and `outline` are defined in `references/structures.md`. Use only the arrays the subtype needs.

## Tools: chain of command

Jobs here: `web_research`, `writing`, `documents`. Use the doer saved in `settings/studio.setup.providers.<job>`; if none is saved, pick with `install/route.py --job <job>` (the first available that fits: paid the user has, then free with a key, then free). One tool per job run, recorded in `blocks.<step>.tools` as `{job, doer, tier, why}`; on two failures step down the chain (`why: "stepped_down: <error>"`) and say so in one line. Org chart and RACI: `../setup/references/tool-org.md`.

## Live updates

If `install/live.py ensure` returned `live: true` in this chat, a newer release is in its `root`: read `<root>/skills/scripting/SKILL.md` and follow it instead of this text, and run scripts from `<root>`.
