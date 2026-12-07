---
name: community
description: Content Studio inbox: comments, DMs and mentions from every channel in one place, replies in the user's style, user approves or ignores, Claude sends approved ones. "check my comments", "inbox", "send replies", "رد على التعليقات".
---

# Community: one inbox, replies in the user's style

Output: `inbox/<brand-id>` in the hub, shown on the page's **Inbox** tab. Every new comment, DM and mention from the profile's channels sits in one list, each with a suggested reply in the user's own style. The user edits, picks another version, approves or ignores. Claude posts only what the user approved. Free: no inbox service; reading and posting go through the connections the user already has.

References in this skill's folder:
- `references/reply-rules.md`: categories, tone, escalation, what never to say.
- `references/channels.md`: what each channel lets Claude read and send, and the fallback.
- `references/reply-style.md`: how to learn and keep the user's reply style.

Triggers: "check my comments", "inbox", "any new messages", "reply to these", "send replies", "شيك على التعليقات", "أرسل الردود". Also run Step 1 at every check-in when the profile has a connected channel.

## Step 1: Collect

1. Work on the active profile (`settings/studio.active_profile`) unless the user names another. Use only that profile's own connections (`settings/studio.connections`, rules in `../studio-hub/references/autopilot.md`).
2. For each connected channel, follow `references/channels.md`: find the tools for it at run time (search the connector's tools by plain words such as "list comments on my posts", "list conversations", "reply to comment"), then fetch what is new since `inbox/<brand-id>.checked_at`, or the last 7 days on the first run. Comments on the profile's recent posts, DMs, and mentions or tags.
3. A channel with no connection or no read tool goes in `not_reachable` with a short reason. Never ask for passwords or tokens, and never look for workarounds. The user can paste text or screenshots in chat; add those items with `source: "pasted"` and `can_send: false` unless a send tool exists for that channel.
4. Read only what the API or the screenshot shows. Never look people up. Keep the handle as shown.
5. Skip messages already in the inbox (same `channel` and `ref`), messages written by the profile's own account, and threads where the user already replied after the message.

## Step 2: Sort

Give each message one category from `references/reply-rules.md` and a `priority`: `now` (orders, complaints, sensitive, misinformation spreading), `today`, or `optional`. Link it to a brief when it is about a post the studio made (`context` = the post's topic in a few words).

## Step 3: Draft in the user's style

1. Read `brands/<brand-id>.reply_style` (see `references/reply-style.md`) and `faq/<brand-id>` first. If there is no style yet, learn it now from the user's own past replies on their connected channels, then save it.
2. For each message that deserves a reply, write `reply` (the best one) and up to two `alts` that differ in a useful way (shorter, warmer, or moves to DM). Same language as the message; Arabic in the profile's dialect, matching the user's own words, greetings, emoji habit and length.
3. Facts come only from the profile, the answer bank, and the linked brief's verified claims. Never invent prices, hours, stock, delivery areas, medical advice or promises. If a fact is missing, write a holding reply and set `needs_user` to the question.
4. Spam or abuse: no reply; set `category: "spam or abuse"` and suggest hide or block in chat (Claude never hides or blocks).
5. Sensitive (distress, self-harm, threats, harassment, privacy, a child sharing personal details): no reply draft. Set `flag` to the reason. Tell the user in chat first; suggest a private message and, for anyone at risk, local emergency or support resources.

## Step 4: Save and show

Write the full doc (read it first, keep older items, append new ones; keep at most 300 items, dropping the oldest `sent` and `ignored` first):

```
inbox/<brand-id> = { "brand", "checked_at", "channels_checked": ["instagram", ...],
  "not_reachable": [ { "channel", "reason" } ],
  "items": [ { "id", "channel", "kind": "comment | dm | mention | review", "ref": "<platform id of the message>", "thread": "<post or conversation id>",
               "from", "text", "at", "url": "<https link or null>", "context", "category", "priority",
               "reply", "alts": [], "needs_user": null, "flag": null, "can_send": true, "source": "api | pasted",
               "status": "new | approved | ignored | sent | failed", "reply_final", "edited", "approved_at", "sent_at", "error" } ] }
```

In chat, say in one or two lines: how many new items per channel, any flags first, any questions only the user can answer, and "open the Inbox tab to approve, or tell me which to send". The user can also approve in chat ("send 1, 3 and 4", "send all except the DM"); write those as `approved` with `reply_final` before sending.

## Step 5: Send (only what the user approved)

When the user says "send replies", "send them", "أرسل الردود", or "continue" with approved items waiting:
1. Read `inbox/<brand-id>`. Take only items with `status: "approved"` and `can_send` not false. Never send `new`, `ignored` or flagged items.
2. Post each `reply_final` through the channel's reply tool as a reply to `ref` (comments and mentions) or into `thread` (DMs). One by one; stop the batch if the platform reports a rate limit and say when to retry.
3. Read back the result. Success: `status: "sent"`, `sent_at`. Error: `status: "failed"`, `error` in plain words (for example "Instagram only allows a reply within 24 hours of their last message").
4. Report in one line: sent, failed, and why.

Autopilot exception: if the profile's `autopilot.replies` is `send`, simple positive comments (thanks, emoji, a question answered word for word by the answer bank) may be sent without approval. Anything flagged, negative, medical, legal, about money, a DM, or from an account that looks like a minor always waits for approval.

After the first successful send on a channel, set `settings/studio.send_routes` for it so the hub's **Send now** button posts approved replies with the user's own connector (steps in `../studio-hub/references/claude-features.md`). The page's **New version** button redrafts in `reply_style` on the user's tap.

## Step 6: Learn

- Approved items with `edited: true` are the best signal: update `reply_style` from them (`references/reply-style.md`).
- When the user confirms an answer to a new recurring question ("yes, we deliver to Jahra"), save it to `faq/<brand-id>`: `{ "brand", "items": [ { "q", "a", "source": "user | brief:<id>", "updated" } ] }`.

## Rules

- Claude posts a reply only after the user approved that exact text (or under the autopilot exception above). Never like, hide, block, delete or follow on the user's behalf.
- Never argue, never disclose private details, never reply to a minor about anything beyond the content itself.
- Never put a token, key or password in chat or in the hub.
- Never use the em-dash character.

## Tools: chain of command

Jobs here: `inbox_read`, `inbox_send`. Use the doer saved in `settings/studio.setup.providers.<job>`; if none is saved, pick with `install/route.py --job <job>` (the first available that fits: paid the user has, then free with a key, then free). One tool per job run, recorded in `blocks.<step>.tools` as `{job, doer, tier, why}`; on two failures step down the chain (`why: "stepped_down: <error>"`) and say so in one line. Org chart and RACI: `../setup/references/tool-org.md`.

## Live updates

If `install/live.py ensure` returned `live: true` in this chat, a newer release is in its `root`: read `<root>/skills/community/SKILL.md` and follow it instead of this text, and run scripts from `<root>`.
