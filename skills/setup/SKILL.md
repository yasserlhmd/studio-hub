---
name: setup
description: Content Studio setup: checks connectors, plugins and tools, adds only what is missing, guides linking. Before onboarding, on a missing tool, "check my setup", "connect my accounts", "شنو ناقصني".
---

# Setup: check first, add only what is missing, guide the hard parts

Speed: follow `../studio-hub/references/speed.md` (read once, hub once, write only what changed, no big files as text, parallel calls).

Assume nothing: a new user may have no connectors, no other plugins and no tools on their computer. Content Studio must still work on day one (designs, scripts, post packs, reminders), and get better with each piece the user adds.

Files in this skill's folder:
- `references/requirements.md`: every job, what it needs, the options in order of preference, and the fallback.
- `references/connect-guides.md`: step-by-step guides for the hard parts, in plain words.
- `references/requirements.md` also has the setup order and what each step depends on: follow it when offering missing items, so a step is never offered before the one it needs.

## Step 1: Inventory, silently

Skip this step if `settings/studio.setup.checked_at` is within 7 days and the user did not ask to check again: use the saved result. Otherwise, never ask what you can see. Check, in one pass and with independent checks in the same turn, without telling the user each check:
1. **Claude features in this conversation:** artifact tools (needed for the Studio Hub), scheduled tasks, web search, a code workspace, phone tools (calendar, reminders), the desktop bridge to the user's computer, browser tools. A tool that is only deferred counts as available.
2. **Connectors already connected:** look at the tool names in this session (for example `Composio`, `Windsor`, `Canva`, `Google_Drive`, and any Hugging Face connector). For a connector platform like Composio, list which apps are linked, including the free-key apps `groqcloud` and `kaggle`. For Hugging Face: if its Space tools exist but a test call says "gradio=none", it is the gallery connector: offer guide 7 (custom connector).
3. **Plugins and skills already installed:** look at the skills list. Note any other content or social media plugin. Never install a second copy of Content Studio, and never install a plugin whose job another installed one already does.
4. **The code workspace:** only when a workspace step is next (render, video, captions), run `python3 install/check.py --json` from the plugin folder. It reports Python packages, FFmpeg, and whether the model download hosts are reachable. Install missing Python packages and the Chromium browser in the workspace yourself, quietly, the first time a step needs them (`--install`); this needs no permission and costs nothing.
5. **The user's computer** (only if the desktop bridge is connected): the same check there, with `device_bash`.
6. **Latest version:** run `python3 install/version_check.py`. If `status` is `update`, add an `optional` item "Install the new version for new chats": Customize, Plugins, Check for updates; if it stays old, remove the marketplace and add it again (guide 12). Open chats already switch by themselves with `install/live.py` (off when `settings/studio.live_updates` is false; then set `CS_LIVE=0`).
7. **How Content Studio itself was installed:** read `install` in the same `check.py --json` result.
   - `marketplace`: added from `yasserlhmd/studio-hub`, so new versions can arrive by themselves. Claude can't see the "Sync automatically" switch, so add one `optional` item: "Check that Sync automatically is on" (guide 12, last step).
   - `org`: an organization owner keeps it updated. Nothing to do.
   - `file` (an uploaded `.plugin` file or another catalog): no automatic updates. Add a `missing` item "Automatic updates" with guide 12. Mention it once, after the first useful result, never before the user's first piece.
   - `clone` or `unknown`: say nothing.
8. **App accounts with no API** (ask once, one tap, multi-select): Google Flow (free with a Google account), ChatGPT, Higgsfield. Save names only in the inventory `accounts` (free apps) or `paid` (paid plans); they unlock hand-off routes where Claude writes the prompt and the user makes the file in the app.
9. **Profiles:** which channels each profile wants (from the Studio Hub). Only these channels' setup matters.

## Step 2: Decide, without duplicates

