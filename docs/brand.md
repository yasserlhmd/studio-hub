# Brand guide

![The Content Studio look: app icon, English and Arabic logos, colour palette and type](images/brand-sheet.png)

Content Studio's own look. It is used on this repository, the plugin icon, the Studio Hub page and the docs. It is **not** applied to your posts: your posts always use your own profile's colours and fonts.

## The mark: the Spark Card

A post card with a saffron header, three slides (one playing) and a gold spark that breaks out of the corner: one sentence turning into finished content.

| File | Use |
|---|---|
| [`assets/brand/app-icon.svg`](../assets/brand/app-icon.svg) | App icon on Studio Green (also `.claude-plugin/icon.png`, 1024 px, for listings; not read from plugin.json) |
| [`assets/brand/mark.svg`](../assets/brand/mark.svg) | The mark alone, transparent |
| [`assets/brand/logo-en-light.svg`](../assets/brand/logo-en-light.svg) / [`logo-en-dark.svg`](../assets/brand/logo-en-dark.svg) | English logo for light and dark grounds |
| [`assets/brand/logo-ar-light.svg`](../assets/brand/logo-ar-light.svg) / [`logo-ar-dark.svg`](../assets/brand/logo-ar-dark.svg) | Arabic logo, «استوديو المحتوى», mark on the right |
| [`docs/images/social-preview.png`](images/social-preview.png) | GitHub social preview, 1280 x 640 |

Logo text is outlined, so the files look the same everywhere without the font installed. Leave clear space around the logo of at least the height of the mark's card. Don't recolour, stretch, outline or add effects to the mark.

## Colours

| Name | Hex | Use |
|---|---|---|
| Studio Green | `#123A2C` | Main dark ground, headers, text on light |
| Pine | `#1E5A45` | Surfaces and glows on dark |
| Leaf | `#3E7A5C` | Supporting green, success |
| Mint | `#A9D8BE` | Secondary text on dark |
| Cream | `#F6EFE1` | Light ground, cards |
| Paper | `#FFFBF3` | Lightest ground |
| Saffron | `#D4651F` | Signature accent: large text and shapes |
| Ember | `#B4501A` | Accent for buttons and small text on light (white text passes AA) |
| Flame | `#F08A3C` | Accent on dark grounds |
| Gold | `#EDB44A` | The spark, highlights |
| Ink | `#14231D` | Body text on light |

On light grounds use Ember for small accent text; Saffron only at 24 px and up. On Studio Green, use Flame or Gold for accents and Cream or Mint for text.

## Type

**Readex Pro** (SIL Open Font License) for both Arabic and Latin: 700 for headlines, 500 for labels, 400 for body. Sentence case. No em-dashes anywhere.

## Voice

Calm, direct and practical, like a good producer: short sentences, plain words, the next step first. Arabic and English are equals; Arabic copy is written, not translated.

## Rebuilding the assets

```bash
python3 assets/src/brand.py      # logos and icons
python3 assets/src/demo.py       # demo media made with the plugin's own tools
python3 assets/src/screens.py    # Studio Hub screenshots from demo data
python3 assets/src/visuals.py    # README, docs and tutorial pictures
```

Demo photos come from scikit-image's samples (coffee: CC0; rocket: NASA, public domain). No photos of people are used.
