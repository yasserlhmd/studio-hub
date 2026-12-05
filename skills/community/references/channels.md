# Channels: what Claude can read and send

Platforms change their rules often. Treat this table as the expected case, and confirm at run time: search the connector's tools for the job ("list comments", "reply to comment", "list conversations", "send message", "list mentions"). If a tool is missing or the account lacks the permission, put the channel in `not_reachable` with the reason and use the fallback. Never ask for passwords or tokens.

| Channel | Comments | DMs | Mentions | Send replies | Fallback |
|---|---|---|---|---|---|
| Instagram (professional account) | Read on own posts | Read, if the connection has messaging access | Tagged posts and comment mentions, when available | Comments yes; DMs only within 24 hours of the person's last message | Screenshots; copy the reply and post it in the app |
| Facebook Page | Read on Page posts | Page messages, if the connection has messaging access | Page mentions, when available | Comments yes; messages only within 24 hours of the person's last message | Same |
| Threads | Replies to own posts | None (Threads has no DM API) | Mentions, if the app has mention access | Replies yes | Same |
| YouTube | Read on own videos | None | None | Replies yes | Same |
| TikTok | Usually not available to an unreviewed developer app | None | None | No | Screenshots, `can_send: false` |
| LinkedIn | Personal profile: usually not available; Page: only with community access | None | None | Only where the read works | Screenshots, `can_send: false` |
| X | Needs the paid API | Needs the paid API | Needs the paid API | No by default | Screenshots, `can_send: false` |

Notes:
- The 24-hour window is the platforms' messaging rule. If it has passed, mark the item `failed` with that reason and suggest the user replies in the app.
- Pasted or screenshot items get `source: "pasted"`. Set `can_send: true` only if the channel has a working reply tool and the item has a real `ref`.
- Read only the profile's own posts, conversations and mentions. Never collect data about other accounts.
