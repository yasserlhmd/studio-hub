# Free limits and the way around them

Content Studio only uses free tools. Some free tools have small daily limits. This page lists each limit, why it happens, and the free route that removes it. Nothing here needs a paid plan.

## Summary

| Area | Limit | Free fix | Status |
|---|---|---|---|
| A copy of your own voice, voice change | About 6 minutes of work per minute of speech, 6 GB of memory, a 3.2 GB download once | Made where Claude works, nothing uploaded. If it can't run there and you agree to an upload: free Hugging Face (2 to 5 GPU minutes a day), then your free Kaggle GPU | Built 0.61 |
| Talking character (lip sync) | Same Hugging Face limit; fallback was a moving still with no lip sync | LatentSync 1.5 (Apache-2.0) on your Kaggle GPU, after the Space | Built 0.27 |
| Character in new pictures | Same Hugging Face limit | FLUX.2 klein 4B (Apache-2.0) on your Kaggle GPU, after the Space | Built 0.27 |
| Arabic captions | Small local model misspells dialect | Large Whisper on Groq (free key), Kaggle, or the script you read | Built 0.26 |
| Dialect spelling | Few open dialect recordings | Teleprompter script spelling; Cohere Transcribe Arabic on Kaggle | Built 0.26 |
| Gulf narrator voice | The free narrators read Gulf words clearly, in a neutral accent; a vowel or a doubled letter can still be off, so listen once | Read once for half a minute and let a copy of your own voice read in your accent, or record the script yourself | Built 0.61 |
| Music or noise behind a recorded voice | Older cleanup only softened it and muffled the voice | DPDFNet removes it on any machine; with very loud music a word can suffer, so record that line again | Built 0.59 |
| Remixing a social post | Instagram, TikTok, X and others block simple fetching | yt-dlp (free) reads public posts: caption, creator, date, numbers, video. Screenshots only when it can't | Built 0.27 |
| TikTok posting | Unaudited apps post privately | Send to your TikTok inbox as a draft; you post it publicly in one tap and paste the caption. Buffer's free plan publishes TikTok videos publicly with no app of your own | Drafts built 0.27; Buffer route not tested here yet |
| Model downloads in a cloud chat | huggingface.co may not be on Claude's allowed list | Groq captions need no download; the setup check names the blocked hosts and the free key that avoids each | Built 0.27 |
| Which free keys you have | Hard to know what is set | `python3 install/check.py` lists each free key, what it unlocks and where to get it | Built 0.27 |
| Burned Arabic captions | Punctuation on the wrong side | Fixed | Built 0.26 |
| X posting | X charges per post through its API (about $0.015, $0.20 with a link) | Post pack; your own X app on pay-per-use with a spending limit; or Buffer's free plan (3 channels, 10 queued posts each), which has a Claude connector | Buffer route not tested here yet |
| WhatsApp Status and Channels | No official posting API | Post pack; WhatsApp's own channel scheduling; Click-to-WhatsApp ads through Meta | No free fix |
| Telegram channel | None | Your own bot (free, official) posts after your approval | Built 0.37 |
| Snapchat and LinkedIn Ads | Need your own developer app; LinkedIn reviews access | Step-by-step guides; Meta, TikTok and Google connect in one tap | Covered |
| Pinterest boards | No free API | Screenshots or Are.na | No free fix |
| Pexels | New API keys paused | Openverse, Wikimedia, Pixabay, NASA and museums cover it | Covered |
| Results from Instagram and TikTok | No free read API for every account | Connector where one exists, otherwise your insight screenshots | Covered |

## Hugging Face Spaces for the connector

If Claude says Spaces are disabled because "gradio=none is set": the gallery connector has Spaces off. Add a custom connector instead (claude.ai in a browser > Settings > Connectors > Add custom connector, URL `https://huggingface.co/mcp?login`, sign in), switch off the gallery one, and start a new chat. A phone browser is enough.

Some Spaces stop offering MCP and the Hugging Face connector disables them. As of 5 December 2026 these are running and MCP-ready; add them on huggingface.co/settings/mcp under Spaces tools:

