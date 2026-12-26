# Free tools and their licences

Content Studio's own files are MIT licensed. It uses these free tools. None of them is copied into the plugin: Claude installs them in its workspace when a step needs them, or you install them on your computer. Models download once on first use.

| Tool | Used for | Licence |
|---|---|---|
| Playwright + Chromium | Rendering slides, stories, PDFs; Arabic text shaping | Apache-2.0 (Chromium: BSD-style) |
| FFmpeg | Video edits, captions burn-in, loudness, covers | LGPL/GPL depending on build |
| Pillow | Preview sheets, image checks, cutout layouts, the two-box post | MIT-CMU |
| python-pptx | Editable PowerPoint decks (right to left) | MIT |
| pypdf | PDF checks | BSD-3-Clause |
| fontTools | Converting open fonts for captions | MIT |
| Fontsource / Google Fonts | Arabic and Latin fonts | SIL Open Font License 1.1 (most families) |
| faster-whisper (+ CTranslate2) | Speech to text with word timings | MIT |
| Whisper models | Speech recognition weights | MIT |
| Groq (optional, free key) | Large Whisper in the cloud for captions, 8 hours of audio a day free | Groq terms; Whisper MIT |
| Kaggle Notebooks (optional, free account) | Free GPU, about 30 hours a week, for voice and speech models | Kaggle terms |
| Cohere Transcribe Arabic (optional, on Kaggle) | Dialect-aware Arabic text, timed by Whisper | Apache-2.0 |
| OpenCV (opencv-python-headless) | Face position for vertical crops | Apache-2.0 (face cascade: OpenCV licence) |
| rembg (+ onnxruntime) | Background removal | MIT |
| rembg models (isnet-general-use, u2net family) | Segmentation weights | See each model's source; general-use models are published for free use |
| numpy | Audio arrays for the voices, the sauce and sounds of the two-box post | BSD-3-Clause |
| sherpa-onnx | Runs the narrator voices and noise removal on the processor | Apache-2.0; installed separately |
| Supertonic 3 | Narrator voices (Arabic, English and more) | OpenRAIL-M: business use allowed; say the voice is AI; no impersonation or medical advice |
| DPDFNet | Removing background noise and music from a voice | Apache-2.0 |
| piper-tts | Backup offline narration | GPL-3.0 (v1.3 and later); installed separately, not bundled |
| Piper voices | Voice weights | Varies per voice; several training datasets do not clearly allow commercial use. Check the MODEL_CARD |
| espeak-ng | Draft narration fallback (robotic, never for posting) | GPL-3.0 |
| Openverse, Wikimedia Commons | Finding openly licensed photos and sounds | Each file keeps its own licence (CC0, Public Domain, CC BY, CC BY-SA by default); credits recorded |
| auto-editor | Removing pauses in talking-head clips | Unlicense / public domain |
| gradio_client | Calling free AI models on Hugging Face Spaces | Apache-2.0 |
| Postiz (optional, self-hosted) | Team calendar for approved posts, through its public API (`skills/publish/scripts/postiz.py`, standard library only) | AGPL-3.0; Postiz Cloud is a paid service and never required |
| FLUX.1 schnell | AI images (Hugging Face, Cloudflare, Pollinations) | Apache-2.0, commercial use allowed |
| Qwen-Image | AI images that handle layout well | Apache-2.0 |
| Wan 2.2 (image to video) | Short AI clips from a still | Apache-2.0 |
| FLUX.1 dev, FLUX Krea dev | Not used for business posts | Non-commercial licence; QA blocks them in commercial posts |
| lottie-web | Rendering Lottie animations | MIT (downloaded from npm on first use) |
| Lottie files from LottieFiles | Motion graphics | Lottie Simple License, commercial use allowed |
| Iconify icon sets | Icons | Each set keeps its own open licence (MIT, Apache, CC BY and others); GPL sets are skipped |
| NASA media | Space photos and video | Generally not copyrighted; footage by third parties is flagged and kept out of sell posts |
| Art Institute of Chicago, Cleveland Museum of Art | Public-domain art | CC0 for public-domain works |
| Pixabay, Pexels | Free stock photos and video (free key) | Pixabay and Pexels licences: free use, credit appreciated, no resale as-is |
| Freesound | Sound effects (free key) | Each sound keeps its CC licence (CC0, CC BY, CC BY-NC; NC kept out of business posts) |
| Are.na | Inspiration references only, never posted | Each image belongs to its owner |
| Chatterbox Multilingual and Chatterbox VC (Resemble AI) | A copy of the user's own voice for new scripts, voice conversion | MIT for code and model, business use allowed; outputs carry an inaudible watermark; installed separately |
| X-VC, MeanVC2 | Another voice with the same pronunciation, on free Spaces | MIT, Apache-2.0 |
| Seed-VC | Voice change backup on a free Space | GPL-3.0 code (used as a hosted Space, not bundled) |
| Bayan Arabic TTS | Arabic narrator voice on a free Space, then voice change | NVIDIA open model licence (see its model card) |
| LatentSync | Lip sync on a free Space or Kaggle | Code Apache-2.0, weights OpenRAIL++ |
| FLUX.2 klein, Qwen-Image-Edit-2511 | New images and angles of a registered character | Apache-2.0 |
| LeapTalk talking head | Talking videos from a portrait and a voice track, on a free Space | See its model card; hosted Space, not bundled |
| YuNet face detector (OpenCV Zoo) | Face-following crops, choosing reference stills | MIT |
| Mermaid | The process map on the roadmap page | MIT |

## Platform rules still apply

- Music: use your own, a track with a clear free licence, or the platform's library at posting time.
- Other creators' content: Content Studio learns patterns from it but never copies scripts, footage, titles or designs.
- People in photos and videos: post them only with their agreement.

## Not included on purpose

Paid services are never required: no Blotato, Buffer, OpusClip, ElevenLabs or paid stock libraries. Free services with daily allowances (Hugging Face Spaces, Cloudflare Workers AI free tier, Pollinations) are used for AI media, each optional, each replaceable by the next. Paid AI tools run only through a connector the user already has, only when the user allows it, with the price shown first. A self-hosted Postiz (AGPL-3.0) calendar stays an optional idea, not needed for posting.
