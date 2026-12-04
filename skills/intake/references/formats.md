# Formats and presets

Two axes: family (what it is) and source (how it is made). The user names a family at most. The engine picks subtype and preset from motive + family.

## Families and subtypes (V1 marked)

| Family | Subtypes | V1 |
|---|---|---|
| image | single_post, quote_card, infographic, product_shot, meme, cover | yes |
| multi_image | carousel, photo_dump, tiktok_photo_mode | yes |
| short_video | talking_head, voiceover_broll, kinetic_text, product_ad, how_to, before_after, clip_from_long | yes (real + animated sources) |
| story | story_sequence, story_poll, story_countdown | yes |
| text | x_post, x_thread, threads_post, linkedin_post, newsletter, article | yes |
| document | deck, pdf_guide, pdf_report, one_pager | yes |
| long_video | youtube_episode, webinar, podcast_video | later |
| audio | podcast, audiogram, voiceover | later |

Sources: real (user films/photographs), generated (AI image/video, later, needs GPU add-on), animated (templates and motion graphics, no camera), mixed.

Hard rule: Arabic text is never drawn by an AI image or video model. It is always overlaid as real text.

## Preset table (motive + family -> preset)

| Preset id | Motive | Family / subtype | Source default | Default derivatives |
|---|---|---|---|---|
| teach-carousel | teach | multi_image / carousel (6 to 8 slides) | animated | story teaser, x_thread |
| teach-explainer | teach | short_video / kinetic_text or voiceover_broll | animated | carousel, story |
| teach-guide | teach | document / pdf_guide | animated | carousel teaser |
| sell-product-ad | sell | short_video / product_ad | real | story_countdown, image |
| sell-offer-post | sell | image / product_shot | real | story |
| inform-notice | inform | image / single_post | animated | story, x_post |
| inspire-talk | inspire | short_video / talking_head | real | quote_card, x_post |
| inspire-quote | inspire | image / quote_card | animated | story |
| engage-poll | engage | story / story_poll | animated | x_post |
| advocate-series | advocate | multi_image / carousel + short_video | mixed | story, x_thread |
| present-deck | present | document / deck | animated | none |
| present-report | present | document / pdf_report | animated | none |

When family is "auto", pick the preset in this table that matches the motive and the channels in the brand profile. When the user names a family that conflicts with the motive, keep the user's family and adapt the preset; never override what the user said.

## Effort

- quick: one hero, no derivatives, defaults everywhere. For "just a quick post".
- standard (default): hero + preset derivatives.
- premium: hero + derivatives + 2 hook variants for A/B testing.
