# Claude features Content Studio uses

Use Claude's own features wherever they fit, instead of rebuilding them. Every feature here is optional: if it is missing in a session, fall back quietly and never block the work.

## 1. The hub page

The page declares these capabilities (exact declaration in `SKILL.md`, "Create the hub"). Each lights up only where the viewer's app supports it.

| Capability | What the user gets on the page |
|---|---|
| `db`, `user`, `assets` | The data, who is viewing, uploaded previews |
| `dictation` | Speak instead of typing in the intention box |
| `sample` (Ask Claude) | **New version** on inbox drafts (written in the profile's `reply_style`) and **More hooks** on scripts waiting for a hook choice. Runs on the user's tap only |
| `mcp` (connectors) | **Send now** on approved inbox replies: the page posts through the user's own connector. The tap is the approval |
| `tts` | **Listen** reads a reply draft or the teleprompter text aloud |
| `comments` | **Comment** on any brief card opens Claude's comment box on that card |
| `downloads` | **Export** saves a full JSON backup of the studio |
| `desktop` | **Install app** installs the hub as a desktop app (Claude desktop app only) |

### Send routes (Send now)

`settings/studio.send_routes` maps a channel to one connector tool call. Placeholders in any string: `{ref}`, `{thread}`, `{text}`, `{from}`, `{url}`, `{channel}`. A string that is only one placeholder is replaced by the raw value.

```json
{ "instagram": { "server": "Composio", "tool": "COMPOSIO_MULTI_EXECUTE_TOOL",
  "input": { "tools": [ { "tool_slug": "INSTAGRAM_REPLY_TO_COMMENT", "arguments": { "comment_id": "{ref}", "message": "{text}" } } ] } } }
```

Set it up once, after the first successful "send replies" in chat for that channel:
1. Use the exact connector display name and tool name that just worked (`server` is the connector name with underscores read as spaces; `tool` is the exact tool name).
2. Write only channels where one call sends one reply. DMs that need a 24-hour window, or channels with `can_send: false`, get no route.
3. Re-declare capabilities with `"mcp": {"servers": [{"server": "<name>", "tools": ["<tool>"]}]}` listing only the tools in the routes, then republish the page (declare first, then publish).
4. Tell the user in one line: approved replies now show **Send now**, and the first tap asks them to allow the connector.

If a send fails with "May have sent", never resend on your own: check the post's replies first.

## 2. Artifact types

Call `list_types` once per conversation, only when an output below is about to be made. Use the type when it is listed; otherwise use the fallback. Create from a type only once the material is ready (Docs is the exception: create it first with the headings, then fill it).

| Content Studio output | Type | Fallback |
|---|---|---|
| Carousel, cover, single post, story, ad creative, product ad, poster, thumbnail | **Design**: one artboard per slide at the platform size; the user edits text and colours themselves. Still render the PNGs with `production` for posting | `production` PNGs only |
| Profile brand kit (colours, fonts, logo, tone line, do and don't) | **Design System**, one per profile, created at onboarding; mark the active profile's as default. Every Design, Slides and render reads it | `brands/<id>` colours and fonts |
| Results, analytics, ads performance, growth meeting numbers | **Data**: every number shows its source and date | Hub Team tab |
| Script for review, collab brief, monthly report, content strategy, crisis statement | **Docs** (through the Claude Docs connector), so the user comments line by line before approving | Brief on the hub |
| Media kit, rate card, pitch to a brand, growth meeting deck, workshop or talk | **Slides** (downloads as PowerPoint or PDF) | `production` deck PNGs or PDF |
| Brainstorm, content pillars map, series plan, campaign plan, competitor map | **Whiteboard** | Ideas tab |

Rules:
- Link the artifact in the brief (`blocks.<step>.artifact_url`) so the hub and later steps find it.
- Approval stays in the hub or chat. A comment in a Doc or Design is feedback, not approval.
- A user's explicit file format (".pptx", "PNG only") always wins over the type.

## 3. Connectors worth using when connected

Check the tool names already in the session; never install or connect without the user's choice.

| Connector | Use it for | Skill |
|---|---|---|
| Windsor.ai (social media) | Real reach, saves, followers and post insights for Instagram, Facebook, TikTok, YouTube, LinkedIn, Threads, instead of screenshots | analytics, growth-team |
| Motion Creative Analytics | Which Meta ad creatives win (hook rate, spend, goal metric) and competitor ad patterns | ads, creator-watch |
| HyperFrames by HeyGen | Programmable HTML video projects rendered in the cloud, when the user wants a shareable video project | production, ai-media |
| Descript | Edit talking videos by text, social clips, captions | clipper, captions |
| Canva | An editable design in the user's own Canva brand kit | production |
| Figma | Designs or templates the user keeps in Figma | production, inspiration |
| Gmail, Google Drive | Collab outreach drafts (never sent without approval), source files | collab, production |

## 4. Other Claude features

- **Animated video from code**: `production/scripts/animate.py` (CSS and SVG motion, seekable clock, headless Chromium, FFmpeg); its `--html` page can be published as an artifact for a live preview.
- **Inline visuals in chat**: quick previews (a layout sketch, a results chart) while deciding; the kept version goes to an artifact.
- **Scheduled tasks**: reminders, the weekly growth meeting, inbox checks, results checks (see `autopilot.md`).
- **Memory**: Claude may remember the user's preferences across chats; the hub stays the source of truth for content data.
- **Comments on artifacts**: read them with the artifact comment tools when the user says "I left comments".
