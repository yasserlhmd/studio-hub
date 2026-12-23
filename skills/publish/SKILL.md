---
name: publish
description: Content Studio approval, posting time, post pack, reminder or autopost, then records the live post. After QA, "approve", "schedule it", "remind me to post", "I posted it", "اعتمد", "نزلته".
---

# Approval and posting

Speed: follow `../studio-hub/references/speed.md` (read once, hub once, write only what changed, no big files as text, parallel calls).

Output: an approved brief with a posting time, a per-channel post pack on the Studio Hub (files, captions with copy buttons, alt text, steps), a reminder at the posting time, and, after the user posts, `status: published` with the post links. Free. Claude posts through the user's connected accounts when they allowed it (Step 4); otherwise the user posts from the pack with a reminder (Step 4a).

References in this skill's folder: `references/best-times.md`, `references/buffer.md` (only when a channel is linked through Buffer).

## Step 1: Load

Follow the `studio-hub` skill. Load the brief and brand. Require `blocks.qa.result` of `pass` or `pass_with_warnings` and `status: awaiting_approval`. If QA has not run, run the `qa` skill first.

## Step 2: Build the post pack (before asking for approval)

For each channel in `where_when.channels`, plus each derivative's channel, build one entry:
`{ "channel", "label", "files": [asset file names in posting order], "caption", "alt": [one per image, in order], "steps": [numbered, plain, in the user's language], "extras": [text derivatives such as thread posts] }`
- Files and captions come from `blocks.assets` and `blocks.script`; alt text from the production pack.
- Steps say exactly what to tap, including stickers, alt text, and where to paste the caption. For X, each thread post is its own copy block.
- A channel with no fitting file (for example a feed carousel on Snapchat) is skipped with a one-line note.

Pick a suggested time with `references/best-times.md` unless the brief already has `where_when.slot`.

Save `blocks.publish = { "suggested_slot", "slot": null, "channels": [ ... ], "reminder": null, "posted_at": null, "links": {} }`.

## Step 3: Ask for approval

**Review ahead of time, always.** Nothing is posted without the user seeing the final version and being asked for feedback first, and never at the last minute:
- Review lead: the profile's `review.lead_hours` (else `settings/studio.review.lead_hours`, default 24; the user can set 2 to 72). Plan production backwards so the final files and caption reach the user at least that long before the slot, and set `blocks.publish.review_by` = slot minus the lead.
- Ask for feedback, not just a yes: "Anything to change before it goes out?" with Approve / Changes needed. Apply every change, run QA again, and ask again; repeat until the user approves this exact version.
- Not approved by one hour before the slot: never post. Move the slot to the next best time at least the lead after now, tell the user in one line, and ask again. The same applies to scheduled tasks and autopilot: a post with no approval of its current version never goes out.
- Final heads-up (`review.final_check`, default on): one hour before an automatic post, send one line with the preview and "Reply hold to stop it". On "hold", cancel the scheduled task and set `status: awaiting_approval`.

Show in 4 lines: the preview sheet (send it as a file if not already sent in this conversation), the QA verdict, the suggested time with one short reason, and the options (tap where possible): Approve for that time / Approve and pick another time / Changes needed.

External approver (`guardrails.approval_required` with `who.approver`): before the user's final approval, ask whether the approver already said yes. If not, write a short approval request message for the user to send them (preview sheet + caption + time), and set `blocks.approval.external = "requested"`. Record the approver's answer when the user relays it. Never mark external approval yourself. Optional: an approver page they tap yes on, holding only that brand's waiting posts; see `references/approver-page.md`.

- Approve: set `blocks.approval = { "approved": true, "at": "<iso>", "external": "<status or null>" }`, `where_when.slot` and `blocks.publish.slot` to the chosen time, `status: scheduled`. Then step 4.
- Changes needed: record `blocks.approval.changes_requested` in the user's words. Words or facts go back to `scripting`, look and layout to `production`, then QA again. Status stays `awaiting_approval` until the new version is approved.
- The user may also approve with the "Approve for posting" button on the studio page; when the user next says "continue", treat that as approval at the suggested time unless they name another.

## Step 4: Posting (automatic when allowed)

Images and videos for connectors that need a public link (for example Telegram): never send files as text; render or copy the file in the connector platform's workbench and pass its upload link, or use a link an earlier connector step returned.

**The first hour:** comments are part of the post. Pin the post's specific question as the first comment, and remind the user to answer the first replies within the hour (or draft the replies with `community`, never sent without approval). A two-way conversation is a signal the platforms reward. For a risky experiment on Instagram, suggest a trial reel first (shown to non-followers before followers).

