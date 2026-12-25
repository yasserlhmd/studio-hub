---
name: onboarding
description: Content Studio profile setup (personal, business, client, organization) by short interview. First use, "set up my brand", "add a new profile", "update my brand", "عرّف حسابي", "أضف حساب جديد".
---

# Onboarding: set up a brand profile

Goal: a complete brand profile in about two minutes, with at most 3 rounds of questions. The user is not technical. Never mention files, JSON, ids or fields.

## Before starting

0. Run the `setup` skill's inventory silently (Steps 1 and 2): what Claude features, connectors and tools the user already has. Do not show anything yet.
1. Follow the `studio-hub` skill to find the user's hub. If none exists, create it.
2. List existing brands. If the user wants to change one, skip to "Editing a brand".
3. Match the user's language: if they write in Arabic, interview in Arabic in their dialect; otherwise English.

## Round 1: the basics (one message, tap-to-answer where possible)

Ask together, with options the user can tap:
- Profile type: Personal / Business / A project for someone else (client, friend, event) / Organization. Save it as `kind` (`personal`, `business`, `client`, `organization`).
- Main language: Arabic / English / Both
- If Arabic: dialect: MSA (فصحى) / Gulf (for example Kuwaiti, Saudi, Emirati) / Egyptian / Levantine / Maghrebi
- Channels (multi-select): Instagram, TikTok, X, Threads, YouTube, LinkedIn, Facebook, Snapchat

Then ask in plain text, in the same message: "What's the account's name or handle, and what is it about, in one line?"

## Round 2: voice and audience (one message)

Ask with tap options plus free text:
- Tone (pick up to 3): Friendly, Educational, Formal, Funny, Inspiring, Bold, Calm, Premium
- Who it's for: offer 4 to 6 audience options inferred from Round 1, multi-select
- "Anything you never want to say or show?" (free text, optional)
- "How do you like to work?" Show me a few options and I pick (`ask`) / Do it all, I only see the result before it is posted (`decide`) / Start, and learn what I like (leave empty). Save it as `involve`; what it means: `../studio-hub/references/choices.md`.

## Round 3: look (one message)

- "Do you have brand colors or a logo? Send them, paste color codes, or describe the vibe."
- If the user has nothing, propose 3 ready palettes that fit the niche (5 colors each: primary, secondary, accent, background, text) and let them tap one. Check text/background contrast is at least 4.5:1. Show the options as colour swatches, never as hex codes alone: draw them inline where the chat can show a visual (a row of five swatches plus a small sample post per palette), otherwise render one PNG with all options and send it, then ask for the pick.
- Fonts: do not ask. Default to IBM Plex Sans Arabic + IBM Plex Sans. For a premium or formal tone use Noto Naskh Arabic + Noto Serif. For a playful tone use Tajawal + Poppins. All are free, open fonts.
- If a logo image is shared, keep it in the conversation and note `logo: "shared in chat"`; logo storage comes in a later version.

## Fill the rest silently

Using the template at `references/brand-profile.template.json` in this skill's folder:
- `id`: lowercase slug from the name (letters, digits, hyphens), unique among the user's brands.
- `pillars`: propose 3 to 5 from the niche.
- `cta_defaults`: write in the brand's language and dialect.
- `core_hashtags`: 3 to 5, in the brand's language.
- `claims_sensitivity`: `high` when the niche touches health, nutrition, fitness, medicine, safety, finance or law; otherwise `normal`.
- `approval.required`: true for Organization and client profiles; ask for the approver's name only in those cases (one short follow-up).
- Client projects: in the same follow-up ask who it is for and, optionally, when the project ends; save `client.name` and `client.ends`, and the client-project defaults from `../studio-hub/references/profiles.md`. The look and voice are the client's, not the user's.
- `status`: `active`.
- `timezone` and `region`: from the user's location if known (device location or what they said); otherwise ask once in round 1 ("Which country is your audience mainly in?") and use that country's main timezone. Region-specific defaults (posting times, moments, local advertising rules) follow `region`.
- `posting_goal_per_week`: ask only if the user mentions a target; otherwise 3. The studio page tracks progress against it.

## Confirm and save

1. Show a short profile card: name, handle, language and dialect, tone, audience, channels, pillars, colors (as swatches with hex), fonts, approval.
2. Ask for one confirmation: "Save this?" with options Save / Change something.
3. On Save, write the profile to the hub and make it the working profile (`settings/studio.active_profile`; for the first profile also `default_brand`). Say in the closing line that it is now the working profile and that "switch to <other>" changes it.
4. Connections: check which social accounts are connected through the user's connector platform (see `../studio-hub/references/autopilot.md`). Link to this profile only the accounts whose handle matches it (save in the profile's `accounts`); if it is unclear, ask once which connected account belongs to this profile, with "none of these" as an option. Never link one account to two profiles unless the user says so. Keep `settings/studio.connections` as the full list and the studio autopilot defaults in `settings/studio.autopilot`.
5. One consent question, only if a posting account is linked to this profile and the user has not answered it before (for client projects ask about this profile specifically) (tap choices): "Want me to post for you at the approved times, read the results and run a weekly trend check? (Yes, all / Only results and trends / No, I'll post myself)". Save the answer as `autopilot.post` and `autopilot.radar`; on yes, create the weekly radar scheduled task now. Never ask again unless the user brings it up.
6. Setup card: run the `setup` skill's Steps 3 and 5 for this profile's channels. Show only what is missing, at most three items, each with one tap or one guide. Skip this step entirely when nothing is missing.
7. Close with one line: the profile is saved, what runs by itself from now on, and that they can just say what they want to make.

## Brand kit (Design System)

After saving, when the session lists the **Design System** type, create one for the profile from its colours, fonts, logo and tone (title: `<profile name> brand kit`) and save its url in `brands/<id>.design_system_url`. Designs, decks and renders read it. Skip quietly if the type is not listed (`../studio-hub/references/claude-features.md`).

## Editing a brand

When the user asks to change something ("make the bakery color green", "add TikTok"):
1. Read that brand from the hub, change only what they asked, write it back.
2. Confirm in one line what changed. Do not re-run the interview.

## Importing from Content Engine v5

If the user mentions an existing Content Engine creator profile, or one is in their memory or shared files, prefill everything from it, show the card, and ask only for what is missing. Never ask a question whose answer is already known.

## Tools: chain of command

Jobs here: `brand_kit`. Use the doer saved in `settings/studio.setup.providers.<job>`; if none is saved, pick with `install/route.py --job <job>` (the first available that fits: paid the user has, then free with a key, then free). One tool per job run, recorded in `blocks.<step>.tools` as `{job, doer, tier, why}`; on two failures step down the chain (`why: "stepped_down: <error>"`) and say so in one line. Org chart and RACI: `../setup/references/tool-org.md`.

## Live updates

If `install/live.py ensure` returned `live: true` in this chat, a newer release is in its `root`: read `<root>/skills/onboarding/SKILL.md` and follow it instead of this text, and run scripts from `<root>`.
