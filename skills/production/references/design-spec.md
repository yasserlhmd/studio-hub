# Design spec

```
{
  "zip_name": "short-ascii-name-pack",
  "brand": {
    "handle": "@handle",
    "dir": "rtl | ltr",
    "lang": "ar | en",
    "swipe_text": "اسحب | Swipe",
    "colors": { "primary", "secondary", "accent", "background", "text", "good"?, "bad"? },
    "fonts": { "arabic": "IBM Plex Sans Arabic", "latin": "IBM Plex Sans" }
  },
  "sets": [
    { "name": "carousel", "kind": "carousel | story | single", "canvas": { "w": 1080, "h": 1350 }, "items": [ ... ] }
  ],
  "texts": { "instagram-caption.txt": "...", "how-to-post.txt": "..." }
}
```

## Canvas sizes

| Use | w x h |
|---|---|
| Instagram / Facebook feed, carousels, TikTok photo mode | 1080 x 1350 |
| Square post, X image | 1080 x 1080 |
| Stories, Reels, TikTok, Shorts covers and slideshow videos | 1080 x 1920 |
| LinkedIn / X landscape | 1200 x 675 |

## Item fields

| Field | Used by | Notes |
|---|---|---|
| layout | all | `cover`, `statement`, `chips`, `stat`, `cta` |
| tone | statement, chips, stat | `brand` (default), `good`, `bad`: colors the kicker, badge, chips, stat |
| kicker | cover, statement, stat, cta | Small line above the headline |
| headline | cover, statement, chips, cta | Use `\n` for an intended line break |
| body | all | Up to about 30 words |
| items | chips | 3 to 8 short words or phrases |
| stat_value, stat_label | stat | Big number and its label |
| art | any | `plates`, `arrows`, `label`, `checkcross`, `save` (see below) |
| sources | any, usually the last item | Small sources line at the bottom |
| photo | any | Path to the user's own photo, used as a full-bleed background with a dark gradient; set `photo_source: "user"` |
| photo_source | with photo | `user` for the user's own photos, `openverse` or `wikimedia` for media from the free media finder, `ai` for images from the `ai-media` skill (QA then checks the AI label); anything else is flagged by QA for a license record |
| photo_license | with an open photo | `cc0`, `pdm`, `by`, `by-sa` (or `by-nc` for personal accounts only) |
| photo_credit | with an open photo | The CREDITS.txt line; the creator's name must appear in the caption or sources line unless the licence is CC0 or Public Domain |
| headline_size, body_size | any | Pixel overrides when text is long (defaults: 104 headline, 128 on cover, 120 in story, 44 body) |

## Layouts

- `cover`: dark brand background, big headline. Slide 1 of carousels, frame 1 of stories.
- `statement`: one headline, optional art, body. Context and point slides.
- `chips`: headline with a check (good) or cross (bad) badge and a cloud of word chips. Lists.
- `stat`: one big number with label, optional art, body. Proof slides.
- `cta`: primary-color background, headline, optional art and sources. Last slide.

Stories (`kind: story`) center the content and leave the lower part empty for stickers added in the app.

## Art

| Art | Shows | Good for |
|---|---|---|
| plates | Two plates, one with whole foods, one with fries and a soda | Food comparisons |
| arrows | Green arrow down, orange arrow up | Lower vs higher risk, before vs after |
| label | A product label with the ingredient line highlighted | "Read the label" points |
| checkcross | A green check badge and an orange cross badge | Do and don't |
| save | A bookmark icon | Save CTAs |

Add new art to `templates/frame.html` only as simple vector shapes in brand colors. Photos, stock and AI images go in as `photo` in the design spec, with their source and licence.
