---
name: qa
description: Content Studio quality gate before posting: specs, caption limits, Arabic text, contrast, alt text, claims, licences, AI and ad labels. After production, "check it", "is it ready", "افحص".
---

# QA gate: produced files to a pass, fix, or block

Output: `blocks.qa` on the brief with a result of `pass`, `pass_with_warnings` or `fail`, every check, and any auto-fixes made. The user sees a short plain-language verdict, never check ids.

In this skill's folder:
- `scripts/qa.py`: the automated checker.
- `references/platform-specs.json`: limits per platform. Update it when a platform rejects something.

## Step 1: Load

Follow the `studio-hub` skill. Load the brief (it must have `blocks.assets.ready = true`) and its brand. Find the production folder (design spec, rendered files, text files). If this is a new session and the folder is gone, ask production to re-render from the saved design spec first.

Save the brief as `brief.json` next to the design spec. Set `status` to `in_qa`.

## Step 2: Visual review (look before the script runs)

Open the preview sheet and every frame that has dense text. Write `visual.json`, one entry per check, each `pass`, `warn` or `fail` with one honest line of detail:
- VIS-1 arabic: letters joined, right-to-left, no reversed or broken words, punctuation on the correct side.
- VIS-2 layout: nothing cut off, overlapping or crowded; line breaks where intended.
- VIS-3 safe zones: on 9:16 frames, no text or key art in the top 250 px or bottom 340 px (app UI covers them).
- VIS-4 brand: colors, fonts and handle match the brand profile on every frame.
- VIS-5 hook: slide or frame 1 readable at thumbnail size.
- VIS-6 sensitivity: nothing that could read as mocking, unsafe, or culturally inappropriate for the audience (add only when relevant).

## Step 3: Run the checker

```
python3 scripts/qa.py --design design.json --brief brief.json --pack out --visual visual.json
```
It writes `qa-report.json` into the pack folder and exits 1 if anything failed.

## Step 4: Gateway

- **pass or pass_with_warnings:** go to step 5.
- **fail:** fix automatically when the fix is mechanical and does not change meaning: re-render with a corrected design (contrast, sizes, safe zones, direction), shorten a hashtag list, remove an em-dash, add missing alt text from the slide content, add the sources line. Then re-run steps 2 and 3. At most 2 automatic rounds.
- Never auto-fix wording of claims, prices, offers, or anything the user wrote. Those go back to the user: explain the issue in one line and offer the corrected wording.
- Still failing after 2 rounds: stop, set status `in_qa`, show the user what is blocking and the one decision needed.

## Step 5: Save and report

1. Save `blocks.qa = { "ran_at", "result", "counts", "checks", "autofixes": [ ... ], "rounds" }`.
2. If fixes changed files, upload the new files to the hub and update `blocks.assets.files`.
3. Set `status` to `awaiting_approval`.
4. Tell the user in at most 3 lines: the verdict ("Ready to post", "Ready, with 2 things to know", or "Needs one decision"), any warnings in plain words, and any fix made. Then go straight into the `publish` skill for the post pack and final approval.

## Rules

- A check that cannot run (missing file, unknown channel) is a `warn`, never a silent pass.
- Never mark a visual check `pass` without having looked at the frames in this session.
- Never use the em-dash character.

## Tools: chain of command

Gate check (fail until fixed): run `python3 install/route.py audit` on the brief with the saved providers; every tool used must be the saved doer or carry `stepped_down`, `fits` or `user_asked`. Also check that each step was done by its RACI owner and that public, paid or personal steps have the Owner's approval.

Jobs here: `quality`. Use the doer saved in `settings/studio.setup.providers.<job>`; if none is saved, pick with `install/route.py --job <job>` (the first available that fits: paid the user has, then free with a key, then free). One tool per job run, recorded in `blocks.<step>.tools` as `{job, doer, tier, why}`; on two failures step down the chain (`why: "stepped_down: <error>"`) and say so in one line. Org chart and RACI: `../setup/references/tool-org.md`.

## Live updates

If `install/live.py ensure` returned `live: true` in this chat, a newer release is in its `root`: read `<root>/skills/qa/SKILL.md` and follow it instead of this text, and run scripts from `<root>`.
