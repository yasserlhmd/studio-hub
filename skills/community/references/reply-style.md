# Reply style: sounding like the user

Stored on the profile: `brands/<brand-id>.reply_style = { "examples": [ { "to", "reply", "channel" } ], "notes": [], "learned_at", "source": "past_replies | edits | pasted" }`.

## Learn (first run, then keep it fresh)

1. Collect up to 20 of the user's own recent replies from the profile's connected channels (replies written by the profile's account). If none are reachable, ask once for 3 to 5 replies they like, pasted in chat, or skip and use the profile tone.
2. Write short `notes` from what is actually there, for example: greeting used ("هلا", "حياك"), how they address people (name, "يا الغالي", none), length (one line or more), emoji habit (none, one at the end), dialect words they repeat, sign-off, how they move a buyer to DM or link. Describe patterns; do not judge them.
3. Keep at most 12 `examples`: the clearest and most varied. Never store private details from DMs: replace names, phone numbers, addresses and order details with placeholders.

## Use

- Match the notes first, then the profile's `tone`. The user's own habits win over the default templates in `reply-rules.md`, except the "Never" list, which always applies.
- Keep the user's dialect even when the message is in another dialect; reply in English only to English messages.

## Update

- Every approved item with `edited: true` shows what the user wanted. When three or more edits point the same way (shorter, no emoji, a different greeting), update `notes` and swap in the edited reply as an example.
- If the user says "this does not sound like me", ask what to change in one question, update the notes, and redraft the open items.
