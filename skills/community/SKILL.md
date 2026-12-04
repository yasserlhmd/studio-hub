---
name: community
description: Drafts replies to comments, DMs and mentions for Content Studio in the brand's voice and dialect, sorts them by what they need, flags anything sensitive, and keeps a reusable answer bank per brand. Used after a post is live and when the user pastes or screenshots comments or messages, or says "reply to these", "draft replies", "answer the DMs", "رد على التعليقات", "شنو أرد".
---

# Community: comments and DMs to ready replies

Output: `blocks.community` on the brief (or `inbox/<brand-id>-<date>` in the hub for DMs not tied to a post) with every message sorted, a reply drafted, and anything risky flagged. The user copies and sends replies themselves; nothing is posted automatically. Free: no inbox service.

Reference in this skill's folder: `references/reply-rules.md` (categories, tone, escalation, what never to say).

## Step 1: Collect

Connected account: fetch new comments on the brand's recent posts yourself at every check-in and whenever the user says "comments" or "replies". Otherwise accept pasted text or screenshots of comments, DMs, mentions or reviews. Read only what is visible. Match each to a brief when it is about a specific post (by the user's words, the screenshot, or the caption). Keep the commenter's handle only if visible; never look people up.

## Step 2: Sort

Give each message one category from `references/reply-rules.md`: question, order or lead, praise, feedback, criticism, misinformation, collab or business, spam or abuse, sensitive. Mark `priority`: `now` (orders, complaints, sensitive, misinformation spreading), `today`, or `optional`.

## Step 3: Draft

For each message that deserves a reply, write one reply:
- In the commenter's language; Arabic in the brand's dialect.
- Short: one or two sentences for comments; DMs can be longer.
- Use facts only from the brief's verified claims, the brand profile, and the answer bank. Never invent prices, opening hours, stock, medical advice or promises.
- Questions you cannot answer from those sources: draft a holding reply and list the question for the user.
- Health, safety or legal questions: general, sourced information only, plus "talk to your doctor" where a condition is involved.
- Misinformation: correct politely with the verified source; never mock.
- Spam or abuse: no reply; suggest hide, delete or block.
- Sensitive (distress, self-harm, threats, harassment, privacy): do not draft a public reply. Flag it at the top for the user, suggest moving to a private message, and for anyone at risk suggest local emergency or support resources.

## Step 4: Answer bank

When the user confirms an answer to a new recurring question ("yes, we deliver to Jahra"), save it to `faq/<brand-id>` in the hub: `{ "brand", "items": [ { "q", "a", "source": "user | brief:<id>", "updated" } ] }`. Read the bank first on every run.

## Step 4b: Sending (autopilot)

The profile's `autopilot.replies` (else `settings/studio.autopilot.replies`), replying only from that profile's own account: `draft` (default) leaves drafts on the card; the user can say "send them" to post all non-flagged drafts through the connection in one go. `send`: post replies yourself only for simple, positive comments (thanks, emoji, questions answered word for word by the answer bank). Anything flagged, negative, medical, legal, about money, or from an account that looks like a minor is never sent automatically.

## Step 5: Save and show

Save `blocks.community = { "runs": [ { "at", "items": [ { "from", "text", "category", "priority", "reply", "needs_user": "<question or null>", "flag": "<reason or null>" } ] } ] }` (append runs; read and write the full array).

Show the user, in this order: flags (if any), questions only they can answer, then replies grouped by priority, each with a copy-ready reply. On the studio page every reply has a Copy button.

## Rules

- Never post, like, hide or block on the user's behalf.
- Never argue, never disclose private details, never reply to a minor about anything beyond the content itself.
- Never use the em-dash character.