For each job in `references/requirements.md`, pick exactly one provider:
- If one that fits is already connected, use it. If two are connected (for example Composio and Windsor can both read Instagram results), use the first in the table's order and leave the other alone: never read or post the same thing twice.
- If none is connected, the job uses its free fallback (post pack, screenshots, offline tools) until the user adds one.
- Route every job with the chain of command: write the inventory (names only) to a temp file and run `python3 install/route.py --inventory inv.json --all` from the plugin folder; save `providers` in `settings/studio.setup.providers`, the backups in `settings/studio.setup.chain`, and the inventory in `settings/studio.setup.inventory`. Re-route when a connector, key or paid plan changes, after a doer fails twice, or when the last routing is older than 7 days (`references/tool-org.md`).
- Save the choices in `settings/studio.setup.providers` (for example `{"posting": "composio", "results": "composio", "ai_media_free": "hugging_face", "ai_media_paid": "composio"}`), so later steps never pick again.

## Step 3: Offer only what is missing, one tap each

Show one short card, in the user's language. List only what is missing for the channels they use, the most useful first, at most three items at a time:
- **Connectors:** search the connector registry for the missing job and show the connector card (one tap to add). Never suggest a connector that is already connected, or a second one for a job that is covered.
- **Plugins:** none are required. Suggest one only if the user asks for something Content Studio cannot do.
- **Settings only the user can change** (Hugging Face Spaces switch, allowed domains, a professional Instagram account): give the matching guide from `references/connect-guides.md`.
- Everything else that is free and needs no sign-in, install it yourself (Step 1.4).

Say what works already in one line before the list ("You can make and design everything now; posting will use post packs until Instagram is connected."). Never block the user's request on setup: carry on with what they asked, and mention the missing piece once, where it matters.

## Step 4: Guide the hard parts

When the user taps a missing item or says "help me connect Instagram":
1. Open the matching guide in `references/connect-guides.md`. Give one step at a time, with the exact names of the buttons, and wait for "done" before the next.
2. After the last step, check it worked yourself (list the connected accounts, fetch the account's name, or run the check again). Say what you found ("Connected: @handle, a Creator account.").
3. If a check fails, say the likely reason from the guide's "If it doesn't work" list, in one line, and the fix.
4. Link the new account to the right profile (see `../studio-hub/references/profiles.md`).

Use a browser or computer tool to do a step for the user only when they ask, and never type passwords or approve permission screens for them.

## Step 5: Save and show

Write `settings/studio.setup`:
```json
{
  "checked_at": "<iso>",
  "providers": { "posting": "composio", "results": "composio" },
  "items": [
    { "id": "instagram", "label": "Instagram posting", "status": "ok | missing | limited | optional", "note": "@handle, Creator account", "how": ["step", "step"] }
  ]
}
```
`label`, `note` and `how` in the user's language. The Studio Hub shows this as the "Your setup" card on the Profiles tab, with the steps for each missing item.

## Paid boosts (optional)

Free routes come first in every process. Read `references/paid-options.md` before suggesting any paid tool: suggest only when a real trigger happens, ask once with the price and why, never spend without the user's setting or a yes, and keep the free route available. `production/scripts/advisor.py list` shows each process's free route and its one paid option.

## When to run again

- Before onboarding, silently, every time.
- When the studio is opened and the last check is more than 7 days old.
- When any step fails because a tool or connection is missing or expired (an expired sign-in: offer the connector card again, with "reconnect" wording).
- When the user asks.

## Rules

- Never ask for or store passwords, API keys or tokens in the chat or the studio. Keys the user creates (Cloudflare, Hugging Face) go in their own computer's environment or the connector's settings; explain where.
- Never install, connect or pay for anything without the user's tap or yes, except free packages in Claude's own workspace.
- Paid services are never required. When one is the only route (for example X posting through its API costs money per post), say so plainly and keep the free post pack as the default.
- Never use the em-dash character.

## Tools: chain of command

Jobs here: `tool_routing`. Use the doer saved in `settings/studio.setup.providers.<job>`; if none is saved, pick with `install/route.py --job <job>` (the first available that fits: paid the user has, then free with a key, then free). One tool per job run, recorded in `blocks.<step>.tools` as `{job, doer, tier, why}`; on two failures step down the chain (`why: "stepped_down: <error>"`) and say so in one line. Org chart and RACI: `references/tool-org.md`.

## Live updates

If `install/live.py ensure` returned `live: true` in this chat, a newer release is in its `root`: read `<root>/skills/setup/SKILL.md` and follow it instead of this text, and run scripts from `<root>`.
