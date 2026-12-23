# Posting through Buffer

Use this when the Buffer connector is connected and the profile links a Buffer channel (`accounts.<channel>.via: "buffer"`, `account_id`: the Buffer channel id). Its free plan holds 3 channels with 10 waiting posts each, and publishes TikTok videos publicly, which the user's own TikTok app cannot. Not connected: setup guide 13, offered only when the user wants automatic posting on a channel nothing else covers.

**One route per channel.** A channel already linked through another connector stays there. Buffer takes TikTok, X, Pinterest, and any channel the user linked only in Buffer. Never send the same channel by both.

## 1. Read, once per run

`get_account` (organization and time zone), `list_channels`, then `list_posts` for the linked channels with status `draft`, `needs_approval`, `scheduled`, `sending` and `sent` (last 7 days only). Page through all waiting posts. Pinterest: `get_channel` gives the board ids. If the account has several organizations, use the one holding the linked channels, or ask.

## 2. Plan

Write the pack as JSON (format at the top of `scripts/buffer_post.py`): `approved` is true only when `blocks.approval.approved` is true for this exact version, `on_hold` from step 4a, `accounts` from this profile only, `ai_generated` true when a realistic picture, video or voice in the piece was made with AI. Then:

`python3 scripts/buffer_post.py plan pack.json` (add `--queue-limit 0` on a paid Buffer plan)

It refuses unapproved, held or late posts, and skips a channel that would fail, repeat a post or pass the free queue, each with the reason. Never build `create_post` by hand around a refusal. A skipped channel goes to the post pack.

## 3. Upload the files in `uploads`

Use the first that works:
1. `upload_client_file` with the file from this chat (up to 100 MB).
2. `upload_asset` with `file` (name and size), then one PUT of the bytes to the address it returns. Send only to `uploads.buffer.com`. Blocked: setup guide 13, last part.
3. `upload_asset` with a public https `url` (needed above 100 MB, up to 1 GB).

Read `list_assets` until each is `ready` (wait 5 seconds, then longer). `failed`: upload once more another way, then stop. Put the ids in `assets` and run `plan` again. Unused uploads are deleted after 7 days, so upload only after approval.

## 4. Schedule

When `ready` is true, call `create_post` once per entry with the arguments given. If the connector shows other field names, follow its schema and keep the values. An answer that carries a message instead of a post is a failure, even when the call itself worked. After an unclear answer, run `list_posts` before anything else.

Save `blocks.publish.buffer.<channel> = {"post_id", "due_at"}` and tell the user the time in one line.

Buffer posts at the slot by itself, so it does not know about holds. Create two scheduled tasks:
- **One hour before:** the final heads-up, and check `settings/crisis` and the approval again. Hold, crisis mode or a changed caption: `edit_post` with `saveToDraft: true`, confirm the status is `draft`, then set `on_hold`. Never delete the post.
- **15 minutes after:** step 5.

When the user turns on crisis mode, move every waiting Buffer post it covers to draft in the same turn. When it ends, ask for a new time.

## 5. Prove it is live

`get_post`, then `python3 scripts/buffer_post.py verify post.json --caption "<approved caption>"`. "Sent" is Buffer's word, not proof: open the link, or read the account another way, and check the caption. Then save `blocks.publish.live.<channel>` as in step 4 of the skill. If the link cannot be opened from here, give it to the user and ask for one look; until then the channel is `waiting_user`.

- `failed`: say the reason Buffer gives in plain words with the one fix. Reconnecting a channel happens in Buffer.
- Still sending after 30 minutes: tell the user, never post again on your own.

## Limits

- Free plan: 150 requests in 15 minutes, 600 a day, about 3,000 in 30 days with 3 channels; results for the last 31 days. On a 429, wait as long as it says.
- A Buffer account can connect at most 8 different accounts per network over its lifetime: warn before switching accounts.
- A personal Instagram account cannot post by itself through Buffer; it only gets reminders. Stickers stay in the post pack.
- X's 280 character limit applies to accounts without X Premium.

Source: developers.buffer.com and support.buffer.com, December 2026.