**Connection check a day ahead:** at the review-ahead step (24 hours before the slot), make one read call per channel (for example the account's latest post). If a connection is expired, send the reconnect card then, not at posting time.

**Never post twice:** right before posting, if `blocks.publish.links` already has this channel, or the account's latest posts show this caption or media, record that post and stop. After an unclear result, check the account before any retry.

If posting fails because a connection is missing or expired, run the `setup` skill for that channel (reconnect card or guide), keep the post pack ready, and never retry in a loop.

Read the brief's profile: its `autopilot.post` (else `settings/studio.autopilot.post`) and its own `accounts` (rules in `../studio-hub/references/autopilot.md` and `../studio-hub/references/profiles.md`). Post only from the account linked to this profile for that channel, never from another profile's account; name the profile and the account in every scheduled-task prompt and message.
- `auto` and the channel has an account linked to this profile, and `blocks.approval.approved` is true for the current version: publish at the slot. If the slot is within the next few minutes or already passed by less than 24 hours, publish now; otherwise create a one-time scheduled task at the slot whose prompt publishes this brief (files rebuilt or stored in the connector's storage, caption, alt text per image, crisis check and approval check first, final heads-up one hour before), records `posted_at`, the link and the platform id, and sets the check-ins. Stories that need stickers stay in the post pack for the user.
- Linked through Buffer (`accounts.<channel>.via` is `buffer`): follow `references/buffer.md`; Buffer posts at the slot by itself, and the checks before and after still run.
- `ask`, or no account linked to this profile for the channel: the reminder flow below (client projects: the post pack is ready to send to the client). If the user has never been asked and an account is connected, ask the one consent question from the `onboarding` skill once, then continue.
**Posted means seen live.** An accepted upload is not a post. After each channel, read the post back from the account and check three things: it is public and finished processing, the caption is there, and its Arabic letters and emoji read correctly.
- YouTube: upload with the video's MIME type (`video/mp4`) and read the processing status until it succeeds. "Processing abandoned", a failed status or a missing video means it never went live.
- TikTok draft: it is not posted. Keep that channel as waiting for the user, with the caption to paste, until the account shows it.
- Not live after the check: retry once by another upload method (after the Never post twice check), then tell the user which channel failed and the one thing that fixes it.
Save `blocks.publish.live.<channel>` = `live | waiting_user | failed` with the time checked, and record `links` only for channels that are live.
Then tell the user in one line with the live links, and name any channel that is waiting for them or failed.

Teams that keep a Postiz calendar (optional, free when self-hosted): after approval, also schedule the post there with `scripts/postiz.py`; see `references/postiz.md`.

## Step 4a: Reminder at the posting time (when Claude does not post)

First read `settings/crisis` (only the user switches it; news alone never does). If `active` is true and the brief's motive is sell, engage or inspire (or its tone is playful), do not set a reminder: tell the user in one line that the post is on hold because of crisis mode, keep `status: scheduled`, and set `blocks.publish.on_hold = "crisis"`. When crisis mode ends or the user says to post anyway, remove `on_hold` and continue with this step.


Use the first that is available, and tell the user which one in one line:
1. **Phone calendar** (Claude mobile app device tools): create an event at the slot, 15 minutes long, titled "Post: <topic>", with a 10-minute alert. In the notes put the studio page link and the first caption line.
2. **Scheduled task**: a one-time scheduled task at the slot whose prompt says: open the user's Studio Hub, find brief `<id>`, and send the user a short message that it is time to post, listing the channels in order. Turn on push notification.
3. Neither available: tell the user the time and that the post pack is waiting on the studio page.

Save `blocks.publish.reminder = { "type": "calendar | scheduled_task | none", "ref": "<id or null>", "at": "<slot>" }`.

## Step 4b: Extra formats

For each approved item in `blocks.repurpose.items` without a reminder: add its channels to the post pack (files, the reused or shortened caption, steps), set its own reminder at its slot as in step 4, and save `reminder` on the item.

## Step 5: After posting

If the account is connected, never ask the user whether they posted: look at the account's latest posts, match by caption or time, and record it yourself. Check-ins then run as automatic scheduled tasks that read insights and comments from the connection (`analytics` and `community`); ask for screenshots only when nothing is connected.

When the user says they posted, or taps "Mark as posted" on the studio page:
- Ask once for the post links (optional; they help analytics later).
- Library: `library.py move <slug> --to approval` when the post pack is ready, `--to scheduled --when <slot>` on approval, `--to published --when <posted_at>` once live; captions, alt text and how-to-post go in with `put`.
- Set `status: published`, `blocks.publish.posted_at`, `blocks.publish.links = { "<channel>": "<url>" }`.
- Mark the idea in the backlog as used if it came from one.
- Set two check-ins at 24 hours and 7 days after `posted_at` (or after the slot, if the user has not marked it posted yet), using the same reminder method as step 4. The event notes say which insights screens to screenshot per channel. Save them in `blocks.publish.checkins`.
- If a reminder call times out or its result is unknown, do not repeat it; tell the user it may or may not have been created and offer to add it again once they confirm.
- Say in one line when the check-ins are; at each one the `analytics` skill takes over.
- Say the user can paste or screenshot comments and DMs any time for reply drafts (the `community` skill).

## Rules

- Post for the user only when `autopilot.post` is `auto`, the account belongs to this profile, and this exact version is approved. Never ask for passwords.
- Never change approved content after approval; any change means a new approval.
- Never post anything the user has not reviewed and approved in its final form, ahead of time (Step 3). This holds for autopilot, scheduled tasks, occasions, series and every team member.
- Never use the em-dash character.

## Tools: chain of command

Jobs here: `scheduling`, `posting`. Use the doer saved in `settings/studio.setup.providers.<job>`; if none is saved, pick with `install/route.py --job <job>` (the first available that fits: paid the user has, then free with a key, then free). One tool per job run, recorded in `blocks.<step>.tools` as `{job, doer, tier, why}`; on two failures step down the chain (`why: "stepped_down: <error>"`) and say so in one line. Org chart and RACI: `../setup/references/tool-org.md`.

## Live updates

If `install/live.py ensure` returned `live: true` in this chat, a newer release is in its `root`: read `<root>/skills/publish/SKILL.md` and follow it instead of this text, and run scripts from `<root>`.
