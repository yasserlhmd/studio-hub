# Free limits and the way around them

Content Studio only uses free tools. Some free tools have small daily limits. This page lists each limit, why it happens, and the free route that removes it. Nothing here needs a paid plan.

## Summary

| Job | Limit you may hit | Cause | Free fix | Setup |
|---|---|---|---|---|
| AI voice clone, voice change, talking character, image edit | "GPU quota exceeded" from a Hugging Face Space | Spaces share a free GPU pool. Calls with no account share 2 GPU minutes a day | 1. Use your own free account: 5 GPU minutes a day. 2. For real work, run the job on your free Kaggle GPU (about 30 hours a week) | `HF_TOKEN`, then `KAGGLE_USERNAME` and `KAGGLE_KEY` |
| Arabic captions | Dialect words misspelled | The local model is the small Whisper, sized for normal computers | Large Whisper on Groq (free, no card), or on your Kaggle GPU. Read from a script for exact spelling | `GROQ_API_KEY` |
| Dialect spelling | Even large models write some Gulf words in formal spelling | Few open dialect recordings exist | Teleprompter mode: the script gives the spelling, the speech gives the timing. Optional Cohere Transcribe Arabic on Kaggle (Apache-2.0, best open Arabic model) gives the text, Whisper gives the timing | none, or Kaggle |
| Cloned voice on a laptop | Hours per sentence | The voice model needs a GPU or 6 GB of free memory | Kaggle GPU runs the whole script in one go | Kaggle |
| Built-in narrator voices | No Kuwaiti or Gulf voice | Free offline voices (Piper) exist for a few Arabic accents only | Clone your own voice (with your consent record) on Kaggle, or record yourself and use voice change | Kaggle |
| Arabic burned captions | Full stops and colons on the wrong side | Each word was laid out left to right and kept its mark on the right | Fixed in 0.26.0: marks move to the reading side | none |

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
```

The voice lab tries the Hugging Face Space first (fast), then Kaggle (a few minutes to start), then your own computer. Your inputs go to a private Kaggle dataset and the notebook is private.

## Groq for captions

1. console.groq.com > API Keys > Create (no card).
2. Set `GROQ_API_KEY` on your computer.

The captions tool then uses Groq automatically. Free plan: 2,000 requests and 8 hours of audio a day, files up to 25 MB (the tool splits long audio). Without the key it uses the local model. Force one or the other with `--engine groq` or `--engine local`.

## Still limited

- Lip sync (talking character) and image edit still use Hugging Face Spaces. With a free account that is about one short clip a day. A Kaggle route for these is planned.
- Kaggle's weekly hours float with demand, and a run takes a few minutes to start.
- Groq and Kaggle routes are built and unit tested; they run the first time a user adds their own key.