| Job | Space |
|---|---|
| Arabic narrator voice (then X-VC for your own voice) | anwar-dev/bayan-arabic-tts |
| Voice change, same words | hugging-apps/x-vc-voice-conversion, hugging-apps/meanvc2-voice-conversion |
| Talking photo with lip sync | hugging-apps/leaptalk-talking-head |
| Lip sync on a video | fffiloni/LatentSync |
| Character in new pictures | prithivMLmods/Flux.2-Klein-Edit-Ultra-Fast |
| Character from new angles | akhaliq/Qwen-Image-Edit-2511-LoRAs-Fast |
| Short video from a picture | zerogpu-aoti/wan2-2-fp8da-aoti-faster |
| Quick AI images | evalstate/flux1_schnell |

Voice cloning (Chatterbox Multilingual) and the Arabic dialect voice (Lahgtna) are not in the list: on 5 December 2026 their MCP calls failed with "Not Found" while the Spaces themselves run. The plugin reaches them through its own script route with a free `HF_TOKEN` on a computer, or Kaggle.

Tested live through the connector on 5 December 2026: quick image (seconds), character picture edit (seconds), voice change (10 s of audio in 2.6 s), talking photo (2 s of video in 1.3 s of GPU time) and lip sync on a video all worked.

Remove Plachta/Seed-VC and Qwen/Qwen-Image-Edit from that page: they no longer work as MCP (the plugin's scripts still use Seed-VC directly as a backup). Re-check any time with `python3 install/check_spaces.py`.

## Is Hugging Face PRO needed?

No. Hugging Face Spaces work on a free account. The GPU allowance is per account and per day:

| Account | GPU minutes a day |
|---|---|
| No account (shared) | 2 |
| Free account | 5 (and a few runs a day) |
| PRO, $9 a month | 40 |

So a free account is enough for a test or two a day. For more than that, use the Kaggle route below instead of paying.

## Kaggle GPU in three steps

1. Make a Kaggle account and verify your phone number (needed for GPU and internet).
2. kaggle.com > Settings > API > Create New Token.
3. On your computer: `pip install kaggle`, then set `KAGGLE_USERNAME` and `KAGGLE_KEY`. Never paste the key into the chat.

Check it: `python3 skills/production/scripts/gpu_kaggle.py status`

What runs there:

```
python3 skills/production/scripts/gpu_kaggle.py asr talk.mp4 --lang ar --text-model cohere --out work/asr
python3 skills/captions/scripts/captions.py all talk.mp4 --words work/asr/words.json --script work/asr/text.txt --out talk-captioned.mp4
python3 skills/production/scripts/gpu_kaggle.py say script.txt --voice me.wav --lang ar --out work/say
python3 skills/production/scripts/gpu_kaggle.py convert reading.wav --voice me.wav --out work/convert
python3 skills/production/scripts/gpu_kaggle.py talk face.mp4 --audio speech.wav --out work/talk
python3 skills/production/scripts/gpu_kaggle.py image me.png --prompt "the same person at a cafe" --out work/image
```

The character lab tries the Hugging Face Space first (fast), then Kaggle (a few minutes to start), then your own computer. The voice lab works where Claude works first, and goes online only after your yes. Your inputs go to a private Kaggle dataset and the notebook is private.

## Groq for captions

1. console.groq.com > API Keys > Create (no card).
2. Set `GROQ_API_KEY` on your computer.

The captions tool then uses Groq automatically. Free plan: 2,000 requests and 8 hours of audio a day, files up to 25 MB (the tool splits long audio). Without the key it uses the local model. Force one or the other with `--engine groq` or `--engine local`.

## Still limited

- Kaggle's weekly hours float with demand, and a run takes a few minutes to start, so it suits batches, not instant previews.
- X and Pinterest have no free posting route of their own. Buffer's free plan covers both (3 channels in all, 10 queued posts each), but Content Studio has not tested it yet.
- The Groq and Kaggle routes are built and unit tested; each runs for real the first time a user adds their own free key.
