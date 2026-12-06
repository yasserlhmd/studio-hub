# Structures by format

## Hook formulas (pick what fits the motive; write in the brand's dialect)

Each formula has a style id (in brackets) that is saved with the script, so the brand's hook memory can learn which styles win.

| Formula | Pattern | Good for |
|---|---|---|
| Myth flip (`myth_flip`) | "Everyone says X. Research says Y." | teach, inspire |
| Mistake (`mistake`) | "Stop doing X if you want Y." | teach |
| Question you can't ignore (`question`) | A specific question the audience already asks themselves | teach, engage |
| Number promise (`number`) | "3 steps to ..." (and the body delivers exactly 3) | teach |
| News now (`news`) | "X just happened. Here's what it means for you." | inform, teach |
| Before / after (`before_after`) | Show the result first, then how | sell, inspire |
| Offer first (`offer`) | Product + price or benefit in the first line | sell |
| Story open (`story`) | "Two years ago I ..." | inspire |

Rules: one idea per hook, under 12 words on screen, no clickbait the body does not pay off, no all-caps shouting.

## multi_image / carousel (6 to 8 slides)

`slides[]`: `{ "n", "role": "hook | context | point | proof | summary | cta | sources", "headline", "body", "visual", "alt" }`
- Slide 1 hook: headline only, up to 8 words, plus a reason to swipe.
- Slide 2 context: why it matters, 1 to 2 short lines.
- Slides 3 to 6: one point each, headline up to 6 words, body up to 25 words.
- Summary slide (optional for 8 slides): the takeaway in one line.
- CTA slide: the CTA plus a save or follow nudge.
- Sources slide or sources line on the CTA slide whenever a claim is used.
- `visual`: what to show (icon, photo, chart, comparison); never ask an AI model to draw Arabic text.

## short_video (15 to 60 s; 30 s default)

`beats[]`: `{ "t": "0-2", "on_screen", "voiceover", "visual", "shot": "talking_head | broll | screen | product | text_only" }`
- 0 to 2 s: hook as on-screen text AND spoken.
- Then 3 to 5 beats of 4 to 8 s each, one point per beat.
- Last 3 to 5 s: CTA.
- `on_screen` up to 7 words per beat. Voiceover about 2.5 words per second (Arabic) or 2.7 (English).
- `talking_head`: write how the user would say it, short sentences, contractions and dialect.
- `product_ad`: show the product within the first 2 s; price or offer on screen at least 3 s.
- Set `hero.duration_s`.
- `text_only` beats (kinetic text, animated explainer): add `"motion": { "type": "kinetic|typewriter|counter|bars|list|quote|split|draw|logo|ticker|cta", ...fields }` so production can build the `animate.py` storyboard directly; numbers and chart values come only from verified claims.

## story (3 to 6 frames)

`frames[]`: `{ "n", "text", "visual", "sticker": "none | poll | question | quiz | countdown | link", "sticker_text", "alt" }`
- Frame 1 hooks; last frame carries the sticker or link. Up to 15 words per frame.

## text

`posts[]`: `{ "n", "text", "chars" }`
- x_post: one post, 280 characters max (count exactly; Arabic letters count as 1).
- x_thread: 3 to 7 posts, each 280 max; post 1 is the hook; last post the CTA and sources.
- threads_post: 500 characters max.
- linkedin_post: hook in the first 2 lines (shown before "see more"), 1,300 characters sweet spot, 3,000 max.

## document

`outline[]`: `{ "n", "title", "points": [], "visual", "speaker_notes" }`
- deck: 8 to 12 slides. Slide 1 title; slide 2 the answer first (conclusion, decision needed); then evidence; last slide the ask or next steps.
- pdf_guide / pdf_report: sections instead of slides, each with a title and 2 to 5 points; a one-paragraph summary first.
- one_pager: 4 to 6 blocks.

## image

`slides[]` with one item, `role: "hook"`, plus `body` for any secondary line. Quote cards: the quote, the attribution, and nothing else.
