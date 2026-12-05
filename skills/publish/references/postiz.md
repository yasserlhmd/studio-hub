# Postiz calendar (optional)

Only when the user asks for a team calendar or says they use Postiz. Posting works without it.

Postiz is free and open source (AGPL-3.0) when self-hosted; Postiz Cloud is a paid service, so mention its price before suggesting it and prefer self-hosting or nothing.

1. Ask once for the instance's public API base (ends in `/public/v1`; Cloud is `https://api.postiz.com/public/v1`) and an API key from Postiz > Settings > Public API.
2. Never write the key to the Studio Hub, a brief, memory or any file. Pass it only as the `POSTIZ_API_KEY` environment variable of the command. Save only the base URL on the profile: `brands/<id>.postiz.url`.
3. If the workspace cannot reach the instance (network refused), run the `setup` skill's allowed-domains guide for that domain and stop.
4. `python3 scripts/postiz.py integrations` lists connected channels. Channels missing in Postiz are skipped and named; posting for those stays on the normal route.
5. After approval (step 3 of SKILL.md), write the post pack as JSON (`brief_id`, `approved: true`, `slot`, per-channel `caption` and `files`) and run `python3 scripts/postiz.py push pack.json --dry-run` first, then without `--dry-run`.
6. On success set `blocks.publish.postiz = {"scheduled_at": "<iso>", "post_ids": [...]}` and tell the user it is on their Postiz calendar. Results still come from analytics as usual.

Errors come back as one JSON line with `error`; show it in plain words and never retry a rate limit (about 90 posts per hour on self-hosted).
