# Free first, paid when it pays off

Every process works on free tools. Paid tools are optional boosts. The catalog is `install/paid_options.json` (one paid option per process, with price, setup, triggers and why); `production/scripts/advisor.py` reads it.

## When to suggest a paid option

Only when a trigger in the catalog happens, never as a routine upsell. Examples: a free daily limit is used up, the user makes more than three talking clips a week, a video is client work, YouTube put a Content ID claim on a video, the user needs X posting.

1. Run `advisor.py suggest <process> --signal <trigger> --device phone|computer|cloud_chat` (the device from setup; add `--declined` for anything the user already said no to). Mention what it adds on that device and where it reaches, not only the speed.
2. If it returns a suggestion, ask once with its `ask` text: what it fixes, the price, and the free route that stays available. Use the AskUserQuestion tool with two choices: "Add it" and "Keep free". Add "Just this once" when the cost is per use.
3. "Keep free": record the decline in `settings/studio.paid.declined` and do not suggest it again for 30 days unless the user asks.
4. "Add it": guide the setup in hands-on steps (create the account, where the key is, set it as an environment variable on the computer or connect the connector in Claude). Never ask for the key in chat. Record it in `settings/studio.paid.added`.

## When the user asks what paid would add

Run `advisor.py matrix --device <device>` and show, per process: what it adds on their device, the extra platforms or audience, and the cost. On a phone with no computer, say clearly which abilities are only possible there with a paid connector. End with: each option is optional, the user decides.

## Before spending

- `settings/studio.paid.mode`: `off` (never suggest), `ask` (default: suggest, and ask before each paid run), `on` (run inside the monthly cap without asking).
- One monthly cap for all paid routes: `settings/studio.ai_budget.monthly_cap_usd` (default 5). Check with `advisor.py allowed <usd>`.
- Show the price first (the paid scripts print a quote without `--yes`), then run with `--yes` only after a yes or when mode is `on` and the run fits the cap.
- Record every spend (`advisor.py spend`, and `ai_budget.spent` and `by_profile` in the hub) so client work can be billed.
- If a paid route fails, say so in one line and use the free route; nothing more is charged.

## Paid routes built in

| Process | Command |
|---|---|
| Captions | `captions.py ... --engine scribe` (ElevenLabs Scribe v2) |
| Cloned voice | `voicelab.py say ... --route elevenlabs` (the user's own clone in their ElevenLabs account, with a consent record) |
| AI image, AI video, lip sync | `paid_fal.py image / video / lipsync` (fal, one key for many models) |
| Talking character from a portrait (real with consent, anime or cartoon) | `paid_hedra.py talk` (Hedra Character-3, up to 4 speakers in one shot, or the Hedra connector), `paid_fal.py avatar` (Kling AI Avatar v2) |
| Video and images made in an app with no API | `ai-media/scripts/handoff.py` (Google Flow free, ChatGPT and Higgsfield on the user's own plan): Claude writes the prompt, the user makes the file |
| Short AI scene with its own speech | `paid_fal.py scene` (Veo 3.1 Lite, 8 seconds at most, so longer episodes are stitched) |
| Posting with X, analytics, music, design, clipping | through the user's connector or app (Buffer or Metricool, Epidemic Sound, Canva, OpusClip); nothing to install |

For the most natural result, pair a paid voice (ElevenLabs, or the user's own cloned voice) with a paid animator (Hedra or Kling Avatar). Arabic dialect quality is not proven for any of them: test one short line first.

Labels and consent rules do not change with paid tools: AI media still gets the AI label, and a cloned voice or face still needs its consent record.
