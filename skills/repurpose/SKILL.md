---
name: repurpose
description: Content Studio one piece into more formats and channels by re-rendering, not cropping. "make it a reel too", "repurpose", "for LinkedIn", "حوله ريل", "سوّ منه نسخ".
---

# Repurpose: one hero piece to many formats

Output: extra files in each target format, each QA-checked and approved on its own, saved under `blocks.repurpose.items` on the brief and shown on the Studio Hub. The approved hero is never changed.

In this skill's folder:
- `references/matrix.md`: which source formats become which targets, and how.
- `scripts/repurpose.py`: re-renders a design spec into reel frames, reel video, square, landscape and PDF.

## Step 1: Decide targets

Targets come from, in order: what the user asked; the brief's `format.derivatives` that production has not made yet; then the matrix for the brief's channels. Offer at most 3 new targets the user did not ask for, as tap options. Skip any target for a channel the brand does not use.

## Step 2: Make them

- From a design spec (carousels, posts, stories): run
  `python3 scripts/repurpose.py --design <production design.json> --from <set name> --targets <list> --out <folder> [--seconds 2.8] [--music <file>]`
  Use `--seconds` 2.5 to 3.5 so each frame can be read. Add `--music` only for a track the user supplied or one with a clear free license; otherwise leave it silent and tell the user to add a sound in the app (Instagram and TikTok offer licensed music for free).
- From a video made with `assemble.py`: cover still (already written), 3 to 5 key-frame stills with the beat's on-screen text for a carousel (`render.py` with `photo` backgrounds), a 1:1 version for X (`assemble.py` with a square canvas).
- Text targets (thread from carousel, carousel from thread, LinkedIn post): write them with the `scripting` rules and the same verified claims only; no new claims.
- Look at the preview sheet or check frames of every new file before QA.

## Step 3: QA each target

Run the `qa` skill on the new files (its checker handles reel frames and MP4s). Fix and re-run as QA says.

## Step 4: Save and ask

1. Upload the files to the Studio Hub.
2. Append to `blocks.repurpose.items`: `{ "id", "label", "from", "target", "channels", "files": [ { "name", "w", "h", "asset_id" } ], "qa": { "result", "counts", "warnings" }, "suggested_slot", "approved": false }`. Arrays replace on write, so read the brief and write back the full list.
3. Suggest a slot at least 2 days after the hero for the same channel (a fresh post reaches people who missed the first one), using `publish/references/best-times.md`.
4. Approval: when the profile's `autopilot.extras` (else `settings/studio.autopilot.extras`) is `with_parent` (default) and the parent piece is approved, mark each item approved with `approved_by: "default (same approved content)"` and hand it to `publish` for its slot; the user can skip any item on the studio page. With `ask`, request approval per item (chat or the "Approve this format" button).

## Rules

- Never crop text-bearing designs to a new ratio; always re-render.
- Keep the same words, claims and sources as the approved hero. Shortening is fine; adding is a new script.
- Never use the em-dash character.

## Tools: chain of command

Jobs here: `captions`, `motion`, `stills`, `translation`. Use the doer saved in `settings/studio.setup.providers.<job>`; if none is saved, pick with `install/route.py --job <job>` (the first available that fits: paid the user has, then free with a key, then free). One tool per job run, recorded in `blocks.<step>.tools` as `{job, doer, tier, why}`; on two failures step down the chain (`why: "stepped_down: <error>"`) and say so in one line. Org chart and RACI: `../setup/references/tool-org.md`.

## Live updates

If `install/live.py ensure` returned `live: true` in this chat, a newer release is in its `root`: read `<root>/skills/repurpose/SKILL.md` and follow it instead of this text, and run scripts from `<root>`.
