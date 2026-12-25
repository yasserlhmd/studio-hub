# Profiles: one studio, many identities

A user can work for several identities: their personal account, their business, an organization, or a project they run for someone else (a client, a friend, an event). Each is a **profile**. Profiles are stored as `brands/<id>` (the collection keeps its old name, so nothing breaks), and the user only ever hears the word "profile" (Arabic: «حساب»).

## What a profile holds

Everything in `../onboarding/references/brand-profile.template.json`, plus:

| Field | Meaning |
|---|---|
| `kind` | `personal`, `business`, `client` (a project for someone else) or `organization`. Older profiles have `account_type` instead; read that when `kind` is missing. |
| `status` | `active` (default) or `archived` (hidden from pickers, data kept). |
| `client` | For `client` profiles: `{ name, contact, ends, billing_note }`. |
| `voice` | From the voice lab: `{ "consent": {"name", "relation", "date"}, "sample_asset": "<hub asset>", "notes": { "script word": "spoken spelling" }, "choice": "own" | "narrator" | "converted" | "cloned", "narrator": "man" | "man-deep" | "woman" | "woman-quick" }`. Chosen in one place, `voiceover` step 1. Notes are only the ones the user confirmed. |
| `characters` | From the character lab: `[ { "id", "name", "relation": "self" | "consented" | "original", "consent_note", "refs": ["<hub asset>"], "describe" } ]`. Never shared with another profile. |
| `involve` | How much this person wants to be asked: `ask`, `decide`, an object per area, or empty (still learning). See `choices.md`. |
| `accounts` | The social accounts this profile posts from and reads results from: `{ "<channel>": { "via": "<connector>", "handle": "@x", "account_id": "<id>" } }`. Only accounts listed here are used for this profile. |
| `autopilot` | Settings for this profile only (same keys as `settings/studio.autopilot`). Anything not set here uses the studio defaults. |

The working profile is stored in `settings/studio.active_profile`. Older studios have only `default_brand`: treat it as the active profile and write `active_profile` the first time you touch settings.

## Choosing the profile for a request (intake Step 3)

Stop at the first rule that applies:
1. **The user named one** in this request ("for the bakery", "on my personal account", "for Sara's launch", a handle). If they add "just this once" or the request is clearly a one-off, use it for this brief only. Otherwise also make it the working profile.
2. **The working profile** (`active_profile`), if it exists and is not archived.
3. **Only one live profile exists.**
4. **The topic clearly fits only one profile** (its niche, pillars or client).
5. Otherwise ask one tap question listing the live profiles, the working one first.

**Mismatch guard:** under rule 2, if the topic clearly belongs to a different profile (for example a bakery offer while the working profile is a personal tech account), ask one tap question before creating anything: "This sounds like <other>. Make it for <other> or keep <working>?" Never guess silently between a client's profile and the user's own.

Record how the profile was picked in `trace.assumptions` for rules 2 to 4.

## Remember and say it

- When the studio has two or more live profiles, start the first Content Studio reply of a conversation with one short line: "Working on: <name> (<kind>)." Add "Say 'switch to …' any time" only the first time ever (`settings/studio.profile_hint_shown`).
- Every brief card, post pack, reminder and scheduled-task message names its profile.
- The studio page's "Working on" picker and the chat share the same setting: a switch in either place shows in the other.

## Switching

Phrases: "switch to …", "work on …", "use my business profile", "this is for my client …", «حوّل على …», «اشتغل على حساب …», «هذا لـ …».
1. Find the profile by name, handle, client name or kind ("my business"). If two match, ask one tap question.
2. Write `settings/studio.active_profile`.
3. Confirm in one line, with what is waiting for that profile: "Now working on <name>. 2 things need you there: approve the script for <topic>, film the shot list for <topic>."
4. If no profile matches: offer to create it ("Set up <name> as a new profile? It takes two minutes.") and run `onboarding`.

"Show all" or "all profiles" changes the page view only; it does not clear the working profile.

## Keep profiles apart

- Briefs, ideas, trends, stats and hook memory, answer banks, watch lists and series all carry their profile id. Ideas, trend picks and lessons learned for one profile are never used for another unless the user asks ("use the bakery's winning hooks for my personal account too").
- Brand look, voice, dialect, approver and claims rules come only from the brief's own profile.
- **Posting and reading results use only the profile's own `accounts`.** Never post a profile's content from another profile's account. If the profile has no account for a channel, that channel gets a post pack (for client projects: a pack the user can send to the client).
- When the user connects accounts, match each connected account to a profile by handle. If one is ambiguous, ask once: "Which profile is @handle for?" Older studios: the studio-wide `settings/studio.connections` belong to the default profile only.

## Defaults by kind

| Kind | Defaults that differ from the studio's |
|---|---|
| `personal` | none |
| `business` | `claims_sensitivity` follows the niche; the AI label rule is stricter (see `ai-media`) |
| `client` | `autopilot.post: ask` and `autopilot.replies: draft` until the client agrees in writing; `autopilot.radar: ask`; `autopilot.ai_media: free` unless the user says the client covers costs; approval required with the client as approver; paid AI spend recorded under the profile for billing |
| `organization` | approval required (ask for the approver once) |

## Ending a project

"The project for <client> is finished", "archive <profile>": set `status: archived` and `archived_at`. Cancel its future reminders and scheduled tasks after one confirmation, keep all data, and switch the working profile back to the user's last personal or business profile. "Bring back <profile>": set `status: active`.

## Spend per profile

When a paid route runs (ai-media, ads drafts never spend), add the cost to `settings/studio.ai_budget.spent[<month>]` and to `settings/studio.ai_budget.by_profile[<profile-id>][<month>]`. Per-profile caps go in the profile's own `autopilot` (`ai_cap_usd`).
