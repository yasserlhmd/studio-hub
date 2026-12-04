# Free media sources

Checked December 2026. `media_find.py search --source auto` tries the API sources in the order below for each kind. The licence of every pick is recorded with its credit line; QA checks credits.

## Searchable with no key

| Source | Kinds | Licence | Credit |
|---|---|---|---|
| Openverse | Photos, sounds (indexes Flickr, Freesound, Jamendo and more) | CC0, CC BY, CC BY-SA (default filter) | Required for CC BY and CC BY-SA |
| Wikimedia Commons | Photos, video, sound | Mostly CC BY-SA, CC BY, CC0 | Required unless CC0 or public domain |
| NASA Image and Video Library | Space, earth, science photos and video | Generally public domain; NASA must not appear to endorse anything | Not required, but footage by companies or partners may be copyrighted: the finder flags it |
| Art Institute of Chicago | Public-domain artworks | CC0 | Not required |
| Cleveland Museum of Art | Public-domain artworks | CC0 | Not required |
| Iconify | 275,000 open-source icons (SVG) | Per icon set: MIT, Apache-2.0, ISC, OFL, CC BY | Only for CC BY sets; GPL sets are skipped |

## Searchable with a free key (optional)

Keys go in the environment of the computer or sandbox that runs the tools, never in the chat.

| Source | Kinds | Key | Licence |
|---|---|---|---|
| Pixabay | Photos, illustrations, video | `PIXABAY_KEY` (pixabay.com/api/docs) | Pixabay Content License: free commercial use, no credit needed; people, logos and brands in a picture can still have rights |
| Pexels | Photos, video | `PEXELS_KEY` (pexels.com/api; new keys were paused in late 2026) | Pexels License: free commercial use; credit Pexels and the creator where shown |
| Freesound | Sound effects | `FREESOUND_KEY` (freesound.org/apiv2/apply) | CC0 and CC BY by default; non-commercial only with `--allow-nc` |

## Free, picked by hand (no API)

Open the site, pick, and send the file or link. Record the source and licence in the design spec (`photo_source`, `photo_license`, `photo_credit`).

| Source | What | Licence notes |
|---|---|---|
| Mixkit | Stock video, music, sound effects, video templates | Mixkit Free License for most items; some videos carry a Restricted License (personal use only): check the item page |
| Coverr | Stock video | Free for commercial use, no credit needed |
| LottieFiles | Lottie motion graphics (JSON) for `motion.py` | Public animations: Lottie Simple License, commercial use allowed; check the animation page |
| Kenney | Game-style icons, UI sounds, sprites | CC0 |
| YouTube Audio Library | Music and sound effects | Only for videos published on YouTube; read the per-track terms |
| The platform's own music library | Trending sounds at posting time | Use inside the app when posting; never download and re-upload |

## For inspiration only (never reuse the pictures)

Pinterest, Are.na, Behance, Dribbble, Savee and creators' feeds: see the `inspiration` skill. These pictures belong to their creators; Content Studio learns patterns, palettes and layouts from them and makes its own.

## Rules

- Prefer the user's own photos and footage, then free sources, then AI media.
- Never use a picture of a recognisable person in an ad or sell post unless the source says a model release exists (most free sources do not).
- Logos, brands, artworks and buildings inside a free photo can still be protected. Avoid them in sell posts.
- Music in a video: the platform's library at posting time, or a track with a clear free licence recorded in `blocks.assets.licenses`.
