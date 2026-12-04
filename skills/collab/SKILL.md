---
name: collab
description: Writes clear, fair briefs for content made with or by other people for Content Studio, such as an influencer collab, a customer or staff video (UGC), a guest on a podcast or reel, or a partner brand, with the brand rules, deliverables, disclosure, usage rights, timeline and a ready-to-send message, and tracks what comes back. Used when the user says "collab with", "send a brief to", "UGC", "customer video", "influencer", "تعاون مع", "إعلان مع مؤثر", "فيديو من زبون".
---

# Collab and UGC: content with other people, done right

Output: a collab brief on the brief card (`blocks.collab`), a one-page partner brief (PDF from the `production` skill's document tool, or plain text for chat apps), a message ready to send in the user's language, and a checklist that tracks consent, disclosure and files received. Free. Nothing is sent by Claude; the user sends it.

Reference: `references/collab-rules.md` (disclosure rules by platform, local advertising law by region, rights and consent wording, payment and gifting notes).

## Step 1: Who and what

From the request and the brief (run `intake` first if there is none), settle the following. Ask only what is missing, using tap choices where possible:
- **Type:**
  - creator collab (paid, gifted or barter)
  - UGC from a customer
  - staff or team video
  - guest appearance
  - partner brand co-post
- **Partner:** handle and how they are known to the user. Never research a private person beyond what the user says.
- **Deliverables:** format preset, how many, length, aspect, raw files or edited, and whether the brand edits it. Captions on or off.
- **Where it posts:** the partner's account, the brand's, or both (an Instagram collab post shows on both profiles).
- **Money and product:** amount or gift. Record it only as the user states it. Never suggest a rate as fact.

## Step 2: Write the partner brief (one page)

1. Goal in one line, and the one message.
2. Must say and must show: the key points, product name spelled exactly, price only if user-supplied.
3. Must not say or show: the brand's `must_avoid` list, competitor names, health claims beyond the verified ones, anything sensitive (`community` reply rules apply).
4. Style: 3 example hooks in the brand's dialect (the partner may use their own words), look notes, music rule (platform library only).
5. Filming tips from the `shotlist` filming guide: vertical, light, sound, 2 takes.
6. Disclosure: exactly how to label it on each platform (paid partnership label, "إعلان" or "#ad" at the start of the caption). See the reference.
7. Usage rights: where and for how long the brand may reuse the content (organic, ads, how many months), and whether whitelisting or ads from the partner's handle are included. Default: organic reuse for 12 months, no ads without a new agreement.
8. Timeline: draft date, feedback round (one), posting date.
9. Files: how to send (original quality, no screen recordings).

## Step 3: Consent and fairness

- **People in UGC and staff videos:** get written consent to post, using the short consent text in the reference.
- **Under 18s:** need a parent's consent. Avoid featuring them in ads.
- **Customers:** never imply payment or a gift was not given when it was.
- **Reviews and testimonials:** only real ones, in the person's own words. Never write a fake review or put words in a real person's mouth.

## Step 4: Message and tracking

Write the outreach or brief message in the partner's language, polite and short, with the brief attached. Save to the brief:

```
blocks.collab = { "type", "partner": { "handle", "name" }, "deliverables": [ ... ], "pay": { "kind": "paid | gifted | barter | none", "amount": null },
  "disclosure": "...", "rights": { "organic_months", "ads": false }, "timeline": { "draft", "post" },
  "checklist": { "brief_sent": false, "consent": false, "draft_received": false, "approved": false, "disclosure_checked": false, "posted": false } }
```

When files come back:
1. Run `shotlist` checks on the clips, and `captions` if there is speech.
2. Run `qa`. Add a disclosure check: the label or tag must appear on the post.
3. Then continue with `publish` as usual.

## Rules

- Disclose every paid, gifted or barter collab. No exceptions, including for friends.
- The partner's own voice is the point: guide, don't script word for word (except legal lines and product facts).
- Never use the em-dash character.
