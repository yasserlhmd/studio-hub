# Repurpose matrix

| From | To | How | Good for |
|---|---|---|---|
| Carousel (4:5) | Reel / TikTok / Shorts video | `repurpose.py --targets reel_video` (9:16 frames with safe zones, 2.5 to 3.5 s each) | Reach beyond followers; TikTok and Reels favor video |
| Carousel | Story frames | `--targets reel_frames`, post 2 to 4 key frames with a link sticker | Driving people to the post |
| Carousel | X images | Slides 1 to 4 as they are (4:5 is fine on X), or `--targets square` | Attaching to thread post 1 |
| Carousel | LinkedIn document | `--targets pdf` (one PDF from the slides) | Professional reach; LinkedIn shows PDFs as swipeable documents |
| Carousel | Landscape | `--targets landscape` (1200x675) | X, LinkedIn link-style posts, YouTube community |
| Carousel | X thread or LinkedIn post | Rewrite from the same script and claims | Text-first channels |
| Single post | Story | `--targets reel_frames` on the one-item set | Extra exposure the same day |
| Short video | Cover still | `assemble.py` writes it | Grid cover, thumbnail |
| Short video | Carousel | Key frames as `photo` backgrounds + beat text, `render.py` | Saving-friendly version |
| Short video | Square video | `assemble.py` with canvas 1080x1080 | X, Facebook feed |
| Thread | Carousel | One post per slide, `production` | Instagram, LinkedIn |
| Long video (later) | Shorts | Needs transcription; not in this version | |

## Timing

- Same channel: a repurposed version at least 2 days after the hero.
- Different channel: same day is fine.
- Stories pointing to a new post: right after it goes live.
