# Free tools and their licences

Content Studio's own files are MIT licensed. It uses these free tools. None of them is copied into the plugin: Claude installs them in its workspace when a step needs them, or you install them on your computer. Models download once on first use.

| Tool | Used for | Licence |
|---|---|---|
| Playwright + Chromium | Rendering slides, stories, PDFs; Arabic text shaping | Apache-2.0 (Chromium: BSD-style) |
| FFmpeg | Video edits, captions burn-in, loudness, covers | LGPL/GPL depending on build |
| Pillow | Preview sheets, image checks, cutout layouts | MIT-CMU |
| python-pptx | Editable PowerPoint decks (right to left) | MIT |
| pypdf | PDF checks | BSD-3-Clause |
| fontTools | Converting open fonts for captions | MIT |
| Fontsource / Google Fonts | Arabic and Latin fonts | SIL Open Font License 1.1 (most families) |
| faster-whisper (+ CTranslate2) | Speech to text with word timings | MIT |
| Whisper models | Speech recognition weights | MIT |
| OpenCV | Face position for vertical crops | Apache-2.0 (face cascade: OpenCV licence) |
| rembg (+ onnxruntime) | Background removal | MIT |
| rembg models (isnet-general-use, u2net family) | Segmentation weights | See each model's source; general-use models are published for free use |
| piper-tts | Offline narration | GPL-3.0 (v1.3 and later); installed separately, not bundled |
| Piper voices | Voice weights | Varies per voice; several training datasets do not clearly allow commercial use. Check the MODEL_CARD |
| espeak-ng | Draft narration fallback (robotic, never for posting) | GPL-3.0 |
| Openverse, Wikimedia Commons | Finding openly licensed photos and sounds | Each file keeps its own licence (CC0, Public Domain, CC BY, CC BY-SA by default); credits recorded |
| auto-editor | Removing pauses in talking-head clips | Unlicense / public domain |
| Mermaid | The process map on the roadmap page | MIT |

## Platform rules still apply

- Music: use your own, a track with a clear free licence, or the platform's library at posting time.
- Other creators' content: Content Studio learns patterns from it but never copies scripts, footage, titles or designs.
- People in photos and videos: post them only with their agreement.

## Not included on purpose

Paid services (Blotato, Buffer, OpusClip, ElevenLabs and similar), paid stock libraries and API keys. A self-hosted Postiz (AGPL-3.0) auto-posting add-on is planned as optional.
