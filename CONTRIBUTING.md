# Contributing

Thank you for helping. Content Studio is for creators who are not technical, so every change should keep it easy.

## Ground rules

1. **Free and open only.** No paid services or API keys in the default path. Anything paid must be an optional add-on, clearly labelled.
2. **Plain language** in everything the user sees. No paths, ids or JSON in messages.
3. **Arabic first.** Test right-to-left text in images, video captions and decks.
4. **No em-dash character** in any output, docs or skill text.
5. **Honest numbers.** Every claim needs a source; never invent trends, counts or results.

## How to work on it

- Skills live in `skills/<name>/SKILL.md`, with `references/` and `scripts/` next to them. Keep SKILL.md under about 3,000 words and move detail into references.
- Run the tests before a pull request: `pip install pytest pillow` then `pytest -q`. Video tests need FFmpeg.
- If you change the Studio Hub page (`skills/studio-hub/assets/hub.html`), bump the plugin version in `.claude-plugin/plugin.json`, so hubs upgrade automatically.
- Update `CHANGELOG.md`.

## Reporting problems

Open an issue with what you asked, what happened, what you expected, and a screenshot. Remove private data.
